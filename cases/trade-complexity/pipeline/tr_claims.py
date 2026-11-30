"""The claims set beside BPS's records: spec/revamp-2026-10.md, Amendment 3 (the owner's rule, 30 November 2026).

    python3 -I pipeline/tr_claims.py parse   # read claims.md, check every parsed field against its quote and write
                                             # data/revamp/inputs/claims/claims_parsed.json; reads no BPS value
    python3 -I pipeline/tr_claims.py run     # the counts and outcomes: data/revamp/claims/claims_vs_records.json + README

The rule, as Amendment 3 writes it:
- The nickel export value claims (G-02 ... A-22, NICKEL_IDS) are recomputed from BPS's records (FOB, US$, calendar
  year) for the year the claim names. Where the claim names its products, those are used: the IMF's set is 2604,
  7202.60, 7501.10 and 7501.20; Faisal Basri's is all of chapter 72; the coordinating ministry deputy's is all of
  chapter 72 plus 7501, and the "part of chapter 73" in that claim cannot be reproduced. Where a claim names no
  products, it is set against two counts: (a) the nickel chain as TR-4a defines it, (b) the nickel chain plus all of
  chapter 72.
- "matches the records" when the claim's figure is within 5% of a count for the same year; otherwise the record's
  figures are shown beside the claim with no verdict word. A claim that names no year, or is an estimate or projection
  for a year not yet complete, is shown and not scored. A rupiah figure is converted at Bank Indonesia's annual
  average rate only where the claim gives no dollar figure, and the rate is shown. A ratio claim is recomputed from
  the same counts at the endpoints it names.
- Other numeric claims are set beside the records, judged only where a check covers them (TR-7b jobs, TR-4b processing
  net of imported inputs, TR-7a profits paid abroad); the rest are "not tested", with the record beside them where one
  exists. Every side is treated the same way, with no party label on any finding.

How this module reads the rule where the words leave a choice (fixed here before any claim was compared):
- (a) is the spec's "nickel chain" (Products: 7202.60, all of 75, 2833.24, 7218-7223), the list TR-4a's record files
  under "chain"; TR-4a adds nickel ore (2604) beside it, and the rule's count (a) does not. (b) is (a) plus all of
  chapter 72, which is chapters 72 and 75 plus 2833.24 (7202.60 and 7218-7223 are inside chapter 72).
- "Within 5% of a count": |figure - count| <= 5% of the count, for the year the figure names.
- "A year not yet complete": a year without all twelve months in BPS's records (2026 here: the data end in September),
  as the brief's year rule defines a complete year.
- A ratio claim's figure is held to the same 5% against the ratio recomputed from each count at its two endpoints.
- One entry per figure: a claim with several figures has several entries under its id.
- Not decided, and listed for the owner (outcome null, "undecided" says why): one figure for a span of years
  ("2017-2018"), since a count is for one year; a floor or range ("more than US$40 bn"), since the rule compares a
  figure; a year whose BPS record is not in the study (2014: no annual book's table for it passed its check).

Inputs: BPS's records through tr_bps_data.py (the readers the checks use), the check records in data/checks/, the
saved inputs named below. Nothing here prints a value: the log gives counts of outcomes only.
"""
from __future__ import annotations

import csv
import hashlib
import re
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402

CLAIMS_MD = tc.REPO / "docs" / "trade" / "research" / "claims.md"
SAVED_DIR = tc.DATA / "research-2026-11-30" / "claims"
PARSED = tc.INPUTS / "claims" / "claims_parsed.json"
OUT = tc.REV / "claims"
OUT_JSON = OUT / "claims_vs_records.json"
OUT_README = OUT / "README.md"
RULE = "spec/revamp-2026-10.md, Amendment 3 (30 November 2026)"

# ── the rule's constants ─────────────────────────────────────────────────────────────────────────────────────
NICKEL_IDS = ("G-02", "G-03", "G-04", "G-05", "G-14", "G-16", "G-18", "G-19", "G-21", "G-22", "G-23", "G-39",
              "K-09", "K-11", "I-01", "A-02", "A-20", "A-22")
TOL = 0.05
WORDS = ("matches the records", "beside the records", "not scored: no year", "not scored: estimate or projection",
         "not tested", "cannot be reproduced")
SIDES = ("Government", "Campaign 2024", "Critics and analysts", "International", "Company")

COUNT_A = {"key": "a", "name": "the nickel chain", "codes": tuple(tc.NICKEL_CHAIN),
           "about": "7202.60 (ferronickel and nickel pig iron), all of HS 75, 2833.24 (nickel sulphate) and 7218-7223 "
                    "(stainless steel): the spec's nickel chain, as TR-4a's record lists it under 'chain'"}
COUNT_B = {"key": "b", "name": "the nickel chain plus all of chapter 72", "codes": ("72", "75", "283324"),
           "about": "the nickel chain plus all of chapter 72 (iron and steel); 7202.60 and 7218-7223 are inside "
                    "chapter 72, so the codes are chapters 72 and 75 and 2833.24"}
NAMED = {  # the product sets Amendment 3 fixes for the claims that name their products, and the claims' own codes
    "imf": {"name": "the IMF's products: nickel ore, ferronickel, matte and oxide",
            "codes": ("2604", "720260", "750110", "750120"), "about": "Amendment 3: the IMF's set"},
    "ch72": {"name": "all of chapter 72 (iron and steel)", "codes": ("72",),
             "about": "Amendment 3: Faisal Basri's set; the claim names HS 72"},
    "ore": {"name": "nickel ore (HS 2604)", "codes": ("2604",), "about": "the claim names HS 2604"},
    "deputy": {"name": "all of chapter 72 plus 7501 (matte and other intermediates)", "codes": ("72", "7501"),
               "about": "Amendment 3: the coordinating ministry deputy's set; the claim's part of chapter 73 cannot "
                        "be reproduced"},
    "matte": {"name": "nickel matte (7501.10)", "codes": ("750110",), "about": "the claim names nickel matte"},
    "mhp": {"name": "MHP and other nickel intermediates (7501.20)", "codes": ("750120",),
            "about": "the claim names MHP; the spec's Products put it in 7501.20"},
}
SCALES = {"miliar": 1e9, "billion": 1e9, "juta": 1e6, "million": 1e6, "triliun": 1e12, "trillion": 1e12}
UNIT_WORDS = {"miliar": "billion", "billion": "billion", "juta": "million", "million": "million",
              "triliun": "trillion", "trillion": "trillion"}

