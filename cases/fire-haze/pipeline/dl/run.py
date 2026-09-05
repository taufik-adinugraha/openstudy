"""Train the spatial model under the baseline's own blocking, and score the gates.

THE BLOCKING IS COPIED, NOT REINVENTED
--------------------------------------
review.py blocks by space AND season: for each test season in 2016/2017/2018 and each
of 4 spatial folds, it trains on the other seasons with the held-out 2-degree blocks
removed, then scores only the held-out blocks of the held-out season. The block map is
reproduced bit-for-bit — floor(lat/2)*1000 + floor(lon/2), unique keys permuted under
seed 2026, modulo 4 — so the deep model is judged on exactly the partition the 0.8700
was computed on. Anchors 2015 and 2019 never appear in any training set.

That is 12 fits per model and 24 with the ablation. Matching it matters: training on
whole seasons without removing blocks would give this model easier training than the
baseline had and make the comparison worthless.

WHAT IS BEING COMPARED
----------------------
    baseline      LightGBM, per-cell features, 4,748,695 cell-days
    full model    dilated 3x3 CNN over the domain, 2,429 day-samples
    ablation      the same CNN with 1x1 kernels — same depth, same widths, same
                  schedule, same 2,429 samples, no field of view

The baseline-vs-model comparison carries a sample-count asymmetry of 1,955x, declared
in the registration. The model-vs-ablation comparison does not: it isolates the
neighbourhood at matched everything, which is why G-F5 is the gate that can actually
attribute a difference to spatial context.
"""

from __future__ import annotations

import datetime as _dt
import json
import os
import pathlib
import sys
import time

import numpy as np
import torch

sys.path.insert(0, str(pathlib.Path(__file__).parent))

from net import N_LEADS, SpatialFireNet, device, masked_bce  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
RASTER = ROOT / "data" / "dl_raster"
GATES = ROOT / "data" / "dl_gates.json"
OUT = ROOT / "data" / "dl_results.json"

BLOCK_DEG, N_FOLDS, SEED = 2.0, 4, 2026
ANCHORS = (2015, 2019)
LEADS = (1, 3, 7)
EPOCHS = int(os.environ.get("FH_EPOCHS", "60"))
BATCH = int(os.environ.get("FH_BATCH", "16"))
LR = float(os.environ.get("FH_LR", "2e-3"))
LIMIT_FITS = int(os.environ.get("FH_LIMIT_FITS", "0"))     # >0 for a timing probe
# The whole raster is 1.5 GB. The web VM has 1.3 GB and serves the live site, so a
# shape test there loads a subset: FH_YEARS=2016,2017
ONLY_YEARS = [int(y) for y in os.environ.get("FH_YEARS", "").split(",") if y.strip()]


def rss_gb() -> float:
    import resource
    m = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return m / (1 << 30) if sys.platform == "darwin" else m / (1 << 20)


