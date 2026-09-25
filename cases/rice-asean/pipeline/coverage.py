"""What the case holds, per region and source: units, years, gaps, completeness. No comparison.

Reads every record phase A wrote and summarises it in data/coverage.json:
  units      per region: units, provinces, weights (paddy or area fallback), boundary licences
  rain       per region: final pentads and days by year, what is missing, preliminary tail,
             whether the daily grid is the pentad grid
  paddy      mapped paddy per region (NESEA-Rice10 2019), each tile's nodata value
  onset      per region, rule and variant: seasons and how many unit-seasons are dated,
             censored, provisional, not yet, undetermined (counts only)
  radar      per pilot and orbit (direction + relative orbit): acquisitions, first and last date,
             platforms, per year, median revisit, and since Sentinel-1A stopped
  official   per region: which official series exist, level, time step, years
  enso       spans of ONI, RONI and weekly Nino 3.4
  cnn        the CPU check's verdict
  gaps       what was looked for and is not there
"""

from __future__ import annotations

import datetime as dt
import json

import numpy as np
import pandas as pd

from config import COUNTRY_RULE, DATA, EL_NINO, NEW_REGIONS, PILOTS, REGIONS, S1A_END


def safe(f):
    def run():
        try:
            return f()
        except Exception as e:                                                   # noqa: BLE001
            return {"not_built": f"{type(e).__name__}: {e}"[:200]}
    return run


def jload(p):
    return json.loads(p.read_text()) if p.exists() else None


@safe
def units():
    u = jload(DATA / "units.json")
    s = pd.read_parquet(DATA / "unit_summary.parquet")
    out = {}
    for r, v in u.items():
        g = s[s["region"] == r]
        out[r] = {"name": v["name"], "country": v["country"], "units": v["units"], "provinces": v["provinces"],
                  "paddy_weighted": int((g["weights"] == "paddy").sum()), "area_fallback": int((g["weights"] == "area").sum()),
                  "mapped_paddy_ha": round(float(g["paddy_ha"].sum())),
                  "unit_layer": v["layers"]["unit"].get("layer"),
                  "unit_licence": v["layers"]["unit"].get("boundaryLicense"),
                  "unit_source": v["layers"]["unit"].get("boundarySource"),
                  "unit_year": v["layers"]["unit"].get("boundaryYearRepresented"),
                  "parent_licence": (v["layers"].get("parent") or {}).get("boundaryLicense"),
                  "flags": v.get("flags")}
    return out


@safe
def rain():
    pl = json.loads((DATA / "chirps_pentad" / "log.json").read_text())
    java = json.loads((EL_NINO / "chirps_pentad" / "log.json").read_text())
    from chirps_daily import records
    dl = records()
    pre = jload(DATA / "chirps_prelim" / "log.json") or {}
    out = {}
    for r in REGIONS:
        rec = java if r == "java" else pl[r]
        yrs = sorted(int(y) for y in rec)
        miss = {y: len(rec[str(y)]["missing"]) for y in yrs if rec[str(y)]["missing"]}
        o = {"pentad_final": {"years": [yrs[0], yrs[-1]], "n_years": len(yrs),
                              "pentads": sum(72 - len(rec[str(y)]["missing"]) for y in yrs),
                              "years_with_missing": miss,
                              "last_final": last_pentad(rec),
                              "grid": rec[str(yrs[0])]["meta"],
                              "source": "el-nino-rice/data/chirps_pentad" if r == "java" else "data/chirps_pentad",
                              "exact_zero_pixel_pentads": int(sum(sum(1 for v in rec[str(y)].get("exact_zero_pixels", {}).values()
                                                                      if v) for y in yrs))},
             "pentad_prelim": (pre.get("pentads") or {}).get(r)}
        if r in NEW_REGIONS:
            dy = sorted(int(y) for y in dl)
            o["daily_final"] = {"years": [dy[0], dy[-1]] if dy else None, "n_years": len(dy),
                                "days": int(sum(dl[str(y)]["days_read"] for y in dy)),
                                "years_with_missing": {y: dl[str(y)]["missing"][:3] for y in dy if dl[str(y)]["missing"]},
                                "same_grid_as_pentads": all(dl[str(y)]["meta"][r] == rec[str(yrs[0])]["meta"] for y in dy),
                                "split": "ERA5 daily ratios ('rnl')"}
            d = pre.get("days") or {}
            o["daily_prelim"] = {"after_final": d.get("after_final"), "days": len(d.get("preliminary", [])),
                                 "last": (d.get("preliminary") or [None])[-1], "split": "IMERG Late ratios ('sat')"}
        out[r] = o
    return out


