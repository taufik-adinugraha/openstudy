"""Self-test of air_checks.py on SYNTHETIC data with known effects.

No real NO2, weather or PM2.5 value is read: the script writes made-up inputs to
a temporary folder, points air_checks at it, runs it and prints the recovered
ratios beside the true ones. Usage: air_selftest.py <seed> [--t10-coverage N]
"""

from __future__ import annotations

import json
import math
import shutil
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

import air_common as C

TRUE = {"leb": -0.30, "sun": -0.15, "sat": -0.05, "psbb": -0.40, "pm_leb": -0.05, "pm_sun": -0.03, "pm_psbb": 0.10}
VOFF = {"020400": 0.0, "020500": 0.05, "020600": 0.08, "020701": 0.10, "020800": 0.12, "020901": 0.15}


def version_of(d: date) -> str:
    for last, v in ((date(2023, 3, 11), "020400"), (date(2023, 11, 25), "020500"), (date(2024, 9, 7), "020600"),
                    (date(2024, 11, 15), "020701"), (date(2025, 11, 22), "020800")):
        if d <= last:
            return v
    return "020901"


def ar1(rng, n, sd, phi):
    e = np.zeros(n)
    e[0] = rng.normal(0, sd)
    z = rng.normal(0, sd * math.sqrt(1 - phi ** 2), n)
    for i in range(1, n):
        e[i] = phi * e[i - 1] + z[i]
    return e


def make(seed: int, work: Path) -> None:
    rng = np.random.default_rng(seed)
    days = list(C.days(date(2018, 12, 1), date(2026, 10, 12)))
    n = len(days)
    sec_eff = np.array([0, .05, .10, .05, 0, -.05, -.10, -.05])
    leb = np.array([any(C.LEBARAN[y] - timedelta(days=1) <= d <= C.LEBARAN[y] + timedelta(days=3)
                        for y in C.LEBARAN) for d in days])
    psbb = np.array([C.PSBB[0] <= d <= C.PSBB[1] for d in days])
    dow = np.array([d.weekday() for d in days])
    vers = [version_of(d) for d in days]
    rt, rw = [], []
    wx = {}
    for area in ("dki", "control"):
        ws = rng.gamma(2, 1.5, n)
        sec = rng.choice(8, n, p=[.1, .15, .2, .1, .05, .1, .2, .1])
        blh = np.clip(rng.normal(900, 250, n), 100, None)
        ssr = np.clip(rng.normal(600, 150, n), 0, None)
        rain = rng.exponential(5, n) * (rng.random(n) < .4)
        wx[area] = (ws, sec, blh, ssr, rain)
        lev = 4.5 - 0.08 * ws - 0.0004 * (blh - 900) + 0.0003 * (ssr - 600) - 0.02 * rain + sec_eff[sec]
        lev = lev + ar1(rng, n, 0.30, 0.5) + np.array([VOFF[v] for v in vers])
        lev = lev + np.where(dow == 6, TRUE["sun"] if area == "dki" else -0.02, 0) + np.where(dow == 5, TRUE["sat"], 0)
        lev = lev + np.where(leb & (area == "dki"), TRUE["leb"], 0)
        lev = lev + np.where(psbb, TRUE["psbb"] if area == "dki" else -0.05, 0)
        frac = rng.random(n)
        for i, d in enumerate(days):
            rt.append({"date": d.isoformat(), "area": area, "n_orbits": 1, "orbits": "1", "processor": vers[i],
                       "stream": "RPRO" if d <= date(2022, 7, 25) else "OFFL", "overpass_utc": "06:00",
                       "valid_fraction": frac[i], "no2_mean": math.exp(lev[i])})
            rw.append({"date": d.isoformat(), "area": area, "u10": 0.0, "v10": 0.0, "wind_speed": ws[i],
                       "wind_from_deg": 45.0 * sec[i], "sector": int(sec[i]), "blh": blh[i], "ssr": ssr[i],
                       "rain24": rain[i]})
    ws, sec, blh, ssr, rain = wx["dki"]
    rp = []
    for mon, a, b, off in (("central", date(2018, 12, 1), date(2025, 4, 9), 0.0),
                           ("south", date(2022, 10, 4), date(2025, 11, 4), 0.1)):
        lev = 3.6 + off - 0.05 * ws - 0.0005 * (blh - 900) - 0.03 * rain + ar1(rng, n, 0.30, 0.6)
        lev = lev + np.where(dow == 6, TRUE["pm_sun"], 0) + np.where(leb, TRUE["pm_leb"], 0)
        lev = lev + np.where(psbb, TRUE["pm_psbb"], 0)
        here = rng.random(n) < 0.6
        for i, d in enumerate(days):
            if a <= d <= b and here[i]:
                rp.append({"monitor": mon, "date": d.isoformat(), "pm25": math.exp(lev[i]), "hours": 24})
    pd.DataFrame(rt).to_csv(work / "tropomi_daily.csv", index=False)
    pd.DataFrame(rw).to_csv(work / "era5_daily.csv", index=False)
    pd.DataFrame(rp).to_csv(work / "pm25_daily.csv", index=False)


def main() -> None:
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    base = C.DATA_DIR / "work"
    base.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="air_selftest_", dir=str(base)))
    try:
        make(seed, tmp)
        C.WORK, C.CHECKS, C.MEAS = tmp, tmp / "checks", tmp / "meas"
        import air_checks as A
        A.main()
        g = lambda k: json.loads((tmp / "checks" / f"{k}.json").read_text())
        t10, t11, t12, t13 = g("T-10"), g("T-11"), g("T-12"), g("T-13")
        e = math.exp
        print("\nSYNTHETIC CHECK (true vs recovered)")
        print(f"T-10 pooled  true {e(TRUE['leb']):.3f}  got {t10['value']} ci {t10['ci']}  status {t10['status']}")
        print("     per year", {y: v['ratio'] for y, v in t10['per_year'].items()})
        print("     control  true ~1.000 got", t10['control_box']['pooled'])
        print("     apart   ", {y: v['ratio'] for y, v in t10['reported_apart'].items()})
        print(f"T-11         true {e(TRUE['sun']):.3f}  got {t11['value']} ci {t11['ci']}  n {t11['n_sundays']}")
        exp13 = e(TRUE['psbb'] + TRUE['leb'] * 5 / 56)
        print(f"T-13 NO2     true ~{exp13:.3f} got {t13['no2']['ratio']} ci {t13['no2']['ci']}")
        print(f"T-13 PM2.5   true ~{e(TRUE['pm_psbb'] + TRUE['pm_leb'] * 5 / 56):.3f} got {t13['pm25']['ratio']} "
              f"ci {t13['pm25']['ci']}")
        for k, v in t12["parts"].items():
            print(f"T-12 {k:8s} no2 {v['no2'] and v['no2']['ratio']} pm {v['pm25'] and v['pm25']['ratio']} "
                  f"fall ratio {v.get('fall_ratio_pm25_to_no2')} status {v['status']} n {v['event_days_with_pm25']}")
        mf = json.loads((tmp / "meas" / "M-F.json").read_text())
        print("M-F rows", len(mf["daily"]), "pm rows", len(mf["pm25_daily"]),
              "example", [r for r in mf["daily"] if r["predicted_no2_umol_m2"]][:1])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
