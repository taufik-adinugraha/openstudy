"""Land track (measurements TN-1 to TN-3, spec/revamp-2026-10.md): every input put on ONE grid, the ministry map
tiles' own grid (1/1200 degree, about 93 m; origin 94.8 E, 9.1 S; 2,048-pixel tiles), tile by tile.

    python3 -I pipeline/land_grid.py oilpalm      # pick the oil-palm tiles over the study box out of the zips; VRTs
    python3 -I pipeline/land_grid.py mcd          # MCD64A1: burned at least once in each calendar year 2012-2026
    python3 -I pipeline/land_grid.py s2 <year>    # unpack one Sentinel-2 annual map (2019 or 2023) for the warps
    python3 -I pipeline/land_grid.py base         # per tile: forest estate, customary forest, moratorium, peat, oil palm
    python3 -I pipeline/land_grid.py s2tiles <year>
    python3 -I pipeline/land_grid.py mcdtiles

The heavy steps (base, s2tiles, mcdtiles) run under the VM's lock. Outputs, one file per land tile and layer group,
rows north to south as in the map images, in data/raw/land/grid/<group>/<col>_<row>.npz:

base
- fn (uint8): the forest-estate function as drawn: 1 conservation (KK), 2 protection (HL), 3 permanent production (HP),
  4 limited production (HPT), 5 convertible production (HPK), 6 other-use land (APL), 7 water, 8 marine conservation,
  9 undefined, 0 nothing drawn (sea or another country), 15 any other colour (counted; none expected).
- flags (uint8): bit 0 customary forest, 1 KHG peat unit (the national 1:250,000 map, khg_ar_250k, fetched by
  land_fetch_khg.py), 2 moratorium peat, 3 moratorium primary forest, 4 GFW peat composite, 5 PEATGRIDS peat, 6 the
  partial 1:50,000 KHG remapping (khg_ar_50k; kept for the record, not used). Outline pixels (black) of the
  customary-forest and peat-unit layers count as part of the area they outline. (Base files made before the national
  KHG map was fetched are brought up to date by `khgpatch`, which reads the two KHG layers the same way.)
- op19, op21 (uint8): oil palm, 0 none, 1 industrial (large-plantation pattern), 2 smallholder (small-farm pattern):
  Descals et al. 2021 (2019) and Descals et al. 2024 (extent 2016-2021); each 93 m cell takes the most common 10 m
  class inside it.
- geo (uint8): bits 0-2 the D-F7 land class without permits (1 large-plantation-pattern oil palm, 2 small-farm-pattern
  oil palm, 3 customary forest, 4 conservation and protection forest, 5 production forest, 6 other-use land and all
  else; 0 = not mapped land), bit 3 forest estate, bit 4 conservation or protection, bit 5 production.
s2 / <year>: s2 (uint8) = share of the cell's 20 m pixels burned that year (Gaveau, Descals and Salim 2026) x 200.
mcd: mcd (uint16) = bit (year - 2012) set when the MCD64A1 500 m pixel holding the cell's centre burned that year.

Rules kept: the ministry tiles are read as images only (no feature information, no vector rebuilt, nothing
republished); everything leaves this script as per-tile rasters that only land_measure.py turns into totals.
"""
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from osgeo import gdal

gdal.UseExceptions()
gdal.SetConfigOption("GDAL_NUM_THREADS", "1")
gdal.SetCacheMax(256 * 1024 * 1024)

CASE = Path(__file__).resolve().parents[1]
RAW = CASE / "data" / "raw"
SIGAP = RAW / "sigap"
SHARED = RAW / "shared"
LAND = RAW / "land"
GRID = LAND / "grid"
KHG250 = LAND / "sigap_khg_250k"         # the national peat-unit map (land_fetch_khg.py); khg_ar_50k is partial

PX = 2048
RES = 1 / 1200
SPAN = PX * RES
WEST, SOUTH, NX, NY = 94.8, -9.1, 15, 10
YEARS = list(range(2012, 2027))
MODIS_TILES = ("h27v08", "h27v09", "h28v08", "h28v09", "h29v08", "h29v09")

KW = {0xAD3FFF: 1, 0x00AD00: 2, 0xFFFF00: 3, 0x8AF200: 4, 0xFF5EFF: 5, 0xFFFFFF: 6, 0x00C5FF: 7, 0xF0F0F0: 8, 0xFF0000: 9}
GREY, BLACK, PIP_PEAT, PIP_PRIMARY = 0xAAAAAA, 0x000000, 0xFF7F7F, 0x00A884


