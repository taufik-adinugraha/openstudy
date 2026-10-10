"""Demo 5, "Swath to grid": a NOAA-21 VIIRS granule in its own scan geometry and resampled to a map.

Downloads the 6-minute M-band granule (VJ202MOD, 750 m at nadir) and its geolocation (VJ203MOD) from NASA
LAADS with the Earthdata token, then writes:

  viirs-swath.webp         A: the whole granule as recorded (area mean to 512 x 515), turned 180 degrees so
                           north is up; turning is not resampling
  viirs-edge.webp          B: the swath's east edge as recorded, native pixels (lines 2528-3039, samples 0-511),
                           the same turn; pixels the instrument deletes (bow-tie) are black
  viirs-edge-bowtie.png    B's deleted pixels as a mask (255 = deleted), for the page to colour
  viirs-grid.webp          C: the same area on a 750 m map grid (UTM 50S), nearest neighbour
  viirs-nadir.webp         D: the same islands near nadir eight days later, native pixels, the same turn
  viirs-pixelsize.json     E: ground spacing between neighbouring pixels along the scan and along the track,
                           every 4th sample of one line, with the sensor zenith angle

The reflective-band numbers in the file are reflectance multiplied by the cosine of the solar zenith angle
(NASA VIIRS Level-1B Product User Guide, August 2021, version 3.0, section 5.1); this build divides by
that cosine, so the pictures show top-of-atmosphere reflectance.

Run:  .venv/bin/python demo5_swath.py        (add --keep to keep the downloads for a rerun)
"""
from __future__ import annotations

import sys

import numpy as np

import common as C

SLUG = "swath"
DEMO = "demo5"
LAADS_CLOUD = "https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads"
LAADS_ARCHIVE = "https://ladsweb.modaps.eosdis.nasa.gov/archive/allData/5201"
EDGE = {"l1b": "VJ202MOD.A2026230.0624.021.2026230122103.nc", "geo": "VJ203MOD.A2026230.0624.021.2026230121225.nc",
        "l1b_mb": 192.3, "geo_mb": 41.6, "day": "2026/230", "acquired": "2026-08-18T06:24:00Z"}
NADIR = {"l1b": "VJ202MOD.A2026238.0536.021.2026238100506.nc", "geo": "VJ203MOD.A2026238.0536.021.2026238095110.nc",
         "l1b_mb": 171.8, "geo_mb": 45.6, "day": "2026/238", "acquired": "2026-08-26T05:36:00Z"}
BANDS = ["M05", "M04", "M03"]       # red, green, blue
GRID = {"crs": "EPSG:32750", "x": (372000, 756000), "y": (8971000, 9163000), "px": 750, "w": 512, "h": 256}
EDGE_LINES = (2528, 3040)           # 32 whole scans
EDGE_SAMPLES = (0, 512)
STRETCH = {"max_reflectance": 0.45, "gamma": 2.2,
           "rule": "display = 255 x (reflectance / 0.45) ^ (1 / 2.2), clipped (the same for every layer)"}
BOWTIE = 65533


def fetch(name: str, short: str, day: str, mb: float, raw) -> "C.Path":
    tok = C.earthdata_token()
    h = {"Authorization": f"Bearer {tok}"}
    dest = raw / name
    try:
        return C.download(f"{LAADS_CLOUD}/{short}/{name}", dest, headers=h, what=name, approx_mb=mb)
    except SystemExit:
        raise
    except Exception as e:   # the archive route takes the same token
        C.log(f"cloud route failed ({type(e).__name__}); trying the LAADS archive")
        return C.download(f"{LAADS_ARCHIVE}/{short}/{day}/{name}", dest, headers=h, what=name, approx_mb=mb)


