"""Phase B input · predictors at a place with no monitor, for dashboard estimates only (never scored).

Phnom Penh has no reference monitor, so phase A built no predictor row there (config: "Phnom Penh gets
estimates only, never a score"). This builds its rows the way phase A built the stations', at the metro
centre in config.METROS, for the dashboard window only (definitions.ESTIMATE_DAYS ending on GEOS-CF's
last day), and writes them in the phase-A tables' own shapes under data/points/:

  geoscf_days.parquet  GEOS-CF v2 replay at the centre's cell: the station-cell reader of geoscf.py, every
                       hour taking its latest valid copy, then geoscf.daily's local-day rules unchanged
  power_days.parquet   NASA POWER daily at the centre (power.fetch, one request, cached)
  fire_days.parquet    FIRMS VIIRS S-NPP within 300 km: the area API (standard processing to the end
                       phase A used, near real time after), fires.py's filters and static-source mask,
                       counted on the local day; outage days follow phase A's study-area count
  static.parquet       static.one (Copernicus DEM, WorldCover, WorldPop, GHSL, coast)
  points.json          the point: id, name, coordinates, cell, UTC offset

The FIRMS key travels only inside fires.api_window's URL; util.redact masks it in every log line.
"""

from __future__ import annotations

import io
import json
from datetime import date, timedelta
from types import SimpleNamespace

import numpy as np
import pandas as pd

import config
import definitions as DF
import fires
import geoscf
import power
import static
import util
from util import log

OUT = config.DATA_DIR / "points"


def the_point() -> dict:
    country, lat, lon, _ = config.METROS["Phnom Penh"]
    i, j = util.gcf_cell(lat, lon)
    return {"point": DF.POINT_ID, "city": "Phnom Penh", "country": country, "lat": lat, "lon": lon,
            "utc_offset_h": 7.0, "gcf_cell": f"{int(i)}_{int(j)}", "gcf_i": int(i), "gcf_j": int(j),
            "station_id": None, "name": "Phnom Penh metro centre (no monitor)", "network": None}


def window() -> tuple[pd.Timestamp, pd.Timestamp]:
    g = pd.read_parquet(config.DATA_DIR / "geoscf_days.parquet", columns=["date", "gcf_pm25"])
    last = g.loc[g["gcf_pm25"].notna(), "date"].max()
    return last - pd.Timedelta(days=DF.ESTIMATE_DAYS - 1), last


def gcf(p: dict, first: pd.Timestamp, last: pd.Timestamp) -> pd.DataFrame:
    """v2 only: the window lies after v1's last day. Hours from the window's first local day minus one day."""
    ver = "v2"
    spec = config.GCF_STORES[ver]
    store = spec["store"]
    meta = geoscf.zmeta(store)
    t = geoscf.time_axis(store, meta)
    hours, copies = geoscf.hour_copies(t)
    t0 = pd.Timestamp(spec["t0"])
    utc = t0 + pd.to_timedelta(hours, unit="h")
    keep = np.where((utc >= first - pd.Timedelta(days=1)) & (utc < last + pd.Timedelta(days=2)))[0]
    parts = OUT / "gcf_parts" / ver
    parts.mkdir(parents=True, exist_ok=True)
    np.save(parts / "hours.npy", hours[keep])
    cell = (p["gcf_i"], p["gcf_j"])
    ci, cj = cell[0] // geoscf.CS, cell[1] // geoscf.CS
    info = {}
    for name, vmap in config.GCF_VARS.items():
        var = vmap.get(ver)
        if var is None:
            continue
        reader = geoscf.ChunkReader(store, var, meta[f"{var}/.zarray"])
        ct = reader.ct
        vals = np.full((len(keep), 1), np.nan, dtype=np.float32)
        cache: dict = {}
        for n, h in enumerate(keep):
            for ix in copies[h]:
                k = ix // ct
                if k not in cache:
                    cache[k] = reader.cells(k, ci, cj, [cell])
                v = cache[k]
                if v is not None and not np.isnan(v[ix % ct]).all():
                    vals[n] = v[ix % ct]
                    break
        np.save(parts / f"{name}__pp.npy", vals)
        (parts / f"{name}__pp.cells.json").write_text(json.dumps([list(cell)]))
        info[name] = {"objects": len(cache), "missing_objects": reader.missing, "hours_without_value": int(np.isnan(vals).sum())}
        log(f"  GEOS-CF v2 {name:<11} {len(cache)} objects, {info[name]['hours_without_value']} hours without a value")
    geoscf.PARTS = OUT / "gcf_parts"                      # geoscf.daily reads the parts from here
    st = pd.DataFrame([{"gcf_i": p["gcf_i"], "gcf_j": p["gcf_j"], "utc_offset_h": p["utc_offset_h"]}])
    d = geoscf.daily(ver, st)
    d = d[(d["date"] >= first) & (d["date"] <= last)].reset_index(drop=True)
    return d, info


