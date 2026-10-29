"""Question 2: TR-2a, TR-2b, TR-2c and the measurement TR-M2.

    python3 -I pipeline/tr_check_fuel.py TR-2a|TR-2b|TR-2c|TR-M2
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402
import tr_rules as R  # noqa: E402


# ── TR-2a ────────────────────────────────────────────────────────────────────────────────────────────────────
def gasoil_mkl() -> dict[int, float]:
    rows = csv.DictReader(open(tc.INPUTS / "heesi" / "gasoil_imports.csv"))
    return {int(r["year"]): float(r["thousand_kl"]) / 1000.0 for r in rows}


def compute_tr2a(gasoil: dict[int, float], biodiesel: dict[int, float]) -> dict:
    yrs = R.tr2a_years(gasoil, biodiesel, tc.TR2A["steps"], tc.TR2A["half"])
    n = sum(1 for y in yrs if y["counts"])
    return {"status": R.tr2a_outcome(n, tc.TR2A["replaced"], tc.TR2A["some"]), "n_counting": n, "years": yrs}


def run_tr2a() -> dict:
    r = compute_tr2a(gasoil_mkl(), tc.BIODIESEL_MKL)
    usda = {}
    p = tc.INPUTS / "usda" / "biodiesel_consumption.csv"
    if p.exists():
        cons = {int(x["year"]): float(x["million_litres"]) / 1000.0 for x in csv.DictReader(open(p))}
        ru = compute_tr2a(gasoil_mkl(), cons)
        usda = {"status": ru["status"], "n_counting": ru["n_counting"], "years": ru["years"],
                "note": "USDA's consumption (million litres / 1000 = million kL) in place of ESDM's figures; 2025 is "
                        "USDA's forecast"}
    return tc.record(
        "TR-2a", "Did biodiesel replace imported diesel?",
        "ESDM's handbook (HEESI, the latest edition holding each year), gasoil imports, table 6.2.6, million kL; ESDM's "
        "year-end domestic biodiesel figures as fuel-food.md 3.2 lists them. Blend-step years 2018, 2019, 2020, 2023 "
        "and 2025. A year counts if gasoil imports fell from the year before by at least half the rise in biodiesel "
        "use. Biodiesel replaced imported diesel: 4 or 5 of the 5 years count. Only in some blend-step years: 2 or 3. "
        "Diesel imports did not fall with the blend steps: 0 or 1.", r["status"],
        inputs=tc.inputs_identity("heesi", "usda"), value={"n_counting": r["n_counting"], "years": r["years"]},
        reported={"biodiesel_million_kl": tc.BIODIESEL_MKL,
                  "note_2024": "ESDM's 2024 figure is production, the only one ESDM gives for that year",
                  "supply_identity": "not computed here: HEESI's refinery output (6.2.5), blended-diesel sales (6.2.4) "
                                     "and gasoil exports were not transcribed; reported beside on the page from the "
                                     "handbook", "usda_series_in_place_of_esdm": usda})


# ── TR-2b ────────────────────────────────────────────────────────────────────────────────────────────────────
def migas(name: str) -> dict[int, dict[str, float]]:
    out = {}
    for r in csv.DictReader(open(tc.INPUTS / "bps_tables" / f"{name}.csv")):
        out[int(r["year"])] = {k: (float(v) if v not in ("", None) else None) for k, v in r.items() if k != "year"}
    return out


def compute_tr2b(val: dict, wt: dict, years) -> dict:
    v = {"crude": {y: val[y]["crude_m"] for y in val}, "products": {y: val[y]["products_m"] for y in val}}
    q = {"crude": {y: wt[y]["crude_m"] for y in wt}, "products": {y: wt[y]["products_m"] for y in wt}}
    rows = R.price_volume(v, q, years)
    out = R.tr2b_outcome(rows, tc.TR2B["mostly"])
    out["rows"] = rows
    out["by_group"] = {k: R.tr2b_outcome(R.price_volume({k: v[k]}, {k: q[k]}, years), tc.TR2B["mostly"])
                       for k in ("crude", "products")}
    return out


def _corr(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((x - mb) ** 2 for x in b))
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb) if sa and sb else None


def run_tr2b() -> dict:
    val, wt = migas("migas_value"), migas("migas_weight")
    years = tc.TR2B["years"]
    gas_zero = all((val[y]["gas_m"] or 0) == 0 for y in range(years[0] - 1, years[-1] + 1))
    r = compute_tr2b(val, wt, years)
    exports = {}
    for k in ("crude", "products", "gas"):
        exports[k] = R.tr2b_outcome(R.price_volume({k: {y: val[y][f"{k}_x"] for y in val}},
                                                   {k: {y: wt[y][f"{k}_x"] for y in wt}}, years), tc.TR2B["mostly"])
    crude = {int(r["year"]): float(r["usd_per_barrel"])
             for r in csv.DictReader(open(tc.INPUTS / "heesi" / "crude_price_average.csv"))}
    bal = {y: sum((val[y][f"{k}_x"] or 0) - (val[y][f"{k}_m"] or 0) for k in ("crude", "products", "gas"))
           for y in years}
    oil_t = {y: sum((wt[y][f"{k}_x"] or 0) - (wt[y][f"{k}_m"] or 0) for k in ("crude", "products")) for y in years}
    return tc.record(
        "TR-2b", "Is the oil-and-gas import bill mostly a price story?",
        "BPS tables 1004 (value, US$ million, CIF) and 1003 (weight, thousand tonnes): imports of crude oil and of oil "
        "products. u = value / weight per group and year. P_t = sum (u_t - u_t-1) q_t-1; V_t = sum (q_t - q_t-1) "
        "u_t-1; the remainder is reported. t = 2009-2025 (17). Mostly a price story: |P| > |V| in at least 12 years. "
        "Mostly a volume story: |V| > |P| in at least 12. Otherwise price and volume both.", r["status"],
        inputs=tc.inputs_identity("bps_tables", "heesi"),
        value={"n_price": r["n_price"], "n_volume": r["n_volume"], "n_years": r["n_years"], "years": r["rows"]},
        reported={"crude_and_products_apart": r["by_group"], "exports": exports,
                  "gas_imports_zero_in_value_2008_2025": gas_zero,
                  "correlation_balance_vs_oil_deficit_tonnes": _corr([bal[y] for y in years], [oil_t[y] for y in years]),
                  "correlation_balance_vs_crude_price": _corr([bal[y] for y in years], [crude[y] for y in years])
                  if all(y in crude for y in years) else None})


# ── TR-2c ────────────────────────────────────────────────────────────────────────────────────────────────────
def compute_tr2c_part(monthly: dict[tuple[int, int], float], months: list[tuple[int, int]], base_years,
                      corn=False) -> dict:
    """monthly: (year, month) -> tonnes on the listed lines. Base: the same months' average over the base years."""
    recorded = sum(monthly.get(m, 0.0) for m in months)
    base = sum(monthly.get((by, mo), 0.0) for by in base_years for _, mo in months) / len(base_years)
    return R.tr2c_outcome(recorded, base, corn=corn, share=tc.TR2C["share"])


