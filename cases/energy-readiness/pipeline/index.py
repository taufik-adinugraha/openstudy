"""The index: indicators for every regency and province in both waves, one scale, the three pillars, the
overall score, and the six alternatives R-3 tests (plan, section 4; definitions D2-D10).

Reads the loaders' tidy tables (the data layout is in README.md). Runs after R-1, which decides which Podes
tables may be used, and before R-2 to R-6.

    uv run python pipeline/index.py
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

import config
from config import DATA, PILLARS, WAVES, WINSOR

OUT = DATA / "index"
OFF = DATA / "official"
INDICATORS = [k for p in PILLARS.values() for k in p["indicators"] if k not in config.DROPPED]


def _r1_excluded() -> dict[tuple[int, str], set[str]]:
    """What R-1 leaves out (amendment A7): (wave, table) to the provinces whose regency rows are not used, or
    {'ID'} where the table is left out of the wave everywhere."""
    p = DATA / "check_R-1.json"
    if not p.exists():
        raise SystemExit("run check R-1 before the index: it decides which Podes tables may be used")
    rec = json.loads(p.read_text())
    return {(int(x["wave"]), x["table"]): set(x["provinces"]) for x in rec["numbers"]["left_out"]}


def podes(wave: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Long Podes counts (wave, level, code, table, item, count) and the units table (code, level, desa,
    kelurahan, total) for one wave, regencies and provinces."""
    counts = pd.read_parquet(OFF / f"podes_{wave}.parquet")
    units = pd.read_parquet(OFF / f"podes_units_{wave}.parquet")
    return counts, units


def _share(counts: pd.DataFrame, units: pd.DataFrame, table: str, items: list[str], denom: str = "total") -> pd.Series:
    c = counts[(counts["table"] == table) & counts["item"].isin(items)]
    num = c.groupby("code")["count"].sum()
    den = units.set_index("code")[denom]
    return (num.reindex(den.index) / den.replace(0, np.nan)).astype(float)


def podes_indicators(wave: int) -> pd.DataFrame:
    """A1, A3, B1, B2, C1, C2 for every regency and province of a wave (definitions D2, D8)."""
    counts, units = podes(wave)
    t = config.PODES_TABLES[wave]
    bad = _r1_excluded()
    out = pd.DataFrame(index=units["code"].unique())

    def ok(key: str) -> bool:
        return "ID" not in bad.get((wave, t[key]), set())
    if ok("river"):
        out["A1"] = _share(counts, units, t["river"], ["river_power"])
    if ok("courses"):
        out["A3"] = pd.concat([_share(counts, units, t["courses"], [k]) for k in
                               ("course_language", "course_computer", "course_electronics")], axis=1).mean(axis=1)
    if ok("credit"):
        out["B1"] = _share(counts, units, t["credit"], ["kkpe_yes"])
    if ok("income"):
        ag = ["income_agriculture", "income_mining"]
        inc = counts[counts["table"] == t["income"]]
        total = inc.groupby("code")["count"].sum()
        non = inc[~inc["item"].isin(ag)].groupby("code")["count"].sum()
        out["B2"] = (non.reindex(total.index).fillna(0) / total.replace(0, np.nan)).reindex(out.index)
    if ok("finance"):           # over the table's own base, desa plus UPT/SPT (amendment A4)
        fin = counts[counts["table"] == t["finance"]]
        base = fin[fin["item"].isin(["siskeudes_updated", "siskeudes_not_updated", "siskeudes_none"])]
        base = base.groupby("code")["count"].sum()
        upd = fin[fin["item"] == "siskeudes_updated"].groupby("code")["count"].sum()
        out["C1"] = (upd.reindex(base.index) / base.replace(0, np.nan)).reindex(out.index)
    if ok("crime"):
        out["C2"] = 1 - _share(counts, units, t["crime"], ["corruption_yes"])
    # a table R-1 leaves out for a province: that province's regencies have no value from it (amendment A7);
    # the province's own row comes from the national book (A5) and is kept
    regions = pd.read_parquet(OFF / "regions.parquet")
    prov = regions[(regions["wave"] == wave) & (regions["level"] == "regency")].set_index("code")["province_code"]
    for col, key in (("A1", "river"), ("A3", "courses"), ("B1", "credit"), ("B2", "income"), ("C1", "finance"),
                     ("C2", "crime")):
        off = bad.get((wave, t[key]), set())
        if col in out and off:
            out.loc[out.index.isin(prov.index[prov.isin(off)]), col] = np.nan
    out.index.name = "code"
    return out


