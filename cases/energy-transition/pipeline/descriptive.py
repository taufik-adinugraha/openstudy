"""The two descriptive comparisons, with no pass mark (plan, section 5): never counted as checks.

D-1  CELIOS's provincial readiness scores for 2024 (Village ETRI 2026) beside our pillars, with Spearman rho.
     The four Papua provinces created in 2022 are left out (their scores cannot be folded back); Papua and
     Papua Barat are compared as CELIOS prints them.
D-2  Three published renewable shares side by side, with what each counts, and the one part of the gap our
     own data can size: how much including non-PLN (captive) plants moves the renewable share of capacity.

    uv run python pipeline/descriptive.py
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import config
from index import COAL, RENEWABLE, capacity

OUT = config.DATA / "descriptive"

# What each publisher says its figure counts (plan, section 1; research report, 8 October 2026).
PUBLISHED_SHARES = [
    {"who": "ESDM", "year": 2025, "share_pct": 16.3, "of": "electricity",
     "counts": "new and renewable energy (EBT) in the electricity mix; ESDM's 'new' energy includes coal "
               "gasification", "source": "ESDM press release, 9 January 2026"},
    {"who": "Ember", "year": 2024, "share_pct": 18.09, "of": "electricity generation",
     "counts": "clean sources of generation; captive plants are not included", "source": "Ember yearly release, June 2026"},
    {"who": "IESR", "year": 2024, "share_pct": 11.5, "of": "on-grid generation",
     "counts": "renewables in on-grid generation", "source": "IESR, Indonesia Energy Transition Outlook 2026"},
]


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


def d2() -> dict:
    y = config.CAPACITY_YEAR
    shares = {}
    for owner in ("all", "pln", "non_pln"):
        c = capacity(y, owner)
        ren = float(c.reindex(columns=RENEWABLE).sum(axis=1, min_count=1).sum())
        coal = float(c.reindex(columns=COAL).sum(axis=1, min_count=1).sum())
        tot = float(c.sum(axis=1, min_count=1).sum())
        shares[owner] = {"renewable_mw": ren, "coal_mw": coal, "total_mw": tot,
                         "renewable_share": ren / tot if tot else None, "coal_share": coal / tot if tot else None}
    return {"published": PUBLISHED_SHARES, "capacity_year": y, "capacity_shares": shares,
            "captive_effect_pp": (shares["all"]["renewable_share"] - shares["pln"]["renewable_share"]) * 100
            if shares["all"]["renewable_share"] is not None and shares["pln"]["renewable_share"] is not None else None}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rec = {"D-1": {"what": config.DESCRIPTIVE["D-1"], **d1()}, "D-2": {"what": config.DESCRIPTIVE["D-2"], **d2()}}
    (OUT / "descriptive.json").write_text(json.dumps(rec, indent=1, allow_nan=False, default=float))
    print(f"  [D-1] n={rec['D-1']['n']} rho={rec['D-1']['rho']}")
    print(f"  [D-2] capacity shares {({k: round(v['renewable_share'] or 0, 4) for k, v in rec['D-2']['capacity_shares'].items()})}")


if __name__ == "__main__":
    main()
