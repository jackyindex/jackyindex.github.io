import copy
import json
import shutil
from types import SimpleNamespace

import pytest

from pipeline import audit, collect, extract, policy, review, score, store, timeline, validate, verify
from pipeline.text import contains_verbatim, document_to_text, html_to_text, mentions

CASE = store.load(store.CASE)

# v0.1 totals were locked from the page's JavaScript implementation, which the Python port replaced.
# v0.2 adds +10 for the first official to raise the case: Zhuang, Dec 1 (47 -> 57).
# Sony Hall letter (Dec 11, day 11): lead Wilson formal step 15 x 0.5 = 8; co-signers words 10 x 0.5 = 5.
# v0.4 applies the office multiplier to words and showing up too (executives x0.5, prosecutors x0.75).
# No-action deductions start on day 14 and need a confirmed search, so these totals do not include them.
GOLDEN = {
    "zhuang": 57,
    "mamdani": 18,
    "gonzalez": 23,
    "meng": 21,
    "malliotakis": 24,
    "james": 1,  # presence 3.75 (Dec 5) + 2.5 (Dec 12) = 6, words 5, no action -10
    "menin": 24,
    "hochul": 8,
    "trump": 11,
    "jeffries": 8,
    "levine": 3,
    "williams": 3,
    "aoc": 8,
    "marte": 10,
    "wu": 2,
    "velazquez": 5,
    "sairitupac": 5,
    "reynoso": 3,
    "schumer": 3,
    "gillibrand": -5,
    "goldman": -5,
    "sutton": 5,
    "eichenstein": 3,
    "chang": 0,
    "mitaynes": -5,
    "wilson": 8,
    "chan": 11,
    "aviles": 0,  # words 5, no action -5
    **dict.fromkeys(
        [
            "osse",
            "abreu",
            "nantasha-williams",
            "ung",
            "linda-lee",
            "wong",
            "won",
            "louis",
            "epstein",
            "maloney",
            "hanif",
            "hankerson",
            "gutierrez",
            "chris-banks",
            "krishnan",
            "gennaro",
            "brewer",
            "restler",
            "brooks-powers",
            "nadler",
            "hoylman-sigal",
            "kristen-gonzalez",
            "bottcher",
            "liu",
            "grace-lee",
            "simone",
        ],
        5,
    ),
}


def test_scores_match_golden():
    totals = {k: v["total"] for k, v in score.compute(CASE)["officials"].items()}
    assert totals == GOLDEN


def test_scores_are_deterministic_and_current():
    assert store.dumps(score.compute(CASE)) == store.dumps(score.compute(copy.deepcopy(CASE)))
    assert score.is_current(), "run `python -m pipeline score`"


def test_rounding_is_half_up_like_the_methodology():
    assert score.round_half_up(7.5) == 8 and score.round_half_up(2.5) == 3 and score.round_half_up(2.49) == 2


def test_speed_table():
    t = CASE["scoring"]["speed"]
    assert [score.speed(d, t) for d in (0, 3, 4, 7, 8, 14, 15, 99)] == [
        1,
        1,
        0.75,
        0.75,
        0.5,
        0.5,
        0.25,
        0.25,
    ]


def _one(records, tier="legislator"):
    c = copy.deepcopy(CASE)
    c["officials"] = [c["officials"][0] | {"id": "x", "tier": tier}]
    c["records"] = [
        {
            "id": f"x-{i}",
            "official": "x",
            "status": "verified",
            "source": "https://x.com/a",
            "source_name": "a",
            "retrieved": "2026-12-12",
        }
        | r
        for i, r in enumerate(records)
    ]
    return score.compute(c)["officials"]["x"]


def test_action_speed_office_and_caps():
    s = _one([{"kind": "o", "date": "2026-12-01"}] * 4, tier="executive")  # 4 x 25 x 1 x 0.33 = 33
    assert s["act"] == 33
    s = _one([{"kind": "o", "date": "2026-12-01"}] * 4)  # 100, capped at 70
    assert s["act"] == 70
    s = _one([{"kind": "m", "date": "2026-12-05"}])  # day 5: 15 x .75 action, 10 x .75 presence
    assert (s["act"], s["pres"], s["words"]) == (11, 8, 0)


def test_claims_unverified_and_undated_are_not_scored():
    s = _one(
        [
            {"kind": "o", "date": "2026-12-01", "status": "claim"},
            {"kind": "o", "date": None},
            {"kind": "w", "date": "2026-12-01", "status": "unverified"},
        ]
    )
    assert s["total"] == 0 and s["other"] and not s["any"]


def test_first_to_raise_credit_and_ties():
    c = copy.deepcopy(CASE)
    out = score.compute(c)["officials"]
    assert [k for k, v in out.items() if v["first_bonus"]] == ["zhuang"]
    # a second official on the same earliest day shares the credit
    earliest = min(r["date"] for r in c["records"] if score.responded(r))
    c["records"].append(c["records"][0] | {"id": "tie-1", "official": "schumer", "date": earliest})
    out = score.compute(c)["officials"]
    assert out["zhuang"]["first_bonus"] == out["schumer"]["first_bonus"] == 10
    # an unverified earlier report does not take it away
    c["records"].append(
        c["records"][0] | {"id": "early-1", "official": "aoc", "date": "2026-11-26", "status": "unverified"}
    )
    assert score.compute(c)["officials"]["zhuang"]["first_bonus"] == 10


