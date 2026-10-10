"""Demo 2, "What arrives is not a photograph": the same Batur crop at the top of the atmosphere
(Level-1C) and at the surface (Level-2A).

Level-1C comes from Google Cloud's public copy of the Sentinel-2 archive (anonymous HTTPS). Each band's
JPEG 2000 file (about 100 MB) is downloaded on its own, checked against the bucket's md5, cut to the same
512 x 512 window as demo 1, and deleted before the next. The Level-2A pixels are read again from the
Planetary Computer, so the two levels line up one to one.

Writes, next to demo 1's surface layers:

  batur-toa-values-rgb.webp   B04, B03, B02 at the top of the atmosphere, 8-bit (value x 0.0025), lossless
  batur-toa-true.webp         true colour at the top of the atmosphere, demo 1's stretch
  batur-toa-minus-surface-blue.webp             top of atmosphere minus surface, blue band, on a colour ramp
  batur-samples.json          sample pixels with their exact stored numbers at both levels

and out/meta/levels.json with the scale and offset of each level read from its metadata.

Run:  .venv/bin/python demo2_levels.py
"""
from __future__ import annotations

import numpy as np

import common as C
import demo1_grid as D1

SLUG = "levels"
DEMO = "demo2"
L1C_PRODUCT = "S2C_MSIL1C_20260913T021531_N0512_R003_T50LLR_20260913T055132.SAFE"
L1C_HTTPS = f"https://storage.googleapis.com/gcp-public-data-sentinel-2/tiles/50/L/LR/{L1C_PRODUCT}/"
L1C_GRANULE = "GRANULE/L1C_T50LLR_A010555_20260913T023951/IMG_DATA/"
L1C_FILES = {
    "B02": ("T50LLR_20260913T021531_B02.jp2", 101337230, "pK7JbqxvEyk1C5EQC9aKgw=="),
    "B03": ("T50LLR_20260913T021531_B03.jp2", 103737595, "+o5imlx6pI1+k/Liiih7Rw=="),
    "B04": ("T50LLR_20260913T021531_B04.jp2", 105427037, "F971Hwa1lcUJdzWOoSLi2Q=="),
    "B08": ("T50LLR_20260913T021531_B08.jp2", 110108149, "WxSlr3LOaMTZU+ObfBCArQ=="),
}
BANDS = ["B02", "B03", "B04", "B08"]
# One hue (violet), light to dark: a sequential ramp, checked with the dataviz validator.
HAZE_STOPS = [(0.0, (0xf3, 0xf0, 0xf8)), (0.02, (0xdc, 0xd2, 0xec)), (0.04, (0xa0, 0x92, 0xd6)),
              (0.06, (0x66, 0x54, 0xb2)), (0.08, (0x34, 0x1e, 0x70))]


def patch_ok(mask: np.ndarray, r: int, c: int, h: int = 2) -> bool:
    return 0 + h <= r < mask.shape[0] - h and h <= c < mask.shape[1] - h and mask[r - h:r + h + 1, c - h:c + h + 1].all()


