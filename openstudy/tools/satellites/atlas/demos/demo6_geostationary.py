"""Demo 6, "Geostationary to map": a Himawari-9 full disk (band 3, 0.64 um) and the same pixels on a map.

Downloads the ten band-3 segments of one full-disk slot from NOAA's open bucket (anonymous), one at a time:
decompress, read the header (projection constants and calibration), calibrate the counts to albedo,
average 4 x 4 blocks to 2 km, keep the 5500 x 550 result, delete the file. Then writes:

  himawari-disk.webp         A: the full disk at 512 x 512 (area mean), space transparent
  himawari-indonesia.webp    B: Indonesia on a latitude-longitude map, 0.09375 degree cells (512 x 192), area mean
  himawari-papua.webp        C1: Cenderawasih Bay and the Bird's Head, 0.018 degree, nearest neighbour (512 x 256)
  himawari-sumatra.webp      C2: northern Sumatra and Lake Toba, the same (512 x 256)
  himawari-footprint.png     D: the ground length of one 2 km pixel on the 512 x 512 disk grid, 8-bit, km x 10
                             (255 = off the disk); geometry only, no data

The largest stretch inside Indonesia is measured on Natural Earth's country outline (public domain).

Run:  .venv/bin/python demo6_geostationary.py [--slot 2026-09-28T0300]
"""
from __future__ import annotations

import bz2
import struct
import sys

import numpy as np

import common as C

SLUG = "geostationary"
DEMO = "demo6"
SLOTS = {   # slot -> per-segment byte counts read from the bucket listing (scenes.json)
    "2026-10-01T0300": [17589006, 30660767, 36614383, 39688150, 42425683, 42272044, 42513857, 39647776, 31003511, 17447237],
    "2026-09-13T0300": None,        # None: sizes from a HEAD request
    "2026-10-01T0310": None,
    "2026-09-28T0300": None,
}
DEFAULT_SLOT = "2026-09-28T0300"   # Lake Toba and Cenderawasih Bay both clear (check_slots.py); see README
BUCKET = "https://noaa-himawari9.s3.amazonaws.com/AHI-L1b-FLDK"
NE_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson"
H_M = 35785863.0
PROJ = "+proj=geos +lon_0=140.7 +h=35785863 +a=6378137 +b=6356752.3 +sweep=y +units=m +no_defs"
B_BOX = {"west": 94.0, "east": 142.0, "south": -11.5, "north": 6.5, "step": 0.09375}
C_BOXES = {
    "papua": {"name": "Cenderawasih Bay and the Bird's Head, Papua (near the point under the satellite)",
              "west": 131.0, "east": 140.216, "south": -4.608, "north": 0.0, "step": 0.018},
    "sumatra": {"name": "Northern Sumatra and Lake Toba (far from the point under the satellite)",
                "west": 94.8, "east": 104.016, "south": 0.9, "north": 5.508, "step": 0.018},
}
PLACES = [  # named points for the footprint table (lon, lat)
    ("the point under the satellite", 140.7, 0.0),
    ("Sorong, the Bird's Head", 131.25, -0.88),
    ("Lake Toba, Sumatra", 98.83, 2.61),
    ("Weh Island (Sabang), off the northern tip of Sumatra", 95.32, 5.87),
    ("Colombo, Sri Lanka", 79.86, 6.93),
]