def test_total_is_capped_at_100():
    s = _one(
        [{"kind": "o", "date": "2026-12-01"}] * 3
        + [{"kind": "p", "date": "2026-12-01"}] * 2
        + [{"kind": "w", "date": "2026-12-01"}]
    )
    assert (s["act"], s["pres"], s["words"], s["first_bonus"], s["total"]) == (70, 20, 10, 10, 100)


def test_harm_can_take_the_total_below_zero():
    s = _one([{"kind": "w", "date": "2026-12-01"}, {"kind": "h", "date": "2026-12-02"}])
    assert s["total"] == 10 + 10 - 30  # words, raised first, harm


def _expected(records, tier="legislator", office="council_member", checked_through=None):
    c = copy.deepcopy(CASE)
    c["officials"] = [c["officials"][0] | {"id": "x", "tier": tier, "office": office, "expected": True}]
    c["records"] = [
        {
            "id": f"x-{i}",
            "official": "x",
            "status": "verified",
            "source": "https://x.com/a",
            "source_name": "a",
            "retrieved": "2026-12-01",
        }
        | r
        for i, r in enumerate(records)
    ]
    return score.compute(c, checked_through)["officials"]["x"]


def test_office_multiplier_applies_to_words_and_showing_up():
    s = _one([{"kind": "w", "date": "2026-12-01"}, {"kind": "p", "date": "2026-12-01"}], tier="executive")
    assert (s["words"], s["pres"]) == (3, 3)  # 10 x 0.33 = 3.3
    s = _one([{"kind": "w", "date": "2026-12-01"}, {"kind": "p", "date": "2026-12-01"}], tier="prosecutor")
    assert (s["words"], s["pres"]) == (5, 5)


def _checked(c, official="x", date="2026-12-14"):
    c.setdefault("silence_checks", []).append(
        {"official": official, "date": date, "by": "t", "searched": ["news", "website", "x"]}
    )


def _expected_checked(records, tier="legislator", office="council_member", checked_through=None, check=True):
    c = copy.deepcopy(CASE)
    c["officials"] = [c["officials"][0] | {"id": "x", "tier": tier, "office": office, "expected": True}]
    c["records"] = [
        {
            "id": f"x-{i}",
            "official": "x",
            "status": "verified",
            "source": "https://x.com/a",
            "source_name": "a",
            "retrieved": "2026-12-01",
        }
        | r
        for i, r in enumerate(records)
    ]
    if check:
        _checked(c)
    return score.compute(c, checked_through)["officials"]["x"]


def test_no_action_waits_for_day_14_and_a_confirmed_search():
    words_only = [{"kind": "w", "date": "2026-12-01"}]
    kw = {"tier": "executive", "office": "mayor"}
    s = _expected_checked(words_only, checked_through="2026-12-13", **kw)
    assert (s["silence"], s["silence_pending"], s["silence_status"]) == (0, -15, "pending")
    # day 14 but nobody has confirmed the search: not applied
    s = _expected_checked(words_only, checked_through="2026-12-14", check=False, **kw)
    assert (s["silence"], s["silence_status"]) == (0, "awaiting_check")
    # a search recorded before the deadline does not count
    c = copy.deepcopy(CASE)
    c["silence_checks"] = []
    _checked(c, "gillibrand", "2026-12-13")
    assert score.compute(c, "2026-12-20")["officials"]["gillibrand"]["silence"] == 0
    # day 14 and confirmed: words 10 x 1 x 0.33 = 3.3 -> 3, raised first 10, no action -15
    s = _expected_checked(words_only, checked_through="2026-12-14", **kw)
    assert (s["silence"], s["total"]) == (-15, 3 + 10 - 15)


def test_no_action_scales_with_office():
    for tier, office, pts in [
        ("executive", "mayor", -15),
        ("prosecutor", "district_attorney", -10),
        ("legislator", "council_member", -5),
    ]:
        assert _expected_checked([], tier, office, "2026-12-14")["total"] == pts


def test_late_action_lifts_only_half_and_promises_lift_nothing():
    on_time = _expected_checked([{"kind": "f", "date": "2026-12-14"}], checked_through="2026-12-20")
    assert on_time["silence"] == 0
    late = _expected_checked([{"kind": "f", "date": "2026-12-15"}], "executive", "mayor", "2026-12-20")
    assert (late["silence"], late["silence_status"]) == (-8, "late_applied")  # half of 15, rounded half up
    promise = _expected_checked([{"kind": "c", "date": "2026-12-10"}], checked_through="2026-12-20")
    assert promise["silence"] == -5


