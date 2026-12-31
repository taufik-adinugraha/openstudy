"""The El Niño and rice main page's data, from the records of spec revamp-2026-10.md (frozen in 788f095). Presentation
only: nothing here decides a check.

Reads, each only if it is there:
  - the case's own records, as the earlier pages read them: web/src/data/checks.json (G-K0 to G-K10), summary.json (the
    2026/27 onset outlook), mechanism.json (G-K1's 45 seasons), national.json (BPS's national harvest, January-April
    against the rest of the year) and map.json (the regencies);
  - the revamp's records: data/revamp/checks/E-4.json and E-3_2024.json, and the chart series in data/revamp/series/
    (enso_seasonal, enso_weekly, iod_weekly, onset_java, harvest_monthly, prices_monthly, policy_steps, reserves,
    imports_annual, ntp_food_monthly, rainfed_province). A series that is absent, or whose columns cannot be read, is
    left out of series.json, and its chart and claims are left off the page;
  - the honest explanations the spec registered before any check ran ("Honest explanations, written now");
  - the daily watch's last record (cases/rice-asean/data/live/java_now.json) and G-R10's pass mark (Rice Season
    Watch's web/src/data/checks.json). The watch ended under the spec's Amendment 1, so G-R10 is exported as not run;
  - the radar study's records (cases/rice-security/web/public/data/summary.json and optical.json).

Writes web/src/data/revamp/:
    checks.json     the earlier checks, the new ones (with the date each pending one will be scored) and G-R10
    series.json     chart series
    regencies.json  the regency finder: the 2026/27 onset outlook, rain-fed share, the 2023/24 harvest
    meta.json       the data window and the honest explanations the page shows first

Rules, fixed before this file was written:
  - no record's notes, inputs or run history, and no pass-mark text, reaches page data; numbers the page needs from a
    pass mark are exported as numbers;
  - PIHPS retail prices and anything computed from them stay out;
  - BMKG's figures are not read here: they reach the page only as quoted facts (pipeline/revamp_context.py).

    python3 pipeline/revamp_export.py
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import re
import statistics
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
WEB = CASE / "web" / "src" / "data"
PUB = CASE / "web" / "public" / "data"
OUT = WEB / "revamp"
REV = CASE / "data" / "revamp"
SERIES = REV / "series"
CHECKS = REV / "checks"
SPEC = CASE / "spec" / "revamp-2026-10.md"
WATCH = REPO / "cases" / "rice-asean" / "web" / "src" / "data"
LIVE = REPO / "cases" / "rice-asean" / "data" / "live"
WATCH_ENDED = "2026-10-26"       # the spec's Amendment 1: the owner ended the daily watch and the BPS snapshots
RADAR = REPO / "cases" / "rice-security" / "web" / "public" / "data"
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
       "November", "December"]
# the radar study's own split of the year for its cloud count (its page: wet December-March, dry June-September)
WET, DRY = (12, 1, 2, 3), (6, 7, 8, 9)
SKIPPED: list[str] = []


# ── reading ──────────────────────────────────────────────────────────────────────────────────────────────────────
def rd(p: Path, empty=None):
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return empty


def rows(p: Path) -> list[dict]:
    with open(p, newline="") as f:
        return [{(k or "").strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def num(x):
    try:
        v = float(str(x).replace(",", ""))
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) or math.isinf(v) else v


def r(x, d=3):
    return None if x is None else round(float(x), d)


def pick(cols: list[str], *names: str, contains: tuple[str, ...] = ()) -> str | None:
    """The first column whose name is one of `names` (case-insensitive), else one containing every word of a
    `contains` entry (words separated by '+')."""
    low = {c.lower(): c for c in cols}
    for n in names:
        if n.lower() in low:
            return low[n.lower()]
    for want in contains:
        parts = want.lower().split("+")
        for c in cols:
            if all(p in c.lower() for p in parts):
                return c
    return None


def series_file(name: str) -> list[dict] | None:
    p = SERIES / f"{name}.csv"
    if not p.exists():
        SKIPPED.append(f"{name}: not there yet")
        return None
    xs = rows(p)
    if not xs:
        SKIPPED.append(f"{name}: empty")
        return None
    return xs


def skip(name: str, xs: list[dict], want: str) -> None:
    SKIPPED.append(f"{name}: no column for {want} among {', '.join(xs[0].keys())}")


def iso_month(s: str) -> str | None:
    """'2026-09', '2026-09-01', '2026/9', 'Sep 2026' -> '2026-09'."""
    s = str(s).strip()
    m = re.match(r"^(\d{4})[-/.](\d{1,2})", s)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}"
    m = re.match(r"^([A-Za-z]{3})[a-z]*[ -](\d{4})$", s)
    if m:
        k = [x[:3].lower() for x in MON].index(m.group(1).lower()) + 1
        return f"{m.group(2)}-{k:02d}"
    return None


def iso_day(s: str) -> str | None:
    s = str(s).strip()
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return m.group(0)
    m = re.match(r"^(\d{1,2})([A-Za-z]{3})(\d{4})$", s)                # NOAA's 07OCT2026
    if m:
        k = [x[:3].lower() for x in MON].index(m.group(2).lower()) + 1
        return f"{m.group(3)}-{k:02d}-{int(m.group(1)):02d}"
    return None


# ── the spec ─────────────────────────────────────────────────────────────────────────────────────────────────────
def spec_explanations() -> dict[str, list[str]]:
    """The spec's 'Honest explanations, written now' section, as {check id: [sentences]}."""
    text = SPEC.read_text()
    sec = text.split("## Honest explanations, written now", 1)[1].split("\n## ", 1)[0]
    out: dict[str, list[str]] = {}
    cur = None
    for line in sec.splitlines():
        m = re.match(r"^- \*\*(E-\d+[a-z]?):\*\*\s*(.*)$", line)
        if m:
            cur = m.group(1)
            out[cur] = [m.group(2).strip()] if m.group(2).strip() else []
            continue
        if cur is None or not line.strip():
            continue
        if re.match(r"^  - ", line):
            out[cur].append(line.strip()[2:].strip())
        elif line.startswith("  ") and out[cur]:
            out[cur][-1] += " " + line.strip()
    return out