def other_indicators(wave: int, podes_units: pd.DataFrame) -> pd.DataFrame:
    """A2, B3, B4, B5, C3, C4 (definitions D3-D6, D8)."""
    out = pd.DataFrame(index=podes_units["code"].unique())
    out.index.name = "code"
    # A2: solar street lights per village (definition D3, amendment A2). Regency counts in the wave's coding: the 26
    # regencies the 2022 Papua split renumbered appear under their old codes ('regency_2021') for 2021.
    regions = pd.read_parquet(OFF / "regions.parquet")
    reg = regions[(regions["wave"] == wave) & (regions["level"] == "regency")]
    pj = pd.read_parquet(DATA / "programmes" / "pjuts_counts.parquet")
    pj = pj[(pj["year"] <= config.PJUTS_CUTOFF[wave]) & pj["level"].isin(["regency", "regency_2021"])]
    pj = pj[pj["code"].isin(reg["code"])].drop_duplicates(["code", "year", "level"])
    pj = pj.groupby(["code", "level"])["count"].sum().reset_index()
    pj = pj.sort_values("level").drop_duplicates("code", keep="last" if wave == 2021 else "first")
    pjr = pj.set_index("code")["count"].reindex(reg["code"]).fillna(0.0)
    pjp = pjr.groupby(reg.set_index("code")["province_code"]).sum()
    lights = pd.concat([pjr, pjp])
    villages = podes_units.set_index("code")["total"]
    out["A2"] = (lights.reindex(villages.index).fillna(0.0) / villages.replace(0, np.nan)).astype(float)
    # B3-B5: BPS series, the wave year or the nearest within one year
    for col, name in (("B3", "households_electricity"), ("B4", "spending_per_person"), ("B5", "years_schooling")):
        s = pd.read_parquet(OFF / f"bps_{name}.parquet")
        s = s.assign(dist=(s["year"] - wave).abs())
        s = s[s["dist"] <= 1].sort_values(["code", "dist"]).groupby("code").first()["value"]
        out[col] = s.reindex(out.index).astype(float)
    # C3: clean audit opinions in the two years to the wave (definition D5). Jakarta's administrative cities and
    # regency take the provincial government's opinions (amendment A3).
    op = pd.read_parquet(OFF / "bpk_opinions.parquet")
    op = op[op["year"].isin(config.AUDIT_YEARS[wave])]
    wtp = op.assign(wtp=op["opinion"].eq("WTP")).groupby("code")["wtp"].sum()
    jakarta = [c for c in out.index if len(str(c)) == 4 and str(c).startswith("31")]
    wtp = pd.concat([wtp, pd.Series(wtp.get("31", 0), index=jakarta)])
    wtp = wtp[~wtp.index.duplicated(keep="last")]
    out["C3"] = wtp.reindex(out.index).fillna(0).astype(float)
    # C4 (fiscal-capacity ratio) is left out of both waves (amendment A1; config.DROPPED)
    return out


def indicators(wave: int) -> pd.DataFrame:
    _, units = podes(wave)
    df = podes_indicators(wave).join(other_indicators(wave, units), how="outer")
    lv = units.set_index("code")["level"]
    df.insert(0, "level", lv.reindex(df.index))
    df.insert(0, "wave", wave)
    return df.reset_index()


def caps(ind: pd.DataFrame) -> dict:
    """The 5th and 95th percentiles of the pooled regency values of both waves (definition D7)."""
    reg = ind[ind["level"] == "regency"]
    out = {}
    for k in INDICATORS:
        if k in reg and reg[k].notna().sum():
            lo, hi = np.nanpercentile(reg[k], WINSOR[0] * 100), np.nanpercentile(reg[k], WINSOR[1] * 100)
            out[k] = (float(lo), float(hi))
    return out


