"""Stage 5 · validate — gates G-F1…G-F6 → data/stats.json.

Lab rule: a failing gate is published red, with its number. Nothing here re-tunes anything;
this module only measures and records. G-F1 and G-F4 are hard gates (the case does not ship
on a red G-F1); G-F2 is a disclosure gate — it fails only if the two sides were not measured,
and it sets the "indicative" flag on off-Java estimates when off-Java R² < 0.35. G-F5 and G-F6
(amendment of 2026-09-26) compare the case with Meta's Relative Wealth Index; pipeline/rwi.py
measures them, and an inconclusive outcome is recorded as "disclosed".
"""

from __future__ import annotations

import json
from datetime import date

import numpy as np
import pandas as pd

import config


def gate(gid: str, title: str, ok: bool | None, detail: str, checks: list[dict],
         hard: bool = False) -> dict:
    return {"id": gid, "title": title, "hard": hard,
            "status": "pending" if ok is None else ("pass" if ok else "fail"),
            "detail": detail, "checks": checks}


def chk(label: str, value, threshold, cmp: str, unit: str = "") -> dict:
    if value is None or not np.isfinite(value):
        return {"label": label, "value": None, "threshold": threshold, "cmp": cmp,
                "unit": unit, "ok": None}
    ok = value >= threshold if cmp == ">=" else value <= threshold
    return {"label": label, "value": round(float(value), 4), "threshold": threshold,
            "cmp": cmp, "unit": unit, "ok": bool(ok)}


def disaggregation(latest: int) -> dict:
    """The shipped procedure, run one administrative level up, where truth exists.

    Chapter 4 distributes an official regency rate among its kecamatan and cannot be
    checked, because BPS publishes nothing below the regency. The identical rule CAN be
    checked one level higher: take each province's official population-weighted rate as
    given, let the held-out model distribute it among that province's regencies, and score
    the result against the official regency rates. The null is the honest alternative any
    agency already has — give every regency its province's rate.
    """
    if not config.CV_PREDICTIONS.exists():
        return {}
    cv = pd.read_parquet(config.CV_PREDICTIONS)
    d = cv[(cv["year"] == latest) & np.isfinite(cv["pred_lopo"]) &
           np.isfinite(cv["p0_pct"]) & (cv["pop"] > 0)].copy()
    if len(d) < 50:
        return {}
    g = d.groupby("prov_code")
    off = g.apply(lambda s: np.average(s["p0_pct"], weights=s["pop"]), include_groups=False)
    pred = g.apply(lambda s: np.average(s["pred_lopo"], weights=s["pop"]), include_groups=False)
    d["flat"] = d["prov_code"].map(off)
    d["bench"] = (d["pred_lopo"] * d["prov_code"].map(off / pred)).clip(0, 100)

    def sc(p):
        e = d["p0_pct"] - p
        return {"r2": round(1 - float((e ** 2).sum()) /
                            float(((d["p0_pct"] - d["p0_pct"].mean()) ** 2).sum()), 4),
                "mae": round(float(e.abs().mean()), 4),
                "rmse": round(float(np.sqrt((e ** 2).mean())), 4)}

    return {
        "level": "province → regency",
        "n": int(len(d)),
        "flat_parent_rate": sc(d["flat"]),
        "benchmarked_model": sc(d["bench"]),
        "win_rate": round(float(((d["bench"] - d["p0_pct"]).abs()
                                 < (d["flat"] - d["p0_pct"]).abs()).mean()), 4),
        "mae_reduction_pp": round(float((d["flat"] - d["p0_pct"]).abs().mean()
                                        - (d["bench"] - d["p0_pct"]).abs().mean()), 4),
        "note": ("The kecamatan layer cannot be validated directly. This runs the identical "
                 "benchmarking rule one level up, where the official regency rates supply "
                 "the truth, against the null of giving every regency its province's rate."),
    }


