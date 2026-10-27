"""The October 2026 revamp's checks A-1 to A-4 and measures M-1 to M-5 (spec/revamp-2026-10.md, commit f3be525).

One runner, safe to re-run: it computes everything whose inputs exist and writes a pending record, naming what is
missing, for the rest. Inputs:
  - the embassy record, data/revamp/embassy_hourly.csv (revamp_embassy.py), cleaned by revamp_series.py;
  - ERA5, daily, by revamp_weather.py from the transport case's files and this case's three extras;
  - the transport case's satellite NO2 table, cases/transport/data/work/air/tropomi_daily.csv (A-3; on the
    research VM until it is copied across);
  - Washington University's satellite PM2.5, ACAG V6.GL.02.04, 0.1 degree annual files for 2017-2023, saved by hand
    in data/revamp/raw/acag/ or ~/Downloads (A-4);
  - OpenAQ's monitor inventory of 26 October 2026 and the saved regulations (research-2026-10-27/measurement/);
  - GHSL's 2025 population grid and geoBoundaries' ADM2 units (revamp_population.py).
Writes data/revamp/checks/A-*.json, data/revamp/measures/M-*.json, chart series in data/revamp/series/ (described in
series/README.md) and data/revamp/sanity_2016_2018.json.

Open questions. Results that depend on a question the spec does not answer are written as pending until the owner
answers it with a dated amendment (revamp_series.OPEN_QUESTIONS lists them; each output names the ones it waits on).

    env -u CONDA_PREFIX -u CONDA_DEFAULT_ENV -u CONDA_SHLVL -u CONDA_EXE -u CONDA_PYTHON_EXE \
      uv run --no-project --python 3.12 --with pandas --with numpy --with scipy --with netCDF4 --with shapely \
        --with pyproj --with rasterio python pipeline/revamp_checks.py
"""

from __future__ import annotations

import csv
import json
import math
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_series as RS            # noqa: E402
import revamp_stats as ST             # noqa: E402
import revamp_weather as RW           # noqa: E402

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
REV = CASE / "data" / "revamp"
CHECKS, MEASURES, SERIES = REV / "checks", REV / "measures", REV / "series"
RESEARCH = CASE / "data" / "research-2026-10-27"
SPEC = CASE / "spec" / "revamp-2026-10.md"
SPEC_COMMIT = "f3be525"
SPEC_AMENDMENTS = [{"amendment": 1, "date": "2026-10-27", "commit": "8e2a792",
                    "what": "Jakarta South is 2537 (StateAir, January-November 2016), then 8320 (AirNow, from "
                            "10 November 2016); A-1's South line becomes the same test on South's monthly means, "
                            "January 2017 to December 2024, reported and not decisive"}]
SEED, DRAWS = 20261027, 2000
NO2_TABLE = REPO / "cases" / "transport" / "data" / "work" / "air" / "tropomi_daily.csv"
ACAG_DIRS = [REV / "raw" / "acag", Path.home() / "Downloads"]
ACAG_NOT_RUN_DATE = date(2026, 12, 31)
CENTRAL = (-6.1825, 106.8342)                     # the spec's monitor position for A-4
INVENTORY_DIR = RESEARCH / "measurement" / "openaq"
SRC = RESEARCH / "measurement" / "src"

# what each output waits on, besides its data files
BLOCKED_BY = {"series": ["Q1", "Q2"], "A-1": ["Q1", "Q2"], "A-1 South": ["Q2"], "A-2": ["Q1", "Q2"],
              "A-3": ["Q1"], "A-4": ["Q1", "Q2"], "M-1": ["Q1", "Q2"], "M-3": ["Q1", "Q2"], "M-4": ["Q1", "Q2"]}
# (South has no hour at 985, so Q1 does not touch it; Q3 was answered by Amendment 1)
# the ERA5 files each output needs (keys of revamp_weather.expected_files)
ERA5_06 = ["transport:all_a.nc", "air-quality:aq_a_2016_2018.nc"]
ERA5_RAIN = ["air-quality:aq_rain_2016_2017.nc", "transport:rain_2018_2019.nc", "transport:rain_2020_2021.nc",
             "transport:rain_2022_2023.nc", "transport:rain_2024_2025.nc"]
NEEDS_ERA5 = {"A-1 weather-adjusted": ERA5_06 + ERA5_RAIN,
              "A-2": ERA5_06 + ERA5_RAIN + ["air-quality:aq_blh4_2016_2025.nc"],
              "A-3": ["transport:all_a.nc", "transport:rain_2022_2023.nc", "transport:rain_2024_2025.nc"],
              "M-4": ERA5_06}
STATUS_MAP = {
    "A-1": {"Cleaner": "pass", "Dirtier": "fail", "no clear trend": "inconclusive"},
    "A-2": {"Still air makes bad days": "pass", "Still air matters, less than expected": "fail",
            "No clear link": "fail"},
    "A-3": {"The measures lowered NO2": "pass", "no clear drop beyond the weather": "fail"},
    "A-4": {"Pass": "pass", "reads high": "fail", "reads low": "fail"},
}
STATUS_NOTE = ("The spec fixes the outcome words; the status maps them to the record's scale: the answer the "
               "question asks about ('yes') is pass, the other outcomes fail, and A-1's 'no clear trend' is "
               "inconclusive.")


# ── small helpers ───────────────────────────────────────────────────────
def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(path: Path) -> str:
    return RW.sha256(path)


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(REPO))
    except ValueError:
        return str(path)


def inp(*paths: Path) -> list[dict]:
    return [{"path": rel(p), "sha256": sha256(p)} for p in paths if p.exists()]


def r4(x):
    if x is None:
        return None
    x = float(x)
    return round(x, 4) if math.isfinite(x) else None


CODE = [Path(__file__).resolve().parent / f for f in ("revamp_checks.py", "revamp_series.py", "revamp_stats.py",
                                                         "revamp_weather.py", "revamp_population.py")] + [
    REPO / "cases" / "transport" / "pipeline" / f for f in ("air_checks.py", "air_common.py", "air_era5_fetch.py")]


def software() -> dict:
    import importlib
    out = {"python": sys.version.split()[0]}
    for m in ("pandas", "numpy", "scipy", "netCDF4", "shapely", "pyproj", "rasterio"):
        try:
            out[m] = importlib.import_module(m).__version__
        except Exception:                                      # noqa: BLE001
            pass
    return out


def write(folder: Path, rid: str, rec: dict) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    if folder == MEASURES:
        rec.setdefault("status", "computed")
    rec.setdefault("spec", rel(SPEC))
    rec["spec_commit"] = SPEC_COMMIT
    rec["spec_amendments"] = SPEC_AMENDMENTS
    rec["computed"] = COMPUTED
    rec["code"] = inp(*CODE)
    rec["software"] = SOFTWARE
    (folder / f"{rid}.json").write_text(json.dumps(rec, indent=1, default=str, ensure_ascii=False))
    print(f"{rid:6s} {rec.get('status', 'measure'):12s} {rec.get('outcome') or ''}", flush=True)


def blocking(key: str) -> list[str]:
    return [f"{q}: {RS.OPEN_QUESTIONS[q]}" for q in BLOCKED_BY.get(key, []) if q in RS.OPEN_QUESTIONS]


def era5_missing(key: str) -> list[str]:
    return sorted(k for k in NEEDS_ERA5.get(key, []) if k in WEATHER_INFO.get("missing_files", []))


def pending(rid: str, question: str, rule: str, waits: list[str], extra: dict | None = None) -> dict:
    rec = {"id": rid, "question": question, "status": "pending", "outcome": None, "value": None,
           "interval": None, "outcome_rule": rule, "pending_on": waits}
    rec.update(extra or {})
    return rec


def verify_quote(path: Path, quote: str) -> bool:
    """The quote, whitespace collapsed and dashes and quote marks unified, inside the saved text."""
    norm = lambda s: re.sub(r"\s+", " ", s.replace("–", "-").replace("—", "-").replace("’", "'")
                            .replace("μ", "µ")).strip()                       # noqa: E731
    return path.exists() and norm(quote) in norm(path.read_text(errors="ignore"))


COMPUTED = now_utc()
WEATHER_INFO: dict = {}
WEATHER: pd.DataFrame | None = None
SOFTWARE = software()


# ── A-1 ─────────────────────────────────────────────────────────────────
A1_RULE = ("Central's monthly means, January 2017 to December 2024; seasonal Kendall test (Hirsch, Slack and Smith "
           "1982), the 12 calendar months as seasons, with the Hirsch-Slack (1984) correction for correlation "
           "between seasons; slope = seasonal Sen slope (ug/m3 a year), 95% interval by Gilbert's (1987) order "
           "statistics with the corrected variance. 'Cleaner': the interval's upper end below 0. 'Dirtier': its "
           "lower end above 0. Otherwise 'no clear trend', stated with the interval's half-width. Not run with "
           "fewer than 72 valid months, or with any calendar month valid in fewer than 5 years")
A1_Q = "Is Jakarta's air getting cleaner?"


def month_matrix(m: pd.DataFrame, site: str, first: str, last: str) -> tuple[np.ndarray, np.ndarray, pd.DataFrame]:
    full = RS.full_months(m, site, first, last)
    years = np.arange(int(first[:4]), int(last[:4]) + 1)
    X = np.full((len(years), 12), np.nan)
    for r in full.itertuples(index=False):
        if r.counts:
            X[r.year - years[0], r.month - 1] = r.mean
    return X, years, full


