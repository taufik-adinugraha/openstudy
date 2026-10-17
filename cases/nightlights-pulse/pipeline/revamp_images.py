"""Pictures for the revamped page and video, drawn from the revamp's results (spec/revamp-2026-10.md). Run on the
research VM, where the rasters are, after revamp_nyepi.py and revamp_sky.py; then copy data/revamp/web/ to the
laptop (web/public/img/ for the page, the video's assets-src for the video).

  nyepi-<year>-before.png, nyepi-<year>.png
      Bali, Lombok and the tip of East Java on the reference night and on Nyepi (the best year's pair, as
      revamp_nyepi.py chose it), on one shared scale: radiance on a log scale from 0.5 to 60 nW/cm²/sr, white-hot at
      the top. Where either night was not clear, the cell is grey, so cloud is never read as darkness. The coast is a
      faint line from the regency raster.
  sky-2014.png, sky-2025.png, sky.json
      Indonesia's night sky on the study's map: artificial brightness at the zenith as a multiple of the natural sky,
      in the atlas's levels (1%, 8%, 50%, 100%, 395%, 1720%), a magma-like sequential scale from pristine (dark) to
      the brightest (pale), land only. 1600 px wide.

    uv run --no-project --python 3.12 --with numpy --with pillow --with rasterio python pipeline/revamp_images.py
"""
from __future__ import annotations

import json

import numpy as np
from PIL import Image

import config

REV = config.DATA_DIR / "revamp"
OUT = REV / "web"
NATURAL = 0.174                                                   # mcd/m², the atlas's natural sky
LEVELS = [0.01, 0.08, 0.5, 1.0, 688 / 174, 3000 / 174]
LABELS = ["pristine", "polluted only near the horizon", "polluted up to the zenith", "as bright as the natural sky",
          "the Milky Way can no longer be seen", "eyes never fully adapt to the dark"]
# magma-like, dark to pale: one colour for each band (below the first level, then between levels, then above the last)
BANDS = ["#171431", "#2c115f", "#721f81", "#b73779", "#f1605d", "#feb078", "#fcfdbf"]   # (the first lifted off the sea)
SEA = (5, 10, 19)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def coast(land: np.ndarray) -> np.ndarray:
    """Cells on land with sea beside them."""
    e = np.zeros_like(land)
    e[1:-1, 1:-1] = land[1:-1, 1:-1] & ~(land[:-2, 1:-1] & land[2:, 1:-1] & land[1:-1, :-2] & land[1:-1, 2:])
    return e


def nyepi() -> dict:
    import rasterio
    z = np.load(REV / "nyepi_nights.npz", allow_pickle=True)
    year = int(z["year"])
    with rasterio.open(next(REV.glob("regency_360x840_*.tif"))) as src:
        land = src.read(1) > 0
    clear = z["clear_both"]
    edge = coast(land)
    lo, hi = np.log(0.5), np.log(60.0)

    def draw(ntl, name):
        v = np.clip((np.log(np.maximum(np.nan_to_num(ntl, nan=0.0), 1e-3)) - lo) / (hi - lo), 0, 1)
        # black → deep amber → gold → white-hot
        stops = np.array([[3, 5, 10], [120, 52, 8], [242, 160, 40], [255, 236, 190], [255, 255, 255]], dtype="float32")
        pos = np.array([0.0, 0.35, 0.65, 0.88, 1.0])
        rgb = np.stack([np.interp(v, pos, stops[:, c]) for c in range(3)], axis=-1)
        rgb[land & ~clear] = (58, 64, 76)                            # land not clear on both nights: grey, never "dark"
        rgb[~land] = SEA                                             # the sea: dark (any light there is boats, rarely)
        rgb[edge] = rgb[edge] * 0.4 + np.array([120, 150, 180]) * 0.6
        img = Image.fromarray(rgb.astype("uint8")).resize((ntl.shape[1] * 2, ntl.shape[0] * 2), Image.BICUBIC)
        img.save(OUT / name, optimize=True)

    draw(z["reference"], f"nyepi-{year}-before.png")
    draw(z["nyepi"], f"nyepi-{year}.png")
    t = [float(x) for x in z["transform"]]
    return {"year": year, "product": str(z["product"]), "reference_offset_days": int(z["offset"]),
            "box": [t[2], t[5] + t[4] * z["nyepi"].shape[0], t[2] + t[0] * z["nyepi"].shape[1], t[5]],
            "scale_nW": [0.5, 60], "files": [f"nyepi-{year}-before.png", f"nyepi-{year}.png"]}


def sky() -> dict:
    import rasterio
    with rasterio.open(next(REV.glob("regency_2880x6360_*.tif"))) as src:
        land = src.read(1) > 0
    out = {}
    for year, tif in (("2014", "sky_2014_model.tif"), ("2025", "sky_2025.tif")):
        with rasterio.open(REV / tif) as src:
            a = src.read(1).astype("float32")
        assert a.shape == land.shape, (tif, a.shape, land.shape)
        r = np.nan_to_num(a / NATURAL, nan=0.0)
        band = np.digitize(r, LEVELS)                                # 0 below 1% … 6 above 1720%
        pal = np.array([hexrgb(h) for h in BANDS], dtype="uint8")
        rgb = pal[band]
        rgb[~land] = SEA
        edge = coast(land)
        rgb[edge] = (rgb[edge] * 0.45 + np.array([110, 130, 160]) * 0.55).astype("uint8")   # a faint coast
        img = Image.fromarray(rgb)
        w = 1600
        img = img.resize((w, round(img.height * w / img.width)), Image.LANCZOS)
        img.save(OUT / f"sky-{year}.png", optimize=True)
        out[year] = {"file": f"sky-{year}.png", "land_share_by_band": [float((band[land] == k).mean()) for k in range(7)]}
    return {"levels_ratio": LEVELS, "labels": LABELS, "colours": BANDS, "years": out,
            "grid": "30 arc-seconds, the 2014 atlas's grid (91.5–144.5°E, 14.5°S–9.5°N)"}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {"nyepi": nyepi(), "sky": sky()}
    (OUT / "images.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps(meta, indent=1)[:1500])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
