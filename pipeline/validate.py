"""Validate: every rule the data must meet before it can be published. Returns a list of problems."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from . import draft, inquiries, policy, score, store, timeline


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Photo(Strict):
    file: str
    source: str
    from_: str = Field(alias="from")  # "from" is a Python keyword
    license: str
    author: str | None = None


LEVELS = ("federal", "state", "county", "city")


class Place(Strict):
    """Where the office is, from the widest area to the narrowest; only what applies is filled in."""

    level: str
    state: str | None = None  # postal code; None only for the president
    county: str | None = None
    city: str | None = None
    district: str | None = None


class Official(Strict):
    id: str
    name: str
    role: str  # shown on the page
    occupation: str  # the office held, without the place
    elect: bool = False  # elected, not yet sworn in
    place: Place
    party: str
    expected: bool
    expected_why: str | None = None
    x: str | None = None
    x_also: list[str] = []
    accounts: list[str] = []  # own accounts elsewhere, as "host/handle", e.g. bsky.app/kim.senate.gov
    tier: str
    office: str | None = None
    photo: Photo | None = None
    note: str | None = None


class Review(Strict):
    """Who checked a record, kept apart from the free-text note so it can be counted and shown."""

    by: str  # the first reviewer
    model_check: bool  # whether the pipeline's second model checked the draft and passed it
    second: str | None = None  # a second, separate check, when there was one
    independent_source: str | None = None  # another outlet that reports the same thing
    person: str | None = None  # the person who read the source and signed off
    person_date: str | None = None


class Record(Strict):
    id: str
    official: str
    kind: str
    date: str | None
    summary: str
    excerpt: str | None = None
    context: str | None = None  # what the excerpt leaves out: who is named, or what it replies to
    source: str
    source_name: str
    also: list[str] = []
    status: str
    retrieved: str
    review_note: str | None = None
    review: Review | None = None  # absent on records from before December 18, 2026
    powers: list[str] = []
    legislative: str | None = None


def place_errors(o: Official) -> list[str]:
    p, out = o.place, []
    if p.level not in LEVELS:
        out.append(f"official {o.id}: unknown level {p.level}")
    if not p.state and o.occupation != "President":
        out.append(f"official {o.id}: needs a state")
    if p.state and not (len(p.state) == 2 and p.state.isupper()):
        out.append(f"official {o.id}: state must be a postal code, not {p.state}")
    if p.level in ("city", "county") and not getattr(p, p.level):
        out.append(f"official {o.id}: needs the {p.level}")
    if o.elect != ("-elect" in o.role and "," not in o.role.split("-elect")[0]):
        out.append(f"official {o.id}: elect does not match the role")
    return out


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
        errs += place_errors(o)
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
        if rec.kind in ("b", "h") and rec.status == "verified":
            if not rec.excerpt or not rec.review or not rec.review.second:
                errs.append(f"{where}: costs points, so needs an excerpt and a second check")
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
            elif owner and not policy.own_account(u, policy.handles(owner.model_dump())):
                errs.append(f"{where}: post is not from an account on record for {owner.name}: {u}")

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

    proposals = draft.all_proposed()
    for p in sorted(store.CANDIDATES.glob("*.json")):
        data = store.load(p)
        for o in data.get("officials", []):
            try:
                prop = Official.model_validate(o)
            except ValidationError as e:
                errs.append(f"{p.name} proposed official {o.get('id')}: {e}")
                continue
            errs += place_errors(prop)
            if prop.tier not in case["tiers"]:
                errs.append(f"{p.name} proposed official {prop.id}: unknown tier {prop.tier}")
        for c in data["candidates"]:
            if c["official"] not in officials and c["official"] not in proposals:
                errs.append(f"{p.name} {c['id']}: unknown official {c['official']}")
            if c["status"] not in ("new", "accepted", "rejected"):
                errs.append(f"{p.name} {c['id']}: bad status {c['status']}")
            if c["status"] == "accepted" and c["review"]["record"] not in seen:
                errs.append(f"{p.name} {c['id']}: accepted into missing record {c['review']['record']}")

    errs += timeline.check(case)
    errs += inquiries.check(case, set(officials) | set(proposals))

    if not score.is_current():
        errs.append("data/scores.json is stale: run `python -m pipeline score`")
    return errs
