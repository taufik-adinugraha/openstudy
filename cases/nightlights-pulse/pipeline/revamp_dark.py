"""People who live where no light is seen from space (spec/revamp-2026-10.md: D-R2, D-R3 with amendments A1–A3, D-R4;
checks C-R1, C-R2, C-R3). Run on the research VM after revamp_fetch.py and revamp_bps.py.

  people   BPS's 2025 population of each regency (var 2790), spread over the regency's 15-arc-second cells in proportion
           to the buildings Google Open Buildings v3 detects there (confidence 0.75 or more). A regency with no
           detected building falls back on GHS-POP's spread, then on an even spread; each fallback is listed. So does
           a regency where the building map has a hole: more than half of GHS-POP's people in cells with no detected
           building (correction K2: all of Aceh and the Bird's Head of Papua).
  light    NOAA-20's 2025 composite (VJ146A4, AllAngle snow-free). A cell is lit when its radiance is above the 95th
           percentile of the empty land cells (no building, no GHS-POP person) in its whole-degree block, when the
           block has at least 200 of them; otherwise the national value. Fixed thresholds of 0.5 and 1.0 nW/cm²/sr
           are the sensitivity runs.
  left out cells within 3 km of a flare site (World Bank 2012–2025), within 5 km of the four nickel parks (as the
           energy case places them), and cells with no 2025 value; the people in them are reported.

Writes data/revamp/: people_15s.tif, light_class_15s.tif (0 no value, 1 no light seen, 2 lit, 3 left out),
empty_land_15s.tif (the background's cells), dark_regency.parquet, dark_province.parquet and checks_dark.json.

    uv run --no-project --python 3.12 --with numpy --with pandas --with pyarrow --with rasterio --with geopandas \\
        python pipeline/revamp_dark.py
"""
from __future__ import annotations

import importlib.util
import json
import math
import os

os.environ.setdefault("OGR_GEOJSON_MAX_OBJ_SIZE", "0")                 # the boundaries and seas hold features over 200 MB

import numpy as np
import pandas as pd

import config

REV = config.DATA_DIR / "revamp"
RES = 1 / 240
GRID = config.BBOX
FLARE_KM, PARK_KM = 3.0, 5.0
BG_PCTL, BG_MIN_CELLS = 95, 200
FIXED = (0.5, 1.0)
PASS = {"C-R1": 0.40, "C-R2": 0.60, "C-R3_pp": 3.0, "C-R3_rho": 0.80}
HOLE_SHARE = 0.5                     # K2: the share of a regency's GHS-POP people outside any detected building
YEAR = 2025


