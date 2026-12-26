"""Shared constants and helpers for the smoke-and-health case (spec/spec-2026-10.md, frozen in 560a721).

Every number below that decides a result is copied from the spec; nothing here may change after a result is seen.
A change made before a result is seen goes under the spec's Amendments first, dated, with a reason.

Where things live (cases/haze-health/data/ is git-ignored):
- data/raw/<source>/       downloads as they came, each folder with manifest.json (URL, access time, bytes, SHA-256)
- data/inputs/<name>/      small tidy inputs parsed from raw files (never results), each with a manifest
- data/derived/<product>/  regency x day tables and kept daily cell fields made on the VM (never results)
- data/unread/             tables that hold health counts: written by the VM, opened only in the order of scoring
- data/checks/<id>.json    one record per gate, check or measure: inputs, versions, code hashes and outcome
- data/register/           the hand-built 2026 school-order register and its saved evidence
- data/releases/           Kemenkes's and BNPB's dated releases (table + saved copies)

The laptop collects what the spec's Operations list for the laptop; the research VM pulls the products once, on or
after 1 December 2026 (run_vm_december.sh); the gates and checks then run on the laptop in the order of scoring
(hh_score.py). No module prints a value that answers a question.
"""
from __future__ import annotations

import contextlib
import csv
import hashlib
import json
import math
import os
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
PIPELINE = CASE / "pipeline"
SPEC_DIR = CASE / "spec"
SPEC_MD = SPEC_DIR / "spec-2026-10.md"
SPEC = "cases/haze-health/spec/spec-2026-10.md (frozen in 560a721, with its dated amendments)"
DATA = CASE / "data"
RAW = DATA / "raw"
INPUTS = DATA / "inputs"
DERIVED = DATA / "derived"
UNREAD = DATA / "unread"
CHECKS = DATA / "checks"
REGISTER = DATA / "register"
RELEASES = DATA / "releases"
RESEARCH = DATA / "research-2026-10-29"
LAPTOP_LOGS = DATA / "logs"
VM_LOGS = Path.home() / "logs" / "haze-health"
HEAVY_LOCK = Path.home() / "locks" / "heavy.lock"
BUCKET_PATH = "cases/haze-health/data"            # gs://raw-data-open-study/<this>/ (spec: "What goes where")

UA = "openstudy.id research (non-commercial; https://openstudy.id)"   # spec "Polite access"
NEVER_FETCH = ("antaranews.com",)                 # spec: never fetched
BY_HAND_ONLY = ("asmc.asean.org", "bmkg.go.id")   # spec: read by hand, no robots or scraping

# exit codes shared by the steps and the runners
OK, ERROR, STOP, NOT_YET = 0, 1, 3, 4

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Window, days, draws (spec "Definitions, fixed now")
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
WINDOW_MD = ((7, 1), (10, 31))                    # 1 July to 31 October, 123 days
WINDOW_DAYS_N = 123
PULL_FROM_MD = (6, 29)                            # every product is pulled from 29 June (lag days for (A))
PAST_REPORT_END_MD = (11, 30)                     # 1 July-30 November reported for past seasons only
COVERAGE_MIN = 0.95                               # a product enters a season's work with >= 95% of its days
SEASONS = (2015, 2019, 2023, 2026)
COMPARED = (2015, 2019, 2023)                     # Q1-1..Q1-3 set 2026 against these
BASELINE_YEAR = 2025                              # SKDR's only earlier year with ISPA
YEAR_1997 = 1997
VM_RUN_EARLIEST = date(2026, 12, 1)               # decision 13: one VM session on or after 1 December 2026
MEDIAN_HALF_SPAN = 7                              # quiet-year median: same calendar day +- 7
SG_UTC_OFFSET_H = 8
SEED = 20261030
N_BOOT = 2000
CI = (2.5, 97.5)                                  # 95% percentile intervals
BLOCK_DAYS = 7                                    # daily series
BLOCK_WEEKS_ID = 3                                # weekly series in Indonesia
BLOCK_WEEKS_SG = 4                                # Singapore, within each year

