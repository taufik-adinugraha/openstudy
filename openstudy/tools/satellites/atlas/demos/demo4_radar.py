"""Demo 4, "Radar in decibels": a Sentinel-1 crop of Manado and its bay, in linear power and in dB.

Reads a 512 x 512 window (10 m) of VV from the terrain-corrected (RTC) item on the Planetary Computer:
gamma nought, linear power, float32, no-data -32768. Writes:

  manado-vv-db-values.png      dB as 8-bit numbers (lossless): dB = value / 4 - 35; 255 = no data
  manado-vv-linear.webp        linear power, black = 0, white = the brightest pixel in the crop
  manado-vv-linear-p99.webp    linear power, white = the 99th percentile (brighter pixels saturate)
  manado-vv-db.webp            dB, one fixed stretch
  manado-vv-db-mean3.webp      dB after a 3 x 3 average in linear power (less speckle)
  manado-vv-db-mean7.webp      dB after a 7 x 7 average in linear power
  klabat-vv-db.webp            Mount Klabat, same acquisition and stretch: steep slopes facing and
                               facing away from the radar (where it fails)

and out/meta/radar.json with the statistics the page quotes (sea and city medians, the share of pixels
too dark to see in a linear picture, speckle before and after filtering).

Run:  .venv/bin/python demo4_radar.py
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import uniform_filter

import common as C

SLUG = "radar"
COLL = "sentinel-1-rtc"
ITEM = "S1D_IW_GRDH_1SDV_20261008T212500_20261008T212525_004929_00949E_rtc"
CRS = "EPSG:32651"
X = (701990, 707110)
Y = (162220, 167340)
KLABAT = {"x": (723860, 728980), "y": (160020, 165140)}
SEA_BOX = {"west": 124.8155, "east": 124.8250, "south": 1.48, "north": 1.51}
CITY_BOX = {"west": 124.845, "east": 124.860, "south": 1.47, "north": 1.51}
DB_MIN, DB_STEP = -35.0, 0.25
DISPLAY_DB = (-25.0, 5.0)


def box_mask(box: dict, x: tuple, y: tuple) -> np.ndarray:
    from pyproj import Transformer
    t = Transformer.from_crs(CRS, "EPSG:4326", always_xy=True)
    cols, rows = np.meshgrid(np.arange(512), np.arange(512))
    lon, lat = t.transform(x[0] + (cols + 0.5) * 10, y[1] - (rows + 0.5) * 10)
    return (lon >= box["west"]) & (lon <= box["east"]) & (lat >= box["south"]) & (lat <= box["north"])


def to_db(lin):
    with np.errstate(divide="ignore", invalid="ignore"):
        return 10 * np.log10(lin)


def db_picture(db, ok):
    lo, hi = DISPLAY_DB
    g = C.to_u8(255 * np.clip((db - lo) / (hi - lo), 0, 1))
    g[~ok] = 0
    return g


def read_vv(item, x, y):
    a, info = C.read_window(C.pc_sign(item["assets"]["vv"]["href"], COLL), x, y, expect_px=10)
    assert a.shape == (512, 512), a.shape
    a = a.astype(np.float64)
    ok = np.isfinite(a) & (a > 0) & (a != -32768)
    return a, ok, info


def main():
    out = C.out_dir(SLUG)
    item = C.pc_item(COLL, ITEM)
    p = item["properties"]
    lin, ok, info = read_vv(item, X, Y)
    db = to_db(np.where(ok, lin, np.nan))
    assert ok.mean() > 0.999, f"no-data share {1 - ok.mean():.4f}"

    q = np.full(lin.shape, 255, np.uint8)
    q[ok] = np.clip(np.round((db[ok] - DB_MIN) / DB_STEP), 0, 254).astype(np.uint8)
    f_vals = C.save_lossless(q, out / "manado-vv-db-values.png")
    vmax = float(np.nanmax(lin[ok]))
    p99 = float(np.percentile(lin[ok], 99))
    f_lin = C.save_display(C.to_u8(255 * np.clip(np.where(ok, lin, 0) / vmax, 0, 1)), out / "manado-vv-linear.webp", 80)
    f_lin99 = C.save_display(C.to_u8(255 * np.clip(np.where(ok, lin, 0) / p99, 0, 1)), out / "manado-vv-linear-p99.webp", 80)
    f_db = C.save_display(db_picture(db, ok), out / "manado-vv-db.webp", 80)
    filt = {}
    linz = np.where(ok, lin, 0.0)
    for k in (3, 7):
        num = uniform_filter(linz, k, mode="nearest")
        den = uniform_filter(ok.astype(float), k, mode="nearest")
        m = num / np.maximum(den, 1e-9)
        filt[k] = to_db(m)
    f_m3 = C.save_display(db_picture(filt[3], ok), out / "manado-vv-db-mean3.webp", 80)
    f_m7 = C.save_display(db_picture(filt[7], ok), out / "manado-vv-db-mean7.webp", 80)
    # dB-averaging bias (the wrong way): mean of dB versus dB of the mean, 7 x 7
    db_mean7_wrong = uniform_filter(np.where(ok, db, 0.0), 7, mode="nearest") / np.maximum(
        uniform_filter(ok.astype(float), 7, mode="nearest"), 1e-9)
    bias7 = filt[7] - db_mean7_wrong

    # Klabat: where it fails
    klin, kok, kinfo = read_vv(item, KLABAT["x"], KLABAT["y"])
    kdb = to_db(np.where(kok, klin, np.nan))
    f_kl = C.save_display(db_picture(kdb, kok), out / "klabat-vv-db.webp", 80)

    sea = box_mask(SEA_BOX, X, Y) & ok
    city = box_mask(CITY_BOX, X, Y) & ok
    lin_sea, lin_city = float(np.median(lin[sea])), float(np.median(lin[city]))

    def spread(d, m):
        return C.rnd(np.nanstd(d[m]), 2)

    numbers = {
        "db_percentiles": C.num({str(k): C.rnd(np.percentile(db[ok], k), 1) for k in (1, 5, 50, 95, 99)}, "dB",
                                "percentiles of VV backscatter over the crop"),
        "db_max": C.num(C.rnd(np.nanmax(db), 1), "dB", "brightest pixel in the crop"),
        "db_min": C.num(C.rnd(np.nanmin(db), 1), "dB", "darkest pixel in the crop"),
        "linear_max": C.num(C.rnd(vmax, 1), "linear power (gamma nought)", "brightest pixel in the crop"),
        "linear_median": C.num(C.rnd(np.median(lin[ok]), 4), "linear power", "median pixel"),
        "linear_p99": C.num(C.rnd(p99, 2), "linear power", "99th percentile (white in the clipped linear picture)"),
        "share_below_5pct_of_max": C.num(C.rnd((lin[ok] < 0.05 * vmax).mean(), 4), "fraction",
                                         "pixels darker than 5% of the brightest: nearly black when linear power is shown with white = the maximum"),
        "share_black_in_linear": C.num(C.rnd((np.round(255 * lin[ok] / vmax) == 0).mean(), 4), "fraction",
                                       "pixels that round to pure black (0 of 255) when linear power is shown with white = the maximum"),
        "share_saturated_linear_p99": C.num(C.rnd((lin[ok] > p99).mean(), 4), "fraction",
                                            "pixels that saturate (white) when linear power is shown with white = the 99th percentile"),
        "sea_median_db": C.num(C.rnd(to_db(lin_sea), 1), "dB", "median of the sea box", box=SEA_BOX, pixels=int(sea.sum()),
                               linear=C.rnd(lin_sea, 4)),
        "city_median_db": C.num(C.rnd(to_db(lin_city), 1), "dB", "median of the city box", box=CITY_BOX, pixels=int(city.sum()),
                                linear=C.rnd(lin_city, 3)),
        "city_over_sea": C.num(C.rnd(lin_city / lin_sea, 0), "times", "city median divided by sea median, in linear power"),
        "city_minus_sea_db": C.num(C.rnd(to_db(lin_city) - to_db(lin_sea), 1), "dB", "the same ratio in dB"),
        "city_p98_db": C.num(C.rnd(np.percentile(db[city], 98), 1), "dB", "98th percentile in the city box"),
        "sea_spread_db": C.num({"none": spread(db, sea), "mean3": spread(filt[3], sea), "mean7": spread(filt[7], sea)}, "dB",
                               "standard deviation of dB over the sea box: speckle, before and after averaging"),
        "sea_cv_linear": C.num(C.rnd(np.std(lin[sea]) / np.mean(lin[sea]), 2), "", "standard deviation over mean of linear power over the sea box (speckle strength)"),
        "db_averaging_bias_mean7": C.num(C.rnd(np.nanmedian(bias7[ok]), 2), "dB",
                                         "median of (dB of the 7 x 7 mean of linear power) minus (7 x 7 mean of dB): averaging dB reads lower"),
        "klabat_db_percentiles": C.num({str(k): C.rnd(np.percentile(kdb[kok], k), 1) for k in (1, 50, 99)}, "dB", "Mount Klabat crop"),
        "klabat_nodata_share": C.num(C.rnd(1 - kok.mean(), 4), "fraction", "Mount Klabat crop: share of pixels with no value"),
        "klabat_db_spread": C.num(C.rnd(np.nanstd(kdb[kok]), 2), "dB", "Mount Klabat crop: standard deviation of dB (bright and dark facets on the slopes)"),
        "pixel_m": C.num(10, "m", "pixel of the terrain-corrected product"),
    }
    meta = {
        "n": 4, "title": "Radar in decibels",
        "satellite": "Sentinel-1D", "instrument": "C-SAR, Interferometric Wide swath mode",
        "level": "radiometrically terrain-corrected backscatter (gamma nought), linear power, VV polarisation",
        "scene": {"item_id": ITEM, "source_grd": ITEM.removesuffix("_rtc"),
                  "relative_orbit": p.get("sat:relative_orbit"), "orbit_state": p.get("sat:orbit_state"),
                  "polarisation": "VV", "look": "right-looking; on this descending pass the radar looked towards the west"},
        "acquired_utc": p.get("datetime") or p.get("start_datetime"),
        "acquired_local": C.local_time(p.get("datetime") or p.get("start_datetime")),
        "place": {"name": "Manado, North Sulawesi: the city centre on Manado Bay",
                  "contents": "Calm sea in the bay (dark), the dense city along the shore (bright), the Tondano river through the city, and greener ground to the east."},
        "crop": {"crs": CRS, "x": list(X), "y": list(Y), "pixel_m": 10, "size_px": [512, 512],
                 "lonlat": C.utm_box_lonlat(CRS, X, Y), "window_in_item": {"col": info["col"], "row": info["row"]}},
        "extra_crop": {"name": "Mount Klabat, east of Manado", "crs": CRS, "x": list(KLABAT["x"]), "y": list(KLABAT["y"]),
                       "pixel_m": 10, "size_px": [512, 512], "lonlat": C.utm_box_lonlat(CRS, KLABAT["x"], KLABAT["y"])},
        "source": {"archive": "Microsoft Planetary Computer, collection sentinel-1-rtc",
                   "stac_item": f"{C.PC_STAC}/collections/{COLL}/items/{ITEM}",
                   "dataset_page": "https://planetarycomputer.microsoft.com/dataset/sentinel-1-rtc"},
        "licence": {"name": "CC BY 4.0 (the terrain-corrected product); Copernicus Sentinel data terms for the source data",
                    "url": "https://creativecommons.org/licenses/by/4.0/"},
        "credit": "Sentinel-1 terrain-corrected radar (RTC) from the Microsoft Planetary Computer, processed by Catalyst, licensed CC BY 4.0. Contains modified Copernicus Sentinel data 2026.",
        "encoding": {
            "values": "manado-vv-db-values.png: 8-bit grey; dB = value x 0.25 - 35 (0.25 dB steps from -35 to +28.5); 255 = no data. Linear power = 10 ^ (dB / 10).",
            "to_db": "dB = 10 x log10(linear power)",
            "db_pictures": f"grey = 255 x (dB - ({DISPLAY_DB[0]:g})) / {DISPLAY_DB[1] - DISPLAY_DB[0]:g}, clipped: black at {DISPLAY_DB[0]:g} dB, white at +{DISPLAY_DB[1]:g} dB",
            "linear_pictures": "grey = 255 x linear / white point; the white point is the crop's maximum or its 99th percentile",
            "filters": "k x k mean of linear power (k = 3, 7), then dB; the page can do the same from the value grid",
        },
        "files": [
            C.file_entry(f_vals, "VV backscatter in dB as 8-bit numbers (lossless)", role="values"),
            C.file_entry(f_lin, "linear power, white = the brightest pixel", role="picture"),
            C.file_entry(f_lin99, "linear power, white = the 99th percentile", role="picture"),
            C.file_entry(f_db, "decibels", role="picture"),
            C.file_entry(f_m3, "decibels after a 3 x 3 mean in linear power", role="picture"),
            C.file_entry(f_m7, "decibels after a 7 x 7 mean in linear power", role="picture"),
            C.file_entry(f_kl, "Mount Klabat in decibels, the same stretch", role="picture"),
        ],
        "numbers": numbers,
    }
    C.write_meta(SLUG, meta)


if __name__ == "__main__":
    main()
