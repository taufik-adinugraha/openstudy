"""SKDR province charts that were pasted into the report as pictures (spec Amendment 5).

The charts are pictures at 150 dpi whose digits are drawn the same way every time: 2,047 digits cut from 18 charts of
diseases this study does not use (dengue, chikungunya, measles, typhoid, influenza-like illness, HFMD) fall into ten
shapes. So a value is read by matching those ten shapes (skdr_digits.json) at the picture's own resolution, not by
OCR, which reads small 8s as 3s. The province names are read by OCR and matched one to one with the closed list of 38.

A chart is read whole or not at all: 38 rows on the bars' grid, every glyph of every value matched, the values never
rising from top to bottom (the bars are sorted), and every name close to its own entry and clearly closer than to any
other. Anything else returns no table and the reason. Nothing here prints a count. G-5 still decides.
"""
from __future__ import annotations

import difflib
import json
import re
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N_ROWS = 38
GLYPH_H = 13                       # every digit is 13 pixels high at 150 dpi
MAX_ERR, MIN_GAP = 0.11, 0.05      # mean ink difference from the best shape; and to the next digit's shape
LEFT_SHARE = 0.405                 # the province chart ends here; the trend chart follows
NAME_MIN, NAME_MARGIN = 0.80, 0.04


def templates() -> list[tuple[str, np.ndarray]]:
    return [(d, np.array(m)) for d, m in json.loads((HERE / "skdr_digits.json").read_text()).items()]


def charts(pdf: Path, page: int, tmp: Path) -> list[np.ndarray]:
    """The page's large pictures on white, largest first (RGB, 0-255)."""
    from PIL import Image
    pre = tmp / f"im{page}"
    subprocess.run(["pdfimages", "-png", "-f", str(page), "-l", str(page), str(pdf), str(pre)], check=True,
                   capture_output=True)
    rows = [r.split() for r in subprocess.run(["pdfimages", "-list", "-f", str(page), "-l", str(page), str(pdf)],
                                              capture_output=True, text=True).stdout.splitlines()[2:]]
    out = []
    for i, r in enumerate(rows):
        if r[2] != "image" or int(r[3]) < 700 or int(r[4]) < 300:
            continue
        im = np.asarray(Image.open(f"{pre}-{i:03d}.png").convert("RGB")).astype(float)
        a = 1.0
        if i + 1 < len(rows) and rows[i + 1][2] == "smask":
            a = np.asarray(Image.open(f"{pre}-{i + 1:03d}.png").convert("L")).astype(float)[..., None] / 255
        out.append(im * a + 255 * (1 - a))
    for f in tmp.glob(f"im{page}-*"):
        f.unlink()
    return sorted(out, key=lambda z: -z.shape[0] * z.shape[1])


def grid(im: np.ndarray, n: int = N_ROWS) -> tuple[int, list[float], float] | None:
    """The bars' axis (x), the centres of the n rows and their pitch, from the coloured bars beside the axis."""
    col = (im.max(2) - im.min(2)) > 60
    left = col[:, 10:int(im.shape[1] * 0.45)]
    if not left.any():
        return None
    x = 10 + int(np.argmax(left.sum(0)))
    runs, s = [], None
    for y, v in enumerate([*col[:, x], False]):
        if v and s is None:
            s = y
        elif not v and s is not None:
            runs.append((s, y - 1))
            s = None
    if len(runs) < 8:
        return None
    h = np.array([b - a + 1 for a, b in runs])
    cy = np.array([(a + b) / 2 for a, b in runs])[h >= np.median(h) - 3]
    p = float(np.median(np.diff(cy)))
    k = np.concatenate([[0.0], np.cumsum(np.round(np.diff(cy) / p))])     # row by row: the pitch is not a whole number
    slope, first = np.polyfit(k, cy, 1)
    if np.abs(first + slope * k - cy).max() > 1.5:
        return None
    return x, [first + slope * i for i in range(n)], float(slope)


def row_ink(im: np.ndarray, x: int, yc: float, pitch: float) -> np.ndarray:
    """Darkness of one row right of the axis: against the bar's own colour on the bar, against white beyond it."""
    y0, y1 = max(0, int(round(yc - pitch / 2)) - 1), int(round(yc + pitch / 2)) + 3
    a = im[y0:y1, :int(im.shape[1] * LEFT_SHARE)]
    col = (a.max(2) - a.min(2)) > 60
    s = np.clip((255 - a.max(2)) / 255, 0, 1)
    s[:, :x + 2] = 0
    mid = int(round(yc)) - y0
    top = bot = mid if col[mid, x + 1] else None
    if top is not None:
        while top > 0 and col[top - 1, x + 1]:
            top -= 1
        while bot + 1 < a.shape[0] and col[bot + 1, x + 1]:
            bot += 1
        ends = []
        for q in (top + 1, bot - 1):                       # lines of the bar that no digit covers
            gap = np.where(~col[q, x + 1:])[0]
            ends.append(x + 1 + (gap[0] if len(gap) else a.shape[1] - x - 1) - 1)
        e = max(ends)
        bar = np.median(a[top + 1, x + 1:e + 1], axis=0)
        g = int(np.argmax(bar))
        s[top:bot + 1, x + 2:e + 1] = np.clip(1 - a[top:bot + 1, x + 2:e + 1, g] / max(bar[g], 1), 0, 1)
        s[top:bot + 1, e + 1:e + 2] = np.where(col[top:bot + 1, e + 1:e + 2], 0, s[top:bot + 1, e + 1:e + 2])
    # bars of the rows above and below are not ink
    for q in range(a.shape[0]):
        if top is None or q < top or q > bot:
            s[q][col[q]] = 0
    return s


