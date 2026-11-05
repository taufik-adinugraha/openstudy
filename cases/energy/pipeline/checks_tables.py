#!/usr/bin/env python3
"""EN-5, EN-6a, EN-6b and EN-6c, as frozen in spec/energy-2026-11.md. Table-sized: runs on the laptop.

EN-5:  clean capacity built 2021-2025 (EBTKE) against RUPTL 2021-2030's path for the same years. Delivered if at least 70%.
EN-6a: PLN's coal cost per kWh, plus the gap between the benchmark and US$70 at the low end of the grade range, against
       solar's 6.95-cent ceiling. Coal would cost more if above the ceiling in at least 4 of the 7 years 2019-2025.
EN-6b: 2024 reserve margin against clean capacity added 2020-2024 as a share of 2020 capacity, PLN and non-PLN.
       Consistent with the reason if the rank correlation is at or below -0.3, over at least 15 provinces.
EN-6c: fossil fuel cost per kWh by PLN unit against the same clean additions. Consistent if the rank correlation is at least 0.3.

Inputs are pipeline/inputs/*.csv, each row with its source and raw text. No network use.
DECISIONS holds every point the spec leaves open, set to the literal reading until an amendment is recorded. The commit fixes them.

Run:      uv run --no-project --python 3.12 --with pandas python -I cases/energy/pipeline/checks_tables.py
Selftest: the same with --selftest. It uses made-up numbers only, and reads only the column names of the real inputs."""
import json, subprocess, sys, tempfile
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
CASE = ROOT / "cases/energy"
INP = CASE / "pipeline/inputs"
OUT = CASE / "data/checks"

DECISIONS = {
    "en5_plan_clean_types": ["PLTP", "PLTM", "PLTA", "PS", "PLTS", "PLT Lain", "PLT EBT Base"],  # the plan's own EBT group, which sums to its 20.9 GW. Leaving out "PS" is the other reading
    "en5_report_same_scope": True,  # adds the PLN-system stock change beside the outcome, as information. The outcome stays EBTKE's (Amendment A2)
    "en6a_floor_gap_at_zero": True,  # 2020's benchmark is below the cap, so the cap did not bind and nothing is added. False would subtract
    "en6b_margin_basis": "annex_peak_2025",  # the annex's capacity over each province's 2025 forecast peak (Amendment A2). Printed margins reach only 13 units; they are reported beside
    "en6b_share_denominator": "total_capacity_2020",  # all plants in 2020. The other reading: "clean_capacity_2020"
    "en6c_denominator": "table23_own_leased",  # own and leased plants' output, the plants whose fuel Table 24 counts (Amendment A2). Table 26 also holds purchased IPP output; reported beside
    "en6c_gas_price_factor": 1000,  # Table 25 prints Rp/MMSCF, but the figures only make sense as thousand Rp per MMSCF (Rp per MSCF)
    "en6c_missing_gas_price": "luar_jawa",  # no gas price printed for Papua or NTB: use the printed Luar Jawa average. The other: "drop_gas"
    "en6c_sulselbar_oil_price": "printed",  # 5,583.83 Rp/litre looks like a slip, but a printed price stands (Amendment A2). The Luar Jawa average is reported beside
}

MARK_EN5, MARK_EN6A_YEARS, MARK_EN6B, MIN_EN6B, MARK_EN6C = 0.70, 4, -0.3, 15, 0.3
EN5_YEARS = [2021, 2022, 2023, 2024, 2025]
EN6A_YEARS = list(range(2019, 2026))
CLEAN_2020_ALL = ["plta", "pltm", "pltmh", "pltb", "pltbg", "pltbm", "pltbn", "pltp", "plts", "pltsa", "plt_hybrid"]
CLEAN_2020_PLN = ["plta", "pltm", "pltmh", "pltb", "pltbg", "pltbm", "pltp", "plts"]
CLEAN_2024 = ["plta_m", "pltb", "plt_bio", "pltp", "plts"]  # not PLTGB (coal gasification) or PLT Lain (EBTKE's table 3.9 groups them as gasification and waste heat)
SULSELBAR = "UID Sulawesi Selatan, Tenggara dan Barat"
FOSSIL_T23 = ["own_pltu", "own_pltg", "own_pltgu", "own_pltd", "own_pltmg", "leased_pltd", "leased_pltmg", "leased_pltg", "leased_pltgu", "leased_pltu"]

SCHEMA = {
    "en5_plan_ruptl2021.csv": ["type"] + [f"mw_{y}" for y in EN5_YEARS],
    "en5_built_ebtke.csv": ["type", "clean"] + [f"mw_{y}" for y in EN5_YEARS],
    "en5_pln_system_stock.csv": ["year", "kind", "total_mw"],
    "en6a_hba.csv": ["year", "hba_usd_per_ton"],
    "en6a_exchange_rate.csv": ["year", "rp_per_usd"],
    "en6a_coal_burned.csv": ["year", "coal_ton"],
    "en6a_coal_generated.csv": ["year", "coal_gwh"],
    "en6a_pltu_cost.csv": ["year", "pltu_cost_rp_per_kwh", "table67_pltu_million_rp", "table57_pltu_gwh"],
    "en6a_constants.csv": ["name", "value"],
    "en6b_margin_table590.csv": ["region", "dmn_mw", "peak_mw", "margin_pct_printed"],
    "en6b_margin_annex.csv": ["province", "dmn_used_mw", "peak_2024_mw", "peak_2025_forecast_mw"],
    "en6b_capacity_2020_all.csv": ["province", "total_printed"] + CLEAN_2020_ALL,
    "en6b_capacity_2020_pln.csv": ["province"] + CLEAN_2020_PLN,
    "en6b_capacity_2024_all.csv": ["province", "total_printed"] + CLEAN_2024,
    "en6b_capacity_2024_pln.csv": ["province"] + CLEAN_2024,
    "en6_unit_map.csv": ["province_2024", "province_2020", "en6b_unit", "en6b_unit_annex", "en6c_unit"],
    "en6c_unit_rows.csv": ["en6c_unit", "table_unit", "price_unit"],
    "en6c_fuel_use.csv": ["unit", "oil_total_kl", "coal_ton", "gas_mmscf"],
    "en6c_fuel_price.csv": ["unit", "oil_avg_rp_l", "coal_rp_kg", "gas_printed_rp_per_mmscf"],
    "en6c_fuel_output.csv": ["unit", "oil_subtotal_gwh", "coal_gwh", "gas_gwh"],
    "en6c_output_by_plant_type.csv": ["unit"] + FOSSIL_T23,
}


