"""Amendment B8 (decisions.py; config.GS5_KEEP_GACOS_MASK), the owner's 'option 2 for G-S5' of 2026-11-24, decided after
the first uncorrected run was seen: G-S5's LiCSAR runs keep LiCSBAS step 03's blank pixels and subtract no delay.
(Prepared earlier the same day as option 2, before the owner's decision; this note added on approval.)

What happened: without LiCSBAS step 03 (GACOS), Jakarta 98A's 2024-2025 run lost 183 of its 234 pairs at the
loop-closure step (67 with step 03 in the HISTORY run) and step 15 masked every pixel. Step 03 does more than subtract
the weather delay: LiCSBAS03op_GACOS also leaves blank every pixel where either date's GACOS map has no value (0 or
NaN) and every pixel whose unwrapped phase is 0. About 32% of the 98A clip has no GACOS value (the sea and coast) and
LiCSAR unwraps about 5% of the clip there; without step 03 those pixels enter the loop check (as amendment B6a found for
HyP3).

Option 2: keep step 03's mask and subtract no delay. Each pair of the uncorrected run's GEOCml1 is copied to GEOCml1M
with its unwrapped phase left blank exactly where LiCSBAS03op_GACOS blanks it (either date's GACOS map 0 or NaN, read
from the HISTORY run's GEOCml1GACOS/sltd/<date>.sltd.geo, which step 03 wrote; or a phase of 0); a pair with a date
that has no GACOS map is left out, as step 03 leaves it out. Then LiCSBAS steps 11-15 at the fixed settings on
GEOCml1M into TS_GEOCml1M. Scoring: checks.py run G-S5 --gs5-ts TS_GEOCml1M --variant <name>.

If the owner approves it, it is a dated amendment decided after the 98A run's result was seen, and is disclosed so
(as B6a was). Nothing is deleted; the uncorrected run's files stay as they are.

    python gs5_gacosmask.py SITE TRACK
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time

import numpy as np

import config
import gs5_licsbas as g5
from common import utcnow, write_json

DIN, TSM = "GEOCml1M", "TS_GEOCml1M"


def make_masked(site: str, track: str) -> dict:
    root = g5.workdir(site, track)
    src, dst = root / "GEOCml1", root / DIN
    sl = config.DATA / "licsbas" / f"{site}_{track}" / "GEOCml1GACOS" / "sltd"
    if not (src / "slc.mli.par").exists():
        raise SystemExit(f"{site} {track}: the uncorrected run's GEOCml1 is missing; run gs5_licsbas.py first")
    if not sl.exists():
        raise SystemExit(f"{site} {track}: no GACOS maps from the HISTORY run's step 03 in {sl}")
    dst.mkdir(exist_ok=True)
    for f in src.iterdir():
        if f.is_file():
            shutil.copy2(f, dst / f.name)
    par = {}
    for ln in (src / "slc.mli.par").read_text().splitlines():
        k, _, v = ln.partition(":")
        if v.split():
            par[k.strip()] = v.split()[0]
    W, L = int(par["range_samples"]), int(par["azimuth_lines"])
    rec = {"pairs": 0, "left_out_no_gacos_map": [], "blank_share_added": []}
    for p in sorted(d.name for d in src.iterdir() if d.is_dir() and len(d.name) == 17 and d.name[8] == "_"):
        m_f, s_f = sl / f"{p[:8]}.sltd.geo", sl / f"{p[9:]}.sltd.geo"
        if not (m_f.exists() and s_f.exists()):
            rec["left_out_no_gacos_map"].append(p)
            continue
        m = np.fromfile(m_f, np.float32).reshape(L, W)
        s = np.fromfile(s_f, np.float32).reshape(L, W)
        unw = np.fromfile(src / p / f"{p}.unw", np.float32).reshape(L, W)
        blank = (m == 0) | ~np.isfinite(m) | (s == 0) | ~np.isfinite(s) | (unw == 0) | ~np.isfinite(unw)
        (dst / p).mkdir(exist_ok=True)
        np.where(blank, np.nan, unw).astype(np.float32).tofile(dst / p / f"{p}.unw")
        shutil.copy2(src / p / f"{p}.cc", dst / p / f"{p}.cc")
        rec["pairs"] += 1
        rec["blank_share_added"].append(float((blank & np.isfinite(unw) & (unw != 0)).mean()))
    rec["blank_share_added_mean"] = float(np.mean(rec["blank_share_added"])) if rec["blank_share_added"] else None
    rec.pop("blank_share_added")
    return rec


def main() -> None:
    import licsbas_run
    site, track = sys.argv[1], sys.argv[2]
    if (site, track) not in g5.TRACKS:
        raise SystemExit(f"G-S5's re-fetched clauses are {g5.TRACKS}")
    config.require_gates()
    assert getattr(config, "GS5_KEEP_GACOS_MASK", False) is True, "amendment B8 is not in config.py"
    if g5.free_gb() < g5.FLOOR_GB:
        raise SystemExit(f"free disk below {g5.FLOOR_GB} GB")
    root = g5.workdir(site, track)
    stats_path = root / "run_stats_gacosmask.json"
    stats = json.loads(stats_path.read_text()) if stats_path.exists() else {"site": site, "track": track, "steps": {}}
    stats.update({"option": "G-S5 option 2: LiCSBAS step 03's mask kept, no delay subtracted",
                  "amendment": "decisions.B8 (2026-11-24, owner: 'option 2 for G-S5'); config.GS5_KEEP_GACOS_MASK",
                  "decided": "after the 98A uncorrected run's step-15 result was seen (owner's call)"})
    if "masked_copy" not in stats:
        stats["masked_copy"] = make_masked(site, track)
        stats["masked_copy"]["written"] = utcnow()
        write_json(stats_path, stats)
    env = dict(os.environ)
    env["PATH"] = f"{config.ROOT / '.venv' / 'bin'}:{licsbas_run.LB / 'bin'}:{env['PATH']}"
    env["PYTHONPATH"] = str(licsbas_run.LB / "LiCSBAS_lib")
    env.update({"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
                "MPLBACKEND": "Agg", "PYTHONWARNINGS": "ignore"})
    logs = root / "logs"
    for sid, cmd in licsbas_run.steps(TSM):
        if sid in ("02", "03"):
            continue
        cmd = [DIN if c == "GEOCml1GACOS" else c for c in cmd]
        if stats["steps"].get(sid, {}).get("status") in ("ok", "all_masked"):
            continue
        t0 = time.time()
        print(f"[gs5 option 2] {site} {track} step {sid}: {' '.join(cmd)}", flush=True)
        with open(logs / f"gacosmask_step{sid}.log", "w") as lf:
            rc = subprocess.run(["nice", "-n", "10"] + cmd, cwd=root, env=env, stdout=lf,
                                stderr=subprocess.STDOUT).returncode
        status = "ok" if rc == 0 else "failed"
        if sid == "15" and rc != 0 and "All pixels are masked" in (logs / "gacosmask_step15.log").read_text():
            status = "all_masked"
        stats["steps"][sid] = {"cmd": " ".join(cmd), "rc": rc, "seconds": round(time.time() - t0),
                               "finished": utcnow(), "status": status}
        write_json(stats_path, stats)
        if status == "failed":
            raise SystemExit(f"step {sid} failed (rc {rc})")
    stats["completed"] = utcnow()
    write_json(stats_path, stats)
    print(f"[gs5 option 2] {site} {track} done: step 15 {stats['steps'].get('15', {}).get('status')}", flush=True)


if __name__ == "__main__":
    main()
