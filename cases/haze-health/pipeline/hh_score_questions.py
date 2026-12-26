"""Step 6 of the order of scoring: the questions, the death grid and the measures (called by hh_score.py step6).

Each block prepares its inputs from data/derived/ (and, for the health checks, data/unread/ once steps 4 and 5 are
done), calls the tested function and writes the record. A pending point (hh_common.PENDING) stops the block that
needs it; an input no operations list collects leaves its check waiting for an amendment.
"""
from __future__ import annotations

import math
from datetime import date, timedelta

import numpy as np

import hh_checks as k
import hh_common as c
import hh_deaths as dt
import hh_gates as g
import hh_ground as gr
import hh_health as h
import hh_measures as ms
import hh_register as reg
import hh_score as S
import hh_smoke as sm

PM = ("MERRA-2", "CAMS-F", "GEOS-CF")


def _align(values_by_code: dict, units: list[str]) -> np.ndarray:
    return np.array([values_by_code.get(u, 0.0) for u in units], dtype=float)


def _pop_by_code(pop: dict, band: str | None = None) -> dict:
    v = pop["total"] if band is None else pop["bands"][band]
    return dict(zip(pop["codes"], v))


def _season_pop(year: int) -> dict:
    z = np.load(c.DERIVED / "worldpop" / f"regency_bands_{year}.npz")
    codes = [str(x) for x in z["codes"]]
    return dict(zip(codes, sum(z[b].astype(float) for b in z.files if b.startswith("t_"))))


def tropomi_sites() -> tuple[dict, dict]:
    """TROPOMI's daily CO: ({site: {day: value}}, what Amendment 4 did). A year named in c.Q63["processor_only"] is
    rebuilt from its orbit records with that processor's files alone: a day's value is the mean of those orbits, and a
    day without one has no value. Without the orbit records of such a year the scoring stops: its daily means mix
    processors. Every other year keeps the pull's daily means."""
    from hh_vm_sources import processor_version
    folder = c.DERIVED / "TROPOMI"
    sites: dict = {}
    did: dict = {}
    for p in sorted(folder.glob("sites_*.json")):
        label = p.stem[len("sites_"):]
        want = c.Q63["processor_only"].get(int(label[:4]))
        daily = c.read_json(p)
        if want:
            orbits = c.read_json(folder / f"orbits_{label}.json", None)
            if orbits is None:
                raise RuntimeError(f"TROPOMI {label}: no orbit record, so Amendment 4 cannot be applied")
            pulled, daily = daily, {s: {} for s in daily}
            for d, by_site in orbits.items():
                for s, recs in by_site.items():
                    vals = [v for name, v in recs if processor_version(name) == want]
                    if vals:
                        daily[s][d] = float(np.mean(vals))
            y = did.setdefault(label[:4], {"processor": want, "days_kept": {}, "days_lost": {}})
            for s in daily:
                y["days_kept"][s] = y["days_kept"].get(s, 0) + len(daily[s])
                y["days_lost"][s] = y["days_lost"].get(s, 0) + len(set(pulled[s]) - set(daily[s]))
        for s, dd in daily.items():
            sites.setdefault(s, {}).update({date.fromisoformat(d): v for d, v in dd.items()})
    return sites, did


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q1, Q2 and M-1..M-3
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def exposure(st: dict, q: dict, pop: dict) -> dict:
    el = st["eligibility"]
    tables, out = {}, {"R": {Y: {} for Y in c.COMPARED}, "fire_R": {Y: {} for Y in c.COMPARED}, "reported": {}}
    fire = set(c.fire_provinces())
    for p in PM:
        f = S.regency_daily(p)
        if f is None:
            continue
        qq = q[S.QUIET_KEY[p]]
        pop26 = _align(_pop_by_code(pop), f.units)
        isfire = np.array([u[:2] in fire for u in f.units])
        tables[p] = {"f": f, "quiet": qq}
        ex = {y: sm.excess(f, qq, y) for y in c.SEASONS if y in f.years() and len(qq) >= c.QUIET_MIN}
        tables[p]["ex"] = ex
        for Y in c.COMPARED:
            if not k.eligible_pair(p, 2026, Y, el[p]["eligible"], el[p]["quiet_ok"], st["g3"]):
                continue
            sd26 = sm.smoke_driven(ex[2026]["x"], ex[2026]["med"], c.T_DECIDE)
            sdY = sm.smoke_driven(ex[Y]["x"], ex[Y]["med"], c.T_DECIDE)
            out["R"][Y][p] = k.ratio(sm.person_days(sd26, pop26, ex[2026]["days"], 2026),
                                     sm.person_days(sdY, pop26, ex[Y]["days"], Y))
            out["fire_R"][Y][p] = k.ratio(sm.person_days(sd26[:, isfire], pop26[isfire], ex[2026]["days"], 2026),
                                          sm.person_days(sdY[:, isfire], pop26[isfire], ex[Y]["days"], Y))
            own = _align(_season_pop(Y), f.units)
            out["reported"].setdefault(p, {})[Y] = {
                "smoke_driven_55_own_population": sm.person_days(sdY, own, ex[Y]["days"], Y),
                "plain_55": sm.person_days(sm.plain_above(ex[Y]["x"], c.T_DECIDE), pop26, ex[Y]["days"], Y),
                "smoke_driven_15": sm.person_days(sm.smoke_driven(ex[Y]["x"], ex[Y]["med"], c.T_WHO), pop26,
                                                  ex[Y]["days"], Y), "population_label": "WorldPop"}
    for i, Y in enumerate(c.COMPARED):
        r = k.q1(out["R"][Y])
        c.record(f"Q1-{i + 1}", f"2026 against {Y}", "national R > 1.10 (< 0.90) in every eligible product",
                 r["status"], detail=r, fire_provinces_R=out["fire_R"][Y], reported=out["reported"])
    # Q2-1, Q2-2: products eligible for 2026 with a smoke excess
    lists, shares = {}, {}
    tie = c.pending("Q2-1 ties")
    for p, t in tables.items():
        if not el[p]["excess_2026"]:
            continue
        ex = t["ex"][2026]
        pop26 = _align(_pop_by_code(pop), t["f"].units)
        sd = sm.smoke_driven(ex["x"], ex["med"], c.T_DECIDE)
        ndays = sm.flagged_days(sd, ex["days"], 2026).astype(float)
        pd = ndays * pop26
        valid = pop26 > 0
        pdv = {u: v for u, v, ok in zip(t["f"].units, pd, valid) if ok}
        dv = {u: v for u, v, ok in zip(t["f"].units, ndays, valid) if ok}
        lists[p] = (k.top10(pdv, dv, tie), k.top10(dv, pdv, tie))
        u5 = _align(_pop_by_code(pop, "t_00"), t["f"].units) + _align(_pop_by_code(pop, "t_01"), t["f"].units)
        shares[p] = ((ndays * u5).sum() / pd.sum() if pd.sum() else math.nan, u5.sum() / pop26.sum())
    r21, r22 = k.q2_1(lists), k.q2_2(shares)
    c.record("Q2-1", "Regencies with the most smoke-driven person-days, only if stable", "7 of 10 shared",
             r21["status"], detail=r21, central_product=st.get("central"))
    c.record("Q2-2", "Are small children over-represented among the exposed?", "+-1 point in every product",
             r22["status"], detail=r22)
    return tables