def test_legislative_window_counts_a_bill_at_full_speed_and_clears_silence():
    # NY session opens 2027-01-06; the window runs from day 0 (pre-filed bills count) to 2027-01-20.
    bill = {"kind": "f", "legislative": "ny_state_legislature"}
    sen = {"office": "state_senator"}
    inside = _expected_checked([bill | {"date": "2027-01-08"}], checked_through="2027-01-08", **sen)
    # formal step 15 x 1 (window) x 1 (legislator) = 15; no deduction at all
    assert (inside["act"], inside["silence"], inside["silence_status"]) == (15, 0, "acted")
    prefiled = _expected_checked([bill | {"date": "2026-12-28"}], checked_through="2026-12-28", **sen)
    assert (prefiled["act"], prefiled["silence_status"]) == (15, "acted")
    after = _expected_checked([bill | {"date": "2027-01-21"}], checked_through="2027-01-21", **sen)
    # outside the window: normal late speed 15 x 0.25 = 3.75 -> 4, and only half the deduction lifts
    assert (after["act"], after["silence"], after["silence_status"]) == (4, -3, "late_applied")
    plain = _expected_checked([{"kind": "f", "date": "2027-01-08"}], checked_through="2027-01-08", **sen)
    assert plain["act"] == 4  # a step not marked legislative gets no window
    council = _expected_checked([bill | {"date": "2027-01-08"}], checked_through="2027-01-08")
    assert council["act"] == 4  # a council member does not sit in the state legislature
    statement = _expected_checked([bill | {"kind": "c", "date": "2027-01-08"}], "legislator", **sen)
    assert statement["act"] == 1  # only a formal step gets the window: 5 x 0.25 = 1.25 -> 1


def test_window_note_and_no_action_band():
    out = score.compute(CASE, "2026-12-15")["officials"]
    assert out["sutton"]["legislative_window"] == {"opens": "2027-01-06", "ends": "2027-01-20"}
    assert out["gillibrand"]["legislative_window"] is None  # Congress was in session
    # Aviles posted (words 5) but took no action: 5 - 5 = 0 reads "no action", not "no response"
    assert (out["aviles"]["total"], out["aviles"]["band"]) == (0, "no_action")
    assert out["gillibrand"]["band"] == "none"
    # v0.6: Fox says Chan "represents the victim's district"; read strictly, he is expected
    assert (out["chan"]["silence_status"], out["chan"]["silence_pending"]) == ("awaiting_check", -5)


def test_validate_checks_legislative_records(data):
    case = store.load(store.CASE)
    r = next(x for x in case["records"] if x["official"] == "mamdani")
    case["records"].append(r | {"id": "zz-4", "kind": "w", "legislative": "nowhere"})
    case["records"].append(r | {"id": "zz-5", "kind": "f", "legislative": "ny_state_legislature"})
    store.save(store.CASE, case)
    errs = " | ".join(validate.check())
    assert "unknown legislature" in errs and "only a formal step" in errs
    assert "mamdani (mayor) does not sit in ny_state_legislature" in errs


def test_hand_computed_totals():
    # Worked by hand from the records, not copied from the code's output.
    out = score.compute(CASE)["officials"]
    # Mamdani, executive x0.33. Words day 2: 10 x 1 x .33 = 3.3 -> 3. Showed up: visit day 4
    # 10 x .75 x .33 = 2.475, roundtable day 9 10 x .5 x .33 = 1.65 -> 4.125 -> 4. Actions: visas day 6
    # 15 x .75 x .33 = 3.7125, NYPD day 8 25 x .5 x .33 = 4.125, roundtable 15 x .5 x .33 = 2.475,
    # promise 5 x .5 x .33 = 0.825 -> 11.1375 -> 11.
    assert out["mamdani"]["total"] == 3 + 4 + 11 == 18
    # Gonzalez, prosecutor x0.5. Words day 4: 10 x .75 x .5 = 3.75 -> 4. Charges day 4 and day 7:
    # 2 x 25 x .75 x .5 = 18.75 -> 19.
    assert out["gonzalez"]["total"] == 4 + 19 == 23
    # Zhuang, legislator x1, raised first (day 0). Words 10. March day 5: action 15 x .75 = 11.25,
    # showed up 7.5; town hall day 9: action 7.5, showed up 5; NAN event day 12 showed up 5 -> 17.5 -> 18.
    assert out["zhuang"]["total"] == 10 + 18 + 19 + 10 == 57


def test_officials_not_expected_are_never_penalized_for_silence():
    c = copy.deepcopy(CASE)
    out = score.compute(c, "2026-12-30")["officials"]
    for o in c["officials"]:
        if not o["expected"]:
            assert out[o["id"]]["silence"] == 0 and out[o["id"]]["silence_pending"] == 0


def test_powers_checklist():
    s = _expected(
        [
            {"kind": "o", "date": "2026-12-01", "powers": ["police"]},
            {"kind": "m", "date": "2026-12-02", "powers": ["convene", "police"]},
            {"kind": "w", "date": "2026-12-02", "powers": ["funding"]},  # words never use a power
        ],
        tier="executive",
        office="mayor",
    )
    assert s["powers_used"] == ["police", "convene"] and s["powers_total"] == 6


def test_every_expected_official_has_a_powers_checklist():
    for o in CASE["officials"]:
        if o["expected"]:
            assert CASE["powers"][o["office"]]["powers"], o["id"]


def test_harm_never_earns_raised_first():
    c = copy.deepcopy(CASE)
    c["records"].append(
        c["records"][0] | {"id": "harm-1", "official": "aoc", "kind": "h", "date": "2026-11-26"}
    )
    out = score.compute(c)
    assert out["officials"]["aoc"]["first_bonus"] == 0
    assert out["officials"]["zhuang"]["first_bonus"] == 10
    assert out["records"]["harm-1"]["harm"] == -30


