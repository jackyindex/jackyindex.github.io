"""Officials who were asked about the case and, as an accepted source reported, did not answer.

Kept in data/inquiries.json, apart from the records. A reviewed "no_reply" about an official in office costs
them points once (pipeline/score.py), unless `answered` says how they did answer: an outlet's "did not
respond to a request for comment" only says what it had heard by publication, so a reviewer looks for a later
reply to that outlet, or a public answer to the same question. A report that does not say what was asked, or
says only that there was no immediate response, is kept with the reason in `not_counted` and costs nothing.
Being called out by name is never scored.
"""

from __future__ import annotations

from datetime import date, timedelta

from pydantic import BaseModel, ConfigDict, ValidationError

from . import policy, store
from .text import contains_verbatim
from .timeline import Text, evidence_text

TYPES = {
    "no_reply": "A news outlet asked for comment and reported that it got no reply by publication.",
    "called_out": "Publicly asked or criticized by name for not having spoken, as a news outlet reported.",
}


FOLLOW_UP_DAYS = 3  # how long an official has to answer publicly before a report can cost points


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Later(Strict):
    date: Text
    url: Text
    note: Text


class Inquiry(Strict):
    id: Text
    name: Text
    role: Text
    official: Text | None = None  # id in the case file or in a candidate file, when there is one
    in_office: bool
    type: Text
    asked_by: Text
    asked_about: Text
    date: Text  # publication date of the report
    source: Text
    excerpt: Text
    answered: Text | None = None  # how they answered this very question, if they did; lifts the deduction
    not_counted: Text | None = None  # why the report is too thin to cost points, if it is
    spoke: list[Later] = []  # what they have said on the case, before or after the request
    spoke_checked: Text  # the day someone last looked for a statement
    status: Text
    retrieved: Text
    reviewer: Text | None = None
    note: Text | None = None


def load() -> dict:
    return store.load(store.INQUIRIES) if store.INQUIRIES.exists() else {"entries": []}


def check(case: dict, known_officials: set[str]) -> list[str]:
    errs, seen = [], set()
    for raw in load()["entries"]:
        try:
            q = Inquiry.model_validate(raw)
        except ValidationError as e:
            errs.append(f"inquiry {raw.get('id')}: {e}")
            continue
        where = f"inquiry {q.id}"
        if q.id in seen:
            errs.append(f"{where}: duplicate id")
        seen.add(q.id)
        if q.type not in TYPES:
            errs.append(f"{where}: unknown type {q.type}")
        if q.status not in ("draft", "verified"):
            errs.append(f"{where}: unknown status {q.status}")
        if q.status == "verified" and not q.reviewer:
            errs.append(f"{where}: verified, so needs the reviewer's name")
        if q.official and q.official not in known_officials:
            errs.append(f"{where}: unknown official {q.official}")
        if not policy.allowed(q.source, case["source_policy"], ("news", "regional")) or policy.is_opinion(
            q.source
        ):
            errs.append(f"{where}: needs a report by an accepted news outlet: {q.source}")
        try:
            days = [date.fromisoformat(d) for d in (q.date, q.retrieved, q.spoke_checked)]
            for s in q.spoke:
                date.fromisoformat(s.date)
        except ValueError as e:
            errs.append(f"{where}: bad date: {e}")
            continue
        counts = q.type == "no_reply" and q.status == "verified" and q.in_office
        if counts and not q.answered and not q.not_counted:
            if days[2] < days[0] + timedelta(days=FOLLOW_UP_DAYS):
                errs.append(
                    f"{where}: look for an answer {FOLLOW_UP_DAYS} days after the report before it counts"
                )
        if days[0] > days[1]:
            errs.append(f"{where}: dated after it was retrieved")
    return errs


def check_excerpts() -> list[str]:
    """Every excerpt must be in its saved copy word for word."""
    errs = []
    for q in load()["entries"]:
        text = evidence_text(q["source"])
        if text is None:
            errs.append(f"{q['id']}: no saved copy of {q['source']} (save it with `save-source`)")
        elif not contains_verbatim(text, q["excerpt"]):
            errs.append(f"{q['id']}: excerpt not found in the saved copy of {q['source']}")
    return errs