# k = position in the order of the spec's tables (G-1 is 1 ... Q8-1 is 30); measures follow in the order of the
# "Measured, not judged" list (they draw nothing in this spec; numbered only so every generator is fixed).
CHECK_ORDER = ("G-1", "G-2", "G-3", "G-4", "G-5", "G-6", "G-7",
               "Q1-1", "Q1-2", "Q1-3", "Q2-1", "Q2-2",
               "Q3-1", "Q3-2", "Q3-3", "Q4-1", "Q4-2",
               "Q5-1", "Q5-2",
               "Q6-1", "Q6-2", "Q6-3", "Q6-4", "Q6-5",
               "Q7-1", "Q7-2", "Q7-3", "Q7-4", "Q7-5",
               "Q8-1",
               "M-1", "M-2", "M-3", "M-4", "M-5", "M-6", "M-7", "M-8",
               "PT-2", "PT-3", "PT-4", "PT-5", "PT-6", "PT-7", "PT-8")
assert CHECK_ORDER.index("Q8-1") + 1 == 30


def rng(check_id: str):
    """numpy.random.default_rng([20261030, k]) with k the check's position in the spec's tables."""
    import numpy as np
    return np.random.default_rng([SEED, CHECK_ORDER.index(check_id) + 1])


def window(year: int) -> tuple[date, date]:
    (m0, d0), (m1, d1) = WINDOW_MD
    return date(year, m0, d0), date(year, m1, d1)


def days(a: date, b: date) -> list[date]:
    return [a + timedelta(n) for n in range((b - a).days + 1)]


def window_days(year: int) -> list[date]:
    out = days(*window(year))
    assert len(out) == WINDOW_DAYS_N
    return out


def in_window(d: date) -> bool:
    a, b = window(d.year)
    return a <= d <= b


def pull_days(year: int) -> list[date]:
    """29 June to 31 October: what every product is pulled for."""
    return days(date(year, *PULL_FROM_MD), window(year)[1])


def local_day(t_utc: datetime, offset_h: float) -> date:
    """The local calendar day of a UTC time stamp at a fixed offset (WIB 7, WITA 8, WIT 9, Singapore 8)."""
    if t_utc.tzinfo is not None:
        t_utc = t_utc.astimezone(timezone.utc).replace(tzinfo=None)
    return (t_utc + timedelta(hours=offset_h)).date()


# ── epidemiological weeks: Sunday to Saturday, numbered as Kemenkes and Singapore number them ─────────────────
# Week 1 is the Sunday-to-Saturday week that holds at least four days of January (the MMWR rule). Checked against
# the SKDR report text "Data s.d M45 (2 s.d. 8 November 2025)": week 45 of 2025 is 2-8 November 2025.
def epi_week_start(year: int, week: int) -> date:
    jan1 = date(year, 1, 1)
    sunday = jan1 - timedelta((jan1.weekday() + 1) % 7)          # the Sunday on or before 1 January
    if (jan1 - sunday).days >= 4:                                   # that week has fewer than 4 January days
        sunday += timedelta(7)
    return sunday + timedelta(7 * (week - 1))


def epi_week_of(d: date) -> tuple[int, int]:
    """(epi year, week number) of a day."""
    for y in (d.year + 1, d.year, d.year - 1):
        w1 = epi_week_start(y, 1)
        if d >= w1:
            return y, (d - w1).days // 7 + 1
    raise ValueError(d)


def epi_week_days(year: int, week: int) -> list[date]:
    s = epi_week_start(year, week)
    return [s + timedelta(i) for i in range(7)]


assert epi_week_start(2025, 45) == date(2025, 11, 2)
assert epi_week_of(date(2025, 11, 8)) == (2025, 45)


