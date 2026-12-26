"""Live proof on the research VM (network and the Earthdata token): on real days the day readers give exactly what
the per-site readers gave. Skipped unless HH_LIVE=1. On the VM:

    cd ~/demo-lab/cases/haze-health/pipeline
    HH_LIVE=1 ~/venvs/haze-health/bin/python -m pytest -q -p no:cacheprovider -s tests/test_vm_readers_live.py

Each day prints what it compared and the edge cases it holds. The days were picked for those cases: VIIRS's from CMR's
granule footprints (a granule boundary within 25 km of a receptor), TROPOMI's from a scan of the orbits' windows (a
swath edge across a site's 50 km disc)."""
import math
import os
import shutil
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np
import pytest

import hh_common as c
import hh_vm as vm
import hh_vm_sources as src
from test_vm_day_readers import _old_pull_day, same_bits

pytestmark = pytest.mark.skipif(os.environ.get("HH_LIVE") != "1", reason="live check: on the VM with HH_LIVE=1")

VIIRS_DAYS = (date(2019, 9, 3), date(2019, 9, 9), date(2023, 10, 5), date(2026, 9, 15))
TROPOMI_DAYS = (date(2019, 9, 3), date(2023, 9, 15), date(2026, 9, 1))


def _viirs_edges(keep: Path, rec: dict) -> list[str]:
    """Per site and granule: the nearest pixel, the nearest pixel of the granule's rim, pixels within 25 km, valid."""
    import netCDF4
    from hh_measures import haversine_km
    out = []
    for s, r in rec.items():
        lon, lat = c.RECEPTORS[s]
        for g in r["granules"]:
            with netCDF4.Dataset(keep / g["name"]) as nc:
                la, lo = nc["Latitude"][:].filled(np.nan), nc["Longitude"][:].filled(np.nan)
                aod = np.ma.masked_invalid(nc[src.VIIRS_AOD][:])
            d = haversine_km(lat, lon, la, lo)
            rim = np.concatenate([d[0], d[-1], d[:, 0], d[:, -1]])
            near = d <= 25.0
            out.append(f"{s} {g['name'][20:32]}: nearest pixel {np.nanmin(d):.1f} km, rim {np.nanmin(rim):.1f} km, "
                       f"{int(near.sum())} pixels within 25 km, {int(np.ma.count(aod[near]))} valid")
    return out


def test_viirs_day_reader_live(tmp_path, monkeypatch):
    keep, real, calls = tmp_path / "keep", c.download, []

    def download(url, dest, **kw):                     # the real download; a copy is kept for the edge report
        calls.append(url)
        out = real(url, dest, **kw)
        keep.mkdir(exist_ok=True)
        if not (keep / dest.name).exists():
            shutil.copy(dest, keep / dest.name)
        return out

    monkeypatch.setattr(c, "download", download)
    for day in VIIRS_DAYS:
        work = tmp_path / f"work_{day}"
        work.mkdir()
        n0 = len(calls)
        old = {s: src.viirs_site_day(day, xy, work) for s, xy in c.RECEPTORS.items()}
        n1 = len(calls)
        new = src.viirs_day(day, c.RECEPTORS, work)
        n2 = len(calls)
        assert new == old, day
        shared = Counter(g["name"] for r in old.values() for g in r["granules"])
        print(f"\nVIIRS {day}: identical for {len(old)} sites; downloads {n1 - n0} (per site) -> {n2 - n1} (once each); "
              f"granules shared by 2+ sites {sum(v > 1 for v in shared.values())}")
        for s, r in old.items():
            print(f"  {s}: overpass {r['overpass']}, valid {r['valid']}, granules {[g['name'][20:32] for g in r['granules']]}")
        for line in _viirs_edges(keep, old):
            print("   ", line)
        shutil.rmtree(keep, ignore_errors=True)
        assert not list(work.iterdir())


def _tropomi_disc(kc: str, sites: dict) -> dict:
    """Per site: the share of the 50 km disc with CO data in this orbit (between 0 and 1: a swath edge or gap)."""
    import rasterio
    from rasterio.windows import from_bounds
    from hh_measures import haversine_km
    out = {}
    r = c.Q63["radius_km"]
    with rasterio.open(f"/vsicurl/{src.MEEO}/{kc}") as co:
        for s, (lon, lat) in sites.items():
            dlat, dlon = r / 111.0, r / (111.0 * max(0.2, math.cos(math.radians(lat))))
            w = from_bounds(lon - dlon, lat - dlat, lon + dlon, lat + dlat, co.transform)
            v = co.read(1, window=w, boundless=True, fill_value=np.nan).astype(float)
            if co.nodata is not None:
                v[v == co.nodata] = np.nan
            t = rasterio.windows.transform(w, co.transform)
            rows, cols = np.mgrid[0:v.shape[0], 0:v.shape[1]]
            xs, ys = rasterio.transform.xy(t, rows.ravel(), cols.ravel(), offset="center")
            disc = (haversine_km(lat, lon, np.asarray(ys), np.asarray(xs)) <= r).reshape(v.shape)
            out[s] = float((np.isfinite(v) & disc).sum() / disc.sum())
    return out


def test_tropomi_day_reader_live():
    sites = {s: c.RECEPTORS[s] for s in vm.TROPOMI_SITES}
    for day in TROPOMI_DAYS:
        stream, orbits = src.tropomi_orbits(day)
        kinds, split = Counter(), []
        for kc, kq in orbits:
            old = {s: src.window_mean(kc, kq, lat, lon, c.Q63["radius_km"]) for s, (lon, lat) in sites.items()}
            new = src.window_means(kc, kq, sites, c.Q63["radius_km"])
            assert list(new) == list(old) and all(same_bits(old[s], new[s]) for s in sites), (day, kc, old, new)
            kinds.update("outside" if v is None else "no valid pixel" if math.isnan(v) else "a value"
                         for v in old.values())
            split += [f"{s} {share:.0%} of the disc has data (orbit {kc.split('/')[-1][20:35]}): old {old[s]!r}, "
                      f"new {new[s]!r}" for s, share in _tropomi_disc(kc, sites).items() if 0.05 < share < 0.95]
        vers_old, day_old = _old_pull_day(day)
        vers_new, vals, _ = vm.tropomi_day(src, day, sites)
        day_new = {s: ({day.isoformat(): v} if v else {}) for s, v in vals.items()}
        assert vers_new == vers_old and list(day_new) == list(day_old)
        for s in day_old:
            assert list(day_new[s]) == list(day_old[s])
            for k, vs in day_old[s].items():
                assert len(day_new[s][k]) == len(vs) and all(map(same_bits, vs, day_new[s][k]))
        means = {s: (float(np.mean(v[day.isoformat()])) if v else None) for s, v in day_old.items()}
        print(f"\nTROPOMI {day} ({stream}, {len(orbits)} orbits): every orbit's result identical bit for bit "
              f"{dict(kinds)}; the pull's day values identical: {means}")
        for line in split:
            print("   swath edge:", line)
