"""Model calls shared by extraction, verification and audit.

Every response is cached by the hash of its full request plus a prompt version, so any past run can be
reproduced offline, without calling the API.
"""

from __future__ import annotations

import json

from . import store

FALLBACK_BETA = "server-side-fallback-2026-07-01"


def request_key(req: dict, prompt_version: str) -> str:
    return store.sha256(
        json.dumps({"prompt_version": prompt_version, **req}, sort_keys=True, ensure_ascii=False)
    )


def call(req: dict, client=None) -> dict:
    """One structured-output call, with server-side fallback if the model declines."""
    import anthropic

    client = client or anthropic.Anthropic()
    resp = client.beta.messages.create(
        **req,
        betas=[FALLBACK_BETA],
        fallbacks="default",
        cache_control={"type": "ephemeral"},
    )
    out: dict = {
        "served_model": resp.model,
        "stop_reason": resp.stop_reason,
        "usage": {"input_tokens": resp.usage.input_tokens, "output_tokens": resp.usage.output_tokens},
    }
    if resp.stop_reason != "end_turn":
        return out | {"output": None, "error": resp.stop_reason or "no stop reason"}
    text = next((b.text for b in resp.content if b.type == "text"), "")
    try:
        return out | {"output": json.loads(text)}
    except json.JSONDecodeError as e:
        return out | {"output": None, "error": f"unreadable output: {e}"}


def cached_call(req: dict, prompt_version: str, client=None, offline: bool = False) -> tuple[str, dict]:
    key = request_key(req, prompt_version)
    path = store.LLM_CACHE / key[:2] / f"{key}.json"
    if path.exists():
        return key, store.load(path)
    if offline:
        raise LookupError(f"no cached model output for request {key}; run without --offline")
    result = {"key": key, "prompt_version": prompt_version, "model": req["model"]} | call(req, client)
    store.save(path, result)
    return key, result