# ── the nickel claims' figures, parsed by hand; `parse` checks every text field against the claim's quotes ─────
# text: the exact words holding the figure; number/scale: as written; locale "id" reads 1.234,5, "en" 1,234.5.
# years: the calendar years the claim names (empty: none); year_text: the words naming them.
# qualifier: None, "about", "more than", "at least" or "range" (with hi); qualifier_text: its words.
# estimate_text: the words calling it an estimate, target or projection. products: a NAMED key, or None for the
# counts (a) and (b). rupiah_text: a rupiah figure given beside the dollar figure (not converted: the claim gives a
# dollar figure). Ratios: start and end give the figures (by no) whose years and products are the endpoints.
FIGURES = [
    dict(id="G-02", no=1, kind="value", text="Dari tahun 2017 - 2018 yang nilai ekspornya hanya US$ 1,1 miliar",
         number="1,1", locale="id", scale="miliar", currency="USD", value=1.1, years=[2017, 2018],
         year_text="2017 - 2018", rupiah_text="sekitar Rp 19 - 20 triliun"),
    dict(id="G-02", no=2, kind="value", text="melejit di tahun 2021 mencapai US$ 20,8 miliar", number="20,8",
         locale="id", scale="miliar", currency="USD", value=20.8, years=[2021], year_text="tahun 2021",
         rupiah_text="Rp 300 triliun lebih"),
    dict(id="G-03", no=1, kind="value", text="melejit hingga US$ 30 miliar", number="30", locale="id",
         scale="miliar", currency="USD", value=30.0, years=[]),
    dict(id="G-03", no=2, kind="value", text="dari yang sebelumnya hanya US$ 1,1 miliar", number="1,1", locale="id",
         scale="miliar", currency="USD", value=1.1, years=[]),
    dict(id="G-04", no=1, kind="value", text="Rp 17 triliun atau 1,1 miliar dolar AS di akhir 2014", number="1,1",
         locale="id", scale="miliar", currency="USD", value=1.1, years=[2014], year_text="di akhir 2014",
         rupiah_text="Rp 17 triliun"),
    dict(id="G-04", no=2, kind="value", text="Rp 326 triliun atau 20,9 miliar dolar AS pada 2021", number="20,9",
         locale="id", scale="miliar", currency="USD", value=20.9, years=[2021], year_text="pada 2021",
         rupiah_text="Rp 326 triliun"),
    dict(id="G-04", no=3, kind="ratio", text="nilai tersebut meningkat 19 kali lipat", number="19", locale="id",
         scale="kali lipat", value=19.0, start=1, end=2),
    dict(id="G-04", no=4, kind="value", text="lebih dari Rp 468 triliun atau lebih dari 30 miliar dolar AS",
         number="30", locale="id", scale="miliar", currency="USD", value=30.0, years=[2022],
         year_text="pada tahun ini", year_from_date=True, qualifier="more than", qualifier_text="lebih dari",
         estimate_text="memperkirakan", rupiah_text="lebih dari Rp 468 triliun"),
    dict(id="G-05", no=1, kind="value", text="bahan mentah setahun kira-kira hanya Rp 17 triliun", number="17",
         locale="id", scale="triliun", currency="IDR", value=17.0, years=[], qualifier="about",
         qualifier_text="kira-kira"),
    dict(id="G-05", no=2, kind="value", text="ke hilirisasi menjadi Rp 510 triliun", number="510", locale="id",
         scale="triliun", currency="IDR", value=510.0, years=[]),
    dict(id="G-14", no=1, kind="value", text="nilai ekspor nickel matte dan MHP adalah US$ 3,8 miliar", number="3,8",
         locale="id", scale="miliar", currency="USD", value=3.8, years=[2022], year_text="tahun 2022",
         products="matte", products_text="nickel matte"),
    dict(id="G-14", no=2, kind="value", text="dan US$ 2,1 miliar", number="2,1", locale="id", scale="miliar",
         currency="USD", value=2.1, years=[2022], year_text="tahun 2022", products="mhp", products_text="MHP"),
    dict(id="G-14", no=3, kind="value",
         text="jika angka ekspor semuanya di total maka angkanya adalah US$ 34,3 miliar atau Rp 510,1 triliun",
         number="34,3", locale="id", scale="miliar", currency="USD", value=34.3, years=[2022],
         year_text="tahun 2022", products="deputy", products_text="angka ekspor semuanya di total",
         rupiah_text="Rp 510,1 triliun", not_reproduced_text="beberapa turunan nikel di HS Code 73"),
    dict(id="G-16", no=1, kind="value",
         text="meningkatkan ekspor komoditas hilirisasi nikel hingga mencapai USD14,53 miliar pada tahun 2022",
         number="14,53", locale="id", scale="miliar", currency="USD", value=14.53, years=[2022],
         year_text="pada tahun 2022"),
    dict(id="G-18", no=1, kind="value", text="dari sekitar USD1,3 miliar pada 2016", number="1,3", locale="id",
         scale="miliar", currency="USD", value=1.3, years=[2016], year_text="pada 2016", qualifier="about",
         qualifier_text="sekitar"),
    dict(id="G-18", no=2, kind="value", text="menjadi USD34 miliar pada 2025", number="34", locale="id",
         scale="miliar", currency="USD", value=34.0, years=[2025], year_text="pada 2025"),
    dict(id="G-19", no=1, kind="value", text="nilai ekspor produk olahan nikel mencapai USD9,73 miliar di 2025",
         number="9,73", locale="id", scale="miliar", currency="USD", value=9.73, years=[2025], year_text="di 2025"),
    dict(id="G-21", no=1, kind="value", text="Tahun 2017 ekspor produk turunan nikel tercatat sebesar USD3,3 miliar",
         number="3,3", locale="id", scale="miliar", currency="USD", value=3.3, years=[2017], year_text="Tahun 2017"),
    dict(id="G-21", no=2, kind="value", text="nilai ekspor nikel meningkat menjadi USD33,9 miliar", number="33,9",
         locale="id", scale="miliar", currency="USD", value=33.9, years=[]),
    dict(id="G-22", no=1, kind="value",
         text="Ekspor nikel kita pada 2017-2018, saat masih berupa bahan mentah, hanya 3,3-3,4 miliar dolar AS per "
              "tahun", number="3,3", locale="id", scale="miliar", currency="USD", value=3.3, hi=3.4,
         hi_number="3,4", years=[2017, 2018], year_text="pada 2017-2018", qualifier="range",
         qualifier_text="3,3-3,4"),
    dict(id="G-22", no=2, kind="value", text="pada 2023 ekspor kita sudah mencapai 33 miliar dolar AS", number="33",
         locale="id", scale="miliar", currency="USD", value=33.0, years=[2023], year_text="pada 2023"),
    dict(id="G-23", no=1, kind="value", text="sedikitnya mencapai USD45 miliar pada 2026", number="45", locale="id",
         scale="miliar", currency="USD", value=45.0, years=[2026], year_text="pada 2026", qualifier="at least",
         qualifier_text="sedikitnya", estimate_text="menargetkan"),
    dict(id="G-23", no=2, kind="value", text="dari sekitar USD3,3 miliar pada 2017-2018", number="3,3", locale="id",
         scale="miliar", currency="USD", value=3.3, years=[2017, 2018], year_text="pada 2017-2018",
         qualifier="about", qualifier_text="sekitar"),
    dict(id="G-23", no=3, kind="value", text="menjadi lebih dari USD40 miliar pada 2025", number="40", locale="id",
         scale="miliar", currency="USD", value=40.0, years=[2025], year_text="pada 2025", qualifier="more than",
         qualifier_text="lebih dari"),
    dict(id="G-39", no=1, kind="value", text="nilai ekspor nikel menjadi US$ 30 miliar", number="30", locale="id",
         scale="miliar", currency="USD", value=30.0, years=[]),
    dict(id="G-39", no=2, kind="value", text="ekspor nikel pada 2017 hingga 2018 yang hanya sebesar US$ 2,3 miliar",
         number="2,3", locale="id", scale="miliar", currency="USD", value=2.3, years=[2017, 2018],
         year_text="pada 2017 hingga 2018"),
    dict(id="K-09", no=1, kind="value", text="US$ 34,2 miliar (2023)", number="34,2", locale="id", scale="miliar",
         currency="USD", value=34.2, years=[2023], year_text="(2023)"),
    dict(id="K-09", no=2, kind="value", text="di US$ 2,9 miliar", number="2,9", locale="id", scale="miliar",
         currency="USD", value=2.9, years=[2014], year_text="dari angka 2014"),
    dict(id="K-09", no=3, kind="ratio", text="naik 11,7x dari angka 2014", number="11,7", locale="id", scale="x",
         value=11.7, start=2, end=1),
    dict(id="K-11", no=1, kind="value", text="dulu sebelum hilirisasi kita ekspor hanya USD 3 miliar", number="3",
         locale="id", scale="miliar", currency="USD", value=3.0, years=[]),
    dict(id="K-11", no=2, kind="value", text="sekarang setelah hilirisasi menjadi USD 33 miliar", number="33",
         locale="id", scale="miliar", currency="USD", value=33.0, years=[]),
    dict(id="I-01", no=1, kind="value", text="from US$4.5 billion in 2019", number="4.5", locale="en",
         scale="billion", currency="USD", value=4.5, years=[2019], year_text="in 2019", products="imf",
         products_text="nickel ore and concentrates, ferro nickel. nickel matter and nickel oxide"),
    dict(id="I-01", no=2, kind="value", text="to $19.6 billion in 2022", number="19.6", locale="en",
         scale="billion", currency="USD", value=19.6, years=[2022], year_text="in 2022", products="imf",
         products_text="nickel ore and concentrates, ferro nickel. nickel matter and nickel oxide"),
    dict(id="A-02", no=1, kind="value", text="ekspor senilai US$85,913 juta", number="85,913", locale="id",
         scale="juta", currency="USD", value=85.913, years=[2014], year_text="data 2014", products="ore",
         products_text="kode HS 2604", rupiah_text="Rp1 triliun"),
    dict(id="A-02", no=2, kind="value",
         text="nilai ekspor besi dan baja (kode HS 72) yang diklaim sebagai hasil dari hilirisasi adalah US$27,8 "
              "miliar", number="27,8", locale="id", scale="miliar", currency="USD", value=27.8, years=[2022],
         year_text="data 2022", products="ch72", products_text="kode HS 72", rupiah_text="Rp413,9 triliun"),
    dict(id="A-02", no=3, kind="ratio", text="yaitu 414 kali lipat", number="414", locale="id", scale="kali lipat",
         value=414.0, start=1, end=2,
         note="the claim's 414 divides rupiah values (Rp413.9 trillion over Rp1 trillion), each year at its own rate"),
    dict(id="A-20", no=1, kind="value", text="Combined exports in 2023 were US$35 billion", number="35", locale="en",
         scale="billion", currency="USD", value=35.0, years=[2023], year_text="in 2023"),
    dict(id="A-22", no=1, kind="value", text="from $5.8 billion in 2020", number="5.8", locale="en",
         scale="billion", currency="USD", value=5.8, years=[2020], year_text="in 2020"),
    dict(id="A-22", no=2, kind="value", text="to $22 billion in 2023", number="22", locale="en", scale="billion",
         currency="USD", value=22.0, years=[2023], year_text="in 2023"),
]

# The nickel claims' other figures (not export values): Amendment 3's "other numeric claims". texts: exact words.
NICKEL_OTHER = [
    dict(id="G-03", part="bauxite revenue", texts=["pendapatan negara akan meningkat dari Rp 21 triliun menjadi "
                                                   "sekitar kurang lebih Rp 62 triliun"],
         reason="The figure is a projection of state revenue from bauxite, and no check in this study tests it."),
    dict(id="G-16", part="nickel trade balance", texts=["surplus mencapai USD13,76 miliar"],
         reason="No check in this study tests this figure, and the claim does not say which products its balance "
                "counts."),
    dict(id="G-16", part="value added multiples", texts=["14 hingga 19 kali lebih tinggi", "470 hingga 780 kali"],
         covered_by="TR-4b"),
    dict(id="G-16", part="roadmap investment", texts=["USD545.3 miliar"],
         reason="The figure is a projection for the roadmap, and no check in this study tests it."),
    dict(id="G-18", part="roadmap projections and investment outside Java",
         texts=["USD618,1 miliar investasi, USD857,6 miliar ekspor, dan USD235,9 miliar nilai tambah",
                "sekitar 75,7% investasi hilirisasi Semester I-2026 yang berada di luar Jawa"],
         reason="The figures are roadmap projections and an investment share, and no check in this study tests "
                "them."),
    dict(id="G-19", part="investment and jobs targets for 2030",
         texts=["Proyeksi investasi hingga USD47,36 miliar dan penyerapan 180.600 tenaga kerja ditargetkan tercapai "
                "pada 2030"],
         reason="The figures are targets for 2030, and no check in this study tests them."),
    dict(id="G-21", part="value added", texts=["Dampak hilirisasi terhadap nilai tambah produk nikel mencapai 10%"],
         reason="No check in this study measures the impact on value added that the figure describes."),
    dict(id="G-23", part="master plan to 2040", texts=["target kita mencapai 618 miliar USD"],
         reason="The figure is a target for 2040, and no check in this study tests it."),
    dict(id="I-01", part="the price part of the rise",
         texts=["less than one third of this increase can be explained by higher global commodity prices"],
         beside=("TR-4a",),
         reason="No check in this study tests this estimate; the volume-and-price check beside it uses other years "
                "(2017-2019 against 2023-2025) and also counts nickel ore and the whole nickel chain."),
]