RWI_CHECK = config.DATA_DIR / "rwi_check.json"
RWI_OUTCOME_STATUS = {"agrees": "pass", "disagrees": "fail", "inconclusive": "disclosed"}
RWI_COMMON = ("tile-centre", "point-in-polygon", "regency-membership", "population-weights",
              "spearman", "decide-unrounded")
RWI_ADDED = "added 2026-09-26, before the comparison"


def _m(x: float) -> str:
    """A threshold as the page prints it: two decimals and a true minus sign."""
    return f"{x:.2f}".replace("-", "−")


def _rwi_outcome(value, agree: float, disagree: float) -> str | None:
    """The three-way rule of the 2026-09-26 amendment, recomputed here rather than trusted."""
    if value is None or not np.isfinite(value):
        return None
    return "agrees" if value >= agree else "disagrees" if value <= disagree else "inconclusive"


def rwi_gates() -> list[dict]:
    """G-F5 and G-F6 — the pre-registered independent comparison with Meta's Relative Wealth
    Index (config.py amendment, commit 639646e). Measured by pipeline/rwi.py; this only turns
    the record into gate entries. Neither is hard: they compare, they do not block shipping.

    Each entry carries its decision statistic in `checks` (pass mark and fail mark both), the
    key numbers in `key`, and in `beside` the numbers the amendment shows next to it that
    decide nothing.
    """
    pre = {"commit": "639646e", "committed_at": "2026-09-25T22:42:55Z",
           "file": "cases/poverty-map/pipeline/config.py"}
    base = {"hard": False, "added": "2026-09-26", "added_note": RWI_ADDED, "preregistered": pre}
    t5 = "Independent comparison — regency ranking against Meta's Relative Wealth Index"
    t6 = "Independent comparison — kecamatan pattern against Meta's Relative Wealth Index"
    if not RWI_CHECK.exists():
        pend = "Pending — data/rwi_check.json not built yet (make rwi)."
        return [{"id": "G-F5", "title": t5, "status": "pending", "outcome": None, "detail": pend,
                 "checks": [], **base},
                {"id": "G-F6", "title": t6, "status": "pending", "outcome": None, "detail": pend,
                 "checks": [], **base}]
    rec = json.loads(RWI_CHECK.read_text())
    f5, f6 = rec["g_f5"], rec["g_f6"]
    # the record must have been measured against the thresholds in force, which are the
    # committed ones (rwi.py checks them against 639646e and refuses to run otherwise)
    assert f5["thresholds"] == {"agree": config.GATE_RWI_DIFF_AGREE,
                                "disagree": config.GATE_RWI_DIFF_DISAGREE}, f5["thresholds"]
    assert f6["thresholds"]["agree"] == config.GATE_RWI_KEC_AGREE
    assert f6["thresholds"]["disagree"] == config.GATE_RWI_KEC_DISAGREE
    assert f6["thresholds"]["min_tiles"] == config.GATE_RWI_KEC_MIN_TILES
    assert f6["thresholds"]["min_per_regency"] == config.GATE_RWI_KEC_MIN_PER_REGENCY
    dec = {d["id"]: d for d in rec.get("decisions", [])}
    pre = {**pre, "matches_commit": rec["preregistration"]["thresholds"].get("matches_commit")}
    base = {**base, "preregistered": pre, "computed_at": rec["computed_at"]}
    src = rec["source"]

    # ---- G-F5
    o5 = _rwi_outcome(f5["diff"], config.GATE_RWI_DIFF_AGREE, config.GATE_RWI_DIFF_DISAGREE)
    assert o5 == f5["outcome"], (o5, f5["outcome"])
    b5 = f5["beside"]
    wp, bs = b5["within_province"], b5["bootstrap"]
    g5 = {
        "id": "G-F5",
        "title": f"{t5}, {f5['year']}",
        "status": RWI_OUTCOME_STATUS[o5], "outcome": o5,
        "detail": (f"Both rankings are scored against the official {f5['year']} BPS poverty rate over "
                   f"the same {f5['n_regencies']} regencies. The held-out model reaches ρ "
                   f"{f5['rho_ours']:.2f} and the regency's mean −RWI reaches ρ {f5['rho_rwi']:.2f}, "
                   f"a difference of {f5['diff']:+.2f}. It passes at {_m(config.GATE_RWI_DIFF_AGREE)} "
                   f"or above, fails at {_m(config.GATE_RWI_DIFF_DISAGREE)} or below, and is "
                   f"inconclusive in between. RWI also uses satellite imagery, so it is not fully "
                   f"independent of this case."),
        "checks": [{"label": "ρ model − ρ RWI", "value": f5["diff"],
                    "threshold": config.GATE_RWI_DIFF_AGREE, "cmp": ">=", "unit": "",
                    "ok": {"agrees": True, "disagrees": False}.get(o5),
                    "fail_threshold": config.GATE_RWI_DIFF_DISAGREE, "fail_cmp": "<="}],
        "key": {"year": f5["year"], "n_regencies": f5["n_regencies"], "rho_ours": f5["rho_ours"],
                "rho_rwi": f5["rho_rwi"], "diff": f5["diff"]},
        "beside": [
            {"id": "bootstrap", "label": f"95% bootstrap interval of the difference "
                                         f"({bs['resamples']:,} resamples)",
             "lo": bs["lo"], "hi": bs["hi"]},
            {"id": "within_ours", "label": f"Median ρ inside a province, model "
                                           f"({wp['provinces']} provinces with ≥ {wp['min_regencies']} regencies)",
             "value": wp["median_rho_ours"], "n": wp["provinces"]},
            {"id": "within_rwi", "label": "Median ρ inside a province, RWI",
             "value": wp["median_rho_rwi"], "n": wp["provinces"]},
            {"id": "rwi_2019", "label": "ρ RWI against the 2019 BPS rate (nearest RWI's inputs)",
             "value": b5["rho_rwi_2019"]["rho"], "n": b5["rho_rwi_2019"]["n"]},
            {"id": "popw", "label": "ρ RWI, population-weighted",
             "value": b5["popw"]["rho_rwi"], "n": b5["popw"]["n"]},
            {"id": "popw_diff", "label": "ρ model − ρ RWI, population-weighted",
             "value": b5["popw"]["diff"], "n": b5["popw"]["n"]},
        ],
        "decisions": [dec[k] for k in (*RWI_COMMON, "g-f5-rows", "bootstrap-interval",
                                       "within-province", "rho-2019") if k in dec],
        **base,
    }

    # ---- G-F6
    o6 = _rwi_outcome(f6["median_rho"], config.GATE_RWI_KEC_AGREE, config.GATE_RWI_KEC_DISAGREE)
    assert o6 == f6["outcome"], (o6, f6["outcome"])
    b6 = f6["beside"]
    g6 = {
        "id": "G-F6",
        "title": f"{t6}, {f6['year']}",
        "status": RWI_OUTCOME_STATUS[o6], "outcome": o6,
        "detail": (f"Inside each of {f6['n_regencies']} regencies, this case's kecamatan estimates are "
                   f"ranked against kecamatan −RWI ({f6['n_kecamatan']:,} kecamatan with at least "
                   f"{config.GATE_RWI_KEC_MIN_TILES} RWI tiles, in regencies with at least "
                   f"{config.GATE_RWI_KEC_MIN_PER_REGENCY} of them). The median ρ is "
                   f"{f6['median_rho']:.2f}. It passes at {_m(config.GATE_RWI_KEC_AGREE)} or above and "
                   f"fails at {_m(config.GATE_RWI_KEC_DISAGREE)} or below. This tests consistency with "
                   f"an independent wealth map, not accuracy: no official poverty rate exists for "
                   f"kecamatan."),
        "checks": [{"label": "median ρ within a regency", "value": f6["median_rho"],
                    "threshold": config.GATE_RWI_KEC_AGREE, "cmp": ">=", "unit": "",
                    "ok": {"agrees": True, "disagrees": False}.get(o6),
                    "fail_threshold": config.GATE_RWI_KEC_DISAGREE, "fail_cmp": "<="}],
        "key": {"year": f6["year"], "median_rho": f6["median_rho"],
                "n_regencies": f6["n_regencies"], "n_kecamatan": f6["n_kecamatan"]},
        "beside": [
            {"id": "iqr", "label": "Middle half of the regency ρ values", "lo": b6["q25"], "hi": b6["q75"]},
            {"id": "share_positive", "label": "Share of regencies with ρ above zero",
             "value": b6["share_positive"], "n": f6["n_regencies"]},
            {"id": "popw", "label": "Median ρ, population-weighted RWI",
             "value": b6["popw"]["median_rho"], "n": b6["popw"]["n_regencies"]},
        ],
        "decisions": [dec[k] for k in (*RWI_COMMON, "g-f6-rows") if k in dec],
        **base,
    }
    for g in (g5, g6):
        g["source"] = {"name": "Meta Relative Wealth Index (Chi et al. 2022)", "url": src["source"],
                       "doi": src.get("doi"), "licence": src["licence"], "md5": src["md5"]}
    return [g5, g6]


