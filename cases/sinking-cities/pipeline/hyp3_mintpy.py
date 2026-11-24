"""MintPy on a clipped HyP3 stack (config PROCESSING['mintpy'], decision B6). Runs only when every pair of
the stack's window has succeeded and been fetched.

    python hyp3_mintpy.py SITE TRACK [--window history|monitor] [--plan PLAN] [--check]

Work dir: data/mintpy/<site>_<track>_<window>/. Steps: load_data, modify_network (loop-closure exclusions and
out-of-window pairs), reference_point, invert_network, then the velocity step reads timeseries.h5.

--plan (2026-11-24, decision B7): the plan whose pairs make the stack, data/hyp3_plan_v2.json by default; Semarang-
Demak's history is data/hyp3_plan_semarang_history.json. --check prints the window's pair counts (planned, fetched,
missing, failed twice, left out) and stops before anything runs.
Weather correction (decision B6): a history window whose stack has a LiCSAR frame covering the site needs its share in
data/hyp3_gacos_share.json (hyp3_gacos.py share); at >= 0.90 the inverted series is corrected by hyp3_gacos.correct
(timeseries.h5 corrected, MintPy's output kept as timeseries_uncorrected.h5). Monitor windows are not corrected, as the
2024-2026 rates of decision B5a were not.
Loop files: hyp3_loops.py rewrites the stack's loops.json and 12bad_ifg.txt; an earlier window's copies are kept
first as loops.<window>.json and 12bad_ifg.<window>.txt (never overwritten).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

import config
import hyp3_gacos
from common import utcnow, write_json

P = config.PROCESSING["mintpy"]


def keep_loop_files(stack: Path) -> list[str]:
    """Keep the previous loop check's files before hyp3_loops.py rewrites them; named by the window they served."""
    lj = stack / "loops.json"
    if not lj.exists():
        return []
    end = json.loads(lj.read_text()).get("end")
    tag = {config.HISTORY[1]: "history", "2099-12-31": "monitor"}.get(end, f"end{end}")
    kept = []
    for src, dst in ((lj, stack / f"loops.{tag}.json"), (stack / "12bad_ifg.txt", stack / f"12bad_ifg.{tag}.txt")):
        if src.exists() and not dst.exists():
            shutil.copy2(src, dst)
            kept.append(dst.name)
    return kept


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("track")
    ap.add_argument("--window", default="history", choices=("history", "monitor"))
    ap.add_argument("--plan", default=None, help="plan file (default data/hyp3_plan_v2.json)")
    ap.add_argument("--check", action="store_true", help="print the window's pair counts and stop; runs nothing")
    a = ap.parse_args()
    config.require_gates()
    config.require_site(a.site)
    stack = config.DATA / "hyp3" / f"{a.site}_{a.track}"
    start, end = (config.HISTORY if a.window == "history" else (config.MONITOR_STACK_START, "2099-12-31"))
    s8, e8 = start.replace("-", ""), end.replace("-", "")
    plan_path = Path(a.plan).resolve() if a.plan else config.DATA / "hyp3_plan_v2.json"
    plan = json.loads(plan_path.read_text())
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
    out_of_window = sorted(set(have) - want)
    not_in_plan = [k for k in out_of_window if k[:8] >= s8 and k[9:] <= e8]      # inside the window, not planned
    if a.check:
        print(json.dumps({"site": a.site, "track": a.track, "window": a.window, "plan": plan_path.name,
                          "planned_in_window": len(want) + len(failed_twice), "fetched_in_plan": len(want & set(have)),
                          "missing": len(missing), "failed_twice": failed_twice, "fetched_left_out": len(out_of_window),
                          "of_which_inside_window_not_in_plan": not_in_plan}))
        return
    if missing:
        raise SystemExit(f"{a.site} {a.track} {a.window}: {len(missing)} of {len(want)} pairs not fetched yet")
    gs = config.DATA / "hyp3_gacos_share.json"
    shares = json.loads(gs.read_text()) if gs.exists() else {}
    if (a.window == "history" and f"{a.site}/{a.track}" not in shares
            and hyp3_gacos.covering_frames(a.site, a.track)):
        raise SystemExit(f"{a.site} {a.track}: a LiCSAR frame covers the site but B6's GACOS share is not counted; "
                         f"run hyp3_gacos.py share {a.site} {a.track} --plan {plan_path.name} first")
    share = shares.get(f"{a.site}/{a.track}", {}).get("share", 0.0)
    loops_kept = keep_loop_files(stack)
    subprocess.run([str(config.ROOT / ".venv" / "bin" / "python"), "hyp3_loops.py", a.site, a.track, "--end", end],
                   check=True, cwd=config.ROOT / "pipeline")
    bad = set((stack / "12bad_ifg.txt").read_text().split())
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
    # decision B6: the weather correction, on the 2017-2025 inversion of a stack whose share reaches 90%
    if a.window != "history":
        gac = {"gacos": "not applied: monitor window (decision B5a's rates are uncorrected; B6 corrects the 2017-2025 "
                        "inversion)"}
    elif share >= hyp3_gacos.MIN_SHARE:
        r = hyp3_gacos.correct(work, hyp3_gacos.gacos_dirs(a.site, a.track))
        gac = {"gacos": "applied after inversion: timeseries.h5 is corrected, MintPy's output kept as "
                        f"{r['uncorrected_series']}", "gacos_correction": r}
    else:
        gac = {"gacos": "not applied: share below 90%, stack flagged"}
    # storage: the interferogram stack is rebuilt from the kept clipped products whenever needed
    stack_h5 = work / "inputs" / "ifgramStack.h5"
    ifg_bytes = stack_h5.stat().st_size if stack_h5.exists() else 0
    if stack_h5.exists():
        stack_h5.unlink()
    write_json(work / "run_stats.json", {"site": a.site, "track": a.track, "window": a.window, "plan": plan_path.name,
                                          "started": t0, "finished": utcnow(), "pairs": len(want),
                                          "excluded_loop": len(bad), "excluded_out_of_window": len(out_of_window),
                                          "excluded_inside_window_not_in_plan": not_in_plan,
                                          "ifgram_stack_bytes_deleted": ifg_bytes,
                                          "left_out_failed_twice": failed_twice, "loop_files_kept_first": loops_kept,
                                          "gacos_share": share, **gac})
    print(f"[mintpy] {a.site} {a.track} {a.window} done", flush=True)


if __name__ == "__main__":
    main()
