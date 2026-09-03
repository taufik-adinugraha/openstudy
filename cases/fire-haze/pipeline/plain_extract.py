#!/usr/bin/env python3
"""What the plain-language page needs: the grid, the receptors, and the 77 episodes.

The dashboard fetches 1.5 MB across seven files and lets someone operate a model. This
page answers one question for a reader who has never heard of a receptor: when the haze
arrives, can anyone tell you who caused it?

Three things are emitted, and one is deliberately left out.

  the grid          1,955 cells at 0.25 deg, with province, country and whether peat is
                    present — peat being the reason these fires burn for months
  the receptors     the seven places where the air is actually measured, which is a much
                    shorter list than most people assume
  the episodes      77 smoke episodes, each with the province the model blamed, how much
                    of the smoke it attributed there, and whether the direction agreed
                    with the observed bearing

Left out: peat DEPTH. grid.json carries `peat_m`, documented as metres, whose median is
263 and maximum 688. Tropical peat domes reach about twenty metres, so the values are
centimetres under a metre label — dividing by 100 gives p5 1.5 m, median 2.6 m, max
6.9 m, which is textbook for Indonesian peatland. The model is a tree ensemble and is
invariant to a monotone rescale of a feature, so no published score is affected, but a
page that prints "263 m of peat" is publishing nonsense. Until the unit is confirmed
against the PEATGRIDS record this exports peat PRESENCE, which is true either way.

    python3 cases/fire-haze/pipeline/plain_extract.py
"""

from __future__ import annotations

import collections
import json
import pathlib

CASE = pathlib.Path(__file__).resolve().parent.parent
PUB = CASE / "web/public/data"
OUT = CASE / "web/src/data/plain.json"

# A province needs a few episodes before a mean agreement over them means anything.
MIN_EPISODES = 3


def main() -> int:
    grid = json.loads((PUB / "grid.json").read_text())
    days = json.loads((PUB / "days.json").read_text())
    rec = json.loads((PUB / "receptors.json").read_text())
    art = json.loads((CASE / "web/src/data/article.json").read_text())

    ep = days["episodes"]
    NO_SOURCE = "no attributable source"

    # ── per-province attribution, from the episodes ────────────────────────────
    blamed = collections.Counter(e["top_province"] for e in ep)
    agree: dict[str, list[float]] = collections.defaultdict(list)
    share: dict[str, list[float]] = collections.defaultdict(list)
    for e in ep:
        agree[e["top_province"]].append(e["top_agreement"])
        share[e["top_province"]].append(e["top_share"])
    prov = {}
    for p, n in blamed.items():
        if p == NO_SOURCE:
            continue
        a = agree[p]
        prov[p] = {
            "n": n,
            # Only meaningful over several episodes; below that the page shows the count
            # and withholds the average rather than printing a mean of one.
            "agreement": round(sum(a) / len(a), 3) if len(a) >= MIN_EPISODES else None,
            "share": round(sum(share[p]) / len(share[p]), 3),
        }

    # ── the grid, thinned to what a page-width map needs ──────────────────────
    cells = []
    for (lat, lon), pv, ctry, peat in zip(
            grid["cells"], grid["province"], grid["country"], grid["peat_m"]):
        cells.append([round(lat, 3), round(lon, 3), pv, ctry, 1 if peat else 0])

    # ── receptors: where the air is actually measured ──────────────────────────
    recs = []
    for key, r in rec["receptors"].items():
        recs.append({
            "id": key,
            "name": key.replace("_", " ").title(),
            "lat": r["lat"], "lon": r["lon"],
            "country": r.get("country"), "tier": r.get("tier"),
            "n_episodes": sum(1 for e in ep if e["receptor"] == key),
        })
    recs.sort(key=lambda r: -r["n_episodes"])

    out = {
        "vintage": art["vintage"],
        "deg": grid["deg"],
        "bbox": grid["bbox"],
        "n_cells": len(cells),
        "n_peat_cells": sum(1 for c in cells if c[4]),
        "cells": cells,
        "provinces": prov,
        "min_episodes": MIN_EPISODES,
        "receptors": recs,
        "episodes": [
            {"receptor": e["receptor"], "day": e["day"], "prov": e["top_province"],
             "share": round(e["top_share"], 3), "agree": round(e["top_agreement"], 3),
             "anchor": bool(e["anchor"])}
            for e in sorted(ep, key=lambda x: x["day"])
        ],
        "n_episodes": len(ep),
        "no_source_label": NO_SOURCE,
        # the honest coverage limit, quoted from the record rather than paraphrased
        "unmonitored_note": rec.get("unmonitored_note"),
        "n_rejected_sources": len(rec.get("rejected", {})),
        # the published skill, so the plain page cannot drift from the technical one
        "traj": art["traj"],
        "published": art["published"],
    }
    OUT.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False) + "\n")
    print(f"[plain] {len(cells)} cells ({out['n_peat_cells']} with peat), "
          f"{len(recs)} receptors, {len(ep)} episodes")
    for p, v in sorted(prov.items(), key=lambda kv: -kv[1]["n"]):
        a = "—" if v["agreement"] is None else f"{v['agreement']:.2f}"
        print(f"           {p:26} n={v['n']:2}  agreement {a}")
    print(f"[plain] {OUT.relative_to(CASE)}  {OUT.stat().st_size / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