def decode(s: np.ndarray, shapes: list) -> tuple[int | None, str]:
    """One row's value. Each possible text line is tried; the one whose glyphs all match, best, is read."""
    best = None
    for y in range(0, s.shape[0] - GLYPH_H + 1):
        got = _decode_line(s[y:y + GLYPH_H + 3], shapes)
        if got and (best is None or got[1] < best[1]):
            best = got
    if best is None:
        return None, "a glyph does not match any digit"
    if not re.fullmatch(r"\d{1,3}(,\d{3})*", best[0]):
        return None, "not a number with separators"
    return int(best[0].replace(",", "")), ""


def _decode_line(s: np.ndarray, shapes: list) -> tuple[str, float] | None:
    dig = s[:GLYPH_H]
    ink = s > 0.35
    x, txt, errs, last, width = 0, "", [], None, s.shape[1]
    while True:
        nxt = np.where(ink[:, x:].any(0))[0]
        if not len(nxt) or (last is not None and x + nxt[0] - last > 9):
            break
        x += int(nxt[0])
        fits = []
        for d, m in shapes:
            e = min((float(np.abs(dig[:, a:a + m.shape[1]] - m).mean()) for a in (x, x - 1)
                     if a >= 0 and a + m.shape[1] <= width and dig[:, a:a + m.shape[1]].shape == m.shape),
                    default=9.0)
            fits.append((e, d, m.shape[1]))
        fits.sort()
        if fits[0][0] <= MAX_ERR and fits[1][0] - fits[0][0] >= MIN_GAP:
            txt += fits[0][1]
            errs.append(fits[0][0])
            x += fits[0][2]
            last = x - 1
            continue
        r = x
        while r + 1 < width and ink[:, r + 1].any():
            r += 1
        rows = np.where(ink[:, x:r + 1].any(1))[0]
        if txt and r - x <= 5 and rows[0] >= GLYPH_H - 4:              # a comma: small, at the foot of the line
            txt += ","
            x = r + 1
            last = r
            continue
        return None
    return (txt, float(np.mean(errs))) if errs else None


def names(im: np.ndarray, x: int, rows: list[float], pitch: float, tmp: Path, scale: int = 4) -> list[str]:
    """The letters OCR reads left of the axis on each row (capitals only)."""
    from PIL import Image
    c = im[:, :x - 3].min(2)
    g = Image.fromarray(np.clip((c - 80) * 255 / 175, 0, 255).astype("uint8"))
    png = tmp / "names.png"
    g.resize((g.width * scale, g.height * scale), Image.LANCZOS).save(png)
    tsv = subprocess.run(["tesseract", str(png), "stdout", "-l", "eng", "--dpi", str(150 * scale), "--psm", "6",
                          "tsv"], capture_output=True, text=True).stdout
    png.unlink(missing_ok=True)
    words = []
    for line in tsv.splitlines()[1:]:
        z = line.split("\t")
        if len(z) >= 12 and z[11].strip() and float(z[10]) > 0:
            words.append((float(z[6]), (float(z[7]) + float(z[9]) / 2) / scale, z[11]))
    return [re.sub(r"[^A-Z]", "", "".join(t for _, y, t in sorted(w for w in words if abs(w[1] - yc) < 0.45 * pitch))
                   .upper()) for yc in rows]


def assign(texts: list[str], labels: dict[str, str]) -> tuple[list[str] | None, str]:
    """One province per row and one row per province, by the best total likeness; every row's own name must be close,
    and clearly closer than any other."""
    from scipy.optimize import linear_sum_assignment
    codes = sorted(set(labels.values()))
    like = np.array([[max(difflib.SequenceMatcher(None, t, n, autojunk=False).ratio()
                          for n, c in labels.items() if c == code) for code in codes] for t in texts])
    if like.shape[0] != like.shape[1]:
        return None, "rows and names differ in number"
    _, j = linear_sum_assignment(-like)
    for a, b in enumerate(j):
        other = float(np.delete(like[a], b).max())
        if like[a, b] < NAME_MIN or (like[a, b] < 1 and like[a, b] - other < NAME_MARGIN):
            return None, "a province name could not be told"
    return [codes[b] for b in j], ""


def read_chart(im: np.ndarray, labels: dict[str, str], tmp: Path) -> tuple[dict[str, int], str]:
    """{province code: value} of one picture, or {} and the reason."""
    g = grid(im)
    if g is None:
        return {}, "no regular grid of bars"
    x, rows, pitch = g
    shapes = templates()
    vals = []
    for yc in rows:
        v, why = decode(row_ink(im, x, yc, pitch), shapes)
        if v is None:
            return {}, f"row {len(vals) + 1}: {why}"
        vals.append(v)
    if any(b > a for a, b in zip(vals, vals[1:])):
        return {}, "the values are not in the bars' order"
    codes, why = assign(names(im, x, rows, pitch, tmp), labels)
    if codes is None:
        return {}, why
    return dict(zip(codes, vals)), ""


def picture_provinces(pdf: Path, page: int, labels: dict[str, str], tmp: Path) -> tuple[dict[str, int], str]:
    why = "no large picture on the page"
    for im in charts(pdf, page, tmp)[:2]:
        got, why = read_chart(im, labels, tmp)
        if got:
            return got, ""
    return {}, why