def run_tr2c() -> dict:
    import tr_bps_data as bd
    lines = json.loads((tc.INPUTS / "tr2c_lines" / "lines.json").read_text())
    listed = {k: tuple(c["code"] for c in v if c["included"]) for k, v in lines["lines"].items()}
    d = bd.api_codes()
    m = d[(d.flow == "M") & (d.month > 0)]
    present = bd.months_complete("M")

    def series(codes):
        s = m[m.code.isin(codes)].groupby(["year", "month"]).netweight_kg.sum() / 1000.0
        return {(int(y), int(mo)): float(v) for (y, mo), v in s.items()}
    parts = {}
    # diesel: July 2026 to the latest month BPS has published (at least three)
    y0, m0 = tc.TR2C["diesel_from"]
    dmonths = [(y0, mo) for mo in present.get(y0, []) if mo >= m0]
    if len(dmonths) >= tc.TR2C["diesel_min_months"]:
        parts["diesel"] = {**compute_tr2c_part(series(listed["diesel"]), dmonths, tc.TR2C["base_years"]),
                           "months": dmonths}
    else:
        parts["diesel"] = {"status": f"Not scored at the run: BPS has published {len(dmonths)} month(s) from July "
                                     f"2026; scored once, by hand, when it has published three",
                           "months": dmonths}
    ry = tc.TR2C["rice_year"]
    rmonths = [(ry, mo) for mo in range(1, 13)]
    if present.get(ry, []) == list(range(1, 13)):
        parts["rice"] = {**compute_tr2c_part(series(listed["rice"]), rmonths, tc.TR2C["base_years"]),
                         "months": "January-December 2025"}
    else:
        parts["rice"] = {"status": "Not run: BPS's monthly import records do not cover January-December 2025"}
    stmt = tc.INPUTS / "tr2c_corn_statement" / "statement.json"
    if stmt.exists():
        parts["corn"] = {**compute_tr2c_part(series(listed["corn"]), rmonths, tc.TR2C["base_years"], corn=True),
                         "statement": json.loads(stmt.read_text())}
    else:
        parts["corn"] = {"status": "Not run: the minister's statement that feed corn was not imported in 2025 was not "
                                   "found in a saved, citable source before the run (spec)"}
    status = "; ".join(f"{k}: {v['status']}" for k, v in parts.items())
    return tc.record(
        "TR-2c", "Do the import records match the official 'no imports' statements, on their own terms?",
        "Runs if BPS's monthly 8-digit import records cover the months. Lines listed from the tariff book's "
        "descriptions before any value is read. Months: diesel, July 2026 to the latest month BPS has published at "
        "the run (at least three); rice and corn, January-December 2025. Base: the same months' average over 2023 and "
        "2024, on the same lines. Consistent with the record: recorded imports at most 5% of the base. Otherwise the "
        "record shows imports on these lines, with the tonnes and the share.", status,
        inputs=tc.inputs_identity("tr2c_lines", "bps_api_codes"),
        value=parts, lines=lines, statements={"diesel": tc.TR2C["diesel_statement"], "rice": tc.TR2C["rice_statement"]},
        months_present_at_the_run=present)