# Other numeric claims that a check covers (Amendment 3: TR-7b for jobs, TR-4b for processing net of imported inputs,
# TR-7a for profits paid abroad), with what the check covers where the claim holds other figures too.
COVERED = {
    "G-09": ("TR-7b", "the workforce count"), "G-11": ("TR-7b", "the headcounts, not the local share or pay"),
    "P-01": ("TR-7b", "the headcounts"), "P-02": ("TR-7b", "the headcounts"),
    "P-05": ("TR-7b", "the jobs count, not the investment figure"),
    "P-06": ("TR-7b", "the workforce count, not the MHP tonnage or the emissions figure"),
    "A-14": ("TR-7b", "the change in jobs, not the wage or social-security figures"),
    "G-08": ("TR-4b", "the value-added ladder from ore"),
    "A-01": ("TR-7a", "the profits part, not the share of value added or the revenue"),
}
# Records set beside other claims where the study holds the same quantity (keys of BESIDE_FUNCS below). Bank
# Indonesia's equity income paid (SEKI V.4 row 13, TR-7a's y) is not set beside A-01: the saved table's year labels
# do not follow its quarters from 2020 on (2020 holds seven quarter rows, 2022 one), so its yearly sums cannot be read.
BESIDE = {
    "G-09": ("TR-7b",), "G-11": ("TR-7b",), "P-01": ("TR-7b",), "P-02": ("TR-7b",), "P-05": ("TR-7b",),
    "P-06": ("TR-7b",), "A-14": ("TR-7b",), "G-08": ("TR-4b",), "A-08": ("TR-4c",),
    "G-17": ("china_balance_2023",), "G-20": ("ore_imports_2025",), "A-19": ("china_share_2024",),
    "G-24": ("ore_processed",), "I-17": ("nickel_price_2022_2023",), "I-18": ("usgs_2024_2025", "nickel_price_2023"),
    "G-33": ("ore_exports_2020_2022",),
}
WHO_OVERRIDE = {  # who / role where the Who line's first comma does not separate them
    "A-24": ("Michaela G.Y. Lo and others", "University of Kent, University of Greenwich, Universitas Indonesia and "
                                            "others, peer-reviewed, One Earth 7: 2019-2033"),
    "G-16": ("Coordinating Ministry for Economic Affairs (release)",
             "with Airlangga Hartarto, Coordinating Minister for Economic Affairs"),
    "G-26": ("Rosan P. Roeslani", "Minister of Investment and Downstreaming / head of BKPM (ministry release)"),
    "P-03": ("PT IMIP", "press release (citing Central Sulawesi's revenue agency, Bank Indonesia's Central Sulawesi "
                        "office and customs data); Yulius Susanto, Deputy Operations Director"),
    "A-07": ("CREA and CELIOS", "press release; the second piece is Katherine Hasan, analyst, CREA"),
    "A-25": ("Climate Rights International (CRI)", "press release and report \"Nickel Unearthed: The Human and "
                                                   "Climate Costs of Indonesia's Nickel Industry\"; the second piece is "
                                                   "Krista Shennum, researcher, CRI"),
    "P-07": ("PT Vale Indonesia Tbk", "Febriany Eddy, CEO and President Director (release on Vale's site)"),
    "P-08": ("MIND ID (PT Mineral Industri Indonesia (Persero))", "Heri Yusuf, Corporate Secretary"),
}
DATE_OVERRIDE = {  # where the When line's first year is not the claim's date
    "K-24": "quoted 12 December 2023 (the event date is not given)",
    "I-14": "panel proceedings, 2021-2022",
}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Pure rules (tests/test_tr_claims.py feeds them made-up numbers)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def parse_number(s: str, locale: str) -> float:
    """'1,1' (id) -> 1.1; '85,913' (id) -> 85.913; '1.234,5' (id) -> 1234.5; '19.6' (en) -> 19.6; '1,234.5' (en)."""
    s = s.strip()
    if locale == "id":
        return float(s.replace(".", "").replace(",", "."))
    if locale == "en":
        return float(s.replace(",", ""))
    raise ValueError(locale)


def within(figure: float | None, count: float | None, tol: float = TOL) -> bool:
    """Amendment 3's test: the figure is within 5% of the count (the count is the base); a missing or empty count
    cannot be matched."""
    if figure is None or count is None or count <= 0:
        return False
    return abs(figure - count) <= tol * count


def to_usd(idr: float | None, rate: float | None) -> float | None:
    """Rupiah to dollars at a rupiah-per-dollar rate; None without a rate."""
    if idr is None or rate is None or rate <= 0:
        return None
    return idr / rate


def ratio(end: float | None, start: float | None) -> float | None:
    if end is None or start is None or start <= 0:
        return None
    return end / start


def _und(code: str, question: str, reason: str) -> dict:
    return {"outcome": None, "undecided": {"code": code, "question": question}, "outcome_reason": reason}


def decide_value(fig: dict, counts: list[dict], complete) -> dict:
    """fig: years, qualifier, estimate (bool), value_usd. counts: [{'name', 'value_usd', 'year'}]. complete: year ->
    bool (all twelve months in BPS's records). Returns outcome (a WORDS entry or None), undecided, outcome_reason
    (filled by the caller where it needs the figures), hits."""
    years = fig.get("years") or []
    if not years:
        return {"outcome": WORDS[2], "undecided": None, "outcome_reason": None, "hits": []}
    if fig.get("estimate") and not all(complete(y) for y in years):
        return {"outcome": WORDS[3], "undecided": None, "outcome_reason": None, "hits": []}
    if len(years) > 1:
        return {**_und("span", "The claim gives one figure for a span of years; the rule compares a figure with a "
                               "count for one year, and does not say whether a span is matched year by year, as a "
                               "two-year total, or as a yearly average.", None), "hits": []}
    if fig.get("qualifier") in ("more than", "at least", "range"):
        return {**_und("bound", "The claim gives a floor or a range, not one figure; the rule's 5% test is for a "
                                "figure.", None), "hits": []}
    if fig.get("value_usd") is None:
        return {**_und("no rate", "The figure is in rupiah only and no Bank Indonesia annual average rate is saved "
                                  "in the study.", None), "hits": []}
    have = [c for c in counts if c.get("value_usd") is not None]
    if not have:
        return {**_und("no record", f"BPS's records for {years[0]} are not in the study, so no count can be made.",
                       None), "hits": []}
    hits = [c for c in have if within(fig["value_usd"], c["value_usd"])]
    return {"outcome": WORDS[0] if hits else WORDS[1], "undecided": None, "outcome_reason": None, "hits": hits}


def decide_ratio(fig: dict, pairs: list[dict], start_fig: dict, end_fig: dict, complete) -> dict:
    """pairs: [{'name', 'start_usd', 'end_usd'}], one per count; the claim's ratio is held to 5% of each recomputed
    ratio. The endpoints' own year rules apply first, in decide_value's order."""
    sy, ey = start_fig.get("years") or [], end_fig.get("years") or []
    none = {"hits": [], "recomputed": [], "missing": []}
    if not sy or not ey:
        return {"outcome": WORDS[2], "undecided": None, "outcome_reason": None, **none}
    if (start_fig.get("estimate") or end_fig.get("estimate")) and not all(complete(y) for y in sy + ey):
        return {"outcome": WORDS[3], "undecided": None, "outcome_reason": None, **none}
    if len(sy) > 1 or len(ey) > 1:
        return {**_und("span", "An endpoint of the ratio is a span of years.", None), **none}
    rec = [{"name": p["name"], "value": ratio(p.get("end_usd"), p.get("start_usd")),
            "start_usd": p.get("start_usd"), "end_usd": p.get("end_usd")} for p in pairs]
    have = [r for r in rec if r["value"] is not None]
    if not have:
        missing = sorted({y for p in pairs for y, k in ((sy[0], "start_usd"), (ey[0], "end_usd"))
                          if p.get(k) is None}) or [sy[0], ey[0]]
        return {**_und("no record", f"BPS's records for {', '.join(map(str, missing))} are not in the study, so the "
                                    f"ratio cannot be recomputed.", None), "hits": [], "recomputed": rec,
                "missing": missing}
    hits = [r for r in have if within(fig["value"], r["value"])]
    return {"outcome": WORDS[0] if hits else WORDS[1], "undecided": None, "outcome_reason": None, "hits": hits,
            "recomputed": rec, "missing": []}


def check_ran(status: str | None) -> bool:
    return bool(status) and not status.lower().startswith(("not run", "pending"))


