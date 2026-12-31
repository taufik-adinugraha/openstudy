"""Case K — what the pre-registration left open, fixed before any check is evaluated.

config.py (committed 2026-09-25 13:03 +0700, e0d59b1) holds the checks and thresholds. Building
the pipeline needs choices it does not make: which paddy map weights the rainfall, which months
count as the main harvest when its centre is measured, which regression is "the panel". They are
fixed here, in a separate file so the pre-registration itself stays untouched, and this file is
committed before the script that evaluates each check first runs. freeze.py hashes it with the
rest of pipeline/, so a definition changed after a result shows as a changed hash.

Nothing here moves a threshold. Where a choice could plausibly favour a result, the alternative
is named as a sensitivity and reported beside the primary, whichever way it comes out.
"""

from __future__ import annotations

# ── space ────────────────────────────────────────────────────────────────────────────
# Regencies (kabupaten/kota) of Java and Bali from the poverty case's adm2 boundaries, BPS
# province codes below. "Java" in G-K1 means the six Java provinces; Bali is computed and shown
# but kept out of the Java index.
JAVA_PROVINCES = {"31": "DKI Jakarta", "32": "Jawa Barat", "33": "Jawa Tengah",
                  "34": "DI Yogyakarta", "35": "Jawa Timur", "36": "Banten"}
BALI_PROVINCES = {"51": "Bali"}

# Paddy weights. NESEA-Rice10 (Han et al., 2021; Zenodo 10.5281/zenodo.5645344, CC BY 4.0),
# the 2019 map, 10 m, three tiles covering 5-10 S, 105-120 E. It is aggregated to the CHIRPS
# 0.05 deg grid as the share of each cell that is paddy. A regency's rainfall is the mean of
# its cells weighted by (share of the cell inside the regency) x (paddy share) x cos(latitude).
# Chosen over Open-SEA-Rice-10 (2021) on cost (24 MB against 547 MB); the rice case's check of
# Open-SEA-Rice-10 is not needed for a weight. A regency whose cells hold under
# MIN_PADDY_CELLS_HA of mapped paddy falls back to area weights and is flagged.
PADDY_MAP = {"doi": "10.5281/zenodo.5645344", "year": 2019, "res_m": 10,
             "tiles": ("2019Y_5_10S_105_110E.zip", "2019Y_5_10S_110_115E.zip", "2019Y_5_10S_115_120E.zip")}
MIN_PADDY_CELLS_HA = 500.0

# ── onset (G-K0, G-K1) ───────────────────────────────────────────────────────────────
# BMKG's rule is applied to each regency's paddy-weighted rainfall, as BMKG applies it to a
# zone's mean rainfall. A dasarian is two CHIRPS pentads: pentads 1+2 are days 1-10, 3+4 days
# 11-20, 5+6 day 21 to month end, exactly BMKG's dasarian I, II and III.
# The onset is the first dasarian from 1 August with >= 50 mm whose next two dasarian also
# have >= 50 mm each; those two may fall after 31 March. None by 31 March: censored, placed
# at the window end (1 April) for ranks and averages, and counted wherever it is used.
# The onset date is the first day of its dasarian, in days after 1 August.
ONSET_DATE = "first day of the onset dasarian, days after 1 August"
CENSORED_VALUE = "1 April (window end)"
# The rice case's rule, the sensitivity, is applied exactly as that case wrote it: 40 mm over
# two pentads, then no two consecutive pentads under 10 mm in the next six, searched from
# 1 September at pentad steps.
# A regency with no distinct onset (already wet): its onset falls on 1 August in at least half
# the 1991-2020 seasons. BMKG leaves such places out of its season zones; so does G-K1.
NO_DISTINCT_ONSET_SHARE = 0.5

# Season s (labelled "2023/24") starts searching on 1 August 2023. Its anomaly is its onset
# minus the regency's mean over seasons 1991/92-2020/21, then detrended: the slope of a
# straight line over the seasons in use (1981/82-2025/26 for G-K1) is removed about the
# normal's centre, so the 1991-2020 level stays the reference. In the leave-one-year-out test
# the normal and trend are refitted without the held-out season.
DETREND_CENTRE = 2005.5
# Nino 3.4 for a season is NOAA's ONI centred on August (the JAS mean) of its start year.
NINO_FOR_SEASON = ("ONI", 8)
# Source, recorded after review (2026-09-26): the ONI in inputs/enso.parquet is NOAA PSL's
# oni.data (psl.noaa.gov/data/correlation/oni.data), cached on 2026-08-30 by the rice case's
# ingest_climate.py because CPC's host did not resolve from that network. It is NOT CPC's
# current table, which since August 2026 is computed on ERSST v6, nor NOAA's relative index
# (RONI). The primary stays as committed; both CPC series are added as sensitivities that decide
# nothing (ingest_oni_bases.py), and the outlook carries the spread between the three bases.
NINO_SOURCE = {"psl": "NOAA PSL oni.data, cached 2026-08-30 by cases/rice-security/pipeline/ingest_climate.py",
               "cpc_v6": "NOAA CPC oni.ascii.txt (ERSST v6)", "roni": "NOAA CPC RONI.ascii.txt (relative ONI)"}
