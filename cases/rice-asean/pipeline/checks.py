"""The ten pre-registered checks (config.GATES, commit 4dbcc5c), run exactly as written.

Nothing in this file sets or changes a pass mark, a definition or the radar detector: every mark,
window and outcome rule is read from config.py. This script refuses to run unless the code and the
inputs match the latest freeze (data/freeze.json); it writes that digest into every record and keeps
a run_history in each. validate.py refuses to publish a record whose digest is not the latest
freeze's.

Choices the registered text leaves open are listed in DECISIONS below, each dated. They were
written into this file before its first run on real data (the commit that adds them precedes the
freeze). A decision found wanting after a result is not edited: it gets a new, dated entry, a
re-freeze and a disclosed run_history entry.

    uv run --group cnn python pipeline/checks.py [G-R1 G-R2 ...]
Writes data/check_<id>.json for G-R1..G-R10.
"""

from __future__ import annotations

import ast
import datetime as dt
import json
import math
import sys
import time

import numpy as np
import pandas as pd
from scipy import stats

import detector
from config import (CROP_LAG_DAYS, DATA, DISCLOSED, GATES, LUZON_PROVINCES, OUTCOME_STATUS, PERMUTATIONS,
                    RADAR_DETECTOR, REGIONS, REPO, RICE, S1A_END, SEARCH_WINDOW, SEED, VN_MERGER, require_gates)
from freeze import fingerprint, latest
from onset_rules import RULES

GATE = {g["id"]: g for g in GATES}
T = {g["id"]: g["threshold"] for g in GATES}
OFF = DATA / "official"
NORTH = ("mekong", "thai_central", "central_luzon", "tonle_sap")
ALL_REGIONS = ("java", *NORTH)
SEASONS = {"north": (1981, 2025), "java": (1981, 2025)}          # Java 1981 = 1981/82
COUNTRY = {"java": ("bmkg", "area_mean"), "mekong": ("vn_south", "cells"), "thai_central": ("tmd", "cells"),
           "central_luzon": ("pagasa", "cells"), "tonle_sap": ("bmkg", "area_mean")}
COMMON = ("bmkg", "area_mean")
RUN: dict = {}

# ── decisions the registered text leaves open (dated; written before the first real run) ─────
DECISIONS = [
    {"id": "D1", "date": "2026-09-25", "applies": ["G-R1", "G-R2", "G-R3", "G-R4", "G-R5", "G-R6"],
     "text": "Onset day for PAGASA's rule, whose own search window is 1 May-31 July, is counted from 1 March like "
             "every northern rule (the common definition); a censored PAGASA unit-season counts as 1 August, the "
             "day after its own window ends (day 153 from 1 March). Censored under the other rules: 1 November in "
             "the north, 1 April in Java."},
    {"id": "D2", "date": "2026-09-25", "applies": ["G-R1", "G-R2", "G-R3", "G-R4", "G-R5", "G-R6"],
     "text": "'At least half of the units are dated': the denominator is every unit of the region (or province) "
             "in data/unit_summary.parquet; the region (province) onset is the median of the dated units' onset "
             "days (a half day when their number is even). The same half rule applies to a province onset."},
    {"id": "D3", "date": "2026-09-25", "applies": ["G-R1", "G-R2", "G-R4", "G-R5"],
     "text": "Spearman's rho is scipy.stats.spearmanr with average ranks for ties, over the seasons (years) where "
             "both values exist. Fewer than 3 pairs, or a constant series, gives no rho."},
    {"id": "D4", "date": "2026-09-25", "applies": ["G-R2", "G-R3"],
     "text": "Permutation p: the ENSO values are shuffled across the region's seasons 10,000 times, each shuffle "
             "numpy.random.default_rng(20260925).permutation drawn in sequence, a fresh generator for each region "
             "and index; p = (1 + shuffles with rho >= observed) / (1 + 10,000)."},
    {"id": "D5", "date": "2026-09-25", "applies": ["G-R2"],
     "text": "The share of units with rho >= 0.3 counts units with at least 10 dated seasons; each unit's rho is "
             "its own onset day against the same ENSO season."},
    {"id": "D6", "date": "2026-09-25", "applies": ["G-R1"],
     "text": "A declared onset is the first day of the period the agency names (PAGASA's 1961-2018 table names a "
             "5-day period, and its criteria say 'a start of a five-day period'). Where the agency names no period "
             "and gives only the day it declared the onset (PAGASA 2019-2024 and 2026; any TMD or Nam Bo "
             "declaration worded that way), that day is used; it can trail the period's start by a few days, so "
             "PAGASA's table years alone are shown beside the check and decide nothing. An agency is testable when "
             "its declared dates cover at least 10 years of 1981-2025; the comparison uses those years that also "
             "have a region onset. Differences are region onset minus declared date, in days."},
    {"id": "D7", "date": "2026-09-25", "applies": ["G-R4"],
     "text": "OAE's 'percent of planted area' rows (item ร้อยละเนื้อที่เพาะปลูก) of the major crop are the monthly "
             "shares; weights are divided by their sum (they need not add to 100); a province-year's crop year "
             "starts in the calendar year of its first month row (Buddhist-era year minus 543), and days count "
             "from 1 March of that year, which is also the onset season it is paired with. SD is the sample SD "
             "(n - 1)."},
    {"id": "D8", "date": "2026-09-25", "applies": ["G-R5"],
     "text": "'All ecosystems' is PSA's 'Palay' row (its own total of irrigated and rain-fed); the largest gap "
             "between that row and irrigated + rain-fed is recorded. A year with Q3 + Q4 missing or zero is left "
             "out; years 1987-2025."},
    {"id": "D9", "date": "2026-09-25", "applies": ["G-R6", "G-R7"],
     "text": "Sown area is the season-to-date figure transcribed from each monthly report (vn_sown.py), placed at "
             "the end of the report's month. Kien Giang's narrative often says 'as of the 15th'; placing those "
             "figures on the 15th is shown beside G-R6 and decides nothing. A month with no report is bridged by "
             "linear interpolation between the reports on either side. Kien Giang's 2025 summer-autumn season "
             "uses only reports before the merger (to June 2025)."},
    {"id": "D10", "date": "2026-09-25", "applies": ["G-R6"],
     "text": "The 50% date is compared with the province onset (Viet Nam's rule, cells) in days from 1 March of "
             "the season's year. A season whose first report is already at or above 50% ('on or before' its "
             "month end) precedes the onset if that month end does; otherwise it cannot be placed and is not a "
             "testable season. Merged An Giang's area is the pre-merger An Giang and Kien Giang units."},
    {"id": "D11", "date": "2026-09-25", "applies": ["G-R7"],
     "text": "'All seasons' of merged An Giang are the seasons its reports follow as season-to-date progress: "
             "summer-autumn 2025, autumn-winter 2025, the 2025-26 wet-season and winter-spring crops, summer-autumn "
             "2026 and autumn-winter 2026. The 2024-25 winter-spring and wet-season crops, harvested before the "
             "merger and printed only in year-total rows from August 2025, are left out; counting them is shown "
             "beside the check and decides nothing. An increment is the change from the season's previous report "
             "(negative when a report revises down; kept as printed); a season's first report counts whole in its "
             "month; a month without a row for a season adds nothing for it."},
    {"id": "D12", "date": "2026-09-25", "applies": ["G-R7"],
     "text": "Radar monthly planted hectares are detector events on the primary orbit's full stored record (all "
             "platforms), counted in the month of their date (Karawang: date + 100 days). BPS KSA is the Karawang "
             "regency row (not the province row). The months compared are those in the registered span that both "
             "series have. The 60-150 day lag scan (every whole day) is run for Karawang, where the rule moves "
             "planting to harvest; An Giang compares planting with sowing and has no lag."},
    {"id": "D13", "date": "2026-09-25", "applies": ["G-R8"],
     "text": "The CNN is rice-security's dl_karawang_fold.pt with its stored channel normalisation; its "
             "preprocessing is that case's own code (backscatter.normalise_incidence, resample, smooth; core's "
             "STEP0/STEP1 and int16 rounding), run unchanged on its own grid (SAR_START 2022-07-01 to SAR_END "
             "2026-08-31, 6-day steps, steps 1-252). A 100 m cell is a 5 x 5 block of the pilot's 20 m grid with at "
             "least 13 paddy pixels; its value on a date is the linear-power mean of its paddy pixels, converted to "
             "dB, when at least 13 of them are valid. Every primary-orbit acquisition is used, including those "
             "outside the grid's span, so the interpolation reaches both ends of the window (the reason the fetch "
             "was extended to 2022). A cell whose 252 steps are not all finite is left out and counted. The class "
             "is the arg-max of the four outputs; crops per year = the class number."},
    {"id": "D14", "date": "2026-09-25", "applies": ["G-R8"],
     "text": "Official cropping intensity: NSO planted area of pre-merger An Giang, (spring + autumn + winter) / "
             "spring for each of 2022, 2023 and 2024, then the mean of the three ratios; a missing winter value "
             "counts as zero (recorded)."},
    {"id": "D15", "date": "2026-09-25", "applies": ["G-R9"],
     "text": "Sentinel-1A only means acquisitions whose platform is exactly sentinel-1a, dated 2023-01-01 to "
             "2026-06-30 inclusive; the detector runs on that subset of each orbit. A primary event matches the "
             "nearest second-orbit event of the same pixel within 30 days (inclusive; ties go to the earlier; "
             "not one-to-one). The median is over matched events. Sentinel-1D-only months: calendar months from "
             "July 2026 to the last acquisition in which every acquisition of the pilot, on any orbit, is "
             "sentinel-1d."},
    {"id": "D16", "date": "2026-09-25", "applies": ["G-R10"],
     "text": "A call is logged when a regency's BMKG onset for 2026/27 is first 'onset_provisional' (its three "
             "dasarian include preliminary CHIRPS). Regencies already dated at the job's first run count, with "
             "that run's time and a flag. An onset dated on final data alone was never an early call and is not "
             "logged. A regency is scorable when final CHIRPS covers the called date + 30 days and the final-data "
             "onset is either dated or known to be more than 10 days after the call; 'within 10 days' means an "
             "absolute difference of at most 10 calendar days. If fewer than 60 regencies are scorable on 30 April "
             "2027, the check is not testable."},
    {"id": "D19", "date": "2026-10-26", "applies": ["G-R10"],
     "text": "The daily check ended on 26 October 2026, when the owner ended all periodic data collection (the El "
             "Niño and rice case's spec, Amendment 1). Its last run was on 20 October 2026, before Java's rains "
             "began, with one regency called (Kota Bogor, 15 October 2026). No further call will be logged, so the "
             "60 scorable regencies the rule needs cannot be reached: the check is not testable from that date, and "
             "is recorded so without waiting for 30 April 2027. The rule, its pass marks and the one call stand."},
    {"id": "D17", "date": "2026-09-25", "applies": ["G-R1"],
     "text": "Viet Nam's southern station states one date for Nam Bo only in some years. A row counts when it "
             "declares the season for Nam Bo as a whole or for Tay Nam Bo (the Mekong Delta itself); statements for "
             "Ho Chi Minh City alone, single districts or single gauges are listed and not counted. TMD's "
             "announcements count when they declare the start of the rainy season for Thailand or upper Thailand."},
    {"id": "D18", "date": "2026-09-26", "added_after_results": True,
     "applies": ["G-R1", "G-R2", "G-R4", "G-R6", "G-R7", "G-R8", "G-R9"],
     "text": "Sensitivities added after the results, each deciding nothing. G-R1: BMKG's rule against the agencies' "
             "declarations; TMD without the years taken from its monthly or annual summaries; Viet Nam's southern "
             "station counting every statement found. G-R1 and G-R2: a 5-day-total version of the PAGASA and TMD "
             "rules, where a unit's onset is the first day on which more than half (PAGASA) or more than 60% (TMD) of "
             "its weighted cells have 25 mm or more over the next five days, with the rule's own search window. "
             "G-R4: BMKG's onset in place of TMD's. G-R6: the latest reported figure in place of the largest. G-R7 "
             "An Giang: without the month that carries the seasons sown before the span (July 2025), and also "
             "without August 2026. G-R8: models that give every cell two, or three, crops a year. G-R9: each "
             "primary-track event matched against the second track of a random other pixel "
             "(numpy.random.default_rng(20260925).permutation of the pixels)."},
]