def read_granule(l1b_path, geo_path) -> dict:
    import h5py
    g = {}
    with h5py.File(l1b_path, "r") as f:
        g["attrs"] = {}
        for b in BANDS:
            v = f["observation_data"][b]
            dn = v[...]
            sf = float(np.ravel(v.attrs["scale_factor"])[0])
            ao = float(np.ravel(v.attrs.get("add_offset", [0.0]))[0])
            g[b] = dn
            g["attrs"][b] = {"scale_factor": sf, "add_offset": ao,
                             "long_name": v.attrs.get("long_name", b"").decode() if isinstance(v.attrs.get("long_name"), bytes) else str(v.attrs.get("long_name")),
                             "units": str(v.attrs.get("units", "")),
                             "valid_max": int(np.ravel(v.attrs["valid_max"])[0]) if "valid_max" in v.attrs else None}
        g["global"] = {k: (f.attrs[k].decode() if isinstance(f.attrs[k], bytes) else str(f.attrs[k]))
                       for k in ("time_coverage_start", "time_coverage_end", "platform", "instrument",
                                 "product_name", "LocalGranuleID", "DayNightFlag", "ProcessingVersion")
                       if k in f.attrs}
    with h5py.File(geo_path, "r") as f:
        gd = f["geolocation_data"]
        g["lat"] = gd["latitude"][...].astype(np.float64)
        g["lon"] = gd["longitude"][...].astype(np.float64)
        for k in ("sensor_zenith", "solar_zenith"):
            v = gd[k]
            sf = float(np.ravel(v.attrs.get("scale_factor", [1.0]))[0])
            raw = v[...].astype(np.float64)
            fill = np.ravel(v.attrs.get("_FillValue", [-32768]))[0]
            g[k] = np.where(raw == fill, np.nan, raw * sf)
    g["lat"][g["lat"] < -900] = np.nan
    g["lon"][g["lon"] < -900] = np.nan
    return g


def reflectance(g: dict) -> tuple[dict, np.ndarray, np.ndarray]:
    """Top-of-atmosphere reflectance per band (stored value / cos(solar zenith)); validity; bow-tie flag."""
    cos_sz = np.cos(np.radians(g["solar_zenith"]))
    out, ok = {}, np.ones(g[BANDS[0]].shape, bool)
    bowtie = g[BANDS[0]] == BOWTIE
    for b in BANDS:
        dn = g[b]
        valid = dn <= 65527
        a = g["attrs"][b]
        stored = dn.astype(np.float64) * a["scale_factor"] + a["add_offset"]
        out[b] = np.where(valid, stored / np.maximum(cos_sz, 0.05), np.nan)
        ok &= valid
    return out, ok & np.isfinite(cos_sz), bowtie


def picture(refl: dict, ok: np.ndarray) -> np.ndarray:
    rgb = np.dstack([refl[b] for b in BANDS])
    img = C.to_u8(255 * np.clip(np.nan_to_num(rgb) / STRETCH["max_reflectance"], 0, 1) ** (1 / STRETCH["gamma"]))
    img[~ok] = 0
    return img


def area_mean(a: np.ndarray, ok: np.ndarray, w: int, h: int) -> tuple[np.ndarray, np.ndarray]:
    from PIL import Image
    num = np.asarray(Image.fromarray(np.where(ok, a, 0).astype(np.float32)).resize((w, h), Image.BOX))
    den = np.asarray(Image.fromarray(ok.astype(np.float32)).resize((w, h), Image.BOX))
    return num / np.maximum(den, 1e-6), den > 0


def geodesic(lon1, lat1, lon2, lat2):
    from pyproj import Geod
    _, _, d = Geod(ellps="WGS84").inv(lon1, lat1, lon2, lat2)
    return d / 1000.0


