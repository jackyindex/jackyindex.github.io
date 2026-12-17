"""Validate: every rule the data must meet before it can be published. Returns a list of problems."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from . import policy, score, store, timeline


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Photo(Strict):
    file: str
    source: str
    from_: str = Field(alias="from")  # "from" is a Python keyword
    license: str
    author: str | None = None


class Official(Strict):
    id: str
    name: str
    role: str
    party: str
    expected: bool
    expected_why: str | None = None
    x: str | None = None
    x_also: list[str] = []
    tier: str
    office: str | None = None
    photo: Photo | None = None
    note: str | None = None


class Record(Strict):
    id: str
    official: str
    kind: str
    date: str | None
    summary: str
    excerpt: str | None = None
    source: str
    source_name: str
    also: list[str] = []
    status: str
    retrieved: str
    review_note: str | None = None
    powers: list[str] = []
    legislative: str | None = None


def _iso(s: str | None) -> date | None:
    return date.fromisoformat(s) if s else None


def check() -> list[str]:
    errs: list[str] = []
    case = store.load(store.CASE)
    pol = case["source_policy"]
    inc = case["incident"]

    officials = {}
    for o in case["officials"]:
        if o.get("id") in officials:
            errs.append(f"official {o['id']}: duplicate id")
            continue
        try:
            officials[o["id"]] = Official.model_validate(o)
        except ValidationError as e:
            errs.append(f"official {o.get('id')}: {e}")
    for o in officials.values():
        if o.expected and not o.expected_why:
            errs.append(f"official {o.id}: expected, but expected_why does not say whose district it is")
        if o.tier not in case["tiers"]:
            errs.append(f"official {o.id}: unknown tier {o.tier}")
        if o.expected and o.office not in case.get("powers", {}):
            errs.append(f"official {o.id}: expected, so needs an office with a powers checklist ({o.office})")
        elif o.office and o.office not in case.get("powers", {}):
            errs.append(f"official {o.id}: unknown office {o.office}")
        if o.photo and not (store.ROOT / o.photo.file).exists():
            errs.append(f"official {o.id}: missing photo {o.photo.file}")

    seen = set()
    for r in case["records"]:
        try:
            rec = Record.model_validate(r)
        except ValidationError as e:
            errs.append(f"record {r.get('id')}: {e}")
            continue
        where = f"record {rec.id}"
        if rec.id in seen:
            errs.append(f"{where}: duplicate id")
        seen.add(rec.id)
        if rec.official not in officials:
            errs.append(f"{where}: unknown official {rec.official}")
        if rec.kind not in case["kinds"]:
            errs.append(f"{where}: unknown kind {rec.kind}")
        if rec.powers:
            owner_office = officials[rec.official].office if rec.official in officials else None
            listed = {p["id"] for p in case.get("powers", {}).get(owner_office, {}).get("powers", [])}
            if rec.kind not in case["scoring"]["silence"]["cleared_by"]:
                errs.append(f"{where}: only actions (outcome, formal step, organized) can use a power")
            for pw in rec.powers:
                if pw not in listed:
                    errs.append(f"{where}: power {pw} is not on the {owner_office} checklist")
        if rec.legislative:
            legs = case["scoring"].get("legislative_window", {}).get("legislatures", {})
            owner = officials.get(rec.official)
            if rec.legislative not in legs:
                errs.append(f"{where}: unknown legislature {rec.legislative}")
            elif owner and owner.office not in legs[rec.legislative]["offices"]:
                errs.append(f"{where}: {owner.id} ({owner.office}) does not sit in {rec.legislative}")
            if rec.kind != "f":
                errs.append(f"{where}: only a formal step (a bill, amendment or hearing) can be legislative")
        if rec.status not in case["status"]:
            errs.append(f"{where}: unknown status {rec.status}")
        try:
            d, got = _iso(rec.date), _iso(rec.retrieved)
        except ValueError as e:
            errs.append(f"{where}: bad date: {e}")
            continue
        if d and d < date.fromisoformat(inc["attack"]):
            errs.append(f"{where}: dated before the attack")
        if d and got and d > got:
            errs.append(f"{where}: dated after it was retrieved")
        owner = officials.get(rec.official)
        for u in [rec.source, *rec.also]:
            if not policy.allowed(u, pol):
                errs.append(f"{where}: source outside policy: {u}")
            elif policy.is_opinion(u):
                errs.append(f"{where}: opinion piece is not evidence: {u}")
            elif owner and not policy.own_account(u, [h for h in [owner.x, *owner.x_also] if h]):
                errs.append(f"{where}: X post is not from {owner.name}'s accounts ({owner.x}): {u}")

    for i, chk in enumerate(case.get("silence_checks", [])):
        where = f"silence check {i + 1}"
        o = officials.get(chk.get("official"))
        if not o:
            errs.append(f"{where}: unknown official {chk.get('official')}")
        elif not o.expected:
            errs.append(f"{where}: {o.id} is not expected to respond, so is never deducted")
        if not chk.get("by"):
            errs.append(f"{where}: needs the reviewer's name")
        if sorted(chk.get("searched", [])) != ["news", "website", "x"]:
            errs.append(f"{where}: must record that website, x and news were all searched")
        try:
            _iso(chk.get("date"))
        except (ValueError, TypeError):
            errs.append(f"{where}: bad date {chk.get('date')}")

    for p in sorted(store.CANDIDATES.glob("*.json")):
        for c in store.load(p)["candidates"]:
            if c["official"] not in officials:
                errs.append(f"{p.name} {c['id']}: unknown official {c['official']}")
            if c["status"] not in ("new", "accepted", "rejected"):
                errs.append(f"{p.name} {c['id']}: bad status {c['status']}")
            if c["status"] == "accepted" and c["review"]["record"] not in seen:
                errs.append(f"{p.name} {c['id']}: accepted into missing record {c['review']['record']}")

    errs += timeline.check(case)

    if not score.is_current():
        errs.append("data/scores.json is stale: run `python -m pipeline score`")
    return errs
