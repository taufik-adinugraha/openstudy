"""After the results · figures added once the checks and the index had run, most of them asked for by six
independent reviews. Every one of them decides nothing.

Reads the run's records (data/layers, data/index, data/check_*.json, data/freeze.json) and the frozen input tables,
records the fingerprint it read, and writes data/after_results.json. None of it changes a check, a pass mark, the
index or a registered output.

  g_t1_null      check 1's ratio at land points far from any power plant, with the 3x3 maximum and with the centre
                 cell alone, beside the sources' own ratios
  g_t2           check 2's rho with a bootstrap interval over sources, leave-one-out and plants alone, and each
                 source's ring
  g_t5_noise     how far the same statistic moves in ordinary months at Suralaya, and the most the reported cut could
                 lower it
  g_t6           which half of check 6 failed, its growth rho with an interval and with Jakarta and Banten merged,
                 and the provinces whose electricity jumps in BPS's series between 2015 and 2017
  g_t7_bound     the lowest share of solar farms found that 8 of 8 is consistent with
  sources        each source's fuels as Climate TRACE types them, its ring level, the other sources near it, and the
                 neighbours close enough to share its cells
  crea_places    the place and named emitters behind each of CREA's estimates matched in check 3
  pillars        pillar B without NO2 (B3) and without flaring (B4); pillar A without bioenergy; where B3's zero sits
  coal_added     the nickel provinces' share of the coal added, under other readings of ESDM's books
  owners         capacity by owner group in both books: where captive coal was added, and West Kalimantan's hydro
  renewables_by_owner  renewable capacity built for own use (captive) by province; West Kalimantan without the base
                 book's independent-producer hydro
  a2_printed_total  the renewable share against each province's printed total, where it differs by 2 points or more
  d1             the comparison with CELIOS: bootstrap intervals, and without Papua and West Papua
  timing         git times of the commits that fixed the rules; when the key inputs were downloaded; the fingerprints

It lives in pipeline/after/, outside the fingerprint's file list on purpose (freeze.py reads pipeline/*.py only):
nothing a check reads, and adding it changes no fingerprinted file. Run from the case folder:
`uv run python pipeline/after/after_results.py` (or `make after`).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import beta, spearmanr  # noqa: E402

import checks as CK  # noqa: E402
import config  # noqa: E402
import definitions as DF  # noqa: E402
import index as IX  # noqa: E402
import layers as LY  # noqa: E402
from provinces import CODES, name as prov_name  # noqa: E402
from util import km  # noqa: E402

D = config.DATA
L = D / "layers"
OUT = D / "after_results.json"
NOTE = "added after the results; decides nothing"
SEED = 20261009
BOOT = 2000
NULL_STEP = 4              # every 4th TEMIS cell (half a degree) on land
NULL_CLEAR_KM = 60.0       # a null point lies at least this far from every power plant in Climate TRACE and CREA place
JAVA = ("31", "32", "33", "34", "35", "36")
PAPUA = ("91", "94")       # Papua Barat and Papua as BPS's 34 provinces fold them
# The commits that fixed the rules, in order (their times are read from git, never typed).
COMMITS = [("8ca994a", "plan"), ("63d3b67", "plan_correction"), ("239fb67", "rules_as_code"), ("02a0d9f", "wording")]
# The downloads whose order the decisions state ("read from the layer before any TZ-SAM polygon was loaded", "after the
# BPS tables loaded"): their fetch times on the research VM, from the download manifest.
FETCH_SHOWN = ("tzsam", "geoportal", "bps", "crea", "celios", "esdm", "climatetrace")
# ESDM's owner groups: the 2019 book's IO (izin operasi) and the 2024 book's IUPTLS are both plants for own use.
OWNER_GROUP = {"pln": "PLN", "ipp": "independent producers", "ppu": "private utilities",
               "io": "own use (captive)", "iuptls": "own use (captive)", "ebtke": "other (EBTKE list)"}


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=config.REPO, capture_output=True, text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def _clean(x):
    if isinstance(x, dict):
        return {str(k): _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, np.bool_):
        return bool(x)
    return x


def _boot_rho(x, y, n: int = BOOT) -> dict:
    """Spearman rho with a percentile bootstrap interval (pairs resampled with replacement, fixed seed)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    rng = np.random.default_rng(SEED)
    vals = []
    for _ in range(n):
        i = rng.integers(0, len(x), len(x))
        if len(np.unique(x[i])) < 3 or len(np.unique(y[i])) < 3:
            continue
        v = spearmanr(x[i], y[i]).statistic
        if np.isfinite(v):
            vals.append(v)
    return {"rho": CK._rho(x, y), "n": int(len(x)), "lo": float(np.percentile(vals, 2.5)) if vals else None,
            "hi": float(np.percentile(vals, 97.5)) if vals else None, "resamples": len(vals)}


