"""Stage 4 · one row per station-day: ground truth beside every predictor.

Rows are the station-days with a valid ground day (PM2.5 or NO2 with >= MIN_HOURS hours); a row keeps
PM2.5 missing when only NO2 qualified. Joins: GEOS-CF on (cell, UTC offset, local day), NASA POWER on
(MERRA-2 cell, day), fires on (station, day), static layers on station. Nothing is fitted here.

GEOS-CF columns: `gcf_<var>` is v1 wherever v1 has the day and v2 otherwise (`gcf_version` says which);
`gcf_pm25_v1`, `gcf_pm25_v2`, `gcf_no2_v1`, `gcf_no2_v2` keep both versions side by side so the seam
can be studied on the 2025-08 -> 2026-01 overlap.

Low-cost rows also carry `partner_pm25`, the co-located reference monitor's value that day (a join only).

Outputs: data/station_days.parquet, data/data_dictionary.json.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import config
import util
from power import power_cell
from util import log

D = config.DATA_DIR
OUT = D / "station_days.parquet"
DICT = D / "data_dictionary.json"

GCF_UNITS = {"pm25": "µg/m³ (dry, RH 35%)", "no2": "ppb", "o3": "ppb", "co": "ppb", "zpbl": "m",
             "zpbl_max": "m", "rh": "%", "temp": "°C", "u": "m/s", "v": "m/s", "wspd": "m/s",
             "tprec": "mm/day", "cldtt": "fraction", "tropcol_no2": "1e15 molec/cm²",
             "aod_bc": "1", "aod_oc": "1", "aod_dust": "1", "aod_sulf": "1", "aod_ssa": "1",
             "aod_ssc": "1", "aod_total": "1", "hours": "hours"}

DICTIONARY = {
    "station_id": ("id", "L<OpenAQ location id> of the station's primary record", "OpenAQ"),
    "date": ("date", "local calendar day at the station", ""),
    "pm25": ("µg/m³", "daily mean PM2.5 of the hourly values (OpenAQ /days); NaN if < MIN_HOURS hours", "OpenAQ v3"),
    "pm25_hours": ("hours", "hours with a PM2.5 value that local day", "OpenAQ v3"),
    "pm25_sensor": ("id", "OpenAQ sensor that supplied the day (most hours wins)", "OpenAQ v3"),
    "pm25_hmin": ("µg/m³", "lowest hourly PM2.5 that day", "OpenAQ v3"),
    "pm25_hmax": ("µg/m³", "highest hourly PM2.5 that day", "OpenAQ v3"),
    "no2_ppb": ("ppb", "daily mean NO2 (ppm x 1000; µg/m³ / 1.88); NaN if < MIN_HOURS hours", "OpenAQ v3"),
    "no2_hours": ("hours", "hours with an NO2 value that local day", "OpenAQ v3"),
    "no2_sensor": ("id", "OpenAQ NO2 sensor used", "OpenAQ v3"),
    "no2_hmin": ("ppb", "lowest hourly NO2 (converted)", "OpenAQ v3"),
    "no2_hmax": ("ppb", "highest hourly NO2 (converted)", "OpenAQ v3"),
    "grade": ("", "reference (OpenAQ isMonitor) or low-cost", "OpenAQ"),
    "network": ("", "provider family (Air4Thai (PCD), AirNow, Hanoi network, SPARTAN, AirGradient, ...)", "OpenAQ"),
    "country": ("ISO2", "from the coordinates (Natural Earth; geoBoundaries near borders), not OpenAQ's label", ""),
    "city": ("", "hold-out unit: a named metro, Bangkok's six BMR provinces, or else the admin-1 unit", ""),
    "admin1": ("", "Natural Earth admin-1 unit", "Natural Earth"),
    "in_train_country": ("bool", "station is in Thailand (the training country of the case question)", ""),
    "lat": ("deg", "station latitude", "OpenAQ"), "lon": ("deg", "station longitude", "OpenAQ"),
    "utc_offset_h": ("h", "station's UTC offset (local day definition)", "IANA tz"),
    "gcf_cell": ("i_j", "GEOS-CF 0.25° cell (lat index from -90, lon index from -180)", "GEOS-CF"),
    "partner_station": ("id", "for low-cost sensors: the reference monitor within 1 km", ""),
    "partner_m": ("m", "distance to that reference monitor", ""),
    "partner_pm25": ("µg/m³", "the partner reference monitor's valid PM2.5 that day", "OpenAQ v3"),
    "gcf_version": ("", "GEOS-CF version behind the gcf_* columns that day: v1, v2 or none", "GEOS-CF"),
    "fire_n_25km": ("count", "VIIRS S-NPP detections within 25 km, station-local day (filtered)", "NASA FIRMS"),
    "fire_n_100km": ("count", "same within 100 km", "NASA FIRMS"),
    "fire_n_300km": ("count", "same within 300 km", "NASA FIRMS"),
    "fire_frp_100km": ("MW", "summed fire radiative power within 100 km", "NASA FIRMS"),
    "fire_frp_300km": ("MW", "summed fire radiative power within 300 km", "NASA FIRMS"),
    "fire_domain_n": ("count", "kept detections in the whole study area that UTC day (0 = likely outage)", "NASA FIRMS"),
    "fire_piece": ("", "which FIRMS piece supplied the day: country_file, api_sp or api_nrt", "NASA FIRMS"),
    "fire_outage": ("bool", "no kept detection anywhere in the study area that day: fire_n_*/fire_frp_* set NaN", "NASA FIRMS"),
    "pw_precip_mm": ("mm/day", "precipitation, bias-corrected (PRECTOTCORR)", "NASA POWER"),
    "pw_ws10m": ("m/s", "10 m wind speed", "NASA POWER"), "pw_wd10m": ("deg", "10 m wind direction", "NASA POWER"),
    "pw_ws2m": ("m/s", "2 m wind speed", "NASA POWER"), "pw_t2m": ("°C", "2 m temperature", "NASA POWER"),
    "pw_rh2m": ("%", "2 m relative humidity", "NASA POWER"), "pw_ps_kpa": ("kPa", "surface pressure", "NASA POWER"),
    "pw_swdown": ("kWh/m²/day", "all-sky surface shortwave down", "NASA POWER"),
    "coast_km": ("km", "distance to the nearest Natural Earth 10 m coastline vertex", "Natural Earth"),
    "elev_m": ("m", "elevation at the station", "Copernicus DEM GLO-30"),
    "elev_std_5km": ("m", "standard deviation of elevation within 5 km", "Copernicus DEM GLO-90"),
    "elev_relief_25km": ("m", "90th-percentile elevation within 25 km minus the station's", "Copernicus DEM GLO-90"),
    "year": ("", "calendar year", ""), "month": ("", "calendar month", ""), "doy": ("", "day of year", ""),
    "dow": ("", "day of week, Monday = 0", ""),
}
for km in config.STATIC_RADII_KM:
    for c in ("built", "tree", "crop", "grass_shrub", "water", "wetland", "bare"):
        DICTIONARY[f"lc_{c}_{km}km"] = ("fraction", f"share of the {km} km disc in WorldCover class '{c}'", "ESA WorldCover v200")
    DICTIONARY[f"pop_{km}km"] = ("people", f"population within {km} km (2020)", "WorldPop R2025A")
    DICTIONARY[f"popdens_{km}km"] = ("people/km²", f"population density within {km} km", "WorldPop R2025A")
    DICTIONARY[f"built_frac_{km}km"] = ("fraction", f"built-up surface share of the {km} km disc (2020)", "GHSL BUILT-S R2023A")


def gcf_wide(st: pd.DataFrame) -> pd.DataFrame:
    g = pd.read_parquet(D / "geoscf_days.parquet")
    vals = [c for c in g.columns if c.startswith("gcf_") and c != "gcf_cell"]
    v1 = g[g["version"] == "v1"].set_index(["gcf_cell", "utc_offset_h", "date"])[vals]
    v2 = g[g["version"] == "v2"].set_index(["gcf_cell", "utc_offset_h", "date"])[vals]
    idx = v1.index.union(v2.index)
    v1, v2 = v1.reindex(idx), v2.reindex(idx)
    has1 = v1["gcf_pm25"].notna()
    out = v1.copy()
    out.loc[~has1, vals] = v2.loc[~has1, vals]
    out["gcf_version"] = np.where(has1, "v1", np.where(v2["gcf_pm25"].notna(), "v2", "none"))
    for c in ("gcf_pm25", "gcf_no2"):
        out[f"{c}_v1"] = v1[c]
        out[f"{c}_v2"] = v2[c]
    out = out.reset_index()
    for c in out.columns:
        if out[c].dtype == "float64":
            out[c] = out[c].astype("float32")
    return out


def main() -> None:
    st = pd.read_parquet(D / "stations.parquet")
    g = pd.read_parquet(D / "ground_days.parquet")
    keep = ["station_id", "grade", "network", "country", "city", "admin1", "in_train_country", "lat", "lon",
            "utc_offset_h", "gcf_cell", "partner_station", "partner_m"]
    df = g.merge(st[keep], on="station_id", how="left")
    df["power_cell"] = power_cell(df["lat"], df["lon"])
    # partner reference value for low-cost rows
    ref = g[["station_id", "date", "pm25"]].rename(columns={"station_id": "partner_station", "pm25": "partner_pm25"})
    df = df.merge(ref, on=["partner_station", "date"], how="left")

    gc = gcf_wide(st)
    df = df.merge(gc, on=["gcf_cell", "utc_offset_h", "date"], how="left")
    df["gcf_version"] = df["gcf_version"].fillna("none")
    pw = pd.read_parquet(D / "power_days.parquet")
    df = df.merge(pw, on=["power_cell", "date"], how="left")
    fd = pd.read_parquet(D / "fire_days.parquet")
    df = df.merge(fd, on=["station_id", "date"], how="left")
    # a day with no kept detection anywhere in the study area is a satellite or archive gap
    # (S-NPP safe mode 2022-07-27..08-10; the SP archive is empty 2026-04-28..06-02), not a day
    # without fire: its counts are unknown, not zero
    df["fire_outage"] = df["fire_domain_n"].fillna(0).eq(0)
    fire_cols = [c for c in df.columns if c.startswith(("fire_n_", "fire_frp_"))]
    df.loc[df["fire_outage"], fire_cols] = np.nan
    sf = pd.read_parquet(D / "static.parquet")
    df = df.merge(sf, on="station_id", how="left")
    df["year"] = df["date"].dt.year.astype("int16")
    df["month"] = df["date"].dt.month.astype("int8")
    df["doy"] = df["date"].dt.dayofyear.astype("int16")
    df["dow"] = df["date"].dt.dayofweek.astype("int8")
    df = df.drop(columns=["power_cell"]).sort_values(["station_id", "date"]).reset_index(drop=True)
    df.to_parquet(OUT, index=False)

    dd = {}
    for c in df.columns:
        if c in DICTIONARY:
            u, desc, src = DICTIONARY[c]
        elif c.startswith("gcf_"):
            base = c[4:].removesuffix("_v1").removesuffix("_v2")
            u = GCF_UNITS.get(base, "")
            ver = " (v1 only)" if c.endswith("_v1") else " (v2 only)" if c.endswith("_v2") else " (v1, else v2)"
            desc = f"GEOS-CF replay, station cell, local-day {'hours with data' if base == 'hours' else base}{ver}"
            src = "NASA GEOS-CF"
        else:
            u, desc, src = "", "", ""
        dd[c] = {"units": u, "description": desc, "source": src, "dtype": str(df[c].dtype),
                 "missing_share": round(float(df[c].isna().mean()), 4)}
    util.write_json(DICT, {"table": OUT.name, "rows": len(df), "columns": dd,
                           "rules": {"min_hours": config.MIN_HOURS, "gcf_min_hours": config.GCF_MIN_HOURS,
                                     "window": [config.START, config.END]}})
    log(f"wrote {OUT.name}: {len(df):,} rows x {df.shape[1]} columns, "
        f"{df['pm25'].notna().sum():,} with PM2.5, {df['no2_ppb'].notna().sum():,} with NO2")


if __name__ == "__main__":
    main()