def pick_samples(l2a: dict, scl10: np.ndarray) -> list[dict]:
    """Six sample pixels, each at the centre of a 5 x 5 patch of one kind of ground, chosen by rule."""
    from scipy.ndimage import uniform_filter
    r = {b: l2a[b] for b in BANDS}
    ndvi = (r["B08"] - r["B04"]) / np.maximum(r["B08"] + r["B04"], 1e-6)
    vis = (r["B02"] + r["B03"] + r["B04"]) / 3
    # local spread over 5 x 5 of the visible mean: uniform patches only
    m1 = uniform_filter(vis, 5)
    sd = np.sqrt(np.maximum(uniform_filter(vis ** 2, 5) - m1 ** 2, 0))
    same = {k: uniform_filter((scl10 == k).astype(float), 5) > 0.999 for k in (2, 4, 5, 6)}
    farmland = np.zeros_like(vis, dtype=bool)
    farmland[0:220, 230:470] = True
    rules = [
        ("lake water", "water class, a uniform patch with the lake's typical brightness",
         same[6] & (np.minimum(r["B04"], r["B08"]) > 0.005),
         sd + np.abs(vis - np.median(vis[scl10 == 6]))),
        ("dense vegetation", "vegetation class, the highest index among uniform patches", same[4] & (sd < 0.01), -ndvi),
        ("dark lava", "bare class, the darkest uniform patch", same[5] & (ndvi < 0.2) & (sd < 0.01), vis),
        ("bright bare ground", "bare class, the brightest uniform patch", same[5] & (sd < 0.02), -vis),
        ("farm plot", "vegetation class with an index of 0.35-0.6 in the patchwork of fields north-west of the lake "
         "(columns 230-470, rows 0-220), the most uniform patch",
         same[4] & (ndvi > 0.35) & (ndvi < 0.6) & farmland, sd),
        ("shadow in the summit crater", "the dark-area (shadow) class, the darkest patch", same[2], vis),
    ]
    out = []
    edge = np.zeros_like(vis, dtype=bool)
    edge[16:-16, 16:-16] = True
    taken = np.zeros_like(edge)
    for label, rule, mask, score in rules:
        m = mask & edge & ~taken
        if not m.any():
            C.log(f"no pixel for {label}")
            continue
        s = np.where(m, score, np.inf)
        rr, cc = np.unravel_index(np.argmin(s), s.shape)
        taken[max(rr - 12, 0):rr + 13, max(cc - 12, 0):cc + 13] = True
        out.append({"label": label, "rule": rule, "col": int(cc), "row": int(rr), "ndvi": C.rnd(ndvi[rr, cc], 3),
                    "patch_sd_visible": C.rnd(sd[rr, cc], 4)})
    return out


