"""G-K5 and R-K1: how much of a rice price rise follows the world price, and how much the harvest?

The domestic retail price (PIHPS, definitions.PRICE_SERIES) is modelled on the import-parity
price (World Bank Thai 5% x USD/IDR) and a domestic supply anomaly (BPS national production),
fitted to December 2022 and tested on 2023-24 (definitions, prices). Beside the verdict, always:
the world and domestic parts of the fitted rise to February 2024, in separate columns (R-K1).

`python pipeline/prices.py fetch` downloads PIHPS (daily, national, one request a year) into
data/raw/pihps/; the check itself reads only what is on disk.
Writes data/prices_monthly.parquet (not published: PIHPS terms) and data/check_G-K5.json.
"""

from __future__ import annotations

import json
import sys
import time

import numpy as np
import pandas as pd
import requests

from config import DATA, GATES
from definitions import PRICE_FIT_END, PRICE_SPLIT, PRICE_TEST

GATE = next(g for g in GATES if g["id"] == "G-K5")
RUN_HISTORY = [
    "2026-09-25 09:10 UTC: first run, under freeze 7f8eb92e; run twice more before the 14:54 run (freeze "
    "de6958d7) and again at 15:04 (553c3904). The outcome was the same each time.",
    "2026-09-26 re-run after review under a new freeze: the price variation in the fit and test windows is "
    "recorded beside the verdict. The per-month errors stay in this record only; PIHPS's terms do not allow "
    "the series, and those errors with the coefficient would rebuild it, so no page shows them.",
]
RAW = DATA / "raw" / "pihps"
URL = ("https://www.bi.go.id/hargapangan/WebSite/TabelHarga/GetGridDataDaerah?price_type_id=1&comcat_id=cat_1,"
       "com_1,com_2,com_3,com_4,com_5,com_6&province_id=&regency_id=&market_id=&tipe_laporan=1"
       "&start_date={a}&end_date={b}")
GRADE = "Beras Kualitas Medium I"


def fetch() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for y in range(2017, int(time.strftime("%Y")) + 1):
        a, b = f"{y}-01-01", (f"{y}-12-31" if y < int(time.strftime("%Y")) else time.strftime("%Y-%m-%d"))
        r = requests.get(URL.format(a=a, b=b), headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}, timeout=180)
        r.raise_for_status()
        (RAW / f"{y}.json").write_text(r.text)
        print(f"  pihps {y}: {len(r.text)} bytes")
        time.sleep(2)


def pihps_monthly() -> pd.DataFrame:
    rows = []
    for f in sorted(RAW.glob("*.json")):
        for rec in json.loads(f.read_text())["data"]:
            if rec["name"] not in (GRADE, "Beras"):
                continue
            for k, v in rec.items():
                if k.count("/") == 2 and v not in ("", "-", None):
                    rows.append({"grade": rec["name"], "date": pd.to_datetime(k, format="%d/%m/%Y"),
                                 "idr": float(str(v).replace(",", ""))})
    d = pd.DataFrame(rows)
    d["year"], d["month"] = d["date"].dt.year, d["date"].dt.month
    return d.groupby(["grade", "year", "month"], as_index=False).agg(idr=("idr", "mean"), days=("idr", "size"))


def frame() -> pd.DataFrame:
    p = pihps_monthly()
    p = p[p["grade"] == GRADE].drop(columns="grade")
    w = pd.read_parquet(DATA / "pink_sheet.parquet")
    fx = pd.read_parquet(DATA / "usd_idr.parquet")
    n = pd.read_parquet(DATA / "inputs" / "bps_national_month.parquet")
    n = n[n["month"].between(1, 12)].groupby(["year", "month"], as_index=False)["value"].sum()
    n = n.sort_values(["year", "month"]).reset_index(drop=True)
    n["prod12"] = n["value"].rolling(12).sum()
    n["prod3"] = n["value"].rolling(3).sum()
    d = p.merge(w, on=["year", "month"]).merge(fx, on=["year", "month"]).merge(n, on=["year", "month"])
    d["parity"] = d["usd_t"] * d["idr_per_usd"] / 1000.0
    d["t"] = d["year"] + (d["month"] - 0.5) / 12
    return d.sort_values("t").reset_index(drop=True)


def ym(d: pd.DataFrame) -> pd.Series:
    return d["year"] * 100 + d["month"]


