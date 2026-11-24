"""Decision B6's weather correction for HyP3 stacks, and the share that decides whether a stack gets it.

The rule (config PROCESSING['mintpy']['troposphericDelay'], decisions.B6): a 2017-2025 date of a HyP3 stack has GACOS
if a LiCSAR frame on the same track that covers the whole site lists a GACOS slant delay map (<date>.sltd.geo.tif) for
it. If at least 90% of the stack's 2017-2025 dates have one, the stack is corrected: each date's map is resampled
bilinearly onto the stack's MintPy grid and subtracted from the inverted series relative to its first date, and the
dates without a map are dropped. Below 90% nothing is corrected and the stack is flagged. Written 2026-11-24 for
decision B7 (Semarang-Demak's history), the first HyP3 stack the rule corrects; no stack had been corrected before.

    python hyp3_gacos.py share SITE TRACK --plan ../data/hyp3_plan_semarang_history.json
        counts the share over the plan's 2017-2025 dates from LiCSAR's epoch listings, fetches (clipped, as
        licsar_fetch.py does) every listed map not on disk yet into data/hyp3/<site>_<track>/gacos/, and writes the
        stack's entry of data/hyp3_gacos_share.json (B6's file; the other entries are left as they are)
    hyp3_mintpy.py ... --window history calls correct() after the inversion when the share is >= 0.90.

Units and sign: LiCSAR's sltd.geo.tif is the slant delay in radians (LiCSBAS03op_GACOS reads it as such; 0 = no
value). LiCSBAS corrects a pair by unw - (sltd(secondary) - sltd(primary)) and turns phase into displacement with
-lambda / (4 pi), positive towards the satellite; MintPy turns HyP3 phase into displacement with the same
-lambda / (4 pi) (ifgram_inversion's phase2range). So the corrected series is ts(t) + lambda / (4 pi) x
(sltd(t) - sltd(t0)), in metres, t0 the first date kept. The inverted series stays beside the corrected one:
timeseries.h5 becomes the corrected series (every reader of a MintPy stack reads it) and MintPy's own output is kept
as timeseries_uncorrected.h5.
"""

from __future__ import annotations

import argparse
import json
import math
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import h5py
import numpy as np
from osgeo import gdal

import config
from common import clip_box, utcnow, write_json

gdal.UseExceptions()
SHARE = config.DATA / "hyp3_gacos_share.json"
MIN_SHARE = 0.90                     # PROCESSING['mintpy']['troposphericDelay']: >= 90% of the stack's epochs
C = 299792458.0
S1_FREQ = 5.405e9                    # Sentinel-1's radar frequency (LiCSAR slc.mli.par): lambda = 0.0554658 m
UNCORRECTED = "timeseries_uncorrected.h5"


def gacos_dirs(site: str, track: str) -> list[Path]:
    """Where a date's map is looked for: the LiCSBAS run's GACOS folder (licsar_fetch.py), then the stack's own."""
    return [config.DATA / "licsbas" / f"{site}_{track}" / "GACOS", config.DATA / "hyp3" / f"{site}_{track}" / "gacos"]


def find_map(date8: str, dirs: list[Path]) -> Path | None:
    for d in dirs:
        f = d / f"{date8}.sltd.geo.tif"
        if f.exists() and f.stat().st_size > 0:
            return f
    return None


def covering_frames(site: str, track: str) -> list[str]:
    """LiCSAR frames on the track whose published outline holds the site's box (data/chains.json, decision B2)."""
    ch = json.loads((config.DATA / "chains.json").read_text())["sites"][site][track]
    return [f["frame"] for f in ch.get("frames", []) if f.get("covers_bbox")]


def plan_dates(plan_path: Path, site: str, track: str, window: tuple = config.HISTORY) -> list[str]:
    st = next(s for s in json.loads(Path(plan_path).read_text())["stacks"] if (s["site"], s["track"]) == (site, track))
    ds = {p["ref_date"] for p in st["pairs"]} | {p["sec_date"] for p in st["pairs"]}
    return sorted(d.replace("-", "") for d in ds if window[0] <= d <= window[1])


def count_share(site: str, track: str, plan_path: Path, fetch: bool = True) -> dict:
    import chains
    dates = plan_dates(plan_path, site, track)
    frames = covering_frames(site, track)
    source: dict = {}
    for fr in frames:
        listed = set(chains.list_epochs(fr))
        need = [d for d in dates if d in listed and d not in source]
        with ThreadPoolExecutor(8) as ex:
            has = dict(zip(need, ex.map(lambda e, fr=fr: chains.has_gacos(fr, e), need)))
        source.update({d: fr for d, ok in has.items() if ok})
    dirs = gacos_dirs(site, track)
    fetched, failed = [], []
    if fetch:
        import licsar_fetch
        dirs[1].mkdir(parents=True, exist_ok=True)
        win = clip_box(site)
        for d, fr in sorted(source.items()):
            if find_map(d, dirs) is None:
                url = f"{licsar_fetch.PUB}/{int(fr[:3])}/{fr}/epochs/{d}/{d}.sltd.geo.tif"
                try:
                    licsar_fetch.clip_to(url, str(dirs[1] / f"{d}.sltd.geo.tif"), win, 3)
                    fetched.append(d)
                except Exception as ex:  # noqa: BLE001 (recorded; the date then has no map on disk)
                    failed.append(f"{d}: {str(ex)[:160]}")
    with_map = [d for d in dates if d in source]
    rec = {"history_dates": len(dates), "with_licsar_gacos": len(with_map),
           "share": round(len(with_map) / len(dates), 4) if dates else 0.0, "frames_covering": frames,
           "dates_without_gacos": [d for d in dates if d not in source],
           "maps_on_disk": sum(find_map(d, dirs) is not None for d in with_map), "maps_fetched_now": fetched,
           "maps_fetch_failed": failed, "dates_from": Path(plan_path).name, "counted": utcnow(),
           "rule": "decisions.B6: a 2017-2025 date of the stack has GACOS if a LiCSAR frame on the same track that "
                   "covers the whole site lists a sltd.geo.tif for it; corrected if the share is >= 0.90"}
    allrec = json.loads(SHARE.read_text()) if SHARE.exists() else {}
    allrec[f"{site}/{track}"] = rec
    write_json(SHARE, allrec)
    return rec


