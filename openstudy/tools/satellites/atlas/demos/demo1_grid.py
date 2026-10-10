"""Demo 1, "A picture is a grid of numbers": a Sentinel-2 Level-2A crop over Mount Batur and Lake Batur.

Reads a 512 x 512 window (10 m) of B02, B03, B04, B08 from the item's cloud-optimised GeoTIFFs on the
Microsoft Planetary Computer, converts the numbers to surface reflectance with the offset and scale read
from the product's own metadata, and writes:

  batur-values-rgb.webp   B04, B03, B02 as 8-bit numbers (lossless): reflectance = value x 0.0025
  batur-values-nir.webp   B08 the same way (greyscale, lossless)
  batur-true.webp         true colour (B04, B03, B02) for the eye
  batur-false.webp        false colour (B08, B04, B03)
  batur-ndvi.webp         the vegetation index (B08 - B04) / (B08 + B04) on a colour ramp

and its manifest entry (out/meta/grid.json) with every number the page quotes.

Run:  .venv/bin/python demo1_grid.py
"""
from __future__ import annotations

import numpy as np

import common as C

SLUG = "grid"
COLL = "sentinel-2-l2a"
ITEM = "S2C_MSIL2A_20260913T021531_R003_T50LLR_20260913T063216"
CRS = "EPSG:32750"
X = (320340, 325460)
Y = (9084740, 9089860)
BANDS = [("B02", "blue", 0.49), ("B03", "green", 0.56), ("B04", "red", 0.665), ("B08", "near infrared", 0.842)]
STEP = 0.0025             # reflectance per 8-bit step
# Display stretch, shared with demo 2 so the two levels compare on one scale.
STRETCH = {"max_reflectance": 0.25, "gamma": 2.0,
           "rule": "display = 255 x (reflectance / 0.25) ^ (1 / 2), clipped to 0-255"}
FALSE_STRETCH = {"max_reflectance": 0.45, "gamma": 2.0,
                 "rule": "display = 255 x (reflectance / 0.45) ^ (1 / 2), clipped to 0-255 (B08, B04, B03)"}
# One hue, light to dark (a sequential ramp: lightness falls steadily; checked with the dataviz validator).
# Values at or below 0 (water, bare rock) take the lightest step: no vegetation signal.
NDVI_STOPS = [(0.0, (0xe6, 0xea, 0xdf)), (0.2, (0xc9, 0xe0, 0xb4)), (0.4, (0x94, 0xc4, 0x7f)),
              (0.6, (0x57, 0xa0, 0x4f)), (0.8, (0x23, 0x7a, 0x2e)), (0.9, (0x0c, 0x53, 0x20))]
SCL_NAMES = {0: "no data", 1: "saturated or defective", 2: "dark area (shadow)", 3: "cloud shadow",
             4: "vegetation", 5: "not vegetated (bare)", 6: "water", 7: "unclassified",
             8: "cloud, medium probability", 9: "cloud, high probability", 10: "thin cirrus", 11: "snow or ice"}


def stretch(r, s):
    return C.to_u8(255 * np.clip(r / s["max_reflectance"], 0, 1) ** (1 / s["gamma"]))


def read_l2a(item: dict, bands=("B02", "B03", "B04", "B08")) -> tuple[dict, dict, dict]:
    """DN windows of the bands plus SCL and AOT, and the metadata (shared with demo 2)."""
    mtd = C.s2_metadata(C.http_get(C.pc_sign(item["assets"]["product-metadata"]["href"], COLL)), "L2A")
    dn, info = {}, {}
    for b in bands:
        a, inf = C.read_window(C.pc_sign(item["assets"][b]["href"], COLL), X, Y, expect_px=10)
        assert a.shape == (512, 512), (b, a.shape)
        dn[b], info[b] = a, inf
        C.log(f"read {b}: window col {inf['col']} row {inf['row']}, median DN {int(np.median(a))}")
    scl, info["SCL"] = C.read_window(C.pc_sign(item["assets"]["SCL"]["href"], COLL), X, Y, expect_px=20)
    aot, info["AOT"] = C.read_window(C.pc_sign(item["assets"]["AOT"]["href"], COLL), X, Y)
    dn["SCL"], dn["AOT"] = scl, aot
    return dn, info, mtd


