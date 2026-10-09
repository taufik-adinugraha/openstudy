"""Figures added after the results, to explain them. They decide nothing: no check, no outcome, no pass mark reads
them, and they sit outside the freeze. Each is labelled on the pages as shown, not tested.

- parts: how closely the three parts of readiness move together across regencies (Spearman), and how many regencies
  are in the top fifth on one part and the bottom half on another; the reason one ranking does not hold.
- renewables_by_part: each part in 2021 against the share of villages using renewable energy in 2025 (the outcome of
  check R-6, which tested the overall score only).
- r5_scores: how Indeks Desa's two items spread over the desa; item 166 sits at its top score almost everywhere.
- a2_cities: how many of the regencies with the most solar street lights per village are cities.
- coverage: regencies with census values in each wave, and the provinces whose provincial book was missing or
  unreadable.
- left_out: what check R-1 leaves out, by province and table, in words.

    uv run python pipeline/after/after_results.py      ->  data/after_results.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402

D = config.DATA
OFF = D / "official"
NOTE = ("Added after the results to explain them; computed outside the fingerprint and never read by a check, so "
        "they are shown, not tested.")
TABLE_WORDS = {"income": "main source of income", "electricity": "families using electricity", "river": "uses of the river",
               "courses": "skills courses", "credit": "credit received", "finance": "village financial system",
               "crime": "crime and corruption", "street_lighting": "street lighting", "renewables": "renewable energy use"}


def _rho(x: pd.Series, y: pd.Series) -> dict:
    j = pd.concat([x, y], axis=1).dropna()
    if len(j) < 3:
        return {"rho": None, "n": int(len(j))}
    return {"rho": float(spearmanr(j.iloc[:, 0], j.iloc[:, 1]).statistic), "n": int(len(j))}


def names() -> tuple[pd.Series, pd.Series]:
    r = pd.read_parquet(OFF / "regions.parquet")
    prov = r[r["level"] == "province"].drop_duplicates("code", keep="last").set_index("code")["name"]
    reg = r[r["level"] == "regency"].drop_duplicates("code", keep="last").set_index("code")["name"]
    return prov, reg


def renewables_2025() -> pd.Series:
    c = pd.read_parquet(OFF / "podes_2025.parquet")
    c = c[c["level"] == "regency"]
    use = c[c["item"] == "renewables_yes"].groupby("code")["count"].sum()
    counted = c[c["item"].isin(["renewables_yes", "renewables_no"])].groupby("code")["count"].sum()
    return use / counted.replace(0, np.nan)


def main() -> None:
    stats = json.loads((D / "stats.json").read_text())
    s = pd.read_parquet(D / "index" / "scores.parquet")
    reg = s[s["level"] == "regency"]
    prov_names, _ = names()
    out = {"note": NOTE, "freeze_digest": stats["freeze"]["digest"]}

    parts = {}
    for w in config.WAVES:
        r = reg[reg["wave"] == w].set_index("code")
        parts[str(w)] = {"AB": _rho(r["A"], r["B"]), "AC": _rho(r["A"], r["C"]), "BC": _rho(r["B"], r["C"])}
    # strong on one part, weak on another; ties count against (a regency tied with others at the top is not in the
    # top fifth unless all of them fit in it), so government capacity, where more than a fifth of regencies share
    # the highest score, has no top fifth
    r24 = reg[reg["wave"] == 2024].set_index("code")[["A", "B", "C"]].dropna()
    n = len(r24)
    top = r24.rank(method="min") / n > 0.8
    bottom = r24.rank(method="max") / n <= 0.5
    split = pd.Series([any(top.loc[c, a] and bottom.loc[c, b] for a in "ABC" for b in "ABC" if a != b)
                       for c in r24.index], index=r24.index)
    parts["split_2024"] = {"n": int(split.sum()), "of": int(n), "codes": sorted(split.index[split]),
                           "top_fifth": {p: int(top[p].sum()) for p in "ABC"},
                           "at_highest": {p: int((r24[p] == r24[p].max()).sum()) for p in "ABC"},
                           "rule": "in the top fifth of regencies on one part and the bottom half on another; a tie "
                                   "counts against"}
    out["parts"] = parts

    ren = renewables_2025()
    r21 = reg[reg["wave"] == 2021].set_index("code")
    out["renewables_by_part"] = {p: _rho(r21[p], ren) for p in ("A", "B", "C")}
    out["renewables_2025"] = {"median": float(ren.median()), "n": int(ren.notna().sum()),
                              "share_zero": float((ren == 0).mean())}

    v = pd.read_parquet(D / "village" / "indeks_desa_2025.parquet")
    r5 = {}
    for name, item in config.INDEKS_DESA["items"].items():
        sc = v.loc[v["item_id"] == item, "score"].dropna()
        r5[name] = {"item": item, "desa": int(len(sc)), "share_top": float((sc == 5).mean()),
                    "scores": {str(int(k)): int(n) for k, n in sc.value_counts().sort_index().items()}}
    out["r5_scores"] = r5
    # the census side of the same comparison, nationally (the provinces' rows in the national book, summed): the
    # share of villages whose main street lighting is electric, and of villages with families not using electricity
    c25 = pd.read_parquet(OFF / "podes_2025.parquet")
    nat = c25[c25["level"] == "province"].groupby("item")["count"].sum()
    lit = ["lighting_electric_government", "lighting_electric_other", "lighting_non_electric", "lighting_none"]
    inc_total = c25[(c25["level"] == "province") & (c25["table"] == config.PODES_TABLES[2025]["income"])]["count"].sum()
    out["r5_census"] = {"lighting_electric": float(nat.reindex(lit[:2]).sum() / nat.reindex(lit).sum()),
                        "families_not_using": float(nat.get("families_not_using_electricity", np.nan) / inc_total),
                        "villages": int(inc_total)}

    a2 = r24.join(reg[reg["wave"] == 2024].set_index("code")[["A2"]])["A2"].dropna().sort_values(ascending=False)
    top = a2.head(50)
    city = lambda c: int(c[2:4]) >= 71      # BPS codes cities 71 and above within a province
    out["a2_cities"] = {"top": len(top), "cities_in_top": int(sum(city(c) for c in top.index)),
                        "cities_overall": int(sum(city(c) for c in a2.index)), "regencies": int(len(a2)),
                        "zero": int((a2 == 0).sum())}

    readers = json.loads((OFF / "podes_readers.json").read_text())
    unread = {}
    for b in readers["books"]:
        if b.get("error") and b["code"] != "ID":
            unread.setdefault(str(b["wave"]), []).append(b["code"])
    cov = {}
    for w in (2021, 2024, 2025):
        u = pd.read_parquet(OFF / f"podes_units_{w}.parquet")
        cov[str(w)] = {"regencies": int((u["level"] == "regency").sum()),
                       "missing_books": [prov_names.get(m["code"], m["code"]) for m in readers["missing"]
                                         if m["wave"] == w],
                       "unreadable_books": [prov_names.get(c, c) for c in unread.get(str(w), [])]}
    # measures a read book does not give for any of its regencies (a table missing from the book or printed in a way
    # that could not be read), apart from what check 1 left out
    left = {(x["wave"], x["table"]): set(x["provinces"]) for x in
            json.loads((D / "check_R-1.json").read_text())["numbers"]["left_out"]}
    podes_inds = {"A1": "river", "A3": "courses", "B1": "credit", "B2": "income", "C1": "finance", "C2": "crime"}
    regs = pd.read_parquet(OFF / "regions.parquet")
    for w in config.WAVES:
        sw = reg[reg["wave"] == w].set_index("code")
        prov_of = regs[(regs["wave"] == w) & (regs["level"] == "regency")].set_index("code")["province_code"]
        units = pd.read_parquet(OFF / f"podes_units_{w}.parquet").set_index("code")
        desa = units["desa"].groupby(prov_of.reindex(units.index)).sum()
        unread = {}
        for k, key in podes_inds.items():
            g = sw[k].groupby(prov_of.reindex(sw.index))
            absent = [pc for pc, v in g if v.isna().all() and pc not in left.get((w, config.PODES_TABLES[w][key]), set())
                      and not (k == "C1" and desa.get(pc, 0) == 0)]      # C1 counts desa: none, nothing to read
            if absent:
                unread[k] = [prov_names.get(pc, pc) for pc in sorted(absent)]
        cov[str(w)]["measures_unread"] = unread
    out["coverage"] = cov

    r1 = json.loads((D / "check_R-1.json").read_text())["numbers"]
    words = {(w, t): k for w, spec in config.PODES_TABLES.items() for k, t in spec.items()}
    out["left_out"] = [{"wave": x["wave"], "table": x["table"],
                        "what": TABLE_WORDS.get(words.get((x["wave"], x["table"]), ""), x["table"]),
                        "provinces": ["all" if c == "ID" else prov_names.get(c, c) for c in x["provinces"]]}
                       for x in r1["left_out"]]

    (D / "after_results.json").write_text(json.dumps(out, indent=1, allow_nan=False))
    print(f"  [after] parts 2024 {parts['2024']}; split {parts['split_2024']['n']} of {parts['split_2024']['of']}; "
          f"renewables by part {out['renewables_by_part']}; item 166 top share {r5['electricity_service']['share_top']:.3f}; "
          f"A2 top 50 cities {out['a2_cities']['cities_in_top']}")


if __name__ == "__main__":
    main()