def commit() -> str:
    return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def read(inp: Path, name: str) -> pd.DataFrame:
    return pd.read_csv(inp / name, usecols=SCHEMA[name])


def rank_corr(x: pd.Series, y: pd.Series) -> float:
    return round(float(x.rank().corr(y.rank())), 9)  # rounded so that binary noise cannot decide a tie with the mark


def rounded(v, n=3):
    return None if v is None or pd.isna(v) else round(float(v), n)


def en5(inp: Path, dec: dict) -> dict:
    if not (inp / "en5_plan_ruptl2021.csv").exists():
        return {"id": "EN-5", "outcome": "dropped: RUPTL 2021-2030's table could not be found", "commit": commit()}
    plan = read(inp, "en5_plan_ruptl2021.csv")
    plan = plan[plan.type.isin(dec["en5_plan_clean_types"])]
    built = read(inp, "en5_built_ebtke.csv")
    built = built[built.clean.astype(str) == "1"]
    planned = {y: float(plan[f"mw_{y}"].sum()) for y in EN5_YEARS}
    done = {y: float(built[f"mw_{y}"].sum()) for y in EN5_YEARS}
    p, b = sum(planned.values()), sum(done.values())
    share = b / p
    r = {"id": "EN-5", "window": "2021-2025", "planned_mw_by_year": {str(y): rounded(v, 1) for y, v in planned.items()}, "built_mw_by_year": {str(y): rounded(v, 1) for y, v in done.items()},
         "planned_total_mw": rounded(p, 1), "built_total_mw": rounded(b, 1), "share_delivered": rounded(share), "mark": MARK_EN5, "outcome": "delivered" if share >= MARK_EN5 else "not delivered",
         "plan_source": "RUPTL 2021-2030 Table 5.53, Total block; PLN and IPP on PLN's systems, no rooftop", "built_source": "EBTKE Laporan Kinerja 2025 Figure 3.4; all owners, with rooftop and own-use plants",
         "plan_types_counted": dec["en5_plan_clean_types"], "decisions": {k: dec[k] for k in ("en5_plan_clean_types", "en5_report_same_scope")}, "commit": commit()}
    if dec["en5_report_same_scope"]:
        s = read(inp, "en5_pln_system_stock.csv").groupby("year").total_mw.sum()
        r["same_scope_information_only"] = {"pln_system_clean_mw_2020": rounded(s[2020], 1), "pln_system_clean_mw_2025": rounded(s[2025], 1), "net_added_mw": rounded(s[2025] - s[2020], 1), "share_of_plan": rounded((s[2025] - s[2020]) / p),
                                            "source": "RUPTL 2025-2034 Table 4.19 for 2020; HEESI 2025 Table 6.4.1B PLN block for 2025. Net of retirements and reclassification"}
    return r


def en6a(inp: Path, dec: dict) -> dict:
    c = read(inp, "en6a_constants.csv").set_index("name").value
    cap, grade, ceiling = float(c["coal_cap_usd_per_ton"]), float(c["grade_factor_low"]), float(c["solar_ceiling_cents_per_kwh"])
    m = read(inp, "en6a_hba.csv")
    for name in ("en6a_exchange_rate.csv", "en6a_coal_burned.csv", "en6a_coal_generated.csv", "en6a_pltu_cost.csv"):
        m = m.merge(read(inp, name), on="year", how="outer")
    m = m[m.year.isin(EN6A_YEARS)].sort_values("year")
    if m.year.tolist() != EN6A_YEARS or m.isna().any().any():
        raise SystemExit("EN-6a needs all seven years, 2019-2025, in every input")
    m["gap_usd_per_ton"] = m.hba_usd_per_ton - cap
    if dec["en6a_floor_gap_at_zero"]:
        m["gap_usd_per_ton"] = m.gap_usd_per_ton.clip(lower=0)
    m["scaled_gap_usd_per_ton"] = m.gap_usd_per_ton * grade
    m["coal_kg_per_kwh"] = m.coal_ton * 1000 / (m.coal_gwh * 1e6)
    m["adder_cents_per_kwh"] = m.scaled_gap_usd_per_ton * m.coal_kg_per_kwh / 1000 * 100
    m["cost_cents_per_kwh"] = m.pltu_cost_rp_per_kwh / m.rp_per_usd * 100
    m["uncapped_cents_per_kwh"] = m.cost_cents_per_kwh + m.adder_cents_per_kwh
    m["above_ceiling"] = m.uncapped_cents_per_kwh.round(9) > ceiling  # rounded so that binary noise cannot decide a tie
    m["crosscheck_table67_over_table57_rp_per_kwh"] = m.table67_pltu_million_rp / m.table57_pltu_gwh
    years = int(m.above_ceiling.sum())
    cols = ["hba_usd_per_ton", "gap_usd_per_ton", "scaled_gap_usd_per_ton", "coal_kg_per_kwh", "adder_cents_per_kwh", "pltu_cost_rp_per_kwh", "rp_per_usd", "cost_cents_per_kwh", "uncapped_cents_per_kwh", "crosscheck_table67_over_table57_rp_per_kwh"]
    by_year = [{"year": int(r.year), **{k: rounded(getattr(r, k)) for k in cols}, "above_ceiling": bool(r.above_ceiling)} for r in m.itertuples()]
    return {"id": "EN-6a", "by_year": by_year, "years_above_ceiling": years, "years": len(m), "ceiling_cents_per_kwh": ceiling, "cap_usd_per_ton": cap, "grade_factor": grade, "mark_years": MARK_EN6A_YEARS,
            "outcome": "coal would cost more" if years >= MARK_EN6A_YEARS else "coal would not cost more in most years", "decisions": {"en6a_floor_gap_at_zero": dec["en6a_floor_gap_at_zero"]}, "commit": commit()}