def spec_commit() -> str | None:
    m = re.search(r"frozen in (\w+)", (CASE.parents[1] / "docs" / "elnino-rice" / "story.md").read_text())
    return m.group(1) if m else None


# ── the earlier checks (G-K0 to G-K10) ───────────────────────────────────────────────────────────────────────────
def earlier_checks() -> dict:
    c = rd(WEB / "checks.json", {"gates": []})
    G = {g["id"]: g for g in c["gates"]}
    cl = lambda gid, i: (G[gid].get("clauses") or [{}])[i].get("value")      # noqa: E731
    th = lambda gid: G[gid].get("threshold") or {}                             # noqa: E731
    out = {}
    for gid, g in G.items():
        out[gid] = {"name": g["name"], "kind": g["kind"], "status": g["status"]}
    if "G-K0" in G:
        zom = (rd(WEB / "summary.json", {}).get("zom") or {}).get("zom342") or {}
        out["G-K0"].update({"normal_within_one_dasarian": zom.get("within_1_climatology"), "zones": zom.get("zones")})
    if "G-K1" in G:
        d = G["G-K1"]["detail"]
        out["G-K1"].update({"rho": r(cl("G-K1", 0)), "rho_needed": th("G-K1").get("rho"),
                            "loyo_gain": r(cl("G-K1", 1)), "loyo_needed": th("G-K1").get("loyo_mae_gain"),
                            "regency_share": r(cl("G-K1", 2)), "regency_share_needed": th("G-K1").get("regency_share"),
                            "regencies": d.get("regencies"), "seasons": len(rd(WEB / "mechanism.json")["seasons"])})
    if "G-K2" in G:
        d = G["G-K2"]["detail"]
        out["G-K2"].update({"median_shift_weeks": r(d["median_shift_weeks"], 2), "later_count": d["later_count"],
                            "regencies": d["regencies"], "weeks_needed": th("G-K2").get("weeks_late"),
                            "share_needed": th("G-K2").get("regency_share"), "share_reached": r(cl("G-K2", 0)),
                            "rho": r(cl("G-K2", 1))})
    if "G-K3a" in G:
        d = G["G-K3a"]["detail"]
        out["G-K3a"].update({"pct_per_10d": r(d["primary"]["pct_per_10d"]), "mark_pct_per_10d": th("G-K3a").get("min_effect_pct_per_10d")})
    if "G-K3b" in G:
        d = G["G-K3b"]["detail"]
        out["G-K3b"].update({"mde_pct": r(d["minimum_detectable_effect_pct"], 1)})
    if "G-K4" in G:
        d = G["G-K4"]["detail"]
        out["G-K4"].update({"skill": r(cl("G-K4", 0), 2), "skill_needed": th("G-K4").get("skill"),
                            "climatology_years": d.get("climatology_years")})
    if "G-K5" in G:
        d = G["G-K5"]["detail"]
        m = d["models"]["primary"]
        out["G-K5"].update({"elasticity": r(d["elasticity_parity"], 4), "band": th("G-K5").get("band"),
                            "months_within": m["months_within_band"], "test_months": m["test_months"]})
    if "G-K6" in G:
        d = G["G-K6"]["detail"]
        out["G-K6"].update({"event_year": d["event_year"], "rose": d["rose"], "measured": d["measured"],
                            "irrigated_median": r(cl("G-K6", 0), 4), "rainfed_median": r(cl("G-K6", 1), 4)})
    if "G-K10" in G:
        out["G-K10"].update({"score_by": th("G-K10").get("score_by"), "added": (G["G-K10"].get("added") or "")[:10]})
    return out


# ── the new checks (spec revamp-2026-10) ─────────────────────────────────────────────────────────────────────────
def first_release_month(last_month: str) -> str:
    """BPS's monthly release (about the 1st) reports as measured every month up to two before it; the month before the
    release is already a projection (the 1 October 2026 release: measured to August, projected September to November).
    So the first release to report `last_month` as measured comes two months after it."""
    y, m = map(int, last_month.split("-"))
    m += 2
    y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
    return f"{y}-{m:02d}"


def annual_book_month(year: int) -> str | None:
    """BPS's annual rice book for a year ("Luas Panen dan Produksi Padi di Indonesia <year>", E-3's source under
    Amendment 1) comes out the year after; the month is that of the latest edition on record (the 2024 edition came out
    on 1 August 2025)."""
    eds = []
    for p in (REV / "raw" / "bps_pub").glob("pub_*.json"):
        d = (rd(p) or {}).get("data")
        if isinstance(d, dict) and re.match(r"^\d{4}-\d{2}", str(d.get("rl_date", ""))):
            eds.append((int(p.stem.split("_")[1]), d["rl_date"]))
    if not eds:
        SKIPPED.append("E-3 (2027): no edition of BPS's annual rice book on record, so no expected date")
        return None
    return f"{year + 1}-{max(eds)[1][5:7]}"