def _km_vec(lat0: float, lon0: float, pts: np.ndarray) -> np.ndarray:
    la, lo = np.radians(pts[:, 0]), np.radians(pts[:, 1])
    a0, o0 = np.radians(lat0), np.radians(lon0)
    h = np.sin((la - a0) / 2) ** 2 + np.cos(a0) * np.cos(la) * np.sin((lo - o0) / 2) ** 2
    return 2 * 6371.0088 * np.arcsin(np.sqrt(h))


def _ratio(lat0: float, lon0: float, cube, centre: bool) -> tuple[float | None, int]:
    """Check 1's statistic at a point: mean source value over mean ring median, 2023-2025 months that count."""
    no2, months, lat, lon = cube
    s = LY.point_series(lat0, lon0, no2, months, lat, lon)
    if centre:
        i0, j0 = int(np.abs(lat - lat0).argmin()), int(np.abs(lon - lon0).argmin())
        c = no2[:, i0, j0]
        s = s.assign(source=c, counts=np.isfinite(c) & (s["ring_n"] >= 10))
    yrs = s["month"].str[:4].astype(int)
    m = s[s["counts"] & yrs.between(2023, 2025)]
    if len(m) < CK.TH["G-T1"]["min_months"]:
        return None, int(len(m))
    ring = float(m["ring_median"].mean())
    return (float(m["source"].mean()) / ring if ring > 0 else None), int(len(m))


def _summ(v: list, mark: float) -> dict:
    a = np.array([x for x in v if x is not None and np.isfinite(x)])
    if not len(a):
        return {"n": 0}
    return {"n": int(len(a)), "median": float(np.median(a)), "p10": float(np.percentile(a, 10)),
            "p90": float(np.percentile(a, 90)), "min": float(a.min()), "max": float(a.max()),
            "share_at_least_mark": float((a >= mark).mean())}


# ── check 1: what the ratio does where there is no plant ─────────────────────────────────────────────────
def g_t1_null() -> dict:
    from shapely.geometry import Point
    from shapely.prepared import prep
    cube = LY._no2()
    _, _, lat, lon = cube
    geo = LY.provinces().geometry
    land = prep(geo.union_all() if hasattr(geo, "union_all") else geo.unary_union)
    ct = pd.read_parquet(D / "trackers" / "climatetrace_power.parquet").dropna(subset=["lat", "lon"])
    crea = pd.read_parquet(D / "trackers" / "crea_nox_hotspots.parquet")
    src = pd.read_parquet(L / "sources.parquet")
    avoid = np.vstack([ct[["lat", "lon"]].to_numpy(float), crea[["lat", "lon"]].to_numpy(float),
                       src[["lat", "lon"]].to_numpy(float)])
    pts = []
    for i in range(0, len(lat), NULL_STEP):
        for j in range(0, len(lon), NULL_STEP):
            la, lo = float(lat[i]), float(lon[j])
            if land.contains(Point(lo, la)) and _km_vec(la, lo, avoid).min() >= NULL_CLEAR_KM:
                pts.append((la, lo))
    mark = CK.TH["G-T1"]["excess_ratio"]
    max3 = [_ratio(la, lo, cube, centre=False)[0] for la, lo in pts]
    cen = [_ratio(la, lo, cube, centre=True)[0] for la, lo in pts]
    rec = json.loads((D / "check_G-T1.json").read_text())
    sources = []
    for s in rec["numbers"]["sources"]:
        if s.get("seen") is None:          # too few months to count
            continue
        r = src.set_index("source_id").loc[s["source_id"]]
        sources.append({"source_id": s["source_id"], "name": s["name"], "ratio_3x3": s["ratio"],
                        "ratio_centre": _ratio(float(r.lat), float(r.lon), cube, centre=True)[0]})
    return {"what": "Check 1's ratio (2023-2025) at land points on a half-degree lattice, each at least "
                    f"{NULL_CLEAR_KM:.0f} km from every power plant in Climate TRACE, every listed source and every "
                    "place in CREA's table; once with the registered 3x3 maximum, once with the centre cell alone",
            "points": len(pts), "pass_mark": mark,
            "null_3x3": _summ(max3, mark), "null_centre": _summ(cen, mark),
            "sources_3x3": _summ([s["ratio_3x3"] for s in sources], mark),
            "sources_centre": _summ([s["ratio_centre"] for s in sources], mark), "sources": sources}


