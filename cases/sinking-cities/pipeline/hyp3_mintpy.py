"""MintPy on a clipped HyP3 stack (config PROCESSING['mintpy'], decision B6). Runs only when every pair of
the stack's window has succeeded and been fetched.

    python hyp3_mintpy.py SITE TRACK [--window history|monitor]

Work dir: data/mintpy/<site>_<track>_<window>/. Steps: load_data, modify_network (loop-closure exclusions and
out-of-window pairs), reference_point, invert_network, then the velocity step reads timeseries.h5.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess

import config
from common import utcnow, write_json

P = config.PROCESSING["mintpy"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("track")
    ap.add_argument("--window", default="history", choices=("history", "monitor"))
    a = ap.parse_args()
    config.require_gates()
    config.require_site(a.site)
    stack = config.DATA / "hyp3" / f"{a.site}_{a.track}"
    start, end = (config.HISTORY if a.window == "history" else (config.MONITOR_STACK_START, "2099-12-31"))
    s8, e8 = start.replace("-", ""), end.replace("-", "")
    plan = json.loads((config.DATA / "hyp3_plan_v2.json").read_text())
    st = next(s for s in plan["stacks"] if s["site"] == a.site and s["track"] == a.track)
    want = {f"{p['ref_date'].replace('-', '')}_{p['sec_date'].replace('-', '')}" for p in st["pairs"]
            if p["ref_date"].replace("-", "") >= s8 and p["sec_date"].replace("-", "") <= e8}
    have = {}
    for d in stack.iterdir():
        # a pair folder holds an unwrapped phase; geometry/ has a done marker too
        if d.is_dir() and (d / "done").exists() and next(d.glob("*_unw_phase.tif"), None):
            parts = d.name.split("_")
            have[f"{parts[4]}_{parts[5]}"] = d
    # B4a: a pair whose orders failed twice is left out and listed
    jobs = [json.loads(ln) for ln in (config.DATA / "hyp3_jobs.jsonl").read_text().splitlines()]
    fet = config.DATA / "hyp3" / "fetched.jsonl"
    failed_ids = {json.loads(ln)["job_id"] for ln in fet.read_text().splitlines()
                  if json.loads(ln).get("status") == "failed"} if fet.exists() else set()
    fails: dict = {}
    for j in jobs:
        if j["site"] == a.site and j["track"] == a.track and j["job_id"] in failed_ids:
            k = f"{j['ref_date'].replace('-', '')}_{j['sec_date'].replace('-', '')}"
            fails[k] = fails.get(k, 0) + 1
    failed_twice = sorted(k for k, n in fails.items() if n >= 2 and k in want)
    want -= set(failed_twice)
    missing = sorted(want - set(have))
    if missing:
        raise SystemExit(f"{a.site} {a.track} {a.window}: {len(missing)} of {len(want)} pairs not fetched yet")
    subprocess.run([str(config.ROOT / ".venv" / "bin" / "python"), "hyp3_loops.py", a.site, a.track, "--end", end],
                   check=True, cwd=config.ROOT / "pipeline")
    bad = set((stack / "12bad_ifg.txt").read_text().split())
    out_of_window = sorted(set(have) - want)
    exclude = sorted(bad | set(out_of_window))
    work = config.DATA / "mintpy" / f"{a.site}_{a.track}_{a.window}"
    work.mkdir(parents=True, exist_ok=True)
    g = stack / "geometry"
    cfg = f"""# {a.site} {a.track} {a.window} ({utcnow()}), decision B6
mintpy.load.processor       = hyp3
mintpy.load.unwFile         = {stack}/*/*_unw_phase.tif
mintpy.load.corFile         = {stack}/*/*_corr.tif
mintpy.load.demFile         = {g}/*_dem.tif
mintpy.load.incAngleFile    = {g}/*_lv_theta.tif
mintpy.load.azAngleFile     = {g}/*_lv_phi.tif
mintpy.load.waterMaskFile   = {(str(g) + '/*_water_mask.tif') if any(g.glob('*_water_mask.tif')) else 'no'}
mintpy.load.compression     = lzf
mintpy.network.excludeDate12 = {','.join(exclude) if exclude else 'no'}
mintpy.unwrapError.method   = no
mintpy.troposphericDelay.method = no
mintpy.deramp               = {P['deramp']}
mintpy.topographicResidual  = {P['topographicResidual']}
mintpy.networkInversion.minTempCoh = {P['minTempCoh']}
mintpy.compute.maxMemory    = 0.6
mintpy.compute.numWorker    = 1
"""
    (work / f"{a.site}_{a.track}.cfg").write_text(cfg)
    gs = config.DATA / "hyp3_gacos_share.json"
    share = json.loads(gs.read_text()).get(f"{a.site}/{a.track}", {}).get("share", 0.0) if gs.exists() else 0.0
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MPLBACKEND="Agg")
    steps = ["load_data", "modify_network", "reference_point", "invert_network"]
    log = work / "mintpy.log"
    t0 = utcnow()
    with open(log, "a") as lf:
        for step in steps:
            rc = subprocess.run(["nice", "-n", "10", str(config.ROOT / ".venv" / "bin" / "smallbaselineApp.py"),
                                 f"{a.site}_{a.track}.cfg", "--dostep", step], cwd=work, env=env, stdout=lf,
                                stderr=subprocess.STDOUT).returncode
            if rc:
                raise SystemExit(f"MintPy {step} failed; see {log}")
    # storage: the interferogram stack is rebuilt from the kept clipped products whenever needed
    stack_h5 = work / "inputs" / "ifgramStack.h5"
    ifg_bytes = stack_h5.stat().st_size if stack_h5.exists() else 0
    if stack_h5.exists():
        stack_h5.unlink()
    write_json(work / "run_stats.json", {"site": a.site, "track": a.track, "window": a.window, "started": t0,
                                          "finished": utcnow(), "pairs": len(want), "excluded_loop": len(bad),
                                          "excluded_out_of_window": len(out_of_window), "ifgram_stack_bytes_deleted": ifg_bytes,
                                          "left_out_failed_twice": failed_twice,
                                          "gacos_share": share, "gacos": "applied after inversion" if share >= 0.90
                                          else "not applied: share below 90%, stack flagged"})
    print(f"[mintpy] {a.site} {a.track} {a.window} done", flush=True)


if __name__ == "__main__":
    main()
