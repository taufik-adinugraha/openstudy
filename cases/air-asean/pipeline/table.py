"""Phase B · the rows every model and check reads, built exactly as the pre-registration says.

  thai_pm25      Thai reference station-days with a valid PM2.5 day and GEOS-CF present (training)
  heldout_pm25   the same, in the eight held-out cities (scored only after the freeze)
  thai_no2       Thai reference station-days with valid NO2 and GEOS-CF NO2 present (G-A10)
  lowcost_pairs  low-cost station-days with their partner reference's value (G-A9)
  estimate_rows  one point per held-out city plus Phnom Penh, every day of the dashboard window,
                 built from the phase-A predictor tables (and points.py for Phnom Penh), with or
                 without a ground value

`synthetic()` makes a table of the same shape from random numbers, so every code path can run before
the freeze without touching a real row (definitions D27).
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

import config
import definitions as DF

D = config.DATA_DIR
PTS = D / "points"
FEATURES = [c for fam in config.M2_FEATURES.values() for c in fam]
NONDATE = [c for fam, cols in config.M2_FEATURES.items() if fam != "date" for c in cols]
GCF_FEATURES = list(config.M2_FEATURES["geoscf"])
BASE_COLS = ["station_id", "date", "pm25", "pm25_hmax", "no2_ppb", "grade", "network", "country", "city", "in_train_country",
             "lat", "lon", "utc_offset_h", "gcf_cell", "gcf_version", "gcf_pm25_v1", "gcf_pm25_v2", "gcf_no2_v1",
             "gcf_no2_v2", "partner_station", "partner_pm25", "doy", "month", "year"]


def add_date(df: pd.DataFrame) -> pd.DataFrame:
    doy = df["date"].dt.dayofyear.to_numpy()
    df["sin_doy"] = np.sin(2 * np.pi * doy / 365.25).astype("float32")
    df["cos_doy"] = np.cos(2 * np.pi * doy / 365.25).astype("float32")
    df["dow"] = df["date"].dt.dayofweek.astype("int8")
    return df


def load(synthetic: bool = False) -> pd.DataFrame:
    if synthetic:
        return synthetic_table()[0]
    cols = list(dict.fromkeys(BASE_COLS + [c for c in FEATURES if c not in ("sin_doy", "cos_doy", "dow")]))
    df = pd.read_parquet(D / "station_days.parquet", columns=cols)
    df = df[(df["date"] >= config.START) & (df["date"] <= config.END)].reset_index(drop=True)
    for c in FEATURES:
        if c in df and df[c].dtype == "float64":
            df[c] = df[c].astype("float32")
    return add_date(df)


def stations(synthetic: bool = False) -> pd.DataFrame:
    if synthetic:
        return synthetic_table()[1]
    return pd.read_parquet(D / "stations.parquet")


# ── eligibility ─────────────────────────────────────────────────────────────────────────────
def valid_pm(df: pd.DataFrame) -> pd.Series:
    """A valid PM2.5 day: phase A's rule (>= 18 hours, mean in range) and, by amendment A1, no hour at the AirNow
    fault code."""
    return df["pm25"].notna() & df["pm25_hmax"].ne(DF.AIRNOW_FAULT_UG)


def _ref_pm(df: pd.DataFrame) -> pd.Series:
    return df["grade"].eq("reference") & valid_pm(df) & df["gcf_version"].ne("none") & df["gcf_pm25"].notna()


def thai_units(df: pd.DataFrame) -> dict[str, int]:
    """D1: Thai hold-out units in Python's string order; fold = rank mod 10."""
    th = df[df["in_train_country"] & df["grade"].eq("reference") & (df["pm25"].notna() | df["no2_ppb"].notna())]
    names = sorted(th["city"].dropna().unique().tolist())
    return {u: k % config.THAI_FOLDS for k, u in enumerate(names)}


def _weights(units: pd.Series) -> np.ndarray:
    n = units.map(units.value_counts())
    return (1.0 / np.sqrt(n.to_numpy(dtype=float))).astype("float64")


def thai_pm25(df: pd.DataFrame) -> pd.DataFrame:
    folds = thai_units(df)
    t = df[df["in_train_country"] & _ref_pm(df)].copy()
    t["unit"] = t["city"]
    t["fold"] = t["unit"].map(folds).astype(int)
    t["w"] = _weights(t["unit"])
    t["y"] = np.log1p(t["pm25"].to_numpy())
    return t.reset_index(drop=True)


