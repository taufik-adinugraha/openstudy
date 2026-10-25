"""G-R2: did the nickel boom reach households? (spec revamp-2026-10.md, G-R2, D-G6, "Data for G-R2").

r = growth of real spending per person / growth of real GRDP per person, both cumulative log changes from 2015 to the
latest year both exist, population-weighted with 2015 population, over the nickel regencies of D-G6.
Reached households: r >= 0.25. Did not: r < 0.25. Inconclusive if output per person grew less than 10%.
All other regencies' median r is reported beside it.

Data (BPS, national WebAPI tables, one vintage for every regency):
- output: regency GRDP at constant 2010 prices (var 2194, category "PDRB"), divided by population;
- spending: adjusted spending per person, the human development index component at constant 2012 prices (var 416);
- population: the mid-year population BPS itself divides by for regency GRDP per person, read from its national
  publication "Produk Domestik Regional Bruto Kabupaten/Kota di Indonesia" as GRDP at current prices / GRDP per
  person at current prices (2015 from the 2015-2019 edition, 2025 from the 2021-2025 edition;
  revamp_who_regency_pop.py). It matches BPS's SP2020 projection for 2025 (var 2790) to within 0.1%.
  (A first run used the population implied by BPS's regency poverty figures, poor / poverty rate; its own cross-check
  against the projection failed, so it was replaced. See the record's notes.)
Fixed before any r was computed:
- the nickel set's r is the 2015-population-weighted mean of the spending log changes over the weighted mean of the
  GRDP-per-person log changes;
- "grew less than 10%": exp(weighted mean log change of GRDP per person) - 1 < 0.10;
- "all other regencies": every other kabupaten and kota with all four inputs in both years; each one's own
  r = spending log change / GRDP-per-person log change (a zero denominator is dropped); the median is reported;
- a bootstrap interval for the nickel r (regencies resampled, 2,000 draws, seed 20261025) is shown, not decisive.
"""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import revamp_who_common as C

NICKEL = {7203: "Morowali", 7212: "Morowali Utara", 8202: "Halmahera Tengah", 8206: "Halmahera Timur",
          8204: "Halmahera Selatan", 7403: "Konawe", 7410: "Konawe Utara", 7404: "Kolaka", 7325: "Luwu Timur"}
START = 2015
API_TABLE = "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/{var}/th/{{year-1900}}/key/{{KEY}}/"


def table(var, years, cat=None):
    rows, meta = C.bps_table(var, years)
    out = {}
    for r in rows:
        if cat and r["cat_label"] != cat:
            continue
        c = int(r["item"])
        if 1000 <= c < 9999 and c % 100 != 0:         # regencies and cities only (not provinces, not 9999)
            out[(c, int(r["year"]))] = r["value"]
    names = {int(r["item"]): str(r["item_label"]).strip() for r in rows}
    return out, meta, names


