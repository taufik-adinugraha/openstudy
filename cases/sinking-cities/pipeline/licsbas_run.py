"""LiCSBAS steps 02, 03, 11-15 on a fetched clip, with the parameters PROCESSING['licsbas'] fixes (commit a145e6c).

    python licsbas_run.py SITE TRACK

Runs in data/licsbas/<site>_<track>/, one step after another, logs per step, stops at the first failure.
Pairs on a slightly different grid are resampled onto the frame's own before step 02 (decision B2a); redo_skipped.py
brings back the pairs an earlier run skipped.
Writes run_stats.json. No reference is chosen here: LiCSBAS's internal reference (12ref) only serves the
inversion's intermediate referencing; REFERENCE_RULE re-references the product afterwards (decision B3).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time

import config
from common import utcnow, write_json

LB = config.REPO / "cases" / "jakarta-sinking" / "tools" / "LiCSBAS"
P = config.PROCESSING["licsbas"]


def steps(ts: str) -> list[tuple[str, list[str]]]:
    s11, s12, s13, s15 = P["step11"], P["step12"], P["step13"], P["step15"]
    assert s12["nullify"] is False and P["step16"] is None
    return [
        ("02", ["LiCSBAS02_ml_prep.py", "-i", "GEOC", "-o", "GEOCml1", "-n", "1", "--n_para", "1"]),
        ("03", ["LiCSBAS03op_GACOS.py", "-i", "GEOCml1", "-o", "GEOCml1GACOS", "-g", "GACOS", "--n_para", "1"]),
        ("11", ["LiCSBAS11_check_unw.py", "-d", "GEOCml1GACOS", "-t", ts, "-c", str(s11["c"]), "-u", str(s11["u"]),
                "--minbtemp", str(s11["minbtemp_days"])]),
        ("12", ["python", str(config.ROOT / "pipeline" / "licsbas12_lowmem.py"), "cubes", "--",
                "-d", "GEOCml1GACOS", "-t", ts, "-l", str(s12["loop_thre_rad"]), "--n_para", "1", "--nopngs"]),
        ("13", ["LiCSBAS13_sb_inv.py", "-d", "GEOCml1GACOS", "-t", ts, "--inv_alg", s13["inv_alg"],
                "--gamma", str(s13["gamma"]), "--mem_size", str(s13["mem_size_mb"]), "--n_para", str(s13["n_para"]),
                "--nopngs"]),
        ("14", ["LiCSBAS14_vel_std.py", "-t", ts, "--mem_size", str(s13["mem_size_mb"])]),
        ("15", ["LiCSBAS15_mask_ts.py", "-t", ts, "-c", str(s15["c"]), "-u", str(s15["u"]), "-v", str(s15["v"]),
                "-T", str(s15["T"]), "-g", str(s15["g"]), "-s", str(s15["s"]), "-i", str(s15["i"]),
                "-l", str(s15["l"]), "-r", str(s15["r"])] + (["--noautoadjust"] if s15["noautoadjust"] else [])),
    ]


def reference_grid(geoc):
    """The frame's own grid: that of its height file, which every pair is read on (size, geotransform)."""
    from osgeo import gdal
    gdal.UseExceptions()
    d = gdal.Open(str(next(geoc.glob("*.geo.hgt.tif"))))
    return d.RasterXSize, d.RasterYSize, d.GetGeoTransform()


def regrid_pairs(geoc, chunk, ref, rec) -> None:
    """Pairs on a slightly different grid are resampled onto the frame's (decision B2a, 2026-10-20). Some LiCSAR
    interferograms sit half a pixel off and with 0.04% larger pixels (Semarang-Demak 76D: 90 of 1,176 pairs; the clip
    comes out one row short), and LiCSBAS02 skips a pair of another size. Each file is warped once, bilinear, onto the
    reference grid, keeping its type and no-data value, and the pair is listed in rec['regridded'] with its old grid.
    A pair more than 1.5 pixels off, or with pixels more than 1% different, is left alone (LiCSBAS02 skips it, as before)."""
    from osgeo import gdal
    gdal.UseExceptions()
    w, h, gt = ref
    listed = rec.setdefault("regridded", {})
    for p in chunk:
        for f in sorted((geoc / p).glob("*.tif")):
            d = gdal.Open(str(f))
            g, size = d.GetGeoTransform(), (d.RasterXSize, d.RasterYSize)
            if size == (w, h) and abs(g[0] - gt[0]) < 1e-7 and abs(g[3] - gt[3]) < 1e-7 and abs(g[1] - gt[1]) < 1e-9 and abs(g[5] - gt[5]) < 1e-9:
                continue
            near = (g[2] == 0 and g[4] == 0 and abs(g[0] - gt[0]) < 1.5 * abs(gt[1]) and abs(g[3] - gt[3]) < 1.5 * abs(gt[5])
                    and abs(g[1] / gt[1] - 1) < 0.01 and abs(g[5] / gt[5] - 1) < 0.01)
            if not near:
                continue
            band = d.GetRasterBand(1)
            nodata, dtype = band.GetNoDataValue(), band.DataType
            tmp = str(f) + ".regrid"
            gdal.Warp(tmp, d, format="GTiff", outputBounds=(gt[0], gt[3] + h * gt[5], gt[0] + w * gt[1], gt[3]), width=w, height=h,
                      resampleAlg="bilinear", srcNodata=nodata, dstNodata=nodata, outputType=dtype,
                      creationOptions=["COMPRESS=DEFLATE", "PREDICTOR=3" if dtype in (gdal.GDT_Float32, gdal.GDT_Float64) else "PREDICTOR=2"])
            d = None
            os.replace(tmp, f)
            listed.setdefault(p, {"was": {"size": list(size), "origin": [round(g[0], 7), round(g[3], 7)], "pixel": [round(g[1], 9), round(g[5], 9)]}, "files": []})["files"].append(f.name)


