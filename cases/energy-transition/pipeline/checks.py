"""The eight pre-registered checks, G-T1 to G-T8 (config.GATES), computed as definitions.py says.

Refuses to run unless the code and inputs match the latest freeze. Each check writes data/check_<id>.json
with its outcome, the status that follows from it (config.OUTCOME_STATUS), the numbers behind it, what a
failure rules out, and the history of every run.

    uv run python pipeline/checks.py [G-T1 ...]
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
from util import km

L = DATA / "layers"
TH = {g["id"]: g["threshold"] for g in GATES}
NAME = {g["id"]: g["name"] for g in GATES}


def _digest() -> str:
    freezes = json.loads((DATA / "freeze.json").read_text()) if (DATA / "freeze.json").exists() else []
    if not freezes:
        raise SystemExit("no freeze: run `make freeze` first")
    now, _ = fingerprint()
    if now != freezes[-1]["digest"]:
        raise SystemExit("code or inputs changed since the last freeze; re-freeze deliberately before any check")
    return now


def _write(gid: str, outcome: str, numbers: dict, rules_out: str | None, digest: str) -> None:
    if outcome not in OUTCOME_STATUS:
        raise SystemExit(f"{gid}: unknown outcome {outcome!r}")
    path = DATA / f"check_{gid}.json"
    history = json.loads(path.read_text()).get("run_history", []) if path.exists() else []
    computed = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    history.append({"computed": computed, "freeze_digest": digest, "outcome": outcome,
                    "status": OUTCOME_STATUS[outcome]})
    g = next(x for x in GATES if x["id"] == gid)
    rec = {"id": gid, "name": g["name"], "rule": g["rule"], "threshold": g["threshold"], "outcome": outcome,
           "status": OUTCOME_STATUS[outcome], "numbers": numbers, "rules_out": rules_out if outcome != "passes" else None,
           "freeze_digest": digest, "computed": computed, "run_history": history}
    path.write_text(json.dumps(rec, indent=1, allow_nan=False, default=float))
    print(f"  {gid}  {outcome:13s} {g['name']}")


def _rho(x, y) -> float | None:
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3:
        return None
    return float(spearmanr(x[ok], y[ok]).statistic)


def _sources() -> pd.DataFrame:
    return pd.read_parquet(L / "sources.parquet")


def _monthly() -> pd.DataFrame:
    return pd.read_parquet(L / "no2_monthly.parquet")


def _large_with_data(th: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """G-T1's sources: 1,000 MW or more, operating in 2022 (D2), with their 2023-2025 months that count."""
    src = _sources()
    large = src[(src["capacity_mw"] >= config.LARGE_MW) & src["operating_2022"]].copy()
    m = _monthly()
    m = m[m["source_id"].isin(large["source_id"]) & m["year"].between(2023, 2025) & m["counts"]]
    agg = m.groupby("source_id").agg(n_months=("excess", "size"), source=("source", "mean"),
                                     ring=("ring_median", "mean"), excess=("excess", "mean")).reset_index()
    large = large.merge(agg, on="source_id", how="left")
    large["n_months"] = large["n_months"].fillna(0).astype(int)
    large["ratio"] = large["source"] / large["ring"]
    return large, large[large["n_months"] >= th.get("min_months", 12)]


def g_t1(digest: str) -> None:
    th = TH["G-T1"]
    large, data = _large_with_data(th)
    data = data.assign(seen=data["ratio"] >= th["excess_ratio"])
    table = [{"source_id": r.source_id, "name": r.name, "kind": r.kind, "capacity_mw": r.capacity_mw,
              "n_months": int(r.n_months), "ratio": None if pd.isna(r.ratio) else float(r.ratio),
              "seen": bool(r.ratio >= th["excess_ratio"]) if r.n_months >= th["min_months"] else None}
             for r in large.itertuples()]
    n = len(data)
    share = float(data["seen"].mean()) if n else None
    if n < th["min_sources"]:
        outcome = "inconclusive"
    else:
        outcome = "passes" if share >= th["share"] else "fails"
    _write("G-T1", outcome, {"n_sources": len(large), "n_with_data": n, "n_seen": int(data["seen"].sum()),
                             "share_seen": share, "sources": table},
           "NO2 does not enter the index: indicator B3 is left out of the fossil-burning pillar.", digest)


def g_t2(digest: str) -> None:
    th = TH["G-T2"]
    _, data = _large_with_data(TH["G-T1"])
    rho = _rho(data["capacity_mw"], data["excess"])
    if len(data) < th["min_sources"] or rho is None:
        outcome = "inconclusive"
    else:
        outcome = "passes" if rho >= th["rho"] else "fails"
    _write("G-T2", outcome, {"n_sources": len(data), "rho": rho,
                             "pairs": [{"source_id": r.source_id, "capacity_mw": r.capacity_mw, "excess": r.excess}
                                       for r in data.itertuples()]},
           "Excess NO2 is not used as a measure of how hard a source runs; B3 is left out of the index.", digest)