def a1_counts(X: np.ndarray, full: pd.DataFrame) -> dict:
    per_month = {i + 1: int(np.isfinite(X[:, i]).sum()) for i in range(12)}
    return {"months_in_window": int(len(full)), "valid_months": int(np.isfinite(X).sum()),
            "valid_years_by_calendar_month": per_month,
            "calendar_months_valid_in_fewer_than_5_years": [k for k, v in per_month.items() if v < 5]}


def a1_why_not(counts: dict) -> str | None:
    """The spec's not-run rule, from the counts alone."""
    why = []
    if counts["valid_months"] < 72:
        why.append(f"{counts['valid_months']} valid months (fewer than 72)")
    if counts["calendar_months_valid_in_fewer_than_5_years"]:
        why.append("calendar month(s) " + ", ".join(str(k) for k in counts[
            "calendar_months_valid_in_fewer_than_5_years"]) + " valid in fewer than 5 years")
    return "; ".join(why) or None


def a1_test(X: np.ndarray, years: np.ndarray) -> dict:
    sk = ST.seasonal_kendall(X, years)
    lo, hi = sk["ci"]
    if math.isfinite(hi) and hi < 0:
        outcome = "Cleaner"
    elif math.isfinite(lo) and lo > 0:
        outcome = "Dirtier"
    else:
        outcome = "no clear trend"
    half = (hi - lo) / 2 if math.isfinite(lo) and math.isfinite(hi) else None
    return {"outcome": outcome, "slope": sk["slope"], "ci": [lo, hi], "half_width": half,
            "test": {k: (r4(v) if isinstance(v, float) else v) for k, v in sk.items()}}


def variant(X: np.ndarray, years: np.ndarray, counts: dict, waits: list[str]) -> dict:
    """A reported variant: not run by the same rule, waiting on open questions, or its numbers (the test is
    computed only when neither applies)."""
    why = a1_why_not(counts)
    if why:
        return {"not_run_by_the_same_rule": why}
    if waits:
        return {"status": "pending", "pending_on": waits}
    res = a1_test(X, years)
    return {"slope": r4(res["slope"]), "interval": [r4(v) for v in res["ci"]], "half_width": r4(res["half_width"]),
            "outcome_if_it_decided": res["outcome"], "test": res["test"]}


def a1_weather_adjusted(S: dict) -> dict:
    """A-1, reported: the same test on weather-adjusted monthly means. Each valid Central day of 2017-2024 is divided
    by its prediction from one model fitted over 2017-2024 (the A-3 form plus calendar-month dummies), then
    multiplied by that period's geometric mean; a month's adjusted mean is the mean of its adjusted days, in the
    months that count by the 75% rule."""
    waits = blocking("A-1") + [f"missing input: ERA5 {k}" for k in era5_missing("A-1 weather-adjusted")]
    if waits or WEATHER is None:
        return {"status": "pending", "pending_on": waits or ["missing input: ERA5 daily table"]}
    AC = transport_checks()
    dc = S["daily"][(S["daily"]["site"] == "central") & S["daily"]["counts"]]
    dc = dc[dc["date"].dt.year.between(2017, 2024)]
    obs = pm_obs(dc, WEATHER)
    spec = AC.make_spec(obs, dow=True, monitor=False)
    Xd = AC.build_X(obs, spec)
    mon = np.array([d.month for d in obs["date"]])
    Xd = np.column_stack([Xd] + [(mon == k).astype(float) for k in sorted(set(mon))[1:]])
    beta, *_ = np.linalg.lstsq(Xd, obs["y"].values, rcond=None)
    gm = float(np.exp(obs["y"].mean()))
    obs["adjusted"] = np.exp(obs["y"].values - Xd @ beta) * gm
    obs["year"] = [d.year for d in obs["date"]]
    obs["month"] = mon
    adj = obs.groupby(["year", "month"])["adjusted"].mean()
    X, years, full = month_matrix(S["monthly"], "central", "2017-01", "2024-12")
    for i, y in enumerate(years):
        for k in range(12):
            if np.isfinite(X[i, k]):
                X[i, k] = adj.get((int(y), k + 1), np.nan)
    counts = a1_counts(X, full)
    out = {"model": {"n_days": int(len(obs)), "parameters": int(Xd.shape[1]), "geometric_mean": r4(gm)},
           "counts": counts, **variant(X, years, counts, [])}
    return out


def a1_south(m: pd.DataFrame) -> dict:
    """Amendment 1: the same test on South's monthly means, January 2017 to December 2024 (reported only)."""
    X, years, full = month_matrix(m, "south", "2017-01", "2024-12")
    counts = a1_counts(X, full)
    out = {"window": "January 2017 to December 2024", "site": "Jakarta South (location 8320 from 10 November 2016)",
           "counts": counts, **variant(X, years, counts, blocking("A-1 South"))}
    out["honest_explanation"] = ("The change of OpenAQ sensor in October 2022 (sensor 24197 to early 2023, sensor "
                                 "5077558 from 3 October 2022) may mark a change of instrument.")
    if "not_run_by_the_same_rule" in out and blocking("A-1 South"):
        out["open_questions_do_not_change_this"] = "Q2 can only remove hours, so it can only lower these counts."
    return out


def run_a1(S: dict | None) -> dict:
    if S is None:
        return pending("A-1", A1_Q, A1_RULE, ["missing input: data/revamp/embassy_hourly.csv"])
    m = S["monthly"]
    X, years, full = month_matrix(m, "central", "2017-01", "2024-12")
    counts = a1_counts(X, full)
    why = a1_why_not(counts)
    waits = blocking("A-1")
    if not why and waits:
        # the test would run: its value depends on the open questions, so it waits for them (and is not computed)
        return pending("A-1", A1_Q, A1_RULE, waits, {"counts": counts})
    X2, y2, full2 = month_matrix(m, "central", "2016-01", "2025-04")
    c2 = a1_counts(X2, full2)
    rec = {"id": "A-1", "question": A1_Q, "outcome_rule": A1_RULE, "status_mapping": STATUS_MAP["A-1"],
           "unit": "ug/m3 a year", "counts": counts}
    if why:
        rec.update({"status": "not_run", "outcome": None, "value": None, "interval": None, "why_not_run": why})
        if waits:
            rec["open_questions_do_not_change_this"] = (
                "The open questions (" + ", ".join(q.split(":")[0] for q in waits) + ") can only remove hours "
                "from the record, so they can only lower these counts: the check is not run whatever their answer.")
    else:
        main = a1_test(X, years)
        rec.update({"status": STATUS_MAP["A-1"][main["outcome"]], "outcome": main["outcome"],
                    "value": r4(main["slope"]), "interval": [r4(v) for v in main["ci"]],
                    "half_width": r4(main["half_width"]), "test": main["test"]})
    rec["reported"] = {
        "with_2016_and_jan_apr_2025": {"window": "January 2016 to April 2025", "counts": c2,
                                       **variant(X2, y2, c2, waits)},
        "weather_adjusted": ({"not_run_by_the_same_rule": "the weather-adjusted means are monthly means of the "
                              "same valid months, so the same counts apply: " + why}
                             if why else a1_weather_adjusted(S)),
        "jakarta_south_jan_2017_dec_2024": a1_south(m),
    }
    rec["inputs"] = inp(RS.HOURLY, SPEC)
    rec["notes"] = [STATUS_NOTE,
                    "A month counts with at least 75% of its hours valid (spec, 'Data, fixed now'). The counts are "
                    "taken from the record as the spec defines it, before any open question is answered."]
    return rec


# ── A-2 ─────────────────────────────────────────────────────────────────
A2_RULE = ("Central's daily means on dry-season days (May-September) of 2017-2024 with less than 1 mm of rain over "
           "the WIB day; mixing depth = mean of the boundary-layer heights at 18 UTC the day before and 00, 06 and "
           "12 UTC; days split into thirds by depth (ties at a cut to the middle third); R = p_low / p_high, the "
           "shares of days above 55 ug/m3 (0.5 added to every count if any is zero); 95% interval by a moving-block "
           "bootstrap of 7-day blocks within each dry season, 2,000 draws, seed 20261027, thirds recut in every "
           "draw. 'Still air makes bad days': R >= 2 and the lower end above 1. 'Still air matters, less than "
           "expected': R < 2 and the lower end above 1. 'No clear link': the lower end at 1 or below. Not run with "
           "fewer than 300 such days, or fewer than 30 above 55 ug/m3")
A2_Q = "Does still air make bad days?"


def a2_seasons(dc: pd.DataFrame, w: pd.DataFrame, depth_col: str, rain_filter: bool) -> list[dict]:
    """One dict per year 2017-2024 with arrays over the 153 dry-season days."""
    pm = dc.set_index("date")["mean"]
    wd = w[w["area"] == "dki"].set_index("date")
    wd.index = pd.to_datetime(wd.index)
    out = []
    for y in range(2017, 2025):
        days = pd.date_range(f"{y}-05-01", f"{y}-09-30", freq="D")
        p = pm.reindex(days).to_numpy(float)
        d = wd[depth_col].reindex(days).to_numpy(float)
        use = np.isfinite(p) & np.isfinite(d)
        if rain_filter:
            r = wd["rain_wib"].reindex(days).to_numpy(float)
            use &= np.isfinite(r) & (r < 1.0)
        out.append({"year": y, "depth": d, "pm": p, "use": use})
    return out


