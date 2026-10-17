"""What light pollution does to a dark sky: one photo, with measured amounts of artificial skyglow added (the owner's
request of 17 October 2026: "show also night sky (milky way) with clear sky and polluted sky gradually").

The photo is "Malam dan Rinjani" by Ryan Gustiawan Putra (CC BY-SA 4.0, Wikimedia Commons), taken at Plawangan
Sembalun on Mount Rinjani, Lombok, on 10 August 2016. Every image made here adapts it and is shared under the same
licence, with the photographer named.

r is the artificial brightness of the sky at the zenith as a multiple of the natural sky's (the atlas's measure;
Falchi et al. 2016). The levels shown are the atlas's own: 1% (pristine below), 8% (polluted near the horizon), 50%
(up to the zenith), 100% (the Milky Way clearly visible below; D-R7's first level), 3.95× (the Milky Way can no
longer be seen) and 17.2× (eyes never fully adapt to the dark).

How it is drawn:
  - the photo is split into its sky's own smooth glow, the Milky Way's diffuse light and the stars; the ground, the
    tents and the leaves at the top right are kept as they are (the leaves as half see-through foliage)
  - the added glow is warm white, and twice as strong near the horizon, where the towns are
  - each feature's contrast against the sky falls by the ratio of the old background to the new one; a feature fades
    as that contrast drops below what the eye can see (the Milky Way's diffuse light below about 0.15–0.45, a star
    below 0.12–0.5); the photo's long exposure makes the Milky Way look stronger than to the eye, so its contrast is
    eased first, C/(1+C)
  - the eye adapts to the brighter sky: the whole frame is scaled by (1+r)^-0.55
  - at r = 0 the photo is shown exactly as taken
It is an illustration of the levels, not a measurement of any place.

Writes, into the folder given (default web/public/sky):
  sky-<k>.webp       the page's levels, 1600 px wide
  film/sky-<nn>.jpg  the film's sweep, the whole photo at 2400 px wide (the film frames and pans it), r rising
                     evenly in log(1 + r) from 0 to 17.2
  sky.json           levels, labels, magnitudes, credit and licence

The photo is not kept in git: take the original file from the source page into data/raw/photos/ (it is 5184×3456,
11 MB), then

    uv run --no-project --with numpy --with pillow --with scipy python pipeline/revamp_skyglow.py \
        data/raw/photos/malam_dan_rinjani.jpg [out]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import config

CREDIT = ("Photo: Ryan Gustiawan Putra, \"Malam dan Rinjani\" (Plawangan Sembalun, Mount Rinjani, 10 August 2016), "
          "CC BY-SA 4.0, via Wikimedia Commons; skyglow added by openstudy.id, shared under the same licence")
SOURCE = "https://commons.wikimedia.org/wiki/File:Malam_dan_Rinjani.jpg"
LEVELS = [(0.0, "No artificial light"), (0.08, "Polluted only near the horizon"), (0.5, "Polluted up to the zenith"),
          (1.0, "Artificial light as bright as the sky itself"), (688 / 174, "The Milky Way can no longer be seen"),
          (3000 / 174, "Eyes never fully adapt to the dark")]
R_MAX = 3000 / 174
M_NATURAL = 22.0
FILM_FRAMES = 48
LUM = np.array([0.2126, 0.7152, 0.0722], dtype="float32")
GLOW = np.array([1.0, 0.80, 0.58], dtype="float32")
GLOW /= GLOW @ LUM


def to_lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def to_srgb(lin):
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)


def closing(mask, size):
    """Morphological closing that continues the image past its edges, rather than treating the outside as empty."""
    pad = size + 2
    m = ndimage.binary_closing(np.pad(mask, pad, mode="edge"), structure=np.ones((size, size)))
    return m[pad:-pad, pad:-pad]


def smoothstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Sky:
    """The photo taken apart once, so any level can be drawn from it."""

    def __init__(self, photo: Path, width: int):
        im = Image.open(photo).convert("RGB")
        m = round(0.004 * im.width)                                    # the photo's outermost pixels hold artefacts
        im = im.crop((m, m, im.width - m, im.height - m))
        im = im.resize((width, round(width * im.height / im.width)), Image.LANCZOS)
        lin = to_lin(np.asarray(im).astype("float32") / 255)
        H, W = lin.shape[:2]
        lum = lin @ LUM
        yy, xx = np.mgrid[0:H, 0:W].astype("float32")
        self.lin, self.H, self.W = lin, H, W
        bmr_coarse = ndimage.uniform_filter(lin[..., 2] - lin[..., 0], max(3, round(25 * W / 1920)))
        hard = closing(bmr_coarse > 0.004, 9)
        lab, _ = ndimage.label(hard)
        sizes = np.bincount(lab.ravel())
        sizes[0] = 0
        hard = ndimage.binary_fill_holes(lab == np.argmax(sizes))
        inner = ndimage.binary_erosion(hard, iterations=max(2, round(10 * W / 1920)), border_value=1)
        fine = ndimage.uniform_filter(lin[..., 2] - lin[..., 0], 5) > 0.003
        hard = inner | (hard & ~inner & closing(fine, 5))
        sky = ndimage.gaussian_filter(hard.astype("float32"), 1.0)
        # the sky's own glow: a smooth surface fitted to the fainter half of the open sky
        xs, ys = xx / W, yy / H
        pick = (sky > 0.95) & (lum < np.percentile(lum[sky > 0.95], 45))
        terms = [np.ones_like(xs), xs, ys, xs * ys, xs ** 2, ys ** 2]
        A = np.stack([t[pick] for t in terms], 1)
        bg = np.empty_like(lin)
        for c in range(3):
            coef, *_ = np.linalg.lstsq(A, lin[..., c][pick], rcond=None)
            bg[..., c] = sum(k * t for k, t in zip(coef, terms))
        bg = np.maximum(bg, 1e-5)
        bg_l = bg @ LUM
        # the leaves at the top right: how much of the sky behind each pixel they hide
        tree = np.zeros_like(lum)
        zone = (yy < 0.34 * H) & (xx > 0.5 * W)
        tree[zone] = np.clip(1 - ndimage.gaussian_filter(lum, 4 * W / 1920)[zone] / (0.8 * bg_l[zone]), 0, 1)
        tree = ndimage.gaussian_filter(tree, 2 * W / 1920)
        self.w_sky = sky * (1 - tree)
        sig = np.maximum(lin - bg, 0) * self.w_sky[..., None]
        self.mw = ndimage.gaussian_filter(sig, sigma=(6 * W / 1920, 6 * W / 1920, 0))
        self.stars = np.maximum(sig - self.mw, 0)
        self.bg_l = bg_l
        self.nat = float(np.median(bg_l[: H // 3][sky[: H // 3] > 0.95]))
        mw_c = (self.mw @ LUM) / bg_l
        self.mw_eff = mw_c / (1 + mw_c)
        self.st_c = (self.stars @ LUM) / bg_l
        self.horizon = 1 + 1.6 * ys ** 2

    @staticmethod
    def _vis(c, lo, hi, k, delta=0.02, p=4):
        return np.clip((smoothstep(c * k, lo, hi) + delta * k ** p) / (smoothstep(c, lo, hi) + delta), 0, 1)

    def render(self, r: float) -> np.ndarray:
        g = r * self.nat * self.horizon[..., None] * GLOW
        k = self.bg_l / (self.bg_l + r * self.nat * self.horizon)
        v_mw = self._vis(self.mw_eff, 0.15, 0.45, k)
        v_st = self._vis(self.st_c, 0.12, 0.5, k)
        out = self.lin - self.mw * (1 - v_mw[..., None]) - self.stars * (1 - v_st[..., None])
        out = out + g * (self.w_sky + 0.12 * (1 - self.w_sky))[..., None]
        out *= (1 + r) ** -0.55
        return (to_srgb(out) * 255 + 0.5).astype("uint8")


def mag(r: float) -> float:
    return round(M_NATURAL - 2.5 * float(np.log10(1 + r)), 2)


def main() -> int:
    photo = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else config.CASE_DIR / "web" / "public" / "sky"
    (out / "film").mkdir(parents=True, exist_ok=True)
    web = Sky(photo, 1600)
    levels = []
    for i, (r, label) in enumerate(LEVELS):
        Image.fromarray(web.render(r)).save(out / f"sky-{i}.webp", quality=82, method=6)
        levels.append({"file": f"sky-{i}.webp", "ratio": round(r, 3), "mag": mag(r), "label": label})
    del web
    film = Sky(photo, 2400)
    frames = []
    for n in range(FILM_FRAMES):
        r = float((1 + R_MAX) ** (n / (FILM_FRAMES - 1)) - 1)
        Image.fromarray(film.render(r)).save(out / "film" / f"sky-{n:02d}.jpg", quality=90)
        frames.append({"file": f"film/sky-{n:02d}.jpg", "ratio": round(r, 4), "mag": mag(r)})
    meta = {"credit": CREDIT, "source": SOURCE, "licence": "CC BY-SA 4.0", "natural_mag": M_NATURAL,
            "levels": levels, "film": frames}
    (out / "sky.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    print(f"[skyglow] {len(levels)} page levels and {len(frames)} film frames in {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