NINO_BASES = ("psl", "cpc_v6", "roni")
# The Java index: paddy-weighted mean of the regency anomalies (weight = mapped paddy area).
# G-K1 uses Java regencies with a distinct onset and >= MIN_CITY_PADDY_HA of paddy: BPS
# harvested area (mean 2018-2025) where the inputs have it (West, Central, East Java), mapped
# paddy where they do not (Banten, Yogyakarta, Jakarta), mapped area being the smaller.
# p-values: one-sided, by permuting Nino 3.4 across seasons (9,999), Holm across sub-clauses.
SUBCLAUSE_PASS = "threshold met AND Holm-adjusted one-sided p < ALPHA"
# Where a check's rule states no test for a sub-clause (G-K2's ">= 2 weeks in >= 60%"), the
# threshold alone decides it; no test is invented after the fact.
UNTESTED_CLAUSE = "threshold alone"
PERMUTATIONS = 9999
SEED = 20260925

# ── calendar (G-K2) ──────────────────────────────────────────────────────────────────
# The main-season harvest centre of crop year y/y+1 is the harvested-area-weighted mean month
# over January-June of y+1 (BPS KSA, regency by month), in weeks at 30.44/7 weeks a month.
# Sensitivities: January-May, February-June.
HARVEST_CENTRE_MONTHS = (1, 2, 3, 4, 5, 6)
HARVEST_CENTRE_SENSITIVITY = ((1, 2, 3, 4, 5), (2, 3, 4, 5, 6))
# The ENSO-neutral normal: every crop year but 2023/24 is pooled in
#     centre[i, y] = a[i] + b * ONI(OND of y)
# and a[i], the centre at ONI = 0, is the normal. Only one or two of the seven years are
# ENSO-neutral, too few to average; the regression uses all six without letting El Nino or
# La Nina years set the level. Sensitivity: the plain mean of the other six years.
CALENDAR_NINO = ("ONI", 11)
# Spatial permutation: Moran spectral randomization. The regency map of onset anomalies is
# written in the eigenvectors of the doubly-centred k-nearest-neighbour weights (k = 6,
# centroids) and the signs of its coefficients are flipped at random; every surrogate keeps
# the map's spatial autocorrelation (Wagner & Dray 2015). 9,999 surrogates.
SPATIAL_K = 6

# ── harvest (G-K3a, G-K3b, G-K7) ─────────────────────────────────────────────────────
# BPS publishes regency harvested AREA by month, not production, so "crop-year output" is the
# log of harvested area summed October-September. Yield is a separate channel this measure
# misses; the provincial production series is shown beside it.
# Primary: log area[i, y] = regency FE + crop-year FE + beta * onset anomaly[i, y] / 10 days.
# The effect in % per 10 days is 100 * beta; G-K3a needs beta <= -0.005 with one-sided p < 0.05.
# Errors: Conley, uniform kernel, 100 km between regency centroids within a year, plus every
# pair of years within a regency (serial correlation). Sensitivity: 50 and 200 km.
# The BPS API leaves out empty cells, so a month absent from a regency's year is either nil
# ("-") or not available ("..."). It is taken as zero when the year's published annual total
# equals the sum of its published months within ZERO_FILL_TOLERANCE_HA (checked 2026-09-25: all
# 16 such West/East Java regency-years match within 2 ha); otherwise that crop year is dropped.
ZERO_FILL_TOLERANCE_HA = 5.0
CONLEY_KM = 100.0
CONLEY_SENSITIVITY_KM = (50.0, 200.0)
# Predicted exposure: each regency's slope of onset anomaly on season Nino 3.4 over 1981/82-
# 2017/18, times the season's Nino 3.4. Used as an instrument for the observed anomaly
# (reported beside the primary, not instead of it) and in the outlook.
EXPOSURE_FIT_SEASONS = (1981, 2017)
# Placebo: each of crop years 2018/19-2021/22 in turn gets 2023/24's anomaly map as if it had
# happened then. The regency-demeaned, year-demeaned log area of that year (means over
# 2018/19-2022/23) is regressed on the map; the placebo effect is the mean of the four
# slopes. It passes when the placebo loss per 10 days is under half the primary loss.
PLACEBO_YEARS = ("2018/19", "2019/20", "2020/21", "2021/22")