def nickel_parks() -> list[dict]:
    """The four parks as the energy case's config gives them (CREA's coordinates), read rather than retyped."""
    path = config.CASE_DIR.parent / "energy-transition" / "pipeline" / "config.py"
    spec = importlib.util.spec_from_file_location("energy_config", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return [{"id": p["id"], "lat": p["lat"], "lon": p["lon"]} for p in mod.NICKEL_PARKS]


def grid_shape():
    w, s, e, n = GRID
    return int(round((n - s) / RES)), int(round((e - w) / RES))


def grid_transform():
    from rasterio.transform import from_origin
    return from_origin(GRID[0], GRID[3], RES, RES)


def read_on_grid(path) -> np.ndarray:
    import rasterio
    from rasterio.windows import from_bounds
    with rasterio.open(path) as src:
        win = from_bounds(*GRID, src.transform).round_offsets().round_lengths()
        a = src.read(1, window=win)
    assert a.shape == grid_shape(), (path, a.shape)
    return a


def write(arr, name, dtype, nodata=None):
    import rasterio
    rows, cols = arr.shape
    with rasterio.open(REV / name, "w", driver="GTiff", height=rows, width=cols, count=1, dtype=dtype, crs="EPSG:4326",
                       transform=grid_transform(), nodata=nodata, tiled=True, compress="deflate",
                       predictor=3 if dtype.startswith("float") else 2) as dst:
        dst.write(arr.astype(dtype), 1)


def regency_raster(out_shape=None, transform=None) -> tuple[np.ndarray, list[str]]:
    """Each cell's regency (index into codes, 0 = none), by the cell's centre; a regency too small to hold any cell's
    centre gets the cells it touches. The case's 15-arc-second grid unless another grid is given. Kept in
    data/revamp/ once made, since reading the boundaries takes about 1 GB of memory."""
    import rasterio
    out_shape, transform = out_shape or grid_shape(), transform or grid_transform()
    key = (f"regency_{out_shape[0]}x{out_shape[1]}_{transform.c:.5f}_{transform.f:.5f}_{abs(transform.a):.7f}"
           .replace("-", "m"))
    tif, js = REV / f"{key}.tif", REV / "regency_codes.json"
    if tif.exists() and js.exists():
        with rasterio.open(tif) as src:
            return src.read(1), json.loads(js.read_text())
    reg, codes = _regency_raster(out_shape, transform)
    REV.mkdir(parents=True, exist_ok=True)
    with rasterio.open(tif, "w", driver="GTiff", height=out_shape[0], width=out_shape[1], count=1, dtype="int16",
                       crs="EPSG:4326", transform=transform, nodata=None, tiled=True, compress="deflate") as dst:
        dst.write(reg, 1)
    js.write_text(json.dumps(codes))
    return reg, codes


def _regency_raster(out_shape, transform) -> tuple[np.ndarray, list[str]]:
    import geopandas as gpd
    from rasterio import features
    gdf = gpd.read_file(config.BOUNDARIES)[[config.REGION_ID, "geometry"]]
    xw = pd.read_csv(config.CROSSWALK.parent / "region_crosswalk.csv", dtype=str)
    xw = xw[xw["match"] != "EXCLUDED"]
    gdf = gdf.merge(xw[[config.REGION_ID, "bps_code"]], on=config.REGION_ID)
    codes = sorted(gdf["bps_code"].unique())
    idx = {c: i + 1 for i, c in enumerate(codes)}
    pairs = [(g, idx[c]) for g, c in zip(gdf.geometry, gdf["bps_code"])]
    reg = features.rasterize(pairs, out_shape=out_shape, transform=transform, fill=0, dtype="int16")
    have = np.bincount(reg.ravel(), minlength=len(codes) + 1)
    from shapely.geometry import box
    frame = box(transform.c, transform.f + out_shape[0] * transform.e, transform.c + out_shape[1] * transform.a,
                transform.f)
    inside = {i for g, i in pairs if g.intersects(frame)}               # regencies on this grid at all
    small = [i for i in range(1, len(codes) + 1) if have[i] == 0 and i in inside]
    if small:
        touch = features.rasterize([p for p in pairs if p[1] in small], out_shape=out_shape,
                                   transform=transform, fill=0, dtype="int16", all_touched=True)
        reg = np.where((reg == 0) & (touch > 0), touch, reg)
        print(f"[dark] {len(small)} regencies too small for a cell centre: {[codes[i - 1] for i in small]}")
    return reg, codes


def near_mask(points: list[tuple[float, float]], km: float, bbox=GRID, res=RES) -> np.ndarray:
    """Cells whose centre lies within km of any of the points, on a grid of res degrees over bbox."""
    w, s, e, n = bbox
    rows, cols = int(round((n - s) / res)), int(round((e - w) / res))
    m = np.zeros((rows, cols), dtype=bool)
    for lat, lon in points:
        dlat, dlon = km / 111.32, km / (111.32 * math.cos(math.radians(lat)))
        r0, r1 = max(0, int((n - lat - dlat) / res)), min(rows, int((n - lat + dlat) / res) + 2)
        c0, c1 = max(0, int((lon - dlon - w) / res)), min(cols, int((lon + dlon - w) / res) + 2)
        if r0 >= r1 or c0 >= c1:
            continue
        clat = n - (np.arange(r0, r1) + 0.5) * res
        clon = w + (np.arange(c0, c1) + 0.5) * res
        # haversine distance from the point to each cell's centre
        p1, p2 = np.radians(lat), np.radians(clat)[:, None]
        a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(clon - lon)[None, :] / 2) ** 2
        m[r0:r1, c0:c1] |= 6371.0 * 2 * np.arcsin(np.sqrt(a)) <= km
    return m