def measures_exposure(tables: dict, pop: dict) -> None:
    out = {}
    for p, t in tables.items():
        groups = {}
        for i, u in enumerate(t["f"].units):
            groups.setdefault(u[:2], []).append(i)
        groups["Indonesia"] = list(range(len(t["f"].units)))
        pop26 = _align(_pop_by_code(pop), t["f"].units)
        for y, ex in t["ex"].items():
            m1 = ms.m1(ex, pop26, y, groups)
            out.setdefault(p, {})[y] = {"M-1": m1["by_group"], "M-3": {k2: v.tolist() for k2, v in ms.m3(ex, y).items()}}
    c.record("M-1", "Plain person-days above 55; smoke-driven above 15", "measured", "measured", by_product=out,
             note="15 is never counted as plain days; each product named; shown as the range across products")


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q3-3, Q4-1 (weekly smoke and counts)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def weekly_s(f_prov: sm.Daily, quiet: list[int], year: int, weeks: list[int], week_days: dict, prov: str,
             leave_out=None) -> dict[int, float]:
    days = sorted({d for w in weeks for d in week_days[w]})
    ex = sm.excess(f_prov, quiet, year, days=days, leave_out=leave_out)
    j = f_prov.units.index(prov)
    pos = {d: max(0.0, v) for d, v in zip(ex["days"], ex["e"][:, j]) if math.isfinite(v)}
    out = {}
    for w in weeks:
        vals = [pos[d] for d in week_days[w] if d in pos]
        out[w] = float(np.mean(vals)) if vals else math.nan
    return out


