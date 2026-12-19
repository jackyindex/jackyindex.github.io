"""Extract: turn collected pages that mention the case into candidate records for human review.

Claude drafts each candidate. Nothing here is scored: candidates become records only through
`promote`, by a named reviewer. Every model response is cached by the hash of its full request,
so re-running a past day reproduces its candidates exactly, without calling the API.
"""

from __future__ import annotations

import hashlib
from datetime import date as Date

from . import llm, policy, store
from .text import contains_verbatim, document_to_text, mentions

PROMPT_VERSION = "1"

SYSTEM = """You review documents for the Jacky Index, a public record of how elected officials responded \
when an Asian American was the victim of a serious violent attack. You read one document and list what \
named, tracked officials did about this specific incident, as the document reports it.

Rules:
- Only report what the document itself says. Never add facts from memory.
- Only the tracked officials listed below, identified by id. Mentions of other elected officials who \
acted go in other_officials.
- Only conduct about this incident: statements, attendance, actions. Not general policy positions.
- kind is one of:
{kinds}
- Pick the most specific kind. Leading a march or convening a public meeting is "m", not "p". A statement \
of intent with a concrete promise is "c". A statement that blames an opponent, a party or other officials \
and neither speaks for the victim nor asks that the attackers answer for it is "b"; if it does either, it \
is "w". Charging decisions, deployments and funding that happened are "o".
- date is the day the official did it (YYYY-MM-DD). Set date_basis to "stated" if the document gives that \
day, "relative" if you resolved a phrase like "on Tuesday" against the document's own date, or "unknown" \
with date null. Never use the publication date as the action date unless the text says it happened that day.
- summary: one plain sentence, past tense, starting with a verb, no adjectives of praise or blame.
- excerpt: a short passage copied character for character from the document that supports the item. \
It is checked automatically against the document; paraphrases are rejected.
- An official's own claim of credit for something others did is still reported, with claimed_credit true.
- If the document reports nothing a tracked official did about this incident, return an empty items list."""

KINDS_ORDER = ["w", "p", "m", "o", "f", "c", "h", "b"]


def _schema(official_ids: list[str]) -> dict:
    nullable_str = {"type": ["string", "null"]}
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["document_date", "items", "other_officials"],
        "properties": {
            "document_date": nullable_str,
            "items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": [
                        "official",
                        "kind",
                        "date",
                        "date_basis",
                        "summary",
                        "excerpt",
                        "claimed_credit",
                    ],
                    "properties": {
                        "official": {"type": "string", "enum": official_ids},
                        "kind": {"type": "string", "enum": KINDS_ORDER},
                        "date": nullable_str,
                        "date_basis": {"type": "string", "enum": ["stated", "relative", "unknown"]},
                        "summary": {"type": "string"},
                        "excerpt": {"type": "string"},
                        "claimed_credit": {"type": "boolean"},
                    },
                },
            },
            "other_officials": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["name", "role", "what"],
                    "properties": {
                        "name": {"type": "string"},
                        "role": {"type": "string"},
                        "what": {"type": "string"},
                    },
                },
            },
        },
    }


def build_request(case: dict, cfg: dict, doc: dict) -> dict:
    inc = case["incident"]
    kinds = "\n".join(f"  {k}: {case['kinds'][k]}" for k in KINDS_ORDER)
    officials = "\n".join(f"- {o['id']}: {o['name']}, {o['role']}" for o in case["officials"])
    system = (
        SYSTEM.format(kinds=kinds)
        + f"\n\nIncident: {inc['name']} ({inc.get('name_zh', '')}). {inc['facts']} Place: {inc['place']}. "
        f"Attacked {inc['attack']}, became public about {inc['public']}, died {inc['died']}."
        + f"\n\nTracked officials:\n{officials}"
    )
    user = (
        f"<document>\n<url>{doc['url']}</url>\n<source>{doc['source_name']}</source>\n"
        f"<fetched>{doc['fetched']}</fetched>\n<title>{doc['title']}</title>\n"
        f"<text>\n{doc['text']}\n</text>\n</document>\n\n"
        "List what the tracked officials did about this incident, as this document reports it."
    )
    return {
        "model": cfg["model"],
        "max_tokens": 16000,
        "system": system,
        "messages": [{"role": "user", "content": user}],
        "output_config": {
            "effort": cfg["effort"],
            "format": {"type": "json_schema", "schema": _schema([o["id"] for o in case["officials"]])},
        },
    }


def request_key(req: dict) -> str:
    return llm.request_key(req, PROMPT_VERSION)


def cached_call(req: dict, client=None, offline: bool = False) -> tuple[str, dict]:
    return llm.cached_call(req, PROMPT_VERSION, client, offline)


def candidate_id(c: dict) -> str:
    basis = "|".join([c["official"], c["kind"], c["source"], c["excerpt"]])
    return "cand-" + hashlib.sha1(basis.encode()).hexdigest()[:10]