def main() -> None:
    grdp, m2194, names = table(2194, (2010, 2025), cat="PDRB")
    spend, m416, names416 = table(416, (2010, 2025))
    # var 416 keeps the pre-2022 Papua codes (91xx, 94xx) for early years; var 2194 uses the 2022 provinces' codes
    # (92xx, 95xx-97xx) throughout. Early-year values are carried to the new code by regency name.
    key = lambda n: re.sub(r"[^a-z]", "", str(n).lower())
    old = {key(n): c for c, n in names416.items() if c // 100 in (91, 94) and 1000 <= c < 9999 and c % 100}
    moved = {}
    for c in {c for (c, y) in grdp if c // 100 in (91, 92, 95, 96, 97)}:
        o = old.get(key(names.get(c)))
        if o and o != c:
            for y in range(2010, 2026):
                if (c, y) not in spend and (o, y) in spend:
                    spend[(c, y)] = spend[(o, y)]
                    moved[c] = o
    popdf = pd.read_csv(C.WHO / "regency_population.csv")
    pop = {(int(r.code), int(r.year)): float(r.population) for r in popdf.itertuples()}
    have = lambda c, y: all(k in d for d in (grdp, spend, pop) for k in [(c, y)])
    end = max(y for y in range(START, 2026) if all(have(c, y) for c in NICKEL))
    assert all(have(c, START) for c in NICKEL)

    def unit(c):
        y0, y1 = grdp[(c, START)] * 1e9 / pop[(c, START)], grdp[(c, end)] * 1e9 / pop[(c, end)]
        s0, s1 = spend[(c, START)], spend[(c, end)]
        dy, ds = math.log(y1 / y0), math.log(s1 / s0)
        return {"code": c, "name": names.get(c, ""), "province_code": c // 100, "nickel": c in NICKEL,
                "pop_2015": pop[(c, START)], f"pop_{end}": pop[(c, end)],
                "grdp_const2010_bn_2015": grdp[(c, START)], f"grdp_const2010_bn_{end}": grdp[(c, end)],
                "grdp_pc_rp_2015": y0, f"grdp_pc_rp_{end}": y1, "spend_pc_2015": s0, f"spend_pc_{end}": s1,
                "dlog_grdp_pc": dy, "dlog_spend_pc": ds, "r": ds / dy if dy != 0 else float("nan")}

    codes = sorted({c for (c, y) in grdp})
    units = [unit(c) for c in codes if have(c, START) and have(c, end)]
    df = pd.DataFrame(units)
    nk = df[df.nickel].copy()
    w = nk.pop_2015 / nk.pop_2015.sum()
    dY, dS = float((w * nk.dlog_grdp_pc).sum()), float((w * nk.dlog_spend_pc).sum())
    r = dS / dY
    grew = math.exp(dY) - 1
    if grew < 0.10:
        outcome, status = "inconclusive", "inconclusive"
    elif r >= 0.25:
        outcome, status = "reached households", "pass"
    else:
        outcome, status = "did not", "fail"
    others = df[~df.nickel & (df.dlog_grdp_pc != 0)]
    med = float(others.r.median())

    rng = np.random.default_rng(C.SEED)
    arr = nk[["pop_2015", "dlog_grdp_pc", "dlog_spend_pc"]].to_numpy()
    boots = []
    for _ in range(C.BOOT):
        s = arr[rng.integers(0, len(arr), len(arr))]
        ww = s[:, 0] / s[:, 0].sum()
        den = (ww * s[:, 1]).sum()
        if den != 0:
            boots.append((ww * s[:, 2]).sum() / den)
    ci = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]

    # cross-check of the population against the SP2020 projection (var 2790, TOTAL), end year
    r2790, _ = C.bps_table(2790, (end, end))
    proj = {int(x["item"]): x["value"] for x in r2790 if int(x["year"]) == end and x["cat_label"] == "TOTAL"}
    xc = {NICKEL[c]: round(pop[(c, end)] / proj[c] - 1, 4) for c in NICKEL if c in proj and proj[c] > 0}
    # the first run's denominator, kept for the record: Susenas population implied by poverty figures
    poor, _, _ = table(619, (2015, 2025))
    p0, _, _ = table(621, (2015, 2025))
    sus = {k: poor[k] / p0[k] * 100 * 1000 for k in poor if k in p0 and p0[k] > 0}
    sus_x = {NICKEL[c]: round(sus[(c, end)] / proj[c] - 1, 4) for c in NICKEL if (c, end) in sus and c in proj}

    df["name"] = df.code.map(names)
    df.sort_values(["nickel", "code"], ascending=[False, True]).to_csv(C.WHO / "regencies.csv", index=False)
    ser = []
    for c in NICKEL:
        for y in range(START, 2026):
            if have(c, y):
                ser.append({"code": c, "name": NICKEL[c], "year": y, "population": round(pop[(c, y)]),
                            "grdp_const2010_bn": grdp[(c, y)], "grdp_pc_const2010_rp": round(grdp[(c, y)] * 1e9 / pop[(c, y)]),
                            "spend_pc_adjusted_thousand_rp": spend[(c, y)]})
    pd.DataFrame(ser).to_csv(C.WHO / "regencies_nickel_series.csv", index=False)

    per = nk.assign(weight=w.values)[["name", "pop_2015", "weight", "dlog_grdp_pc", "dlog_spend_pc", "r"]]
    rec = {
        "id": "G-R2", "status": status, "outcome": outcome, "value": round(r, 4), "ci": [round(v, 4) for v in ci],
        "pass_mark": "r = growth of real spending per person / growth of real GRDP per person, cumulative log changes "
                     "2015 to the latest year both exist, population-weighted with 2015 population. Reached households: "
                     "r >= 0.25. Did not: r < 0.25. Inconclusive if output per person grew less than 10%.",
        "years": [START, end],
        "nickel_set": {"weighted_dlog_grdp_pc": round(dY, 4), "grdp_pc_growth_pct": round(grew * 100, 1),
                       "weighted_dlog_spend_pc": round(dS, 4), "spend_pc_growth_pct": round((math.exp(dS) - 1) * 100, 1),
                       "regencies": per.round(4).to_dict("records")},
        "others": {"n": int(len(others)), "median_r": round(med, 4),
                   "quartiles_r": [round(float(others.r.quantile(q)), 4) for q in (0.25, 0.75)],
                   "n_kabupaten": int((others.code % 100 < 70).sum()), "n_kota": int((others.code % 100 >= 70).sum())},
        "ci_note": "95% bootstrap percentile interval for the nickel r: regencies resampled with replacement, 2,000 draws, "
                   "seed 20261025. Shown, not decisive.",
        "inputs": [
            {"dataset": "[SERI 2010] PDRB ADHK (2010=100) Menurut Pengeluaran Kabupaten/Kota (var 2194), PDRB",
             "publisher": "BPS", "vintage": "WebAPI pull 2026-10-25; 2024 provisional, 2025 very provisional",
             "url": API_TABLE.format(var=2194), "licence": C.BPS_LICENCE},
            {"dataset": "[Metode Baru] Pengeluaran per Kapita Disesuaikan (var 416), thousand Rp per person per year, "
                        "constant 2012 prices", "publisher": "BPS", "vintage": "WebAPI pull 2026-10-25",
             "url": API_TABLE.format(var=416), "licence": C.BPS_LICENCE},
            {"dataset": "Produk Domestik Regional Bruto Kabupaten/Kota di Indonesia 2015-2019 and 2021-2025: GRDP and GRDP "
                        "per person at current prices by regency (population = their ratio)", "publisher": "BPS",
             "vintage": "editions of 2020-10-05 and 2026-06-10",
             "url": "https://webapi.bps.go.id/v1/api/view/model/publication/lang/ind/domain/0000/id/"
                    "234d5061d35a199c70e77766/key/{KEY}/ (2021-2025); id 379d44be220c36557802b8f3 (2015-2019)",
             "licence": C.BPS_LICENCE},
            {"dataset": "Jumlah Penduduk Miskin (var 619) and Persentase Penduduk Miskin (P0) (var 621) by regency "
                        "(first run's denominator, superseded)", "publisher": "BPS", "vintage": "WebAPI pull 2026-10-25",
             "url": API_TABLE.format(var=621), "licence": C.BPS_LICENCE},
            {"dataset": "Jumlah Penduduk menurut Kabupaten/Kota dan Kelompok Umur (var 2790), SP2020 projection "
                        "(cross-check only)", "publisher": "BPS", "vintage": "WebAPI pull 2026-10-25",
             "url": API_TABLE.format(var=2790), "licence": C.BPS_LICENCE},
        ],
        "notes": [
            "Method as fixed in the script's docstring before any r was computed.",
            f"Years: {START} and {end}, the latest year in which GRDP, spending and population all exist for the nine "
            "regencies.",
            "Population = the mid-year population BPS divides by for GRDP per person (GRDP at current prices / GRDP per "
            "person at current prices, BPS's 'PDRB Kabupaten/Kota di Indonesia' 2015-2019 and 2021-2025 editions). "
            f"Against BPS's SP2020 projection for {end} (var 2790): "
            + ", ".join(f"{k} {v*100:+.2f}%" for k, v in xc.items()) + ".",
            "Disclosure: a first run of this check (2026-10-25) divided GRDP by the population implied by BPS's regency "
            "poverty figures (poor / poverty rate), and gave r = 0.221 ('did not'). Its own pre-set cross-check against "
            f"BPS's projection failed ({end}: " + ", ".join(f"{k} {v*100:+.0f}%" for k, v in sus_x.items()) +
            "; across all regencies the 10th-90th percentile gap is about -15% to +10%). The gaps run both ways, so that "
            "population is not the one BPS divides by (one likely reason for Morowali's gap: Susenas samples households, "
            "and workers housed in company dormitories may fall outside it). It therefore did not measure GRDP per person "
            "as BPS defines it, and was replaced by BPS's own denominator. Nothing else changed: years, weights, thresholds and "
            "series are as first fixed. Both results are on record here for the reviewer.",
            f"Others: {len(others)} kabupaten and kota with all inputs in both years (the nine excluded; any with a zero "
            "output change dropped). The median r is reported as the spec asks; quartiles are added for scale.",
            "Honest explanations (spec): the smelters' value added belongs largely to companies based elsewhere, and their "
            "profits and part of their workers' pay leave the regency; the spending measure has its own method "
            "(PPP-adjusted, 2012 prices); migrant workers' spending is counted where they live.",
            "Regency GRDP for 2024 is provisional and for 2025 very provisional (BPS table note).",
            f"Spending for {len(moved)} Papua-area regencies is carried from var 416's pre-2022 codes to the codes of the "
            "2022 provinces by regency name (var 416 keeps the old codes for early years).",
        ],
        "tables": ["data/revamp/who/regencies.csv", "data/revamp/who/regencies_nickel_series.csv"],
    }
    C.write_result("checks", "G-R2", rec)
    print(json.dumps({k: rec[k] for k in ("status", "outcome", "value", "ci", "years")}))
    print(json.dumps(rec["nickel_set"], indent=0)[:1500])
    print("others", rec["others"], "\ncross-check", xc)


if __name__ == "__main__":
    main()
