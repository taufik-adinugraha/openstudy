"""Demo 3, "Stitching": six cloudy Sentinel-2 scenes over west-central Bali, two orbit tracks, built into
one cloud-free mosaic.

For each scene (time order) it reads the 10 m window of B02, B03, B04 and the 20 m scene classification
(SCL) from the Planetary Computer, masks cloud (SCL 1, 3, 8, 9, 10, grown by 40 m), averages 8 x 8 blocks
to 80 m (a block is valid only if all 64 pixels have data, clear only if none of its 16 SCL cells is
masked) and keeps the 512 x 512 result in memory. Nothing is downloaded to disk.

Writes:
  wbali-<yyyymmddThhmm>.webp x 6   true colour per scene, one fixed stretch (no data black)
  wbali-valid.png, wbali-clear.png  bit masks: bit i set = scene i has data / is clear (i = 0..5, time order)
  wbali-latest.webp                 latest clear pixel of the six (the page's slider ends here)
  wbali-median.webp                 per-pixel median of the clear observations
  wbali-source.png                  which scene the latest-clear pixel came from (0..5; 255 = never clear)
  wbali-count.png                   how many of the six scenes were clear at each pixel (0..6)

Run:  .venv/bin/python demo3_mosaic.py
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import binary_dilation

import common as C
import demo1_grid as D1

SLUG = "mosaic"
COLL = "sentinel-2-l2a"
CRS = "EPSG:32750"
X = (253180, 294140)
Y = (9055360, 9096320)
SCENES = [
    "S2C_MSIL2A_20260913T021531_R003_T50LKR_20260913T063216",
    "S2C_MSIL2A_20260916T022531_R046_T50LKR_20260916T061207",
    "S2B_MSIL2A_20260918T021559_R003_T50LKR_20260918T055424",
    "S2A_MSIL2A_20260918T023131_R046_T50LKR_20260918T074208",
    "S2B_MSIL2A_20260921T022549_R046_T50LKR_20260921T052137",
    "S2A_MSIL2A_20260925T022131_R003_T50LKR_20260925T071014",
]
MASK_CLASSES = [1, 3, 8, 9, 10]
GROW_PX20 = 2          # 2 x 20 m = 40 m
AGG = 8                # 8 x 10 m = 80 m
BANDS = ["B04", "B03", "B02"]


def scene(item_id: str) -> dict:
    item = C.pc_item(COLL, item_id)
    p = item["properties"]
    mtd = C.s2_metadata(C.http_get(C.pc_sign(item["assets"]["product-metadata"]["href"], COLL)), "L2A")
    refl80, valid80 = {}, np.ones((512, 512), bool)
    for b in BANDS:
        a, info = C.read_window(C.pc_sign(item["assets"][b]["href"], COLL), X, Y, expect_px=10)
        assert a.shape == (4096, 4096), a.shape
        v = a > 0
        r = (a.astype(np.float32) + mtd["offsets"][b]) / mtd["quantification"]
        refl80[b] = r.reshape(512, 8, 512, 8).mean(axis=(1, 3))
        valid80 &= v.reshape(512, 8, 512, 8).all(axis=(1, 3))
        del a, r, v
    scl, sinfo = C.read_window(C.pc_sign(item["assets"]["SCL"]["href"], COLL), X, Y, expect_px=20)
    assert scl.shape == (2048, 2048)
    masked = binary_dilation(np.isin(scl, MASK_CLASSES), structure=np.ones((3, 3), bool), iterations=GROW_PX20)
    masked80 = masked.reshape(512, 4, 512, 4).any(axis=(1, 3))
    clear80 = valid80 & ~masked80
    classes, counts = np.unique(scl[scl > 0], return_counts=True)
    C.log(f"{item_id}: valid {valid80.mean():.3f}, clear {clear80.mean():.3f}")
    return {"item_id": item_id, "datetime": p["datetime"], "sensed": C.tile_sensing_time(item, COLL),
            "platform": p["platform"],
            "relative_orbit": p.get("sat:relative_orbit"), "baseline": mtd["processing_baseline"],
            "offset": mtd["offsets"]["B04"], "quantification": mtd["quantification"],
            "product": mtd["product_uri"], "refl": refl80, "valid": valid80, "clear": clear80,
            "scl_masked_share_of_data": C.rnd(np.isin(scl, MASK_CLASSES).sum() / max((scl > 0).sum(), 1), 4),
            "window": {"col": info["col"], "row": info["row"], "origin": info["origin"]}}


def picture(rgb: np.ndarray, ok: np.ndarray) -> np.ndarray:
    img = np.dstack([D1.stretch(rgb[..., i], D1.STRETCH) for i in range(3)])
    img[~ok] = 0
    return img


def main():
    out = C.out_dir(SLUG)
    sc = sorted((scene(i) for i in SCENES), key=lambda s: s["datetime"])
    n = len(sc)
    stack = np.stack([np.dstack([s["refl"][b] for b in BANDS]) for s in sc])      # n, 512, 512, 3
    valid = np.stack([s["valid"] for s in sc])
    clear = np.stack([s["clear"] for s in sc])

    files = []
    for i, s in enumerate(sc):
        tag = s["datetime"][:16].replace("-", "").replace(":", "")      # 20260913T0215
        f = C.save_display(picture(stack[i], valid[i]), out / f"wbali-{tag}.webp", 72)
        s["file"] = f.name
        files.append(C.file_entry(f, f"true colour, {s['platform']}, {s['sensed'][:16].replace('T', ' ')} UTC", role="scene", scene=i))
    bits_valid = np.zeros((512, 512), np.uint8)
    bits_clear = np.zeros((512, 512), np.uint8)
    for i in range(n):
        bits_valid |= (valid[i].astype(np.uint8) << i)
        bits_clear |= (clear[i].astype(np.uint8) << i)
    files.append(C.file_entry(C.save_lossless(bits_valid, out / "wbali-valid.png"),
                              "bit i set where scene i has data (i = 0..5 in time order)", role="mask"))
    files.append(C.file_entry(C.save_lossless(bits_clear, out / "wbali-clear.png"),
                              "bit i set where scene i is clear", role="mask"))

    count = clear.sum(axis=0)
    # latest clear: walk forward in time; later clear pixels overwrite earlier ones
    latest = np.zeros((512, 512, 3), np.float32)
    source = np.full((512, 512), 255, np.uint8)
    for i in range(n):
        latest[clear[i]] = stack[i][clear[i]]
        source[clear[i]] = i
    med = np.where(clear[..., None], stack, np.nan)
    import warnings
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)     # never-clear pixels have no median
        median = np.nanmedian(med, axis=0)
    ever = count > 0
    files.append(C.file_entry(C.save_display(picture(latest, ever), out / "wbali-latest.webp", 75),
                              "mosaic: the latest clear pixel of the six scenes", role="composite"))
    files.append(C.file_entry(C.save_display(picture(np.nan_to_num(median), ever), out / "wbali-median.webp", 75),
                              "mosaic: the median of each pixel's clear observations", role="composite"))
    files.append(C.file_entry(C.save_lossless(source, out / "wbali-source.png"),
                              "the scene each latest-clear pixel came from (0..5; 255 = never clear)", role="values"))
    files.append(C.file_entry(C.save_lossless(count.astype(np.uint8), out / "wbali-count.png"),
                              "number of clear observations per pixel (0..6)", role="values"))

    # scenes taken on the same day: label them by time, not by date
    import datetime as dt
    tt = [dt.datetime.fromisoformat(t["sensed"].replace("Z", "+00:00")) for t in sc]
    same_day = [{"scenes": [i, j], "minutes_apart": round((tt[j] - tt[i]).total_seconds() / 60, 1),
                 "tracks": [sc[i]["relative_orbit"], sc[j]["relative_orbit"]]}
                for i in range(n) for j in range(i + 1, n) if tt[i].date() == tt[j].date()]
    # numbers
    cum, union = [], np.zeros((512, 512), bool)
    for i in range(n):
        union |= clear[i]
        cum.append(C.rnd(union.mean(), 4))
    any_valid = valid.any(axis=0)
    n_valid = valid.sum(axis=0)
    src_share = {str(i): C.rnd((source == i).mean(), 4) for i in range(n)}
    diff = np.abs(latest - np.nan_to_num(median))[ever & (count >= 2)].mean(axis=-1)
    numbers = {
        "scenes": C.num(n, "scenes", "dated scenes used, in time order"),
        "valid_share": C.num([C.rnd(v.mean(), 4) for v in valid], "fraction", "share of the crop each scene covers with data (its track's edge cuts the rest)"),
        "clear_share": C.num([C.rnd(c.mean(), 4) for c in clear], "fraction", "share of the crop each scene shows clear (data and no masked cloud or shadow)"),
        "filled_after_each_scene": C.num(cum, "fraction", "share of the crop clear in at least one scene after adding scenes 1..k in time order"),
        "never_clear_share": C.num(C.rnd(1 - union.mean(), 4), "fraction", "share of the crop never clear in any of the six scenes: left empty in the mosaic"),
        "one_track_share": C.num(C.rnd((n_valid <= 3).mean(), 4), "fraction",
                                 "share of the crop that only one of the two tracks covers (three scenes with data, not six)"),
        "never_clear_in_one_track_share": C.num(C.rnd((~union & (n_valid <= 3)).sum() / max((~union).sum(), 1), 4), "fraction",
                                                "share of the never-clear pixels that lie where only one track has data"),
        "never_covered_share": C.num(C.rnd(1 - any_valid.mean(), 4), "fraction", "share of the crop with no data in any scene"),
        "single_clear_share": C.num(C.rnd((count == 1).mean(), 4), "fraction", "share clear in exactly one scene (its median is that one value)"),
        "mean_clear_count": C.num(C.rnd(count.mean(), 2), "scenes", "average number of clear observations per pixel"),
        "clear_count_histogram": C.num({str(k): C.rnd((count == k).mean(), 4) for k in range(n + 1)}, "fraction", "share of pixels by number of clear observations"),
        "source_share": C.num(src_share, "fraction", "share of the latest-clear mosaic taken from each scene (index in time order); 255 never clear"),
        "latest_vs_median_mean_abs_diff": C.num(C.rnd(float(diff.mean()), 4), "reflectance", "mean absolute difference between the latest-clear and the median mosaics where at least two scenes were clear (visible bands averaged)"),
        "pixel_m": C.num(80, "m", "mosaic pixel (8 x 8 blocks of the 10 m bands)"),
        "crop_km": C.num(40.96, "km", "side of the crop"),
        "cloud_buffer_m": C.num(40, "m", "cloud mask grown by this distance"),
    }
    stretch = dict(D1.STRETCH)
    stretch["applies_to"] = "every scene and both mosaics"
    meta = {
        "n": 3, "title": "Stitching",
        "satellite": "Sentinel-2A, Sentinel-2B, Sentinel-2C", "instrument": "MSI (MultiSpectral Instrument)",
        "level": "Level-2A (surface reflectance)",
        "scene": {"tile": "50LKR", "items": [
            {"index": i, "item_id": s["item_id"], "product": s["product"], "acquired_utc": s["sensed"],
             "satellite": s["platform"][0].upper() + s["platform"][1:],
             "relative_orbit": s["relative_orbit"], "processing_baseline": s["baseline"],
             "add_offset": s["offset"], "quantification_value": s["quantification"],
             "valid_share": C.rnd(valid[i].mean(), 4), "clear_share": C.rnd(clear[i].mean(), 4), "file": s["file"]}
            for i, s in enumerate(sc)]},
        "acquired_utc": [s["sensed"] for s in sc],
        "acquired_local": [C.local_time(t["sensed"]) for t in sc],
        "same_day_pairs": same_day,
        "place": {"name": "West-central Bali, from the north coast near Seririt over the mountains to the south coast",
                  "contents": "Sea at the top and bottom-left, the north-coast towns and farmland, forested ridges, Mount Batukaru's forested cone and Lake Tamblingan near the east edge, and the south coast. Two neighbouring orbit tracks overlap here, so each date covers only part of the crop."},
        "crop": {"crs": CRS, "x": list(X), "y": list(Y), "pixel_m": 80, "size_px": [512, 512],
                 "lonlat": C.utm_box_lonlat(CRS, X, Y), "window_in_tile_10m": sc[0]["window"]},
        "source": {"archive": "Microsoft Planetary Computer, collection sentinel-2-l2a",
                   "stac_items": [f"{C.PC_STAC}/collections/{COLL}/items/{s['item_id']}" for s in sc],
                   "dataset_page": "https://planetarycomputer.microsoft.com/dataset/sentinel-2-l2a"},
        "licence": {"name": "Copernicus Sentinel data terms (free, full and open; attribution required; modified data must say so)",
                    "url": "https://sentinel.esa.int/documents/247904/690755/Sentinel_Data_Legal_Notice"},
        "credit": "Contains modified Copernicus Sentinel data 2026.",
        "encoding": {
            "reflectance": "reflectance = (stored number + offset) / quantification value, with each scene's own values from its metadata",
            "cloud_mask": "scene classification classes 1 (saturated or defective), 3 (cloud shadow), 8 and 9 (cloud), 10 (thin cirrus), grown by 40 m",
            "aggregation": "mean of 8 x 8 pixels at 10 m; valid only if all 64 have data; clear only if none of the 16 classification cells (20 m) is masked",
            "masks": "wbali-valid.png and wbali-clear.png: 8-bit grey; bit i (value 1 << i) set for scene i, i = 0..5 in time order",
            "source": "wbali-source.png: scene index 0..5 of the latest clear pixel; 255 = never clear",
            "count": "wbali-count.png: number of clear scenes, 0..6",
            "true_colour_stretch": stretch,
            "no_data": "black in the scene pictures and the mosaics",
        },
        "files": files,
        "numbers": numbers,
        "observed": [
            "The edges of the two orbit tracks cross the crop as straight diagonal lines; each date has data on one side only.",
            "Most of the never-clear area lies where only one track has data, so those pixels had three chances instead of six; the largest empty patch is over the western mountains.",
            "A thin line along both coasts stays empty: on every date the scene classification marks the white surf as cloud (medium probability).",
            "Small bright specks of cloud edge that the mask missed remain in the mosaic, and the sea changes brightness at the seams, because sun glint differs between dates.",
        ],
    }
    C.write_meta(SLUG, meta)


if __name__ == "__main__":
    main()
