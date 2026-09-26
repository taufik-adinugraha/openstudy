"""Phase B · what the pre-registration (config.py, commit 1003fb1) leaves open, decided in code.

Every entry below was written before the check it affects was run, and before any model was fitted
on real data or scored on a held-out city. Each carries the UTC time it was written. Nothing here
changes a threshold, a feature list or a parameter in config.py; where the registered text fixes
something, this file only names how it is computed. A later change is a dated amendment appended
to AMENDMENTS, never an edit of an entry.
"""

from __future__ import annotations

PREREG_COMMIT = "1003fb1"
PHASE_A_COMMIT = "4225e4d"
AUTHOR_LINE = "Analysis: Taufik Adi Nugraha (openstudy.id)"

# ── implementation constants (decisions D25, D13, D14) ───────────────────────────────────────
ESTIMATE_DAYS = 92                  # the dashboard's window: this many days ending on GEOS-CF's last day
FLAG_PERCENTILE = 95                # unlike-training flag: above this percentile of Thai out-of-fold scores
FLAG_SAMPLE = 20_000                # Thai station-days scored out of fold to set the flag's threshold
BOOT_REPS = 1000                    # G-A1 month-block bootstrap resamples
BOOT_LEVEL = 0.95                   # its percentile interval
BURNING_MONTHS = (1, 2, 3, 4)       # G-A1 sensitivity: January-April
BURNING_CITIES = ("Hanoi", "Vientiane", "Yangon")
THAI_UNIT_MIN_DAYS = 365            # G-A3 and G-A10: Thai units scored only with this many station-days
POINT_ID = "KH-PHNOM-PENH"          # the estimate point for Phnom Penh (no monitor exists there)
KNN_WORKING_MEMORY_MB = 96          # sklearn distance blocks, so the kNN stays small on a shared VM

