"""Nyepi from space (spec/revamp-2026-10.md: D-R8 with amendment A9; check C-R7). Run on the research VM after
revamp_fetch.py (nyepi, bm).

The nights are the cut-outs revamp_fetch.py made from Black Marble's daily product (DNB_BRDF-Corrected_NTL, never the
gap-filled layer). A pixel is clear when the cloud mask says confident or probably clear (bits 6–7 are 00 or 01) and
no cirrus is flagged (bit 9 is 0); the quality flag is counted, not used as a filter. Lit pixels are those whose 2025
annual radiance (NOAA-20, VJ146A4) is 5 nW/cm²/sr or more.

Writes data/revamp/nyepi_pairs.parquet (one row per pair and area), nyepi_nights.npz (Bali's radiance on the best
year's Nyepi night and reference night, for the page and the film) and checks_nyepi.json.

    uv run --no-project --python 3.12 --with numpy --with pandas --with pyarrow --with rasterio --with geopandas \\
        python pipeline/revamp_nyepi.py
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import config
import revamp_dark as dark

REV = config.DATA_DIR / "revamp"
LIT_NW = 5.0
MIN_CLEAR = 0.5
PASS = {"bali_max": 0.20, "control_lo": 0.5, "control_hi": 2.0}
AREAS = {"Bali": {"province": "51"},
         "Lombok": {"codes": ("5201", "5202", "5203", "5208", "5271")},
         "East Java coast": {"codes": ("3510", "3512")}}


def clear(qf: np.ndarray) -> np.ndarray:
    conf = (qf >> 6) & 0b11
    return (conf <= 1) & (((qf >> 9) & 1) == 0)


def main() -> int:
    import rasterio
    from rasterio.transform import from_origin
    from rasterio.windows import from_bounds
    meta = json.loads((REV / "nyepi" / "meta.json").read_text())
    r0, r1 = meta["rows"]
    c0, c1 = meta["cols"]
    res = 10.0 / 2400
    west, north = 110.0 + c0 * res, 0.0 - r0 * res                   # the cut-outs' corner on tile h29v09
    shape = (r1 - r0, c1 - c0)
    tf = from_origin(west, north, res, res)

    reg, codes = dark.regency_raster(shape, tf)
    code_of = np.array([""] + codes)[reg]
    masks = {}
    for name, a in AREAS.items():
        masks[name] = (np.char.startswith(code_of, a["province"]) if "province" in a else np.isin(code_of, a["codes"]))
    with rasterio.open(REV / "bm_VJ146A4_2025_radiance.tif") as src:
        win = from_bounds(west, north - shape[0] * res, west + shape[1] * res, north, src.transform)
        annual = src.read(1, window=win.round_offsets().round_lengths())
    assert annual.shape == shape, annual.shape
    lit = {k: m & (np.nan_to_num(annual) >= LIT_NW) for k, m in masks.items()}

    def night(product, day):
        p = REV / "nyepi" / f"{product}_{day}.npz"
        if not p.exists():
            return None
        z = np.load(p)
        at = json.loads(str(z["attrs"]))                                # the file's own fill value and scale
        a = at["DNB_BRDF-Corrected_NTL"]
        raw = z["DNB_BRDF-Corrected_NTL"].astype("float64")
        qf = z["QF_Cloud_Mask"].astype(np.int64)
        ok = (raw != a.get("_FillValue")) & np.isfinite(raw) & (qf != at["QF_Cloud_Mask"].get("_FillValue")) & clear(qf)
        ntl = raw * a.get("scale_factor", 1.0) + a.get("add_offset", 0.0)
        ok &= ntl >= 0
        return {"ntl": np.where(ok, ntl, 0.0), "ok": ok, "mqf": z["Mandatory_Quality_Flag"], "file": str(z["source_file"])}

    rows = []
    best = None
    for year, md in sorted((int(y), d) for y, d in meta["nyepi"].items()):
        d0 = pd.Timestamp(md)
        for product in ("VNP46A2", "VJ146A2", "VJ246A2"):
            ny = night(product, d0.date().isoformat())
            if ny is None:
                continue
            for off in (-7, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7):
                ref = night(product, (d0 + pd.Timedelta(days=off)).date().isoformat())
                if ref is None:
                    continue
                both = ny["ok"] & ref["ok"]
                for area, lm in lit.items():
                    sel = lm & both
                    n_lit, n_sel = int(lm.sum()), int(sel.sum())
                    s_ref = float(ref["ntl"][sel].sum())
                    rows.append({"year": year, "nyepi": d0.date().isoformat(), "product": product, "offset": off,
                                 "area": area, "lit_pixels": n_lit, "clear_both": n_sel,
                                 "share_clear": n_sel / n_lit if n_lit else 0.0,
                                 "ratio": float(ny["ntl"][sel].sum()) / s_ref if s_ref > 0 else np.nan,
                                 "nyepi_quality_flags": json.dumps({int(k): int(v) for k, v in
                                                                    zip(*np.unique(ny["mqf"][sel], return_counts=True))})})
                bali = rows[-len(lit)] if rows and rows[-len(lit)]["area"] == "Bali" else None
                if bali and bali["share_clear"] >= MIN_CLEAR and (best is None or bali["share_clear"] > best[0]):
                    best = (bali["share_clear"], year, product, off, ny["ntl"], ref["ntl"], both)
    df = pd.DataFrame(rows)
    df.to_parquet(REV / "nyepi_pairs.parquet", index=False)

    years = {}
    for year, g in df.groupby("year"):
        counted = g[(g["area"] == "Bali") & (g["share_clear"] >= MIN_CLEAR)]
        if counted.empty:
            years[int(year)] = {"usable": False, "best_bali_clear_share": float(g[g["area"] == "Bali"]["share_clear"].max())
                                if (g["area"] == "Bali").any() else 0.0}
            continue
        keys = set(zip(counted["product"], counted["offset"]))
        out = {"usable": True, "pairs": len(keys), "bali_ratio": float(counted["ratio"].median()),
               "products": sorted({p for p, _ in keys})}
        for area in ("Lombok", "East Java coast"):
            cg = g[(g["area"] == area) & (g["share_clear"] >= MIN_CLEAR)]
            cg = cg[[k in keys for k in zip(cg["product"], cg["offset"])]]
            out[area] = float(cg["ratio"].median()) if len(cg) else None
        controls_ok = all(out[a] is None or PASS["control_lo"] <= out[a] <= PASS["control_hi"]
                          for a in ("Lombok", "East Java coast"))
        out["passed"] = bool(out["bali_ratio"] <= PASS["bali_max"] and controls_ok)
        years[int(year)] = out
    for y in meta["nyepi"]:
        years.setdefault(int(y), {"usable": False, "pairs": 0})            # no Nyepi file, or no reference night
    years = dict(sorted(years.items()))
    usable = [y for y, v in years.items() if v["usable"]]
    check = {"usable_years": usable, "passed": bool(usable) and all(years[y]["passed"] for y in usable),
             "pass_marks": PASS, "years": years}
    if best:
        _, year, product, off, n_ntl, r_ntl, both = best
        np.savez_compressed(REV / "nyepi_nights.npz", nyepi=n_ntl.astype("float32"), reference=r_ntl.astype("float32"),
                            clear_both=both, bali=masks["Bali"], lombok=masks["Lombok"], east_java=masks["East Java coast"],
                            transform=np.array(tf)[:6], year=year, product=product, offset=off)
        check["picture"] = {"year": year, "product": product, "reference_offset_days": off}
    (REV / "checks_nyepi.json").write_text(json.dumps(check, indent=1))
    print(json.dumps(check, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
