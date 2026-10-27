"""Coverage of the bootstrap bounds on SYNTHETIC data (no real value is read).

Usage: air_coverage.py <replicates> <draws>
For each replicate: synthetic inputs with known effects (air_selftest.make), then
T-10 pooled, T-11 and T-13 (NO2, PM2.5) through air_checks' own functions. Prints
the share of replicates whose 95% bounds hold the true value, the mean estimate,
the spread of the estimates and the mean half-width of the bounds (log scale).
"""

from __future__ import annotations

import math
import shutil
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

import numpy as np

import air_common as C
import air_selftest as S


def true_t13(u, is_e, eff_window, eff_leb):
    def eff(d):
        x = eff_window if C.PSBB[0] <= d <= C.PSBB[1] else 0.0
        if any(C.LEBARAN[y] - timedelta(days=1) <= d <= C.LEBARAN[y] + timedelta(days=3) for y in C.LEBARAN):
            x += eff_leb
        return x
    dE = sorted(set(u.T[is_e]["date"]))
    dB = sorted(set(u.T[~is_e]["date"]))
    return np.mean([eff(d) for d in dE]) - np.mean([eff(d) for d in dB])


def main() -> None:
    reps, draws = int(sys.argv[1]), int(sys.argv[2])
    seed0 = int(sys.argv[3]) if len(sys.argv) > 3 else 5000
    only = sys.argv[4].split(",") if len(sys.argv) > 4 else None
    C.DRAWS = draws
    import air_checks as A
    base = C.DATA_DIR / "work"
    rows = {"T-10": [], "T-11": [], "T-13 NO2": [], "T-13 PM2.5": []}
    for r in range(reps):
        tmp = Path(tempfile.mkdtemp(prefix="air_cov_", dir=str(base)))
        try:
            S.make(seed0 + r, tmp)
            C.WORK = tmp
            A.PRED.clear()
            t, w, p = A.load()
            dki, _ = A.no2_table(t, w, "dki")
            res = A.lebaran(dki, C.POOLED_YEARS)
            _, pooled = A.lebaran_ratios(dki, res, C.POOLED_YEARS)
            rows["T-10"].append((pooled["ratio"], pooled["ci"], S.TRUE["leb"]))
            u11, b11, _ = A.sundays(dki, A.T11_START, max(dki["date"]))
            r11 = A.sunday_ratio(dki, u11, b11)
            rows["T-11"].append((r11["ratio"], r11["ci"], S.TRUE["sun"]))
            if only:
                rows = {k: v for k, v in rows.items() if k in only}
                print(f"rep {r + 1} " + " | ".join(f"{k}: est {v[-1][0]} ci {v[-1][1]}" for k, v in rows.items()),
                      flush=True)
                continue
            u, ie, bl = A.t13_unit(dki, "020400")
            r13 = A.t13_ratio(dki, u, ie, bl)
            rows["T-13 NO2"].append((r13["ratio"], r13["ci"], true_t13(u, ie, S.TRUE["psbb"], S.TRUE["leb"])))
            pm = A.pm_table(p, w)
            pm = pm[pm["monitor"] == "central"].copy()
            pm["oid"] = np.arange(len(pm))
            pm = pm.reset_index(drop=True)
            u, ie, bl = A.t13_unit(pm, None)
            r13p = A.t13_ratio(pm, u, ie, bl)
            rows["T-13 PM2.5"].append((r13p["ratio"], r13p["ci"], true_t13(u, ie, S.TRUE["pm_psbb"], S.TRUE["pm_leb"])))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        print(f"rep {r + 1} " + " | ".join(f"{k}: est {v[-1][0]} ci {v[-1][1]} true {math.exp(v[-1][2]):.4f}"
                                            for k, v in rows.items()), flush=True)
    print(f"\nCOVERAGE over {reps} synthetic replicates, {draws} draws each")
    for k, v in rows.items():
        est = np.log([x[0] for x in v])
        tru = np.array([x[2] for x in v])
        lo = np.log([x[1][0] for x in v])
        hi = np.log([x[1][1] for x in v])
        cover = np.mean((lo <= tru) & (tru <= hi))
        print(f"{k:11s} coverage {cover:.2f}  bias(log) {np.mean(est - tru):+.3f}  sd(est-true) "
              f"{np.std(est - tru, ddof=1):.3f}  mean half-width {np.mean((hi - lo) / 2):.3f} "
              f"(1.96*sd = {1.96 * np.std(est - tru, ddof=1):.3f})")


if __name__ == "__main__":
    main()