def e4() -> dict | None:
    c = rd(CHECKS / "E-4.json")
    if not c:
        SKIPPED.append("E-4: not there yet")
        return None
    m = c.get("model") or {}
    sens = c.get("reported_not_decisive") or {}
    trad = sens.get("traditional_index_instead_of_relative") or {}
    nodip = sens.get("without_the_dipole") or {}
    desc = c.get("descriptive_only") or {}
    other = (desc.get("interval_under_other_conventions") or {})
    near_zero = any((v[0] <= 0 <= v[1]) for k, v in other.items() if isinstance(v, list) and len(v) == 2)
    ci = c.get("ci") or m.get("ci95")
    return {"status": c.get("status"), "outcome": c.get("outcome"), "value": r(c.get("value"), 2),
            "ci": [r(ci[0], 2), r(ci[1], 2)] if ci else None, "half_width": r(c.get("half_width_days_per_decade"), 2),
            "n": m.get("n"), "roni_days_per_degree": r((m.get("coefficients") or {}).get("roni_jas"), 1),
            "dmi_days_per_degree": r((m.get("coefficients") or {}).get("dmi_son"), 1),
            "coef": {k: r(v, 6) for k, v in (m.get("coefficients") or {}).items()},
            "resid_sd_days": r(m.get("resid_sd_days"), 1),
            "traditional": {"value": r(trad.get("days_per_decade"), 2), "ci": trad.get("ci"),
                            "outcome": trad.get("outcome_if_it_decided")} if trad else None,
            "without_dipole": {"value": r(nodip.get("days_per_decade"), 2), "ci": nodip.get("ci"),
                               "outcome": nodip.get("outcome_if_it_decided")} if nodip else None,
            "year_alone": (desc.get("year_alone_no_climate_drivers") or None),
            "interval_touches_zero_elsewhere": near_zero}


def e3_2024() -> dict | None:
    c = rd(CHECKS / "E-3_2024.json")
    if not c:
        SKIPPED.append("E-3 (2024): not there yet")
        return None
    def find(d, *keys):
        for k in keys:
            if isinstance(d, dict) and d.get(k) is not None:
                return d[k]
        return None
    v = find(c, "value", "rho", "spearman_rho")
    if isinstance(v, dict):
        v = find(v, "rho", "value")
    n = find(c, "n", "n_provinces", "provinces_n") or find(c.get("model") or {}, "n", "n_provinces")
    if isinstance(n, list):
        n = len(n)
    src = find(c, "rainfed_source", "rainfed_year", "rain_fed_source")
    others = [{"n": v.get("n"), "rho": r(v.get("rho"), 3), "outcome": v.get("outcome_if_it_decided")}
              for v in (c.get("reported_not_decisive") or {}).values() if isinstance(v, dict) and v.get("rho") is not None]
    return {"status": c.get("status"), "outcome": c.get("outcome"), "rho": r(num(v), 3) if v is not None else None,
            "n": n, "ci": find(c, "ci", "ci95"), "rainfed_source": src if isinstance(src, (str, int)) else None,
            "national_change_pct": c.get("national_janapr_change_pct"), "others": others,
            "rho_mark": -0.3, "n_needed": 25}


# E-1b as amended on 8 November 2026 (spec, Amendment 2): measured in tonnes, before any 2027 month existed. The
# scorer, when the release exists, reads these parameters and nothing else; the pages describe the test from them.
E1B_AMENDED = {
    "amended": "2026-11-08",
    "reference_year": 2025,                                  # the last calendar year before this El Niño's dry season
    "shortfall_months": [1, 4],                              # A = January–April 2025 minus January–April 2027
    "made_up_months": [5, 12],                               # B = May–December 2027 minus May–December 2025
    "pass_share": 0.5,                                       # pass if A > 0 and B >= A/2; fail if A > 0 and B < A/2; inconclusive if A <= 0
    "needs_month": "2027-12",                                # the first release that reports December 2027 as measured
    "source": "BPS, Berita Resmi Statistik \"Luas Panen dan Produksi Padi di Indonesia (Hasil KSA Amatan Desember 2027)\"",
    "not_run_after": "2028-06-30",
    "superseded": {"rule": "the crop year's percentage fall against January–April's, scored on the first release that "
                           "reports September 2027 as measured; reported, decides nothing",
                   "needs_month": "2027-09"},
}


def new_checks() -> dict:
    out = {
        "E-1a": {"status": "pending", "kind": "prospective", "needs_month": "2027-04",
                 "expected": first_release_month("2027-04")},
        "E-1b": {"status": "pending", "kind": "prospective", "needs_month": E1B_AMENDED["needs_month"],
                 "expected": first_release_month(E1B_AMENDED["needs_month"]),
                 **{k: v for k, v in E1B_AMENDED.items() if k != "needs_month"},
                 "superseded": {**E1B_AMENDED["superseded"],
                                "expected": first_release_month(E1B_AMENDED["superseded"]["needs_month"])}},
        "E-3_2027": {"status": "pending", "kind": "prospective", "needs_month": "2027-04",
                     "expected": annual_book_month(2027)},
    }
    x = e3_2024()
    if x:
        out["E-3_2024"] = {**x, "kind": "replication"}
    y = e4()
    if y:
        out["E-4"] = {**y, "kind": "descriptive"}
    return out


# ── the daily watch's check (Rice Season Watch, G-R10) ───────────────────────────────────────────────────────────
def watch_check() -> dict | None:
    """G-R10 as not run: the watch ended (Amendment 1) with too few calls ever to be scored. From its last record."""
    jv, ck = rd(LIVE / "java_now.json"), rd(WATCH / "checks.json")
    g = next((x for x in (ck or {}).get("gates", []) if x.get("id") == "G-R10"), {})
    need = (g.get("threshold") or {}).get("min_regencies")
    if not jv or not need:
        SKIPPED.append("G-R10: the watch's last record or its pass mark is not there")
        return None
    return {"status": "not_run", "ended": WATCH_ENDED, "last_run": (jv.get("run") or "")[:10],
            "calls": jv.get("calls_logged"), "units": jv.get("regencies"), "min_regencies": need}