def decide_other(states_number: bool, covered_by: str | None, status: str | None) -> dict:
    """Amendment 3, other numeric claims: judged only where a check covers them, and only if the check ran; the
    judgement is the check's own outcome, shown with its figures beside the claim (the page's verdict word stays
    'matches the records' or none). Everything else is 'not tested'."""
    if not states_number:
        return {"outcome": WORDS[4], "check": None, "judged": False}
    if covered_by and check_ran(status):
        return {"outcome": WORDS[1], "check": covered_by, "judged": True}
    if covered_by:
        return {"outcome": WORDS[4], "check": covered_by, "judged": False}
    return {"outcome": WORDS[4], "check": None, "judged": False}


def codes_cover(outer, inner) -> bool:
    """Every code in inner lies under some code in outer."""
    return all(any(c.startswith(o) for o in outer) for c in inner)


def sum_lines(rows, prefixes, value="value_usd") -> float:
    """Sum of the rows (dicts with 'code') under any of the prefixes, each row once however many prefixes hold it."""
    pre = tuple(prefixes)
    return float(sum(r[value] for r in rows if str(r["code"]).startswith(pre)))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# claims.md
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _top_split(s: str, sep: str = ",") -> tuple[str, str]:
    """Split at the first separator outside brackets and quotes."""
    depth, q = 0, None
    for i, ch in enumerate(s):
        if q:
            if ch == q:
                q = None
            continue
        if ch in "\"“":
            q = "\"" if ch == "\"" else "”"
        elif ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        elif ch == sep and depth == 0:
            return s[:i].strip(), s[i + 1:].strip()
    return s.strip(), ""


MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE_RE = re.compile(rf"\b(?:about )?(\d{{1,2}} (?:{MONTHS}) \d{{4}}|(?:{MONTHS}) \d{{4}}|(?:19|20)\d{{2}})\b")


def first_date(s: str) -> str | None:
    m = DATE_RE.search(s or "")
    return m.group(1) if m else None


def side_of(s: str) -> str:
    for side in SIDES:
        if s.startswith(side):
            return side
    raise ValueError(f"unknown side: {s}")


def parse_claims_md(text: str) -> dict[str, dict]:
    """Every entry: id, title, side, theme, who, when, sources (URL and saved copies), quotes (with their saved copy),
    English, states-a-number, the record that could test it, the check line; and section 9's row where there is one."""
    body, _, rest = text.partition("\n## 9. Numeric claims")
    entries: dict[str, dict] = {}
    for block in re.split(r"(?m)^#### ", body)[1:]:
        head, *lines = block.splitlines()
        m = re.match(r"([GKAIP]-\d\d) · (.+)$", head)
        if not m:
            raise ValueError(f"unexpected heading: {head!r}")
        e = {"id": m.group(1), "title": m.group(2), "quotes": [], "sources": [], "english": []}
        saved = None
        for ln in lines:
            if not ln.startswith("- "):
                continue
            key, _, val = ln[2:].partition(": ")
            if key == "URL":
                e["sources"].append({"url": val, "saved": []})
            elif key == "Saved":
                saved = val.strip("`")
                if not e["sources"]:
                    raise ValueError(f"{e['id']}: a saved copy before any URL")
                e["sources"][-1]["saved"].append(saved)
            elif key == "Quote [saved]":
                e["quotes"].append({"text": val, "saved": saved})
            elif key == "English (ours)":
                e["english"].append(val)
            elif key in ("Side", "Theme", "Who", "When and where", "States a number", "Record that could test it",
                         "Check", "Note"):
                e[key] = val
        for k in ("Side", "Theme", "Who", "When and where", "States a number", "Record that could test it", "Check"):
            if k not in e:
                raise ValueError(f"{e['id']}: no {k} line")
        if e["id"] in entries:
            raise ValueError(f"duplicate id {e['id']}")
        entries[e["id"]] = e
    for ln in rest.splitlines():
        m = re.match(r"\| ([GKAIP]-\d\d) \| (.*)$", ln)
        if m and m.group(1) in entries:
            cols = [c.strip() for c in m.group(2).rstrip("|").split(" | ")]
            if len(cols) != 5:
                raise ValueError(f"section 9 row for {m.group(1)}: {len(cols)} columns")
            entries[m.group(1)]["section9"] = dict(zip(("side", "who", "when", "number", "check"), cols))
    return entries


def quote_text(e: dict) -> str:
    return "\n".join(q["text"] for q in e["quotes"])


def check_figures(entries: dict) -> list[str]:
    """Every parsed field of FIGURES and NICKEL_OTHER against the claim's quotes; returns the problems (none: [])."""
    bad = []
    for f in FIGURES:
        e = entries.get(f["id"])
        if e is None:
            bad.append(f"{f['id']}: not in claims.md")
            continue
        q = quote_text(e)
        if f["id"] not in NICKEL_IDS:
            bad.append(f"{f['id']}: not one of Amendment 3's nickel claims")
        for k in ("text", "year_text", "qualifier_text", "estimate_text", "products_text", "rupiah_text",
                  "not_reproduced_text"):
            if f.get(k) and f[k] not in q:
                bad.append(f"{f['id']}#{f['no']}: {k} not in the quote: {f[k]!r}")
        if f["number"] not in f["text"]:
            bad.append(f"{f['id']}#{f['no']}: number {f['number']!r} not in its text")
        if f["scale"] not in f["text"]:
            bad.append(f"{f['id']}#{f['no']}: scale {f['scale']!r} not in its text")
        if abs(parse_number(f["number"], f["locale"]) - f["value"]) > 1e-12:
            bad.append(f"{f['id']}#{f['no']}: {f['number']!r} does not read as {f['value']}")
        if f.get("hi") is not None and (f["hi_number"] not in f["text"] or
                                        abs(parse_number(f["hi_number"], f["locale"]) - f["hi"]) > 1e-12):
            bad.append(f"{f['id']}#{f['no']}: the range's upper figure does not read from its text")
        if f["kind"] == "value":
            if f["scale"] not in SCALES:
                bad.append(f"{f['id']}#{f['no']}: unknown scale")
            for y in f["years"]:
                if f.get("year_from_date"):
                    d = first_date(e["When and where"])
                    if not d or not d.endswith(str(y)):
                        bad.append(f"{f['id']}#{f['no']}: 'this year' is not the statement's year {y}")
                elif str(y) not in f["year_text"]:
                    bad.append(f"{f['id']}#{f['no']}: year {y} not in {f['year_text']!r}")
            if f["years"] and not f.get("year_text"):
                bad.append(f"{f['id']}#{f['no']}: years without year_text")
            if f.get("products") and f["products"] not in NAMED:
                bad.append(f"{f['id']}#{f['no']}: unknown product set")
        else:
            nos = {g["no"]: g for g in FIGURES if g["id"] == f["id"]}
            if f["start"] not in nos or f["end"] not in nos:
                bad.append(f"{f['id']}#{f['no']}: ratio endpoints missing")
    for o in NICKEL_OTHER:
        q = quote_text(entries[o["id"]])
        for t in o["texts"]:
            if t not in q:
                bad.append(f"{o['id']} ({o['part']}): text not in the quote: {t!r}")
    for i in NICKEL_IDS:
        if not any(f["id"] == i for f in FIGURES):
            bad.append(f"{i}: no figure parsed")
    for i in list(COVERED) + list(BESIDE):
        if i not in entries:
            bad.append(f"{i}: not in claims.md")
    if not codes_cover(COUNT_B["codes"], COUNT_A["codes"]):
        bad.append("count (b) does not hold every code of count (a)")
    return bad


def who_role(e: dict) -> tuple[str, str]:
    if e["id"] in WHO_OVERRIDE:
        return WHO_OVERRIDE[e["id"]]
    return _top_split(e["Who"])


def date_of(e: dict) -> str | None:
    if e["id"] in DATE_OVERRIDE:
        return DATE_OVERRIDE[e["id"]]
    s9 = e.get("section9", {}).get("when")
    if s9:
        return s9
    return first_date(e["When and where"])


def parse_step() -> dict:
    """Read claims.md, check every parsed field against the quotes, write claims_parsed.json. No BPS value is read."""
    text = CLAIMS_MD.read_text(encoding="utf-8")
    entries = parse_claims_md(text)
    if len(entries) != 123:
        raise SystemExit(f"claims.md holds {len(entries)} entries, not the 123 Amendment 3 names")
    bad = check_figures(entries)
    if bad:
        raise SystemExit("parsed fields that do not match their quotes:\n  " + "\n  ".join(bad))
    missing = sorted({s for e in entries.values() for src in e["sources"] for s in src["saved"]
                      if not (SAVED_DIR / s).exists()})
    parsed = {
        "what": "Amendment 3's nickel export value claims, parsed: each figure's words, number, unit, year and "
                "products, every text field found in the claim's quotes in docs/trade/research/claims.md",
        "rule": RULE, "source": {"path": str(CLAIMS_MD.relative_to(tc.REPO)), "sha256": sha256_text(text)},
        "checked": {"figures": len(FIGURES), "other_parts": len(NICKEL_OTHER), "problems": 0,
                    "saved_copies_missing_on_this_machine": missing},
        "counts": {"a": COUNT_A, "b": COUNT_B}, "named_sets": NAMED,
        "figures": FIGURES, "nickel_other": NICKEL_OTHER, "covered": COVERED, "beside": BESIDE,
        "entries": {i: {"who": who_role(entries[i])[0], "role": who_role(entries[i])[1], "date": date_of(entries[i]),
                        "side": side_of(entries[i]["Side"]), "quotes": entries[i]["quotes"]} for i in NICKEL_IDS},
        "written": tc.utc_now(),
    }
    tc.write_json(PARSED, parsed)
    tc.log(f"claims parsed: {len(entries)} entries, {len(FIGURES)} nickel figures and {len(NICKEL_OTHER)} other "
           f"parts checked against their quotes; saved copies missing here: {len(missing)}")
    return {"entries": entries, "parsed": parsed}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# BPS's records, through the checks' readers
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
@lru_cache(maxsize=None)
def _manifest(name: str) -> dict:
    p = tc.INPUTS / name / "manifest.json"
    return tc.read_json(p) if p.exists() else {}


