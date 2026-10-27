"""Season track: one dryness table on the study cells (CEMS fire historical v1: Drought Code and FFMC).

    python season_build_dc.py

Inputs:
  data/season/case/fwi_parts/<year>.parquet   the case's archived CEMS set, 2012-2026 (restored from the bucket;
                                              reanalysis, consolidated, system 4_1, 0.25 deg; 2026 ends 2026-08-28)
  data/season/hist/hist_dcffmc_2026_intermediate.parquet   EWDS intermediate stream, 1 Jun-latest 2026
  data/season/hist/hist_dc_*_augoct.parquet   consolidated DC, Aug-Oct 1981-2011
Rule (written into every check's notes): days to the last day of the case's archived 2026 part (it ends 30 June
2026) come from the case's consolidated parts, later days from the intermediate stream (EWDS's consolidated 2026 stops
at July), so the whole 2026 season (July-October) is one product. The overlap (June 2026) is compared and reported.
Outputs:
  data/season/dc_ffmc_study.parquet     cell, day, dc, ffmc, source   (2012-01-01 .. latest)
  data/season/dc_1981_2011_augoct.parquet  cell, day, dc
  data/season/dc_seam_2026.json         the consolidated-vs-intermediate comparison
  data/raw/shared/cems_dc_ffmc/         a copy of dc_ffmc_study.parquet for the other tracks (+ .done marker)
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import season_common as S  # noqa: E402

SEAM = "2026-08-01"


def main() -> None:
    import numpy as np
    import pandas as pd
    cells = set(S.study_cells()["cell"])
    parts = sorted((S.WORK / "case" / "fwi_parts").glob("*.parquet"))
    assert len(parts) == 15, [p.name for p in parts]
    frames = []
    for p in parts:
        import pyarrow.parquet as pq
        names = pq.read_schema(p).names        # the archived parts keep the GRIB short names (drtcode, ffmcode)
        dcn = "dc" if "dc" in names else "drtcode"
        ffn = "ffmc" if "ffmc" in names else "ffmcode"
        d = pd.read_parquet(p, columns=["cell", "day", dcn, ffn]).rename(columns={dcn: "dc", ffn: "ffmc"})
        d = d[d["cell"].isin(cells)]
        d["day"] = pd.to_datetime(d["day"]).astype("datetime64[ns]")
        frames.append(d)
    case = pd.concat(frames, ignore_index=True)
    inter = pd.read_parquet(S.WORK / "hist" / "hist_dcffmc_2026_intermediate.parquet")
    inter["day"] = pd.to_datetime(inter["day"]).astype("datetime64[ns]")
    # the seam comparison, over the days both products have
    j = case.merge(inter, on=["cell", "day"], suffixes=("_case", "_int"))
    seam = {"overlap_days": [str(j["day"].min().date()), str(j["day"].max().date())] if len(j) else None,
            "n_cell_days": int(len(j))}
    for v in ("dc", "ffmc"):
        dd = (j[f"{v}_int"] - j[f"{v}_case"]).abs()
        seam[v] = {"mean_abs_diff": float(dd.mean()), "p99_abs_diff": float(dd.quantile(0.99)),
                   "max_abs_diff": float(dd.max()), "mean_case": float(j[f"{v}_case"].mean()),
                   "mean_intermediate": float(j[f"{v}_int"].mean())}
        by = j.assign(m=j["day"].dt.month).groupby("m").apply(
            lambda g: float((g[f"{v}_int"] - g[f"{v}_case"]).abs().mean()), include_groups=False)
        seam[v]["mean_abs_diff_by_month"] = {int(k): float(x) for k, x in by.items()}
    (S.WORK / "dc_seam_2026.json").write_text(json.dumps(seam, indent=1))
    S.log(f"seam: {seam}")
    # the case's 2026 part turned out to end on 30 June 2026 (not 28 August as config.py says), so the seam is the
    # day after its last day; over the overlap the two products are compared above (they agree exactly in June)
    seam_day = case["day"].max() + pd.Timedelta(days=1)
    seam["case_last_day"], seam["seam_day"] = str(case["day"].max().date()), str(seam_day.date())
    (S.WORK / "dc_seam_2026.json").write_text(json.dumps(seam, indent=1))
    out = pd.concat([case[case["day"] < seam_day].assign(source="case_consolidated"),
                     inter[inter["day"] >= seam_day].assign(source="ewds_intermediate")],
                    ignore_index=True).sort_values(["day", "cell"])
    out["source"] = out["source"].astype("category")
    for c in ("dc", "ffmc"):
        out[c] = out[c].astype("float32")
    out.to_parquet(S.DCF, index=False)
    S.log(f"dc_ffmc_study: {len(out):,} rows {out.day.min().date()} -> {out.day.max().date()}; "
          f"dc missing {out.dc.isna().mean():.4f}; cells {out.cell.nunique()}")
    olds = sorted((S.WORK / "hist").glob("hist_dc_*_augoct.parquet"))
    if len(olds) == 2:
        old = pd.concat([pd.read_parquet(p) for p in olds], ignore_index=True)
        old.to_parquet(S.WORK / "dc_1981_2011_augoct.parquet", index=False)
        S.log(f"dc 1981-2011 Aug-Oct: {len(old):,} rows, years {old.day.dt.year.min()}-{old.day.dt.year.max()}")
    else:
        S.log(f"dc 1981-2011 Aug-Oct: {len(olds)} of 2 parts so far; rerun when both are in")
    # a copy for the other fire-haze tracks
    sh = S.SHARED / "cems_dc_ffmc"
    sh.mkdir(parents=True, exist_ok=True)
    shutil.copy2(S.DCF, sh / "dc_ffmc_study.parquet")
    (sh / "README.txt").write_text(
        "CEMS fire historical v1 (EWDS cems-fire-historical-v1, reanalysis, system 4_1, 0.25 deg; CC BY 4.0), "
        "Drought Code (dc) and Fine Fuel Moisture Code (ffmc) on the 1,539 study cells (case cell keys).\n"
        f"Days before {seam['seam_day']}: the case's archived consolidated parts; from then: the intermediate stream "
        f"(fetched 22 Oct 2026). Seam comparison: data/season/dc_seam_2026.json. Built by the season track "
        f"(pipeline/season_build_dc.py).\n")
    (S.SHARED / "cems_dc_ffmc.done").write_text("season track; see cems_dc_ffmc/README.txt\n")


if __name__ == "__main__":
    main()
