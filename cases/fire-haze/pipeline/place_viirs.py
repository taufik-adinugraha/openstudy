"""The fire record for the place track: every VIIRS S-NPP 375 m detection from 2012-01-20 to 2026-10-16, cleaned by the
case's own rules, one row per detection (data/place_work/viirs_clean.parquet).

    python3 -I pipeline/place_viirs.py

Inputs:
- data/raw/shared/viirs_snpp_raw/: the raw FIRMS files the case downloaded (per-country bulk CSVs 2012-2024 and the
  area-API windows 2025-01-01 to 2026-08-30), restored from the backup bucket;
- data/season-2026-scan/nrt/: the live near-real-time feed, 2026-08-31 to 2026-10-16;
- data/season-2026-scan/gcs/static_mask.parquet: the case's static mask.
Each file goes through ingest_fires.normalise (clip to the case box) and, after the same de-duplication as
ingest_fires.main, ingest_fires.clean (low confidence, FIRMS types 1-3 where present, and the static mask removed).
The live feed starts on the day after the case's record ends (2026-08-30). As a check, the yearly counts to
2026-08-30 are compared with the case's own cleaned record (data/raw/shared/viirs_snpp/fires.parquet).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))   # run with python3 -I: the pipeline folder is ours
import place_common as pc  # noqa: E402
import ingest_fires  # noqa: E402

RAWV = pc.SHARED / "viirs_snpp_raw"
OUT = pc.WORK / "viirs_clean.parquet"


def main() -> None:
    pc.WORK.mkdir(parents=True, exist_ok=True)
    frames = []
    for p in sorted((RAWV / "firms_bulk").glob("*.csv")):
        frames.append(ingest_fires.normalise(pd.read_csv(p, low_memory=False), "VIIRS_SNPP", "SP_BULK"))
    for p in sorted((RAWV / "firms_windows").glob("*.parquet")):
        raw = pd.read_parquet(p)
        if raw.empty:
            continue
        frames.append(ingest_fires.normalise(raw, "VIIRS_SNPP", "SP_API" if "_SP_" in p.name else "NRT_API"))
    hist = pd.concat(frames, ignore_index=True)
    hist = hist.drop_duplicates(subset=["lat", "lon", "acq_date", "acq_time"])
    last_hist = pd.to_datetime(hist["acq_date"]).max()
    pc.log(f"case files: {len(hist):,} rows to {last_hist.date()}")

    live = pd.concat([pd.read_csv(f) for f in sorted((pc.SCAN / "nrt").glob("*.csv"))], ignore_index=True)
    live = ingest_fires.normalise(live, "VIIRS_SNPP", "NRT_LIVE")
    d = pd.to_datetime(live["acq_date"])
    live = live[(d > last_hist) & (d <= pc.LIVE_END)].drop_duplicates(subset=["lat", "lon", "acq_date", "acq_time"])
    pc.log(f"live feed: {len(live):,} rows {pd.to_datetime(live['acq_date']).min().date()} to "
           f"{pd.to_datetime(live['acq_date']).max().date()}")

    allrows = pd.concat([hist, live], ignore_index=True)
    mask_ids = set(pd.read_parquet(pc.SCAN / "gcs" / "static_mask.parquet")["cell"].astype("int64").tolist())
    kept, removed = ingest_fires.clean(allrows, mask_ids)
    pc.log(f"cleaned: kept {len(kept):,} of {len(allrows):,}; removed {removed['removed_reason'].value_counts().to_dict()}")

    k = pd.DataFrame({
        "lat": kept["lat"].astype("float64").to_numpy(), "lon": kept["lon"].astype("float64").to_numpy(),
        "acq_date": pd.to_datetime(kept["acq_date"]).to_numpy(),
        "acq_time": pd.to_numeric(kept["acq_time"], errors="coerce").fillna(0).astype("int16").to_numpy(),
        "daynight": kept["daynight"].astype(str).to_numpy(), "frp": kept["frp"].astype("float32").to_numpy(),
        "product": kept["product"].astype(str).to_numpy()})
    hh, mm = k["acq_time"] // 100, k["acq_time"] % 100
    k["t"] = k["acq_date"] + pd.to_timedelta(hh * 60 + mm, unit="min")
    k["year"] = k["acq_date"].dt.year.astype("int16")
    k["in_study"] = pc.in_study(k["lat"].to_numpy(), k["lon"].to_numpy())
    k = k.sort_values("t").reset_index(drop=True)
    k.to_parquet(OUT, index=False, compression="zstd")

    # agreement with the case's own cleaned record over the years it covers
    ref = pd.read_parquet(pc.SHARED / "viirs_snpp" / "fires.parquet", columns=["lat", "lon", "acq_date"])
    w, s, e, n = pc.AOI
    ref = ref[ref["lon"].between(w, e) & ref["lat"].between(s, n)]
    a = k[k["acq_date"] <= last_hist].groupby("year").size()
    b = ref.groupby(pd.to_datetime(ref["acq_date"]).dt.year).size()
    cmp = pd.DataFrame({"place": a, "case_fires_parquet": b}).fillna(0).astype(int)
    cmp["diff"] = cmp["place"] - cmp["case_fires_parquet"]
    audit = {"rows_raw": int(len(allrows)), "rows_kept": int(len(k)),
             "removed": {str(x): int(v) for x, v in removed["removed_reason"].value_counts().items()},
             "case_record_end": str(last_hist.date()), "live_rows_kept": int((k["product"] == "NRT_LIVE").sum()),
             "in_study_kept": int(k["in_study"].sum()),
             "by_year": {int(y): int(v) for y, v in k.groupby("year").size().items()},
             "vs_case_fires_parquet": {int(y): r.to_dict() for y, r in cmp.iterrows()}}
    (pc.WORK / "viirs_clean_audit.json").write_text(json.dumps(audit, indent=1))
    pc.log("vs case record:\n" + cmp.to_string())
    pc.log(f"-> {OUT} ({len(k):,} rows; {int(k['in_study'].sum()):,} in the study area)")


if __name__ == "__main__":
    main()
