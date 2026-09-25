"""The units of each region: districts inside the region's provinces, from geoBoundaries gbOpen.

For each new region the parent layer (provinces) and the unit layer (districts; municipalities
in the Philippines, whose geoBoundaries ADM2 is the province) are fetched from the geoBoundaries
API, read only inside the region's box, and each unit is given the province its representative
point falls in. Units outside the listed provinces are dropped. The licence, source and build
date geoBoundaries states for each layer are recorded beside the unit list.

Java is the el-nino case's regencies (BPS codes, the poverty case's adm2), reused as they are.

Writes data/units.parquet (GeoParquet, one row per unit) and data/units.json (the unit lists,
counts, licences, and any listed province with no unit, which stops the run).
"""

from __future__ import annotations

import json
import time

import requests

from config import EL_NINO, GEOBOUNDARIES_API, NEW_REGIONS, RAW, REGIONS, DATA

GB = RAW / "geoboundaries"
LICENCE_KEYS = ("boundaryLicense", "licenseDetail", "licenseSource", "boundarySource", "boundaryYearRepresented",
                "buildDate", "sourceDataUpdateDate", "boundaryID", "gjDownloadURL")


def fetch(layer: str) -> tuple[object, dict]:
    iso3, level = layer.split("/")
    f = GB / f"{iso3}-{level}.geojson"
    m = GB / f"{iso3}-{level}.meta.json"
    if not m.exists():
        for k in range(5):
            try:
                meta = requests.get(GEOBOUNDARIES_API.format(iso3=iso3, level=level), timeout=120).json()
                break
            except Exception:                                                  # noqa: BLE001
                time.sleep(5 * (k + 1))
        else:
            raise SystemExit(f"geoBoundaries API did not answer for {layer}")
        m.write_text(json.dumps({k: meta.get(k) for k in LICENCE_KEYS}, indent=1))
    meta = json.loads(m.read_text())
    if not f.exists() or f.stat().st_size < 1000:
        r = requests.get(meta["gjDownloadURL"], timeout=600)
        r.raise_for_status()
        f.write_bytes(r.content)
    return f, meta


def read(path, box):
    import os

    import geopandas as gpd

    os.environ["OGR_GEOJSON_MAX_OBJ_SIZE"] = "0"      # PHL and THA features exceed GDAL's 200 MB default

    return gpd.read_file(path, bbox=box, engine="pyogrio").to_crs(4326)


def region_units(key: str):
    import geopandas as gpd

    reg = REGIONS[key]
    pf, pmeta = fetch(reg["gb"]["parent"])
    uf, umeta = fetch(reg["gb"]["unit"])
    parents = read(pf, reg["box"])
    parents["shapeName"] = parents["shapeName"].str.strip()
    parents = parents[parents["shapeName"].isin(reg["provinces"])]
    missing = sorted(set(reg["provinces"]) - set(parents["shapeName"]))
    if missing:
        raise SystemExit(f"{key}: provinces not in {reg['gb']['parent']}: {missing}")
    units = read(uf, reg["box"])
    pts = units.copy()
    pts["geometry"] = units.geometry.representative_point()
    j = gpd.sjoin(pts, parents[["shapeName", "geometry"]].rename(columns={"shapeName": "province"}),
                  predicate="within", how="inner")
    units = units.loc[j.index].copy()
    units["province"] = j["province"].to_numpy()
    units["unit_id"] = key + ":" + units["shapeID"].astype(str)
    units["name"] = units["shapeName"].str.strip()
    units["region"] = key
    units["country"] = reg["country"]
    units["level"] = reg["gb"]["unit"]
    units["source"] = "geoBoundaries gbOpen " + reg["gb"]["unit"]
    units["licence"] = umeta["boundaryLicense"]
    units["flag"] = units["province"].map(reg.get("flag", {})).fillna("")
    w, s, e, n = reg["box"]
    b = units.geometry.bounds
    out = units[(b.minx < w) | (b.miny < s) | (b.maxx > e) | (b.maxy > n)]
    if len(out):
        print(f"  {key}: units leave the box {reg['box']}: {out['name'].tolist()} {out.geometry.bounds.values.round(2).tolist()}")
        LEAVE.append(key)
    empty = sorted(set(reg["provinces"]) - set(units["province"]))
    if empty:
        raise SystemExit(f"{key}: provinces with no unit: {empty}")
    cols = ["unit_id", "region", "country", "province", "name", "level", "source", "licence", "flag", "geometry"]
    return units[cols].reset_index(drop=True), {"parent": {"layer": reg["gb"]["parent"], **pmeta},
                                                "unit": {"layer": reg["gb"]["unit"], **umeta}}


