"""Synthetic tests of the claims rule (tr_claims.py): Amendment 3 as Amendment 6 amends it. The 5% test, the counts
(the chain with ore, the chain plus chapter 72, the single counts), spans, floors, ranges, estimates, ratios, the
rupiah conversion, other claims, `matched_by` and `first_outcome`, and the parsed table against claims.md's quotes.

    cd cases/trade-complexity/pipeline && python -m pytest -q -p no:cacheprovider tests/test_tr_claims.py

No BPS value is read: every number here is made up. claims.md is read as text, for its quotes.
"""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tr_common as tc  # noqa: E402
import tr_claims as C  # noqa: E402


@pytest.fixture(scope="module")
def entries():
    return C.parse_claims_md(C.CLAIMS_MD.read_text(encoding="utf-8"))


# ── numbers as written ───────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("s,loc,v", [
    ("1,1", "id", 1.1), ("85,913", "id", 85.913), ("14,53", "id", 14.53), ("1.234,5", "id", 1234.5),
    ("180.600", "id", 180600.0), ("414", "id", 414.0), ("19.6", "en", 19.6), ("4.5", "en", 4.5),
    ("1,234.5", "en", 1234.5)])
def test_parse_number(s, loc, v):
    assert C.parse_number(s, loc) == pytest.approx(v)


# ── the 5% test ──────────────────────────────────────────────────────────────────────────────────────────────
def test_within_both_sides_of_the_boundary():
    assert C.within(105.0, 100.0) and C.within(95.0, 100.0)
    assert not C.within(105.01, 100.0) and not C.within(94.99, 100.0)


def test_within_takes_the_count_as_the_base():
    assert C.within(100.0, 95.3)          # |4.7| <= 5% of 95.3 = 4.765
    assert not C.within(100.0, 95.2)      # |4.8| >  5% of 95.2 = 4.76


def test_within_needs_a_count():
    assert not C.within(1.0, None) and not C.within(None, 1.0) and not C.within(1.0, 0.0)


# ── the counts ───────────────────────────────────────────────────────────────────────────────────────────────
LINES = [  # made-up export lines
    {"code": "26040000", "value_usd": 7.0},       # nickel ore: (a), the IMF's set
    {"code": "72026000", "value_usd": 100.0},     # ferronickel: (a), (b), chapter 72, the IMF's set
    {"code": "72021100", "value_usd": 30.0},      # ferro-manganese: (b), chapter 72
    {"code": "72101100", "value_usd": 50.0},      # tinned steel: (b), chapter 72
    {"code": "72191100", "value_usd": 200.0},     # stainless steel: (a), (b), chapter 72
    {"code": "75011000", "value_usd": 40.0},      # matte: (a), (b), chapter 75, the IMF's set
    {"code": "75012000", "value_usd": 60.0},      # MHP: (a), (b), chapter 75, the IMF's set
    {"code": "28332400", "value_usd": 9.0},       # nickel sulphate: (a), (b)
    {"code": "28332500", "value_usd": 3.0},       # copper sulphate: none
    {"code": "73181500", "value_usd": 11.0},      # screws, chapter 73: none
]


def test_the_first_count_is_the_chain_with_ore():
    assert set(C.COUNT_A["codes"]) == {"2604"} | set(tc.NICKEL_CHAIN)
    assert C.sum_lines(LINES, C.COUNT_A["codes"]) == 7 + 100 + 200 + 40 + 60 + 9


def test_the_second_count_is_the_chain_plus_all_of_chapter_72_each_line_once():
    assert C.codes_cover(C.COUNT_B["codes"], tc.NICKEL_CHAIN) and "2604" not in C.COUNT_B["codes"]
    b = C.sum_lines(LINES, C.COUNT_B["codes"])
    assert b == 100 + 30 + 50 + 200 + 40 + 60 + 9
    assert C.sum_lines(LINES, tuple(tc.NICKEL_CHAIN) + ("72",)) == b     # the literal union counts each line once


