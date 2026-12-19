"""Verify: check each draft against its source before a person reviews it.

Two layers, both advisory. A person still promotes or rejects every candidate.

1. Automatic checks: plain code, no model. The quote is in the source word for word, the official's
   name appears in the source, the date is inside the possible window.
2. An independent model check. A different model from the one that drafted the claim reads only the
   source and the claim, never the drafter's reasoning, and answers four questions separately: is it
   the right person, did it happen as described, on that date, and is the kind right.

Results are cached like extraction, so a past day's verification is reproducible offline.
"""

from __future__ import annotations

import re
import unicodedata

from . import llm, policy, store
from .text import contains_verbatim, document_to_text

PROMPT_VERSION = "1"
VERDICTS = ["supported", "contradicted", "not_stated"]

SYSTEM = """You are a fact-checker for the Jacky Index, a public record of how elected officials responded \
when an Asian American was the victim of a serious violent attack. Another system drafted the claim below \
from the document. That system makes mistakes. Your job is to find them.

Use only the document. Never use what you remember about these people or events.

Answer each question on its own:
- person: Does the document say that this specific official did it? Not their office in general, not \
staff speaking for someone else unless the document attributes it to the official, not someone with a \
similar name, not a different official mentioned nearby.
- action: Does the document report that what the summary describes actually happened, as described? \
A promise is not an action taken. A demand is not an outcome. An official's own claim of credit for \
something others did is not support.
- date: Does the document support that it happened on the claimed date? The publication date is not the \
event date unless the text says it happened that day. Put the date the document gives in \
date_in_document, or null.
- kind: Is the kind right under the definitions below? If not, give the kind you would use.

For person, action and date: "supported" if the document says so, "contradicted" if it says otherwise, \
"not_stated" if it does not say. For each, copy a short passage from the document word for word as \
evidence, or an empty string if there is none. Evidence is checked automatically; paraphrases fail.

overall is "supported" only if person, action and date are all supported and the kind is right. \
List every problem in issues, one plain sentence each.

Kinds:
{kinds}"""

KINDS_ORDER = ["w", "p", "m", "o", "f", "c", "h", "b"]


def _schema() -> dict:
    check = {
        "type": "object",
        "additionalProperties": False,
        "required": ["verdict", "evidence"],
        "properties": {"verdict": {"type": "string", "enum": VERDICTS}, "evidence": {"type": "string"}},
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["person", "action", "date", "date_in_document", "kind", "overall", "issues"],
        "properties": {
            "person": check,
            "action": check,
            "date": check,
            "date_in_document": {"type": ["string", "null"]},
            "kind": {
                "type": "object",
                "additionalProperties": False,
                "required": ["agree", "suggested", "reason"],
                "properties": {
                    "agree": {"type": "boolean"},
                    "suggested": {"type": "string", "enum": KINDS_ORDER},
                    "reason": {"type": "string"},
                },
            },
            "overall": {"type": "string", "enum": ["supported", "problems", "unsupported"]},
            "issues": {"type": "array", "items": {"type": "string"}},
        },
    }


def config(watch: dict) -> dict:
    """The verifier must be a different model from the drafter, or the check is not independent."""
    cfg = watch["verify"]
    if cfg["model"] == watch["extract"]["model"]:
        raise ValueError("verify.model must differ from extract.model in data/watch.json")
    return cfg


def build_request(case: dict, cfg: dict, claim: dict, official: dict, doc: dict) -> dict:
    kinds = "\n".join(f"  {k}: {case['kinds'][k]}" for k in KINDS_ORDER)
    inc = case["incident"]
    user = (
        f"<incident>{inc['name']}: {inc['facts']} Attacked {inc['attack']}, died {inc['died']}.</incident>\n"
        f"<document>\n<url>{doc['url']}</url>\n<title>{doc['title']}</title>\n"
        f"<text>\n{doc['text']}\n</text>\n</document>\n\n"
        f"<claim>\n<official>{official['name']}, {official['role']}</official>\n"
        f"<kind>{claim['kind']}: {case['kinds'][claim['kind']]}</kind>\n"
        f"<date>{claim.get('date') or 'unknown'}</date>\n<summary>{claim['summary']}</summary>\n"
        f"<quote>{claim.get('excerpt') or ''}</quote>\n</claim>\n\n"
        "Check this claim against the document."
    )
    return {
        "model": cfg["model"],
        "max_tokens": 8000,
        "system": SYSTEM.format(kinds=kinds),
        "messages": [{"role": "user", "content": user}],
        "output_config": {"effort": cfg["effort"], "format": {"type": "json_schema", "schema": _schema()}},
    }


