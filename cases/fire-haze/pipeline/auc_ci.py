#!/usr/bin/env python3
"""How much of the model's margin over the fire-weather indices is real?

WHY THIS EXISTS. The article's central quantitative claim is that the ignition model beats
the operational index on identical rows — 0.874 AUC against 0.777, a margin of 0.0933 over
the strongest index component. It published that margin with no interval on it, and "what
is the confidence interval on the AUC improvement over the baseline?" is the first thing a
quantitative reader asks. There was no answer anywhere on the site.

TWO INTERVALS, AND THE WIDER ONE IS THE HONEST ONE.

  DeLong, over rows. The standard analytic method for comparing two AUCs measured on the
  same cases. It assumes the rows are independent.

  Cluster bootstrap, over cells. They are not independent. The 400,000 held-out cell-days
  are 1,955 distinct grid cells observed about 204 times each, so a row-level interval
  counts the same place two hundred times over and reports a precision that was never
  there. Resampling CELLS with replacement — whole cells, all their days together — is
  what the design actually supports.

The clustered interval comes out about 1.7x wider than DeLong's, which is the size of the
error that would have been made by ignoring the repetition. The finding survives either
way: the margin is nowhere near zero. That is worth knowing precisely because it means the
correction costs the case nothing, and publishing the narrower number would still have
been wrong.

    python3 auc_ci.py            recompute and rewrite web/src/data/auc_ci.json

Needs numpy and pyarrow. It reads the case's own stored out-of-fold predictions and the
fire-weather grid; it fits nothing and downloads nothing.
"""

from __future__ import annotations

import json
import pathlib
import sys
import time

import numpy as np
import pyarrow.parquet as pq

CASE = pathlib.Path(__file__).resolve().parent.parent
DATA = CASE / "data"
DEST = CASE / "web" / "src" / "data" / "auc_ci.json"
LEAD = 1
B = 600
SEED = 20260905

# cell is negative over this box, so a naive cell*K+day key goes negative and sorts wrongly.
KEY = lambda cell, day: (cell.astype(np.int64) + 4_000_000) * 100_000 + day


def load() -> dict:
    t = pq.read_table(DATA / "risk_oof.parquet",
                      columns=["cell", "day", "y", "p", "lead"])
    m = t.column("lead").to_numpy() == LEAD
    cell = t.column("cell").to_numpy()[m]
    day = t.column("day").to_numpy()[m].astype("datetime64[D]").astype(np.int64)
    k = KEY(cell, day)
    y = t.column("y").to_numpy()[m].astype(np.int8)
    p = t.column("p").to_numpy()[m].astype(np.float64)
    o = np.argsort(k, kind="stable")
    k, y, p, cell = k[o], y[o], p[o], cell[o]
    assert len(np.unique(k)) == len(k), "duplicate cell-day in the out-of-fold rows"

    pf = pq.ParquetFile(DATA / "fwi.parquet")
    ks, bs, fs = [], [], []
    for i in range(pf.metadata.num_row_groups):
        b = pf.read_row_group(i, columns=["cell", "day", "bui", "fwi"])
        ck = KEY(b.column("cell").to_numpy(),
                 b.column("day").to_numpy().astype("datetime64[D]").astype(np.int64))
        pos = np.searchsorted(k, ck)
        pos[pos >= len(k)] = 0
        hit = k[pos] == ck
        if hit.any():
            ks.append(ck[hit])
            bs.append(b.column("bui").to_numpy()[hit])
            fs.append(b.column("fwi").to_numpy()[hit])
    gk = np.concatenate(ks)
    gb = np.concatenate(bs).astype(np.float64)
    gf = np.concatenate(fs).astype(np.float64)
    idx = np.searchsorted(k, gk)
    ok = np.isfinite(gb) & np.isfinite(gf)
    return {"y": y[idx][ok], "p": p[idx][ok], "bui": gb[ok], "fwi": gf[ok],
            "cell": cell[idx][ok], "joined": int(ok.sum()), "oof": int(m.sum())}