# ── check 2: how firm rho is, and what the rings hold ────────────────────────────────────────────────────
def g_t2() -> dict:
    rec = json.loads((D / "check_G-T2.json").read_text())
    pr = pd.DataFrame(rec["numbers"]["pairs"])
    _, data = CK._large_with_data(CK.TH["G-T1"])
    data = data.set_index("source_id")
    loo = [CK._rho(pr.drop(i)["capacity_mw"], pr.drop(i)["excess"]) for i in pr.index]
    rings = []
    for sid in pr["source_id"]:
        r = data.loc[sid]
        rings.append({"source_id": sid, "name": r["name"], "province_code": r["province_code"],
                      "java": r["province_code"] in JAVA, "capacity_mw": float(r["capacity_mw"]),
                      "ring": float(r["ring"]), "source": float(r["source"]), "excess": float(r["excess"])})
    rg = pd.DataFrame(rings)
    return {"rho": rec["numbers"]["rho"], "pass_mark": CK.TH["G-T2"]["rho"],
            "bootstrap": _boot_rho(pr["capacity_mw"], pr["excess"]),
            "leave_one_out": {"min": min(v for v in loo if v is not None), "max": max(v for v in loo if v is not None)},
            "rho_with_ratio": CK._rho(data.loc[pr["source_id"], "capacity_mw"],
                                      data.loc[pr["source_id"], "source"] / data.loc[pr["source_id"], "ring"]),
            "rho_plants_only": CK._rho(pr.loc[~pr["source_id"].isin([q["id"] for q in config.NICKEL_PARKS]), "capacity_mw"],
                                       pr.loc[~pr["source_id"].isin([q["id"] for q in config.NICKEL_PARKS]), "excess"]),
            "n_plants_only": int((~pr["source_id"].isin([q["id"] for q in config.NICKEL_PARKS])).sum()),
            "ring_median_java": float(rg.loc[rg["java"], "ring"].median()) if rg["java"].any() else None,
            "ring_median_elsewhere": float(rg.loc[~rg["java"], "ring"].median()) if (~rg["java"]).any() else None,
            "rings": rings}


# ── check 5: the statistic in ordinary months ────────────────────────────────────────────────────────────
def g_t5_noise() -> dict:
    rec = json.loads((D / "check_G-T5.json").read_text())
    sid = rec["numbers"]["source_id"]
    m = CK._monthly()
    s = m[(m["source_id"] == sid) & m["counts"]].set_index("month")["excess"]
    drops = []
    for mo, v in s.items():
        y, mm = int(mo[:4]), mo[5:]
        a, b = f"{y - 1}-{mm}", f"{y + 1}-{mm}"
        if a in s.index and b in s.index and mo != "2023-09":
            ref = (s[a] + s[b]) / 2
            if ref > 0:
                drops.append(1 - v / ref)
    d = np.array(drops)
    mark = CK.TH["G-T5"]["drop"]
    src = pd.read_parquet(L / "sources.parquet").set_index("source_id")
    cap = float(src.loc[sid, "capacity_mw"])
    cut = re.search(r"by ([\d,]+) MW", config.SURALAYA["cut"])
    cut_mw = float(cut.group(1).replace(",", "")) if cut else None
    return {"what": "Check 5's statistic (one month against the mean of the same month a year before and a year "
                    "after) for every other month at the same source",
            "source_id": sid, "source_name": src.loc[sid, "name"], "months": int(len(d)),
            "median_abs_change": float(np.median(np.abs(d))), "p90_abs_change": float(np.percentile(np.abs(d), 90)),
            "share_drop_at_least_mark": float((d >= mark).mean()), "share_change_at_least_mark": float((np.abs(d) >= mark).mean()),
            "pass_mark": mark, "registered_drop": rec["numbers"]["drop"],
            "source_capacity_mw": cap, "cut_mw": cut_mw, "cut_share_of_capacity": cut_mw / cap if cut_mw else None}


