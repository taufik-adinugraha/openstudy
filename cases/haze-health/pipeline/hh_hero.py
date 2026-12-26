"""The opening picture's data: the smoke over Sumatra and Kalimantan, day by day, four seasons, from the central model.

    python hh_hero.py

- web/public/data/smoke-<year>.bin   one byte per cell and day: the smoke excess (x - Med, nought where negative) of
                                     CAMS-F's cells in the box, coded round(6 * sqrt(ug/m3)), days x rows x columns
- web/src/data/smoke.json            the box, the days, and the people of the two islands on smoke-driven days above the
                                     standard, each day, in each of the two models

A picture, not a result: it shows the fields the results rest on. The box stops north of Java, where this model reads
high in every recent year (spec, Amendment 6). It reads the recorded state and changes nothing in data/.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hh_common as c  # noqa: E402
import hh_islands as isl  # noqa: E402
import hh_score as S  # noqa: E402
import hh_score_questions as sq  # noqa: E402
import hh_smoke as sm  # noqa: E402

WEB = c.CASE / "web"
BOX = {"w": 94.0, "e": 120.0, "s": -6.0, "n": 7.4}
OFFSET = 7            # the calendar day of western Indonesia
CODE = 6              # q = round(CODE * sqrt(v)); v = (q / CODE) ** 2


def encode(v: np.ndarray) -> np.ndarray:
    return np.clip(np.rint(CODE * np.sqrt(np.clip(np.nan_to_num(v, nan=0.0), 0, None))), 0, 255).astype(np.uint8)


def decode(q: np.ndarray) -> np.ndarray:
    return (q.astype(float) / CODE) ** 2


def main() -> int:
    c.setup_log("hero")
    st, q, pop = S.state(), S.quiet(), S.population_2026()
    p = st["central"]
    f, lat, lon = S.cell_daily(p, OFFSET)
    r, k = (lat >= BOX["s"]) & (lat <= BOX["n"]), (lon >= BOX["w"]) & (lon <= BOX["e"])
    out = {"model": p, "code": CODE, "threshold": c.T_DECIDE, "quiet_years": q[S.QUIET_KEY[p]],
           "lat": [float(round(x, 3)) for x in lat[r]], "lon": [float(round(x, 3)) for x in lon[k]], "seasons": {}}
    people = {}
    for m in ("CAMS-F", "MERRA-2"):
        t, qq = S.regency_daily(m), q[S.QUIET_KEY[m]]
        w = sq._align(sq._pop_by_code(pop), t.units) * isl.mask(t.units, isl.AREA)
        for y in c.SEASONS:
            sd, ds = isl.flags(t, qq, y, c.T_DECIDE)
            win = sm.window_mask(ds, y)
            people[(m, y)] = ((sd[win].astype(float) @ w), [d for d, o in zip(ds, win) if o])
        out["people"] = float(w.sum())
    for y in c.SEASONS:
        ex = sm.excess(f, q[S.QUIET_KEY[p]], y)
        win = sm.window_mask(ex["days"], y)
        e = ex["e"][win].reshape(-1, len(lat), len(lon))[:, r][:, :, k]
        enc = encode(e)
        (WEB / "public" / "data" / f"smoke-{y}.bin").write_bytes(enc.tobytes())
        ds = [d for d, o in zip(ex["days"], win) if o]
        assert ds == people[("CAMS-F", y)][1] == people[("MERRA-2", y)][1] == c.window_days(y)
        out["seasons"][y] = {"from": ds[0].isoformat(), "to": ds[-1].isoformat(), "days": len(ds),
                             "people_million": [round(v / 1e6, 1) for v in people[("CAMS-F", y)][0]],
                             "people_million_merra2": [round(v / 1e6, 1) for v in people[("MERRA-2", y)][0]],
                             "missing_cells": int(np.isnan(e).sum()), "bytes": enc.size}
        pk = int(np.argmax(people[("CAMS-F", y)][0]))
        out["seasons"][y]["peak"] = {"day": ds[pk].isoformat(), "million": float(people[("CAMS-F", y)][0][pk] / 1e6),
                                     "million_merra2": float(people[("MERRA-2", y)][0][pk] / 1e6)}
    out["computed_utc"] = c.utc_now()
    c.write_json(WEB / "src" / "data" / "smoke.json", out)
    c.log("hero: " + "; ".join(f"{y} peak {v['peak']['day']} {v['peak']['million']:.1f} m ({v['peak']['million_merra2']:.1f})"
                               for y, v in out["seasons"].items()))
    return c.OK


if __name__ == "__main__":
    c.main_guard(main)