# ── the radar study (rice by radar) ──────────────────────────────────────────────────────────────────────────────
def radar() -> dict | None:
    s, o = rd(RADAR / "summary.json"), rd(RADAR / "optical.json")
    if not s:
        SKIPPED.append("the radar study's records are not there")
        return None
    g1 = next((g for g in s["gates"] if g["id"] == "G-I1"), {})
    agg = ((g1.get("variants") or {}).get("uncalibrated") or {}).get("aggregate_by_year") or []
    out = {"gates_passed": s.get("gates_passed"), "gates_total": s.get("gates_total"),
           "cell_m": (s.get("scope") or {}).get("cell_m"), "regencies": len(s.get("kabupaten") or []) or None,
           "years": [{"year": a["year"], "ours_ha": a["ours_ha"], "bps_ha": a["ksa_ha"],
                      "found_share": r(a["ours_ha"] / a["ksa_ha"], 3)} for a in agg]}
    if o:
        bm = o["by_month"]
        sh = lambda ms: sum(x["s2_usable"] for x in bm if x["month"] in ms) / sum(x["s2_all"] for x in bm if x["month"] in ms)  # noqa: E731
        out["cloud"] = {"wet_usable": r(sh(WET), 3), "dry_usable": r(sh(DRY), 3), "cloud_max_pct": o.get("cloud_max_pct"),
                        "years": o.get("years"), "scenes": sum(x["s2_all"] for x in bm),
                        "by_month": [{"m": x["month"], "all": x["s2_all"], "usable": x["s2_usable"],
                                      "radar": x["s1_acquisitions"]} for x in bm]}
    return out


# ── the regencies ────────────────────────────────────────────────────────────────────────────────────────────────
def regencies() -> dict:
    M = rd(WEB / "map.json")
    S = rd(WEB / "summary.json")
    O = S["outlook"]
    out = []
    for x in M["regencies"]:
        o = x.get("o") or {}
        out.append({"c": x["c"], "n": x["n"], "p": x["p"], "st": x["st"], "why": x.get("why"),
                    "normal": o.get("normal"), "central": o.get("central"), "lo": o.get("lo"), "hi": o.get("hi"),
                    "later": o.get("later"), "begun": o.get("begun"), "hi_capped": o.get("hi_capped"),
                    "beyond_own_latest": o.get("beyond_own_latest"),
                    "rain_mm": (x.get("rain") or {}).get("mm"), "rain_normal_mm": (x.get("rain") or {}).get("normal_mm"),
                    "rainfed": x.get("rf"), "harvest_shift_weeks": x.get("shift"), "onset_2023_days": x.get("anom23"),
                    "rho": x.get("rho"), "paddy_ha": x.get("pm")})
    return {"outlook": {"issued": O["issued"][:10], "season": O["season"], "regencies": O["regencies"],
                        "range_label": O["range_label"], "climate_normal": S["thresholds"]["climate_normal"],
                        "median_days_later": O["median_days_later"], "range": O["range"], "cap": O["cap"],
                        "rain_through": O["rain_through"], "final_through": O["final_through"], "begun": O["begun"],
                        "score_by": None},
            "regencies": out}


# ── chart series ─────────────────────────────────────────────────────────────────────────────────────────────────
def s_national() -> dict:
    n = rd(WEB / "national.json")
    yrs = [{"year": y["year"], "jan_apr_t": y["jan_apr_t"], "may_dec_t": y["may_dec_t"], "complete": y["complete"],
            "jan_apr_change": y.get("jan_apr_change"), "may_dec_change": y.get("may_dec_change")} for y in n["years"]]
    falls = {f["year"]: {"jan_apr_change": f["jan_apr_change"], "whole_year_change": f["whole_year_change"],
                         "may_dec_change": f["may_dec_change"], "recovered_share": f["may_dec_recovered_share"],
                         "season": f["season"], "season_java_onset_days": f["season_java_onset_anomaly_days"]}
             for f in n["large_falls"]}
    last = [y for y in yrs if y["jan_apr_t"]][-1]
    scen = [{"like": yr, "jan_apr_change": f["jan_apr_change"], "jan_apr_t": round(last["jan_apr_t"] * (1 + f["jan_apr_change"]))}
            for yr, f in sorted(falls.items(), reverse=True)]
    # The crop year (October to September, the spec's unit) beside the calendar year, from the monthly series: each
    # fall's crop-year change and loss in tonnes, the January–April shortfall in tonnes, and how much of that shortfall
    # the rest of the crop year made up (8 November 2026, after the video's reviewer panel: "mostly later" rested on
    # the calendar year, and a third of its 75% was October–December recovering from the dry season's own cut).
    hm = s_harvest_monthly()
    pts = {p["ym"]: p for p in (hm or {}).get("points", []) if not p["potential"]}

    def months(y0: int, m0: int, y1: int, m1: int):
        tot, y, m = 0, y0, m0
        while (y, m) <= (y1, m1):
            p = pts.get(f"{y}-{m:02d}")
            if p is None:
                return None
            tot += p["t"]
            y, m = (y + 1, 1) if m == 12 else (y, m + 1)
        return tot

    crop = {y: months(y, 10, y + 1, 9) for y in range(min(x["year"] for x in yrs), last["year"])}
    crop_years = [{"crop_year": f"{y}/{str(y + 1)[2:]}", "from_year": y, "t": t,
                   "change": (round(t / crop[y - 1] - 1, 6) if crop.get(y - 1) else None)}
                  for y, t in crop.items() if t]
    for yr, f in falls.items():
        s = f["season"]                                  # the fall year's crop year began in October of the season year
        cy, prev = crop.get(s), crop.get(s - 1)
        ja, ja_prev = months(yr, 1, yr, 4), months(yr - 1, 1, yr - 1, 4)
        if not (cy and prev and ja and ja_prev):
            continue
        short = ja_prev - ja
        f.update({"crop_year": f"{s}/{str(s + 1)[2:]}", "crop_year_t": cy, "crop_year_prev_t": prev,
                  "crop_year_change": round(cy / prev - 1, 6), "crop_year_loss_t": prev - cy, "jan_apr_loss_t": short,
                  "rest_of_crop_year_made_up_share": round(1 - (prev - cy) / short, 4) if short > 0 else None,
                  "may_sep_gain_t": months(yr, 5, yr, 9) - months(yr - 1, 5, yr - 1, 9),
                  "may_dec_gain_t": months(yr, 5, yr, 12) - months(yr - 1, 5, yr - 1, 12),
                  "oct_dec_gain_t": months(yr, 10, yr, 12) - months(yr - 1, 10, yr - 1, 12),
                  "oct_dec_prior_change_t": months(yr - 1, 10, yr - 1, 12) - months(yr - 2, 10, yr - 2, 12)})
    latest_cy = crop_years[-1] if crop_years else None
    ja_share = (round(months(latest_cy["from_year"] + 1, 1, latest_cy["from_year"] + 1, 4) / latest_cy["t"], 4)
                if latest_cy and months(latest_cy["from_year"] + 1, 1, latest_cy["from_year"] + 1, 4) else None)
    return {"years": yrs, "falls": falls, "scenarios": {"from_year": last["year"], "from_t": last["jan_apr_t"],
                                                         "rows": scen},
            "crop_years": crop_years,
            "jan_apr_share_of_crop_year": {"crop_year": latest_cy["crop_year"], "share": ja_share} if latest_cy else None}