# ── bug fixes after the first run (dated; each re-frozen, every check re-run, disclosed in run_history) ──
REVISIONS = [
    {"id": "V1", "date": "2026-09-25", "title": "This season's onset dates",
     "found_by": "the first run of the Mekong sowing check found no onset for merged An Giang's 2026 season",
     "change": "When the onset table was built, this season's rain was read from the preliminary file instead of "
               "the final one for the three national rules' cell-share versions, so none of this season's dates "
               "under those rules was set. Fixed; the table was rebuilt and compared row by row: only this season's "
               "rows changed, every earlier season is identical. No threshold, definition or detector changed.",
     "affects": ["G-R6"], "affects_text": "the Mekong sowing check (G-R6) and this season's dates on the dashboard",
     "unaffected": "every check that reads only earlier seasons (G-R1 to G-R5) and every radar check"},
    {"id": "V2", "date": "2026-09-25", "title": "The Mekong sowing check's verdict",
     "found_by": "reading the check's record: both testable seasons were half sown after the onset, yet it read "
                 "'inconclusive'",
     "change": "The check's code did not count a season half sown after the onset as such. Fixed; the rule, its "
               "marks and the inputs are unchanged.",
     "affects": ["G-R6"], "affects_text": "the Mekong sowing check (G-R6)",
     "unaffected": "every other check"},
    {"id": "V3", "date": "2026-09-26", "title": "Java's list of regencies and cities",
     "found_by": "a review of the unit list",
     "change": "Java's list held two reservoirs and a forest area that the boundary file carries as if they were "
               "regencies. They were removed, leaving Java's regencies and cities; the Java rain series, onset table "
               "and normal were rebuilt from the same data. No threshold, definition or detector changed.",
     "affects": ["G-R2", "G-R10"], "affects_text": "the El Niño check's Java clause (G-R2), the early-call log (G-R10) "
                                                  "and the Java figures on the dashboard",
     "unaffected": "every other region and every other check"},
]
# The same re-freeze carried a wording change only: the answer sentence and the check names shown on the pages
# (wording.py) were rewritten to say only what was measured. No computation changed.
WORDING_REVISION = {"date": "2026-09-26", "what": "wording only: the answer sentence and the plain check names; "
                                                  "no computation changed"}


def decisions_for(gid: str) -> list:
    return [d for d in DECISIONS if gid in d["applies"]]


# ── small helpers ──────────────────────────────────────────────────────────────────────
def clean(x):
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return None if not math.isfinite(float(x)) else float(x)
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, (dt.date, pd.Timestamp, pd.Period)):
        return str(x)[:10] if not isinstance(x, pd.Period) else str(x)
    return x


def spearman(x, y) -> tuple[float | None, int]:
    a, b = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(a) & np.isfinite(b)
    a, b = a[ok], b[ok]
    if len(a) < 3 or np.ptp(a) == 0 or np.ptp(b) == 0:
        return None, int(len(a))
    return float(stats.spearmanr(a, b).statistic), int(len(a))


def perm_p(x, y, rho: float | None) -> float | None:
    """One-sided (rho >= observed) permutation p, decision D4."""
    if rho is None:
        return None
    a, b = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(a) & np.isfinite(b)
    ra, rb = stats.rankdata(a[ok]), stats.rankdata(b[ok])
    rng = np.random.default_rng(SEED)
    ra = (ra - ra.mean()) / np.sqrt(((ra - ra.mean()) ** 2).sum())
    rb = (rb - rb.mean()) / np.sqrt(((rb - rb.mean()) ** 2).sum())
    hits = 0
    for _ in range(PERMUTATIONS):
        if float(ra @ rb[rng.permutation(len(rb))]) >= rho - 1e-12:
            hits += 1
    return (1 + hits) / (1 + PERMUTATIONS)


def pearson(x, y) -> float | None:
    a, b = np.asarray(x, float), np.asarray(y, float)
    if len(a) < 3 or np.std(a) == 0 or np.std(b) == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def hemi(region: str) -> str:
    return REGIONS[region]["hemisphere"]


def season_start(region: str, s: int) -> dt.date:
    return dt.date(s, 3, 1) if hemi(region) == "N" else dt.date(s, 8, 1)


def window_end(region: str, s: int, rule: str) -> dt.date:
    if rule == "pagasa":
        return dt.date(s, *map(int, RULES["pagasa"]["params"]["search"][1].split("-")))
    e = SEARCH_WINDOW[hemi(region)][1]
    return dt.date(s + (1 if hemi(region) == "S" else 0), *map(int, e.split("-")))


# ── the onset tables, read the common way ───────────────────────────────────────────────
_ON = None
UNITS = None


def onset_table() -> pd.DataFrame:
    global _ON, UNITS
    if _ON is None:
        _ON = pd.read_parquet(DATA / "onset" / "onset.parquet")
        UNITS = pd.read_parquet(DATA / "unit_summary.parquet")
    return _ON


def unit_days(region: str, rule: str, variant: str) -> pd.DataFrame:
    """unit_id, season, days (from the season's search start), status; the common definitions + D1."""
    on = onset_table()
    d = on[(on["region"] == region) & (on["rule"] == rule) & (on["variant"] == variant) & on["criterion"].isna()].copy()
    starts = {s: season_start(region, s) for s in d["season"].unique()}
    ends = {s: window_end(region, s, rule) for s in d["season"].unique()}
    days = []
    for r in d.itertuples():
        if r.status in ("onset", "onset_provisional") and r.onset_date is not None and not pd.isna(r.onset_date):
            days.append((pd.Timestamp(r.onset_date).date() - starts[r.season]).days)
        elif r.status == "censored":
            days.append((ends[r.season] + dt.timedelta(days=1) - starts[r.season]).days)
        else:
            days.append(np.nan)
    d["days"] = days
    return d[["unit_id", "season", "days", "status"]]