# ── check 6: which half failed, and a break in BPS's series ─────────────────────────────────────────────
def g_t6() -> dict:
    rec = json.loads((D / "check_G-T6.json").read_text())
    lights = pd.read_parquet(L / "lights_province_annual.parquet")
    elec = pd.read_parquet(D / "official" / "bps_electricity_distributed.parquet")
    elec = elec[elec["province_code"].astype(str).str.fullmatch(r"\d{2}")]
    elec = elec.assign(year=pd.to_numeric(elec["year"], errors="coerce")).dropna(subset=["year", "value"])
    elec["year"] = elec["year"].astype(int)

    def ser(df, y, col):
        return df[df["year"] == y].groupby("province_code")[col].sum()

    def growth(e0, e1, l0, l1):
        g = pd.concat([np.log(e1 / e0).rename("e"), np.log(l1 / l0).rename("l")], axis=1)
        return g.replace([np.inf, -np.inf], np.nan).dropna()
    e15, e24 = ser(elec, 2015, "value"), ser(elec, 2024, "value")
    l15, l24 = ser(lights, 2015, "sol_masked"), ser(lights, 2024, "sol_masked")
    g = growth(e15, e24, l15, l24)
    merge = {"36": "31"}                     # Banten into Jakarta: BPS moves electricity between them in 2015-2017
    mg = growth(*(x.rename(index=lambda k: merge.get(k, k)).groupby(level=0).sum() for x in (e15, e24, l15, l24)))
    e17 = ser(elec, 2017, "value")
    jump = (e17 / e15).dropna()
    return {"levels_weakest": min(v["rho"] for v in rec["numbers"]["levels"].values() if v["rho"] is not None),
            "growth": _boot_rho(g["l"], g["e"]), "growth_jakarta_banten_merged": CK._rho(mg["l"], mg["e"]),
            "pass_marks": CK.TH["G-T6"],
            "bps_2015_2017_jumps": [{"code": k, "name": prov_name(k), "ratio_2017_to_2015": float(v)}
                                    for k, v in jump.items() if v > 1.5 or v < 0.8]}


# ── check 7: how low the true share could be ─────────────────────────────────────────────────────────────
def g_t7_bound() -> dict:
    rec = json.loads((D / "check_G-T7.json").read_text())
    n, k = int(rec["numbers"]["known"]), int(rec["numbers"]["found"])
    return {"known": n, "found": k, "pass_mark": CK.TH["G-T7"]["share"],
            "lower_95_one_sided": float(beta.ppf(0.05, k, n - k + 1)) if k else 0.0,
            "lower_95_two_sided": float(beta.ppf(0.025, k, n - k + 1)) if k else 0.0}


# ── the sources: fuels, rings, neighbours ────────────────────────────────────────────────────────────────
def sources() -> list:
    src = pd.read_parquet(L / "sources.parquet")
    ct = pd.read_parquet(D / "trackers" / "climatetrace_power.parquet")
    ct = ct[ct["year_asked"].isna()]
    types = dict(zip(ct["asset_id"].astype(str), ct["asset_type"].fillna("")))
    m = CK._monthly()
    m = m[m["counts"] & m["year"].between(2023, 2025)]
    ring = m.groupby("source_id")["ring_median"].mean()
    _, _, lat, lon = LY._no2()
    cell = {r.source_id: (int(np.abs(lat - r.lat).argmin()), int(np.abs(lon - r.lon).argmin())) for r in src.itertuples()}
    r0, r1 = config.NO2_SOURCE["ring_km"]
    out = []
    for r in src.itertuples():
        ids = [x for x in str(r.asset_ids).split(",") if x]
        fuels = sorted({t.strip() for x in ids for t in re.split(r"[,;/]", types.get(x, "")) if t.strip()})
        near, in_ring, share = [], [], []
        for o in src.itertuples():
            if o.source_id == r.source_id:
                continue
            dkm = km(r.lat, r.lon, o.lat, o.lon)
            if dkm < r0:
                near.append({"name": o.name, "km": round(dkm, 1)})
            elif dkm <= r1:
                in_ring.append({"name": o.name, "km": round(dkm, 1)})
            (ci, cj), (oi, oj) = cell[r.source_id], cell[o.source_id]
            if abs(ci - oi) <= 2 and abs(cj - oj) <= 2:
                share.append({"name": o.name, "km": round(dkm, 1)})
        out.append({"source_id": r.source_id, "name": r.name, "kind": r.kind, "fuels": fuels,
                    "ring_2023_2025": float(ring[r.source_id]) if r.source_id in ring else None,
                    "sources_within_60km": near, "sources_in_ring": in_ring, "shares_cells_with": share})
    return out