def main():
    out = C.out_dir(SLUG)
    raw = C.raw_dir(DEMO)
    # -- Level-1C metadata and pixels
    mtd1 = C.s2_metadata(C.http_get(L1C_HTTPS + "MTD_MSIL1C.xml"), "L1C")
    dn1, info1 = {}, {}
    cache = raw / "l1c-window.npz"     # the cut windows (2 MB), so a rerun need not fetch 420 MB again
    if cache.exists():
        z = np.load(cache, allow_pickle=True)
        dn1 = {b: z[b] for b in BANDS}
        info1 = z["info"].item()
        C.log("Level-1C windows from the cache")
    for b in [b for b in BANDS if b not in dn1]:
        name, nbytes, md5 = L1C_FILES[b]
        p = C.download(L1C_HTTPS + L1C_GRANULE + name, raw / name, bytes_expected=nbytes, md5_b64=md5,
                       what=f"Level-1C {b}")
        a, inf = C.read_window(str(p), D1.X, D1.Y, expect_px=10)
        assert a.shape == (512, 512)
        dn1[b], info1[b] = a, inf
        p.unlink()
        C.log(f"L1C {b}: window col {inf['col']} row {inf['row']}, median DN {int(np.median(a))}; file removed")
    np.savez(cache, info=np.array(info1, dtype=object), **dn1)
    # -- Level-2A pixels (as demo 1)
    item = C.pc_item(D1.COLL, D1.ITEM)
    dn2, info2, mtd2 = D1.read_l2a(item)
    for b in BANDS:
        assert info1[b]["origin"] == info2[b]["origin"] and info1[b]["col"] == info2[b]["col"] \
            and info1[b]["row"] == info2[b]["row"], "the two levels are not on the same grid"
    toa = {b: (dn1[b].astype(np.float64) + mtd1["offsets"][b]) / mtd1["quantification"] for b in BANDS}
    boa = {b: (dn2[b].astype(np.float64) + mtd2["offsets"][b]) / mtd2["quantification"] for b in BANDS}
    nod = {b: int(((dn1[b] == 0) | (dn2[b] == 0)).sum()) for b in BANDS}
    ok = np.ones((512, 512), bool)
    for b in BANDS:
        ok &= (dn1[b] > 0) & (dn2[b] > 0)

    # -- files
    q1 = {b: np.clip(np.round(toa[b] / D1.STEP), 0, 255).astype(np.uint8) for b in BANDS}
    f_vals = C.save_lossless(np.dstack([q1["B04"], q1["B03"], q1["B02"]]), out / "batur-toa-values-rgb.webp")
    f_true = C.save_display(np.dstack([D1.stretch(toa[b], D1.STRETCH) for b in ("B04", "B03", "B02")]),
                            out / "batur-toa-true.webp", 85)
    diff_blue = toa["B02"] - boa["B02"]
    f_haze = C.save_display(C.ramp(diff_blue, HAZE_STOPS), out / "batur-toa-minus-surface-blue.webp", 85)

    scl = dn2["SCL"]
    scl10 = np.repeat(np.repeat(scl, 2, 0), 2, 1)
    samples = pick_samples(boa, scl10)
    for s in samples:
        r, c = s["row"], s["col"]
        s["lonlat"] = C.pixel_lonlat(D1.CRS, D1.X[0], D1.Y[1], 10, c, r)
        s["scl_class"] = int(scl10[r, c])
        s["level_1c"] = {b: {"stored": int(dn1[b][r, c]), "reflectance": C.rnd(toa[b][r, c], 4)} for b in BANDS}
        s["level_2a"] = {b: {"stored": int(dn2[b][r, c]), "reflectance": C.rnd(boa[b][r, c], 4)} for b in BANDS}
        s["difference"] = {b: C.rnd(toa[b][r, c] - boa[b][r, c], 4) for b in BANDS}
        s["share_of_toa_removed"] = {b: C.rnd((toa[b][r, c] - boa[b][r, c]) / toa[b][r, c], 3) for b in BANDS}
        s["page_values"] = {"level_1c": {b: int(q1[b][r, c]) for b in ("B02", "B03", "B04")}}
    f_samp = C.write_json(out / "batur-samples.json", {
        "crop": "Mount Batur and Lake Batur, Bali, Sentinel-2C, 2026-09-13 02:15 UTC",
        "rule": "reflectance = (stored number + offset) / quantification value; both levels: offset -1000, quantification value 10000",
        "samples": samples})

    import re
    orbit_1c = int(re.search(r"_A(\d+)_", L1C_GRANULE).group(1))
    orbit_2a = int(re.search(r"/L2A_T\w+?_A(\d+)_", item["assets"]["B04"]["href"]).group(1))
    # -- numbers
    def stats(mask):
        return {b: {"toa": C.rnd(toa[b][mask].mean(), 4), "surface": C.rnd(boa[b][mask].mean(), 4),
                    "difference": C.rnd((toa[b] - boa[b])[mask].mean(), 4),
                    "share_of_toa": C.rnd(((toa[b] - boa[b])[mask].mean()) / toa[b][mask].mean(), 3)} for b in BANDS}
    water = ok & (scl10 == 6)
    veg = ok & (scl10 == 4)
    numbers = {
        "l1c_quantification_value": C.num(mtd1["quantification"], "", "QUANTIFICATION_VALUE in MTD_MSIL1C.xml"),
        "l1c_add_offset": C.num(mtd1["offsets"]["B04"], "", "RADIO_ADD_OFFSET in MTD_MSIL1C.xml",
                                per_band={b: mtd1["offsets"][b] for b in BANDS}),
        "l1c_sun_earth_factor_u": C.num(mtd1.get("U"), "", "U in MTD_MSIL1C.xml: the Sun-Earth distance correction already applied to Level-1C reflectance"),
        "l2a_quantification_value": C.num(mtd2["quantification"], "", "BOA_QUANTIFICATION_VALUE in MTD_MSIL2A.xml"),
        "l2a_add_offset": C.num(mtd2["offsets"]["B04"], "", "BOA_ADD_OFFSET in MTD_MSIL2A.xml",
                                per_band={b: mtd2["offsets"][b] for b in BANDS}),
        "crop_mean": C.num(stats(ok), "reflectance", "crop means at the top of the atmosphere and at the surface, their difference, and the difference as a share of the top-of-atmosphere value"),
        "lake_mean": C.num(stats(water), "reflectance", "the same over the water class (the lake)"),
        "vegetation_mean": C.num(stats(veg), "reflectance", "the same over the vegetation class"),
        "aot_mean": C.num(C.rnd(dn2["AOT"].astype(float).mean() / mtd2["aot_quantification"], 3), "",
                          "mean aerosol optical thickness over the crop (Level-2A AOT asset / AOT_QUANTIFICATION_VALUE)"),
        "dn_median": C.num({"level_1c": {b: int(np.median(dn1[b])) for b in BANDS},
                            "level_2a": {b: int(np.median(dn2[b])) for b in BANDS}}, "DN", "median stored number per band"),
        "blue_difference_percentiles": C.num({p: C.rnd(np.percentile(diff_blue[ok], p), 4) for p in (1, 50, 99)},
                                             "reflectance", "top of atmosphere minus surface, blue band (B02), percentiles over the crop"),
        "nodata_pixels": C.num(nod, "pixels", "pixels with a stored number of 0 at either level, left out of the means"),
    }
    meta = {
        "n": 2, "title": "What arrives is not a photograph",
        "satellite": "Sentinel-2C", "instrument": "MSI (MultiSpectral Instrument)",
        "scene": {"level_1c": {"product": L1C_PRODUCT, "granule": L1C_GRANULE.split("/")[1],
                               "processing_baseline": mtd1["processing_baseline"], "product_doi": mtd1["product_doi"]},
                  "level_2a": {"item_id": D1.ITEM, "product": mtd2["product_uri"],
                               "processing_baseline": mtd2["processing_baseline"], "product_doi": mtd2["product_doi"]},
                  "absolute_orbit": {"level_1c": orbit_1c, "level_2a": orbit_2a,
                                     "from": "the granule names (L1C_T50LLR_A..., L2A_T50LLR_A...)"}},
        "acquired_utc": C.tile_sensing_time(item, D1.COLL),
        "acquired_local": C.local_time(C.tile_sensing_time(item, D1.COLL)),
        "place": {"name": "Mount Batur and Lake Batur, Kintamani, Bali", "contents": "the same crop as demo 1"},
        "crop": {"crs": D1.CRS, "x": list(D1.X), "y": list(D1.Y), "pixel_m": 10, "size_px": [512, 512],
                 "lonlat": C.utm_box_lonlat(D1.CRS, D1.X, D1.Y), "same_as": "grid"},
        "source": {"level_1c": {"archive": "Google Cloud public dataset gcp-public-data-sentinel-2 (a copy of the Copernicus archive)",
                                "url": L1C_HTTPS,
                                "also": "Copernicus Data Space Ecosystem, collection sentinel-2-l1c"},
                   "level_2a": {"archive": "Microsoft Planetary Computer, collection sentinel-2-l2a",
                                "stac_item": f"{C.PC_STAC}/collections/{D1.COLL}/items/{D1.ITEM}"}},
        "licence": {"name": "Copernicus Sentinel data terms (free, full and open; attribution required; modified data must say so)",
                    "url": "https://sentinel.esa.int/documents/247904/690755/Sentinel_Data_Legal_Notice"},
        "credit": "Contains modified Copernicus Sentinel data 2026.",
        "encoding": {
            "values": "batur-toa-values-rgb.webp holds B04 (red channel), B03 (green), B02 (blue) at the top of the atmosphere; each 8-bit value v means reflectance v x 0.0025. The surface values are demo 1's batur-values-rgb.webp, pixel for pixel.",
            "both_levels": "reflectance = (stored number - 1000) / 10000 at both levels; the offset and the scale are read from each product's metadata",
            "level_1c_is": "top-of-atmosphere reflectance: the sun's angle and the Sun-Earth distance are already applied",
            "true_colour_stretch": D1.STRETCH,
            "difference_colours": [{"difference": v, "rgb": list(c)} for v, c in HAZE_STOPS],
            "difference_colour_rule": "linear between the stops; at or below 0 the lightest colour, above 0.08 the darkest",
        },
        "files": [
            C.file_entry(f_vals, "B04, B03, B02 at the top of the atmosphere as 8-bit numbers (lossless)", role="values"),
            C.file_entry(f_true, "true colour at the top of the atmosphere (the same stretch as the surface picture of demo 1)", role="picture"),
            C.file_entry(f_haze, "top of atmosphere minus surface in the blue band, on a colour ramp", role="picture"),
            C.file_entry(f_samp, "six sample pixels with their exact stored numbers at both levels", role="values"),
        ],
        "numbers": numbers,
        "samples": samples,
    }
    C.write_meta(SLUG, meta)
    if "--keep" not in C.sys.argv:
        C.remove_raw(DEMO)


if __name__ == "__main__":
    main()
