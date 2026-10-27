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

RUNNING IT ON A GPU
-------------------
The first run answered none of its gates, so this one is instrumented to answer all six
before it exits: per-lead AUCs, the two anchor seasons scored rather than merely
withheld, and the Fire Weather Index rows selected by a (cell, day) join. Check the
scoring on any machine first - it needs neither a GPU nor the raster:

    uv run --no-project --with numpy python pipeline/dl/test_scoring.py

Then, on the GPU box:

    uv sync                                  # torch with CUDA, about 6 GB of wheels
    python pipeline/dl/raster.py             # builds data/raster/*.npz from the panel
    python pipeline/dl/run.py                # 24 fits, then scores every gate
    python pipeline/export_web.py            # carries the record into web/src/data

Cost and shape of the last run, as measured: 24 fits at 3.9 s/epoch over 60 epochs is
about 1.6 hours on a Tesla T4 (g4dn.xlarge), peak RSS 4.2 GB, and the anchor inference
this version adds is a few seconds a fold.

Two traps, both of which have already cost a day. FH_LIMIT_FITS=n fits only n folds for
timing and writes the same files with status "timing probe only" - back up
web/src/data/dl_gates.json first, because the run loads that file and writes it back,
registration timestamp included. And fwi.parquet must be present or G-F3 reports "not
measured" rather than being scored on the wrong rows; data/ is gitignored, so neither
the raster nor that table survives a clone.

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



def cell_map() -> np.ndarray:
    """flat grid position -> cell id, and -1 where the grid holds no cell.

    The raster is a grid and the Fire Weather Index table is keyed by the panel's own
    encoded cell id, which is not an index: it runs -3,596,020 to 2,404,076. So the join
    needs this translation, built once from the same static table raster.py uses.
    """
    import raster as _r
    cell_sorted, flat_sorted, _land = _r.grid_index()
    out = np.full(_r.ROWS * _r.COLS, -1, dtype=np.int64)
    out[flat_sorted] = cell_sorted
    return out


def load_fwi():
    """(cell, day) pairs where the Fire Weather Index is defined, as a lookup set.

    Returns None when the table is absent — G-F3 is then reported unmeasured rather
    than silently scored on the wrong rows, which is the failure this whole exercise
    exists to stop repeating.
    """
    f = ROOT / "data" / "fwi.parquet"
    if not f.is_file():
        print("  fwi.parquet absent — G-F3 cannot be scored")
        return None
    import pyarrow.parquet as pq
    t = pq.read_table(f, columns=["cell", "day"])
    cell = np.asarray(t.column("cell").to_numpy(), dtype=np.int64)
    day = np.asarray(t.column("day").to_numpy(), dtype=np.int64)
    # One sorted key per row: the pair packed into a single integer, so membership is a
    # binary search rather than a Python set of four million tuples.
    key = np.sort((cell.astype(np.int64) << 20) + (day & 0xFFFFF))
    print(f"  fwi.parquet: {len(key):,} rows where the index is defined")
    return key


def fwi_subset(day: np.ndarray, flat: np.ndarray, cmap: np.ndarray,
               fwi_key: np.ndarray):
    """Boolean mask over scored predictions: is this cell-day one the FWI covers?"""
    cell = cmap[flat]
    ok = cell >= -10 ** 12
    key = (cell.astype(np.int64) << 20) + (day & 0xFFFFF)
    ix = np.searchsorted(fwi_key, key)
    ix = np.clip(ix, 0, len(fwi_key) - 1)
    return ok & (fwi_key[ix] == key)