def background(rad, empty) -> tuple[np.ndarray, dict]:
    """The lit threshold for every cell: the 95th percentile of the empty land cells' radiance in its whole-degree
    block, or the national value where the block has fewer than 200 of them."""
    rows, cols = rad.shape
    w, s, e, n = GRID
    national = float(np.percentile(rad[empty], BG_PCTL))
    bg = np.full(rad.shape, national, dtype="float32")
    blocks, used = 0, 0
    for lat_top in range(math.ceil(n), math.floor(s), -1):            # whole-degree rows of blocks, north to south
        r0, r1 = max(0, round((n - lat_top) / RES)), min(rows, round((n - lat_top + 1) / RES))
        if r0 >= r1:
            continue
        for lon_w in range(math.floor(w), math.ceil(e)):
            c0, c1 = max(0, round((lon_w - w) / RES)), min(cols, round((lon_w + 1 - w) / RES))
            if c0 >= c1:
                continue
            em = empty[r0:r1, c0:c1]
            k = int(em.sum())
            if k == 0:
                continue
            blocks += 1
            if k >= BG_MIN_CELLS:
                bg[r0:r1, c0:c1] = np.percentile(rad[r0:r1, c0:c1][em], BG_PCTL)
                used += 1
    return bg, {"national": national, "blocks_with_empty_land": blocks, "blocks_with_own_value": used}


def spearman(a: pd.Series, b: pd.Series) -> tuple[float, int]:
    ok = a.notna() & b.notna()
    return float(a[ok].rank().corr(b[ok].rank())), int(ok.sum())


