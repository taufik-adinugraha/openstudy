"""Part A on made-up data in a temporary folder: the feature arithmetic, the checksums, and one end-to-end run of the
model step (fewer boosting rounds, so it is quick), which must write every check's record. No network, no real data.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import revamp_common as rc  # noqa: E402
import revamp_partA_features as fa  # noqa: E402


def test_crc32c_known_vector_and_md5_b64(tmp_path):
    assert fa.crc32c(b"123456789") == 0xE3069283
    p = tmp_path / "x.bin"
    p.write_bytes(b"hello")
    assert fa.b64_md5(p) == "XUFAKrxLKna5cZ2REBfFkg=="


def test_zone_band():
    assert fa.zone_band("48S") == (102.0, 108.0, False)
    assert fa.zone_band("53N") == (132.0, 138.0, True)


def test_dequantise_matches_readme():
    raw = np.array([[127], [-127], [0], [-64]], dtype=np.int8)
    v = fa.rc_dequantise(raw)
    assert v[0, 0] == pytest.approx((127 / 127.5) ** 2) and v[1, 0] == pytest.approx(-(127 / 127.5) ** 2)
    assert v[2, 0] == 0 and v[3, 0] == pytest.approx(-(64 / 127.5) ** 2)


def test_acc_sums_by_unit(tmp_path):
    a = fa.Acc(3, {"pop": 1, "wv": 2})
    ids = np.array([[1, 2], [2, 0]])
    a.add("pop", ids, np.array([[1.0, 2.0], [3.0, 9.0]]))
    a.add("wv", ids, np.array([[1.0, 0.0], [0.0, 1.0], [0.0, 1.0], [5.0, 5.0]]))
    assert a.s["pop"][1:, 0].tolist() == [1.0, 5.0, 0.0]          # id 0 (outside) is dropped
    assert a.s["wv"][2].tolist() == [0.0, 2.0]
    a.save(tmp_path / "s.parquet", {1: "A", 2: "B", 3: "C"})
    d = pd.read_parquet(tmp_path / "s.parquet")
    assert d["code"].tolist() == ["A", "B", "C"] and d["wv_01"].tolist() == [0.0, 2.0, 0.0]


def test_weighted_renormalised_mean_is_the_readme_procedure():
    """F2 = sum(pop x v) / |sum(pop x v)|: equal weights give the readme's own downsampling."""
    rng = np.random.default_rng(0)
    raw = rng.integers(-127, 128, size=(4, 64)).astype(np.int8)
    v = fa.rc_dequantise(raw.T).T
    s = (v * np.ones((4, 1))).sum(axis=0)
    f2 = s / np.linalg.norm(s)
    readme = v.sum(axis=0) / (np.linalg.norm(v.sum(axis=0)) + 1e-9)
    assert np.allclose(f2, readme, atol=1e-6)


def test_feature_sets_sizes():
    assert len(fa.F0_COLS) == 30 and "is_java" not in fa.F0_COLS and "is_kota" in fa.F0_COLS
    assert len(fa.F1_COLS) == 9 and len(fa.AEF_COLS) == 64 and len(fa.F3_COLS) == 74