def test_the_single_counts_and_what_they_hold():
    by = {s["key"]: s for s in C.SINGLES}
    assert C.sum_lines(LINES, by["ch72"]["codes"]) == 100 + 30 + 50 + 200
    assert C.sum_lines(LINES, by["ch75"]["codes"]) == 40 + 60
    assert C.sum_lines(LINES, by["imf"]["codes"]) == 7 + 100 + 40 + 60
    assert by["ch72"]["holds"] == "all iron and steel, of which nickel products are a part"
    assert all(s["holds"] for s in C.NO_PRODUCTS) and all(n["holds"] for n in C.NAMED.values())
    assert [s["key"] for s in C.NO_PRODUCTS] == ["a", "b", "ch72", "ch75", "imf"]


def test_named_sets():
    assert C.sum_lines(LINES, C.NAMED["imf"]["codes"]) == 7 + 100 + 40 + 60
    assert C.sum_lines(LINES, C.NAMED["ch72"]["codes"]) == 100 + 30 + 50 + 200
    assert C.sum_lines(LINES, C.NAMED["deputy"]["codes"]) == 100 + 30 + 50 + 200 + 40 + 60
    assert C.sum_lines(LINES, C.NAMED["ore"]["codes"]) == 7
    assert C.sum_lines(LINES, C.NAMED["matte"]["codes"]) == 40 and C.sum_lines(LINES, C.NAMED["mhp"]["codes"]) == 60


def test_dedupe_keeps_the_outer_codes():
    assert C._dedupe(("72", "720260", "7219", "75", "75")) == ("72", "75")
    assert C._dedupe(C.COUNT_A["codes"]) == C.COUNT_A["codes"]


# ── spans and estimates ──────────────────────────────────────────────────────────────────────────────────────
def test_a_span_is_set_against_the_average_of_its_years():
    assert C.set_against({2017: 3.0, 2018: 5.0}, [2017, 2018]) == 4.0
    assert C.set_against({2021: 7.0}, [2021]) == 7.0
    assert C.set_against({2017: 3.0, 2018: None}, [2017, 2018]) is None
    assert C.basis_of([2017, 2018]) == "the average of the years named" and C.basis_of([2021]) == "the year named"


@pytest.mark.parametrize("stated,years,before", [
    (2023, [2023], True), (2024, [2023], False), (2022, [2017, 2018], False), (2018, [2017, 2018], True),
    (2026, [2026], True), (None, [2023], False), (2023, [], False)])
def test_stated_before_its_year_was_complete(stated, years, before):
    assert C.stated_before(stated, years) is before


# ── a value figure ───────────────────────────────────────────────────────────────────────────────────────────
def fig(years, v=10e9, **kw):
    return {"years": years, "value_usd": v, **kw}


def cnt(name, v):
    return {"name": name, "value_usd": v, "holds": f"what {name} holds", "codes": [name]}


def test_no_year_is_not_scored():
    assert C.decide_value(fig([]), [cnt("a", 10e9)], 2023)["outcome"] == "not scored: no year"


def test_a_figure_stated_before_its_year_was_complete_is_an_estimate():
    d = C.decide_value(fig([2023], 10e9), [cnt("a", 10e9)], 2023)
    assert d["outcome"] == "not scored: estimate or projection" and d["best"] is None
    assert C.decide_value(fig([2023], 10e9), [cnt("a", 10e9)], 2024)["outcome"] == "matches the records"


def test_a_match_names_the_closest_count():
    d = C.decide_value(fig([2023], 33e9), [cnt("a", 30e9), cnt("b", 34e9), cnt("ch72", 33.2e9)], 2026)
    assert d["outcome"] == "matches the records"
    assert d["best"]["name"] == "ch72" and [h["name"] for h in d["hits"]] == ["ch72", "b"]


def test_a_single_count_can_match_where_the_two_counts_do_not():
    counts = [cnt("a", 34.6e9), cnt("b", 38.3e9), cnt("ch72", 28.0e9), cnt("ch75", 9.7e9), cnt("imf", 15e9)]
    d = C.decide_value(fig([2025], 9.73e9), counts, 2026)
    assert d["outcome"] == "matches the records" and d["best"]["name"] == "ch75"


