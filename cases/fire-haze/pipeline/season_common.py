"""Shared pieces for the "season" track of the October 2026 revamp (checks AN-1..AN-4b, PR-1, PR-2, PR-4, C-1).

Spec: spec/revamp-2026-10.md (frozen 22 October 2026, amendment A1). Every definition the spec leaves open is fixed
HERE, in code, before any check is computed; each one is also written into the notes of the check that uses it.

Study cells (A1): the case's 0.25 deg land cells with country IDN and centre longitude 95-119 E: 1,539 cells.
Peat cells: the 471 of them with peat_frac > 0 (the case's flag).

Layout on the research VM (all paths relative to the case folder):
  data/raw/season/            raw downloads of this track
  data/raw/shared/<name>/     downloads other tracks may need, with <name>.downloading / <name>.done beside them
  data/season/                compact intermediate tables of this track
  data/checks/<ID>.json       results
"""
from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
PIPE = CASE / "pipeline"
DATA = CASE / "data"
RAW = DATA / "raw" / "season"
SHARED = DATA / "raw" / "shared"
WORK = DATA / "season"
CHECKS = Path(os.environ.get("SEASON_CHECKS", str(DATA / "checks")))     # override only for smoke tests
SCAN = DATA / "season-2026-scan"
REPO = CASE.parents[1]

SEED = 20261022
N_BOOT = int(os.environ.get("SEASON_NBOOT", "2000"))                    # override only for smoke tests
YEARS = list(range(2012, 2027))          # the VIIRS S-NPP seasons
WEST, EAST = 95.0, 119.0

# ── fixed before computing: the province groups (PR-4) and the sub-regions (AN-4a) ─────────────────────────
# PR-4 needs "3 province groups", defined from the provinces before anything is computed. Every study peat cell
# falls in exactly one (471 = 138 + 93 + 240). They follow the rainfall regimes the anticipation research separates:
# equatorial northern/central Sumatra (two dry seasons, Riau's peat), monsoonal southern Sumatra, and Kalimantan.
PR4_GROUPS = {
    "A: northern and central Sumatra": ["Aceh", "North Sumatra", "West Sumatra", "Riau", "Riau Islands"],
    "B: southern Sumatra": ["Jambi", "South Sumatra", "Bengkulu", "Lampung", "Bangka-Belitung Islands"],
    "C: Kalimantan": ["West Kalimantan", "Central Kalimantan", "South Kalimantan", "East Kalimantan",
                      "North Kalimantan"],
}
# AN-4a reports "southern Sumatra and southern Kalimantan separately": southern Sumatra = the peat cells of group B;
# southern Kalimantan = the peat cells of Central and South Kalimantan.
SUBREGIONS = {
    "southern_sumatra": PR4_GROUPS["B: southern Sumatra"],
    "southern_kalimantan": ["Central Kalimantan", "South Kalimantan"],
}
SUMATRA = PR4_GROUPS["A: northern and central Sumatra"] + PR4_GROUPS["B: southern Sumatra"]
KALIMANTAN = PR4_GROUPS["C: Kalimantan"]

# Space-time blocks for the cell-day bootstraps (PR-1, PR-2, C-1): 2 deg x 2 deg (the same block size the spec
# names for PP-1) by 7 days, resampled with replacement within each year.
BLOCK_DEG = 2.0
BLOCK_DAYS = 7


