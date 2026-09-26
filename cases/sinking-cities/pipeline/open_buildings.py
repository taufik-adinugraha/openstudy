"""Google Open Buildings 2.5D Temporal, clipped: 2016 and 2023 (the years DRIVER_FEATURES use), each active
site's processing clip, the three bands (fractional count, height, presence) averaged to 20 m in the site's UTM
zone from the product's own overviews. Tiles are found through the product manifests.

Called from static_layers.py (layer open_buildings). Writes data/static/open_buildings_temporal/<site>_<year>.tif.
"""

from __future__ import annotations

import math

import requests

import config
from common import clip_box, utcnow

from osgeo import gdal, osr  # noqa: E402

gdal.UseExceptions()
API = "https://storage.googleapis.com/storage/v1/b/open-buildings-temporal-data/o"
PUB = "https://storage.googleapis.com/open-buildings-temporal-data/"
YEARS = ("2016_06_30", "2023_06_30")
RES = 20.0


def list_manifests() -> list[str]:
    names, tok = [], None
    while True:
        params = {"prefix": "v1/manifests/", "maxResults": 1000, "fields": "items(name),nextPageToken"}
        if tok:
            params["pageToken"] = tok
        d = requests.get(API, params=params, timeout=120).json()
        names += [i["name"] for i in d.get("items", [])]
        tok = d.get("nextPageToken")
        if not tok:
            return names


def utm_epsg(lon: float, lat: float) -> int:
    return (32600 if lat >= 0 else 32700) + int(math.floor((lon + 180) / 6)) + 1


def utm_box(site: str, epsg: int) -> tuple:
    w, s, e, n = clip_box(site)
    a = osr.SpatialReference()
    a.ImportFromEPSG(4326)
    a.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    b = osr.SpatialReference()
    b.ImportFromEPSG(epsg)
    ct = osr.CoordinateTransformation(a, b)
    pts = [ct.TransformPoint(w + (e - w) * i / 10, y)[:2] for i in range(11) for y in (s, n)]
    pts += [ct.TransformPoint(x, s + (n - s) * i / 10)[:2] for i in range(11) for x in (w, e)]
    xs, ys = zip(*pts)
    return (math.floor(min(xs) / RES) * RES, math.floor(min(ys) / RES) * RES,
            math.ceil(max(xs) / RES) * RES, math.ceil(max(ys) / RES) * RES)


def main(sites: list[str]) -> None:
    from static_layers import OUT, record
    d = OUT / "open_buildings_temporal"
    d.mkdir(parents=True, exist_ok=True)
    names = list_manifests()
    print(f"open_buildings: {len(names)} manifests listed", flush=True)
    cache: dict = {}
    for site in sites:
        w, s, e, n = clip_box(site)
        epsg = utm_epsg((w + e) / 2, (s + n) / 2)
        box = utm_box(site, epsg)
        zones = sorted({utm_epsg(x, y) for x in (w, e) for y in (s, n)})   # a clip may span two UTM zones
        for yr in YEARS:
            cands = [nm for nm in names if any(f"_EPSG_{z}_{yr}.json" in nm for z in zones)]
            tiles = []
            for nm in cands:
                zbox = utm_box(site, int(nm.split("_EPSG_")[1].split("_")[0]))
                if nm not in cache:
                    cache[nm] = requests.get(PUB + nm, timeout=120).json()
                man = cache[nm]
                prefix = man["uriPrefix"].replace("gs://open-buildings-temporal-data/", PUB)
                for ts in man.get("tilesets", []):
                    for src in ts.get("sources", []):
                        at, dim = src["affineTransform"], src["dimensions"]
                        x0, y1 = at["translateX"], at["translateY"]
                        x1 = x0 + at["scaleX"] * dim["width"]
                        y0 = y1 + at["scaleY"] * dim["height"]
                        if x1 > zbox[0] and x0 < zbox[2] and y1 > zbox[1] and y0 < zbox[3]:
                            tiles.append("/vsicurl/" + prefix + src["uris"][0])
            if not tiles:
                print(f"open_buildings {site} {yr}: no tiles in EPSG {epsg}", flush=True)
                record("open_buildings_temporal", f"{site}_{yr[:4]}", {"tiles": 0, "epsg": epsg, "when": utcnow()})
                continue
            out = d / f"{site}_{yr[:4]}.tif"
            gdal.Warp(str(out), tiles, format="GTiff", outputBounds=box, xRes=RES, yRes=RES, resampleAlg="average",
                      dstSRS=f"EPSG:{epsg}", creationOptions=["COMPRESS=DEFLATE", "PREDICTOR=3", "TILED=YES"],
                      warpMemoryLimit=128, multithread=False)
            record("open_buildings_temporal", out.name, {"tiles": len(tiles), "epsg": epsg, "year": yr,
                                                          "resolution_m": RES, "resampling": "average",
                                                          "made": utcnow(), "bytes": out.stat().st_size,
                                                          "manifests": cands})
            print(f"open_buildings {site} {yr}: {len(tiles)} tiles -> {out.stat().st_size} bytes", flush=True)


if __name__ == "__main__":
    from static_layers import ACTIVE
    main(ACTIVE)