def season_weeks(year: int, week_days: dict[int, list[date]] | None = None) -> list[int]:
    """The season's data weeks: those with at least 4 of their 7 days inside the window. week_days gives each data
    week's dates as the SKDR reports state them (spec: data weeks take their dates from the reports); without it,
    the epi-week calendar is used."""
    out = []
    for w in range(1, 53):                       # the July-October window never reaches week 53
        ds = (week_days or {}).get(w) or epi_week_days(year, w)
        if sum(in_window(d) and d.year == year for d in ds) >= 4:
            out.append(w)
    return out


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Places
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
BOX = dict(lon0=94.5, lon1=141.5, lat0=-11.5, lat1=7.5)                    # the box
CRIPPA_DOMAIN = dict(lon0=93.0, lon1=137.0, lat0=-11.5, lat1=15.5)        # Q7-1, as the saved paper states it
CAMSR_AREA = dict(lon0=93.0, lon1=141.5, lat0=-11.5, lat1=15.5)           # CAMS-R pull: box and Crippa's domain
ADM2 = REPO / "cases" / "poverty-map" / "data" / "boundaries" / "adm2.parquet"   # HDX COD-AB, CC BY-IGO
ADM2_RECODE = REPO / "cases" / "poverty-map" / "data" / "adm2_recode.csv"
WATER_NAMES = ("Danau", "Danau Toba", "Waduk Cirata")                       # the four "Danau" units, Toba, Cirata
PALANGKA_RAYA = "6271"                                                      # Kota Palangka Raya (BPS code)
AERONET_SITES = {"Palangkaraya": (113.946240, -2.227990), "Jambi": (103.641563, -1.632445),
                 "Pontianak": (109.190860, 0.075380), "Singapore": (103.780383, 1.297667)}
RECEPTORS = AERONET_SITES                       # "the four receptors" (VIIRS Deep Blue, OMI, M-6; TROPOMI Q6-3)
NATURAL_EARTH = "Natural Earth 1:10m admin-0 countries (public domain)"


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def provinces() -> list[dict]:
    rows = read_csv(SPEC_DIR / "provinces-2026-10.csv")
    assert len(rows) == 38
    return rows


def province_offsets() -> dict[str, float]:
    return {r["bps_prov_code"]: float(r["utc_offset_h"]) for r in provinces()}


def kemenkes_seven() -> list[str]:
    return [r["bps_prov_code"] for r in provinces() if r["kemenkes_seven"] == "yes"]


def fire_provinces() -> list[str]:
    return [r["bps_prov_code"] for r in provinces() if r["fire_province"] == "yes"]


def placebo_excluded() -> list[str]:
    return [r["bps_prov_code"] for r in provinces() if r["placebo_excluded"] == "yes"]


SOUTH_PAPUA = "95"
assert len([r for r in read_csv(SPEC_DIR / "provinces-2026-10.csv") if r["kemenkes_seven"] == "yes"]) == 7


def papua_parent() -> dict[str, str]:
    """2022 Papua provinces -> the province their regencies belonged to before 2022 (the boundary file's prefix)."""
    out: dict[str, set] = {}
    for r in read_csv(SPEC_DIR / "papua-regencies-2026-10.csv"):
        out.setdefault(r["bps_prov_code"], set()).add(r["codab_code"][:2])
    return {p: sorted(v)[0] for p, v in out.items() if len(v) == 1}