# ── the 2026/27 onset outlook (G-K1's "range published before the rains") ────────────
# Per G-K1 regency: detrended anomaly = a + b * Nino 3.4 over 1981/82-2025/26; the season's
# onset = normal + trend at 2026 + a + b * Nino. OUTLOOK_DRAWS draws of (Nino from its
# estimate and error) + (one of the regency's leave-one-year-out residuals); the 10th and 90th
# percentiles are the 80% range. The season's Nino 3.4 is the weekly OISST July-September mean
# so far, mapped to the ONI by a line fitted over 1990-2025; its error adds the spread between
# a partial and a full season's mean. Issues are appended, never edited.
OUTLOOK_DRAWS = 10000
# Revision after review (2026-09-26), for the issue appended that day; the first issue stays as
# issued. The first issue's draws left out the fitted line's own uncertainty at this season's
# Nino 3.4, which is far outside the fitted range, and used one ONI basis. The revised issue, per
# basis in NINO_BASES: the line's coefficients are drawn from their sampling distribution (normal,
# OLS covariance), plus one of the regency's leave-one-year-out residuals, plus this season's
# Nino 3.4 on that basis from its estimate and error; OUTLOOK_DRAWS draws per basis, pooled. It is
# still a straight line, labelled "80% range if the straight line holds". Any date after 31 March
# is shown as "no onset by 31 March" (the rule censors there). A curved (quadratic) Java-level line
# is reported beside it as descriptive only.
OUTLOOK_CAP = "03-31"
# Eligibility, fixed after review (2026-09-26): the BPS harvested-area mean that sizes a regency
# uses only rows the rice case marked benchmark_usable (its audit found Central Java's 2024-25
# cells defective). Without the filter Kota Tegal averaged 404,145 ha (true 565) and Kota Salatiga
# 1,151 ha (true 660), and both were admitted. The mark (MIN_CITY_PADDY_HA) is unchanged.
ELIGIBLE_USABLE_ONLY = True

# ── the January-April outlook (G-K4) ─────────────────────────────────────────────────
# forecast(target) = Jan-Apr(target - 1) x exp(share x beta x dO), where share = Java and
# Bali's share of national production in 2018, beta = the panel's January-April elasticity
# (log area per 10 days of onset anomaly) fitted on crop years before the season forecast,
# and dO = the season's Java onset anomaly as known on the issue date minus the previous
# season's (both on normals and trends fitted before the season). A regency still waiting on
# the issue date takes the G-K1 line at the season's Nino 3.4, never earlier than 5 days after
# the issue date.
OUTLOOK_MODEL = "persistence x onset elasticity"
OUTLOOK_ISSUE_DAYS = ((11, 1), (12, 1), (1, 1))          # config.ISSUE_DATES, month and day
OUTLOOK_BACKTEST_TARGETS = tuple(range(2021, 2027))      # the panel needs two crop years first
OUTLOOK_MIN_PANEL_YEARS = 2
# Climatology: the mean of the three previous January-Aprils. The El Nino composite: in a
# season whose July-September ONI >= EL_NINO_ONI, last January-April times the mean
# January-April change after earlier El Nino seasons in the same national series. BPS's
# method starts in 2018, so before 2023/24 the series holds no El Nino season: unless
# pre-2018 January-April figures are added, that clause cannot be evaluated, which counts as
# not passed, and G-K4 then publishes scenarios instead of a forecast.
EL_NINO_ONI = 0.5
# Skill: 1 - MAE(forecast) / MAE(climatology) over every backtest issue (three a year).

# ── G-K0, and what stands beside it ──────────────────────────────────────────────────
# G-K0 needs BMKG's OBSERVED onset per season zone (ZOM) and season. BMKG publishes none: a
# search on 2026-09-25 of its season books (PMH 2020/21-2025/26 and updates), dasarian bulletins,
# climate notes, station sites and GIS services found only each zone's NORMAL onset and
# forecasts; observed onsets are shown as island totals or as maps too coarse for Java's
# zones. G-K0 therefore stays PENDING, reason recorded, until observed onsets are obtained
# (a data request to BMKG). It is not redefined.
# Beside it, and never counted as G-K0: the rule applied to CHIRPS is compared with BMKG's
# published NORMAL onset per zone. Zone rainfall is the area-weighted mean of the zone's CHIRPS
# cells (as BMKG averages a zone). Primary: BMKG's official 342-zone set (its ArcGIS service,
# normals 1981-2010); the 699-zone set (normals 1991-2020, book "Pemutakhiran Zona Musim
# 1991-2020", polygons from an unofficial copy that matches the book's codes) as a second
# reading. Two ways to get a CHIRPS normal: the rule applied to the zone's mean dasarian
# rainfall over the normal period (primary, as a normal onset is read from normal rainfall),
# and the median of the season-by-season onsets. Reported: the share of zones within one
# dasarian, and the mean difference. BMKG built its zones and normals partly from CHIRP
# satellite rainfall blended with gauges, so agreement is not independent evidence of the
# rainfall; it checks that the rule is implemented as BMKG applies it.
ZOM_CHECK = {"primary": "zom342 normals 1981-2010", "second": "zom699 normals 1991-2020",
             "within_dasarian": 1, "counted_as_gate": False}