def test_beside_when_no_count_is_within_5pct():
    d = C.decide_value(fig([2023], 22e9), [cnt("a", 30e9), cnt("b", 45e9)], 2026)
    assert d["outcome"] == "beside the records" and d["hits"] == [] and d["best"] is None


def test_a_floor_matches_when_a_count_is_above_it():
    for q in ("more than", "at least"):
        d = C.decide_value(fig([2025], 30e9, qualifier=q), [cnt("a", 29e9), cnt("b", 33.7e9), cnt("c", 30.5e9)], 2026)
        assert d["outcome"] == "matches the records" and d["best"]["name"] == "c"    # the lowest count above it
        assert [h["name"] for h in d["hits"]] == ["c", "b"]
        d = C.decide_value(fig([2025], 40e9, qualifier=q), [cnt("a", 34.6e9), cnt("b", 38.3e9)], 2026)
        assert d["outcome"] == "beside the records"                    # 38.3 is within 5% of 40, but not above it
    assert C.decide_value(fig([2025], 40e9, qualifier="more than"), [cnt("a", 40e9)], 2026)["outcome"] == \
        "beside the records"                                            # equal is not above


def test_a_range_is_decided_only_where_every_reading_agrees():
    r = {"qualifier": "range", "hi_usd": 3.4e9}
    assert C.decide_value(fig([2017], 3.3e9, **r), [cnt("a", 3.35e9)], 2026)["outcome"] == "matches the records"
    assert C.decide_value(fig([2017], 3.3e9, **r), [cnt("a", 4.5e9)], 2026)["outcome"] == "beside the records"
    d = C.decide_value(fig([2017], 3.3e9, **r), [cnt("a", 3.5e9)], 2026)            # 3.4 within 5%, 3.3 not
    assert d["outcome"] is None and d["undecided"]["code"] == "range"


def test_about_is_a_figure():
    assert C.decide_value(fig([2016], 1.3e9, qualifier="about"), [cnt("a", 1.25e9)], 2026)["outcome"] == \
        "matches the records"


def test_a_year_without_a_record_stays_not_scored():
    d = C.decide_value(fig([2014]), [cnt("a", None), cnt("b", None)], 2022)
    assert d["outcome"] == "not scored: no record"
    assert C.decide_value(fig([2023], 30e9), [cnt("a", None), cnt("b", 30.5e9)], 2026)["outcome"] == \
        "matches the records"


# ── ratios ───────────────────────────────────────────────────────────────────────────────────────────────────
def pair(name, s, e):
    return {"name": name, "start_usd": s, "end_usd": e, "holds": "h", "codes": [name], "start_codes": [name]}


def test_ratio_is_recomputed_from_each_count_at_its_endpoints():
    d = C.decide_ratio(19.0, [pair("a", 1e9, 19.5e9), pair("b", 2e9, 30e9), pair("ch72", 1.1e9, 20.9e9)],
                       [2014], [2021], 2022)
    assert d["outcome"] == "matches the records"
    assert [r["value"] for r in d["recomputed"]] == pytest.approx([19.5, 15.0, 19.0])
    assert d["best"]["name"] == "ch72" and [h["name"] for h in d["hits"]] == ["ch72", "a"]


def test_ratio_beside_estimate_no_record_and_no_year():
    assert C.decide_ratio(19.0, [pair("a", 1e9, 25e9)], [2014], [2021], 2022)["outcome"] == "beside the records"
    assert C.decide_ratio(11.7, [pair("a", 1e9, 11.7e9)], [2014], [2023], 2023)["outcome"] == \
        "not scored: estimate or projection"
    d = C.decide_ratio(19.0, [pair("a", None, 25e9)], [2014], [2021], 2022)
    assert d["outcome"] == "not scored: no record" and d["recomputed"][0]["value"] is None
    assert C.decide_ratio(19.0, [pair("a", 1e9, 19e9)], [], [2021], 2022)["outcome"] == "not scored: no year"