def host_profile(dev) -> dict:
    """What this actually trained on, measured rather than remembered.

    Ported from rice-security/pipeline/dl/run.py, which grew it for the same reason: the
    record used to say only device: "cuda", which is equally true of a laptop eGPU and a
    DGX. That left /stack carrying the instance type as a figure typed from memory, on the
    one page that promises it never does that — and ops/state/TRAINING_HOST.json is still
    labelled "declared" precisely because no fire-haze run has ever measured it.

    IMDS v2 token first, v1 fallback, one-second timeouts, None off EC2 rather than a hang.
    FH_INSTANCE_TYPE overrides for a box with no metadata service — a rented GPU that is
    not EC2 will need it.
    """
    prof: dict = {"device": str(dev), "vcpu": os.cpu_count()}
    try:
        if torch.cuda.is_available():
            prof["gpu_name"] = torch.cuda.get_device_name(0)
            prof["gpu_vram_gb"] = round(
                torch.cuda.get_device_properties(0).total_memory / (1 << 30), 1)
        prof["torch"] = torch.__version__
    except Exception:
        pass
    try:
        with open("/proc/meminfo") as fh:
            for line in fh:
                if line.startswith("MemTotal:"):
                    prof["ram_gb"] = round(int(line.split()[1]) / (1 << 20), 1)
                    break
    except OSError:
        pass
    it = os.environ.get("FH_INSTANCE_TYPE")
    if not it:
        import urllib.request as u
        try:
            req = u.Request("http://169.254.169.254/latest/api/token", method="PUT",
                            headers={"X-aws-ec2-metadata-token-ttl-seconds": "60"})
            tok = u.urlopen(req, timeout=1).read().decode()
            req = u.Request("http://169.254.169.254/latest/meta-data/instance-type",
                            headers={"X-aws-ec2-metadata-token": tok})
            it = u.urlopen(req, timeout=1).read().decode()
        except Exception:
            try:
                it = u.urlopen("http://169.254.169.254/latest/meta-data/instance-type",
                               timeout=1).read().decode()
            except Exception:
                it = None
    prof["instance_type"] = it
    return prof


def load() -> dict:
    man = json.loads((RASTER / "manifest.json").read_text())
    years = {}
    for row in man["years"]:
        if ONLY_YEARS and int(row["year"]) not in ONLY_YEARS:
            continue
        z = np.load(RASTER / f"{row['year']}.npz")
        years[int(row["year"])] = {"x": z["x"], "y": z["y"], "days": z["days"]}
        land = z["land"]
    return {"man": man, "years": years, "land": land}


def block_folds(land: np.ndarray, man: dict) -> np.ndarray:
    """The baseline's block map, reproduced exactly. Returns (H, W) fold ids, -1 off land."""
    rows, cols = man["grid"]["rows"], man["grid"]["cols"]
    lat0, lon0, deg = man["grid"]["lat"][1], man["grid"]["lon"][0], man["grid"]["deg"]
    rr, cc = np.meshgrid(np.arange(rows), np.arange(cols), indexing="ij")
    lat = lat0 - rr * deg
    lon = lon0 + cc * deg
    key = (np.floor(lat / BLOCK_DEG).astype(int) * 1000
           + np.floor(lon / BLOCK_DEG).astype(int))
    uniq = np.unique(key[land])
    rng = np.random.default_rng(SEED)
    assign = rng.permutation(len(uniq)) % N_FOLDS
    lut = dict(zip(uniq.tolist(), assign.tolist()))
    out = np.full((rows, cols), -1, dtype=np.int8)
    for k, v in lut.items():
        out[(key == k) & land] = v
    return out, len(uniq)