def capacity(inp: Path) -> pd.DataFrame:
    um = read(inp, "en6_unit_map.csv")
    to2020 = um.set_index("province_2024").province_2020
    a20, p20 = read(inp, "en6b_capacity_2020_all.csv").set_index("province"), read(inp, "en6b_capacity_2020_pln.csv").set_index("province")
    a24, p24 = read(inp, "en6b_capacity_2024_all.csv"), read(inp, "en6b_capacity_2024_pln.csv")
    a24["province_2020"], p24["province_2020"] = a24.province.map(to2020), p24.province.map(to2020)
    a24g, p24g = a24.groupby("province_2020")[CLEAN_2024 + ["total_printed"]].sum(), p24.groupby("province_2020")[CLEAN_2024].sum()
    df = pd.DataFrame({"total_2020": a20.total_printed, "clean_2020": a20[CLEAN_2020_ALL].sum(axis=1), "pln_clean_2020": p20[CLEAN_2020_PLN].sum(axis=1)})
    df["clean_2024"], df["pln_clean_2024"], df["total_2024"] = a24g[CLEAN_2024].sum(axis=1), p24g[CLEAN_2024].sum(axis=1), a24g.total_printed
    if df.isna().any().any():
        raise SystemExit("a province in the unit map has no capacity row")
    return df


def additions(inp: Path, unit_col: str, dec: dict) -> pd.DataFrame:
    """Clean capacity added 2020-2024 by unit, as a share of the unit's 2020 capacity. Net change, so reclassified plants can make it negative."""
    um = read(inp, "en6_unit_map.csv").drop_duplicates("province_2020").set_index("province_2020")[unit_col]
    g = capacity(inp).groupby(um).sum()
    g["added_mw"] = g.clean_2024 - g.clean_2020
    g["pln_added_mw"] = g.pln_clean_2024 - g.pln_clean_2020
    g["non_pln_added_mw"] = g.added_mw - g.pln_added_mw
    base = g.total_2020 if dec["en6b_share_denominator"] == "total_capacity_2020" else g.clean_2020
    g["added_share"] = g.added_mw / base
    return g


def margins(inp: Path, dec: dict) -> tuple:
    """2024 reserve margin by unit. RUPTL's formula throughout: capacity over peak, less one (p. II-13, footnote 17)."""
    basis = dec["en6b_margin_basis"]
    annex = read(inp, "en6b_margin_annex.csv")
    um = read(inp, "en6_unit_map.csv").drop_duplicates("province_2020").set_index("province_2020")
    if basis == "table590_plus_sumatra_2024":
        t = read(inp, "en6b_margin_table590.csv")
        t = t[t.region != "Jawa-Bali"]
        printed = pd.DataFrame({"dmn_mw": t.dmn_mw.values, "peak_mw": t.peak_mw.values, "margin_pct": t.margin_pct_printed.values, "margin_source": "printed, RUPTL Table 5.90"}, index=t.region.values)
        wanted = set(um.en6b_unit.dropna()) - set(printed.index)
        a = annex[annex.province.isin(wanted)].dropna(subset=["peak_2024_mw", "dmn_used_mw"])
        derived = pd.DataFrame({"dmn_mw": a.dmn_used_mw.values, "peak_mw": a.peak_2024_mw.values, "margin_source": "derived, RUPTL annex table .3 total over the annex text's 2024 peak"}, index=a.province.values)
        derived["margin_pct"] = (derived.dmn_mw / derived.peak_mw - 1) * 100
        return pd.concat([printed, derived]), "en6b_unit"
    col = {"annex_2024": "peak_2024_mw", "annex_peak_2025": "peak_2025_forecast_mw"}[basis]
    a = annex.dropna(subset=[col]).copy()
    a["unit"] = a.province.map(um.en6b_unit_annex)
    g = a.groupby("unit").agg(dmn_mw=("dmn_used_mw", "sum"), peak_mw=(col, "sum"))
    g = g[g.dmn_mw > 0]
    g["margin_pct"] = (g.dmn_mw / g.peak_mw - 1) * 100
    g["margin_source"] = f"derived, RUPTL annex table .3 total over {col}"
    return g, "en6b_unit_annex"