def area_onset(ud: pd.DataFrame, units: list[str], seasons) -> pd.DataFrame:
    """Median onset day over `units` per season, when at least half of them are dated (D2)."""
    u = ud[ud["unit_id"].isin(units)]
    rows = []
    for s in seasons:
        g = u[(u["season"] == s) & u["days"].notna()]
        n = len(units)
        rows.append({"season": s, "days": float(np.median(g["days"])) if len(g) and len(g) >= n / 2 else np.nan,
                     "n_dated": int(len(g)), "n_units": n})
    return pd.DataFrame(rows)


def units_of(region: str, provinces=None) -> list[str]:
    onset_table()
    u = UNITS[UNITS["region"] == region]
    if provinces is not None:
        u = u[u["province"].isin(provinces)]
    return sorted(u["unit_id"])


def seasons_for(region: str) -> range:
    a, b = SEASONS["java" if region == "java" else "north"]
    return range(a, b + 1)


def region_onset(region: str, rule_variant=None) -> pd.DataFrame:
    rule, variant = rule_variant or COUNTRY[region]
    return area_onset(unit_days(region, rule, variant), units_of(region), seasons_for(region))


# ── ENSO ───────────────────────────────────────────────────────────────────────────────
def enso(index: str) -> dict:
    e = pd.read_parquet(DATA / "enso" / f"{index}.parquet")
    return {(r.season, int(r.year)): float(r.anom) for r in e.itertuples()}


def enso_for(region: str, s: int, table: dict) -> float:
    key = ("DJF", s) if hemi(region) == "N" else ("JAS", s)
    return table.get(key, np.nan)


# ── records ────────────────────────────────────────────────────────────────────────────
def record(gid: str, body: dict) -> dict:
    f = DATA / f"check_{gid}.json"
    prev = json.loads(f.read_text()) if f.exists() else {}
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    hist = list(prev.get("run_history", []))
    entry = {"run": now, "freeze_digest": RUN["digest"], "outcome": body["outcome"], "note": RUN.get("note")}
    if hist and hist[-1].get("freeze_digest") != RUN["digest"]:
        entry["refrozen_since_previous_run"] = True
    if prev:
        moved = moved_numbers(prev, clean(body))
        entry["moved"] = moved[:40]
        entry["moved_count"] = len(moved)
    hist.append(entry)
    g = GATE[gid]
    rec = {"id": gid, "name": g["name"], "rule": g["rule"], "threshold": g["threshold"], "registered": "4dbcc5c",
           "outcome": body["outcome"], "status": OUTCOME_STATUS[body["outcome"]],
           "freeze_digest": RUN["digest"], "frozen": RUN["frozen"], "computed": now,
           "first_run": hist[0]["run"], "decisions": decisions_for(gid), "run_history": hist,
           "revisions": [v for v in REVISIONS if gid in v["affects"]], "revisions_all": REVISIONS, **body}
    f.write_text(json.dumps(clean(rec), indent=1, ensure_ascii=False))
    return rec


SKIP_KEYS = {"run_history", "computed", "frozen", "freeze_digest", "first_run", "decisions", "revisions",
             "revisions_all", "sensitivities", "series", "scan", "pairs", "reports", "months", "radar_share",
             "official_share", "radar_ha", "official_ha", "gap_histogram", "scores", "rule_behaviour", "descriptors"}


def moved_numbers(prev: dict, new: dict, path: str = "") -> list:
    """Numbers in the new record that differ from the previous run's (the registered result fields only)."""
    out = []
    for k, v in new.items():
        if k in SKIP_KEYS or k not in prev:
            continue
        p, q = prev[k], v
        key = f"{path}{k}"
        if isinstance(q, dict) and isinstance(p, dict):
            out += moved_numbers(p, q, key + ".")
        elif isinstance(q, (int, float)) and isinstance(p, (int, float)) and not isinstance(q, bool):
            if abs(float(q) - float(p)) > 1e-9:
                out.append({"field": key, "was": p, "now": q})
        elif isinstance(q, str) and isinstance(p, str) and k == "outcome" and p != q:
            out.append({"field": key, "was": p, "now": q})
    return out


def clause_outcome_corr(med_abs, rho, th) -> str:
    if med_abs is None or rho is None:
        return "not_testable"
    if med_abs <= th["agree_median_abs_days"] and rho >= th["agree_rho"]:
        return "agrees"
    if med_abs > th["disagree_median_abs_days"] or rho < th["disagree_rho"]:
        return "disagrees"
    return "inconclusive"


# ── added after the results (D18): a 5-day-total version of the daily rules, and how the rules behave ──
_DAILY: dict = {}
DIAG_MONTHS = {"central_luzon": (5,), "thai_central": (3, 4)}


def daily_variant(region: str) -> dict:
    """The 5-day-total version of the region's rule (units' onset days) and wet days per pentad at cell level,
    both from the final daily cubes of 1981-2025 (read once)."""
    if region in _DAILY:
        return _DAILY[region]
    from onset import first_hit, rsum, window
    from series import daily_cubes, weights

    rule = COUNTRY[region][0]
    need = {"pagasa": 0.5, "tmd": 0.6}[rule]
    ids, rr, cc, w1, _ = weights(region)
    rows, wet10, all5, n25 = [], [], [], 0
    for y, cube, src in daily_cubes(region):
        if src != "final" or not (1981 <= y <= 2025):
            continue
        X = cube[:, rr, cc].astype(float)
        live = np.isfinite(X).any(0)
        W = w1[:, live]
        X = X[:, live]
        W = W / np.where(W.sum(1, keepdims=True) > 0, W.sum(1, keepdims=True), 1)
        days = pd.date_range(dt.date(y, 1, 1), periods=X.shape[0], freq="D")
        last = int(np.flatnonzero(np.isfinite(X).any(1)).max())
        s5, k5 = rsum(X, 0, 4)
        share = (np.nan_to_num(s5, nan=-1.0) >= 25.0).astype(float) @ W.T
        k = np.repeat(k5.all(1)[:, None], len(ids), 1)
        w0, we = window(region, y, rule)
        lo, hi = (w0 - days[0].date()).days, (we - days[0].date()).days
        st, idx, _ = first_hit(share > need, k, lo, hi, last, 4)
        start, end = season_start(region, y), window_end(region, y, rule)
        for u, s_, i in zip(ids, st, idx):
            d = ((days[i].date() - start).days if s_ == "onset" else
                 (end + dt.timedelta(days=1) - start).days if s_ == "censored" else np.nan)
            rows.append({"unit_id": u, "season": y, "days": d, "status": s_})
        # wet days (>= 1 mm) in the first five CHIRPS pentads of each diagnostic month (all five days long)
        for m in DIAG_MONTHS[region]:
            d0 = (dt.date(y, m, 1) - dt.date(y, 1, 1)).days
            for pk in range(5):
                blk = X[d0 + 5 * pk: d0 + 5 * pk + 5]
                if blk.shape[0] < 5:
                    continue
                tot = blk.sum(0)
                wet = (blk >= 1.0).sum(0)
                sel = np.isfinite(tot) & (tot >= 10) & (tot < 25)
                wet10 += wet[sel].tolist()
                sel2 = np.isfinite(tot) & (tot >= 25) & (tot < 50)
                all5 += (wet[sel2] == 5).tolist()
                n25 += int(sel2.sum())
    out = {"units": pd.DataFrame(rows), "rule": rule, "share_needed": need,
           "wet_days_10_25mm": float(np.mean(wet10)) if wet10 else None, "pentads_10_25mm": len(wet10),
           "share_all5_wet_25_50mm": float(np.mean(all5)) if all5 else None, "pentads_25_50mm": n25,
           "months": list(DIAG_MONTHS[region])}
    _DAILY[region] = out
    return out


def rule_behaviour() -> dict:
    """How the rainfall-only rules behave on CHIRPS daily data (added after the results; decides nothing)."""
    out = {}
    lz = unit_days("central_luzon", "pagasa", "cells")
    lz = lz[lz["season"].between(1981, 2025)]
    may1 = (dt.date(2000, 5, 1) - dt.date(2000, 3, 1)).days
    rl = region_onset("central_luzon")
    dl = daily_variant("central_luzon")
    out["central_luzon"] = {"rule": "pagasa", "wet_days_in_10_25mm_pentads_may": dl["wet_days_10_25mm"],
                            "share_25_50mm_pentads_all_five_days_wet": dl["share_all5_wet_25_50mm"],
                            "unit_seasons": int(lz["days"].notna().sum()),
                            "share_unit_seasons_on_1_may": float((lz["days"] == may1).mean()),
                            "region_seasons_on_1_may": int((rl["days"] == may1).sum()),
                            "region_seasons": int(rl["days"].notna().sum()),
                            "censored_unit_seasons": int((lz["status"] == "censored").sum())}
    th = unit_days("thai_central", "tmd", "cells")
    th = th[th["season"].between(1981, 2025)]
    rt = region_onset("thai_central").dropna(subset=["days"]).sort_values("days")
    dt_ = daily_variant("thai_central")
    out["thai_central"] = {"rule": "tmd", "wet_days_in_10_25mm_pentads_mar_apr": dt_["wet_days_10_25mm"],
                           "median_unit_day": float(th["days"].median()),
                           "median_unit_date": str(dt.date(2001, 3, 1) + dt.timedelta(days=int(th["days"].median()))),
                           "earliest_region_onsets": [{"season": int(r.season), "days": float(r.days),
                                                       "date": str(dt.date(int(r.season), 3, 1)
                                                                   + dt.timedelta(days=int(r.days)))}
                                                      for r in rt.head(3).itertuples()],
                           "censored_unit_seasons": int((th["status"] == "censored").sum())}
    return out