def test_only_the_first_statement_earns_words():
    c = copy.deepcopy(CASE)
    c["officials"] = [c["officials"][0] | {"id": "x", "tier": "legislator"}]
    base = {
        "official": "x",
        "kind": "w",
        "status": "verified",
        "source": "https://x.com/a",
        "source_name": "a",
    }
    c["records"] = [base | {"id": "x-2", "date": "2026-12-09"}, base | {"id": "x-1", "date": "2026-12-02"}]
    out = score.compute(c)
    assert out["officials"]["x"]["words"] == 10
    assert (out["records"]["x-1"]["words"], out["records"]["x-2"]["words"]) == (10, 0)


def test_source_policy():
    pol = CASE["source_policy"]
    assert policy.allowed("https://www.foxnews.com/us/x", pol)
    assert policy.allowed("https://www.nytimes.com/2026/12/01/nyregion/x.html", pol)
    assert policy.allowed("https://council.nyc.gov/press/2026/12/09/3419/", pol)
    assert policy.allowed("https://www.governor.ny.gov/news/x", pol)  # .gov suffix
    assert not policy.allowed("https://en.wikipedia.org/wiki/X", pol)
    assert not policy.allowed("https://notfoxnews.com/x", pol)
    assert not policy.allowed("javascript:alert(1)", pol)
    assert policy.is_opinion("https://www.singtaousa.com/2026/12/12/opinion/dozens-of-cities/")
    assert not policy.is_opinion("https://nypost.com/2026/12/12/us-news/opinionated-crowd/")


def test_text_helpers():
    title, text = html_to_text(
        b"<html><title>T</title><nav>menu</nav><article><p>Jie Cai \xe2\x80\x9cJacky\xe2\x80\x9d "
        b"Liang</p><script>x</script></article></html>"
    )
    assert title == "T" and text == 'Jie Cai "Jacky" Liang'
    assert mentions("Rally for 梁杰财 in Sunset Park", CASE["incident"]["keywords"])
    assert mentions("LIANG JIE CAI", CASE["incident"]["keywords"])
    assert not mentions("Jacky Chan", CASE["incident"]["keywords"])
    assert contains_verbatim("He said “justice  for\nJacky” today", '"justice for Jacky"')


def test_pdf_text_is_extracted():
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

    w = PdfWriter()
    page = w.add_blank_page(612, 792)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): w._add_object(font)})}
    )
    content = DecodedStreamObject()
    content.set_data(b"BT /F1 12 Tf 72 720 Td (Letter about Jacky Liang) Tj ET")
    page[NameObject("/Contents")] = w._add_object(content)
    w.add_metadata({"/Title": "Letter to Sony Hall"})
    buf = __import__("io").BytesIO()
    w.write(buf)
    title, text = document_to_text(buf.getvalue())
    assert title == "Letter to Sony Hall" and "Jacky Liang" in text
    assert document_to_text(b"<html><title>T</title><body><p>x</p></body></html>") == ("T", "x")


def test_feed_parsing_rss_and_atom():
    rss = (
        b"<rss><channel><item><title>Vigil for Jacky Liang</title><link>https://nypost.com/a/</link>"
        b"<description>d</description><pubDate>Tue, 01 Dec 2026</pubDate></item></channel></rss>"
    )
    atom = (
        b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>t</title>'
        b'<link href="https://abc7ny.com/b"/><summary>s</summary></entry></feed>'
    )
    assert collect.feed_items(rss)[0]["link"] == "https://nypost.com/a/"
    many = (
        b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>t</title>'
        b'<link rel="replies" href="https://abc7ny.com/b#comments"/><link href="https://abc7ny.com/b"/>'
        b'<link rel="enclosure" href="https://abc7ny.com/b.jpg"/></entry></feed>'
    )
    assert collect.feed_items(many)[0]["link"] == "https://abc7ny.com/b"
    assert collect.feed_items(atom)[0] == {
        "title": "t",
        "link": "https://abc7ny.com/b",
        "summary": "s",
        "published": "",
    }


def test_matching_links_same_site_only():
    html = (
        b'<a href="/press/2026/statement-on-jacky-liang">Statement</a>'
        b'<a href="https://other.com/jacky-liang">Elsewhere</a><a href="/press/budget">Budget</a>'
    )
    links = collect.matching_links(html, "https://council.nyc.gov/press/", CASE["incident"]["keywords"])
    assert links == ["https://council.nyc.gov/press/2026/statement-on-jacky-liang"]


# ---- extraction, review and validation against an isolated copy of data/ ----

ARTICLE = (
    b"<html><title>Rally</title><article><p>Council Member Susan Zhuang led a vigil for Jacky Liang "
    b"on Dec. 14.</p><p>\xe2\x80\x9cWe will not be silent,\xe2\x80\x9d Zhuang said.</p></article></html>"
)