# ── TR-M2 ────────────────────────────────────────────────────────────────────────────────────────────────────
def run_trm2() -> dict:
    val = migas("migas_value")
    claims = list(csv.DictReader(open(tc.INPUTS / "claims" / "esdm_savings_claims.csv")))
    cm = tc.read_json(tc.INPUTS / "claims" / "manifest.json")
    return tc.record(
        "TR-M2", "The fuel bill and the savings claims, side by side (a measurement, not judged)",
        "BPS's oil-and-gas imports by year; ESDM's diesel import volumes; ESDM's foreign-exchange savings claims as one "
        "named series; the Bank Indonesia working paper's comparison (the authors' views). Each labelled with what it "
        "counts.", "Measured", inputs=tc.inputs_identity("bps_tables", "heesi", "claims"),
        value={"bps_oil_gas_imports_musd_cif": {y: sum((val[y][k] or 0) for k in ("crude_m", "products_m", "gas_m"))
                                                for y in sorted(val)},
               "esdm_gasoil_imports_million_kl": gasoil_mkl(), "esdm_savings_claims": claims,
               "bank_indonesia_wp_05_2025": cm.get("bi_working_paper")},
        labels={"bps": "BPS customs records, imports at CIF value", "esdm_gasoil": "ESDM handbook table 6.2.6, gasoil "
                "imports, volume", "claims": "gross import-bill savings as ESDM states them; method not published",
                "bi_wp": "Bank Indonesia working paper WP/05/2025, the authors' views, not BI's"})


if __name__ == "__main__":
    for cid in sys.argv[1:]:
        {"TR-2a": run_tr2a, "TR-2b": run_tr2b, "TR-2c": run_tr2c, "TR-M2": run_trm2}[cid]()