def api_served(code: str) -> bool:
    """True if the WebAPI's 8-digit records hold every line under the code (it lies under a listed prefix)."""
    listed = _manifest("bps_api_codes").get("listed_prefixes", [])
    return any(code.startswith(p) for p in listed)


def _dedupe(codes) -> tuple[str, ...]:
    """Drop a code that lies under another code of the set."""
    codes = tuple(dict.fromkeys(codes))
    return tuple(c for c in codes if not any(o != c and c.startswith(o) for o in codes))


def complete_year(y: int) -> bool:
    """All twelve months of the year are in BPS's records (the books before 2023 are whole years)."""
    import tr_bps_data as bd
    if y >= bd.API_FROM:
        return bd.api_year_complete("X", y)
    return True


def bps_exports(codes, year: int, partner_iso3: str | None = None) -> tuple[float | None, str]:
    """BPS's export value (FOB, US$) of every line under the codes in the calendar year, as the checks read it, with
    a description of the record; None where the year cannot be had. A whole chapter that the WebAPI's 8-digit records
    do not hold (72) is read from the WebAPI's chapter table for 2023 onward. partner_iso3: one destination only
    (WebAPI years)."""
    import tr_bps_data as bd
    codes = _dedupe(codes)
    if year >= bd.API_FROM:
        if not bd.api_year_complete("X", year):
            return None, f"{year} is not complete in BPS's records (the WebAPI's months end before December)"
        served = tuple(c for c in codes if api_served(c))
        whole = tuple(c for c in codes if c not in served)
        if any(len(c) != 2 for c in whole):
            raise ValueError(f"codes the WebAPI records do not hold: {whole}")
        total, parts = 0.0, []
        if served:
            if partner_iso3:                       # the reader's own filter, one destination kept
                d = bd.api_codes()
                s = d[(d.flow == "X") & (d.year == year) & d.code.str.startswith(served)]
                total += float(s[s.partner.map(bd.iso3_of_label) == partner_iso3].value_usd.sum())
            else:
                total += bd.annual("X", served, [year])[year]
            parts.append(f"BPS WebAPI (dataexim), 8-digit lines by month, January-December {year} summed, retrieved "
                         f"{_manifest('bps_api_codes').get('retrieved', '?')[:10]}")
        if whole:
            d = bd.api_chapters()
            s = d[(d.flow == "X") & (d.year == year) & d.code.isin(whole)]
            if s.empty:
                return None, f"chapter {', '.join(whole)} for {year} is not in the WebAPI's chapter table"
            if partner_iso3:
                s = s[s.partner.map(bd.iso3_of_label) == partner_iso3]
            total += float(s.value_usd.sum())
            parts.append(f"BPS WebAPI (dataexim), chapter {', '.join(whole)} yearly total {year}, retrieved "
                         f"{_manifest('bps_api_chapters').get('retrieved', '?')[:10]}")
        return total, "; ".join(parts)
    if partner_iso3:
        return None, "the annual books give codes without destinations"
    v = bd.annual("X", codes, [year])[year]
    chapters = sorted({c[:2] for c in codes})
    if v is None:
        return None, (f"BPS's records for {year} are not in the study: no annual book's {year} table by HS code "
                      f"for chapter {', '.join(chapters)} matched the book's printed chapter totals when read")
    books = sorted({bd.CHOICES.get(f"x_hs {year} {ch}", "?") for ch in chapters})
    names = ", ".join(f"Ekspor {b[1:5]}" if b[:1] == "X" else b for b in books)
    return v, (f"BPS, Statistik Perdagangan Luar Negeri Indonesia, {names} (annual book, volume I), table by HS "
               f"code, checked against the book's chapter totals")


def bps_imports(codes, year: int, measure: str = "value_usd", partner_iso3: str | None = None) -> float | None:
    import tr_bps_data as bd
    if year < bd.API_FROM or not bd.api_year_complete("M", year):
        return None
    codes = _dedupe(codes)
    if not all(api_served(c) for c in codes):
        raise ValueError(f"codes the WebAPI records do not hold: {codes}")
    if not partner_iso3:
        return bd.annual("M", codes, [year], measure)[year]
    d = bd.api_codes()
    s = d[(d.flow == "M") & (d.year == year) & d.code.str.startswith(codes)]
    return float(s[s.partner.map(bd.iso3_of_label) == partner_iso3][measure].sum())


def make_count(spec: dict, year: int) -> dict:
    v, rec = bps_exports(spec["codes"], year)
    return {"name": spec["name"], "codes": list(spec["codes"]), "value_usd": v, "year": year, "record": rec}


def consistency() -> dict:
    """The counts against what the checks used: TR-4a's V (ore plus the chain, window means) and TR-4b's X (the chain
    by year); the WebAPI's two tables against each other; the books' code rows against their chapter tables."""
    import tr_bps_data as bd
    out = {}
    a4 = tc.read_json(tc.CHECKS / "TR-4a.json")["value"]
    for key, w in (("V_before", tc.TR4A["before"]), ("V_after", tc.TR4A["after"])):
        ys = range(w[0], w[1] + 1)
        mine = sum(bps_exports(tuple(tc.NICKEL_ORE) + COUNT_A["codes"], y)[0] for y in ys) / len(ys)
        out[f"TR-4a {key}"] = {"check": a4[key], "ours": mine, "rel_diff": abs(mine - a4[key]) / a4[key]}
    b4 = tc.read_json(tc.CHECKS / "TR-4b.json")["value"]["X_usd"]
    for y, v in b4.items():
        mine = bps_exports(COUNT_A["codes"], int(y))[0]
        out[f"TR-4b X {y}"] = {"check": v, "ours": mine, "rel_diff": abs(mine - v) / v}
    for y in (2023, 2024, 2025):
        d = bd.api_chapters()
        ch = d[(d.flow == "X") & (d.year == y)]
        c75 = float(ch[ch.code == "75"].value_usd.sum())
        c72 = float(ch[ch.code == "72"].value_usd.sum())
        m75 = bps_exports(("75",), y)[0]
        sub72 = bps_exports(("720260", "7218", "7219", "7220", "7221", "7222", "7223"), y)[0]
        out[f"WebAPI {y}: chapter 75, chapter table against 8-digit lines"] = {
            "chapter_table": c75, "lines": m75, "rel_diff": abs(c75 - m75) / c75 if c75 else None}
        out[f"WebAPI {y}: the chain's chapter-72 lines within chapter 72"] = {
            "chapter_72": c72, "chain_lines": sub72, "inside": sub72 <= c72 * (1 + 1e-9)}
    for y in range(2015, 2023):
        tab = bd.by_chapter("X", [y])[y].get("72")
        lines = bps_exports(("72",), y)[0]
        out[f"book {y}: chapter 72, code rows against the chapter table"] = {
            "chapter_table": tab, "lines": lines,
            "rel_diff": abs(tab - lines) / tab if tab and lines is not None else None}
    worst = max(v["rel_diff"] for k, v in out.items() if k.startswith("TR-4"))
    out["_verdict"] = ("the counts equal the checks' values" if worst < 1e-9 else
                       f"MISMATCH with the checks (largest relative difference {worst:.3g})")
    return out


# ── records set beside the other claims ──────────────────────────────────────────────────────────────────────
def _check(cid: str) -> dict:
    return tc.read_json(tc.CHECKS / f"{cid}.json")


def beside_tr7b() -> list[dict]:
    j = _check("TR-7b")
    v, src = j["value"], j.get("reported", {}).get("sources", {})
    rec = "BPS, Keadaan Angkatan Kerja di Indonesia (Sakernas, August): " + "; ".join(
        f"{k}: {s}" for k, s in sorted(src.items()))
    return [{"name": "people working whose main industry is manufacturing, Central Sulawesi, Southeast Sulawesi and "
                     "North Maluku together (labour survey, August)", "value": v["sum_2014"], "unit": "people",
             "year": 2014, "record": rec},
            {"name": "the same, August 2025", "value": v["sum_2025"], "unit": "people", "year": 2025, "record": rec},
            {"name": "rise, 2014 to 2025", "value": v["rise"], "unit": "people", "year": None, "record": "TR-7b"}]


def beside_tr4b() -> list[dict]:
    j = _check("TR-4b")
    return [{"name": "nickel-chain exports less imported smelter inputs, over the value of the ore processed at its "
                     "2017-2019 export price, all in constant dollars", "value": r, "unit": "times",
             "year": int(y), "record": "TR-4b (BPS exports and imports, ESDM's ore processed at home, MUV)"}
            for y, r in sorted(j["value"]["R"].items())]


def beside_tr4a() -> list[dict]:
    j = _check("TR-4a")
    return [{"name": "share of the rise in nickel export value (ore plus the nickel chain) that the rise in nickel "
                     "mined explains, 2017-2019 against 2023-2025", "value": j["value"]["share"], "unit": "share",
             "year": None, "record": "TR-4a (BPS exports, USGS nickel content of mine output)"},
            {"name": "the part that follows the world nickel price, same years", "unit": "share",
             "value": j.get("reported", {}).get("price_part"), "year": None,
             "record": "TR-4a, reported (World Bank Pink Sheet nickel price)"}]