@pytest.fixture
def data(tmp_path, monkeypatch):
    d = tmp_path / "data"
    shutil.copytree(
        store.DATA, d, ignore=shutil.ignore_patterns("raw", "runs", "candidates", "llm-cache", "audits")
    )
    for name, sub in [
        ("DATA", ""),
        ("CASE", "jacky-liang.json"),
        ("TIMELINE", "timeline.json"),
        ("WATCH", "watch.json"),
        ("SCORES", "scores.json"),
        ("RAW", "raw"),
        ("RUNS", "runs"),
        ("SAVED", "sources/manifest.json"),
        ("CANDIDATES", "candidates"),
        ("LLM_CACHE", "llm-cache"),
        ("AUDITS", "audits"),
    ]:
        monkeypatch.setattr(store, name, d / sub if sub else d)
    monkeypatch.setattr(store, "ROOT", tmp_path)
    shutil.copytree(store.__file__.rsplit("/pipeline/", 1)[0] + "/img", tmp_path / "img")
    sha = store.put_raw(ARTICLE)
    entry = {
        "url": "https://nypost.com/2026/12/15/vigil/",
        "kind": "article",
        "status": 200,
        "sha256": sha,
        "outlet": "New York Post",
        "lean": "right",
        "fetched_at": "2026-12-15T13:00:00+00:00",
    }
    manifest = {"date": "2026-12-15", "keywords": [], "entries": [entry]}
    store.save(store.RUNS / "2026-12-15" / "manifest.json", manifest)
    return d


def _check(verdict="supported", evidence="led a vigil for Jacky Liang", agree=True):
    part = {"verdict": verdict, "evidence": evidence}
    return {
        "person": part,
        "action": part,
        "date": part,
        "date_in_document": "2026-12-14",
        "kind": {"agree": agree, "suggested": "m", "reason": "led it"},
        "overall": "supported" if verdict == "supported" and agree else "problems",
        "issues": [],
    }


class FakeClient:
    """Drafter (Opus) returns items; checker (Sonnet) returns the given verdict."""

    def __init__(self, items, check=None, served=None):
        self.calls = 0
        self.items = items
        self.check = check or _check()
        self.served = served
        self.models = []
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self.create))

    def create(self, **req):
        self.calls += 1
        self.models.append(req["model"])
        assert req["fallbacks"] == "default"
        if req["model"] == "claude-opus-5-5":
            body = {"document_date": "2026-12-15", "items": self.items, "other_officials": []}
        else:
            assert req["model"] == "claude-sonnet-5-5"
            assert "items" not in req["messages"][0]["content"]  # the checker never sees the drafter's output
            body = self.check
        return SimpleNamespace(
            model=self.served or req["model"],
            stop_reason="end_turn",
            usage=SimpleNamespace(input_tokens=1, output_tokens=1),
            content=[SimpleNamespace(type="text", text=json.dumps(body))],
        )


ITEMS = [
    {
        "official": "zhuang",
        "kind": "m",
        "date": "2026-12-14",
        "date_basis": "stated",
        "summary": "Led a vigil for Jacky Liang.",
        "excerpt": "led a vigil for Jacky Liang on Dec. 14",
        "claimed_credit": False,
    },
    {
        "official": "zhuang",
        "kind": "w",
        "date": "2026-12-14",
        "date_basis": "relative",
        "summary": "Said the community would not be silent.",
        "excerpt": "We will never be silent",
        "claimed_credit": False,
    },
]


def test_extract_is_cached_and_reproducible(data):
    client = FakeClient(ITEMS)
    first = extract.run("2026-12-15", client=client)
    assert client.calls == 1
    again = extract.run("2026-12-15", offline=True)  # no client, no network: served from the cache
    assert store.dumps(first) == store.dumps(again)
    by_kind = {c["kind"]: c for c in first["candidates"]}
    assert by_kind["m"]["excerpt_verified"] is True
    assert by_kind["w"]["excerpt_verified"] is False  # paraphrase is caught


def test_offline_without_cache_fails_loudly(data):
    with pytest.raises(LookupError):
        extract.run("2026-12-15", offline=True)


def test_promote_and_reject_flow(data):
    client = FakeClient(ITEMS)
    extract.run("2026-12-15", client=client)
    cands = {c["kind"]: c["id"] for c in review.pending()}
    with pytest.raises(ValueError, match="not verified yet"):
        review.promote(cands["m"], "Reviewer A")
    verify.run("2026-12-15", client=client)
    with pytest.raises(ValueError, match="excerpt"):
        review.promote(cands["w"], "Reviewer A")
    with pytest.raises(ValueError, match="does not sit in ny_state_legislature"):
        review.promote(cands["m"], "Reviewer A", legislative="ny_state_legislature")
    rec = review.promote(cands["m"], "Reviewer A")
    assert "Checks passed." in rec["review_note"]
    top = max(int(r["id"].rsplit("-", 1)[1]) for r in CASE["records"] if r["official"] == "zhuang")
    assert rec["status"] == "verified" and rec["id"] == f"zhuang-{top + 1}"
    review.reject(cands["w"], "Reviewer A", "quote not in article")
    assert review.pending() == []
    assert any("stale" in e for e in validate.check())  # promotion without rescoring is caught
    score.write()
    assert validate.check() == []
    assert score.compute(store.load(store.CASE))["officials"]["zhuang"]["total"] > GOLDEN["zhuang"] - 1