def s_mechanism() -> dict:
    m = rd(WEB / "mechanism.json")
    return {"seasons": [{"s": x["s"], "nino": x["nino"], "a": x["a"]} for x in m["seasons"]],
            "slope": m["fit"]["slope_days_per_degree"], "intercept": m["fit"]["intercept_days"],
            "regency_rho_median": m.get("regency_rho_median"), "regency_rho_n": m.get("regency_rho_n")}


def s_onset_java(e: dict | None) -> dict | None:
    xs = series_file("onset_java")
    if not xs:
        return None
    cols = list(xs[0].keys())
    cy = pick(cols, "season_start_year", "year", "season")
    ca = pick(cols, "onset_anomaly_days", "anomaly_days", contains=("anomaly+days",))
    cr = pick(cols, "roni_jas", contains=("roni",))
    cd = pick(cols, "dmi_son", contains=("dmi",))
    if not (cy and ca):
        skip("onset_java", xs, "the season or the onset anomaly")
        return None
    pts = [{"s": int(float(x[cy])), "a": r(num(x[ca]), 1), "roni": r(num(x[cr]), 2) if cr else None,
            "dmi": r(num(x[cd]), 3) if cd else None} for x in xs if num(x[ca]) is not None]
    out = {"seasons": pts}
    if e and e.get("coef") and cr and cd:
        c = e["coef"]
        mr = statistics.fmean(p["roni"] for p in pts)
        md = statistics.fmean(p["dmi"] for p in pts)
        # the anomaly with El Niño and the Dipole taken out at their averages (our arithmetic on E-4's coefficients),
        # and E-4's straight line through it
        for p in pts:
            p["adj"] = r(p["a"] - c["roni_jas"] * (p["roni"] - mr) - c["dmi_son"] * (p["dmi"] - md), 1)
        line = lambda y: c["const"] + c["year"] * y + c["roni_jas"] * mr + c["dmi_son"] * md  # noqa: E731
        out["trend"] = [{"s": pts[0]["s"], "v": r(line(pts[0]["s"]), 1)}, {"s": pts[-1]["s"], "v": r(line(pts[-1]["s"]), 1)}]
    return out


def s_enso_seasonal() -> dict | None:
    xs = series_file("enso_seasonal")
    if not xs:
        return None
    cols = list(xs[0].keys())
    cy, cs = pick(cols, "year", "yr", "season_year"), pick(cols, "season", "seas", "months", "period")
    rel = pick(cols, "roni", "relative", contains=("roni",), )
    tra = pick(cols, "oni", "oni_traditional", "traditional", "legacy", contains=("oni+trad", "legacy"))
    cind, cval = pick(cols, "index", "basis", "measure"), pick(cols, "value", "anom", "anomaly")
    if not (cy and cs):
        skip("enso_seasonal", xs, "the year or the season")
        return None
    by: dict[str, dict] = {"relative": {}, "traditional": {}}
    for x in xs:
        key = (int(float(x[cy])), x[cs].upper())
        if rel and tra and rel != tra:
            if num(x[rel]) is not None:
                by["relative"][key] = num(x[rel])
            if num(x[tra]) is not None:
                by["traditional"][key] = num(x[tra])
        elif cind and cval:
            kind = "relative" if "rel" in x[cind].lower() or "roni" in x[cind].lower() else "traditional"
            if num(x[cval]) is not None:
                by[kind][key] = num(x[cval])
    if not by["relative"]:
        skip("enso_seasonal", xs, "the relative index")
        return None
    seas = ["MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ", "DJF", "JFM"]
    years = [1997, 2015, 2023, 2026]
    def run(kind, y):
        out = []
        for i, s in enumerate(seas):
            yy = y + 1 if s in ("DJF", "JFM") else y
            out.append(r(by[kind].get((yy, s)), 2))
        return out
    jas = sorted(((v, y) for (y, s), v in by["relative"].items() if s == "JAS"), reverse=True)
    rank = next((i + 1 for i, (v, y) in enumerate(jas) if y == 2026), None)
    return {"seasons": seas, "years": years,
            "relative": {str(y): run("relative", y) for y in years},
            "traditional": {str(y): run("traditional", y) for y in years} if by["traditional"] else None,
            "relative_jas_rank_2026": rank, "relative_jas_years": len(jas),
            "relative_jas_first": min((y for (v, y) in jas), default=None),
            "relative_jas_above_2026": [y for (v, y) in jas[: (rank or 1) - 1]]}