def last_pentad(rec: dict) -> str | None:
    y = max(int(k) for k in rec)
    missing = {m.split(":")[0] for m in rec[str(y)]["missing"]}
    have = [f"{y}.{m:02d}.{p}" for m in range(1, 13) for p in range(1, 7) if f"{y}.{m:02d}.{p}" not in missing]
    return have[-1] if have else None


@safe
def paddy():
    p = jload(DATA / "paddy" / "paddy.json")
    return {r: {"paddy_ha_in_box": v.get("paddy_ha_in_box"), "cells_with_paddy": v.get("cells_with_paddy"),
                "tiles": {t: {"nodata": x["nodata"], "other_values": x["other_values"]} for t, x in (v.get("tiles") or {}).items()}}
            if r != "map" else v for r, v in p.items()}


@safe
def onset():
    on = pd.read_parquet(DATA / "onset" / "onset.parquet")
    out = {}
    for (r, rule, var, crit), g in on.groupby(["region", "rule", "variant", on["criterion"].fillna("-")]):
        st = g["status"].value_counts().to_dict()
        out.setdefault(r, []).append({"rule": rule, "variant": var, "criterion": None if crit == "-" else crit,
                                      "country_rule": bool(rule == COUNTRY_RULE.get(r)), "common_rule": bool(rule == "bmkg"),
                                      "units": int(g["unit_id"].nunique()),
                                      "seasons": [int(g["season"].min()), int(g["season"].max())],
                                      "unit_seasons": len(g), "status": {k: int(v) for k, v in st.items()},
                                      "dated_share": round(float(g["status"].isin(["onset", "onset_provisional"]).mean()), 4),
                                      "source": sorted(g["source"].dropna().unique().tolist())})
    return out




@safe
def radar():
    a = pd.read_parquet(DATA / "radar" / "acquisitions.parquet")
    a["date"] = pd.to_datetime(a["date"])
    rec = jload(DATA / "radar" / "radar.json") or {}
    out = {}
    for pilot, g in a.groupby("pilot"):
        orbits = []
        for (state, orb), h in g.groupby(["orbit_state", "relative_orbit"]):
            d = h["date"].sort_values()
            gaps = d.diff().dt.days.dropna()
            after = d[d > pd.Timestamp(S1A_END)]
            orbits.append({"orbit_state": state, "relative_orbit": int(orb), "acquisitions": len(h),
                           "first": str(d.min().date()), "last": str(d.max().date()),
                           "platforms": h["platform"].value_counts().to_dict(),
                           "per_year": {str(k): int(v) for k, v in d.dt.year.value_counts().sort_index().items()},
                           "median_revisit_days": float(gaps.median()) if len(gaps) else None,
                           "max_gap_days": float(gaps.max()) if len(gaps) else None,
                           "since_s1a_end": {"acquisitions": len(after),
                                             "median_revisit_days": float(after.diff().dt.days.dropna().median())
                                             if len(after) > 1 else None,
                                             "platforms": h.loc[h["date"] > pd.Timestamp(S1A_END), "platform"].value_counts().to_dict()},
                           "mean_paddy_valid_share": round(float(h["paddy_valid_share"].mean()), 4)})
        all_d = g["date"].drop_duplicates().sort_values()
        out[pilot] = {"name": PILOTS[pilot]["name"], "paddy_pixels": (rec.get(pilot) or {}).get("paddy_pixels"),
                      "paddy_share_of_window": (rec.get(pilot) or {}).get("paddy_share_of_window"),
                      "acquisitions": len(g), "distinct_dates": len(all_d),
                      "items_failed": (rec.get(pilot) or {}).get("items_failed"),
                      "median_revisit_days_any_orbit": float(all_d.diff().dt.days.dropna().median()),
                      "orbits": orbits}
    return out


