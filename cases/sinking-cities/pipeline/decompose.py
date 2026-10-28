"""A window's vertical rate from two geometries (the pre-registration's 'vertical' and 'gap years' definitions,
config.py): where both tracks hold a valid rate and neither has a gap year in the window, solve
[E_a U_a; E_d U_d] [v_e; v_u] = [v_a; v_d] cell by cell with each stack's line-of-sight unit vector, north ignored;
elsewhere the one-look vertical of the track that has a rate, labelled. Writes files and coverage counts only; no
check is scored and nothing is compared.

    python decompose.py SITE TRACK_ASC TRACK_DESC [history|monitor]

Outputs data/velocity/<site>_<window>_{vert,east,source}.tif (source: 1 two-geometry, 2 one-look from TRACK_ASC,
3 one-look from TRACK_DESC, 0 none) and velocity_coverage.json["<site>/<window>/vertical"].
"""

from __future__ import annotations

import datetime as dt
import json
import sys

import h5py
import numpy as np
from osgeo import gdal

import config
from common import utcnow, write_json
from velocity import COV, VEL, built_share, write_tif

gdal.UseExceptions()


def gap_years(site: str, track: str, window: str) -> list[int]:
    """Whole calendar years inside the window with fewer than GAP_YEAR_SCENES of the stack's kept dates."""
    work = config.DATA / "mintpy" / f"{site}_{track}_{window}"
    if not (work / "timeseries.h5").exists():          # a LiCSBAS window: the gap years the coverage step recorded
        return list(config.SITES[site].get("gap_years", {}).get(track, ()))
    with h5py.File(work / "timeseries.h5", "r") as h:
        dates = [dt.date(int(d[:4]), int(d[4:6]), int(d[6:])) for d in (x.decode() for x in h["date"][()])]
    h0, h1 = (dt.date.fromisoformat(d) for d in (config.HISTORY if window == "history"
                                               else (config.MONITOR_STACK_START, "2099-12-31")))
    kept = [d for d in dates if h0 <= d <= h1]
    first, last = min(kept), max(kept)
    whole = [y for y in range(first.year, last.year + 1) if dt.date(y, 1, 1) >= h0 and dt.date(y, 12, 31) <= last]
    return [y for y in whole if sum(d.year == y for d in kept) < config.GAP_YEAR_SCENES]


def main(site: str, ta: str, td: str, window: str) -> None:
    def read(track: str, k: str):
        ds = gdal.Open(str(VEL / f"{site}_{track}_{window}_{k}.tif"))
        return ds.ReadAsArray().astype(np.float64), ds.GetGeoTransform()

    (la, gt), (ld, gt_d) = read(ta, "los"), read(td, "los")
    if gt != gt_d:
        raise SystemExit("the two tracks' fields are not on one analysis grid")
    ea, ua = read(ta, "eunit")[0], read(ta, "uunit")[0]
    ed, ud = read(td, "eunit")[0], read(td, "uunit")[0]
    va, vd = np.isfinite(la), np.isfinite(ld)
    gaps = {ta: gap_years(site, ta, window), td: gap_years(site, td, window)}
    both_ok = not gaps[ta] and not gaps[td]
    vert = np.full(la.shape, np.nan)
    east = np.full(la.shape, np.nan)
    src = np.zeros(la.shape, np.uint8)
    if both_ok:
        two = va & vd
        det = ea * ud - ed * ua
        with np.errstate(invalid="ignore", divide="ignore"):
            vert[two] = ((ea * ld - ed * la) / det)[two]
            east[two] = ((ud * la - ua * ld) / det)[two]
        src[two] = 1
        use_a, use_d = va & ~vd, vd & ~va
    elif gaps[ta] and gaps[td]:           # both broken: the geometry with more dates, flagged "network break"
        cov = json.loads(COV.read_text())
        n = {t: cov[f"{site}/{t}" + ("" if window == "history" else f"/{window}")]["dates"] for t in (ta, td)}
        use_a = va if n[ta] >= n[td] else np.zeros_like(va)
        use_d = vd if n[td] > n[ta] else np.zeros_like(vd)
    else:                                 # one track has a gap year: the other's one-look vertical
        use_a = va if not gaps[ta] else np.zeros_like(va)
        use_d = vd if not gaps[td] else np.zeros_like(vd)
    vert[use_a & (src == 0)] = (la / ua)[use_a & (src == 0)]
    src[use_a & (src == 0)] = 2
    vert[use_d & (src == 0)] = (ld / ud)[use_d & (src == 0)]
    src[use_d & (src == 0)] = 3
    for k, a in (("vert", vert), ("east", east), ("source", src.astype(np.float32))):
        write_tif(VEL / f"{site}_{window}_{k}.tif", a.astype(np.float32), gt)
    cov = json.loads(COV.read_text()) if COV.exists() else {}
    rec = {"rule": "config 'vertical' and 'gap years' definitions", "ascending": ta, "descending": td,
           "gap_years": gaps, "network_break": bool(gaps[ta] and gaps[td]),
           "cells": {"two_geometry": int((src == 1).sum()), f"one_look_{ta}": int((src == 2).sum()),
                     f"one_look_{td}": int((src == 3).sum())},
           "label_for_one_look": "one-look vertical (assumes no horizontal motion)", "written": utcnow()}
    rec["built_up_two_geometry"] = built_share(site, (src == 1).astype(np.float32), gt)
    rec["built_up_any"] = built_share(site, (src > 0).astype(np.float32), gt)
    cov[f"{site}/{window}/vertical"] = rec
    write_json(COV, cov)
    print(json.dumps({k: rec[k] for k in ("gap_years", "cells")}), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "history")