def run_0203_batched(root, env, logs, stats, stats_path, cmd02, cmd03, batch: int = 250) -> None:
    """Steps 02 and 03 over batches of pairs (B3a): each batch is converted and GACOS-corrected, then its
    previews, its fetched GeoTIFFs and its uncorrected float copies are deleted, so only the corrected phase
    and the coherence of every pair accumulate. Both steps work pair by pair and skip pairs already done, so
    the batches give the same files as one run."""
    geoc = root / "GEOC"
    rec = stats.setdefault("batched_0203", {"batch": batch, "pairs_done": []})
    done = set(rec["pairs_done"])
    pairs = sorted(d.name for d in geoc.iterdir() if d.is_dir() and len(d.name) == 17 and d.name[8] == "_"
                   and (d / f"{d.name}.geo.unw.tif").exists())
    todo = [p for p in pairs if p not in done]
    ref = reference_grid(geoc)
    c02 = list(cmd02)
    c02[c02.index("-i") + 1] = "GEOC_batch"
    t0 = time.time()
    bdir = root / "GEOC_batch"
    for i in range(0, len(todo), batch):
        chunk = todo[i:i + batch]
        for p in chunk:                          # a batch interrupted earlier is redone from its inputs
            for sub in ("GEOCml1", "GEOCml1GACOS"):
                if (root / sub / p).exists():
                    shutil.rmtree(root / sub / p)
        regrid_pairs(geoc, chunk, ref, rec)                           # (B2a) before the batch is linked and read
        write_json(stats_path, stats)
        if bdir.exists():
            shutil.rmtree(bdir)
        bdir.mkdir()
        for f in geoc.iterdir():
            if f.is_file():
                (bdir / f.name).symlink_to(f.resolve())
        for p in chunk:
            (bdir / p).symlink_to((geoc / p).resolve())
        print(f"[licsbas] steps 02-03, pairs {i + 1}-{i + len(chunk)} of {len(todo)}", flush=True)
        for sid, c in (("02", c02), ("03", cmd03)):
            if sid == "03":
                # LiCSBAS02 skips a pair whose raster is not the frame's size ("has different dimensions") but
                # leaves its folder behind, empty, and step 03 then stops on the first one (Jakarta 47D, 2026-09-26:
                # 23 of the first 250 pairs, mostly 2017). Record each, remove its folder, carry on; step 12 still
                # checks that the network of pairs joins every date. If most of a batch is skipped, stop: that is
                # not a few odd rasters.
                # The stop is judged over every pair seen so far, not one batch: the odd sizes come in blocks of dates
                # (Semarang-Demak 76D, 2026-10-16: 65 of one batch's 250 pairs, all 2022-01 to 2023-09, were one row short,
                # 541 x 340 against 541 x 341; the old per-batch rule stopped a run whose whole stack had 8% of them, and the
                # queue then stood idle for four days). A batch that skips most of its pairs still stops.
                skipped = sorted(q for q in chunk if (root / "GEOCml1" / q).is_dir() and not any((root / "GEOCml1" / q).iterdir()))
                for q in skipped:
                    (root / "GEOCml1" / q).rmdir()
                rec["skipped_by_02"] = sorted(set(rec.get("skipped_by_02", [])) | set(skipped))
                write_json(stats_path, stats)
                seen = len(done) + len(chunk)
                if len(skipped) > 0.6 * len(chunk) or len(rec["skipped_by_02"]) > 0.2 * seen:
                    raise SystemExit(f"step 02 skipped {len(skipped)} of {len(chunk)} pairs in batch {i // batch + 1}, "
                                     f"{len(rec['skipped_by_02'])} of {seen} pairs so far: more than the allowed share")
                print(f"[licsbas] step 02 skipped {len(skipped)} pairs of another size in this batch "
                      f"({len(rec['skipped_by_02'])} of {seen} so far)", flush=True)
            with open(logs / f"step{sid}.log", "a") as lf:
                rc = subprocess.run(["nice", "-n", "10"] + c, cwd=root, env=env, stdout=lf,
                                    stderr=subprocess.STDOUT).returncode
            if rc:
                stats["steps"][sid] = {"cmd": " ".join(c), "rc": rc, "finished": utcnow(), "status": "failed"}
                write_json(stats_path, stats)
                raise SystemExit(f"step {sid} failed (rc {rc}) in batch {i // batch + 1}")
        for p in chunk:
            for f in (geoc / p).glob("*.tif"):
                f.unlink()
            for f in (root / "GEOCml1" / p).glob("*.unw*"):
                f.unlink()
            if (root / "GEOCml1GACOS" / p).exists():
                for f in (root / "GEOCml1GACOS" / p).glob("*.png"):
                    f.unlink()
        done |= set(chunk)
        rec["pairs_done"] = sorted(done)
        write_json(stats_path, stats)
    if bdir.exists():
        shutil.rmtree(bdir)
    for sid, c in (("02", cmd02), ("03", cmd03)):
        stats["steps"][sid] = {"cmd": " ".join(c) + f" (in batches of {batch} pairs)", "rc": 0,
                               "seconds": round(time.time() - t0), "finished": utcnow(), "status": "ok"}
    write_json(stats_path, stats)