def crea_places() -> list:
    rec = json.loads((D / "check_G-T3.json").read_text())
    crea = pd.read_parquet(D / "trackers" / "crea_nox_hotspots.parquet").set_index("rank")
    src = pd.read_parquet(L / "sources.parquet").set_index("source_id")
    return [{"crea_rank": p["crea_rank"], "place": crea.loc[p["crea_rank"], "location"],
             "key_emitters": crea.loc[p["crea_rank"], "key_emitters"], "source_id": p["source_id"],
             "source_name": src.loc[p["source_id"], "name"], "km": p["km"], "crea_nox_kt": p["crea_nox_kt"],
             "our_excess": p["our_excess"]} for p in rec["numbers"]["pairs"]]


# ── the pillars under other choices ──────────────────────────────────────────────────────────────────────
def pillars() -> dict:
    t = pd.read_parquet(D / "index" / "provinces.parquet").set_index("province_code")
    meta = json.loads((D / "index" / "meta.json").read_text())
    ind = t[meta["indicators"]]
    base = IX.pillars(ind)
    out = {}

    def compare(key: str, what: str, p: str, new: pd.Series) -> None:
        old = base[p]
        ro, rn = old.rank(ascending=False, method="min"), new.rank(ascending=False, method="min")
        mv = (rn - ro).abs().sort_values(ascending=False)
        out[key] = {"what": what, "pillar": p, "rho_with_registered": CK._rho(old, new),
                    "biggest_moves": [{"code": k, "name": prov_name(k), "rank_registered": int(ro[k]),
                                       "rank_variant": int(rn[k])} for k in mv.index[:5] if mv[k] > 0],
                    "top3_registered": [prov_name(k) for k in old.sort_values(ascending=False).index[:3]],
                    "top3_variant": [prov_name(k) for k in new.sort_values(ascending=False).index[:3]],
                    "values": {k: float(v) for k, v in new.items()}}
    if "B3" in ind:
        compare("B_without_B3", "Pillar B without the change in NO2 over each province's sources", "B",
                IX.pillars(ind.drop(columns=["B3"]))["B"])
        sc = IX.scale(ind["B3"])
        zero = sc[ind["B3"] == 0]
        out["b3_zero"] = {"provinces_without_change": int(len(zero)),
                          "scaled_value": float(zero.iloc[0]) if len(zero) else None}
    if "B4" in ind:
        compare("B_without_B4", "Pillar B without gas flaring: coal alone", "B", IX.pillars(ind.drop(columns=["B4"]))["B"])
    saved = IX.RENEWABLE
    IX.RENEWABLE = tuple(x for x in saved if x != "bio")
    try:
        nb = IX.indicators()
    finally:
        IX.RENEWABLE = saved
    compare("A_without_bio", "Pillar A without bioenergy, whose recorded capacity jumps between the two books", "A",
            IX.pillars(nb[[c for c in ind.columns if c in nb.columns]])["A"])
    cap = pd.read_parquet(D / "official" / "esdm_capacity.parquet")
    bio = cap[(cap["owner"] == "all") & (cap["plant_type"] == "bio")]
    w = bio.pivot_table(index="province_code", columns="edition", values="mw", aggfunc="sum").reindex(CODES).fillna(0.0)
    w["change"] = w[config.CAPACITY_YEAR] - w[config.BASE_YEAR]
    big = w.reindex(w["change"].abs().sort_values(ascending=False).index[:6])
    out["bio_changes"] = [{"code": k, "name": prov_name(k), "mw_base": float(r[config.BASE_YEAR]),
                           "mw_latest": float(r[config.CAPACITY_YEAR]), "change": float(r["change"])}
                          for k, r in big.iterrows()]
    return out