def main() -> int:
    REV.mkdir(parents=True, exist_ok=True)
    reg, codes = regency_raster()
    nreg = len(codes) + 1
    land = reg > 0

    # float32 throughout: the grid has 49 million cells and the VM 3.8 GB
    bld = read_on_grid(REV / "buildings_15s.tif").astype("float32")
    ghs = read_on_grid(REV / "ghs_pop_2025_15s.tif").astype("float32")
    rad = read_on_grid(REV / f"bm_VJ146A4_{YEAR}_radiance.tif").astype("float32")

    # people: BPS totals spread by buildings (D-R2)
    bps = pd.read_parquet(config.DATA_DIR / "bps_people.parquet")
    pop = bps[(bps["var_id"] == 2790) & (bps["year"] == YEAR)].set_index("xw_code")["value"]
    total = np.array([0.0] + [float(pop.get(c, np.nan)) for c in codes])
    missing = [c for c in codes if c not in pop.index]
    total = np.nan_to_num(total)
    b_reg = np.bincount(reg.ravel(), weights=bld.ravel(), minlength=nreg)
    g_reg = np.bincount(reg.ravel(), weights=ghs.ravel(), minlength=nreg)
    n_reg = np.bincount(reg.ravel(), minlength=nreg).astype("float64")
    # correction K2: Open Buildings v3 has holes (all of Aceh, the Bird's Head of Papua), where a few stray detections
    # at a regency's edge would take its whole population. A regency where more than half of GHS-POP's people live in
    # cells with no detected building is spread by GHS-POP, like one with no building at all
    g_nob = np.bincount(reg.ravel(), weights=np.where(bld == 0, ghs, np.float32(0)).ravel(), minlength=nreg)
    hole = (g_reg > 0) & (g_nob > HOLE_SHARE * g_reg)
    by_b, by_g = (b_reg > 0) & ~hole, ((b_reg == 0) | hole) & (g_reg > 0)
    by_e = ~by_b & ~by_g & (n_reg > 0)
    people = np.where(by_b, total / np.maximum(b_reg, 1), 0).astype("float32")[reg]
    people *= bld
    tmp = np.where(by_g, total / np.maximum(g_reg, 1e-9), 0).astype("float32")[reg]
    tmp *= ghs
    people += tmp
    del tmp
    people += np.where(by_e, total / np.maximum(n_reg, 1), 0).astype("float32")[reg]
    people[~land] = 0
    how = np.where(by_b, "buildings", np.where(by_g, np.where(hole, "ghs (building map hole)", "ghs"), "even"))
    fallbacks = {codes[i - 1]: str(how[i]) for i in range(1, nreg) if how[i] != "buildings"}
    write(people, "people_15s.tif", "float32")

    # left out (D-R3, A3)
    flares = pd.read_csv(REV / "flares_worldbank_idn_sites.csv")
    parks = nickel_parks()
    out_flare = near_mask(list(zip(flares["lat"], flares["lon"])), FLARE_KM)
    out_park = near_mask([(p["lat"], p["lon"]) for p in parks], PARK_KM)
    novalue = ~np.isfinite(rad)
    left_out = out_flare | out_park | novalue
    use = land & ~left_out

    # light (D-R3, A1)
    empty = use & (bld == 0) & (ghs == 0)
    write(empty, "empty_land_15s.tif", "uint8")                       # the sky model takes its floors from these
    bg, bginfo = background(np.where(np.isfinite(rad), rad, 0), empty)
    lit = use & (rad > bg)
    del bg
    dark = use & ~lit
    cls = np.ones(rad.shape, dtype="uint8")
    cls[lit] = 2
    cls[left_out] = 3
    cls[novalue | ~land] = 0
    write(cls, "light_class_15s.tif", "uint8", 0)
    del cls

    def by_reg(mask, weights):
        return np.bincount(reg[mask], weights=weights[mask], minlength=nreg)

    pop_used = by_reg(use, people)
    rows = []
    for i in range(1, nreg):
        rows.append({"xw_code": codes[i - 1], "pop_bps": total[i], "spread": str(how[i]), "pop_used": pop_used[i]})
    df = pd.DataFrame(rows)
    df["pop_flare"] = by_reg(land & out_flare, people)[1:]
    df["pop_park"] = by_reg(land & out_park & ~out_flare, people)[1:]
    df["pop_novalue"] = by_reg(land & novalue & ~out_flare & ~out_park, people)[1:]
    df["dark_pop"] = by_reg(dark, people)[1:]
    df["dark_share"] = df["dark_pop"] / df["pop_used"]
    for t in FIXED:
        df[f"dark_share_{t}"] = by_reg(use & ~(rad > t), people)[1:] / df["pop_used"]
    ghs_used = by_reg(use, ghs)[1:]
    df["ghs_used"] = ghs_used
    df["ghs_dark"] = by_reg(dark, ghs)[1:]
    df["dark_share_ghs"] = df["ghs_dark"] / df["ghs_used"]
    hrsl_path = REV / "hrsl_2020_15s.tif"                                # D-R2's third estimate, reported only
    if hrsl_path.exists():
        hrsl = read_on_grid(hrsl_path).astype("float32")
        hrsl[~np.isfinite(hrsl) | (hrsl < 0)] = 0
        df["hrsl_used"] = by_reg(use, hrsl)[1:]
        df["hrsl_dark"] = by_reg(dark, hrsl)[1:]
        df["dark_share_hrsl"] = df["hrsl_dark"] / df["hrsl_used"]
        del hrsl
    df["cells"] = n_reg[1:]
    df["empty_land_cells"] = np.bincount(reg[empty], minlength=nreg)[1:]

    el = bps[(bps["var_id"] == 2832) & (bps["year"] == YEAR)].set_index("xw_code")["value"]
    df["hh_without_electricity_pct"] = 100 - df["xw_code"].map(el)
    names = bps.drop_duplicates("xw_code").set_index("xw_code")["bps_name"]
    df["name"] = df["xw_code"].map(names)

    # 2025 provinces: the Papua regencies that moved in 2022 take their new province's code
    moved = bps[bps["new_code"]].drop_duplicates("xw_code").set_index("xw_code")["bps_code"]
    df["province"] = [moved[c][:2] + "00" if c in moved.index else c[:2] + "00" for c in df["xw_code"]]
    prov = df.groupby("province")[["pop_used", "dark_pop", "pop_bps"]].sum()
    prov["dark_share"] = prov["dark_pop"] / prov["pop_used"]
    pe = pd.read_parquet(config.DATA_DIR / "bps_electricity_prov.parquet")
    pe = pe[pe["year"] == YEAR]
    for var, col in ((87, "hh_without_pln_pct"), (772, "hh_without_electricity_pct")):
        prov[col] = 100 - prov.index.map(pe[pe["var_id"] == var].set_index("bps_code")["value"])
    pnames = pe.drop_duplicates("bps_code").set_index("bps_code")["bps_name"]
    prov["name"] = prov.index.map(pnames)

    df.to_parquet(REV / "dark_regency.parquet", index=False)
    prov.reset_index().to_parquet(REV / "dark_province.parquet", index=False)

    # the checks
    r1, n1 = spearman(df["dark_share"], df["hh_without_electricity_pct"])
    r2, n2 = spearman(prov["dark_share"], prov["hh_without_pln_pct"])
    nat = float(df["dark_pop"].sum() / df["pop_used"].sum())
    nat_ghs = float(df["ghs_dark"].sum() / df["ghs_used"].sum())
    scaled = (df["dark_share_ghs"] * df["pop_used"]).sum() / df["pop_used"].sum()
    r3, n3 = spearman(df["dark_share"], df["dark_share_ghs"])
    pp = abs(nat_ghs - nat) * 100
    third = ({"dark_share_hrsl": float(df["hrsl_dark"].sum() / df["hrsl_used"].sum()),
              "rho_with_buildings": spearman(df["dark_share"], df["dark_share_hrsl"])[0]}
             if "hrsl_used" in df else None)
    out = {
        "made_from": {"light": f"VJ146A4 {YEAR}", "people": f"BPS var 2790 {YEAR} spread by Open Buildings v3",
                      "survey": f"BPS var 2832 (regency) and 87 (province), {YEAR}"},
        "national": {"pop_used": float(df["pop_used"].sum()), "dark_pop": float(df["dark_pop"].sum()),
                     "dark_share": nat, "dark_share_ghs": nat_ghs, "dark_share_ghs_scaled_to_bps": float(scaled),
                     **{f"dark_share_{t}": float((df[f"dark_share_{t}"] * df["pop_used"]).sum() / df["pop_used"].sum())
                        for t in FIXED},
                     "pop_left_out": {"flares": float(df["pop_flare"].sum()), "nickel_parks": float(df["pop_park"].sum()),
                                      "no_value": float(df["pop_novalue"].sum())},
                     "pop_bps_total": float(np.nansum(total))},
        "third_estimate_hrsl_2020": third,
        "background": bginfo,
        "spread_fallbacks": fallbacks,
        "building_map_holes": {"rule": f"more than {HOLE_SHARE:.0%} of the regency's GHS-POP people in cells with no "
                                        "detected building (correction K2)",
                               "regencies": int(hole[1:].sum()), "ghs_people": float(g_reg[1:][hole[1:]].sum()),
                               "bps_people": float(total[1:][hole[1:]].sum())},
        "regencies_without_bps_population": missing,
        "checks": {
            "C-R1": {"rho": r1, "n": n1, "pass_mark": PASS["C-R1"], "passed": bool(r1 >= PASS["C-R1"])},
            "C-R2": {"rho": r2, "n": n2, "pass_mark": PASS["C-R2"], "passed": bool(r2 >= PASS["C-R2"])},
            "C-R3": {"national_pp_apart": pp, "rho": r3, "n": n3, "pass_marks": [PASS["C-R3_pp"], PASS["C-R3_rho"]],
                     "passed": bool(pp <= PASS["C-R3_pp"] and r3 >= PASS["C-R3_rho"])},
        },
    }
    (REV / "checks_dark.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["national"], indent=1))
    print(json.dumps(out["checks"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
