"""Data, once (spec "Operations"): restore the old case's tiles and fetch what the revamp adds.

    python3 -I pipeline/rv_fetch.py restore|glad|drivers|mapbiomas|boundaries|all

- restore:    the old case's tiles (tcl30, primary, peat, palm, radd) and adm1.parquet, read-only from the backup
              bucket with the VM's write-once key.
- glad:       GLAD forest loss due to fire, the SEA-AUS certainty mosaic (Tyukavina et al. 2022, 2001-25 release).
- drivers:    Sims et al. 2025 drivers of forest loss v1.3 (Zenodo 19485190), md5 checked.
- mapbiomas:  MapBiomas Indonesia land cover Collection 5, 2018 and 2025 (public bucket), md5 checked.
- boundaries: provinces as a GeoPackage (from the old case's GeoParquet) and regencies with their province.
- radd_sign, radd_latest: M-6's one pull of the latest RADD version (spec "The GFW key"), never for a check.
              radd_sign runs on the laptop, which holds GFW_API_KEY, and writes the presigned tile URLs;
              radd_latest downloads them on the VM. The key never leaves the laptop.

Each step writes a manifest next to its files. Nothing is overwritten once complete.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rv_common as rc  # noqa: E402

KEY = Path.home() / ".config/gcp/openstudy-backup.json"
RCLONE = ["rclone", "--gcs-service-account-file", str(KEY), "--gcs-bucket-policy-only"]


def curl(url: str, dest: Path, size: int | None = None) -> None:
    """Resumable download with curl's own User-Agent (Zenodo refuses browser-like agents)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and (size is None or dest.stat().st_size == size):
        return
    part = dest.with_name(dest.name + ".part")
    for attempt in range(6):
        r = subprocess.run(["curl", "-fsSL", "--retry", "5", "--retry-delay", "15", "--connect-timeout", "60",
                            "-C", "-", "-o", str(part), url], capture_output=True, text=True)
        if r.returncode == 0 and (size is None or part.stat().st_size == size):
            part.rename(dest)
            return
        rc.log(f"  retry {attempt + 1} {url}: rc={r.returncode} {r.stderr.strip()[:200]}")
        if r.returncode in (22, 33, 36) and part.exists():
            part.unlink()
    raise RuntimeError(f"download failed: {url}")


def restore() -> None:
    man = {"source": rc.BUCKET_OLD.replace(":gcs:", "gs://"), "note": "the old case's files, copied read-only",
           "files": {}}
    for layer in ("tcl30", "primary", "peat", "palm", "radd"):
        dest = rc.RAW / layer
        dest.mkdir(parents=True, exist_ok=True)
        subprocess.run(RCLONE + ["copy", f"{rc.BUCKET_OLD}/raw/{layer}", str(dest)], check=True)
        for p in sorted(dest.glob("*.tif")):
            man["files"][f"{layer}/{p.name}"] = {"bytes": p.stat().st_size, "md5": rc.md5_file(p)}
        rc.log(f"  {layer}: {len(list(dest.glob('*.tif')))} tiles")
    subprocess.run(RCLONE + ["copy", f"{rc.BUCKET_OLD}/adm1.parquet", str(rc.DATA)], check=True)
    subprocess.run(RCLONE + ["copy", f"{rc.BUCKET_OLD}/manifest.json", str(rc.RAW / "old_case")], check=True)
    man["files"]["adm1.parquet"] = {"bytes": rc.ADM1_PARQUET.stat().st_size, "md5": rc.md5_file(rc.ADM1_PARQUET)}
    rc.write_json(rc.RAW / "restore_manifest.json", man)


def glad() -> None:
    dest = rc.RAWV / "glad_fire" / Path(rc.GLAD_FIRE_URL).name
    h = subprocess.run(["curl", "-sIL", rc.GLAD_FIRE_URL], capture_output=True, text=True).stdout
    size = [int(line.split(":")[1]) for line in h.lower().splitlines() if line.startswith("content-length")]
    curl(rc.GLAD_FIRE_URL, dest, size[-1] if size else None)
    rc.write_json(dest.parent / "manifest.json", {
        "dataset": "Global forest loss due to fire, 2001-2025, SEA-AUS certainty mosaic (codes 1 non-fire, 2-4 fire "
                   "low-high certainty, 0 no data)",
        "cite": "Tyukavina et al. 2022, Front. Remote Sens. doi:10.3389/frsen.2022.825190", "licence": "CC BY 4.0",
        "url": rc.GLAD_FIRE_URL, "bytes": dest.stat().st_size, "md5": rc.md5_file(dest), "retrieved": rc.utc_now()})
    rc.log(f"  glad fire: {dest.stat().st_size / 1e9:.2f} GB")