# ── coal added: other readings of ESDM's books ───────────────────────────────────────────────────────────
def _owner_table() -> pd.DataFrame | None:
    p = D / "official" / "esdm_capacity_owner.parquet"
    return pd.read_parquet(p) if p.exists() else None


def coal_added() -> dict:
    y0, y1 = config.BASE_YEAR, config.CAPACITY_YEAR
    cap = pd.read_parquet(D / "official" / "esdm_capacity.parquet")
    c = cap[(cap["owner"] == "all") & cap["plant_type"].isin(IX.COAL)]
    w = c.pivot_table(index="province_code", columns="edition", values="mw", aggfunc="sum").reindex(CODES).fillna(0.0)
    added = w[y1] - w[y0]
    total = float(added.sum())
    two = float(added[["72", "82"]].sum())
    three = float(added[["72", "74", "82"]].sum())
    konawe = float(pd.read_parquet(L / "sources.parquet").set_index("source_id").loc["konawe", "capacity_mw"])
    readings = [
        {"id": "registered", "what": "ESDM's books as read: Central Sulawesi and North Maluku",
         "added_mw": total, "nickel_mw": two, "share": two / total},
        {"id": "with_southeast_sulawesi", "what": "The same books, with Southeast Sulawesi (Konawe) counted as a "
         "nickel province", "added_mw": total, "nickel_mw": three, "share": three / total},
        {"id": "konawe_from_register", "what": "As above, if all of Konawe's coal in the plant register "
         f"({konawe:,.0f} MW) was added after {y0} and is missing from ESDM's books (an upper bound)",
         "added_mw": total + konawe, "nickel_mw": three + konawe, "share": (three + konawe) / (total + konawe)},
    ]
    o = _owner_table()
    banten = None
    if o is not None and "steam_oil_gas" in set(o["plant_type"]):
        mg = o[(o["edition"] == y0) & (o["plant_type"] == "steam_oil_gas")]
        banten = float(mg.loc[mg["province_code"] == "36", "mw"].sum())
        if banten:
            readings.append({"id": "banten_steam_as_coal", "what": f"ESDM's books, with Banten's {banten:,.0f} MW of "
                             f"oil- or gas-fired steam units in {y0} read as coal (the {y1} book lists coal there)",
                             "added_mw": total - banten, "nickel_mw": two, "share": two / (total - banten)})
    return {"southeast_sulawesi_coal_mw": {str(y0): float(w.loc["74", y0]), str(y1): float(w.loc["74", y1])},
            "konawe_register_mw": konawe, "banten_steam_oil_gas_mw": banten, "readings": readings}


def owners() -> dict | None:
    o = _owner_table()
    if o is None:
        return None
    y0, y1 = config.BASE_YEAR, config.CAPACITY_YEAR
    o = o.assign(group=o["owner"].str.lower().map(OWNER_GROUP).fillna(o["owner"]))
    coal = o[o["plant_type"].isin(IX.COAL)]
    nat = coal.groupby(["group", "edition"])["mw"].sum().unstack("edition").reindex(columns=[y0, y1]).fillna(0.0)
    cap_coal = coal[coal["group"] == OWNER_GROUP["iuptls"]]
    by = cap_coal.pivot_table(index="province_code", columns="edition", values="mw", aggfunc="sum")
    by = by.reindex(columns=[y0, y1]).fillna(0.0)
    by["added"] = by[y1] - by[y0]
    all_added = float((nat[y1] - nat[y0]).sum())
    cap_added = float(by["added"].sum())
    nickel = float(by["added"].reindex(["72", "82"]).fillna(0).sum())
    hyd = o[(o["province_code"] == "61") & (o["plant_type"] == "hydro")]
    kalbar = hyd.groupby(["group", "edition"])["mw"].sum().unstack("edition").reindex(columns=[y0, y1]).fillna(0.0)
    return {"coal_by_owner": {g: {str(y0): float(r[y0]), str(y1): float(r[y1])} for g, r in nat.iterrows()},
            "coal_added_all_mw": all_added, "captive_coal_added_mw": cap_added,
            "captive_share_of_coal_added": cap_added / all_added if all_added else None,
            "captive_added_in_nickel_provinces_mw": nickel,
            "captive_added_nickel_share": nickel / cap_added if cap_added else None,
            "captive_coal_added_by_province": [{"code": k, "name": prov_name(k), "added": float(r["added"])}
                                               for k, r in by.sort_values("added", ascending=False).iterrows()
                                               if r["added"] != 0][:8],
            "west_kalimantan_hydro": {g: {str(y0): float(r[y0]), str(y1): float(r[y1])} for g, r in kalbar.iterrows()}}