def beside_tr4c() -> list[dict]:
    j = _check("TR-4c")
    s = j["value"]["share"]
    return [{"name": "the battery side's share of nickel-chain and lithium-ion cell exports, by value",
             "value": s.get("2025"), "unit": "share", "year": 2025, "record": "TR-4c (BPS exports)"}]


def beside_china_balance_2023() -> list[dict]:
    import tr_check_basket as tb
    x = tb.bps_partner_rows("exports_by_destination").get("tiongkok", {}).get(2023)
    m = tb.bps_partner_rows("imports_by_origin").get("tiongkok", {}).get(2023)
    rec = "BPS statistics tables: exports by destination (MTAxMCMx) and imports by origin (MTAzNiMx)"
    return [{"name": "exports to China", "value": x * 1e6 if x is not None else None, "unit": "US$", "year": 2023,
             "record": rec},
            {"name": "imports from China", "value": m * 1e6 if m is not None else None, "unit": "US$", "year": 2023,
             "record": rec},
            {"name": "balance with China", "value": (x - m) * 1e6 if None not in (x, m) else None, "unit": "US$",
             "year": 2023, "record": rec}]


def beside_ore_imports_2025() -> list[dict]:
    t = bps_imports(tc.NICKEL_ORE, 2025, "netweight_kg")
    ph = bps_imports(tc.NICKEL_ORE, 2025, "netweight_kg", "PHL")
    rec = "BPS WebAPI (dataexim), imports of 2604 by month and origin, 2025 summed"
    return [{"name": "nickel ore imported (2604), net weight", "value": t / 1000.0 if t is not None else None,
             "unit": "tonnes", "year": 2025, "record": rec},
            {"name": "the Philippines' share of that weight", "value": ph / t if t else None, "unit": "share",
             "year": 2025, "record": rec}]


def beside_china_share_2024() -> list[dict]:
    out = []
    for c in (COUNT_A, COUNT_B):
        tot, rec = bps_exports(c["codes"], 2024)
        cn, _ = bps_exports(c["codes"], 2024, "CHN")
        out.append({"name": f"China's share of exports of {c['name']}", "value": cn / tot if tot else None,
                    "unit": "share", "year": 2024, "record": rec + " (by destination)"})
    return out


def beside_ore_processed() -> list[dict]:
    rows = {int(r["year"]): r for r in csv.DictReader(open(tc.INPUTS / "lakin" / "nickel_ore_processed.csv"))}
    return [{"name": "nickel ore processed at home", "value": float(rows[y]["value"]) * 1e6, "unit": "tonnes",
             "year": y, "record": "ESDM, Laporan Kinerja Ditjen Minerba (LAKIN)"} for y in (2023, 2024) if y in rows]


def _nickel_price() -> dict[int, float]:
    return {int(r["year"]): float(r["usd_per_tonne"])
            for r in csv.DictReader(open(tc.INPUTS / "pinksheet" / "nickel_nominal.csv"))}


def beside_nickel_price_2022_2023() -> list[dict]:
    p = _nickel_price()
    rec = "World Bank Pink Sheet, nickel (LME cathodes), annual average"
    return [{"name": "nickel price, change 2022 to 2023", "value": p[2023] / p[2022] - 1, "unit": "share",
             "year": 2023, "record": rec}]


def beside_nickel_price_2023() -> list[dict]:
    p = _nickel_price()
    return [{"name": "nickel price, 2023 average", "value": p[2023], "unit": "US$ per tonne", "year": 2023,
             "record": "World Bank Pink Sheet, nickel (LME cathodes), annual average"}]


def beside_usgs_2024_2025() -> list[dict]:
    q = tc.USGS_NI_T
    return [{"name": "Indonesia's nickel mine output, change 2024 to 2025 (2025 an estimate)",
             "value": q[2025] / q[2024] - 1, "unit": "share", "year": 2025,
             "record": "USGS Mineral Commodity Summaries 2026, as TR-4a reads it"}]


def beside_ore_exports_2020_2022() -> list[dict]:
    out = []
    for y in (2020, 2021, 2022):
        v, rec = bps_exports(tc.NICKEL_ORE, y)
        out.append({"name": "nickel ore exports (2604), all destinations", "value": v, "unit": "US$", "year": y,
                    "record": rec})
    return out


BESIDE_FUNCS = {"TR-7b": beside_tr7b, "TR-4b": beside_tr4b, "TR-4a": beside_tr4a, "TR-4c": beside_tr4c,
                "china_balance_2023": beside_china_balance_2023,
                "ore_imports_2025": beside_ore_imports_2025, "china_share_2024": beside_china_share_2024,
                "ore_processed": beside_ore_processed, "nickel_price_2022_2023": beside_nickel_price_2022_2023,
                "nickel_price_2023": beside_nickel_price_2023, "usgs_2024_2025": beside_usgs_2024_2025,
                "ore_exports_2020_2022": beside_ore_exports_2020_2022}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Building the entries
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def usd_text(v: float | None) -> str:
    if v is None:
        return "none"
    if abs(v) >= 1e9:
        return f"US${v / 1e9:.1f} bn" if abs(v) >= 1e10 else f"US${v / 1e9:.2f} bn"
    return f"US${v / 1e6:.1f} million"


def bi_rate(year: int | None) -> tuple[float | None, str]:
    """Bank Indonesia's annual average rupiah rate: none is saved in the study (data/revamp/inputs/seki/ holds only
    SEKI V.4 row 13), and nothing is downloaded."""
    return None, ("no Bank Indonesia annual average rate is saved in the study (data/revamp/inputs/seki/ holds only "
                  "SEKI table V.4, row 13); none was downloaded")


def base_fields(e: dict) -> dict:
    who, role = who_role(e)
    return {"id": e["id"], "side": side_of(e["Side"]), "side_as_written": e["Side"], "who": who, "role": role,
            "who_line": e["Who"], "date": date_of(e), "when_where": e["When and where"], "title": e["title"],
            "theme": e["Theme"], "quote": e["quotes"], "english": " ".join(e["english"]) or None,
            "source": [{"url": s["url"], "saved": s["saved"]} for s in e["sources"]],
            "states_a_number": e["States a number"], "record_named": e["Record that could test it"],
            "bears_on": sorted(set(re.findall(r"TR-\w+", e["Check"]))), "check_line": e["Check"]}


def figure_block(f: dict, rate: float | None = None) -> dict:
    if f["kind"] == "ratio":
        return {"text": f["text"], "value": f["value"], "unit": "times", "currency": None, "figure_usd": None,
                "rate": None, "qualifier": None}
    full = f["value"] * SCALES[f["scale"]]
    usd = full if f["currency"] == "USD" else to_usd(full, rate)
    return {"text": f["text"], "value": f["value"], "unit": UNIT_WORDS[f["scale"]], "currency": f["currency"],
            "figure_usd": usd, "rate": rate if f["currency"] == "IDR" else None,
            "qualifier": f.get("qualifier"), "qualifier_text": f.get("qualifier_text"),
            "range_hi": f.get("hi"), "rupiah_beside": f.get("rupiah_text"),
            "estimate_text": f.get("estimate_text")}


def count_specs(f: dict) -> list[dict]:
    return [NAMED[f["products"]]] if f.get("products") else [COUNT_A, COUNT_B]


def reason_value(f: dict, d: dict, counts: list[dict]) -> str:
    y = (f.get("years") or [None])[0]
    if d["outcome"] == WORDS[2]:
        return "The claim names no year, so the figure is shown and not scored."
    if d["outcome"] == WORDS[3]:
        return (f"The figure is a target or projection for {y}, a year BPS's records do not yet complete, so it is "
                f"shown and not scored.")
    if d.get("undecided"):
        code = d["undecided"]["code"]
        if code == "span":
            ys = f["years"]
            return (f"The claim gives one figure for {ys[0]} and {ys[-1]} together, so it is shown beside each "
                    f"year's record without a verdict.")
        if code == "bound":
            v = f["value"] * SCALES[f["scale"]]
            words = {"more than": f"a floor, more than {usd_text(v)},", "at least": f"a floor, at least {usd_text(v)},",
                     "range": f"a range, {usd_text(v)} to {usd_text((f.get('hi') or 0) * SCALES[f['scale']])},"}
            return (f"The claim gives {words[f['qualifier']]} rather than one figure, so it is shown beside the {y} "
                    f"record without a verdict.")
        if code == "no record":
            if y is not None and y < 2023:
                return (f"BPS's records for {y} are not in this study, as no annual book's {y} table matched its "
                        f"printed totals when read, so no count is shown beside the figure.")
            return f"BPS's records for {y} are not complete, so no count is shown beside the figure."
        return "No count can be set beside the figure."
    tail = ""
    if f.get("not_reproduced_text"):
        tail = "; the claim's unnamed part of chapter 73 cannot be reproduced and is left out of the count"
    if d["outcome"] == WORDS[0]:
        hits = " and ".join(f"{c['name']} ({usd_text(c['value_usd'])})" for c in d["hits"])
        return f"BPS's {y} exports of {hits} are within 5% of the figure{tail}."
    have = [c for c in counts if c["value_usd"] is not None]
    parts = " and ".join(f"{usd_text(c['value_usd'])} for {c['name']}" for c in have)
    if len(have) == 1:
        return f"BPS's {y} exports were {parts}, not within 5% of the figure{tail}."
    return f"BPS's {y} exports were {parts}, neither within 5% of the figure{tail}."