def test_ratio_needs_a_positive_start():
    assert C.ratio(5.0, 0.0) is None and C.ratio(None, 1.0) is None and C.ratio(6.0, 2.0) == 3.0


# ── rupiah ───────────────────────────────────────────────────────────────────────────────────────────────────
def test_rupiah_conversion():
    assert C.to_usd(15e12, 15000.0) == pytest.approx(1e9)
    assert C.to_usd(15e12, None) is None and C.to_usd(None, 15000.0) is None


def test_rupiah_is_converted_only_where_the_claim_gives_no_dollar_figure():
    usd = dict(kind="value", text="x", number="1,1", locale="id", scale="miliar", currency="USD", value=1.1,
               years=[2014], rupiah_text="Rp 17 triliun")
    b = C.figure_block(usd, rate=99999.0)
    assert b["figure_usd"] == pytest.approx(1.1e9) and b["rate"] is None and b["rupiah_beside"] == "Rp 17 triliun"
    idr = dict(kind="value", text="x", number="15", locale="id", scale="triliun", currency="IDR", value=15.0,
               years=[2014])
    b = C.figure_block(idr, rate=15000.0)
    assert b["figure_usd"] == pytest.approx(1e9) and b["rate"] == 15000.0
    assert C.figure_block(idr, rate=None)["figure_usd"] is None
    d = C.decide_value({"years": [2014], "value_usd": None}, [cnt("a", 1e9)], 2022)
    assert d["outcome"] is None and d["undecided"]["code"] == "no rate"


def test_a_floor_stays_marked_as_a_floor():
    f = dict(kind="value", text="x", number="40", locale="id", scale="miliar", currency="USD", value=40.0,
             years=[2025], qualifier="more than", qualifier_text="lebih dari")
    b = C.figure_block(f)
    assert b["floor"] is True and b["qualifier"] == "more than"


def test_no_bank_indonesia_rate_is_saved():
    rate, src = C.bi_rate(2022)
    assert rate is None and "no Bank Indonesia" in src


# ── other claims ─────────────────────────────────────────────────────────────────────────────────────────────
def test_other_claims_are_judged_only_by_a_check_that_measures_them_and_ran():
    assert C.decide_other(True, "TR-7b", "The survey shows the parks' jobs") == \
        {"outcome": "beside the records", "check": "TR-7b", "judged": True}
    assert C.decide_other(True, "TR-7a", "Not run: fewer than 40 complete quarters") == \
        {"outcome": "not tested", "check": "TR-7a", "judged": False}
    assert C.decide_other(True, None, None)["outcome"] == "not tested"
    assert C.decide_other(False, "TR-7b", "The survey shows the parks' jobs")["outcome"] == "not tested"
    assert not C.check_ran("Pending: scored once, in early 2027") and C.check_ran("Volume-led")
    assert set(C.COVERED) == {"A-01"}


# ── the parsed table against claims.md ───────────────────────────────────────────────────────────────────────
def test_claims_md_parses_to_123_entries_on_five_sides(entries):
    assert len(entries) == 123
    assert {C.side_of(e["Side"]) for e in entries.values()} == set(C.SIDES)
    assert all(e["quotes"] and e["sources"] for e in entries.values())


def test_every_parsed_field_is_in_its_quote(entries):
    assert C.check_figures(entries) == []
    assert {f["id"] for f in C.FIGURES} == set(C.NICKEL_IDS)
    assert len(C.NICKEL_IDS) == 18


def test_the_check_catches_a_figure_that_does_not_read_from_its_words(entries, monkeypatch):
    monkeypatch.setattr(C, "FIGURES", [dict(C.FIGURES[0], value=9.9)] + C.FIGURES[1:])
    assert any("does not read as" in b for b in C.check_figures(entries))
    monkeypatch.setattr(C, "FIGURES", [dict(C.FIGURES[0], text="US$ 9,9 miliar")] + C.FIGURES[1:])
    assert any("not in the quote" in b for b in C.check_figures(entries))
    monkeypatch.setattr(C, "FIGURES", [dict(C.FIGURES[0], years=[2019, 2020])] + C.FIGURES[1:])
    assert any("not in '2017 - 2018'" in b for b in C.check_figures(entries))