def main():
    out = C.out_dir(SLUG)
    item = C.pc_item(COLL, ITEM)
    props = item["properties"]
    sensed = C.tile_sensing_time(item, COLL)      # the tile's own time, not the datatake's start
    dn, info, mtd = read_l2a(item)
    q_all = mtd["quantification"]
    refl, q, nodata = {}, {}, {}
    for b, _, _ in BANDS:
        off = mtd["offsets"][b]
        bad = dn[b] == 0          # 0 is the product's no-data number
        nodata[b] = [{"col": int(c), "row": int(r), "scl": int(dn["SCL"][r // 2, c // 2]),
                      "lonlat": C.pixel_lonlat(CRS, X[0], Y[1], 10, c, r)} for r, c in zip(*np.nonzero(bad))]
        if bad.sum() > 20:
            raise SystemExit(f"{b}: {bad.sum()} no-data pixels in the crop")
        r = (dn[b].astype(np.float64) + off) / q_all
        for rr, cc in zip(*np.nonzero(bad)):   # fill the odd missing pixel from its neighbours (pictures only)
            win = r[max(rr - 1, 0):rr + 2, max(cc - 1, 0):cc + 2][~bad[max(rr - 1, 0):rr + 2, max(cc - 1, 0):cc + 2]]
            r[rr, cc] = np.median(win) if win.size else np.median(r[~bad])
        refl[b] = r
        q[b] = np.clip(np.round(r / STEP), 0, 255).astype(np.uint8)
        q[b][bad] = 0

    # value grids (exact 8-bit numbers for the hover)
    f_rgb = C.save_lossless(np.dstack([q["B04"], q["B03"], q["B02"]]), out / "batur-values-rgb.webp")
    f_nir = C.save_lossless(q["B08"], out / "batur-values-nir.webp")
    # pictures
    f_true = C.save_display(np.dstack([stretch(refl[b], STRETCH) for b in ("B04", "B03", "B02")]),
                            out / "batur-true.webp", 85)
    f_false = C.save_display(np.dstack([stretch(refl[b], FALSE_STRETCH) for b in ("B08", "B04", "B03")]),
                             out / "batur-false.webp", 85)
    ndvi = (refl["B08"] - refl["B04"]) / np.maximum(refl["B08"] + refl["B04"], 1e-6)
    f_ndvi = C.save_display(C.ramp(ndvi, NDVI_STOPS), out / "batur-ndvi.webp", 85)

    # numbers
    scl = dn["SCL"]
    scl10 = np.repeat(np.repeat(scl, 2, 0), 2, 1)
    classes, counts = np.unique(scl, return_counts=True)
    scl_share = {SCL_NAMES.get(int(c), str(c)): round(float(n) / scl.size, 4) for c, n in zip(classes, counts)}
    masked = np.isin(scl, [3, 8, 9, 10]).mean()
    ndvi_q = (q["B08"].astype(float) - q["B04"]) / np.maximum(q["B08"].astype(float) + q["B04"], 1)
    by_class = {}
    for c, name in ((4, "vegetation"), (5, "not vegetated (bare)"), (6, "water")):
        m = scl10 == c
        if m.sum() > 100:
            by_class[name] = {"pixels": int(m.sum()), "ndvi_median": C.rnd(np.median(ndvi[m]), 2),
                              "reflectance_median": {b: C.rnd(np.median(refl[b][m]), 3) for b, _, _ in BANDS}}
    err = np.abs(ndvi_q - ndvi)
    land = scl10 != 6
    numbers = {
        "pixels_across": C.num(512, "pixels", "width and height of the crop"),
        "pixels_in_crop": C.num(512 * 512, "pixels", "pixels in the crop"),
        "pixel_m": C.num(10, "m", "side of one pixel on the ground"),
        "crop_km": C.num(5.12, "km", "side of the crop"),
        "numbers_in_crop": C.num(512 * 512 * len(BANDS), "values", "pixels x bands in the four-band crop"),
        "quantification_value": C.num(q_all, "", "BOA_QUANTIFICATION_VALUE in MTD_MSIL2A.xml"),
        "add_offset": C.num(mtd["offsets"]["B04"], "", "BOA_ADD_OFFSET in MTD_MSIL2A.xml (the same for B02, B03, B04, B08)"
                            if len({mtd["offsets"][b] for b, _, _ in BANDS}) == 1 else "BOA_ADD_OFFSET of B04",
                            per_band={b: mtd["offsets"][b] for b, _, _ in BANDS}),
        "page_step": C.num(STEP, "reflectance", "one step of the 8-bit numbers the page reads: reflectance = value x 0.0025"),
        "dn_median": C.num({b: int(np.median(dn[b])) for b, _, _ in BANDS}, "DN", "median stored number per band over the crop"),
        "reflectance_median": C.num({b: C.rnd(np.median(refl[b]), 4) for b, _, _ in BANDS}, "reflectance",
                                    "median surface reflectance per band over the crop"),
        "reflectance_p98": C.num({b: C.rnd(np.percentile(refl[b], 98), 4) for b, _, _ in BANDS}, "reflectance",
                                 "98th percentile per band"),
        "share_above_page_range": C.num({b: C.rnd((refl[b] > 255 * STEP).mean(), 5) for b, _, _ in BANDS}, "fraction",
                                        "pixels brighter than 0.6375, which the 8-bit numbers cap at 255"),
        "share_below_zero": C.num({b: C.rnd((refl[b] < 0).mean(), 5) for b, _, _ in BANDS}, "fraction",
                                  "pixels with a stored number below the offset (negative reflectance), shown as 0"),
        "scene_classes": C.num(scl_share, "fraction", "Level-2A scene classification over the crop (20 m cells)"),
        "cloud_or_shadow_share": C.num(C.rnd(masked, 4), "fraction", "cloud, cloud shadow or cirrus in the crop"),
        "by_class": C.num(by_class, "", "median NDVI and reflectance per scene class"),
        "ndvi_range_rule": C.num([-1, 1], "", "NDVI = (B08 - B04) / (B08 + B04)"),
        "aot_mean": C.num(C.rnd(dn["AOT"].astype(float).mean() / mtd["aot_quantification"], 3), "",
                          "mean aerosol optical thickness over the crop (AOT asset / AOT_QUANTIFICATION_VALUE)"),
        "mean_solar_zenith_deg": C.num(C.rnd(props.get("s2:mean_solar_zenith"), 2), "degrees", "tile mean, item metadata"),
        "nodata_pixels": C.num({b: v for b, v in nodata.items() if v}, "pixels",
                               "pixels whose stored number is 0 (no data); their 8-bit value is 0 and the pictures fill them from the neighbours"),
        "page_ndvi_error": C.num(
            {"land_p99": C.rnd(np.percentile(err[land], 99), 3), "land_max": C.rnd(err[land].max(), 3),
             "water_p99": C.rnd(np.percentile(err[~land], 99), 3)}, "",
            "NDVI from the page's 8-bit numbers minus NDVI at full precision (absolute): small on land; over dark "
            "water the red and near-infrared numbers are only a few steps, so the index computed from them is rough"),
    }
    crop = {"crs": CRS, "x": list(X), "y": list(Y), "pixel_m": 10, "size_px": [512, 512],
            "lonlat": C.utm_box_lonlat(CRS, X, Y),
            "window_in_tile": {"col": info["B04"]["col"], "row": info["B04"]["row"], "origin": info["B04"]["origin"]}}
    meta = {
        "n": 1, "title": "A picture is a grid of numbers",
        "satellite": "Sentinel-2C", "instrument": "MSI (MultiSpectral Instrument)",
        "level": "Level-2A (surface reflectance)",
        "scene": {"item_id": ITEM, "product": mtd["product_uri"], "tile": props.get("s2:mgrs_tile"),
                  "relative_orbit": props.get("sat:relative_orbit"), "processing_baseline": mtd["processing_baseline"],
                  "product_doi": mtd["product_doi"]},
        "acquired_utc": sensed,
        "acquired_local": C.local_time(sensed),
        "place": {"name": "Mount Batur and Lake Batur, Kintamani, Bali",
                  "contents": "The summit crater and lava fields of Batur's cone, farm plots and villages on the lake's western shore, forest, and the western half of the lake."},
        "crop": crop,
        "bands": [{"band": b, "name": n, "centre_um": w, "pixel_m": 10} for b, n, w in BANDS],
        "source": {"archive": "Microsoft Planetary Computer, collection sentinel-2-l2a",
                   "stac_item": f"{C.PC_STAC}/collections/{COLL}/items/{ITEM}",
                   "dataset_page": "https://planetarycomputer.microsoft.com/dataset/sentinel-2-l2a"},
        "licence": {"name": "Copernicus Sentinel data terms (free, full and open; attribution required; modified data must say so)",
                    "url": "https://sentinel.esa.int/documents/247904/690755/Sentinel_Data_Legal_Notice"},
        "credit": "Contains modified Copernicus Sentinel data 2026.",
        "encoding": {
            "values": "batur-values-rgb.webp holds B04 (red channel), B03 (green), B02 (blue); batur-values-nir.webp holds B08. Each 8-bit value v means surface reflectance v x 0.0025 (0 to 0.6375), rounded from the stored number.",
            "stored_to_reflectance": "reflectance = (stored number {} {:g}) / {:g}".format(
                "-" if mtd["offsets"]["B04"] < 0 else "+", abs(mtd["offsets"]["B04"]), q_all),
            "to_page_value": "value = round(reflectance / 0.0025), clipped to 0-255",
            "true_colour_stretch": STRETCH, "false_colour_stretch": FALSE_STRETCH,
            "ndvi_colours": [{"ndvi": v, "rgb": list(c)} for v, c in NDVI_STOPS],
            "ndvi_colour_rule": "linear between the stops; at or below 0 the lightest colour, above 0.9 the darkest",
        },
        "files": [
            C.file_entry(f_rgb, "B04, B03, B02 surface reflectance as 8-bit numbers (lossless)", role="values"),
            C.file_entry(f_nir, "B08 surface reflectance as 8-bit numbers (lossless)", role="values"),
            C.file_entry(f_true, "true colour (B04, B03, B02)", role="picture"),
            C.file_entry(f_false, "false colour (B08, B04, B03): plants red", role="picture"),
            C.file_entry(f_ndvi, "vegetation index (NDVI) on a colour ramp", role="picture"),
        ],
        "numbers": numbers,
    }
    C.write_meta(SLUG, meta)


if __name__ == "__main__":
    main()