def airports() -> list[dict]:
    return read_csv(SPEC_DIR / "airports-2026-10.csv")


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Thresholds and the air index
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
T_DECIDE = 55.0                     # Indonesia's 24-hour standard (PP 22/2021, Lampiran VII): decides
T_WHO = 15.0                        # WHO 2021 24-hour guideline: smoke-driven days only, decides nothing
T_IT3 = 37.5                        # WHO interim target 3, at Singapore
T_STV = 250.4                       # top of "Sangat Tidak Sehat", reported
ISPU_PM25_BREAKS = (15.5, 55.4, 150.4, 250.4)    # ISPU 50/100/200/300 (P.14/2020), re-read from the gazette at run
MONITOR_MIN_HOURS = 18              # a monitor's daily mean (75% rule, P.14/2020)
NEA_MIN_REGIONS = 3                 # an hour's PM2.5 is valid with at least 3 of 5 regions
PSI_HAZE = 100                      # a PSI haze day: any hourly 24-hour PSI reading above 100 in any region
MERRA2_SO4_TO_PM = 132.14 / 96.06   # ammonium sulphate from sulphate

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Fire counts and quiet years
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
FIRE_YEARS = tuple(range(2003, 2026))
FIRE_COUNTRIES = ("Indonesia", "Malaysia", "Brunei", "Singapore", "Timor-Leste", "Papua_New_Guinea")
FIRMS_URL = "https://firms.modaps.eosdis.nasa.gov/data/country/modis/{year}/modis_{year}_{country}.csv"
FIRE_MIN_CONFIDENCE = 30            # the fire case's cleaning
FIRE_DROP_TYPES = (1, 2, 3)         # where the field exists
QUIET_EXCLUDED = (2015, 2019, 2020, 2023)
QUIET_MAX, QUIET_MIN = 5, 3
CLUSTER_CELL_DEG, CLUSTER_MIN_DETECTIONS = 0.25, 10      # M-4's fire cluster

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Products (spec table "Products")
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
PRODUCTS = ("MERRA-2", "CAMS-F", "CAMS-R", "GEOS-CF")       # PM2.5 products (GEOS-CF = v1 to its end, v2 for 2026)
PM_PRODUCTS_2026 = ("MERRA-2", "CAMS-F", "GEOS-CF")         # CAMS-R is never compared with 2026
TIE_ORDER = ("MERRA-2", "CAMS-F", "GEOS-CF")                # central-product ties to three decimals
COVERS = {                                                  # first and last years each product can cover
    "MERRA-2": (1980, 2026), "CAMS-F": (2015, 2026), "CAMS-R": (2003, 2025), "GEOS-CF v1": (2018, None),
    "GEOS-CF v2": (2025, 2026), "TROPOMI": (2018, 2026)}
GEOSCF_V2_FROM = date(2025, 8, 4)
GEOSCF_V1_VAR, GEOSCF_V2_VAR = "pm25_rh35_gcc", "pm25_rh35"   # v2's name is confirmed at the timing run

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Gates, checks and measures: marks (spec "Checks")
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
G1 = dict(nea_share=0.80, aeronet_min=30)
G2 = dict(rho=0.4, min_days_above=10, above=T_IT3)
G3 = dict(camsf_tol=0.25, geoscf_ratio_tol=0.15, geoscf_rho=0.9, geoscf_min_days=10, geoscf_excess=15.0)
G4 = dict(tol=0.10, share=0.90)
G5 = dict(tol=0.01)
G6 = dict(weekly_share=0.80, edge_max_weeks=2)
G7 = dict(regency_share=0.80, order_share=0.80, min_regencies=10)
Q1 = dict(worse=1.10, milder=0.90, min_products=2)
Q21 = dict(top=10, shared=7, min_products=2)
Q22 = dict(pp=1.0)
# Amendment 5: the pre-season reference is the year to date at report M25 (data weeks 1-24); 2025's M17 and M26 fail G-5
Q31 = dict(min_placebos=10, min_provinces=4, pct=95, pre_weeks=(1, 24), pre_report=25, sens_reports=(25, 28), smoke_days=2)
Q32 = dict(min_expected=20.0, min_provinces=4, controls=("diare_akut", "ghpr"))
Q33 = dict(rr10=1.041, band=(1.013, 1.30), about=(0.5, 2.0), max_missing=0.2)
Q41 = dict(lags=(0, 1, 2, 3), min_smoke_weeks=8)
Q42 = dict(min_haze_weeks=3, flu_share=0.90, first_day=date(2014, 4, 1), last_free_year=2019,
           cda_years=(2023, 2026), cda_last_week_end=date(2026, 10, 10),
           illnesses=("urti", "diarrhoea", "chickenpox"), reported=("conjunctivitis",))
Q52 = dict(pct=90, min_years=2, years=(2015, 2019, 2023), covid=(2020, 2021))
Q61 = dict(follows=0.6, does_not=0.4, min_days_above=10)
Q62 = dict(sg_smoke=T_IT3, pky_smoke=100.0, band=(0.8, 1.25), min_days=10, sensor_cap=500.0)
Q63 = dict(radius_km=50.0, tracks=0.5, does_not=0.3, min_days=30, sg_min_above=10,
           processor_only={2018: "020400"})      # Amendment 4: 2018's folders also hold v01 files of the same orbits
