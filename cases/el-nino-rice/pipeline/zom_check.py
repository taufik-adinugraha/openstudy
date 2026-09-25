"""Is BMKG's rule implemented as BMKG applies it? CHIRPS against BMKG's normal onsets per zone.

Not G-K0 (definitions, "G-K0, and what stands beside it"): BMKG publishes no observed onset per
zone and season, so G-K0 stays pending and says why. This compares what BMKG does publish, each
season zone's NORMAL onset, with the same rule applied to CHIRPS over the zone.

Zones: BMKG's official 342-zone set (normals 1981-2010) first, the 699-zone set (normals
1991-2020) second. Two CHIRPS normals each: the rule on the zone's mean dasarian rainfall over
the normal period, and the median of its season-by-season onsets.
Writes data/zom_check.json and data/check_G-K0.json (status pending, with the reason).
"""

from __future__ import annotations

import csv
import json

import numpy as np
import pandas as pd

from config import DATA, GATES, ONSET_RULE
from definitions import ZOM_CHECK
from onset import CUBES
from paddy import cell_area_ha, chirps_grid

RAW = DATA / "raw" / "bmkg"
SUPER = 10
GATE = next(g for g in GATES if g["id"] == "G-K0")


def season_order(idx: int) -> int:
    """Dasarian index 1-36 (1 = January I) to position in a season starting 1 August (Aug I = 0)."""
    return idx - 22 if idx >= 22 else idx + 14


def zones(which: str):
    import geopandas as gpd

    if which == "zom342":
        g = gpd.read_file(RAW / "zom407_jawa_bali.geojson")
        g = g[g["keterangan"].astype(str).str.strip().str.upper() == "ZOM"].copy()
        attrs = {int(float(r["no_zom"])): r for r in csv.DictReader(open(RAW / "zom_old342_java_bali_attrs.csv"))
                 if r["no_zom"].replace(".", "").isdigit()}                # "N25", "N26": non-zones
        g["zone"] = g["no_zom"].astype(str).str.strip().astype(float).astype(int)
        g["normal_idx"] = g["zone"].map(lambda z: int(float(attrs[z]["idx_normal"])) if z in attrs
                                        and attrs[z]["idx_normal"] not in ("", "0", "0.0") else np.nan)
        g["label"] = g["zone"].astype(str)
        years = (1981, 2010)
    else:
        g = gpd.read_file(RAW / "zom9120_699_java_bali.geojson")
        norm = {int(r["no_zom"]): r for r in csv.DictReader(open(RAW / "zom9120_normal_java_bali.csv"))}
        g["zone"] = g["NOZOM_NAS"].astype(int)
        g["normal_idx"] = g["zone"].map(lambda z: int(norm[z]["amh1_idx"]) if norm.get(z, {}).get("amh1_idx") else np.nan)
        g["label"] = g["NOZOM_PROV"]
        years = (1991, 2020)
    g = g.dissolve(by="zone", aggfunc="first").reset_index()
    return g.to_crs(4326), years


def zone_weights(g) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    from rasterio.features import rasterize
    from rasterio.transform import from_origin

    m = chirps_grid()
    rows, cols, res = m["rows"], m["cols"], m["res"]
    t = from_origin(m["west"], m["north"], res / SUPER, res / SUPER)
    ids = rasterize(((geom, i + 1) for i, geom in enumerate(g.geometry)), out_shape=(rows * SUPER, cols * SUPER),
                    transform=t, fill=0, dtype="int32")
    blocks = ids.reshape(rows, SUPER, cols, SUPER).transpose(0, 2, 1, 3).reshape(rows * cols, SUPER * SUPER)
    lat_c = m["north"] - (np.arange(rows) + 0.5) * res
    cell_ha = np.repeat(cell_area_ha(lat_c, res), cols)
    w = np.zeros((len(g), rows * cols))
    for k in range(1, len(g) + 1):
        w[k - 1] = (blocks == k).sum(axis=1) / SUPER ** 2 * cell_ha
    used = np.flatnonzero(w.sum(axis=0) > 0)
    return w[:, used], used, np.array([rows, cols])


