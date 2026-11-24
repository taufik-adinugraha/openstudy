"""G-S5's LiCSAR + LiCSBAS side: the 24 months 2024-01-01..2025-12-31 inverted WITHOUT tropospheric correction.

G-S5 compares the two chains' line-of-sight velocity with "no tropospheric correction in either chain". Every
LiCSBAS run of the HISTORY window is GACOS-corrected (TS_GEOCml1GACOS), and the B3/B3a storage rule deleted the
uncorrected interferograms after step 03. The owner chose on 2026-11-24 to apply the rule as written (option A, not an
amendment): the uncorrected pairs are fetched again from LiCSAR and inverted without step 03, for the phase-1 tracks
of clause (b) that the gap-year rule does not exclude: jakarta 98A, semarang_demak 127A and 76D (47D has a gap year
in 2024, so its clause is not testable).

    python gs5_licsbas.py SITE TRACK         fetch, then LiCSBAS 02, 11, 12, 13, 14, 15 (no 03)

Work dir data/licsbas/<site>_<track>_gs5/; the HISTORY folders are only read (frame metadata copied from them):
    GEOC/<pair>/<pair>.geo.{unw,cc}.tif   LiCSAR's own grid, the HISTORY run's processing clip (clip_box)
    GEOCml1/, TS_GEOCml1/                 LiCSBAS steps 02 and 11-15
    fetch_stats.json, run_stats.json, logs/
Pairs: every LiCSAR interferogram of the frame with both dates inside the window and at least 12 days long (the
pre-registration's pair rule; step 11's --minbtemp 11 as in PROCESSING). Settings: PROCESSING['licsbas'] at commit
a145e6c, unchanged, except that step 03 (GACOS) is not run, so steps 11-15 read GEOCml1. Decision B2a (resampling of
pairs on a slightly different grid) and B3b (loop closure with disk-backed cubes) apply as in the HISTORY runs. No
per-pair file is deleted. The download is stopped if the three frames together pass 1 GB, and nothing starts while
less than 3 GB of disk is free.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import config
from common import clip_box, utcnow, write_json

WINDOW = (config.MONITOR_STACK_START, config.HISTORY[1])
assert WINDOW == ("2024-01-01", "2025-12-31"), WINDOW          # G-S5 (b): "over 2024-01-01..2025-12-31"
TRACKS = (("jakarta", "98A"), ("semarang_demak", "127A"), ("semarang_demak", "76D"))
TS = "TS_GEOCml1"
BUDGET_BYTES = 1.0e9          # owner, 2026-11-24: stop and ask if the fetch grows past about 1 GB
FLOOR_GB = 3.0                # owner, 2026-11-24: keep at least 3 GB free


def workdir(site: str, track: str):
    return config.DATA / "licsbas" / f"{site}_{track}_gs5"


def fetched_bytes_all() -> int:
    tot = 0
    for s, t in TRACKS:
        f = workdir(s, t) / "fetch_stats.json"
        if f.exists():
            tot += json.loads(f.read_text()).get("bytes_total", 0)
    return tot


def free_gb() -> float:
    return shutil.disk_usage(config.DATA).free / 1e9


def fetch(site: str, track: str, workers: int = 6) -> dict:
    import chains
    import licsar_fetch
    ch = json.loads((config.DATA / "chains.json").read_text())["sites"][site][track]
    if ch["chain"] != "licsar":
        raise SystemExit(f"{site} {track}: HISTORY chain is {ch['chain']}, not licsar")
    frame = ch["frame_used"]
    trk = str(int(frame[:3]))
    win = clip_box(site)
    root = workdir(site, track)
    geoc = root / "GEOC"
    geoc.mkdir(parents=True, exist_ok=True)
    hist_geoc = config.DATA / "licsbas" / f"{site}_{track}" / "GEOC"
    for f in [f"{frame}.geo.{k}.tif" for k in ("E", "N", "U", "hgt")] + ["baselines", "metadata.txt"]:
        if not (geoc / f).exists():
            shutil.copy2(hist_geoc / f, geoc / f)        # the same frame and clip as the HISTORY fetch
    listed = chains.list_pairs(frame)
    pairs = chains.stack_pairs(listed, *WINDOW)
    stats_path = root / "fetch_stats.json"
    old = json.loads(stats_path.read_text()) if stats_path.exists() else {}
    jobs = []
    for p in pairs:
        (geoc / p).mkdir(exist_ok=True)
        jobs.append((f"{licsar_fetch.CEDA}/{trk}/{frame}/{p}/{p}.geo.unw.tif", str(geoc / p / f"{p}.geo.unw.tif"), 3, p))
        jobs.append((f"{licsar_fetch.CEDA}/{trk}/{frame}/{p}/{p}.geo.cc.tif", str(geoc / p / f"{p}.geo.cc.tif"), 2, p))
    print(f"[gs5] fetch {site} {track} {frame}: {len(pairs)} pairs of {len(listed)} listed, window {WINDOW}, "
          f"clip {win}", flush=True)
    t0 = time.time()
    base = fetched_bytes_all() - old.get("bytes_total", 0)
    nbytes, missing, done, stopped = 0, [], 0, None
    with ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(licsar_fetch.clip_to, u, o, win, pr): (u, o, k) for u, o, pr, k in jobs}
        for f in as_completed(futs):
            u, o, k = futs[f]
            done += 1
            try:
                nbytes += f.result()
            except Exception as e_:  # noqa: BLE001
                missing.append({"item": k, "file": os.path.basename(o), "error": str(e_)[:200]})
            if stopped is None and base + old.get("bytes_total", 0) + nbytes > BUDGET_BYTES:
                stopped = f"download budget passed ({(base + nbytes) / 1e9:.2f} GB over the three frames)"
            if stopped is None and free_gb() < FLOOR_GB:
                stopped = f"free disk below {FLOOR_GB} GB"
            if stopped:
                for g in futs:
                    g.cancel()
            if done % 100 == 0:
                print(f"   {done}/{len(jobs)} files, {nbytes / 1e6:.0f} MB, {time.time() - t0:.0f} s, "
                      f"{len(missing)} missing", flush=True)
    sizes = [os.path.getsize(o) for _, o, _, _ in jobs if os.path.exists(o)]
    bad = sorted({m["item"] for m in missing})
    for p in bad:                                            # never half a pair
        for f in (geoc / p).glob("*"):
            f.unlink()
        (geoc / p).rmdir()
    stats = {"written": utcnow(), "site": site, "track": track, "frame": frame, "window": WINDOW, "clip": win,
             "listing_read": utcnow(), "pairs_listed_in_frame": len(listed), "pairs_in_window_ge12d": len(pairs),
             "pairs_fetched": len(pairs) - len(bad), "pairs_missing": bad, "errors": missing[:50],
             "bytes_this_run": nbytes, "bytes_total": int(sum(sizes)), "seconds_this_run": round(time.time() - t0),
             "why": ("G-S5 needs LiCSAR + LiCSBAS with no tropospheric correction; the HISTORY run's uncorrected pairs "
                     "were deleted after step 03 by the B3/B3a storage rule, so they were fetched again "
                     "(owner's choice, option A, 2026-11-24)"),
             "stopped": stopped}
    write_json(stats_path, stats)
    print(f"[gs5] fetched {stats['pairs_fetched']} pairs, {stats['bytes_total'] / 1e6:.0f} MB on disk, "
          f"{len(bad)} missing, {stats['seconds_this_run']} s", flush=True)
    if stopped:
        raise SystemExit(f"[gs5] fetch stopped: {stopped}")
    return stats


def run_licsbas(site: str, track: str) -> dict:
    import licsbas_run
    root = workdir(site, track)
    logs = root / "logs"
    logs.mkdir(exist_ok=True)
    env = dict(os.environ)
    env["PATH"] = f"{config.ROOT / '.venv' / 'bin'}:{licsbas_run.LB / 'bin'}:{env['PATH']}"
    env["PYTHONPATH"] = str(licsbas_run.LB / "LiCSBAS_lib")
    env.update({"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
                "MPLBACKEND": "Agg", "PYTHONWARNINGS": "ignore"})
    stats_path = root / "run_stats.json"
    stats = json.loads(stats_path.read_text()) if stats_path.exists() else {"site": site, "track": track, "steps": {}}
    stats["licsbas_commit"] = subprocess.run(["git", "-C", str(licsbas_run.LB), "rev-parse", "--short=7", "HEAD"],
                                             capture_output=True, text=True).stdout.strip()
    assert stats["licsbas_commit"] == config.PROCESSING["licsbas"]["commit"], stats["licsbas_commit"]
    stats["window"] = WINDOW
    stats["tropospheric_correction"] = "none (G-S5): step 03 not run; steps 11-15 read GEOCml1"
    # the registered step commands, with step 03 left out and GEOCml1GACOS read as GEOCml1
    steplist = []
    for sid, cmd in licsbas_run.steps(TS):
        if sid == "03":
            continue
        steplist.append((sid, ["GEOCml1" if c == "GEOCml1GACOS" else c for c in cmd]))
    geoc = root / "GEOC"
    pairs = sorted(d.name for d in geoc.iterdir() if d.is_dir() and len(d.name) == 17 and d.name[8] == "_")
    if stats["steps"].get("02", {}).get("status") != "ok":
        rec = stats.setdefault("b2a", {})
        licsbas_run.regrid_pairs(geoc, pairs, licsbas_run.reference_grid(geoc), rec)       # decision B2a
        write_json(stats_path, stats)
    for sid, cmd in steplist:
        if stats["steps"].get(sid, {}).get("status") in ("ok", "all_masked"):
            continue
        if free_gb() < FLOOR_GB:
            raise SystemExit(f"[gs5] free disk below {FLOOR_GB} GB before step {sid}")
        t0 = time.time()
        print(f"[gs5] {site} {track} step {sid}: {' '.join(cmd)}", flush=True)
        with open(logs / f"step{sid}.log", "w") as lf:
            rc = subprocess.run(["nice", "-n", "10"] + cmd, cwd=root, env=env, stdout=lf,
                                stderr=subprocess.STDOUT).returncode
        status = "ok" if rc == 0 else "failed"
        if sid == "15" and rc != 0 and "All pixels are masked" in (logs / "step15.log").read_text():
            status = "all_masked"          # a pass-mark result under the fixed thresholds, not a fault
        stats["steps"][sid] = {"cmd": " ".join(cmd), "rc": rc, "seconds": round(time.time() - t0),
                               "finished": utcnow(), "status": status}
        if sid == "02":
            # LiCSBAS02 skips a pair of another raster size and leaves its folder empty (see licsbas_run.py)
            skipped = sorted(q.name for q in (root / "GEOCml1").iterdir()
                             if q.is_dir() and len(q.name) == 17 and q.name[8] == "_" and not any(q.iterdir()))
            for q in skipped:
                (root / "GEOCml1" / q).rmdir()
            stats["skipped_by_02"] = skipped
            stats["pairs_into_02"] = len(pairs)
        write_json(stats_path, stats)
        if status == "failed":
            raise SystemExit(f"[gs5] step {sid} failed (rc {rc}); see {logs / f'step{sid}.log'}")
    info = root / TS / "info"
    for fn in ("11bad_ifg.txt", "12bad_ifg.txt", "13used_image.txt", "11ifg_stats.txt"):
        f = info / fn
        if f.exists():
            stats[fn] = sum(1 for ln in f.read_text().splitlines() if ln.strip() and not ln.startswith("#"))
    stats["completed"] = utcnow()
    write_json(stats_path, stats)
    print(f"[gs5] {site} {track} LiCSBAS done: step 15 {stats['steps'].get('15', {}).get('status')}", flush=True)
    return stats


def main() -> None:
    site, track = sys.argv[1], sys.argv[2]
    if (site, track) not in TRACKS:
        raise SystemExit(f"G-S5's re-fetched clauses are {TRACKS}")
    config.require_gates()
    config.require_site(site)
    if free_gb() < FLOOR_GB:
        raise SystemExit(f"free disk {free_gb():.1f} GB < {FLOOR_GB} GB")
    root = workdir(site, track)
    st = root / "fetch_stats.json"
    if not (st.exists() and json.loads(st.read_text()).get("stopped") is None
            and json.loads(st.read_text()).get("pairs_fetched")):
        fetch(site, track)
    run_licsbas(site, track)


if __name__ == "__main__":
    main()