def log(msg: str) -> None:
    print(f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ} {msg}", flush=True)


def tile_bounds(i: int, j: int) -> tuple[float, float, float, float]:
    """(west, south, east, north) of tile column i, row j (row 0 in the south)."""
    return WEST + i * SPAN, SOUTH + j * SPAN, WEST + (i + 1) * SPAN, SOUTH + (j + 1) * SPAN


def land_tiles() -> list[tuple[int, int]]:
    """The 96 tiles where the forest-estate map shows land: the ones the other three layers were fetched for."""
    return sorted((int(p.stem[:2]), int(p.stem[3:5])) for p in (SIGAP / "khg_ar_50k").glob("*.png"))


def rgb(path: Path) -> np.ndarray:
    """Packed 0xRRGGBB per pixel, -1 where transparent."""
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGBA"))
    v = (a[..., 0].astype(np.int32) << 16) | (a[..., 1].astype(np.int32) << 8) | a[..., 2].astype(np.int32)
    v[a[..., 3] == 0] = -1
    return v


def warp(src, bounds, alg: str, dtype, src_nodata=None, dst_nodata=None, working=None) -> np.ndarray:
    w, s, e, n = bounds
    kw = dict(format="MEM", outputBounds=(w, s, e, n), width=PX, height=PX, dstSRS="EPSG:4326", resampleAlg=alg,
              outputType=dtype, multithread=False, warpMemoryLimit=256 * 1024 * 1024)
    if working is not None:          # the 2019 oil-palm tiles are signed bytes; a Byte working type keeps 'mode' fast
        kw["workingType"] = working
    if src_nodata is not None:
        kw["srcNodata"] = src_nodata
    if dst_nodata is not None:
        kw["dstNodata"] = dst_nodata
    ds = gdal.Warp("", str(src), **kw)
    return ds.GetRasterBand(1).ReadAsArray()


# ── oil palm ──────────────────────────────────────────────────────────────────────────
OP = LAND / "oilpalm"
BOX = (94.8, -9.1, WEST + NX * SPAN, SOUTH + NY * SPAN)


def oilpalm() -> None:
    """Unpack only the 10 m tiles that touch the tile box, then one VRT per map."""
    import zipfile
    OP.mkdir(parents=True, exist_ok=True)
    # Descals et al. 2021, 2019 map: a zip inside the Zenodo zip; tile ids from its grid_withOP.shp
    inner = OP / "oil_palm_map.zip"
    if not inner.exists():
        with zipfile.ZipFile(RAW / "oilpalm/4473715/High_resolution_global_industrial_and_smallholder_oil_palm_map_for_2019.zip") as z:
            z.extract("oil_palm_map.zip", OP)
            z.extract("grid.zip", OP)
        with zipfile.ZipFile(OP / "grid.zip") as z:
            z.extractall(OP / "grid2019")
    from osgeo import ogr
    ogr.UseExceptions()
    src_ds = ogr.Open(str(OP / "grid2019" / "grid_withOP.shp"))      # kept alive while its layer is read
    lyr = src_ds.GetLayer()
    lyr.SetSpatialFilterRect(float(BOX[0]), float(BOX[1]), float(BOX[2]), float(BOX[3]))
    ids = sorted(int(f.GetField("ID")) for f in lyr)
    src_ds = None
    d19 = OP / "op2019"
    d19.mkdir(exist_ok=True)
    with zipfile.ZipFile(inner) as z:
        names = {Path(n).name: n for n in z.namelist() if n.endswith(".tif")}
        got = []
        for i in ids:
            nm = f"L2_2019b_{i:04d}.tif"
            if nm in names:
                if not (d19 / nm).exists():
                    with z.open(names[nm]) as src, open(d19 / nm, "wb") as dst:
                        dst.write(src.read())
                got.append(str(d19 / nm))
    gdal.BuildVRT(str(OP / "op2019.vrt"), got)
    log(f"oil palm 2019: {len(got)} of {len(ids)} grid squares in the box have a tile")
    # Descals et al. 2024, extent 2016-2021: tile footprints read from each file's header inside the zip
    z24 = RAW / "oilpalm/13379129/GlobalOilPalm_OP-extent.zip"
    d21 = OP / "op2021"
    d21.mkdir(exist_ok=True)
    got = []
    with zipfile.ZipFile(z24) as z:
        for n in sorted(x for x in z.namelist() if x.endswith(".tif")):
            info = gdal.Info(f"/vsizip/{z24}/{n}", format="json")
            (w, n_), (e, s) = info["cornerCoordinates"]["upperLeft"], info["cornerCoordinates"]["lowerRight"]
            if e < BOX[0] or w > BOX[2] or n_ < BOX[1] or s > BOX[3]:
                continue
            dest = d21 / Path(n).name
            if not dest.exists():
                with z.open(n) as src, open(dest, "wb") as dst:
                    dst.write(src.read())
            got.append(str(dest))
    gdal.BuildVRT(str(OP / "op2021.vrt"), got)
    log(f"oil palm extent 2016-2021: {len(got)} tiles touch the box")
    for p in (OP / "oil_palm_map.zip", OP / "grid.zip"):
        p.unlink(missing_ok=True)


