"""Season track: the case's next-day risk model refitted leave-one-season-out (AN-3's model signal) and gate C-1.

    python season_model.py prep-era5        restore the case's ERA5 parts (sl, tp) 2012-2026 from the bucket
    python season_model.py extend-era5      ERA5 (CDS) for 2026-08..10, reduced by ingest_era5's own functions
    python season_model.py prep-other       fires (case record + NRT feed), cell_static, ENSO and SPI tables
    python season_model.py panel [year]     features.py, one year at a time (heavy: run under the lock)
    python season_model.py loso <year>      risk.fit_fold with that season left out (heavy: run under the lock)
    python season_model.py c1               gate C-1 from the leave-one-season-out predictions
    python season_model.py export           copy the predictions to data/raw/shared/risk_loso_025 for other tracks

Nothing in the case's modules is edited: config.DATA_DIR is pointed at data/season/model before features.py,
risk.py, ingest_era5.py and ingest_indices.py are imported, so their own paths resolve there.
The model is the case's: risk.py's LightGBM, forecast path (features up to the issue day), lead 1 day, its
parameters, negative sampling and isotonic calibration on a held-out season inside the fold, and its rule that the
anchor seasons 2015 and 2019 are never trained on. Only the fold design differs: every season 2012-2026 is left out
in turn, the other non-anchor seasons train it (the last one calibrates, as risk.py does).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import season_common as S  # noqa: E402
import config  # noqa: E402

MODEL = S.WORK / "model"
config.DATA_DIR = MODEL
END = "2026-10-16"                       # last day of the S-NPP record in hand
LEAD = 1
BUCKET = ":gcs:raw-data-open-study/cases/fire-haze/data"
RCLONE = ["--gcs-service-account-file", os.path.expanduser("~/.config/gcp/openstudy-backup.json"),
          "--gcs-bucket-policy-only"]


def sh(cmd):
    import subprocess
    S.log("$ " + " ".join(cmd[:4]) + (" ..." if len(cmd) > 4 else ""))
    subprocess.run(cmd, check=True)


def free_gb() -> float:
    return shutil.disk_usage("/").free / 2**30


# ── inputs ────────────────────────────────────────────────────────────────────────────────────────────────
def prep_era5() -> None:
    need = 2.0
    assert free_gb() - need >= 4.0, f"only {free_gb():.1f} GB free; the VM floor is 4 GB"
    (MODEL / "era5_parts").mkdir(parents=True, exist_ok=True)
    sh(["rclone", "copy", f"{BUCKET}/era5_parts", str(MODEL / "era5_parts"), "--include", "sl_*.parquet",
        "--include", "tp_*.parquet"] + RCLONE)


def extend_era5() -> None:
    import numpy as np
    import pandas as pd
    import ingest_era5 as E
    base = "https://cds.climate.copernicus.eu/api/retrieve/v1"
    hdr = {"PRIVATE-TOKEN": S.env("CDS_API_KEY"), "Content-Type": "application/json"}
    raw = S.RAW / "era5_2026"
    raw.mkdir(parents=True, exist_ok=True)
    for kind, variables, hours in (("sl", config.ERA5_SL_VARS, config.ERA5_SL_HOURS),
                                   ("tp", config.ERA5_TP_VARS, config.ERA5_TP_HOURS)):
        part = MODEL / "era5_parts" / f"{kind}_2026.parquet"
        old = pd.read_parquet(part)
        last = pd.to_datetime(old["day"]).max()
        if last >= pd.Timestamp(END):
            continue
        nc = raw / f"{kind}_2026_08_10.nc"
        if not nc.exists():
            req = {"inputs": dict(product_type=["reanalysis"], variable=variables, year=["2026"],
                                  month=["08", "09", "10"], day=[f"{d:02d}" for d in range(1, 32)], time=hours,
                                  data_format="netcdf", download_format="unarchived", area=list(config.ERA5_AREA))}
            # the CDS account is shared by every track and caps queued requests per dataset: a rejection means
            # "wait for a slot", so resubmit every 5 minutes (sequentially, as CDS asks) for up to 6 hours
            for attempt in range(72):
                r = urllib.request.Request(f"{base}/processes/{config.ERA5_SL}/execution",
                                           data=json.dumps(req).encode(), headers=hdr, method="POST")
                jid = json.load(urllib.request.urlopen(r, timeout=120))["jobID"]
                S.log(f"era5 {kind}: job {jid} (attempt {attempt + 1})")
                while True:
                    st = json.load(urllib.request.urlopen(urllib.request.Request(f"{base}/jobs/{jid}",
                                                                                 headers=hdr), timeout=60))["status"]
                    if st not in ("accepted", "running"):
                        break
                    time.sleep(30)
                if st == "successful":
                    break
                S.log(f"era5 {kind}: {st}; retry in 5 min")
                time.sleep(300)
            assert st == "successful", st
            res = json.load(urllib.request.urlopen(urllib.request.Request(f"{base}/jobs/{jid}/results",
                                                                          headers=hdr), timeout=60))
            urllib.request.urlretrieve(res["asset"]["value"]["href"], nc)
        ds = E.read_split_netcdfs(E._members(nc))
        t = pd.to_datetime(ds["t"].values)
        pieces = []
        for m in sorted(set(t.month)):
            chunk = ds.isel(t=np.flatnonzero(t.month == m))
            df = chunk.to_dataframe().reset_index()
            for c in df.columns:
                if df[c].dtype == np.float64:
                    df[c] = df[c].astype("float32")
            E.assert_nonnull(df, f"era5 {kind} 2026-{m:02d}")
            pieces.append(E.reduce_sl(df) if kind == "sl" else E.reduce_tp(df))
        new = pd.concat(pieces, ignore_index=True)
        new = new[(pd.to_datetime(new["day"]) > last) & (pd.to_datetime(new["day"]) <= pd.Timestamp(END))]
        new = new[old.columns]
        out = pd.concat([old, new], ignore_index=True)
        out.to_parquet(part, index=False, compression="zstd")
        S.log(f"era5 {kind}_2026: {last.date()} -> {pd.to_datetime(out['day']).max().date()} (+{len(new):,} rows)")


def prep_other() -> None:
    import pandas as pd
    sys.path.insert(0, str(S.PIPE))
    import ingest_fires
    import ingest_indices as II
    MODEL.mkdir(parents=True, exist_ok=True)
    shutil.copy2(S.SCAN / "gcs" / "cell_static.parquet", MODEL / "cell_static.parquet")
    # fires: the case's record to 2026-08-30 for every cell (Malaysia included, as the model was built), then the
    # NRT feed cleaned the case's way
    hist = pd.read_parquet(S.SCAN / "gcs" / "fires_daily.parquet")
    last = hist["day"].max()
    mask_ids = set(pd.read_parquet(S.SCAN / "gcs" / "static_mask.parquet")["cell"].astype("int64"))
    raw = pd.concat([pd.read_csv(f).rename(columns={"latitude": "lat", "longitude": "lon"})
                     for f in sorted((S.SCAN / "nrt").glob("*.csv"))], ignore_index=True).drop_duplicates()
    kept, _ = ingest_fires.clean(raw, mask_ids)
    live = ingest_fires.to_daily(kept)
    live = live[(live["day"] > last) & (live["day"] <= pd.Timestamp(END))]
    fires = pd.concat([hist, live[hist.columns]], ignore_index=True)
    fires.to_parquet(MODEL / "fires_daily.parquet", index=False, compression="zstd")
    S.log(f"fires_daily: {hist['day'].min().date()} -> {fires['day'].max().date()}, +{len(live):,} live cell-days")
    # ENSO: the case's table to 2026-08-30, then today's files for the days after (each series keeps its latency)
    enso = pd.read_parquet(S.WORK / "case" / "enso.parquet")
    newe = II.enso_frame()
    newe = newe[(newe["day"] > enso["day"].max()) & (newe["day"] <= pd.Timestamp(END))]
    enso = pd.concat([enso, newe[enso.columns]], ignore_index=True)
    enso.to_parquet(MODEL / "enso.parquet", index=False)
    S.log(f"enso: -> {enso['day'].max().date()}; last values {newe.tail(1).to_dict(orient='records')}")
    # SPI: the case's table to 2026-07, plus Aug and Sep 2026 from CHIRPS v3 monthly (refitted on the full history;
    # only the new months are taken, so every earlier value stays as the case built it)
    II._gdal_env()
    land = set(pd.read_parquet(MODEL / "cell_static.parquet").query("is_land")["cell"])
    monthly = pd.read_parquet(S.DATA / "chirps_monthly.parquet")
    monthly = monthly[monthly["cell"].isin(land)]
    add = [g[g["cell"].isin(land)] for g in (II.chirps_month(2026, m) for m in (8, 9))]
    monthly = pd.concat([monthly] + add, ignore_index=True)
    II.SPI_OUT = MODEL / "spi_refit_tmp.parquet"
    spi_new = II.spi_from_monthly(monthly)
    spi_new = spi_new[spi_new["month"] >= pd.Timestamp("2026-08-01")]
    spi = pd.read_parquet(S.WORK / "case" / "spi.parquet")
    spi = pd.concat([spi, spi_new[spi.columns]], ignore_index=True)
    spi.to_parquet(MODEL / "spi.parquet", index=False, compression="zstd")
    (MODEL / "spi_refit_tmp.parquet").unlink(missing_ok=True)
    S.log(f"spi: -> {spi['month'].max().date()} (October 2026 has no monthly CHIRPS yet: NaN, as live)")


# ── the panel ─────────────────────────────────────────────────────────────────────────────────────────────
def panel(years) -> None:
    import duckdb
    import numpy as np
    import pandas as pd
    import features
    features.PANEL_DIR = MODEL / "panel"
    features.PANEL_DIR.mkdir(parents=True, exist_ok=True)
    for y in years:
        dest = features.PANEL_DIR / f"{y}.parquet"
        if dest.exists():
            continue
        t0 = time.time()
        ydir = MODEL / "ywin" / str(y)
        shutil.rmtree(ydir, ignore_errors=True)
        (ydir / "era5_parts").mkdir(parents=True)
        for yy in (y - 1, y, y + 1):
            for kind in ("sl", "tp"):
                src = MODEL / "era5_parts" / f"{kind}_{yy}.parquet"
                if src.exists():
                    (ydir / "era5_parts" / src.name).symlink_to(src)
        for f in ("cell_static.parquet", "fires_daily.parquet", "enso.parquet", "spi.parquet"):
            (ydir / f).symlink_to(MODEL / f)
        config.DATA_DIR = ydir
        con = duckdb.connect()
        con.execute("PRAGMA threads=2")
        con.execute("PRAGMA memory_limit='1200MB'")
        (MODEL / "duckdb_tmp").mkdir(exist_ok=True)
        con.execute(f"PRAGMA temp_directory='{MODEL / 'duckdb_tmp'}'")
        lc_cols = features.build(con)
        roll = features.ROLL_SQL.replace("TEMP VIEW rolled AS", "TEMP VIEW rolled_all AS").format(
            lag=config.FEATURE_LAG_DAYS, w7=6 + config.FEATURE_LAG_DAYS, w30=29 + config.FEATURE_LAG_DAYS,
            w90=89 + config.FEATURE_LAG_DAYS, w365=364 + config.FEATURE_LAG_DAYS)
        con.execute(roll)
        con.execute(f"CREATE OR REPLACE TEMP VIEW rolled AS SELECT * FROM rolled_all WHERE year(day) = {y}")
        if y in (2019, 2026):
            features.assert_no_leakage(con)
        features.write_parts(con, lc_cols)
        con.close()
        config.DATA_DIR = MODEL
        shutil.rmtree(ydir, ignore_errors=True)
        if y == 2026:
            # a label whose target day lies after the panel's last day (the last ERA5 day, or the record's) is
            # unknown, not 'no fire'
            d = pd.read_parquet(dest)
            last = min(pd.Timestamp(d["day"].max()), pd.Timestamp(END))
            for L in config.LEAD_DAYS:
                d[f"y{L}"] = d[f"y{L}"].astype("float32")
                d.loc[d["day"] > last - pd.Timedelta(days=L), f"y{L}"] = np.nan
            d.to_parquet(dest, index=False, compression="zstd")
            S.log(f"panel 2026 ends {d['day'].max().date()}; labels unknown after {(last - pd.Timedelta(days=1)).date()}")
        S.log(f"panel {y}: {time.time() - t0:.0f}s")


# ── leave one season out ──────────────────────────────────────────────────────────────────────────────────
def loso(test_year: int) -> None:
    import risk
    risk.PANEL_DIR = MODEL / "panel"
    risk.LGB_PARAMS["num_threads"] = 2
    out_dir = MODEL / "loso"
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / f"{test_year}.parquet"
    if dest.exists():
        return
    pool = [y for y in S.YEARS if y not in config.ANCHOR_YEARS]
    tr = [y for y in pool if y != test_year]
    calib = tr[-1]
    tr = tr[:-1]
    t0 = time.time()
    res, booster, cols, iso = risk.fit_fold(tr, calib, test_year, LEAD, "forecast")
    cells = set(S.study_cells()["cell"])
    res = res[res["cell"].isin(cells)]
    res[["cell", "day", "y", "p", "p_persist"]].to_parquet(dest, index=False)
    meta = {"test": test_year, "train": tr, "calibration": calib, "features": cols, "n": int(len(res)),
            "seconds": round(time.time() - t0)}
    (out_dir / f"{test_year}.json").write_text(json.dumps(meta, indent=1))
    S.log(f"loso {test_year}: train {tr} calib {calib}; {len(res):,} study cell-days; {meta['seconds']}s")


# ── C-1 ───────────────────────────────────────────────────────────────────────────────────────────────────
def noaa20_cell_days():
    import pandas as pd
    sys.path.insert(0, str(S.PIPE))
    import ingest_fires
    d = S.SHARED / "firms_noaa20"
    cells = set(S.study_cells()["cell"])
    mask_ids = set(pd.read_parquet(S.SCAN / "gcs" / "static_mask.parquet")["cell"].astype("int64"))
    frames, info = [], {}
    for f in sorted(d.glob("*.csv")):
        if f.stat().st_size < 50:
            continue
        raw = pd.read_csv(f, low_memory=False).rename(columns={"latitude": "lat", "longitude": "lon"})
        if raw.empty:
            continue
        raw["acq_date"] = pd.to_datetime(raw["acq_date"])
        if f.name.startswith("viirs-jpss1_"):
            raw = raw[(raw["acq_date"].dt.year >= 2020) & (raw["acq_date"].dt.year <= 2025)]
        else:
            raw = raw[(raw["acq_date"] >= "2026-01-01") & (raw["acq_date"] <= END)]
        kept, removed = ingest_fires.clean(raw, mask_ids)
        daily = ingest_fires.to_daily(kept)
        frames.append(daily[daily["cell"].isin(cells)][["cell", "day", "n_fire"]])
        k = "bulk viirs-jpss1" if f.name.startswith("viirs-jpss1_") else f.name.rsplit("_", 2)[0]
        info[k] = info.get(k, 0) + len(raw)
    rec = pd.concat(frames, ignore_index=True).groupby(["cell", "day"], as_index=False)["n_fire"].sum()
    return rec, info


def wauc_prep(p):
    import numpy as np
    u, inv = np.unique(p, return_inverse=True)
    return len(u), inv


def wauc(nu, inv, y, w):
    """Weighted ROC AUC with ties counted half (as sklearn's roc_auc_score), O(n) given the sorted ranks."""
    import numpy as np
    wp = np.bincount(inv, weights=w * y, minlength=nu)
    wn = np.bincount(inv, weights=w * (1 - y), minlength=nu)
    below = np.cumsum(wn) - wn
    return float(np.sum(wp * (below + 0.5 * wn)) / (wp.sum() * wn.sum()))


def c1() -> None:
    import numpy as np
    import pandas as pd
    from sklearn.metrics import roc_auc_score
    years = list(range(2020, 2027))
    parts = []
    for y in years:
        f = MODEL / "loso" / f"{y}.parquet"
        if not f.exists():
            raise SystemExit(f"missing {f}")
        parts.append(pd.read_parquet(f))
    d = pd.concat(parts, ignore_index=True)
    d["day"] = pd.to_datetime(d["day"]).astype("datetime64[ns]")
    d = d[d["day"] <= pd.Timestamp(END) - pd.Timedelta(days=1)]
    n20, info = noaa20_cell_days()
    n20["day"] = pd.to_datetime(n20["day"]).astype("datetime64[ns]") - pd.Timedelta(days=1)   # label day t+1
    d = d.merge(n20.rename(columns={"n_fire": "n20_next"}), on=["cell", "day"], how="left")
    d["y_n20"] = (d["n20_next"].fillna(0) > 0).astype("int8")
    d["y_snpp"] = d["y"].astype("int8")
    cells = S.study_cells().set_index("cell")
    d["sblock"] = d["cell"].map(cells["sblock"]).astype(np.int64)
    d["year"] = d["day"].dt.year
    d["wk"] = ((d["day"] - pd.to_datetime(d["year"].astype(str) + "-01-01")).dt.days // S.BLOCK_DAYS)
    a_s = roc_auc_score(d["y_snpp"], d["p"])
    a_n = roc_auc_score(d["y_n20"], d["p"])
    per_year = []
    for y, g in d.groupby("year"):
        per_year.append({"year": int(y), "n": int(len(g)), "pos_snpp": int(g["y_snpp"].sum()),
                         "pos_noaa20": int(g["y_n20"].sum()), "auc_snpp": roc_auc_score(g["y_snpp"], g["p"]),
                         "auc_noaa20": roc_auc_score(g["y_n20"], g["p"])})
    nu, inv = wauc_prep(d["p"].to_numpy())
    ys, yn = d["y_snpp"].to_numpy(float), d["y_n20"].to_numpy(float)
    chk = (wauc(nu, inv, ys, np.ones(len(d))), wauc(nu, inv, yn, np.ones(len(d))))
    assert abs(chk[0] - a_s) < 1e-9 and abs(chk[1] - a_n) < 1e-9, (chk, a_s, a_n)
    blk = (d["year"].astype(np.int64) * 10_000_000 + d["sblock"] * 100 + d["wk"]).to_numpy()
    bid, binv = np.unique(blk, return_inverse=True)
    byr = np.zeros(len(bid), dtype=np.int64)
    byr[binv] = d["year"].to_numpy()          # a block's year from its rows (spatial ids south of 0 are negative)
    groups = [np.flatnonzero(byr == y) for y in years]
    rng = np.random.default_rng(S.SEED)
    diffs = []
    for i in range(S.N_BOOT):
        mult = np.zeros(len(bid))
        for g in groups:
            np.add.at(mult, rng.choice(g, size=len(g), replace=True), 1.0)
        w = mult[binv]
        diffs.append(wauc(nu, inv, yn, w) - wauc(nu, inv, ys, w))
    ci = [float(np.quantile(diffs, 0.025)), float(np.quantile(diffs, 0.975))]
    diff = a_n - a_s
    agree = float(((d["y_snpp"] == 1) & (d["y_n20"] == 1)).sum() / max(1, ((d["y_snpp"] == 1) | (d["y_n20"] == 1)).sum()))
    meta = [json.loads((MODEL / "loso" / f"{y}.json").read_text()) for y in years]
    S.write_check(
        "C-1", "pass" if abs(diff) <= 0.01 else "fail",
        {"auc_noaa20_targets": a_n, "auc_snpp_targets": a_s, "difference": diff}, ci,
        "Differs by 0.01 or less",
        [{"dataset": "NASA FIRMS VIIRS NOAA-20 375 m active fires", "version": "bulk viirs-jpss1 2020-2025 "
                                                                            "(standard processing); API "
                                                                            "VIIRS_NOAA20_SP 2026-01-01..06-30, "
                                                                            "VIIRS_NOAA20_NRT from 2026-07-01",
          "dates": f"2020-01-01 to {END}", "url": "https://firms.modaps.eosdis.nasa.gov/"},
         {"dataset": "NASA FIRMS VIIRS S-NPP 375 m (the case's record + NRT feed)", "version": "SP to 2026-04-27, "
                                                                                           "NRT after",
          "dates": f"2020-01-01 to {END}", "url": "https://firms.modaps.eosdis.nasa.gov/"},
         {"dataset": "the case's next-day risk model refitted leave-one-season-out (pipeline/season_model.py)",
          "version": "risk.py LightGBM, forecast path, lead 1; panel rebuilt by features.py for 2012-2026",
          "dates": "folds 2020-2026", "url": "pipeline/season_model.py"},
         {"dataset": "ERA5 single levels (CDS) via the case's archived ERA5 parts (extended only if extend-era5 ran)",
          "version": "reanalysis-era5-single-levels", "dates": "2011 to the last ERA5 day in the 2026 panel",
          "url": "https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels"}],
        [
            "Same predictions, two targets: each study cell-day's leave-one-season-out next-day probability is "
            "scored against S-NPP's next-day detection (the case's label) and against NOAA-20's (the same cleaning: "
            "ingest_fires.clean with the case's static mask, which is built from S-NPP; type 0 where the field "
            "exists). The model's own fire-history features stay S-NPP; switching those too would need a NOAA-20 "
            "panel and refits, which this gate does not ask for.",
            "Cell-days: the 1,539 study cells, 2020-01-01 to 2026-10-15 (labels need the next day).",
            "Folds: " + "; ".join(f"{m['test']}: train {m['train']}, calibrated on {m['calibration']}" for m in meta),
            f"Interval: paired space-time block bootstrap of the difference, {S.N_BOOT} resamples, seed {S.SEED}; "
            "blocks 2 x 2 deg x 7 days resampled within each year; weighted AUC with ties counted half.",
            f"Agreement of the two label sets (both positive / either positive): {agree:.3f}. NOAA-20 rows read: "
            f"{info}.",
            "Properties of the case's model kept as built (not changed here): ONI enters from the first month of "
            "its 3-month season and SPI by the day's own calendar month, so both carry some information from after "
            "the issue day; the same holds in every season.",
        ],
        per_year=per_year)


def export() -> None:
    sh_dir = S.SHARED / "risk_loso_025"
    sh_dir.mkdir(parents=True, exist_ok=True)
    for f in sorted((MODEL / "loso").glob("*")):
        shutil.copy2(f, sh_dir / f.name)
    (sh_dir / "README.txt").write_text(
        "The case's next-day fire-risk model (pipeline/risk.py, LightGBM, forecast path, lead 1 day), refitted "
        "leave-one-season-out on the 2012-2026 panel rebuilt by pipeline/features.py (season track, "
        "pipeline/season_model.py). <season>.parquet: study cells (1,539), cell, day (issue day t), y (S-NPP "
        "detection on t+1), p (calibrated probability), p_persist. <season>.json: training and calibration "
        "seasons. 2015 and 2019 are never trained on (the case's rule); every season's predictions come from a "
        "model that never saw it.\n")
    (S.SHARED / "risk_loso_025.done").write_text("season track\n")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "prep-era5":
        prep_era5()
    elif cmd == "extend-era5":
        extend_era5()
    elif cmd == "prep-other":
        prep_other()
    elif cmd == "panel":
        panel([int(a) for a in sys.argv[2:]] or S.YEARS)
    elif cmd == "loso":
        for a in sys.argv[2:]:
            loso(int(a))
    elif cmd == "c1":
        c1()
    elif cmd == "export":
        export()