def g_t3(digest: str) -> None:
    th = TH["G-T3"]
    crea = pd.read_parquet(DATA / "trackers" / "crea_nox_hotspots.parquet")
    src = _sources()
    m = _monthly()
    ok = m[m["counts"] & (m["month"] >= "2018-05") & (m["month"] <= "2025-12")]
    mean_ex = ok.groupby("source_id")["excess"].mean()
    # one to one: each hotspot to its nearest source within match_km, each source once (D5)
    cand = []
    for h in crea.itertuples():
        for s in src.itertuples():
            d = km(h.lat, h.lon, s.lat, s.lon)
            if d <= th["match_km"]:
                cand.append((d, int(h.rank), s.source_id))
    used_h, used_s, pairs = set(), set(), []
    for d, rank, sid in sorted(cand):
        if rank in used_h or sid in used_s:
            continue
        used_h.add(rank)
        used_s.add(sid)
        nox = float(crea.loc[crea["rank"] == rank, "nox_kt_per_year"].iloc[0])
        pairs.append({"crea_rank": rank, "source_id": sid, "km": round(d, 2), "crea_nox_kt": nox,
                      "our_excess": None if sid not in mean_ex else float(mean_ex[sid])})
    pr = pd.DataFrame(pairs)
    usable = pr.dropna(subset=["our_excess"]) if len(pr) else pr
    rho = _rho(usable["crea_nox_kt"], usable["our_excess"]) if len(usable) else None
    if len(usable) < th["min_matched"] or rho is None:
        outcome = "not_testable"
    else:
        outcome = "passes" if rho >= th["rho"] else "fails"
    # sensitivity (decides nothing): our excess at all 29 of CREA's own coordinates
    at_crea = [{"crea_rank": int(h.rank), "crea_nox_kt": float(h.nox_kt_per_year),
                "our_excess": None if f"CREA{int(h.rank):02d}" not in mean_ex else float(mean_ex[f"CREA{int(h.rank):02d}"])}
               for h in crea.itertuples()]
    sens = pd.DataFrame(at_crea)
    _write("G-T3", outcome, {"n_matched": len(usable), "rho": rho, "pairs": pairs,
                             "sensitivity_all_29_at_crea_coordinates": {
                                 "rho": _rho(sens["crea_nox_kt"], sens["our_excess"]), "n": int(sens["our_excess"].notna().sum()),
                                 "decides": False}},
           "Our excess NO2 and CREA's NOx estimates do not rank the shared sources alike; the pages present ours "
           "as a measure of NO2 over each source, not of its emissions.", digest)


def g_t4(digest: str) -> None:
    th = TH["G-T4"]
    a = pd.read_parquet(L / "no2_annual.parquet")
    rows, up, missing = [], 0, 0
    for p in config.NICKEL_PARKS:
        r = {"park_id": p["id"], "name": p["name"]}
        for y in (config.BASE_YEAR, 2025):
            s = a[(a["source_id"] == p["id"]) & (a["year"] == y)]
            ok = len(s) and int(s["n_months"].iloc[0]) >= th["min_months"]
            r[f"excess_{y}"] = float(s["excess"].iloc[0]) if ok else None
            r[f"months_{y}"] = int(s["n_months"].iloc[0]) if len(s) else 0
        if r[f"excess_{config.BASE_YEAR}"] is None or r["excess_2025"] is None:
            r["higher"] = None
            missing += 1
        else:
            r["higher"] = r["excess_2025"] > r[f"excess_{config.BASE_YEAR}"]
            up += int(r["higher"])
        rows.append(r)
    if up >= th["parks_up"]:
        outcome = "passes"
    elif up + missing >= th["parks_up"]:
        outcome = "inconclusive"
    else:
        outcome = "fails"
    _write("G-T4", outcome, {"parks_higher": up, "parks_missing": missing, "of": th["of"], "parks": rows},
           "The study does not claim to measure the growth of captive coal at the nickel parks from space.", digest)


def g_t5(digest: str) -> None:
    th = TH["G-T5"]
    src = _sources()
    d = src.apply(lambda r: km(config.SURALAYA["lat"], config.SURALAYA["lon"], r.lat, r.lon), axis=1)
    sid = src.loc[d.idxmin(), "source_id"] if len(src) and d.min() <= config.CLUSTER_KM else None
    m = _monthly()
    vals = {}
    for mo in ("2022-09", "2023-09", "2024-09"):
        s = m[(m["source_id"] == sid) & (m["month"] == mo)]
        vals[mo] = float(s["excess"].iloc[0]) if len(s) and bool(s["counts"].iloc[0]) else None
    if sid is None or any(v is None for v in vals.values()):
        outcome, drop = "inconclusive", None
    else:
        ref = (vals["2022-09"] + vals["2024-09"]) / 2
        drop = 1 - vals["2023-09"] / ref if ref else None
        outcome = "passes" if drop is not None and drop >= th["drop"] else "fails"
    _write("G-T5", outcome, {"source_id": sid, "excess": vals, "drop": drop,
                             "change": None if drop is None else -drop},
           "A change at a single plant lasting less than a month is out of reach of monthly NO2; the pages do not "
           "read month-to-month changes at one plant as changes in its output.", digest)