def a2_analysis(seasons: list[dict], threshold: float, with_ci: bool = True) -> dict:
    dep = np.concatenate([s["depth"][s["use"]] for s in seasons])
    pm = np.concatenate([s["pm"][s["use"]] for s in seasons])
    if len(dep) < 3:
        return {"R": None, "ci": [None, None], "n_days": int(len(dep)), "n_bad": int((pm > threshold).sum()),
                "bad_low": None, "n_low": None, "bad_high": None, "n_high": None, "half_added": None,
                "p_low": None, "p_high": None, "cuts_m": [None, None], "draws_not_finite": None,
                "days_by_year": {s["year"]: int(s["use"].sum()) for s in seasons}}
    res = ST.a2_ratio(dep, pm, threshold)
    res["days_by_year"] = {s["year"]: int(s["use"].sum()) for s in seasons}
    if with_ci:
        R = ST.season_bootstrap(seasons, threshold, DRAWS, SEED)
        lo, hi = np.percentile(R[np.isfinite(R)], [2.5, 97.5])
        res["ci"] = [float(lo), float(hi)]
        res["draws_not_finite"] = int((~np.isfinite(R)).sum())
    return res


def a2_outcome(res: dict) -> str | None:
    lo = res["ci"][0]
    if lo is None or res["R"] is None:
        return None
    if lo > 1 and res["R"] >= 2:
        return "Still air makes bad days"
    if lo > 1:
        return "Still air matters, less than expected"
    return "No clear link"


def a2_thirds_series(seasons: list[dict], threshold: float) -> pd.DataFrame:
    rows = []
    for s in seasons:
        days = pd.date_range(f"{s['year']}-05-01", f"{s['year']}-09-30", freq="D")
        for i in np.nonzero(s["use"])[0]:
            rows.append({"date": days[i].strftime("%Y-%m-%d"), "mixing_depth_m": round(float(s["depth"][i]), 1),
                         "pm25_daily_mean": round(float(s["pm"][i]), 2)})
    df = pd.DataFrame(rows)
    low, high = ST.thirds(df["mixing_depth_m"].to_numpy(float))
    df["third"] = np.where(low, "lowest", np.where(high, "highest", "middle"))
    df[f"above_{int(threshold)}"] = df["pm25_daily_mean"] > threshold
    return df


def run_a2(S: dict | None, W: pd.DataFrame | None) -> tuple[dict, pd.DataFrame | None]:
    waits = blocking("A-2") + [f"missing input: ERA5 {k}" for k in era5_missing("A-2")]
    if S is None:
        waits.insert(0, "missing input: data/revamp/embassy_hourly.csv")
    if waits or W is None:
        return pending("A-2", A2_Q, A2_RULE, waits or ["missing input: ERA5 daily table"]), None
    dc = S["daily"][(S["daily"]["site"] == "central") & S["daily"]["counts"]]
    main_s = a2_seasons(dc, W, "mixing_depth", rain_filter=True)
    n = int(sum(s["use"].sum() for s in main_s))
    n_bad = int(sum((s["pm"][s["use"]] > 55).sum() for s in main_s))
    rec = {"id": "A-2", "question": A2_Q, "outcome_rule": A2_RULE, "status_mapping": STATUS_MAP["A-2"],
           "unit": "ratio of shares (lowest third / highest third)",
           "counts": {"days": n, "days_above_55": n_bad}}
    if n < 300 or n_bad < 30:
        rec.update({"status": "not_run", "outcome": None, "value": None, "interval": None,
                    "why_not_run": f"{n} days and {n_bad} above 55 (needs 300 and 30)"})
        series = None
    else:
        res = a2_analysis(main_s, 55.0)
        out = a2_outcome(res)
        rec.update({"status": STATUS_MAP["A-2"][out], "outcome": out, "value": r4(res["R"]),
                    "interval": [r4(v) for v in res["ci"]]})
        rec["counts"].update({k: res[k] for k in ("bad_low", "n_low", "bad_high", "n_high", "half_added",
                                                   "days_by_year", "draws_not_finite")})
        rec["counts"]["p_low"], rec["counts"]["p_high"] = r4(res["p_low"]), r4(res["p_high"])
        rec["counts"]["depth_cuts_m"] = [r4(v) for v in res["cuts_m"]]
        series = a2_thirds_series(main_s, 55.0)
    variants = {"all_dry_season_days_rain_or_not": (a2_seasons(dc, W, "mixing_depth", False), 55.0),
                "depth_at_06_utc_alone": (a2_seasons(dc, W, "blh", True), 55.0),
                "us_24_hour_standard_35": (main_s, 35.0)}
    rep = {}
    for k, (ss, thr) in variants.items():
        r = a2_analysis(ss, thr)
        rep[k] = {"R": r4(r["R"]), "interval": [r4(v) for v in r["ci"]], "days": r["n_days"],
                  f"days_above_{int(thr)}": r["n_bad"], "bad_low": r["bad_low"], "n_low": r["n_low"],
                  "bad_high": r["bad_high"], "n_high": r["n_high"], "outcome_if_it_decided": a2_outcome(r)}
    rec["reported"] = rep
    rec["inputs"] = inp(RS.HOURLY, RW.OUT / "era5_daily.csv", SPEC) + [
        {"path": v["path"], "sha256": v["sha256"]} for v in WEATHER_INFO["files"].values()] + [WEATHER_INFO["boundary"]]
    rec["notes"] = [STATUS_NOTE,
                    "Thirds: the lowest and highest thirds hold floor(n/3) days each, the middle third the rest; "
                    "days whose depth equals a cut value go to the middle third.",
                    "Bootstrap: each year's 1 May-30 September is cut into 7-day chunks (the last has 6 days); every "
                    "chunk takes a run of 7 consecutive calendar days drawn with replacement from the same dry "
                    "season (147 possible starts); the rebuilt seasons keep the days that pass the filter (valid "
                    "daily mean, mixing depth and, for the main check, WIB-day rain below 1 mm); thirds are recut "
                    "and R recomputed in each draw; the interval is the 2.5th and 97.5th percentiles. Each analysis "
                    "starts its own generator from seed 20261027.",
                    "The 0.5 correction is added to all four cells of the 2x2 table (bad or not, lowest or highest "
                    "third) whenever one is zero, in the point estimate and in each draw.",
                    "'Above 55' means a daily mean strictly greater than 55 ug/m3."]
    return rec, series


# ── A-3 ─────────────────────────────────────────────────────────────────
A3_RULE = ("NO2 over DKI Jakarta, 21 August-21 October 2023, with the transport case's weather model and bootstrap: "
           "OLS of log daily NO2 on wind speed, boundary-layer height, solar radiation, 24-hour rain, wind-sector "
           "and day-of-week dummies, fitted on valid days within 120 days before the window's start or after its "
           "end, of the window days' processor version, outside the window and the transport case's event windows "
           "(two processor versions: each part fitted with its own version's days, the parts pooled); geometric "
           "ratio, 7-day moving-block bootstrap, 2,000 draws, seed 20261027. 'The measures lowered NO2': ratio at "
           "most 0.90 and the 95% upper bound below 1.00. Otherwise 'no clear drop beyond the weather'. Not run with "
           "fewer than 15 valid window days, or a fit set below the transport case's minimum")
A3_Q = "Did the August 2023 measures lower pollution?"
WFH = (date(2023, 8, 21), date(2023, 10, 21))
SURALAYA = (date(2023, 8, 28), date(2023, 10, 21))


def transport_checks():
    p = str(REPO / "cases" / "transport" / "pipeline")
    if p not in sys.path:
        sys.path.insert(0, p)
    import air_checks as AC
    return AC


