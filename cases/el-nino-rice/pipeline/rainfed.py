"""G-K3b: is the harvest hit harder where the paddy is rain-fed?

The G-K3a panel with one more term: the onset anomaly times the regency's rain-fed share
(1 - irrigated / total paddy land, 2019, irrigation.py), centred. Its coefficient gamma is the
change in % per 10 days late when a regency goes from all irrigated to all rain-fed; negative
means steeper where rain-fed. Conley errors as in G-K3a (FWL: gamma is tested on the part of
the interaction that the onset anomaly and the fixed effects do not explain).

Three outcomes, worded in advance (config G-K3b, definitions.RAINFED_OUTCOMES):
  steeper        gamma < 0, one-sided p < 0.05                              -> status pass
  no difference  not steeper, and the 90% interval of gamma lies within
                 +/- the G-K3a main effect                                  -> status fail
  inconclusive   neither                                                    -> status disclosed
The minimum detectable effect (80% power, one-sided 5%) is published with it.
Writes data/check_G-K3b.json.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats

from config import DATA, GATES
from definitions import CONLEY_KM
from harvest import build_panel, conley_se, fit, two_way_demean

GATE = next(g for g in GATES if g["id"] == "G-K3b")


def main() -> None:
    p = build_panel()
    irr = pd.read_parquet(DATA / "irrigation.parquet")[["bps_code", "rainfed_share"]]
    p = p.merge(irr, on="bps_code", how="left")
    missing = sorted(p.loc[p["rainfed_share"].isna(), "bps_code"].unique())
    p = p.dropna(subset=["rainfed_share"]).reset_index(drop=True)
    shares = p.drop_duplicates("bps_code")["rainfed_share"]
    p["xr"] = p["x"] * (p["rainfed_share"] - shares.mean())
    dm = two_way_demean(p, ["y", "x", "xr"])
    x, xr, y = dm["x"].to_numpy(), dm["xr"].to_numpy(), dm["y"].to_numpy()
    rxr = xr - (x @ xr / (x @ x)) * x                       # FWL: partial the anomaly out of the interaction
    ry = y - (x @ y / (x @ x)) * x
    g = float(rxr @ ry / (rxr @ rxr))
    e = ry - g * rxr
    se = conley_se(rxr, e, p[["cx", "cy"]].to_numpy(), p["bps_code"].to_numpy(), p["crop_year"].to_numpy(), CONLEY_KM)
    pval = float(stats.norm.cdf(g / se))
    lo, hi = g - 1.645 * se, g + 1.645 * se
    main_beta = fit(p, "x", CONLEY_KM)["beta"]
    margin = abs(main_beta)
    mde = (stats.norm.ppf(0.95) + stats.norm.ppf(0.80)) * se
    if g < 0 and pval < 0.05:
        outcome, status = "steeper", "pass"
    elif lo > -margin and hi < margin:
        outcome, status = "no difference", "fail"
    else:
        outcome, status = "inconclusive", "disclosed"
    rec = {"id": "G-K3b", "name": GATE["name"], "kind": GATE["kind"], "rule": GATE["rule"],
           "status": status, "outcome": outcome,
           "gamma_pct_per_10d_per_rainfed_share": 100 * g, "se_pct": 100 * se, "p_one_sided": pval,
           "ci90_pct": [100 * lo, 100 * hi], "no_difference_margin_pct": 100 * margin,
           "minimum_detectable_effect_pct": 100 * mde, "main_effect_pct_same_sample": 100 * main_beta,
           "regencies": int(p["bps_code"].nunique()), "n": int(len(p)), "without_irrigation_data": missing,
           "rainfed_share": {"mean": float(shares.mean()), "min": float(shares.min()), "max": float(shares.max())},
           "clauses": [{"clause": "steeper where rain-fed (gamma < 0, one-sided p < 0.05)", "value": 100 * g,
                        "p": pval, "pass": status == "pass"}]}
    (DATA / "check_G-K3b.json").write_text(json.dumps(rec, indent=1))
    print(f"  gamma {100 * g:.2f}% per 10 days per unit rain-fed share (se {100 * se:.2f}, p {pval:.3f}, "
          f"90% CI {100 * lo:.2f} to {100 * hi:.2f}); MDE {100 * mde:.2f}; margin {100 * margin:.2f} -> {outcome}")


if __name__ == "__main__":
    main()