def scale(ind: pd.DataFrame, cp: dict, how: str = "capped") -> pd.DataFrame:
    sc = pd.DataFrame(index=ind.index)
    for k, (lo, hi) in cp.items():
        if how == "rank":                 # R-3 alternative (e): percentile ranks within each wave and level
            sc[k] = ind.groupby(["wave", "level"])[k].rank(pct=True) * 100
        elif hi == lo:
            sc[k] = np.where(ind[k].notna(), 50.0, np.nan)
        else:
            sc[k] = (ind[k].clip(lo, hi) - lo) / (hi - lo) * 100
    return sc


def pillars(sc: pd.DataFrame, keep: dict | None = None, min_n: int = config.MIN_PER_PILLAR) -> pd.DataFrame:
    out = pd.DataFrame(index=sc.index)
    for p, spec in PILLARS.items():
        cols = [c for c in spec["indicators"] if c in sc and (keep is None or c in keep.get(p, spec["indicators"]))]
        need = min(min_n, len(cols))           # a pillar with one listed indicator (R-3 alternative f) needs one
        n = sc[cols].notna().sum(axis=1)
        out[p] = sc[cols].mean(axis=1).where(n >= need)
    out["overall"] = out[list(PILLARS)].mean(axis=1).where(out[list(PILLARS)].notna().all(axis=1))
    return out


def alternatives(ind: pd.DataFrame, sc: pd.DataFrame, base: pd.DataFrame) -> pd.DataFrame:
    """The six R-3 alternatives for 2024 regencies (definition D10)."""
    m = (ind["wave"] == 2024) & (ind["level"] == "regency")
    alt = pd.DataFrame({"code": ind.loc[m, "code"].values}, index=ind.index[m])
    cols = [c for c in INDICATORS if c in sc]
    full = sc.loc[m, cols].dropna()
    z = (full - full.mean()) / full.std(ddof=0)
    _, vecs = np.linalg.eigh(np.cov(z.T.values))
    w = np.abs(vecs[:, -1])
    w = w / w.sum()
    alt["pca"] = (sc.loc[m, cols] * w).sum(axis=1, min_count=len(cols))
    for p in PILLARS:
        rest = [q for q in PILLARS if q != p]
        alt[f"without_{p}"] = base.loc[m, rest].mean(axis=1).where(base.loc[m, rest].notna().all(axis=1))
    alt["rank_scaling"] = pillars(scale(ind, caps(ind), how="rank")).loc[m, "overall"]
    keep = {p: [c for c in spec["indicators"] if c in config.CELIOS_SET] or list(spec["indicators"])
            for p, spec in PILLARS.items()}
    alt["celios_set"] = pillars(sc, keep).loc[m, "overall"]
    alt.attrs["pca_weights"] = dict(zip(cols, [float(v) for v in w]))
    return alt


def main() -> None:
    config.require_thresholds()
    OUT.mkdir(parents=True, exist_ok=True)
    ind = pd.concat([indicators(w) for w in WAVES], ignore_index=True)
    cp = caps(ind)
    sc = scale(ind, cp)
    base = pillars(sc)
    table = pd.concat([ind, sc.add_suffix("_s"), base], axis=1)
    table.to_parquet(OUT / "scores.parquet", index=False)
    alt = alternatives(ind, sc, base)
    alt.to_parquet(OUT / "alternatives.parquet", index=False)
    meta = {"caps": cp, "indicators": [c for c in INDICATORS if c in ind], "pca_weights": alt.attrs["pca_weights"],
            "waves": list(WAVES), "n": {f"{w}_{lv}": int(((ind["wave"] == w) & (ind["level"] == lv)).sum())
                                        for w in WAVES for lv in ("regency", "province")}}
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1))
    print(f"  [index] {meta['n']}; indicators {meta['indicators']}")


if __name__ == "__main__":
    main()