def heldout_pm25(df: pd.DataFrame) -> pd.DataFrame:
    h = df[~df["in_train_country"] & df["city"].isin(config.HOLDOUT_CITIES) & _ref_pm(df)].copy()
    h["y"] = np.log1p(h["pm25"].to_numpy())
    return h.reset_index(drop=True)


def thai_no2(df: pd.DataFrame) -> pd.DataFrame:
    folds = thai_units(df)
    t = df[df["in_train_country"] & df["grade"].eq("reference") & df["no2_ppb"].notna()
           & df["gcf_version"].ne("none") & df["gcf_no2"].notna()].copy()
    t["unit"] = t["city"]
    t["fold"] = t["unit"].map(folds).astype(int)
    t["w"] = _weights(t["unit"])
    t["y"] = np.log1p(t["no2_ppb"].to_numpy())
    return t.reset_index(drop=True)


def lowcost_pairs(df: pd.DataFrame, st: pd.DataFrame) -> pd.DataFrame:
    """D21: low-cost day, the partner reference's valid day and pw_rh2m, all present."""
    lc = df[df["grade"].eq("low-cost") & valid_pm(df) & df["partner_pm25"].notna() & df["pw_rh2m"].notna()]
    lc = lc.merge(st[["station_id", "provider", "name"]], on="station_id", how="left")
    return lc[["station_id", "date", "city", "country", "provider", "name", "partner_station", "pm25",
               "partner_pm25", "pw_rh2m"]].reset_index(drop=True)


# ── model inputs ────────────────────────────────────────────────────────────────────────────
def X(df: pd.DataFrame, cols=None) -> np.ndarray:
    cols = cols or FEATURES
    return df[cols].to_numpy(dtype="float32")