def parse_header(buf: bytes) -> dict:
    """Himawari Standard Data header: the blocks this build needs (JMA HSD user's guide, version 1.3)."""
    h, off = {}, 0
    while True:
        num, length = struct.unpack_from("<BH", buf, off)
        b = off
        if num == 1:
            h["n_blocks"] = struct.unpack_from("<H", buf, b + 3)[0]
            h["satellite"] = buf[b + 6:b + 22].split(b"\0")[0].decode()
            h["area"] = buf[b + 38:b + 42].split(b"\0")[0].decode()
            h["obs_start_mjd"], h["obs_end_mjd"] = struct.unpack_from("<dd", buf, b + 46)
            h["header_length"], h["data_length"] = struct.unpack_from("<II", buf, b + 70)
        elif num == 2:
            h["bits"], h["columns"], h["lines"] = struct.unpack_from("<HHH", buf, b + 3)
        elif num == 3:
            (h["sub_lon"],) = struct.unpack_from("<d", buf, b + 3)
            h["CFAC"], h["LFAC"] = struct.unpack_from("<II", buf, b + 11)
            h["COFF"], h["LOFF"] = struct.unpack_from("<ff", buf, b + 19)
            h["Rs_km"], h["Req_km"], h["Rpol_km"] = struct.unpack_from("<ddd", buf, b + 27)
        elif num == 5:
            h["band"], = struct.unpack_from("<H", buf, b + 3)
            h["wavelength_um"], = struct.unpack_from("<d", buf, b + 5)
            h["valid_bits"], h["count_error"], h["count_outside"] = struct.unpack_from("<HHH", buf, b + 13)
            h["gain"], h["offset"] = struct.unpack_from("<dd", buf, b + 19)
            (h["rad_to_albedo"], h["coeff_update_mjd"], h["cali_gain"], h["cali_offset"]) = struct.unpack_from("<dddd", buf, b + 35)
        elif num == 7:
            h["segment_total"], h["segment"], h["first_line"] = struct.unpack_from("<BBH", buf, b + 3)
        off += length
        if num >= h.get("n_blocks", 11) or off >= h.get("header_length", 1 << 30):
            break
    return h