def en6b(inp: Path, dec: dict) -> dict:
    mg, unit_col = margins(inp, dec)
    add = additions(inp, unit_col, dec)
    m = mg.join(add, how="inner")
    rho = rank_corr(m.margin_pct, m.added_share)
    n, below = len(m), len(m) < MIN_EN6B
    cols = ["dmn_mw", "peak_mw", "margin_pct", "clean_2020", "clean_2024", "total_2020", "added_mw", "pln_added_mw", "non_pln_added_mw", "added_share"]
    units = [{"unit": str(u), "margin_source": r.margin_source, **{k: rounded(r[k]) for k in cols}} for u, r in m.sort_index().iterrows()]
    return {"id": "EN-6b", "rank_correlation": rounded(rho), "units_used": n, "mark": MARK_EN6B, "minimum_units": MIN_EN6B, "units_below_minimum": below,
            "outcome": "consistent with the reason" if (not below and rho <= MARK_EN6B) else "no pattern across provinces", "units": units,
            "decisions": {k: dec[k] for k in ("en6b_margin_basis", "en6b_share_denominator")}, "commit": commit()}


def fossil_cost(inp: Path, dec: dict) -> tuple:
    """Fuel cost per kWh by PLN unit: Table 24 quantities times Table 25 prices, over fossil output."""
    rows = read(inp, "en6c_unit_rows.csv")
    use = read(inp, "en6c_fuel_use.csv").set_index("unit")
    price = read(inp, "en6c_fuel_price.csv").set_index("unit")
    out = read(inp, "en6c_fuel_output.csv").set_index("unit")
    typ = read(inp, "en6c_output_by_plant_type.csv").set_index("unit")
    luar = price.loc["Luar Jawa"]
    rec, notes = [], []
    for r in rows.itertuples():
        u, p, o = use.loc[r.table_unit], price.loc[r.price_unit], out.loc[r.table_unit]
        oil_price, coal_price, gas_price = p.oil_avg_rp_l, p.coal_rp_kg, p.gas_printed_rp_per_mmscf
        gas_mmscf, gas_gwh = u.gas_mmscf, o.gas_gwh
        if r.table_unit == SULSELBAR and dec["en6c_sulselbar_oil_price"] == "luar_jawa":
            oil_price = luar.oil_avg_rp_l
            notes.append(f"{r.table_unit}: oil at the Luar Jawa average")
        if gas_mmscf > 0 and gas_price == 0:
            if dec["en6c_missing_gas_price"] == "luar_jawa":
                gas_price = luar.gas_printed_rp_per_mmscf
                notes.append(f"{r.table_unit}: gas at the Luar Jawa average, none printed")
            else:
                gas_mmscf, gas_gwh = 0, 0
                notes.append(f"{r.table_unit}: gas dropped from cost and output, no price printed")
        if (u.coal_ton > 0 and coal_price == 0) or (u.oil_total_kl > 0 and oil_price == 0):
            raise SystemExit(f"no price for a fuel used at {r.table_unit}")
        cost = u.oil_total_kl * 1000 * oil_price + u.coal_ton * 1000 * coal_price + gas_mmscf * gas_price * dec["en6c_gas_price_factor"]
        if dec["en6c_denominator"] == "table26":
            gwh = o.oil_subtotal_gwh + o.coal_gwh + gas_gwh
        else:
            gwh = float(typ.loc[r.table_unit, FOSSIL_T23].sum())
        rec.append({"unit": r.en6c_unit, "cost_rp": cost, "fossil_gwh": gwh, "table26_gwh": o.oil_subtotal_gwh + o.coal_gwh + o.gas_gwh})
    g = pd.DataFrame(rec).groupby("unit").sum()
    usable = g[(g.cost_rp > 0) & (g.fossil_gwh > 0)].copy()
    usable["cost_rp_per_kwh"] = usable.cost_rp / (usable.fossil_gwh * 1e6)
    natl = out.loc["Indonesia"]
    coverage = g.table26_gwh.sum() / (natl.oil_subtotal_gwh + natl.coal_gwh + natl.gas_gwh)
    return usable, sorted(set(g.index) - set(usable.index)), notes, coverage


def en6c(inp: Path, dec: dict) -> dict:
    cost, no_fuel, notes, coverage = fossil_cost(inp, dec)
    m = cost.join(additions(inp, "en6c_unit", dec), how="inner")
    rho = rank_corr(m.cost_rp_per_kwh, m.added_share)
    cols = ["cost_rp_per_kwh", "fossil_gwh", "clean_2020", "clean_2024", "total_2020", "added_mw", "pln_added_mw", "non_pln_added_mw", "added_share"]
    units = [{"unit": str(u), **{k: rounded(r[k]) for k in cols}} for u, r in m.sort_index().iterrows()]
    return {"id": "EN-6c", "rank_correlation": rounded(rho), "units_used": len(m), "mark": MARK_EN6C, "outcome": "consistent" if rho >= MARK_EN6C else "no pattern", "units": units,
            "units_without_fossil_fuel": no_fuel, "share_of_all_fossil_gwh_in_these_rows": rounded(coverage), "price_notes": notes,
            "decisions": {k: dec[k] for k in ("en6b_share_denominator", "en6c_denominator", "en6c_gas_price_factor", "en6c_missing_gas_price", "en6c_sulselbar_oil_price")}, "commit": commit()}


def run(inp: Path, out: Path, dec: dict, echo: bool = True) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    results = {}
    for f in (en5, en6a, en6b, en6c):
        r = f(inp, dec)
        if r["id"] == "EN-6b":
            o = en6b(inp, dict(dec, en6b_margin_basis="table590_plus_sumatra_2024"))
            r["information_only"] = {"printed_2024_margins_and_sumatra": {"rank_correlation": o["rank_correlation"], "units_used": o["units_used"]}}
        if r["id"] == "EN-6c":
            a, b = en6c(inp, dict(dec, en6c_denominator="table26")), en6c(inp, dict(dec, en6c_sulselbar_oil_price="luar_jawa"))
            r["information_only"] = {"table26_output": {"rank_correlation": a["rank_correlation"], "units_used": a["units_used"]}, "sulselbar_oil_at_luar_jawa_average": {"rank_correlation": b["rank_correlation"], "units_used": b["units_used"]}}
        results[r["id"]] = r
        (out / f"{r['id']}.json").write_text(json.dumps(r, indent=1))
        if echo:
            print(json.dumps(r))
    return results


