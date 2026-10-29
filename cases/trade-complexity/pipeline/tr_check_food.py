"""Question 6: TR-6a and the measurement TR-M4.

    python3 -I pipeline/tr_check_food.py TR-6a|TR-M4

TR-6a's production figures come from data/revamp/inputs/production/production.csv (commodity, year, tonnes, source,
where): Kementan's own annual series for soybeans, corn, sugar and beef, and BPS's area-sampling survey (milled rice)
for rice, each read from a saved publication. The spec: not run if a figure it needs is not found in a saved Kementan
or BPS publication; Kementan's ratios are then quoted as published.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402
import tr_rules as R  # noqa: E402

ELNINO = ["cases/el-nino-rice/pipeline/definitions.py", "cases/el-nino-rice/web/src/data/summary.json",
          "cases/el-nino-rice/web/src/data/checks.json", "cases/el-nino-rice/web/src/data/mechanism.json"]


def kementan_idr() -> dict[tuple[str, int], float]:
    return {(r["commodity"], int(r["year"])): float(r["idr_pct"])
            for r in csv.DictReader(open(tc.INPUTS / "kementan" / "idr_2020_2022.csv"))}


def production() -> dict[tuple[str, int], dict]:
    p = tc.INPUTS / "production" / "production.csv"
    if not p.exists():
        return {}
    return {(r["commodity"], int(r["year"])): r for r in csv.DictReader(open(p))}


def compute_tr6a(imp_t: dict, exp_t: dict, prod_t: dict, kem: dict, years, extend) -> dict:
    """imp_t / exp_t / prod_t: (commodity, year) -> tonnes; kem: (commodity, year) -> Kementan's IDR (%)."""
    need = [(c, y) for c in tc.FOOD for y in years]
    missing = [k for k in need if prod_t.get(k) is None]
    if missing:
        return {"status": R.TR6A_LABELS[2], "missing_production": missing}
    if any(imp_t.get(k) is None or exp_t.get(k) is None for k in need):
        return {"status": "Not run: BPS's import or export records for 2020-2022 could not be had",
                "missing_trade": [k for k in need if imp_t.get(k) is None or exp_t.get(k) is None]}
    ours = {k: R.idr(imp_t[k], prod_t[k], exp_t[k]) for k in need}
    out = R.tr6a_outcome(ours, kem, tc.TR6A["tol_pts"])
    out["ours"] = ours
    if out["status"] == R.TR6A_LABELS[0]:
        ext = [(c, y) for c in tc.FOOD for y in extend]
        miss = [k for k in ext if prod_t.get(k) is None or imp_t.get(k) is None or exp_t.get(k) is None]
        out["extension"] = {k: R.idr(imp_t[k], prod_t[k], exp_t[k]) for k in ext if k not in miss}
        out["extension_missing"] = miss
    return out


def run_tr6a() -> dict:
    import tr_bps_data as bd
    years, extend = tc.TR6A["years"], tc.TR6A["extend"]
    prod = production()
    prod_t = {k: float(v["tonnes"]) for k, v in prod.items() if v.get("tonnes") not in ("", None)}
    imp_t, exp_t = {}, {}
    for c, codes in tc.FOOD.items():
        mi = bd.annual("M", codes, years + extend, "netweight_kg")
        xi = bd.annual("X", codes, years + extend, "netweight_kg")
        for y in years + extend:
            imp_t[(c, y)] = None if mi[y] is None else mi[y] / 1000.0
            exp_t[(c, y)] = None if xi[y] is None else xi[y] / 1000.0
    kem = kementan_idr()
    r = compute_tr6a(imp_t, exp_t, prod_t, kem, years, extend)
    status = r["status"]
    if status == R.TR6A_LABELS[2]:
        status += "; Kementan's ratios are quoted as published"
    return tc.record(
        "TR-6a", "Can we reproduce the official import-dependency ratios before extending them?",
        "Kementan's ratios for 2020-2022 (Analisis Komoditas Pangan Strategis 2023, Tables 3.1.2 and 3.1.3): soybeans, "
        "sugar, corn, beef and rice, 15 values. Ours: imports x 100 / (production + imports - exports). Imports and "
        "exports from BPS's 8-digit records (soybeans 1201, corn 1005, sugar 1701, beef 0201 + 0202, rice 1006). "
        "Production: Kementan's own annual series, and BPS's area-sampling survey (milled rice) for rice. Reproduced: "
        "all 15 within 3 points; our 2023-2025 ratios are then published. Otherwise not reproduced. Not run if a "
        "production figure it needs is not found in a saved Kementan or BPS publication.", status,
        inputs=tc.inputs_identity("kementan", "production", "bps_books", "bps_api_codes"),
        value={k: v for k, v in r.items() if k != "status"}, kementan_idr=kem,
        production_sources={f"{c} {y}": prod[(c, y)].get("source") for (c, y) in prod})


def rice_table_1043() -> dict[int, float]:
    """BPS statistics table 1043 (rice imports by origin, 2021-2025), its 'Jumlah' tonnes row (tr_inputs.py)."""
    return {int(r["year"]): float(r["tonnes"]) for r in csv.DictReader(open(tc.INPUTS / "bps_tables" /
                                                                            "rice_imports_1043.csv"))
            if r["tonnes"] not in ("", None)}


def run_trm4() -> dict:
    import tr_bps_data as bd
    years = tuple(range(2006, 2026))
    t = bd.annual("M", tc.FOOD["rice"], years, "netweight_kg")
    series = {y: (None if v is None else v / 1000.0) for y, v in t.items()}
    try:
        t1043 = rice_table_1043()
    except Exception as e:                                         # reported beside; the series stands without it
        t1043 = {"not read": str(e)[:200]}
    links = [tc.source_ref(tc.REPO / p) for p in ELNINO if (tc.REPO / p).exists()]
    return tc.record("TR-M4", "Rice imports and El Niño years (a measurement, not judged)",
                     "BPS's yearly rice imports, every year BPS publishes, beside the El Niño case's own onset years "
                     "and results (linked, not redone).", "Measured",
                     inputs=tc.inputs_identity("bps_books", "bps_api_codes"),
                     value={"rice_imports_tonnes": series, "bps_table_1043_tonnes": t1043},
                     elnino_case=links, notes=["years before 2006 are not in BPS's annual books on its site; 2026 is "
                                               "partial and left out"])


if __name__ == "__main__":
    for cid in sys.argv[1:]:
        {"TR-6a": run_tr6a, "TR-M4": run_trm4}[cid]()
