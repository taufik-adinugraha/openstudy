"""Derived layers: the NO2 source list and each source's monthly values, night lights by province and year,
flares, solar farms and mine footprints by province.

Computed as definitions.py says (D1-D12, amendment A1). Nothing here is compared with anything: the
checks read these tables in checks.py, after the freeze.

    uv run python pipeline/layers.py [sources|no2|lights|flares|solar|mines]...
"""

from __future__ import annotations

import json
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import Point

import config
from provinces import CODES, code as prov_code
from util import km

OUT = config.DATA / "layers"


# ── provinces ────────────────────────────────────────────────────────────────────────────────────────
def provinces() -> gpd.GeoDataFrame:
    gdf = gpd.read_file(config.RAW / "boundaries" / "geoBoundaries-IDN-ADM1.geojson")
    gdf["province_code"] = gdf["shapeName"].map(prov_code)
    if gdf["province_code"].isna().any():
        raise SystemExit(f"ADM1 names not matched: {gdf.loc[gdf['province_code'].isna(), 'shapeName'].tolist()}")
    return gdf.dissolve(by="province_code", as_index=False)[["province_code", "geometry"]]


def assign(lat: np.ndarray, lon: np.ndarray, prov: gpd.GeoDataFrame, max_km: float = 60.0) -> list[str | None]:
    """The province holding each point; offshore or on the coast, the nearest province within max_km."""
    pts = gpd.GeoDataFrame(geometry=[Point(x, y) for x, y in zip(lon, lat)], crs="EPSG:4326")
    inside = gpd.sjoin(pts, prov, how="left", predicate="within")
    inside = inside[~inside.index.duplicated(keep="first")]
    codes = inside["province_code"].tolist()
    utm = prov.to_crs("EPSG:3395")
    for i, c in enumerate(codes):
        if isinstance(c, str):
            continue
        p = gpd.GeoSeries([pts.geometry.iloc[i]], crs="EPSG:4326").to_crs("EPSG:3395").iloc[0]
        d = utm.distance(p)
        j = int(d.values.argmin())
        codes[i] = utm["province_code"].iloc[j] if d.iloc[j] / 1000 <= max_km else None
    return codes


# ── the source list (D1, D2) ─────────────────────────────────────────────────────────────────────────
def build_sources() -> pd.DataFrame:
    ct = pd.read_parquet(config.DATA / "trackers" / "climatetrace_power.parquet")
    latest = ct[ct["year_asked"].isna()].copy()
    coal = latest[latest["asset_type"].fillna("").str.contains("coal") & (latest["capacity_mw"] >= config.LISTED_MW)]
    coal = coal.dropna(subset=["lat", "lon"]).reset_index(drop=True)
    y22 = ct[(ct["year_asked"] == 2022) & ct["asset_type"].fillna("").str.contains("coal")]
    ran_2022 = set(y22.loc[y22["activity_mwh"].fillna(0) > 0, "asset_id"])
    # single-linkage clusters within CLUSTER_KM
    n = len(coal)
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a in range(n):
        for b in range(a + 1, n):
            if km(coal.lat[a], coal.lon[a], coal.lat[b], coal.lon[b]) < config.CLUSTER_KM:
                parent[find(a)] = find(b)
    coal["cluster"] = [find(a) for a in range(n)]
    rows = []
    for _, g in coal.groupby("cluster"):
        w = g["capacity_mw"]
        rows.append({"kind": "plant", "name": " + ".join(g.sort_values("capacity_mw", ascending=False)["name"]),
                     "lat": float((g["lat"] * w).sum() / w.sum()), "lon": float((g["lon"] * w).sum() / w.sum()),
                     "capacity_mw": float(w.sum()), "n_assets": int(len(g)),
                     "operating_2022": bool(set(g["asset_id"]) & ran_2022),
                     "owners": "; ".join(sorted(set("; ".join(g["owner"].fillna("")).split("; ")) - {""})),
                     "asset_ids": ",".join(str(x) for x in g["asset_id"])})
    src = pd.DataFrame(rows)
    # nickel parks: a source at CREA's coordinates; plant clusters within CLUSTER_KM join it
    keep = np.ones(len(src), bool)
    parks = []
    for p in config.NICKEL_PARKS:
        d = src.apply(lambda r: km(p["lat"], p["lon"], r.lat, r.lon), axis=1) if len(src) else pd.Series(dtype=float)
        near = d < config.CLUSTER_KM if len(src) else pd.Series(dtype=bool)
        joined = src[near & keep]
        keep &= ~near.to_numpy() if len(src) else keep
        parks.append({"kind": "park", "park_id": p["id"], "name": p["name"], "lat": p["lat"], "lon": p["lon"],
                      "capacity_mw": float(joined["capacity_mw"].sum()), "n_assets": int(joined["n_assets"].sum()),
                      "operating_2022": bool(joined["operating_2022"].any()),
                      "owners": "; ".join(sorted(set("; ".join(joined["owners"]).split("; ")) - {""})),
                      "asset_ids": ",".join(joined["asset_ids"]), "joined_plants": " | ".join(joined["name"])})
    src = pd.concat([pd.DataFrame(parks), src[keep]], ignore_index=True)
    src.insert(0, "source_id", [r.park_id if r.kind == "park" else f"S{i:03d}" for i, r in enumerate(src.itertuples())])
    src["province_code"] = assign(src["lat"].to_numpy(), src["lon"].to_numpy(), provinces())
    OUT.mkdir(parents=True, exist_ok=True)
    src.to_parquet(OUT / "sources.parquet", index=False)
    print(f"  [sources] {len(src)} sources ({(src.kind == 'park').sum()} parks); "
          f"{(src.capacity_mw >= config.LARGE_MW).sum()} of {config.LARGE_MW:,} MW or more")
    return src


