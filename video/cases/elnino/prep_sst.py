#!/usr/bin/env python3
"""The sea's warmth on the globe for the El Niño video: NOAA OISST v2.1 daily sea-surface temperature anomalies (NCEI; public domain),
the mean of the 7 days centred on each El Niño's weekly peak on NOAA's traditional weekly Niño 3.4 index (figures.json: weekly_d for
2026; weekly_prev_d for 2015; the 1997 peak from the case's weekly series), laid on the globe as an equirectangular picture (west edge
-180°, north at the top) in the fire video's palette, so the two videos read the same: a diverging ramp, one hue an arm, lighter the
further from normal; near normal it fades out, so the real ocean shows; land and sea ice clear.

Sources (assets-src/oisst-*/, not in git; SOURCE.txt in each folder says how each was fetched):
  2026-10-25..31  NOAA CoastWatch ERDDAP, ncdcOisst21NrtAgg_LonPM180 (preliminary: NCEI's final files ended on 22 October when fetched)
  2015-11-15..21  NOAA CoastWatch ERDDAP, ncdcOisst21Agg_LonPM180 (final)
  1997-12-14..20  NCEI's daily files (final; ERDDAP's aggregation held only three of the seven days)
The anomalies are the files' own, against the 1971-2000 climatology (the dataset's metadata); each map's Niño 3.4 mean is written beside
it so visuals.py can check it against NOAA's weekly index (1991-2020 base) within 0.45 °C.

A second picture, sst-rel.png, shows the same week relative to the whole tropics: each cell's anomaly minus that week's mean anomaly
over the sea from 20°S to 20°N (area-weighted), the idea behind NOAA's relative index ("the average SST anomaly of the global tropics
(20 degrees N to 20 degrees S)" subtracted from the Niño 3.4 anomaly; NOAA's statement of 13 January 2026 in the case's context.json).
The same ramp, so the two read alike; that mean and the boxes' relative values are written beside it.

    uv run --no-project --with numpy --with scipy --with h5py --with pillow python -I video/cases/elnino/prep_sst.py
(unset the CONDA_* variables first on the laptop). visuals.py copies the pictures; it never needs the raw files.
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
WEEKS = {"2026": ("assets-src/oisst-2026-10-25-to-31", "2026-10-28"), "2015": ("assets-src/oisst-2015-11-15-to-21", "2015-11-18"),
         "1997": ("assets-src/oisst-1997-12-14-to-20", "1997-12-17")}
# the fire video's ramp, stops and alpha (video/cases/fire-haze/visuals.py), so El Niño looks the same in both videos
SST_LIM = 4.0
SST_STOPS = [(-4, "#9cd2fb"), (-3, "#60abeb"), (-2, "#3a84ca"), (-1, "#2b639c"), (0, "#2c3742"),
             (1, "#a83825"), (2, "#dc532d"), (3, "#f8824c"), (4, "#ffbc84")]
SST_ALPHA = (0.10, 0.82, 0.5, 3.0)
SST_W = 2880
SST_ISLAND = 40


def _lin(c):
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _enc(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def _oklab(rgb):
    r, g, b = np.moveaxis(_lin(rgb), -1, 0)
    l = np.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = np.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = np.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


def _from_oklab(lab):
    L, a, b = np.moveaxis(lab, -1, 0)
    l, m, s = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return _enc(np.stack([4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                          -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s], -1))


def ramp(v):
    xs = np.array([s[0] for s in SST_STOPS], float)
    labs = _oklab(np.array([[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for _, h in SST_STOPS]))
    v = np.clip(np.asarray(v, float), -SST_LIM, SST_LIM)
    lab = np.stack([np.interp(v, xs, labs[:, k]) for k in range(3)], -1)
    a0, a1, e0, e1 = SST_ALPHA
    t = np.clip((np.abs(v) - e0) / (e1 - e0), 0, 1)
    return _from_oklab(lab), a0 + a1 * t * t * (3 - 2 * t)


def read_erddap(path):
    from scipy.io import netcdf_file
    with netcdf_file(path, "r", mmap=False) as f:
        days = [str(np.datetime64(int(t), "s"))[:10] for t in f.variables["time"][:]]
        lat, lon = f.variables["latitude"][:].astype(float), f.variables["longitude"][:].astype(float)
        an = f.variables["anom"][:, 0].astype(np.float32); ic = f.variables["ice"][:, 0].astype(np.float32)
    an[an < -9] = np.nan; ic[ic < -9] = np.nan
    return days, lat, lon, an, ic


def read_ncei(files):
    import h5py
    days, an, ic = [], [], []
    for p in files:
        with h5py.File(p, "r") as f:
            lat, lon = f["lat"][:].astype(float), f["lon"][:].astype(float)
            def get(k):
                v = f[k][0, 0].astype(np.float32); fill = f[k].attrs["_FillValue"][0]
                v[f[k][0, 0] == fill] = np.nan
                return v * float(f[k].attrs["scale_factor"][0]) + float(f[k].attrs["add_offset"][0])
            a, i = get("anom"), get("ice")
        days.append(p.name.split(".")[1][:4] + "-" + p.name.split(".")[1][4:6] + "-" + p.name.split(".")[1][6:8])
        k = int(np.argmin(np.abs(lon - 180.125)))                       # 0..360 to -180..180, as ERDDAP's _LonPM180
        an.append(np.roll(a, -k, axis=1)); ic.append(np.roll(i, -k, axis=1))
        lon_pm = np.roll(np.where(lon > 180, lon - 360, lon), -k)
    return days, lat, lon_pm, np.stack(an), np.stack(ic)


def paint(v, sea, clear, out_png):
    rgb, a = ramp(v)
    a = a * sea * (1 - clear)
    rgb, a = rgb[::-1], a[::-1]
    H = SST_W // 2
    up = lambda ch: np.asarray(Image.fromarray(ch.astype(np.float32), "F").resize((SST_W, H), Image.BICUBIC))
    out = np.dstack([up(rgb[..., k]) for k in range(3)] + [up(a)])
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(out_png, optimize=True)


def texture(days, lat, lon, an, ic, out_png, rel_png):
    from scipy.ndimage import distance_transform_edt, label
    assert lat[0] < lat[-1] and abs(lon[0] + 179.875) < 1e-3 and len(days) == 7, "not the grid or the week this expects"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        mean = np.nanmean(an, 0)
        ice = np.nan_to_num(np.nanmean(ic, 0))
    la, lo = (lat >= -5) & (lat <= 5), (lon >= -170) & (lon <= -120)
    box, w = mean[np.ix_(la, lo)], np.cos(np.radians(lat[la]))[:, None]
    ok = ~np.isnan(box)
    box_mean = float((box * w)[ok].sum() / (w * np.ones_like(box))[ok].sum())
    sea = ~np.isnan(mean)
    lab, n = label(~sea)
    size = np.bincount(lab.ravel())
    sea = sea | ((size[lab] < SST_ISLAND) & (lab > 0))
    clear = np.clip((ice - 0.05) / 0.10, 0, 1)
    has = ~np.isnan(mean)
    v = np.where(has, mean, 0.0)
    idx = distance_transform_edt(~has, return_distances=False, return_indices=True)
    v = v[tuple(idx)]
    paint(v, sea, clear, out_png)
    # the whole tropics' mean anomaly that week: the sea from 20S to 20N, area-weighted, ice-free cells only
    tr = (lat >= -20) & (lat <= 20)
    sub, wt = mean[tr], np.cos(np.radians(lat[tr]))[:, None] * np.ones((int(tr.sum()), len(lon)))
    ok = ~np.isnan(sub)
    trop = float((sub * wt)[ok].sum() / wt[ok].sum())
    paint(v - trop, sea, clear, rel_png)
    # the Dipole's two boxes (NOAA PSL's definition): west 10S-10N, 50-70E; east 10S-0, 90-110E
    def m(la0, la1, lo0, lo1):
        b = mean[np.ix_((lat >= la0) & (lat <= la1), (lon >= lo0) & (lon <= lo1))]
        return round(float(np.nanmean(b)), 2)
    w_, e_ = m(-10, 10, 50, 70), m(-10, 0, 90, 110)
    return {"box_mean": round(box_mean, 3), "iod_west": w_, "iod_east": e_, "tropics_mean": round(trop, 3),
            "rel": {"box": round(box_mean - trop, 3), "iod_west": round(w_ - trop, 2), "iod_east": round(e_ - trop, 2)}}


def main():
    params = {"stops": SST_STOPS, "alpha": SST_ALPHA, "lim": SST_LIM, "w": SST_W, "island": SST_ISLAND, "v": 1}
    for yr, (folder, centre) in WEEKS.items():
        d = HERE / folder
        ncei = sorted((d / "ncei").glob("oisst-avhrr-v02r01.*.nc"))
        if ncei:
            days, lat, lon, an, ic = read_ncei(ncei); src = "NCEI daily files (final)"
        else:
            nc = next(d.glob("oisst-v21-anom-ice-*.nc"))
            days, lat, lon, an, ic = read_erddap(nc); src = "NOAA CoastWatch ERDDAP, " + ("preliminary" if "prelim" in nc.name else "final")
        assert days[3] == centre, f"{yr}: the week is not centred on {centre}"
        meta = texture(days, lat, lon, an, ic, d / "sst-anom.png", d / "sst-rel.png")
        meta.update({"params": params, "days": days, "centre": centre, "source": src, "base": "1971–2000",
                     "rel_base": "that week's mean over the sea, 20°S to 20°N"})
        (d / "sst-anom.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
        print(yr, centre, src, "Niño 3.4 mean", meta["box_mean"], "Dipole west", meta["iod_west"], "east", meta["iod_east"],
              "| tropics", meta["tropics_mean"], "relative:", meta["rel"])


if __name__ == "__main__":
    sys.exit(main())
