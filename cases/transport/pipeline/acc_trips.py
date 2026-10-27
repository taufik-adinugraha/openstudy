"""M-B trips. (a) the BPS city pairs, (b) the finder.

    python3 -I acc_trips.py      # writes data/acc/trips_a.parquet, data/acc/trips_b.parquet, data/acc/trips_meta.json

(a) AMENDMENT A2 (28 Oct 2026, written after the first run failed T-5 and T-6; the first run's draw, below, is in commit
    f5c5d30). Same pairs and weights. For each pair, 2,000 candidates are drawn as in the first run (seed 20261028);
    each candidate's road length is its straight line x 1.25 (the first run's median route ratio); per home city, one
    weight per BPS 2023 Table 15 distance band is fitted (iterative proportional fitting, <= 100 rounds, stop within
    0.5 points) so that the city's commuter-weighted band shares match its Table 15 row; each pair's 50 trips are drawn
    from its candidates in proportion to their band's weight, and each trip's hour from all six columns of the home
    city's Table 19 row (05, 06, 07, 08, 10 or 12:00). The fitted and drawn band shares go to trips_meta.json.

    THE FIRST RUN (22 Oct): every ordered pair of different cities in BPS 2023 Table 2 with at least 1,000 commuters (the
    13 cities; trips to "Luar Jabodetabek" cannot be drawn). For each pair, in Table 2's row order then column order,
    one random generator seeded 20261020 draws, in this order:
      50 origins: WorldPop cells of the home city, with replacement, probability proportional to population;
      50 destinations: GHS-BUILT-S NRES cells of the work city, with replacement, proportional to the floorspace;
      50 departure hours: 07:00 or 08:00, with the home city's Table 19 shares of the 07:00-07:59 and 08:00-08:59
         columns (D-T7: "Departure: 07:00-08:00. The commuter trips are timed at the hour each leaves, using BPS 2023
         Table 19's departure-time shares." Read as: each trip leaves in the 07:00 or the 08:00 hour, in the
         proportions Table 19 gives for those two hours).
    Origin i is paired with destination i. A point is its cell's centre. Each trip stands for (pair commuters / 50).
(b) Every kelurahan/desa (COD-AB ADM4) on the mainland, from its WorldPop-weighted centre, to each of the eight job
    centres fixed by amendment A1; departures 07:00-08:00 (D-T7's window read literally; the Table-19 draw between
    07:00 and 08:00 is for the commuter trips of (a)).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402


def band_shares(km, weight) -> dict:
    """Weighted percentage of trips in each Table 15 distance band."""
    edges = [lo for _, lo, _ in C.A2_DIST_BANDS] + [1e12]
    labels = [b for b, _, _ in C.A2_DIST_BANDS]
    cut = pd.cut(km, edges, right=False, labels=labels)
    s = pd.Series(np.asarray(weight, dtype=float)).groupby(np.asarray(cut), observed=False).sum().reindex(labels, fill_value=0)
    return {b: round(100 * float(v) / float(s.sum()), 2) for b, v in s.items()}


def draw_a2(pairs, pop, jobs, t15, t19):
    """Amendment A2: the pairs' trips drawn so each home city's road lengths match its Table 15 row; hours from Table 19."""
    rng = np.random.default_rng(C.A2_SEED)
    labels = [b for b, _, _ in C.A2_DIST_BANDS]
    edges = [lo for _, lo, _ in C.A2_DIST_BANDS] + [1e12]
    cand = []
    for pi, (h, w, flow) in enumerate(pairs):
        oc, dc = pop[pop.city == h], jobs[jobs.city == w]
        oi = rng.choice(len(oc), size=C.A2_CANDIDATES, replace=True, p=(oc["pop"] / oc["pop"].sum()).values)
        di = rng.choice(len(dc), size=C.A2_CANDIDATES, replace=True, p=(dc["nres_m2"] / dc["nres_m2"].sum()).values)
        o, d = oc.iloc[oi], dc.iloc[di]
        cand.append(pd.DataFrame({"pair": pi, "home": h, "work": w, "pair_commuters": flow,
                                  "o_lon": o.lon.values, "o_lat": o.lat.values, "d_lon": d.lon.values, "d_lat": d.lat.values}))
    c = pd.concat(cand, ignore_index=True)
    c["straight_km"] = C.haversine_m(c.o_lat, c.o_lon, c.d_lat, c.d_lon) / 1000
    c["road_km_est"] = c.straight_km * C.A2_DETOUR
    c["band"] = pd.cut(c.road_km_est, edges, right=False, labels=labels).astype(str)

    lam, fit = {}, {}
    for h, ch in c.groupby("home", sort=False):
        row = t15[h]
        target = np.array([float(row[b]) for b in labels]); target = target / target.sum()
        counts = ch.groupby(["pair", "band"]).size().unstack(fill_value=0).reindex(columns=labels, fill_value=0)
        flows = ch.groupby("pair").pair_commuters.first().reindex(counts.index).values
        lv = np.ones(len(labels))
        for rounds in range(1, C.A2_IPF_ROUNDS + 1):
            num = counts.values * lv
            den = num.sum(axis=1, keepdims=True)
            within = np.divide(num, den, out=np.zeros_like(num, dtype=float), where=den > 0)
            expect = (within * (flows / flows.sum())[:, None]).sum(axis=0)
            gap = 100 * float(np.abs(expect - target).max())
            if gap <= C.A2_IPF_TOL_POINTS:
                break
            upd = np.divide(target, expect, out=np.ones_like(target), where=expect > 0)
            lv = lv * upd
        else:                                             # not within the tolerance: report the final weights' fit
            num = counts.values * lv
            den = num.sum(axis=1, keepdims=True)
            within = np.divide(num, den, out=np.zeros_like(num, dtype=float), where=den > 0)
            expect = (within * (flows / flows.sum())[:, None]).sum(axis=0)
            gap = 100 * float(np.abs(expect - target).max())
        lam[h] = dict(zip(labels, lv))
        fit[h] = {"rounds": rounds, "largest_gap_points": round(gap, 2),
                  "fitted_pct": {b: round(100 * float(v), 2) for b, v in zip(labels, expect)},
                  "bps_pct": {b: round(100 * float(v), 2) for b, v in zip(labels, target)}}

    cols = list(C.A2_HOUR_OF_T19)
    rows = []
    for pi, (h, w, flow) in enumerate(pairs):
        cp = c[c.pair == pi].reset_index(drop=True)
        p = cp.band.map(lam[h]).values.astype(float)
        if p.sum() <= 0:                                  # no candidate in a band the city's row allows: draw as before
            p = np.ones(len(cp))
        idx = rng.choice(len(cp), size=C.N_PER_PAIR, replace=True, p=p / p.sum())
        sh = np.array([float(t19[h][col]) for col in cols])
        hrs = rng.choice([C.A2_HOUR_OF_T19[col] for col in cols], size=C.N_PER_PAIR, replace=True, p=sh / sh.sum())
        for k in range(C.N_PER_PAIR):
            r = cp.iloc[idx[k]]
            rows.append({"trip_id": f"a{pi:03d}_{k:02d}", "pair": pi, "home": h, "work": w, "pair_commuters": flow,
                         "weight": flow / C.N_PER_PAIR, "o_lon": r.o_lon, "o_lat": r.o_lat, "d_lon": r.d_lon,
                         "d_lat": r.d_lat, "hour": int(hrs[k]), "straight_km": float(r.straight_km),
                         "road_km_est": float(r.road_km_est)})
    a = pd.DataFrame(rows)
    for h, ah in a.groupby("home", sort=False):
        fit[h]["drawn_pct"] = band_shares(ah.road_km_est, ah.weight)
    fit["Jabodetabek"] = {"drawn_pct": band_shares(a.road_km_est, a.weight),
                          "bps_pct": {b: round(100 * float(t15["Jabodetabek"][b]) / float(t15["Jabodetabek"]["total"]), 2)
                                      for b in labels}}
    return a, fit


def main() -> None:
    t2 = C.komuter_rows(2)
    t19 = C.komuter_rows(19)
    pairs = [(h, w, float(t2[h][w])) for h in C.CITIES13 for w in C.CITIES13
             if h != w and float(t2[h][w]) >= C.PAIR_MIN_COMMUTERS]
    pop = pd.read_parquet(C.WORK / "cells_worldpop.parquet")
    jobs = pd.read_parquet(C.WORK / "cells_nres.parquet")
    pop["city"] = pop.city_id.map(C.ID_CITY)
    jobs["city"] = jobs.city_id.map(C.ID_CITY)
    a, fit = draw_a2(pairs, pop, jobs, C.komuter_rows(15), t19)
    a.to_parquet(C.WORK / "trips_a.parquet", index=False)

    nb = pd.read_parquet(C.WORK / "neighbourhoods.parquet")
    nb = nb[nb.city != "Kepulauan Seribu"].reset_index(drop=True)
    jc = json.loads(C.JOB_CENTRES.read_text())["centres"]
    b = nb[["adm4_pcode", "adm4_name", "adm3_name", "city", "pop_worldpop", "lon", "lat"]].rename(
        columns={"lon": "o_lon", "lat": "o_lat"})
    centres = pd.DataFrame([{"centre": c["centre"], "d_lon": c["lon"], "d_lat": c["lat"]} for c in jc])
    centres.to_parquet(C.WORK / "job_centres.parquet", index=False)

    covered = sum(f for _, _, f in pairs)
    meta = {
        "amendment": "A2", "pairs": len(pairs), "trips": int(len(a)), "seed": C.A2_SEED,
        "candidates_per_pair": C.A2_CANDIDATES, "detour": C.A2_DETOUR, "distance_fit": fit,
        "hour_shares": {str(h): round(float((a.hour == h).mean()), 4) for h in sorted(a.hour.unique())},
        "commuters_on_pairs": covered, "commuters_all": C.COMMUTERS_CROSSING,
        "coverage_pct": round(100 * covered / C.COMMUTERS_CROSSING, 2),
        "pairs_below_1000": sum(1 for h in C.CITIES13 for w in C.CITIES13
                                if h != w and float(t2[h][w]) < C.PAIR_MIN_COMMUTERS),
        "luar_jabodetabek_commuters": sum(float(t2[h]["Luar Jabodetabek"]) for h in C.CITIES13),
        "finder_origins": int(len(b)), "job_centres": [c["centre"] for c in jc],
        "computed_utc": C.utc_now(),
    }
    b.to_parquet(C.WORK / "trips_b_origins.parquet", index=False)
    C.write_json(C.WORK / "trips_meta.json", meta)
    C.log(meta)


if __name__ == "__main__":
    main()