def _fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).casefold()


def auto_checks(claim: dict, official: dict, doc: dict, case: dict, latest: str | None) -> list[str]:
    """Plain-code checks. Returns problems; empty means all passed."""
    flags = []
    haystack = _fold(f"{doc['title']}\n{doc['text']}")
    if claim.get("excerpt") and not contains_verbatim(f"{doc['title']}\n{doc['text']}", claim["excerpt"]):
        flags.append("quote not found word for word in the source")
    surname = official["name"].split()[-1]
    # Whole words only: "Won" must not match "won't", nor "Lee" match "sleep"; "Won's" still counts.
    if not re.search(rf"(?<![\w'’]){re.escape(_fold(surname))}(?:['’]s)?(?![\w'’])", haystack):
        flags.append(f"the name {surname} does not appear in the source")
    d = claim.get("date")
    if not d:
        flags.append("no date")
    else:
        if d < case["incident"]["attack"]:
            flags.append(f"dated {d}, before the attack")
        if latest and d > latest:
            flags.append(f"dated {d}, after the source was fetched ({latest})")
    if not policy.own_account(doc["url"], policy.handles(official)):
        flags.append("the post is not from an account on record for the official")
    return flags


def model_check(
    case: dict, cfg: dict, claim: dict, official: dict, doc: dict, client=None, offline=False
) -> dict:
    key, result = llm.cached_call(
        build_request(case, cfg, claim, official, doc), PROMPT_VERSION, client, offline
    )
    out = {"model": cfg["model"], "served_model": result.get("served_model"), "llm": key}
    v = result.get("output")
    if v is None:
        return out | {"error": result.get("error", "no output")}
    for part in ("person", "action", "date"):
        ev = v[part]["evidence"]
        v[part]["evidence_verified"] = bool(ev) and contains_verbatim(f"{doc['title']}\n{doc['text']}", ev)
    return out | v


def verdict(flags: list[str], check: dict) -> tuple[str, list[str]]:
    """'pass' only when every automatic check and every model answer agrees with the claim."""
    problems = list(flags)
    if "error" in check:
        problems.append(f"model check failed: {check['error']}")
        return "check", problems
    for part in ("person", "action", "date"):
        if check[part]["verdict"] != "supported":
            problems.append(f"{part}: {check[part]['verdict'].replace('_', ' ')}")
        elif not check[part]["evidence_verified"]:
            problems.append(f"{part}: the checker's evidence is not in the source word for word")
    if check["overall"] != "supported" and not check["issues"]:
        problems.append(f"the checker's overall verdict is {check['overall']}")
    if not check["kind"]["agree"]:
        problems.append(f"kind: checker suggests {check['kind']['suggested']} ({check['kind']['reason']})")
    problems += [i for i in check["issues"] if i not in problems]
    return ("pass" if not problems else "check"), problems


def assess(case, watch, cfg, claim, official, doc, latest, client=None, offline=False) -> dict:
    """Both layers on one claim. Shared by the daily check and the weekly audit."""
    flags = auto_checks(claim, official, doc, case, latest)
    check = model_check(case, cfg, claim, official, doc, client, offline)
    result, problems = verdict(flags, check)
    if check.get("served_model") == watch["extract"]["model"]:
        problems.append("the fallback served the check with the drafting model; not independent")
        result = "check"
    return {"result": result, "problems": problems, "auto": flags, "model": check}


def doc_from_raw(url: str, sha: str) -> dict:
    title, text = document_to_text(store.get_raw(sha))
    return {"url": url, "title": title, "text": text}


def run(date: str, client=None, offline: bool = False) -> dict:
    """Verify the day's new candidates. Earlier verifications are kept."""
    case, watch = store.load(store.CASE), store.load(store.WATCH)
    cfg = config(watch)
    path = store.CANDIDATES / f"{date}.json"
    data = store.load(path)
    officials = {o["id"]: o for o in [*data.get("officials", []), *case["officials"]]}
    done = 0
    for c in data["candidates"]:
        if c["status"] != "new" or "verification" in c:
            continue
        doc = doc_from_raw(c["source"], c["raw_sha256"])
        o = officials[c["official"]]
        c["verification"] = assess(case, watch, cfg, c, o, doc, date, client, offline)
        done += 1
    store.save(path, data)
    return {"date": date, "verified": done}