def total_only_onset(region: str) -> pd.DataFrame:
    return area_onset(daily_variant(region)["units"], units_of(region), seasons_for(region))


# ── G-R1: the rule matches the agency ───────────────────────────────────────────────────
AGENCY_REGION = {"pagasa": "central_luzon", "tmd": "thai_central", "srhmc": "mekong"}
AGENCY_AREA = {"pagasa": "all of the western Philippines (Climate Type I stations), wider than Central Luzon",
               "tmd": "Thailand as a whole (decided on upper Thailand), wider than the lower Chao Phraya plain",
               "srhmc": "Nam Bo (the South East and the Mekong Delta together), wider than the delta"}


def g_r1() -> dict:
    th = T["G-R1"]
    ag = pd.read_parquet(DATA / "agency" / "agency_dates.parquet")
    clauses = {}
    for agency, region in AGENCY_REGION.items():
        a = ag[(ag["agency"] == agency) & ag["year"].between(1981, 2025) & ag["use"]]
        a = a.drop_duplicates("year", keep="first")
        ro = region_onset(region).set_index("season")["days"]
        pairs = []
        for r in a.itertuples():
            dd = (pd.Timestamp(r.declared).date() - dt.date(int(r.year), 3, 1)).days
            rd = ro.get(int(r.year), np.nan)
            pairs.append({"year": int(r.year), "declared": str(r.declared)[:10], "declared_days": dd,
                          "region_days": rd, "diff_days": rd - dd if np.isfinite(rd) else None,
                          "source": r.source_url, "kind": r.kind, "quote": r.quote,
                          "note": getattr(r, "note", None), "published": getattr(r, "published", None)})
        found = len(a)
        comp = [p for p in pairs if p["diff_days"] is not None]
        if found < th["min_years"]:
            out, med, rho, n = "not_testable", None, None, len(comp)
        else:
            med = float(np.median([abs(p["diff_days"]) for p in comp])) if comp else None
            rho, n = spearman([p["declared_days"] for p in comp], [p["region_days"] for p in comp])
            out = clause_outcome_corr(med, rho, th)
        clauses[agency] = {"agency": agency, "region": region, "rule": COUNTRY[region], "years_found": found,
                           "n_compared": len(comp), "median_abs_days": med, "rho": rho,
                           "median_diff_days": float(np.median([p["diff_days"] for p in comp])) if comp else None,
                           "outcome": out, "area": AGENCY_AREA[agency], "pairs": pairs}
    # sensitivity (decides nothing): PAGASA's own table years only (periods, not declaration days)
    sens = {}
    pg = clauses["pagasa"]
    tab = set(ag[(ag["agency"] == "pagasa") & (ag["kind"] == "table_period_start")]["year"])
    comp = [p for p in pg["pairs"] if p["diff_days"] is not None and p["year"] in tab]
    if len(comp) >= th["min_years"]:
        med = float(np.median([abs(p["diff_days"]) for p in comp]))
        rho, _ = spearman([p["declared_days"] for p in comp], [p["region_days"] for p in comp])
        sens["pagasa_table_only"] = {"what": "PAGASA's 1981-2018 table only (named periods, no declaration days)",
                                     "n": len(comp), "median_abs_days": med, "rho": rho,
                                     "outcome_if_it_decided": clause_outcome_corr(med, rho, th), "decides": False}
    # added after the results (D18); each decides nothing
    def against(rows, onset) -> dict:
        ro_ = onset.set_index("season")["days"]
        comp_ = [(dd, ro_.get(y, np.nan)) for y, dd in rows]
        comp_ = [(a_, b_) for a_, b_ in comp_ if np.isfinite(b_)]
        if len(comp_) < th["min_years"]:
            return {"n": len(comp_), "outcome_if_it_decided": "not_testable", "decides": False}
        diffs = [b_ - a_ for a_, b_ in comp_]
        med_ = float(np.median(np.abs(diffs)))
        rho_, _ = spearman([a_ for a_, _ in comp_], [b_ for _, b_ in comp_])
        return {"n": len(comp_), "median_abs_days": med_, "median_diff_days": float(np.median(diffs)), "rho": rho_,
                "outcome_if_it_decided": clause_outcome_corr(med_, rho_, th), "decides": False,
                "added_after_results": True}

    def declared(agency, keep=None):
        a_ = ag[(ag["agency"] == agency) & ag["year"].between(1981, 2025)]
        a_ = a_[a_["use"]] if keep is None else a_[keep(a_)]
        a_ = a_.drop_duplicates("year", keep="first")
        return [(int(r.year), (pd.Timestamp(r.declared).date() - dt.date(int(r.year), 3, 1)).days)
                for r in a_.itertuples()]

    for agency in ("tmd", "pagasa"):
        region = AGENCY_REGION[agency]
        sens[f"{agency}_bmkg_rule"] = {"what": f"BMKG's rule (area mean) in {REGIONS[region]['name']} against "
                                               f"{agency.upper()}'s declarations",
                                       **against(declared(agency), region_onset(region, COMMON))}
        sens[f"{agency}_five_day_total"] = {"what": f"the 5-day-total version of {agency.upper()}'s rule against its "
                                                    "declarations", **against(declared(agency), total_only_onset(region))}
    sens["tmd_without_summaries"] = {"what": "TMD without the years taken from its monthly or annual summaries",
                                     **against(declared("tmd", lambda a_: a_["use"] & (a_["kind"] != "summary_start")),
                                               region_onset("thai_central"))}
    sens["srhmc_all_rows"] = {"what": "Viet Nam's southern station counting every statement found, including those "
                                      "for Ho Chi Minh City alone, single gauges and the 2015 forecast",
                              **against(declared("srhmc", lambda a_: a_["year"] > 0), region_onset("mekong"))}
    tested = [c["outcome"] for c in clauses.values() if c["outcome"] != "not_testable"]
    if not tested:
        outcome = "pending"
    elif all(o == "agrees" for o in tested):
        outcome = "agrees"
    elif any(o == "disagrees" for o in tested):
        outcome = "disagrees"
    else:
        outcome = "inconclusive"
    return record("G-R1", {"outcome": outcome, "clauses": clauses, "n_testable": len(tested), "sensitivities": sens,
                           "rule_behaviour": rule_behaviour()})


# ── G-R2 / G-R3: El Nino and the start ──────────────────────────────────────────────────
def enso_region(region: str, rule_variant, table: dict) -> dict:
    th = T["G-R2"]
    ro = region_onset(region, rule_variant)
    x = ro["days"].to_numpy(float)
    e = np.array([enso_for(region, int(s), table) for s in ro["season"]])
    rho, n = spearman(x, e)
    p = perm_p(x, e, rho)
    if rho is None:
        out = "inconclusive"
    elif rho >= th["agree_rho"] and p < th["alpha"]:
        out = "agrees"
    elif rho <= th["disagree_rho"]:
        out = "disagrees"
    else:
        out = "inconclusive"
    return {"rule": rule_variant[0], "variant": rule_variant[1], "rho": rho, "p": p, "n_seasons": n,
            "outcome": out, "series": [{"season": int(s), "onset_days": d, "enso": v, "n_dated": int(nd)}
                                       for s, d, v, nd in zip(ro["season"], x, e, ro["n_dated"])]}


def unit_share(region: str, rule_variant, table: dict) -> dict:
    ud = unit_days(region, *rule_variant)
    ud = ud[ud["season"].between(*SEASONS["java" if region == "java" else "north"])]
    rhos = []
    for u, g in ud.groupby("unit_id"):
        g = g.dropna(subset=["days"])
        if len(g) < 10:
            continue
        r, _ = spearman(g["days"], [enso_for(region, int(s), table) for s in g["season"]])
        if r is not None:
            rhos.append(r)
    ge = sum(1 for r in rhos if r >= T["G-R2"]["agree_rho"])
    return {"units_tested": len(rhos), "units_rho_ge_0_3": ge, "share": ge / len(rhos) if rhos else None,
            "median_unit_rho": float(np.median(rhos)) if rhos else None}


def combine_r2(per: dict) -> str:
    th = T["G-R2"]
    n_ag = sum(1 for v in per.values() if v["outcome"] == "agrees")
    n_dis = sum(1 for v in per.values() if v["outcome"] == "disagrees")
    if n_ag >= th["regions_agree"] and n_dis == 0:
        return "agrees"
    if n_dis >= th["regions_disagree"]:
        return "disagrees"
    return "inconclusive"


