"""The two descriptive comparisons, with no pass mark (plan, section 5): never counted as checks.

D-1  CELIOS's provincial readiness scores for 2024 (Village ETRI 2026) beside our pillars, with Spearman rho.
     The four Papua provinces created in 2022 are left out (their scores cannot be folded back); Papua and
     Papua Barat are compared as CELIOS prints them.
D-2  The three published renewable shares, with what each counts, rebuilt from ESDM's handbook (HEESI 2025)
     generation tables as amendment A9 says: on-grid generation (PLN's own plants and what it bought), then with the
     handbook's off-grid generation added, then 2025 by owner group with plants for own use and private utilities,
     and without them. Renewable plant types are pdf_tables.HEESI_GEN_RENEWABLE; PLN's biomass co-firing in coal
     plants is counted apart. The renewable share of installed capacity, owner group by owner group, is kept
     beside it as context.

    uv run python pipeline/descriptive.py
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import config
import pdf_tables
from index import COAL, RENEWABLE, capacity

OUT = config.DATA / "descriptive"

# The published figures D-2 compares (plan, section 1), and what each counts as the handbook's tables show it.
PUBLISHED_SHARES = [
    {"who": "ESDM", "year": 2025, "share_pct": 16.3, "of": "electricity generation",
     "counts": "new and renewable energy (EBT) together; under the Energy Law (30/2007) new energy includes coal "
               "gasification", "source": "esdm-release", "step": "all_owners"},
    {"who": "Ember", "year": 2024, "share_pct": 18.09, "of": "electricity generation",
     "counts": "ESDM's generation on and off the grid; the off-grid part is renewable and hybrid plants only",
     "source": "ember", "step": "with_off_grid"},
    {"who": "IESR", "year": 2024, "share_pct": 11.5, "of": "on-grid generation",
     "counts": "renewables in on-grid generation", "source": "iesr", "step": "on_grid"},
]
OWN_USE = "iuptls_ppu"          # HEESI 6.4.2B's owner group for plants for own use (IUPTLS) and private utilities (PPU)


def d1() -> dict:
    cel = pd.read_parquet(config.DATA / "trackers" / "celios_etri_2026.parquet")
    cel = cel[~cel["folded"]].dropna(subset=["province_code"])
    cel = cel.groupby("province_code")[["score_2021", "score_2024"]].first()
    idx = pd.read_parquet(config.DATA / "index" / "provinces.parquet").set_index("province_code")
    j = idx.join(cel, how="inner")
    out = {"n": int(len(j)), "rho": {}}
    for col in ("A", "B", "C", "overall"):
        ok = j[[col, "score_2024"]].dropna()
        out["rho"][col] = float(spearmanr(ok[col], ok["score_2024"]).statistic) if len(ok) >= 5 else None
    out["pairs"] = [{"province_code": k, "celios_2024": float(r.score_2024), "overall": float(r.overall)}
                    for k, r in j.iterrows() if np.isfinite(r.score_2024) and np.isfinite(r.overall)]
    return out


def _gen(df: pd.DataFrame) -> dict:
    g = df["gwh"].fillna(0.0)
    tot = float(g.sum())
    ren = float(g[df["plant_type"].isin(pdf_tables.HEESI_GEN_RENEWABLE)].sum())
    coal = float(g[df["plant_type"] == "steam_coal"].sum())
    return {"renewable_gwh": ren, "total_gwh": tot, "renewable_share": ren / tot if tot else None,
            "coal_gwh": coal, "coal_share": coal / tot if tot else None,
            "cofiring_gwh": float(g[df["plant_type"] == "steam_cofiring"].sum())}


def _cap(df: pd.DataFrame) -> dict:
    ren = float(df.loc[df["plant_type"].isin(RENEWABLE), "mw"].sum())
    tot = float(df["mw"].sum())
    return {"renewable_mw": ren, "total_mw": tot, "renewable_share": ren / tot if tot else None}


def d2() -> dict:
    gen = pd.read_parquet(config.DATA / "official" / "heesi_generation.parquet")
    y24 = int(gen.loc[gen["table"] == "6.4.2", "year"].max())
    y25 = int(gen.loc[gen["table"] == "6.4.2B", "year"].max())
    g24 = gen[(gen["year"] == y24) & gen["table"].isin(["6.4.2", "6.4.2A"])]
    on = g24[g24["owner_group"].isin(["pln", "pln_purchase"])]
    g25 = gen[(gen["year"] == y25) & (gen["table"] == "6.4.2B")]
    steps = [
        {"id": "on_grid", "year": y24, "tables": "6.4.2, 6.4.2A",
         "what": "On-grid generation: PLN's own plants and what PLN bought", **_gen(on)},
        {"id": "with_off_grid", "year": y24, "tables": "6.4.2, 6.4.2A",
         "what": "Adding the handbook's off-grid generation, which it prints for renewable and hybrid plants only",
         **_gen(g24)},
        {"id": "all_owners", "year": y25, "tables": "6.4.2B",
         "what": "All owner groups, plants for own use and private utilities included (the handbook does not say "
                 "whether their figure leaves out what they sell to PLN, which PLN's purchases also count)",
         **_gen(g25)},
        {"id": "without_own_use", "year": y25, "tables": "6.4.2B",
         "what": "Without plants for own use and private utilities", **_gen(g25[g25["owner_group"] != OWN_USE])},
    ]
    off = g24[g24["owner_group"] == "off_grid"]
    own = g25[g25["owner_group"] == OWN_USE]
    by_step = {s["id"]: s for s in steps}
    for p in PUBLISHED_SHARES:
        s = by_step[p["step"]]
        p["rebuilt_pct"] = None if s["renewable_share"] is None else 100 * s["renewable_share"]
        p["gap_pp"] = None if p["rebuilt_pct"] is None else p["share_pct"] - p["rebuilt_pct"]
    # context: the renewable share of installed capacity as owner groups are added, PLN first (ESDM's books)
    y = config.CAPACITY_YEAR
    ow = pd.read_parquet(config.DATA / "official" / "esdm_capacity_owner.parquet")
    ow = ow[ow["edition"] == y]
    ladder, kept = [], []
    for grp in ("pln", "ipp", "ppu", "iuptls"):
        if grp not in set(ow["owner"]):
            continue
        kept.append(grp)
        ladder.append({"owners": list(kept), **_cap(ow[ow["owner"].isin(kept)])})
    shares = {}
    for owner in ("all", "pln", "non_pln"):
        c = capacity(y, owner)
        ren = float(c.reindex(columns=RENEWABLE).sum(axis=1, min_count=1).sum())
        coal = float(c.reindex(columns=COAL).sum(axis=1, min_count=1).sum())
        tot = float(c.sum(axis=1, min_count=1).sum())
        shares[owner] = {"renewable_mw": ren, "coal_mw": coal, "total_mw": tot,
                         "renewable_share": ren / tot if tot else None, "coal_share": coal / tot if tot else None}
    return {"published": PUBLISHED_SHARES, "steps": steps,
            "off_grid": {"year": y24, "gwh": float(off["gwh"].fillna(0).sum()),
                         "by_type": {k: float(v) for k, v in off.groupby("plant_type")["gwh"].sum().items()}},
            "own_use": {"year": y25, "gwh": float(own["gwh"].fillna(0).sum()),
                        "share_of_total": float(own["gwh"].fillna(0).sum()) / by_step["all_owners"]["total_gwh"],
                        "by_type": {k: float(v) for k, v in own.groupby("plant_type")["gwh"].sum().items()}},
            "capacity_year": y, "capacity_shares": shares, "capacity_ladder": ladder,
            "non_pln_effect_pp": (shares["all"]["renewable_share"] - shares["pln"]["renewable_share"]) * 100
            if shares["all"]["renewable_share"] is not None and shares["pln"]["renewable_share"] is not None else None}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rec = {"D-1": {"what": config.DESCRIPTIVE["D-1"], **d1()}, "D-2": {"what": config.DESCRIPTIVE["D-2"], **d2()}}
    (OUT / "descriptive.json").write_text(json.dumps(rec, indent=1, allow_nan=False, default=float))
    print(f"  [D-1] n={rec['D-1']['n']} rho={rec['D-1']['rho']}")
    print(f"  [D-2] rebuilt {[(p['who'], p['year'], p['share_pct'], round(p['rebuilt_pct'] or 0, 2)) for p in rec['D-2']['published']]}")
    print(f"  [D-2] capacity ladder {[(l['owners'][-1], round(l['renewable_share'] or 0, 4)) for l in rec['D-2']['capacity_ladder']]}")


if __name__ == "__main__":
    main()
