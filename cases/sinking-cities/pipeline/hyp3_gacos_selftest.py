"""Self-test of hyp3_gacos.correct (decision B6's weather correction) and hyp3_mintpy.keep_loop_files on made-up data
in a temporary folder; no file of the case is read or written. Written 2026-11-24, before any real use.

    python hyp3_gacos_selftest.py

A delay that is a plane in longitude and latitude is resampled exactly by bilinear interpolation, so the corrected
series must equal ts + lambda/(4 pi) (sltd(t) - sltd(t0)) at every pixel centre, to float precision. Also checked:
dates without a map are dropped, a map's zeros become gaps, MintPy's output is kept unchanged beside the corrected
series, and a delay that grows with time (the ground looks as if it moved away) raises the corrected series.
"""

from __future__ import annotations

import json
import math
import tempfile
from pathlib import Path

import h5py
import numpy as np
from osgeo import gdal, osr

import hyp3_gacos
import hyp3_mintpy

gdal.UseExceptions()
EPSG = 32749                                   # UTM 49S, Semarang's zone
X0, Y0, D, L, W = 430000.0, 9230000.0, 80.0, 60, 90
DATES = ["20170103", "20170115", "20170127", "20170208", "20170220", "20170304"]
NO_MAP = {"20170127"}                          # a date without a GACOS map: dropped
LAM = hyp3_gacos.C / hyp3_gacos.S1_FREQ


def plane(t: int, lon, lat):
    """A delay in radians that changes with the date: offset, tilt in longitude and in latitude."""
    return 3.0 + 0.4 * t + (1.5 + 0.2 * t) * (lon - 110.0) + (-2.0 + 0.1 * t) * (lat + 7.0)


def lonlat_of_centres() -> tuple[np.ndarray, np.ndarray]:
    src = osr.SpatialReference()
    src.ImportFromEPSG(EPSG)
    dst = osr.SpatialReference()
    dst.ImportFromEPSG(4326)
    dst.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    src.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    ct = osr.CoordinateTransformation(src, dst)
    xs = X0 + D * (np.arange(W) + 0.5)
    ys = Y0 - D * (np.arange(L) + 0.5)
    X, Y = np.meshgrid(xs, ys)
    pts = np.array(ct.TransformPoints(np.column_stack([X.ravel(), Y.ravel()])))
    return pts[:, 0].reshape(L, W), pts[:, 1].reshape(L, W)


MAP_LON0, MAP_LAT1, MAP_N, HOLE_LON = 110.30, -6.92, 260, 110.40   # the grid spans about 110.365-110.430 E


def write_map(path: Path, t: int, hole: bool = False) -> None:
    """A LiCSAR-like map: EPSG:4326, 0.001 degree, covering the UTM grid with a margin; with a hole of zeros (LiCSAR's
    no-value) west of HOLE_LON."""
    lon0, lat1, n = MAP_LON0, MAP_LAT1, MAP_N
    lon = lon0 + 0.001 * (np.arange(n) + 0.5)
    lat = lat1 - 0.001 * (np.arange(n) + 0.5)
    LON, LAT = np.meshgrid(lon, lat)
    a = plane(t, LON, LAT).astype(np.float32)
    if hole:
        a[:, lon < HOLE_LON] = 0.0
    ds = gdal.GetDriverByName("GTiff").Create(str(path), n, n, 1, gdal.GDT_Float32)
    ds.SetGeoTransform((lon0, 0.001, 0, lat1, 0, -0.001))
    s = osr.SpatialReference()
    s.ImportFromEPSG(4326)
    ds.SetProjection(s.ExportToWkt())
    ds.GetRasterBand(1).WriteArray(a)
    ds = None


def main() -> None:
    rng = np.random.default_rng(20261124)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        work, gac = tmp / "work", tmp / "gacos"
        work.mkdir()
        gac.mkdir()
        ts0 = rng.normal(0, 0.01, (len(DATES), L, W)).astype(np.float32)
        with h5py.File(work / "timeseries.h5", "w") as h:
            h.create_dataset("timeseries", data=ts0)
            h.create_dataset("date", data=np.array([d.encode() for d in DATES]))
            h.create_dataset("bperp", data=np.arange(len(DATES), dtype=np.float32))
            for k, v in {"X_FIRST": X0, "Y_FIRST": Y0, "X_STEP": D, "Y_STEP": -D, "EPSG": EPSG, "WAVELENGTH": LAM,
                         "UTM_ZONE": "49S", "REF_DATE": DATES[0]}.items():
                h.attrs[k] = str(v)
        for t, d in enumerate(DATES):
            if d not in NO_MAP:
                write_map(gac / f"{d}.sltd.geo.tif", t, hole=(d == "20170304"))
        r = hyp3_gacos.correct(work, [tmp / "absent", gac])
        kept = [d for d in DATES if d not in NO_MAP]
        assert r["dates_dropped"] == sorted(NO_MAP) and r["dates_kept"] == len(kept), r
        with h5py.File(work / hyp3_gacos.UNCORRECTED, "r") as h:
            assert np.array_equal(h["timeseries"][()], ts0), "MintPy's output must be kept unchanged"
        lon, lat = lonlat_of_centres()
        with h5py.File(work / "timeseries.h5", "r") as h:
            assert [x.decode() for x in h["date"][()]] == kept
            assert list(h["bperp"][()]) == [float(DATES.index(d)) for d in kept]
            assert h.attrs["GACOS_DATES_DROPPED"] == "20170127"
            out = h["timeseries"][()]
        t0 = DATES.index(kept[0])
        worst = 0.0
        for j, d in enumerate(kept):
            t = DATES.index(d)
            expect = ts0[t].astype(np.float64) + LAM / (4 * math.pi) * (plane(t, lon, lat) - plane(t0, lon, lat))
            got = out[j].astype(np.float64)
            if d == "20170304":                 # the map's zeros (west of HOLE_LON) are gaps, the rest is corrected
                west, east = lon < HOLE_LON - 0.002, lon > HOLE_LON + 0.002
                assert west.any() and east.any()
                assert np.isnan(got[west]).all() and np.isfinite(got[east]).all()
                ok = east
            else:
                ok = np.ones_like(got, bool)
                assert np.isfinite(got).all()
            worst = max(worst, float(np.abs(got[ok] - expect[ok]).max()))
        assert worst < 2e-6, f"largest error {worst} m"
        # sign: a delay that grows by 1 rad everywhere must raise the corrected series by lambda / (4 pi)
        assert abs(LAM / (4 * math.pi) - 0.0044138) < 1e-6
        print(f"correct(): {len(kept)} dates kept, {sorted(NO_MAP)} dropped, largest error {worst:.2e} m")
        # the loop files of an earlier window are kept once, never overwritten
        st = tmp / "stack"
        st.mkdir()
        (st / "loops.json").write_text(json.dumps({"end": "2099-12-31", "bad_pairs": 1}))
        (st / "12bad_ifg.txt").write_text("20240101_20240113\n")
        assert hyp3_mintpy.keep_loop_files(st) == ["loops.monitor.json", "12bad_ifg.monitor.txt"]
        (st / "loops.json").write_text(json.dumps({"end": "2099-12-31", "bad_pairs": 2}))
        assert hyp3_mintpy.keep_loop_files(st) == []
        assert json.loads((st / "loops.monitor.json").read_text())["bad_pairs"] == 1
        print("keep_loop_files(): the monitor's loops.json and 12bad_ifg.txt kept once")
    print("hyp3_gacos self-test passed")


if __name__ == "__main__":
    main()