Q64 = dict(radius_km=25.0, aod_smoke=2.0, ratio=1.5, min_days=15)
Q65 = dict(band=(0.7, 1.3))
Q71 = dict(gamma=0.00104, start=date(2015, 9, 1), end=date(2015, 10, 31), target=11_880,
           range=(6_153, 17_270), pop=488e6, pop_tol=0.10)
Q72 = dict(start=date(2015, 8, 1), end=date(2015, 10, 31), target=44_040, range=(34_672, 53_948),
           pop=477e6, pop_idn=255e6, pop_tol=0.10)
Q73 = dict(rr10=1.017, start=date(2026, 8, 1), end=date(2026, 8, 31), target=1_700, range=(850, 3_400))
Q74 = dict(tol=0.15, share=0.75, n_fire=8)
Q75 = dict(share=0.25, annual_cap=50.0, daily_cap=200.0)
Q81 = dict(start=date(2026, 8, 28), end=date(2026, 10, 31), trigger=150.4, low=55.4, band=0.20,
           covered=2.0 / 3.0, clean=1.0 / 5.0, min_regencies=10, max_left_out=0.30,
           remote_modes=("PJJ", "BDR", "libur"), levels_needed=("SD", "SMP"))

# ── deaths (spec "Deaths: the grid"; spec/death-functions-2026-10.csv; spec/gemm-ncd-lri-2026-10.csv) ─────────
A_RR10 = {"A-low": 1.0065, "A-centre": 1.019, "A-high": 1.022}
A_CAP = 200.0
B_WHO_RR10 = 1.08
B_ONE_PER_UG = 0.01
ANNUAL_CAP = 50.0
GEMM_CF = 2.4
C_MEHTA = 0.012
C_XUE = 1.0231
DAYS_PER_YEAR = 365.0
LICENCE_GHE = ("Computed with WHO Global Health Estimates 2023 (CC BY-NC-SA 3.0 IGO); these estimates are shared "
               "under the same licence.")
LICENCE_BPS = "Layanan ini menggunakan API Badan Pusat Statistik (BPS)."
LICENCE_SG = ("Contains information from {name} accessed on {date} from data.gov.sg which is made available under "
              "the terms of the Singapore Open Data Licence version 1.0")
