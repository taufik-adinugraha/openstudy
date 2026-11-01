"""Stage 4b · rwi — the pre-registered independent comparison with Meta's Relative Wealth Index.

Implements the amendment at the end of config.py EXACTLY: the RWI block, G-F5 and G-F6, their
thresholds and aggregation rules, committed in ea7b3fb (2026-09-25 22:42 UTC) before any RWI
value was compared with BPS or with this case's estimates. Nothing here re-fits the model or
touches G-F1…G-F4. This module measures and records; validate.py turns the record into the two
gate entries of stats.json.

What the amendment left open is decided in DECISIONS below, in code, before the first run, and
travels with the result so a reader can see each choice and its date.

Inputs (all already produced by earlier stages, plus two downloads):
  data/cv_predictions.parquet    held-out leave-one-province-out predictions (the rows G-F1 scores)
  data/estimates_adm3.parquet    kecamatan estimates, and each kecamatan's regency as this case uses it
  data/bps_poverty.parquet       BPS P0, for the 2019 comparison
  data/model_stats.json          latest_year
  data/boundaries/adm3.parquet   COD-AB kecamatan polygons
  data/raw/rwi/idn_relative_wealth_index.csv            HDX, CC BY-NC 4.0 (downloaded if absent)
  data/raw/worldpop/idn_pop_2020_CN_100m_R2025A_v1.tif  WorldPop, CC BY 4.0 (downloaded if absent;
                                                        population weights only, decides nothing)
Output:
  data/rwi_check.json

    uv run python pipeline/rwi.py        # or: make rwi
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import requests

import config

OUT = config.DATA_DIR / "rwi_check.json"
RWI_CSV = config.RAW / "rwi" / config.RWI["file"]
RWI_URL = ("https://data.humdata.org/dataset/76f2a2ea-ba50-40f5-b79c-db95d668b843/resource/"
           "b7238173-c1cf-4db1-bbe9-b6bd01420c7d/download/idn_relative_wealth_index.csv")
RWI_HDX_MD5 = "92b8034d23f51361f258da289cd6b1c5"      # the hash HDX lists for this resource
POP_YEAR = 2020
POP_TIF = config.RAW / "worldpop" / f"idn_pop_{POP_YEAR}_CN_100m_R2025A_v1.tif"
ZOOM = 14                                              # RWI tiles are zoom-14 Bing tiles (~2.4 km)

PREREG = {"commit": "ea7b3fb", "committed_at": "2026-09-25T22:42:55Z",
          "file": "cases/poverty-map/pipeline/config.py",
          "note": "G-F5 and G-F6, their thresholds and aggregation rules were committed before any "
                  "RWI value was compared with BPS or with this case's estimates."}

# Everything the amendment left open, decided here before the first run (2026-09-26).
DECISIONS = [
    {"date": "2026-09-26", "id": "tile-centre",
     "decision": "A tile's centre is the latitude/longitude pair in the HDX file. The file carries "
                 "no quadkey, so each pair is placed in its zoom-14 tile and its distance from that "
                 "tile's geometric centre is recorded as a check."},
    {"date": "2026-09-26", "id": "point-in-polygon",
     "decision": "A centre belongs to the COD-AB kecamatan whose polygon contains it (predicate "
                 "'within'). Centres inside no polygon (sea, coast) and centres in a polygon with no "
                 "BPS regency (lakes, a reservoir, a forest block) are dropped and counted. If a "
                 "centre fell in two polygons, the lower P-code would be kept."},
    {"date": "2026-09-26", "id": "regency-membership",
     "decision": "A kecamatan's regency is the one this case already assigns it (COD-AB ADM2 code "
                 "reconciled to the current BPS code, as in estimates_adm3). A regency's tiles are "
                 "the tiles of its kecamatan."},
    {"date": "2026-09-26", "id": "population-weights",
     "decision": "The population-weighted version (shown, decides nothing) weights each tile by "
                 "the WorldPop R2025A constrained 100 m population for 2020 summed over the pixel "
                 "centres inside that tile: the product this case already uses, in the release year "
                 "nearest RWI's inputs. Tiles with no population carry no weight; a unit whose tiles "
                 "all have none has no weighted value and is left out of that version only."},
    {"date": "2026-09-26", "id": "spearman",
     "decision": "Spearman rho with average ranks for ties (scipy.stats.spearmanr). A unit set in "
                 "which either variable is constant has no rho and is left out, and counted."},
    {"date": "2026-09-26", "id": "decide-unrounded",
     "decision": "Outcomes are decided on the unrounded statistics; the record shows them rounded "
                 "to four decimals."},
    {"date": "2026-09-26", "id": "g-f5-rows",
     "decision": "G-F5 regencies are the latest-year rows G-F1 scores (finite held-out prediction "
                 "and finite BPS P0) that also hold at least one RWI tile centre. Both rhos are "
                 "computed on exactly that set."},
    {"date": "2026-09-26", "id": "bootstrap-interval",
     "decision": "The bootstrap interval is the 2.5th to 97.5th percentile of the 2,000 resampled "
                 "differences (a 95% percentile interval). Each resample draws the G-F5 regencies "
                 "with replacement using numpy default_rng(seed) and recomputes both rhos."},
    {"date": "2026-09-26", "id": "within-province",
     "decision": "Province is the regency's current BPS province. Provinces with at least 8 G-F5 "
                 "regencies are scored; the medians of both rhos are taken over the same provinces."},
    {"date": "2026-09-26", "id": "rho-2019",
     "decision": "rho_rwi against 2019 is computed over the G-F5 regencies that have a 2019 BPS P0 "
                 "under their current code; regencies without one are left out and counted."},
    {"date": "2026-09-26", "id": "g-f6-rows",
     "decision": "G-F6 uses the latest year in estimates_adm3, kecamatan with a finite estimate, a "
                 "regency, and at least 3 RWI tile centres. The population-weighted G-F6 version "
                 "(shown, decides nothing) keeps the same kecamatan and needs 5 per regency with a "
                 "weighted value."},
]


# ---------------------------------------------------------------------------------- helpers
def md5(path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url: str, dest, headers: dict | None = None) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with requests.get(url, stream=True, timeout=120, headers=headers or {}) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    tmp.rename(dest)


def spearman(a, b) -> float:
    from scipy import stats as sstats

    a, b = np.asarray(a, "float64"), np.asarray(b, "float64")
    if len(a) < 3 or np.ptp(a) == 0 or np.ptp(b) == 0:
        return float("nan")
    return float(sstats.spearmanr(a, b).statistic)


def r4(v):
    return None if v is None or not math.isfinite(v) else round(float(v), 4)


def outcome(value: float, agree: float, disagree: float) -> str:
    if not math.isfinite(value):
        return "pending"
    if value >= agree:
        return "agrees"
    if value <= disagree:
        return "disagrees"
    return "inconclusive"


STATUS = {"agrees": "pass", "disagrees": "fail", "inconclusive": "disclosed", "pending": "pending"}


def verify_thresholds() -> dict:
    """The thresholds in force must be the ones committed in ea7b3fb. Checked, not assumed."""
    now = {"GATE_RWI_DIFF_AGREE": config.GATE_RWI_DIFF_AGREE,
           "GATE_RWI_DIFF_DISAGREE": config.GATE_RWI_DIFF_DISAGREE,
           "GATE_RWI_KEC_MIN_TILES": config.GATE_RWI_KEC_MIN_TILES,
           "GATE_RWI_KEC_MIN_PER_REGENCY": config.GATE_RWI_KEC_MIN_PER_REGENCY,
           "GATE_RWI_KEC_AGREE": config.GATE_RWI_KEC_AGREE,
           "GATE_RWI_KEC_DISAGREE": config.GATE_RWI_KEC_DISAGREE,
           "seed": config.RWI["seed"], "bootstrap": config.RWI["bootstrap"]}
    try:
        src = subprocess.run(["git", "show", f"{PREREG['commit']}:{PREREG['file']}"],
                             cwd=config.REPO_ROOT, capture_output=True, text=True,
                             check=True).stdout
    except Exception as err:                      # no git here: say so, do not pretend
        return {"values": now, "matches_commit": None, "why": f"git unavailable: {err}"[:200]}
    then = {k: float(m.group(1)) for k, m in
            ((k, re.search(rf"^{k}\s*=\s*(-?[\d.]+)", src, re.M)) for k in now if k.startswith("GATE"))
            if m}
    rwi_block = re.search(r"^RWI = \{.*?\}", src, re.M | re.S)     # not LGBM_PARAMS' seed
    for k in ("seed", "bootstrap"):
        m = re.search(rf'"{k}":\s*(\d+)', rwi_block.group(0)) if rwi_block else None
        if m:
            then[k] = float(m.group(1))
    same = all(k in then and float(now[k]) == then[k] for k in now)
    if not same:
        raise SystemExit(f"[rwi] thresholds differ from {PREREG['commit']}: now {now}, then {then}")
    return {"values": now, "matches_commit": True}


# ------------------------------------------------------------------------------------ tiles
def tile_xy(lon: np.ndarray, lat: np.ndarray, z: int = ZOOM) -> tuple[np.ndarray, np.ndarray]:
    n = 1 << z
    x = np.floor((lon + 180.0) / 360.0 * n).astype("int64")
    lr = np.radians(lat)
    y = np.floor((1.0 - np.arcsinh(np.tan(lr)) / math.pi) / 2.0 * n).astype("int64")
    return np.clip(x, 0, n - 1), np.clip(y, 0, n - 1)


def tile_centre(x: np.ndarray, y: np.ndarray, z: int = ZOOM) -> tuple[np.ndarray, np.ndarray]:
    n = 1 << z
    lon = (x + 0.5) / n * 360.0 - 180.0
    lat = np.degrees(np.arctan(np.sinh(math.pi * (1.0 - 2.0 * (y + 0.5) / n))))
    return lon, lat


def load_rwi() -> tuple[pd.DataFrame, dict]:
    if not RWI_CSV.exists():
        print(f"[rwi] downloading {config.RWI['file']} from HDX", flush=True)
        fetch(RWI_URL, RWI_CSV)
    digest = md5(RWI_CSV)
    t = pd.read_csv(RWI_CSV)
    x, y = tile_xy(t["longitude"].to_numpy(), t["latitude"].to_numpy())
    clon, clat = tile_centre(x, y)
    off = np.maximum(np.abs(clon - t["longitude"].to_numpy()), np.abs(clat - t["latitude"].to_numpy()))
    t["key"] = x * (1 << ZOOM) + y
    t["neg_rwi"] = -t["rwi"].astype("float64")
    meta = {"url": RWI_URL, "md5": digest, "hdx_md5": RWI_HDX_MD5, "md5_matches_hdx": digest == RWI_HDX_MD5,
            "bytes": RWI_CSV.stat().st_size, "tiles": int(len(t)),
            "distinct_tiles": int(t["key"].nunique()),
            "max_offset_from_tile_centre_deg": float(off.max()),
            "rwi_min": float(t["rwi"].min()), "rwi_max": float(t["rwi"].max())}
    return t, meta


def tile_population(keys: np.ndarray) -> tuple[np.ndarray, dict]:
    """WorldPop 2020 summed per zoom-14 tile, over pixel centres, read in row strips."""
    import rasterio
    from rasterio.windows import Window

    if not POP_TIF.exists():
        print(f"[rwi] downloading WorldPop {POP_YEAR}", flush=True)
        fetch(config.WORLDPOP_URL.format(year=POP_YEAR), POP_TIF, headers=config.BROWSER_UA)
    order = np.argsort(keys)
    skeys = keys[order]
    pop_sorted = np.zeros(len(keys), "float64")
    total = inside = 0.0
    with rasterio.open(POP_TIF) as src:
        tr, nod = src.transform, src.nodata
        W, H = src.width, src.height
        lon = tr.c + (np.arange(W) + 0.5) * tr.a
        tx, _ = tile_xy(lon, np.zeros(W))
        STRIP = 256
        for r0 in range(0, H, STRIP):
            h = min(STRIP, H - r0)
            a = src.read(1, window=Window(0, r0, W, h))
            ok = a > 0                                   # NaN and a negative nodata both fail
            if nod is not None:
                ok &= a != nod
            if not ok.any():
                continue
            rr, cc = np.nonzero(ok)
            _, ty_row = tile_xy(np.zeros(h), tr.f + (r0 + np.arange(h) + 0.5) * tr.e)
            k = tx[cc] * (1 << ZOOM) + ty_row[rr]
            v = a[rr, cc].astype("float64")
            total += float(v.sum())
            pos = np.searchsorted(skeys, k)
            pos = np.clip(pos, 0, len(skeys) - 1)
            hit = skeys[pos] == k
            inside += float(v[hit].sum())
            pop_sorted += np.bincount(pos[hit], weights=v[hit], minlength=len(skeys))
    pop = np.empty_like(pop_sorted)
    pop[order] = pop_sorted
    return pop, {"source": config.WORLDPOP_URL.format(year=POP_YEAR), "year": POP_YEAR,
                 "bytes": POP_TIF.stat().st_size, "total": total,
                 "share_in_rwi_tiles": inside / total if total else None,
                 "tiles_with_population": int((pop > 0).sum())}


def assign_kecamatan(t: pd.DataFrame) -> tuple[pd.Series, dict]:
    import geopandas as gpd

    g3 = gpd.read_parquet(config.BOUNDARIES_ADM3, columns=["pcode", "geometry"])
    if g3.crs is None or g3.crs.to_epsg() != 4326:
        g3 = g3.to_crs(4326)
    pts = gpd.GeoDataFrame({"i": np.arange(len(t))},
                           geometry=gpd.points_from_xy(t["longitude"], t["latitude"]), crs=4326)
    j = gpd.sjoin(pts, g3, how="left", predicate="within")
    multi = int(j["i"].duplicated().sum())
    j = j.sort_values(["i", "pcode"]).drop_duplicates("i", keep="first").set_index("i")
    pc = j["pcode"].reindex(np.arange(len(t)))
    return pc, {"codab_kecamatan": int(len(g3)), "centres_in_two_polygons": multi,
                "centres_outside_every_polygon": int(pc.isna().sum()),
                "kecamatan_with_a_centre": int(pc.dropna().nunique())}


# ------------------------------------------------------------------------------------ gates
def unit_values(t: pd.DataFrame, by: str) -> pd.DataFrame:
    d = t[t[by].notna()].copy()
    d["w"] = d["pop"].clip(lower=0)
    d["wx"] = d["w"] * d["neg_rwi"]
    g = d.groupby(by)
    out = pd.DataFrame({"n_tiles": g.size(), "neg_rwi": g["neg_rwi"].mean(),
                        "w": g["w"].sum(), "wx": g["wx"].sum()})
    out["neg_rwi_popw"] = np.where(out["w"] > 0, out["wx"] / out["w"].where(out["w"] > 0), np.nan)
    return out.drop(columns=["w", "wx"])


def g_f5(reg: pd.DataFrame, latest: int, ms: dict) -> dict:
    cv = pd.read_parquet(config.CV_PREDICTIONS)
    rows = cv[(cv["year"] == latest) & np.isfinite(cv["pred_lopo"]) & np.isfinite(cv[config.TARGET])]
    rows = rows[["bps_code", "prov_code", "pred_lopo", config.TARGET]].rename(columns={config.TARGET: "p0"})
    # the rows G-F1 scores, reproduced before anything is compared
    g1_rho = spearman(rows["pred_lopo"], rows["p0"])
    reproduced = (len(rows) == ms["skill"]["lopo"]["n"]
                  and round(g1_rho, 4) == ms["skill"]["lopo"]["spearman"])
    if not reproduced:
        raise SystemExit(f"[rwi] could not reproduce the G-F1 rows: n {len(rows)} rho {g1_rho}")
    d = rows.merge(reg, left_on="bps_code", right_index=True, how="left")
    no_tile = d[d["neg_rwi"].isna()]["bps_code"].tolist()
    d = d[d["neg_rwi"].notna()].reset_index(drop=True)
    n = len(d)
    rho_ours = spearman(d["pred_lopo"], d["p0"])
    rho_rwi = spearman(d["neg_rwi"], d["p0"])
    diff = rho_ours - rho_rwi
    res = outcome(diff, config.GATE_RWI_DIFF_AGREE, config.GATE_RWI_DIFF_DISAGREE)

    # ---- shown beside, deciding nothing
    from scipy import stats as sstats

    rng = np.random.default_rng(config.RWI["seed"])
    P, Y, R = d["pred_lopo"].to_numpy(), d["p0"].to_numpy(), d["neg_rwi"].to_numpy()
    diffs = np.empty(config.RWI["bootstrap"])
    for b in range(config.RWI["bootstrap"]):
        i = rng.integers(0, n, n)
        diffs[b] = (sstats.spearmanr(P[i], Y[i]).statistic - sstats.spearmanr(R[i], Y[i]).statistic)
    diffs = diffs[np.isfinite(diffs)]
    lo, hi = np.percentile(diffs, [2.5, 97.5])

    prov = []
    for p, g in d.groupby("prov_code"):
        if len(g) >= 8:
            prov.append({"prov_code": str(p), "n": int(len(g)),
                         "rho_ours": r4(spearman(g["pred_lopo"], g["p0"])),
                         "rho_rwi": r4(spearman(g["neg_rwi"], g["p0"]))})
    po = [x["rho_ours"] for x in prov if x["rho_ours"] is not None]
    pr = [x["rho_rwi"] for x in prov if x["rho_rwi"] is not None]

    bps = pd.read_parquet(config.DATA_DIR / "bps_poverty.parquet")
    b19 = bps[bps["year"] == 2019].set_index("bps_code")["p0_pct"]
    d19 = d.assign(p0_2019=d["bps_code"].map(b19))
    d19 = d19[np.isfinite(d19["p0_2019"].astype("float64"))]

    dw = d[d["neg_rwi_popw"].notna()]
    rho_rwi_w = spearman(dw["neg_rwi_popw"], dw["p0"])
    rho_ours_w = spearman(dw["pred_lopo"], dw["p0"])

    return {
        "year": latest, "n_regencies": n,
        "regencies_without_a_tile": no_tile,
        "g_f1_rows": {"n": int(len(rows)), "rho": r4(g1_rho), "reproduced": bool(reproduced)},
        "rho_ours": r4(rho_ours), "rho_rwi": r4(rho_rwi), "diff": r4(diff),
        "outcome": res, "status": STATUS[res],
        "thresholds": {"agree": config.GATE_RWI_DIFF_AGREE, "disagree": config.GATE_RWI_DIFF_DISAGREE},
        "beside": {
            "bootstrap": {"resamples": int(len(diffs)), "seed": config.RWI["seed"], "level": 0.95,
                          "lo": r4(lo), "hi": r4(hi)},
            "within_province": {"min_regencies": 8, "provinces": len(prov),
                                "median_rho_ours": r4(float(np.median(po))) if po else None,
                                "median_rho_rwi": r4(float(np.median(pr))) if pr else None,
                                "rows": prov},
            "rho_rwi_2019": {"year": 2019, "n": int(len(d19)),
                             "left_out": int(n - len(d19)),
                             "rho": r4(spearman(d19["neg_rwi"], d19["p0_2019"].astype("float64")))},
            "popw": {"n": int(len(dw)), "rho_rwi": r4(rho_rwi_w), "rho_ours": r4(rho_ours_w),
                     "diff": r4(rho_ours_w - rho_rwi_w)},
        },
        "rows": [[r.bps_code, int(r.n_tiles), r4(r.neg_rwi), r4(r.neg_rwi_popw), r4(r.p0),
                  r4(r.pred_lopo)] for r in d.itertuples()],
        "rows_cols": ["bps_code", "n_tiles", "neg_rwi", "neg_rwi_popw", "p0", "pred_lopo"],
    }


def g_f6(kec: pd.DataFrame) -> dict:
    est = pd.read_parquet(config.ESTIMATES_ADM3, columns=["pcode", "bps_code", "year", "p0_est"])
    latest = int(est["year"].max())
    e = est[(est["year"] == latest) & np.isfinite(est["p0_est"]) & est["bps_code"].notna()]
    e = e.merge(kec, left_on="pcode", right_index=True, how="inner")
    k = e[e["n_tiles"] >= config.GATE_RWI_KEC_MIN_TILES]
    per, per_w, constant = [], [], []
    for code, g in k.groupby("bps_code"):
        if len(g) < config.GATE_RWI_KEC_MIN_PER_REGENCY:
            continue
        rho = spearman(g["p0_est"], g["neg_rwi"])
        if not math.isfinite(rho):
            constant.append(str(code))
            continue
        per.append((str(code), int(len(g)), rho))
        gw = g[g["neg_rwi_popw"].notna()]
        if len(gw) >= config.GATE_RWI_KEC_MIN_PER_REGENCY:
            rw = spearman(gw["p0_est"], gw["neg_rwi_popw"])
            if math.isfinite(rw):
                per_w.append(rw)
    rhos = np.array([x[2] for x in per])
    med = float(np.median(rhos)) if len(rhos) else float("nan")
    res = outcome(med, config.GATE_RWI_KEC_AGREE, config.GATE_RWI_KEC_DISAGREE)
    edges = np.round(np.arange(-1.0, 1.0001, 0.1), 1)
    counts, _ = np.histogram(np.clip(rhos, -1, 1), bins=edges)
    return {
        "year": latest,
        "kecamatan_with_estimate_and_tile": int(len(e)),
        "kecamatan_min_tiles": int(len(k)),
        "n_regencies": int(len(per)), "n_kecamatan": int(sum(x[1] for x in per)),
        "regencies_constant": constant,
        "median_rho": r4(med), "outcome": res, "status": STATUS[res],
        "thresholds": {"agree": config.GATE_RWI_KEC_AGREE, "disagree": config.GATE_RWI_KEC_DISAGREE,
                       "min_tiles": config.GATE_RWI_KEC_MIN_TILES,
                       "min_per_regency": config.GATE_RWI_KEC_MIN_PER_REGENCY},
        "beside": {
            "q25": r4(float(np.percentile(rhos, 25))) if len(rhos) else None,
            "q75": r4(float(np.percentile(rhos, 75))) if len(rhos) else None,
            "share_positive": r4(float((rhos > 0).mean())) if len(rhos) else None,
            "popw": {"n_regencies": len(per_w),
                     "median_rho": r4(float(np.median(per_w))) if per_w else None},
        },
        "hist": {"edges": edges.tolist(), "counts": counts.astype(int).tolist()},
        "rows": [[c, n, r4(r)] for c, n, r in per],
        "rows_cols": ["bps_code", "n_kecamatan", "rho"],
    }


def main() -> dict:
    thresholds = verify_thresholds()
    ms = json.loads((config.DATA_DIR / "model_stats.json").read_text())
    latest = int(ms["latest_year"])

    t, src_meta = load_rwi()
    print(f"[rwi] {src_meta['tiles']:,} tiles · md5 {'matches' if src_meta['md5_matches_hdx'] else 'DIFFERS FROM'} "
          f"HDX · max offset from tile centre {src_meta['max_offset_from_tile_centre_deg']:.2e}°", flush=True)
    t["pop"], pop_meta = tile_population(t["key"].to_numpy())
    print(f"[rwi] WorldPop {POP_YEAR}: {pop_meta['share_in_rwi_tiles']:.1%} of population inside RWI tiles",
          flush=True)
    t["pcode"], join_meta = assign_kecamatan(t)

    est = pd.read_parquet(config.ESTIMATES_ADM3, columns=["pcode", "bps_code"]).drop_duplicates("pcode")
    reg_of = est.dropna(subset=["bps_code"]).set_index("pcode")["bps_code"]
    t["bps_code"] = t["pcode"].map(reg_of)
    join_meta["centres_in_a_polygon_without_a_regency"] = int((t["pcode"].notna() & t["bps_code"].isna()).sum())
    join_meta["centres_used"] = int(t["bps_code"].notna().sum())
    t = t[t["bps_code"].notna()]
    kec = unit_values(t, "pcode")
    reg = unit_values(t, "bps_code")
    join_meta["regencies_with_a_centre"] = int(len(reg))
    print(f"[rwi] {join_meta['centres_used']:,} centres in {len(kec):,} kecamatan / {len(reg)} regencies "
          f"({join_meta['centres_outside_every_polygon']} outside every polygon, "
          f"{join_meta['centres_in_a_polygon_without_a_regency']} in non-census polygons)", flush=True)

    f5 = g_f5(reg, latest, ms)
    f6 = g_f6(kec)
    rec = {
        "case": "poverty-map",
        "what": "Pre-registered independent comparison with Meta's Relative Wealth Index (G-F5, G-F6)",
        "computed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "added": "2026-09-26",
        "preregistration": {**PREREG, "thresholds": thresholds},
        "source": {**{k: config.RWI[k] for k in ("source", "file", "licence", "citation")},
                   "doi": "10.1073/pnas.2113658119", **src_meta},
        "population": pop_meta,
        "join": join_meta,
        "decisions": DECISIONS,
        "g_f5": f5, "g_f6": f6,
    }
    OUT.write_text(json.dumps(rec, indent=1))
    b = f5["beside"]
    print(f"[rwi] G-F5 {f5['status'].upper()} ({f5['outcome']}): rho_ours {f5['rho_ours']} rho_rwi {f5['rho_rwi']} "
          f"diff {f5['diff']} [{b['bootstrap']['lo']}, {b['bootstrap']['hi']}] n {f5['n_regencies']}", flush=True)
    print(f"[rwi]   within province (>=8, {b['within_province']['provinces']} provinces): ours "
          f"{b['within_province']['median_rho_ours']} rwi {b['within_province']['median_rho_rwi']} · "
          f"rwi vs 2019 {b['rho_rwi_2019']['rho']} (n {b['rho_rwi_2019']['n']}) · popw rwi "
          f"{b['popw']['rho_rwi']} diff {b['popw']['diff']}", flush=True)
    print(f"[rwi] G-F6 {f6['status'].upper()} ({f6['outcome']}): median rho {f6['median_rho']} over "
          f"{f6['n_regencies']} regencies / {f6['n_kecamatan']} kecamatan · popw "
          f"{f6['beside']['popw']['median_rho']}", flush=True)
    print(f"[rwi] -> {OUT}", flush=True)
    return rec


if __name__ == "__main__":
    main()
