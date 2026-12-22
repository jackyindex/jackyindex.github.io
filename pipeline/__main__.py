"""CLI. `python -m pipeline daily` is what the scheduled job runs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import audit, collect, draft, extract, inquiries, review, score, store, timeline, validate, verify


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)

    for name in ("collect", "extract", "verify", "daily", "audit"):
        p = sub.add_parser(name)
        p.add_argument("--date", default=None, help="run date, YYYY-MM-DD, New York time (default: today)")
        if name in ("extract", "verify", "audit"):
            p.add_argument("--offline", action="store_true", help="use cached model output only")
    sub.add_parser("score")
    sub.add_parser("validate")
    sub.add_parser("timeline-check", help="check every timeline and inquiry excerpt against its saved source")
    p = sub.add_parser("save-source", help="save pages or Bluesky posts to the evidence store")
    p.add_argument("url", nargs="+")
    p = sub.add_parser("save-x", help="store X posts read in a browser, from a JSON list, as transcripts")
    p.add_argument("file")
    p.add_argument("--by", required=True, help="who read them, and how")
    p.add_argument("--date", default=None, help="day read, YYYY-MM-DD, New York time (default: today)")
    p = sub.add_parser("save-screenshot", help="keep screenshots of a saved page or post, as it looked")
    p.add_argument("url")
    p.add_argument("files", nargs="+")
    p.add_argument("--by", required=True, help="who took them, and how")
    p.add_argument("--date", default=None, help="day taken, YYYY-MM-DD, New York time (default: today)")
    p = sub.add_parser("draft", help="add hand-made drafts from a JSON file, each citing a saved source")
    p.add_argument("file")
    p.add_argument("--date", default=None, help="day found, YYYY-MM-DD, New York time (default: today)")
    sub.add_parser("pending")

    p = sub.add_parser("promote")
    p.add_argument("candidate")
    p.add_argument("--by", required=True, help="reviewer name")
    p.add_argument("--date")
    p.add_argument("--kind")
    p.add_argument("--summary")
    p.add_argument("--id", dest="record_id")
    p.add_argument("--note")
    p.add_argument("--override", help="why you are promoting a draft the checks flagged")
    p.add_argument("--powers", help="comma-separated office powers this action used, e.g. police,convene")
    p.add_argument(
        "--legislative",
        help="legislature the bill, amendment or hearing is in, e.g. ny_state_legislature",
    )

    p.add_argument("--ai", action="store_true", help="the reviewer is an AI; a person still has to sign off")

    p = sub.add_parser("sign-off", help="list records no person has checked, or sign off the ones you read")
    p.add_argument("record", nargs="*")
    p.add_argument("--by", help="your name")
    p.add_argument("--date", help="day checked, YYYY-MM-DD (default: today, New York time)")

    p = sub.add_parser(
        "confirm-search",
        help="record that you searched an official's website, X and news and found no action",
    )
    p.add_argument("official")
    p.add_argument("--by", required=True)
    p.add_argument("--date", help="day of the search, YYYY-MM-DD (default: today, New York time)")
    p.add_argument("--note")

    p = sub.add_parser("reject")
    p.add_argument("candidate")
    p.add_argument("--by", required=True)
    p.add_argument("--reason", required=True)

    a = ap.parse_args(argv)
    date = getattr(a, "date", None) or store.today_ny()

    if a.cmd == "collect":
        m = collect.run(date)
        print(f"collected {len(m['entries'])} entries for {date}")
    elif a.cmd == "extract":
        r = extract.run(date, offline=a.offline)
        print(f"{len(r['candidates'])} new candidates, {len(r['skipped'])} skipped")
    elif a.cmd == "verify":
        v = verify.run(date, offline=a.offline)
        print(f"verified {v['verified']} candidates for {date}")
    elif a.cmd == "audit":
        rep = audit.run(date, offline=a.offline)
        s = rep["summary"]
        print(
            f"audit {date}: {s['records']} records, {s['pass']} pass, {s['check']} to check, "
            f"{s['manual']} to open by hand; {len(rep['silent_officials'])} expected officials silent; "
            f"{len(rep['untracked_officials'])} untracked officials seen"
        )
    elif a.cmd == "daily":
        m = collect.run(date)
        r = extract.run(date)
        verify.run(date)
        score.write()
        errs = validate.check()
        print(f"{date}: {len(m['entries'])} fetched, {len(r['candidates'])} new candidates")
        for e in errs:
            print("INVALID:", e, file=sys.stderr)
        return 1 if errs else 0
    elif a.cmd == "score":
        out = score.write()
        for oid, s in sorted(out["officials"].items(), key=lambda kv: -kv[1]["total"]):
            print(f"{s['total']:>3}  {oid}")
    elif a.cmd == "validate":
        errs = validate.check()
        for e in errs:
            print("INVALID:", e, file=sys.stderr)
        print("ok" if not errs else f"{len(errs)} problems")
        return 1 if errs else 0
    elif a.cmd == "timeline-check":
        errors, notes = timeline.check_excerpts()
        errors += inquiries.check_excerpts()
        for n in notes:
            print("NOTE:", n)
        for p in errors:
            print("PROBLEM:", p, file=sys.stderr)
        print("ok" if not errors else f"{len(errors)} problems")
        return 1 if errors else 0
    elif a.cmd == "save-source":
        watch = store.load(store.WATCH)
        fetcher = collect.Fetcher(watch["user_agent"], watch["request_delay_seconds"])
        failed = 0
        for url in a.url:
            e = timeline.save_source(url, fetcher)
            failed += e.get("status") != 200
            print(e.get("status"), e.get("sha256", ""), url)
        return 1 if failed else 0
    elif a.cmd == "save-x":
        posts = json.loads(Path(a.file).read_text(encoding="utf-8"))
        saved = timeline.save_transcripts(posts, a.by, date)
        print(f"{len(saved)} X posts stored as transcripts")
    elif a.cmd == "save-screenshot":
        try:
            shots = timeline.save_screenshots(a.url, [Path(f) for f in a.files], a.by, date)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 1
        print(f"{len(shots)} screenshots kept for {a.url}")
    elif a.cmd == "draft":
        try:
            r = draft.add(json.loads(Path(a.file).read_text(encoding="utf-8")), date)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 1
        for s in r["skipped"]:
            print("SKIPPED:", s)
        print(f"{r['added']} drafts added for review, {r['officials']} officials proposed")
    elif a.cmd == "pending":
        for c in review.pending():
            v = c.get("verification") or {
                "result": "unverified",
                "problems": [*c.get("auto", []), "not verified yet: run verify"],
            }
            print(
                f"{c['id']}  [{v['result'].upper()}]  {c['official']:<12} {c['kind']}  "
                f"{c['date'] or '????-??-??'}  {c['summary']}\n    {c['source']}"
            )
            for p in v["problems"]:
                print(f"    - {p}")
    elif a.cmd == "promote":
        rec = review.promote(
            a.candidate,
            a.by,
            date=a.date,
            kind=a.kind,
            summary=a.summary,
            record_id=a.record_id,
            note=a.note,
            override=a.override,
            powers=[x.strip() for x in a.powers.split(",") if x.strip()] if a.powers else None,
            legislative=a.legislative,
            ai=a.ai,
        )
        score.write()
        print(f"added {rec['id']} ({rec['status']}); scores updated")
    elif a.cmd == "sign-off":
        if a.record:
            if not a.by:
                ap.error("sign-off needs --by with your name")
            print(f"{review.sign_off(a.record, a.by, date)} signed off")
            score.write()
        else:
            left = review.unsigned(store.load(store.CASE))
            for r in left:
                print(f"{r['id']}  {r['kind']}  {r['date']}  {r['summary']}")
                print(f"    {r['excerpt']}\n    {r['source']}")
            print(f"{len(left)} waiting for a person")
    elif a.cmd == "confirm-search":
        review.confirm_search(a.official, a.by, date, a.note)
        score.write()
        print(f"search recorded for {a.official} on {date}; scores updated")
    elif a.cmd == "reject":
        review.reject(a.candidate, a.by, a.reason)
        print("rejected")
    return 0


if __name__ == "__main__":
    sys.exit(main())