def _midrank(s: np.ndarray) -> np.ndarray:
    """Tie-aware ranks, vectorised. A Python loop here cost seconds per call."""
    J = np.argsort(s, kind="stable")
    Z = s[J]
    n = Z.size
    new = np.empty(n, bool)
    new[0] = True
    np.not_equal(Z[1:], Z[:-1], out=new[1:])
    grp = np.cumsum(new) - 1
    first = np.flatnonzero(new)
    last = np.append(first[1:], n) - 1
    r = np.empty(n)
    r[J] = ((first + last) * 0.5 + 1.0)[grp]
    return r


def auc(y: np.ndarray, s: np.ndarray) -> float:
    r = _midrank(s)
    n1 = int(y.sum())
    n0 = s.size - n1
    if not n1 or not n0:
        return float("nan")
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def delong(y: np.ndarray, scores: list[np.ndarray]):
    """AUCs and the DeLong covariance for predictors scored on the same rows."""
    pos = y == 1
    m, n = int(pos.sum()), int((~pos).sum())
    k = len(scores)
    tx = np.empty((k, m)); ty = np.empty((k, n)); tz = np.empty((k, m + n))
    for r, s in enumerate(scores):
        sp, sn = s[pos], s[~pos]
        tx[r] = _midrank(sp); ty[r] = _midrank(sn)
        tz[r] = _midrank(np.concatenate([sp, sn]))
    aucs = (tz[:, :m].sum(axis=1) - m * (m + 1) / 2) / (m * n)
    v01 = (tz[:, :m] - tx) / n
    v10 = 1 - (tz[:, m:] - ty) / m
    return aucs, np.cov(v01) / m + np.cov(v10) / n


def main() -> int:
    t0 = time.time()
    d = load()
    y, p, bui, fwi, cell = d["y"], d["p"], d["bui"], d["fwi"], d["cell"]
    names = ["model", "bui", "fwi"]
    aucs, S = delong(y, [p, bui, fwi])

    u, inv = np.unique(cell, return_inverse=True)
    order = np.argsort(inv, kind="stable")
    starts = np.searchsorted(inv[order], np.arange(len(u)))
    rows_by_cell = [order[s:e] for s, e in zip(starts, np.append(starts[1:], len(order)))]

    rng = np.random.default_rng(SEED)
    boot = {"bui": np.empty(B), "fwi": np.empty(B)}
    for b in range(B):
        idx = np.concatenate([rows_by_cell[i] for i in rng.integers(0, len(u), len(u))])
        yy = y[idx]
        am = auc(yy, p[idx])
        boot["bui"][b] = am - auc(yy, bui[idx])
        boot["fwi"][b] = am - auc(yy, fwi[idx])

    out = {
        "generated": time.strftime("%Y-%m-%d"),
        "lead_days": LEAD,
        "rows": int(d["joined"]),
        "cells": int(len(u)),
        "rows_per_cell_median": int(np.median([len(r) for r in rows_by_cell])),
        "positives": int(y.sum()),
        "base_rate": round(float(y.mean()), 4),
        "bootstrap_draws": B,
        "auc": {n: round(float(a), 4) for n, a in zip(names, aucs)},
        "margin": {},
    }
    for i, nm in ((1, "bui"), (2, "fwi")):
        diff = float(aucs[0] - aucs[i])
        se = float(np.sqrt(S[0, 0] + S[i, i] - 2 * S[0, i]))
        lo, hi = np.percentile(boot[nm], [2.5, 97.5])
        out["margin"][nm] = {
            "delta": round(diff, 4),
            "ci95": [round(float(lo), 4), round(float(hi), 4)],          # the honest one
            "ci95_rows_delong": [round(diff - 1.96 * se, 4), round(diff + 1.96 * se, 4)],
            "widening": round(float((hi - lo) / (2 * 1.96 * se)), 2),
        }
    DEST.write_text(json.dumps(out, indent=1) + "\n")
    print(f"  {out['rows']:,} rows · {out['cells']:,} cells · {out['positives']:,} positives")
    for nm in ("bui", "fwi"):
        m_ = out["margin"][nm]
        print(f"  model - {nm.upper():3} {m_['delta']:+.4f}  95% CI {m_['ci95']}  "
              f"({m_['widening']}x DeLong)")
    print(f"  wrote {DEST.relative_to(CASE)} in {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