def s_enso_weekly() -> dict | None:
    xs = series_file("enso_weekly")
    if not xs:
        return None
    cols = list(xs[0].keys())
    cd = pick(cols, "week", "date", "week_centre", "week_center", "week_centred", contains=("week",))
    cv = pick(cols, "nino34", "nino34_anom", "nino34_ssta", "ssta", "anom", "anomaly", "value", contains=("nino34", "nino3.4"))
    if not (cd and cv):
        skip("enso_weekly", xs, "the week or the Niño 3.4 value")
        return None
    pts = sorted((iso_day(x[cd]), num(x[cv])) for x in xs if iso_day(x[cd]) and num(x[cv]) is not None)
    if not pts:
        skip("enso_weekly", xs, "readable weeks")
        return None
    last_d, last_v = pts[-1]
    before = [(d, v) for d, v in pts if d[:4] < last_d[:4]]
    prev = max(before, key=lambda t: t[1]) if before else None
    # the latest year's highest week (the latest of them when weeks tie): the record, if there is one, is said of this
    # week, because NOAA's table runs on past the peak and the newest week need not be the highest
    peak_v, peak_d = max((v, d) for d, v in pts if d[:4] == last_d[:4])
    def season(y):   # 1 May to 30 April
        return [{"d": d, "v": v} for d, v in pts if f"{y}-05-01" <= d <= f"{y + 1}-04-30"]
    return {"first": pts[0][0], "latest": {"d": last_d, "v": last_v}, "peak": {"d": peak_d, "v": peak_v},
            "previous_max": {"d": prev[0], "v": prev[1]} if prev else None,
            "record": bool(prev and peak_v > prev[1]),
            "years": {str(y): season(y) for y in (1997, 2015, 2023, 2026) if season(y)}}


def s_iod_weekly() -> dict | None:
    xs = series_file("iod_weekly")
    if not xs:
        return None
    cols = list(xs[0].keys())
    cd = pick(cols, "week", "date", "week_ending", contains=("week", "date"))
    cv = pick(cols, "iod", "dmi", "value", "iod_index", contains=("iod", "dmi"))
    ct = pick(cols, "threshold", "positive_threshold", contains=("threshold",))
    if not (cd and cv):
        skip("iod_weekly", xs, "the week or the value")
        return None
    pts = sorted(({"d": iso_day(x[cd]), "v": r(num(x[cv]), 2)} for x in xs if iso_day(x[cd]) and num(x[cv]) is not None),
                 key=lambda p: p["d"])
    if not pts:
        skip("iod_weekly", xs, "readable weeks")
        return None
    thr = num(xs[0][ct]) if ct else None
    return {"points": [p for p in pts if p["d"] >= f"{int(pts[-1]['d'][:4]) - 1}-01-01"], "threshold": thr,
            "latest": pts[-1] if pts else None}


def s_harvest_monthly() -> dict | None:
    xs = series_file("harvest_monthly")
    if not xs:
        return None
    cols = list(xs[0].keys())
    cy, cm = pick(cols, "year"), pick(cols, "month")
    cdt = pick(cols, "date", "period", "ym")
    cp = pick(cols, "production_t", "production", "tonnes", "gkg_t", "value", contains=("production", "prod"))
    ck = pick(cols, "status", "kind", "figure", "type", contains=("potential", "status"))
    if not cp or not ((cy and cm) or cdt):
        skip("harvest_monthly", xs, "the month or the production")
        return None
    pts = []
    for x in xs:
        ym = f"{int(float(x[cy]))}-{int(float(x[cm])):02d}" if (cy and cm) else iso_month(x[cdt])
        v = num(x[cp])
        if ym and v is not None:
            st = (x[ck].lower() if ck else "")
            pts.append({"ym": ym, "t": round(v), "potential": ("potens" in st or "potential" in st or "project" in st)})
    pts.sort(key=lambda p: p["ym"])
    return {"points": pts}