def main() -> None:
    site, track = sys.argv[1], sys.argv[2]
    config.require_gates()
    config.require_site(site)
    root = config.DATA / "licsbas" / f"{site}_{track}"
    ts = "TS_GEOCml1GACOS"
    logs = root / "logs"
    logs.mkdir(exist_ok=True)
    env = dict(os.environ)
    venv_bin = str(config.ROOT / ".venv" / "bin")
    env["PATH"] = f"{venv_bin}:{LB / 'bin'}:{env['PATH']}"
    env["PYTHONPATH"] = str(LB / "LiCSBAS_lib")
    env.update({"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
                "MPLBACKEND": "Agg", "PYTHONWARNINGS": "ignore"})
    stats_path = root / "run_stats.json"
    stats = json.loads(stats_path.read_text()) if stats_path.exists() else {"site": site, "track": track, "steps": {}}
    stats["licsbas_commit"] = subprocess.run(["git", "-C", str(LB), "rev-parse", "--short=7", "HEAD"],
                                             capture_output=True, text=True).stdout.strip()
    assert stats["licsbas_commit"] == P["commit"], stats["licsbas_commit"]
    steplist = steps(ts)
    st = stats["steps"]
    if not (st.get("02", {}).get("status") == "ok" and st.get("03", {}).get("status") == "ok"):
        run_0203_batched(root, env, logs, stats, stats_path, dict(steplist)["02"], dict(steplist)["03"])
    for sid, cmd in steplist:
        if sid in ("02", "03") or stats["steps"].get(sid, {}).get("status") == "ok":
            continue
        t0 = time.time()
        print(f"[licsbas] {site} {track} step {sid}: {' '.join(cmd)}", flush=True)
        with open(logs / f"step{sid}.log", "w") as lf:
            rc = subprocess.run(["nice", "-n", "10"] + cmd, cwd=root, env=env, stdout=lf, stderr=subprocess.STDOUT).returncode
        stats["steps"][sid] = {"cmd": " ".join(cmd), "rc": rc, "seconds": round(time.time() - t0),
                               "finished": utcnow(), "status": "ok" if rc == 0 else "failed"}
        write_json(stats_path, stats)
        if rc != 0:
            raise SystemExit(f"step {sid} failed (rc {rc}); see {logs / f'step{sid}.log'}")
    # B3 storage: per-pair files go once the stack is inverted and masked; TS dir and geometry stay
    freed = 0
    for sub in ("GEOC", "GEOCml1", "GEOCml1GACOS"):
        base = root / sub
        if not base.exists():
            continue
        for d in base.iterdir():
            if d.is_dir() and len(d.name) == 17 and d.name[8] == "_":
                for f in d.iterdir():
                    freed += f.lstat().st_size
                    f.unlink()
                d.rmdir()
    stats["bytes_freed_after_step15"] = freed
    info = root / ts / "info"
    stats["completed"] = utcnow()
    for fn in ("11bad_ifg.txt", "12bad_ifg.txt", "13used_image.txt", "11ifg_stats.txt"):
        f = info / fn
        if f.exists():
            stats[fn] = sum(1 for ln in f.read_text().splitlines() if ln.strip() and not ln.startswith("#"))
    write_json(stats_path, stats)
    print(f"[licsbas] {site} {track} done", flush=True)


if __name__ == "__main__":
    main()