def a3_ratio(obs: pd.DataFrame, window: tuple[date, date]) -> dict:
    """The transport method over one window: obs holds date, monitor, y, the weather columns, sector, dow,
    version and oid (0..n-1). Window days of each version are predicted by a fit on that version's days."""
    AC = transport_checks()
    C = AC.C
    a, b = window
    lo, hi = a - timedelta(days=C.FIT_HALF_WINDOW), b + timedelta(days=C.FIT_HALF_WINDOW)
    d = obs["date"]
    in_win = ((d >= a) & (d <= b)).values
    in_fit = (((d >= lo) & (d < a)) | ((d > b) & (d <= hi))).values & ~AC.in_event(d)
    Wd = obs[in_win]
    out = {"window": [str(a), str(b)], "valid_window_days": int(Wd["date"].nunique()),
           "versions": sorted(set(Wd["version"]))}
    if out["valid_window_days"] < 15:
        out["not_run"] = f"{out['valid_window_days']} valid window days (fewer than 15)"
        return out
    parts, segs = [], []
    spans = [(lo.toordinal(), (a - timedelta(days=1)).toordinal()), ((b + timedelta(days=1)).toordinal(),
                                                                    hi.toordinal())]
    for v in out["versions"]:
        F = obs[in_fit & (obs["version"] == v).values]
        T = Wd[Wd["version"] == v]
        if len(F) < AC.FIT_MIN:
            out["not_run"] = f"fit set for version {v}: {len(F)} days (below the minimum of {AC.FIT_MIN})"
            return out
        u = AC.Unit(F, T, dow=True)
        if not u.ok:
            out["not_run"] = f"fit set for version {v} below the minimum ({u.stats['n_fit_days']} days, " \
                             f"{u.stats['n_parameters']} parameters)"
            return out
        pool = AC.Pool(u.rF_mod, [x.toordinal() for x in u.F["date"]], u.F["monitor"], spans)
        oids = np.unique(np.concatenate([u.F_oid, u.T_oid]))
        segs.append(AC.segment(obs, oids, a, pool))
        parts.append((v, u))
    n_tot = sum(int(u.T["date"].nunique()) for _, u in parts)
    terms = []
    for v, u in parts:
        w = AC.day_weights(u.T, np.ones(len(u.T), bool))
        w = w / w.sum() * (int(u.T["date"].nunique()) / n_tot)
        terms.append((u, w))
    logr = float(sum(float(w @ u.rT) for u, w in terms))
    # as in the transport case's pooled ratios, each part's window days carry that part's own measured effect
    terms3 = [(u, w, np.full(len(u.T), float(w @ u.rT) / float(w.sum()))) for u, w in terms]
    rng = np.random.default_rng(SEED)
    E = AC.draw_eps(rng, segs, len(obs), DRAWS)
    draws = AC.stat_draws(terms3, E)
    lo_b, hi_b = np.percentile(np.exp(draws), [2.5, 97.5])
    out.update({"ratio": math.exp(logr), "ci": [float(lo_b), float(hi_b)], "n_window_days_used": n_tot,
                "fits": {v: u.stats for v, u in parts},
                "targets_unpredictable": int(sum(u.targets_unpredictable for _, u in parts))})
    return out


def pm_obs(dc: pd.DataFrame, W: pd.DataFrame) -> pd.DataFrame:
    AC = transport_checks()
    w = W[W["area"] == "dki"].copy()
    w["date"] = pd.to_datetime(w["date"]).dt.date
    p = dc[["date", "mean"]].copy()
    p["date"] = p["date"].dt.date
    d = p[p["mean"] > 0].merge(w, on="date", how="left").dropna(subset=AC.CONT + ["sector"]).copy()
    d["sector"] = d["sector"].astype(int)
    d["y"] = np.log(d["mean"])
    d["dow"] = [x.weekday() for x in d["date"]]
    d["monitor"], d["version"] = "central", "ground"
    d = d.sort_values("date").reset_index(drop=True)
    d["oid"] = np.arange(len(d))
    return d


def run_a3(S: dict | None, W: pd.DataFrame | None) -> dict:
    rec = {"id": "A-3", "question": A3_Q, "outcome_rule": A3_RULE, "status_mapping": STATUS_MAP["A-3"],
           "unit": "observed / weather-predicted (geometric)", "status": "pending", "outcome": None,
           "value": None, "interval": None}
    missing_era5 = era5_missing("A-3")
    waits = [f"missing input: ERA5 {k}" for k in missing_era5]
    no2_waits = list(waits)
    if not NO2_TABLE.exists():
        no2_waits.insert(0, f"missing input: {rel(NO2_TABLE)} (the transport case's satellite NO2 table, on the "
                            "research VM)")
    rec["pending_on"] = no2_waits
    rep: dict = {}
    if not no2_waits and W is not None:
        AC = transport_checks()
        t = pd.read_csv(NO2_TABLE, dtype={"processor": str, "orbits": str, "stream": str})
        t["date"] = pd.to_datetime(t["date"]).dt.date
        w = W.copy()
        w["date"] = pd.to_datetime(w["date"]).dt.date
        res = {}
        for area, win in (("dki", WFH), ("control", SURALAYA)):
            obs, info = AC.no2_table(t, w, area)
            res[area] = a3_ratio(obs, win)
            res[area]["valid_days_table"] = info
        main = res["dki"]
        rec.pop("pending_on")
        if "not_run" in main:
            rec.update({"status": "not_run", "why_not_run": main["not_run"]})
        else:
            ok = main["ratio"] <= 0.90 and main["ci"][1] < 1.00
            out = "The measures lowered NO2" if ok else "no clear drop beyond the weather"
            rec.update({"status": STATUS_MAP["A-3"][out], "outcome": out, "value": r4(main["ratio"]),
                        "interval": [r4(v) for v in main["ci"]],
                        "counts": {k: main[k] for k in ("valid_window_days", "n_window_days_used", "versions",
                                                        "fits", "targets_unpredictable")}})
        rep["suralaya_cilegon_box_28_aug_21_oct_2023"] = res["control"]
        rec["inputs_no2"] = inp(NO2_TABLE)
    else:
        rep["suralaya_cilegon_box_28_aug_21_oct_2023"] = {"status": "pending", "pending_on": no2_waits}
    pm_waits = waits + blocking("A-3")
    if S is None:
        pm_waits.insert(0, "missing input: data/revamp/embassy_hourly.csv")
    n_pm_window = None
    if S is not None:
        dcw = S["daily"][(S["daily"]["site"] == "central") & S["daily"]["counts"]]
        dcw = dcw[(dcw["date"] >= pd.Timestamp(WFH[0])) & (dcw["date"] <= pd.Timestamp(WFH[1]))]
        n_pm_window = int(len(dcw))
    if n_pm_window is not None and n_pm_window < 15:
        # weather and the open questions can only remove days, so this holds whatever they bring
        rep["central_pm25_21_aug_21_oct_2023"] = {
            "status": "not_run", "why_not_run": f"{n_pm_window} valid Central days in the window (fewer than 15), "
                                                "before any weather is matched",
            "valid_window_days": n_pm_window}
    elif not pm_waits and W is not None:
        dc = S["daily"][(S["daily"]["site"] == "central") & S["daily"]["counts"]]
        r = a3_ratio(pm_obs(dc, W), WFH)
        if "not_run" not in r:
            r["outcome_if_it_decided"] = ("The measures lowered NO2" if r["ratio"] <= 0.90 and r["ci"][1] < 1.00
                                          else "no clear drop beyond the weather")
            r["ratio"], r["ci"] = r4(r["ratio"]), [r4(v) for v in r["ci"]]
        rep["central_pm25_21_aug_21_oct_2023"] = r
    else:
        rep["central_pm25_21_aug_21_oct_2023"] = {"status": "pending", "pending_on": pm_waits}
    rec["reported"] = rep
    rec["inputs"] = inp(RS.HOURLY, RW.OUT / "era5_daily.csv", SPEC) + [
        {"path": v["path"], "sha256": v["sha256"]} for v in WEATHER_INFO.get("files", {}).values()]
    rec["notes"] = [STATUS_NOTE,
                    "Method code: cases/transport/pipeline/air_checks.py (Unit, Pool, draw_eps, stat_draws, "
                    "day_weights, no2_table, in_event; FIT_MIN 20, a sector with fewer than 5 fit days joins its "
                    "nearest neighbour), imported unchanged; seed 20261027 instead of the transport case's.",
                    "Fit window: valid days from 120 days before the window's first day to the day before it, and "
                    "from the day after its last day to 120 days after; the event windows left out are the "
                    "transport case's (Lebaran H-1 to H+3 of 2019-2026, and 10 April-4 June 2020): here Lebaran "
                    "2023, 21-25 April 2023.",
                    "Bootstrap pool: A-3 has no baseline window, so the blocks are every run of 7 consecutive "
                    "calendar days inside the two fit periods, holding the fit days' leverage-corrected residuals "
                    "(the transport code's fallback pool); the calendar is cut into 7-day chunks from the window's "
                    "first day. Each draw rebuilds every fit and window day as its prediction plus a block "
                    "residual, adds the measured effect to the window days, refits and recomputes the ratio.",
                    "Pooled ratio: exp of the mean over all valid window days of log observed minus log predicted, "
                    "each day weighing the same whichever processor version it belongs to.",
                    "Central's PM2.5 enters as its daily means (days with at least 18 valid hours) with DKI's "
                    "weather; the processor-version rule does not apply to it."]
    return rec


# ── A-4 ─────────────────────────────────────────────────────────────────
A4_RULE = ("Washington University's satellite PM2.5 (ACAG V6.GL.02.04, annual, 0.1 degree) in the cell holding the "
           "Central monitor (6.1825 S, 106.8342 E), against the monitor's annual means, 2017-2023. Pass: within "
           "+-20% in at least 5 of the years that count (at least 5 must count). Otherwise 'reads high' or 'reads "
           "low', by the median ratio. Not run if the files cannot be obtained without an account by 31 December "
           "2026, or if fewer than 5 years count")
A4_Q = "Does the satellite estimate match the monitor?"


def acag_files() -> dict[int, Path]:
    found: dict[int, Path] = {}
    for d in ACAG_DIRS:
        if not d.exists():
            continue
        for p in sorted(d.rglob("*.nc")) if d != Path.home() / "Downloads" else sorted(d.glob("**/*.nc")):
            n = p.name.upper().replace(".", "")
            if "V6GL0204" not in n or "PM25" not in n:
                continue
            m = re.search(r"(20\d\d)01-(20\d\d)12", p.name)
            yrs = [int(m.group(1))] if m and m.group(1) == m.group(2) else \
                sorted({int(x) for x in re.findall(r"(?<!\d)(20\d\d)(?!\d)", p.name)})
            if len(yrs) == 1 and 2017 <= yrs[0] <= 2023 and not re.search(r"(20\d\d)(0[1-9]|1[01])-\1", p.name):
                found.setdefault(yrs[0], p)
    return found