# ---------------------------------------------------------------- selftest: made-up numbers only


def put(d: Path, name: str, rows: list) -> None:
    df = pd.DataFrame(rows)
    missing = set(SCHEMA[name]) - set(df.columns)
    assert not missing, f"selftest table {name} lacks {missing}"
    df.to_csv(d / name, index=False)


def fake_inputs(d: Path, plan_each=100.0, built_each=70.0, above=4, n_sumatra=11, sign=1) -> None:
    """Writes a complete made-up input set. Every value here is invented."""
    ys = {f"mw_{y}": 0 for y in EN5_YEARS}
    plan = [dict(type="PLTU", **{**ys, **{f"mw_{y}": 999.0 for y in EN5_YEARS}}), dict(type="Jumlah", **{**ys, **{f"mw_{y}": 9999.0 for y in EN5_YEARS}})]
    plan += [dict(type="PLTS", **{f"mw_{y}": plan_each - 10 for y in EN5_YEARS}), dict(type="PS", **{f"mw_{y}": 10.0 for y in EN5_YEARS})]
    put(d, "en5_plan_ruptl2021.csv", plan)
    put(d, "en5_built_ebtke.csv", [dict(type="Surya", clean=1, **{f"mw_{y}": built_each for y in EN5_YEARS}), dict(type="Gas Batubara", clean=0, **{f"mw_{y}": 500.0 for y in EN5_YEARS}), dict(type="Total", clean="total", **{f"mw_{y}": 9999.0 for y in EN5_YEARS})])
    put(d, "en5_pln_system_stock.csv", [dict(year=2020, kind="solar", total_mw=100.0), dict(year=2025, kind="solar", total_mw=350.0)])
    # EN-6a: `above` years at 500 Rp with a large gap, the rest with no gap
    hba, fx, burned, gen, cost = [], [], [], [], []
    for i, y in enumerate(EN6A_YEARS):
        hba.append(dict(year=y, hba_usd_per_ton=170.0 if i < above else 60.0))
        fx.append(dict(year=y, rp_per_usd=10000.0))
        burned.append(dict(year=y, coal_ton=60_000_000.0))
        gen.append(dict(year=y, coal_gwh=100_000.0))
        cost.append(dict(year=y, pltu_cost_rp_per_kwh=500.0, table67_pltu_million_rp=50_000_000.0, table57_pltu_gwh=100_000.0))
    put(d, "en6a_hba.csv", hba), put(d, "en6a_exchange_rate.csv", fx), put(d, "en6a_coal_burned.csv", burned), put(d, "en6a_coal_generated.csv", gen), put(d, "en6a_pltu_cost.csv", cost)
    put(d, "en6a_constants.csv", [dict(name="coal_cap_usd_per_ton", value=70), dict(name="grade_factor_low", value=0.65), dict(name="solar_ceiling_cents_per_kwh", value=6.95)])
    # EN-6b: five regions from provinces J1..J6 (J5 and J6 share R5), plus Sumatra-like provinces P00.., and N1 that has no 2024 peak
    regs = [("R1", ["J1"]), ("R2", ["J2"]), ("R3", ["J3"]), ("R4", ["J4"]), ("R5", ["J5", "J6"])]
    t590, annex, um, all20, pln20, all24, pln24 = [], [], [], [], [], [], []

    def clean_row(mw):
        return {c: (mw if c == "plta" else 0.0) for c in CLEAN_2020_ALL}

    def add_province(name, unit, unit_annex, c6, added):
        um.append(dict(province_2024=name, province_2020=name, en6b_unit=unit, en6b_unit_annex=unit_annex, en6c_unit=c6))
        all20.append(dict(province=name, total_printed=1000.0, **clean_row(100.0)))
        pln20.append(dict(province=name, **{c: (50.0 if c == "plta" else 0.0) for c in CLEAN_2020_PLN}))
        all24.append(dict(province=name, total_printed=1500.0, plta_m=100.0 + added, pltb=0.0, plt_bio=0.0, pltp=0.0, plts=0.0))
        pln24.append(dict(province=name, plta_m=50.0, pltb=0.0, plt_bio=0.0, pltp=0.0, plts=0.0))

    k = 0
    for i, (reg, provs) in enumerate(regs):
        t590.append(dict(region=reg, dmn_mw=110.0 + i, peak_mw=100.0, margin_pct_printed=10.0 + i))
        for j, p in enumerate(provs):
            add_province(p, reg, reg, "U1" if p == "J1" else "U2" if p == "J2" else "U3", sign * (10.0 + 30 * i - k) * -1 + 500)
            annex.append(dict(province=p, dmn_used_mw=110.0 + i if j == 0 else None, peak_2024_mw=100.0, peak_2025_forecast_mw=120.0))
            k += 1
    t590.append(dict(region="Jawa-Bali", dmn_mw=999.0, peak_mw=999.0, margin_pct_printed=99.0))
    for i in range(n_sumatra):
        p = f"P{i:02d}"
        # margin rises with i and stays above the regions'
        add_province(p, p, p, "U4" if i < 3 else "U5", sign * -(200.0 + 30 * i) + 500)
        annex.append(dict(province=p, dmn_used_mw=200.0 + 10 * i, peak_2024_mw=100.0, peak_2025_forecast_mw=120.0))
    add_province("N1", None, "N1", "U6", 0.0)
    annex.append(dict(province="N1", dmn_used_mw=50.0, peak_2024_mw=None, peak_2025_forecast_mw=60.0))
    # a province split in two by 2024: its 2024 capacity must fold back
    um.append(dict(province_2024="N1b", province_2020="N1", en6b_unit=None, en6b_unit_annex="N1", en6c_unit="U6"))
    all24.append(dict(province="N1b", total_printed=10.0, plta_m=7.0, pltb=0.0, plt_bio=0.0, pltp=0.0, plts=0.0))
    pln24.append(dict(province="N1b", plta_m=0.0, pltb=0.0, plt_bio=0.0, pltp=0.0, plts=0.0))
    put(d, "en6b_margin_table590.csv", t590), put(d, "en6b_margin_annex.csv", annex), put(d, "en6_unit_map.csv", um)
    put(d, "en6b_capacity_2020_all.csv", all20), put(d, "en6b_capacity_2020_pln.csv", pln20), put(d, "en6b_capacity_2024_all.csv", all24), put(d, "en6b_capacity_2024_pln.csv", pln24)
    # EN-6c: U1 has all three fuels plus a second row B1 merged into it; U2 oil only; U3 gas with no price; U4 the Sulselbar row; U5 oil only; U6 burns nothing
    put(d, "en6c_unit_rows.csv", [dict(en6c_unit="U1", table_unit="A1", price_unit="A1"), dict(en6c_unit="U1", table_unit="B1", price_unit="B1"), dict(en6c_unit="U2", table_unit="A2", price_unit="A2p"),
                                  dict(en6c_unit="U3", table_unit="A3", price_unit="A3"), dict(en6c_unit="U4", table_unit=SULSELBAR, price_unit=SULSELBAR), dict(en6c_unit="U5", table_unit="A5", price_unit="A5"), dict(en6c_unit="U6", table_unit="A6", price_unit="A6")])
    use = [("A1", 1000.0, 1000.0, 100.0), ("B1", 1000.0, 0.0, 0.0), ("A2", 1000.0, 0.0, 0.0), ("A3", 1000.0, 0.0, 100.0), (SULSELBAR, 1000.0, 0.0, 0.0), ("A5", 1000.0, 0.0, 0.0), ("A6", 0.0, 0.0, 0.0), ("Indonesia", 9.0, 9.0, 9.0)]
    put(d, "en6c_fuel_use.csv", [dict(unit=u, oil_total_kl=a, coal_ton=b, gas_mmscf=c) for u, a, b, c in use])
    pr = [("A1", 10000.0, 1000.0, 100000.0), ("B1", 20000.0, 0.0, 0.0), ("A2p", 30000.0, 0.0, 0.0), ("A3", 10000.0, 0.0, 0.0), (SULSELBAR, 5000.0, 0.0, 0.0), ("A5", 40000.0, 0.0, 0.0), ("A6", 0.0, 0.0, 0.0), ("Luar Jawa", 12000.0, 1000.0, 90000.0)]
    put(d, "en6c_fuel_price.csv", [dict(unit=u, oil_avg_rp_l=a, coal_rp_kg=b, gas_printed_rp_per_mmscf=c) for u, a, b, c in pr])
    op = [("A1", 3.0, 1.0, 1.0), ("B1", 5.0, 0.0, 0.0), ("A2", 3.0, 0.0, 0.0), ("A3", 3.0, 0.0, 1.0), (SULSELBAR, 3.0, 2.0, 0.0), ("A5", 3.0, 0.0, 0.0), ("A6", 0.0, 0.0, 0.0), ("Indonesia", 100.0, 100.0, 100.0)]
    put(d, "en6c_fuel_output.csv", [dict(unit=u, oil_subtotal_gwh=a, coal_gwh=b, gas_gwh=c) for u, a, b, c in op])
    put(d, "en6c_output_by_plant_type.csv", [dict(unit=u, **{c: (a + b + g if c == "own_pltd" else 0.0) for c in FOSSIL_T23}) for u, a, b, g in [(x[0], x[1], 0.0, 0.0) for x in op]])


