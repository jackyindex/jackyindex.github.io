"""The Jacky Index score. The only implementation: the page renders data/scores.json.

Constants live in the case file's `scoring` block, so the rules are data, versioned with the records.
"""

from __future__ import annotations

from datetime import date, timedelta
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


def legislature_for(office: str | None, sc: dict) -> tuple[str, dict] | tuple[None, None]:
    """The legislature (key, settings) with a session window that this office sits in, if any."""
    for key, leg in sc.get("legislative_window", {}).get("legislatures", {}).items():
        if office in leg["offices"]:
            return key, leg
    return None, None


def window_end(leg: dict, sc: dict) -> str:
    end = date.fromisoformat(leg["first_session_day"]) + timedelta(days=sc["legislative_window"]["days"])
    return end.isoformat()


def in_window(r: dict, office: str | None, sc: dict, pub: str) -> bool:
    """A legislator's bill, amendment or hearing inside its legislature's window (v0.5).

    A legislature out of session on day 0 can only act once it meets, so the step counts at full speed
    from day 0 (pre-filed bills included) through 14 days after the first session day. The record
    names its legislature in `legislative`; the official's office must sit in it.
    """
    key, leg = legislature_for(office, sc)
    if r.get("kind") != "f" or not r.get("date") or key is None or r.get("legislative") != key:
        return False
    return pub <= r["date"] <= window_end(leg, sc)


def counted(r: dict) -> bool:
    return r.get("status") == "verified" and bool(r.get("date"))


def responded(r: dict) -> bool:
    """A counted record that is a response to the case; harm is never a response."""
    return counted(r) and r.get("kind") != "h"


def last_run() -> str | None:
    """The latest daily run date: the day the pipeline last looked for responses."""
    if not store.RUNS.exists():
        return None
    return max((p.name for p in store.RUNS.glob("*") if (p / "manifest.json").exists()), default=None)


def powers_used(o: dict, ev: list[dict], case: dict) -> list[str]:
    """Which of the official's office powers their verified actions used, in checklist order."""
    listed = [p["id"] for p in case.get("powers", {}).get(o.get("office"), {}).get("powers", [])]
    actions = case["scoring"]["silence"]["cleared_by"]
    used = {p for r in ev if r["kind"] in actions for p in r.get("powers", [])}
    return [p for p in listed if p in used]


def deadline(case: dict) -> str:
    d = date.fromisoformat(case["incident"]["public"]) + timedelta(
        days=case["scoring"]["silence"]["after_days"]
    )
    return d.isoformat()


def no_action(o: dict, ev: list[dict], case: dict, day_now: int | None) -> tuple[int, int, str]:
    """The no-action deduction for one official: (applied, owed, status).

    Expected officials only. Owed when no verified action is dated on or before the deadline (day N);
    a later action lifts only part of it. Applied only after day N and only once a reviewer has
    recorded a search of the official's website, X account and news on or after the deadline, so a
    gap in our own collection is never scored as the official's silence.
    """
    sil = case["scoring"]["silence"]
    if not o["expected"]:
        return 0, 0, "not_expected"
    due = deadline(case)
    actions = [r for r in ev if r["kind"] in sil["cleared_by"]]
    office, pub = o.get("office"), case["incident"]["public"]
    if any(r["date"] <= due or in_window(r, office, case["scoring"], pub) for r in actions):
        return 0, 0, "acted"
    owed = sil["points"].get(o.get("tier"), 0)
    if actions:
        owed = -round_half_up(abs(owed) * sil["late_share"])
        late = "late_"
    else:
        late = ""
    if day_now is None or day_now < sil["after_days"]:
        return 0, owed, "pending"
    checked = any(c["official"] == o["id"] and c["date"] >= due for c in case.get("silence_checks", []))
    if not checked:
        return 0, owed, "awaiting_check"
    return owed, owed, late + "applied"


def floor_score(sc: dict) -> int:
    """The lowest reachable score: harm plus the largest no-action deduction. Never a chosen number."""
    return sc["harm_points"] + min(sc["silence"]["points"].values())


def adequate_bar(case: dict) -> int:
    """The score of the written minimum response, run through the same rules as everyone.

    The reference (METHODOLOGY.md, "Bands") is a statement, an appearance and one formal step, each on
    the last day of the first week, by an office with factor 1. The bar follows from the scoring rules;
    it is never set by looking at where officials land.
    """
    sc, ref = case["scoring"], case["scoring"]["bands"]["adequate"]
    f = speed(ref["day"], sc["speed"])
    words = min(sc["caps"]["words"], round_half_up(sc["words_points"] * f))
    pres = min(sc["caps"]["presence"], round_half_up(sc["presence_points"] * f))
    act = min(sc["caps"]["action"], round_half_up(sc["action_points"][ref["action"]] * f))
    return words + pres + act