def log(*a) -> None:
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def env(key: str) -> str:
    """Read one credential from the repo's .env. Never printed."""
    v = os.environ.get(key)
    if v:
        return v
    p = REPO / ".env"
    for line in p.read_text().splitlines():
        line = line.strip()
        if line.startswith(key + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise KeyError(key)


def island_of(prov: str) -> str:
    if prov in SUMATRA:
        return "Sumatra (with Riau Islands and Bangka-Belitung)"
    if prov in KALIMANTAN:
        return "Kalimantan"
    return "Java, Bali, Nusa Tenggara, Sulawesi"


def study_cells():
    """The 1,539 study cells with province, peat flag, PR-4 group, AN-4a sub-region, island and block ids."""
    import numpy as np
    import pandas as pd
    cs = pd.read_parquet(SCAN / "gcs" / "cell_static.parquet")
    c = cs[cs["is_land"] & (cs["country"] == "IDN") & cs["clon"].between(WEST, EAST)].copy()
    c["peat"] = c["peat_frac"].fillna(0) > 0
    grp = {p: g for g, ps in PR4_GROUPS.items() for p in ps}
    c["group"] = c["adm1_name"].map(grp)
    c["subregion"] = None
    for r, ps in SUBREGIONS.items():
        c.loc[c["adm1_name"].isin(ps), "subregion"] = r
    c["island"] = c["adm1_name"].map(island_of)
    c["bx"] = np.floor(c["clon"] / BLOCK_DEG).astype(int)
    c["by"] = np.floor(c["clat"] / BLOCK_DEG).astype(int)
    c["sblock"] = c["by"] * 1000 + c["bx"]
    assert len(c) == 1539, len(c)
    assert int(c["peat"].sum()) == 471, int(c["peat"].sum())
    assert c.loc[c["peat"], "group"].notna().all(), "a peat cell outside the three PR-4 groups"
    return c.reset_index(drop=True)


# ── the fire record (S-NPP, the case's filters) ───────────────────────────────────────────────────────────
SNPP_END = "2026-10-16"      # last day of the live feed restored on 2026-10-17 (data/season-2026-scan/nrt)


def snpp_cell_days():
    """S-NPP detections per study cell and day, 2012-01-20 to 2026-10-16.

    fires_daily.parquet (the case's cleaned record to 2026-08-30), then the near-real-time files after it,
    cleaned by the case's own rule (ingest_fires.clean: low confidence and the static mask) and binned by
    ingest_fires.to_daily, exactly as pipeline/revamp_season.py does.
    """
    import pandas as pd
    sys.path.insert(0, str(PIPE))
    import ingest_fires  # noqa: E402
    cells = study_cells()
    hist = pd.read_parquet(SCAN / "gcs" / "fires_daily.parquet", columns=["cell", "day", "n_fire"])
    last = hist["day"].max()
    mask_ids = set(pd.read_parquet(SCAN / "gcs" / "static_mask.parquet")["cell"].astype("int64"))
    frames = [pd.read_csv(f).rename(columns={"latitude": "lat", "longitude": "lon"})
              for f in sorted((SCAN / "nrt").glob("*.csv"))]
    raw = pd.concat(frames, ignore_index=True).drop_duplicates()
    kept, removed = ingest_fires.clean(raw, mask_ids)
    live = ingest_fires.to_daily(kept)
    live = live[(live["day"] > last) & (live["day"] <= pd.Timestamp(SNPP_END))]
    rec = pd.concat([hist, live[["cell", "day", "n_fire"]]], ignore_index=True)
    rec = rec[rec["cell"].isin(set(cells["cell"]))]
    rec["day"] = pd.to_datetime(rec["day"]).astype("datetime64[ns]")
    rec = rec.groupby(["cell", "day"], as_index=False)["n_fire"].sum()
    meta = {"hist_last_day": str(pd.Timestamp(last).date()), "live_rows": int(len(raw)),
            "live_removed": int(len(removed)), "end": SNPP_END}
    return rec, meta


# ── dryness: CEMS fire historical v1 (DC, FFMC) on the study cells ────────────────────────────────────────
DCF = WORK / "dc_ffmc_study.parquet"      # cell, day, dc, ffmc, source (built by season_fetch_ewds.py)


def dc_table(cols=("cell", "day", "dc", "ffmc", "source")):
    import pandas as pd
    d = pd.read_parquet(DCF, columns=list(cols))
    d["day"] = pd.to_datetime(d["day"]).astype("datetime64[ns]")
    return d


# ── results ───────────────────────────────────────────────────────────────────────────────────────────────
def _clean(o):
    import math
    import numpy as np
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        f = float(o)
        return None if (math.isnan(f) or math.isinf(f)) else f
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if hasattr(o, "isoformat"):
        return o.isoformat()
    return o


def write_check(cid: str, status: str, value, ci, pass_mark: str, inputs: list, notes: list, **extra) -> Path:
    assert status in ("pass", "fail", "inconclusive", "not_run"), status
    CHECKS.mkdir(parents=True, exist_ok=True)
    out = {"id": cid, "status": status, "value": value, "ci": ci, "pass_mark": pass_mark, "inputs": inputs,
           "notes": notes, "computed_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "track": "season", **extra}
    p = CHECKS / f"{cid}.json"
    p.write_text(json.dumps(_clean(out), indent=1, ensure_ascii=False))
    log(f"wrote {p.name}: {status} {value if not isinstance(value, dict) else ''}")
    return p


# ── statistics helpers ────────────────────────────────────────────────────────────────────────────────────
def spearman(x, y) -> float:
    import numpy as np
    from scipy.stats import spearmanr
    x, y = np.asarray(x, float), np.asarray(y, float)
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 3:
        return float("nan")
    return float(spearmanr(x[m], y[m]).statistic)


def perm_p_one_sided(x, y, n: int = 100_000, seed: int = SEED) -> float:
    """P(rho_perm >= rho_obs) under random pairing (Monte Carlo, ranks, seed fixed)."""
    import numpy as np
    from scipy.stats import rankdata
    x, y = np.asarray(x, float), np.asarray(y, float)
    m = np.isfinite(x) & np.isfinite(y)
    rx, ry = rankdata(x[m]), rankdata(y[m])
    rx = (rx - rx.mean()) / rx.std()
    ry = (ry - ry.mean()) / ry.std()
    obs = float(np.mean(rx * ry))
    rng = np.random.default_rng(seed)
    cnt = 0
    for i in range(0, n, 10_000):
        k = min(10_000, n - i)
        perm = np.argsort(rng.random((k, len(ry))), axis=1)
        cnt += int((np.mean(rx[None, :] * ry[perm], axis=1) >= obs - 1e-12).sum())
    return (cnt + 1) / (n + 1)


def boot_spearman_ci(x, y, n: int = N_BOOT, seed: int = SEED):
    """Seasons resampled with replacement (the season is the unit and the block)."""
    import numpy as np
    from scipy.stats import spearmanr
    x, y = np.asarray(x, float), np.asarray(y, float)
    m = np.isfinite(x) & np.isfinite(y)
    x, y = x[m], y[m]
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n):
        i = rng.integers(0, len(x), len(x))
        if np.unique(x[i]).size < 3 or np.unique(y[i]).size < 3:
            continue
        vals.append(spearmanr(x[i], y[i]).statistic)
    vals = np.asarray(vals, float)
    vals = vals[np.isfinite(vals)]
    return [float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975))], int(len(vals))


def week_block(day_series, origin_md: str = "01-01"):
    """7-day block index within the year, counted from origin_md (e.g. '08-01' for PR-2)."""
    import pandas as pd
    d = pd.to_datetime(day_series)
    origin = pd.to_datetime(d.dt.year.astype(str) + "-" + origin_md)
    return ((d - origin).dt.days // BLOCK_DAYS).astype(int)
