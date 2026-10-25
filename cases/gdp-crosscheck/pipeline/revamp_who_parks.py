"""M-14: the nickel parks from space, assembled (measure, no pass mark; spec revamp-2026-10.md, M-14).

Reads the reduced outputs of revamp_who_blackmarble.py, revamp_who_firms.py and revamp_who_tropomi.py and writes:
- data/revamp/who/parks.csv: park, year, measure, value (lights, heat count, heat FRP; S-NPP and NOAA-20 apart);
- data/revamp/who/parks_no2_monthly.csv: park, month, area mean, ring mean, area minus ring (micromol/m2),
  valid cell-observations and days;
- data/revamp/measures/M-14.json.
NO2 monthly mean = the mean of every valid cell value in the month (cells of 0.005 degrees, each taking the pixel
whose footprint contains it; qa >= 0.75), for the area and for the 30-60 km ring; the measure is area minus ring.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd

import revamp_who_common as C

PARKS = json.loads((C.WHO / "parks_outlines_meta.json").read_text())["parks"]


def lights() -> pd.DataFrame:
    d = pd.read_csv(C.RAW / "blackmarble" / "bm_stats.csv").dropna(subset=["park"])
    g = d.groupby(["park", "year"]).agg(value=("radiance_sum_nw_cm2_sr", "sum"), pixels=("pixels", "sum"),
                                        fill=("pixels_fill", "sum"), poor=("q1_poor", "sum"),
                                        gapfilled=("q2_gapfilled", "sum")).reset_index()
    g["measure"], g["unit"] = "night_light_radiance_sum", "nW cm-2 sr-1 (sum over 15-arc-second pixels)"
    g["source"] = "NASA Black Marble VNP46A4 v002 (collection 5200), AllAngle_Composite_Snow_Free"
    return g


def heat() -> pd.DataFrame:
    p = C.RAW / "firms" / "detections_in_areas.csv"
    if not p.exists():
        return pd.DataFrame()
    d = pd.read_csv(p, low_memory=False)
    d["year"] = pd.to_datetime(d.acq_date).dt.year
    out = []
    first = {"SNPP": 2012, "NOAA20": 2020}
    groups = dict(list(d.groupby(["park", "family", "year"])))
    for park in PARKS:
        for fam, y0 in first.items():
            for year in range(y0, 2027):
                groups.setdefault((park, fam, year), d.iloc[0:0])      # a year without detections counts zero
    for (park, fam, year), s in sorted(groups.items()):
        out.append({"park": park, "year": year, "measure": f"heat_detections_{fam.lower()}", "value": len(s),
                    "unit": "count", "source": f"NASA FIRMS VIIRS 375 m {fam}"})
        out.append({"park": park, "year": year, "measure": f"heat_frp_sum_{fam.lower()}", "value": float(s.frp.sum()),
                    "unit": "MW (sum of fire radiative power)", "source": f"NASA FIRMS VIIRS 375 m {fam}"})
        if "type" in s:
            out.append({"park": park, "year": year, "measure": f"heat_static_type2_{fam.lower()}",
                        "value": int((s["type"] == 2).sum()), "unit": "count (FIRMS type 2, other static land source)",
                        "source": f"NASA FIRMS VIIRS 375 m {fam}"})
    return pd.DataFrame(out)


def no2() -> pd.DataFrame:
    p = C.RAW / "tropomi" / "orbit_stats.csv"
    d = pd.read_csv(p).drop_duplicates(["file", "park", "kind"], keep="last")   # a restart can repeat an orbit
    d = d[d.date_utc.notna() & (d.cells_valid > 0)].copy()
    d["month"] = d.date_utc.str[:7]
    g = d.groupby(["park", "kind", "month"]).agg(s=("sum_valid_umol_m2", "sum"), n=("cells_valid", "sum"),
                                                 days=("date_utc", "nunique")).reset_index()
    g["mean"] = g.s / g.n
    w = g.pivot_table(index=["park", "month"], columns="kind", values=["mean", "n", "days"]).reset_index()
    w.columns = ["_".join(c).strip("_") for c in w.columns]
    w = w.rename(columns={"mean_area": "area_mean_umol_m2", "mean_ring": "ring_mean_umol_m2", "n_area": "area_valid_cells",
                          "n_ring": "ring_valid_cells", "days_area": "area_days", "days_ring": "ring_days"})
    w["area_minus_ring_umol_m2"] = w.area_mean_umol_m2 - w.ring_mean_umol_m2
    return w[w.month >= "2018-05"].sort_values(["park", "month"])


def main() -> None:
    li, he, nm = lights(), heat(), no2()
    nm.to_csv(C.WHO / "parks_no2_monthly.csv", index=False)
    ny = nm.assign(year=nm.month.str[:4].astype(int)).groupby(["park", "year"]).agg(
        value=("area_minus_ring_umol_m2", "mean"), months=("month", "nunique")).reset_index()
    ny["measure"], ny["unit"] = "no2_area_minus_ring_mean_of_months", "micromol/m2"
    ny["source"] = "TROPOMI L2 NO2 v2 (GES DISC), qa >= 0.75"
    tidy = pd.concat([li[["park", "year", "measure", "value", "unit", "source"]],
                      he[["park", "year", "measure", "value", "unit", "source"]] if not he.empty else None,
                      ny[["park", "year", "measure", "value", "unit", "source"]]])
    last_no2 = nm.month.max()
    tidy["partial_year"] = tidy.year == 2026
    tidy["covers_to"] = tidy.apply(lambda r: ("2026-10-25" if r.measure.startswith("heat") else
                                              f"{last_no2} (last TROPOMI orbit listed)") if r.year == 2026 else "", axis=1)
    tidy["label"] = tidy.park.map(lambda p: PARKS[p]["label"])
    tidy["regency"] = tidy.park.map(lambda p: PARKS[p]["regency"])
    tidy.sort_values(["park", "measure", "year"]).to_csv(C.WHO / "parks.csv", index=False)

    tro_log = C.RAW / "tropomi" / "orbits_done.txt"
    n_orbits = len(tro_log.read_text().split()) if tro_log.exists() else 0
    listed = len(json.loads((C.RAW / "tropomi" / "cmr_granules.json").read_text())["granules"])
    fl = C.RAW / "firms" / "fetch_log.json"
    summary = {}
    for park in PARKS:
        s = {}
        l = li[li.park == park].set_index("year").value
        if len(l):
            s["lights_2012"], s["lights_2025"] = round(float(l.get(2012, float("nan"))), 1), round(float(l.get(2025, float("nan"))), 1)
        if not he.empty:
            h = he[(he.park == park) & (he.measure == "heat_detections_snpp")].set_index("year").value
            s["snpp_detections_by_year"] = {int(k): int(v) for k, v in h.items()}
        n = ny[ny.park == park].set_index("year").value
        s["no2_area_minus_ring_by_year"] = {int(k): round(float(v), 2) for k, v in n.items()}
        summary[park] = s
    complete = (n_orbits >= listed) and not he.empty and len(li)
    rec = {
        "id": "M-14", "status": "pass" if complete else "inconclusive", "outcome": "measured" if complete else "partly measured",
        "value": None, "ci": None, "pass_mark": "none (measure)",
        "parks": {p: {**{k: PARKS[p][k] for k in ("label", "regency", "how", "outline_km2", "area_km2", "ring_km2")},
                      "osm_members": PARKS[p]["osm_members"], **summary[p]} for p in PARKS},
        "coverage": {"tropomi_orbits_processed": n_orbits, "tropomi_orbits_listed": listed,
                     "firms": json.loads(fl.read_text()) if fl.exists() else None,
                     "blackmarble_years": sorted(int(y) for y in li.year.unique())},
        "inputs": [
            {"dataset": "OpenStreetMap industrial outlines (Overpass API)", "publisher": "OpenStreetMap contributors",
             "vintage": "first pull 2026-10-25 (osm_base 2026-10-25T16:14:05Z)", "url": "https://overpass-api.de/api/interpreter",
             "licence": "ODbL 1.0"},
            {"dataset": "VNP46A4 v002 yearly night lights, tiles h30v08 and h30v09, 2012-2025", "publisher": "NASA LAADS DAAC "
             "(Black Marble)", "vintage": "collection 5200", "url": "https://ladsweb.modaps.eosdis.nasa.gov/archive/allData/5200/VNP46A4/",
             "licence": "NASA open data (no restrictions; cite the product)"},
            {"dataset": "VIIRS 375 m active fire detections, S-NPP and NOAA-20 (SP archive, then NRT)", "publisher": "NASA FIRMS",
             "url": "https://firms.modaps.eosdis.nasa.gov/api/area/", "licence": "NASA open data (cite FIRMS)"},
            {"dataset": "Sentinel-5P TROPOMI L2 NO2 HiR v2 (S5P_L2__NO2____HiR.2), OPeNDAP subsets", "publisher": "NASA GES DISC "
             "(Copernicus Sentinel data, ESA/KNMI processing)", "url": "https://opendap.earthdata.nasa.gov/collections/C2089270961-GES_DISC/",
             "licence": "Copernicus Sentinel data terms (free, attribution)"},
        ],
        "notes": [
            "Outlines fixed at the first pull by the rule in revamp_who_parks_osm.py (named outline where OSM has one, IMIP; "
            "otherwise the connected OSM industrial polygons). Morosi's OSM industrial relation was assembled from its 38 "
            "outer ways.",
            "Lights: the sum of the annual snow-free all-angle composite over the pixels inside each area; fill pixels "
            "excluded and counted; quality flags counted, not filtered (the spec names no rule).",
            "Heat: every VIIRS 375 m detection inside the area, any confidence and type; FIRMS type 2 ('other static land "
            "source', which includes industrial heat) is counted beside it. NOAA-20 starts in 2020 as the spec says.",
            "NO2: monthly mean over the area minus the mean over the ring 30-60 km from the park's outline; TROPOMI "
            "processor versions change over the record (RPRO 2.4 to OFFL 2.9); the difference with the ring takes out "
            "much of a version's common offset, not all.",
            "Shown beside G-R2's output and spending per person as a physical record of when each park grew; no pass mark.",
            "2026 is a partial year (heat to 25 October 2026; NO2 to the last orbit listed); it is flagged in parks.csv "
            "(partial_year) and must not be compared with full years.",
        ],
        "tables": ["data/revamp/who/parks.csv", "data/revamp/who/parks_no2_monthly.csv",
                   "data/revamp/who/parks_outlines.geojson"],
    }
    C.write_result("measures", "M-14", rec)
    print(json.dumps(summary, indent=0)[:3000])


if __name__ == "__main__":
    main()