LICENCE_WORLDPOP = "WorldPop R2025A (DOI 10.5258/SOTON/WP00842), CC BY 4.0"
LICENCE_WPP = "2024 United Nations, DESA, Population Division. Licensed under Creative Commons license CC BY 3.0 IGO"

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Points the spec left open on 30 October 2026. Each was None until an amendment fixed it; a step that needs one stops
# before any value is read (StopForAmendment), and the synthetic tests pass explicit values. The values below are the
# ones Amendment 1 (30 October 2026) set, carried into the code on 7 November 2026 (Amendment 2, item 4).
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
PENDING: dict[str, dict] = {
    "Q7-3 area": dict(value=[r["bps_prov_code"] for r in provinces()], why=(
        "Q7-3 runs 'over CREA's 15 provinces as its saved methodology lists them', but the saved methodology's "
        "appendix lists all 34 (pre-2022) provinces, and its national row (fire 1,662, total 3,735) is the 1,700; "
        "the '15 most impacted provinces' appear only in the article and press text, unlisted, and attach to the "
        "3,700. As written Q7-3 is undecidable."),
        fix="Q7-3's area is all of Indonesia (the appendix's 34 provinces, whose fire total is CREA's 1,700); "
            "marks unchanged."),
    "cell day offset": dict(value=8, why=(
        "Days are defined for regencies (their province's offset), Singapore (+8) and AERONET (UTC), not for product "
        "cells outside the regency tables: G-3's box totals and cell medians, Q7-1's and Q7-2's domains (eleven "
        "countries, several zones) and M-5's Malaysia and Brunei need one."),
        fix="A product cell's day is the UTC+8 day (the box's middle zone; Malaysia's, Brunei's and Singapore's own); "
            "the VM keeps daily cell fields for +7, +8 and +9, so any choice needs no new pull."),
    "under-18 people": dict(value=0.6, why=(
        "Xue's line (C) applies to deaths under 18, but WorldPop's bands are 15-19 (t_15); the People section "
        "defines under-fives, over-65s and 5-14 only."),
        fix="Under-18 people = t_00 + t_01 + t_05 + t_10 + 3/5 of t_15."),
    "Q2-1 ties": dict(value="other-then-code", why=(
        "Q2-1's top-10 lists (especially the days list, whole numbers) can tie at the tenth place; no tie rule."),
        fix="Ties at the tenth place are broken by the other list's measure, then by BPS code."),
    "PKY network PM2.5": dict(value={"scale": 0.49, "channels": ["pm25a", "pm25b"], "min_per_hour": 23,
                                     "above_500": "hourly mean"}, why=(
        "The 2019 network's file holds only raw 2-minute Plantower channels (pm25a/pm25b 'outdoor' and "
        "pm2_5_cf_1/_b 'indoor' assumptions) and calibration data; it has no calibrated PM2.5 and no equation, so "
        "'the dataset's own best PM2.5 (calibrated where it provides calibration)' cannot be applied as written; "
        "nor does the spec say when an hour of 2-minute readings is valid, or whether 'any sensor read above 500' "
        "means a reading or an hour."),
        fix="PM2.5 = 0.49 x the mean of detectors A and B's outdoor channels (pm25a, pm25b), the slope the dataset's "
            "own paper fitted against MiniVol filters (Grosvenor et al. 2024, Fig. 3b, intercept 0); an hour is "
            "valid with at least 23 of its 30 two-minute readings (the 75% rule); 'read above 500' means an hourly "
            "mean above 500."),
    "week-26 days": dict(value="pulls of 2025 and 2026 start on the first day of data week 26 (22 June 2025, 28 June 2026)",
                         why=(
        "2026's season data weeks start with week 26 (28 June-4 July 2026); its 2025 counterpart, the same week "
        "number, is 22-28 June 2025, wholly before the pulls' first day (29 June). G-6 (c) and the placebo filter "
        "('no smoke-driven day above 55 in 2025 within W_p's data weeks') cannot see those days, and 28 June 2026 "
        "is missing from week 26's own smoke-week count."),
        fix="Pulls of 2025 and 2026 start on the first day of data week 26 (22 June 2025, 28 June 2026); those days "
            "take their medians from window days only, as every other day near the window's ends."),
    "province population": dict(value="BPS var 2790, province rows (TOTAL), 2026", why=(
        "s_p and Q7-4 use 'BPS population of p' without naming the table or year (var 2790's province rows, "
        "the sum of its regencies, or another projection year)."),
        fix="The province rows of BPS var 2790 (SP2020 projection, TOTAL) for 2026, the year G-4 uses (var 1975, "
            "the mid-year population, is national only)."),
}


# Inputs the spec's Definitions name but neither operations list collects (30 October 2026). Without an amendment
# that adds them to a list, the checks that need them would be undecidable for want of data; hh_score.py records
# those checks as waiting for the amendment instead. Fetchers exist for each (not run).
NOT_IN_OPERATIONS = {
    "Natural Earth admin-0 polygons": ("Singapore's cells (G-2, Q4-2's PSI aside, Q6), M-5, Q7-1, Q7-2",
                                       "added to the VM run's 'places' step (needed before any reduction)"),
    "Singapore public holidays (MOM)": ("Q4-2", "laptop: MOM's lists 2014-2019 (and 2023-2026 with the CDA)"),
    "Indonesia's 2026 holidays and collective leave (SKB)": ("Q8-1 school days", "laptop, by hand"),
    "Kemenkes yearly health profiles 2013-2024": ("Q5-2", "laptop: download; tables read only after scoring step 1"),
    "NOAA GSOD/ISD at the six airports": ("M-8", "VM or laptop (small)"),
    "GHSL GHS-POP 1995 and 2000": ("M-7", "VM"),
}


class StopForAmendment(SystemExit):
    """A spec stop rule fired, or a pending point is needed: the run stops before any value is read."""

    def __init__(self, why: str):
        CHECKS.mkdir(parents=True, exist_ok=True)
        write_json(CHECKS / "_STOP.json", {"stopped_utc": utc_now(), "why": why, "spec": SPEC})
        print(f"STOP for an amendment: {why}", file=sys.stderr, flush=True)
        super().__init__(STOP)


