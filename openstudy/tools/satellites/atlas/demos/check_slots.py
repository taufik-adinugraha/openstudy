"""Demo 6 helper: is Lake Toba (and Cenderawasih Bay) clear in a Himawari-9 slot?

Downloads only segments 5 and 6 of band 3 (the rows that hold northern Sumatra and the Bird's Head),
measures the cloud over a box around each place (share of 2 km pixels with albedo above 0.25) and writes
a small preview of both close-ups to check/slot-<slot>.png. Deletes each segment after reading it.

Run:  .venv/bin/python check_slots.py 2026-09-13T0300 2026-10-01T0310 ...
"""
from __future__ import annotations

import sys

import numpy as np
from PIL import Image

import common as C
import demo6_geostationary as D6

BOXES = {"toba": (98.45, 99.2, 2.25, 2.95), "cenderawasih": (134.6, 136.0, -3.2, -2.2)}


def main():
    raw = C.raw_dir("demo6-check")
    chk = C.HOME / "check"
    chk.mkdir(exist_ok=True)
    for slot in sys.argv[1:]:
        day, hhmm = slot.split("T")
        disk = np.full((5500, 5500), np.nan, np.float32)
        for k in (5, 6):
            key = f"HS_H09_{day.replace('-', '')}_{hhmm}_B03_FLDK_R05_S{k:02d}10.DAT.bz2"
            url = f"{D6.BUCKET}/{day.replace('-', '/')}/{hhmm}/{key}"
            try:
                p = C.download(url, raw / key, what=f"{slot} segment {k}", approx_mb=45)
            except Exception as e:
                C.log(f"{slot}: segment {k} not available ({type(e).__name__})")
                break
            import bz2
            buf = bz2.decompress(p.read_bytes())
            p.unlink()
            h = D6.parse_header(buf)
            cnt = np.frombuffer(buf, "<u2", h["columns"] * h["lines"], h["header_length"]).reshape(h["lines"], h["columns"])
            alb = (h["cali_gain"] * cnt.astype(np.float32) + h["cali_offset"]) * h["rad_to_albedo"]
            alb[cnt >= 2048] = np.nan
            r0 = (h["first_line"] - 1) // 4
            disk[r0:r0 + 550] = alb.reshape(550, 4, 5500, 4).mean(axis=(1, 3))
        res = {}
        tiles = []
        for name, (w, e, s, n) in BOXES.items():
            lon, lat = np.meshgrid(np.arange(w, e, 0.018), np.arange(n, s, -0.018))
            col, row = D6.lonlat_to_colrow(lon, lat)
            v = disk[np.round(row).astype(int), np.round(col).astype(int)]
            res[name] = round(float(np.nanmean(v > 0.25)), 3)
        # the lake itself: dark water (albedo below 0.07) in the basin east of Samosir island
        lon, lat = np.meshgrid(np.arange(98.88, 99.0, 0.01), np.arange(2.7, 2.5, -0.01))
        col, row = D6.lonlat_to_colrow(lon, lat)
        v = disk[np.round(row).astype(int), np.round(col).astype(int)]
        res["toba_dark_water"] = round(float(np.nanmean(v < 0.07)), 3)
        for key in ("sumatra", "papua"):
            glon, glat = D6.latlon_grid(D6.C_BOXES[key])
            col, row = D6.lonlat_to_colrow(glon, glat)
            v = disk[np.round(row).astype(int), np.round(col).astype(int)]
            tiles.append(D6.stretch_img(v))
        Image.fromarray(np.vstack(tiles)).save(chk / f"slot-{slot}.png")
        C.log(f"{slot}: cloudy share {res}")


if __name__ == "__main__":
    main()