# The time each decision was written (UTC), taken from the clock when the entry was added.
DECISIONS = [
    {"id": "D1", "when": "2026-09-25T20:05Z", "affects": ["M1", "M2", "80% range", "G-A3", "G-A7", "G-A10"],
     "text": "Thai hold-out units are the distinct `city` values of Thai reference station-days in the table (a "
             "province; Bangkok's six BMR provinces are the one unit 'Bangkok'), sorted in Python's default string "
             "order; fold = rank mod 10. The same folds serve PM2.5, the quantile models and NO2."},
    {"id": "D2", "when": "2026-09-25T20:05Z", "affects": ["unlike-training score", "G-A5"],
     "text": "The reference set for the unlike-training score is 'a fixed 200,000-row sample of the Thai training "
             "rows'. When the Thai training table has fewer rows than that, the reference set is every Thai training "
             "row; otherwise a sample drawn once with the registered seed."},
    {"id": "D3", "when": "2026-09-25T20:05Z", "affects": ["M2", "80% range", "G-A10"],
     "text": "n_estimators is the median of the ten folds' best iterations, rounded half up to a whole number."},
    {"id": "D4", "when": "2026-09-25T20:05Z", "affects": ["G-A3", "G-A4", "G-A7", "G-A10", "80% range"],
     "text": "Out-of-fold predictions (M2, the two quantile models, NO2) come from models refitted on the other nine "
             "folds with the fixed n_estimators, not from the early-stopped models, whose stopping point saw the "
             "fold being predicted. M1's out-of-fold predictions come from the same folds."},
    {"id": "D5", "when": "2026-09-25T20:05Z", "affects": ["M2", "G-A10"],
     "text": "Early stopping validates on the left-out Thai fold, carrying the same weights as training, with "
             "LightGBM's default l2 metric on the log1p scale."},
    {"id": "D6", "when": "2026-09-25T20:05Z", "affects": ["80% range", "G-A4", "G-A5"],
     "text": "The quantile models use objective 'quantile' with alpha 0.10 and 0.90; every other entry of M2_PARAMS "
             "is unchanged, and their number of trees is M2's n_estimators."},
    {"id": "D7", "when": "2026-09-25T20:05Z", "affects": ["80% range", "G-A4"],
     "text": "The conformal adjustment is the finite-sample conformal quantile of the Thai out-of-fold scores "
             "max(lo - y, y - hi): the ceil((n+1) x 0.8)-th smallest, unweighted."},
    {"id": "D8", "when": "2026-09-25T20:05Z", "affects": ["M1", "M2", "80% range", "G-A10"],
     "text": "The weights 1/sqrt(station-days of the unit) apply to fitting: M1's least squares, every LightGBM fit "
             "and its early-stopping loss. Every score (RMSE, skill, coverage, CSI, the conformal quantile) is "
             "unweighted over station-days, as the rules are written."},
    {"id": "D9", "when": "2026-09-25T20:05Z", "affects": ["G-A1", "G-A2", "G-A3", "G-A4", "G-A5", "G-A6", "G-A8"],
     "text": "A station-day is scored only where all three rungs give an estimate: M1 needs its seven terms "
             "(gcf_pm25 >= 0, gcf_zpbl > 0, pw_ws10m and pw_precip_mm present). The same station-days serve every "
             "check and every rung; the number removed is recorded."},
    {"id": "D10", "when": "2026-09-25T20:05Z", "affects": ["M1"],
     "text": "M1's estimate is expm1 of the fitted value with no retransformation correction, as written; the fit "
             "has an intercept."},
    {"id": "D11", "when": "2026-09-25T20:05Z", "affects": ["M2"],
     "text": "A missing M2 feature stays missing (LightGBM's own handling). gcf_aod_ssc is missing on every v2 day, "
             "because v2 folds the two sea-salt modes into one; fires are missing on outage days."},
    {"id": "D12", "when": "2026-09-25T20:05Z", "affects": ["unlike-training score", "G-A5"],
     "text": "The unlike-training score standardises each non-date M2 feature with the Thai training mean and "
             "standard deviation (ddof 0), sets a missing value to 0 (the Thai mean) after standardising, and "
             "averages the Euclidean distances to the 20 nearest reference rows."},
    {"id": "D13", "when": "2026-09-25T20:05Z", "affects": ["dashboard flag (decides no check)"],
     "text": "The dashboard flags a day 'unlike training' when its score is above the 95th percentile of the scores "
             "of a seeded 20,000-row sample of Thai station-days, each scored against the reference rows outside its "
             "own fold, which is how a held-out city stands to Thailand. The flag decides no check."},
    {"id": "D14", "when": "2026-09-25T20:05Z", "affects": ["G-A1 (sensitivity)"],
     "text": "G-A1's bootstrap resamples calendar-month blocks (year and month) with replacement within each city, "
             "1,000 times with the registered seed, and reports the 95% percentile interval of the median skill."},
    {"id": "D15", "when": "2026-09-25T20:05Z", "affects": ["G-A1 (sensitivity)"],
     "text": "The burning-season skill is M2 against M0 over station-days in January to April of any year, per city."},
    {"id": "D16", "when": "2026-09-25T20:05Z", "affects": ["G-A4", "G-A5"],
     "text": "A ground value is inside the 80% range when lo <= y <= hi (both ends included)."},
    {"id": "D17", "when": "2026-09-25T20:05Z", "affects": ["G-A5"],
     "text": "Quintiles are cut (pandas qcut) over the scored held-out station-days of all eight cities together. "
             "The error is |log1p(y) - log1p(M2)|; rho is Spearman's between bin number 1-5 and the bin's median error."},
    {"id": "D18", "when": "2026-09-25T20:05Z", "affects": ["G-A6"],
     "text": "'Before' is a date earlier than 2021-05-01; 'from' is that date or later."},
    {"id": "D19", "when": "2026-09-25T20:05Z", "affects": ["G-A7"],
     "text": "G-A7's rows are Thai eligible station-days dated 2025-08-05 to 2025-11-30 with gcf_pm25_v1 and "
             "gcf_pm25_v2 present and a v2 cell-day in geoscf_days. The v2 inputs replace every gcf_* feature with "
             "that v2 cell-day's value (gcf_aod_ssc and so the v1-style total are as v2 has them). Each row is "
             "predicted by its own fold's model. RMSE is pooled over the rows."},
    {"id": "D20", "when": "2026-09-25T20:05Z", "affects": ["G-A8"],
     "text": "Pooled CSI sums hits, misses and false alarms over the qualifying cities; 'a majority' is more than "
             "half of them. With no qualifying city the check is not testable. The M2 flag uses its point estimate."},
    {"id": "D21", "when": "2026-09-25T20:05Z", "affects": ["G-A9"],
     "text": "A brand is the OpenAQ provider (AirGradient, Clarity). The correction is unweighted least squares over "
             "all of the brand's Bangkok pair-days. A pair-day needs the low-cost day (>= 18 hours), the partner "
             "reference's valid day and pw_rh2m; GEOS-CF is not needed. Transfer sensors are the brand's low-cost "
             "sensors outside Bangkok with >= 60 pair-days. Jakarta Marunda is the transfer sensor in Jakarta. The "
             "80% and 50% shares count every transfer sensor, Jakarta included."},
    {"id": "D22", "when": "2026-09-25T20:05Z", "affects": ["G-A10"],
     "text": "NO2's rows are Thai reference station-days with no2_ppb and gcf_no2 present; their weights use NO2 "
             "station-days per unit; n_estimators is chosen for NO2 by the same early-stopping rule on the NO2 target."},
    {"id": "D23", "when": "2026-09-25T20:05Z", "affects": ["G-A3"],
     "text": "The Thai reference score uses units with >= 365 eligible station-days; a unit's skill compares M2's "
             "out-of-fold estimates with M0 on the unit's station-days."},
    {"id": "D24", "when": "2026-09-25T20:05Z", "affects": ["chosen model"],
     "text": "M1's G-A1-style outcome applies G-A1's thresholds to M1 against M0. The dashboard's central estimate is "
             "the chosen rung's; the 80% range and the unlike-training flag are shown whichever rung is chosen, since "
             "each is defined once (the quantile models, M2's features)."},
    {"id": "D25", "when": "2026-09-25T20:05Z", "affects": ["dashboard estimates (decide no check)"],
     "text": "The dashboard shows the 92 days ending on GEOS-CF's last day. Each held-out city is shown at its "
             "reference station with the most eligible station-days. Phnom Penh, which has no monitor, is shown at the "
             "metro centre in config.METROS, with its inputs built by points.py as phase A built the stations'."},
    {"id": "D26", "when": "2026-09-25T20:05Z", "affects": ["dashboard (decides no check)"],
     "text": "The live feeds are read for display only: never scored and never in the freeze, since cron adds to them "
             "every hour. Only feeds that report PM2.5 as a concentration are shown (Singapore's regional readings, "
             "Hanoi's network); a local day counts with >= 18 hours holding a value."},
    {"id": "D27", "when": "2026-09-25T20:05Z", "affects": ["all"],
     "text": "Before the freeze the code ran only on a synthetic table of the same shape (table.synthetic); no model "
             "was fitted on real rows and no held-out city was scored."},
]