def fit_one(data: dict, folds: np.ndarray, test_year: int, held_fold: int,
            kernel: int, dev, cfg: dict) -> tuple[dict, dict, dict]:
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

    # PER LEAD, NOT POOLED. The first run flattened p across its lead axis and scored
    # one AUC over days 1, 3 and 7 together — which answered none of the gates, because
    # every one of them asks about a particular horizon. G-F1 is lead 1, G-F2 is the
    # difference between lead 1 and lead 7, G-F6 compares folds against a lead-1
    # baseline. One number for three questions is no number at all.
    #
    # The day and cell of every kept prediction travel with it, because G-F3 has to be
    # scored on the rows where the Fire Weather Index is defined, and that join is on
    # (cell, day) against a table this model never sees.
    D = p.shape[0]
    day_key = np.asarray(te["days"], dtype=np.int64)
    rr, cc = np.nonzero(score_mask)                     # positions in this fold
    flat_pos = (rr.astype(np.int64) * land.shape[1] + cc.astype(np.int64))
    scored = {}
    for li in range(p.shape[1]):
        m = score_mask[None, :, :] & (te["y"][:, li] >= 0)      # (D, H, W)
        di, ri, ci = np.nonzero(m)
        scored[li] = {
            "p": p[:, li][m].astype(np.float32),
            "y": te["y"][:, li][m].astype(np.int8),
            "day": day_key[di],
            "flat": ri.astype(np.int64) * land.shape[1] + ci.astype(np.int64),
        }

    # THE ANCHORS, SCORED RATHER THAN MERELY WITHHELD. 2015 and 2019 were kept out of
    # every training set from the first run and then never predicted on, so the two
    # seasons this instrument exists for went unmeasured. This model has not seen them
    # in training or in calibration, so its held-out blocks are a fair test.
    anchors = {}
    for ay in ANCHORS:
        if ay not in years:
            continue
        av = years[ay]
        ap = []
        with torch.no_grad():
            for i in range(0, len(av["y"]), 32):
                idx = np.arange(i, min(i + 32, len(av["y"])))
                xb, _ = batch_to(idx, av["x"], av["y"])
                ap.append(torch.sigmoid(model(xb)).float().cpu().numpy())
        ap = np.concatenate(ap, axis=0)
        am = score_mask[None, :, :] & (av["y"][:, 0] >= 0)      # lead 1, as the baseline
        anchors[ay] = {"p": ap[:, 0][am].astype(np.float32),
                       "y": av["y"][:, 0][am].astype(np.int8)}
        del ap

    del xs, ys
    return scored, anchors, {
        "train_years": train_years, "calib_dropped": calib,
        "epoch_seconds": round(took / cfg["epochs"], 2), "loss": round(tot / n, 5),
        "rss_gb": round(rss_gb(), 2), "n_scored": int(len(scored[0]["y"])),
        "positions": int(len(flat_pos)),
    }



