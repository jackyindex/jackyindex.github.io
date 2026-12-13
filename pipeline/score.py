"""The Jacky Index score. The only implementation: the page renders data/scores.json.

Constants live in the case file's `scoring` block, so the rules are data, versioned with the records.
"""

from __future__ import annotations

from datetime import date
from math import floor

from . import store


def round_half_up(x: float) -> int:
    return floor(x + 0.5)


def days(a: str, b: str) -> int:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def speed(d: int, table: list[dict]) -> float:
    for row in table:
        if row["max_days"] is None or d <= row["max_days"]:
            return row["factor"]
    raise ValueError("speed table has no open-ended row")


def counted(r: dict) -> bool:
    return r.get("status") == "verified" and bool(r.get("date"))


def responded(r: dict) -> bool:
    """A counted record that is a response to the case; harm is never a response."""
    return counted(r) and r.get("kind") != "h"


def compute(case: dict) -> dict:
    sc = case["scoring"]
    pub = case["incident"]["public"]
    tiers = case.get("tiers", {})
    by_official: dict[str, list[dict]] = {}
    for r in case["records"]:
        by_official.setdefault(r["official"], []).append(r)

    # First to raise it: the earliest verified public record about the incident, by anyone.
    earliest = min((r["date"] for r in case["records"] if responded(r)), default=None)

    records_out: dict[str, dict] = {}
    officials_out: dict[str, dict] = {}
    for o in case["officials"]:
        office = tiers.get(o.get("tier"), {}).get("factor", 1)
        all_recs = by_official.get(o["id"], [])
        ev = [r for r in all_recs if counted(r)]

        act_sum = pres_sum = 0.0
        acts = 0
        for r in ev:
            d = max(0, days(pub, r["date"]))
            f = speed(d, sc["speed"])
            row = {"day": d, "speed": f}
            base = sc["action_points"].get(r["kind"])
            if base is not None:
                pts = base * f * office
                act_sum += pts
                acts += 1
                row |= {"action_base": base, "office": office, "action": pts}
            if r["kind"] in sc["presence_kinds"]:
                pres = sc["presence_points"] * f
                pres_sum += pres
                row["presence"] = pres
            records_out[r["id"]] = row

        # Words: only the first public statement earns points; later ones are recorded at 0.
        statements = sorted((r for r in ev if r["kind"] == "w"), key=lambda r: r["date"])
        words = 0
        if statements:
            words = round_half_up(sc["words_points"] * records_out[statements[0]["id"]]["speed"])
            words = min(words, sc["caps"]["words"])
            for i, r in enumerate(statements):
                records_out[r["id"]]["words"] = words if i == 0 else 0
        pres = round_half_up(min(sc["caps"]["presence"], pres_sum))
        act = round_half_up(min(sc["caps"]["action"], act_sum))
        harm = sc["harm_points"] if any(r["kind"] == "h" for r in ev) else 0
        for r in ev:
            if r["kind"] == "h":
                records_out[r["id"]]["harm"] = sc["harm_points"]
        first = min((r["date"] for r in ev if responded(r)), default=None)
        first_bonus = sc["first_points"] if first is not None and first == earliest else 0
        officials_out[o["id"]] = {
            "total": max(0, min(sc["caps"]["total"], words + pres + act + harm + first_bonus)),
            "act": act,
            "pres": pres,
            "words": words,
            "harm": harm,
            "first_bonus": first_bonus,
            "acts": acts,
            "first": max(0, days(pub, first)) if first else None,
            "office": office,
            "any": bool(ev),
            "other": len(all_recs) > len(ev),
        }

    retrieved = [r["retrieved"] for r in case["records"] if counted(r) and r.get("retrieved")]
    return {
        "methodology_version": case["methodology_version"],
        "incident": case["incident"]["id"],
        "as_of": max(retrieved, default=None),
        "inputs_sha256": store.sha256(store.dumps(case)),
        "officials": officials_out,
        "records": records_out,
    }


def write() -> dict:
    out = compute(store.load(store.CASE))
    store.save(store.SCORES, out)
    return out


def is_current() -> bool:
    if not store.SCORES.exists():
        return False
    return store.load(store.SCORES) == compute(store.load(store.CASE))