# ── NO2 at a point, each month (D3) ──────────────────────────────────────────────────────────────────
def _no2():
    z = np.load(config.DATA / "satellite" / "no2_temis_indonesia.npz")
    return z["no2"], [str(m) for m in z["months"]], z["lat"], z["lon"]


def point_series(lat0: float, lon0: float, no2, months, lat, lon) -> pd.DataFrame:
    i0, j0 = int(np.abs(lat - lat0).argmin()), int(np.abs(lon - lon0).argmin())
    blk = no2[:, max(i0 - 1, 0):i0 + 2, max(j0 - 1, 0):j0 + 2]
    with np.errstate(all="ignore"):
        source = np.where(np.isfinite(blk).any(axis=(1, 2)), np.nanmax(np.where(np.isfinite(blk), blk, -np.inf),
                                                                       axis=(1, 2)), np.nan)
    r0, r1 = config.NO2_SOURCE["ring_km"]
    win = 10
    ii = np.arange(max(i0 - win, 0), min(i0 + win + 1, len(lat)))
    jj = np.arange(max(j0 - win, 0), min(j0 + win + 1, len(lon)))
    ring = [(i, j) for i in ii for j in jj if r0 <= km(lat0, lon0, float(lat[i]), float(lon[j])) <= r1]
    vals = np.stack([no2[:, i, j] for i, j in ring], axis=1)
    ring_n = np.isfinite(vals).sum(axis=1)
    with np.errstate(all="ignore"):
        ring_med = np.nanmedian(np.where(ring_n[:, None] > 0, vals, 0.0), axis=1)
    ring_med = np.where(ring_n > 0, ring_med, np.nan)
    ok = np.isfinite(source) & (ring_n >= 10)
    return pd.DataFrame({"month": months, "source": source, "ring_median": ring_med, "ring_n": ring_n, "counts": ok,
                         "excess": np.where(ok, source - ring_med, np.nan)})


def build_no2() -> None:
    no2, months, lat, lon = _no2()
    src = pd.read_parquet(OUT / "sources.parquet")
    crea = pd.read_parquet(config.DATA / "trackers" / "crea_nox_hotspots.parquet")
    frames = []
    for r in src.itertuples():
        s = point_series(r.lat, r.lon, no2, months, lat, lon)
        s.insert(0, "source_id", r.source_id)
        frames.append(s)
    for r in crea.itertuples():          # the sensitivity in D5: our excess at CREA's own coordinates
        s = point_series(r.lat, r.lon, no2, months, lat, lon)
        s.insert(0, "source_id", f"CREA{int(r.rank):02d}")
        frames.append(s)
    monthly = pd.concat(frames, ignore_index=True)
    monthly["year"] = monthly["month"].str[:4].astype(int)
    monthly.to_parquet(OUT / "no2_monthly.parquet", index=False)
    ok = monthly[monthly["counts"]]
    annual = ok.groupby(["source_id", "year"]).agg(n_months=("excess", "size"), source=("source", "mean"),
                                                   ring=("ring_median", "mean"), excess=("excess", "mean")).reset_index()
    annual.to_parquet(OUT / "no2_annual.parquet", index=False)
    print(f"  [no2] {monthly['source_id'].nunique()} points x {len(months)} months; "
          f"{monthly['counts'].mean():.1%} of point-months count")