# ── unit_features formulas on made-up sums ───────────────────────────────────────────────────────────────────────
def _sums(tmp: Path, level: str, n: int, rng):
    import geopandas as gpd
    from shapely.geometry import box
    sums = tmp / "sums"
    sums.mkdir(parents=True, exist_ok=True)
    codes = [f"{1101 + i}" for i in range(n)]
    u = gpd.GeoDataFrame({"bps": codes, "pcode": codes, "uid": np.arange(1, n + 1),
                          "area_km2": rng.uniform(100, 1000, n), "x_m": rng.uniform(0, 3e6, n),
                          "y_m": rng.uniform(-1e6, 1e6, n)},
                         geometry=[box(i, 0, i + 1, 1) for i in range(n)], crs=4326)
    u.to_parquet(tmp / f"units_{level}.parquet")

    def put(name, cols):
        d = pd.DataFrame({"uid": np.arange(1, n + 1), "code": codes, **cols})
        d.to_parquet(sums / f"{name}_{level}.parquet")
    for y in (2016, 2017, 2020, 2023, 2024, 2025):
        put(f"worldpop_{y}", {"pop": rng.uniform(1e5, 1e6, n)})
    for y in (2017, 2024, 2025):
        put(f"aef_{y}", {**{f"wv_{c:02d}": rng.normal(size=n) for c in range(64)}, "w": np.ones(n),
                         "pop_all": np.ones(n)})
    for y in (2016, 2023):
        put(f"obt_{y}", {"count": rng.uniform(1e4, 1e5, n), "presence": rng.uniform(10, 100, n),
                         "ph": rng.uniform(50, 500, n)})
    for y in (2024, 2025):
        put(f"bm_{y}", {"rad": rng.uniform(10, 1000, n), "rad_pop": rng.uniform(1e5, 1e6, n),
                        "pop_bm": rng.uniform(1e4, 1e5, n)})
    put("ghsl_2020", {"built_s": rng.uniform(1e6, 1e7, n), "built_v": rng.uniform(1e7, 1e8, n)})
    return codes


def test_unit_features_formulas(tmp_path, monkeypatch):
    rng = np.random.default_rng(3)
    monkeypatch.setattr(fa, "VM", tmp_path)
    monkeypatch.setattr(fa, "SUMS", tmp_path / "sums")
    _sums(tmp_path, "adm2", 5, rng)
    f = fa.unit_features("adm2", 2025).set_index("code")
    s = {n: pd.read_parquet(tmp_path / "sums" / f"{n}_adm2.parquet").set_index("code")
         for n in ("obt_2023", "obt_2016", "worldpop_2023", "worldpop_2016", "worldpop_2025", "bm_2025",
                   "ghsl_2020", "worldpop_2020", "aef_2025")}
    c = "1101"
    assert f.loc[c, "obt_count_pp"] == pytest.approx(s["obt_2023"].loc[c, "count"] / s["worldpop_2023"].loc[c, "pop"])
    assert f.loc[c, "obt_height"] == pytest.approx(s["obt_2023"].loc[c, "ph"] / s["obt_2023"].loc[c, "presence"])
    assert f.loc[c, "obt_volume_pp"] == pytest.approx(s["obt_2023"].loc[c, "ph"] * 256 /
                                                      s["worldpop_2023"].loc[c, "pop"])
    assert f.loc[c, "obt_dcount_pp_2016_2023"] == pytest.approx(
        f.loc[c, "obt_count_pp"] - s["obt_2016"].loc[c, "count"] / s["worldpop_2016"].loc[c, "pop"])
    assert f.loc[c, "bm_log_popw_rad"] == pytest.approx(np.log1p(s["bm_2025"].loc[c, "rad_pop"] /
                                                                 s["bm_2025"].loc[c, "pop_bm"]))
    assert f.loc[c, "bm_log_rad_pp"] == pytest.approx(np.log1p(s["bm_2025"].loc[c, "rad"] /
                                                               s["worldpop_2025"].loc[c, "pop"]))
    assert f.loc[c, "ghsl_built_v_pp"] == pytest.approx(s["ghsl_2020"].loc[c, "built_v"] /
                                                        s["worldpop_2020"].loc[c, "pop"])
    v = f.loc[c, fa.AEF_COLS].to_numpy(float)
    assert np.linalg.norm(v) == pytest.approx(1.0)


