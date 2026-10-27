"""Season track: the two records AN-4b reports separately (never spliced with VIIRS).

MODIS: FIRMS MODIS active fires (Terra + Aqua, 1 km), bulk Collection 6.1 country files 2001-2025 and the API
(MODIS_SP to 31 Jul 2026, MODIS_NRT after) for 2026, cleaned by the case's own rule (ingest_fires.clean: MODIS
confidence < 30 dropped, FIRMS type 1-3 dropped where the field exists, the case's static mask), binned to the case's
cells by ingest_fires.to_daily; outcome = MODIS fire cell-days on the study cells, 1 Aug-15 Oct.
GFED5: burned area (Chen et al. 2023, Zenodo 7668424, CC BY 4.0), monthly 0.25 deg, 'Total'; outcome = burned area
summed over the study area (area-weighted, the grids are offset half a cell), August-October 2001-2020.
Both are compared with the same observed DC as AN-4b (peat-belt mean, 1 Aug-31 Oct).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import season_common as S  # noqa: E402


def modis_cell_days():
    import pandas as pd
    sys.path.insert(0, str(S.PIPE))
    import ingest_fires
    d = S.RAW / "firms_modis"
    cells = set(S.study_cells()["cell"])
    mask_ids = set(pd.read_parquet(S.SCAN / "gcs" / "static_mask.parquet")["cell"].astype("int64"))
    frames, versions = [], {}
    for f in sorted(d.glob("*.csv")):
        if f.stat().st_size < 50:
            continue
        raw = pd.read_csv(f, low_memory=False).rename(columns={"latitude": "lat", "longitude": "lon"})
        if raw.empty:
            continue
        raw["acq_date"] = pd.to_datetime(raw["acq_date"])
        raw = raw[raw["acq_date"].dt.year.between(2001, 2026)]
        if f.name.startswith("modis_"):
            raw = raw[raw["acq_date"].dt.year < 2026]
        else:
            raw = raw[(raw["acq_date"] >= "2026-01-01") & (raw["acq_date"] <= S.SNPP_END)]
        kept, removed = ingest_fires.clean(raw, mask_ids)
        daily = ingest_fires.to_daily(kept)
        daily = daily[daily["cell"].isin(cells)]
        frames.append(daily[["cell", "day", "n_fire"]])
        for v in raw.get("version", pd.Series(dtype=str)).astype(str).unique():
            versions.setdefault(f.name.split("_")[0] if f.name.startswith("modis_") else f.name.split("_2026")[0],
                                set()).add(v)
    rec = pd.concat(frames, ignore_index=True).groupby(["cell", "day"], as_index=False)["n_fire"].sum()
    return rec, {k: sorted(v) for k, v in versions.items()}


def gfed5_augoct():
    """Burned area summed over the study area per year, August-October 2001-2020 (GFED5 'Total').

    GFED5's 0.25 deg cells are offset half a cell from the case's (centres on x.125), so each GFED cell overlaps four
    case cells by a quarter each; it is weighted by the share of those four that are study cells (exact area
    weighting). 2001-2020 only: the record's MODIS-era years (GFED5 before 2001 rests on coarser inputs).
    """
    import zipfile
    import numpy as np
    import pandas as pd
    import xarray as xr
    z = zipfile.ZipFile(next((S.RAW / "gfed5").glob("BA*.zip")))
    study = set(S.study_cells()["cell"])
    tmp = S.RAW / "gfed5" / "month.nc"
    rows, weights = [], None
    for y in range(2001, 2021):
        for m in (8, 9, 10):
            tmp.write_bytes(z.read(f"BA{y}{m:02d}.nc"))
            with xr.open_dataset(tmp) as ds:
                a = ds["Total"].isel(time=0).sel(lat=slice(-9.5, 6.5), lon=slice(94.5, 119.5))
                if weights is None:
                    la, lo = np.meshgrid(a["lat"].values, a["lon"].values, indexing="ij")
                    w = np.zeros(la.shape)
                    for dla in (-0.125, 0.125):
                        for dlo in (-0.125, 0.125):
                            k = (np.rint((la + dla) / 0.25).astype("int64") * 100_000
                                 + np.rint((lo + dlo) / 0.25).astype("int64") + 3600)
                            w += np.isin(k, list(study)) * 0.25
                    weights = w
                v = np.nan_to_num(a.values.astype("float64"))
                units = str(ds["Total"].attrs.get("units", "not stated in the file"))
            rows.append({"year": y, "month": m, "ba": float((v * weights).sum()), "units": units, "var": "Total"})
    tmp.unlink(missing_ok=True)
    return pd.DataFrame(rows)


def series(dc_season) -> dict:
    import numpy as np
    out = {"inputs": []}
    # MODIS
    try:
        rec, versions = modis_cell_days()
        md = rec["day"].dt.strftime("%m-%d")
        s = rec[(md >= "08-01") & (md <= "10-15") & (rec["n_fire"] > 0)]
        cd = s.groupby(s["day"].dt.year).size().reindex(range(2001, 2027), fill_value=0)
        yrs = list(range(2001, 2027))
        dv = dc_season.reindex(yrs).to_numpy(float)
        ov = cd.to_numpy(float)
        ci, _ = S.boot_spearman_ci(dv, ov)
        out["modis"] = {"spearman_rho": S.spearman(dv, ov), "ci": ci, "n_seasons": int(np.isfinite(dv).sum()),
                        "per_season": [{"season": y, "modis_fire_cell_days": int(ov[i]), "dc": float(dv[i])}
                                       for i, y in enumerate(yrs)],
                        "versions_by_file_family": versions,
                        "note": "MODIS Terra+Aqua; bulk files are Collection 6.1; 2026 from the API (MODIS_SP to "
                                "31 Jul, MODIS_NRT after); case filters (confidence >= 30, type 0 where present, "
                                "static mask); 1 Aug-15 Oct fire cell-days on the study cells. Terra's orbit drift "
                                "after 2022 changes its overpass time; stated, not corrected."}
        out["inputs"].append({"dataset": "NASA FIRMS MODIS active fires (MCD14 via FIRMS)",
                              "version": "Collection 6.1 bulk 2001-2025; MODIS_SP/MODIS_NRT API 2026",
                              "dates": "2001-01-01 to 2026-10-16",
                              "url": "https://firms.modaps.eosdis.nasa.gov/data/country/modis/"})
    except Exception as exc:                                   # noqa: BLE001
        out["modis"] = {"error": f"{type(exc).__name__}: {exc}"}
    # GFED5
    try:
        g = gfed5_augoct()
        gy = g.groupby("year")["ba"].sum()
        yrs = sorted(gy.index)
        dv = dc_season.reindex(yrs).to_numpy(float)
        ov = gy.reindex(yrs).to_numpy(float)
        ci, _ = S.boot_spearman_ci(dv, ov)
        out["gfed5"] = {"spearman_rho": S.spearman(dv, ov), "ci": ci, "n_seasons": len(yrs),
                        "years": [int(yrs[0]), int(yrs[-1])], "units": sorted(set(g["units"])),
                        "variable": sorted(set(g["var"])),
                        "per_season": [{"season": int(y), "gfed5_ba_augoct": float(ov[i]), "dc": float(dv[i])}
                                       for i, y in enumerate(yrs)]}
        out["inputs"].append({"dataset": "GFED5 burned area (Chen et al. 2023)", "version": "Zenodo 7668424",
                              "dates": f"{yrs[0]}-{yrs[-1]} Aug-Oct",
                              "url": "https://zenodo.org/records/7668424", "licence": "CC BY 4.0"})
    except Exception as exc:                                   # noqa: BLE001
        out["gfed5"] = {"error": f"{type(exc).__name__}: {exc}"}
    return out