@safe
def official():
    o = jload(DATA / "official" / "official.json") or {}
    v = jload(DATA / "official" / "vn_reports.json") or {}
    out = {r: [] for r in REGIONS}
    # Indonesia
    b = o.get("bps", {})
    if b.get("status") == "ok":
        k = pd.read_parquet(DATA / "official" / "idn_bps_kab_month.parquet")
        out["java"].append({"series": "BPS KSA harvested area by regency (West Java incl. Karawang)", "level": "regency",
                            "time_step": "month", "years": b["kab_month"]["years"],
                            "units": b["kab_month"]["regencies"], "path": "data/official/idn_bps_kab_month.parquet"})
        vv = pd.read_parquet(DATA / "official" / "idn_bps_vintages.parquet")
        out["java"].append({"series": "BPS monthly provincial harvested area / production with 3-month potensi, "
                                      "every saved vintage", "level": "province", "time_step": "month",
                            "vintages": sorted(vv["saved"].unique().tolist()), "vars": sorted(vv["var"].unique().tolist()),
                            "years": [int(vv["year"].min()), int(vv["year"].max())],
                            "path": "data/official/idn_bps_vintages.parquet",
                            "note": "the vintage archive started 2026-09-25 (cron); earlier vintages are gone"})
        del k
    # Viet Nam
    n = o.get("nso", {})
    if n.get("status") == "ok":
        d = pd.read_parquet(DATA / "official" / "vnm_nso_rice.parquet")
        m = d[d["mekong"]]
        out["mekong"].append({"series": "NSO rice area / yield / production by province and season "
                                        "(spring, autumn incl. thu dong, winter, whole year)",
                              "level": "province (13 pre-merger)", "time_step": "season x year",
                              "years": [int(m["year"].min()), int(m["year"].max())],
                              "provinces": int(m["province"].nunique()),
                              "preliminary_year": sorted(m.loc[m["preliminary"], "year"].unique().tolist()),
                              "path": "data/official/vnm_nso_rice.parquet"})
    p = v.get("ppd", {})
    if p.get("status") == "ok":
        out["mekong"].append({"series": "Ministry weekly crop-progress / pest bulletins: area by growth stage",
                              "level": "Nam Bo (South East + Mekong together); DBSCL in 2026 progress reports",
                              "time_step": "week, irregular", "listed_by_year": p.get("listed_by_year"),
                              "downloaded": p.get("downloaded"), "with_stage_rows": p.get("with_stage_rows"),
                              "failed": len(p.get("failed", [])), "path": "data/official/vnm_ppd_stages.parquet"})
    a = v.get("an_giang", {})
    if a.get("status") == "ok":
        out["mekong"].append({"series": "An Giang statistics office monthly report: season-to-date rice sown / "
                                        "harvested area, yield, output",
                              "level": "province (Kien Giang before July 2025, merged An Giang after)",
                              "time_step": "month (cumulative within season)", "by_year": a.get("by_year"),
                              "with_rice_rows": a.get("with_rice_rows"), "failed": len(a.get("failed", [])),
                              "path": "data/official/vnm_angiang_monthly.parquet"})
    # Philippines
    s = o.get("psa", {})
    if s.get("status") == "ok":
        out["central_luzon"].append({"series": "PSA palay area harvested and production, irrigated / rain-fed",
                                     "level": "province + Region III", "time_step": "quarter, semester, year",
                                     "years": s["tables"]["area_harvested"]["years"],
                                     "not_released_cells": s["tables"]["area_harvested"]["not_released"],
                                     "planted_area": "none published", "path": "data/official/phl_psa_palay.parquet"})
    t = o.get("oae", {})
    if t.get("status") == "ok":
        mp = t["datasets"].get("_monthly_planted", {})
        out["thai_central"].append({"series": "OAE monthly planted area by province, major and second rice",
                                    "level": "province (16)", "time_step": "month", "years": mp.get("years"),
                                    "provinces": mp.get("provinces"), "licence": "CC BY-NC (CKAN field)",
                                    "path": "data/official/tha_oae_planted_month.parquet"})
        out["thai_central"].append({"series": "OAE annual planted / harvested area, production, yield by province "
                                              "(major and second rice), and monthly production shares",
                                    "level": "province", "time_step": "crop year (month for production shares)",
                                    "licence": "'Other' (CKAN field)", "path": "data/official/tha_oae_rice_province.parquet"})
    c = o.get("camstat", {})
    if c.get("status") == "ok":
        q = c["queries"]
        out["tonle_sap"].append({"series": "CamStat paddy production, yield, harvested / cultivated area by province "
                                           "and season (wet / dry)", "level": "province", "time_step": "year x season",
                                 "years": (q.get("production") or {}).get("years"),
                                 "note": "the season split ends in 2016-2017", "path": "data/official/khm_camstat_paddy.parquet"})
        out["tonle_sap"].append({"series": "Cambodia Agriculture Survey: paddy planted / harvested area and quantity "
                                           "by province, no season", "level": "province", "time_step": "year",
                                 "years": [2019, 2024], "path": "data/official/khm_camstat_paddy.parquet"})
    return out