def pending(name: str, value=None):
    """The amended value of a pending point; an explicit value (tests) wins; otherwise stop for the amendment."""
    if value is not None:
        return value
    v = PENDING[name]["value"]
    if v is None:
        raise StopForAmendment(f"pending point '{name}': {PENDING[name]['why']} Proposed: {PENDING[name]['fix']}")
    return v


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Records, manifests, logs
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
_LOG_FILE: Path | None = None


def setup_log(step: str, where: str = "laptop") -> Path:
    global _LOG_FILE
    folder = VM_LOGS if where == "vm" else LAPTOP_LOGS
    folder.mkdir(parents=True, exist_ok=True)
    _LOG_FILE = folder / f"{step}.log"
    return _LOG_FILE


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(*a) -> None:
    line = " ".join([utc_now()] + [str(x) for x in a])
    print(line, flush=True)
    if _LOG_FILE is not None:
        with open(_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(p: Path) -> str:
    """A path relative to the case folder when it lies inside it."""
    try:
        return str(Path(p).resolve().relative_to(CASE))
    except ValueError:
        return str(p)


def code_hashes() -> dict:
    return {f"cases/haze-health/pipeline/{p.name}": sha256_file(p)
            for p in sorted(PIPELINE.glob("hh_*.py")) + sorted(PIPELINE.glob("*.sh"))}


def _clean(o):
    """Strict JSON: numpy scalars to Python, NaN and infinities to null, dates to ISO text."""
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, set)):
        return [_clean(v) for v in o]
    if isinstance(o, (date, datetime)):
        return o.isoformat()
    if hasattr(o, "item") and not isinstance(o, (str, bytes)):
        try:
            o = o.item()
        except (ValueError, AttributeError):
            pass
    if isinstance(o, float) and not math.isfinite(o):
        return None
    return o


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(_clean(obj), indent=1, allow_nan=False, default=str, ensure_ascii=False))
    os.replace(tmp, path)


def read_json(path: Path, default=None):
    path = Path(path)
    return json.loads(path.read_text()) if path.exists() else default


def add_to_manifest(folder: Path, name: str, url: str, accessed: str | None = None, **extra) -> dict:
    """One entry per saved file in <folder>/manifest.json: where it came from, when, its size and SHA-256."""
    p = folder / name
    entry = {"file": name, "url": url, "accessed_utc": accessed or utc_now(), "bytes": p.stat().st_size,
             "sha256": sha256_file(p), **extra}
    man = read_json(folder / "manifest.json", {"files": {}})
    man.setdefault("files", {})[name] = entry
    write_json(folder / "manifest.json", man)
    return entry


def manifest_meta(folder: Path, **fields) -> dict:
    """Folder-level fields of <folder>/manifest.json (dataset, licence, coverage...), keeping the file entries."""
    man = read_json(folder / "manifest.json", {"files": {}})
    man.update(fields)
    man["updated_utc"] = utc_now()
    write_json(folder / "manifest.json", man)
    return man


def inputs_identity(*folders: Path) -> list[dict]:
    out = []
    for f in folders:
        m = read_json(Path(f) / "manifest.json")
        if m is None:
            out.append({"folder": str(f), "missing": True})
            continue
        files = {k: v.get("sha256") for k, v in (m.get("files") or {}).items()}
        meta = {k: v for k, v in m.items() if k != "files"}
        try:
            rel = str(Path(f).resolve().relative_to(CASE))
        except ValueError:
            rel = str(f)
        out.append({"folder": rel, **meta, "sha256": files})
    return out