# ── amendments after a result (dated; the first run stays in every record's run_history) ─────
AIRNOW_FAULT_UG = 985.0             # A1: an hourly value the AirNow feeds use as a fault code

AMENDMENTS: list[dict] = [
    {"id": "A1", "date": "2026-09-25", "when": "2026-09-25T22:35Z", "kind": "bug fix (input validity)",
     "found": "after the first run, from the distribution of the held-out ground series",
     "change": "A station-day whose hourly values include 985 µg/m³ is not a valid PM2.5 day. 985 is a fault code in "
               "the AirNow feeds (US embassy and consulate monitors): 349 station-days carry it, all in the held-out "
               "cities (Viet Nam 240, Indonesia 77, Lao PDR 32), 148 of them in every hour, so their daily means were "
               "985 µg/m³ or a blend of it with real readings. The registered validity range (0 to 1,000 µg/m³ for the "
               "daily mean) did not catch it. No Thai training row carries it, so no model changes; the held-out "
               "scores, and every check that reads them, are recomputed under a new freeze. No threshold, feature or "
               "parameter changes. The first run's outcomes are kept in each check's run_history and published "
               "beside the amended ones."},
    {"id": "A2", "date": "2026-09-26", "when": "2026-09-26T00:25Z", "kind": "wording (no computation)",
     "found": "after the second run, reading the generated answer",
     "change": "The answer's sentence on the ranges said 'one of eight cities were'; it now agrees in number and names the "
               "registered band. wording.py is part of the frozen code, so this is a new freeze and a re-run, with the "
               "same models and the same numbers."},
    {"id": "A3", "date": "2026-09-26", "when": "2026-09-26T01:50Z", "kind": "wording (no computation)",
     "found": "after the third run: the A2 sentence read 'one of eight city was'",
     "change": "Every generated count now agrees in number in all cases (none, one, several, all), tested on each branch "
               "before this freeze: the range sentence, the tally sentence and two check findings. A fourth freeze and a "
               "re-run, with the same models and the same numbers."},
]
