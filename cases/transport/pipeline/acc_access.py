"""T-3, T-4 and M-A (with W-3's measure): who lives near a stop.

    python3 -I acc_access.py

T-3: Jakarta residents within 500 m in a straight line of any TransJakarta stop. Pass: within 5 points of 92.4%.
T-4: Jabodetabek residents within 500 m in a straight line of a rail station or a BRT corridor stop. Pass: 20-30%.
M-A: residents within 500 m and 1 km along the OSM walking network of a frequent stop (acc_walk.py), for Jakarta,
     Bodetabek and each city; W-3 words the 500 m shares of Jakarta and Bodetabek.

Areas. Jakarta is DKI Jakarta province: its five cities plus Kepulauan Seribu (~28,000 people, no stops); Jabodetabek
adds the eight Bodetabek cities and regencies. Kepulauan Seribu is not one of BPS's 13 commuter cities, so it gets its
own row, and the shares without it are given in the notes. Population: WorldPop R2025A (main grid, D-T6); GHS-POP 2025
gives the same numbers on the check grid. A cell counts as near if its centre is within the distance.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402


def nearest_m(cells: pd.DataFrame, pts: pd.DataFrame) -> np.ndarray:
    from pyproj import Transformer
    from scipy.spatial import cKDTree
    t = Transformer.from_crs(4326, C.UTM, always_xy=True)
    px, py = t.transform(pts.lon.values, pts.lat.values)
    cx, cy = t.transform(cells.lon.values, cells.lat.values)
    d, _ = cKDTree(np.column_stack([px, py])).query(np.column_stack([cx, cy]))
    return d


def share(pop, mask_area, mask_near) -> float:
    den = pop[mask_area].sum()
    return float(100.0 * pop[mask_area & mask_near].sum() / den) if den > 0 else float("nan")


def grid_results(grid: str, stops: pd.DataFrame) -> dict:
    cells = pd.read_parquet(C.WORK / f"cells_{grid}.parquet")
    walk = pd.read_parquet(C.WORK / f"walk_{grid}.parquet")
    city = cells.city_id.map(C.ID_CITY).fillna("")
    pop = cells["pop"].values
    tj = stops[stops.system == "transjakarta"]
    rail_brt = stops[(stops.system == "rail") | stops.brt]
    d_tj = nearest_m(cells, tj)
    d_rb = nearest_m(cells, rail_brt)
    dw = walk.d_walk_frequent_m.values
    jak = city.isin(C.JAKARTA).values
    jak5 = (city.isin(C.JAKARTA) & (city != "Kepulauan Seribu")).values
    bod = (cells.city_id > 0).values & ~jak
    reg = (cells.city_id > 0).values
    reg13 = reg & (city != "Kepulauan Seribu").values
    out = {
        "population": {"jakarta": float(pop[jak].sum()), "jakarta_5_cities": float(pop[jak5].sum()),
                       "bodetabek": float(pop[bod].sum()), "jabodetabek": float(pop[reg].sum())},
        "T-3": {"jakarta": share(pop, jak, d_tj <= 500), "jakarta_5_cities": share(pop, jak5, d_tj <= 500)},
        "T-4": {"jabodetabek": share(pop, reg, d_rb <= 500), "jabodetabek_13": share(pop, reg13, d_rb <= 500),
                "jakarta": share(pop, jak, d_rb <= 500), "bodetabek": share(pop, bod, d_rb <= 500)},
        "M-A": {},
    }
    areas = [("Jakarta", jak), ("Bodetabek", bod), ("Jabodetabek", reg)] + \
            [(c, (city == c).values) for c in C.CITIES13 + ["Kepulauan Seribu"]]
    for name, m in areas:
        out["M-A"][name] = {"population": float(pop[m].sum()),
                            "within_500m_pct": share(pop, m, dw <= 500),
                            "within_1km_pct": share(pop, m, dw <= 1000)}
    return out


def word_w3(pct: float) -> str:
    if pct >= 50:
        return "most people"
    if pct >= 25:
        return "many people"
    return "few people"


def main() -> None:
    stops = pd.read_parquet(C.WORK / "stops.parquet")
    res = {g: grid_results(g, stops) for g in ("worldpop", "ghspop")}
    rail_meta = json.loads((C.RAIL_GTFS.with_name("rail_sources_2026-09.json")).read_text())
    ssum = json.loads((C.WORK / "stops_summary.json").read_text())
    now = C.utc_now()
    inputs = [
        {"dataset": "WorldPop R2025A constrained 100 m, 2025 (main population grid)", "url": C.URLS["worldpop"],
         "version": "R2025A v1, Last-Modified 3 Aug 2025", "retrieved": "2026-10-22"},
        {"dataset": "GHS-POP E2025 R2023A 100 m, tile R10_C29 (check grid)", "url": C.URLS["ghs_pop"],
         "version": "R2023A V1-0, Last-Modified 27 Jan 2025", "retrieved": "2026-08-30 (restored from the /transit/ archive)"},
        {"dataset": "TransJakarta GTFS (official; no licence stated; computed from, never republished)",
         "url": C.URLS["transjakarta_gtfs"], "version": "Last-Modified 27 Jul 2026 06:49:42 GMT, files dated 24 Jul 2026",
         "retrieved": "2026-10-22", "sha256": "63b4fb14d9afa7fd21737fee57991366b3f61746af12479725cc17d0cf64fb22"},
        {"dataset": "Hand-encoded rail timetable, September 2026 (acc_rail.py; stations from OSM relations via Overpass)",
         "url": C.URLS["overpass"], "version": f"Overpass base {rail_meta['overpass_timestamp']}", "retrieved": "2026-10-22"},
        {"dataset": "HDX COD-AB Indonesia ADM4 (city of each cell)", "url": C.URLS["codab"],
         "version": "as archived by /transit/ 2026-08-30", "retrieved": "2026-08-30"},
    ]
    w = res["worldpop"]
    g = res["ghspop"]
    t3 = w["T-3"]["jakarta"]
    t3_pass = abs(t3 - 92.4) <= 5.0
    C.write_json(C.CHECKS / "T-3.json", {
        "id": "T-3", "status": "pass" if t3_pass else "fail", "value": round(t3, 2), "ci": None,
        "pass_mark": "Within 5 points of TransJakarta's 92.4%",
        "unit": "% of Jakarta residents within 500 m (straight line) of any TransJakarta stop",
        "inputs": inputs[:3] + [inputs[4]],
        "check_grid_ghspop": round(g["T-3"]["jakarta"], 2),
        "without_kepulauan_seribu": {"worldpop": round(w["T-3"]["jakarta_5_cities"], 2),
                                     "ghspop": round(g["T-3"]["jakarta_5_cities"], 2)},
        "stops_counted": int((stops.system == "transjakarta").sum()),
        "notes": ("Any stop served by any TransJakarta trip in the feed, all 240 routes including the 98 Mikrotrans "
                  "routes (the operator's own stop list). Jakarta = DKI Jakarta province incl. Kepulauan Seribu. "
                  "Distance from each 100 m population cell's centre to the nearest stop. Pass decided on the main "
                  "grid (WorldPop); GHS-POP is the check grid. Compared unrounded."),
        "computed_utc": now})
    t4 = w["T-4"]["jabodetabek"]
    t4_pass = 20.0 <= t4 <= 30.0
    C.write_json(C.CHECKS / "T-4.json", {
        "id": "T-4", "status": "pass" if t4_pass else "fail", "value": round(t4, 2), "ci": None,
        "pass_mark": "Between 20% and 30%",
        "unit": "% of Jabodetabek residents within 500 m (straight line) of a rail station or a BRT corridor stop",
        "inputs": inputs,
        "check_grid_ghspop": round(g["T-4"]["jabodetabek"], 2),
        "without_kepulauan_seribu": round(w["T-4"]["jabodetabek_13"], 2),
        "by_area_worldpop": {"jakarta": round(w["T-4"]["jakarta"], 2), "bodetabek": round(w["T-4"]["bodetabek"], 2)},
        "stations_and_stops": {"rail_line_stations": int((stops.system == "rail").sum()),
                               "brt_stops": int(stops.brt.sum())},
        "notes": ("Rail stations: every station of the D-T4 rail timetable (KRL, MRT, LRT Jakarta, LRT Jabodebek; the "
                  "airport line is not in that timetable). BRT corridor stops: stops served by a route the feed "
                  "labels 'BRT' (31 routes). Jabodetabek = the 13 BPS cities and regencies plus Kepulauan Seribu. "
                  "BPTJ's 25.18% (2024) has no published definition; this is our definition. Compared unrounded."),
        "computed_utc": now})
    w3 = {}
    for area in ("Jakarta", "Bodetabek"):
        pct = w["M-A"][area]["within_500m_pct"]
        w3[area] = {"within_500m_walk_of_frequent_stop_pct": round(pct, 2), "wording": word_w3(pct),
                    "check_grid_ghspop_pct": round(g["M-A"][area]["within_500m_pct"], 2)}
    meas = {
        "id": "M-A", "what": "residents within a 500 m and a 1 km walk (OSM network) of a frequent stop",
        "frequent": ssum["rule"], "service_date": ssum["service_date"],
        "frequent_stops": {"transjakarta": ssum["transjakarta"]["frequent_stops"],
                           "rail_line_stations": ssum["rail"]["frequent_line_stations"]},
        "main_grid_worldpop": {k: {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in v.items()}
                               for k, v in w["M-A"].items()},
        "check_grid_ghspop": {k: {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in v.items()}
                              for k, v in g["M-A"].items()},
        "W-3": w3,
        "inputs": inputs + [{"dataset": "OpenStreetMap, Geofabrik Java extract clipped to the /transit/ box",
                             "url": C.URLS["osm_java"], "version": "data up to 2026-10-20T20:23:47Z",
                             "retrieved": "2026-10-22"}],
        "notes": ("Walk = straight line from the cell centre to the nearest node of the walking network + network "
                  "distance to the nearest frequent stop (acc_walk.py). Mikrotrans stops never count as frequent "
                  "(D-T4). LRT Jakarta runs every 15 min (Dishub, 25 Sep 2026), so its stations are not frequent."),
        "computed_utc": now,
    }
    C.write_json(C.MEAS / "M-A.json", meas)
    C.write_json(C.WORK / "access_results.json", res)
    C.log("T-3", round(t3, 2), "pass" if t3_pass else "fail", "| GHS", round(g["T-3"]["jakarta"], 2))
    C.log("T-4", round(t4, 2), "pass" if t4_pass else "fail", "| GHS", round(g["T-4"]["jabodetabek"], 2))
    for a in ("Jakarta", "Bodetabek", "Jabodetabek"):
        C.log("M-A", a, round(w["M-A"][a]["within_500m_pct"], 1), round(w["M-A"][a]["within_1km_pct"], 1))
    C.log("W-3", w3)


if __name__ == "__main__":
    main()