def health_weekly(st: dict, q: dict, pop: dict, r31: dict, final: str) -> None:
    hi = c.read_json(S.HEALTH_INPUTS)
    cp = st.get("central")
    g6 = st["g6"]
    provs = [p for p in r31 if not r31[p]["left_out"] and g6.get(p, {}).get("enters_q33_q41")]
    if cp is None:
        c.record("Q3-3", "Is the extra what the literature predicts?", "M/P 0.5-2", "not run", why="no central product")
        c.record("Q4-1", "How fast recorded ISPA follows the smoke", "largest rho at lag 0-1", "undecidable",
                 why="no central product")
        return
    f = S.regency_daily(cp)
    groups = {}
    for u in f.units:
        groups.setdefault(u[:2], []).append(u)
    fp = sm.weighted_series(f, groups, _pop_by_code(pop))
    qq = q[S.QUIET_KEY[cp]]
    wd = S.week_days_from_reports()
    ispa = S.skdr_counts("ispa")
    weeks = {p: list(range(g6[p]["edge"]["a"], g6[p]["edge"]["b"] + 1)) for p in provs}
    s26 = {p: weekly_s(fp, qq, 2026, weeks[p], wd[2026], p) for p in provs}
    e25 = {p: {w: h.week_count(ispa, c.BASELINE_YEAR, p, w) for w in weeks[p]} for p in provs}
    floor = {}
    for yq in qq:
        others = [y for y in qq if y != yq]
        wdq = {w: c.epi_week_days(yq, w) for w in range(1, 53)}
        floor[yq] = {p: weekly_s(fp, others, yq, weeks[p], wdq, p) for p in provs}
    r33 = h.q3_3(final, r31, provs, e25, s26, floor, weeks)
    c.record("Q3-3", "Is the extra what the literature predicts?", "M/P from 0.5 to 2", r33["status"], detail=r33,
             band="1.3% (Aguilera 2021) to 30% per 10 ug/m3", central_product=cp)
    season = c.season_weeks(2026, wd[2026])
    x = {p: {w: h.week_count(ispa, 2026, p, w) - h.week_count(ispa, c.BASELINE_YEAR, p, w) * r31[p]["R_used"]
             for w in season} for p in provs}
    s_all = {p: weekly_s(fp, qq, 2026, sorted(set(season) | {w - L for w in season for L in range(4)}), wd[2026], p)
             for p in provs}
    smoke = {p: [w for w in hi["smoke_weeks"][cp].get(p, []) if w in season] for p in provs}
    r41 = h.q4_1(x, s_all, provs, season, smoke, c.rng("Q4-1"))
    c.record("Q4-1", "How fast recorded ISPA follows the smoke", "largest positive rho at lag 0-1, interval above 0",
             r41["status"], detail=r41, note="late reports push effects toward longer lags")


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q4-2, Q5
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def singapore_clinics() -> None:
    hol = c.read_json(c.INPUTS / "sg_public_holidays" / "holidays.json")
    if not hol:
        S.waiting("Q4-2", "The Singapore clean test", "Singapore's public holidays (MOM) are in no operations list")
        return
    holidays = {date.fromisoformat(d) for d in hol["days"]}
    _, psi = S.nea_tables()
    haze_days = gr.psi_haze_days(psi)
    poly = gr.polyclinic(c.RAW / "sg_polyclinic" / "average_daily_polyclinic_attendances.csv")
    first = c.epi_week_of(c.Q42["first_day"])
    rows, left_out = [], []
    for (y, w), v in sorted(poly.items()):
        if (y, w) < first or y > c.Q42["last_free_year"]:
            continue
        if not all(ill in v for ill in c.Q42["illnesses"]):        # Amendment 2, item 5: a week with a missing row
            left_out.append(f"{y}-W{w:02d}")
            continue
        haze = any(d in haze_days for d in c.epi_week_days(y, w))
        rows.append({"year": y, "week": w, "holidays": gr.holidays_mon_sat(holidays, y, w), "flu": None,
                     "h2015": int(haze and y == 2015), "c": int(haze and y == 2019), **v})
    r = h.q4_2(rows, c.rng("Q4-2"))
    r["haze_weeks"] = {y: sorted(rr["week"] for rr in rows if rr["year"] == y and (rr["h2015"] or rr["c"]
                                                                                   or any(d in haze_days for d in c.epi_week_days(y, rr["week"]))))
                       for y in sorted({rr["year"] for rr in rows})}
    r["weeks_left_out_missing_row"] = left_out
    c.record("Q4-2", "The Singapore clean test", "c_URTI > 0, above diarrhoea, chickenpox interval includes 0",
             r["status"], detail=r, cda="the CDA's 2023-2026 bulletins are not used until it permits in writing",
             attribution=c.LICENCE_SG.format(name="Average Daily Polyclinic Attendances for Selected Diseases",
                                             date="(see manifest)"))


def children() -> None:
    c.record("Q5-1", "Children's extra ISPA against everyone's", "interval of the ratio above 1",
             h.q5_1({}, {}, {}, {}, c.rng("Q5-1"))["status"], why="Kemenkes's age-split counts were not received")
    if not (c.INPUTS / "health_profiles" / "pneumonia_u5.json").exists():
        S.waiting("Q5-2", "Yearly under-five pneumonia in smoke years",
                  "Kemenkes's yearly health profiles are in no operations list")


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q6-2..Q6-5
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def _sg_season(model: dict, nea: dict, y: int) -> dict:
    ds = [d for d in c.window_days(y) if (nea.get(d) or {}).get("valid") and math.isfinite(model.get(d, math.nan))]
    gv = [nea[d]["pm25"] for d in ds]
    return {"model": [model[d] for d in ds], "ground": gv, "smoke": [v > c.Q62["sg_smoke"] for v in gv]}