def reason_ratio(f: dict, d: dict, ys: tuple) -> str:
    if d["outcome"] == WORDS[2]:
        return "An endpoint of the ratio names no year, so it is shown and not scored."
    if d["outcome"] == WORDS[3]:
        return "An endpoint of the ratio is a target or projection, so it is shown and not scored."
    if d.get("undecided"):
        if d["undecided"]["code"] == "no record":
            yy = " and ".join(map(str, d.get("missing") or ys))
            return (f"BPS's records for {yy} are not in this study, as no annual book's table for that year matched "
                    f"its printed totals when read, so the ratio cannot be recomputed.")
        return "The ratio's endpoints cannot be set against single years, so it is shown without a verdict."
    note = f"; {f['note']}" if f.get("note") else ""
    rs = " and ".join(f"{r['value']:.1f} times for {r['name']}" for r in d["recomputed"] if r["value"] is not None)
    verdict = "within" if d["outcome"] == WORDS[0] else "not within"
    return f"Recomputed from BPS's counts, {ys[1]} over {ys[0]} is {rs}, {verdict} 5% of the claim's {f['value']:g}{note}."


def nickel_entries(e: dict, n_total: int, count_cache) -> list[dict]:
    figs = [f for f in FIGURES if f["id"] == e["id"]]
    by_no = {f["no"]: f for f in figs}
    out = []
    for f in figs:
        ent = {**base_fields(e), "figure_no": f["no"], "n_figures": n_total, "kind": "nickel export value"}
        if f["kind"] == "value":
            rate, rate_src = (bi_rate(f["years"][0] if f["years"] else None) if f["currency"] == "IDR"
                              else (None, None))
            fb = figure_block(f, rate)
            if f["currency"] == "IDR":
                fb["rate_source"] = rate_src
            fig = {"years": f["years"], "qualifier": f.get("qualifier"), "estimate": bool(f.get("estimate_text")),
                   "value_usd": fb["figure_usd"]}
            counts = []
            if f["years"] and not (fig["estimate"] and not all(complete_year(y) for y in f["years"])):
                for y in f["years"]:
                    counts += [count_cache(s, y) for s in count_specs(f)]
            d = decide_value(fig, counts, complete_year)
            prod = f.get("products")
            ent.update({
                "figure": fb, "year": f["years"][0] if len(f["years"]) == 1 else None, "years": f["years"],
                "year_text": f.get("year_text"),
                "products": {"as_named": f.get("products_text"), "set": prod,
                             "codes": list(NAMED[prod]["codes"]) if prod else None,
                             "rule": NAMED[prod]["about"] if prod else
                             "no products named: set against counts (a) and (b)"},
                "counts": counts, "ratio": None, "outcome": d["outcome"], "undecided": d["undecided"],
                "outcome_reason": reason_value(f, d, counts), "check": None, "check_status": None,
                "not_reproduced": f.get("not_reproduced_text"), "beside": []})
        else:
            s, t = by_no[f["start"]], by_no[f["end"]]
            ys = (s["years"][0] if len(s["years"]) == 1 else None, t["years"][0] if len(t["years"]) == 1 else None)
            pairs = []
            if None not in ys:
                ss, ts = count_specs(s), count_specs(t)
                if len(ss) == len(ts):
                    for a, b in zip(ss, ts):
                        ca, cb = count_cache(a, ys[0]), count_cache(b, ys[1])
                        name = a["name"] if a is b else f"{a['name']} ({ys[0]}) and {b['name']} ({ys[1]})"
                        pairs.append({"name": name, "start_usd": ca["value_usd"], "end_usd": cb["value_usd"],
                                      "start_record": ca["record"], "end_record": cb["record"]})
            sf = {"years": s["years"], "estimate": bool(s.get("estimate_text"))}
            tf = {"years": t["years"], "estimate": bool(t.get("estimate_text"))}
            d = decide_ratio({"value": f["value"]}, pairs, sf, tf, complete_year)
            ent.update({
                "figure": figure_block(f), "year": None, "years": [y for y in ys if y is not None],
                "year_text": None,
                "products": {"as_named": None, "set": None, "codes": None,
                             "rule": "the ratio's endpoints use the counts of the figures it joins"},
                "counts": [], "ratio": {"figure": f["value"], "start_year": ys[0], "end_year": ys[1],
                                        "start_figure_no": f["start"], "end_figure_no": f["end"],
                                        "recomputed": d.get("recomputed", []), "pairs": pairs,
                                        "note": f.get("note")},
                "outcome": d["outcome"], "undecided": d["undecided"],
                "outcome_reason": reason_ratio(f, d, ys), "check": None, "check_status": None,
                "not_reproduced": None, "beside": []})
        out.append(ent)
    return out


def other_entry(e: dict, part: dict | None, n_total: int, no: int, statuses: dict) -> dict:
    states = e["States a number"].lower().startswith("yes")
    cid = e["id"]
    if part is not None:
        covered = part.get("covered_by")
        beside_keys = part.get("beside", (covered,) if covered else ())
        what = None
        fig = {"text": " … ".join(part["texts"]), "part": part["part"]}
    else:
        covered, what = COVERED.get(cid, (None, None))
        beside_keys = BESIDE.get(cid, ())
        fig = {"text": e["States a number"].split(": ", 1)[1] if states and ": " in e["States a number"] else None}
    status = statuses.get(covered) if covered else None
    d = decide_other(states or part is not None, covered, status)
    beside = []
    for k in beside_keys:
        beside += BESIDE_FUNCS[k]()
    if d["outcome"] == WORDS[1] and covered == "TR-7b":
        b = _check("TR-7b")["value"]
        reason = (f"The study's check on jobs{', which covers ' + what + ',' if what else ''} found that "
                  f"{status[0].lower() + status[1:]}: the labour survey counted {b['sum_2014']:,.0f} manufacturing "
                  f"workers in the three nickel provinces in August 2014 and {b['sum_2025']:,.0f} in August 2025.")
    elif d["outcome"] == WORDS[1] and covered == "TR-4b":
        r = _check("TR-4b")["value"]["R"]
        rs = ", ".join(f"{v:.1f} times in {y}" for y, v in sorted(r.items()))
        reason = (f"The study's check on processing after imported inputs, which nets out the inputs that these "
                  f"ratios do not, found it {status[0].lower() + status[1:]}: {rs}.")
    elif covered:
        reason = (f"The study's check on profits paid abroad, which would cover {what}, was not run because BPS's "
                  f"monthly records give too few quarters, so the claim is not tested." if covered == "TR-7a" else
                  "The check that covers this claim was not run, so the claim is not tested.")
    elif part is not None and part.get("reason"):
        reason = part["reason"]
    elif not states:
        reason = "The claim states no figure, so there is nothing to set beside the records."
    elif beside:
        reason = "No check in this study tests this claim; the record beside it shows what BPS or the study holds."
    else:
        reason = "No check in this study tests this claim, and the study holds no record of the same figure."
    return {**base_fields(e), "figure_no": no, "n_figures": n_total,
            "kind": "other figure" if (states or part is not None) else "no figure",
            "figure": fig, "year": None, "years": [], "year_text": None,
            "products": None, "counts": [], "ratio": None, "outcome": d["outcome"], "undecided": None,
            "outcome_reason": reason, "check": d["check"], "check_status": status if covered else None,
            "not_reproduced": None, "beside": beside}


def rupiah_use() -> str:
    """Which nickel figures would need Bank Indonesia's rate: rupiah only, with a year."""
    need = [f"{f['id']} figure {f['no']}" for f in FIGURES if f.get("currency") == "IDR" and f["years"]]
    if need:
        return "needed for " + ", ".join(need) + "; without a saved rate they are not converted"
    idr = [f"{f['id']} figure {f['no']}" for f in FIGURES if f.get("currency") == "IDR"]
    return ("needed for no scored figure: the nickel claims' rupiah-only figures (" + ", ".join(idr) + ") name no "
            "year, and every other rupiah figure comes with the claim's own dollar figure")


def series(count_cache) -> dict:
    years = list(range(2014, 2026))
    a = {y: count_cache(COUNT_A, y) for y in years}
    b = {y: count_cache(COUNT_B, y) for y in years}
    return {"years": years,
            "nickel_chain_usd": {y: a[y]["value_usd"] for y in years},
            "nickel_chain_plus_chapter_72_usd": {y: b[y]["value_usd"] for y in years},
            "record": {y: {"nickel_chain": a[y]["record"], "nickel_chain_plus_chapter_72": b[y]["record"]}
                       for y in years},
            "codes": {"nickel_chain": list(COUNT_A["codes"]), "nickel_chain_plus_chapter_72": list(COUNT_B["codes"])},
            "note": "Exports, FOB, US$, calendar years. 2026 is left out: BPS's records end in September 2026."
                    + "".join(f" {y} is empty: no annual book's {y} table matched its printed totals when read."
                              for y in years if a[y]["value_usd"] is None)}


def build(entries: dict, count_cache, statuses: dict) -> list[dict]:
    rows = []
    for cid, e in entries.items():
        if cid in NICKEL_IDS:
            others = [o for o in NICKEL_OTHER if o["id"] == cid]
            n = len([f for f in FIGURES if f["id"] == cid]) + len(others)
            ents = nickel_entries(e, n, count_cache)
            for i, o in enumerate(others, start=len(ents) + 1):
                ents.append(other_entry(e, o, n, i, statuses))
            rows += ents
        else:
            rows.append(other_entry(e, None, 1, 1, statuses))
    return rows


