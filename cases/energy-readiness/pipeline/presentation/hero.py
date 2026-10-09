"""Display only · the dashboard's opening map: the three parts of readiness, one after another, on every regency.

Each frame colours the 2024 regencies by one part's score, in five equal bins of the 0-100 scale (the same bins
the explorer map uses), each part in its own colour; the last frame outlines the regencies that are strong on one
part and weak on another (figures added after the results, shown, not tested). The caption's numbers and the
table are read here from the exported rows. Outside the freeze; computes nothing a check depends on.

Output: web/src/data/hero.json (bins per regency, counts per bin, the caption's numbers), imported by the page.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402

WEB = config.ROOT / "web" / "src" / "data"
EDGES = [20, 40, 60, 80]          # bins 1-5: under 20, 20-40, 40-60, 60-80, 80 and over


def bin_of(v) -> int:
    if v is None:
        return 0
    return 1 + sum(v >= e for e in EDGES)


def main() -> None:
    regs = json.loads((WEB / "regencies.json").read_text())
    summ = json.loads((WEB / "summary.json").read_text())
    split = summ["after"]["parts"]["split_2024"]
    bins, counts = {}, {p: [0] * 6 for p in "ABC"}
    for r in regs:
        p24 = r["parts"].get("2024")
        b = [bin_of(p24[p]) if p24 else 0 for p in "ABC"]
        bins[r["code"]] = b
        for p, k in zip("ABC", b):
            counts[p][k] += 1
    scored = sum(1 for r in regs if r["parts"].get("2024"))
    names = {r["code"]: r for r in regs}
    examples = []
    for code in split["codes"]:
        r = names[code]
        p = r["parts"]["2024"]
        w = split["which"][code]          # the parts that put it in the count, by the count's own rule
        hi = max(w["strong"], key=lambda k: p[k])
        lo = min([k for k in w["weak"] if k != hi], key=lambda k: p[k])
        examples.append({"code": code, "name": r["name"], "province_name": r["province_name"], "parts": p,
                         "strong": hi, "weak": lo, "gap": p[hi] - p[lo]})
    examples.sort(key=lambda e: e["gap"], reverse=True)
    rec = {
        "year": 2024, "edges": EDGES, "bins": bins, "split": split["codes"], "split_rule": split["rule"],
        "counts": {p: {"no_data": c[0], "bins": c[1:]} for p, c in counts.items()}, "scored": scored,
        "summary": {
            "A_under_20": counts["A"][1], "C_80_plus": counts["C"][5], "B_middle": counts["B"][2] + counts["B"][3]
            + counts["B"][4], "split": split["n"], "of": split["of"], "rho": summ["after"]["parts"]["2024"]},
        "examples": examples[:12],
        "frames": [{"id": p, "label": summ["parts"][p]["name"]} for p in "ABC"]
                  + [{"id": "S", "label": "Strong on one, weak on another"}],
    }
    (WEB / "hero.json").write_text(json.dumps(rec, separators=(",", ":"), ensure_ascii=False))
    print(f"  [hero] {scored} regencies; A under 20: {counts['A'][1]}; C 80+: {counts['C'][5]}; split {split['n']}; "
          f"{(WEB / 'hero.json').stat().st_size / 1e3:.0f} KB")


if __name__ == "__main__":
    main()
