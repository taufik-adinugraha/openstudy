"""The revamp's regency results for the page's map and the dark-sky finder: web/public/data/revamp_regencies.json.

One entry per regency, keyed by the boundary's shapeID (as web/public/data/regencies.geojson is), from the tables the
VM steps wrote (spec/revamp-2026-10.md): people where no light is seen beside the household survey (D-R3, D-R4), how
fast the light grew (D-R5), how bright the sky is where its people live and the nearest sky at each level, with the way
there (D-R7). Figures are the tables' own, rounded for the page; nothing is computed afresh.

Growth comes in two units (revamp_growth.py): growth_pct_yr, pop_pct_yr and gdp_pct_yr are true percentages a year, what
a page prints; growth_log_yr, pop_log_yr and gdp_log_yr are 100 x the slope of the natural logarithm, what the study's
fits are run on (and what the three *_pct_yr fields held until 6 November 2026).

    uv run --no-project --with pandas --with pyarrow python pipeline/revamp_web.py
"""
from __future__ import annotations

import json
import math

import pandas as pd

import config
from revamp_export import province_name

REV = config.DATA_DIR / "revamp"
OUT = config.CASE_DIR / "web" / "public" / "data" / "revamp_regencies.json"
LEVELS = ("milky_way", "truly_dark", "pristine")


def r(x, nd=1):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), nd)


def main() -> int:
    xw = pd.read_csv(config.DATA_DIR / "crosswalk" / "region_crosswalk.csv", dtype=str)
    xw = xw[xw["match"] != "EXCLUDED"]
    dark = pd.read_parquet(REV / "dark_regency.parquet").set_index("xw_code")
    sky = pd.read_parquet(REV / "darksky_regency.parquet").set_index("xw_code")
    grow = pd.read_parquet(REV / "growth_regency.parquet").set_index("xw_code")
    names = dark["name"].to_dict()
    prov = pd.read_parquet(REV / "dark_province.parquet").set_index("province")["name"].map(province_name).to_dict()
    out = {}
    for sid, code in zip(xw["shapeID"], xw["bps_code"]):
        if code not in dark.index:
            continue
        d, e = dark.loc[code], {}
        e.update({"code": code, "name": d["name"], "province": prov.get(d["province"]),
                  "people": int(round(d["pop_bps"])) if pd.notna(d["pop_bps"]) else None,
                  "dark": r(d["dark_share"], 3), "dark_people": int(round(d["dark_pop"])),
                  "electricity_pct": r(100 - d["hh_without_electricity_pct"], 1) if pd.notna(d["hh_without_electricity_pct"]) else None,
                  "spread": d["spread"]})
        if code in grow.index:
            g = grow.loc[code]
            e["growth_pct_yr"] = r(g["light_pct_yr"], 1)
            e["pop_pct_yr"] = r(g["pop_pct_yr"], 2)
            e["gdp_pct_yr"] = r(g["gdp_pct_yr"], 2)
            e["growth_log_yr"] = r(g["light_log_yr"], 1)
            e["pop_log_yr"] = r(g["pop_log_yr"], 2)
            e["gdp_log_yr"] = r(g["gdp_log_yr"], 2)
            e["well_observed"] = bool(g["well_observed"])
        if code in sky.index:
            s = sky.loc[code]
            mag = float(s["start_mag"])
            e["sky_mag"] = r(mag, 2)
            e["sky_ratio"] = r(10 ** ((22.0 - mag) / 2.5) - 1, 2)          # artificial light as a multiple of the natural sky
            for lv in LEVELS:
                if pd.isna(s.get(f"{lv}_km")):
                    e[lv] = None
                    continue
                e[lv] = {"km": r(s[f"{lv}_km"], 0), "lat": r(s[f"{lv}_lat"], 4), "lon": r(s[f"{lv}_lon"], 4),
                         "in": names.get(s[f"{lv}_regency"]), "mag": r(s[f"{lv}_mag"], 2), "maps": s[f"{lv}_maps"],
                         "clear": [r(x, 2) for x in json.loads(s[f"{lv}_clear_by_month"])],
                         "best": json.loads(s[f"{lv}_best_months"])}
            if e.get("milky_way"):
                e["milky_way"]["core_hours"] = json.loads(s["milky_way_hours_by_month"])
        out[sid] = e
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    print(f"[web] wrote {OUT.relative_to(config.CASE_DIR)}: {len(out)} regencies, {OUT.stat().st_size / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
