"""G-K6: in 2023/24, did farmers' rice revenue rise where paddy is irrigated and fall where rain-fed?

The provincial revenue measure (definitions.FARMERS): farm-level paddy price times production,
both against 2018, deflated by BPS's rural consumption price index, 2024 against its 2018-2022
mean. Provinces are split by the irrigated share of their paddy land (Satu Data 2019).
Terms of trade cannot show this: they move with the price alone, while a farmer whose
harvest failed sells less at the higher price.

Inputs: data/raw/hpg/hpg_province_2018_2024.csv (BPS "Statistik Harga Produsen Gabah", one
edition a year, extracted and checked by hand against the PDF pages), bps_prov (production),
BPS var 1718 (IKRT, fetched and cached in data/raw/bps/), the Satu Data workbooks.
Writes data/check_G-K6.json.
"""

from __future__ import annotations

import json
import os
import re
import time

import numpy as np
import pandas as pd
import requests

from config import DATA, GATES, REPO
from definitions import FARMERS
from irrigation import FILES as SATU_FILES, RAW as SATU

GATE = next(g for g in GATES if g["id"] == "G-K6")
HPG = DATA / "raw" / "hpg" / "hpg_province_2018_2024.csv"
BPS_RAW = DATA / "raw" / "bps"


def key(name: str) -> str:
    s = str(name).upper().replace("KEPULAUAN", "KEP").replace("KEP.", "KEP").replace("D.I.", "DI")
    s = s.replace("DAERAH ISTIMEWA", "DI").replace("DKI", "DKI ")
    s = re.sub(r"[^A-Z]", "", s)
    return {"KEPBANGKABELITUNG": "BANGKABELITUNG"}.get(s, s)       # the Satu Data sheets drop "Kep."


def ikrt() -> pd.Series:
    """Annual IKRT (2018 = 100): BPS var 1718, vervar 5, month 13 = the year."""
    BPS_RAW.mkdir(parents=True, exist_ok=True)
    k = next(line.split("=", 1)[1].strip().strip('"') for line in open(REPO / ".env")
             if line.startswith("BPS_API_KEY="))
    out = {2018: 100.0}
    for y in range(2019, FARMERS["event_year"] + 1):
        f = BPS_RAW / f"var1718_{y}.json"
        if not f.exists():
            url = f"https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/1718/th/{y - 1900}/key/{k}/"
            for attempt in range(5):
                try:
                    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}, timeout=120)
                    r.raise_for_status()
                    f.write_text(r.text)
                    break
                except requests.RequestException:
                    time.sleep(15 * (attempt + 1))
            else:
                raise SystemExit(f"BPS var 1718 for {y} unavailable after retries")
        j = json.loads(f.read_text())
        tv = j["turvar"][0]["val"]
        out[y] = float(j["datacontent"][f"51718{tv}{y - 1900}13"])
    return pd.Series(out)


def irrigated_share() -> pd.Series:
    """Province share of paddy land irrigated, 2019, from the workbooks' Indonesia sheets."""
    vals = {}
    for col, f in SATU_FILES.items():
        x = pd.read_excel(SATU / f, sheet_name="Indonesia", header=None)
        head = next(i for i in range(12) if any(str(v).strip().startswith("2019") for v in x.iloc[i]))
        c = next(c for c in x.columns if str(x.iloc[head, c]).strip().startswith("2019"))
        for _, r in x.iloc[head + 1:].iterrows():
            if str(r[0]).strip().isdigit():
                vals.setdefault(key(r[1]), {})[col] = pd.to_numeric(r[c], errors="coerce")
    d = pd.DataFrame(vals).T
    return (d["irrigated_ha"] / d["total_ha"]).rename("irrigated_share")