def _epsg(at: dict) -> int:
    """The stack's UTM zone, read as velocity.py reads it."""
    if int(at.get("EPSG", 0) or 0):
        return int(at["EPSG"])
    z = str(at["UTM_ZONE"])
    return (32600 if z.endswith("N") else 32700) + int(z[:-1])


def correct(work: Path, dirs: list[Path]) -> dict:
    """Subtract each date's GACOS delay from MintPy's inverted series (B6). work/timeseries.h5 becomes the corrected
    series of the dates that have a map; MintPy's own output is kept as work/timeseries_uncorrected.h5."""
    src, raw, tmp = work / "timeseries.h5", work / UNCORRECTED, work / "timeseries_GACOS.part.h5"
    with h5py.File(src, "r") as h:
        at = dict(h.attrs)
        dates = [x.decode() for x in h["date"][()]]
        n, L, W = h["timeseries"].shape
        wl = float(at["WAVELENGTH"])
        if abs(wl - C / S1_FREQ) > 1e-3 * C / S1_FREQ:
            raise SystemExit(f"wavelength {wl} m is not Sentinel-1's; LiCSAR's radians would not convert")
        coef = wl / (4 * math.pi)                         # radians of delay -> metres
        x0, y0, dx, dy = (float(at[k]) for k in ("X_FIRST", "Y_FIRST", "X_STEP", "Y_STEP"))
        bounds = (x0, y0 + dy * L, x0 + dx * W, y0)          # xmin, ymin, xmax, ymax; X/Y_FIRST = upper-left corner
        epsg = _epsg(at)
        maps = {d: find_map(d, dirs) for d in dates}
        kept = [i for i, d in enumerate(dates) if maps[d] is not None]
        dropped = [d for d in dates if maps[d] is None]
        if not kept:
            raise SystemExit("no date of the series has a GACOS map")

        def warp(f: Path) -> np.ndarray:
            ds = gdal.Warp("", str(f), format="MEM", dstSRS=f"EPSG:{epsg}", outputBounds=bounds, width=W, height=L,
                           resampleAlg="bilinear", srcNodata=0, dstNodata=float("nan"), outputType=gdal.GDT_Float32)
            return ds.ReadAsArray().astype(np.float64)

        s0 = warp(maps[dates[kept[0]]])
        std_before, std_after, prev = [], [], None
        with h5py.File(tmp, "w") as o:
            for k, v in at.items():
                o.attrs[k] = v
            o.attrs["GACOS_CORRECTION"] = ("decisions.B6: LiCSAR sltd (rad) resampled bilinearly onto this grid; "
                                           "ts + lambda/(4 pi) (sltd(t) - sltd(t0)), t0 the first kept date; uncorrected "
                                           f"series in {UNCORRECTED}")
            o.attrs["GACOS_DATES_DROPPED"] = ",".join(dropped) if dropped else "none"
            o.create_dataset("date", data=np.array([dates[i].encode() for i in kept]))
            if "bperp" in h:
                o.create_dataset("bperp", data=h["bperp"][()][kept])
            out = o.create_dataset("timeseries", shape=(len(kept), L, W), dtype=np.float32)
            for j, i in enumerate(kept):
                s = s0 if j == 0 else warp(maps[dates[i]])
                a = h["timeseries"][i].astype(np.float64)
                b = a + coef * (s - s0)
                out[j] = b.astype(np.float32)
                if prev is not None:             # LiCSBAS's GACOS_info: spatial spread of each step before and after
                    sb, sa = np.nanstd(a - prev[0]), np.nanstd(b - prev[1])
                    if np.isfinite(sb) and np.isfinite(sa) and sb > 0:
                        std_before.append(sb)
                        std_after.append(sa)
                prev = (a, b)
    os.replace(src, raw)
    os.replace(tmp, src)
    red = 1 - np.array(std_after) / np.array(std_before) if std_before else np.array([])
    return {"dates_in": n, "dates_kept": len(kept), "dates_dropped": dropped, "first_kept": dates[kept[0]],
            "step_std_reduction_median": round(float(np.median(red)), 4) if red.size else None,
            "steps_with_smaller_spread": int((red > 0).sum()), "steps": int(red.size),
            "uncorrected_series": UNCORRECTED}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("share",))
    ap.add_argument("site")
    ap.add_argument("track")
    ap.add_argument("--plan", required=True, help="the plan whose 2017-2025 dates the share is counted over")
    ap.add_argument("--no-fetch", action="store_true", help="count only; fetch no missing map")
    a = ap.parse_args()
    config.require_site(a.site)
    rec = count_share(a.site, a.track, Path(a.plan).resolve(), fetch=not a.no_fetch)
    print(json.dumps({k: rec[k] for k in ("history_dates", "with_licsar_gacos", "share", "frames_covering",
                                          "maps_on_disk", "maps_fetched_now", "maps_fetch_failed")}))
    print("dates without a map:", rec["dates_without_gacos"])


if __name__ == "__main__":
    main()