def drivers() -> None:
    dest = rc.RAWV / "drivers" / rc.SIMS["name"]
    curl(rc.SIMS["url"], dest, rc.SIMS["bytes"])
    got = rc.md5_file(dest)
    if got != rc.SIMS["md5"]:
        dest.unlink()
        raise SystemExit(f"drivers md5 {got} != {rc.SIMS['md5']}")
    rc.write_json(dest.parent / "manifest.json", {
        "dataset": "Global drivers of forest loss at 1 km, 2001-2025, v1.3", "doi": "Zenodo record 19485190",
        "cite": "Sims et al. 2025, Environ. Res. Lett. doi:10.1088/1748-9326/add606", "licence": "CC BY 4.0",
        "url": rc.SIMS["url"], "bytes": dest.stat().st_size, "md5": got, "retrieved": rc.utc_now()})


def mapbiomas() -> None:
    import base64
    import hashlib
    url = rc.MB_LIST.format(p="initiatives/indonesia/lulc/collection_5/coverage/")
    listing = json.loads(subprocess.run(["curl", "-fsSL", "--retry", "5", url], capture_output=True, text=True,
                                        check=True).stdout)
    items = {it["name"].rsplit("/", 1)[-1]: it for it in listing.get("items", [])}
    folder = rc.RAWV / "mapbiomas"
    man = {"dataset": "MapBiomas Indonesia land cover, Collection 5", "licence": "CC BY-SA 4.0 (statistics only)",
           "credit": "MapBiomas Indonesia (https://mapbiomas.id)", "files": {}}
    for y in (rc.KF4["before_year"], rc.KF4["after_year"]):
        u = rc.MB_LULC.format(y=y)
        name = u.rsplit("/", 1)[-1]
        meta = items[name]
        p = folder / name
        curl(u, p, int(meta["size"]))
        h = hashlib.md5()
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 22), b""):
                h.update(chunk)
        got = base64.b64encode(h.digest()).decode()
        if got != meta["md5Hash"]:
            p.unlink()
            raise SystemExit(f"md5 mismatch {name}")
        man["files"][name] = {"url": u, "bytes": int(meta["size"]), "md5_b64": got,
                              "object_updated": meta.get("updated"), "retrieved": rc.utc_now()}
        rc.log(f"  mapbiomas {name} ok")
    rc.write_json(folder / "manifest.json", man)


def boundaries() -> None:
    """Provinces to a GeoPackage with a raster id; regencies with the province holding their representative point."""
    import pyarrow.parquet as pq
    from osgeo import gdal, ogr, osr
    gdal.UseExceptions()
    ogr.UseExceptions()
    names = rc.province_names()
    t = pq.read_table(rc.ADM1_PARQUET).to_pydict()
    got = sorted(t["province"])
    if got != sorted(names):
        raise SystemExit(f"province names differ from rv_common.ISLANDS: {sorted(set(got) ^ set(names))}")
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(4326)
    srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    out = rc.OUT / "boundaries.gpkg"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    ds = ogr.GetDriverByName("GPKG").CreateDataSource(str(out))
    lyr = ds.CreateLayer("adm1", srs, ogr.wkbMultiPolygon)
    for f in (ogr.FieldDefn("pid", ogr.OFTInteger), ogr.FieldDefn("province", ogr.OFTString),
              ogr.FieldDefn("island", ogr.OFTString)):
        lyr.CreateField(f)
    geoms = {}
    for name, wkb in zip(t["province"], t["geometry"]):
        g = ogr.CreateGeometryFromWkb(bytes(wkb))
        geoms[name] = g
        feat = ogr.Feature(lyr.GetLayerDefn())
        feat.SetField("pid", names.index(name) + 1)
        feat.SetField("province", name)
        feat.SetField("island", rc.island_of(name))
        feat.SetGeometry(ogr.ForceToMultiPolygon(g))
        lyr.CreateFeature(feat)
    # regencies: geoBoundaries ADM2 2020 (519 units), each given the province holding its representative point
    src = ogr.Open(str(rc.ADM2_GEOJSON))
    sl = src.GetLayer()
    lyr2 = ds.CreateLayer("adm2", srs, ogr.wkbMultiPolygon)
    for f in (ogr.FieldDefn("rid", ogr.OFTInteger), ogr.FieldDefn("regency", ogr.OFTString),
              ogr.FieldDefn("shapeID", ogr.OFTString), ogr.FieldDefn("province", ogr.OFTString)):
        lyr2.CreateField(f)
    rows, rid = [], 0
    for feat in sl:
        g = feat.GetGeometryRef().Clone()
        pt = g.PointOnSurface()
        prov = [n for n, pg in geoms.items() if pg.Contains(pt)]
        rid += 1
        o = ogr.Feature(lyr2.GetLayerDefn())
        o.SetField("rid", rid)
        o.SetField("regency", feat.GetField("shapeName"))
        o.SetField("shapeID", feat.GetField("shapeID"))
        o.SetField("province", prov[0] if prov else "")
        o.SetGeometry(ogr.ForceToMultiPolygon(g))
        lyr2.CreateFeature(o)
        rows.append({"rid": rid, "regency": feat.GetField("shapeName"), "shapeID": feat.GetField("shapeID"),
                     "province": prov[0] if prov else ""})
    ds = None
    missing = [r["regency"] for r in rows if not r["province"]]
    rc.write_json(rc.OUT / "regencies.json", {
        "source": "geoBoundaries gbOpen IDN ADM2, 2020 vintage (the night-lights case's file)", "units": rows,
        "without_province": missing})
    named = {n for u in rc.F1_UNITS.values() for n in u["regencies"] + u.get("exclude", ())}
    named |= set(rc.F1_UNITS["Merauke"]["control"])
    have = {r["regency"] for r in rows}
    if named - have:
        raise SystemExit(f"named regencies missing from the ADM2 file: {sorted(named - have)}")
    rc.log(f"  boundaries: 34 provinces, {len(rows)} regencies ({len(missing)} without a province)")


