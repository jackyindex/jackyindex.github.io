"""CLI. `python -m pipeline daily` is what the scheduled job runs."""

from __future__ import annotations

import argparse
import sys

from . import audit, collect, extract, review, score, store, timeline, validate, verify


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
    sub.add_parser("timeline-check", help="check every timeline excerpt against its saved source")
    p = sub.add_parser("save-source", help="save one page to the evidence store, for a timeline event")
    p.add_argument("url")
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
        for n in notes:
            print("NOTE:", n)
        for p in errors:
            print("PROBLEM:", p, file=sys.stderr)
        print("ok" if not errors else f"{len(errors)} problems")
        return 1 if errors else 0
    elif a.cmd == "save-source":
        e = timeline.save_source(a.url)
        print(e.get("status"), e.get("sha256", ""), a.url)
        return 0 if e.get("status") == 200 else 1
    elif a.cmd == "pending":
        for c in review.pending():
            v = c.get("verification") or {
                "result": "unverified",
                "problems": ["not verified yet: run verify"],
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
        )
        score.write()
        print(f"added {rec['id']} ({rec['status']}); scores updated")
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