# ── MCD64A1: burned at least once in the calendar year ───────────────────────────────
MCD = LAND / "mcd_annual"


def mcd() -> None:
    out = {}
    for y in YEARS:
        (MCD / str(y)).mkdir(parents=True, exist_ok=True)
        parts = []
        for t in MODIS_TILES:
            files = sorted((SHARED / "mcd64a1" / str(y)).glob(f"MCD64A1.A{y}*.{t}.061.burndate.tif"))
            want = 8 if y == 2026 else 12                       # MCD64A1 runs to August 2026
            if len(files) != want:
                raise SystemExit(f"mcd {y} {t}: {len(files)} monthly files, expected {want}")
            dest = MCD / str(y) / f"{t}.tif"
            if not dest.exists():
                burned, ds0 = None, None
                for f in files:
                    ds = gdal.Open(str(f))
                    v = ds.GetRasterBand(1).ReadAsArray()
                    b = v > 0
                    burned = b if burned is None else (burned | b)
                    if ds0 is None:
                        ds0 = ds
                drv = gdal.GetDriverByName("GTiff")
                o = drv.Create(str(dest), ds0.RasterXSize, ds0.RasterYSize, 1, gdal.GDT_Byte,
                               options=["COMPRESS=DEFLATE", "TILED=YES"])
                o.SetGeoTransform(ds0.GetGeoTransform())
                o.SetProjection(ds0.GetProjection())
                o.GetRasterBand(1).WriteArray(burned.astype(np.uint8))
                o = None
            parts.append(str(dest))
            out[f"{y}/{t}"] = len(files)
        gdal.BuildVRT(str(MCD / f"{y}.vrt"), parts)
    months = {y: sorted({len(list((SHARED / "mcd64a1" / str(y)).glob(f"MCD64A1.A{y}*.{t}.061.burndate.tif"))) for t in MODIS_TILES})
              for y in YEARS}
    (MCD / "months.json").write_text(json.dumps({"months_per_tile": {str(k): v for k, v in months.items()}}, indent=1))
    log(f"mcd annual masks: months per tile by year {months}")


# ── Sentinel-2 annual maps ────────────────────────────────────────────────────────────
S2 = LAND / "s2"


def s2(year: int) -> None:
    import zipfile
    S2.mkdir(parents=True, exist_ok=True)
    z = SHARED / "s2_burned_area" / "zenodo_19104282" / f"IDN_BurnedAreaAnnual_{year}_TTM.zip"
    with zipfile.ZipFile(z) as zz:
        for n in (f"IDN_BurnedAreaAnnual_{year}_TTM.tif", f"IDN_BurnedAreaAnnual_{year}_TTM.tfw"):
            if not (S2 / n).exists():
                zz.extract(n, S2)
    src = gdal.Open(str(S2 / f"IDN_BurnedAreaAnnual_{year}_TTM.tif"))
    gt = src.GetGeoTransform()
    # a VRT that reads every value of 1 or more (months seen burned) as 1, so 'average' gives the burned share
    vrt = f"""<VRTDataset rasterXSize="{src.RasterXSize}" rasterYSize="{src.RasterYSize}">
  <SRS>EPSG:4326</SRS>
  <GeoTransform>{', '.join(repr(x) for x in gt)}</GeoTransform>
  <VRTRasterBand dataType="Float32" band="1">
    <ComplexSource>
      <SourceFilename relativeToVRT="0">{S2 / f"IDN_BurnedAreaAnnual_{year}_TTM.tif"}</SourceFilename>
      <SourceBand>1</SourceBand>
      <SrcRect xOff="0" yOff="0" xSize="{src.RasterXSize}" ySize="{src.RasterYSize}"/>
      <DstRect xOff="0" yOff="0" xSize="{src.RasterXSize}" ySize="{src.RasterYSize}"/>
      <LUT>0:0,1:1,255:1</LUT>
    </ComplexSource>
  </VRTRasterBand>
</VRTDataset>
"""
    (S2 / f"burned_{year}.vrt").write_text(vrt)
    log(f"s2 {year}: {src.RasterXSize} x {src.RasterYSize}, pixel {gt[1]:.9f} deg; VRT written")