def satellites(st: dict, q: dict) -> dict:
    nea, _ = S.nea_tables()
    out62, out65 = {}, {}
    pky = None
    rule = c.pending("PKY network PM2.5")
    pky = gr.pky_network(c.RAW / "pky2019" / "Purple_air_data_Palangkaraya2019.csv", rule)
    for p, folder, seasons in (("MERRA-2", "MERRA-2", (2015, 2019, 2023, 2026)), ("GEOS-CF v1", "GEOS-CF_v1",
                                (2019, 2023)), ("CAMS-F", "CAMS-F", (2015, 2019, 2023, 2026))):
        sg = S.singapore(folder)
        ss = {y: _sg_season(sg, nea, y) for y in seasons}
        per = {y: k.q6_2([ss[y]], c.rng("Q6-2")) for y in seasons}
        pooled = k.q6_2(list(ss.values()), c.rng("Q6-2"))
        rec = {"seasons": per, "pooled": pooled}
        f = S.regency_daily_version(folder) if folder != "CAMS-F" else S.regency_daily("CAMS-F")
        pk_all = pk_wo = None
        if f is not None and c.PALANGKA_RAYA in f.units:
            col = dict(zip(f.dates, f.col(c.PALANGKA_RAYA)))
            ds = [d for d in sorted(pky) if c.in_window(d) and math.isfinite(col.get(d, math.nan))]
            mk = lambda keep: [{"model": [col[d] for d in ds if keep(d)], "ground": [pky[d]["pm25"] for d in ds
                                if keep(d)], "smoke": [pky[d]["pm25"] > c.Q62["pky_smoke"] for d in ds if keep(d)]}]
            pk_all = mk(lambda d: True)
            pk_wo = mk(lambda d: pky[d]["max_sensor_hour"] <= c.Q62["sensor_cap"])
            if p != "CAMS-F":
                rec["palangka_raya_2019"] = k.q6_2_pky(pk_all, pk_wo, c.rng("Q6-2"))
            else:
                rec["palangka_raya_2019"] = {"status": "quoted, not tested", "published": "CAMS-F 66% low on days "
                                             "above 100 and 45% low on other days (Grosvenor et al. 2024)"}
        out62[p] = rec
        out65[p] = k.q6_5(pooled["status"], list(ss.values()), pk_all or [], pk_wo or []) if pk_all else \
            {"status": "undecidable", "why": "no Palangka Raya series"}
    c.record("Q6-2", "Models read the bad days right, near and far", "median model/ground interval vs 0.8-1.25",
             "see products", products=out62)
    c.record("Q6-5", "A correction made far from the fires holds near them", "corrected median 0.7-1.3",
             "see products", products=out65, note="CAMS-F partly blind (its uncorrected ratio there is published)")
    # Q6-3 TROPOMI
    tro = {}
    sites, one_processor = tropomi_sites()
    if sites:
        ds = sorted(set(d for v in sites.values() for d in v))
        f = sm.Daily(ds, list(sites), np.array([[sites[s].get(d, np.nan) for s in sites] for d in ds]))
        qq = q["TROPOMI"]
        for s, y in (("Singapore", 2019), ("Singapore", 2023), ("Singapore", 2026), ("Palangkaraya", 2019)):
            ex = sm.excess(f, qq, y, days=c.window_days(y))
            an = ex["e"][:, f.units.index(s)]
            if s == "Singapore":
                gv = [nea.get(d, {}).get("pm25", math.nan) if nea.get(d, {}).get("valid") else math.nan
                      for d in ex["days"]]
            else:
                gv = [pky.get(d, {}).get("pm25", math.nan) for d in ex["days"]]
            tro[f"{s} {y}"] = k.q6_3(an, gv, s)
    c.record("Q6-3", "Carbon monoxide from space tracks the smoke people breathe", "rho >= 0.5", "see sites",
             sites=tro, one_processor=one_processor)
    # Q6-4 VIIRS Deep Blue
    aer = S.aeronet()
    v4 = {}
    for y in c.SEASONS:
        rec = c.read_json(c.DERIVED / "VIIRS-DB" / f"sites_{y}-07.json", None)
        flags = {}
        for p in sorted((c.DERIVED / "VIIRS-DB").glob(f"sites_{y}-*.json")):
            flags.update({date.fromisoformat(d): v for d, v in c.read_json(p).items()})
        if not flags:
            continue
        for s in c.AERONET_SITES:
            ds = c.window_days(y)
            ov = [bool((flags.get(d) or {}).get(s, {}).get("overpass")) for d in ds]
            va = [bool((flags.get(d) or {}).get(s, {}).get("valid")) for d in ds]
            if s == "Singapore":
                vn = [(nea.get(d) or {}).get("valid") for d in ds]
                sm_ = [bool(vn[i]) and nea[d]["pm25"] > c.Q62["sg_smoke"] for i, d in enumerate(ds)]
                ot = [bool(vn[i]) and not sm_[i] for i in range(len(ds))]
            else:
                a = aer[s]
                sm_ = [math.isfinite(a.get(d, math.nan)) and a[d] > c.Q64["aod_smoke"] for d in ds]
                ot = [math.isfinite(a.get(d, math.nan)) and a[d] <= c.Q64["aod_smoke"] for d in ds]
            v4[f"{s} {y}"] = k.q6_4(ov, va, sm_, ot, c.rng("Q6-4"))
    c.record("Q6-4", "Satellites go blind on the worst days", ">= 1.5 times, difference interval above 0",
             "see sites", sites=v4, note="AERONET's own missing smoke days are reported (it also screens thick smoke)")
    return {"q62": out62, "q65": out65}



# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q7-1 (Crippa 2015) and Q7-2 (Kiely 2015) on CAMS-R's cells
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def _cell_people_2015(ncell: int) -> tuple[dict, dict]:
    """{iso: {band: array over cells}}; Indonesia split into its part outside the six Papua provinces and Papua."""
    import hh_reduce as rd
    out: dict = {}
    z = np.load(c.DERIVED / "worldpop" / "idn_cells_2015_CAMS-R.npz")
    for grp, iso in ((0, "IDN"), (1, "IDN-PAPUA")):
        out[iso] = {}
        for age in rd.WORLDPOP_AGES:
            rows, cols, vals = z[f"t_{age}__rows"], z[f"t_{age}__cols"], z[f"t_{age}__vals"]
            out[iso][f"t_{age}"] = np.bincount(cols[rows == grp], weights=vals[rows == grp], minlength=ncell)
    for f in sorted((c.DERIVED / "worldpop").glob("country_*_2015.npz")):
        iso = f.stem.split("_")[1]
        zz = np.load(f)
        out[iso] = {f"t_{age}": np.bincount(zz[f"CAMS-R__t_{age}__cols"], weights=zz[f"CAMS-R__t_{age}__vals"],
                                            minlength=ncell) for age in rd.WORLDPOP_AGES}
    return out, {iso: sum(b.values()) for iso, b in out.items()}


