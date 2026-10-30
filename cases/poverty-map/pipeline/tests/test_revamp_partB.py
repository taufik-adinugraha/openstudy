"""Part B on made-up data: the site rules (Q8-G1), the 140 m grid and roof pixels, exclusion zones, controls, the
statistics of Q8-G2 to Q8-G5 from their tables, and the stress test's rebuild of 160 m means. No imagery is read.
"""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import revamp_common as rc  # noqa: E402
import revamp_partB as pb  # noqa: E402
import revamp_rules as rr  # noqa: E402


def _places():
    return {r["site_id"]: r for r in pb.sites_file()}


def _site(i, place="GS01", houses=25, finished="2026-09-14", kind="house points", x=0.0):
    return {"site_id": f"S{i}", "place": place, "houses_reroofed": houses, "finished": finished, "list_kind": kind,
            "x_m": x + i * 1000.0, "y_m": 0.0}


def test_sites_file_is_the_frozen_one():
    rows = pb.sites_file()
    assert len(rows) == 15 and {r["role"] for r in rows} == {"first_site", "if_reached", "not_used", "context"}
    assert {r["site_id"] for r in rows if r["scope"] == "place"} == {"GS01", "GS03", "GS06", "GS07", "GS08", "GS09",
                                                                     "GS10"}


def test_site_rules():
    p = _places()
    out = pb.site_rules([_site(0), _site(1, place="GS06"), _site(2, houses=19), _site(3, finished="2027-03-01"),
                         _site(4, kind="desa name")], p)
    assert [s["ok"] for s in out] == [True, False, False, False, False]
    many = pb.site_rules([_site(i) for i in range(4)], p)              # at most 3 per place
    assert sum(s["ok"] for s in many) == 3
    close = pb.site_rules([_site(0), {**_site(1), "x_m": 100.0}], p)  # within 280 m centre to centre
    assert [s["ok"] for s in close] == [True, False]


def test_square_grid_and_roof_pixels():
    from shapely.geometry import box
    assert pb.square_index(139.9, 0.0) == (0, 0) and pb.square_index(140.0, -0.1) == (1, -1)
    b = pb.square_bounds(1, 2)
    assert b == (140.0, 280.0, 280.0, 420.0)
    poly = box(140.0, 400.0, 160.0, 420.0)                            # a 20 m x 20 m roof in the top-left corner
    m = pb.roof_pixels([poly], b)
    assert m.sum() == 4 and m[0, 0] and m[1, 1] and not m[2, 2]


def test_candidates_need_20_roof_pixels():
    from shapely.geometry import box
    polys = [box(0, 0, 50, 50), box(140, 0, 160, 20)]                 # 25 roof pixels, then 4
    c = pb.candidates(polys, (0, 0, 279, 139))
    assert [(q["ix"], q["iy"], q["roof_px"]) for q in c] == [(0, 0, 25)]


def test_exclusion_zones_have_a_1km_buffer():
    from shapely.geometry import box
    z = pb.exclusion_zones([box(0, 0, 140, 140)], [], [])
    assert pb.excluded((1100, 0, 1240, 140), z) and not pb.excluded((1150, 0, 1290, 140), z)


def test_nearest_controls_standardised():
    feats = np.array([[20, 0.10], [21, 0.10], [100, 0.10], [20, 0.30], [22, 0.11]], float)
    idx = pb.nearest_controls((20, 0.10), feats, 3)
    assert list(idx) == [0, 1, 4]


def test_g2_g3_g4_g5_from_tables():
    rng = np.random.default_rng(1)
    sites = []
    for i in range(12):
        c = rng.normal(size=100)
        sites.append({"delta": 5.0, "controls_delta": c.tolist(), "clear_before": [9] * 30, "clear_after": [8] * 30,
                      "controls_clear_before_median": 10.0})
    assert pb.g2_from({"sites": sites})["status"] == "Visible"
    cloudy = [{**s, "clear_before": [2] * 30} for s in sites]
    assert pb.g2_from({"sites": cloudy})["status"] == rr.UNDECIDABLE
    masked = [{**s, "controls_clear_before_median": 30.0} for s in sites]   # treated median under half the controls'
    assert pb.g2_from({"sites": masked})["status"] == rr.UNDECIDABLE
    g3 = pb.g3_from({"sites": [{"cos": 0.5, "controls_cos": list(rng.uniform(0, 0.1, 100))} for _ in range(12)]})
    assert g3["status"] == "Moves"
    k = [{"treated": (10.0, 10.1), "controls": [(10.0, 10.0 + rng.normal(scale=0.05)) for _ in range(10)]}
         for _ in range(4)]
    assert pb.did_from({"kec": k})["status"] == "Not fooled"
    assert pb.did_from({"kec": k[:2]})["status"] == rr.UNDECIDABLE
    st = pb.stress_from({"kec": [{"p0_unshifted": 10.0, "p0_shifted": {"0.1": 10.1, "0.3": 10.6, "0.6": 11.0}}]},
                        "Visible", "Moves")
    assert st["status"] == "Fooled at scale" and st["score"]["0.3"] == pytest.approx(0.6)


def test_shift_and_rebuild():
    rng = np.random.default_rng(4)
    v = rr.unit(rng.normal(size=(32, 32, 64)))
    roof = np.zeros((32, 32), bool)
    roof[:8, :8] = True
    s = rng.normal(size=64)
    base = pb.shift_and_rebuild(v, roof, s, 0.0, np.random.default_rng(rc.SEED))
    readme = rr.unit(v.reshape(2, 16, 2, 16, 64).sum(axis=(1, 3)))
    assert np.allclose(base, readme)                                   # no shift: the readme's 160 m means
    shifted = pb.shift_and_rebuild(v, roof, s, 0.6, np.random.default_rng(rc.SEED))
    assert np.allclose(np.linalg.norm(shifted, axis=-1), 1.0)
    assert not np.allclose(shifted[0, 0], base[0, 0]) and np.allclose(shifted[1, 1], base[1, 1])


def test_cos_dist():
    a = np.array([[1.0, 0.0], [1.0, 0.0]])
    b = np.array([[1.0, 0.0], [0.0, 1.0]])
    assert np.allclose(pb.cos_dist(a, b), [0.0, 1.0])
