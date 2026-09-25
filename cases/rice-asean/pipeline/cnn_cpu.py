"""Can the rice case's CNN run on a CPU? A load-and-forward check on a dummy batch, nothing more.

The weights are cases/rice-security/data/dl_karawang_fold.pt (the fold that held Karawang out;
state_dict + the channel normalisation), the network is cases/rice-security/pipeline/dl/net.py
(CropNet: dilated 1-D CNN, 4 classes = non-rice / single / double / triple crop). This loads
them with map_location='cpu', counts parameters, and times forward passes on RANDOM input of
the training shape (2 channels x 252 six-day steps) and of other lengths (global pooling makes
the net length-agnostic in form). No real series is scored and no accuracy is computed: that
is a phase-B check. Writes data/cnn_cpu.json.

    uv run --group cnn python pipeline/cnn_cpu.py [path/to/dl_karawang_fold.pt]
"""

from __future__ import annotations

import json
import os
import platform
import sys
import time

from config import DATA, RAW, REPO

WEIGHTS = RAW / "cnn" / "dl_karawang_fold.pt"


def main() -> None:
    import torch

    sys.path.insert(0, str(REPO / "cases" / "rice-security" / "pipeline" / "dl"))
    from net import CropNet

    path = sys.argv[1] if len(sys.argv) > 1 else str(WEIGHTS)
    torch.set_num_threads(os.cpu_count() or 1)
    ck = torch.load(path, map_location="cpu", weights_only=False)
    model = CropNet()
    missing, unexpected = model.load_state_dict(ck["model"], strict=True), None
    model.eval()
    n_par = sum(p.numel() for p in model.parameters())
    rec = {"weights": path, "bytes": os.path.getsize(path), "keys": sorted(ck.keys()), "parameters": n_par,
           "norm": ck.get("norm"), "load": "ok (strict state_dict, map_location=cpu)",
           "torch": torch.__version__, "cpu": platform.processor() or platform.machine(), "threads": torch.get_num_threads(),
           "input_trained": "[batch, 2 (VV, VH dB, normalised), 252 six-day steps], 100 m cells, Savitzky-Golay smoothed",
           "output": "4 logits: non-rice, single, double, triple crop (cropping intensity; not a planting date)",
           "timing": {}}
    g = torch.Generator().manual_seed(0)
    with torch.no_grad():
        for batch, steps in ((1, 252), (4096, 252), (4096, 120), (4096, 400)):
            x = torch.randn(batch, 2, steps, generator=g)
            model(x)                                                    # warm-up
            t0 = time.perf_counter()
            reps = 3
            for _ in range(reps):
                y = model(x)
            dt = (time.perf_counter() - t0) / reps
            rec["timing"][f"{batch}x2x{steps}"] = {"seconds": round(dt, 4), "cells_per_second": round(batch / dt),
                                                   "output_shape": list(y.shape), "finite": bool(torch.isfinite(y).all())}
    rec["verdict"] = "runs on CPU" if all(v["finite"] for v in rec["timing"].values()) else "outputs not finite"
    (DATA / "cnn_cpu.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