# ── per-tile layers ───────────────────────────────────────────────────────────────────
def base_tile(i: int, j: int) -> dict:
    b = tile_bounds(i, j)
    key = f"{i:02d}_{j:02d}"
    kw = rgb(SIGAP / "kwshutan_ar_250k_jun2026" / f"{key}.png")
    fn = np.zeros(kw.shape, np.uint8)
    for colour, code in KW.items():
        fn[kw == colour] = code
    other = (kw >= 0) & (fn == 0)
    fn[other] = 15
    flags = np.zeros(kw.shape, np.uint8)
    stray = {}
    for bit, path in ((0, SIGAP / "hutan_adat_50k_092025"), (1, KHG250 / "khg_ar_250k"), (6, SIGAP / "khg_ar_50k")):
        v = rgb(path / f"{key}.png")
        flags |= (((v == GREY) | (v == BLACK)).astype(np.uint8) << bit)
        stray[path.name] = int(((v >= 0) & (v != GREY) & (v != BLACK)).sum())
    v = rgb(SIGAP / "pippib_2026_i_250k" / f"{key}.png")
    flags |= ((v == PIP_PEAT).astype(np.uint8) << 2) | ((v == PIP_PRIMARY).astype(np.uint8) << 3)
    stray["pippib"] = int(((v >= 0) & (v != PIP_PEAT) & (v != PIP_PRIMARY)).sum())
    # GFW peat composite (0.00025 deg, 1 = peat; its 0 is flagged as nodata, so nodata is switched off to average)
    gfw = warp(LAND / "gfw_peat.vrt", b, "average", gdal.GDT_Float32, src_nodata="None")
    flags |= ((gfw >= 0.5).astype(np.uint8) << 4)
    pg = warp(SHARED / "peatgrids" / "global_peatThickness_v1.tif", b, "near", gdal.GDT_Float32)
    flags |= ((np.isfinite(pg) & (pg > 0.05) & (pg != -9999)).astype(np.uint8) << 5)
    o19 = warp(OP / "op2019.vrt", b, "mode", gdal.GDT_Byte, src_nodata=0, dst_nodata=0, working=gdal.GDT_Byte)
    op19 = np.where((o19 == 1) | (o19 == 2), o19, 0).astype(np.uint8)
    o21 = warp(OP / "op2021.vrt", b, "mode", gdal.GDT_Byte, dst_nodata=255)
    op21 = np.where((o21 == 1) | (o21 == 2), o21, 0).astype(np.uint8)
    # D-F7 classes without permit files, assigned in the spec's order
    land = np.isin(fn, (1, 2, 3, 4, 5, 6, 7, 9))
    op = np.where(op19 > 0, op19, op21)
    cls = np.zeros(fn.shape, np.uint8)
    cls[land] = 6
    cls[land & np.isin(fn, (3, 4, 5))] = 5
    cls[land & np.isin(fn, (1, 2))] = 4
    cls[land & ((flags & 1) > 0)] = 3
    cls[land & (op == 2)] = 2
    cls[land & (op == 1)] = 1
    geo = cls | (np.isin(fn, (1, 2, 3, 4, 5)).astype(np.uint8) << 3) | (np.isin(fn, (1, 2)).astype(np.uint8) << 4) \
        | (np.isin(fn, (3, 4, 5)).astype(np.uint8) << 5)
    np.savez_compressed(GRID / "base" / f"{key}.npz", fn=fn, flags=flags, op19=op19, op21=op21, geo=geo)
    return {"tile": key, "other_colour_px": int(other.sum()), "stray_px": stray}


