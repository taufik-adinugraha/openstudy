"""LiCSBAS step 12's loop-closure rule applied to a HyP3 stack (config PROCESSING['mintpy']['unwrapError']).

Exactly as LiCSBAS12_loop_closure.py at a145e6c (first pass, no --multi_prime, no --nullify): for every loop of
three pairs (12, 23, 13) the loop phase unw12 + unw23 - unw13 (zeros read as missing) has the multiple of 2 pi
nearest its median removed; RMS = sqrt(mean(loop^2)); a loop with RMS >= 1.5 rad is bad; a pair is dropped if it
lies in a bad loop and in no good loop. Writes <stack>/12bad_ifg.txt and <stack>/loops.json.

    python hyp3_loops.py SITE TRACK [--end YYYY-MM-DD]
"""

from __future__ import annotations

import argparse
import json
from functools import lru_cache

import numpy as np
from osgeo import gdal

import config
from common import utcnow

gdal.UseExceptions()
THRE = config.PROCESSING["licsbas"]["step12"]["loop_thre_rad"]


def pairs_of(stack) -> dict:
    out = {}
    for d in sorted(stack.iterdir()):
        if d.is_dir() and (d / "done").exists():
            unw = next(d.glob("*_unw_phase.tif"), None)
            if unw is None:
                continue
            parts = d.name.split("_")
            d1, d2 = parts[4], parts[5]                    # S1_TTT_bursts_IW_YYYYMMDD_YYYYMMDD_VV_INT80_XXXX
            out[f"{d1}_{d2}"] = unw
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("track")
    ap.add_argument("--end", default=None)
    a = ap.parse_args()
    stack = config.DATA / "hyp3" / f"{a.site}_{a.track}"
    files = pairs_of(stack)
    if a.end:
        e = a.end.replace("-", "")
        files = {k: v for k, v in files.items() if k[9:] <= e}
    ifgdates = sorted(files)

    @lru_cache(maxsize=48)
    def read(k):
        x = gdal.Open(str(files[k])).ReadAsArray().astype(np.float32)
        x[x == 0] = np.nan
        return x

    loops = []
    idx = {k: i for i, k in enumerate(ifgdates)}
    for k12 in ifgdates:
        p, s = k12[:8], k12[9:]
        for k23 in (k for k in ifgdates if k.startswith(s)):
            k13 = f"{p}_{k23[9:]}"
            if k13 in idx:
                loops.append((k12, k23, k13))
    bad_cand, good, rms_all = [], [], []
    for k12, k23, k13 in loops:
        ph = read(k12) + read(k23) - read(k13)
        if np.all(np.isnan(ph)):
            rms = np.inf
        else:
            ph = ph - np.round(np.nanmedian(ph) / (2 * np.pi)) * 2 * np.pi
            rms = float(np.sqrt(np.nanmean(ph ** 2)))
        rms_all.append(rms)
        (bad_cand if rms >= THRE else good).extend([k12, k23, k13])
    bad = sorted(set(bad_cand) - set(good))
    (stack / "12bad_ifg.txt").write_text("\n".join(bad) + ("\n" if bad else ""))
    no_loop = sorted(set(ifgdates) - {k for lp in loops for k in lp})
    rec = {"written": utcnow(), "rule": "LiCSBAS12 first pass at a145e6c, loop_thre 1.5 rad", "pairs": len(ifgdates),
           "loops": len(loops), "bad_loops": int(sum(r >= THRE for r in rms_all)), "bad_pairs": len(bad),
           "pairs_in_no_loop": len(no_loop), "end": a.end}
    (stack / "loops.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main()