def crippa_kiely(q: dict) -> None:
    off = c.pending("cell day offset")
    f, lat, lon = S.cell_daily("CAMS-R", off)
    if f is None:
        c.record("Q7-1", "Our short-term pipeline reproduces Crippa 2015", "6,153-17,270", "undecidable",
                 why="no CAMS-R cell fields")
        return
    la2, lo2 = np.meshgrid(lat, lon, indexing="ij")
    dom = ((lo2 >= c.CRIPPA_DOMAIN["lon0"]) & (lo2 <= c.CRIPPA_DOMAIN["lon1"]) & (la2 >= c.CRIPPA_DOMAIN["lat0"]) &
           (la2 <= c.CRIPPA_DOMAIN["lat1"])).ravel()
    bands, tot = _cell_people_2015(len(dom))
    isos = [i for i in bands if i != "IDN-PAPUA" and i not in dt.NO_GHE_TABLE]
    based = [i for i in bands if i not in dt.NO_GHE_TABLE]          # the domain's population keeps every country
    no_table = {i: float(tot[i][dom].sum()) for i in bands if i in dt.NO_GHE_TABLE}
    ghe = dt.read_ghe(c.RAW / "who_ghe2023" / "ghe2023_deaths_bycountry_age_sex_2015.xlsx", isos)
    wpp = dt.read_wpp_single(c.RAW / "wpp2024" / "WPP2024_PopulationBySingleAgeSex_Medium_1950-2023.csv.gz", isos,
                             2015, "PopTotal")
    ghe["IDN-PAPUA"], wpp["IDN-PAPUA"] = ghe["IDN"], wpp["IDN"]
    qq = q["CAMS-R"]
    # Q7-1: A-crippa, NCD deaths of each country (all ages) / WPP's 2015 population, WorldPop 2015 people
    d_ncd = sum(tot[i] * sum(ghe[i][gp]["ncd"] for gp in dt.GHE_GROUPS) / wpp[i].sum() for i in based) / 365.0
    d_ncd = np.where(dom, d_ncd, 0.0)
    pop_dom = float(sum(tot[i][dom].sum() for i in bands))

    def a_crippa(ex, y):
        m = np.array([c.Q71["start"].replace(year=y) <= d <= c.Q71["end"].replace(year=y) for d in ex["days"]])
        return dt.line_a_daily(ex["e"][m], d_ncd, c.Q71["gamma"])

    raw = a_crippa(sm.excess(f, qq, 2015), 2015)
    fl = sm.floor(f, qq, a_crippa)
    net = raw - fl["floor"] if fl["floor"] is not None else math.nan
    r = dt.q7_1(net, pop_dom)
    c.record("Q7-1", "Our short-term pipeline reproduces Crippa 2015", "inside 6,153-17,270", r["status"], detail=r,
             raw=raw, floor=fl, baseline="WHO GHE 2015 NCD deaths of each country (Crippa used WHO GHO 2012)",
             people_without_a_who_table=no_table, licence=c.LICENCE_GHE)
    # Q7-2: B-kiely, GEMM (with the cohort) on NCD + LRI by age, the box without Papua's regencies
    kiely = [i for i in bands if i != "IDN-PAPUA"]
    params = dt.gemm_params()
    d_band = {b: sum(dt.band_rate(ghe[i], wpp[i], dt.GEMM_BANDS[b], "ncd_lri") *
                     dt.worldpop_band_people(bands[i], dt.GEMM_BANDS[b]) for i in kiely if i in based) * dom
              for b in dt.GEMM_BANDS}
    x0 = sm.background(f, qq)

    def b_kiely(ex, y):
        m = np.array([c.Q72["start"].replace(year=y) <= d <= c.Q72["end"].replace(year=y) for d in ex["days"]])
        delta = np.nansum(ex["e"][m], axis=0) / c.DAYS_PER_YEAR
        return dt.line_b_gemm(x0, delta, d_band, params)["deaths"]

    raw2 = b_kiely(sm.excess(f, qq, 2015), 2015)
    fl2 = sm.floor(f, qq, b_kiely)
    net2 = raw2 - fl2["floor"] if fl2["floor"] is not None else math.nan
    r2 = dt.q7_2(net2, float(sum(tot[i][dom].sum() for i in kiely)), float(tot["IDN"][dom].sum()))
    c.record("Q7-2", "Our long-term pipeline reproduces Kiely 2015", "inside 34,672-53,948", r2["status"],
             detail=r2, raw=raw2, floor=fl2, baseline="WHO GHE 2015 NCD + LRI by age (Kiely used GBD 2017)",
             people_without_a_who_table=no_table, licence=c.LICENCE_GHE)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Deaths and Q7
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def deaths(st: dict, q: dict, pop: dict, sat: dict) -> dict:
    ghe = dt.read_ghe(c.RAW / "who_ghe2023" / "ghe2023_deaths_bycountry_age_sex_2023.xlsx", ["IDN"])["IDN"]
    wpp_pop = dt.read_wpp_single(c.RAW / "wpp2024" / "WPP2024_PopulationBySingleAgeSex_Medium_1950-2023.csv.gz",
                                 ["IDN"], 2023, "PopTotal")["IDN"]
    wpp_d26 = dt.read_wpp_single(c.RAW / "wpp2024" / "WPP2024_DeathsBySingleAgeSex_Medium_2024-2100.csv.gz",
                                 ["IDN"], 2026, "DeathTotal")["IDN"]
    bps = S.bps_tables()
    c.pending("province population")
    u18 = c.pending("under-18 people")
    el = st["eligibility"]
    cells, central = {}, None
    for p in PM:
        if not el[p]["excess_2026"]:
            continue
        f = S.regency_daily(p)
        wp = {b: _align(_pop_by_code(pop, b), f.units) for b in dt.WORLDPOP_BANDS}
        reg_prov = [u[:2] for u in f.units]
        bases = {"ghe_bps": dt.baseline_ghe_bps(ghe, wpp_pop, wp, reg_prov, bps["cdr"], bps["province_population"],
                                                c.papua_parent(), u18),
                 "wpp": dt.baseline_wpp(ghe, wpp_d26, wp, u18)}
        q65 = sat["q65"].get(p if p != "GEOS-CF" else "GEOS-CF v1", {})
        corr = k.correction_dimension(q65.get("status", "not run"), q65.get("k"))
        if p == "GEOS-CF":
            corr = [None]                                 # k fitted on v1 never applies to the 2026 v2 field
        for kk in corr:
            for bname, base in bases.items():
                cells[(p, kk, bname)] = dt.lines_for(f, q[S.QUIET_KEY[p]], base, k=kk or 1.0)
        if p == st.get("central"):
            central = (p, corr[0] if q65.get("status") == "the correction holds" else None, "ghe_bps")
    q71 = (c.read_json(c.CHECKS / "Q7-1.json") or {}).get("detail", {})
    grid = dt.grid(cells, central, q71.get("f") if q71.get("status") == "does not" else None)
    if central:                                                     # Q7-3: A-crea on the central cell's field
        area = c.pending("Q7-3 area")
        p0, k0, _ = central
        f0 = S.regency_daily(p0)
        wp0 = {b: _align(_pop_by_code(pop, b), f0.units) for b in dt.WORLDPOP_BANDS}
        base0 = dt.baseline_ghe_bps(ghe, wpp_pop, wp0, [u[:2] for u in f0.units], bps["cdr"],
                                    bps["province_population"], c.papua_parent(), u18)
        inside = np.array([u[:2] in area for u in f0.units])
        dnat = np.where(inside, dt.daily_cause(base0, "natural"), 0.0)
        qq0 = q[S.QUIET_KEY[p0]]

        def a_crea(ex, y):
            return dt.line_a_period(ex, y, c.Q73["start"].replace(year=y), c.Q73["end"].replace(year=y), dnat,
                                    c.Q73["rr10"], None)

        raw3 = a_crea(sm.excess(f0, qq0, 2026, k=k0 or 1.0), 2026)
        fl3 = sm.floor(f0, qq0, a_crea, k=k0 or 1.0)
        r3 = dt.q7_3(raw3 - fl3["floor"] if fl3["floor"] is not None else None, True)
        c.record("Q7-3", "Our August 2026 against CREA's", "850 to 3,400", r3["status"], detail=r3, raw=raw3,
                 floor=fl3, area=area, licence=c.LICENCE_GHE)
    c.record("deaths-grid", "Deaths: the grid", "named grid; (A) and (B) never added", "measured",
             grid={kk: v for kk, v in grid.items()}, cells={"|".join(map(str, kk2)): v["net"] for kk2, v in cells.items()},
             licence=c.LICENCE_GHE)
    if central and cells.get(central, {}).get("net"):
        s = cells[central]["q7_5_shares"]
        r = dt.q7_5(s["A"], s["B"])
        c.record("Q7-5", "How far the estimate leans beyond the studies", "both shares at most 25%", r["status"],
                 detail=r)
    exp = dt.expected_all_cause(ghe, wpp_pop, {b: _align(_pop_by_code(pop, b), pop["codes"])
                                               for b in dt.WORLDPOP_BANDS})
    by_prov = {}
    for cd, v in zip(pop["codes"], exp):
        by_prov[cd[:2]] = by_prov.get(cd[:2], 0.0) + v
    bps_deaths = {p: bps["cdr"][p] * bps["province_population"][p] / 1000 for p in bps["cdr"]
                  if p in bps["province_population"]}
    r74 = dt.q7_4(by_prov, bps_deaths, c.fire_provinces())
    c.record("Q7-4", "Baseline sanity", "within +-15% in 6 of 8 fire provinces", r74["status"], detail=r74,
             bps="var 2809 (Hasil SUPAS 2025); var 2790 (2026) for populations")
    return {"cells": cells, "central": central}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q8-1 and the protection measures
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def schools(st: dict, sat: dict) -> None:
    hol = c.read_json(c.INPUTS / "id_holidays_2026" / "holidays.json")
    if not hol:
        S.waiting("Q8-1", "Did school orders cover the days our model put above the circular's trigger?",
                  "Indonesia's 2026 holidays and collective leave (SKB) are in no operations list")
        return
    cp = st.get("central")
    days = k.school_days(c.Q81["start"], c.Q81["end"], {date.fromisoformat(d) for d in hol["days"]})
    g7 = st["g7"]
    orders = reg.load()
    prov_regs = reg.province_regencies()
    cov = reg.covered_days(orders, prov_regs, c.Q81["start"], c.Q81["end"])
    q65 = sat["q65"].get(cp if cp != "GEOS-CF" else "GEOS-CF v1", {}) if cp else {}
    kk = q65.get("k") if q65.get("status") == "the correction holds" and cp != "GEOS-CF" else None
    x = {}
    if cp:
        f = S.regency_daily(cp)
        for j, u in enumerate(f.units):
            x[u] = {d: v * (kk or 1.0) for d, v in zip(f.dates, f.values[:, j]) if d.year == 2026}
    follows = any(st["q61"].get(p, {}).get(2026) == "follows the smoke" for p in PM
                  if st["eligibility"][p]["eligible"].get(2026))
    pky = sat["q62"].get(cp if cp != "GEOS-CF" else "GEOS-CF v1", {}).get("palangka_raya_2019", {}) if cp else {}
    within = pky.get("status") == "within about a quarter"           # CAMS-F: the published figures read low
    level = within or q65.get("status") == "the correction holds"
    r = k.q8_1(x, cov, g7["qualifying"], days, g7["status"], follows, level)
    c.record("Q8-1", "Did school orders cover the days our model put above the circular's trigger?",
             "(a) >= 2/3 and (b) <= 1/5", r["status"], detail=r, wording="our model is not the stations the circular "
             "uses", orders_before_28_august="reported apart")
    pt2 = {}
    first = reg.first_order_day(orders, prov_regs)
    for rgc in g7["qualifying"]:
        pt2[rgc] = ms.pt2(x.get(rgc, {}), first.get(rgc, []))
    c.record("PT-2", "Timing against our model", "measured", "measured", by_regency=pt2,
             wording="a comparison with our model; never 'ISPU 200'")
    # PT-3: pupils aged 5-14 from BPS's regency tables (var 2790, 2026: 5-9 and 10-14), WorldPop's 5-14 elsewhere
    j = c.read_json(c.RAW / "bps" / "var2790_2026.json")
    dc, yr = j["datacontent"], j["tahun"][0]["val"]
    tv = {t["label"]: t["val"] for t in j["turvar"]}
    pupils = {}
    for vv in j["vervar"]:
        cd = str(vv["val"])
        vals = [dc.get(f"{vv['val']}2790{tv[a]}{yr}0") for a in ("5-9", "10-14")]
        if all(v is not None for v in vals):
            pupils[cd] = sum(float(str(v).replace(",", "")) for v in vals)
    pop = S.population_2026()
    wp514 = dict(zip(pop["codes"], pop["bands"]["t_05"] + pop["bands"]["t_10"]))
    for cd, v in wp514.items():
        pupils.setdefault(cd, v)
    c.record("PT-3", "Pupil-days above the trigger, with and without an order", "measured", "measured",
             detail=ms.pt3(x, cov, pupils, days))



# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# The other measures
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def measures_rest(st: dict, tables: dict, pop: dict, sat: dict) -> None:
    nea, psi = S.nea_tables()
    # M-2: each season's own WorldPop ages
    m2 = {}
    for p, t in tables.items():
        for y, ex in t["ex"].items():
            yy = 2026 if y in (2025, 2026) else y
            z = np.load(c.DERIVED / "worldpop" / f"regency_bands_{yy}.npz")
            codes = [str(x) for x in z["codes"]]
            u5 = dict(zip(codes, z["t_00"] + z["t_01"]))
            o65 = dict(zip(codes, sum(z[f"t_{a}"] for a in ("65", "70", "75", "80", "85", "90"))))
            m2.setdefault(p, {})[y] = ms.m2(ex, _align(u5, t["f"].units), _align(o65, t["f"].units), y)
    c.record("M-2", "Under-fives and over-65s under smoke-driven air", "measured", "measured", by_product=m2)
    # M-4: reach
    m4 = {}
    cents = c.read_json(c.DERIVED / "places" / "regency_centroids.json", {})
    for p, t in tables.items():
        for y, ex in t["ex"].items():
            if y not in c.SEASONS:
                continue
            cl = c.read_json(c.DERIVED / f"fire_clusters_{y}.json")
            clusters = {date.fromisoformat(d): [tuple(x) for x in v] for d, v in cl.items()} if cl else None
            cen = [tuple(cents.get(u, (math.nan, math.nan))) for u in t["f"].units]
            m4.setdefault(p, {})[y] = ms.m4(ex, y, [u[:2] for u in t["f"].units], cen, clusters)
    c.record("M-4", "Reach", "measured", "measured", by_product=m4)
    # M-5: Singapore measured; Malaysia and Brunei from models
    m5 = {}
    try:
        off = c.pending("cell day offset")
        q = S.quiet()
        for p in PM:
            if not st["eligibility"][p]["excess_2026"]:
                continue
            folder = S.FOLDERS[p][-1] if p == "GEOS-CF" else S.FOLDERS[p][0]
            f, lat, lon = S.cell_daily(folder, off)
            if f is None:
                continue
            ex = sm.excess(f, q[S.QUIET_KEY[p]], 2026)
            for iso in ("MYS", "BRN"):
                zf = c.DERIVED / "worldpop" / f"country_{iso}_2026.npz"
                if not zf.exists():
                    continue
                z = np.load(zf)
                key = folder
                people = np.zeros(len(f.units))
                for b in [x for x in z.files if x.startswith(f"{key}__") and x.endswith("__cols")]:
                    people += np.bincount(z[b], weights=z[b.replace("__cols", "__vals")], minlength=len(f.units))
                m5.setdefault(p, {})[iso] = {
                    f"smoke_driven_{t:g}": sm.person_days(sm.smoke_driven(ex["x"], ex["med"], t), people, ex["days"],
                                                          2026) for t in (c.T_DECIDE, c.T_WHO)}
    except c.StopForAmendment:
        m5 = {"waiting": "pending point 'cell day offset'"}
    c.record("M-5", "Across borders", "measured", "measured", singapore_measured=ms.m5_singapore(nea),
             malaysia_brunei_models=m5, label="Malaysia and Brunei from models only, WorldPop 2026 people inside "
                                              "their Natural Earth polygons")
    # M-6: blind days
    m6 = {}
    for prod in ("VIIRS-DB", "OMI"):
        for y in c.SEASONS:
            flags = {}
            for f in sorted((c.DERIVED / prod).glob(f"sites_{y}-*.json")):
                flags.update({date.fromisoformat(d): v for d, v in c.read_json(f).items()})
            if not flags:
                continue
            per = {s: {d: bool((v.get(s) or {}).get("valid") if isinstance(v.get(s), dict) else v.get(s))
                       for d, v in flags.items()} for s in c.AERONET_SITES}
            m6.setdefault(prod, {})[y] = ms.m6(per, y)
    aer = S.aeronet()
    m6["AERONET missing days"] = {s: {y: 123 - gr.aeronet_days_with_value(aer[s], y) for y in c.SEASONS}
                                  for s in aer}
    c.record("M-6", "Blind days", "measured", "measured", shares=m6)
    # PT-5: an illustration (Palangka Raya, the central product's 2026 days; factors measured in studies)
    if cp := st.get("central"):
        f = S.regency_daily(cp)
        xs = [v for d, v in zip(f.dates, f.col(c.PALANGKA_RAYA)) if c.in_window(d) and d.year == 2026]
        c.record("PT-5", "Days above 55 outdoors and indoors (an illustration)", "measured", "measured",
                 detail=ms.pt5(xs, {"closed house, Palangka Raya 2019 (162/187)": 162 / 187,
                                    "closed house, Bangkok (I/O 0.76)": 0.76, "closed house, Chiang Mai (I/O 0.91)": 0.91,
                                    "HEPA cleaner running (F(inf) 0.19, Barn 2008)": 0.19}),
                 wording="measured in studies; no 'should' or 'use' in our voice")
    S.waiting("M-7", "1997 (MERRA-2 only)", "GHSL GHS-POP 1995 and 2000 are in no operations list")
    S.waiting("M-8", "Airport visibility", "NOAA GSOD/ISD at the six airports are in no operations list")
    # PT-3: pupils aged 5-14 from BPS's regency tables (var 2790, 2026: 5-9 and 10-14)
    # PT-4: Singapore's 24-hour PSI and MOE's 300
    c.record("PT-4", "Singapore's PSI and MOE's closure level", "measured", "measured",
             detail=ms.pt4(gr.psi_max_by_day(psi)))
    # PT-8: each province's smoke onset, for the response calendar
    hi = c.read_json(S.HEALTH_INPUTS)
    cp = st.get("central")
    if cp:
        wd = S.week_days_from_reports()
        on = ms.pt8_onsets(hi["smoke_weeks"][cp], wd[2026])
        c.record("PT-8", "Response timeline beside each province's smoke onset", "a calendar", "measured",
                 onsets=on, note="no gap between the two is computed")

