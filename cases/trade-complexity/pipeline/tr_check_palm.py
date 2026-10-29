"""Question 3: TR-3a, and TR-3b (scored once, on GAPKI's 2026 figures, in early 2027).

    python3 -I pipeline/tr_check_palm.py TR-3a|TR-3b

TR-3b reads data/revamp/inputs/gapki_2026/figures.json when it exists ({"exports": Mt, "domestic": Mt,
"biodiesel": Mt, "restated": {"2024": [exports, domestic], "2025": [...], "biodiesel_2025": Mt}, "source": ...});
until then its record says it is pending.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402
import tr_rules as R  # noqa: E402


def compute_tr3a(exp6) -> dict:
    """exp6: (t, i, k, v, q, nq, n) HS6 exports summed over partners. Yearly refined share on quantities (tonnes);
    window means of the three yearly shares."""
    out = {}
    for name, code in (("IDN", tc.BACI_IDN), ("MYS", tc.BACI_MYS)):
        d = exp6[(exp6.i == code) & exp6.k.isin([tc.CPO, tc.OTHER_PALM])]
        yearly = {}
        for t, g in d.groupby("t"):
            q = g.set_index("k").q
            if tc.CPO in q.index and tc.OTHER_PALM in q.index:
                yearly[int(t)] = R.refined_share(float(q[tc.CPO]), float(q[tc.OTHER_PALM]))
        w = {k: [yearly[y] for y in range(tc.TR3A[k][0], tc.TR3A[k][1] + 1) if y in yearly]
             for k in ("before", "after")}
        if any(len(v) != 3 for v in w.values()):
            raise ValueError(f"{name}: a window year lacks a quantity for 151110 or 151190")
        out[name] = {"yearly": yearly, "before": sum(w["before"]) / 3, "after": sum(w["after"]) / 3,
                     "delta": sum(w["after"]) / 3 - sum(w["before"]) / 3}
    r = R.tr3a_outcome(out["IDN"]["delta"], out["MYS"]["delta"], tc.TR3A["idn_min"], tc.TR3A["beyond"],
                       tc.TR3A["malaysia"], tc.TR3A["none"])
    return {**r, "by_exporter": out}


def run_tr3a(tr1b_status: str | None) -> dict:
    import pandas as pd
    import tr_bps_data as bd
    e = pd.read_parquet(tc.DERIVED / "baci_hs92" / "exp6.parquet")
    r = compute_tr3a(e)
    pv = e.assign(q=e.v)              # values in place of volumes (reported)
    try:
        rv = compute_tr3a(pv)
        values = {"status": rv["status"], "delta_idn": rv["delta_idn"], "delta_mys": rv["delta_mys"], "D": rv["D"]}
    except ValueError as err:
        values = {"not computed": str(err)}
    missing_q = {name: float(e[(e.i == c) & e.k.isin([tc.CPO, tc.OTHER_PALM]) & (e.nq < e.n)].v.sum() /
                             e[(e.i == c) & e.k.isin([tc.CPO, tc.OTHER_PALM])].v.sum())
                 for name, c in (("IDN", tc.BACI_IDN), ("MYS", tc.BACI_MYS))}
    bps = {}
    try:
        for y in range(2019, 2024):
            c = bd.annual("X", (tc.CPO,), [y], "netweight_kg")[y]
            o = bd.annual("X", (tc.OTHER_PALM,), [y], "netweight_kg")[y]
            bps[y] = R.refined_share(c, o) if c is not None and o is not None and (c + o) else None
    except FileNotFoundError as err:
        bps = {"not available": str(err)}
    return tc.record(
        "TR-3a", "Did the 2011 duty change tilt palm exports toward refined oil, against Malaysia?",
        "BACI HS92 export quantities (tonnes) of 151110 and 151190, exporters Indonesia (360) and Malaysia (458). "
        "Refined share r = 151190 / (151110 + 151190), each year; window means of the three yearly shares, 2008-2010 "
        "and 2012-2014 (2011 in neither). D = delta IDN - delta MYS. Shifted toward refined oil, beyond Malaysia: delta "
        "IDN >= 15 and D >= 10. Malaysia shifted more: D <= -10. No clear difference from Malaysia: |D| < 5. Otherwise "
        "some shift beyond Malaysia's, not clear.", r["status"],
        inputs=tc.inputs_identity("bps_books", "bps_api_codes") + [{"folder": "data/revamp/derived/baci_hs92"}],
        value={"delta_idn": r["delta_idn"], "delta_mys": r["delta_mys"], "D": r["D"],
               "windows": {k: {kk: v[kk] for kk in ("before", "after")} for k, v in r["by_exporter"].items()}},
        reported={"yearly": {k: v["yearly"] for k, v in r["by_exporter"].items()}, "values_in_place_of_volumes":
                  values, "bps_split_2019_2023": bps,
                  "value_share_of_flows_without_a_quantity": missing_q},
        shown_on_page={"tr1b": tr1b_status, "page_may_show": tr1b_status == R.TR1B_LABELS[0]})


def compute_tr3b(fig: dict) -> dict:
    base = {y: tc.TR3B["base"][y] for y in (2024, 2025)}
    for y in ("2024", "2025"):
        if fig.get("restated", {}).get(y):
            base[int(y)] = tuple(fig["restated"][y])
    b2025 = fig.get("restated", {}).get("biodiesel_2025", tc.TR3B["biodiesel_2025"])
    e_base = (R.exported_share(*base[2024]) + R.exported_share(*base[2025])) / 2
    e26 = R.exported_share(fig["exports"], fig["domestic"])
    de, db = e26 - e_base, fig["biodiesel"] - b2025
    return {"status": R.tr3b_outcome(de, db, tc.TR3B["fell"], tc.TR3B["abroad"], tc.TR3B["none"],
                                     tc.TR3B["biodiesel_rise"]), "e_2026": e26, "e_base": e_base, "delta_e": de,
            "delta_b_mt": db, "base_used": base, "biodiesel_2025_used": b2025}


def run_tr3b() -> dict:
    rule = ("GAPKI's annual figures. e = exports / (exports + domestic consumption). Base: the mean of the 2024 share "
            "(29.535 and 23.859 Mt) and the 2025 share (32.343 and 24.772 Mt). delta e = e(2026) - base, in points. "
            "delta b = GAPKI's palm oil used for biodiesel in 2026 less 12.704 Mt. Where GAPKI restates a year, its "
            "later statement counts. B50 kept more palm oil at home: delta e <= -3 and delta b >= 1.5 Mt. The exported "
            "share fell, without the biodiesel rise: delta e <= -3 and delta b < 1.5. More went abroad: delta e >= +3. "
            "No measurable change: |delta e| < 1. Otherwise a small change, not clear.")
    p = tc.INPUTS / "gapki_2026" / "figures.json"
    if not p.exists():
        return tc.record("TR-3b", "Did B50 keep more palm oil at home?", rule,
                         "Pending: scored once, on GAPKI's 2026 figures, in early 2027 (decision 13)")
    fig = json.loads(p.read_text())
    r = compute_tr3b(fig)
    return tc.record("TR-3b", "Did B50 keep more palm oil at home?", rule, r["status"],
                     inputs=[{"file": str(p.relative_to(tc.CASE)), **fig}], value=r)


if __name__ == "__main__":
    for cid in sys.argv[1:]:
        {"TR-3a": lambda: run_tr3a(None), "TR-3b": run_tr3b}[cid]()