# Fixed 2026-09-26 after the checks had run: the boundary file el-nino-rice's regency list is built on
# carries two reservoirs (Waduk Cirata, Wadung Kedungombo) and a forest area (Hutan) as if they were
# regencies. They are dropped here, as the other cases drop them (el-nino-rice export_web NOT_REGENCY),
# leaving Java's regencies and cities (kabupaten and kota).
NOT_REGENCY = ("Waduk", "Wadung", "Hutan")
# Java's layer, as el-nino-rice records it
JAVA_BOUNDARIES = {"boundarySource": "HDX COD-AB Indonesia administrative boundaries (OCHA; source BPS)",
                   "boundaryLicense": "CC BY-IGO", "boundaryYearRepresented": "2020-04-08",
                   "url": "https://data.humdata.org/dataset/cod-ab-idn", "note": "simplified for the web",
                   "layer": "Java regencies and cities (kabupaten and kota)"}


def java_units():
    import geopandas as gpd

    regs = __import__("pandas").read_parquet(EL_NINO / "regencies.parquet")
    regs = regs[regs["province"].isin(REGIONS["java"]["provinces"])]
    g = gpd.read_parquet(EL_NINO / "inputs" / "adm2.parquet")
    g["bps_code"] = g["bps_code"].astype(str)
    g = g.merge(regs[["bps_code", "province"]], on="bps_code").to_crs(4326)
    g["unit_id"] = "java:" + g["bps_code"]
    g["name"] = g["name"].astype(str)
    g = g[~g["name"].str.split().str[0].isin(NOT_REGENCY)]
    g["region"], g["country"], g["level"] = "java", "Indonesia", "regencies and cities (kabupaten and kota)"
    g["source"] = "el-nino-rice (poverty-map adm2, BPS codes)"
    g["licence"] = "as recorded by cases/poverty-map (BPS / Indonesia Geospasial)"
    g["flag"] = ""
    cols = ["unit_id", "region", "country", "province", "name", "level", "source", "licence", "flag", "geometry"]
    return g[cols].reset_index(drop=True)


LEAVE: list[str] = []


def main() -> None:
    import geopandas as gpd
    import pandas as pd

    GB.mkdir(parents=True, exist_ok=True)
    parts, meta = [java_units()], {"java": {"unit": dict(JAVA_BOUNDARIES), "not_regency_dropped": list(NOT_REGENCY)}}
    for key in NEW_REGIONS:
        u, m = region_units(key)
        parts.append(u)
        meta[key] = m
        print(f"  {key}: {len(u)} units in {u['province'].nunique()} provinces")
    if LEAVE:
        raise SystemExit(f"units leave their box in {LEAVE}: widen config.REGIONS[...]['box']")
    units = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=4326)
    units.to_parquet(DATA / "units.parquet", index=False)
    summary = {}
    for key, g in units.groupby("region", sort=False):
        summary[key] = {"name": REGIONS[key]["name"], "country": REGIONS[key]["country"], "units": len(g),
                        "provinces": {p: int(n) for p, n in g["province"].value_counts().sort_index().items()},
                        "layers": meta[key],
                        "flags": {p: f for p, f in REGIONS[key].get("flag", {}).items()},
                        "unit_list": g[["unit_id", "name", "province"]].values.tolist()}
    (DATA / "units.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))
    print(f"  {len(units)} units in {units['region'].nunique()} regions")


if __name__ == "__main__":
    main()