def band(total: int, bar: int, o: dict, status: str, responded_any: bool, harm: int = 0) -> str:
    if total >= bar:
        return "adequate"
    if total > 0:
        return "minimal"
    # Responded, but the no-action deduction took the score to 0 or below: not "no response".
    if responded_any and not harm and status in ("applied", "late_applied"):
        return "no_action"
    # Silence is only a verdict once a reviewer has confirmed the search.
    if o["expected"] and not responded_any and status in ("pending", "awaiting_check"):
        return "unchecked"
    return "none"


def compute(case: dict, checked_through: str | None = None) -> dict:
    sc = case["scoring"]
    pub = case["incident"]["public"]
    tiers = case.get("tiers", {})
    by_official: dict[str, list[dict]] = {}
    for r in case["records"]:
        by_official.setdefault(r["official"], []).append(r)

    # First to raise it: the earliest verified public record about the incident, by anyone.
    earliest = min((r["date"] for r in case["records"] if responded(r)), default=None)

    retrieved = [r["retrieved"] for r in case["records"] if counted(r) and r.get("retrieved")]
    as_of = max([d for d in [*retrieved, checked_through] if d], default=None)
    day_now = max(0, days(pub, as_of)) if as_of else None

    bar = adequate_bar(case)
    lowest = floor_score(sc)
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
            window = in_window(r, o.get("office"), sc, pub)
            f = 1 if window else speed(d, sc["speed"])
            row = {"day": d, "speed": f} | ({"window": True} if window else {})
            base = sc["action_points"].get(r["kind"])
            if base is not None:
                pts = base * f * office
                act_sum += pts
                acts += 1
                row |= {"action_base": base, "office": office, "action": pts}
            if r["kind"] in sc["presence_kinds"]:
                pres = sc["presence_points"] * f * office
                pres_sum += pres
                row |= {"presence": pres, "office": office}
            records_out[r["id"]] = row

        # Words: only the first public statement earns points; later ones are recorded at 0.
        statements = sorted((r for r in ev if r["kind"] == "w"), key=lambda r: r["date"])
        words = 0
        if statements:
            words = round_half_up(sc["words_points"] * records_out[statements[0]["id"]]["speed"] * office)
            words = min(words, sc["caps"]["words"])
            for i, r in enumerate(statements):
                records_out[r["id"]] |= {"words": words if i == 0 else 0, "office": office}
        pres = round_half_up(min(sc["caps"]["presence"], pres_sum))
        act = round_half_up(min(sc["caps"]["action"], act_sum))
        harm = sc["harm_points"] if any(r["kind"] == "h" for r in ev) else 0
        for r in ev:
            if r["kind"] == "h":
                records_out[r["id"]]["harm"] = sc["harm_points"]
        first = min((r["date"] for r in ev if responded(r)), default=None)
        first_bonus = sc["first_points"] if first is not None and first == earliest else 0

        silence, owed, status = no_action(o, ev, case, day_now)
        listed = case.get("powers", {}).get(o.get("office"), {}).get("powers", [])
        _, leg = legislature_for(o.get("office"), sc)
        window = None
        if leg and as_of and as_of <= window_end(leg, sc):
            window = {"opens": leg["first_session_day"], "ends": window_end(leg, sc)}
        raw = words + pres + act + harm + first_bonus + silence
        total = max(lowest, min(sc["caps"]["total"], raw))
        officials_out[o["id"]] = {
            "total": total,
            "band": band(total, bar, o, status, any(responded(r) for r in ev), harm),
            "silence": silence,
            "silence_pending": owed if owed and not silence else 0,
            "silence_status": status,
            "powers_used": powers_used(o, ev, case),
            "powers_total": len(listed),
            "legislative_window": window,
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

    return {
        "methodology_version": case["methodology_version"],
        "incident": case["incident"]["id"],
        "as_of": as_of,
        "day": day_now,
        "adequate_bar": bar,
        "range": [lowest, sc["caps"]["total"]],
        "inputs_sha256": store.sha256(store.dumps(case)),
        "officials": officials_out,
        "records": records_out,
    }


def write() -> dict:
    out = compute(store.load(store.CASE), last_run())
    store.save(store.SCORES, out)
    return out


def is_current() -> bool:
    if not store.SCORES.exists():
        return False
    return store.load(store.SCORES) == compute(store.load(store.CASE), last_run())
