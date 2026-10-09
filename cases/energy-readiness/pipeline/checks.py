"""The six pre-registered checks, R-1 to R-6 (config.GATES), computed as definitions.py says.

Refuses to run unless the code and inputs match the latest freeze. Each check writes data/check_<id>.json
with its outcome, the status that follows from it (config.OUTCOME_STATUS), the numbers behind it, what a
failure rules out, and the history of every run. R-1 runs before the index (it decides which Podes tables
may be used); R-2 to R-6 after it.

    uv run python pipeline/checks.py [R-1 ...]
"""

from __future__ import annotations

import json
import sys
import time

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from config import DATA, GATES, OUTCOME_STATUS, require_thresholds
from freeze import fingerprint
from wording import RULES_OUT

TH = {g["id"]: g["threshold"] for g in GATES}
OFF = DATA / "official"


def _digest() -> str:
    freezes = json.loads((DATA / "freeze.json").read_text()) if (DATA / "freeze.json").exists() else []
    if not freezes:
        raise SystemExit("no freeze: run `make freeze` first")
    now, _ = fingerprint()
    if now != freezes[-1]["digest"]:
        raise SystemExit("code or inputs changed since the last freeze; re-freeze deliberately before any check")
    return now


def _write(gid: str, outcome: str, numbers: dict, digest: str) -> None:
    if outcome not in OUTCOME_STATUS:
        raise SystemExit(f"{gid}: unknown outcome {outcome!r}")
    path = DATA / f"check_{gid}.json"
    history = json.loads(path.read_text()).get("run_history", []) if path.exists() else []
    computed = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    history.append({"computed": computed, "freeze_digest": digest, "outcome": outcome,
                    "status": OUTCOME_STATUS[outcome]})
    g = next(x for x in GATES if x["id"] == gid)
    rec = {"id": gid, "name": g["name"], "rule": g["rule"], "threshold": g["threshold"], "outcome": outcome,
           "status": OUTCOME_STATUS[outcome], "numbers": numbers,
           "rules_out": RULES_OUT[gid] if outcome != "passes" else None,
           "freeze_digest": digest, "computed": computed, "run_history": history}
    path.write_text(json.dumps(rec, indent=1, allow_nan=False, default=float))
    print(f"  {gid}  {outcome:13s} {g['name']}")


def _rho(x, y) -> tuple[float | None, int]:
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3:
        return None, int(ok.sum())
    return float(spearmanr(x[ok], y[ok]).statistic), int(ok.sum())


def _scores() -> pd.DataFrame:
    return pd.read_parquet(DATA / "index" / "scores.parquet")


# ── R-1: the open tables are the same census ─────────────────────────────────────────────────────
def r1(digest: str) -> None:
    """Reads the readers' sums (data/official/podes_sums.json, written by the loader): for every table and wave,
    regency rows summed against the province totals printed in the national book, and provinces against the
    printed national total (definition D2)."""
    th = TH["R-1"]
    sums = json.loads((OFF / "podes_sums.json").read_text())
    tables, per_wave = [], {}
    for t in sums["tables"]:
        worst = max([0.0] + [abs(a - b) / b for a, b in t["pairs"] if b])
        ok = worst <= th["tolerance"]
        tables.append({"wave": t["wave"], "table": t["table"], "item": t.get("item"), "worst_gap": worst, "ok": ok,
                       "n_pairs": len(t["pairs"])})
        per_wave.setdefault(t["wave"], set()).add(t["table"])
    n_min = min((len(v) for v in per_wave.values()), default=0)
    n_failed = len({(t["wave"], t["table"]) for t in tables if not t["ok"]})
    if n_min < th["min_tables"]:
        outcome = "inconclusive"
    else:
        outcome = "passes" if n_failed == 0 else "fails"
    _write("R-1", outcome, {"tables": tables, "n_tables": len({(t["wave"], t["table"]) for t in tables}),
                            "n_failed": n_failed, "per_wave": {str(k): len(v) for k, v in per_wave.items()}}, digest)


# ── R-2: agreement with CELIOS ───────────────────────────────────────────────────────────────────
def r2(digest: str) -> None:
    th = TH["R-2"]
    sc = _scores()
    cel = pd.read_parquet(DATA / "trackers" / "celios_etri.parquet")
    nums, ok_all, testable = {}, True, True
    for wave in (2021, 2024):
        ours = sc[(sc["wave"] == wave) & (sc["level"] == "regency")].set_index("code")["overall"]
        theirs = cel[(cel["year"] == wave) & (cel["level"] == "regency")].dropna(subset=["code", "etri"])
        theirs = theirs.set_index("code")["etri"]
        j = pd.concat([ours.rename("ours"), theirs.rename("celios")], axis=1, join="inner")
        rho, n = _rho(j["ours"], j["celios"])
        nums[f"rho_{wave}"], nums[f"n_{wave}"] = rho, n
        testable &= n >= th["min_matched"]
        ok_all &= rho is not None and rho >= th["rho"]
    nums["n_min"] = min(nums["n_2021"], nums["n_2024"])
    outcome = "not_testable" if not testable else ("passes" if ok_all else "fails")
    _write("R-2", outcome, nums, digest)