def main():
    keep = "--keep" in sys.argv
    out = C.out_dir(SLUG)
    raw = C.raw_dir(DEMO)
    # ---------------- the edge granule
    l1b = fetch(EDGE["l1b"], "VJ202MOD", EDGE["day"], EDGE["l1b_mb"], raw)
    geo = fetch(EDGE["geo"], "VJ203MOD", EDGE["day"], EDGE["geo_mb"], raw)
    g = read_granule(l1b, geo)
    refl, ok, bowtie = reflectance(g)
    nl, ns = ok.shape
    C.log(f"granule {nl} x {ns}; valid {ok.mean():.3f}; bow-tie deleted {bowtie.mean():.4f}")

    # A: whole granule, area mean to 512 x 515, turned 180 degrees
    wa, ha = 512, int(round(512 * nl / ns))
    ra = {}
    for b in BANDS:
        ra[b], oka = area_mean(np.nan_to_num(refl[b]), ok, wa, ha)
    img_a = picture(ra, oka)[::-1, ::-1]
    f_a = C.save_display(img_a, out / "viirs-swath.webp", 80)
    # where B sits in A (after the turn)
    def a_xy(line, sample):
        return round((ns - sample) / ns * wa, 1), round((nl - line) / nl * ha, 1)
    x0, y0 = a_xy(EDGE_LINES[1], EDGE_SAMPLES[1])
    x1, y1 = a_xy(EDGE_LINES[0], EDGE_SAMPLES[0])
    edge_in_a = {"left": x0, "top": y0, "right": x1, "bottom": y1}

    # B: native edge window
    sl = slice(*EDGE_LINES)
    ss = slice(*EDGE_SAMPLES)
    rb = {b: refl[b][sl, ss] for b in BANDS}
    okb = ok[sl, ss]
    img_b = picture(rb, okb)[::-1, ::-1]
    f_b = C.save_display(img_b, out / "viirs-edge.webp", 82)
    bt_b = (bowtie[sl, ss][::-1, ::-1] * 255).astype(np.uint8)
    f_bt = C.save_lossless(bt_b, out / "viirs-edge-bowtie.png")

    # C: nearest neighbour onto the 750 m UTM grid
    from pyproj import Transformer
    from scipy.spatial import cKDTree
    t = Transformer.from_crs("EPSG:4326", GRID["crs"], always_xy=True)
    lon, lat = g["lon"], g["lat"]
    sel = ok & (lon > 114.5) & (lon < 120.7) & (lat > -10.4) & (lat < -6.5)
    li, si = np.nonzero(sel)
    sx, sy = t.transform(lon[sel], lat[sel])
    tree = cKDTree(np.column_stack([sx, sy]))
    cols, rows = np.meshgrid(np.arange(GRID["w"]), np.arange(GRID["h"]))
    cx = GRID["x"][0] + (cols + 0.5) * GRID["px"]
    cy = GRID["y"][1] - (rows + 0.5) * GRID["px"]
    dist, idx = tree.query(np.column_stack([cx.ravel(), cy.ravel()]), distance_upper_bound=2000)
    filled = np.isfinite(dist)
    rc = {}
    for b in BANDS:
        v = np.full(cx.size, np.nan)
        v[filled] = refl[b][li[idx[filled]], si[idx[filled]]]
        rc[b] = v.reshape(cx.shape)
    okc = filled.reshape(cx.shape)
    f_c = C.save_display(picture(rc, okc), out / "viirs-grid.webp", 82)
    used = idx[filled]
    n_cells, n_src = int(filled.sum()), int(np.unique(used).size)
    src_lines = li[used]
    src_samples = si[used]
    vz_c = g["sensor_zenith"][src_lines, src_samples]

    # E: pixel spacing along the scan and along the track, for every sample: the median over all 201 scans of
    # detector 7 (and its neighbour, detector 8), so that hills and mountains under single lines do not add noise
    det = 7
    lines = np.arange(det, nl - 1, 16)
    sc_rows, tr_rows = [], []
    for ln in lines:
        la, lo = lat[ln], lon[ln]
        if not (np.isfinite(la).all() and np.isfinite(lo).all() and np.isfinite(lat[ln + 1]).all()):
            continue
        sc_rows.append(geodesic(lo[:-1], la[:-1], lo[1:], la[1:]))
        tr_rows.append(geodesic(lo, la, lon[ln + 1], lat[ln + 1]))
    along_scan = np.median(np.array(sc_rows), axis=0)          # 3199 values: between sample s and s + 1
    along_track = np.median(np.array(tr_rows), axis=0)         # 3200 values
    vz = np.nanmedian(g["sensor_zenith"][lines], axis=0)
    nadir_s = int(np.nanargmin(vz))
    steps = 4
    pix = {"scans_used": len(sc_rows), "detector": det, "every": steps, "sample": list(range(0, ns, steps)),
           "along_scan_km": [C.rnd(along_scan[min(s, ns - 2)], 3) for s in range(0, ns, steps)],
           "along_track_km": [C.rnd(along_track[s], 3) for s in range(0, ns, steps)],
           "sensor_zenith_deg": [C.rnd(vz[s], 2) for s in range(0, ns, steps)],
           "about": "ground distance between neighbouring pixel centres, km: along the scan (sample s to s + 1) and along "
                    "the track (detector 7 to 8 of the same scan); median over the granule's scans; sample 0 is the east "
                    "end of the scan in this granule"}
    # aggregation-zone jumps: where the along-scan spacing steps
    # (one spacing straddles each boundary and sits halfway, so neighbouring hits form one boundary)
    hits = list(np.nonzero(np.abs(np.diff(along_scan)) > 0.05)[0])
    jumps = []
    while hits:
        a = b = hits.pop(0)
        while hits and hits[0] == b + 1:
            b = hits.pop(0)
        jumps.append({"last_sample_of_zone": int(a + 1), "first_sample_of_next": int(b + 1),
                      "spacing_before_km": C.rnd(along_scan[a], 3), "spacing_after_km": C.rnd(along_scan[b + 1], 3)})
    f_e = C.write_json(out / "viirs-pixelsize.json", pix, compact=True)

    scan_width = float(np.nansum(along_scan))
    edge_meta = {"granules": {"l1b": EDGE["l1b"], "geo": EDGE["geo"]}, "global": g["global"]}
    box = (slice(2632, 2953), slice(0, 329))
    box_vz = g["sensor_zenith"][box]
    box_sz = g["solar_zenith"][box]
    numbers = {
        "granule_lines_samples": C.num([nl, ns], "pixels", "lines x samples in the 6-minute granule (16 detector lines per scan)"),
        "scans": C.num(nl // 16, "scans", "scans in the granule"),
        "along_scan_nadir_km": C.num(C.rnd(along_scan[nadir_s], 3), "km", "spacing along the scan at nadir", sample=nadir_s),
        "along_scan_edge_km": C.num(C.rnd(along_scan[0], 3), "km", "spacing along the scan at the swath edge (sample 0)"),
        "along_scan_at_sample": C.num({"10": C.rnd(along_scan[10], 3), "100": C.rnd(along_scan[100], 3),
                                       "329": C.rnd(along_scan[329], 3)}, "km", "spacing along the scan at a few samples near the edge"),
        "along_track_nadir_km": C.num(C.rnd(along_track[nadir_s], 3), "km", "spacing along the track at nadir"),
        "along_track_edge_km": C.num(C.rnd(along_track[0], 3), "km", "spacing along the track at the swath edge"),
        "edge_over_nadir_along_scan": C.num(C.rnd(along_scan[0] / along_scan[nadir_s], 2), "times", "edge spacing divided by nadir spacing, along the scan"),
        "edge_over_nadir_area": C.num(C.rnd(along_scan[0] * along_track[0] / (along_scan[nadir_s] * along_track[nadir_s]), 2), "times",
                                      "ground area per pixel at the edge divided by that at nadir (spacing products)"),
        "aggregation_jumps": C.num(jumps, "sample", "the four places where the along-scan spacing steps, because the onboard aggregation changes (3, 2, then 1 detector samples per pixel towards the edges); spacing on either side, in sample order"),
        "scan_ground_length_km": C.num(C.rnd(scan_width, 0), "km", "ground length of one scan, edge to edge (sum of the median spacings)"),
        "sensor_zenith_edge_deg": C.num(C.rnd(max(vz[0], vz[-1]), 1), "degrees", "view angle from the vertical at the swath edge"),
        "islands_sensor_zenith_deg": C.num([C.rnd(np.nanmin(box_vz), 1), C.rnd(np.nanmax(box_vz), 1)], "degrees",
                                           "range of view angles over Lombok and Sumbawa (lines 2632-2952, samples 0-328)"),
        "islands_solar_zenith_deg": C.num(C.rnd(np.nanmean(box_sz), 1), "degrees", "mean solar zenith angle over the islands"),
        "bowtie_deleted_share_granule": C.num(C.rnd(bowtie.mean(), 4), "fraction", "pixels deleted on board in the whole granule (bow-tie)"),
        "bowtie_deleted_share_edge_window": C.num(C.rnd(bowtie[sl, ss].mean(), 4), "fraction", "pixels deleted in layer B"),
        "map_cells_filled": C.num(n_cells, "cells", "map cells with a recorded pixel within 2 km", of=GRID["w"] * GRID["h"]),
        "map_cells_per_source_pixel": C.num(C.rnd(n_cells / n_src, 2), "cells",
                                            "map cells per distinct recorded pixel in layer C: values repeat where pixels are larger than the 750 m cells"),
        "map_sensor_zenith_deg": C.num([C.rnd(np.nanmin(vz_c), 1), C.rnd(np.nanmax(vz_c), 1)], "degrees", "view angles of the pixels used in layer C"),
        "reflectance_scale_factor": C.num(g["attrs"]["M05"]["scale_factor"], "", "scale_factor of M03, M04, M05 in this granule",
                                          per_band={b: g["attrs"][b]["scale_factor"] for b in BANDS},
                                          add_offset={b: g["attrs"][b]["add_offset"] for b in BANDS}),
    }

    if not keep:
        l1b.unlink(); geo.unlink()
        C.log(f"edge granule removed; {C.free_mb():.0f} MB free")

    # ---------------- D: the nadir companion
    files_d, nadir_numbers = [], {}
    try:
        l1b2 = fetch(NADIR["l1b"], "VJ202MOD", NADIR["day"], NADIR["l1b_mb"], raw)
        geo2 = fetch(NADIR["geo"], "VJ203MOD", NADIR["day"], NADIR["geo_mb"], raw)
        g2 = read_granule(l1b2, geo2)
        refl2, ok2, _ = reflectance(g2)
        # centre of the islands' box in the edge granule
        clon, clat = float(np.nanmean(lon[box])), float(np.nanmean(lat[box]))
        dd = (g2["lon"] - clon) ** 2 + (g2["lat"] - clat) ** 2
        cl, cs = np.unravel_index(np.nanargmin(dd), dd.shape)
        l0 = max(0, min(g2["lat"].shape[0] - 512, (cl // 16) * 16 - 256))
        s0 = max(0, min(g2["lat"].shape[1] - 512, cs - 256))
        rd = {b: refl2[b][l0:l0 + 512, s0:s0 + 512] for b in BANDS}
        img_d = picture(rd, ok2[l0:l0 + 512, s0:s0 + 512])[::-1, ::-1]
        f_d = C.save_display(img_d, out / "viirs-nadir.webp", 82)
        files_d.append(C.file_entry(f_d, "D: the same islands near nadir eight days later, native pixels, turned 180 degrees", role="picture"))
        vz2 = g2["sensor_zenith"][l0:l0 + 512, s0:s0 + 512]
        nadir_numbers = {"nadir_window": C.num({"lines": [int(l0), int(l0 + 512)], "samples": [int(s0), int(s0 + 512)]}, "pixels", "native window of layer D"),
                         "nadir_sensor_zenith_deg": C.num([C.rnd(np.nanmin(vz2), 1), C.rnd(np.nanmax(vz2), 1)], "degrees", "view angles in layer D")}
        edge_meta["nadir_granules"] = {"l1b": NADIR["l1b"], "geo": NADIR["geo"], "global": g2["global"]}
        if not keep:
            l1b2.unlink(); geo2.unlink()
    except SystemExit as e:
        C.log(f"layer D skipped: {e}")

    numbers.update(nadir_numbers)
    if not keep:
        C.remove_raw(DEMO)
    meta = {
        "n": 5, "title": "Swath to grid",
        "satellite": "NOAA-21", "instrument": "VIIRS, moderate-resolution bands M03, M04, M05 (750 m at nadir)",
        "level": "Level-1B (calibrated, in scan geometry) with terrain-corrected geolocation",
        "scene": {"l1b": EDGE["l1b"], "geolocation": EDGE["geo"], "collection": "VJ202MOD / VJ203MOD version 2.1",
                  "nadir_companion": {"l1b": NADIR["l1b"], "geolocation": NADIR["geo"], "acquired_utc": NADIR["acquired"]},
                  "file_attributes": edge_meta},
        "acquired_utc": g["global"].get("time_coverage_start", EDGE["acquired"]),
        "acquired_local": C.local_time(g["global"].get("time_coverage_start", EDGE["acquired"]).replace(".000Z", "Z")),
        "pass": {"day_night": g["global"].get("DayNightFlag"),
                 "direction": "ascending (northbound)" if np.nanmean(lat[-16]) > np.nanmean(lat[0]) else "descending (southbound)"},
        "place": {"name": "Lombok and Sumbawa, West Nusa Tenggara",
                  "contents": "The two islands with the calderas of Rinjani and Tambora, Saleh Bay and the small islands around them, seen at the east edge of the swath. The native windows (B and D) also take in part of Bali to the west."},
        "crop": {"scan_window_edge": {"lines": list(EDGE_LINES), "samples": list(EDGE_SAMPLES)},
                 "map_grid": {"crs": GRID["crs"], "x": list(GRID["x"]), "y": list(GRID["y"]), "pixel_m": GRID["px"],
                              "size_px": [GRID["w"], GRID["h"]], "lonlat": C.utm_box_lonlat(GRID["crs"], GRID["x"], GRID["y"])},
                 "edge_window_in_swath_picture": edge_in_a},
        "bands": [{"band": "M05", "centre_um": 0.672, "use": "red"}, {"band": "M04", "centre_um": 0.555, "use": "green"},
                  {"band": "M03", "centre_um": 0.488, "use": "blue"}],
        "source": {"archive": "NASA LAADS DAAC (Earthdata login)",
                   "urls": [f"{LAADS_CLOUD}/VJ202MOD/{EDGE['l1b']}", f"{LAADS_CLOUD}/VJ203MOD/{EDGE['geo']}",
                            f"{LAADS_CLOUD}/VJ202MOD/{NADIR['l1b']}", f"{LAADS_CLOUD}/VJ203MOD/{NADIR['geo']}"],
                   "product_pages": ["https://ladsweb.modaps.eosdis.nasa.gov/missions-and-measurements/products/VJ202MOD/",
                                     "https://ladsweb.modaps.eosdis.nasa.gov/missions-and-measurements/products/VJ203MOD/"],
                   "user_guide": "https://ladsweb.modaps.eosdis.nasa.gov/api/v2/content/archives/Document%20Archive/Science%20Data%20Product%20Documentation/Processing%20and%20Algorithm%20Version%20History/NASA_VIIRS_L1B_UG_August_2021.pdf"},
        "licence": {"name": "NASA Earth science data: free and open; cite the product DOI; no implied endorsement",
                    "url": "https://www.earthdata.nasa.gov/engage/open-data-services-software-policies/data-use-guidance"},
        "credit": "NOAA-21 VIIRS data from NASA's LAADS archive (VJ202MOD and VJ203MOD, version 2.1).",
        "citations": ["VCST Team (2025). VIIRS/JPSS2 Moderate Resolution 6-Min L1B Swath 750 m, V2.1. NASA LAADS DAAC. doi:10.5067/VIIRS/VJ202MOD.021",
                      "VCST Team (2025). VIIRS/JPSS2 Moderate Resolution Terrain-Corrected Geolocation 6-Min L1 Swath 750 m, V2.1. NASA LAADS DAAC. doi:10.5067/VIIRS/VJ203MOD.021"],
        "encoding": {
            "stored_value": "the M-band numbers are reflectance multiplied by the cosine of the solar zenith angle: stored x scale_factor + add_offset = reflectance x cos(solar zenith)",
            "stored_value_source": "NASA VIIRS Level-1B Product User Guide, August 2021, version 3.0, section 5.1: \"The stored reflectance is actually the product of the true reflectance and the cosine of the solar zenith angle at the pixel location; you need to divide the reconstituted reflectance by the cosine of solar zenith to obtain reflectance.\"",
            "pictures_show": "top-of-atmosphere reflectance: stored value x scale_factor / cos(solar zenith), the solar zenith from the geolocation file",
            "stretch": STRETCH,
            "turn": "layers A, B and D are turned 180 degrees (both axes reversed) so that north is roughly up and east right; no pixel is moved relative to its neighbours",
            "bowtie_mask": "viirs-edge-bowtie.png: 255 where the pixel was deleted on board (flag 65533), 0 elsewhere; same orientation as viirs-edge.webp",
            "map": "layer C: each 750 m cell takes the recorded pixel whose centre is nearest, within 2 km (black if none)",
            "flags": "stored numbers 65532 missing, 65533 deleted (bow-tie), 65534 calibration failed, 65535 fill",
        },
        "files": [
            C.file_entry(f_a, "A: the whole granule as recorded, area mean to 512 x 515, turned 180 degrees", role="picture"),
            C.file_entry(f_b, "B: the swath's east edge, native pixels, turned 180 degrees; deleted pixels black", role="picture"),
            C.file_entry(f_bt, "B's pixels deleted on board (bow-tie), 255 = deleted", role="mask"),
            C.file_entry(f_c, "C: the same area on a 750 m map grid (UTM zone 50 south), nearest neighbour", role="picture"),
            *files_d,
            C.file_entry(f_e, "E: ground spacing along the scan and along the track for every 4th sample (median over the scans)", role="values"),
        ],
        "numbers": numbers,
    }
    C.write_meta(SLUG, meta)


if __name__ == "__main__":
    main()