def score_gates(reg: dict, results: dict) -> dict:
    """Turn the run into a verdict on every registered gate.

    WHY THIS IS CODE AND NOT A JUDGEMENT MADE LATER. The first run finished, wrote its
    numbers and left all six gates unscored for a day, which is the same as not having
    registered them: a threshold nobody applies is a note, not a commitment. So the run
    now applies its own thresholds before it exits, and records "not measured" where the
    measurement genuinely is not there rather than guessing in either direction.
    """
    full = results.get("full", {})
    abl = results.get("ablation", {})
    fl = full.get("by_lead", {})
    base = reg["baseline"]["spatially_blocked_auc"]
    out = []
    for g in reg["gates"]:
        gid, thr = g["id"], g["threshold"]
        status, outcome, ok = "not measured", "", None

        if gid == "G-F1":
            if "1" in fl:
                got = fl["1"]["pooled_auc"]
                want = thr["auc_at_lead1_above"]
                ok = got > want
                status = "pass" if ok else "fail"
                outcome = (f"pooled AUC at lead 1 was {got} against a threshold of "
                           f"{want} (the tabular model on the same blocking)")
            else:
                outcome = "no lead-1 AUC was produced by this run"

        elif gid == "G-F2":
            if "1" in fl and "7" in fl:
                g1 = fl["1"]["pooled_auc"] - thr["baseline_lead1"]
                g7 = fl["7"]["pooled_auc"] - thr["baseline_lead7"]
                ok = g7 > g1
                status = "pass" if ok else "fail"
                outcome = (f"gain over the tabular model was {g1:+.6f} at lead 1 and "
                           f"{g7:+.6f} at lead 7; the gate asked for the lead-7 gain to "
                           f"be the larger, and it is {'larger' if ok else 'not'}")
            else:
                outcome = "lead 1 and lead 7 were not both scored"

        elif gid == "G-F3":
            row = fl.get("1", {}).get("fwi_rows")
            if row:
                ok = row["auc"] > thr["auc_above"]
                status = "pass" if ok else "fail"
                outcome = (f"AUC {row['auc']} on the {row['n']:,} lead-1 rows where the "
                           f"Fire Weather Index is defined, against the index's "
                           f"{thr['auc_above']}")
            else:
                outcome = "the FWI-defined rows were not scored (fwi.parquet absent)"

        elif gid == "G-F4":
            anc = full.get("anchors", {})
            want = thr["anchor_auc_at_least"]
            have = {y: anc[y]["auc"] for y in want if y in anc}
            if len(have) == len(want):
                ok = all(have[y] >= want[y] for y in want)
                status = "pass" if ok else "fail"
                outcome = ("on the held-out catastrophic seasons: "
                           + ", ".join(f"{y} {have[y]} against {want[y]}" for y in want))
            else:
                missing = [y for y in want if y not in have]
                outcome = f"anchor season(s) {', '.join(missing)} were not scored"

        elif gid == "G-F5":
            a1 = fl.get("1", {}).get("pooled_auc")
            b1 = abl.get("by_lead", {}).get("1", {}).get("pooled_auc")
            if a1 is not None and b1 is not None:
                margin = a1 - b1
                want = thr["full_model_auc_exceeds_1x1_ablation_by"]
                ok = margin >= want
                status = "pass" if ok else "fail"
                outcome = (f"3x3 scored {a1} against the 1x1 ablation's {b1}, a margin "
                           f"of {margin:+.6f} where the gate asked for at least +{want}")
            else:
                outcome = "the ablation was not scored at lead 1"

        elif gid == "G-F6":
            pf = fl.get("1", {}).get("per_fold", {})
            if pf:
                want_auc = base["1"]
                better = [f for f, v in pf.items() if v["auc"] > want_auc]
                ok = len(better) >= thr["spatial_folds_improving_at_least"]
                status = "pass" if ok else "fail"
                detail = ", ".join(f"fold {f} {v['auc']}"
                                   for f, v in sorted(pf.items()))
                outcome = (f"{len(better)} of {len(pf)} spatial folds beat the "
                           f"tabular model's {want_auc} at lead 1 ({detail}); "
                           f"the gate asked for "
                           f"{thr['spatial_folds_improving_at_least']} of "
                           f"{thr['of_folds']}")
            else:
                outcome = "no per-fold lead-1 AUCs were produced"

        g["status"] = status
        g["pass"] = ok
        g["outcome"] = outcome
        out.append(g)
    reg["gates"] = out
    reg["scored"] = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    hard_failed = [g["id"] for g in out if g.get("hard") and g["status"] == "fail"]
    unmeasured = [g["id"] for g in out if g["status"] == "not measured"]
    reg["verdict"] = (
        f"{sum(1 for g in out if g['status'] == 'pass')} passed, "
        f"{sum(1 for g in out if g['status'] == 'fail')} failed, "
        f"{len(unmeasured)} not measured"
        + (f". Hard gates failed: {', '.join(hard_failed)}." if hard_failed else ".")
        + (f" Unmeasured: {', '.join(unmeasured)}." if unmeasured else ""))
    return reg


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
    cell_of_flat = cell_map()
    fwi_rows = load_fwi()
    for tag, kernel in (("full", 3), ("ablation", 1)):
        oof = {f: {li: {"p": [], "y": [], "day": [], "flat": []}
                   for li in range(N_LEADS)} for f in range(N_FOLDS)}
        anc = {ay: {"p": [], "y": []} for ay in ANCHORS}
        for ty in seasons:
            for hf in range(N_FOLDS):
                if LIMIT_FITS and fits >= LIMIT_FITS:
                    break
                scored, anchors, meta = fit_one(data, folds, ty, hf, kernel, dev, cfg)
                for li, got in scored.items():
                    for k in ("p", "y", "day", "flat"):
                        oof[hf][li][k].append(got[k])
                for ay, got in anchors.items():
                    anc[ay]["p"].append(got["p"])
                    anc[ay]["y"].append(got["y"])
                fits += 1
                print(f"  {tag:9} season {ty} fold {hf}  n {meta['n_scored']:,}  "
                      f"{meta['epoch_seconds']:.2f}s/epoch  loss {meta['loss']:.4f}  "
                      f"rss {meta['rss_gb']:.1f} GB", flush=True)

        by_lead = {}
        for li, lead in enumerate(LEADS):
            per_fold, allp, ally, allday, allflat = {}, [], [], [], []
            for f in range(N_FOLDS):
                if not oof[f][li]["p"]:
                    continue
                pp = np.concatenate(oof[f][li]["p"])
                yy = np.concatenate(oof[f][li]["y"])
                per_fold[f] = {"n": int(len(yy)), "auc": round(auc(yy, pp), 6)}
                allp.append(pp); ally.append(yy)
                allday.append(np.concatenate(oof[f][li]["day"]))
                allflat.append(np.concatenate(oof[f][li]["flat"]))
            if not allp:
                continue
            pp = np.concatenate(allp); yy = np.concatenate(ally)
            entry = {"pooled_auc": round(auc(yy, pp), 6), "per_fold": per_fold,
                     "n": int(len(yy))}
            # G-F3 is scored where the operational index is defined, and nowhere else.
            if lead == 1 and fwi_rows is not None:
                dd = np.concatenate(allday); ff = np.concatenate(allflat)
                sub = fwi_subset(dd, ff, cell_of_flat, fwi_rows)
                if sub is not None and sub.sum() > 1000:
                    entry["fwi_rows"] = {
                        "n": int(sub.sum()),
                        "auc": round(auc(yy[sub], pp[sub]), 6),
                    }
            by_lead[str(lead)] = entry
            print(f"  {tag} lead {lead}: pooled AUC {entry['pooled_auc']}"
                  + (f"  ·  on FWI rows {entry['fwi_rows']['auc']} "
                     f"(n {entry['fwi_rows']['n']:,})" if "fwi_rows" in entry else ""),
                  flush=True)

        anchor_auc = {}
        for ay, got in anc.items():
            if not got["p"]:
                continue
            pp = np.concatenate(got["p"]); yy = np.concatenate(got["y"])
            if yy.sum() == 0 or yy.sum() == len(yy):
                continue
            anchor_auc[str(ay)] = {"n": int(len(yy)), "auc": round(auc(yy, pp), 6)}
            print(f"  {tag} anchor {ay}: AUC {anchor_auc[str(ay)]['auc']} "
                  f"(n {len(yy):,}, never trained on)", flush=True)

        results[tag] = {"by_lead": by_lead, "anchors": anchor_auc}
        # Kept so the earlier run's headline stays comparable with the new one.
        if "1" in by_lead:
            results[tag]["pooled_auc_lead1"] = by_lead["1"]["pooled_auc"]
        print("", flush=True)

    reg = score_gates(reg, results)
    for g in reg["gates"]:
        print(f"  {g['id']}  {g['status']:12}  {g['outcome'][:88]}")
    print(f"\n  {reg['verdict']}\n")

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