def fit_predict(d: pd.DataFrame, cols: list[str]) -> tuple[np.ndarray, np.ndarray]:
    fit = d[ym(d) <= PRICE_FIT_END[0] * 100 + PRICE_FIT_END[1]].dropna(subset=cols + ["idr"])
    X = np.c_[np.ones(len(fit)), fit[cols].to_numpy()]
    b, *_ = np.linalg.lstsq(X, np.log(fit["idr"].to_numpy()), rcond=None)
    Xa = np.c_[np.ones(len(d)), d[cols].to_numpy()]
    return b, np.exp(Xa @ b)


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "fetch":
        fetch()
        return
    d = frame()
    fitmask = ym(d) <= PRICE_FIT_END[0] * 100 + PRICE_FIT_END[1]
    d["log_parity"] = np.log(d["parity"])
    base12 = np.log(d.loc[fitmask, "prod12"]).mean()
    d["S"] = np.log(d["prod12"]) - base12
    same_months = d[fitmask].assign(l3=np.log(d["prod3"])).groupby("month")["l3"].mean()
    d["S3"] = np.log(d["prod3"]) - d["month"].map(same_months)
    d.to_parquet(DATA / "prices_monthly.parquet", index=False)
    specs = {"primary": ["log_parity", "S"], "trend": ["log_parity", "S", "t"], "supply_3_months": ["log_parity", "S3"]}
    test = (ym(d) >= PRICE_TEST[0][0] * 100 + PRICE_TEST[0][1]) & (ym(d) <= PRICE_TEST[1][0] * 100 + PRICE_TEST[1][1])
    res = {}
    for name, cols in specs.items():
        b, pred = fit_predict(d, cols)
        err = pred[test] / d.loc[test, "idr"].to_numpy() - 1
        res[name] = {"coef": dict(zip(["const", *cols], map(float, b))), "fit_months": int(d[fitmask].dropna(subset=cols).shape[0]),
                     "test_months": int(test.sum()), "share_within_band": float(np.mean(np.abs(err) <= GATE["threshold"]["band"])),
                     "max_abs_error": float(np.max(np.abs(err))), "mape": float(np.mean(np.abs(err))),
                     "errors": {f"{y}-{m:02d}": round(float(e), 4) for (y, m), e in zip(d.loc[test, ["year", "month"]].to_numpy(), err)}}
    prim = res["primary"]
    passed = prim["share_within_band"] == 1.0
    # R-K1: world and domestic parts of the fitted change, Dec 2022 -> Feb 2024
    b = prim["coef"]
    at = {k: d[ym(d) == v[0] * 100 + v[1]].iloc[0] for k, v in zip(("from", "to"), PRICE_SPLIT)}
    world = b["log_parity"] * (at["to"]["log_parity"] - at["from"]["log_parity"])
    domestic = b["S"] * (at["to"]["S"] - at["from"]["S"])
    actual = np.log(at["to"]["idr"] / at["from"]["idr"])
    split = {"from": f"{PRICE_SPLIT[0][0]}-{PRICE_SPLIT[0][1]:02d}", "to": f"{PRICE_SPLIT[1][0]}-{PRICE_SPLIT[1][1]:02d}",
             "actual_pct": 100 * (np.exp(actual) - 1), "world_pct": 100 * (np.exp(world) - 1),
             "domestic_pct": 100 * (np.exp(domestic) - 1),
             "unexplained_pct": 100 * (np.exp(actual - world - domestic) - 1),
             "identified": bool(passed)}
    lp = np.log(d["idr"])
    variation = {"fit_window_log_sd": float(lp[fitmask].std()), "test_window_log_sd": float(lp[test].std()),
                 "note": "log retail price standard deviation; the fit window had almost no movement"}
    rec = {"id": "G-K5", "name": GATE["name"], "kind": GATE["kind"], "rule": GATE["rule"],
           "price_variation": variation, "run_history": RUN_HISTORY,
           "status": "pass" if passed else "fail",
           "outcome": "split identified" if passed else "split not identified",
           "clauses": [{"clause": "every 2023-24 month within +/-10%", "value": prim["share_within_band"],
                        "threshold": 1.0, "pass": bool(passed)}],
           "models": res, "split_R-K1": split, "price_series": "PIHPS Medium I (not republished)"}
    (DATA / "check_G-K5.json").write_text(json.dumps(rec, indent=1, default=float))
    for k, v in res.items():
        print(f"  {k}: {100 * v['share_within_band']:.0f}% of {v['test_months']} test months within 10%, "
              f"max error {100 * v['max_abs_error']:.1f}%, MAPE {100 * v['mape']:.1f}%; coef {v['coef']}")
    print(f"  G-K5 {rec['status']} ({rec['outcome']}); R-K1 Dec 2022 -> Feb 2024: actual {split['actual_pct']:+.1f}%, "
          f"world {split['world_pct']:+.1f}%, domestic {split['domestic_pct']:+.1f}%, rest {split['unexplained_pct']:+.1f}%")


if __name__ == "__main__":
    main()