def g_t6(digest: str) -> None:
    th = TH["G-T6"]
    lights = pd.read_parquet(L / "lights_province_annual.parquet")
    elec = pd.read_parquet(DATA / "official" / "bps_electricity_distributed.parquet")
    elec = elec[elec["province_code"].astype(str).str.fullmatch(r"\d{2}")]
    elec = elec.assign(year=pd.to_numeric(elec["year"], errors="coerce")).dropna(subset=["year", "value"])
    elec["year"] = elec["year"].astype(int)
    years = sorted(y for y in elec["year"].unique() if 2015 <= y <= 2024)
    per_year = {}
    for y in years:
        e = elec[elec["year"] == y].groupby("province_code")["value"].sum()
        l_ = lights[lights["year"] == y].set_index("province_code")["sol_masked"]
        j = pd.concat([e.rename("e"), l_.rename("l")], axis=1).dropna()
        per_year[y] = {"rho": _rho(j["l"], j["e"]), "n": int(len(j))}
    def series(df, y, col):
        return df[df["year"] == y].groupby("province_code")[col].sum()
    g = pd.concat([np.log(series(elec, 2024, "value") / series(elec, 2015, "value")).rename("e"),
                   np.log(series(lights, 2024, "sol_masked") / series(lights, 2015, "sol_masked")).rename("l")],
                  axis=1).replace([np.inf, -np.inf], np.nan).dropna()
    rho_g = _rho(g["l"], g["e"])
    levels_ok = all(v["rho"] is not None and v["rho"] >= th["rho_levels"] for v in per_year.values()) and per_year
    outcome = "passes" if levels_ok and rho_g is not None and rho_g >= th["rho_growth"] else "fails"
    _write("G-T6", outcome, {"levels": {str(k): v for k, v in per_year.items()}, "growth_rho": rho_g,
                             "growth_n": int(len(g)), "years": years},
           "Night lights are not used to stand in for electricity use by province.", digest)


def g_t7(digest: str) -> None:
    th = TH["G-T7"]
    known = pd.read_parquet(L / "solar_known.parquet")
    tz = pd.read_parquet(L / "solar_tzsam.parquet")
    rows = []
    for k in known.itertuples():
        d = [km(k.lat, k.lon, t.lat, t.lon) for t in tz.itertuples()]
        near = min(d) if d else None
        rows.append({"name": k.name, "mw": float(k.mw), "source": k.source, "nearest_km": near,
                     "found": near is not None and near <= th["within_km"]})
    n, found = len(rows), sum(r["found"] for r in rows)
    if n < th["min_known"]:
        outcome = "inconclusive"
    else:
        outcome = "passes" if found / n >= th["share"] else "fails"
    _write("G-T7", outcome, {"known": n, "found": found, "share": found / n if n else None, "plants": rows,
                             "tzsam_polygons": int(len(tz))},
           "Satellite maps of solar farms are not used to count Indonesia's solar; official capacity is.", digest)


def g_t8(digest: str) -> None:
    """The ranking survives other weights: rho of the equal-weight overall ranking with each of the five
    alternatives (definitions D10, amendment A2) is at least the threshold for every one."""
    th = TH["G-T8"]
    idx = pd.read_parquet(DATA / "index" / "provinces.parquet").set_index("province_code")
    alt = pd.read_parquet(DATA / "index" / "alternatives.parquet").set_index("province_code")
    rhos = {c: _rho(idx["overall"], alt[c]) for c in alt.columns}
    outcome = "passes" if all(r is not None and r >= th["rho"] for r in rhos.values()) else "fails"
    _write("G-T8", outcome, {"rho": rhos, "n_provinces": int(idx["overall"].notna().sum()),
                             "weakest": min(rhos, key=lambda k: rhos[k] if rhos[k] is not None else -9)},
           "The overall ranking depends on how the pillars are weighed; the pages show the three pillars and no "
           "single ranking.", digest)


CHECKS = {"G-T1": g_t1, "G-T2": g_t2, "G-T3": g_t3, "G-T4": g_t4, "G-T5": g_t5, "G-T6": g_t6,
          "G-T7": g_t7, "G-T8": g_t8}
BEFORE_INDEX = ("G-T1", "G-T2", "G-T3", "G-T4", "G-T5", "G-T6", "G-T7")

if __name__ == "__main__":
    require_thresholds()
    dg = _digest()
    for gid in (sys.argv[1:] or [g for g in BEFORE_INDEX if g in CHECKS]):
        CHECKS[gid](dg)