@safe
def enso():
    e = jload(DATA / "enso" / "enso.json")
    return {k: {"span": v["span"], "rows": v["rows"], "last_modified": v["last_modified"]} for k, v in e["files"].items()} \
        | {"official_index": e["official_index"]}


@safe
def cnn():
    c = jload(DATA / "cnn_cpu.json")
    return {"verdict": c["verdict"], "parameters": c["parameters"], "torch": c["torch"], "threads": c["threads"],
            "cells_per_second_4096x252": c["timing"]["4096x2x252"]["cells_per_second"], "output": c["output"],
            "input_trained": c["input_trained"]}


GAPS = [
    "Cambodia: no published onset rule; Tonle Sap units carry the common (BMKG) rule only",
    "Thailand: TMD's station-level wet-spell threshold was seen only in a journal excerpt (Moron et al. 2025)",
    "Viet Nam: no primary station/NCHMF document of the southern onset criteria was reachable",
    "PAGASA and TMD wind conditions are not applied (not derivable from rainfall)",
    "Philippines: no official planted-area or standing-crop series (PSA publishes harvest only)",
    "Indonesia: no public planting series; the BPS 3-month potensi vintages start 2026-09-25",
    "Viet Nam: ministry weekly reports give Nam Bo (SE + Mekong) or DBSCL totals, not provinces; 2026 has 6 reports "
    "(none after March); files whose name holds '&' are refused by the server",
    "Viet Nam: An Giang's own pre-merger monthly reports are not on the merged office's site (it carries Kien Giang's)",
    "Cambodia: the seasonal (wet/dry) province series ends 2016-2017; the survey tables 2019-2024 have no season",
    "NSO Viet Nam: autumn rice combines he thu and thu dong; no separate thu dong table",
    "Radar: the CNN classifies cropping intensity (non-rice/single/double/triple) on 100 m six-day series; it does "
    "not date planting",
]


def main() -> None:
    cov = {"built": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), "phase": "A (data only; no check computed)",
           "regions": {k: {"name": v["name"], "country": v["country"], "box": v["box"]} for k, v in REGIONS.items()},
           "units": units(), "rain": rain(), "paddy": paddy(), "onset": onset(), "radar": radar(),
           "official": official(), "enso": enso(), "cnn": cnn(), "gaps": GAPS}
    (DATA / "coverage.json").write_text(json.dumps(cov, indent=1, ensure_ascii=False, default=str))
    for k in ("units", "rain", "paddy", "onset", "radar", "official", "enso", "cnn"):
        v = cov[k]
        print(f"  {k}: {'NOT BUILT ' + v['not_built'] if isinstance(v, dict) and 'not_built' in v else 'ok'}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