def known_sources(case: dict) -> set[tuple[str, str, str]]:
    out = set()
    for r in case["records"]:
        for u in [r["source"], *r.get("also", [])]:
            out.add((r["official"], r["kind"], u))
    return out


def earlier_candidate_ids(date: str) -> set[str]:
    ids = set()
    for p in sorted(store.CANDIDATES.glob("*.json")):
        if p.stem < date:
            ids.update(c["id"] for c in store.load(p)["candidates"])
    return ids


def documents(manifest: dict, case: dict, max_chars: int):
    """Yield (doc, skip_reason). Only press items and articles from allowed sources are read."""
    keywords = case["incident"]["keywords"]
    names = {o["id"]: o["name"] for o in case["officials"]}
    for e in manifest["entries"]:
        if e["kind"] not in ("press-item", "article") or e.get("status") != 200:
            continue
        url = e.get("final_url") or e["url"]
        if not policy.allowed(url, case["source_policy"]):
            yield {"url": url}, "outside-source-policy"
            continue
        if policy.is_opinion(url):
            yield {"url": url}, "opinion-section"
            continue
        title, text = document_to_text(store.get_raw(e["sha256"]))
        if not mentions(f"{title}\n{text}", keywords):
            yield {"url": url}, "no-keyword-in-text"
            continue
        if len(text) > max_chars:
            yield {"url": url}, f"too-long ({len(text)} chars)"
            continue
        owner = names.get(e.get("official"), "")
        source_name = e.get("outlet") or f"{owner} official site ({policy.host(url)})"
        yield (
            {
                "url": url,
                "title": title,
                "text": text,
                "source_name": source_name.strip(),
                "lean": e.get("lean"),
                "fetched": e["fetched_at"][:10],
                "sha256": e["sha256"],
            },
            None,
        )


def run(date: str, client=None, offline: bool = False) -> dict:
    case, watch = store.load(store.CASE), store.load(store.WATCH)
    cfg = watch["extract"]
    manifest = store.load(store.RUNS / date / "manifest.json")
    known, earlier = known_sources(case), earlier_candidate_ids(date)
    candidates, skipped, others = [], [], []

    for doc, reason in documents(manifest, case, cfg["max_chars"]):
        if reason:
            skipped.append({"url": doc["url"], "reason": reason})
            continue
        key, result = cached_call(build_request(case, cfg, doc), client, offline)
        if result.get("output") is None:
            skipped.append({"url": doc["url"], "reason": f"model: {result.get('error')}", "llm": key})
            continue
        out = result["output"]
        for o in out["other_officials"]:
            others.append(o | {"source": doc["url"]})
        for it in out["items"]:
            c = {
                "official": it["official"],
                "kind": it["kind"],
                "date": it["date"] if _iso(it["date"]) else None,
                "date_basis": it["date_basis"],
                "summary": it["summary"],
                "excerpt": it["excerpt"],
                "excerpt_verified": contains_verbatim(doc["text"], it["excerpt"])
                or contains_verbatim(doc["title"], it["excerpt"]),
                "claimed_credit": it["claimed_credit"],
                "source": doc["url"],
                "source_name": doc["source_name"],
                "lean": doc["lean"],
                "raw_sha256": doc["sha256"],
                "llm": key,
            }
            c = {"id": candidate_id(c), **c, "found": date, "status": "new"}
            if (c["official"], c["kind"], c["source"]) in known:
                skipped.append(
                    {"url": doc["url"], "reason": f"already recorded: {c['official']} {c['kind']}"}
                )
            elif c["id"] in earlier:
                skipped.append({"url": doc["url"], "reason": f"candidate seen earlier: {c['id']}"})
            elif not any(x["id"] == c["id"] for x in candidates):
                candidates.append(c)

    result = {
        "date": date,
        "model": cfg["model"],
        "effort": cfg["effort"],
        "prompt_version": PROMPT_VERSION,
        "officials": [],  # proposed by hand drafts
        "candidates": sorted(candidates, key=lambda c: (c["official"], c["date"] or "", c["id"])),
        "other_officials": others,
        "skipped": sorted(skipped, key=lambda s: (s["url"], s["reason"])),
    }
    path = store.CANDIDATES / f"{date}.json"
    if path.exists():  # keep review decisions and hand-made drafts on a rerun of the same day
        before = store.load(path)
        prior = {c["id"]: c for c in before["candidates"]}
        ids = {c["id"] for c in result["candidates"]}
        result["candidates"] += [c for c in prior.values() if c.get("drafted_by") and c["id"] not in ids]
        result["officials"] = before.get("officials", [])
        for c in result["candidates"]:
            if c["id"] in prior and prior[c["id"]]["status"] != "new":
                c.update({k: prior[c["id"]][k] for k in ("status", "review") if k in prior[c["id"]]})
    store.save(path, result)
    return result


def _iso(s: str | None) -> bool:
    try:
        return bool(s) and Date.fromisoformat(s) is not None
    except ValueError:
        return False
