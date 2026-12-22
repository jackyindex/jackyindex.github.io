"""Review: a named reviewer promotes a candidate into the record file, or rejects it with a reason.

Both decisions are written to the candidate file, so the review trail lives in git with the data.
"""

from __future__ import annotations

from datetime import date as Date
from pathlib import Path

from . import draft, store


def _find(cand_id: str) -> tuple[str, dict, dict]:
    for p in sorted(store.CANDIDATES.glob("*.json")):
        data = store.load(p)
        for c in data["candidates"]:
            if c["id"] == cand_id:
                return str(p), data, c
    raise KeyError(f"no candidate {cand_id}")


def promote(
    cand_id: str,
    reviewer: str,
    *,
    date: str | None = None,
    kind: str | None = None,
    summary: str | None = None,
    record_id: str | None = None,
    note: str | None = None,
    override: str | None = None,
    powers: list[str] | None = None,
    legislative: str | None = None,
    ai: bool = False,
) -> dict:
    """Checks are advisory, but a flagged or unchecked draft needs the reviewer's written reason."""
    path, data, c = _find(cand_id)
    if c["status"] != "new":
        raise ValueError(f"{cand_id} is already {c['status']}")
    final_date = date or c["date"]
    if not final_date:
        raise ValueError(f"{cand_id} has no date; pass --date after checking the source")
    if not c["excerpt_verified"]:
        raise ValueError(f"{cand_id} excerpt was not found in the source text; fix it in review first")
    v = c.get("verification")
    if (not v or v["result"] != "pass") and not override:
        problems = "; ".join(v["problems"]) if v else "not verified yet"
        raise ValueError(
            f"{cand_id} was flagged ({problems}); check the source, then pass --override with why"
        )
    reason = (override or "").strip()
    if reason and reason[-1] not in ".!?":
        reason += "."  # the reviewer's note follows, so the reason must end as a sentence
    checks = "Checks passed." if v and v["result"] == "pass" else f"Checks overridden: {reason}"
    case = store.load(store.CASE)
    if not any(o["id"] == c["official"] for o in case["officials"]):
        case["officials"].append(draft.all_proposed()[c["official"]])  # first reviewed record: now tracked
    # Check overrides before anything is written, so a typo never leaves a broken record file.
    final_kind = kind or c["kind"]
    if final_kind not in case["kinds"]:
        raise ValueError(f"unknown kind {final_kind!r}; use one of {', '.join(case['kinds'])}")
    try:
        day = Date.fromisoformat(final_date)
    except ValueError:
        raise ValueError(f"bad date {final_date!r}; use YYYY-MM-DD") from None
    if not (Date.fromisoformat(case["incident"]["attack"]) <= day <= Date.fromisoformat(c["found"])):
        raise ValueError(
            f"date {final_date} is outside the attack date to the day it was found ({c['found']})"
        )
    if powers:
        office = next((o.get("office") for o in case["officials"] if o["id"] == c["official"]), None)
        listed = {p["id"] for p in case.get("powers", {}).get(office, {}).get("powers", [])}
        if final_kind not in case["scoring"]["silence"]["cleared_by"]:
            raise ValueError("only actions (outcome, formal step, organized) can use a power")
        bad = [p for p in powers if p not in listed]
        if bad:
            raise ValueError(
                f"not on the {office} checklist: {', '.join(bad)}; use one of {', '.join(sorted(listed))}"
            )
    if legislative:
        office = next((o.get("office") for o in case["officials"] if o["id"] == c["official"]), None)
        legs = case["scoring"].get("legislative_window", {}).get("legislatures", {})
        if legislative not in legs:
            raise ValueError(f"unknown legislature {legislative!r}; use one of {', '.join(legs)}")
        if office not in legs[legislative]["offices"]:
            raise ValueError(f"{c['official']} ({office}) does not sit in {legislative}")
        if final_kind != "f":
            raise ValueError("only a formal step (a bill, amendment or hearing) can be legislative")
    rid = record_id or _next_id(case, c["official"])
    if any(r["id"] == rid for r in case["records"]):
        raise ValueError(f"record id {rid} exists")
    record = (
        {
            "id": rid,
            "official": c["official"],
            "kind": final_kind,
            "date": final_date,
            "summary": summary or c["summary"],
            "excerpt": c["excerpt"],
            "source": c["source"],
            "source_name": c["source_name"],
            "status": "claim" if c["claimed_credit"] else "verified",
            "retrieved": c["found"],
            "review_note": " ".join(
                filter(None, [f"From pipeline candidate {cand_id}, reviewed by {reviewer}.", checks, note])
            ),
            "review": {"by": reviewer, "model_check": bool(v and v["result"] == "pass")}
            | ({} if ai else {"person": reviewer, "person_date": store.today_ny()}),
        }
        | ({"powers": powers} if powers else {})
        | ({"legislative": legislative} if legislative else {})
    )
    case["records"].append(record)
    store.save(store.CASE, case)
    c["status"] = "accepted"
    c["review"] = (
        {"by": reviewer, "record": rid}
        | ({"note": note} if note else {})
        | ({"override": override} if override else {})
    )
    store.save(Path(path), data)
    return record


def unsigned(case: dict) -> list[dict]:
    """Scored records that no person has signed off yet, deductions first."""
    left = [r for r in case["records"] if r["status"] == "verified" and r.get("review")]
    left = [r for r in left if not r["review"].get("person")]
    return sorted(left, key=lambda r: (r["kind"] not in ("b", "h"), r["official"], r["id"]))


def sign_off(record_ids: list[str], person: str, date: str) -> int:
    """Record that a person read each source and agrees with the record."""
    case = store.load(store.CASE)
    todo = {r["id"]: r for r in unsigned(case)}
    unknown = [i for i in record_ids if i not in todo]
    if unknown:
        raise ValueError(f"not waiting for sign-off: {', '.join(unknown)}")
    for i in record_ids:
        todo[i]["review"] |= {"person": person, "person_date": date}
    store.save(store.CASE, case)
    return len(record_ids)


def reject(cand_id: str, reviewer: str, reason: str) -> None:
    path, data, c = _find(cand_id)
    if c["status"] != "new":
        raise ValueError(f"{cand_id} is already {c['status']}")
    c["status"] = "rejected"
    c["review"] = {"by": reviewer, "reason": reason}
    store.save(Path(path), data)


def pending() -> list[dict]:
    out = []
    for p in sorted(store.CANDIDATES.glob("*.json")):
        out += [c for c in store.load(p)["candidates"] if c["status"] == "new"]
    order = {"check": 0, "unverified": 1, "pass": 2}
    return sorted(out, key=lambda c: order[(c.get("verification") or {}).get("result", "unverified")])


def _next_id(case: dict, official: str) -> str:
    n = 1
    ids = {r["id"] for r in case["records"]}
    while f"{official}-{n}" in ids:
        n += 1
    return f"{official}-{n}"


def confirm_search(official: str, reviewer: str, date: str, note: str | None = None) -> dict:
    """Record that a person searched an expected official's website, X account and news and found
    no action. The no-action deduction applies only after such a check on or after the deadline."""
    case = store.load(store.CASE)
    o = next((x for x in case["officials"] if x["id"] == official), None)
    if not o:
        raise ValueError(f"unknown official {official}")
    if not o["expected"]:
        raise ValueError(f"{official} is not expected to respond, so is never deducted")
    Date.fromisoformat(date)
    chk = {"official": official, "date": date, "by": reviewer, "searched": ["news", "website", "x"]}
    if note:
        chk["note"] = note
    case.setdefault("silence_checks", []).append(chk)
    store.save(store.CASE, case)
    return chk
