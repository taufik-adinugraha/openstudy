#!/usr/bin/env python3
"""A compact per-neighbourhood record, for the question a resident actually asks.

The dashboard and the technical article both present this case city-first: a velocity
field, a ranking, a set of gates. The question a person in Jakarta has is smaller and
harder to answer from a map — *is it my street?* — and answering it needs one row per
kelurahan, small enough to ship inside a page and search without a request.

Everything here is copied from the fused table, never recomputed. clock_med_0m and its
siblings come out of fuse.clock_years(); the 2050 counts come out of fuse.timeseries().
Deriving them a second time in the page would be how the two versions start disagreeing,
which is the failure this file exists to prevent.

The one thing added is `verdict` — a label, not a number, assigned from thresholds the
pipeline already uses (fast2 = 2 cm/yr, fast1 = 1 cm/yr, stable = slower than 0.5 mm/yr,
the same cut clock_years() treats as having no clock). A label is what a reader can act
on; the numbers behind it stay on the row so the label can be checked.

    ops/py cases/jakarta-sinking/pipeline/lookup.py
"""

from __future__ import annotations

import json
import pathlib

CASE = pathlib.Path(__file__).resolve().parent.parent
SRC = CASE / "data/derived/kelurahan_exposure.geojson"
OUT = CASE / "web/src/data/neighbourhoods.json"

# parquet/geojson property -> web key. Rounding matches export_web.KEL_FIELDS so the
# same figure never appears with two precisions on two pages.
FIELDS = {
    "id": ("id", None), "name": ("name", None), "kecamatan": ("kec", None),
    "kota": ("kota", None),
    "pop": ("pop", 0), "area_km2": ("area", 3), "built_share": ("built_share", 3),
    "cov": ("cov", 3),
    "v_med": ("v_med", 2), "v_p10": ("v_p10", 2), "v_sd": ("v_sd", 2),
    "ground_med": ("ground_med", 2), "ground_p10": ("ground_p10", 2),
    "low1": ("low1", 3), "low2": ("low2", 3),
    "clock_med_0m": ("clk_0m", 1), "clock_p10_0m": ("clk_0m_p10", 1),
    "clock_med_1m": ("clk_1m", 1),
    "pop_1m_2025": ("p1_2025", 0), "pop_1m_2050": ("p1_2050", 0),
    "pop_0m_2025": ("p0_2025", 0), "pop_0m_2050": ("p0_2050", 0),
    "fl_events": ("fl_ev", 0), "fl_depth_max": ("fl_depth", 0), "fl_share": ("fl_share", 3),
}

# Thresholds already in use upstream: fuse.THRESHOLDS for the lines, fuse.clock_years for
# the stability cut, summary.n_kel_med_fast2 for what "fast" means.
FAST2, FAST1, STABLE = -2.0, -1.0, -0.05


def num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def rnd(v, d):
    v = num(v)
    if v is None:
        return None
    return int(round(v)) if d == 0 else round(v, d)


def verdict(r: dict) -> str:
    """One label per neighbourhood, in the order a reader needs to hear it.

    'already below' comes first even for a rising kelurahan: being under the line now
    matters more than which way the ground is moving. Two of the fourteen are in fact
    stable or rising, and calling those 'stable' would bury the thing that matters.
    """
    v, g10 = num(r["v_med"]), num(r["ground_p10"])
    if g10 is None or v is None:
        return "not measured"
    if num(r["clock_med_0m"]) == 0:
        return "already below"
    if v <= FAST2:
        return "sinking fast"
    if v <= FAST1:
        return "sinking"
    if v <= STABLE:
        return "sinking slowly"
    return "rising" if v > 0 else "stable"


