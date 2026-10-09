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

import config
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
        # each pair is [province, sum, printed]; 'ID' is the provinces against the national total. A printed zero
        # against a sum that is not zero does not add up (amendment A7).
        gaps = {code: (abs(a - b) / b if b else (0.0 if a == 0 else None)) for code, a, b in t["pairs"]}
        off = sorted(c for c, g in gaps.items() if g is None or g > th["tolerance"])
        worst = max([0.0] + [g for g in gaps.values() if g is not None])
        tables.append({"wave": t["wave"], "table": t["table"], "item": t.get("item"), "worst_gap": worst,
                       "ok": not off, "off": off, "n_pairs": len(t["pairs"])})
        per_wave.setdefault(t["wave"], set()).add(t["table"])
    n_min = min((len(v) for v in per_wave.values()), default=0)
    n_failed = len({(t["wave"], t["table"]) for t in tables if not t["ok"]})
    if n_min < th["min_tables"]:
        outcome = "inconclusive"
    else:
        outcome = "passes" if n_failed == 0 else "fails"
    _write("R-1", outcome, {"tables": tables, "n_tables": len({(t["wave"], t["table"]) for t in tables}),
                            "n_failed": n_failed, "per_wave": {str(k): len(v) for k, v in per_wave.items()},
                            "left_out": left_out(tables)}, digest)


def left_out(tables: list[dict]) -> list[dict]:
    """What R-1 leaves out (amendment A7): a table for the provinces whose regencies do not add up to the national
    book's row, or for the whole wave ('ID') if the provinces do not add up to the national total."""
    out = {}
    for t in tables:
        if t["off"]:
            out.setdefault((int(t["wave"]), t["table"]), set()).update(t["off"])
    return [{"wave": w, "table": tb, "provinces": ["ID"] if "ID" in pr else sorted(pr)}
            for (w, tb), pr in sorted(out.items())]


def r1_left_out(wave: int, table: str) -> set[str]:
    """Province codes whose regency rows R-1 leaves out for a table; {'ID'} means the whole wave."""
    p = DATA / "check_R-1.json"
    if not p.exists():
        raise SystemExit("run check R-1 first: it decides which Podes tables may be used")
    rec = json.loads(p.read_text())
    return {c for x in rec["numbers"]["left_out"] if x["wave"] == wave and x["table"] == table for c in x["provinces"]}


def _province(codes: pd.Index, wave: int) -> pd.Series:
    """Each regency's province in the coding of a wave (2025 uses 2024's)."""
    r = pd.read_parquet(OFF / "regions.parquet")
    r = r[(r["wave"] == min(wave, 2024)) & (r["level"] == "regency")].set_index("code")["province_code"]
    return pd.Series(codes, index=codes).map(r)


def _usable(codes: pd.Index, wave: int, tables: list[str]) -> pd.Index:
    """The regencies whose rows R-1 keeps for every one of these tables."""
    off = set().union(*(r1_left_out(wave, t) for t in tables))
    if "ID" in off:
        return codes[:0]
    return codes[~_province(codes, wave).isin(off).to_numpy()]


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
    pairs = {c: _rho(base.reindex(alt.index), alt[c]) for c in alt.columns}
    rhos = {c: r for c, (r, _) in pairs.items()}
    weakest = min(rhos, key=lambda k: rhos[k] if rhos[k] is not None else -9)
    outcome = "passes" if all(r is not None and r >= th["rho"] for r in rhos.values()) else "fails"
    _write("R-3", outcome, {"rho": rhos, "n_by_alternative": {c: n for c, (_, n) in pairs.items()},
                            "weakest": weakest, "weakest_rho": rhos[weakest],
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
    t = config.PODES_TABLES[2025]          # regencies whose census rows R-1 leaves out are not compared (A7)
    keep = _usable(keep, 2025, [t["street_lighting"], t["electricity"], t["income"]])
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
    import regions                                     # 2025 is on 2024 codes: the 26 renumbered regencies (D1, A9)
    xw = regions.crosswalk(pd.read_parquet(OFF / "regions.parquet")).set_index("code_2021")["code_2024"]
    ready.index = [xw.get(c, c) for c in ready.index]
    counts = pd.read_parquet(OFF / "podes_2025.parquet")
    reg = counts[counts["level"] == "regency"]
    use = reg[reg["item"] == "renewables_yes"].groupby("code")["count"].sum()
    counted = reg[reg["item"].isin(["renewables_yes", "renewables_no"])].groupby("code")["count"].sum()
    share = use / counted.replace(0, np.nan)            # over the units the 2025 table counted (amendment A4)
    share = share.reindex(_usable(share.index, 2025, [config.PODES_TABLES[2025]["renewables"]]))   # (A7)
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
