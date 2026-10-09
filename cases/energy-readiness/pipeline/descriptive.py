"""The descriptive comparisons, with no pass mark (plan, section 5): never counted as checks.

D-1  Province scores against CELIOS's, 2021 and 2024, Spearman rho per year, with each method's construction
     stated on the pages.
D-2  Province readiness (2024) against the energy case's three outcome pillars, over the 32 provinces the 2022
     split of Papua did not touch (definition D1).
D-3  Change from 2021 to 2024 by pillar over the same 32 provinces, beside the direction of CELIOS's published
     change.

    uv run python pipeline/descriptive.py
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import config

OUT = config.DATA / "descriptive"


def _rho(x, y) -> dict:
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    r = float(spearmanr(x[ok], y[ok]).statistic) if ok.sum() >= 5 else None
    return {"rho": r, "n": int(ok.sum())}


PAPUA = {"91", "92", "94", "95", "96", "97"}      # Papua Barat and Papua, and the provinces carved from them in 2022


def provinces(wave: int, untouched: bool = False) -> pd.DataFrame:
    sc = pd.read_parquet(config.DATA / "index" / "scores.parquet")
    p = sc[(sc["wave"] == wave) & (sc["level"] == "province")].set_index("code")
    return p[~p.index.isin(PAPUA)] if untouched else p


def d1() -> dict:
    cel = pd.read_parquet(config.DATA / "trackers" / "celios_etri.parquet")
    out = {}
    for wave in (2021, 2024):
        ours = provinces(wave)
        theirs = cel[(cel["year"] == wave) & (cel["level"] == "province")].set_index("code")
        j = ours.join(theirs[["etri", "cei", "er", "gc"]], how="inner")
        out[str(wave)] = {"overall": _rho(j["overall"], j["etri"]), "A_cei": _rho(j["A"], j["cei"]),
                          "B_er": _rho(j["B"], j["er"]), "C_gc": _rho(j["C"], j["gc"])}
    return out


def d2() -> dict:
    p = provinces(2024, untouched=True)
    rows = json.loads((config.ENERGY_CASE / "provinces.json").read_text())
    en = pd.DataFrame([{"code": r["code"], **{f"out_{k}": v for k, v in r["pillars"].items()}} for r in rows])
    j = p.join(en.set_index("code"), how="inner")
    return {f"{ours}_vs_{theirs}": _rho(j[ours], j[theirs]) for ours in ("A", "B", "C", "overall")
            for theirs in ("out_A", "out_B", "out_C")}


def d3() -> dict:
    a, b = provinces(2021, untouched=True), provinces(2024, untouched=True)
    cel = pd.read_parquet(config.DATA / "trackers" / "celios_etri.parquet")
    cp = cel[cel["level"] == "province"].pivot_table(index="code", columns="year", values="etri")
    out = {}
    for k in ("A", "B", "C", "overall"):
        ch = (b[k] - a[k]).dropna()
        out[k] = {"rose": int((ch > 0).sum()), "fell": int((ch < 0).sum()), "median": float(ch.median())}
    if {2021, 2024} <= set(cp.columns):
        cch = (cp[2024] - cp[2021]).dropna()
        cch = cch[~cch.index.isin(PAPUA)]              # the same 32 provinces as this study's change (D1, A9)
        ours = (b["overall"] - a["overall"]).reindex(cch.index)
        same = (np.sign(ours) == np.sign(cch)) & ours.notna()
        out["celios"] = {"rose": int((cch > 0).sum()), "fell": int((cch < 0).sum()),
                         "same_direction_as_ours": int(same.sum()), "compared": int(ours.notna().sum())}
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rec = {k: {"what": config.DESCRIPTIVE[k], **fn()} for k, fn in (("D-1", d1), ("D-2", d2), ("D-3", d3))}
    (OUT / "descriptive.json").write_text(json.dumps(rec, indent=1, allow_nan=False, default=float))
    print(f"  [descriptive] {json.dumps(rec)[:400]}")


if __name__ == "__main__":
    main()