def zone_dasarian(w: np.ndarray, used: np.ndarray) -> dict[int, np.ndarray]:
    """year -> zones x 36 dasarian rainfall (mm)."""
    out = {}
    for f in sorted(CUBES.glob("*.npz")):
        cube = np.load(f)["rain"].reshape(72, -1)[:, used].astype("float64")
        ok = np.isfinite(cube)
        num = np.where(ok, cube, 0.0) @ w.T
        den = ok.astype(float) @ w.T
        with np.errstate(invalid="ignore", divide="ignore"):
            p = np.where(den > 0, num / den, np.nan)                  # 72 x zones
        out[int(f.stem)] = (p[0::2] + p[1::2]).T                      # zones x 36
    return out


def rule_on(series: np.ndarray) -> int | None:
    """Season position (Aug I = 0) of the first dasarian meeting BMKG's rule, searching to Mar III."""
    thr, follow = ONSET_RULE["dasarian_mm"], ONSET_RULE["following_dasarian"]
    for k in range(0, 24):
        if k + follow < len(series) and (series[k:k + follow + 1] >= thr).all():
            return k
    return None


def season_series(d: dict, y: int, z: int) -> np.ndarray | None:
    if y not in d or y + 1 not in d:
        return None
    return np.r_[d[y][z, 21:], d[y + 1][z, :21]]                      # Aug I .. Jul III


def compare(which: str) -> dict:
    g, (y0, y1) = zones(which)
    w, used, _ = zone_weights(g)
    d = zone_dasarian(w, used)
    rows = []
    for z in range(len(g)):
        norm = g["normal_idx"].iloc[z]
        if not np.isfinite(norm):
            continue
        seasons = [season_series(d, y, z) for y in range(y0, y1 + 1)]
        seasons = [s for s in seasons if s is not None and np.isfinite(s[:26]).all()]
        if not seasons:                                   # a zone with no CHIRPS cell (tiny islands)
            rows.append({"zone": g["label"].iloc[z], "bmkg": season_order(int(norm)), "no_rain_data": True})
            continue
        clim = rule_on(np.mean(seasons, axis=0))
        each = [rule_on(s) for s in seasons]
        each = [24 if e is None else e for e in each]
        rows.append({"zone": g["label"].iloc[z], "bmkg": season_order(int(norm)),
                     "chirps_climatology": clim, "chirps_median": float(np.median(each))})
    r = pd.DataFrame(rows)
    gone = r[r.get("no_rain_data", pd.Series(False, index=r.index)).fillna(False).astype(bool)]
    r = r.drop(index=gone.index)
    out = {"zones": len(r), "normal_years": [y0, y1], "no_rain_data": gone["zone"].tolist()}
    for col in ("chirps_climatology", "chirps_median"):
        diff = (r[col] - r["bmkg"]).astype(float)
        out[col] = {"within_1_dasarian": float((diff.abs() <= ZOM_CHECK["within_dasarian"]).mean()),
                    "mean_difference_dasarian": float(diff.mean()), "median_abs": float(diff.abs().median()),
                    "no_onset": int(r[col].isna().sum())}
    out["rows"] = r.to_dict(orient="records")
    return out


def main() -> None:
    res = {"what": "CHIRPS under BMKG's rule against BMKG's published NORMAL onset per zone; not G-K0",
           "zom342": compare("zom342"), "zom699": compare("zom699"), "counted_as_gate": False}
    (DATA / "zom_check.json").write_text(json.dumps(res, indent=1, default=float))
    g0 = {"id": "G-K0", "name": GATE["name"], "kind": GATE["kind"], "rule": GATE["rule"], "status": "pending",
          "outcome": "not evaluable as written: we found no public archive of BMKG's observed onsets per season "
                     "zone for past seasons",
          "needs": "BMKG's observed onsets per season zone and season (requested)",
          "run_history": ["2026-09-25 08:52 UTC: first run; status pending, reason recorded.",
                          "2026-09-26 re-run after review under a new freeze; the reason is reworded to what was "
                          "searched and not found, not a claim about what BMKG publishes."],
          "beside_it": "data/zom_check.json compares CHIRPS with BMKG's normal onsets; not counted as this check"}
    (DATA / "check_G-K0.json").write_text(json.dumps(g0, indent=1))
    for k in ("zom342", "zom699"):
        r = res[k]
        print(f"  {k} ({r['zones']} zones, normals {r['normal_years']}): "
              + "; ".join(f"{c}: {100 * r[c]['within_1_dasarian']:.0f}% within one dasarian, "
                          f"mean diff {r[c]['mean_difference_dasarian']:+.2f}" for c in ("chirps_climatology", "chirps_median")))


if __name__ == "__main__":
    main()