def main() -> int:
    feats = json.loads(SRC.read_text())["features"]
    rows, skipped = [], 0
    for f in feats:
        p = f["properties"]
        # Kepulauan Seribu sits outside the velocity field: exported by the dashboard as
        # blanks, omitted here. A lookup that answers "not measured" for an island the
        # radar never saw is honest; one that answers "stable" is not.
        if num(p.get("v_med")) is None:
            skipped += 1
            continue
        row = {web: rnd(p.get(col), d) if d is not None else p.get(col)
               for col, (web, d) in FIELDS.items()}
        row["verdict"] = verdict(p)
        rows.append(row)

    rows.sort(key=lambda r: (r["kota"] or "", r["name"] or ""))
    tally: dict[str, int] = {}
    pop: dict[str, int] = {}
    for r in rows:
        tally[r["verdict"]] = tally.get(r["verdict"], 0) + 1
        pop[r["verdict"]] = pop.get(r["verdict"], 0) + (r["pop"] or 0)

    # Aggregates the prose needs, computed once here rather than in a template.
    # ops/article's A5 rejected the first draft for adding two of these up inside the
    # page, and it was right to: a sum in a template is a figure with no record behind
    # it. Two others (31, 81) passed A5 only because every kelurahan id starts with
    # "31" and clock.no_clock happens to equal 81 — traceable by coincidence, which is
    # not traceable. All of them are stated here instead.
    A = json.loads((CASE / "web/src/data/article.json").read_text())
    hot = ["already below", "sinking fast"]
    sinking = hot + ["sinking"]
    steady = ["rising", "stable"]
    derived = {
        "priority_kel": sum(tally.get(k, 0) for k in hot),
        "priority_pop": sum(pop.get(k, 0) for k in hot),
        "sinking_kel": sum(tally.get(k, 0) for k in sinking),
        "sinking_pop": sum(pop.get(k, 0) for k in sinking),
        "steady_kel": sum(tally.get(k, 0) for k in steady),
        "steady_pop": sum(pop.get(k, 0) for k in steady),
        # what curbing extraction is worth by 2050, on the pipeline's own two arithmetics
        "decay_saving_1m_2050": A["decay"]["linear_1m"][-1] - A["decay"]["pop_1m_2050"],
        "decay_saving_0m_2050": A["decay"]["linear_0m"][-1] - A["decay"]["pop_0m_2050"],
        "clock_readings": (A["clock"]["already_below"] + A["clock"]["no_clock"]
                           + A["clock"]["within_horizon"] + A["clock"]["beyond_century"]),
    }
    # The published clock bands do not cover everything: a few kelurahan cross the line
    # after the 25-year horizon but before a century, and clock{} names neither band.
    # Stating the remainder is cheaper than letting a careful reader find that the
    # four numbers do not add up to the total.
    derived["clock_between"] = len(rows) - derived["clock_readings"]

    # Gate G-C5 failed as a rank correlation (0.164 against a 0.5 threshold), which is
    # true and almost unreadable. The same failure counted in neighbourhoods is the
    # sentence a city government actually needs, so it is recorded here rather than
    # worked out in a template:
    below = [r for r in rows if r["verdict"] == "already below"]
    top_flood = sorted(rows, key=lambda r: -(r["fl_ev"] or 0))[:len(below)]
    top_ids = {r["id"] for r in top_flood}
    derived["below_n"] = len(below)
    derived["below_with_any_flood"] = sum(1 for r in below if (r["fl_ev"] or 0) > 0)
    derived["below_in_worst_flooded"] = sum(1 for r in below if r["id"] in top_ids)

    out = {
        "vintage": A["vintage"],
        "n": len(rows),
        "n_outside_field": skipped,
        "tally": tally,
        "pop_by_verdict": pop,
        "derived": derived,
        "thresholds": {"fast2_cm_yr": FAST2, "fast1_cm_yr": FAST1, "stable_cm_yr": STABLE},
        "kel": rows,
    }
    OUT.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False) + "\n")
    kb = OUT.stat().st_size / 1024
    print(f"[lookup] {len(rows)} kelurahan, {skipped} outside the velocity field -> "
          f"{OUT.relative_to(CASE)} ({kb:.0f} KB)")
    for k in sorted(tally, key=lambda k: -tally[k]):
        print(f"           {k:16} {tally[k]:4}  {pop[k]:>10,} people")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
