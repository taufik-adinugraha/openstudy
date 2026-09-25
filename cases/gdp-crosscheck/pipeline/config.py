"""GDP cross-check: configuration, and (once fixed) the pre-registered checks.

The proposal is docs/proposal-gdp-crosscheck.md. At this stage the checks have their shape but
NO pass marks: `threshold` is None in every gate, and nothing that compares an indicator with
official GDP may run while any is None (require_thresholds). The pass marks are written in after
the data is loaded and its coverage recorded (coverage.py), and before any comparison; the commit
that fills them in is the pre-registration.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REPO = ROOT.parents[1]
RAW = DATA / "raw"

# ── the official figures (what is checked) ───────────────────────────────────────────
# BPS web API, national domain 0000. Verified 2026-09-25 (proposal, section 3).
OFFICIAL = {
    "gdp_industry_q":   {"var": 65,   "what": "GDP by industry, quarterly, constant and current prices"},
    "gdp_growth_q":     {"var": 104,  "what": "GDP growth, quarterly"},
    "gdp_expend_q_a":   {"var": 1956, "what": "GDP by expenditure, quarterly"},
    "gdp_expend_q_b":   {"var": 1955, "what": "GDP by expenditure, quarterly (second table)"},
    "pdrb_industry_q_a": {"var": 2267, "what": "provincial GDP by industry, quarterly"},
    "pdrb_industry_q_b": {"var": 2268, "what": "provincial GDP by industry, quarterly (second table)"},
    "pdrb_expend_q_a":  {"var": 533,  "what": "provincial GDP by expenditure, quarterly"},
    "pdrb_expend_q_b":  {"var": 534,  "what": "provincial GDP by expenditure, quarterly (second table)"},
    "gdp_growth_a":     {"var": 291,  "what": "GDP growth, annual"},
}
OFFICIAL_YEARS = (2010, 2026)

# ── independent evidence from BPS tables ─────────────────────────────────────────────
INDICATORS_BPS = {
    "ports_interisland_m": {"var": 68,   "what": "cargo loaded/unloaded, inter-island, 5 main ports, monthly"},
    "ports_international_m": {"var": 2348, "what": "cargo loaded/unloaded, international, 4 main ports, monthly"},
    "ibs_index_m":         {"var": 2077, "what": "production index, large and medium manufacturing, monthly (2010=100)"},
    "ibs_index_q":         {"var": 2084, "what": "production index, large and medium manufacturing, quarterly"},
    "imk_province_q":      {"var": 401,  "what": "small and micro manufacturing growth by province, quarterly"},
    "electricity_prov_a":  {"var": 859,  "what": "electricity distributed by province, annual (GWh)"},
    "pln_class_a":         {"var": 314,  "what": "PLN sales by customer class, annual (GWh)"},
    "mining_a":            {"var": 508,  "what": "mining output (coal, nickel ore, ...), annual"},
    "vehicles_a":          {"var": 57,   "what": "registered vehicles by type, annual"},
}
INDICATOR_YEARS = (2006, 2026)

# IMF PortWatch: AIS-based port calls and trade volume, daily, no key (verified 2026-09-25).
PORTWATCH = {
    "daily": "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0/query",
    "ports": "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/PortWatch_ports_database/FeatureServer/0/query",
    "country_iso3": "IDN",
}

# ── seen before the checks were written (disclosed) ──────────────────────────────────
DISCLOSED = (
    "BPS year-on-year GDP growth revisions 2022-2026 (small: 2022Q2 5.44 -> 5.46, 2023Q1 5.03 -> 5.04)",
    "GDP growth 2026Q1 5.61% and Q2 5.29%, and Jawa Timur 2026Q2 +5.72%",
    "PLN electricity sales +3.7% in 2025 against reported GDP growth of about 5.1%",
    "tax revenue +24.1% January-August 2026, much of it administrative (Coretax, refunds)",
    "one sample value from each indicator source, taken to confirm access (proposal, section 3)",
)

# ── the checks, with pass marks (THE PRE-REGISTRATION) ───────────────────────────────
# Fixed 2026-09-25 after loading the data and reading only its coverage and labels, before any
# official figure was compared with any indicator. Set by the analyst under the user's standing
# instruction; the user reviews them later, and any change after results is a dated amendment.
#
# Design (a departure from the proposal's single national index, decided before any comparison):
# each official SECTOR is paired with the independent measure of the same activity, because a
# composite of factory output and port cargo cannot stand for services. Every sector check uses
# the same rule:
#   1. growth = year-on-year, as BPS publishes it (var 104, y-on-y) for official figures; the
#      indicator's own year-on-year change in its level (quarters from months by summing).
#   2. fit official = a + b * indicator by OLS over TRAIN (2011-2019); COVID years 2020-2021 are
#      shown but used in neither fit nor test.
#   3. over TEST (2022 onward, every period available), m = mean of (official - fitted).
#   4. outcome:  agrees        |m| <= margin and the gap is not significant (p >= 0.05)
#                disagrees     |m| >  margin and significant (p < 0.05, two-sided; Newey-West
#                              errors, 4 lags quarterly, 1 annual)
#                inconclusive  anything else
#      status: agrees -> pass, disagrees -> fail, inconclusive -> disclosed.
# Margins are set by what would change an interpretation, not by any fitted spread: about a
# fifth of the sector's usual growth for manufacturing; wider where the indicator covers only
# part of the sector or is annual and noisy. They are fixed here and not revisited.
TRAIN = (2011, 2019)
EXCLUDED = (2020, 2021)
TEST_FROM = 2022
ALPHA = 0.05

SECTOR_PAIRS = {
    "G-G1": {"sector": "Industri Pengolahan Non Migas (non-oil and gas manufacturing)",
             "indicator": "ibs_index_q, the all-industry total row (large and medium manufacturing production index)",
             "freq": "quarterly", "margin_pp": 1.0},
    "G-G2": {"sector": "Angkutan Laut (sea transport); sensitivity: H. Transportasi dan Pergudangan",
             "indicator": "ports_interisland_m, tonnes loaded + unloaded at the five main ports, summed to quarters; "
                          "sensitivity adds ports_international_m from 2018",
             "freq": "quarterly", "margin_pp": 2.0},
    "G-G3": {"sector": "D. Pengadaan Listrik dan Gas (electricity and gas)",
             "indicator": "electricity_prov_a summed over provinces (electricity distributed, GWh)",
             "freq": "annual", "margin_pp": 1.5},
    "G-G4": {"sector": "2. Pertambangan Batubara dan Lignit (coal mining); second clause: "
                       "3. Pertambangan Bijih Logam (metal ores) against nickel ore tonnage",
             "indicator": "mining_a 'Batu Bara' tonnes; 'Bijih Nikel' tonnes",
             "freq": "annual", "margin_pp": {"coal": 3.0, "metal_ores": 5.0}},
}

GATES = [
    {"id": "G-G1", "name": "Manufacturing", "threshold": {"margin_pp": 1.0, "alpha": ALPHA},
     "rule": "official non-oil manufacturing growth vs the large-and-medium factory output index: the 2022+ gap from "
             "the 2011-2019 relation is within 1.0 point and not significant (agrees), beyond it and significant "
             "(disagrees), else inconclusive"},
    {"id": "G-G2", "name": "Sea transport", "threshold": {"margin_pp": 2.0, "alpha": ALPHA},
     "rule": "official sea-transport growth vs cargo at the five main ports, same rule, margin 2.0 points"},
    {"id": "G-G3", "name": "Electricity", "threshold": {"margin_pp": 1.5, "alpha": ALPHA},
     "rule": "official electricity-and-gas growth vs electricity distributed, annual, same rule, margin 1.5 points"},
    {"id": "G-G4", "name": "Mining", "threshold": {"margin_pp": {"coal": 3.0, "metal_ores": 5.0}, "alpha": ALPHA},
     "rule": "official coal-mining growth vs coal tonnes (margin 3.0) and metal-ore mining vs nickel ore tonnes "
             "(margin 5.0), annual, same rule; the check agrees only if both clauses agree, disagrees if either "
             "disagrees, else inconclusive"},
    {"id": "G-G5", "name": "Provinces", "threshold": {"agree_rho": 0.3, "disagree_rho": 0.1},
     "rule": "each year, the Spearman rank correlation across provinces between electricity-distributed growth and "
             "official provincial GDP growth (constant prices, annual); over 2022+ the median is >= 0.3 (agrees), "
             "<= 0.1 (disagrees), else inconclusive; the 2012-2019 median is shown beside it"},
    {"id": "G-G6", "name": "Household spending", "threshold": {"band_sd": 2.0, "agree_share": 0.8, "disagree_share": 0.6},
     "rule": "for each province, gap = nominal growth of household consumption in provincial GDP minus nominal growth "
             "of Susenas spending per person (the gap absorbs population growth); a province is in band when its "
             "2022+ mean gap lies within its 2012-2019 mean +/- 2 SD; share in band >= 80% agrees, < 60% disagrees, "
             "else inconclusive; the national series is shown beside it"},
    {"id": "G-G7", "name": "Trade as partners record it", "threshold": {"band_sd": 2.0},
     "rule": "ratio of partners' recorded imports from Indonesia (CIF) to Indonesia's recorded exports (FOB), yearly; "
             "every 2022+ year within the 2012-2019 mean +/- 2 SD agrees; two or more years outside disagrees; "
             "one year outside is inconclusive"},
    {"id": "G-G8", "name": "Steadiness", "threshold": {"ratio_floor": 0.5},
     "rule": "for manufacturing (G-G1 pair) and sea transport (G-G2 pair): ratio of the standard deviation of official "
             "growth to that of the indicator's growth, 2015-2019 and 2022+ against 2011-2014; a ratio falling below "
             "half its 2011-2014 value in either later period, for both pairs, disagrees (official growth became much "
             "steadier than its evidence); for neither pair agrees; else inconclusive"},
]
OUTCOME_STATUS = {"agrees": "pass", "disagrees": "fail", "inconclusive": "disclosed"}

# Wording rule for every page: a "disagrees" outcome says the evidence and the official figure
# part company here, and lists the honest reasons that could explain it (method changes, the part
# of the sector the indicator does not cover, breaks on the indicator's side) before anything
# else. No page says an official figure is wrong.


def require_thresholds() -> None:
    """Refuse to compare anything with official GDP until every pass mark is fixed."""
    missing = [g["id"] for g in GATES if g["threshold"] is None]
    if missing:
        raise SystemExit(f"pass marks not fixed for {missing}: write them into config.GATES and commit "
                         "(the pre-registration) before any comparison runs")
