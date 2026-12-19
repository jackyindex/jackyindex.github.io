"""Draft: add candidates a person (or Claude in a chat session) wrote from saved sources.

The daily job drafts with `extract`, which needs the Claude API and reads only watched pages. This is the
other way in, for leads found by hand: every draft cites a page or post saved with `save-source`, its
excerpt must be in that copy word for word, and it waits for a reviewer like any other candidate.

An official who is not tracked yet is proposed in the same file, and joins the case only when a reviewer
promotes one of their drafts, so the site never lists someone with nothing verified about them.
"""

from __future__ import annotations

from . import extract, policy, social, store, verify
from .text import contains_verbatim, document_to_text
from .timeline import saved_entry


def proposed(data: dict) -> dict[str, dict]:
    return {o["id"]: o for o in data.get("officials", [])}


def all_proposed() -> dict[str, dict]:
    """Every official proposed in any candidate file; the newest proposal wins."""
    out: dict[str, dict] = {}
    for p in sorted(store.CANDIDATES.glob("*.json")):
        out |= proposed(store.load(p))
    return out


def add(drafts: dict, date: str) -> dict:
    """Merge {officials, candidates} into the day's candidate file. Nothing is written if any draft fails."""
    case = store.load(store.CASE)
    path = store.CANDIDATES / f"{date}.json"
    data = store.load(path) if path.exists() else {"date": date, "candidates": []}
    tracked = {o["id"]: o for o in case["officials"]}
    people = all_proposed() | proposed(drafts) | tracked
    known, earlier = extract.known_sources(case), extract.earlier_candidate_ids(date)
    have = {c["id"] for c in data["candidates"]}
    errors, skipped, new = [], [], []

    for d in drafts["candidates"]:
        where = f"{d['official']} {d['source']}"
        o = people.get(d["official"])
        if not o:
            errors.append(f"{where}: official is neither tracked nor proposed")
            continue
        if not policy.allowed(d["source"], case["source_policy"]) or policy.is_opinion(d["source"]):
            errors.append(f"{where}: source outside policy")
            continue
        if not policy.own_account(d["source"], policy.handles(o)):
            errors.append(f"{where}: the post is not from an account on record for {o['name']}")
            continue
        if d["kind"] not in case["kinds"]:
            errors.append(f"{where}: unknown kind {d['kind']}")
            continue
        entry = saved_entry(d["source"])
        if not entry:
            errors.append(f"{where}: no saved copy (run `save-source`)")
            continue
        body = store.get_raw(entry["sha256"])
        title, text = document_to_text(body)
        if not contains_verbatim(f"{title}\n{text}", d["excerpt"]):
            errors.append(f"{where}: excerpt is not in the saved copy word for word")
            continue
        post = social.parse(body) if policy.account(d["source"]) is not None else None
        if post and post["date"] != d["date"]:
            errors.append(f"{where}: dated {d['date']}, but the post is from {post['date']}")
            continue
        c = {
            "official": d["official"],
            "kind": d["kind"],
            "date": d["date"],
            "date_basis": d.get("date_basis", "stated"),
            "summary": d["summary"],
            "excerpt": d["excerpt"],
            "excerpt_verified": True,
            "claimed_credit": d.get("claimed_credit", False),
            "source": d["source"],
            "source_name": d["source_name"],
            "lean": d.get("lean"),
            "raw_sha256": entry["sha256"],
            "llm": None,
            "drafted_by": d["drafted_by"],
        }
        if d.get("note"):
            c["draft_note"] = d["note"]
        doc = {"url": d["source"], "title": title, "text": text}
        c["auto"] = verify.auto_checks(c, o, doc, case, date)
        c = {"id": extract.candidate_id(c), **c, "found": date, "status": "new"}
        if (c["official"], c["kind"], c["source"]) in known:
            skipped.append(f"{where}: already recorded")
        elif c["id"] in earlier or c["id"] in have:
            skipped.append(f"{where}: already a candidate")
        else:
            have.add(c["id"])
            new.append(c)
    if errors:
        raise ValueError("\n".join(errors))

    used = {c["official"] for c in new} - set(tracked)
    merged = proposed(data) | {i: o for i, o in proposed(drafts).items() if i in used}
    data["officials"] = sorted(merged.values(), key=lambda o: o["id"])
    data["candidates"] = sorted(
        data["candidates"] + new, key=lambda c: (c["official"], c["date"] or "", c["id"])
    )
    store.save(path, data)
    return {"added": len(new), "officials": len(used), "skipped": skipped}