def fire(p: dict, first: pd.Timestamp, last: pd.Timestamp) -> tuple[pd.DataFrame, dict]:
    st = pd.DataFrame([{"station_id": p["point"], "lat": p["lat"], "lon": p["lon"], "utc_offset_h": p["utc_offset_h"]}])
    pad = config.FIRE_BOX_PAD_DEG
    box = (round(p["lon"] - pad, 2), round(p["lat"] - pad, 2), round(p["lon"] + pad, 2), round(p["lat"] + pad, 2))
    avail = pd.read_csv(io.StringIO(util.get(f"{config.FIRMS_BASE}/data_availability/csv/{fires.key()}/ALL").text))
    av = {r.data_id: (pd.Timestamp(r.min_date).date(), pd.Timestamp(r.max_date).date()) for r in avail.itertuples()}
    sp_end = min(fires.API_SP_END, av[config.FIRMS_SP][1])
    a0, a1 = (first - pd.Timedelta(days=1)).date(), (last + pd.Timedelta(days=1)).date()
    raw = OUT / "firms"
    raw.mkdir(parents=True, exist_ok=True)
    frames, calls = [], 0
    for src, s0, s1 in [(config.FIRMS_SP, a0, min(a1, sp_end)), (config.FIRMS_NRT, max(a0, sp_end + timedelta(days=1)), a1)]:
        cur = s0
        while cur <= s1:
            days = min(config.FIRMS_WINDOW_DAYS, (s1 - cur).days + 1)
            dest = raw / f"{src}_{cur.isoformat()}_{days}.parquet"
            if not dest.exists():
                s = fires.slim(fires.api_window(src, box, cur, days), st)
                s.to_parquet(dest, index=False)
                calls += 1
            f = pd.read_parquet(dest)
            if len(f):
                frames.append(fires._lean(f, "api_nrt" if src == config.FIRMS_NRT else "api_sp"))
            cur += timedelta(days=days)
    df = pd.concat(frames, ignore_index=True).drop_duplicates(["latitude", "longitude", "utc"]) if frames else None
    audit = {"box": box, "api_calls": calls, "sp_end": sp_end.isoformat()}
    days = pd.date_range(first, last, freq="D")
    out = pd.DataFrame({"station_id": p["point"], "date": days})
    for r in config.FIRE_RINGS_KM:
        out[f"fire_n_{r}km"] = 0.0
    for r in config.FIRE_RINGS_KM[1:]:
        out[f"fire_frp_{r}km"] = 0.0
    if df is not None and len(df):
        mask = pd.read_parquet(fires.MASK)["cell"].to_numpy()
        typ = df["type"].isin([1, 2, 3])
        low = df["confidence"].astype(str).eq("l")
        inm = np.isin(fires.cell_ids(df["latitude"], df["longitude"]), mask)
        audit.update(loaded=int(len(df)), dropped_type_static=int(typ.sum()), dropped_low_conf=int((low & ~typ).sum()),
                     dropped_mask=int((inm & ~typ & ~low).sum()))
        df = df[~typ & ~low & ~inm]
        d = util.haversine_km(df["latitude"].to_numpy(), df["longitude"].to_numpy(), p["lat"], p["lon"])
        loc = (df["utc"] + pd.Timedelta(hours=p["utc_offset_h"])).dt.floor("D")
        f = pd.DataFrame({"date": loc.to_numpy(), "d": d, "frp": df["frp"].fillna(0).to_numpy()})
        f = f[f["d"] <= max(config.FIRE_RINGS_KM)]
        for r in config.FIRE_RINGS_KM:
            out[f"fire_n_{r}km"] = out["date"].map(f[f["d"] <= r].groupby("date").size()).fillna(0)
        for r in config.FIRE_RINGS_KM[1:]:
            out[f"fire_frp_{r}km"] = out["date"].map(f[f["d"] <= r].groupby("date")["frp"].sum()).fillna(0)
        audit["kept"] = int(len(f))
    # an outage is phase A's: no kept detection anywhere in the study area that day
    fd = pd.read_parquet(config.DATA_DIR / "fire_days.parquet", columns=["date", "fire_domain_n", "fire_piece"])
    dom = fd.drop_duplicates("date").set_index("date")
    out["fire_domain_n"] = out["date"].map(dom["fire_domain_n"]).fillna(0).astype("int32")
    out["fire_piece"] = out["date"].map(dom["fire_piece"]).astype(str)
    for c in out.columns:
        if c.startswith(("fire_n_", "fire_frp_")):
            out[c] = out[c].astype("float32")
    return out, audit


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    p = the_point()
    first, last = window()
    log(f"{p['name']}: cell {p['gcf_cell']}, window {first.date()} .. {last.date()}")
    meta: dict = {"point": p, "window": [first.date().isoformat(), last.date().isoformat()]}
    g, meta["geoscf"] = gcf(p, first, last)
    g.to_parquet(OUT / "geoscf_days.parquet", index=False)
    cell = power.power_cell([p["lat"]], [p["lon"]])[0]
    j = power.fetch(cell, p["lat"], p["lon"])
    par = j["properties"]["parameter"]
    fill = j.get("header", {}).get("fill_value", -999.0)
    pw = pd.DataFrame({power.NAMES[k]: pd.Series(v) for k, v in par.items() if k in power.NAMES}).replace(fill, np.nan)
    pw.index = pd.to_datetime(pw.index, format="%Y%m%d")
    pw = pw.rename_axis("date").reset_index()
    pw.insert(0, "power_cell", cell)
    pw[(pw["date"] >= first) & (pw["date"] <= last)].to_parquet(OUT / "power_days.parquet", index=False)
    fd, meta["firms"] = fire(p, first, last)
    fd.to_parquet(OUT / "fire_days.parquet", index=False)
    coast = static.coast_vertices()
    s = static.one(SimpleNamespace(station_id=p["point"], lat=p["lat"], lon=p["lon"], country=p["country"]), coast)
    pd.DataFrame([s]).to_parquet(OUT / "static.parquet", index=False)
    meta["static_missing"] = [k for k, v in s.items() if isinstance(v, float) and not np.isfinite(v)]
    pub = {k: p[k] for k in ("point", "city", "country", "lat", "lon", "utc_offset_h", "gcf_cell", "station_id", "name", "network")}
    util.write_json(OUT / "points.json", {"points": [pub], "meta": meta})
    log(f"wrote data/points/: {len(g)} GEOS-CF days, {len(fd)} fire days, static {len(s) - 1} features")


if __name__ == "__main__":
    main()