def test_stated_years_of_the_nickel_claims(entries):
    st = {i: C.stated_year_of(entries[i]) for i in C.NICKEL_IDS}
    assert st["K-09"] == 2023 and st["G-04"] == 2022 and st["G-23"] == 2026 and st["A-20"] == 2025
    assert all(v is not None for v in st.values())


def test_first_outcomes_cover_the_first_comparison(entries):
    keys = {f"{f['id']}#{f['no']}" for f in C.FIGURES}
    assert keys <= set(C.FIRST_OUTCOMES)
    allowed = set(C.WORDS) | {"undecided: span", "undecided: bound", "undecided: no record"}
    assert set(C.FIRST_OUTCOMES.values()) <= allowed
    assert C.first_of("G-02", 1) == (None, "span") and C.first_of("G-01", 1) == ("not tested", None)


# ── the entries, on made-up counts ───────────────────────────────────────────────────────────────────────────
FIELDS = {"id", "side", "who", "role", "date", "quote", "source", "figure", "year", "products", "counts", "ratio",
          "outcome", "outcome_reason", "check", "figure_no", "n_figures", "kind", "undecided", "beside",
          "first_outcome", "first_undecided", "matched_by", "matches", "stated_year"}


def made_up_count(spec, y):
    v = None if y <= 2013 or y >= 2026 else 1e9 * (y - 2010) * (1.5 if "72" in spec["codes"] else 1.0)
    return {"name": spec["name"], "codes": list(spec["codes"]), "value_usd": v, "year": y, "record": "made up"}


@pytest.fixture()
def rows(entries, monkeypatch):
    monkeypatch.setattr(C, "BESIDE_FUNCS", {k: (lambda: [{"name": "made up", "value": 1.0, "unit": "x",
                                                          "year": 2024, "record": "made up"}])
                                            for k in C.BESIDE_FUNCS})
    monkeypatch.setattr(C, "_check", lambda cid: {"value": {"sum_2014": 1.0, "sum_2025": 3.0,
                                                            "R": {"2023": 2.0, "2024": 3.0, "2025": 4.0}}})
    statuses = {"TR-4a": "Volume-led", "TR-4b": "Above the ore's value, but not 3.3 times in every year",
                "TR-4c": "The battery side has grown", "TR-7a": "Not run: fewer than 40 complete quarters",
                "TR-7b": "The survey shows the parks' jobs"}
    return C.build(entries, made_up_count, statuses)


def test_every_claim_has_entries_with_every_field(rows):
    assert len({r["id"] for r in rows}) == 123 and len(rows) == 153
    for r in rows:
        assert FIELDS <= set(r), r["id"]
        assert r["outcome"] in C.WORDS or (r["outcome"] is None and r["undecided"]), r["id"]
        assert r["side"] in C.SIDES
        assert (r["first_outcome"], r["first_undecided"]) == C.first_of(r["id"], r["figure_no"])


def test_every_match_names_its_count(rows):
    for r in rows:
        if r["outcome"] == "matches the records":
            mb = r["matched_by"]
            assert mb and mb["name"] and mb["codes"] and mb["holds"] and mb["years"], r["id"]
            assert (mb["value_usd"] is not None) or (r["ratio"] and mb["ratio"] is not None), r["id"]
        else:
            assert r["matched_by"] is None, r["id"]


