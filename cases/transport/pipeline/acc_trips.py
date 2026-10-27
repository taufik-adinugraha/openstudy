"""M-B trips. (a) the BPS city pairs, (b) the finder.

    python3 -I acc_trips.py      # writes data/acc/trips_a.parquet, data/acc/trips_b.parquet, data/acc/trips_meta.json

(a) Every ordered pair of different cities in BPS 2023 Table 2 with at least 1,000 commuters (the 13 cities; trips to
    "Luar Jabodetabek" cannot be drawn). For each pair, in Table 2's row order then column order, one random generator
    seeded 20261020 draws, in this order:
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


def main() -> None:
    t2 = C.komuter_rows(2)
    t19 = C.komuter_rows(19)
    pairs = [(h, w, float(t2[h][w])) for h in C.CITIES13 for w in C.CITIES13
             if h != w and float(t2[h][w]) >= C.PAIR_MIN_COMMUTERS]
    pop = pd.read_parquet(C.WORK / "cells_worldpop.parquet")
    jobs = pd.read_parquet(C.WORK / "cells_nres.parquet")
    pop["city"] = pop.city_id.map(C.ID_CITY)
    jobs["city"] = jobs.city_id.map(C.ID_CITY)
    rng = np.random.default_rng(C.SEED)
    rows = []
    for pi, (h, w, flow) in enumerate(pairs):
        oc = pop[pop.city == h]
        dc = jobs[jobs.city == w]
        oi = rng.choice(len(oc), size=C.N_PER_PAIR, replace=True, p=(oc["pop"] / oc["pop"].sum()).values)
        di = rng.choice(len(dc), size=C.N_PER_PAIR, replace=True, p=(dc["nres_m2"] / dc["nres_m2"].sum()).values)
        s7, s8 = float(t19[h]["07:00-07:59"]), float(t19[h]["08:00-08:59"])
        hrs = rng.choice([7, 8], size=C.N_PER_PAIR, replace=True, p=[s7 / (s7 + s8), s8 / (s7 + s8)])
        for k in range(C.N_PER_PAIR):
            o, d = oc.iloc[oi[k]], dc.iloc[di[k]]
            rows.append({"trip_id": f"a{pi:03d}_{k:02d}", "pair": pi, "home": h, "work": w, "pair_commuters": flow,
                         "weight": flow / C.N_PER_PAIR, "o_lon": o.lon, "o_lat": o.lat, "d_lon": d.lon,
                         "d_lat": d.lat, "hour": int(hrs[k]),
                         "share_hour_7": s7 / (s7 + s8)})
    a = pd.DataFrame(rows)
    a["straight_km"] = C.haversine_m(a.o_lat, a.o_lon, a.d_lat, a.d_lon) / 1000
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
        "pairs": len(pairs), "trips": int(len(a)), "seed": C.SEED,
        "commuters_on_pairs": covered, "commuters_all": C.COMMUTERS_CROSSING,
        "coverage_pct": round(100 * covered / C.COMMUTERS_CROSSING, 2),
        "pairs_below_1000": sum(1 for h in C.CITIES13 for w in C.CITIES13
                                if h != w and float(t2[h][w]) < C.PAIR_MIN_COMMUTERS),
        "luar_jabodetabek_commuters": sum(float(t2[h]["Luar Jabodetabek"]) for h in C.CITIES13),
        "hour_7_share_of_trips": round(float((a.hour == 7).mean()), 4),
        "finder_origins": int(len(b)), "job_centres": [c["centre"] for c in jc],
        "computed_utc": C.utc_now(),
    }
    b.to_parquet(C.WORK / "trips_b_origins.parquet", index=False)
    C.write_json(C.WORK / "trips_meta.json", meta)
    C.log(meta)


if __name__ == "__main__":
    main()