def s_prices() -> dict | None:
    xs = series_file("prices_monthly")
    if not xs:
        return None
    cols = list(xs[0].keys())
    cd = pick(cols, "month", "date", "ym", "period")
    cw = pick(cols, "world_idr_kg", "world_rp_kg", "thai5_idr_kg", "import_parity_idr_kg", "world_idr", "world_rp",
              contains=("thai+idr", "world+idr", "world+rp", "parity"))
    cg = pick(cols, "wholesale_idr_kg", "wholesale_rp_kg", "wholesale", contains=("wholesale", "grosir"))
    cmm = pick(cols, "mill_medium_idr_kg", "mill_medium", contains=("mill+medium", "medium"))
    cmp = pick(cols, "mill_premium_idr_kg", "mill_premium", contains=("mill+premium", "premium"))
    cu = pick(cols, "thai5_usd_t", "world_usd_t", contains=("usd",))
    if not (cd and (cw or cg)):
        skip("prices_monthly", xs, "the month, the world price in rupiah or the wholesale price")
        return None
    pts = []
    for x in xs:
        ym = iso_month(x[cd])
        if not ym:
            continue
        pts.append({"ym": ym, "world": r(num(x[cw]), 0) if cw else None, "wholesale": r(num(x[cg]), 0) if cg else None,
                    "mill_medium": r(num(x[cmm]), 0) if cmm else None, "mill_premium": r(num(x[cmp]), 0) if cmp else None,
                    "world_usd": r(num(x[cu]), 1) if cu else None})
    pts.sort(key=lambda p: p["ym"])
    out = {"points": pts}
    both_ = [p for p in pts if p["world"] and p["wholesale"]]
    if both_:
        l = both_[-1]
        out["latest_both"] = {"ym": l["ym"], "world": l["world"], "wholesale": l["wholesale"], "ratio": r(l["world"] / l["wholesale"], 3)}
    w = [p for p in pts if p["world_usd"] or p["world"]]
    if w:
        l = w[-1]
        key = "world_usd" if l["world_usd"] else "world"
        y0 = f"{int(l['ym'][:4]) - 1}{l['ym'][4:]}"
        a = next((p for p in pts if p["ym"] == y0 and p[key]), None)
        if a:
            out["world_yoy"] = {"ym": l["ym"], "from": y0, "change": r(l[key] / a[key] - 1, 4), "basis": key}
    return out


def s_policy() -> list | None:
    """Dated policy steps. Only steps read from a saved copy of the source file itself are shown; a step known only
    through a summarising fetch, a reprint or a search excerpt is left out (the site's facts rule)."""
    xs = series_file("policy_steps")
    if not xs:
        return None
    cols = list(xs[0].keys())
    cd = pick(cols, "date", "day", "effective", contains=("date",))
    cl = pick(cols, "label", "step", "what", "event", "title", "description", "text")
    ck = pick(cols, "kind", "type", "category", "group")
    cv, cu, cc = pick(cols, "value"), pick(cols, "unit"), pick(cols, "check")
    cs = pick(cols, "source_url", "url", "source")
    if not (cd and cl):
        skip("policy_steps", xs, "the date or the label")
        return None
    ok = lambda x: not cc or x[cc].split(" ")[0].lower() == "file"  # noqa: E731
    return sorted(({"d": iso_day(x[cd]) or iso_month(x[cd]), "label": x[cl], "kind": x[ck] if ck else None,
                    "value": num(x[cv]) if cv else None, "unit": x[cu] if cu else None, "url": x[cs] if cs else None}
                   for x in xs if ok(x) and (iso_day(x[cd]) or iso_month(x[cd]))), key=lambda p: p["d"])


def s_reserves() -> list | None:
    """Rice stocks as stated at the time, with who held them and what was counted; a figure known only from a reprint
    or a search excerpt is left out."""
    xs = series_file("reserves")
    if not xs:
        return None
    cols = list(xs[0].keys())
    cd = pick(cols, "date", "month", "as_of", contains=("date",))
    cv = pick(cols, "mt", "million_t", "stock_mt", "value_mt", "stock_t", "tonnes", "value")
    cw = pick(cols, "measure", "what", "series", "label", "kind", "definition")
    ch = pick(cols, "holder", "who", "publisher")
    cc = pick(cols, "check")
    if not (cd and cv):
        skip("reserves", xs, "the date or the stock")
        return None
    scale = 1e-6 if cv.endswith("_t") or cv == "tonnes" else 1.0
    ok = lambda x: not cc or x[cc].split(" ")[0].lower() == "file"  # noqa: E731
    return sorted(({"d": iso_day(x[cd]) or iso_month(x[cd]), "mt": r(num(x[cv]) * scale, 3), "what": x[cw] if cw else None,
                    "holder": x[ch] if ch else None} for x in xs
                   if ok(x) and num(x[cv]) is not None and (iso_day(x[cd]) or iso_month(x[cd]))), key=lambda p: p["d"])


def s_imports() -> dict | None:
    xs = series_file("imports_annual")
    if not xs:
        return None
    cols = list(xs[0].keys())
    cy = pick(cols, "year")
    co = pick(cols, "origin", "country", "partner", "source_country")
    ct = pick(cols, "tonnes", "t", "net_t", "net_tonnes", "volume_t", "value", contains=("tonne", "_t"))
    if not (cy and ct):
        skip("imports_annual", xs, "the year or the tonnes")
        return None
    by: dict[int, dict] = {}
    for x in xs:
        y, v = int(float(x[cy])), num(x[ct])
        if v is None:
            continue
        o = (x[co] if co else "") or "Total"
        by.setdefault(y, {})[o] = by.setdefault(y, {}).get(o, 0) + v
    years = sorted(by)
    origins = sorted({o for d in by.values() for o in d if o.lower() not in ("total", "jumlah", "all")},
                     key=lambda o: -sum(by[y].get(o, 0) for y in years))
    tot = {y: next((v for o, v in by[y].items() if o.lower() in ("total", "jumlah", "all")), sum(by[y].values())) for y in years}
    return {"years": years, "origins": origins[:5], "by": {str(y): {o: r(v, 0) for o, v in by[y].items()} for y in years},
            "total": {str(y): r(tot[y], 0) for y in years}}