def test_the_nickel_figures_under_amendment_6(rows):
    by = {(r["id"], r["figure_no"]): r for r in rows}
    assert by[("K-09", 1)]["outcome"] == "not scored: estimate or projection"        # 2023, stated October 2023
    assert by[("K-09", 3)]["outcome"] == "not scored: estimate or projection"        # its ratio ends in 2023
    assert by[("G-04", 4)]["outcome"] == "not scored: estimate or projection"        # 2022, stated December 2022
    assert by[("G-23", 1)]["outcome"] == "not scored: estimate or projection"
    g23 = by[("G-23", 2)]                                                            # "about 3.3 in 2017-2018"
    assert g23["undecided"] is None and len(g23["counts"]) == 5
    assert all(c["basis"] == "the average of the years named" and c["year"] is None for c in g23["counts"])
    assert by[("G-23", 3)]["figure"]["floor"] is True
    assert [c["name"] for c in by[("G-21", 1)]["counts"]] == [s["name"] for s in C.NO_PRODUCTS]
    assert [c["codes"] for c in by[("G-14", 3)]["counts"]] == [["72", "7501"]]
    assert by[("G-14", 3)]["not_reproduced"] == "beberapa turunan nikel di HS Code 73"
    assert [r["outcome"] for r in rows if r["id"] == "K-11"] == ["not scored: no year"] * 2


def test_other_claims_not_measured_by_a_check_are_not_tested_with_its_record_beside(rows):
    by = {(r["id"], r["figure_no"]): r for r in rows}
    for cid, check in (("G-09", "TR-7b"), ("G-11", "TR-7b"), ("P-01", "TR-7b"), ("P-02", "TR-7b"),
                       ("P-05", "TR-7b"), ("P-06", "TR-7b"), ("A-14", "TR-7b"), ("G-08", "TR-4b")):
        r = by[(cid, 1)]
        assert r["outcome"] == "not tested" and r["check"] is None and r["beside"], cid
        assert check in r["bears_on"], cid
    assert by[("A-14", 1)]["outcome_reason"] == C.REASON_OVERRIDE["A-14"]
    g16 = [r for r in rows if r["id"] == "G-16" and r["kind"] == "other figure"]
    assert [r["outcome"] for r in g16] == ["not tested"] * 3 and g16[1]["beside"]
    assert by[("A-01", 1)]["outcome"] == "not tested" and by[("A-01", 1)]["check"] == "TR-7a"
    assert by[("G-01", 1)]["outcome"] == "not tested" and by[("G-01", 1)]["kind"] == "no figure"


def test_reasons_are_one_sentence_with_no_party_label_or_company(rows):
    banned = re.compile(r"Government|Campaign|ticket|critic|opposition|IMIP|IWIP|Harita|Vale|Eramet|Freeport|"
                        r"MIND ID|Prabowo|Jokowi|Widodo|Ganjar|Anies|Gibran|Bahlil|Faisal|INDEF")
    for r in rows:
        s = r["outcome_reason"]
        assert s and s.endswith(".") and not re.search(r"\.\s+[A-Z]", s), (r["id"], s)
        assert not banned.search(s), (r["id"], s)


def test_series_names(monkeypatch):
    s = C.series(made_up_count)
    assert {"nickel_chain_plus_ore_usd", "nickel_chain_plus_chapter_72_usd", "chapter_72_usd", "chapter_75_usd",
            "imf_set_usd"} <= set(s) and "nickel_chain_usd" not in s
    assert s["years"][0] == 2014 and s["years"][-1] == 2025


def test_readme_names_every_field(rows):
    doc = {"about": {"written_utc": "now", "outcome_counts": {"not tested": 1},
                     "first_comparison": {"outcome_counts": {"not tested": 1}},
                     "consistency": {"_verdict": "the counts equal the checks' values", "x": {"rel_diff": 0.0}},
                     "rupiah_rate": {"source": "none saved", "used_for": "nothing"}, "book_2014": [],
                     "undecided": [{"id": "G-22", "figure_no": 1, "figure": "f", "question": "q"}]},
           "claims": rows}
    text = C.readme(doc)
    for f in FIELDS | {"figure_usd", "rate", "value_usd", "record", "codes", "holds", "basis", "by_year", "floor",
                       "nickel_chain_plus_ore_usd", "nickel_chain_plus_chapter_72_usd", "series"}:
        assert f"`{f}`" in text, f
    for w in C.WORDS:
        assert f"**{w}**" in text