# ── night lights by province and year (A1) ───────────────────────────────────────────────────────────
def build_lights() -> None:
    fl = pd.read_parquet(config.DATA / "existing" / "flares_regency.parquet")
    fl = fl[fl["year"].astype(str).str.fullmatch(r"\d{4}")].copy()
    fl["year"] = fl["year"].astype(int)
    expected = {y: ("VNP46A4" if y <= 2017 else "VJ146A4") for y in fl["year"].unique()}
    fl = fl[fl.apply(lambda r: r["product"] == expected[r["year"]], axis=1)]
    fl["sol_masked"] = fl["sol_total"] * (1 - fl["share"])
    # amendment A6: a regency's province is the first two digits of its BPS code in the night-lights case's
    # crosswalk (geometry would put Kepulauan Seribu, Jakarta's islands, in Banten)
    cw = pd.read_csv(config.DATA / "existing" / "region_crosswalk.csv", dtype={"bps_code": str})
    # amendment A7: units with no BPS code are lakes, reservoirs and a forest area, not regencies; left out
    water = cw[cw["bps_code"].isna()]
    cw = cw[cw["bps_code"].notna()].copy()
    cw["province_code"] = cw["bps_code"].str[:2]
    bad = cw[~cw["province_code"].isin(CODES)]
    if len(bad):
        raise SystemExit(f"crosswalk codes outside the 34 provinces: {bad[['shapeName', 'bps_code']].values.tolist()}")
    left_out = fl[fl["region_id"].isin(water["shapeID"])].groupby("year")["sol_masked"].sum()
    share = (left_out / fl.groupby("year")["sol_masked"].sum()).reindex(sorted(fl["year"].unique())).fillna(0.0)
    (OUT / "lights_left_out.json").parent.mkdir(parents=True, exist_ok=True)
    (OUT / "lights_left_out.json").write_text(json.dumps({"units": water["shapeName"].tolist(),
                                                          "share_of_national_light": {int(k): float(v) for k, v in share.items()}}))
    print(f"  [lights] left out {len(water)} units with no BPS code (largest yearly share of national light "
          f"{share.max():.4%})")
    fl = fl.merge(cw[["shapeID", "province_code"]], left_on="region_id", right_on="shapeID", how="inner")
    if fl["province_code"].isna().any():
        raise SystemExit("regencies in the flare table without a boundary")
    out = fl.groupby(["province_code", "year", "product"], as_index=False).agg(
        sol_masked=("sol_masked", "sum"), sol_total=("sol_total", "sum"), n_regencies=("region_id", "nunique"))
    OUT.mkdir(parents=True, exist_ok=True)
    out.to_parquet(OUT / "lights_province_annual.parquet", index=False)
    print(f"  [lights] {out['province_code'].nunique()} provinces x {out['year'].nunique()} years "
          f"({out['year'].min()}-{out['year'].max()})")


# ── flares by province and year (D11) ─────────────────────────────────────────────────────────────────
def build_flares() -> None:
    f = pd.read_parquet(config.DATA / "satellite" / "flaring_indonesia.parquet")
    f["year"] = pd.to_numeric(f["Year"], errors="coerce").astype(int)
    f["volume_mcm"] = pd.to_numeric(f["Flaring Vol (million m3)"], errors="coerce")
    sites = f.drop_duplicates("id")[["id", "lat", "lon", "Location"]].reset_index(drop=True)
    sites["province_code"] = assign(sites["lat"].to_numpy(), sites["lon"].to_numpy(), provinces(), max_km=500)
    if sites["province_code"].isna().any():
        raise SystemExit(f"flare sites not placed: {sites[sites['province_code'].isna()]['id'].tolist()}")
    f = f.merge(sites[["id", "province_code"]], on="id")
    out = f.groupby(["province_code", "year"], as_index=False).agg(volume_mcm=("volume_mcm", "sum"),
                                                                  n_sites=("id", "nunique"))
    OUT.mkdir(parents=True, exist_ok=True)
    out.to_parquet(OUT / "flares_province_annual.parquet", index=False)
    sites.to_parquet(OUT / "flare_sites.parquet", index=False)
    last = out[out["year"] == out["year"].max()]
    print(f"  [flares] {len(sites)} sites in {out['province_code'].nunique()} provinces; "
          f"{out['year'].max()}: {last['volume_mcm'].sum():,.0f} million m3")