def s_ntp() -> list | None:
    xs = series_file("ntp_food_monthly")
    if not xs:
        return None
    cols = list(xs[0].keys())
    cd = pick(cols, "month", "date", "ym", "period")
    cy, cm = pick(cols, "year"), pick(cols, "month")
    cv = pick(cols, "ntpp", "ntp_food", "ntp", "value", contains=("ntp",))
    if not cv or not (cd or (cy and cm)):
        skip("ntp_food_monthly", xs, "the month or the index")
        return None
    out = []
    for x in xs:
        ym = iso_month(x[cd]) if cd and iso_month(x[cd]) else (f"{int(float(x[cy]))}-{int(float(x[cm])):02d}" if cy and cm else None)
        if ym and num(x[cv]) is not None:
            out.append({"ym": ym, "v": r(num(x[cv]), 2)})
    return sorted(out, key=lambda p: p["ym"])


PROVINCE = {"11": "Aceh", "12": "North Sumatra", "13": "West Sumatra", "14": "Riau", "15": "Jambi", "16": "South Sumatra",
            "17": "Bengkulu", "18": "Lampung", "19": "Bangka Belitung", "21": "Riau Islands", "31": "Jakarta", "32": "West Java",
            "33": "Central Java", "34": "Yogyakarta", "35": "East Java", "36": "Banten", "51": "Bali", "52": "West Nusa Tenggara",
            "53": "East Nusa Tenggara", "61": "West Kalimantan", "62": "Central Kalimantan", "63": "South Kalimantan",
            "64": "East Kalimantan", "65": "North Kalimantan", "71": "North Sulawesi", "72": "Central Sulawesi",
            "73": "South Sulawesi", "74": "Southeast Sulawesi", "75": "Gorontalo", "76": "West Sulawesi", "81": "Maluku",
            "82": "North Maluku", "91": "West Papua", "94": "Papua"}


def s_rainfed() -> dict | None:
    xs = series_file("rainfed_province")
    if not xs:
        return None
    cols = list(xs[0].keys())
    cp = pick(cols, "province", "name", "provinsi")
    cs = pick(cols, "rainfed_share", "rain_fed_share", "share_rainfed", contains=("rainfed", "rain_fed"))
    cc = pick(cols, "jan_apr_change_2024", "change_jan_apr_2024", "jan_apr_change", "change_pct",
              contains=("2024+change", "change+2024", "jan_apr+change"))
    cy = pick(cols, "share_year", "rainfed_year", contains=("share+year",))
    cin = pick(cols, "scored_in_e3", "in_e3", "scored", contains=("scored",))
    if not (cp and cs and cc):
        skip("rainfed_province", xs, "the province, the rain-fed share or the 2024 change")
        return None
    use = [x for x in xs if not cin or x[cin].lower() in ("true", "1", "yes")]
    ccode = pick(cols, "bps_code", "code", "prov_code")
    name = lambda x: PROVINCE.get(str(int(float(x[ccode]))) if ccode and num(x[ccode]) is not None else "", x[cp])  # noqa: E731
    pts = [{"p": name(x), "share": r(num(x[cs]), 3), "change": r(num(x[cc]), 4)} for x in use
           if num(x[cs]) is not None and num(x[cc]) is not None]
    years = sorted({int(num(x[cy])) for x in use if cy and num(x[cy]) is not None})
    # a share given in per cent is read as a share
    if pts and max(p["share"] for p in pts) > 1.5:
        for p in pts:
            p["share"] = r(p["share"] / 100, 3)
    if pts and max(abs(p["change"]) for p in pts) > 1.5:
        for p in pts:
            p["change"] = r(p["change"] / 100, 4)
    return {"provinces": pts, "share_years": years}


# ── meta ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def export_meta(series: dict, regs: dict) -> dict:
    ends = [regs["outlook"]["rain_through"]]
    for k in ("enso_weekly",):
        if series.get(k):
            ends.append(series[k]["latest"]["d"])
    cx = rd(OUT / "context.json", {"facts": []})
    ends += [f["as_of"] for f in cx["facts"] if re.match(r"^\d{4}-\d{2}", str(f.get("as_of", ""))) and str(f["as_of"]) >= "2026"]
    to = max(e[:7] for e in ends if e)
    first = min([s["s"] for s in series["mechanism"]["seasons"]])
    return {"window": {"from": first, "to": to},
            "spec_commit": spec_commit(),
            "explanations": spec_explanations(),
            "skipped": SKIPPED}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    e = e4()
    series = {"national": s_national(), "mechanism": s_mechanism()}
    for k, fn in (("enso_seasonal", s_enso_seasonal), ("enso_weekly", s_enso_weekly), ("iod_weekly", s_iod_weekly),
                  ("harvest_monthly", s_harvest_monthly), ("prices", s_prices), ("policy_steps", s_policy),
                  ("reserves", s_reserves), ("imports", s_imports), ("ntp", s_ntp), ("rainfed", s_rainfed)):
        v = fn()
        if v:
            series[k] = v
    oj = s_onset_java(e)
    if oj:
        series["onset_java"] = oj
    rad = radar()
    if rad:
        series["radar"] = rad
    checks = {"earlier": earlier_checks(), "new": new_checks(), "watch": watch_check()}
    regs = regencies()
    regs["outlook"]["score_by"] = checks["earlier"].get("G-K10", {}).get("score_by")
    meta = export_meta(series, regs)
    for name, obj in (("checks", checks), ("series", series), ("regencies", regs), ("meta", meta)):
        (OUT / f"{name}.json").write_text(json.dumps(obj, indent=1, ensure_ascii=False, allow_nan=False) + "\n")
        print(f"  wrote web/src/data/revamp/{name}.json ({(OUT / f'{name}.json').stat().st_size:,} bytes)")
    print(f"  data window: {meta['window']['from']} to {meta['window']['to']}")
    for s in SKIPPED:
        print(f"  left out: {s}")


if __name__ == "__main__":
    main()
