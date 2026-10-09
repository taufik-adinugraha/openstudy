"""The index: indicators for the 34 provinces, the three pillars, exposure beside them, and the five
alternative rankings G-T8 tests (definitions D9, D10 with amendment A2, D13, D14).

Runs after checks G-T1 to G-T7 (B3 depends on G-T1 and G-T2) and before G-T8.

    uv run python pipeline/index.py
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

import config
from provinces import CODES, name as prov_name

OUT = config.DATA / "index"
RENEWABLE = ("hydro", "wind", "bio", "geothermal", "solar")
COAL = ("coal", "gasified_coal")


def _check(gid: str) -> str | None:
    p = config.DATA / f"check_{gid}.json"
    return json.loads(p.read_text())["outcome"] if p.exists() else None


def _bps(name: str) -> pd.DataFrame:
    df = pd.read_parquet(config.DATA / "official" / f"bps_{name}.parquet")
    df = df[df["province_code"].astype(str).str.fullmatch(r"\d{2}")].copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    return df.dropna(subset=["year", "value"])


def population(year: int = config.POPULATION_YEAR) -> pd.Series:
    """Population by province, both sexes (BPS var 2781, amendment A5). The divisor for every per-person figure."""
    df = _bps("population_province")
    df = df[df["year"] == year]
    if df.empty:
        raise SystemExit(f"no provincial population for {year} in BPS var 2781")
    both = df[df["cat_label"].fillna("").str.contains("Jumlah|Total|Laki-laki\\+Perempuan", case=False)]
    use = both if len(both) else df
    s = use.groupby("province_code")["value"].sum()
    if len(s) != len(CODES):
        raise SystemExit(f"population {year}: {len(s)} provinces, expected {len(CODES)}")
    # var 2781 counts people (2025: 284.7 million in all); every per-person figure here works in thousands
    if s.sum() < 1e6:
        raise SystemExit("population looks like thousands already; check BPS var 2781's unit before going on")
    return s / 1000.0


def capacity(edition: int, owner: str = "all") -> pd.DataFrame:
    cap = pd.read_parquet(config.DATA / "official" / "esdm_capacity.parquet")
    cap = cap[(cap["edition"] == edition) & (cap["owner"] == owner)]
    return cap.pivot_table(index="province_code", columns="plant_type", values="mw", aggfunc="sum").reindex(CODES)


def indicators() -> pd.DataFrame:
    y = config.CAPACITY_YEAR
    pop = population()
    c24, c19 = capacity(y), capacity(config.BASE_YEAR)
    ren24 = c24.reindex(columns=RENEWABLE).sum(axis=1, min_count=1)
    ren19 = c19.reindex(columns=RENEWABLE).sum(axis=1, min_count=1)
    coal24 = c24.reindex(columns=COAL).sum(axis=1, min_count=1)
    coal19 = c19.reindex(columns=COAL).sum(axis=1, min_count=1)
    total24 = c24.sum(axis=1, min_count=1)
    ind = pd.DataFrame(index=pd.Index(CODES, name="province_code"))
    ind["A1"] = ren24 / pop                                   # MW per 1,000 people (pop is in thousands)
    ind["A2"] = ren24 / total24
    ind["A3"] = (ren24 - ren19) / pop
    ind["B1"] = coal24 / pop
    ind["B2"] = (coal24 - coal19) / pop
    if _check("G-T1") == "passes" and _check("G-T2") == "passes":       # D14
        src = pd.read_parquet(config.DATA / "layers" / "sources.parquet")
        a = pd.read_parquet(config.DATA / "layers" / "no2_annual.parquet")
        a = a[(a["n_months"] >= 6) & a["source_id"].isin(src["source_id"])]   # not CREA's comparison points
        w = a.pivot_table(index="source_id", columns="year", values="excess")
        ch = (w.get(2025) - w.get(config.BASE_YEAR)).dropna() if 2025 in w and config.BASE_YEAR in w else pd.Series(dtype=float)
        by = src.set_index("source_id").loc[ch.index, "province_code"]
        ind["B3"] = ch.groupby(by).sum().reindex(CODES).fillna(0.0)
    flares = config.DATA / "layers" / "flares_province_annual.parquet"
    if flares.exists():
        f = pd.read_parquet(flares)
        f = f[f["year"] == f["year"].max()]
        ind["B4"] = f.groupby("province_code")["volume_mcm"].sum().reindex(CODES).fillna(0.0)
    el = pd.read_parquet(config.DATA / "official" / f"esdm_electrification_{y}.parquet")
    ind["C1"] = el.groupby("province_code")["ratio_pct"].first().reindex(CODES)
    e = _bps("electricity_distributed")
    ind["C2"] = (e[e["year"] == y].groupby("province_code")["value"].sum() * 1e6
                 / (pop * 1e3)).reindex(CODES)                    # GWh -> kWh per person
    return ind


def exposure() -> pd.DataFrame:
    x = pd.DataFrame(index=pd.Index(CODES, name="province_code"))
    g = _bps("grdp_industry_current_q")
    g = g[g["period_label"].astype(str).str.strip().eq("Tahunan")]          # the annual row, not the quarters
    yr = int(g.groupby("year")["province_code"].nunique().loc[lambda s: s >= len(CODES)].index.max())
    g = g[g["year"] == yr]
    lab = g["cat_label"].fillna("")
    mining = g[lab.str.match(r"^\s*B\b|^\s*B\.", case=False) | lab.str.contains("Pertambangan dan Penggalian", case=False)]
    total = g[lab.str.contains("Produk Domestik Regional Bruto|^PDRB", case=False, regex=True)]
    if mining.empty or total.empty:
        raise SystemExit(f"GRDP categories not found among {sorted(lab.unique())[:30]}")
    x["X2"] = (mining.groupby("province_code")["value"].sum() / total.groupby("province_code")["value"].sum()).reindex(CODES)
    gem = pd.read_parquet(config.DATA / "trackers" / "gem_coal_mines_by_province.parquet")
    x["X3"] = gem.groupby("province_code")["operating_mtpa"].sum().reindex(CODES).fillna(0.0)
    djpk = config.DATA / "official" / "djpk_resource_share.parquet"
    if djpk.exists():
        d = pd.read_parquet(djpk)
        x["X1"] = d.set_index("province_code")["share"].reindex(CODES)
    x.attrs["grdp_year"] = yr
    return x


def scale(s: pd.Series, how: str = "minmax") -> pd.Series:
    if how == "rank":
        r = s.rank(method="average")
        return (r - 1) / (r.count() - 1) * 100
    lo, hi = np.nanpercentile(s, config.WINSOR[0] * 100), np.nanpercentile(s, config.WINSOR[1] * 100)
    if hi == lo:                       # every province the same: no spread to rank on
        return pd.Series(np.where(s.notna(), 50.0, np.nan), index=s.index)
    return (s.clip(lo, hi) - lo) / (hi - lo) * 100


def pillars(ind: pd.DataFrame, how: str = "minmax") -> pd.DataFrame:
    sc = ind.apply(lambda s: scale(s, how))
    out = pd.DataFrame(index=ind.index)
    for p, spec in config.PILLARS.items():
        cols = [c for c in spec["indicators"] if c in sc.columns]
        out[p] = sc[cols].mean(axis=1, skipna=True)
        out[f"{p}_n"] = sc[cols].notna().sum(axis=1)
    out["overall"] = pd.concat([out["A"], out["C"], 100 - out["B"]], axis=1).mean(axis=1)
    return out


def alternatives(base: pd.DataFrame, ind: pd.DataFrame) -> pd.DataFrame:
    m = pd.concat([base["A"], base["C"], 100 - base["B"]], axis=1, keys=["A", "C", "notB"]).dropna()
    z = (m - m.mean()) / m.std(ddof=0)
    _, vecs = np.linalg.eigh(np.cov(z.T.values))
    w = np.abs(vecs[:, -1]); w = w / w.sum()
    alt = pd.DataFrame(index=base.index)
    alt["pca"] = pd.concat([base["A"], base["C"], 100 - base["B"]], axis=1).mul(w, axis=1).sum(axis=1, min_count=3)
    alt["without_A"] = pd.concat([base["C"], 100 - base["B"]], axis=1).mean(axis=1)
    alt["without_B"] = pd.concat([base["A"], base["C"]], axis=1).mean(axis=1)
    alt["without_C"] = pd.concat([base["A"], 100 - base["B"]], axis=1).mean(axis=1)
    alt["rank_scaling"] = pillars(ind, "rank")["overall"]
    alt.attrs["pca_weights"] = dict(zip(["A", "C", "notB"], [float(v) for v in w]))
    return alt


def main() -> None:
    config.require_thresholds()
    OUT.mkdir(parents=True, exist_ok=True)
    ind = indicators()
    base = pillars(ind)
    alt = alternatives(base, ind)
    x = exposure()
    table = ind.join(base).join(x)
    table.insert(0, "province", [prov_name(c) for c in table.index])
    table["rank"] = table["overall"].rank(ascending=False, method="min")
    table.reset_index().to_parquet(OUT / "provinces.parquet", index=False)
    alt.reset_index().to_parquet(OUT / "alternatives.parquet", index=False)
    meta = {"indicators": [c for c in ind.columns], "b3_included": "B3" in ind.columns,
            "b4_included": "B4" in ind.columns, "x1_included": "X1" in x.columns, "grdp_year": x.attrs["grdp_year"],
            "pca_weights": alt.attrs["pca_weights"], "capacity_year": config.CAPACITY_YEAR, "base_year": config.BASE_YEAR}
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1))
    top = table.sort_values("overall", ascending=False)[["province", "A", "B", "C", "overall"]].head(5)
    print(f"  [index] {len(table)} provinces; indicators {meta['indicators']}\n{top.round(1).to_string()}")


if __name__ == "__main__":
    main()