RADD_LATEST = rc.RAWV / "radd_latest"


def radd_sign() -> None:
    """Laptop: the latest RADD version's presigned tile URLs (GFW answers download/geotiff with a 307 to S3)."""
    import http.client
    key = os.environ.get("GFW_API_KEY", "")
    env = rc.REPO / ".env"
    if not key and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("GFW_API_KEY="):
                key = line.split("=", 1)[1].strip().strip("'\"")
    if not key:
        raise SystemExit("GFW_API_KEY is not set")

    def get(path: str):
        c = http.client.HTTPSConnection("data-api.globalforestwatch.org", timeout=120)
        c.request("GET", path, headers={"x-api-key": key})          # lowercase, as GFW wants it
        r = c.getresponse()
        return r.status, r.getheader("Location"), r.read()

    status, _, body = get("/dataset/wur_radd_alerts")
    if status != 200:
        raise SystemExit(f"GFW dataset listing: HTTP {status}")
    version = sorted(json.loads(body)["data"]["versions"])[-1]
    urls, absent = {}, []
    for t in rc.TILES:
        status, loc, _ = get(f"/dataset/wur_radd_alerts/{version}/download/geotiff"
                             f"?grid=10/100000&tile_id={t}&pixel_meaning=date_conf")
        if status in (301, 302, 307, 308) and loc:
            urls[t] = loc
        else:
            absent.append(t)
            rc.log(f"  {t}: HTTP {status}, no tile")
    rc.write_json(RADD_LATEST / "urls.json", {"version": version, "signed": rc.utc_now(), "urls": urls,
                                              "absent": absent})
    rc.log(f"  radd {version}: {len(urls)} tiles signed (the URLs are not printed)")


def radd_latest() -> None:
    """VM: download what radd_sign listed, then delete the signed URLs."""
    signed = json.loads((RADD_LATEST / "urls.json").read_text())
    man = {"dataset": "RADD forest disturbance alerts (GFW wur_radd_alerts)", "version": signed["version"],
           "pixel_meaning": "date_conf", "grid": "10/100000", "licence": "CC BY 4.0",
           "cite": "Reiche et al. 2021, Environ. Res. Lett. doi:10.1088/1748-9326/abd0a8",
           "use": "M-6 only (spec: never for a check)", "signed": signed["signed"], "absent": signed["absent"],
           "tiles": {}}
    for t, u in signed["urls"].items():
        dest = RADD_LATEST / f"{t}.tif"
        part = dest.with_name(dest.name + ".part")
        r = subprocess.run(["curl", "-fsSL", "--retry", "5", "--retry-delay", "15", "-C", "-", "-o", str(part), u],
                           capture_output=True, text=True)
        if r.returncode == 22 and "404" in r.stderr:             # presigned but never written: an all-ocean tile
            part.unlink(missing_ok=True)
            man["absent"].append(t)
            continue
        if r.returncode != 0:
            raise SystemExit(f"radd {t}: curl rc={r.returncode} (rerun radd_sign if the URLs expired)")
        part.rename(dest)
        man["tiles"][t] = {"bytes": dest.stat().st_size, "md5": rc.md5_file(dest)}
        rc.log(f"  radd {t}: {dest.stat().st_size / 1e6:.0f} MB")
    man["retrieved"] = rc.utc_now()
    rc.write_json(RADD_LATEST / "manifest.json", man)
    (RADD_LATEST / "urls.json").unlink()


if __name__ == "__main__":
    steps = sys.argv[1:] or ["all"]
    if steps == ["all"]:
        steps = ["restore", "boundaries", "glad", "drivers", "mapbiomas"]
    for s in steps:
        rc.log(f"fetch {s}")
        {"restore": restore, "glad": glad, "drivers": drivers, "mapbiomas": mapbiomas,
         "boundaries": boundaries, "radd_sign": radd_sign, "radd_latest": radd_latest}[s]()