def run_step() -> dict:
    p = parse_step()
    entries = p["entries"]
    cache: dict = {}

    def count_cache(spec, y):
        k = (tuple(spec["codes"]), y)
        if k not in cache:
            cache[k] = make_count(spec, y)
        return {**cache[k], "name": spec["name"]}

    cons = consistency()
    if not cons["_verdict"].startswith("the counts equal"):
        raise SystemExit(f"STOP: {cons['_verdict']}")
    statuses = {c: _check(c)["status"] for c in ("TR-4a", "TR-4b", "TR-4c", "TR-7a", "TR-7b")}
    rows = build(entries, count_cache, statuses)
    for r in rows:
        if r["outcome"] is not None and r["outcome"] not in WORDS:
            raise SystemExit(f"{r['id']}: outcome {r['outcome']!r} is not one of the rule's words")
    tally: dict = {}
    for r in rows:
        k = r["outcome"] or "undecided"
        tally[k] = tally.get(k, 0) + 1
    rate, rate_src = bi_rate(None)
    doc = {
        "about": {
            "what": "Amendment 3's claims set beside BPS's records: every claim in docs/trade/research/claims.md, one "
                    "entry per figure, with the counts, the outcome and its reason",
            "rule": RULE, "claims_source": p["parsed"]["source"], "parsed_table": str(PARSED.relative_to(tc.CASE)),
            "outcome_words": list(WORDS), "tolerance": TOL,
            "counts": {"a": COUNT_A, "b": COUNT_B}, "named_sets": NAMED,
            "complete_years": [y for y in range(2015, 2027) if complete_year(y)],
            "incomplete_years": [y for y in range(2015, 2027) if not complete_year(y)],
            "no_record_years": [y for y in range(2011, 2015)
                                if bps_exports(COUNT_A["codes"], y)[0] is None],
            "rupiah_rate": {"rate": rate, "source": rate_src, "used_for": rupiah_use()},
            "checks_read": statuses, "consistency": cons,
            "undecided": [{"id": r["id"], "figure_no": r["figure_no"], "figure": r["figure"].get("text"),
                           "question": r["undecided"]["question"]} for r in rows if r["undecided"]],
            "outcome_counts": tally, "entries": len(rows), "claims": len(entries),
            "code_md5": tc.code_hashes(), "versions": tc.versions(), "written_utc": tc.utc_now(),
        },
        "series": series(count_cache),
        "claims": rows,
    }
    tc.write_json(OUT_JSON, doc)
    OUT_README.write_text(readme(doc), encoding="utf-8")
    tc.log("claims beside the records: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
    return doc


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def readme(doc: dict) -> str:
    a = doc["about"]
    und = "\n".join(f"- {u['id']} figure {u['figure_no']} («{u['figure']}»): {u['question']}" for u in a["undecided"])
    tally = "\n".join(f"- {k}: {v}" for k, v in sorted(a["outcome_counts"].items()))
    def num(v):
        if isinstance(v, float):
            return f"{v:,.0f}" if abs(v) >= 1e6 else f"{v:.3g}"
        return str(v)
    cons = "\n".join(f"- {k}: " + ", ".join(f"{kk} {num(vv)}" for kk, vv in v.items())
                     for k, v in a["consistency"].items() if k != "_verdict")
    nr = a.get("no_record_years") or []
    return f"""# Claims beside the records (trade case, Amendment 3)

`claims_vs_records.json` sets every claim in `docs/trade/research/claims.md` beside BPS's records, by the owner's
rule: {RULE}. It is written by `cases/trade-complexity/pipeline/tr_claims.py run` (parse first with `parse`), which
reads BPS's records through the readers the checks use (`tr_bps_data.py`). Written {a['written_utc']}.

## Outcome words

Only these, as the rule gives them; the page's verdict word is "matches the records", or none.

- **matches the records**: the claim's figure is within 5% of a count for the same year (|figure − count| ≤ 5% of the
  count). A ratio claim is held to 5% of the ratio recomputed from a count at its two endpoints.
- **beside the records**: no verdict word; the record's figures are shown beside the claim. For a nickel export value
  figure: not within 5% of any count. For another figure that a check covers (TR-7b jobs, TR-4b processing net of
  imported inputs): the check's own outcome is the judgement, in `check` and `check_status`, and its figures are in
  `beside`.
- **not scored: no year**: the claim names no year.
- **not scored: estimate or projection**: an estimate, target or projection for a year not yet complete in BPS's
  records (2026: the data end in September).
- **not tested**: another figure no check covers, or covered by a check that was not run (TR-7a), or a claim that
  states no figure. The record is in `beside` where the study holds the same quantity.
- **cannot be reproduced**: kept as a word of the rule; no whole figure needs it. The one part Amendment 3 names as
  not reproducible, the "part of chapter 73" in G-14's total, is recorded in that entry's `not_reproduced`.
- **null, with `undecided`**: the rule cannot decide the figure as written; the entry says why, and the owner decides.

Counts in this run:
{tally}

## How each count is made

Exports, FOB, US$, by calendar year, from BPS:
- 2023-2025: the WebAPI's monthly 8-digit lines (`data/revamp/inputs/bps_api_codes`), January-December summed; a year
  counts only with all twelve months. Chapter 72 as a whole is not among the WebAPI lines the study holds, so it comes
  from the WebAPI's yearly chapter table (`bps_api_chapters`), and the lines inside chapter 72 are not counted twice.
- 2015-2022: BPS's annual books (*Statistik Perdagangan Luar Negeri Indonesia*, Ekspor, volume I), the table by HS
  code, from the latest book holding the year whose chapter rows add up to its printed chapter total.
- {', '.join(map(str, nr)) or 'none'}: no count. No annual book's table for {'those years' if len(nr) > 1 else 'that year'}
  passed that check, so the record is not in the study.
- Every line under a listed code belongs to it; a line is counted once however many listed codes hold it.

The counts:
- **(a) the nickel chain**: {', '.join(COUNT_A['codes'])}. {COUNT_A['about']}.
- **(b) the nickel chain plus all of chapter 72**: {', '.join(COUNT_B['codes'])}. {COUNT_B['about']}.
- **Named by the claim** (Amendment 3): the IMF (I-01): 2604, 720260, 750110, 750120; Faisal Basri (A-02): all of
  chapter 72 for 2022, and HS 2604 for his 2014 figure, which names it; the coordinating ministry deputy's total
  (G-14): all of chapter 72 plus 7501; the same claim's matte (750110) and MHP (750120) figures.
- Claims that name no products are set against (a) and (b); "matches the records" when within 5% of either.

The figures equal what the checks used for the same codes and years ({a['consistency']['_verdict']}):
{cons}

Rupiah: {a['rupiah_rate']['source']}. It is {a['rupiah_rate']['used_for']}.

## Fields of each entry (`claims`)

One entry per figure; a claim with several figures has several entries under the same `id`, ordered by `figure_no`
(`n_figures` in all). Claims without a figure, and other claims, have one entry.

- `id`, `title`: the claim's id and heading in claims.md.
- `side`: Government, Campaign 2024, Critics and analysts, International or Company; for grouping only, never shown as
  a label on a finding. `side_as_written`: the line as claims.md gives it.
- `who`, `role`: the speaker or author and their role, split from claims.md's Who line (`who_line`, in full).
- `date`: when the claim was made; `when_where`: claims.md's line.
- `quote`: the exact quote(s), each with the saved copy it was checked against (`saved`, under
  `cases/trade-complexity/data/research-2026-11-30/claims/`); `english`: claims.md's translation (ours), if any.
- `source`: each URL with its saved copies.
- `kind`: "nickel export value" (Amendment 3's 18 claims), "other figure", or "no figure".
- `figure`: `text` (the exact words holding the figure), `value` (as written), `unit` (billion, million, trillion or
  times), `currency` (USD or IDR), `figure_usd` (the full US$ amount; for rupiah, converted, with `rate` and
  `rate_source`), `qualifier` (about, more than, at least, range) with `qualifier_text` and `range_hi`,
  `rupiah_beside` (a rupiah figure the claim gives beside its dollar figure; never converted), `estimate_text`.
  Other figures: `text` (claims.md's summary of the numbers, or the exact words for a nickel claim's other figure) and
  `part`.
- `year`: the calendar year the figure names (null for none or for a span); `years`: every year named;
  `year_text`: the words naming it.
- `products`: `as_named` (the claim's words), `set` (a named set's key), `codes`, `rule`.
- `counts`: each count for the figure's year(s): `name`, `codes`, `value_usd` (null where the record cannot be had),
  `year`, `record` (which BPS table it came from).
- `ratio`: for a ratio claim: `figure`, `start_year`, `end_year`, the figures it joins, `recomputed` (each count's
  ratio, with its start and end values), `pairs`, `note`.
- `outcome`, `outcome_reason` (one plain sentence for the page), `undecided` (null, or `code` and `question`).
- `check`: the TR check that covers the figure, if any; `check_status`: its outcome label from
  `data/checks/<id>.json`. `bears_on`: every check claims.md's Check line names; `check_line`: that line.
- `beside`: records set beside another figure: `name`, `value`, `unit`, `year`, `record`.
- `not_reproduced`: the claim's words for a part the records cannot reproduce (G-14's part of chapter 73).
- `states_a_number`, `record_named`: claims.md's lines.

## `series`

The two counts by year, 2014-2025 (2014 empty, 2026 left out), with the record of each value, so the page can draw
them: `nickel_chain_usd`, `nickel_chain_plus_chapter_72_usd`, `record`, `codes`.

## `about`

The rule, the counts and named sets, the complete and incomplete years, the rupiah note, the checks' statuses read,
the consistency figures, the undecided list, the outcome counts, code hashes and versions.

## Not decided (for the owner)

{und or '- none'}
"""


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "parse":
        parse_step()
    elif step == "run":
        run_step()
    else:
        raise SystemExit(__doc__)
