"""Case K — El Niño and Indonesia's rice: configuration and the pre-registered checks.

The proposal is docs/proposal-el-nino-rice.md. This file is where its checks become
thresholds a script can evaluate, and it is committed BEFORE any of them is evaluated:
the commit that adds it is the pre-registration. freeze.py records a hash of this file
beside every result, so a threshold changed after the fact shows up as a hash that no
longer matches the one published with the verdict.

Two kinds of check, labelled in every record:
  replication     about past events, some of whose data the authors have already seen
                  (disclosed in DISCLOSED below);
  preregistration about outcomes that do not exist yet (the 2026-27 season).

A failed check is published as failed.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REPO = ROOT.parents[1]
WEB_DATA = ROOT / "web" / "src" / "data"

# ── inputs already on disk in sibling cases ──────────────────────────────────────────
# Reused, not re-downloaded: each was fetched and checked by the case named. ingest_existing.py
# copies small files into data/inputs/ (a snapshot freeze.py can hash) and links large
# directories, and writes data/inputs.json with the source path, size and hash of each.
SIBLINGS = {
    "rice": REPO / "cases" / "rice-security" / "data",
    "haze": REPO / "cases" / "fire-haze" / "data",
    "poverty": REPO / "cases" / "poverty-map" / "data",
}
INPUTS = {
    "chirps_monthly":     ("haze", "chirps_monthly.parquet",
                           "CHIRPS monthly rainfall 1981-01 to 2026-07, averaged to 0.25 deg cells, 95-119E 9S-6N"),
    "enso":               ("rice", "enso.parquet", "monthly ONI from 1950 and DMI (DMI ends May 2026)"),
    "bps_kab_month":      ("rice", "bps_kab_month.parquet",
                           "BPS KSA harvested area by regency and month, West and East Java, 2018-2025"),
    "bps_kab_year":       ("rice", "bps_kab_year.parquet", "BPS harvested area by regency and year, incl. Central Java"),
    "bps_prov":           ("rice", "bps_prov.parquet", "BPS provincial area and production (annual 2018-24, monthly area 2025-26)"),
    "bps_national_month": ("rice", "bps_national_month.parquet", "BPS national monthly production 2018-2026 (var 2345, tonnes of grain)"),
    "bps_prices":         ("rice", "bps_prices.parquet", "BPS national wholesale rice price 2017-2026"),
    "bps_checks":         ("rice", "bps_checks.json", "the rice case's audit of the BPS tables (Central Java 2024-25 defect)"),
    "adm2":               ("poverty", "boundaries/adm2.parquet", "regency (kabupaten/kota) boundaries"),
    "poverty":            ("poverty", "bps_poverty.parquet", "regency poverty rate and depth 2016-2025"),
}
LINKED = {  # large directories: linked, and hashed by listing (name, size) rather than content
    "era5_parts": ("haze", "era5_parts", "ERA5 reanalysis 2012-2026 incl. soil water layers 1-3"),
}

# ── scope ────────────────────────────────────────────────────────────────────────────
PANEL_PROVINCES = ("Jawa Barat", "Jawa Timur")            # regency-month KSA exists for these two
MONSOONAL_PROVINCES = ("Banten", "Jawa Barat", "Jawa Tengah", "DI Yogyakarta", "Jawa Timur", "Bali",
                       "Nusa Tenggara Barat", "Nusa Tenggara Timur", "Lampung", "Sumatera Selatan",
                       "Sulawesi Selatan")
CROP_YEAR_START_MONTH = 10      # a crop year runs October to September: planted Oct-Dec, main harvest Jan-Apr
CROP_YEARS = ("2018/19", "2019/20", "2020/21", "2021/22", "2022/23", "2023/24", "2024/25")
MAIN_HARVEST_MONTHS = (1, 2, 3, 4)       # BPS subround I
DRY_SEASON_MONTHS = (7, 8, 9, 10)        # the dry-season crop's months, for the deficit channel
CLIMATE_NORMAL = (1991, 2020)
MIN_CITY_PADDY_HA = 1000                 # cities with less harvested paddy than this a year are dropped from the panel

# ── onset ────────────────────────────────────────────────────────────────────────────
ONSET_RULE = {"dasarian_mm": 50.0, "following_dasarian": 2}     # BMKG: a 10-day period >= 50 mm, then two more
ONSET_SENSITIVITY = {"ten_day_mm": 40.0}                        # the rice case's rule, reported as a sensitivity
ONSET_WINDOW = ("08-01", "03-31")                               # search from 1 August; no onset by 31 March = censored

# ── the outlook ──────────────────────────────────────────────────────────────────────
ISSUE_DATES = ("2026-11-01", "2026-12-01", "2027-01-01")
OUTLOOK_TARGET = "January-April 2027 national rice production, BPS subround I"
OUTLOOK_SCORED_AGAINST = "BPS's first release of January-April 2027 production (angka sementara), whenever published"
OUTLOOK_RANGE = 0.80

# ── test rules ───────────────────────────────────────────────────────────────────────
ALPHA = 0.05                        # one-sided where a direction is stated
MULTIPLE_TESTS = "Holm, across the sub-clauses of each check, reported"
PRIMARY_ONSET = "bmkg"              # the 40 mm rule is a sensitivity, never the primary

# What the authors had already seen when these checks were written (2026-09-25).
DISCLOSED = (
    "BPS's national figures for 2023 and 2024, including the January-April 2024 fall of 14.74%",
    "BPS national monthly production 2018-2026, including the January-April falls of 2020 and 2024",
    "the rice case's regency-month harvested-area panel for West and East Java",
    "the rice case's onset table for six regencies, 2022/23-2025/26, under the 40 mm rule",
    "NOAA's ONI and weekly Nino 3.4 values to September 2026",
)

# ── the checks ───────────────────────────────────────────────────────────────────────
# `status` is "pending" until validate.py evaluates it; the list shape is the one ops/gates
# reads for air-quality and rice-security ([{"id": ..., "status": ...}]).
GATES = [
    {"id": "G-K0", "name": "Onset measure", "kind": "replication",
     "rule": "CHIRPS onset under BMKG's rule falls within one dasarian of BMKG's published onset "
             "in at least 60% of zone-seasons where BMKG publishes one",
     "threshold": {"agree_share": 0.60, "tolerance_dasarian": 1}},
    {"id": "G-K1", "name": "Mechanism", "kind": "replication",
     "rule": "the paddy-weighted, detrended Java onset anomaly 1981-2025 (monsoonal regencies) correlates with "
             "July-September Nino 3.4 at Spearman rho >= 0.5; leave-one-year-out prediction beats climatology "
             "by >= 20% in mean absolute error; regency-level rho >= 0.3 in >= 60% of regencies",
     "threshold": {"rho": 0.5, "loyo_mae_gain": 0.20, "regency_rho": 0.3, "regency_share": 0.60}},
    {"id": "G-K2", "name": "Calendar", "kind": "replication",
     "rule": "the 2023/24 main-season harvest centre is >= 2 weeks later than each regency's ENSO-neutral normal "
             "in >= 60% of regencies, and the shift correlates with the onset anomaly at rho >= 0.3 "
             "(spatial permutation p < 0.05)",
     "threshold": {"weeks_late": 2.0, "regency_share": 0.60, "rho": 0.3, "p": 0.05}},
    {"id": "G-K3a", "name": "Harvest amount", "kind": "replication",
     "rule": "in the regency x year panel (fixed effects, 2018/19-2024/25), onset delay reduces crop-year output, "
             "one-sided p < 0.05 with spatially robust errors, by at least 0.5% per 10 days; the placebo "
             "(2023's exposure on 2019-22 outcomes) gives under half the main effect",
     "threshold": {"min_effect_pct_per_10d": 0.5, "p": 0.05, "placebo_ratio_max": 0.5}},
    {"id": "G-K3b", "name": "Rain-fed vs irrigated", "kind": "replication",
     "rule": "the effect is steeper where paddy is rain-fed; the minimum detectable effect is published with "
             "the result, and 'inconclusive' is a valid outcome",
     "threshold": {"p": 0.05, "outcomes": ["steeper", "no difference", "inconclusive"]}},
    {"id": "G-K4", "name": "Outlook", "kind": "replication",
     "rule": "in the pseudo-real-time backtest the forecast beats climatology by an MAE skill score >= 0.2 and "
             "does no worse than an El Nino-composite rule in El Nino years; if not, scenarios are published "
             "instead of a forecast. The 2027 score (preregistration): the outcome inside the 80% range, error "
             "compared with BPS's first potential figure at the same lead",
     "threshold": {"skill": 0.20, "range": 0.80}},
    {"id": "G-K5", "name": "Prices", "kind": "replication",
     "rule": "a model of the domestic retail price on the import-parity price (World Bank Thai 5% x exchange "
             "rate) plus a domestic supply anomaly, fitted to data up to 2022, tracks the 2023-24 retail path "
             "within +/-10% out of sample; otherwise the split is published as 'not identified'",
     "threshold": {"band": 0.10}},
    {"id": "G-K6", "name": "Farmers", "kind": "replication",
     "rule": "the provincial revenue measure (farm-gate price x production change) rises in irrigated-dominant "
             "provinces and falls in rain-fed-dominant ones in 2023/24 relative to their normals; either "
             "direction is published",
     "threshold": {}},
    {"id": "G-K7", "name": "Other forces", "kind": "replication",
     "rule": "with controls fixed before the outcome (pre-2023 irrigation share, pre-season fertilizer quota, 2022 "
             "cropping intensity, land-conversion trend, Gernas target list) the G-K3a effect keeps its sign "
             "and at least half its size; a coefficient-stability bound is reported",
     "threshold": {"size_ratio_min": 0.5}},
    {"id": "G-K8", "name": "Pumps", "kind": "preregistration",
     "rule": "comparing 2026 with 2023, the dry-season crop's response to the dry-season deficit is flatter where "
             "pumps per hectare of paddy (allocated before 2026) were higher: helped (>= 30% flatter), no "
             "meaningful effect (30% ruled out), or inconclusive; province level only if regency pump data "
             "are not released",
     "threshold": {"flattening": 0.30}},
    {"id": "G-K9", "name": "Reserves and market operations", "kind": "preregistration",
     "rule": "the retail price rise per 1% domestic shortfall, allowing for the border price, is lower in "
             "2026-27 than in 2023-24: helped, no meaningful effect, or inconclusive",
     "threshold": {}},
]

# ── amendment, 2026-09-26: how the onset outlook is scored ───────────────────────────
# Added after the adversarial review and BEFORE any 2026/27 onset: on the record through
# 20 September 2026 no regency's rains had begun (0 of the outlook's regencies; the wettest
# dasarian so far is far below the 50 mm rule). The proposal promised an onset range before
# the rains but no committed check said how it would be judged. This is that check. The IDs
# above are unchanged; this one takes the next free number. Status stays "pending" until the
# season is dated.
GATES.append(
    {"id": "G-K10", "name": "Onset outlook scored", "kind": "preregistration",
     "added": "2026-09-26, after the review and before any 2026/27 onset",
     "rule": "the revised 2026/27 onset outlook (the issue appended to outlook_onset_issues.json on 2026-09-26, "
             "with its freeze) is scored on two clauses. Clause 1: the share of regencies whose final onset falls "
             "inside its published 80% range; at least 0.70 agrees, below 0.50 disagrees, otherwise inconclusive. "
             "Clause 2: the median signed error of the central estimates across regencies (final onset minus "
             "central, days); within +/-15 days agrees, beyond +/-30 days disagrees, otherwise inconclusive. "
             "The outlook agrees only if both clauses agree, and disagrees if either disagrees. A regency with no "
             "onset by 31 March counts at 31 March, and is inside its range only if the range was capped there. "
             "Scored when every regency's onset is dated on final CHIRPS pentads, or on 30 April 2027 at the latest",
     "threshold": {"inside_agree": 0.70, "inside_disagree": 0.50, "median_error_agree_days": 15,
                   "median_error_disagree_days": 30, "cap": "03-31", "score_by": "2027-04-30",
                   "outcomes": {"agrees": "pass", "disagrees": "fail", "inconclusive": "disclosed"}}}
)

REPORTING_RULES = [
    {"id": "R-K1", "rule": "world-price and domestic components of a price change are always shown side by side"},
]