def versions() -> dict:
    from importlib import metadata
    out = {"python": sys.version.split()[0]}
    for pkg in ("numpy", "pandas", "pyarrow", "scipy", "xarray", "netCDF4", "zarr", "s3fs", "rasterio", "shapely",
                "pyproj", "requests", "openpyxl", "statsmodels"):
        try:
            out[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            pass
    return out


def record(cid: str, what: str, rule: str, status: str, inputs: list | None = None, **kw) -> dict:
    """Write data/checks/<cid>.json (inputs, versions, code hashes, outcome) and log only the outcome label."""
    rec = {"id": cid, "what": what, "rule": rule, "status": status, **kw, "spec": SPEC, "inputs": inputs or [],
           "code_sha256": code_hashes(), "versions": versions(), "computed_utc": utc_now()}
    if cid in CHECK_ORDER:
        rec["rng_k"] = CHECK_ORDER.index(cid) + 1
    write_json(CHECKS / f"{cid}.json", rec)
    log(f"{cid}: {status}")
    return rec


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Environment and polite access (keys are read, never printed, logged or kept in URLs)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def env_value(name: str) -> str:
    v = os.environ.get(name, "")
    env = REPO / ".env"
    if not v and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith(f"{name}="):
                v = line.split("=", 1)[1].strip().strip("'\"")
    return v


def redact(text: str, *secrets: str) -> str:
    for s in secrets:
        if s:
            text = text.replace(s, "<KEY>")
    return text


_LAST_CALL: dict[str, float] = {}


def allowed_url(url: str) -> None:
    low = url.lower()
    if any(h in low for h in NEVER_FETCH):
        raise PermissionError(f"never fetched (spec): {url}")
    if any(h in low for h in BY_HAND_ONLY):
        raise PermissionError(f"read by hand only, never by robot (spec): {url}")


def polite_get(url: str, *, params=None, headers=None, timeout=120, tries=4, min_interval=2.0, secrets=(),
               stream=False, ok_codes=(200,)):
    """One GET at a time per host, with the honest User-Agent; retries with backoff; never logs a key."""
    import requests
    from urllib.parse import urlparse
    allowed_url(url)
    host = urlparse(url).netloc
    h = {"User-Agent": UA, **(headers or {})}
    last = None
    for attempt in range(tries):
        wait = _LAST_CALL.get(host, 0) + min_interval - time.time()
        if wait > 0:
            time.sleep(wait)
        try:
            r = requests.get(url, params=params, headers=h, timeout=timeout, stream=stream)
            _LAST_CALL[host] = time.time()
            if r.status_code in ok_codes:
                return r
            last = f"HTTP {r.status_code}"
            if r.status_code in (400, 401, 403, 404, 410):
                break
            time.sleep((30 if r.status_code == 429 else 10) * (attempt + 1))
        except Exception as e:  # noqa: BLE001 - network errors are retried, then reported
            _LAST_CALL[host] = time.time()
            last = f"{type(e).__name__}: {redact(str(e), *secrets)}"
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"GET failed ({last}): {redact(url, *secrets)}")


def download(url: str, dest: Path, *, headers=None, secrets=(), min_interval=2.0, timeout=600) -> Path:
    """Stream a file to dest through a .part file (resumable by rerun)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(dest.suffix + ".part")
    r = polite_get(url, headers=headers, secrets=secrets, min_interval=min_interval, timeout=timeout, stream=True)
    with open(part, "wb") as f:
        for chunk in r.iter_content(1 << 20):
            f.write(chunk)
    os.replace(part, dest)
    return dest


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# VM helpers
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
@contextlib.contextmanager
def heavy_lock():
    HEAVY_LOCK.parent.mkdir(parents=True, exist_ok=True)
    import fcntl
    with open(HEAVY_LOCK, "w") as fh:
        log(f"waiting for {HEAVY_LOCK}")
        fcntl.flock(fh, fcntl.LOCK_EX)
        log("heavy lock held")
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)
            log("heavy lock released")


def free_gb(path: Path = DATA) -> float:
    path.mkdir(parents=True, exist_ok=True)
    st = os.statvfs(path)
    return st.f_bavail * st.f_frsize / 1e9


def raw_gb(path: Path = RAW) -> float:
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file()) / 1e9 if path.exists() else 0.0


RAW_CAP_GB = 5.0                     # never more than about 5 GB of raw files on disk at once


def main_guard(fn) -> None:
    try:
        sys.exit(fn())
    except SystemExit:
        raise
    except BaseException as e:  # noqa: BLE001 - the runner needs a code, the log needs the cause
        import traceback
        log(f"ERROR {type(e).__name__}: {e}")
        for line in traceback.format_exc().splitlines():
            log("  " + line)
        sys.exit(ERROR)
