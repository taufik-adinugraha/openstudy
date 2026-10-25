"""G-R1 (convergence across provinces) and M-6 (GRDP shares and output per person by island and province).

G-R1, as the spec states: OLS of annual growth of real GRDP per person, 2010-2025, on its 2010 log, across the 34
provinces of 2015 (D-G7: the Papua provinces created in 2022 merged back into their 2015 parents). HC1 standard
errors, two-sided (D-G8). Yes: slope < 0 with p < 0.05; otherwise "no clear catch-up". Reported beside it, not
decisive: the same regression without provinces where mining was >= 25% of GRDP in 2010, and sigma-convergence (the
standard deviation of log GRDP per person across the 34 provinces, each year).

Annual growth is the average annual log growth, (ln y2025 - ln y2010) / 15. Fixed before any slope was computed.

Data (BPS):
- var 288, GRDP per person at constant 2010 prices; var 286, GRDP at constant and current prices. Population is
  implied as GRDP / GRDP per person (both BPS), and is used only to merge or split provinces.
- 2010-2012: var 286/288 still hold East Kalimantan with North Kalimantan inside it. North Kalimantan's own GRDP is
  BPS's (var 2267, and BPS Kalimantan Utara var 43 identical), its population from BPS Kalimantan Utara's current-price
  GRDP and GRDP per person (vars 42 and 478); East Kalimantan on 2015 boundaries is the remainder.
- 2023-2025: Papua = Papua + Papua Selatan + Papua Tengah + Papua Pegunungan; Papua Barat = Papua Barat + Papua Barat
  Daya (sums of GRDP and of implied population).
- Mining share 2010: category B over total GRDP at current prices, 2010 annual (var 2268, 34 provinces of 2015).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
import statsmodels.api as sm

import revamp_who_common as C

YEARS = list(range(2010, 2026))
P2015 = [11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 31, 32, 33, 34, 35, 36, 51, 52, 53, 61, 62, 63, 64, 65, 71, 72, 73,
         74, 75, 76, 81, 82, 91, 94]
MERGE = {94: [94, 95, 96, 97], 91: [91, 92]}
ISLAND = {1: "Sumatra", 2: "Sumatra", 3: "Java", 5: "Bali-Nusa Tenggara", 6: "Kalimantan", 7: "Sulawesi",
          8: "Maluku-Papua", 9: "Maluku-Papua"}
MINING_CUT = 0.25
API_TABLE = "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/{dom}/var/{var}/th/{{year-1900}}/key/{{KEY}}/"


def by(rows, cat_prefix=None, period=None):
    out = {}
    for r in rows:
        if cat_prefix and not str(r["cat_label"]).startswith(cat_prefix):
            continue
        if period and r["period_label"] != period:
            continue
        out[(int(r["item"]), int(r["year"]))] = r["value"]
    return out


def main() -> None:
    r286, m286 = C.bps_table(286, (2010, 2025))
    r288, m288 = C.bps_table(288, (2010, 2025))
    r289, m289 = C.bps_table(289, (2010, 2025))
    r2268, _ = C.bps_table(2268, (2010, 2010))
    r2267, _ = C.bps_table(2267, (2010, 2013))
    k42, _ = C.bps_table(42, (2010, 2013), domain="6500")
    k478, _ = C.bps_table(478, (2010, 2013), domain="6500")
    q = by(r286, "Harga Konstan")            # billion Rp, item codes 1100.. -> province code * 100
    b = by(r286, "Harga Berlaku")
    pc = by(r288, "Harga Konstan")           # thousand Rp
    share = by(r289)

    def code(c):
        return c // 100 if c >= 1000 else c

    Q = {(code(i), y): v for (i, y), v in q.items() if i != 9999}
    B = {(code(i), y): v for (i, y), v in b.items() if i != 9999}
    PC = {(code(i), y): v for (i, y), v in pc.items() if i != 9999}
    SH = {(code(i), y): v for (i, y), v in share.items() if i != 9999}
    POP = {k: Q[k] * 1e9 / (PC[k] * 1e3) for k in Q if k in PC}       # persons

    # North Kalimantan 2010-2012 and East Kalimantan on 2015 boundaries
    q67 = {(int(r["item"]), int(r["year"])): r["value"] for r in r2267
           if r["period_label"] == "Tahunan" and str(r["cat_label"]).startswith("Produk")}
    kb = {int(r["year"]): r["value"] for r in k42 if str(r["item_label"]).strip().upper() == "PRODUK DOMESTIK REGIONAL BRUTO"}
    kpc = {int(r["year"]): r["value"] for r in k478 if "utara" in str(r["item_label"]).lower()}
    fix = {}
    for y in (2010, 2011, 2012):
        pop65 = kb[y] * 1e6 / (kpc[y] * 1e6)                     # juta Rp / juta Rp per person
        q65 = q67[(65, y)]
        fix[y] = {"q65": q65, "pop65": pop65, "q64": Q[(64, y)] - q65, "pop64": POP[(64, y)] - pop65,
                  "q64_2267": q67[(64, y)], "b65": kb[y] / 1000.0, "b64": B[(64, y)] - kb[y] / 1000.0}
        assert abs(fix[y]["q64"] - q67[(64, y)]) < 0.05, "East Kalimantan remainder differs from var 2267"

    rows = []
    for p in P2015:
        for y in YEARS:
            if p in MERGE and y >= 2023:
                parts = MERGE[p]
                qv = sum(Q[(c, y)] for c in parts)
                bv = sum(B[(c, y)] for c in parts)
                popv = sum(POP[(c, y)] for c in parts)
                pcv = qv * 1e9 / popv / 1e3
                shv = sum(SH.get((c, y), float("nan")) for c in parts)
                how = "merged " + "+".join(map(str, parts))
            elif p in (64, 65) and y <= 2012:
                f = fix[y]
                qv, popv = (f["q64"], f["pop64"]) if p == 64 else (f["q65"], f["pop65"])
                bv = f["b64"] if p == 64 else f["b65"]
                pcv = qv * 1e9 / popv / 1e3
                shv = float("nan")
                how = "2015 boundaries (North Kalimantan from BPS Kalimantan Utara)"
            else:
                qv, bv, popv, pcv, shv = Q[(p, y)], B[(p, y)], POP[(p, y)], PC[(p, y)], SH.get((p, y), float("nan"))
                how = "as published"
            rows.append({"prov_code": p, "year": y, "grdp_const2010_bn": qv, "grdp_current_bn": bv,
                         "population": popv, "grdp_pc_const2010_thousand": pcv, "share_current_pct_bps": shv,
                         "construction": how})
    df = pd.DataFrame(rows)
    names = {code(int(r["item"])): str(r["item_label"]).title() for r in r286 if int(r["item"]) != 9999}
    df["province"] = df.prov_code.map(names)
    df["island"] = df.prov_code.map(lambda c: ISLAND[c // 10])

    # mining share 2010 (current prices, 34 provinces of 2015)
    mine = {}
    for r in r2268:
        if r["period_label"] == "Tahunan" and int(r["year"]) == 2010:
            mine.setdefault(int(r["item"]), {})[str(r["cat_label"])] = r["value"]
    mshare = {p: v["B Pertambangan dan Penggalian"] / v["Produk Domestik Regional Bruto"] for p, v in mine.items()}
    df["mining_share_2010"] = df.prov_code.map(mshare)

    w = df.pivot(index="prov_code", columns="year", values="grdp_pc_const2010_thousand")
    reg = pd.DataFrame({"prov_code": w.index, "ln_y2010": np.log(w[2010]), "g": (np.log(w[2025]) - np.log(w[2010])) / 15})
    reg["mining_share_2010"] = reg.prov_code.map(mshare)
    reg["province"] = reg.prov_code.map(names)

    def ols(d):
        X = sm.add_constant(d["ln_y2010"])
        m = sm.OLS(d["g"], X).fit(cov_type="HC1")
        lo, hi = m.conf_int().loc["ln_y2010"]
        return {"n": int(len(d)), "slope": float(m.params["ln_y2010"]), "se_hc1": float(m.bse["ln_y2010"]),
                "p_two_sided": float(m.pvalues["ln_y2010"]), "ci95": [float(lo), float(hi)],
                "intercept": float(m.params["const"]), "r2": float(m.rsquared)}

    main_fit = ols(reg)
    nomine = reg[reg.mining_share_2010 < MINING_CUT]
    excl = reg[reg.mining_share_2010 >= MINING_CUT][["province", "mining_share_2010"]]
    fit_nm = ols(nomine)
    sig = {int(y): float(np.log(w[y]).std(ddof=1)) for y in YEARS}
    yes = main_fit["slope"] < 0 and main_fit["p_two_sided"] < 0.05
    outcome = "yes" if yes else "no clear catch-up"

    # tidy tables
    df["annual_growth_2010_2025"] = df.prov_code.map(dict(zip(reg.prov_code, reg.g)))
    df.sort_values(["prov_code", "year"]).to_csv(C.WHO / "provinces.csv", index=False)
    isl = df.groupby(["island", "year"]).agg(grdp_const2010_bn=("grdp_const2010_bn", "sum"),
                                              grdp_current_bn=("grdp_current_bn", "sum"),
                                              population=("population", "sum")).reset_index()
    tot = isl.groupby("year").grdp_current_bn.transform("sum")
    isl["share_current_pct"] = isl.grdp_current_bn / tot * 100
    isl["grdp_pc_const2010_thousand"] = isl.grdp_const2010_bn * 1e9 / isl.population / 1e3
    isl.to_csv(C.WHO / "islands.csv", index=False)
    pd.DataFrame({"year": list(sig), "sd_log_grdp_pc": list(sig.values())}).to_csv(C.WHO / "provinces_sigma.csv", index=False)

    inputs = [
        {"dataset": "[Seri 2010] Produk Domestik Regional Bruto (var 286), constant 2010 and current prices, 2010-2025",
         "publisher": "BPS", "vintage": "WebAPI pull 2026-10-25; 2024 provisional, 2025 very provisional",
         "url": API_TABLE.format(dom="0000", var=286), "licence": C.BPS_LICENCE},
        {"dataset": "[Seri 2010] Produk Domestik Regional Bruto Per Kapita (var 288), 2010-2025", "publisher": "BPS",
         "vintage": "WebAPI pull 2026-10-25", "url": API_TABLE.format(dom="0000", var=288), "licence": C.BPS_LICENCE},
        {"dataset": "[Seri 2010] Distribusi PDRB ... Atas Dasar Harga Berlaku Menurut Provinsi (var 289)", "publisher": "BPS",
         "vintage": "WebAPI pull 2026-10-25", "url": API_TABLE.format(dom="0000", var=289), "licence": C.BPS_LICENCE},
        {"dataset": "[Seri 2010] PDRB Triwulanan ADHK / ADHB Menurut Lapangan Usaha di Provinsi (vars 2267, 2268), 2010",
         "publisher": "BPS", "vintage": "WebAPI pull 2026-10-25", "url": API_TABLE.format(dom="0000", var=2268),
         "licence": C.BPS_LICENCE},
        {"dataset": "BPS Kalimantan Utara: PDRB ADHB menurut lapangan usaha (var 42) and PDRB ADHB per kapita (var 478), "
                    "2010-2012", "publisher": "BPS Provinsi Kalimantan Utara", "vintage": "WebAPI pull 2026-10-25",
         "url": API_TABLE.format(dom="6500", var=478), "licence": C.BPS_LICENCE},
    ]
    notes = [
        "Method as fixed in the script's docstring before any slope was computed.",
        "Annual growth = (ln y2025 - ln y2010) / 15, the average annual log growth of real GRDP per person.",
        "Kalimantan Utara: 2010-2012 from BPS's own figures for the province (GRDP identical in vars 2267 and BPS "
        "Kalimantan Utara var 43); East Kalimantan on 2015 boundaries is the remainder of var 286's 2010-2012 row "
        "(checked against var 2267 to 0.05 bn).",
        "Papua and Papua Barat 2023-2025: the 2022 splits summed back (GRDP and implied population).",
        f"Mining-excluded run drops {len(excl)} provinces with mining >= 25% of 2010 GRDP: " +
        "; ".join(f"{r.province} {r.mining_share_2010*100:.1f}%" for r in excl.itertuples()) + ".",
        "GRDP counts where output is made, not who receives the income (spec's honest explanation for G-R1).",
        "2024 GRDP is provisional and 2025 very provisional (BPS table notes).",
    ]
    rec = {"id": "G-R1", "status": "pass" if yes else "fail", "outcome": outcome,
           "value": round(main_fit["slope"], 5), "ci": [round(v, 5) for v in main_fit["ci95"]],
           "pass_mark": "OLS of annual growth of real GRDP per person (2010-2025) on its 2010 log, 34 provinces of 2015. "
                        "Yes: slope < 0 with p < 0.05. Otherwise 'no clear catch-up'.",
           "regression": main_fit,
           "without_mining_provinces": {**fit_nm, "excluded": excl.assign(
               mining_share_2010=lambda d: d.mining_share_2010.round(4)).to_dict("records")},
           "sigma_convergence": {"sd_log_grdp_pc": {k: round(v, 4) for k, v in sig.items()},
                                 "change_2010_2025": round(sig[2025] - sig[2010], 4)},
           "inputs": inputs, "notes": notes,
           "tables": ["data/revamp/who/provinces.csv", "data/revamp/who/provinces_sigma.csv"]}
    C.write_result("checks", "G-R1", rec)
    print(json.dumps({k: rec[k] for k in ("status", "outcome", "value", "ci")}),
          "\nmain", json.dumps(main_fit), "\nno-mining", json.dumps(fit_nm), "\nsigma 2010 %.4f 2025 %.4f" % (sig[2010], sig[2025]))

    # M-6: shares and output per person by island and province
    piv_sh = isl.pivot(index="island", columns="year", values="share_current_pct").round(2)
    piv_pc = isl.pivot(index="island", columns="year", values="grdp_pc_const2010_thousand").round(0)
    m6 = {"id": "M-6", "status": "pass", "outcome": "measured", "value": None, "ci": None,
          "pass_mark": "none (measure)",
          "island_share_current_pct": {i: {int(y): float(piv_sh.loc[i, y]) for y in (2010, 2015, 2019, 2022, 2024, 2025)}
                                       for i in piv_sh.index},
          "island_grdp_pc_const2010_thousand": {i: {int(y): float(piv_pc.loc[i, y]) for y in (2010, 2015, 2019, 2025)}
                                                for i in piv_pc.index},
          "inputs": inputs, "notes": [
              "Shares are of the sum of provinces at current prices (the sum differs from national GDP by BPS's "
              "regional statistical discrepancy).",
              "Provinces on 2015 boundaries (34); island groups by BPS province code (1x/2x Sumatra, 3x Java, "
              "5x Bali-Nusa Tenggara, 6x Kalimantan, 7x Sulawesi, 8x-9x Maluku-Papua).",
              "Output per person counts output where it is made; in mining and smelting provinces it overstates local "
              "living standards."],
          "tables": ["data/revamp/who/islands.csv", "data/revamp/who/provinces.csv"]}
    C.write_result("measures", "M-6", m6)


if __name__ == "__main__":
    main()