def m1_design(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """config.M1_TERMS plus an intercept; rows where a term is undefined are marked invalid (D9)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        cols = [np.ones(len(df)),
                np.log1p(df["gcf_pm25"].to_numpy(float)),
                np.log(df["gcf_zpbl"].to_numpy(float)),
                df["gcf_rh"].to_numpy(float),
                df["pw_ws10m"].to_numpy(float),
                np.log1p(df["pw_precip_mm"].to_numpy(float)),
                df["sin_doy"].to_numpy(float),
                df["cos_doy"].to_numpy(float)]
    A = np.column_stack(cols)
    ok = np.isfinite(A).all(axis=1) & (df["gcf_pm25"].to_numpy(float) >= 0) & (df["gcf_zpbl"].to_numpy(float) > 0)
    return A, ok


# ── estimate rows (dashboard; decide no check) ──────────────────────────────────────────────
def estimate_points(df: pd.DataFrame, held: pd.DataFrame, st: pd.DataFrame) -> pd.DataFrame:
    """D25: per held-out city, its reference station with the most eligible station-days; plus Phnom Penh."""
    rows = []
    for city in config.HOLDOUT_CITIES:
        h = held[held["city"] == city]
        if h.empty:
            continue
        cnt = h.groupby("station_id").size().sort_index()
        sid = cnt.idxmax()
        s = st[st["station_id"] == sid].iloc[0]
        rows.append({"point": sid, "city": city, "country": s["country"], "lat": float(s["lat"]),
                     "lon": float(s["lon"]), "utc_offset_h": float(s["utc_offset_h"]), "gcf_cell": s["gcf_cell"],
                     "station_id": sid, "name": s.get("name"), "network": s.get("network"), "monitor": True})
    pj = PTS / "points.json"
    if pj.exists():
        for p in json.loads(pj.read_text())["points"]:
            rows.append({**p, "monitor": False})
    return pd.DataFrame(rows)


def _gcf_default(g: pd.DataFrame) -> pd.DataFrame:
    """assemble.gcf_wide's rule: v1 wherever v1 has the day, v2 otherwise."""
    vals = [c for c in g.columns if c.startswith("gcf_") and c != "gcf_cell"]
    key = ["gcf_cell", "utc_offset_h", "date"]
    v1 = g[g["version"] == "v1"].set_index(key)[vals]
    v2 = g[g["version"] == "v2"].set_index(key)[vals]
    idx = v1.index.union(v2.index)
    v1, v2 = v1.reindex(idx), v2.reindex(idx)
    has1 = v1["gcf_pm25"].notna()
    out = v1.copy()
    out.loc[~has1, vals] = v2.loc[~has1, vals]
    out["gcf_version"] = np.where(has1, "v1", np.where(v2["gcf_pm25"].notna(), "v2", "none"))
    return out.reset_index()


def estimate_rows(pts: pd.DataFrame, synthetic: bool = False) -> tuple[pd.DataFrame, dict]:
    """Every day of the window at every point, inputs joined as assemble.py joins them."""
    from power import power_cell
    if synthetic:
        return synthetic_estimates(pts)
    g = pd.read_parquet(D / "geoscf_days.parquet")
    if (PTS / "geoscf_days.parquet").exists():
        g = pd.concat([g, pd.read_parquet(PTS / "geoscf_days.parquet")], ignore_index=True)
    last = g.loc[g["gcf_pm25"].notna(), "date"].max()
    first = last - pd.Timedelta(days=DF.ESTIMATE_DAYS - 1)
    cells = set(zip(pts["gcf_cell"], pts["utc_offset_h"]))
    g = g[(g["date"] >= first) & (g["date"] <= last)]
    g = g[[(c, o) in cells for c, o in zip(g["gcf_cell"], g["utc_offset_h"])]]
    gd = _gcf_default(g)
    days = pd.date_range(first, last, freq="D")
    base = pts.merge(pd.DataFrame({"date": days}), how="cross")
    base["power_cell"] = power_cell(base["lat"], base["lon"])
    df = base.merge(gd, on=["gcf_cell", "utc_offset_h", "date"], how="left")
    pw = pd.read_parquet(D / "power_days.parquet")
    if (PTS / "power_days.parquet").exists():
        pw = pd.concat([pw, pd.read_parquet(PTS / "power_days.parquet")], ignore_index=True)
    df = df.merge(pw.drop_duplicates(["power_cell", "date"]), on=["power_cell", "date"], how="left")
    fd = pd.read_parquet(D / "fire_days.parquet")
    fd = fd[(fd["date"] >= first) & (fd["date"] <= last)]
    if (PTS / "fire_days.parquet").exists():
        fd = pd.concat([fd, pd.read_parquet(PTS / "fire_days.parquet")], ignore_index=True)
    df = df.merge(fd.rename(columns={"station_id": "point"}), on=["point", "date"], how="left")
    df["fire_outage"] = df["fire_domain_n"].fillna(0).eq(0)
    fire_cols = [c for c in df.columns if c.startswith(("fire_n_", "fire_frp_"))]
    df.loc[df["fire_outage"], fire_cols] = np.nan
    sf = pd.read_parquet(D / "static.parquet")
    if (PTS / "static.parquet").exists():
        sf = pd.concat([sf, pd.read_parquet(PTS / "static.parquet")], ignore_index=True)
    df = df.merge(sf.rename(columns={"station_id": "point"}), on="point", how="left")
    df["gcf_version"] = df["gcf_version"].fillna("none")
    for c in FEATURES:
        if c in df and df[c].dtype == "float64":
            df[c] = df[c].astype("float32")
    df = add_date(df)
    return df.drop(columns=["power_cell"]), {"first": first.date().isoformat(), "last": last.date().isoformat()}


# ── synthetic table (D27): same columns, random numbers, never a real row ───────────────────
_SYN: dict = {}


def synthetic_table(n_days: int = 1000, seed: int = 7) -> tuple[pd.DataFrame, pd.DataFrame]:
    if "t" in _SYN:
        return _SYN["t"]
    rng = np.random.default_rng(seed)
    days = pd.date_range("2023-04-01", periods=n_days, freq="D")
    days_all = pd.date_range("2018-01-01", config.END, freq="D")
    st_rows = []
    units = [f"Unit {chr(65 + i // 26)}{chr(65 + i % 26)}" for i in range(40)]
    for k, u in enumerate(units):
        for j in range(1 + (k % 4)):
            st_rows.append({"station_id": f"T{k:02d}{j}", "city": u, "country": "TH", "in_train_country": True,
                            "grade": "reference", "network": "Air4Thai (PCD)", "provider": "Air4Thai",
                            "name": f"{u} {j}", "lat": 13 + rng.normal(0, 3), "lon": 100 + rng.normal(0, 2),
                            "utc_offset_h": 7.0})
    for k, c in enumerate(config.HOLDOUT_CITIES):
        for j in range(2):
            st_rows.append({"station_id": f"H{k}{j}", "city": c, "country": "XX", "in_train_country": False,
                            "grade": "reference", "network": "AirNow", "provider": "AirNow", "name": f"{c} {j}",
                            "lat": 10 + k, "lon": 105 + k, "utc_offset_h": 7.0})
    for k, (c, brand, th) in enumerate([("Unit AA", "AirGradient", True), ("Unit AA", "Clarity", True),
                                        ("Unit AB", "AirGradient", True), ("Unit AC", "AirGradient", True),
                                        ("Jakarta", "Clarity", False)]):
        st_rows.append({"station_id": f"L{k}", "city": "Bangkok" if k < 2 else c, "country": "TH" if th else "ID",
                        "in_train_country": th, "grade": "low-cost", "network": brand, "provider": brand,
                        "name": f"low-cost {k}", "lat": 13.7, "lon": 100.5, "utc_offset_h": 7.0,
                        "partner_station": "T000"})
    st = pd.DataFrame(st_rows)
    st.loc[st["city"] == "Unit AA", "city"] = "Bangkok"
    st["gcf_cell"] = [f"{400 + i}_{1100 + i}" for i in range(len(st))]
    frames = []
    for r in st.itertuples():
        dd = days if r.in_train_country or r.grade == "low-cost" else days_all[rng.integers(0, 400):][:700]
        n = len(dd)
        f = pd.DataFrame({"station_id": r.station_id, "date": dd})
        for c in NONDATE:
            f[c] = rng.gamma(2.0, 1.0, n).astype("float32")
        f["gcf_pm25"] = rng.gamma(3.0, 10.0, n).astype("float32")
        f["gcf_no2"] = rng.gamma(2.0, 5.0, n).astype("float32")
        f["gcf_zpbl"] = rng.uniform(100, 1500, n).astype("float32")
        f["gcf_rh"] = rng.uniform(30, 100, n).astype("float32")
        f.loc[rng.random(n) < 0.03, ["fire_n_25km", "fire_n_100km"]] = np.nan
        f["pm25"] = np.exp(0.6 * np.log1p(f["gcf_pm25"]) + 0.8 + rng.normal(0, 0.4, n)).astype(float)
        f["pm25_hmax"] = f["pm25"] * 1.6
        f["no2_ppb"] = np.where(rng.random(n) < 0.5, np.exp(0.5 * np.log1p(f["gcf_no2"]) + rng.normal(0, 0.3, n)), np.nan)
        f["partner_pm25"] = f["pm25"] * rng.uniform(0.7, 1.1, n) if r.grade == "low-cost" else np.nan
        f["partner_station"] = getattr(r, "partner_station", None) if r.grade == "low-cost" else None
        f["gcf_version"] = np.where(f["date"] > "2026-01-02", "v2", "v1")
        f["gcf_pm25_v1"] = np.where(f["date"] <= "2026-01-02", f["gcf_pm25"], np.nan)
        f["gcf_pm25_v2"] = np.where(f["date"] >= "2025-08-05", f["gcf_pm25"] * 1.05, np.nan)
        f["gcf_no2_v1"], f["gcf_no2_v2"] = f["gcf_no2"], f["gcf_no2"]
        for c in ("grade", "network", "country", "city", "in_train_country", "lat", "lon", "utc_offset_h", "gcf_cell"):
            f[c] = getattr(r, c)
        frames.append(f)
    df = pd.concat(frames, ignore_index=True)
    df["doy"] = df["date"].dt.dayofyear
    df["month"] = df["date"].dt.month
    df["year"] = df["date"].dt.year
    df = add_date(df)
    _SYN["t"] = (df, st)
    return df, st


def synthetic_estimates(pts: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    rng = np.random.default_rng(11)
    last = pd.Timestamp("2026-08-31")
    first = last - pd.Timedelta(days=DF.ESTIMATE_DAYS - 1)
    base = pts.merge(pd.DataFrame({"date": pd.date_range(first, last)}), how="cross")
    for c in NONDATE:
        base[c] = rng.gamma(2.0, 1.0, len(base)).astype("float32")
    base["gcf_pm25"] = rng.gamma(3.0, 10.0, len(base)).astype("float32")
    base["gcf_zpbl"] = rng.uniform(100, 1500, len(base)).astype("float32")
    base["gcf_rh"] = rng.uniform(30, 100, len(base)).astype("float32")
    base["gcf_version"] = "v2"
    base["fire_outage"] = False
    return add_date(base), {"first": first.date().isoformat(), "last": last.date().isoformat()}


def synthetic_v2(rows: pd.DataFrame) -> pd.DataFrame:
    out = rows[["gcf_cell", "utc_offset_h", "date"] + GCF_FEATURES].copy()
    out[GCF_FEATURES] = out[GCF_FEATURES] * 1.05
    out["gcf_aod_ssc"] = np.nan
    return out