def acag_value(path: Path, lat: float, lon: float) -> tuple[float, dict]:
    import netCDF4
    with netCDF4.Dataset(path) as ds:
        la = next(v for v in ds.variables if v.lower() in ("lat", "latitude"))
        lo = next(v for v in ds.variables if v.lower() in ("lon", "longitude"))
        lats, lons = np.asarray(ds[la][:], float), np.asarray(ds[lo][:], float)
        step = float(np.median(np.abs(np.diff(lats))))
        var = next(v for v in ds.variables if ds[v].ndim == 2 and set(ds[v].dimensions) == {la, lo}
                   or (ds[v].ndim == 2 and v.upper().startswith("PM")))
        i, j = int(np.argmin(np.abs(lats - lat))), int(np.argmin(np.abs(lons - lon)))
        a = ds[var]
        val = float(np.ma.filled(a[i, j] if a.dimensions[0] == la else a[j, i], np.nan))
    return val, {"variable": var, "cell_centre": [float(lats[i]), float(lons[j])], "grid_step_deg": r4(step)}


def run_a4(S: dict | None) -> dict:
    files = acag_files()
    if S is not None:
        # the monitor's side alone: a year can count only if its annual mean counts (75% of its days valid)
        yc = S["yearly"][(S["yearly"]["site"] == "central") & S["yearly"]["year"].between(2017, 2023)]
        mon_years = sorted(int(y) for y in yc.loc[yc["counts"], "year"])
        if len(mon_years) < 5:
            waits = blocking("A-4")
            rec = {"id": "A-4", "question": A4_Q, "status": "not_run", "outcome": None, "value": None,
                   "interval": None, "outcome_rule": A4_RULE, "status_mapping": STATUS_MAP["A-4"],
                   "why_not_run": f"only {len(mon_years)} of 2017-2023 have a monitor annual mean that counts "
                                  f"({', '.join(map(str, mon_years))}); at least 5 must count, so the satellite "
                                  "files cannot change this",
                   "counts": {"monitor_years_that_count": mon_years,
                              "monitor_valid_days_by_year": {int(r.year): int(r.valid_days)
                                                             for r in yc.itertuples(index=False)},
                              "satellite_files_found": {y: rel(p) for y, p in files.items()}},
                   "inputs": inp(RS.HOURLY, SPEC),
                   "notes": [STATUS_NOTE, "A year's mean counts when at least 75% of its days are valid (a day "
                             "needs 18 valid hours)."]}
            if waits:
                rec["open_questions_do_not_change_this"] = (
                    "The open questions (" + ", ".join(q.split(":")[0] for q in waits) + ") can only remove hours "
                    "from the record, so they can only lower these counts.")
            return rec
    if not files:
        st = "not_run" if date.today() > ACAG_NOT_RUN_DATE else "pending"
        return {"id": "A-4", "question": A4_Q, "status": st, "outcome": None, "value": None, "interval": None,
                "outcome_rule": A4_RULE, "status_mapping": STATUS_MAP["A-4"],
                "pending_on": ["files not yet obtained: ACAG V6.GL.02.04 annual 0.1 degree PM2.5 for 2017-2023 "
                               "(WashU Box, https://wustl.box.com/v/ACAG-V6GL0204-CNNPM25c0p10; save them in "
                               "data/revamp/raw/acag/ or ~/Downloads)"],
                "not_run_date": str(ACAG_NOT_RUN_DATE), "searched": [rel(d) for d in ACAG_DIRS]}
    waits = blocking("A-4")
    if S is None:
        waits.insert(0, "missing input: data/revamp/embassy_hourly.csv")
    if waits:
        return pending("A-4", A4_Q, A4_RULE, waits, {"files_found": {y: rel(p) for y, p in files.items()}})
    yc = S["yearly"][S["yearly"]["site"] == "central"].set_index("year")
    rows, used = [], []
    for y in range(2017, 2024):
        mon = yc["mean"].get(y, np.nan) if bool(yc["counts"].get(y, False)) else np.nan
        sat, meta = (acag_value(files[y], *CENTRAL) if y in files else (np.nan, {}))
        counts = bool(np.isfinite(mon) and np.isfinite(sat))
        ratio = sat / mon if counts else None
        rows.append({"year": y, "monitor_mean": r4(mon), "satellite": r4(sat), "counts": counts,
                     "ratio": r4(ratio), "within_20pct": (abs(ratio - 1) <= 0.20) if counts else None, **meta})
        if counts:
            used.append(files[y])
    n_count = sum(r["counts"] for r in rows)
    n_within = sum(bool(r["within_20pct"]) for r in rows if r["counts"])
    rec = {"id": "A-4", "question": A4_Q, "outcome_rule": A4_RULE, "status_mapping": STATUS_MAP["A-4"],
           "unit": "satellite / monitor", "counts": {"years_that_count": n_count, "years_within_20pct": n_within},
           "years": rows}
    if n_count < 5:
        rec.update({"status": "not_run", "outcome": None, "value": None, "interval": None,
                    "why_not_run": f"{n_count} years count (fewer than 5)"})
    else:
        med = float(np.median([r["ratio"] for r in rows if r["counts"]]))
        out = "Pass" if n_within >= 5 else ("reads high" if med > 1 else "reads low")
        rec.update({"status": STATUS_MAP["A-4"][out], "outcome": out, "value": r4(med), "interval": None,
                    "median_ratio": r4(med)})
    rec["inputs"] = inp(RS.HOURLY, SPEC, *used)
    rec["notes"] = [STATUS_NOTE, "A year counts when the monitor's annual mean counts (at least 75% of its days "
                    "valid) and the satellite file for that year exists. 'Within +-20%' is |satellite / monitor - "
                    "1| <= 0.20. The cell is the 0.1 degree cell whose centre is nearest the monitor."]
    return rec


# ── measures ────────────────────────────────────────────────────────────
M1_RULE = ("Each year's mean (of its valid days, when at least 75% of its days are valid) and its days with a daily "
           "mean above WHO's 24-hour guideline (15 ug/m3) and Indonesia's 24-hour standard (55), for Central and "
           "South (South: location 2537 in 2016, then 8320 from 10 November 2016, Amendment 1).")
M4_RULE = "Central's dry-season (May-September) daily PM2.5 by the 8 wind sectors at 06 UTC (13 WIB), 2017-2024."


def m1(S: dict) -> dict:
    y = S["yearly"]
    rows = [{"site": r.site, "year": int(r.year), "mean": r4(r.mean), "counts": bool(r.counts),
             "valid_days": int(r.valid_days), "days_in_year": int(r.days_in_year),
             "days_above_15": int(r.days_above_15), "days_above_55": int(r.days_above_55)}
            for r in y.itertuples(index=False)]
    return {"id": "M-1", "rule": M1_RULE,
            "values": rows, "units": "ug/m3; days",
            "notes": ["Day counts are among valid days (at least 18 valid hours); 'above' is strictly greater.",
                      "A year that does not count has no mean; its day counts cover only its valid days."],
            "inputs": inp(RS.HOURLY, SPEC)}


def population_files() -> list[Path]:
    import revamp_population as RP
    return [RP.ADM2, RP.GHSL_ZIP]


def m2(pop: dict | None, pop_err: str | None) -> dict:
    inv = pd.read_csv(INVENTORY_DIR / "locations_bbox_summary.csv")
    inv["state"] = inv["status"].str.split(" ").str[0]
    inv["kind"] = np.where(inv["is_monitor"].astype(str).str.lower() == "true", "reference", "low-cost")
    inv["has_pm25"] = inv["parameters"].fillna("").str.split(";").apply(lambda p: "pm25" in p)
    tab = inv.groupby(["state", "kind"]).size().unstack(fill_value=0)
    by = {s: {k: int(tab.loc[s, k]) if s in tab.index and k in tab.columns else 0
              for k in ("reference", "low-cost")} for s in ("reporting", "stopped", "never")}
    pm = inv[inv["has_pm25"]].groupby("state").size().to_dict()
    vals = {"inventory_date": "2026-10-26 (retrieved 22:26 UTC)",
            "box": "lon 106.3-107.2 E, lat 6.9-5.9 S (OpenAQ /v3/locations?bbox=106.3,-6.9,107.2,-5.9)",
            "locations": int(len(inv)), "by_status_and_kind": by,
            "with_a_pm25_sensor_by_status": {k: int(pm.get(k, 0)) for k in ("reporting", "stopped", "never")},
            "by_provider_reporting": inv[inv["state"] == "reporting"].groupby("provider").size().to_dict(),
            "status_rule": "reporting: last hour within 14 days of the retrieval; stopped: silent for longer; "
                           "never: no reading at all"}
    if pop:
        vals.update({k: v for k, v in pop.items() if k not in ("reporting_monitors",)})
        vals["reporting_monitors"] = pop["reporting_monitors"]
    else:
        vals["population"] = f"not computed: {pop_err}"
    ins = inp(INVENTORY_DIR / "locations_bbox_summary.csv", INVENTORY_DIR / "locations_bbox.json",
              INVENTORY_DIR / "licenses.json", SPEC, *population_files())
    return {"id": "M-2", "rule": "OpenAQ's monitors in the Jabodetabek box on 26 October 2026 by status and type, "
                                 "and the share of Jabodetabek's residents (GHSL 2025) within 5 km of an openly "
                                 "reporting monitor, reference-grade or any.",
            "values": vals,
            "sources": {"population": "GHSL GHS-POP R2023A, epoch 2025, 100 m, Mollweide, tile R10_C29 (European "
                                      "Commission, Joint Research Centre; CC BY 4.0)",
                        "boundaries": "geoBoundaries gbOpen IDN ADM2, build 12 Dec 2023, simplified geometry "
                                      "(source BPS, WFP, OCHA ROAP; CC BY 3.0 IGO), used only to compute",
                        "monitors": "OpenAQ v3 locations, saved by the research on 26 October 2026; licences per "
                                    "provider as listed by OpenAQ"},
            "notes": ["Jabodetabek here is 14 ADM2 units: DKI Jakarta's five cities and Kepulauan Seribu, Kota and "
                      "Kabupaten Bogor, Kota Depok, Kota and Kabupaten Tangerang, Kota Tangerang Selatan, Kota and "
                      "Kabupaten Bekasi. A 100 m cell counts when its centre lies inside them.",
                      "Within 5 km: great-circle distance from the cell's centre to the monitor at most 5 km.",
                      "Two of the five reporting sensors (Lab. Lingkungan and Lab. Lingkungan 3) share one "
                      "position, so four positions carry the five sensors.",
                      "The boundary licence is CC BY 3.0 IGO (gbOpen IDN ADM2 is from BPS, WFP and OCHA), not ODbL."],
            "inputs": ins}