# ── R-3: the ranking survives other weights ──────────────────────────────────────────────────────
def r3(digest: str) -> None:
    th = TH["R-3"]
    sc = _scores()
    base = sc[(sc["wave"] == 2024) & (sc["level"] == "regency")].set_index("code")["overall"]
    alt = pd.read_parquet(DATA / "index" / "alternatives.parquet").set_index("code")
    rhos = {c: _rho(base.reindex(alt.index), alt[c])[0] for c in alt.columns}
    weakest = min(rhos, key=lambda k: rhos[k] if rhos[k] is not None else -9)
    outcome = "passes" if all(r is not None and r >= th["rho"] for r in rhos.values()) else "fails"
    _write("R-3", outcome, {"rho": rhos, "weakest": weakest, "weakest_rho": rhos[weakest],
                            "n_alternatives": len(rhos), "n": int(base.notna().sum())}, digest)


# ── R-4: stable between waves ────────────────────────────────────────────────────────────────────
def r4(digest: str) -> None:
    th = TH["R-4"]
    sc = _scores()
    import regions
    xw = regions.crosswalk(pd.read_parquet(OFF / "regions.parquet")).set_index("code_2021")["code_2024"]
    a = sc[(sc["wave"] == 2021) & (sc["level"] == "regency")].set_index("code")["overall"]
    a.index = [xw.get(c, c) for c in a.index]          # the 26 regencies the Papua split renumbered (D1)
    b = sc[(sc["wave"] == 2024) & (sc["level"] == "regency")].set_index("code")["overall"]
    rho, n = _rho(a.reindex(b.index), b)
    outcome = "not_testable" if n < th["min_regencies"] else ("passes" if rho >= th["rho"] else "fails")
    _write("R-4", outcome, {"rho": rho, "n": n}, digest)


# ── R-5: two village surveys agree ───────────────────────────────────────────────────────────────
def r5(digest: str) -> None:
    th = TH["R-5"]
    counts = pd.read_parquet(OFF / "podes_2025.parquet")
    units = pd.read_parquet(OFF / "podes_units_2025.parquet")
    units = units[units["level"] == "regency"].set_index("code")
    keep = units.index[(units["desa"] / units["total"].replace(0, np.nan)) >= th["desa_share"]]
    reg = counts[counts["level"] == "regency"]
    def base(items):           # the units a 2025 table counted (amendment A4)
        return reg[reg["item"].isin(items)].groupby("code")["count"].sum()
    lit_items = ["lighting_electric_government", "lighting_electric_other", "lighting_non_electric", "lighting_none"]
    light = base(["lighting_electric_government", "lighting_electric_other"]) / base(lit_items).replace(0, np.nan)
    inc_total = reg[reg["table"] == "1.5"].groupby("code")["count"].sum()      # every counted unit has one income source
    nonuse = base(["families_not_using_electricity"]) / inc_total.replace(0, np.nan)
    desa = pd.read_parquet(DATA / "village" / "indeks_desa_2025.parquet")
    mean = desa.groupby(["regency_code", "item_id"])["score"].mean().unstack()
    r_l, n_l = _rho(light.reindex(keep), mean.reindex(keep).get(159))
    r_e, n_e = _rho(nonuse.reindex(keep), mean.reindex(keep).get(166))
    n = min(n_l, n_e)
    if n < th["min_regencies"]:
        outcome = "not_testable"
    else:
        outcome = "passes" if (r_l is not None and r_l >= th["rho_lighting"] and r_e is not None
                               and r_e <= th["rho_electricity"]) else "fails"
    _write("R-5", outcome, {"rho_lighting": r_l, "rho_electricity": r_e, "n": n, "n_qualifying": int(len(keep))},
           digest)


# ── R-6: readiness comes before renewable use ────────────────────────────────────────────────────
def r6(digest: str) -> None:
    th = TH["R-6"]
    sc = _scores()
    ready = sc[(sc["wave"] == 2021) & (sc["level"] == "regency")].set_index("code")["overall"]
    counts = pd.read_parquet(OFF / "podes_2025.parquet")
    reg = counts[counts["level"] == "regency"]
    use = reg[reg["item"] == "renewables_yes"].groupby("code")["count"].sum()
    counted = reg[reg["item"].isin(["renewables_yes", "renewables_no"])].groupby("code")["count"].sum()
    share = use / counted.replace(0, np.nan)            # over the units the 2025 table counted (amendment A4)
    rho, n = _rho(ready.reindex(share.index), share)
    outcome = "not_testable" if n < th["min_regencies"] else ("passes" if rho >= th["rho"] else "fails")
    _write("R-6", outcome, {"rho": rho, "n": n}, digest)


CHECKS = {"R-1": r1, "R-2": r2, "R-3": r3, "R-4": r4, "R-5": r5, "R-6": r6}
BEFORE_INDEX = ("R-1",)
AFTER_INDEX = ("R-2", "R-3", "R-4", "R-5", "R-6")

if __name__ == "__main__":
    require_thresholds()
    dg = _digest()
    for gid in (sys.argv[1:] or list(BEFORE_INDEX)):
        CHECKS[gid](dg)
