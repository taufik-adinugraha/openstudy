#!/usr/bin/env python3
"""Prove the scoring answers all six gates, without a GPU and without the raster.

WHY THIS EXISTS. The first run trained 24 models on a rented T4, wrote its numbers, and
answered none of the six questions it had registered — the leads were pooled into one
AUC, the anchors were withheld and never predicted on, and the Fire Weather Index rows
were never selected. None of that needed a GPU to discover: it is arithmetic over arrays,
and arithmetic can be checked on a laptop in a second.

So this feeds synthetic arrays of the right SHAPE through the real functions and asserts
that every gate comes back scored, that a deliberately-broken input comes back "not
measured" rather than quietly failed, and that the Fire Weather Index join selects the
rows it should. It is not a test of the model. It is a test that the run can report.

    python3 test_scoring.py
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

# run.py imports torch at module scope for the training half; the scoring half does not
# need it. Stub it so this stays a laptop test.
# run.py and net.py import torch at module scope for the training half; the scoring half
# does not touch it. A stub keeps this a laptop test — registered as a PACKAGE, because
# net.py does `import torch.nn as nn` and a plain module cannot satisfy that.
if "torch" not in sys.modules:
    import types

    torch = types.ModuleType("torch")
    torch.__path__ = []                      # makes it a package for import machinery
    torch.device = lambda *a, **k: "cpu"
    torch.from_numpy = lambda x: x
    torch.tensor = lambda *a, **k: None
    torch.sigmoid = lambda x: x
    torch.no_grad = lambda: __import__("contextlib").nullcontext()
    torch.cuda = types.SimpleNamespace(is_available=lambda: False)
    torch.backends = types.SimpleNamespace(
        mps=types.SimpleNamespace(is_available=lambda: False))

    nn = types.ModuleType("torch.nn")
    nn.Module = type("Module", (object,), {"__init__": lambda self: None})
    for name in ("Conv2d", "Sequential", "BatchNorm2d", "GELU", "Identity",
                 "ReLU", "Dropout2d"):
        setattr(nn, name, lambda *a, **k: None)
    fn = types.ModuleType("torch.nn.functional")
    fn.binary_cross_entropy_with_logits = lambda *a, **k: None
    nn.functional = fn

    optim = types.ModuleType("torch.optim")
    optim.AdamW = lambda *a, **k: None
    sched = types.ModuleType("torch.optim.lr_scheduler")
    sched.OneCycleLR = lambda *a, **k: None
    optim.lr_scheduler = sched

    torch.nn = nn
    torch.optim = optim
    sys.modules.update({"torch": torch, "torch.nn": nn,
                        "torch.nn.functional": fn, "torch.optim": optim,
                        "torch.optim.lr_scheduler": sched})

import run as R  # noqa: E402

FAIL = 0


def check(name: str, got, want) -> None:
    global FAIL
    ok = got == want
    FAIL += 0 if ok else 1
    print(f"  {'ok  ' if ok else 'FAIL'} {name}")
    if not ok:
        print(f"        got  {got!r}\n        want {want!r}")


def registration() -> dict:
    """The real registration, so the thresholds under test are the registered ones.

    Prefers the tracked copy under web/src/data: data/ is gitignored, so on a fresh
    clone or the demo server it is simply absent — and a test that skips itself when
    it cannot find its input is how a suite comes to prove nothing.
    """
    case = (HERE / ".." / "..").resolve()
    for rel in ("web/src/data/dl_gates.json", "data/dl_gates.json"):
        f = case / rel
        if f.is_file():
            return json.loads(f.read_text())
    raise SystemExit("dl_gates.json not found in web/src/data or data")


def synthetic(full_lead1, full_lead7, abl_lead1, per_fold, anchors, fwi=None) -> dict:
    def lead(auc_v, pf=None):
        e = {"pooled_auc": auc_v, "n": 100000,
             "per_fold": pf or {i: {"n": 25000, "auc": auc_v} for i in range(4)}}
        return e
    full = {"by_lead": {"1": lead(full_lead1, per_fold), "7": lead(full_lead7)},
            "anchors": {k: {"n": 50000, "auc": v} for k, v in anchors.items()}}
    if fwi is not None:
        full["by_lead"]["1"]["fwi_rows"] = {"n": 266658, "auc": fwi}
    return {"full": full, "ablation": {"by_lead": {"1": lead(abl_lead1)}}}


def main() -> int:
    reg = registration()
    base = reg["baseline"]["spatially_blocked_auc"]

    # 1. A run that clears everything must score six passes.
    good = synthetic(
        full_lead1=0.93, full_lead7=0.90, abl_lead1=0.90,
        per_fold={i: {"n": 25000, "auc": 0.93} for i in range(4)},
        anchors={"2015": 0.95, "2019": 0.95}, fwi=0.94)
    r = R.score_gates(json.loads(json.dumps(reg)), good)
    check("a clearing run scores six passes",
          [g["status"] for g in r["gates"]], ["pass"] * 6)

    # 2. The run that actually happened: 3x3 behind its own 1x1, everything below the
    #    tabular baseline. Every gate must be decided, and none of them "not measured".
    real = synthetic(
        full_lead1=0.690842, full_lead7=0.66, abl_lead1=0.827903,
        per_fold={0: {"n": 1650576, "auc": 0.720977},
                  1: {"n": 1989240, "auc": 0.66529},
                  2: {"n": 1154088, "auc": 0.698303},
                  3: {"n": 1634136, "auc": 0.683868}},
        anchors={"2015": 0.70, "2019": 0.69}, fwi=0.68)
    r = R.score_gates(json.loads(json.dumps(reg)), real)
    by = {g["id"]: g for g in r["gates"]}
    check("the observed run fails G-F1", by["G-F1"]["status"], "fail")
    check("the observed run fails G-F5", by["G-F5"]["status"], "fail")
    check("the observed run fails G-F6", by["G-F6"]["status"], "fail")
    check("nothing is left unmeasured when the run measured it",
          [g["id"] for g in r["gates"] if g["status"] == "not measured"], [])
    check("G-F5 reports the margin the right way round",
          "-0.137061" in by["G-F5"]["outcome"], True)

    # 3. THE FAULT THIS EXERCISE EXISTS TO STOP. A run missing the anchors, the FWI rows
    #    and lead 7 must say so, and must not report those gates as failures.
    thin = {"full": {"by_lead": {"1": {"pooled_auc": 0.70, "n": 10,
                                       "per_fold": {0: {"n": 10, "auc": 0.7}}}},
                     "anchors": {}},
            "ablation": {"by_lead": {"1": {"pooled_auc": 0.80, "n": 10,
                                           "per_fold": {}}}}}
    r = R.score_gates(json.loads(json.dumps(reg)), thin)
    by = {g["id"]: g for g in r["gates"]}
    check("no lead 7 -> G-F2 not measured", by["G-F2"]["status"], "not measured")
    check("no FWI rows -> G-F3 not measured", by["G-F3"]["status"], "not measured")
    check("no anchors  -> G-F4 not measured", by["G-F4"]["status"], "not measured")
    check("but G-F5 is still scored", by["G-F5"]["status"], "fail")
    check("unmeasured gates carry pass=None",
          by["G-F4"]["pass"], None)

    # 4. The Fire Weather Index join picks the rows it should and no others.
    cmap = np.array([100, 200, -1, 300], dtype=np.int64)      # position -> cell, -1 sea
    fwi_key = np.sort(np.array([(100 << 20) + 5, (300 << 20) + 9], dtype=np.int64))
    day = np.array([5, 5, 5, 9], dtype=np.int64)
    flat = np.array([0, 1, 3, 3], dtype=np.int64)
    sub = R.fwi_subset(day, flat, cmap, fwi_key)
    check("the FWI join selects exactly the covered cell-days",
          sub.tolist(), [True, False, False, True])

    # 5. G-F2 is about the SHAPE of the gain, so a model that is worse everywhere but
    #    less worse at lead 7 still passes it. That is what was registered, and the
    #    scorer must not quietly improve on the registration.
    shape = synthetic(full_lead1=0.60, full_lead7=0.80, abl_lead1=0.5,
                      per_fold=None, anchors={"2015": 0.5, "2019": 0.5}, fwi=0.5)
    r = R.score_gates(json.loads(json.dumps(reg)), shape)
    by = {g["id"]: g for g in r["gates"]}
    check("G-F2 judges the gain's shape, as registered", by["G-F2"]["status"], "pass")
    check("while G-F1 still fails on the same run", by["G-F1"]["status"], "fail")

    print(f"\n  baseline under test: lead 1 {base['1']}, lead 7 {base['7']}")
    print(f"  {'all checks passed' if not FAIL else str(FAIL) + ' FAILED'}")
    return 1 if FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