def renewables_by_owner() -> dict | None:
    """Renewable capacity in the latest book by province and owner group: how much is plants for own use (captive),
    and bioenergy's captive share nationally. West Kalimantan's score without the base book's independent-producer
    hydro, which the latest book does not list (possibly the line from Sarawak booked as capacity; not verified)."""
    o = _owner_table()
    if o is None:
        return None
    y0, y1 = config.BASE_YEAR, config.CAPACITY_YEAR
    r = o[o["plant_type"].isin(IX.RENEWABLE)]
    r1 = r[r["edition"] == y1].assign(captive=lambda d: d["owner"].isin(["iuptls", "io"]))
    by = r1.groupby(["province_code", "captive"])["mw"].sum().unstack("captive").reindex(columns=[False, True]).fillna(0.0)
    by.columns = ["grid", "captive"]
    by["total"] = by["grid"] + by["captive"]
    bio = r1[r1["plant_type"] == "bio"]
    out = {"provinces": [{"code": k, "name": prov_name(k), "renewable_mw": float(v["total"]), "captive_mw": float(v["captive"]),
                          "captive_share": float(v["captive"] / v["total"]) if v["total"] else None}
                         for k, v in by.sort_values("total", ascending=False).iterrows() if v["total"] > 0],
           "bio_captive_mw": float(bio.loc[bio["owner"].isin(["iuptls", "io"]), "mw"].sum()),
           "bio_total_mw": float(bio["mw"].sum())}
    hyd = o[(o["edition"] == y0) & (o["province_code"] == "61") & (o["plant_type"] == "hydro") & (o["owner"] == "ipp")]
    x = float(hyd["mw"].sum())
    if x:
        t = pd.read_parquet(D / "index" / "provinces.parquet").set_index("province_code")
        meta = json.loads((D / "index" / "meta.json").read_text())
        ind = t[meta["indicators"]].copy()
        pop = IX.population()
        before = float(IX.pillars(ind).loc["61", "A"])
        ind.loc["61", "A3"] = ind.loc["61", "A3"] + x / pop["61"]
        out["west_kalimantan"] = {"ipp_hydro_base_mw": x, "a3_registered": float(t.loc["61", "A3"]),
                                  "a3_without": float(ind.loc["61", "A3"]), "pillar_a_registered": before,
                                  "pillar_a_without": float(IX.pillars(ind).loc["61", "A"])}
    return out


def a2_printed_total() -> list:
    """A2 (renewable share) with each province's printed total as the denominator instead of the sum of its plant
    type cells; the provinces where the two differ by 2 points or more."""
    y = config.CAPACITY_YEAR
    p = D / "official" / "esdm_capacity_province_totals.parquet"
    if not p.exists():
        return []
    tot = pd.read_parquet(p)
    tot = tot[(tot["edition"] == y) & (tot["owner"] == "all")].groupby("province_code")["mw"].sum()
    c = IX.capacity(y)
    ren = c.reindex(columns=IX.RENEWABLE).sum(axis=1, min_count=1)
    cells = c.sum(axis=1, min_count=1)
    out = []
    for k in CODES:
        if k in tot.index and tot[k] and cells.get(k):
            a, b = float(ren[k] / cells[k]), float(ren[k] / tot[k])
            if abs(a - b) >= 0.02:
                out.append({"code": k, "name": prov_name(k), "renewable_mw": float(ren[k]), "cells_mw": float(cells[k]),
                            "printed_total_mw": float(tot[k]), "a2_cells": a, "a2_printed": b})
    return out