def g_r2() -> dict:
    roni, oni = enso("roni"), enso("oni")
    per, sens = {}, {}
    for region in ALL_REGIONS:
        per[region] = {**enso_region(region, COUNTRY[region], roni), "units": unit_share(region, COUNTRY[region], roni),
                       "name": REGIONS[region]["name"], "enso_season": "DJF before the onset" if hemi(region) == "N"
                       else "JAS of the season's first year"}
        s = enso_region(region, COUNTRY[region], oni)
        sens[region] = {"rho": s["rho"], "p": s["p"], "n_seasons": s["n_seasons"], "outcome_if_it_decided": s["outcome"]}
    outcome = combine_r2(per)
    oni_outcome = combine_r2({k: {"outcome": v["outcome_if_it_decided"]} for k, v in sens.items()})
    five = {}
    for region in ("central_luzon", "thai_central"):
        ro = total_only_onset(region)
        x = ro["days"].to_numpy(float)
        e = np.array([enso_for(region, int(y), roni) for y in ro["season"]])
        rho, n = spearman(x, e)
        pv = perm_p(x, e, rho)
        th2 = T["G-R2"]
        o = ("inconclusive" if rho is None else "agrees" if rho >= th2["agree_rho"] and pv < th2["alpha"]
             else "disagrees" if rho <= th2["disagree_rho"] else "inconclusive")
        five[region] = {"rho": rho, "p": pv, "n_seasons": n, "outcome_if_it_decided": o}
    return record("G-R2", {"outcome": outcome, "regions": per, "index": "RONI (NOAA CPC relative ONI)",
                           "n_agree": sum(v["outcome"] == "agrees" for v in per.values()),
                           "n_disagree": sum(v["outcome"] == "disagrees" for v in per.values()),
                           "sensitivities": {"oni": {"what": "the classic ONI (current CPC basis) in place of RONI",
                                                     "regions": sens, "outcome_if_it_decided": oni_outcome,
                                                     "decides": False},
                                             "five_day_total": {"what": "the 5-day-total version of the PAGASA and TMD "
                                                                        "rules in Central Luzon and the Thai plain",
                                                                "regions": five, "decides": False,
                                                                "added_after_results": True}}})


def g_r3(r2: dict) -> dict:
    roni = enso("roni")
    per = {}
    for region in ("mekong", "thai_central", "central_luzon"):
        b = enso_region(region, COMMON, roni)
        c = region_onset(region).set_index("season")["days"]
        m = region_onset(region, COMMON).set_index("season")["days"]
        both = pd.concat([c.rename("country"), m.rename("bmkg")], axis=1).dropna()
        rho, n = spearman(both["country"], both["bmkg"])
        country_out = r2["regions"][region]["outcome"]
        flip = {country_out, b["outcome"]} == {"agrees", "disagrees"}
        per[region] = {"name": REGIONS[region]["name"], "country_rule": COUNTRY[region][0],
                       "country_outcome": country_out, "bmkg_outcome": b["outcome"], "bmkg_rho": b["rho"],
                       "bmkg_p": b["p"], "same": country_out == b["outcome"], "flips": flip,
                       "median_diff_days_country_minus_bmkg": float(np.median(both["country"] - both["bmkg"]))
                       if len(both) else None, "rank_corr_rules": rho, "n_seasons": n}
    if all(v["same"] for v in per.values()):
        outcome = "agrees"
    elif any(v["flips"] for v in per.values()):
        outcome = "disagrees"
    else:
        outcome = "inconclusive"
    return record("G-R3", {"outcome": outcome, "regions": per})


# ── G-R4: Thai planting ─────────────────────────────────────────────────────────────────
def g_r4() -> dict:
    th = T["G-R4"]
    t = pd.read_parquet(OFF / "tha_oae_planted_month.parquet")
    t = t[(t["season"] == "major (na pi)") & (t["item"] == "ร้อยละเนื้อที่เพาะปลูก")]
    ud = unit_days("thai_central", "tmd", "cells")
    provs = {}
    for prov, g in t.groupby("province"):
        centres = []
        for cy, h in g.groupby("crop_year"):
            h = h.dropna(subset=["value"])
            y0 = int(h["year"].iloc[0]) if len(h) else None
            w = h["value"].to_numpy(float)
            if y0 is None or w.sum() <= 0:
                continue
            days = np.array([(dt.date(int(r.year), int(r.month), 15) - dt.date(y0, 3, 1)).days for r in h.itertuples()])
            centres.append({"crop_year": cy, "year": y0, "centre_days": float((w * days).sum() / w.sum()),
                            "share_total": float(w.sum())})
        c = pd.DataFrame(centres)
        po = area_onset(ud, units_of("thai_central", [prov]), sorted(c["year"])).set_index("season")["days"] \
            if len(c) else pd.Series(dtype=float)
        c["onset_days"] = [po.get(y, np.nan) for y in c["year"]]
        c = c[c["year"].between(1992, 2024)]
        n = int(c["centre_days"].notna().sum())
        sd = float(c["centre_days"].std(ddof=1)) if n > 1 else None
        informative = n >= th["min_years"] and sd is not None and sd >= th["min_sd_days"]
        rho, npair = spearman(c["centre_days"], c["onset_days"]) if informative else (None, 0)
        provs[prov] = {"years": n, "sd_days": sd, "informative": informative, "rho": rho, "n_pairs": npair,
                       "series": c.to_dict("records")}
    inf = {k: v for k, v in provs.items() if v["informative"] and v["rho"] is not None}
    rhos = [v["rho"] for v in inf.values()]
    med = float(np.median(rhos)) if rhos else None
    share_pos = sum(r > 0 for r in rhos) / len(rhos) if rhos else None
    if len(inf) < th["min_provinces"]:
        outcome = "not_testable"
    elif med >= th["agree_median_rho"] and share_pos >= th["agree_share_positive"]:
        outcome = "agrees"
    elif med <= th["disagree_median_rho"]:
        outcome = "disagrees"
    else:
        outcome = "inconclusive"
    ub = unit_days("thai_central", "bmkg", "area_mean")
    brhos = []
    for prov, v in inf.items():
        c = pd.DataFrame(v["series"])
        pb = area_onset(ub, units_of("thai_central", [prov]), sorted(c["year"])).set_index("season")["days"]
        r_, _ = spearman(c["centre_days"], [pb.get(y, np.nan) for y in c["year"]])
        if r_ is not None:
            brhos.append(r_)
    bmed = float(np.median(brhos)) if brhos else None
    bpos = sum(r_ > 0 for r_ in brhos) / len(brhos) if brhos else None
    bout = ("not_testable" if len(brhos) < th["min_provinces"] else "agrees" if bmed >= th["agree_median_rho"]
            and bpos >= th["agree_share_positive"] else "disagrees" if bmed <= th["disagree_median_rho"] else "inconclusive")
    return record("G-R4", {"outcome": outcome, "provinces": provs, "n_provinces": len(provs), "n_informative": len(inf),
                           "median_rho": med, "share_positive": share_pos,
                           "sensitivities": {"bmkg_onset": {"what": "BMKG's onset (area mean) in place of TMD's",
                                                            "median_rho": bmed, "share_positive": bpos,
                                                            "outcome_if_it_decided": bout, "decides": False,
                                                            "added_after_results": True}},
                           "licence": "OAE open data, CC BY-NC (CKAN licence field); derived statistics only"})


# ── G-R5: Luzon harvest ─────────────────────────────────────────────────────────────────
def q4_share(p: pd.DataFrame, eco: str) -> pd.DataFrame:
    a = p[(p["measure"] == "area_harvested") & (p["ecosystem"] == eco) & p["period"].isin(["Quarter 3", "Quarter 4"])]
    w = a.pivot_table(index=["geo", "year"], columns="period", values="value", aggfunc="first").reset_index()
    w["share"] = w["Quarter 4"] / (w["Quarter 3"] + w["Quarter 4"])
    w.loc[~((w["Quarter 3"] + w["Quarter 4"]) > 0), "share"] = np.nan
    return w[w["year"].between(1987, 2025)]


def r5_from(w: pd.DataFrame, ud: pd.DataFrame) -> dict:
    th = T["G-R5"]
    provs = {}
    for prov in LUZON_PROVINCES:
        g = w[w["geo"] == prov].sort_values("year")
        po = area_onset(ud, units_of("central_luzon", [prov]), g["year"].tolist()).set_index("season")["days"]
        on = [po.get(y, np.nan) for y in g["year"]]
        rho, n = spearman(g["share"], on)
        provs[prov] = {"rho": rho, "n_years": n, "series": [{"year": int(y), "q4_share": s, "onset_days": o}
                                                            for y, s, o in zip(g["year"], g["share"], on)]}
    rhos = [v["rho"] for v in provs.values() if v["rho"] is not None]
    med = float(np.median(rhos)) if rhos else None
    npos = sum(r > 0 for r in rhos)
    if med is None:
        out = "inconclusive"
    elif med >= th["agree_median_rho"] and npos >= th["agree_positive_of_6"]:
        out = "agrees"
    elif med <= th["disagree_median_rho"]:
        out = "disagrees"
    else:
        out = "inconclusive"
    return {"outcome": out, "provinces": provs, "median_rho": med, "n_positive": npos, "n_provinces": len(rhos)}