def run() -> dict:
    ms_path = config.DATA_DIR / "model_stats.json"
    if not ms_path.exists():
        raise SystemExit("[validate] model_stats.json missing — run model.py first")
    ms = json.loads(ms_path.read_text())
    fm = json.loads((config.DATA_DIR / "features_meta.json").read_text())
    skill = ms["skill"]
    latest = ms["latest_year"]

    g1c = [chk("R² (leave-one-province-out)", skill["lopo"]["r2"], config.GATE_R2_MIN, ">="),
           chk("Spearman ρ", skill["lopo"]["spearman"], config.GATE_SPEARMAN_MIN, ">="),
           chk("RMSE", skill["lopo"]["rmse"], config.GATE_RMSE_MAX_PP, "<=", "pp")]
    dec = ms.get("decomposition", {})
    g1 = gate("G-F1", f"Out-of-sample skill — leave-one-province-out, {latest} cross-section",
              all(c["ok"] for c in g1c) if all(c["ok"] is not None for c in g1c) else None,
              f"{ms['folds']['lopo']} province folds over {skill['lopo']['n']} regencies. "
              f"A random k-fold on the same rows reaches R² {skill['random']['r2']} — the "
              f"inflation a non-spatial fold buys, and the reason this number is the one "
              f"published." +
              (f" Where the error lives: {dec['offset_share_of_sse']:.0%} of the squared error "
               f"is a single constant offset for a whole province. Remove those offsets and the "
               f"model still orders regencies inside their province at ρ "
               f"{dec['within_province_spearman']:.2f}, though it explains only R² "
               f"{dec['within_province_r2']:.3f} of the within-province variation — read both."
               if dec.get("offset_share_of_sse") is not None else ""), g1c, hard=True)

    oj, kt = skill["lopo_offjava"], skill["lopo_kota"]
    g2c = [chk("Java R²", skill["lopo_java"]["r2"], config.GATE_R2_OFFJAVA_MIN, ">="),
           chk("off-Java R²", oj["r2"], config.GATE_R2_OFFJAVA_MIN, ">="),
           chk("kota (urban) R²", kt["r2"], config.GATE_R2_OFFJAVA_MIN, ">="),
           chk("kabupaten (rural) R²", skill["lopo_kabupaten"]["r2"],
               config.GATE_R2_OFFJAVA_MIN, ">=")]
    indicative = bool(oj["r2"] is not None and oj["r2"] < config.GATE_R2_OFFJAVA_MIN)
    kota_ind = bool(kt["r2"] is not None and kt["r2"] < config.GATE_R2_OFFJAVA_MIN)
    flagged = [n for n, f in (("off-Java", indicative), ("kota", kota_ind)) if f]
    g2 = gate("G-F2", "Java / off-Java and urban / rural skill disclosed separately",
              None if oj["r2"] is None else True,
              ("A disclosure gate: it is satisfied by measuring and publishing both sides, "
               "and a red value below is a finding, not a gate failure. " +
               (f"{' and '.join(flagged)} skill sits under {config.GATE_R2_OFFJAVA_MIN}, so "
                f"every {' and '.join(flagged)} estimate is labelled indicative. "
                if flagged else "Both splits clear the indicative-labelling threshold. ") +
               (f"Urban R² of {kt['r2']} is below zero — for kota the model does worse than "
                f"predicting the national mean, and city estimates should be read as "
                f"indicative only." if kt["r2"] is not None and kt["r2"] < 0 else "")), g2c)
    g2["status"] = "disclosed" if g2["status"] == "pass" else g2["status"]

    g3c = [chk(f"Spearman ρ {y}", skill[f"temporal_{y}"]["spearman"],
               config.GATE_TEMPORAL_SPEARMAN, ">=")
           for y in config.TEMPORAL_HOLDOUT_YEARS]
    g3c += [chk(f"ρ {y} · province ALSO held out", skill.get(f"temporal_strict_{y}", {}).get("spearman"),
                config.GATE_TEMPORAL_SPEARMAN, ">=") for y in config.TEMPORAL_HOLDOUT_YEARS]
    g3 = gate("G-F3", "Temporal hold-out — train ≤ 2023, predict 2024 and 2025",
              all(c["ok"] for c in g3c[:2]) if all(c["ok"] is not None for c in g3c[:2]) else None,
              "Fitted on 2016–2023 only, then asked for the two releases it has never seen. "
              "Read the first two rows with care: the same regencies appear in training in "
              "earlier years and the roof and land-cover layers are single-vintage, so what "
              "they mostly measure is how persistent a regency's rate is. The last two rows "
              "are the strict version — the province is held out as well as the year — and "
              "that is the number to quote to a client.", g3c)

    # ---- G-F4: recompute the benchmark identity from the shipped estimates
    worst = None
    n_units = 0
    if config.ESTIMATES_ADM3.exists():
        est = pd.read_parquet(config.ESTIMATES_ADM3)
        e = est[np.isfinite(est["p0_est"]) & np.isfinite(est["official_p0"]) &
                np.isfinite(est["pop"]) & (est["pop"] > 0)]
        if len(e):
            e = e.assign(w=e["pop"], wx=e["pop"] * e["p0_est"])
            agg = e.groupby(["bps_code", "year"]).agg(
                w=("w", "sum"), wx=("wx", "sum"), official=("official_p0", "first"))
            agg["recovered"] = agg["wx"] / agg["w"]
            agg["err"] = (agg["recovered"] - agg["official"]).abs()
            worst = float(agg["err"].max())
            n_units = int(len(agg))
    g4c = [chk("max |recovered − official|", worst, config.GATE_BENCHMARK_TOL_PP, "<=", "pp")]
    g4 = gate("G-F4", "Benchmark integrity — kecamatan estimates reproduce every official "
                      "regency rate",
              None if worst is None else worst <= config.GATE_BENCHMARK_TOL_PP,
              f"Population-weighted mean of the kecamatan estimates recomputed from the "
              f"shipped file for all {n_units:,} regency-years." if n_units else
              "Pending — estimates_adm3.parquet not built yet.", g4c, hard=True)

    gates = [g1, g2, g3, g4, *rwi_gates()]
    hard_fail = [g["id"] for g in gates if g["hard"] and g["status"] == "fail"]
    recon = fm["recon"]

    # input coverage, measured rather than assumed: a kecamatan with no building footprints
    # or no population is predicted from the remaining families and must be disclosed.
    cover = {}
    if config.FEATURES_ADM3.exists():
        f3 = pd.read_parquet(config.FEATURES_ADM3, columns=["pcode", "year", "bld_count", "pop",
                                                            "lc_pixels", "lights_mean"])
        row = f3[f3["year"] == latest]
        cover = {
            "adm3": int(len(row)),
            "no_buildings": int((row["bld_count"].fillna(0) <= 0).sum()),
            "no_population": int((row["pop"].fillna(0) <= 0).sum()),
            "no_landcover": int((row["lc_pixels"].fillna(0) <= 0).sum()),
            "no_lights": int(row["lights_mean"].isna().sum()),
        }
    stats = {
        "case": "poverty-map",
        "vintage": str(date.today()),
        "latest_year": latest,
        "gates": gates,
        "ships": not hard_fail,
        "hard_failures": hard_fail,
        "offjava_indicative": indicative,
        "kota_indicative": kota_ind,
        "skill": skill,
        "skill_panel_lopo": ms["skill_panel_lopo"],
        "decomposition": ms.get("decomposition", {}),
        "disaggregation": disaggregation(latest),
        "folds": ms["folds"],
        "coverage": {
            "adm2_units": fm["adm2_units"], "adm3_units": fm["adm3_units"],
            "years": fm["years"], "n_features": ms["n_features"],
            "reconciliation": recon, "inputs": cover,
        },
        "caveats": [
            "The out-of-sample skill check fails on this run and is published as measured. The "
            "thresholds were taken from studies that did not hold space out — an index correlated "
            "with the official rates on the same units — while this number holds an entire "
            "province out. On these same rows a random fold reports R² 0.65, which is where those "
            "studies sit. A monetary headcount is also a genuinely harder target than the asset "
            "indices most satellite-poverty papers predict: it is a threshold crossing of a "
            "distribution, and a satellite reads a place's central tendency, not its lower tail."
            if hard_fail else
            "The headline skill number is leave-one-province-out; the random k-fold figure is "
            "published only to show how much a non-spatial fold flatters this kind of model.",
            "Kecamatan values are model estimates that distribute the official regency rate; "
            "they are not survey measurements and BPS publishes nothing below the regency.",
            "Open Buildings is a single 2023 vintage and ESA WorldCover a single 2021 vintage; "
            "only night lights and population vary year to year, so the model is primarily a "
            "spatial disaggregator, not a time-series.",
            "Susenas and DHS microdata are restricted, so the target is the published regency "
            "poverty rate rather than household consumption.",
            f"{recon['non_census']} COD-AB polygons (lakes, a reservoir, a forest block) carry "
            "no BPS code by construction and receive no estimate.",
        ],
    }
    if cover.get("no_buildings"):
        stats["caveats"].append(
            f"{cover['no_buildings']} of {cover['adm3']} kecamatan have no Open Buildings "
            "footprints above the 0.70 confidence cut — mostly very small urban units and "
            "remote islands. They still receive an estimate, driven by the lights, population "
            "and land-cover families, and it is correspondingly weaker.")
    if recon["unresolved"]:
        stats["caveats"].append(
            f"{len(recon['unresolved'])} administrative codes could not be reconciled between "
            "the 2020 COD-AB boundaries and the current BPS series; they are listed on the page "
            "and excluded from training.")
    config.STATS_JSON.write_text(json.dumps(stats, indent=1))
    for g in gates:
        marks = " · ".join(
            f"{c['label']} {c['value']}{c['unit']} {c['cmp']} {c['threshold']}"
            + (f" (fail {c['fail_cmp']} {c['fail_threshold']})" if "fail_threshold" in c else "")
            for c in g["checks"])
        print(f"[validate] {g['id']} {g['status'].upper():7s} {marks}", flush=True)
    print(f"[validate] ships={stats['ships']} -> {config.STATS_JSON.name}", flush=True)
    return stats


def main() -> None:
    run()


if __name__ == "__main__":
    main()
