"""Synthetic tests of Amendment 3's claims rule (tr_claims.py): the 5% test, the two counts, ratios, the rupiah
conversion, the year rules, the outcome of other claims, and the parsed table against claims.md's quotes.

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


def ALWAYS(y):
    return True


def UPTO_2025(y):
    return y <= 2025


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


# ── the two counts and the named sets ────────────────────────────────────────────────────────────────────────
LINES = [  # made-up export lines
    {"code": "26040000", "value_usd": 7.0},       # nickel ore: in neither count
    {"code": "72026000", "value_usd": 100.0},     # ferronickel: (a) and (b)
    {"code": "72021100", "value_usd": 30.0},      # ferro-manganese: (b) only
    {"code": "72101100", "value_usd": 50.0},      # tinned steel: (b) only
    {"code": "72191100", "value_usd": 200.0},     # stainless steel: (a) and (b)
    {"code": "75011000", "value_usd": 40.0},      # matte: (a) and (b)
    {"code": "75012000", "value_usd": 60.0},      # MHP: (a) and (b)
    {"code": "28332400", "value_usd": 9.0},       # nickel sulphate: (a) and (b)
    {"code": "28332500", "value_usd": 3.0},       # copper sulphate: neither
    {"code": "73181500", "value_usd": 11.0},      # screws, chapter 73: neither
]


def test_count_a_is_the_spec_chain_without_ore():
    assert C.COUNT_A["codes"] == tuple(tc.NICKEL_CHAIN)
    assert "2604" not in C.COUNT_A["codes"]
    assert C.sum_lines(LINES, C.COUNT_A["codes"]) == 100 + 200 + 40 + 60 + 9


def test_count_b_is_the_chain_plus_all_of_chapter_72_each_line_once():
    assert C.codes_cover(C.COUNT_B["codes"], C.COUNT_A["codes"])
    b = C.sum_lines(LINES, C.COUNT_B["codes"])
    assert b == 100 + 30 + 50 + 200 + 40 + 60 + 9
    assert C.sum_lines(LINES, C.COUNT_A["codes"] + ("72",)) == b     # the literal union counts each line once


def test_named_sets():
    assert C.sum_lines(LINES, C.NAMED["imf"]["codes"]) == 7 + 100 + 40 + 60
    assert C.sum_lines(LINES, C.NAMED["ch72"]["codes"]) == 100 + 30 + 50 + 200
    assert C.sum_lines(LINES, C.NAMED["deputy"]["codes"]) == 100 + 30 + 50 + 200 + 40 + 60
    assert C.sum_lines(LINES, C.NAMED["ore"]["codes"]) == 7
    assert C.sum_lines(LINES, C.NAMED["matte"]["codes"]) == 40 and C.sum_lines(LINES, C.NAMED["mhp"]["codes"]) == 60


def test_dedupe_keeps_the_outer_codes():
    assert C._dedupe(("72", "720260", "7219", "75", "75")) == ("72", "75")
    assert C._dedupe(("2604",) + tuple(tc.NICKEL_CHAIN)) == ("2604",) + tuple(tc.NICKEL_CHAIN)


# ── a value figure ───────────────────────────────────────────────────────────────────────────────────────────
def fig(years, v=10e9, **kw):
    return {"years": years, "value_usd": v, **kw}


def cnt(name, v):
    return {"name": name, "value_usd": v}


def test_no_year_is_not_scored():
    assert C.decide_value(fig([]), [cnt("a", 10e9)], ALWAYS)["outcome"] == "not scored: no year"


def test_projection_for_an_incomplete_year_is_not_scored():
    d = C.decide_value(fig([2026], estimate=True, qualifier="at least"), [cnt("a", 10e9)], UPTO_2025)
    assert d["outcome"] == "not scored: estimate or projection"


def test_estimate_for_a_complete_year_meets_the_records():
    assert C.decide_value(fig([2022], 10e9, estimate=True), [cnt("a", 10.4e9)], UPTO_2025)["outcome"] == \
        "matches the records"


def test_matches_on_either_count():
    d = C.decide_value(fig([2023], 33e9), [cnt("a", 30e9), cnt("b", 34e9)], ALWAYS)
    assert d["outcome"] == "matches the records" and [h["name"] for h in d["hits"]] == ["b"]
    d = C.decide_value(fig([2023], 31e9), [cnt("a", 30e9), cnt("b", 45e9)], ALWAYS)
    assert [h["name"] for h in d["hits"]] == ["a"]
    d = C.decide_value(fig([2023], 31e9), [cnt("a", 30e9), cnt("b", 31.5e9)], ALWAYS)
    assert [h["name"] for h in d["hits"]] == ["a", "b"]


def test_beside_when_no_count_is_within_5pct():
    d = C.decide_value(fig([2023], 22e9), [cnt("a", 30e9), cnt("b", 45e9)], ALWAYS)
    assert d["outcome"] == "beside the records" and d["hits"] == [] and d["undecided"] is None


def test_about_is_a_figure():
    assert C.decide_value(fig([2016], 1.3e9, qualifier="about"), [cnt("a", 1.25e9)], ALWAYS)["outcome"] == \
        "matches the records"


def test_span_bound_and_missing_record_are_left_to_the_owner():
    d = C.decide_value(fig([2017, 2018]), [cnt("a", 10e9), cnt("a", 10e9)], ALWAYS)
    assert d["outcome"] is None and d["undecided"]["code"] == "span"
    for q in ("more than", "at least", "range"):
        d = C.decide_value(fig([2025], qualifier=q), [cnt("a", 10e9)], ALWAYS)
        assert d["outcome"] is None and d["undecided"]["code"] == "bound"
    d = C.decide_value(fig([2014]), [cnt("a", None), cnt("b", None)], ALWAYS)
    assert d["outcome"] is None and d["undecided"]["code"] == "no record"


def test_one_missing_count_leaves_the_other():
    assert C.decide_value(fig([2023], 30e9), [cnt("a", None), cnt("b", 30.5e9)], ALWAYS)["outcome"] == \
        "matches the records"
    assert C.decide_value(fig([2023], 20e9), [cnt("a", None), cnt("b", 30.5e9)], ALWAYS)["outcome"] == \
        "beside the records"


# ── ratios ───────────────────────────────────────────────────────────────────────────────────────────────────
def test_ratio_is_recomputed_from_each_count_at_its_endpoints():
    pairs = [{"name": "a", "start_usd": 1e9, "end_usd": 19.5e9}, {"name": "b", "start_usd": 2e9, "end_usd": 30e9}]
    d = C.decide_ratio({"value": 19.0}, pairs, {"years": [2014]}, {"years": [2021]}, ALWAYS)
    assert d["outcome"] == "matches the records"
    assert [r["value"] for r in d["recomputed"]] == pytest.approx([19.5, 15.0])
    assert [h["name"] for h in d["hits"]] == ["a"]


def test_ratio_beside_missing_endpoint_and_no_year():
    pairs = [{"name": "a", "start_usd": 1e9, "end_usd": 25e9}]
    assert C.decide_ratio({"value": 19.0}, pairs, {"years": [2014]}, {"years": [2021]}, ALWAYS)["outcome"] == \
        "beside the records"
    pairs = [{"name": "a", "start_usd": None, "end_usd": 25e9}]
    d = C.decide_ratio({"value": 19.0}, pairs, {"years": [2014]}, {"years": [2021]}, ALWAYS)
    assert d["outcome"] is None and d["undecided"]["code"] == "no record" and d["missing"] == [2014]
    assert C.decide_ratio({"value": 19.0}, pairs, {"years": []}, {"years": [2021]}, ALWAYS)["outcome"] == \
        "not scored: no year"
    d = C.decide_ratio({"value": 19.0}, pairs, {"years": [2017, 2018]}, {"years": [2021]}, ALWAYS)
    assert d["outcome"] is None and d["undecided"]["code"] == "span"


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
    d = C.decide_value({"years": [2014], "value_usd": None}, [cnt("a", 1e9)], ALWAYS)
    assert d["outcome"] is None and d["undecided"]["code"] == "no rate"


def test_no_bank_indonesia_rate_is_saved():
    rate, src = C.bi_rate(2022)
    assert rate is None and "no Bank Indonesia" in src


# ── other claims ─────────────────────────────────────────────────────────────────────────────────────────────
def test_other_claims_are_judged_only_by_a_check_that_ran():
    assert C.decide_other(True, "TR-7b", "The survey shows the parks' jobs") == \
        {"outcome": "beside the records", "check": "TR-7b", "judged": True}
    assert C.decide_other(True, "TR-7a", "Not run: fewer than 40 complete quarters") == \
        {"outcome": "not tested", "check": "TR-7a", "judged": False}
    assert C.decide_other(True, None, None)["outcome"] == "not tested"
    assert C.decide_other(False, "TR-7b", "The survey shows the parks' jobs")["outcome"] == "not tested"
    assert not C.check_ran("Pending: scored once, in early 2027") and C.check_ran("Volume-led")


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


# ── the entries, on made-up counts ───────────────────────────────────────────────────────────────────────────
FIELDS = {"id", "side", "who", "role", "date", "quote", "source", "figure", "year", "products", "counts", "ratio",
          "outcome", "outcome_reason", "check", "figure_no", "n_figures", "kind", "undecided", "beside"}


def made_up_count(spec, y):
    v = None if y <= 2014 or y >= 2026 else 1e9 * (y - 2010) * (1.5 if "72" in spec["codes"] else 1.0)
    return {"name": spec["name"], "codes": list(spec["codes"]), "value_usd": v, "year": y, "record": "made up"}


@pytest.fixture()
def rows(entries, monkeypatch):
    monkeypatch.setattr(C, "complete_year", UPTO_2025)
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
    assert len({r["id"] for r in rows}) == 123
    for r in rows:
        assert FIELDS <= set(r), r["id"]
        assert r["outcome"] in C.WORDS or (r["outcome"] is None and r["undecided"]), r["id"]
        assert r["side"] in C.SIDES


def test_one_entry_per_figure_for_the_nickel_claims(rows):
    g04 = [r for r in rows if r["id"] == "G-04"]
    assert [r["figure_no"] for r in g04] == [1, 2, 3, 4] and all(r["n_figures"] == 4 for r in g04)
    assert g04[0]["undecided"]["code"] == "no record"            # 2014: no record in the made-up counts
    assert g04[2]["ratio"]["start_year"] == 2014 and g04[2]["undecided"]["code"] == "no record"
    assert g04[3]["undecided"]["code"] == "bound"                 # "lebih dari ... 30 miliar dolar AS" (2022)
    g23 = {r["figure_no"]: r for r in rows if r["id"] == "G-23"}
    assert g23[1]["outcome"] == "not scored: estimate or projection" and g23[1]["counts"] == []
    assert g23[2]["undecided"]["code"] == "span" and len(g23[2]["counts"]) == 4
    assert [r["outcome"] for r in rows if r["id"] == "K-11"] == ["not scored: no year"] * 2


def test_named_products_and_the_part_of_chapter_73(rows):
    g14 = {r["figure_no"]: r for r in rows if r["id"] == "G-14"}
    assert [c["codes"] for c in g14[3]["counts"]] == [["72", "7501"]]
    assert g14[3]["not_reproduced"] == "beberapa turunan nikel di HS Code 73"
    assert [c["codes"] for c in g14[1]["counts"]] == [["750110"]]
    i01 = [r for r in rows if r["id"] == "I-01" and r["kind"] == "nickel export value"]
    assert all(c["codes"] == ["2604", "720260", "750110", "750120"] for r in i01 for c in r["counts"])
    a02 = {r["figure_no"]: r for r in rows if r["id"] == "A-02"}
    assert [c["codes"] for c in a02[1]["counts"]] == [["2604"]] and [c["codes"] for c in a02[2]["counts"]] == [["72"]]


def test_other_claims_judged_by_checks(rows):
    by = {(r["id"], r["figure_no"]): r for r in rows}
    assert by[("G-09", 1)]["outcome"] == "beside the records" and by[("G-09", 1)]["check"] == "TR-7b"
    assert by[("A-01", 1)]["outcome"] == "not tested" and by[("A-01", 1)]["check"] == "TR-7a"
    assert by[("G-01", 1)]["outcome"] == "not tested" and by[("G-01", 1)]["kind"] == "no figure"
    g16 = [r for r in rows if r["id"] == "G-16" and r["kind"] == "other figure"]
    assert [r["check"] for r in g16] == [None, "TR-4b", None]


def test_reasons_are_one_sentence_with_no_party_label_or_company(rows):
    banned = re.compile(r"Government|Campaign|ticket|critic|opposition|IMIP|IWIP|Harita|Vale|Eramet|Freeport|"
                        r"MIND ID|Prabowo|Jokowi|Widodo|Ganjar|Anies|Gibran|Bahlil|Faisal")
    for r in rows:
        s = r["outcome_reason"]
        assert s and s.endswith(".") and not re.search(r"\.\s+[A-Z]", s), (r["id"], s)
        assert not banned.search(s), (r["id"], s)


def test_readme_names_every_field(rows):
    doc = {"about": {"written_utc": "now", "outcome_counts": {"not tested": 1},
                     "consistency": {"_verdict": "the counts equal the checks' values", "x": {"rel_diff": 0.0}},
                     "rupiah_rate": {"source": "none saved", "used_for": "nothing"},
                     "undecided": [{"id": "G-02", "figure_no": 1, "figure": "f", "question": "q"}]},
           "claims": rows}
    text = C.readme(doc)
    for f in FIELDS | {"figure_usd", "rate", "value_usd", "record", "codes", "outcome_reason", "series"}:
        assert f"`{f}`" in text, f
    for w in C.WORDS:
        assert f"**{w}**" in text