def g_r5() -> dict:
    p = pd.read_parquet(OFF / "phl_psa_palay.parquet")
    ud = unit_days("central_luzon", "pagasa", "cells")
    main = r5_from(q4_share(p, "Palay"), ud)
    a = p[(p["measure"] == "area_harvested") & p["geo"].isin(LUZON_PROVINCES)]
    piv = a.pivot_table(index=["geo", "year", "period"], columns="ecosystem", values="value", aggfunc="first")
    gap = (piv["Palay"] - piv["Irrigated Palay"].fillna(0) - piv["Rainfed Palay"].fillna(0)).abs()
    sens = {}
    for key, eco in (("rainfed", "Rainfed Palay"), ("irrigated", "Irrigated Palay")):
        s = r5_from(q4_share(p, eco), ud)
        sens[key] = {"what": f"{eco.split()[0].lower()} only", "median_rho": s["median_rho"],
                     "n_positive": s["n_positive"], "outcome_if_it_decided": s["outcome"], "decides": False,
                     "provinces": {k: {"rho": v["rho"], "n_years": v["n_years"]} for k, v in s["provinces"].items()}}
    return record("G-R5", {**main, "palay_vs_sum_max_abs_ha": float(gap.max()) if len(gap) else None,
                           "sensitivities": sens, "left_out": "Aurora (Pacific side of the Sierra Madre)"})


# ── Viet Nam sown area (G-R6, G-R7) ─────────────────────────────────────────────────────
def sown() -> pd.DataFrame:
    d = pd.read_parquet(OFF / "vnm_sown.parquet")
    d["month_end"] = pd.to_datetime(d["month_end"])
    return d


def g_r6() -> dict:
    d = sown()
    ud = unit_days("mekong", "vn_south", "cells")
    kg, agp = "Kiên Giang", ("An Giang", "Kiên Giang")
    specs = [("Kien Giang", "HT 2024", 2024, [kg]), ("Kien Giang", "HT 2025", 2025, [kg]),
             ("An Giang", "HT 2026", 2026, list(agp))]
    seasons, sens = [], []
    for prov, key, year, provinces in specs:
        g = d[(d["season_key"] == key) & (d["province"] == prov)].sort_values("month_end")
        if prov == "Kien Giang" and year == 2025:
            g = g[g["month_end"] < "2025-07-01"]
        po = area_onset(ud, units_of("mekong", provinces), [year]).set_index("season")["days"].get(year, np.nan)
        for placement in ("month_end", "stated_15th"):
            pts = []
            for r in g.itertuples():
                when = r.month_end
                if placement == "stated_15th" and "as of 15/" in (r.note or ""):
                    when = pd.Timestamp(r.report_year, r.report_month, 15)
                pts.append(((when.date() - dt.date(year, 3, 1)).days, r.sown_ha, str(when.date())))
            pts.sort()
            if not pts:
                continue
            top = max(p[1] for p in pts)
            half = top / 2
            on_before, d50 = False, None
            if pts[0][1] >= half:
                on_before, d50 = True, float(pts[0][0])
            else:
                for (x0, y0, _), (x1, y1, _) in zip(pts, pts[1:]):
                    if y0 < half <= y1:
                        d50 = x0 + (half - y0) / (y1 - y0) * (x1 - x0)
                        break
            if d50 is None or not np.isfinite(po):
                precedes, testable = None, False
            elif on_before:
                precedes, testable = (True, True) if d50 < po else (None, False)
            else:
                # plain Python booleans: V2 (numpy booleans failed the identity tests in verdict())
                precedes, testable = (bool(d50 < po), bool(d50 != po))
                if d50 == po:
                    precedes = None
            latest = None
            if placement == "month_end" and not on_before and d50 is not None:
                half_l = pts[-1][1] / 2
                for (x0, y0, _), (x1, y1, _) in zip(pts, pts[1:]):
                    if y0 < half_l <= y1:
                        latest = x0 + (half_l - y0) / (y1 - y0) * (x1 - x0)
                        break
            row = {"area": prov if prov == "Kien Giang" else "An Giang (merged)", "season": key, "year": year,
                   "latest_instead_of_largest": ({"date50_days": latest, "shift_days": latest - d50,
                                                  "latest_ha": pts[-1][1], "decides": False,
                                                  "added_after_results": True} if latest is not None else None),
                   "provinces": provinces, "reports": [{"date": p[2], "sown_ha": p[1]} for p in pts],
                   "largest_ha": top, "half_ha": half, "date50_days": d50,
                   "date50": str(dt.date(year, 3, 1) + dt.timedelta(days=int(math.floor(d50)))) if d50 is not None else None,
                   "on_or_before": on_before, "onset_days": po,
                   "onset_date": str(dt.date(year, 3, 1) + dt.timedelta(days=int(math.floor(po)))) if np.isfinite(po) else None,
                   "sown_half_before_onset": precedes, "testable": testable,
                   "gap_days_onset_minus_date50": (po - d50) if (d50 is not None and np.isfinite(po)) else None}
            (seasons if placement == "month_end" else sens).append(row)

    def verdict(rows):
        tst = [r for r in rows if r["testable"]]
        if len(tst) < T["G-R6"]["min_seasons"]:
            return "not_testable", tst
        if all(r["sown_half_before_onset"] is True for r in tst):
            return "agrees", tst
        if all(r["sown_half_before_onset"] is False for r in tst):
            return "disagrees", tst
        return "inconclusive", tst

    outcome, tst = verdict(seasons)
    s_out, _ = verdict(sens)
    return record("G-R6", {"outcome": outcome, "seasons": seasons, "n_testable": len(tst),
                           "sensitivities": {"stated_15th": {"what": "Kien Giang's figures placed on the 15th, the date "
                                                             "its narrative gives, instead of the month end",
                                                             "seasons": sens, "outcome_if_it_decided": s_out,
                                                             "decides": False}},
                           "merger": VN_MERGER["act"]})


# ── radar ──────────────────────────────────────────────────────────────────────────────
_RADAR: dict = {}


def radar(pilot: str) -> dict:
    if pilot not in _RADAR:
        _RADAR[pilot] = detector.load(pilot)
    return _RADAR[pilot]


def primary_events(pilot: str, which: str = "primary_orbit", mask=None):
    r = radar(pilot)
    state, orbit = RADAR_DETECTOR[which][pilot]
    vh, dates = detector.orbit_stack(r, state, orbit, mask)
    px, ev = detector.events_for(vh, dates)
    return px, ev, dates


AG_SEASONS_IN = ("HT 2025", "TD 2025", "MUA 2025-2026", "DX 2025-2026", "HT 2026", "TD 2026")
AG_SEASONS_OUT = ("DX 2024-2025", "MUA 2024-2025")


def an_giang_increments(seasons) -> pd.Series:
    d = sown()
    d = d[(d["province"] == "An Giang") & d["season_key"].isin(seasons)].sort_values("month_end")
    inc = []
    for key, g in d.groupby("season_key"):
        prev = None
        for r in g.itertuples():
            inc.append((r.month_end.to_period("M"), r.sown_ha - (prev if prev is not None else 0.0)))
            prev = r.sown_ha
    s = pd.Series([v for _, v in inc], index=pd.PeriodIndex([p for p, _ in inc], freq="M"))
    return s.groupby(level=0).sum()