def test_validate_catches_bad_records(data):
    case = store.load(store.CASE)
    case["records"].append(case["records"][0] | {"source": "https://en.wikipedia.org/wiki/X"})
    case["records"].append(case["records"][1] | {"id": "zz-1", "date": "2026-11-01"})
    store.save(store.CASE, case)
    errs = " | ".join(validate.check())
    assert "duplicate id" in errs and "outside policy" in errs and "before the attack" in errs


def test_validate_checks_opinion_x_accounts_and_official_ids(data):
    case = store.load(store.CASE)
    r = case["records"][0]
    case["records"].append(r | {"id": "zz-2", "source": "https://nypost.com/2026/12/05/opinion/a/"})
    case["records"].append(r | {"id": "zz-3", "source": "https://x.com/someone_else/status/1"})
    case["officials"].append(case["officials"][0])
    store.save(store.CASE, case)
    errs = " | ".join(validate.check())
    assert (
        "opinion piece" in errs
        and "not from" in errs
        and f"official {case['officials'][0]['id']}: duplicate id" in errs
    )
    assert policy.own_account("https://x.com/BKBPReynoso/status/1", ["AntonioReynoso", "bkbpreynoso"])
    assert not policy.own_account("https://x.com/someone/status/1", [])
    assert policy.own_account("https://council.nyc.gov/press/", [])


def test_missing_or_altered_evidence_fails_clearly(data):
    with pytest.raises(store.MissingEvidence, match="private evidence repository"):
        store.get_raw("0" * 64)
    digest = store.put_raw(b"page")
    path = store.RAW / digest[:2] / f"{digest}.gz"
    path.write_bytes(__import__("gzip").compress(b"edited page"))
    with pytest.raises(ValueError, match="does not match"):
        store.get_raw(digest)


def test_verifier_must_be_a_different_model(data):
    w = store.load(store.WATCH)
    w["verify"]["model"] = w["extract"]["model"]
    with pytest.raises(ValueError, match="differ"):
        verify.config(w)


def test_auto_checks_catch_wrong_name_quote_and_date():
    o = {"name": "Susan Zhuang", "x": "CMSusanZhuang"}
    doc = {
        "url": "https://nypost.com/a/",
        "title": "Rally",
        "text": "Council Member Susan Zhuang led a vigil.",
    }
    ok = {"excerpt": "led a vigil", "date": "2026-12-05"}
    assert verify.auto_checks(ok, o, doc, CASE, "2026-12-12") == []
    flags = verify.auto_checks(
        {"excerpt": "led a march", "date": "2026-12-20"}, {"name": "Grace Meng"}, doc, CASE, "2026-12-12"
    )
    assert len(flags) == 3  # quote, name, date after fetch
    assert verify.auto_checks(
        ok, {"name": "Nydia Velázquez"}, doc | {"text": "Rep. Velazquez spoke"}, CASE, None
    ) == ["quote not found word for word in the source"]  # accents are folded when matching names


def test_flagged_drafts_need_a_written_override(data):
    client = FakeClient(ITEMS, check=_check(verdict="not_stated", evidence=""))
    extract.run("2026-12-15", client=client)
    verify.run("2026-12-15", client=client)
    m = next(c for c in review.pending() if c["kind"] == "m")
    v = m["verification"]
    assert v["result"] == "check" and any(p.startswith("person: not stated") for p in v["problems"])
    assert review.pending()[0]["verification"]["result"] == "check"  # flagged drafts are listed first
    with pytest.raises(ValueError, match="flagged"):
        review.promote(m["id"], "Reviewer A")
    rec = review.promote(m["id"], "Reviewer A", override="Read the article; the vigil is in paragraph 1.")
    assert "Checks overridden: Read the article" in rec["review_note"]


def test_checker_evidence_must_be_verbatim_and_fallback_to_drafter_is_flagged(data):
    client = FakeClient(ITEMS, check=_check(evidence="a sentence the article never says"))
    extract.run("2026-12-15", client=client)
    verify.run("2026-12-15", client=client)
    m = next(c for c in review.pending() if c["kind"] == "m")
    assert any("not in the source word for word" in p for p in m["verification"]["problems"])
    assert client.models.count("claude-sonnet-5-5") == 2 and client.models.count("claude-opus-5-5") == 1


def test_fallback_to_the_drafting_model_is_not_independent(data):
    extract.run("2026-12-15", client=FakeClient(ITEMS))
    verify.run("2026-12-15", client=FakeClient(ITEMS, served="claude-opus-5-5"))
    m = next(c for c in review.pending() if c["kind"] == "m")
    assert m["verification"]["result"] == "check"
    assert any("not independent" in p for p in m["verification"]["problems"])


class FakeFetcher:
    def __init__(self, body):
        self.body, self.urls = body, []

    def get(self, url, keep=False):
        self.urls.append(url)
        return {"url": url, "status": 200, "sha256": store.put_raw(self.body), "_body": self.body}


