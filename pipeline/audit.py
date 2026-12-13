"""Weekly audit: look again at everything already scored, and at who might have been missed.

1. Every scored record is fetched again from its source and put through the same checks as new drafts:
   the automatic checks and the independent model check. X posts cannot be fetched automatically and
   are listed for a person to open.
2. Expected officials with no verified response are listed with what the daily job watches for them,
   and whether those sources were read successfully this week. "Nothing found" only means something if
   someone was looking.
3. Officials the drafting model saw acting but who are not tracked are collected from the week's runs.

Writes data/audits/<date>.json. Nothing is changed in the records: a person acts on the report.
"""

from __future__ import annotations

from datetime import date as Date
from datetime import timedelta

from . import collect, policy, store, verify
from .score import counted, responded

WEEK = 7


def _week(date: str) -> list[str]:
    d = Date.fromisoformat(date)
    return [(d - timedelta(days=i)).isoformat() for i in range(WEEK)]


def recheck_records(
    case: dict, watch: dict, cfg: dict, date: str, fetcher, client=None, offline=False
) -> list:
    officials = {o["id"]: o for o in case["officials"]}
    fetched: dict[str, dict] = {}  # one fetch per URL: 31 letter signers share one PDF
    out = []
    for r in sorted((r for r in case["records"] if counted(r)), key=lambda r: r["id"]):
        o = officials[r["official"]]
        row: dict = {"record": r["id"], "official": r["official"], "source": r["source"]}
        if policy.host(r["source"]) in policy.X_HOSTS:
            out.append(
                row | {"result": "manual", "problems": ["X posts cannot be fetched automatically; open it"]}
            )
            continue
        if r["source"] not in fetched:
            e = fetcher.get(r["source"], keep=True)
            e.pop("_body", None)
            fetched[r["source"]] = e
        e = fetched[r["source"]]
        if e.get("status") != 200:
            out.append(row | {"result": "check", "problems": [f"source did not load: {e.get('status')}"]})
            continue
        doc = verify.doc_from_raw(e.get("final_url") or r["source"], e["sha256"])
        a = verify.assess(case, watch, cfg, r, o, doc, r.get("retrieved") or date, client, offline)
        out.append(row | {"sha256": e["sha256"]} | a)
    return out


def silent_officials(case: dict, watch: dict, date: str) -> list:
    answered = {r["official"] for r in case["records"] if responded(r)}  # harm is not a response
    manifests = [store.load(p) for d in _week(date) if (p := store.RUNS / d / "manifest.json").exists()]
    out = []
    for o in case["officials"]:
        if not o["expected"] or o["id"] in answered:
            continue
        press = watch["press"].get(o["id"], [])
        read_ok = sorted(
            {
                m["date"]
                for m in manifests
                for e in m["entries"]
                if e["url"] in press and e.get("status") == 200
            }
        )
        problems = []
        if not press:
            problems.append("no press page is watched")
        elif not read_ok:
            problems.append("the watched press page was not read successfully this week")
        if not o.get("x"):
            problems.append("no X account on record; search X by hand")
        out.append(
            {
                "official": o["id"],
                "watched_press": press,
                "x": o.get("x"),
                "press_read_on": read_ok,
                "problems": problems,
            }
        )
    return out


def untracked_mentions(date: str) -> list:
    seen: dict[str, dict] = {}
    for d in _week(date):
        p = store.CANDIDATES / f"{d}.json"
        if not p.exists():
            continue
        for x in store.load(p).get("other_officials", []):
            k = x["name"].casefold()
            seen.setdefault(k, {"name": x["name"], "role": x["role"], "sightings": []})["sightings"].append(
                {"what": x["what"], "source": x["source"], "run": d}
            )
    return sorted(seen.values(), key=lambda x: (-len(x["sightings"]), x["name"]))


def run(date: str, client=None, offline: bool = False, fetcher=None) -> dict:
    case, watch = store.load(store.CASE), store.load(store.WATCH)
    cfg = verify.config(watch)
    fetcher = fetcher or collect.Fetcher(watch["user_agent"], watch["request_delay_seconds"])
    records = recheck_records(case, watch, cfg, date, fetcher, client, offline)
    report = {
        "date": date,
        "verify_model": cfg["model"],
        "prompt_version": verify.PROMPT_VERSION,
        "summary": {
            "records": len(records),
            "pass": sum(r["result"] == "pass" for r in records),
            "check": sum(r["result"] == "check" for r in records),
            "manual": sum(r["result"] == "manual" for r in records),
        },
        "records": records,
        "silent_officials": silent_officials(case, watch, date),
        "untracked_officials": untracked_mentions(date),
    }
    store.save(store.AUDITS / f"{date}.json", report)
    return report