M3_RULE = ("Among Central's valid days from November 2016 to April 2025, the share on which ISPU (PermenLHK "
           "P.14/2020) said 'Baik' or 'Sedang' while the US AQI (40 CFR 58 Appendix G, 2024) said 'Unhealthy for "
           "Sensitive Groups' or worse; both from the day's mean.")


def m3(S: dict) -> tuple[dict, pd.DataFrame]:
    d = S["daily"]
    d = d[(d["site"] == "central") & d["counts"] & (d["date"] >= "2016-11-01") & (d["date"] <= "2025-04-30")]
    rows = []
    for r in d.itertuples(index=False):
        i, ic = ST.ispu(r.mean)
        a, ac = ST.us_aqi(r.mean)
        rows.append({"date": r.date.strftime("%Y-%m-%d"), "pm25_daily_mean": round(float(r.mean), 2),
                     "ispu": i, "ispu_category": ic, "us_aqi": a, "us_category": ac,
                     "ispu_fine_us_warns": ic in ("Baik", "Sedang") and ST.US_ORDER.index(ac) >= 2})
    df = pd.DataFrame(rows)
    n, k = len(df), int(df["ispu_fine_us_warns"].sum())
    edge = int(((d["mean"] > 55.4) & (d["mean"] < 55.875)).sum())
    cross = pd.crosstab(df["ispu_category"], df["us_category"]).to_dict()
    return ({"id": "M-3", "rule": M3_RULE,
             "values": {"valid_days": n, "days_ispu_baik_or_sedang_and_us_usg_or_worse": k,
                        "share": r4(k / n) if n else None,
                        "days_by_us_then_ispu_category": {us: {i: int(v) for i, v in col.items() if v}
                                                         for us, col in cross.items()},
                        "days_between_55_4_and_55_875": edge},
             "notes": ["ISPU: I = (Ia - Ib) / (Xa - Xb) x (X - Xb) + Ib between the Annex I breakpoints (0, 15.5, "
                       "55.4, 150.4, 250.4, 500 ug/m3 for ISPU 0, 50, 100, 200, 300, 500), rounded to an integer "
                       "as in the regulation's worked example; Baik 0-50, Sedang 51-100, Tidak Sehat 101-200, "
                       "Sangat Tidak Sehat 201-300, Berbahaya above 300. So a mean up to 55.87 still gives ISPU 100 "
                       "(Sedang); days_between_55_4_and_55_875 counts such days.",
                       "US AQI: the 24-hour mean truncated to one decimal (Appendix G, section 3), then Table 2 "
                       "(2024): Good to 9.0, Moderate 9.1-35.4, Unhealthy for Sensitive Groups 35.5-55.4, Unhealthy "
                       "55.5-125.4, Very Unhealthy 125.5-225.4, Hazardous from 225.5."],
             "inputs": inp(RS.HOURLY, SPEC, SRC / "permenlhk-14-2020-bn774.pdf", SRC / "cfr40-58-appG-2025.pdf")},
            df)