def mjd_to_iso(mjd: float) -> str:
    import datetime as dt
    t = dt.datetime(1858, 11, 17, tzinfo=dt.timezone.utc) + dt.timedelta(days=mjd)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def read_disk(slot: str, raw) -> tuple[np.ndarray, dict, list]:
    day, hhmm = slot.split("T")
    ymd = day.replace("-", "")
    prefix = f"{BUCKET}/{day.replace('-', '/')}/{hhmm}"
    sizes = SLOTS.get(slot)
    disk = np.full((5500, 5500), np.nan, np.float32)
    headers, keys = [], []
    import requests
    for k in range(1, 11):
        key = f"HS_H09_{ymd}_{hhmm}_B03_FLDK_R05_S{k:02d}10.DAT.bz2"
        nbytes = sizes[k - 1] if sizes else int(requests.head(f"{prefix}/{key}", timeout=60).headers["Content-Length"])
        keys.append({"key": key, "bytes": nbytes})
        p = C.download(f"{prefix}/{key}", raw / key, bytes_expected=nbytes, what=f"segment {k}")
        buf = bz2.decompress(p.read_bytes())
        p.unlink()
        h = parse_header(buf)
        assert h["band"] == 3 and h["columns"] == 22000 and h["segment"] == k, h
        counts = np.frombuffer(buf, dtype="<u2", count=h["columns"] * h["lines"], offset=h["header_length"])
        counts = counts.reshape(h["lines"], h["columns"])
        del buf
        bad = (counts == h["count_error"]) | (counts == h["count_outside"]) | (counts >= 2 ** h["valid_bits"])
        use_update = np.isfinite(h["cali_gain"]) and h["cali_gain"] > 0
        gain, offs = (h["cali_gain"], h["cali_offset"]) if use_update else (h["gain"], h["offset"])
        alb = (gain * counts.astype(np.float32) + offs) * h["rad_to_albedo"]
        alb[bad] = np.nan
        blk = alb.reshape(h["lines"] // 4, 4, h["columns"] // 4, 4)
        mean = blk.mean(axis=(1, 3))            # NaN if any of the 16 is invalid
        r0 = (h["first_line"] - 1) // 4
        disk[r0:r0 + mean.shape[0]] = mean
        h["calibration_used"] = "updated" if use_update else "nominal"
        h["invalid_share"] = float(bad.mean())
        headers.append(h)
        C.log(f"segment {k}: lines {h['first_line']}..{h['first_line'] + h['lines'] - 1}, "
              f"{h['calibration_used']} calibration, invalid {bad.mean():.3f}")
        del counts, alb, blk, mean
    return disk, headers, keys


def grid_geometry(n: int = 5500, cfac: float = 20466275, coff: float = 2750.5):
    """Scan angles (radians) of the 2 km grid's pixel centres, 0-based index i -> column i + 1."""
    i = np.arange(n, dtype=np.float64)
    ang = np.radians((i + 1 - coff) * 2 ** 16 / cfac)
    return ang                      # x for columns (east positive); y = -ang for lines (north positive)


def disk_lonlat(cols, rows, step: float = 1.0):
    """Lon/lat of 2 km disk pixels at fractional 0-based (col, row); NaN off the disk."""
    from pyproj import Transformer
    t = Transformer.from_crs(PROJ, "EPSG:4326", always_xy=True)
    x = H_M * np.radians((np.asarray(cols) + 1 - 2750.5) * 2 ** 16 / 20466275)
    y = -H_M * np.radians((np.asarray(rows) + 1 - 2750.5) * 2 ** 16 / 20466275)
    lon, lat = t.transform(x, y)
    lon, lat = np.asarray(lon, float), np.asarray(lat, float)
    off = ~np.isfinite(lon) | ~np.isfinite(lat) | (np.abs(lon) > 360)
    lon[off] = np.nan
    lat[off] = np.nan
    return lon, lat


def lonlat_to_colrow(lon, lat):
    from pyproj import Transformer
    t = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
    x, y = t.transform(np.asarray(lon, float), np.asarray(lat, float))
    x, y = np.asarray(x, float), np.asarray(y, float)
    col = np.degrees(x / H_M) * 20466275 / 2 ** 16 + 2750.5 - 1
    row = 2750.5 - 1 - np.degrees(y / H_M) * 20466275 / 2 ** 16
    off = ~np.isfinite(col) | ~np.isfinite(row) | (np.abs(x) > 1e8)
    col[off] = np.nan
    row[off] = np.nan
    return col, row


def footprint(lon, lat):
    """Ground size of one 2 km pixel: across = d a, along = d a / cos(Z); d slant range, Z view zenith."""
    a_e, b_e = 6378.137, 6356.7523
    rs = 42164.0
    lam = np.radians(lon - 140.7)
    phi = np.radians(lat)
    e2 = 1 - (b_e / a_e) ** 2
    nrad = a_e / np.sqrt(1 - e2 * np.sin(phi) ** 2)
    px = nrad * np.cos(phi) * np.cos(lam)
    py = nrad * np.cos(phi) * np.sin(lam)
    pz = nrad * (1 - e2) * np.sin(phi)
    vx, vy, vz = rs - px, -py, -pz                       # ground point to satellite
    d = np.sqrt(vx ** 2 + vy ** 2 + vz ** 2)
    nx, ny, nz = np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)   # ellipsoid normal
    cosz = (vx * nx + vy * ny + vz * nz) / d
    a = 2.0 / (rs - a_e)                                 # one 2 km step at the sub-point, radians
    across = d * a
    with np.errstate(divide="ignore", invalid="ignore"):
        along = np.where(cosz > 0, d * a / cosz, np.inf)
    zen = np.degrees(np.arccos(np.clip(cosz, -1, 1)))
    central = np.degrees(np.arccos(np.clip(np.cos(phi) * np.cos(lam), -1, 1)))   # great-circle angle from the sub-point
    return across, along, zen, central


def earth_fraction(n: int, sub: int) -> np.ndarray:
    """Share of each cell of an n x n disk grid whose line of sight meets the Earth (sub x sub samples per cell).

    CGMS test: the view at scan angles (x, y) meets the ellipsoid when
    (Rs cos x cos y)^2 - (cos^2 y + (Req/Rpol)^2 sin^2 y)(Rs^2 - Req^2) >= 0."""
    rs, req, rpol = 42164.0, 6378.137, 6356.7523
    k = (np.arange(n * sub) + 0.5) / (n * sub) * 5500 - 0.5        # fractional 0-based 2 km index
    ang = np.radians((k + 1 - 2750.5) * 2 ** 16 / 20466275)
    x, y = np.meshgrid(ang, -ang)
    disc = (rs * np.cos(x) * np.cos(y)) ** 2 - (np.cos(y) ** 2 + (req / rpol) ** 2 * np.sin(y) ** 2) * (rs ** 2 - req ** 2)
    return (disc >= 0).reshape(n, sub, n, sub).mean(axis=(1, 3))


def stretch_img(alb):
    return C.to_u8(255 * np.sqrt(np.clip(np.nan_to_num(alb), 0, 1)))


