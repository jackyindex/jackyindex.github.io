"""The case timeline: dated events beyond the scored records, from the attack onward.

Officials' scored records appear on the timeline straight from the case file, so the two never disagree.
This file holds everything else: the case itself (charges, court dates, the funeral), agencies and unelected
officials, community events, NGOs, public figures and media events. None of it is scored.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints, ValidationError

from . import policy, store
from .text import contains_verbatim, document_to_text

CATEGORIES = {
    "case": "The attack, the investigation, charges, court dates and the funeral.",
    "agency": "Police, transit, prosecutors and other agencies, and officials who are not elected.",
    "community": "Rallies, vigils, fundraising and other community action.",
    "ngo": "Non-profit and advocacy groups.",
    "public_figure": "Public figures who are not officials.",
    "media": "Media events that led to an action, such as a cancelled show.",
    "background": "Earlier events the case refers to, such as a bill filed before the attack.",
}
ACTOR_KINDS = ("agency", "ngo", "public_figure", "community", "media", "court", "family")
STATUSES = ("draft", "verified")


Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]  # no empty strings


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Actor(Strict):
    id: Text
    name: Text
    name_zh: Text | None = None
    kind: Text
    role: Text
    x: Text | None = None
    website: Text | None = None


class Source(Strict):
    url: Text
    name: Text
    lang: str  # "en" or "zh"
    excerpt: Text
    excerpt_en: Text | None = None  # an English translation, required for a Chinese excerpt


class Event(Strict):
    id: Text
    date: Text
    category: Text
    actor: Text | None = None
    summary: Text
    summary_zh: Text | None = None
    sources: list[Source]
    status: Text
    retrieved: Text
    reviewer: Text | None = None
    second_reviewer: Text | None = None
    sensitive: bool = False  # sensitive events need two reviewers before they are shown
    review_note: Text | None = None


def load() -> dict:
    return store.load(store.TIMELINE)


def _own(url: str, actor: Actor | None) -> bool:
    """An actor's own website or X account is accepted for that actor's events (methodology 0.6, timeline)."""
    if not actor:
        return False
    h = policy.host(url)
    if actor.website and h and policy.matches(h, policy.host(actor.website) or ""):
        return True
    return bool(actor.x) and h in policy.X_HOSTS and policy.own_account(url, [actor.x])


def check(case: dict) -> list[str]:
    errs: list[str] = []
    if not store.TIMELINE.exists():
        return errs
    tl = load()
    pol = case["source_policy"]
    attack = date.fromisoformat(case["incident"]["attack"])

    actors: dict[str, Actor] = {}
    for a in tl.get("actors", []):
        try:
            act = Actor.model_validate(a)
        except ValidationError as e:
            errs.append(f"actor {a.get('id')}: {e}")
            continue
        if act.id in actors or act.id in {o["id"] for o in case["officials"]}:
            errs.append(f"actor {act.id}: duplicate id (actors and officials share one namespace)")
        if act.kind not in ACTOR_KINDS:
            errs.append(f"actor {act.id}: unknown kind {act.kind}")
        actors[act.id] = act

    seen: set[str] = set()
    for e in tl.get("events", []):
        try:
            ev = Event.model_validate(e)
        except ValidationError as err:
            errs.append(f"event {e.get('id')}: {err}")
            continue
        where = f"event {ev.id}"
        if ev.id in seen:
            errs.append(f"{where}: duplicate id")
        seen.add(ev.id)
        if ev.category not in CATEGORIES:
            errs.append(f"{where}: unknown category {ev.category}")
        if ev.actor and ev.actor not in actors:
            errs.append(f"{where}: unknown actor {ev.actor}")
        if ev.status not in STATUSES:
            errs.append(f"{where}: unknown status {ev.status}")
        if ev.status == "verified" and not ev.reviewer:
            errs.append(f"{where}: verified, so needs the reviewer's name")
        if ev.status == "verified" and ev.sensitive and not ev.second_reviewer:
            errs.append(f"{where}: sensitive, so verifying needs a second reviewer")
        if ev.second_reviewer and ev.second_reviewer == ev.reviewer:
            errs.append(f"{where}: the second reviewer must be a different person")
        if ev.status == "verified" and not ev.summary_zh:
            errs.append(f"{where}: verified, so needs a Chinese summary")
        try:
            d, got = date.fromisoformat(ev.date), date.fromisoformat(ev.retrieved)
        except ValueError as err:
            errs.append(f"{where}: bad date: {err}")
            continue
        if d < attack and ev.category != "background":
            errs.append(f"{where}: dated before the attack; only background events can be")
        if d > got:
            errs.append(f"{where}: dated after it was retrieved")
        actor = actors.get(ev.actor) if ev.actor else None
        if not ev.sources:
            errs.append(f"{where}: needs at least one source")
        for src in ev.sources:
            u = src.url
            if src.lang not in ("en", "zh"):
                errs.append(f"{where}: source language must be en or zh: {u}")
            if src.lang == "zh" and not src.excerpt_en:
                errs.append(f"{where}: Chinese excerpt needs an English translation: {u}")
            if policy.is_opinion(u):
                errs.append(f"{where}: opinion piece is not evidence: {u}")
            elif not (policy.allowed(u, pol) or _own(u, actor)):
                errs.append(f"{where}: source outside policy: {u}")
            elif policy.account(u) is not None and not _own(u, actor):
                errs.append(f"{where}: post is not from the actor's own account: {u}")
    return errs


def saved_entry(url: str) -> dict | None:
    """The fullest saved copy of a source, as its manifest entry, from the daily runs and data/sources."""
    best, size = None, -1
    manifests = sorted(store.RUNS.glob("*/manifest.json")) + ([store.SAVED] if store.SAVED.exists() else [])
    for m in manifests:
        for entry in json.loads(m.read_text(encoding="utf-8"))["entries"]:
            if (
                url in (entry.get("url"), entry.get("final_url"))
                and entry.get("stored")
                and entry.get("sha256")
            ):
                try:
                    text = document_to_text(store.get_raw(entry["sha256"]))[1]
                except FileNotFoundError:
                    continue
                if len(text) > size:  # a feed item is shorter than its article
                    best, size = entry, len(text)
    return best


def evidence_text(url: str) -> str | None:
    """The text of the fullest saved copy of a source."""
    entry = saved_entry(url)
    return document_to_text(store.get_raw(entry["sha256"]))[1] if entry else None


def check_excerpts() -> tuple[list[str], list[str]]:
    """Return (errors, notes).

    Errors: a source with no saved copy, or an excerpt not found word for word in it.
    Notes: an event with no English or no Chinese source yet; allowed, as not every event is in both.
    """
    errors, notes = [], []
    for e in load().get("events", []):
        for src in e["sources"]:
            if policy.host(src["url"]) in policy.X_HOSTS and not saved_entry(src["url"]):
                notes.append(f"{e['id']}: X post, check the excerpt by hand: {src['url']}")
                continue
            text = evidence_text(src["url"])
            if text is None:
                errors.append(f"{e['id']}: no saved copy of {src['url']} (save it with `save-source`)")
            elif not contains_verbatim(text, src["excerpt"]):
                errors.append(f"{e['id']}: excerpt not found in the saved copy of {src['url']}")
        langs = {src["lang"] for src in e["sources"]}
        for lang, label in (("en", "English"), ("zh", "Chinese")):
            if lang not in langs:
                notes.append(f"{e['id']}: no {label}-language source yet")
    return errors, notes


def save_source(url: str, fetcher=None) -> dict:
    """Fetch one page into the evidence store and record it in data/sources/manifest.json."""
    from . import social
    from .collect import Fetcher  # collect pulls in httpx; only this command needs it

    watch = store.load(store.WATCH)
    fetcher = fetcher or Fetcher(watch["user_agent"], watch["request_delay_seconds"])
    entry = social.fetch(fetcher, url, keep=True)
    entry.pop("_body", None)
    if entry.get("status") != 200:
        return entry  # a failed fetch is reported, not recorded
    _record(entry)
    return entry


def save_transcripts(posts: list[dict], read_by: str, read_on: str) -> list[str]:
    """Store X posts read in a browser. Nothing is saved if any of them fails its checks."""
    from . import social

    bodies = [(p["url"], social.transcript(p, read_by, read_on)) for p in posts]
    for url, body in bodies:
        _record(
            {
                "url": url,
                "fetched_at": read_on,
                "status": 200,
                "final_url": url,
                "content_type": "application/json",
                "sha256": store.put_raw(body),
                "stored": True,
                "via": f"read in a browser by {read_by}",
            }
        )
    return [url for url, _ in bodies]


IMAGE_TYPES = {b"\x89PNG\r\n\x1a\n": "image/png", b"\xff\xd8\xff": "image/jpeg"}


def save_screenshots(url: str, files: list[Path], taken_by: str, taken_on: str) -> list[str]:
    """Keep screenshots of a source as it looked, beside its saved copy; none if one is not an image."""
    shots = []
    for f in files:
        body = Path(f).read_bytes()
        kind = next((t for magic, t in IMAGE_TYPES.items() if body.startswith(magic)), None)
        if kind is None:
            raise ValueError(f"{f} is not a PNG or JPEG image")
        shots.append(
            {"sha256": store.sha256(body), "content_type": kind, "taken_on": taken_on, "by": taken_by}
        )
    entry = saved_entry(url)
    if entry is None:
        raise ValueError(f"no saved copy of {url}: save the page or post first, then its screenshots")
    entry = dict(entry)
    have = {s["sha256"] for s in entry.get("screenshots", [])}
    for f, shot in zip(files, shots, strict=True):
        store.put_raw(Path(f).read_bytes())
        if shot["sha256"] not in have:
            entry.setdefault("screenshots", []).append(shot)
    _record(entry)
    return [s["sha256"] for s in shots]


def _record(entry: dict) -> None:
    path = store.SAVED
    manifest = (
        store.load(path)
        if path.exists()
        else {
            "note": "Pages and posts saved by hand, for timeline events, drafts and unanswered requests.",
            "entries": [],
        }
    )
    old = [x for x in manifest["entries"] if x["url"] == entry["url"]]
    shots = [s for x in old for s in x.get("screenshots", [])]
    shots += [s for s in entry.get("screenshots", []) if s["sha256"] not in {t["sha256"] for t in shots}]
    if shots:  # a fresher copy of the page keeps the screenshots of how it looked before
        entry = entry | {"screenshots": shots}
    manifest["entries"] = [x for x in manifest["entries"] if x["url"] != entry["url"]] + [
        entry
    ]  # newest copy wins
    store.save(path, manifest)
