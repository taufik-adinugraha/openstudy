"""Static layers, clipped to each active site's processing clip (sources.py lists licences and citations).

    python static_layers.py [layer ...]     # default: every layer except open_buildings
    layers: natural_earth geoboundaries ghsl io_lulc gedtm30 worldpop osm_industrial open_buildings

Writes data/static/<layer>/... and appends to data/static/manifest.json (URL, download time, bytes, sha256).
Nothing is resampled except where noted (Open Buildings is averaged to 20 m from its 0.5 m tiles).
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import tempfile
import time
import zipfile

import requests

import config
from common import GEDTM30, clip_box, io_tile, utcnow, write_json

from osgeo import gdal, osr  # noqa: E402

gdal.UseExceptions()
OUT = config.DATA / "static"
MAN = OUT / "manifest.json"
ACTIVE = list(config.SITES)          # narrowed by --sites; the four amended sites resumed on 2026-09-26
S = requests.Session()
S.headers["User-Agent"] = "openstudy-sinking-cities/0.1"


def manifest() -> dict:
    return json.loads(MAN.read_text()) if MAN.exists() else {"layers": {}}


def record(layer: str, key: str, info: dict) -> None:
    m = manifest()
    m.setdefault("layers", {}).setdefault(layer, {})[key] = info
    m["written"] = utcnow()
    write_json(MAN, m)


def download(url: str, dst: str) -> dict:
    h = hashlib.sha256()
    n = 0
    with S.get(url, stream=True, timeout=600) as r:
        r.raise_for_status()
        with open(dst, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
                h.update(chunk)
                n += len(chunk)
    return {"url": url, "downloaded": utcnow(), "bytes": n, "sha256": h.hexdigest()}


def translate_4326(src: str, dst: str, site: str, pred: int = 2) -> None:
    w, s, e, n = clip_box(site)
    gdal.Translate(dst, src, format="GTiff", projWin=[w, n, e, s],
                   creationOptions=["COMPRESS=DEFLATE", f"PREDICTOR={pred}", "TILED=YES"])


def natural_earth() -> None:
    d = OUT / "natural_earth"
    d.mkdir(parents=True, exist_ok=True)
    for nm in ("ne_10m_coastline", "ne_10m_land"):
        info = download(f"https://naciscdn.org/naturalearth/10m/physical/{nm}.zip", str(d / f"{nm}.zip"))
        record("natural_earth_10m", nm, info)
        print(nm, info["bytes"], flush=True)


def geoboundaries() -> None:
    d = OUT / "geoboundaries"
    d.mkdir(parents=True, exist_ok=True)
    meta = S.get("https://www.geoboundaries.org/api/current/gbOpen/IDN/ADM2/", timeout=60).json()
    info = download(meta["gjDownloadURL"], str(d / "geoBoundaries-IDN-ADM2.geojson"))
    info.update({k: meta.get(k) for k in ("boundaryLicense", "boundarySource", "boundaryYearRepresented",
                                          "admUnitCount", "buildDate", "boundaryID")})
    (d / "api_metadata.json").write_text(json.dumps(meta, indent=1))
    record("geoboundaries_idn_adm2", "IDN_ADM2", info)
    print("geoboundaries", info["bytes"], info["boundaryLicense"], flush=True)


def ghsl() -> None:
    base = ("https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_BUILT_S_GLOBE_R2023A/"
            "GHS_BUILT_S_E2020_GLOBE_R2023A_4326_3ss/V1-0/tiles/")
    d = OUT / "ghsl_built_s_2020_3ss"
    d.mkdir(parents=True, exist_ok=True)
    # 10-degree tiles: column c spans lon -180.008 + (c-1)*10; row r spans lat 89.1 - (r-1)*10 downwards
    need: dict = {}
    for site in ACTIVE:
        w, s, e, n = clip_box(site)
        for lon in (w, e):
            for lat in (s, n):
                c = int(math.floor((lon + 180.0079) / 10)) + 1
                r = int(math.floor((89.0996 - lat) / 10)) + 1
                need.setdefault((r, c), set()).add(site)
    for (r, c), sites in sorted(need.items()):
        nm = f"GHS_BUILT_S_E2020_GLOBE_R2023A_4326_3ss_V1_0_R{r}_C{c}"
        with tempfile.TemporaryDirectory(dir=OUT) as tmp:
            zp = os.path.join(tmp, nm + ".zip")
            info = download(base + nm + ".zip", zp)
            with zipfile.ZipFile(zp) as z:
                tif = z.extract(nm + ".tif", tmp)
            record("ghsl_built_s_2020_3ss", nm, info)
            for site in sorted(sites):
                out = d / f"{site}_{nm[-7:].strip('_')}.tif"
                translate_4326(tif, str(out), site)
                print("ghsl", nm, site, out.stat().st_size, flush=True)
    # sites whose clip spans two tiles get a mosaic
    for site in ACTIVE:
        parts = sorted(str(p) for p in d.glob(f"{site}_R*.tif"))
        if parts:
            vrt = gdal.BuildVRT("/vsimem/m.vrt", parts)
            translate_4326(vrt, str(d / f"{site}.tif"), site)
            vrt = None


def io_lulc() -> None:
    d = OUT / "io_lulc"
    d.mkdir(parents=True, exist_ok=True)
    for year in (2017, 2020, 2023):
        for site in ACTIVE:
            w, s, e, n = clip_box(site)
            tiles = sorted({io_tile(x, y, year) for x in (w, e) for y in (s, n)})
            for t in tiles:
                ds = gdal.Open(t)
                srs = osr.SpatialReference(wkt=ds.GetProjection())
                src4326 = osr.SpatialReference()
                src4326.ImportFromEPSG(4326)
                src4326.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
                ct = osr.CoordinateTransformation(src4326, srs)
                xs, ys = [], []
                for i in range(11):
                    for lon, lat in ((w + (e - w) * i / 10, s), (w + (e - w) * i / 10, n),
                                     (w, s + (n - s) * i / 10), (e, s + (n - s) * i / 10)):
                        x, y, _ = ct.TransformPoint(lon, lat)
                        xs.append(x)
                        ys.append(y)
                gt = ds.GetGeoTransform()
                x0, x1 = max(min(xs), gt[0]), min(max(xs), gt[0] + gt[1] * ds.RasterXSize)
                y1, y0 = min(max(ys), gt[3]), max(min(ys), gt[3] + gt[5] * ds.RasterYSize)
                if x1 <= x0 or y1 <= y0:
                    continue
                tn = os.path.basename(t).split("_")[0]
                out = d / f"{site}_{year}_{tn}.tif"
                gdal.Translate(str(out), ds, format="GTiff", projWin=[x0, y1, x1, y0],
                               creationOptions=["COMPRESS=DEFLATE", "TILED=YES"])
                record("io_lulc", out.name, {"source": t.replace("/vsis3/", "s3://"), "clipped": utcnow(),
                                             "bytes": out.stat().st_size})
                print("io", out.name, out.stat().st_size, flush=True)


def gedtm30() -> None:
    d = OUT / "gedtm30"
    d.mkdir(parents=True, exist_ok=True)
    for site in ACTIVE:
        out = d / f"{site}.tif"
        translate_4326(GEDTM30, str(out), site, pred=3)
        record("gedtm30", out.name, {"source": GEDTM30.replace("/vsicurl/", ""), "clipped": utcnow(),
                                     "bytes": out.stat().st_size, "units": "metres above EGM2008 (scale tag ignored)"})
        print("gedtm30", site, out.stat().st_size, flush=True)


def worldpop() -> None:
    d = OUT / "worldpop_r2025a_2020"
    d.mkdir(parents=True, exist_ok=True)
    by_iso: dict = {}
    for site in ACTIVE:
        by_iso.setdefault(config.SITES[site]["iso3"], []).append(site)
    for iso, sites in by_iso.items():
        url = (f"https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2020/{iso}/v1/100m/constrained/"
               f"{iso.lower()}_pop_2020_CN_100m_R2025A_v1.tif")
        with tempfile.TemporaryDirectory(dir=OUT) as tmp:
            f = os.path.join(tmp, os.path.basename(url))
            info = download(url, f)
            record("worldpop_r2025a", iso, info)
            for site in sites:
                out = d / f"{site}.tif"
                translate_4326(f, str(out), site, pred=3)
                print("worldpop", iso, site, out.stat().st_size, flush=True)


def osm_industrial() -> None:
    d = OUT / "osm_industrial"
    d.mkdir(parents=True, exist_ok=True)
    for site in ACTIVE:
        w, s, e, n = clip_box(site)
        q = (f"[out:json][timeout:300];(way[\"landuse\"=\"industrial\"]({s},{w},{n},{e});"
             f"relation[\"landuse\"=\"industrial\"]({s},{w},{n},{e}););out geom;")
        for attempt in range(3):
            r = S.post("https://overpass-api.de/api/interpreter", data={"data": q}, timeout=400)
            if r.status_code == 200:
                break
            time.sleep(60)
        r.raise_for_status()
        out = d / f"{site}.json"
        out.write_bytes(r.content)
        n_el = len(r.json().get("elements", []))
        record("osm_industrial", site, {"url": "https://overpass-api.de/api/interpreter", "query": q,
                                        "downloaded": utcnow(), "bytes": len(r.content),
                                        "sha256": hashlib.sha256(r.content).hexdigest(), "elements": n_el,
                                        "osm_base": r.json().get("osm3s", {}).get("timestamp_osm_base")})
        print("osm", site, n_el, flush=True)
        time.sleep(10)


LAYERS = {"natural_earth": natural_earth, "geoboundaries": geoboundaries, "ghsl": ghsl, "io_lulc": io_lulc,
          "gedtm30": gedtm30, "worldpop": worldpop, "osm_industrial": osm_industrial}

def area_deg2(sites) -> float:
    return sum((clip_box(k)[2] - clip_box(k)[0]) * (clip_box(k)[3] - clip_box(k)[1]) for k in sites)


# rough size of each layer on disk, GB per square degree of clip (measured on the first eight sites)
GB_PER_DEG2 = {"natural_earth": 0.0, "geoboundaries": 0.0, "ghsl": 0.005, "io_lulc": 0.02, "gedtm30": 0.02,
               "worldpop": 0.005, "osm_industrial": 0.005, "open_buildings": 0.55}

if __name__ == "__main__":
    import disk_guard
    OUT.mkdir(parents=True, exist_ok=True)
    args = sys.argv[1:]
    if "--sites" in args:
        i = args.index("--sites")
        ACTIVE[:] = args[i + 1].split(",")
        del args[i:i + 2]
    want = args or list(LAYERS)
    for layer in want:
        est = GB_PER_DEG2.get(layer, 0.05) * area_deg2(ACTIVE)
        if not disk_guard.room_for(est):
            print(f"-- {layer} deferred: about {est:.2f} GB would leave less than the 3 GB floor", flush=True)
            record(layer, "_deferred_" + "_".join(ACTIVE), {"estimate_gb": round(est, 2), "when": utcnow(),
                                                            "free_gb": round(disk_guard.free_gb(), 2)})
            continue
        if layer == "open_buildings":
            import open_buildings
            open_buildings.main(ACTIVE)
            continue
        print(f"== {layer}", flush=True)
        try:
            LAYERS[layer]()
        except Exception as e:  # noqa: BLE001 (one layer failing must not stop the others)
            print(f"!! {layer} failed: {e}", flush=True)
            record(layer, "_error", {"error": str(e)[:500], "when": utcnow()})