def _block(name: str, fn, *args):
    """A pending point stops only the block that needs it (its record says so); the others go on."""
    try:
        return fn(*args)
    except c.StopForAmendment as e:
        c.log(f"{name}: waits for an amendment")
        return None


def run(st: dict) -> None:
    q = S.quiet()
    pop = S.population_2026()
    tables = _block("exposure", exposure, st, q, pop) or {}
    _block("measures (exposure)", measures_exposure, tables, pop)
    final = st.get("q3_1_final", "")
    hi = c.read_json(S.HEALTH_INPUTS)
    g6 = st["g6"]
    provs = {p: {"a": g6[p]["edge"]["a"], "b": g6[p]["edge"]["b"], "smoky": rec["pre_season_smoky"],
                 "placebos": rec["placebos"]} for p, rec in hi["provinces"].items()
             if g6.get(p, {}).get("enters_q31_q32")}
    r31 = h.province_ratios(S.skdr_counts("ispa"), provs)
    _block("Q3-3, Q4-1", health_weekly, st, q, pop, r31, final)
    _block("Q4-2", singapore_clinics)
    _block("Q5", children)
    sat = _block("Q6-2..Q6-5", satellites, st, q)
    _block("Q7-1, Q7-2", crippa_kiely, q)
    if sat:
        _block("deaths", deaths, st, q, pop, sat)
        _block("Q8-1", schools, st, sat)
    _block("measures", measures_rest, st, tables, pop, sat or {"q62": {}, "q65": {}})
