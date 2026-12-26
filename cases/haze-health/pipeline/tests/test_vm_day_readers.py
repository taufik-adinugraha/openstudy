"""The day readers against the per-site readers they replace, on made-up files (no network): VIIRS Deep Blue's
viirs_day must give exactly what viirs_site_day gave for every receptor, and TROPOMI's window_means and tropomi_day
exactly what window_mean and the pull's old per-site loop gave, bit for bit. Each made-up day has several sites in one
granule or orbit, a site near a granule's or a swath's edge, and the other cases the readers branch on (a granule found
by the search but more than 25 km away, an all-fill disc, a file that misses a site, a window past the file's edge)."""
import math
import shutil
from datetime import date

import numpy as np
import pytest

import hh_common as c
import hh_vm as vm
import hh_vm_sources as src

DAY = date(2019, 9, 1)


def same_bits(a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    return np.array([a], np.float64).view(np.uint64)[0] == np.array([b], np.float64).view(np.uint64)[0]


# ── VIIRS Deep Blue ──────────────────────────────────────────────────────────────────────────────────────────────
def _granule(path, lon0, lon1, lat0, lat1, aod_fn, step=0.06):
    import netCDF4
    lo, la = np.meshgrid(np.arange(lon0, lon1 + 1e-9, step), np.arange(lat0, lat1 + 1e-9, step))
    with netCDF4.Dataset(path, "w") as nc:
        nc.createDimension("y", la.shape[0])
        nc.createDimension("x", la.shape[1])
        for name, arr in (("Latitude", la), ("Longitude", lo)):
            nc.createVariable(name, "f4", ("y", "x"), fill_value=-999.0)[:] = arr
        nc.createVariable(src.VIIRS_AOD, "f4", ("y", "x"), fill_value=-999.0)[:] = aod_fn(la, lo)
    return path


@pytest.fixture
def viirs_files(tmp_path, monkeypatch):
    rng = np.random.default_rng(7)
    store = tmp_path / "store"
    store.mkdir()
    noisy = lambda la, lo: rng.uniform(0.05, 3.0, la.shape)                       # noqa: E731
    holes = lambda la, lo: np.where(rng.random(la.shape) < 0.4, -999.0, rng.uniform(0.05, 3.0, la.shape))  # noqa
    sg_fill = lambda la, lo: np.where((np.abs(la - 1.30) < 0.5) & (np.abs(lo - 103.78) < 0.5), -999.0, 0.4)  # noqa
    files = {
        "G1": _granule(store / "G1.nc", 101.0, 106.0, -3.0, 3.0, noisy),         # Jambi and Singapore inside
        "G2": _granule(store / "G2.nc", 109.0, 115.0, -2.3, 0.5, holes),          # Palangkaraya's disc cut by the edge
        "G3": _granule(store / "G3.nc", 106.5, 108.5, -1.0, 1.0, noisy),          # found for Pontianak, > 25 km away
        "G4": _granule(store / "G4.nc", 102.0, 105.0, -2.0, 2.0, sg_fill),        # all fill around Singapore
    }
    lists = {}                                                                     # site -> granules the search finds
    sites = {s: tuple(xy) for s, xy in c.RECEPTORS.items()}

    def cmr(short, version, start, end, bbox=None):
        lon, lat = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2
        name = min(sites, key=lambda s: abs(sites[s][0] - lon) + abs(sites[s][1] - lat))
        return [{"links": [{"href": f"https://data.example/{g}.nc"}]} for g in lists[name]]

    downloads = []

    def download(url, dest, **kw):
        downloads.append(url)
        shutil.copy(files[url.rsplit("/", 1)[1][:-3]], dest)
        return dest

    monkeypatch.setattr(src, "cmr_granules", cmr)
    monkeypatch.setattr(src, "earthdata_headers", lambda: {})
    monkeypatch.setattr(src, "_secrets", lambda: ())
    monkeypatch.setattr(c, "download", download)
    return lists, downloads, sites


@pytest.mark.parametrize("day_lists", [
    # several sites in one granule: G1 holds Jambi and Singapore, G2 Pontianak and Palangkaraya (at its edge)
    {"Palangkaraya": ["G2"], "Jambi": ["G1"], "Pontianak": ["G2"], "Singapore": ["G1"]},
    # a granule found by the search but beyond 25 km (G3 for Pontianak), a site with none, an edge
    {"Palangkaraya": ["G2"], "Jambi": ["G1"], "Pontianak": ["G3", "G2"], "Singapore": []},
    # an all-fill disc (G4 at Singapore), one granule listed twice for a site, three sites sharing G2/G1/G4
    {"Palangkaraya": ["G2", "G3"], "Jambi": ["G4", "G1"], "Pontianak": ["G2", "G2"], "Singapore": ["G4", "G1"]},
])
def test_viirs_day_equals_the_per_site_reader(viirs_files, tmp_path, day_lists):
    lists, downloads, sites = viirs_files
    lists.clear()
    lists.update(day_lists)
    work = tmp_path / "work"
    work.mkdir()
    old = {s: src.viirs_site_day(DAY, xy, work) for s, xy in sites.items()}
    n_old = len(downloads)
    new = src.viirs_day(DAY, sites, work)
    n_new = len(downloads) - n_old
    assert new == old                                                   # every flag and every granule record
    assert list(new) == list(old) and all(list(new[s]) == list(old[s]) for s in old)
    assert n_new == len({g for gs in day_lists.values() for g in gs})   # each granule once
    assert n_old == sum(len(gs) for gs in day_lists.values())
    assert not list(work.iterdir())                                     # nothing left on disk


def test_viirs_cases_are_the_ones_named(viirs_files, tmp_path):
    """The made-up files hold the cases the parametrised days name (so the equality above covers them)."""
    lists, _, sites = viirs_files
    lists.clear()
    lists.update({"Palangkaraya": ["G2"], "Jambi": ["G1"], "Pontianak": ["G3"], "Singapore": ["G4"]})
    work = tmp_path / "w2"
    work.mkdir()
    r = src.viirs_day(DAY, sites, work)
    assert r["Jambi"]["overpass"] and r["Jambi"]["valid"]
    assert r["Palangkaraya"]["overpass"]                                # the disc's northern part only
    assert not r["Pontianak"]["overpass"] and len(r["Pontianak"]["granules"]) == 1
    assert r["Singapore"]["overpass"] and not r["Singapore"]["valid"]   # all fill there


# ── TROPOMI CO ───────────────────────────────────────────────────────────────────────────────────────────────────
def _cog(path, west, north, nx, ny, values, nodata, dtype):
    import rasterio
    from rasterio.transform import from_origin
    with rasterio.open(path, "w", driver="GTiff", width=nx, height=ny, count=1, dtype=dtype, crs="EPSG:4326",
                       transform=from_origin(west, north, 0.05, 0.05), nodata=nodata) as f:
        f.write(values.astype(dtype), 1)
    return path


@pytest.fixture
def tropomi_files(tmp_path, monkeypatch):
    import rasterio
    rng = np.random.default_rng(11)
    d = tmp_path / "s5p"
    d.mkdir()
    files = {}

    def orbit(name, west, north, nx, ny, co_fn, qa_kind, nodata):
        lon = west + 0.025 + 0.05 * np.arange(nx)
        lat = north - 0.025 - 0.05 * np.arange(ny)
        lo, la = np.meshgrid(lon, lat)
        co = co_fn(la, lo)
        qa = rng.integers(0, 101, co.shape) if qa_kind == "percent" else rng.uniform(0, 1, co.shape)
        files[f"{name}_co.tif"] = _cog(d / f"{name}_co.tif", west, north, nx, ny, co, nodata, "float32")
        files[f"{name}_qa.tif"] = _cog(d / f"{name}_qa.tif", west, north, nx, ny, qa, None,
                                       "uint8" if qa_kind == "percent" else "float32")
        return f"{name}_co.tif", f"{name}_qa.tif"

    def co_values(la, lo):
        return rng.uniform(0.02, 0.06, la.shape)

    def swath_edge(la, lo):                      # no data east of 114.0 E: the edge crosses Palangkaraya's disc
        return np.where(lo > 114.0, -9999.0, co_values(la, lo))

    def cloud_sg(la, lo):                        # nothing valid around Singapore
        return np.where((np.abs(la - 1.30) < 0.6) & (np.abs(lo - 103.78) < 0.6), np.nan, co_values(la, lo))

    orbits = {
        "O1": orbit("O1", 95.0, 1.5, 500, 160, swath_edge, "percent", -9999.0),   # top edge cuts Singapore's window
        "O2": orbit("O2", 95.0, 6.0, 200, 240, co_values, "fraction", None),      # ends at 105 E: misses Palangkaraya
        "O3": orbit("O3", 98.0, 4.0, 400, 200, cloud_sg, "fraction", None),       # Singapore all NaN
        "O4": orbit("O4", 100.0, 3.0, 340, 140, co_values, "percent", None),      # both sites inside
        "O5": orbit("O5", 95.0, 6.0, 500, 240, lambda la, lo: np.full(la.shape, -9999.0), "percent", -9999.0),  # empty
    }
    opens = []
    real_open = rasterio.open

    def fake_open(path, *a, **k):
        pre = f"/vsicurl/{src.MEEO}/"
        if isinstance(path, str) and path.startswith(pre):
            path = str(files[path[len(pre):]])
            opens.append(path)
        return real_open(path, *a, **k)

    monkeypatch.setattr(rasterio, "open", fake_open)
    return orbits, opens


SITES = {s: c.RECEPTORS[s] for s in vm.TROPOMI_SITES}


def test_window_means_equal_window_mean_bit_for_bit(tropomi_files):
    orbits, opens = tropomi_files
    seen = set()
    for name, (kc, kq) in orbits.items():
        old = {s: src.window_mean(kc, kq, lat, lon, c.Q63["radius_km"]) for s, (lon, lat) in SITES.items()}
        n = len(opens)
        new = src.window_means(kc, kq, SITES, c.Q63["radius_km"])
        assert len(opens) - n == (1 if name == "O5" else 2)            # each file at most once for both sites
        assert list(new) == list(old) and all(same_bits(old[s], new[s]) for s in SITES), (name, old, new)
        seen |= {"none" if v is None else "nan" if math.isnan(v) else "value" for v in old.values()}
    assert seen == {"none", "nan", "value"}                             # every branch met


def _old_pull_day(day):
    """The pull's TROPOMI loop before the change, verbatim: window_mean per site and orbit."""
    sites = {"Singapore": c.RECEPTORS["Singapore"], "Palangkaraya": c.RECEPTORS["Palangkaraya"]}
    out, vers = {s: {} for s in sites}, set()
    stream, orbits = src.tropomi_orbits(day)
    for kc, kq in orbits:
        vers.add(f"{stream}:{src.processor_version(kc)}")
        for s, (lon, lat) in sites.items():
            v = src.window_mean(kc, kq, lat, lon, c.Q63["radius_km"])
            if v is not None and math.isfinite(v):
                out[s].setdefault(day.isoformat(), []).append(v)
    return vers, out


@pytest.mark.parametrize("names", [["O4", "O1"], ["O1", "O2", "O3"], ["O3", "O4", "O2", "O1"]])
def test_tropomi_day_equals_the_old_pull_loop(tropomi_files, monkeypatch, names):
    orbits, opens = tropomi_files
    monkeypatch.setattr(src, "tropomi_orbits", lambda day: ("RPRO", [orbits[n] for n in names]))
    vers_old, old = _old_pull_day(DAY)
    n = len(opens)
    vers_new, vals, rec = vm.tropomi_day(src, DAY, SITES)
    assert len(opens) - n == 2 * len(names)
    assert rec["no_qa_file"] == []
    for s in SITES:                                                    # the record holds the same means, in order
        assert [f for f, _ in rec["orbits"][s]] == [f for f in (orbits[m][0] for m in names)
                                                    if f in {g for g, _ in rec["orbits"][s]}]
        assert [v for _, v in rec["orbits"][s]] == vals[s]
    new = {s: ({DAY.isoformat(): v} if v else {}) for s, v in vals.items()}
    assert vers_new == vers_old and list(new) == list(old)
    for s in old:
        assert list(new[s]) == list(old[s])
        for k in old[s]:
            assert len(new[s][k]) == len(old[s][k]) and all(map(same_bits, old[s][k], new[s][k]))
            assert same_bits(float(np.mean(old[s][k])), float(np.mean(new[s][k])))   # the day's value written


def test_qa_file_is_opened_only_when_a_disc_holds_co(tropomi_files):
    """An orbit that passes elsewhere (no CO pixel near a site) gives what window_mean gave, without its qa file."""
    orbits, opens = tropomi_files
    kc, kq = orbits["O5"]
    old = {s: src.window_mean(kc, kq, lat, lon, c.Q63["radius_km"]) for s, (lon, lat) in SITES.items()}
    n, lost = len(opens), []
    new = src.window_means(kc, kq, SITES, c.Q63["radius_km"], no_qa=lost)
    assert len(opens) - n == 1 and lost == []
    assert all(same_bits(old[s], new[s]) and math.isnan(new[s]) for s in SITES)


def test_missing_qa_file_loses_no_other_orbit_and_is_recorded(tropomi_files, monkeypatch):
    """5 Dec 2026: the bucket had no qa file for one orbit, and the pull stopped on its 404. Now that orbit gives no
    value (a pixel without a qa value cannot pass qa >= 0.5), the others are unchanged, and the record names it."""
    orbits, _ = tropomi_files
    monkeypatch.setattr(src, "tropomi_orbits", lambda day: ("RPRO", [orbits[n] for n in ("O4",)]))
    _, only_o4, _ = vm.tropomi_day(src, DAY, SITES)
    pairs = [orbits["O4"], (orbits["O2"][0], None), (orbits["O5"][0], None)]
    monkeypatch.setattr(src, "tropomi_orbits", lambda day: ("RPRO", pairs))
    _, vals, rec = vm.tropomi_day(src, DAY, SITES)
    assert vals == only_o4 and all(len(v) == 1 for v in vals.values())
    assert rec["no_qa_file"] == [{"file": orbits["O2"][0], "sites_that_lost_a_value": ["Singapore"]},
                                 {"file": orbits["O5"][0], "sites_that_lost_a_value": []}]


CO_KEY = ("COGT/RPRO/L2__CO____/2018/10/06/S5P_RPRO_L2__CO_____20181006T{a}_20181006T{b}_{o}_03_020400_"
          "20220906T062047_PRODUCT_{v}_4326.tif")


def _keys(*orbits_qa):
    out = []
    for i, has_qa in enumerate(orbits_qa):
        k = dict(a=f"0{i}0000", b=f"0{i}4000", o=f"0508{i}")
        out += [CO_KEY.format(v="carbonmonoxide_total_column", **k)] + ([CO_KEY.format(v="qa_value", **k)]
                                                                        if has_qa else [])
    return out


def test_tropomi_orbits_pairs_only_listed_qa_files(monkeypatch):
    ks = _keys(True, False, True)
    monkeypatch.setattr(src, "meeo_keys", lambda stream, day: ks if stream == "RPRO" else [])
    stream, pairs = src.tropomi_orbits(date(2018, 10, 6))
    assert stream == "RPRO" and len(pairs) == 3 and [q is None for _, q in pairs] == [False, True, False]
    assert all(q is None or q in ks for _, q in pairs)
    assert src.processor_version(pairs[0][0]) == "020400"


def test_the_month_written_keeps_orbits_and_missing_files(tropomi_files, monkeypatch, tmp_path):
    orbits, _ = tropomi_files
    days = [date(2018, 10, 6), date(2018, 10, 7)]
    by_day = {days[0]: [orbits["O4"], orbits["O2"]], days[1]: [orbits["O4"], (orbits["O5"][0], None)]}
    monkeypatch.setattr(src, "tropomi_orbits", lambda day: ("RPRO", by_day[day]))
    monkeypatch.setattr(vm, "DER", tmp_path)
    logged = []
    monkeypatch.setattr(c, "log", lambda m, *a, **k: logged.append(m))
    vm.pull_month(src, "TROPOMI", days, "2018-10", {})
    out = tmp_path / "TROPOMI"
    sites, rec, man = (c.read_json(out / f"{n}_2018-10.json") for n in ("sites", "orbits", "manifest"))
    for d in days:
        for s in SITES:
            got = [v for _, v in rec[d.isoformat()][s]]
            assert got and sites[s][d.isoformat()] == float(np.mean(got))
    assert man["orbits_without_qa_file"] == [{"day": "2018-10-07", "file": orbits["O5"][0],
                                              "sites_that_lost_a_value": []}]
    assert len(logged) == 1 and "no qa file" in logged[0]