def khgpatch() -> None:
    """Bring base files made before the national KHG map was fetched up to date: bit 1 from khg_ar_250k (the national
    peat units, used), bit 6 from khg_ar_50k (a partial remapping, kept for the record). Same reading as base_tile."""
    rep = []
    for i, j in land_tiles():
        key = f"{i:02d}_{j:02d}"
        p = GRID / "base" / f"{key}.npz"
        z = dict(np.load(p))
        flags = z["flags"] & np.uint8(~((1 << 1) | (1 << 6)) & 0xFF)
        stray = {}
        for bit, path in ((1, KHG250 / "khg_ar_250k"), (6, SIGAP / "khg_ar_50k")):
            v = rgb(path / f"{key}.png")
            flags |= (((v == GREY) | (v == BLACK)).astype(np.uint8) << bit)
            stray[path.name] = int(((v >= 0) & (v != GREY) & (v != BLACK)).sum())
        z["flags"] = flags
        np.savez_compressed(p, **z)
        rep.append({"tile": key, "stray_px": stray})
    (GRID / "khgpatch_report.json").write_text(json.dumps(rep, indent=0))
    log(f"khg patch: {len(rep)} tiles; stray pixels {sum(sum(r['stray_px'].values()) for r in rep)}")


def base() -> None:
    (GRID / "base").mkdir(parents=True, exist_ok=True)
    gdal.BuildVRT(str(LAND / "gfw_peat.vrt"), sorted(str(p) for p in (SHARED / "gfw_peat").glob("*.tif")))
    report = []
    for i, j in land_tiles():
        if (GRID / "base" / f"{i:02d}_{j:02d}.npz").exists():
            continue
        t0 = time.time()
        r = base_tile(i, j)
        report.append(r)
        log(f"base {r['tile']} {time.time() - t0:.0f}s other-colour {r['other_colour_px']} stray {r['stray_px']}")
    old = json.loads((GRID / "base_report.json").read_text()) if (GRID / "base_report.json").exists() else []
    (GRID / "base_report.json").write_text(json.dumps(old + report, indent=0))


def s2tiles(year: int) -> None:
    d = GRID / "s2" / str(year)
    d.mkdir(parents=True, exist_ok=True)
    for i, j in land_tiles():
        dest = d / f"{i:02d}_{j:02d}.npz"
        if dest.exists():
            continue
        t0 = time.time()
        f = warp(S2 / f"burned_{year}.vrt", tile_bounds(i, j), "average", gdal.GDT_Float32, dst_nodata=-1)
        f = np.where(f < 0, 0, f)
        np.savez_compressed(dest, s2=np.rint(f * 200).astype(np.uint8))
        log(f"s2 {year} {i:02d}_{j:02d} {time.time() - t0:.0f}s burned cells {(f > 0).sum()}")


def mcdtiles() -> None:
    """No destination nodata here: with one set to 0, GDAL rewrites every valid 0 (not burned) as 1 to keep it apart
    from nodata. Without it, cells outside the six MODIS tiles read 0 (not burned)."""
    d = GRID / "mcd"
    d.mkdir(parents=True, exist_ok=True)
    n_any = n_all = 0
    for i, j in land_tiles():
        dest = d / f"{i:02d}_{j:02d}.npz"
        if dest.exists():
            continue
        m = np.zeros((PX, PX), np.uint16)
        for y in YEARS:
            b = warp(MCD / f"{y}.vrt", tile_bounds(i, j), "near", gdal.GDT_Byte)
            m |= ((b == 1).astype(np.uint16) << (y - 2012))
        land = (np.load(GRID / "base" / f"{i:02d}_{j:02d}.npz")["geo"] & 7) > 0
        n_any += int((m[land] != 0).sum())
        n_all += int(land.sum())
        np.savez_compressed(dest, mcd=m)
    share = n_any / max(n_all, 1)
    log(f"mcd tiles done; land cells burned in any year 2012-2026: {share:.3f}")
    if share > 0.5:
        raise SystemExit("implausible MCD64A1 burned share; check the warp")


if __name__ == "__main__":
    step = sys.argv[1]
    if step in ("s2", "s2tiles"):
        globals()[step](int(sys.argv[2]))
    else:
        globals()[step]()
