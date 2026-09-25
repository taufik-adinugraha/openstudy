"""Write openstudy/src/data/regencies.json for /learn/trees/ from the poverty case's data.

One row per regency for the case's latest year: the official poverty rate (BPS P0, the
case's target), ten of the case's thirty-one features chosen because a reader can picture
them, and the case's own out-of-fold LightGBM predictions under its three tests. Nothing
is modelled here; this only copies and rounds.

The case's data directory is not in git (it is rebuilt by its pipeline), so this runs
where that directory is, with pandas and pyarrow:

    uv run --no-project --with pandas --with pyarrow python openstudy/tools/export_regencies.py \
        cases/poverty-map/data  openstudy/src/data/regencies.json
"""
import json, math, sys
from pathlib import Path
import pandas as pd

src, out = Path(sys.argv[1]), Path(sys.argv[2])
f = pd.read_parquet(src / "features_adm2.parquet")
cv = pd.read_parquet(src / "cv_predictions.parquet")
meta = json.loads((src / "features_meta.json").read_text())
year = int(f.year.max())
f = f[f.year == year].set_index("bps_code")
cv = cv[cv.year == year].set_index("bps_code")
assert len(f) == len(cv) == meta["adm2_units"], (len(f), len(cv))

# key in the case, label, unit, multiplier for display, source, decimals
FEATURES = [
    ("lc_crop",            "Cropland",               "% of land",  100,  "ESA WorldCover 2021", 1),
    ("roof_m2_per_capita", "Roof area per person",   "m²",         1,    "Google Open Buildings v3 + WorldPop", 1),
    ("roof_mean_m2",       "Average roof",           "m²",         1,    "Google Open Buildings v3", 0),
    ("roof_share_lt40",    "Small roofs, under 40 m²", "% of roofs", 100, "Google Open Buildings v3", 1),
    ("lights_per_capita",  "Night light per person", "relative",   1000, "NASA Black Marble + WorldPop", 2),
    ("lc_built",           "Built-up land",          "% of land",  100,  "ESA WorldCover 2021", 1),
    ("lc_tree",            "Tree cover",             "% of land",  100,  "ESA WorldCover 2021", 1),
    ("pop_density",        "People per km²",         "per km²",    1,    "WorldPop", 0),
    ("is_java",            "On Java",                "yes/no",     1,    "Boundaries", 0),
    ("is_kota",            "A city (kota)",          "yes/no",     1,    "BPS", 0),
]
def r(x, d):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), d)

rows = []
for code in f.index:
    a, c = f.loc[code], cv.loc[code]
    rows.append([code, str(a.bps_name), str(a.prov_code), r(c.lon, 3), r(c.lat, 3), r(a.p0_pct, 2),
                 [r(a[k] * m, d + 2) for k, _, _, m, _, d in FEATURES],
                 r(c.pred_lopo, 2), r(c.pred_random, 2), r(c.pred_block, 2)])
doc = {
    "year": year,
    "target": {"key": "p0_pct", "label": "Poverty rate", "unit": "% of people", "source": f"BPS, {year}"},
    "note": "Ten of the poverty case's features, and its own out-of-fold LightGBM predictions (all 31 features, panel-trained).",
    "features": [{"key": k, "label": l, "unit": u, "source": s, "decimals": d, "binary": u == "yes/no"} for k, l, u, _, s, d in FEATURES],
    "provinces": meta["provinces"],
    "columns": ["code", "name", "prov", "lon", "lat", "y", "x", "case_lopo", "case_random", "case_block"],
    "rows": rows,
}
out.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")))
print(f"{len(rows)} regencies, {year}, {out.stat().st_size / 1024:.1f} KB -> {out}")