def m4(S: dict, W: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    d = S["daily"]
    d = d[(d["site"] == "central") & d["counts"] & d["date"].dt.month.between(5, 9) & d["date"].dt.year.between(
        2017, 2024)][["date", "mean"]]
    w = W[W["area"] == "dki"][["date", "sector", "wind_speed", "wind_from_deg"]].copy()
    w["date"] = pd.to_datetime(w["date"])
    x = d.merge(w, on="date", how="left")
    no_wind = int(x["sector"].isna().sum())
    x = x.dropna(subset=["sector"])
    names = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    rows = []
    for s in range(8):
        g = x[x["sector"] == s]["mean"]
        rows.append({"sector": names[s], "days": int(len(g)),
                     "mean": r4(g.mean()) if len(g) else None, "median": r4(g.median()) if len(g) else None,
                     "p25": r4(g.quantile(0.25)) if len(g) else None, "p75": r4(g.quantile(0.75)) if len(g) else None,
                     "days_above_55": int((g > 55).sum()),
                     "share_above_55": r4((g > 55).mean()) if len(g) else None})
    daily = x.assign(date=x["date"].dt.strftime("%Y-%m-%d"), sector=x["sector"].astype(int).map(lambda s: names[s]),
                     mean=x["mean"].round(2), wind_speed=x["wind_speed"].round(2),
                     wind_from_deg=x["wind_from_deg"].round(1)).rename(columns={"mean": "pm25_daily_mean"})
    return ({"id": "M-4", "rule": M4_RULE,
             "values": {"by_sector": rows, "days": int(len(x)), "days_without_wind": no_wind},
             "notes": ["Wind: ERA5 10 m wind at 06 UTC, area-weighted over DKI Jakarta (the transport case's "
                       "weights); the sector is where the wind blows from, 8 sectors of 45 degrees centred on north."],
             "inputs": inp(RS.HOURLY, RW.OUT / "era5_daily.csv", SPEC)}, daily)


M5_QUOTES = [
    ("cfr40-58-appD-2025.txt", "TABLE D–5 OF APPENDIX D TO PART 58—PM 2.5"),
    ("cfr40-58-appD-2025.raw.txt", "will include more sites than the minimum numbers required in table D–5 to this "
                                   "appendix."),
    ("eu-2024-2881.txt", "Table 1 – Minimum number of sampling points for fixed measurement to assess compliance "
                         "with limit values and target values for the protection of human health, and alert "
                         "thresholds and information thresholds (for all pollutants except ozone)"),
    ("eu-2024-2881.txt", "In each zone where the level of pollutants exceeds the assessment threshold specified in "
                         "Annex II, the number of sampling points for each pollutant shall not be less than the "
                         "minimum number of sampling points specified in Points A and C of Annex III."),
    ("eu-2024-2881.txt", "Each Member State shall establish at least one monitoring supersite per 10 million "
                         "inhabitants at an urban background location."),
    ("kompas-20240814-71-spku.txt", "Pemerintah Provinsi DKI Jakarta menyampaikan, pihaknya memerlukan 71 titik "
                                    "stasiun pemantau kualitas udara (SPKU)."),
]


def m5(pop: dict | None, m2rec: dict) -> dict:
    p = pop["residents_jabodetabek"] if pop else None
    us = None
    eu = None
    if p:
        us = 3 if p > 1_000_000 else (2 if p >= 500_000 else (1 if p >= 50_000 else 0))
        eu_rows = [(750, 2), (1000, 2), (1500, 3), (2000, 4), (2750, 4), (3750, 5), (4750, 6), (6000, 7)]
        eu = next((n for top, n in eu_rows if p / 1000 < top), 8)
    rep = m2rec["values"]["by_status_and_kind"]["reporting"]
    quotes = [{"file": f, "quote": q, "found_in_saved_copy": verify_quote(SRC / f, q)} for f, q in M5_QUOTES]
    return {"id": "M-5", "rule": "The US (40 CFR 58 Appendix D, Table D-5) and EU (Directive 2024/2881, Annex III "
                                 "Table 1) minimum numbers of PM2.5 monitors applied to Jabodetabek's population, "
                                 "beside DKI's own count of 71 and what reports openly.",
            "values": {"jabodetabek_residents_ghsl_2025": p,
                       "us_minimum_pm25_monitors": us,
                       "us_row": "MSA population above 1,000,000, design value at least 85% of a PM2.5 NAAQS: 3 "
                                 "(2 below 85%)",
                       "us_design_value_note": "Every annual mean the research found for Jakarta (about 27-41 ug/m3 "
                                               "in 2016-2023) is far above 85% of the 9.0 ug/m3 annual standard "
                                               "(7.65), so the 3-monitor row applies",
                       "eu_minimum_pm25_sampling_points": eu,
                       "eu_row": "zone population 6,000 thousand or more: 8 PM2.5 sampling points (where "
                                 "concentrations exceed the assessment threshold)",
                       "eu_supersites_per_10_million": r4(p / 1e7) if p else None,
                       "eu_supersites_at_least": int(p // 10_000_000) if p else None,
                       "dki_own_count_needed": 71, "dki_own_count_scope": "DKI Jakarta only (DLH DKI, August 2024)",
                       "dki_spku_installed_2025": 111,
                       "reporting_openly_2026_10_26": rep},
            "quotes": quotes,
            "notes": ["Both rules call their numbers floors. Jabodetabek is treated as one metropolitan area (US) "
                      "and one zone (EU); the EU supersite rule is per Member State, applied here per 10 million "
                      "residents (at least one per full 10 million).",
                      "Not used: the US near-road PM2.5 monitor (paragraph 4.7.1(b)(2)), which the research did not "
                      "quote."],
            "inputs": inp(*(SRC / f for f in sorted({f for f, _ in M5_QUOTES})), SPEC,
                          INVENTORY_DIR / "locations_bbox_summary.csv", *population_files())}


# ── chart series ────────────────────────────────────────────────────────
EMBASSY = [(2538, 8637, "Jakarta Central (US Embassy)"), (2537, 8320, "Jakarta South (US Embassy)")]


def monitor_timeline(H: pd.DataFrame | None) -> pd.DataFrame:
    """One row per monitor that ever reported in OpenAQ's Jabodetabek box (inventory of 26 October 2026). Each
    embassy monitor reached OpenAQ under two registrations, StateAir in 2016 and AirNow from 10 November 2016; they
    are one monitor and one row, first reported in January 2016 (spec Amendment 1 for South)."""
    inv = pd.read_csv(INVENTORY_DIR / "locations_bbox_summary.csv")
    inv = inv[inv["first_utc"].notna()].copy()
    inv["name"] = inv["name"].str.strip()
    withheld = inv["owner"].eq("Unknown Person") & inv["id"].eq(1776543)
    inv.loc[withheld, "name"] = "Private AirGradient sensor (name withheld)"
    out = pd.DataFrame({
        "id": inv["id"].values, "openaq_locations": inv["id"].astype(str).values, "name": inv["name"].values,
        "provider": inv["provider"].values,
        "kind": np.where(inv["is_monitor"].astype(str).str.lower() == "true", "reference", "low-cost"),
        "instrument": inv["instruments"].values, "lat": inv["lat"].values, "lon": inv["lon"].values,
        "first_report_utc": inv["first_utc"].str[:10].values, "last_report_utc": inv["last_utc"].str[:10].values,
        "status_2026_10_26": inv["status"].str.split(" ").str[0].values,
        "licence": inv["licence"].fillna("none listed by OpenAQ").values, "name_withheld": withheld.values})
    first_wib = last_wib = None
    if H is not None:
        h = H.copy()
        h["v"] = pd.to_numeric(h["value"], errors="coerce")
        h = h[h["v"] >= 0]
        h["wib"] = pd.to_datetime(h["datetime"], utc=True).dt.tz_localize(None) + pd.Timedelta(hours=7)
        g = h.groupby("location_id")["wib"].agg(["min", "max"])
        first_wib, last_wib = g["min"], g["max"]
    rows = []
    for old, new, name in EMBASSY:
        a, b = out[out["id"] == old].iloc[0], out[out["id"] == new].iloc[0]
        r = b.copy()
        r["openaq_locations"] = f"{old};{new}"
        r["name"] = name
        r["provider"] = "StateAir (2016), then AirNow"
        r["first_report_utc"] = min(a["first_report_utc"], b["first_report_utc"])
        r["last_report_utc"] = max(a["last_report_utc"], b["last_report_utc"])
        r["licence"] = "US Public Domain (AirNow; OpenAQ lists none for the StateAir registration)"
        if first_wib is not None:
            r["archive_first_wib"] = min(first_wib[old], first_wib[new]).strftime("%Y-%m-%d")
            r["archive_last_wib"] = max(last_wib[old], last_wib[new]).strftime("%Y-%m-%d")
        rows.append(r)
    out = out[~out["id"].isin([x for p in EMBASSY for x in p[:2]])]
    out = pd.concat([pd.DataFrame(rows), out], ignore_index=True)
    return out.sort_values(["first_report_utc", "id"]).reset_index(drop=True)


SERIES_README = """# Chart series for the Jakarta air-quality revamp

Written by `pipeline/revamp_checks.py` (spec `spec/revamp-2026-10.md`, commit f3be525). Dates are local (WIB) unless
a column says UTC. PM2.5 is in ug/m3. A file listed below that is not in this folder is waiting for its inputs or for
an open question; its record in `../checks/` or `../measures/` says which.

| File | What | Columns |
|---|---|---|
| `monitor_timeline.csv` | The hero: every monitor in OpenAQ's Jabodetabek box (inventory of 26 Oct 2026) that ever reported. Each US Embassy monitor is one row joining its two OpenAQ registrations (StateAir in 2016, AirNow from 10 Nov 2016), so both start in January 2016 | id, openaq_locations (the registrations joined), name, provider, kind (reference or low-cost, from OpenAQ's isMonitor), instrument, lat, lon, first_report_utc and last_report_utc (OpenAQ's own first and last hour), status_2026_10_26, licence, name_withheld; archive_first_wib and archive_last_wib for the two embassy monitors (first and last hour with a value in OpenAQ's open archive) |
| `embassy_hourly_clean.csv` | The hours every check uses | site, location_id, sensor_id, wib, value |
| `embassy_cleaning.json` | What each cleaning rule removed (rows published, values below 0 or above 1,000, duplicate hours, hours at 985, the record's locations and dates) | (JSON) |
| `embassy_daily.csv` | Daily means (a day counts with at least 18 valid hours) | site, date, mean (empty when the day does not count), valid_hours, counts |
| `embassy_monthly.csv` | Monthly means (at least 75% of the month's hours valid) | site, year, month, mean, valid_hours, hours_in_month, counts |
| `embassy_yearly.csv` | Yearly means (at least 75% of the year's days valid) and days above 15 and 55 | site, year, mean, valid_days, days_in_year, counts, days_above_15, days_above_55 |
| `yearly_strip.csv` | The yearly strip: each counting year's mean, and how many times WHO's annual guideline (5) and Indonesia's annual standard (15) it is | site, year, mean, counts, valid_days, times_who_annual_5, times_indonesia_annual_15 |
| `daily_calendar.csv` | The daily calendar, one row per calendar day from the first to the last day of each site's record | site, date, year, month, day, weekday (0 = Monday), mean, valid_hours, counts, above_15, above_55 |
| `scales_daily.csv` | M-3: each valid Central day, Nov 2016-Apr 2025, on both scales | date, pm25_daily_mean, ispu, ispu_category, us_aqi, us_category, ispu_fine_us_warns |
| `wind_sector_daily.csv` | M-4: Central's dry-season days 2017-2024 with the 06 UTC wind (the summary by sector is in `../measures/M-4.json`) | date, pm25_daily_mean, sector, wind_speed, wind_from_deg |
| `a2_thirds.csv` | A-2: the days of the main analysis with their mixing depth and third | date, mixing_depth_m, pm25_daily_mean, third, above_55 |

Licences: the embassy data are US public domain (AirNow, as listed by OpenAQ); AirGradient CC BY 4.0; Clarity CC0 1.0;
Clean Air Catalyst lists no licence. One AirGradient location registered under a person's name is shown as "Private
AirGradient sensor (name withheld)".
"""


def calendar(S: dict) -> pd.DataFrame:
    d = S["daily"]
    out = []
    for site, g in d.groupby("site"):
        days = pd.date_range(g["date"].min(), g["date"].max(), freq="D")
        x = g.set_index("date").reindex(days)
        out.append(pd.DataFrame({"site": site, "date": days.strftime("%Y-%m-%d"), "year": days.year,
                                 "month": days.month, "day": days.day, "weekday": days.weekday,
                                 "mean": x["mean"].round(2).values,
                                 "valid_hours": x["valid_hours"].fillna(0).astype(int).values,
                                 "counts": x["counts"].fillna(False).astype(bool).values}))
    c = pd.concat(out, ignore_index=True)
    c["above_15"] = np.where(c["counts"], c["mean"] > 15, None)
    c["above_55"] = np.where(c["counts"], c["mean"] > 55, None)
    return c


def yearly_strip(S: dict) -> pd.DataFrame:
    y = S["yearly"].copy()
    y["mean"] = y["mean"].round(3)
    y["times_who_annual_5"] = (y["mean"] / 5).round(2)
    y["times_indonesia_annual_15"] = (y["mean"] / 15).round(2)
    return y[["site", "year", "mean", "counts", "valid_days", "times_who_annual_5", "times_indonesia_annual_15"]]


# ── sanity check against the research's 2016-2018 figures ───────────────
RESEARCH_TABLE = {   # docs/air-quality/research/levels.md, section 1.1 (State Department year files)
    2016: {"valid_days": 353, "mean": 40.7, "above_15": 347, "above_35": 226, "above_55": 52, "above_75": 10,
           "max": 146.3},
    2017: {"valid_days": 340, "mean": 28.7, "above_15": 299, "above_35": 91, "above_55": 11, "above_75": 0,
           "max": 65.4},
    2018: {"valid_days": 349, "mean": 38.1, "above_15": 314, "above_35": 212, "above_55": 60, "above_75": 3,
           "max": 82.1},
}


def year_stats(d: pd.DataFrame) -> dict:
    out = {}
    for y, g in d.groupby(d["date"].dt.year):
        v = g["mean"]
        out[int(y)] = {"valid_days": int(len(v)), "mean": r4(v.mean()), "above_15": int((v > 15).sum()),
                       "above_35": int((v > 35).sum()), "above_55": int((v > 55).sum()),
                       "above_75": int((v > 75).sum()), "max": r4(v.max())}
    return out


def research_files() -> list[Path]:
    return [RESEARCH / "levels" / "embassy" / f"JakartaCentral_PM2.5_{y}_YTD.csv" for y in (2016, 2017, 2018)]


def research_daily() -> pd.DataFrame:
    """The research's own method (scripts/embassy_stats.py): Raw Conc. flagged Valid and not negative, a day with
    at least 18 such hours, the year's figure the mean of its daily means."""
    hours: dict = {}
    for p in research_files():
        with open(p, newline="") as fh:
            for r in csv.DictReader(fh):
                try:
                    v = float(r["Raw Conc."])
                except ValueError:
                    continue
                if r["QC Name"].strip() != "Valid" or v < 0:
                    continue
                hours.setdefault((int(r["Year"]), int(r["Month"]), int(r["Day"])), []).append(v)
    rows = [{"date": pd.Timestamp(*k), "mean": float(np.mean(v))} for k, v in hours.items() if len(v) >= 18]
    return pd.DataFrame(rows)


def sanity(S: dict, H: pd.DataFrame) -> dict:
    ours = S["daily"][(S["daily"]["site"] == "central") & S["daily"]["counts"]]
    ours = ours[ours["date"].dt.year.between(2016, 2018)]
    yc = S["yearly"][S["yearly"]["site"] == "central"].set_index("year")
    ours_stats = year_stats(ours)
    for y in ours_stats:
        ours_stats[y]["year_counts_75pct"] = bool(yc["counts"].get(y, False))
    rep = year_stats(research_daily())
    # what differs between the two sources, hour by hour (2016-2018, Central)
    sa, nowcast = {}, {}
    for p in research_files():
        with open(p, newline="") as fh:
            for r in csv.DictReader(fh):
                t = pd.Timestamp(int(r["Year"]), int(r["Month"]), int(r["Day"]), int(r["Hour"]))
                if t in sa:
                    continue
                try:
                    raw = float(r["Raw Conc."])
                except ValueError:
                    raw = None
                try:
                    nowcast[t] = float(r["NowCast Conc."])
                except ValueError:
                    pass
                sa[t] = (raw, r["QC Name"].strip())
    h = H[(H["site"] == "central")].copy()
    h["v"] = pd.to_numeric(h["value"], errors="coerce")
    h["wib"] = pd.to_datetime(h["datetime"], utc=True).dt.tz_localize(None) + pd.Timedelta(hours=7)
    h = h[h["wib"].dt.year.between(2016, 2018)].drop_duplicates("wib")
    diff = {y: {"hours_985": 0, "hours_985_flagged_invalid_by_state_dept": 0, "hours_equal_to_state_dept_nowcast_not_raw": 0,
                "state_dept_valid_hours_absent_or_negative_in_openaq": 0,
                "state_dept_invalid_hours_with_a_value_in_openaq_other_than_985": 0} for y in (2016, 2017, 2018)}
    have = {}
    for t, v in zip(h["wib"], h["v"]):
        have[t] = v
        y = t.year
        s = sa.get(t)
        if v == 985:
            diff[y]["hours_985"] += 1
            if s and s[1] == "Invalid":
                diff[y]["hours_985_flagged_invalid_by_state_dept"] += 1
        elif v >= 0 and s and s[0] is not None and t in nowcast and abs(s[0] - nowcast[t]) >= 0.05 and \
                abs(v - nowcast[t]) < 0.05:
            diff[y]["hours_equal_to_state_dept_nowcast_not_raw"] += 1
        if v >= 0 and v != 985 and s and s[1] == "Invalid":
            diff[y]["state_dept_invalid_hours_with_a_value_in_openaq_other_than_985"] += 1
    for t, (raw, q) in sa.items():
        if t.year not in diff:          # each year file ends with 00:00 of the next 1 January
            continue
        if q == "Valid" and raw is not None and raw >= 0 and not (have.get(t, -1) >= 0):
            diff[t.year]["state_dept_valid_hours_absent_or_negative_in_openaq"] += 1
    # diagnostic only, not the spec's rule: the same counting with the 985 hours removed
    h2 = S["hourly"][(S["hourly"]["site"] == "central") & (S["hourly"]["value"] != 985)]
    d2 = RS.daily(h2)
    d2 = d2[d2["counts"] & d2["date"].dt.year.between(2016, 2018)]
    return {"what": "Central, 2016-2018: this case's record (OpenAQ's open archive, the spec's rules as written) "
                    "against the research's figures (State Department year files, docs/air-quality/research/"
                    "levels.md section 1.1, computed by research-2026-10-27/scripts/embassy_stats.py)",
            "research_table_as_published": RESEARCH_TABLE,
            "research_method_rerun_on_the_saved_state_dept_files": rep,
            "this_record_spec_as_written": ours_stats,
            "first_hour_in_openaq_archive_wib": str(h["wib"].min()),
            "hour_level_differences": diff,
            "diagnostic_not_the_spec_rule_985_hours_removed": year_stats(d2),
            "inputs": inp(RS.HOURLY, *research_files()),
            "computed": COMPUTED, "spec_commit": SPEC_COMMIT}


# ── main ────────────────────────────────────────────────────────────────
def main() -> None:
    global WEATHER_INFO, WEATHER
    S, H = None, None
    if RS.HOURLY.exists():
        H = pd.read_csv(RS.HOURLY, dtype=str, keep_default_na=False)
        H["location_id"] = H["location_id"].astype(int)
        S = RS.build(RS.HOURLY, write=False)
    WEATHER_INFO = RW.build()
    W = None
    if (RW.OUT / "era5_daily.csv").exists() and WEATHER_INFO.get("status") != "no input":
        W = pd.read_csv(RW.OUT / "era5_daily.csv", dtype={"date": str, "area": str})
        W["sector"] = W["sector"].astype("Int64")
        WEATHER = W
    for folder in (CHECKS, MEASURES, SERIES):
        folder.mkdir(parents=True, exist_ok=True)
    (SERIES / "README.md").write_text(SERIES_README)
    monitor_timeline(H).to_csv(SERIES / "monitor_timeline.csv", index=False)

    series_open = blocking("series")
    if S is not None and not series_open:
        RS.write_series(S, SERIES)
        yearly_strip(S).to_csv(SERIES / "yearly_strip.csv", index=False)
        calendar(S).to_csv(SERIES / "daily_calendar.csv", index=False)
    if S is not None:
        (REV / "sanity_2016_2018.json").write_text(json.dumps(sanity(S, H), indent=1, default=str))

    write(CHECKS, "A-1", run_a1(S))
    a2rec, a2s = run_a2(S, W)
    write(CHECKS, "A-2", a2rec)
    if a2s is not None:
        a2s.to_csv(SERIES / "a2_thirds.csv", index=False)
    write(CHECKS, "A-3", run_a3(S, W))
    write(CHECKS, "A-4", run_a4(S))

    # measures
    m1_wait = blocking("M-1") + ([] if S is not None else ["missing input: data/revamp/embassy_hourly.csv"])
    write(MEASURES, "M-1", m1(S) if not m1_wait else {"id": "M-1", "status": "pending", "rule": M1_RULE,
                                                       "pending_on": m1_wait})
    pop, pop_err = None, None
    try:
        import revamp_population as RP
        pop = RP.measure()
    except Exception as exc:                                   # noqa: BLE001
        pop_err = f"{type(exc).__name__}: {exc}"
    m2rec = m2(pop, pop_err)
    write(MEASURES, "M-2", m2rec)
    m3_wait = blocking("M-3") + ([] if S is not None else ["missing input: data/revamp/embassy_hourly.csv"])
    if not m3_wait:
        rec, df = m3(S)
        df.to_csv(SERIES / "scales_daily.csv", index=False)
        write(MEASURES, "M-3", rec)
    else:
        write(MEASURES, "M-3", {"id": "M-3", "status": "pending", "rule": M3_RULE, "pending_on": m3_wait})
    m4_wait = blocking("M-4") + [f"missing input: ERA5 {k}" for k in era5_missing("M-4")] + (
        [] if S is not None else ["missing input: data/revamp/embassy_hourly.csv"])
    if not m4_wait and W is not None:
        rec, df = m4(S, W)
        df.to_csv(SERIES / "wind_sector_daily.csv", index=False)
        write(MEASURES, "M-4", rec)
    else:
        write(MEASURES, "M-4", {"id": "M-4", "status": "pending", "rule": M4_RULE,
                                "pending_on": m4_wait or ["missing input: ERA5 daily table"]})
    write(MEASURES, "M-5", m5(pop, m2rec))


if __name__ == "__main__":
    main()