def main() -> None:
    lo, hi = FARMERS["normal_years"]
    ev = FARMERS["event_year"]
    price = pd.read_csv(HPG)
    price["k"] = price["province"].map(key)
    P = price.pivot_table(index="k", columns="year", values="gkp_farmer_rp_kg")
    prod = pd.read_parquet(DATA / "inputs" / "bps_prov.parquet")
    prod = prod[(prod["quantity"] == "Produksi (ton)") & (prod["month"] == 0)]
    prod["k"] = prod["region_name"].map(key)
    Q = prod.pivot_table(index="k", columns="year", values="value")
    defl = ikrt()
    rows = []
    for k in sorted(set(P.index) & set(Q.index)):
        if k in ("INDONESIA",) or pd.isna(P.loc[k].get(2018)) or pd.isna(P.loc[k].get(ev)):
            continue
        r = {y: (P.loc[k, y] / P.loc[k, 2018]) * (Q.loc[k, y] / Q.loc[k, 2018]) / (defl[y] / 100)
             for y in range(2018, ev + 1) if y in P.columns and y in Q.columns
             and pd.notna(P.loc[k, y]) and pd.notna(Q.loc[k, y])}
        base = [r[y] for y in range(lo, hi + 1) if y in r]
        if len(base) < 3:
            continue
        rows.append({"province": price.loc[price["k"] == k, "province"].iloc[0], "k": k,
                     "revenue_change": r[ev] / np.mean(base) - 1,
                     "price_change": (P.loc[k, ev] / defl[ev]) / np.mean([P.loc[k, y] / defl[y] for y in range(lo, hi + 1)
                                                                        if pd.notna(P.loc[k].get(y))]) - 1,
                     "production_change": Q.loc[k, ev] / Q.loc[k, lo:hi].mean() - 1, "normal_years": len(base)})
    d = pd.DataFrame(rows).merge(irrigated_share().rename_axis("k").reset_index(), on="k", how="left")
    unmatched = d.loc[d["irrigated_share"].isna(), "province"].tolist()
    d = d.dropna(subset=["irrigated_share"])
    d["group"] = np.where(d["irrigated_share"] >= FARMERS["irrigated_dominant_share"], "irrigated-dominant",
                          "rain-fed-dominant")
    med = d.groupby("group")["revenue_change"].median()
    rises = bool(med.get("irrigated-dominant", np.nan) > 0)
    falls = bool(med.get("rain-fed-dominant", np.nan) < 0)
    rec = {"id": "G-K6", "name": GATE["name"], "kind": GATE["kind"], "rule": GATE["rule"],
           "status": "pass" if rises and falls else "fail",
           "clauses": [{"clause": "median real revenue change > 0, irrigated-dominant",
                        "value": float(med.get("irrigated-dominant", np.nan)), "pass": rises},
                       {"clause": "median real revenue change < 0, rain-fed-dominant",
                        "value": float(med.get("rain-fed-dominant", np.nan)), "pass": falls}],
           "provinces": d.sort_values("revenue_change").drop(columns="k").to_dict(orient="records"),
           "groups": d["group"].value_counts().to_dict(), "unmatched_irrigation": unmatched,
           "run_history": ["the first run (2026-09-25 09:24 UTC, freeze d47a5e9e) dropped Kep. Bangka Belitung on a "
                           "name mismatch with the irrigation workbook (rain-fed-dominant median then +1.7%, same "
                           "verdict: fail); fixed, and this record includes it. Re-run 14:54 (de6958d7) and 15:04 "
                           "(553c3904); same outcome.",
                           "2026-09-26 re-run after review under a new freeze; pass marks and definitions unchanged."],
           "ikrt": {int(k): v for k, v in defl.items()}}
    (DATA / "check_G-K6.json").write_text(json.dumps(rec, indent=1, default=float))
    for g, v in med.items():
        print(f"  {g}: median real revenue change {100 * v:+.1f}% ({(d['group'] == g).sum()} provinces)")
    print(f"  G-K6 {rec['status']}; unmatched {unmatched}")


if __name__ == "__main__":
    main()