def g_r7() -> dict:
    th = T["G-R7"]
    out = {}
    # Karawang
    px, ev, dates = primary_events("karawang")
    kab = pd.read_parquet(OFF / "idn_bps_kab_month.parquet")
    k = kab[kab["karawang"] & ~kab["is_province_row"]]
    k = k[(k["month"] >= 1) & (k["month"] <= 12)]
    bps = pd.Series(k["ha"].to_numpy(float), index=pd.PeriodIndex([pd.Period(f"{y}-{m:02d}", "M") for y, m in
                                                                   zip(k["year"], k["month"])]))
    bps = bps.groupby(level=0).first()
    span = pd.period_range("2023-05", "2025-12", freq="M")

    def compare(rad: pd.Series, off: pd.Series, months) -> dict:
        m = [p for p in months if p in off.index and np.isfinite(off.get(p, np.nan))]
        a = np.array([rad.get(p, 0.0) for p in m])
        b = np.array([off[p] for p in m])
        sa, sb = (a / a.sum() if a.sum() else a), (b / b.sum() if b.sum() else b)
        return {"r": pearson(sa, sb), "n_months": len(m), "months": [str(p) for p in m],
                "radar_share": sa.tolist(), "official_share": sb.tolist(), "radar_ha": a.tolist(), "official_ha": b.tolist()}

    rad = detector.monthly_ha(ev, CROP_LAG_DAYS)
    kc = compare(rad, bps, span)
    lags = []
    for lag in range(60, 151):
        c = compare(detector.monthly_ha(ev, lag), bps, span)
        lags.append({"lag_days": lag, "r": c["r"]})
    best = max((x for x in lags if x["r"] is not None), key=lambda x: x["r"], default=None)
    kc.update({"lag_days": CROP_LAG_DAYS, "events": int(len(ev)), "pixels": int(radar("karawang")["vh"].shape[1]),
               "orbit": RADAR_DETECTOR["primary_orbit"]["karawang"], "official": "BPS KSA harvested area, Karawang regency",
               "lag_scan": {"best": best, "decides": False, "scan": lags}})
    out["karawang"] = kc
    # An Giang
    px2, ev2, _ = primary_events("an_giang")
    inc = an_giang_increments(AG_SEASONS_IN)
    last = max(inc.index)
    months = pd.period_range("2025-07", last, freq="M")
    inc_full = pd.Series({p: inc.get(p, 0.0) for p in months})
    ac = compare(detector.monthly_ha(ev2, 0), inc_full, months)
    alt = compare(detector.monthly_ha(ev2, 0), pd.Series({p: an_giang_increments(AG_SEASONS_IN + AG_SEASONS_OUT)
                                                          .get(p, 0.0) for p in months}), months)
    m_wo = [p for p in months if str(p) != "2025-07"]
    m_wo2 = [p for p in m_wo if str(p) != "2026-08"]
    wo = compare(detector.monthly_ha(ev2, 0), inc_full, m_wo)
    wo2 = compare(detector.monthly_ha(ev2, 0), inc_full, m_wo2)
    ac.update({"events": int(len(ev2)), "pixels": int(radar("an_giang")["vh"].shape[1]),
               "orbit": RADAR_DETECTOR["primary_orbit"]["an_giang"],
               "official": "merged An Giang season-to-date sown area, monthly increments", "seasons": list(AG_SEASONS_IN),
               "sensitivities": {"with_prior_crops": {"what": "also counting the 2024-25 winter-spring and wet-season "
                                                      "crops that first appear in the merged reports' year totals",
                                                      "r": alt["r"], "decides": False},
                                 "without_july_2025": {"what": "without July 2025, the month that carries the "
                                                               "summer-autumn 2025 crop sown before the span",
                                                       "r": wo["r"], "n_months": wo["n_months"], "decides": False,
                                                       "added_after_results": True},
                                 "without_july_2025_aug_2026": {"what": "without July 2025 and August 2026",
                                                                "r": wo2["r"], "n_months": wo2["n_months"],
                                                                "decides": False, "added_after_results": True}}})
    out["an_giang"] = ac
    for c in out.values():
        c["outcome"] = ("agrees" if c["r"] is not None and c["r"] >= th["agree_r"] else
                        "disagrees" if c["r"] is not None and c["r"] < th["disagree_r"] else "inconclusive")
    oc = [c["outcome"] for c in out.values()]
    outcome = ("agrees" if all(o == "agrees" for o in oc) else "disagrees" if "disagrees" in oc else "inconclusive")
    return record("G-R7", {"outcome": outcome, "clauses": out,
                           "window_note": "each window is about 10 km across; the official figures cover the whole "
                                          "regency or province"})


# ── G-R8: the CNN in the Mekong ─────────────────────────────────────────────────────────
def foreign(path: str, names: tuple, extra: dict | None = None) -> dict:
    """Run named top-level definitions of another case's file, unchanged, in a fresh namespace."""
    src = (REPO / path).read_text()
    tree = ast.parse(src)
    keep = [n for n in tree.body if (isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names)
            or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in names for t in n.targets))
            or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Tuple) and any(isinstance(e, ast.Name) and e.id in
                                                                                     names for e in t.elts)
                                                  for t in n.targets))]
    ns = dict(extra or {})
    exec(compile(ast.Module(body=keep, type_ignores=[]), path, "exec"), ns)
    return ns


