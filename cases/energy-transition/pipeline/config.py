"""Energy Transition, Measured: configuration and the pre-registered checks.

The plan is docs/proposal-energy-transition.md (draft 1.1). It fixed the checks and their pass marks on
9 October 2026 (WIB), in commits 24b225b and e588bfb, before any data was loaded for analysis. This
file writes the same checks in the form the code reads, with the identifiers G-T1 to G-T8 (the plan's
G-1 to G-8; the letter keeps them apart from other cases' checks). How the plan's words are computed,
where it leaves a choice, is in definitions.py, each entry stamped with the time it was written.
Nothing that computes an index value or a check may run while any threshold is None
(require_thresholds).
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REPO = ROOT.parents[1]
RAW = DATA / "raw"
CASE = "energy-transition"
SLUG = "energy"
PLAN = "docs/proposal-energy-transition.md"
PREREG_COMMITS = ("24b225b", "e588bfb")   # the plan, with its pass marks, before any data was loaded

# ── years ──────────────────────────────────────────────────────────────────────────────────────────
YEARS = (2015, 2025)        # the open record
BASE_YEAR = 2019            # "since 2019" in the plan: before the captive-coal build-up, a full TROPOMI year
CAPACITY_YEAR = 2024        # the latest Statistik Ketenagalistrikan edition (2025 not yet published)
POPULATION_YEAR = 2025      # the only year after 2020 that BPS's API gives by province (amendment A5)
NO2_YEARS = (2018, 2025)    # TEMIS starts May 2018; 2025 is the last full year

# ── official statistics and trackers (verified 8-9 October 2026; plan, section 3) ──────────────────
BPS = {
    "electricity_distributed": {"var": 859, "what": "electricity distributed by province (GWh)", "years": (2014, 2024)},
    "population_province": {"var": 2781, "what": "population by province and sex, 2025 (amendment A5)", "years": (2025, 2025)},
    "grdp_industry_current_q": {"var": 2268, "what": "provincial GDP by industry, current prices, quarterly",
                                "years": (2010, 2025)},
}
BPS_NOTICE = "Layanan ini menggunakan API Badan Pusat Statistik (BPS)"   # required on every page that shows BPS data

ESDM = {
    "statistik_ketenagalistrikan": {"editions": (2019, 2024), "what": "installed capacity by plant type by province, "
                                    "PLN and non-PLN (captive IUPTLS included); electrification ratio by province"},
    "heesi": {"edition": 2025, "what": "renewable capacity by technology by province; EV charging"},
    "geoportal": "https://geoportal.esdm.go.id",
}
CLIMATE_TRACE = {"api": "https://api.climatetrace.org/v6/assets", "country": "IDN", "sector": "power",
                 "version": "v5.11.0 (September 2026)", "licence": "CC BY 4.0"}
GEM_SUMMARIES = {
    "coal_plants_by_country": "1_6AkrRZOn3ZXhSV9O6tZnX-m7aJsfG9HiQ_iEqBkbW8",
    "captive_coal_by_sector": "1xnFBS4W6MRF0qmTnn3SyacvTaYlkUKIXTJdGhX0lZpo",
    "coal_mines_indonesia_by_province": "1HEnPldyDOEaZNsfmVjZBV9VWQM2_dip_eLiTzuwkZng",
    "coal_mine_workforce_by_country": "11bPLEcIg6uFcDp1ekLhIe5w4_GQkj2ISqd0i870L9J4",
}
GEM_SHEET_CSV = "https://docs.google.com/spreadsheets/d/{id}/export?format=csv"
EMBER_YEARLY = "https://storage.googleapis.com/emb-prod-bkt-publicdata/public-downloads/yearly_full_release_long_format.csv"
DJPK = {"tkdd": "https://djpk.kemenkeu.go.id/portal/data/tkdd", "apbd": "https://djpk.kemenkeu.go.id/portal/data/apbd"}
CREA_REPORT = ("https://energyandcleanair.org/wp/wp-content/uploads/2026/08/"
               "EN-CREA_IDN-NOx-hotspots-Mapping-the-invisible.pdf")
CELIOS_ETRI_2026 = ("https://celios.co.id/wp-content/uploads/2026/03/"
                    "CELIOS_Energy-Transition-Readiness-Index_English-Version.pdf")

# ── satellite and derived layers ──────────────────────────────────────────────────────────────────
TEMIS_NO2 = {"url": "https://d1qb6yzwaaq4he.cloudfront.net/tropomi/no2/{y}/{m:02d}/no2_{y}{m:02d}.asc.gz",
             "first": (2018, 5), "cell_deg": 0.125, "units": "1e13 molecules/cm2", "undef": -999,
             "window": {"lon": (94.0, 142.0), "lat": (-12.0, 8.0)}}
NIGHTLIGHTS_CASE = REPO / "cases" / "nightlights-pulse" / "data"
XU_MINES = {"zenodo": "22922125", "file": "Global_mine_polygons_74726_version3.zip", "licence": "CC BY 4.0",
            "note": "version 3 (23 September 2026), which adds each polygon's disturbance and reclamation table"}
TZSAM = {"zenodo": "11368204", "file": "2024Q1_final_analysis_polygons.csv", "licence": "CC BY-NC 4.0"}
FLARING = ("https://thedocs.worldbank.org/en/doc/b34e0c054bb3fe3695e70154c28eef3f-0400072026/related/"
           "Flare-Volume-Estimates-by-individual-Flare-Location-2012-2025.xlsx")
ADM1 = "https://github.com/wmgeolab/geoBoundaries/raw/main/releaseData/gbOpen/IDN/ADM1/geoBoundaries-IDN-ADM1.geojson"

# ── the sources of NO2 the checks look at (plan, sections 4-5) ────────────────────────────────────
NO2_SOURCE = {"source_block": 3, "ring_km": (60.0, 100.0)}       # 3x3 cells' maximum; ring median 60-100 km out
LISTED_MW = 300            # coal-burning plants of 300 MW or more in Climate TRACE make the source list
CLUSTER_KM = 15.0          # plants closer than this are one source (a complex or a park)
LARGE_MW = 1000            # G-T1 and G-T2 look at sources of 1,000 MW or more
# The four nickel parks whose captive coal came online after 2019 (plan, G-4); coordinates as CREA's
# Table A1 gives them (Mapping the invisible, August 2026, appendix).
NICKEL_PARKS = [
    {"id": "morowali", "name": "Morowali (IMIP)", "province": "72", "lat": -2.8862, "lon": 122.1645, "crea_rank": 8},
    {"id": "weda_bay", "name": "Weda Bay (IWIP)", "province": "82", "lat": 0.4931, "lon": 128.0469, "crea_rank": 24},
    {"id": "obi", "name": "Obi Island", "province": "82", "lat": -1.5319, "lon": 127.4430, "crea_rank": 27},
    {"id": "konawe", "name": "Konawe", "province": "74", "lat": -3.8929, "lon": 122.4308, "crea_rank": 20},
]
SURALAYA = {"name": "Suralaya", "lat": -5.8885, "lon": 106.0318,
            "cut": "output cut by 1,600 MW from 29 August 2023 during Jakarta's smog (reported)"}

# ── the index (plan, section 4, phase 3) ──────────────────────────────────────────────────────────
PILLARS = {
    "A": {"name": "Clean power built", "direction": "higher is better", "indicators": {
        "A1": "renewable capacity per 1,000 people (MW, latest edition, all owners)",
        "A2": "renewable share of the province's installed capacity, all owners",
        "A3": "renewable capacity added since 2019 per 1,000 people"}},
    "B": {"name": "Fossil burning", "direction": "lower is better", "indicators": {
        "B1": "coal capacity per 1,000 people, captive included",
        "B2": "coal capacity added since 2019 per 1,000 people",
        "B3": "change in excess NO2 over the province's sources, 2019 to 2025",
        "B4": "gas flared (million m3, latest year)"}},
    "C": {"name": "Access", "direction": "higher is better", "indicators": {
        "C1": "electrification ratio",
        "C2": "electricity distributed per person (kWh)"}},
}
EXPOSURE = {
    "X1": "natural-resource revenue sharing (oil, gas, coal and minerals) as a share of the province's and its "
          "regencies' revenue",
    "X2": "mining's share of provincial GDP (current prices)",
    "X3": "operating coal mine capacity (million tonnes a year)",
}
WINSOR = (0.05, 0.95)      # extremes capped at the 5th and 95th percentiles before 0-100 scaling
OVERALL = "mean of A, C and (100 - B), equal weights; shown only if G-T8 passes"

# ── seen before the checks were written (disclosed; plan, section 3) ──────────────────────────────
DISCLOSED = (
    "TEMIS NO2 for August 2025 at five places, source vs ring (1e13 molecules/cm2): Morowali 450 vs 40, Suralaya 695 "
    "vs 116, Paiton 532 vs 68, Jakarta 1,109 vs 144, Weda Bay 76 vs 37",
    "WEF Energy Transition Index 2026 (Indonesia 54th, 57.8); Ember 2024 shares (coal 61.48%, clean 18.09%); ESDM's "
    "2025 renewable shares (15.75% primary, 16.3% electricity)",
    "GEM's summaries (coal plants by status, coal mines by province) and Climate TRACE's Indonesian plant list",
    "ESDM Statistik Ketenagalistrikan 2024 national capacity (100,649 MW; PLN 47,409; non-PLN 53,240) and non-PLN "
    "coal in Central Sulawesi (5,715 MW) and North Maluku (5,490 MW)",
    "CREA's 29 sources with their NOx estimates (Table A1), read after the plan fixed the checks, to confirm G-3 "
    "could be tested",
    "the research reports' summaries of CELIOS's indices",
)

# ── the checks, with pass marks (THE PRE-REGISTRATION, from the plan, section 5) ──────────────────
GATES = [
    {"id": "G-T1", "name": "NO2 sees the large sources",
     "threshold": {"excess_ratio": 1.30, "share": 0.80, "min_months": 12, "min_sources": 5},
     "rule": "sources are coal-burning plants or parks of 1,000 MW or more, operating before 2023; a source is seen "
             "when its 2023-2025 mean NO2 at the source is at least 1.30 times the median of its ring 60-100 km out; "
             "passes if at least 80% of sources are seen, fails otherwise; inconclusive if fewer than 5 sources have "
             "12 or more months with data"},
    {"id": "G-T2", "name": "NO2 rises with size",
     "threshold": {"rho": 0.40, "min_sources": 8},
     "rule": "across G-T1's sources, Spearman rho between capacity and excess NO2 (source minus ring, 2023-2025 "
             "mean) is at least 0.40 (passes), else fails; inconclusive if fewer than 8 sources"},
    {"id": "G-T3", "name": "Agreement with CREA",
     "threshold": {"rho": 0.50, "match_km": 20.0, "min_matched": 8},
     "rule": "for sources in both lists (ours and CREA's 29, matched within 20 km), Spearman rho between our "
             "2018-2025 mean excess NO2 and CREA's NOx estimate is at least 0.50 (passes), else fails; not testable "
             "if fewer than 8 sources match"},
    {"id": "G-T4", "name": "Captive coal growth is visible",
     "threshold": {"parks_up": 3, "of": 4, "min_months": 6},
     "rule": "at each of the four nickel parks (Morowali, Weda Bay, Obi, Konawe), excess NO2 is higher in 2025 than "
             "in 2019: passes if this holds at 3 or more parks; inconclusive if it holds at fewer than 3 but a park "
             "without 6 months of data in 2019 or 2025 could still make it 3; fails otherwise"},
    {"id": "G-T5", "name": "A known cut at Suralaya",
     "threshold": {"drop": 0.15},
     "rule": "Suralaya's September 2023 excess NO2 is at least 15% below the mean of September 2022 and September "
             "2024: passes (the cut is seen); otherwise fails (not seen); inconclusive if any of the three months "
             "lacks data at the source or its ring"},
    {"id": "G-T6", "name": "Lights follow electricity",
     "threshold": {"rho_levels": 0.85, "rho_growth": 0.40},
     "rule": "across the 34 provinces, Spearman rho between the year's flare-masked night-light total and "
             "electricity distributed is at least 0.85 in every year from 2015 to 2024 that BPS publishes, and "
             "growth from 2015 to 2024 correlates at rho of at least 0.40: passes if both hold, else fails"},
    {"id": "G-T7", "name": "Solar farms are found",
     "threshold": {"min_mw": 5.0, "within_km": 1.0, "share": 0.70, "min_known": 5},
     "rule": "known ground-mounted solar plants of 5 MW or more operating by end-2023 (ESDM's geoportal, plus "
             "Cirata); passes if TZ-SAM (Q1 2024) has a solar polygon within 1 km of at least 70% of them, else "
             "fails; inconclusive if fewer than 5 plants are known"},
    {"id": "G-T8", "name": "The ranking survives other weights",
     "threshold": {"rho": 0.80},
     "rule": "Spearman rho between the equal-weight overall ranking and each alternative (weights from principal "
             "components; each pillar left out in turn; ranks in place of 0-100 scaling) is at least 0.80 for every "
             "alternative (passes), else fails and the pages show the three pillars without a single ranking"},
]
OUTCOME_STATUS = {"passes": "pass", "fails": "fail", "inconclusive": "disclosed", "not_testable": "disclosed"}

# Descriptive, with no pass mark (plan, section 5): never counted as checks.
DESCRIPTIVE = {
    "D-1": "CELIOS's provincial readiness scores for 2024 (Village ETRI 2026) beside our pillars, Spearman rho",
    "D-2": "ESDM's, Ember's and IESR's renewable shares, with what each counts and how much of the gap each "
           "difference explains",
}

# Wording rule: the pages describe what was measured. They do not say that a plant, a company, a
# province or an agency broke a rule, and a failed check is published with what it rules out.


def require_thresholds() -> None:
    """Refuse to compute an index value or a check until every pass mark is fixed."""
    missing = [g["id"] for g in GATES if g["threshold"] is None]
    if missing:
        raise SystemExit(f"pass marks not fixed for {missing}: write them into config.GATES and commit first")