def test_weekly_audit_rechecks_records_and_lists_silent_officials(data):
    case = store.load(store.CASE)
    case["records"] = [r for r in case["records"] if r["official"] == "gonzalez"]
    next(o for o in case["officials"] if o["id"] == "mitaynes")["x"] = None
    store.save(store.CASE, case)
    body = store.get_raw(store.load(store.RUNS / "2026-12-15" / "manifest.json")["entries"][0]["sha256"])
    fetcher = FakeFetcher(body)
    rep = audit.run("2026-12-15", client=FakeClient([]), fetcher=fetcher)
    by_id = {r["record"]: r for r in rep["records"]}
    assert by_id["gonzalez-3"]["result"] == "manual"  # an X post: a person opens it
    web = [r for r in rep["records"] if r["result"] != "manual"]
    assert web and all(r["result"] == "check" for r in web)  # the article is about Zhuang, not Gonzalez
    assert all(any("Gonzalez does not appear" in p for p in r["problems"]) for r in web)
    silent = {s["official"]: s for s in rep["silent_officials"]}
    assert "gillibrand" in silent and "gonzalez" not in silent
    assert "the watched press page was not read successfully this week" in silent["gillibrand"]["problems"]
    assert "no X account on record; search X by hand" in silent["mitaynes"]["problems"]
    assert (store.AUDITS / "2026-12-15.json").exists()


def test_surnames_match_whole_words_only():
    doc = {"url": "https://nypost.com/a/", "title": "", "text": "Everyone won't sleep; the change is young."}
    for name in ["Julie Won", "Linda Lee", "Sandra Ung", "Stephen T. Chan"]:
        flags = verify.auto_checks({"date": "2026-12-05"}, {"name": name}, doc, CASE, None)
        assert any("does not appear" in f for f in flags), name
    said = doc | {"text": "Council Member Won’s statement, and Lee said so."}
    for name in ["Julie Won", "Linda Lee"]:
        assert verify.auto_checks({"date": "2026-12-05"}, {"name": name}, said, CASE, None) == [], name


def test_overall_verdict_counts_even_without_issues():
    check = _check() | {"overall": "unsupported"}
    for part in ("person", "action", "date"):
        check[part] = check[part] | {"evidence_verified": True}
    result, problems = verify.verdict([], check)
    assert result == "check" and "overall verdict is unsupported" in problems[0]


def test_unexpected_model_stops_are_recorded_not_fatal():
    def resp(stop, text):
        return SimpleNamespace(
            model="m",
            stop_reason=stop,
            usage=SimpleNamespace(input_tokens=1, output_tokens=1),
            content=[SimpleNamespace(type="text", text=text)],
        )

    for stop, text, err in [
        ("pause_turn", "{}", "pause_turn"),
        ("end_turn", "not json", "unreadable output"),
    ]:
        client = SimpleNamespace(
            beta=SimpleNamespace(
                messages=SimpleNamespace(create=lambda stop=stop, text=text, **r: resp(stop, text))
            )
        )
        out = __import__("pipeline.llm", fromlist=["call"]).call({"model": "m"}, client)
        assert out["output"] is None and out["error"].startswith(err)


def test_promote_rejects_bad_overrides_before_writing(data):
    client = FakeClient(ITEMS)
    extract.run("2026-12-15", client=client)
    verify.run("2026-12-15", client=client)
    m = next(c for c in review.pending() if c["kind"] == "m")
    before = store.CASE.read_bytes()
    for kw, msg in [
        ({"kind": "zz"}, "unknown kind"),
        ({"date": "12/14/2026"}, "bad date"),
        ({"date": "2026-12-30"}, "outside"),
    ]:
        with pytest.raises(ValueError, match=msg):
            review.promote(m["id"], "Reviewer A", **kw)
    assert store.CASE.read_bytes() == before


def test_audit_fetches_each_source_once(data):
    case = store.load(store.CASE)
    case["records"] = [r for r in case["records"] if r["source"].endswith("lettertosonyhall.docx.pdf")]
    store.save(store.CASE, case)
    fetcher = FakeFetcher(ARTICLE)
    audit.run("2026-12-15", client=FakeClient([]), fetcher=fetcher)
    assert len(case["records"]) == 31 and len(fetcher.urls) == 1


def test_floor_is_the_lowest_reachable_score():
    sc = CASE["scoring"]
    assert score.floor_score(sc) == -30 - 15 == -45
    harmful_silent = _expected_checked(
        [{"kind": "h", "date": "2026-12-20"}], "executive", "mayor", "2026-12-20"
    )
    assert harmful_silent["total"] == -45


def test_adequate_bar_comes_from_the_written_definition():
    # Statement, appearance and formal step, each on day 7 (x0.75), office factor 1:
    # words 7.5 -> 8, showed up 7.5 -> 8, formal step 11.25 -> 11.
    assert score.adequate_bar(CASE) == 8 + 8 + 11 == 27
    legislator = _one(
        [
            {"kind": "w", "date": "2026-12-07"},
            {"kind": "p", "date": "2026-12-07"},
            {"kind": "f", "date": "2026-12-07"},
        ]
    )
    assert legislator["total"] - legislator["first_bonus"] == 27 and legislator["band"] == "adequate"


def test_silence_is_not_a_band_until_the_search_is_confirmed():
    unchecked = _expected_checked([], "executive", "mayor", "2026-12-20", check=False)
    assert (unchecked["total"], unchecked["band"]) == (0, "unchecked")
    checked = _expected_checked([], "executive", "mayor", "2026-12-20")
    assert (checked["total"], checked["band"]) == (-15, "none")


