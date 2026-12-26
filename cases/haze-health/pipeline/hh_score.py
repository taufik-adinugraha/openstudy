"""The order of scoring, on the laptop after the December VM run (spec "Order of scoring").

    python -I hh_score.py step1 | step2 | step3 | step4 | step5 | step6 | all

1. fire counts and quiet years (data/checks/quiet-years.json, written by the VM before any PM2.5 was read);
2. the gates G-1 to G-5 and G-7 (G-5 from the VM's pass/fail lines only: no count is shown or read);
3. Q6-1 and the central product;
4. smoke weeks, pre-season tests and placebo lists, written to data/derived/health_inputs.json;
5. G-6 (from report availability and dates only);
6. then the questions; only now are SKDR counts opened (data/unread/skdr/), and only if step 4's file exists.

Every check writes data/checks/<id>.json through hh_common.record (inputs, versions, code hashes, outcome). A point
the spec leaves open (hh_common.PENDING) stops the step that needs it; an input no operations list collects
(hh_common.NOT_IN_OPERATIONS) leaves its check 'waiting for an amendment'. Nothing here prints a value.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hh_checks as k  # noqa: E402
import hh_common as c  # noqa: E402
import hh_deaths as dt  # noqa: E402
import hh_gates as g  # noqa: E402
import hh_ground as gr  # noqa: E402
import hh_health as h  # noqa: E402
import hh_measures as ms  # noqa: E402
import hh_register as reg  # noqa: E402
import hh_smoke as sm  # noqa: E402

DER = c.DERIVED
HEALTH_INPUTS = DER / "health_inputs.json"
STATE = DER / "scoring_state.json"
FOLDERS = {"MERRA-2": ["MERRA-2"], "CAMS-F": ["CAMS-F"], "CAMS-R": ["CAMS-R"], "GEOS-CF": ["GEOS-CF_v1", "GEOS-CF_v2"]}
SEASONS_OF = {"MERRA-2": [2015, 2019, 2023, 2026], "CAMS-F": [2015, 2019, 2023, 2026], "CAMS-R": [2015, 2019, 2023],
              "GEOS-CF": [2019, 2023, 2026]}
QUIET_KEY = {"MERRA-2": "MERRA-2", "CAMS-F": "CAMS-F", "CAMS-R": "CAMS-R", "GEOS-CF": "GEOS-CF v1",
             "TROPOMI": "TROPOMI"}


def _intkeys(o):
    """JSON turns season keys into text; turn four-digit year keys back into numbers."""
    if isinstance(o, dict):                      # years only: no regency code lies in 1990-2035
        return {(int(k2) if isinstance(k2, str) and k2.isdigit() and 1990 <= int(k2) <= 2035 else k2): _intkeys(v)
                for k2, v in o.items()}
    if isinstance(o, list):
        return [_intkeys(v) for v in o]
    return o


def state() -> dict:
    return _intkeys(c.read_json(STATE, {}))


def save_state(**kw) -> None:
    s = state()
    s.update(kw)
    c.write_json(STATE, s)


def waiting(cid: str, what: str, needs: str) -> dict:
    return c.record(cid, what, "spec", "waiting for an amendment", why=needs)


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Loaders (derived tables from the VM)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def regency_daily(product: str, extra: tuple[str, ...] = ()) -> sm.Daily | None:
    """The product's regency x local-day table over every pulled year (GEOS-CF: v1 before 2026, v2 in 2026). extra:
    more folders, read only where they are asked for (the pre-season's early weeks, Amendment 5)."""
    rows: dict = {}
    codes = None
    for folder in (*FOLDERS[product], *extra):
        for p in sorted((DER / folder).glob("regency_*.npz")):
            z = np.load(p)
            cs = [str(x) for x in z["codes"]]
            codes = codes or cs
            assert cs == codes, f"{p}: regency order differs"
            for d, v in zip(z["days"], z["values"]):
                day = date.fromisoformat(str(d))
                if product == "GEOS-CF" and ((folder.endswith("v1") and day.year >= 2026) or
                                             (folder.endswith("v2") and day.year < 2026)):
                    continue
                rows[day] = v.astype(float)
    if not rows:
        return None
    ds = sorted(rows)
    return sm.Daily(ds, codes, np.stack([rows[d] for d in ds]))


def singapore(product_folder: str) -> dict[date, float]:
    out = {}
    for p in sorted((DER / product_folder).glob("singapore_*.json")):
        out.update({date.fromisoformat(d): float(v) if v is not None else math.nan for d, v in c.read_json(p).items()})
    return out


def cell_daily(product_folder: str, offset: int) -> tuple[sm.Daily | None, np.ndarray, np.ndarray]:
    rows, lat, lon = {}, None, None
    for p in sorted((DER / product_folder).glob(f"cells_off{offset}_*.npz")):
        z = np.load(p)
        lat, lon = z["lat"], z["lon"]
        for d, v in zip(z["days"], z["values"]):
            rows[date.fromisoformat(str(d))] = v.astype(float).ravel()
    if not rows:
        return None, lat, lon
    ds = sorted(rows)
    return sm.Daily(ds, list(range(len(lat) * len(lon))), np.stack([rows[d] for d in ds])), lat, lon


def nea_tables() -> tuple[dict, dict]:
    raw = c.RAW / "nea"
    pm = gr.merge_hourly(gr.hourly_from_csv(raw / "historical_1hr_pm25.csv", "1hr_pm25"),
                         gr.hourly_from_v1(raw / "v1_pm25_2026-10", "pm25_one_hourly"))
    psi = gr.merge_hourly(gr.hourly_from_csv(raw / "historical_24hr_psi.csv", "24hr_psi"),
                          gr.hourly_from_v1(raw / "v1_psi_2026-10", "psi_twenty_four_hourly"))
    return gr.nea_daily(pm), psi


def aeronet() -> dict:
    return {s: gr.aeronet_daily(c.RAW / "aeronet" / f"{s}_L15_daily_v3.txt") for s in c.AERONET_SITES}


def population_2026() -> dict:
    """WorldPop 2026 regency bands, rescaled to BPS within each regency when G-4 says so."""
    z = np.load(DER / "worldpop" / "regency_bands_2026.npz")
    codes = [str(x) for x in z["codes"]]
    bands = {b: z[b].astype(float) for b in z.files if b.startswith("t_")}
    scale = state().get("g4_scale") or {}
    s = np.array([scale.get(cd, 1.0) for cd in codes])
    return {"codes": codes, "bands": {b: v * s for b, v in bands.items()},
            "total": sum(bands.values()) * s, "unscaled_total": sum(bands.values())}


def bps_tables() -> dict:
    def table(var, year):
        j = c.read_json(c.RAW / "bps" / f"var{var}_{year}.json")
        dc = j["datacontent"]
        tur = j.get("turvar") or [{"val": 0}]
        out = {}
        for vv in j["vervar"]:
            for tv in tur:
                key = f"{vv['val']}{var}{tv['val']}{j['tahun'][0]['val']}0"
                if key in dc:
                    out[(str(vv["val"]), str(tv.get("label", "")))] = float(str(dc[key]).replace(",", ""))
        return out
    cdr = {code[:2]: v for (code, _), v in table(2809, 2025).items() if code.endswith("00") and code != "9999"}
    pop = table(2790, 2026)
    reg_pop = {code: v for (code, lab), v in pop.items() if lab == "TOTAL" and not code.endswith("00")}
    prov_pop = {code[:2]: v for (code, lab), v in pop.items() if lab == "TOTAL" and code.endswith("00")
                and code != "9999"}
    return {"cdr": cdr, "regency_population": reg_pop, "province_population": prov_pop}


def quiet() -> dict:
    q = c.read_json(c.CHECKS / "quiet-years.json")
    if not q:
        raise SystemExit("data/checks/quiet-years.json is missing: the VM's step 2 writes it first")
    return {p: v["years"] for p, v in q["products"].items()}


def coverage_share(f: sm.Daily | None, year: int) -> float:
    return sm.coverage(f, year) if f is not None and year in f.years() else 0.0


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Steps
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def step1() -> None:
    q = quiet()
    save_state(step=1, quiet=q)
    c.log(f"step 1: quiet years read for {sorted(q)}")


def step2() -> None:
    q = quiet()
    nea_d, psi = nea_tables()
    g1n = g.g1_nea(nea_d)
    g1a = g.g1_aeronet(aeronet())
    c.record("G-1", "Ground complete", "NEA >= 80% valid window days; AERONET >= 30 daily values",
             "see seasons", nea=g1n, aeronet=g1a,
             note="AERONET-based results wait for the owner's note to the site PIs")
    g2 = {}
    for p in ("MERRA-2", "CAMS-F", "CAMS-R", "GEOS-CF"):
        seasons = {}
        for y in SEASONS_OF[p]:
            folder = FOLDERS[p][-1] if (p == "GEOS-CF" and y == 2026) else FOLDERS[p][0]
            seasons[y] = {d: v for d, v in singapore(folder).items() if d.year == y}
        g2[p] = g.g2(seasons, nea_d, g1n)
    c.record("G-2", "Each product follows Singapore at all", "rho >= 0.4 per product and season", "see products",
             products=g2)
    # G-3
    off = c.pending("cell day offset")
    s_cf, s_m2 = {}, {}
    for prod, store in (("CAMS-F", s_cf), ("MERRA-2", s_m2)):
        f, lat, lon = cell_daily(prod, off)
        if f is None:
            continue
        dlat, dlon = abs(lat[1] - lat[0]), abs(lon[1] - lon[0])
        la2, lo2 = np.meshgrid(lat, lon, indexing="ij")
        area = g.cell_areas_km2(la2.ravel(), dlat, dlon)
        inbox = ((la2.ravel() >= c.BOX["lat0"]) & (la2.ravel() <= c.BOX["lat1"]) & (lo2.ravel() >= c.BOX["lon0"]) &
                 (lo2.ravel() <= c.BOX["lon1"]))
        for y in (2015, 2019, 2023, 2026):
            if y in f.years() and len(q[prod]) >= c.QUIET_MIN:
                store[y] = g.box_total(sm.excess(f, q[prod], y), area, inbox, y)
    g3c = g.g3_camsf(s_cf, s_m2)
    v1, v2 = regency_daily_version("GEOS-CF_v1"), regency_daily_version("GEOS-CF_v2")
    g3g = {"status": "undecidable", "treated_as": "not comparable", "why": "no overlap"}
    if v1 is not None and v2 is not None:
        both = sorted(set(v1.dates) & set(v2.dates))
        ex = np.concatenate([sm.excess(v1, q["GEOS-CF v1"], y, days=[d for d in both if d.year == y])["e"]
                             for y in sorted({d.year for d in both})]) if both else np.array([])
        g3g = g.g3_geoscf(v1.get(both), v2.get(both), ex)
    c.record("G-3", "Version seams", "CAMS-F: 2026 ratio in range or within 25% of the gm; GEOS-CF: 1 +- 0.15, rho >= 0.9",
             "see products", products={"CAMS-F": g3c, "GEOS-CF": g3g}, cell_day_offset=off)
    # G-4
    z = np.load(DER / "worldpop" / "regency_bands_2026.npz")
    codes = [str(x) for x in z["codes"]]
    wp = dict(zip(codes, sum(z[b].astype(float) for b in z.files if b.startswith("t_"))))
    g4 = g.g4(wp, bps_tables()["regency_population"])
    c.record("G-4", "Population", "WorldPop within +-10% of BPS in >= 90% of regencies", g4["status"],
             **{k2: v for k2, v in g4.items() if k2 not in ("scale", "status")})
    # G-5 (pass or fail only)
    verd = c.read_json(c.UNREAD / "skdr" / "g5_verdicts.json", {})
    c.record("G-5", "SKDR extraction", "province values add up to the national total within 1%", "see reports",
             verdicts=verd)
    # G-7
    g7 = reg.g7(reg.load(), reg.province_regencies())
    c.record("G-7", "School-order register", ">= 80% of regencies with closed dates for >= 80% of orders, >= 10",
             g7["status"], **{k2: v for k2, v in g7.items() if k2 != "status"})
    save_state(step=2, g1=g1n, g2=g2, g3={"CAMS-F": g3c, "GEOS-CF": g3g}, g4=g4["status"], g4_scale=g4["scale"],
               g7=g7)


def regency_daily_version(folder: str) -> sm.Daily | None:
    rows, codes = {}, None
    for p in sorted((DER / folder).glob("regency_*.npz")):
        z = np.load(p)
        codes = [str(x) for x in z["codes"]]
        for d, v in zip(z["days"], z["values"]):
            rows[date.fromisoformat(str(d))] = v.astype(float)
    if not rows:
        return None
    ds = sorted(rows)
    return sm.Daily(ds, codes, np.stack([rows[d] for d in ds]))


def eligibility() -> dict:
    """Per product and season: eligible (coverage, G-2); smoke excess; eligible for 2026 with an excess."""
    st, q = state(), quiet()
    out = {}
    for p in ("MERRA-2", "CAMS-F", "GEOS-CF", "CAMS-R"):
        f = regency_daily(p)
        qok = len(q[QUIET_KEY[p]]) >= c.QUIET_MIN
        el = {y: k.eligible_season(coverage_share(f, y), st["g2"][p]["seasons"].get(y, {}).get("status"))
              for y in SEASONS_OF[p]}
        out[p] = {"eligible": el, "quiet_ok": qok,
                  "excess_2026": k.has_smoke_excess(p, 2026, qok, st["g3"]) and el.get(2026, False)}
    return out


def step3() -> None:
    st = state()
    nea_d, _ = nea_tables()
    q61 = {}
    for p in ("MERRA-2", "CAMS-F", "CAMS-R", "GEOS-CF"):
        q61[p] = {}
        for y, v in st["g2"][p]["seasons"].items():
            y = int(y)
            q61[p][y] = k.q6_1(v["rho"], v["nea_days_above_37_5"], st["g1"][y]["status"] == "complete")
    el = eligibility()
    cand = {p: q61[p][2026]["rho"] for p in ("MERRA-2", "CAMS-F", "GEOS-CF")
            if el[p]["excess_2026"] and q61[p].get(2026, {}).get("status") != "undecidable"}
    cp = k.central_product(cand)
    c.record("Q6-1", "Models follow day-to-day smoke at the clean site", "rho >= 0.6 follows; < 0.4 does not",
             "see products", products=q61, central_product=cp, eligibility=el)
    save_state(step=3, q61={p: {y: v["status"] for y, v in d.items()} for p, d in q61.items()},
               central=cp["product"], eligibility=el)


def week_days_from_reports() -> dict[int, dict[int, list[date]]]:
    """Each year's data weeks with the dates the SKDR reports state (the epi calendar where no report states them)."""
    out = {y: {w: c.epi_week_days(y, w) for w in range(1, 53)} for y in (c.BASELINE_YEAR, 2026)}
    for rec in c.read_json(DER / "skdr_weeks.json", {}).values():
        dw = rec.get("data_week")
        if dw:
            a = date.fromisoformat(dw["start"]) if isinstance(dw["start"], str) else dw["start"]
            out[rec["year"]][dw["week"]] = c.days(a, a + timedelta(6))
    return out


def availability(field: str = "ispa") -> dict[int, set]:
    have = {c.BASELINE_YEAR: set(), 2026: set()}
    for rec in c.read_json(DER / "skdr_weeks.json", {}).values():
        at = placed(rec, field)
        if at and at[0] in have and rec["readable"].get(field):
            have[at[0]].add(at[1])
    return have


def placed(rec: dict, field: str) -> tuple[int, int] | None:
    """(year, n) where a table belongs: n - 1 is the data week its own chart prints, never the report's label
    (Amendment 5: 2025's M37 holds week 37, and 2026's M1 the last week of 2025). A chart without a week is not used."""
    w = (rec.get("weeks") or {}).get(field)
    return (w["year"], w["week"] + 1) if w else None


def province_flags(p: str, q: list[int]) -> dict:
    """Province series of a product (2026 population weights), its medians, and the smoke-driven days above 55."""
    f = regency_daily(p, extra=(f"{p}_pre",))
    pop = population_2026()
    groups: dict = {}
    for code in f.units:
        groups.setdefault(code[:2], []).append(code)
    ps = sm.weighted_series(f, groups, dict(zip(pop["codes"], pop["total"])))
    out = {}
    for y in (c.BASELINE_YEAR, 2026):
        ex = sm.excess(ps, q, y, days=[d for d in ps.dates if d.year == y])
        sd = sm.smoke_driven(ex["x"], ex["med"], c.T_DECIDE)
        plain = sm.plain_above(ex["x"], c.T_DECIDE)
        out[y] = {prov: {"sd": {d for d, flag in zip(ex["days"], sd[:, j]) if flag},
                         "plain": {d for d, flag in zip(ex["days"], plain[:, j]) if flag}}
                  for j, prov in enumerate(ps.units)}
    return out


def step4() -> None:
    """Smoke weeks, pre-season tests and placebo lists, written to file before any SKDR count is read."""
    st, q = state(), quiet()
    cp = st.get("central")
    wd = week_days_from_reports()
    weeks26 = c.season_weeks(2026, wd[2026])
    all_provs = [r["bps_prov_code"] for r in c.provinces()]
    sw_by_product, flags_cp = {}, None
    for p in ("MERRA-2", "CAMS-F", "GEOS-CF"):
        if not st["eligibility"][p]["excess_2026"]:
            continue
        fl = province_flags(p, q[QUIET_KEY[p]])
        sw_by_product[p] = {prov: h.smoke_weeks(fl[2026][prov]["sd"], wd[2026], weeks26) for prov in all_provs
                            if prov in fl[2026]}
        if p == cp:
            flags_cp = fl
    placebos = h.placebo_provinces(all_provs, sw_by_product)
    have = availability("ispa")
    inputs = {"central_product": cp, "season_weeks_2026": weeks26, "placebo_provinces": placebos,
              "smoke_weeks": sw_by_product, "provinces": {}, "written_utc": c.utc_now(),
              "note": "written before any SKDR count is read (spec 'The order matters')"}
    if cp is None:
        c.write_json(HEALTH_INPUTS, {**inputs, "why": "no central product"})
        return
    for p in c.kemenkes_seven():
        sw = sw_by_product[cp].get(p, [])
        win = h.smoke_window(sw)
        rec = {"smoke_weeks": sw, "window": win}
        if win:
            ew = g.edge_window(win[0], win[1], have)
            rec["edge"] = ew
            if ew["ok"]:
                wdays25 = [d for w in range(ew["a"], ew["b"] + 1) for d in wd[c.BASELINE_YEAR][w]]
                rec["smoke_driven_2025_in_window"] = any(d in flags_cp[c.BASELINE_YEAR][p]["sd"] for d in wdays25)
                rec["placebos"] = h.placebos_for(wdays25, placebos, {qq: flags_cp[c.BASELINE_YEAR][qq]["sd"]
                                                                     for qq in placebos})
        rec["pre_season_smoky"] = h.pre_season_smoky({y: flags_cp[y][p]["plain"] for y in (c.BASELINE_YEAR, 2026)},
                                                      wd)
        inputs["provinces"][p] = rec
    c.write_json(HEALTH_INPUTS, inputs)
    c.log("step 4: smoke weeks, pre-season tests and placebo lists written")


def step5() -> None:
    hi = c.read_json(HEALTH_INPUTS)
    if not hi:
        raise SystemExit("step 4's file is missing")
    have = availability("ispa")
    out = {}
    for p, rec in hi["provinces"].items():
        if not rec.get("window"):
            out[p] = {"enters_q31_q32": False, "why": "no smoke week in 2026"}
            continue
        out[p] = g.g6(rec["window"][0], rec["window"][1], have, rec.get("smoke_driven_2025_in_window", True))
    c.record("G-6", "A baseline exists", "(a) reports exist, (b) 80% of weeks formable, (c) no 2025 smoke-driven day",
             "see provinces", provinces=out, inputs=[{"file": c.rel(HEALTH_INPUTS)}])
    save_state(step=5, g6=out)


def skdr_counts(field: str) -> dict:
    """The SKDR year-to-date tables (opened only after step 4's file exists)."""
    if not HEALTH_INPUTS.exists() or state().get("step", 0) < 5:
        raise SystemExit("refused: SKDR counts are opened only after the smoke weeks, pre-season tests and placebo "
                         "lists are written (step 4) and G-6 is scored (step 5)")
    ytd = {c.BASELINE_YEAR: {}, 2026: {}}
    own = set()                                     # filled by the report whose label fits its week: no other replaces it
    for p in sorted((c.UNREAD / "skdr").glob("*-M*.json")):
        rec = c.read_json(p)
        t, at = rec["tables"].get(field), placed(rec, field)
        if t and at and at[0] in ytd and rec["verdicts"].get(field, "").startswith("pass"):
            y, n = at
            if (y, n) in own:
                continue
            ytd[y][n] = t["provinces"]
            if rec["report"] == f"{y}-M{n:02d}":
                own.add((y, n))
    return ytd


def step6() -> None:
    """The questions, each recorded; the death grid; the measures. (Implemented check by check below.)"""
    st = state()
    if st.get("step", 0) < 5:
        raise SystemExit("steps 1-5 first")
    hi = c.read_json(HEALTH_INPUTS)
    g6 = st["g6"]
    provs = {}
    for p, rec in hi["provinces"].items():
        gg = g6.get(p, {})
        if gg.get("enters_q31_q32"):
            provs[p] = {"a": gg["edge"]["a"], "b": gg["edge"]["b"], "smoky": rec["pre_season_smoky"],
                        "placebos": rec["placebos"]}
    ispa = skdr_counts("ispa")
    r31 = h.province_ratios(ispa, provs)
    q31 = h.q3_1(r31)
    controls = {}
    for fld in ("diare_akut", "ghpr"):
        cnt = skdr_counts(fld)
        controls[fld] = h.q3_2_control(h.province_ratios(cnt, provs, min_expected=c.Q32["min_expected"]),
                                       readable=bool(cnt[2026]) and bool(cnt[c.BASELINE_YEAR]))
    eff = h.q3_2_effect(q31["status"], controls["diare_akut"], controls["ghpr"])
    c.record("Q3-1", "Extra ISPA in smoke weeks", "ratio_p > P95_p in >= 4 provinces", q31["status"], detail=q31,
             final_after_q3_2=eff["q3_1_final"])
    c.record("Q3-2", "Control illnesses", "rose / quiet in >= 4 provinces", "see controls", controls=controls,
             effect=eff)
    save_state(step=6, q3_1_final=eff["q3_1_final"])
    import hh_score_questions as sq
    sq.run(state())
    c.log("step 6: questions, deaths and measures recorded")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["step1", "step2", "step3", "step4", "step5", "step6", "all"])
    a = ap.parse_args()
    c.setup_log(f"score_{a.step}")
    steps = [step1, step2, step3, step4, step5, step6]
    todo = steps if a.step == "all" else [steps[int(a.step[-1]) - 1]]
    for s in todo:
        s()
    return c.OK


if __name__ == "__main__":
    c.main_guard(main)