# ── the comparison with CELIOS ───────────────────────────────────────────────────────────────────────────
def d1() -> dict:
    cel = pd.read_parquet(D / "trackers" / "celios_etri_2026.parquet")
    cel = cel[~cel["folded"]].dropna(subset=["province_code"]).groupby("province_code")["score_2024"].first()
    idx = pd.read_parquet(D / "index" / "provinces.parquet").set_index("province_code")
    j = idx.join(cel, how="inner")
    jj = j.drop(index=[k for k in PAPUA if k in j.index])
    return {"what": "Spearman rho between CELIOS's 2024 readiness scores and each pillar, with 95% bootstrap "
                    "intervals; again without Papua and West Papua, whose CELIOS scores are not computed the same way",
            "all": {p: _boot_rho(j[p], j["score_2024"]) for p in ("A", "B", "C")},
            "without_papua": {p: _boot_rho(jj[p], jj["score_2024"]) for p in ("A", "B", "C")}}


def timing() -> dict:
    fz = json.loads((D / "freeze.json").read_text())
    def utc(c: str) -> str:
        t = _git("show", "-s", "--format=%ct", c)
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(int(t))) if t.isdigit() else ""
    man = json.loads((D / "raw" / "manifest.json").read_text()) if (D / "raw" / "manifest.json").exists() else {}
    fetched = [{"file": k, "fetched_utc": v.get("fetched"), "sha256": str(v.get("sha256", ""))[:16], "url": v.get("url")}
               for k, v in sorted(man.items(), key=lambda kv: kv[1].get("fetched") or "")
               if k.split("/")[0] in FETCH_SHOWN]
    return {"commits": [{"commit": c, "role": r, "time_utc": utc(c)} for c, r in COMMITS], "fetched": fetched,
            "decisions": [{"id": d["id"], "when": d["when"]} for d in DF.DECISIONS],
            "amendments": [{"id": a["id"], "when": a["when"]} for a in DF.AMENDMENTS],
            "freezes": [{"frozen": f["frozen"], "digest": f["digest"][:16], "note": f.get("note", "")} for f in fz]}


def main() -> None:
    stats = json.loads((D / "stats.json").read_text())
    t0 = time.time()
    rec = {"note": NOTE, "computed": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "freeze_digest": stats["freeze"]["digest"]}
    for name, fn in (("g_t1_null", g_t1_null), ("g_t2", g_t2), ("g_t5_noise", g_t5_noise), ("g_t6", g_t6),
                     ("g_t7_bound", g_t7_bound),
                     ("sources", sources), ("crea_places", crea_places), ("pillars", pillars),
                     ("coal_added", coal_added), ("owners", owners), ("renewables_by_owner", renewables_by_owner),
                     ("a2_printed_total", a2_printed_total),
                     ("d1", d1), ("timing", timing)):
        rec[name] = fn()
        print(f"  [after] {name} ({time.time() - t0:.0f} s)")
    OUT.write_text(json.dumps(_clean(rec), indent=1, allow_nan=False))
    n1, g2, g5 = rec["g_t1_null"], rec["g_t2"], rec["g_t5_noise"]
    print(f"  [after] check 1 null: {n1['points']} points, median {n1['null_3x3'].get('median', 0):.2f} "
          f"({n1['null_3x3'].get('share_at_least_mark', 0):.0%} reach the mark); centre cell "
          f"{n1['null_centre'].get('median', 0):.2f}; sources' lowest {n1['sources_3x3'].get('min', 0):.2f} / "
          f"{n1['sources_centre'].get('min', 0):.2f}")
    print(f"  [after] check 2: rho {g2['rho']:.2f} [{g2['bootstrap']['lo']:.2f}, {g2['bootstrap']['hi']:.2f}]; rings Java "
          f"{g2['ring_median_java']}, elsewhere {g2['ring_median_elsewhere']}")
    print(f"  [after] check 5: |change| median {g5['median_abs_change']:.1%}, "
          f"{g5['share_drop_at_least_mark']:.0%} of ordinary months drop by the mark or more")
    print(f"  [after] coal added: {[(r['id'], round(r['share'], 3)) for r in rec['coal_added']['readings']]}")


if __name__ == "__main__":
    main()