# ── solar farms: the known list (D16, A3) and TZ-SAM's polygons ────────────────────────────────────────
def build_solar() -> None:
    pp = pd.read_parquet(config.DATA / "trackers" / "geoportal_power_plants.parquet")
    known = pp[(pp["jnspls"].astype(str).str.strip() == "PLTS") & (pd.to_numeric(pp["daya"], errors="coerce") >= 5)]
    known = known[~known["namobj"].astype(str).str.strip().isin({"PLTS Gili Air", "PLTS Gili Meno"})]
    known = pd.DataFrame({"name": known["namobj"].str.strip(), "mw": known["daya"].astype(float),
                          "year": known["thnopr"], "lat": known["lat"], "lon": known["lon"], "source": "ESDM geoportal"})
    cirata = config.RAW / "osm" / "cirata.json"
    if cirata.exists():
        # The floating plant is the solar feature named Cirata with the largest stated output; the search also
        # returns the hydro dam (PLTA Cirata) and a small separate solar array (amendment A3: its feature only).
        def mw(t: dict) -> float:
            v = str(t.get("plant:output:electricity") or t.get("generator:output:electricity") or "")
            num = "".join(ch for ch in v.split()[0] if ch.isdigit() or ch == ".") if v.split() else ""
            return float(num) * (1000 if "GW" in v else 1) if num else 0.0
        solar = [e for e in json.loads(cirata.read_text()).get("elements", [])
                 if (e.get("tags", {}).get("plant:source") or e.get("tags", {}).get("generator:source")) == "solar"]
        if solar:
            e = max(solar, key=lambda x: mw(x.get("tags", {})))
            c = e.get("center") or {"lat": e.get("lat"), "lon": e.get("lon")}
            known = pd.concat([known, pd.DataFrame([{"name": "Cirata floating solar", "mw": mw(e["tags"]),
                                                     "year": 2023, "lat": float(c["lat"]), "lon": float(c["lon"]),
                                                     "source": f"OpenStreetMap ({e['type']} {e['id']})"}])],
                              ignore_index=True)
    # points within 1 km of each other are one plant (D8)
    keep, rows = [], known.reset_index(drop=True)
    for i, r in rows.iterrows():
        if all(km(r.lat, r.lon, rows.lat[j], rows.lon[j]) > next(g for g in config.GATES if g["id"] == "G-T7")["threshold"]["within_km"] for j in keep):
            keep.append(i)
    known = rows.loc[keep].reset_index(drop=True)
    known["province_code"] = assign(known["lat"].to_numpy(), known["lon"].to_numpy(), provinces())
    tz = pd.read_parquet(config.DATA / "satellite" / "tzsam_indonesia.parquet")
    tz = tz.rename(columns={"latitude": "lat", "longitude": "lon"})
    tz["province_code"] = assign(tz["lat"].to_numpy(), tz["lon"].to_numpy(), provinces())
    OUT.mkdir(parents=True, exist_ok=True)
    known.to_parquet(OUT / "solar_known.parquet", index=False)
    tz.to_parquet(OUT / "solar_tzsam.parquet", index=False)
    print(f"  [solar] {len(known)} known farms of 5 MW or more (Cirata {'in' if cirata.exists() else 'out'}); "
          f"{len(tz)} TZ-SAM polygons")


# ── mine footprints by province, commodity and year (D17; descriptive only) ───────────────────────────
def _esri_polygon(rings: list):
    """ArcGIS JSON rings to a shapely geometry: clockwise rings are outer boundaries, the others holes."""
    from shapely.geometry import Polygon, MultiPolygon
    from shapely.geometry.polygon import orient
    outers, holes = [], []
    for r in rings:
        if len(r) < 4:
            continue
        poly = Polygon(r)
        (outers if not poly.exterior.is_ccw else holes).append(poly)
    if not outers:
        return None
    parts = []
    for o in outers:
        inner = [h.exterior.coords for h in holes if o.contains(h.representative_point())]
        parts.append(orient(Polygon(o.exterior.coords, inner)))
    g = parts[0] if len(parts) == 1 else MultiPolygon(parts)
    return g if g.is_valid else g.buffer(0)