def g_r8() -> dict:
    import torch
    import torch.nn as nn

    th = T["G-R8"]
    rs_cfg = foreign("cases/rice-security/pipeline/config.py",
                     ("SAR_START", "SAR_END", "STEP_DAYS", "SG_WINDOW", "SG_ORDER", "CELL_M"))
    bs = foreign("cases/rice-security/pipeline/backscatter.py", ("NODATA", "DRY_MONTHS", "normalise_incidence",
                                                                 "resample", "smooth"))
    core = foreign("cases/rice-security/pipeline/dl/core.py", ("STEP0", "STEP1", "to_db", "Norm", "SEED"), {"np": np})
    net = foreign("cases/rice-security/pipeline/dl/net.py", ("CropNet",), {"torch": torch, "nn": nn})
    r = radar("an_giang")
    state, orbit = RADAR_DETECTOR["primary_orbit"]["an_giang"]
    sel = np.flatnonzero(((r["acq"]["orbit_state"] == state) & (r["acq"]["orbit"] == orbit)).to_numpy())
    dates = [pd.Timestamp(d) for d in r["acq"]["date"].iloc[sel]]
    block = int(rs_cfg["CELL_M"] // 20)
    cell = (r["rows"].astype(int) // block) * 1000 + (r["cols"].astype(int) // block)
    ucell, inv, counts = np.unique(cell, return_inverse=True, return_counts=True)
    need = math.ceil(block * block / 2)
    keep = counts >= need
    n_cells = int(keep.sum())
    stack = np.full((len(sel), 2, n_cells), -32768, "int16")
    cidx = np.full(len(ucell), -1)
    cidx[keep] = np.arange(n_cells)
    px_cell = cidx[inv]
    ok_px = px_cell >= 0
    stacks = {"vv": detector.load_vv("an_giang"), "vh": r["vh"]}
    for t, i in enumerate(sel):
        for b, band in enumerate(("vv", "vh")):
            v = stacks[band][i].astype("float64")
            valid = (v != -32768) & ok_px
            lin = np.where(valid, 10.0 ** (v / 1000.0), 0.0)
            s = np.bincount(px_cell[valid], weights=lin[valid], minlength=n_cells)
            n = np.bincount(px_cell[valid], minlength=n_cells)
            with np.errstate(divide="ignore", invalid="ignore"):
                db = np.where(n >= need, np.round(1000.0 * np.log10(s / np.maximum(n, 1))), -32768)
            stack[t, b] = db.astype("int16")
    t0, t1 = pd.Timestamp(rs_cfg["SAR_START"]), pd.Timestamp(rs_cfg["SAR_END"])
    norm, off = bs["normalise_incidence"](stack, dates, np.full(len(dates), orbit))
    grid, res, real, nearest = bs["resample"](norm, dates, rs_cfg["STEP_DAYS"], t0, t1)
    sm = bs["smooth"](res, rs_cfg["SG_WINDOW"], rs_cfg["SG_ORDER"])
    q = np.where(np.isfinite(sm), np.clip(np.round(sm), -4000, 2000), -32768).astype("int16")    # core's int16 store
    x = np.stack([q[0], q[1]], axis=1)[:, :, core["STEP0"]:core["STEP1"]]                          # [cells, 2, 252]
    good = (x != -32768).all(axis=(1, 2))
    ck = torch.load(RAW_CNN, map_location="cpu", weights_only=False)
    model = net["CropNet"]()
    model.load_state_dict(ck["model"], strict=True)
    model.eval()
    nm = core["Norm"](np.array(ck["norm"]["mean"]), np.array(ck["norm"]["std"]))
    probs = []
    with torch.no_grad():
        xs = x[good]
        for i in range(0, len(xs), 2048):
            probs.append(torch.softmax(model(torch.from_numpy(nm(xs[i:i + 2048]))), dim=1).numpy())
    pr = np.concatenate(probs) if probs else np.zeros((0, 4))
    cls = pr.argmax(axis=1)
    model_mean = float(cls.mean()) if len(cls) else None
    nso = pd.read_parquet(OFF / "vnm_nso_rice.parquet")
    a = nso[(nso["province"] == "An Giang") & (nso["measure"] == "area")]
    years = []
    for y in (2022, 2023, 2024):
        v = {s: a[(a["year"] == y) & (a["season"] == s)]["value"] for s in
             ("spring (dong xuan)", "autumn (he thu + thu dong)", "winter (mua)")}
        sp = float(v["spring (dong xuan)"].iloc[0]) if len(v["spring (dong xuan)"]) else np.nan
        au = float(v["autumn (he thu + thu dong)"].iloc[0]) if len(v["autumn (he thu + thu dong)"]) else np.nan
        wi_raw = v["winter (mua)"].iloc[0] if len(v["winter (mua)"]) else None
        wi = 0.0 if wi_raw is None or pd.isna(wi_raw) else float(wi_raw)
        years.append({"year": y, "spring_ha": sp, "autumn_ha": au, "winter_ha": wi,
                      "winter_raw": None if wi_raw is None or pd.isna(wi_raw) else float(wi_raw),
                      "intensity": (sp + au + wi) / sp if sp else np.nan})
    official = float(np.mean([y["intensity"] for y in years]))
    gap = abs(model_mean - official) if model_mean is not None else None
    outcome = ("inconclusive" if gap is None else "agrees" if gap <= th["agree_abs"] else
               "disagrees" if gap > th["disagree_abs"] else "inconclusive")

    def by_gap(g_):
        return "agrees" if g_ <= th["agree_abs"] else "disagrees" if g_ > th["disagree_abs"] else "inconclusive"

    base = {f"all_{w}": {"what": f"a model that gives every cell {w} crops a year", "crops": c_,
                         "gap": abs(c_ - official), "outcome_if_it_decided": by_gap(abs(c_ - official)),
                         "decides": False, "added_after_results": True}
            for w, c_ in (("two", 2.0), ("three", 3.0))}
    return record("G-R8", {"outcome": outcome, "model_mean_crops": model_mean, "official_intensity": official,
                           "sensitivities": base, "window_ha": n_cells * 1.0,
                           "gap": gap, "official_years": years, "cells": n_cells, "cells_scored": int(good.sum()),
                           "cells_left_out": int((~good).sum()),
                           "class_share": {c: float((cls == i).mean()) if len(cls) else None
                                           for i, c in enumerate(("non-rice", "single", "double", "triple"))},
                           "acquisitions": len(dates), "orbit": [state, orbit], "grid_steps": int(len(grid)),
                           "real_steps": int(real[core["STEP0"]:core["STEP1"]].sum()),
                           "window": [str(t0.date() + dt.timedelta(days=int(grid[core['STEP0']]))),
                                      str(t0.date() + dt.timedelta(days=int(grid[core['STEP1'] - 1])))],
                           "orbit_offset": off, "weights": str(RAW_CNN.relative_to(DATA)),
                           "trained_on": "Sentinel-1 RTC from Planetary Computer over six Javanese regencies, two "
                                         "orbits merged, 100 m cells read from the COG overview (64-look); labels "
                                         "Open-SEA-Rice-10 (2021)",
                           "here": "one orbit (ascending 26), 20 m pixels averaged in linear power to 100 m"})


RAW_CNN = DATA / "raw" / "cnn" / "dl_karawang_fold.pt"


# ── G-R9: one satellite ─────────────────────────────────────────────────────────────────
def match(px_a, ev_a, px_b, ev_b, window: int) -> tuple[np.ndarray, np.ndarray]:
    """For each primary event: matched?, |days| to the nearest second-orbit event of the same pixel."""
    db = pd.DataFrame({"px": px_b, "d": ev_b.astype("int64")}).sort_values(["px", "d"])
    grp = {p: g["d"].to_numpy() for p, g in db.groupby("px")}
    matched = np.zeros(len(px_a), bool)
    gap = np.full(len(px_a), np.nan)
    for i, (p, d) in enumerate(zip(px_a, ev_a.astype("int64"))):
        arr = grp.get(p)
        if arr is None:
            continue
        k = np.searchsorted(arr, d)
        cand = [arr[j] for j in (k - 1, k) if 0 <= j < len(arr)]
        best = min(cand, key=lambda c: (abs(c - d), c))
        if abs(best - d) <= window:
            matched[i] = True
            gap[i] = abs(best - d)
    return matched, gap


def s1d_only_months(pilot: str) -> dict:
    a = radar(pilot)["acq"]
    a = a[a["date"] >= "2026-07-01"]
    months = {}
    for m, g in a.groupby(a["date"].dt.to_period("M")):
        months[str(m)] = sorted(set("+".join(g["platform"]).split("+")))
    only = [m for m, p in months.items() if p == ["sentinel-1d"]]
    return {"months": months, "s1d_only": only, "n_s1d_only": len(only)}


def g_r9() -> dict:
    th = T["G-R9"]
    out = {}
    for pilot in ("karawang", "an_giang"):
        a = radar(pilot)["acq"]
        m = (a["platform"] == "sentinel-1a") & (a["date"] >= "2023-01-01") & (a["date"] <= S1A_END)
        pa, ea, da = primary_events(pilot, "primary_orbit", m)
        pb, eb, db = primary_events(pilot, "second_orbit", m)
        ok, gap = match(pa, ea, pb, eb, th["match_window_days"])
        share = float(ok.mean()) if len(ok) else None
        med = float(np.nanmedian(gap)) if ok.any() else None
        if share is None:
            o = "inconclusive"
        elif share >= th["agree_matched"] and med is not None and med <= th["agree_median_days"]:
            o = "agrees"
        elif share < th["disagree_matched"] or (med is not None and med > th["disagree_median_days"]):
            o = "disagrees"
        else:
            o = "inconclusive"
        perm = np.random.default_rng(SEED).permutation(radar(pilot)["vh"].shape[1])
        okr, gapr = match(pa, ea, perm[pb], eb, th["match_window_days"])
        rnd = {"what": "each primary-track event matched against the second track of a random other pixel",
               "matched_share": float(okr.mean()) if len(okr) else None,
               "median_abs_days": float(np.nanmedian(gapr)) if okr.any() else None, "decides": False,
               "added_after_results": True}
        out[pilot] = {"outcome": o, "matched_share": share, "median_abs_days": med, "events_primary": int(len(ea)),
                      "sensitivities": {"random_pixel": rnd},
                      "events_second": int(len(eb)), "matched": int(ok.sum()),
                      "acquisitions_primary": int(len(da)), "acquisitions_second": int(len(db)),
                      "primary_orbit": RADAR_DETECTOR["primary_orbit"][pilot],
                      "second_orbit": RADAR_DETECTOR["second_orbit"][pilot],
                      "gap_histogram": np.bincount(gap[ok].astype(int), minlength=31).tolist() if ok.any() else [],
                      "sentinel_1d": s1d_only_months(pilot)}
    oc = [c["outcome"] for c in out.values()]
    outcome = "agrees" if all(o == "agrees" for o in oc) else "disagrees" if "disagrees" in oc else "inconclusive"
    return record("G-R9", {"outcome": outcome, "clauses": out,
                           "beside": {"s1d_only_months": {k: v["sentinel_1d"]["n_s1d_only"] for k, v in out.items()}}})


# ── G-R10: early calls ──────────────────────────────────────────────────────────────────
def g_r10() -> dict:
    import live

    th = T["G-R10"]
    calls = live.read_calls()
    score = live.score(calls)
    n_scorable = int(score["scorable"].sum()) if len(score) else 0
    today = dt.date.today()
    # D19: the daily check ended on 26 October 2026 with one call logged; no further call can be logged, so
    # fewer than the 60 regencies the rule needs will ever be scorable, and the check is not testable from
    # that date (the same outcome the rule gives on 30 April 2027, reached earlier by that dated decision)
    ended = next((d["date"] for d in DECISIONS if d["id"] == "D19"), None)
    now_f = DATA / "live" / "java_now.json"                       # the live log's own last record
    last_run = (json.loads(now_f.read_text()).get("run") or "")[:10] if now_f.exists() else None
    if n_scorable >= th["min_regencies"]:
        within = score.loc[score["scorable"], "within"].mean()
        outcome = ("agrees" if within >= th["agree_share"] else "disagrees" if within < th["disagree_share"]
                   else "inconclusive")
    elif today > dt.date(2027, 4, 30) or (ended and int(len(calls)) < th["min_regencies"]):
        outcome, within = "not_testable", None
    else:
        outcome, within = "pending", None
    return record("G-R10", {"outcome": outcome, "calls": int(len(calls)), "scorable": n_scorable,
                            "share_within": within, "min_regencies": th["min_regencies"],
                            "deadline": "2027-04-30", "log": "data/live/first_calls.csv",
                            "ended": ended, "last_run": last_run if ended else None,
                            "scores": score.to_dict("records") if len(score) else []})


# ── main ───────────────────────────────────────────────────────────────────────────────
def guard() -> None:
    fz = latest()
    if fz is None:
        raise SystemExit("no freeze record: run `make freeze` before any check")
    now, _ = fingerprint()
    if now != fz["digest"]:
        raise SystemExit(f"code or inputs changed since the last freeze ({fz['digest'][:16]} -> {now[:16]}); "
                         "re-freeze deliberately (a new dated record) before running a check")
    RUN.update({"digest": fz["digest"], "frozen": fz["frozen"], "note": fz.get("note")})


def main() -> None:
    require_gates()
    guard()
    todo = sys.argv[1:] or [g["id"] for g in GATES]
    done = {}
    for gid in todo:
        t0 = time.time()
        if gid == "G-R3":
            r2 = done.get("G-R2") or json.loads((DATA / "check_G-R2.json").read_text())
            rec = g_r3(r2)
        else:
            rec = globals()["g_" + gid[2:].lower().replace("-", "")]()
        done[gid] = rec
        print(f"  {gid:6s} {rec['outcome']:13s} {rec['status']:9s} {rec['name']}  ({time.time() - t0:.0f} s)", flush=True)
    (DATA / "checks_run.json").write_text(json.dumps({"run": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                                      "digest": RUN["digest"], "checks": todo,
                                                      "disclosed": list(DISCLOSED)}, indent=1))


if __name__ == "__main__":
    main()