def close(a, b, tol=1e-3):  # results are rounded to three places
    assert abs(a - b) <= tol, f"{a} != {b}"


def selftest() -> None:
    # The real files: column names only, never a row of numbers
    for name, need in SCHEMA.items():
        cols = set(pd.read_csv(INP / name, nrows=0).columns)
        assert set(need) <= cols, f"{name} lacks {set(need) - cols}"
    # the hand-worked cases are on the spec's literal readings; the decisions Amendment A2 chose are run at the end
    LITERAL = {**DECISIONS, "en5_report_same_scope": False, "en6b_margin_basis": "table590_plus_sumatra_2024", "en6c_denominator": "table26"}
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)

        def go(dec_changes=None, **kw):
            d = base / "in"
            d.mkdir(exist_ok=True)
            fake_inputs(d, **kw)
            return run(d, base / "out", {**LITERAL, **(dec_changes or {})}, echo=False)

        # EN-5: exactly at the mark, just under it, the plan's PS, the drop rule, the information line
        r = go(built_each=70.0)["EN-5"]
        close(r["planned_total_mw"], 500), close(r["built_total_mw"], 350), close(r["share_delivered"], 0.7)
        assert r["outcome"] == "delivered" and "same_scope_information_only" not in r
        assert go(built_each=69.9)["EN-5"]["outcome"] == "not delivered"
        close(go({"en5_plan_clean_types": ["PLTS"]})["EN-5"]["planned_total_mw"], 450)
        r = go({"en5_report_same_scope": True})["EN-5"]
        close(r["same_scope_information_only"]["net_added_mw"], 250), close(r["same_scope_information_only"]["share_of_plan"], 0.5)
        (base / "in/en5_plan_ruptl2021.csv").unlink()
        assert en5(base / "in", LITERAL)["outcome"].startswith("dropped")

        # EN-6a by hand: 500 Rp at 10,000 is 5 cents. Gap 100, times 0.65 is US$65/t; 0.6 kg/kWh gives 3.9 cents; 8.9 in all
        r = go(above=4)["EN-6a"]
        y0, y6 = r["by_year"][0], r["by_year"][6]
        close(y0["cost_cents_per_kwh"], 5.0), close(y0["coal_kg_per_kwh"], 0.6), close(y0["adder_cents_per_kwh"], 3.9), close(y0["uncapped_cents_per_kwh"], 8.9)
        assert y0["above_ceiling"] and not y6["above_ceiling"] and y6["gap_usd_per_ton"] == 0
        assert r["years_above_ceiling"] == 4 and r["outcome"] == "coal would cost more"
        r = go(above=3)["EN-6a"]
        assert r["years_above_ceiling"] == 3 and r["outcome"] == "coal would not cost more in most years"
        r = go({"en6a_floor_gap_at_zero": False}, above=0)["EN-6a"]
        assert r["by_year"][0]["gap_usd_per_ton"] == -10.0
        # exactly on the ceiling is not above it
        d = base / "in"
        fake_inputs(d)
        pd.DataFrame([dict(year=y, pltu_cost_rp_per_kwh=695.0, table67_pltu_million_rp=1.0, table57_pltu_gwh=1.0) for y in EN6A_YEARS]).to_csv(d / "en6a_pltu_cost.csv", index=False)
        pd.DataFrame([dict(year=y, hba_usd_per_ton=70.0) for y in EN6A_YEARS]).to_csv(d / "en6a_hba.csv", index=False)
        assert en6a(d, LITERAL)["years_above_ceiling"] == 0
        # a missing year stops the run instead of shrinking the count
        pd.DataFrame([dict(year=y, hba_usd_per_ton=70.0) for y in EN6A_YEARS[1:]]).to_csv(d / "en6a_hba.csv", index=False)
        try:
            en6a(d, LITERAL)
            raise AssertionError("EN-6a ran with a year missing")
        except SystemExit:
            pass

        # EN-6b: five printed regions plus eleven provinces, 16 units, margin up as additions go down
        r = go(n_sumatra=11, sign=1)["EN-6b"]
        assert r["units_used"] == 16 and not r["units_below_minimum"]
        assert r["rank_correlation"] <= -0.99 and r["outcome"] == "consistent with the reason"
        u = {x["unit"]: x for x in r["units"]}
        assert "N1" not in u and "Jawa-Bali" not in u
        close(u["R1"]["margin_pct"], 10.0)  # the printed margin, not recomputed
        close(u["P00"]["margin_pct"], 100.0)  # 200 / 100 - 1
        assert u["R5"]["clean_2020"] == 200.0  # two provinces folded into one region
        close(u["P00"]["added_share"], u["P00"]["added_mw"] / 1000.0)
        # the same relation over 14 units must not pass, and must say why
        r = go(n_sumatra=9, sign=1)["EN-6b"]
        assert r["units_used"] == 14 and r["units_below_minimum"] and r["rank_correlation"] <= -0.99 and r["outcome"] == "no pattern across provinces"
        # opposite sign over enough units
        r = go(n_sumatra=11, sign=-1)["EN-6b"]
        assert r["rank_correlation"] >= 0.99 and r["outcome"] == "no pattern across provinces"
        # other bases: 2024 peaks in the annex skip N1; the 2025 peak keeps it and folds its 2024 split
        r = go({"en6b_margin_basis": "annex_2024"})["EN-6b"]
        u = {x["unit"]: x for x in r["units"]}
        assert "N1" not in u  # no 2024 peak
        close(u["R5"]["peak_mw"], 200.0), close(u["R5"]["dmn_mw"], 114.0), close(u["R5"]["margin_pct"], (114.0 / 200.0 - 1) * 100)  # a province with no plant table folds in, as DIY does
        r = go({"en6b_margin_basis": "annex_peak_2025"})["EN-6b"]
        u = {x["unit"]: x for x in r["units"]}
        close(u["N1"]["margin_pct"], (50.0 / 60.0 - 1) * 100), close(u["N1"]["clean_2024"], 107.0)
        close(go({"en6b_share_denominator": "clean_capacity_2020"})["EN-6b"]["units"][0]["added_share"], go()["EN-6b"]["units"][0]["added_mw"] / go()["EN-6b"]["units"][0]["clean_2020"])

        # EN-6c by hand, Table 26 as the denominator.
        # U1 = A1 + B1: oil 1,000 kl x 10,000 Rp/l = 10 bn; coal 1,000 t x 1,000 Rp/kg = 1 bn; gas 100 MMSCF x 100,000 x 1,000 = 10 bn; B1 oil 20 bn. 41 bn over 3+1+1+5 = 10 GWh = Rp 4,100/kWh
        r = go()["EN-6c"]
        u = {x["unit"]: x for x in r["units"]}
        close(u["U1"]["cost_rp_per_kwh"], 4100.0), close(u["U1"]["fossil_gwh"], 10.0)
        # U3: the missing gas price falls back to Luar Jawa: 10 bn + 100 x 90,000 x 1,000 = 19 bn over 4 GWh
        close(u["U3"]["cost_rp_per_kwh"], 4750.0)
        assert any("U3" in x or "A3" in x for x in r["price_notes"])
        assert r["units_without_fossil_fuel"] == ["U6"] and r["units_used"] == 5
        close(r["share_of_all_fossil_gwh_in_these_rows"], 25.0 / 300.0)  # 10 + 3 + 4 + 5 + 3 of 300
        # dropping the gas instead: 10 bn over 3 GWh
        close({x["unit"]: x for x in go({"en6c_missing_gas_price": "drop_gas"})["EN-6c"]["units"]}["U3"]["cost_rp_per_kwh"], 10e9 / 3e6, 1e-2)
        # the Sulselbar price: printed 5,000 against Luar Jawa 12,000, over 3+2 = 5 GWh
        close(u["U4"]["cost_rp_per_kwh"], 1000.0)
        close({x["unit"]: x for x in go({"en6c_sulselbar_oil_price": "luar_jawa"})["EN-6c"]["units"]}["U4"]["cost_rp_per_kwh"], 2400.0)
        # Table 23 as the denominator: U4's 2 GWh of purchased coal output falls out
        close({x["unit"]: x for x in go({"en6c_denominator": "table23_own_leased"})["EN-6c"]["units"]}["U4"]["cost_rp_per_kwh"], 5e9 / 3e6, 1e-2)

        def en6c_outcome_at(cost_ranks):
            d = base / "mark"
            d.mkdir(exist_ok=True)
            fake_inputs(d)
            # rewrite prices so the made-up costs rank as asked, with additions rising U1..U5
            um = pd.read_csv(d / "en6_unit_map.csv")
            prov = {"U1": "J1", "U2": "J2", "U3": "J3", "U4": "P00", "U5": "P03"}
            a24 = pd.read_csv(d / "en6b_capacity_2024_all.csv")
            for v, (unit, p) in enumerate(prov.items()):
                members = um[um.en6c_unit == unit].province_2024
                a24.loc[a24.province.isin(members), "plta_m"] = 100.0
                a24.loc[a24.province == p, "plta_m"] = 100.0 + 10 * (v + 1) * len(members)  # share 1%, 2%, ... whatever the unit's size
            a24.to_csv(d / "en6b_capacity_2024_all.csv", index=False)
            rows = [dict(en6c_unit=u, table_unit=u, price_unit=u) for u in prov]
            pd.DataFrame(rows).to_csv(d / "en6c_unit_rows.csv", index=False)
            pd.DataFrame([dict(unit=u, oil_total_kl=1000.0, coal_ton=0.0, gas_mmscf=0.0) for u in prov] + [dict(unit="Indonesia", oil_total_kl=1.0, coal_ton=0.0, gas_mmscf=0.0)]).to_csv(d / "en6c_fuel_use.csv", index=False)
            pd.DataFrame([dict(unit=u, oil_avg_rp_l=1000.0 * c, coal_rp_kg=0.0, gas_printed_rp_per_mmscf=0.0) for u, c in zip(prov, cost_ranks)] + [dict(unit="Luar Jawa", oil_avg_rp_l=1.0, coal_rp_kg=1.0, gas_printed_rp_per_mmscf=1.0)]).to_csv(d / "en6c_fuel_price.csv", index=False)
            pd.DataFrame([dict(unit=u, oil_subtotal_gwh=1.0, coal_gwh=0.0, gas_gwh=0.0) for u in prov] + [dict(unit="Indonesia", oil_subtotal_gwh=100.0, coal_gwh=0.0, gas_gwh=0.0)]).to_csv(d / "en6c_fuel_output.csv", index=False)
            pd.DataFrame([dict(unit=u, **{c: 0.0 for c in FOSSIL_T23}) for u in prov]).to_csv(d / "en6c_output_by_plant_type.csv", index=False)
            return en6c(d, LITERAL)

        r = en6c_outcome_at([1, 2, 3, 4, 5])
        assert r["rank_correlation"] >= 0.99 and r["outcome"] == "consistent"
        r = en6c_outcome_at([5, 4, 3, 2, 1])
        assert r["rank_correlation"] <= -0.99 and r["outcome"] == "no pattern"
        r = en6c_outcome_at([3, 1, 5, 2, 4])  # exactly on the mark: 1 - 6 x 14 / 120 = 0.3
        close(r["rank_correlation"], 0.3)
        assert r["outcome"] == "consistent"
        r = en6c_outcome_at([2, 5, 1, 3, 4])  # just under it: 1 - 6 x 16 / 120 = 0.2
        close(r["rank_correlation"], 0.2)
        assert r["outcome"] == "no pattern"

        # the chosen decisions: each outcome carries its other readings, and they don't decide it
        d = base / "chosen"
        d.mkdir(exist_ok=True)
        fake_inputs(d)
        c = run(d, base / "out2", DECISIONS, echo=False)
        assert "same_scope_information_only" in c["EN-5"]
        assert c["EN-6b"]["decisions"]["en6b_margin_basis"] == "annex_peak_2025" and "printed_2024_margins_and_sumatra" in c["EN-6b"]["information_only"]
        assert c["EN-6c"]["decisions"]["en6c_denominator"] == "table23_own_leased" and set(c["EN-6c"]["information_only"]) == {"table26_output", "sulselbar_oil_at_luar_jawa_average"}
        close(c["EN-6c"]["share_of_all_fossil_gwh_in_these_rows"], 25.0 / 300.0)

    print("selftest passed: made-up numbers only; the real inputs were read for their column names and nothing else")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        run(INP, OUT, DECISIONS)