def latlon_grid(box):
    w = int(round((box["east"] - box["west"]) / box["step"]))
    h = int(round((box["north"] - box["south"]) / box["step"]))
    lon = box["west"] + (np.arange(w) + 0.5) * box["step"]
    lat = box["north"] - (np.arange(h) + 0.5) * box["step"]
    return np.meshgrid(lon, lat)


def indonesia_outline(raw) -> list[tuple[float, float]]:
    import json
    p = C.download(NE_URL, raw / "ne_10m_admin_0_countries.geojson", what="Natural Earth countries", approx_mb=26)
    gj = json.loads(p.read_text())
    p.unlink()
    pts = []
    for f in gj["features"]:
        pr = f["properties"]
        if pr.get("ADM0_A3") == "IDN" or pr.get("ISO_A3") == "IDN":
            g = f["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for poly in polys:
                for ring in poly:
                    pts += [(float(x), float(y)) for x, y in ring]
    assert pts, "Indonesia not found in Natural Earth"
    return pts


def main():
    slot = DEFAULT_SLOT
    if "--slot" in sys.argv:
        slot = sys.argv[sys.argv.index("--slot") + 1]
    out = C.out_dir(SLUG)
    raw = C.raw_dir(DEMO)
    disk, headers, keys = read_disk(slot, raw)
    h0 = headers[0]

    # ---- A: the disk at 512 x 512, area mean, space transparent
    from PIL import Image
    ok = np.isfinite(disk)
    num = np.asarray(Image.fromarray(np.where(ok, disk, 0).astype(np.float32)).resize((512, 512), Image.BOX))
    den = np.asarray(Image.fromarray(ok.astype(np.float32)).resize((512, 512), Image.BOX))
    a_alb = num / np.maximum(den, 1e-6)
    g = stretch_img(a_alb)
    alpha = C.to_u8(255 * earth_fraction(512, 4))      # transparent where the view misses the Earth
    f_a = C.save_display(np.dstack([g, g, g, alpha]), out / "himawari-disk.webp", 82)

    # ---- B: Indonesia map, area mean by binning the 2 km pixels into 0.09375 degree cells
    bw = int(round((B_BOX["east"] - B_BOX["west"]) / B_BOX["step"]))
    bh = int(round((B_BOX["north"] - B_BOX["south"]) / B_BOX["step"]))
    edge_lon = np.r_[np.linspace(B_BOX["west"], B_BOX["east"], 200), np.full(100, B_BOX["west"]), np.full(100, B_BOX["east"]),
                     np.linspace(B_BOX["west"], B_BOX["east"], 200)]
    edge_lat = np.r_[np.full(200, B_BOX["north"]), np.linspace(B_BOX["south"], B_BOX["north"], 100),
                     np.linspace(B_BOX["south"], B_BOX["north"], 100), np.full(200, B_BOX["south"])]
    ec, er = lonlat_to_colrow(edge_lon, edge_lat)
    c0, c1 = int(np.nanmin(ec)) - 5, int(np.nanmax(ec)) + 6
    r0, r1 = int(np.nanmin(er)) - 5, int(np.nanmax(er)) + 6
    cc, rr = np.meshgrid(np.arange(c0, c1), np.arange(r0, r1))
    lon, lat = disk_lonlat(cc, rr)
    sub = disk[r0:r1, c0:c1]
    ix = np.floor((lon - B_BOX["west"]) / B_BOX["step"])
    iy = np.floor((B_BOX["north"] - lat) / B_BOX["step"])
    m = np.isfinite(sub) & np.isfinite(ix) & (ix >= 0) & (ix < bw) & (iy >= 0) & (iy < bh)
    flat = (iy[m] * bw + ix[m]).astype(np.int64)
    s = np.bincount(flat, weights=sub[m], minlength=bw * bh)
    n = np.bincount(flat, minlength=bw * bh)
    b_alb = (s / np.maximum(n, 1)).reshape(bh, bw)
    b_img = stretch_img(b_alb)
    b_img[(n == 0).reshape(bh, bw)] = 0
    f_b = C.save_display(np.dstack([b_img] * 3), out / "himawari-indonesia.webp", 82)
    px_per_cell = n.reshape(bh, bw)

    # ---- C: close-ups, nearest neighbour
    files_c, c_numbers = [], {}
    for key, box in C_BOXES.items():
        glon, glat = latlon_grid(box)
        col, row = lonlat_to_colrow(glon, glat)
        ci, ri = np.round(col), np.round(row)
        okc = np.isfinite(ci)
        vals = np.full(glon.shape, np.nan, np.float32)
        vals[okc] = disk[ri[okc].astype(int), ci[okc].astype(int)]
        img = stretch_img(vals)
        f = C.save_display(np.dstack([img] * 3), out / f"himawari-{key}.webp", 85)
        files_c.append(C.file_entry(f, f"C: {box['name']}, 0.018 degree cells, nearest neighbour", role="picture"))
        src = (ri[okc] * 5500 + ci[okc]).astype(np.int64)
        ac, al, zen, cen = footprint(glon, glat)
        c_numbers[key] = {
            "map_cells_per_source_pixel": C.rnd(okc.sum() / np.unique(src).size, 2),
            "pixel_long_axis_km": [C.rnd(np.nanmin(al), 2), C.rnd(np.nanmax(al), 2)],
            "view_zenith_deg": [C.rnd(np.nanmin(zen), 1), C.rnd(np.nanmax(zen), 1)],
            "cell_km": C.rnd(box["step"] * 111.32, 2),
        }

    # ---- D: footprint on the 512 x 512 disk grid
    centres = (np.arange(512) + 0.5) * 5500 / 512 - 0.5
    dc, dr = np.meshgrid(centres, centres)
    dlon, dlat = disk_lonlat(dc, dr)
    on = np.isfinite(dlon)
    ac = np.full(dlon.shape, np.nan)
    al = np.full(dlon.shape, np.nan)
    zz = np.full(dlon.shape, np.nan)
    ac[on], al[on], zz[on], _ = footprint(dlon[on], dlat[on])
    fp = np.full(dlon.shape, 255, np.uint8)
    fp[on] = np.clip(np.round(al[on] * 10), 0, 254).astype(np.uint8)
    f_d = C.save_lossless(fp, out / "himawari-footprint.png")

    # ---- numbers
    places = []
    for name, lo, la in PLACES:
        a1, a2, z, cen = footprint(np.array([lo]), np.array([la]))
        places.append({"place": name, "lon": lo, "lat": la, "across_km": C.rnd(a1[0], 2), "along_km": C.rnd(a2[0], 2),
                       "stretch": C.rnd(a2[0] / 2.0, 2), "view_zenith_deg": C.rnd(z[0], 1), "angle_from_subpoint_deg": C.rnd(cen[0], 1)})
    ipts = np.array(indonesia_outline(raw))
    ia, il, iz, icen = footprint(ipts[:, 0], ipts[:, 1])
    k = int(np.nanargmax(il))
    # the Indonesia map box: its worst cell is at a corner over the Indian Ocean
    blon, blat = latlon_grid(B_BOX)
    _, bal, bz, _ = footprint(blon, blat)
    kb = np.unravel_index(np.nanargmax(bal), bal.shape)
    zon = zz[on]
    numbers = {
        "disk_pixels": C.num([5500, 5500], "pixels", "the full disk at 2 km (band 3 averaged 4 x 4 from 0.5 km)"),
        "subpoint_lon": C.num(h0["sub_lon"], "degrees east", "longitude of the point under the satellite, from the header"),
        "pixel_at_subpoint_km": C.num(places[0]["along_km"], "km", "ground size of one pixel under the satellite"),
        "footprint_places": C.num(places, "km", "ground size of one 2 km pixel across and along the line of sight, and the stretch (along / 2 km)"),
        "indonesia_max_stretch": C.num(C.rnd(il[k] / 2.0, 2), "times",
                                       "largest stretch of a pixel anywhere in Indonesia (Natural Earth outline): along / 2 km",
                                       at={"lon": C.rnd(ipts[k, 0], 3), "lat": C.rnd(ipts[k, 1], 3)}, along_km=C.rnd(il[k], 2),
                                       view_zenith_deg=C.rnd(iz[k], 1), angle_from_subpoint_deg=C.rnd(icen[k], 1),
                                       where=("the small islands off the north-western tip of Sumatra (Aceh)"
                                              if ipts[k, 0] < 96 and ipts[k, 1] > 5 else "see the coordinates")),
        "indonesia_max_angle_from_subpoint_deg": C.num(C.rnd(np.nanmax(icen), 1), "degrees", "farthest point of Indonesia from the point under the satellite, as a great-circle angle"),
        "map_box_max_stretch": C.num(C.rnd(np.nanmax(bal) / 2.0, 2), "times",
                                     "largest stretch inside the Indonesia map's box (lon 94-142, lat -11.5 to 6.5)",
                                     at={"lon": C.rnd(blon[kb], 3), "lat": C.rnd(blat[kb], 3)}, where="over the Indian Ocean, at the map's south-west corner"
                                     if blat[kb] < 0 else "over the Indian Ocean, at the map's north-west corner"),
        "disk_share_stretch_over_2": C.num(C.rnd((al[on] > 4.0).mean(), 4), "fraction", "share of the disk picture where a pixel is more than twice its size under the satellite"),
        "disk_share_stretch_over_4": C.num(C.rnd((al[on] > 8.0).mean(), 4), "fraction", "share of the disk picture where a pixel is more than four times its size"),
        "disk_share_view_over_70deg": C.num(C.rnd((zon > 70).mean(), 4), "fraction", "share of the disk picture seen more than 70 degrees from straight down: too slanted to use"),
        "footprint_saturates_km": C.num(25.4, "km", "the footprint file's largest value; larger pixels near the edge show as 254"),
        "map_cells_per_source_pixel": C.num({k2: v["map_cells_per_source_pixel"] for k2, v in c_numbers.items()}, "cells",
                                            "close-ups: map cells per distinct 2 km pixel; above 1 means the same value repeats"),
        "closeups": C.num(c_numbers, "", "close-up geometry: pixel long axis (km), view zenith angle (degrees), map cell size (km at the equator)"),
        "indonesia_map_pixels_per_cell": C.num([int(px_per_cell[px_per_cell > 0].min()), int(np.median(px_per_cell[px_per_cell > 0])), int(px_per_cell.max())],
                                               "pixels", "2 km pixels averaged into each Indonesia map cell: minimum, median, maximum (fewer where pixels are larger)"),
        "scan_time_minutes": C.num(C.rnd((headers[-1]["obs_end_mjd"] - headers[0]["obs_start_mjd"]) * 1440, 1), "minutes",
                                   "from the start of the first segment to the end of the last: the disk is not one instant"),
        "calibration": C.num({"slope": h0["cali_gain"], "intercept": h0["cali_offset"], "nominal_slope": h0["gain"],
                              "nominal_intercept": h0["offset"], "radiance_to_albedo": h0["rad_to_albedo"],
                              "used": h0["calibration_used"]}, "", "count to radiance (radiance = slope x count + intercept) and radiance to albedo, from block 5 of the header"),
        "valid_bits": C.num(h0["valid_bits"], "bits", "valid bits per count"),
        "header_projection": C.num({"CFAC": h0["CFAC"], "LFAC": h0["LFAC"], "COFF": h0["COFF"], "LOFF": h0["LOFF"],
                                    "Rs_km": h0["Rs_km"], "Req_km": h0["Req_km"], "Rpol_km": h0["Rpol_km"]}, "",
                                   "projection constants of the 0.5 km band-3 grid, from block 3; the 2 km grid uses CFAC = LFAC = 20466275, COFF = LOFF = 2750.5"),
    }
    seg_times = [{"segment": hh["segment"], "start_utc": mjd_to_iso(hh["obs_start_mjd"]), "end_utc": mjd_to_iso(hh["obs_end_mjd"])} for hh in headers]
    if "--keep" not in sys.argv:
        C.remove_raw(DEMO)
    meta = {
        "n": 6, "title": "Geostationary to map",
        "satellite": "Himawari-9", "instrument": "AHI (Advanced Himawari Imager), band 3, 0.64 um",
        "level": "Level-1b counts, calibrated to albedo (reflectance not divided by the cosine of the solar zenith angle)",
        "scene": {"slot": slot, "bucket": "s3://noaa-himawari9/AHI-L1b-FLDK/", "objects": keys, "segments": seg_times,
                  "satellite_in_header": h0["satellite"], "area": h0["area"]},
        "acquired_utc": seg_times[0]["start_utc"],
        "acquired_local": {"solar_time_at_subpoint": C.solar_time(seg_times[0]["start_utc"], h0["sub_lon"]),
                           "solar_time_at_lake_toba": C.solar_time(seg_times[0]["start_utc"], 98.83),
                           "rule": "local mean solar time = UTC + longitude / 15 hours, at the first segment's start"},
        "place": {"name": "The full disk seen from 140.7 E; the map region is Indonesia, with close-ups of Cenderawasih Bay and the Bird's Head (Papua) and of northern Sumatra with Lake Toba"},
        "crop": {"disk_grid": {"projection": PROJ, "size_px": [5500, 5500], "pixel_km_at_subpoint": 2.0,
                               "CFAC": 20466275, "LFAC": 20466275, "COFF": 2750.5, "LOFF": 2750.5},
                 "indonesia_map": dict(B_BOX, crs="EPSG:4326", size_px=[bw, bh]),
                 "closeups": {k2: dict(v, crs="EPSG:4326", size_px=[int(round((v["east"] - v["west"]) / v["step"])),
                                                                     int(round((v["north"] - v["south"]) / v["step"]))])
                              for k2, v in C_BOXES.items()}},
        "source": {"archive": "NOAA Open Data Dissemination on AWS, bucket noaa-himawari9 (anonymous)",
                   "urls": [f"{BUCKET}/{slot[:10].replace('-', '/')}/{slot[11:]}/{k2['key']}" for k2 in keys],
                   "registry": "https://registry.opendata.aws/noaa-himawari/",
                   "outline": "Natural Earth 1:10m admin 0 countries (public domain), for the Indonesia figures only"},
        "licence": {"name": "NOAA and JMA open data terms: attribution requested; no implied endorsement; modified data must not be presented as original",
                    "terms": "Himawari data is produced and managed by JMA. NOAA has rights to distribute this data freely and openly to the public. NOAA makes data openly available to ensure maximum use of our data, and to spur and encourage exploration and innovation throughout the industry. NOAA and JMA request attribution for the use or dissemination of unaltered data. However, it is not permissible to state or imply endorsement by or affiliation with NOAA or JMA. If you modify these data, you may not state or imply that it is original, unaltered data.",
                    "url": "https://registry.opendata.aws/noaa-himawari/"},
        "credit": "Himawari-9 data from the Japan Meteorological Agency, distributed by NOAA. Calibrated, averaged to 2 km and reprojected by openstudy.id; not the original data.",
        "encoding": {
            "albedo": "albedo = c' x (slope x count + intercept), with the updated slope and intercept and c' from the header; counts 65535 (error), 65534 (outside the scan) and above 2047 are no data",
            "two_km": "mean of 4 x 4 pixels at 0.5 km, only where all 16 are valid",
            "pictures": "grey = 255 x sqrt(albedo), clipped at albedo 1, the same for every layer",
            "disk_alpha": "himawari-disk.webp is transparent off the disk",
            "footprint": "himawari-footprint.png: 8-bit grey; ground length of one 2 km pixel along the line of sight in km = value / 10; 254 means 25.4 km or more; 255 = off the disk. Across the line of sight a pixel stays between 2.0 and about 2.4 km.",
            "footprint_rule": "across = d x a and along = d x a / cos(Z): d the distance to the satellite, a = 2 / 35786 radians, Z the view angle from straight up",
            "geolocation": "column and line to scan angle: x = (column - COFF) x 2^16 / CFAC degrees (columns counted from 1), the same for lines; then the geostationary projection above",
        },
        "files": [
            C.file_entry(f_a, "A: the full disk, 512 x 512, area mean, space transparent", role="picture"),
            C.file_entry(f_b, "B: Indonesia on a latitude-longitude map, 0.09375 degree cells, area mean", role="picture"),
            *files_c,
            C.file_entry(f_d, "D: ground length of one 2 km pixel along the line of sight on the disk grid, km x 10", role="values"),
        ],
        "numbers": numbers,
    }
    C.write_meta(SLUG, meta)


if __name__ == "__main__":
    main()