def auc(y: np.ndarray, p: np.ndarray) -> float:
    """Rank AUC without sklearn: mean rank of positives, ties averaged."""
    if y.size == 0 or y.min() == y.max():
        return float("nan")
    order = np.argsort(p, kind="mergesort")
    ranks = np.empty(len(p), dtype=np.float64)
    ranks[order] = np.arange(1, len(p) + 1)
    # average ranks within ties
    sp = p[order]
    i = 0
    while i < len(sp):
        j = i
        while j + 1 < len(sp) and sp[j + 1] == sp[i]:
            j += 1
        if j > i:
            ranks[order[i:j + 1]] = (i + j + 2) / 2.0
        i = j + 1
    n1 = float(y.sum())
    n0 = float(len(y) - n1)
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def fit_one(data: dict, folds: np.ndarray, test_year: int, held_fold: int,
            kernel: int, dev, cfg: dict) -> tuple[np.ndarray, np.ndarray, dict]:
    """Train excluding test_year and held_fold; predict test_year on held_fold only."""
    years = data["years"]
    land = data["land"]
    pool = [y for y in sorted(years) if y not in ANCHORS and y != test_year]
    calib = pool[-1]
    train_years = [y for y in pool if y != calib]

    train_mask = torch.from_numpy((folds != held_fold) & land)
    score_mask = (folds == held_fold) & land

    xs = np.concatenate([years[y]["x"] for y in train_years], axis=0)
    ys = np.concatenate([years[y]["y"] for y in train_years], axis=0)

    # Normalisation from the training years only, accumulated in chunks. Materialising
    # the whole float32 land-only view cost 445 MB for three years, which does not fit
    # the web VM at all and is wasted on the GPU box.
    lm = land.reshape(-1)
    C = xs.shape[1]
    n_norm = 0
    s1 = np.zeros(C, dtype=np.float64)
    s2 = np.zeros(C, dtype=np.float64)
    for i in range(0, xs.shape[0], 64):
        blk = xs[i:i + 64].reshape(-1, C, lm.size)[:, :, lm].astype(np.float32)
        s1 += blk.sum(axis=(0, 2))
        s2 += (blk.astype(np.float64) ** 2).sum(axis=(0, 2))
        n_norm += blk.shape[0] * blk.shape[2]
        del blk
    mean = (s1 / n_norm).astype(np.float32)
    std = (np.sqrt(np.maximum(s2 / n_norm - (s1 / n_norm) ** 2, 0))
           + 1e-6).astype(np.float32)

    landch = land.astype(np.float32)[None, None, :, :]
    pos = float((ys[:, 0][land[None, :, :].repeat(ys.shape[0], 0)] == 1).mean())
    pos_weight = torch.tensor(min((1 - pos) / max(pos, 1e-6), 20.0), device=dev)

    model = SpatialFireNet(in_ch=xs.shape[1] + 1, kernel=kernel).to(dev)
    opt = torch.optim.AdamW(model.parameters(), lr=cfg["lr"], weight_decay=1e-4)
    steps = int(np.ceil(len(ys) / cfg["batch"])) * cfg["epochs"]
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=cfg["lr"], total_steps=steps)
    rng = np.random.default_rng(SEED)

    def batch_to(idx, src_x, src_y):
        xb = (src_x[idx].astype(np.float32) - mean[None, :, None, None]) / std[None, :, None, None]
        xb = np.concatenate([xb, np.repeat(landch, len(idx), axis=0)], axis=1)
        return (torch.from_numpy(xb).to(dev),
                torch.from_numpy(src_y[idx].astype(np.int64)).to(dev))

    t0 = time.time()
    tm = train_mask.to(dev)
    for ep in range(cfg["epochs"]):
        model.train()
        perm = rng.permutation(len(ys))
        tot = n = 0
        for i in range(0, len(perm), cfg["batch"]):
            b = perm[i:i + cfg["batch"]]
            xb, yb = batch_to(b, xs, ys)
            opt.zero_grad(set_to_none=True)
            loss = masked_bce(model(xb), yb, tm.unsqueeze(0).expand(len(b), -1, -1),
                              pos_weight)
            loss.backward()
            opt.step()
            sched.step()
            tot += float(loss.detach()) * len(b)
            n += len(b)
    took = time.time() - t0

    te = years[test_year]
    model.eval()
    preds = []
    with torch.no_grad():
        for i in range(0, len(te["y"]), 32):
            idx = np.arange(i, min(i + 32, len(te["y"])))
            xb, _ = batch_to(idx, te["x"], te["y"])
            preds.append(torch.sigmoid(model(xb)).float().cpu().numpy())
    p = np.concatenate(preds, axis=0)                      # (D, 3, H, W)

    sm = score_mask[None, None, :, :]
    keep = np.broadcast_to(sm, p.shape) & (te["y"] >= 0)
    del xs, ys
    return p[keep].reshape(-1), te["y"][keep].reshape(-1).astype(np.int8), {
        "train_years": train_years, "calib_dropped": calib,
        "epoch_seconds": round(took / cfg["epochs"], 2), "loss": round(tot / n, 5),
        "rss_gb": round(rss_gb(), 2),
    }