# ── rain-fed vs irrigated (G-K3b) ────────────────────────────────────────────────────
# Rain-fed share = 1 - irrigated / total paddy land, Kementan Satu Data 2019 (irrigation.py;
# "irrigated" = inside a PUPR irrigation scheme). The G-K3a panel gains onset anomaly x centred
# rain-fed share; gamma is tested one-sided (negative = steeper where rain-fed), Conley 100 km.
# "No difference" needs the 90% interval of gamma inside +/- |the G-K3a main effect on the same
# sample|: going from all irrigated to all rain-fed changes the slope by less than the slope
# itself. Status: steeper -> pass, no difference -> fail, inconclusive -> disclosed (evaluated,
# published, and neither confirmed nor refuted). The minimum detectable effect is reported.
RAINFED_OUTCOMES = {"steeper": "pass", "no difference": "fail", "inconclusive": "disclosed"}

# ── prices (G-K5, R-K1) ──────────────────────────────────────────────────────────────
# Domestic retail price: Bank Indonesia PIHPS, national, "Beras Kualitas Medium I" (the grade
# the retail ceiling refers to), daily values averaged to months (PIHPS's own "monthly"
# report is the first working day, not a mean). FAO FPMA's BPS-sourced series breaks in
# January 2023 (-17% in a month, its district base changed), exactly where the test starts, so
# it is shown only as a cross-check. PIHPS is "all rights reserved": its series is used, cited,
# and not republished; the page shows the model and its errors.
# Import parity (IDR/kg) = World Bank Thai 5% (USD/t) x monthly mean USD/IDR (ECB) / 1000.
# Domestic supply anomaly S = log of national production over the 12 months to t (BPS var
# 2345), minus its mean over the fit window. Sensitivity: log production over the 3 months to
# t minus the same calendar months' mean.
# Primary, exactly as pre-registered: log P = a + b log(import parity) + c S, OLS, fitted on
# every month to December 2022 with all three (from December 2018). Sensitivity: + linear
# trend. Out of sample, January 2023 - December 2024: G-K5 passes when EVERY month's fitted
# price is within +/-10% of the actual; otherwise the split is published as "not identified".
# R-K1: the change in the fitted log price from December 2022 to February 2024 is split into
# b x change in log import parity (world) and c x change in S (domestic), always shown
# side by side, whether or not G-K5 passes.
PRICE_SERIES = "PIHPS national, Beras Kualitas Medium I, daily -> monthly mean"
PRICE_FIT_END = (2022, 12)
PRICE_TEST = ((2023, 1), (2024, 12))
PRICE_SPLIT = ((2022, 12), (2024, 2))

# ── farmers (G-K6) ───────────────────────────────────────────────────────────────────
# The provincial revenue measure: real revenue index R[p, y] = (P[p, y] / P[p, 2018]) x
# (Q[p, y] / Q[p, 2018]) / (IKRT[y] / 100), where P = BPS's annual average farm-level price of
# harvested paddy (GKP; "Statistik Harga Produsen Gabah", table by province, one edition a
# year), Q = BPS paddy production (bps_prov), IKRT = BPS's rural consumption price index
# (2018 = 100, annual mean). The ratio form cancels the GKP/GKG unit difference.
# 2023/24 is calendar 2024 (its main harvest); the normal is the mean of 2018-2022.
# Irrigated-dominant: >= 50% of the province's paddy land irrigated (Satu Data 2019);
# rain-fed-dominant: below. Provinces with a price in 2018 and 2024 and at least three of
# 2018-2022. G-K6 passes when the median change in irrigated-dominant provinces is > 0 AND in
# rain-fed-dominant provinces < 0; either way it is published, with every province shown.
FARMERS = {"price": "GKP farm level, annual average, BPS HPG editions", "event_year": 2024,
           "normal_years": (2018, 2022), "irrigated_dominant_share": 0.5}