# ── the model step end to end ────────────────────────────────────────────────────────────────────────────────────
def test_model_run_end_to_end(tmp_path, monkeypatch):
    import revamp_partA_model as am
    rng = np.random.default_rng(7)
    n = 160
    vm = tmp_path / "vm"
    vm.mkdir()
    for mod in (fa, am):
        monkeypatch.setattr(mod, "VM", vm)
    monkeypatch.setattr(am, "OUT", vm / "partA")
    monkeypatch.setattr(fa, "SUMS", vm / "sums")
    monkeypatch.setattr(rc, "CHECKS", tmp_path / "checks")
    monkeypatch.setattr(rc, "INPUTS", tmp_path / "inputs")
    monkeypatch.setattr(am, "ROUNDS", 15)
    provs = [f"{p}" for p in (11, 12, 13, 14, 31, 32, 33, 35, 51, 52, 61, 62, 71, 73, 81, 94)]
    codes = sorted({f"{provs[i % len(provs)]}{(i // len(provs)) + 1:02d}" for i in range(n)})
    import geopandas as gpd
    from shapely.geometry import box
    gpd.GeoDataFrame({"bps": codes, "uid": np.arange(1, len(codes) + 1), "area_km2": 500.0,
                      "x_m": rng.uniform(0, 3e6, len(codes)), "y_m": rng.uniform(-1e6, 1e6, len(codes))},
                     geometry=[box(0, 0, 1, 1)] * len(codes), crs=4326).to_parquet(vm / "units_adm2.parquet")
    X = pd.DataFrame({"code": codes})
    for c in fa.F0_COLS + fa.F3_COLS:
        X[c] = rng.normal(size=len(codes))
    X["is_java"] = 0
    X["bm_rad_pp"] = rng.uniform(0, 1, len(codes))
    X["obt_count"] = rng.uniform(1e3, 1e5, len(codes))
    X["area_km2"] = 500.0
    X.loc[3, fa.AEF_COLS[0]] = np.nan                         # a missing value is left to LightGBM
    X.to_parquet(vm / "features_2025.parquet")
    (tmp_path / "inputs" / "target").mkdir(parents=True)
    p0 = 10 + 3 * X[fa.AEF_COLS[1]].fillna(0) + rng.normal(scale=1, size=len(codes))
    pd.DataFrame({"code": codes, "p0": p0}).to_csv(tmp_path / "inputs" / "target" / "regency_p0_2026.csv",
                                                   index=False)
    pd.DataFrame({"code": codes, "p0": p0 + 1}).to_csv(tmp_path / "inputs" / "target" / "regency_p0_2018.csv",
                                                       index=False)
    with pytest.raises(SystemExit):
        am.run(2025)                                          # the industrial list must be frozen first
    am.industrial(2025)
    am.run(2025)
    for cid in ("Q8-S1", "Q8-S2", "Q8-S3", "Q8-S4", "Q8-S5", "Q8-S6", "Q8-S7", "Q8-S8", "Q8-S9",
                "Q8-industrial-light-errors"):
        r = json.loads((tmp_path / "checks" / f"{cid}.json").read_text())
        assert r["status"], cid
    s2 = json.loads((tmp_path / "checks" / "Q8-S2.json").read_text())["value"]
    assert s2["province_bootstrap"]["unit"].startswith("province") and len(s2["province_bootstrap"]["ci95"]) == 2
    assert (vm / "partA" / "frozen_F3.txt").exists()


def test_aoa_flags_far_rows():
    import revamp_partA_model as am
    rng = np.random.default_rng(2)
    tr = rng.normal(size=(60, 3))
    fold = np.repeat(np.arange(6), 10)
    te = np.vstack([rng.normal(size=(5, 3)), rng.normal(size=(1, 3)) + 50])
    di, thr, out = am.aoa(tr, fold, te, [1.0, 1.0, 1.0])
    assert out[-1] and not out[:5].all()


def test_boundary_tie_detection():
    import revamp_partA_model as am
    y = np.arange(300, dtype=float)
    assert not am.boundary_tie(y, y)
    y2 = y.copy()
    y2[-103] = y2[-104]                                       # a tie at the 103rd place from the top
    assert am.boundary_tie(y2, y)