def _commodity(s: str) -> str:
    s = str(s).lower()
    if "batubara" in s or "batu bara" in s or "coal" in s:
        return "coal"
    if "nikel" in s or "nickel" in s:
        return "nickel"
    return "other"


def build_mines() -> None:
    import glob
    import zipfile
    z = config.RAW / "mines" / config.XU_MINES["file"]
    zz = zipfile.ZipFile(z)
    tab = pd.read_csv(zz.open("polygon_year_damage_reclamation_74726.csv"), encoding="utf-8-sig")
    idn = tab[tab["country_name"] == "Indonesia"].copy()
    shp = next(n for n in zz.namelist() if n.endswith(".shp"))
    geo = gpd.read_file(f"zip://{z}!{shp}", where="country_na = 'Indonesia'")
    geo = geo[geo["Row"].isin(idn["polygon_id"])][["Row", "geometry"]]
    rep = geo.geometry.representative_point()
    geo["province_code"] = assign(rep.y.to_numpy(), rep.x.to_numpy(), provinces(), max_km=50)
    feats = []
    for f in sorted(glob.glob(str(config.RAW / "geoportal" / "permits" / "layer_0" / "page_*.json"))):
        feats += json.load(open(f)).get("features", [])
    permits = gpd.GeoDataFrame(
        {"komoditas": [x["attributes"].get("komoditas") for x in feats]},
        geometry=[_esri_polygon((x.get("geometry") or {}).get("rings") or []) for x in feats], crs="EPSG:4326")
    permits = permits[permits.geometry.notna() & ~permits.geometry.is_empty]
    permits["commodity"] = permits["komoditas"].map(_commodity)
    ea = "EPSG:6933"                                   # equal-area, for overlap areas
    ov = gpd.overlay(geo[["Row", "geometry"]].to_crs(ea), permits[["commodity", "geometry"]].to_crs(ea),
                     how="intersection", keep_geom_type=True)
    ov["a"] = ov.geometry.area
    best = (ov.groupby(["Row", "commodity"])["a"].sum().reset_index()
              .sort_values("a", ascending=False).drop_duplicates("Row"))
    geo = geo.merge(best[["Row", "commodity"]], on="Row", how="left")
    geo["commodity"] = geo["commodity"].fillna("no permit area")
    long = []
    for c in idn.columns:
        for kind in ("damage", "reclamation"):
            pre = f"{kind}_area_km2_"
            if c.startswith(pre):
                long.append(idn[["polygon_id", c]].rename(columns={c: "km2"}).assign(kind=kind, period=c[len(pre):]))
    long = pd.concat(long, ignore_index=True)
    long = long.merge(geo[["Row", "province_code", "commodity"]], left_on="polygon_id", right_on="Row")
    out = long.pivot_table(index=["province_code", "commodity", "period"], columns="kind", values="km2",
                           aggfunc="sum").reset_index()
    OUT.mkdir(parents=True, exist_ok=True)
    out.to_parquet(OUT / "mines_province_period.parquet", index=False)
    geo.drop(columns="geometry").merge(idn[["polygon_id", "area_km2_source", "status_source"]],
                                       left_on="Row", right_on="polygon_id").to_parquet(OUT / "mines_polygons.parquet",
                                                                                        index=False)
    print(f"  [mines] {len(geo)} Indonesian mine polygons; by commodity "
          f"{geo['commodity'].value_counts().to_dict()}; {out['period'].nunique()} periods")


def _later(name: str):
    def run() -> None:
        raise SystemExit(f"layer '{name}' is written once its inputs' layout is read on the research VM")
    return run


STEPS = {"sources": build_sources, "no2": build_no2, "lights": build_lights,
         "flares": build_flares, "solar": build_solar, "mines": build_mines}

if __name__ == "__main__":
    for step in (sys.argv[1:] or list(STEPS)):
        STEPS[step]()
    (OUT / "layers_written.json").write_text(json.dumps(sorted(p.name for p in OUT.glob("*.parquet"))))