def test_timeline_rules(data):
    tl = store.load(store.TIMELINE)
    base = next(e for e in tl["events"] if e["id"] == "ev-vigil")
    en = base["sources"][0]

    def src(**kw):
        return [en | kw]

    tl["events"] += [
        base | {"id": "t-1", "category": "gossip"},
        base | {"id": "t-2", "status": "verified"},  # no reviewer
        base | {"id": "t-3", "date": "2026-11-01"},  # before the attack, not background
        base
        | {"id": "t-5", "sources": src(url="https://x.com/someone/status/1")},  # not the actor's own account
        base | {"id": "t-6", "sources": src(url="https://example.com/blog")},
        base | {"id": "t-7", "sources": src(lang="zh")},  # Chinese with no translation
        base | {"id": "t-9", "sources": []},
        base | {"id": "t-12", "sources": src(excerpt="  ")},  # empty after stripping
        base | {"id": "t-13", "reviewer": ""},
    ]
    store.save(store.TIMELINE, tl)
    errs = " | ".join(validate.check())
    assert "t-1: unknown category gossip" in errs
    assert "t-2: verified, so needs the reviewer's name" in errs
    assert "t-3: dated before the attack" in errs
    assert "t-5: X post is not from the actor's own account" in errs
    assert "t-6: source outside policy" in errs
    assert "t-7: Chinese excerpt needs an English translation" in errs
    assert "t-9: needs at least one source" in errs
    assert "event t-12:" in errs and "at least 1 character" in errs
    assert "event t-13:" in errs
    assert "ev-vigil" not in errs


def test_timeline_accepts_an_actors_own_site():
    case = store.load(store.CASE)
    tl = store.load(store.TIMELINE)
    nan = next(a for a in tl["actors"] if a["id"] == "national-action-network")
    actor = timeline.Actor.model_validate(nan)
    assert timeline._own("https://nationalactionnetwork.net/news/jacky", actor)
    assert not timeline._own("https://example.org/jacky", actor)
    assert timeline.check(case) == []


def test_official_x_post_is_not_a_source_for_another_actor(data):
    tl = store.load(store.TIMELINE)
    case = store.load(store.CASE)
    official = next(o for o in case["officials"] if o.get("x"))
    base = next(e for e in tl["events"] if e["id"] == "ev-nan")
    url = f"https://x.com/{official['x']}/status/1"
    tl["events"].append(base | {"id": "t-x", "sources": [base["sources"][0] | {"url": url}]})
    store.save(store.TIMELINE, tl)
    assert any("t-x: X post is not from the actor's own account" in e for e in validate.check())


def test_timeline_check_separates_errors_from_language_gaps(data, monkeypatch):
    monkeypatch.setattr(timeline, "evidence_text", lambda url: "nothing to see here")
    errors, notes = timeline.check_excerpts()
    assert errors and all("excerpt not found" in e for e in errors)
    assert any("ev-nypd-300: no Chinese-language source yet" == n for n in notes)
    assert not any("language" in e for e in errors)


def test_save_source_skips_failures_and_replaces_repeats(data, monkeypatch):
    from pipeline import collect

    replies = iter([{"status": 404}, {"status": 200, "sha256": "a"}, {"status": 200, "sha256": "b"}])

    class FakeFetcher:
        def __init__(self, *a):
            pass

        def get(self, url, keep=False):
            return {"url": url} | next(replies)

    monkeypatch.setattr(collect, "Fetcher", FakeFetcher)
    url = "https://www.worldjournal.com/wj/story/1/2"
    assert timeline.save_source(url)["status"] == 404
    assert not store.SAVED.exists() or all(x["url"] != url for x in store.load(store.SAVED)["entries"])
    timeline.save_source(url)
    timeline.save_source(url)
    saved = [x for x in store.load(store.SAVED)["entries"] if x["url"] == url]
    assert [x["sha256"] for x in saved] == ["b"]


def test_sensitive_event_needs_two_different_reviewers(data):
    tl = store.load(store.TIMELINE)
    base = next(e for e in tl["events"] if e["id"] == "ev-jake-lang")
    assert base["sensitive"]
    done = {"status": "verified", "reviewer": "A Reviewer"}
    tl["events"] += [
        base | {"id": "s-1"} | done,
        base | {"id": "s-2", "second_reviewer": "A Reviewer"} | done,
        base | {"id": "s-3", "second_reviewer": "B Reviewer"} | done,
    ]
    store.save(store.TIMELINE, tl)
    errs = " | ".join(validate.check())
    assert "s-1: sensitive, so verifying needs a second reviewer" in errs
    assert "s-2: the second reviewer must be a different person" in errs
    assert "s-3" not in errs


def test_timeline_check_notes_x_posts_for_a_hand_check(data, monkeypatch):
    monkeypatch.setattr(timeline, "evidence_text", lambda url: None)
    errors, notes = timeline.check_excerpts()
    assert any("ev-aaf-march: X post, check the excerpt by hand" in n for n in notes)
    assert not any("AAFederation" in e for e in errors)