def main() -> int:
    reg = json.loads(GATES.read_text())
    thr = {g["id"]: g["threshold"] for g in reg["gates"]}
    base = reg["baseline"]["spatially_blocked_auc"]
    dev = device()
    cfg = {"epochs": EPOCHS, "batch": BATCH, "lr": LR}
    print(f"  device {dev} · epochs {EPOCHS} · batch {BATCH} · lr {LR}")

    data = load()
    folds, n_blocks = block_folds(data["land"], data["man"])
    per_fold_cells = {int(f): int(((folds == f)).sum()) for f in range(N_FOLDS)}
    print(f"  {n_blocks} blocks of {BLOCK_DEG} deg -> {N_FOLDS} folds; "
          f"cells per fold {per_fold_cells}")
    print(f"  baseline (blocked): " + "  ".join(f"lead {k} {v}" for k, v in base.items()))
    print(f"  loaded raster: rss {rss_gb():.2f} GB\n")

    seasons = [y for y in sorted(data["years"]) if y not in ANCHORS][1:-1]
    print(f"  seasons {seasons}  ·  anchors {list(ANCHORS)} never trained on\n")

    results = {"full": {}, "ablation": {}}
    fits = 0
    for tag, kernel in (("full", 3), ("ablation", 1)):
        oof = {f: {"p": [], "y": []} for f in range(N_FOLDS)}
        for ty in seasons:
            for hf in range(N_FOLDS):
                if LIMIT_FITS and fits >= LIMIT_FITS:
                    break
                p, y, meta = fit_one(data, folds, ty, hf, kernel, dev, cfg)
                oof[hf]["p"].append(p)
                oof[hf]["y"].append(y)
                fits += 1
                print(f"  {tag:9} season {ty} fold {hf}  n {len(y):,}  "
                      f"{meta['epoch_seconds']:.2f}s/epoch  loss {meta['loss']:.4f}  "
                      f"rss {meta['rss_gb']:.1f} GB", flush=True)
        per_fold = {}
        allp, ally = [], []
        for f in range(N_FOLDS):
            if not oof[f]["p"]:
                continue
            pp = np.concatenate(oof[f]["p"]); yy = np.concatenate(oof[f]["y"])
            per_fold[f] = {"n": int(len(yy)), "auc": round(auc(yy, pp), 6)}
            allp.append(pp); ally.append(yy)
        if allp:
            pp = np.concatenate(allp); yy = np.concatenate(ally)
            results[tag] = {"pooled_auc": round(auc(yy, pp), 6), "per_fold": per_fold,
                            "n": int(len(yy))}
            print(f"  {tag}: pooled AUC {results[tag]['pooled_auc']}\n", flush=True)

    reg["status"] = "run" if not LIMIT_FITS else "timing probe only"
    reg["ran"] = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    OUT.write_text(json.dumps({
        # STATUS IN THE RESULTS FILE, NOT ONLY IN THE GATES FILE. A timing probe
        # (FH_LIMIT_FITS>0) fits a couple of folds and writes here like any other run, so
        # without this the probe leaves behind a dl_results.json that reads exactly like
        # the real thing — on a case whose whole record is that it has never run. Anything
        # downstream can now refuse a file that says "timing probe only".
        "case": "fire-haze", "ran": reg["ran"], "status": reg["status"],
        "device": str(dev), "host": host_profile(dev),
        "epochs": EPOCHS, "batch": BATCH, "lr": LR,
        "params": sum(p.numel() for p in SpatialFireNet(in_ch=53).parameters()),
        "receptive_field_cells": SpatialFireNet(in_ch=53).receptive_field(),
        "blocks": n_blocks, "cells_per_fold": per_fold_cells, "seasons": seasons,
        "results": results, "baseline": reg["baseline"],
        "peak_rss_gb": round(rss_gb(), 2),
    }, indent=1))
    GATES.write_text(json.dumps(reg, indent=1))
    print(f"  wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
