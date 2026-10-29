"""Question 5: TR-5a, TR-5b (runs only with the UN's written permission) and the measurement TR-M3.

    python3 -I pipeline/tr_check_goods.py TR-5a|TR-5b|TR-M3
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402
import tr_rules as R  # noqa: E402

CODES = {"IDN": tc.BACI_IDN, "MYS": 458, "VNM": 704, "THA": 764, "PHL": 608}


def sitc_frame(exp6, hs_sitc: dict[str, str]):
    return exp6.assign(sitc=exp6.k.map(hs_sitc).fillna(""))


def shares(staged, code: int, t: int | tuple) -> dict:
    d = staged[(staged.i == code) & (staged.t.between(*t) if isinstance(t, tuple) else staged.t == t)]
    tot = float(d.v.sum())
    manuf = float(d[d.sitc.map(R.sitc_manufactures)].v.sum())
    div67 = float(d[d.sitc.str.startswith("67")].v.sum())
    return {"manufactures_pct": 100.0 * manuf / tot, "without_67_pct": 100.0 * (manuf - div67) / tot,
            "div67_pct": 100.0 * div67 / tot, "unmapped_pct": 100.0 * float(d[d.sitc == ""].v.sum()) / tot}


def compute_tr5a(staged, wdi_idn: dict[int, float]) -> dict:
    ours = {y: shares(staged, tc.BACI_IDN, y)["manufactures_pct"] for y in tc.TR5A["gate_years"]}
    gate = R.tr5a_gate(ours, wdi_idn, tc.TR5A["gate_years"], tc.TR5A["gate_pts"])
    if not gate["passes"]:
        return {"status": R.TR5A_LABELS[3], "gate": gate, "ours": ours}
    a = shares(staged, tc.BACI_IDN, tc.TR5A["first"])["without_67_pct"]
    b = shares(staged, tc.BACI_IDN, tc.TR5A["last"])["without_67_pct"]
    return {"status": R.tr5a_outcome(b - a, tc.TR5A["rose"], tc.TR5A["fell"]), "gate": gate, "ours": ours,
            "m_2012": a, "m_2024": b, "delta_pts": b - a}


def run_tr5a(tr1b_status: str | None) -> dict:
    import pandas as pd
    e = pd.read_parquet(tc.DERIVED / "baci_hs92" / "exp6.parquet")
    hs_sitc = {r["from"]: r["to"] for r in csv.DictReader(open(tc.INPUTS / "concordances" / "hs92_sitc3.csv"))}
    wdi = {}
    for r in csv.DictReader(open(tc.INPUTS / "wdi" / "manf_share.csv")):
        wdi.setdefault(r["iso3"], {})[int(r["year"])] = float(r["pct"])
    st = sitc_frame(e, hs_sitc)
    r = compute_tr5a(st, wdi.get("IDN", {}))
    peers = {iso: {"2012": shares(st, c, 2012), "2024": shares(st, c, 2024),
                   "wdi": {y: wdi.get(iso, {}).get(y) for y in (2012, 2024)}} for iso, c in CODES.items()}
    w1, w2 = tc.TR5A["windows"]
    windows = {"2011_2013": shares(st, tc.BACI_IDN, w1), "2022_2024": shares(st, tc.BACI_IDN, w2)}
    d24 = st[(st.i == tc.BACI_IDN) & (st.t == 2024) & st.sitc.str.startswith("67")]
    chain67 = float(d24[d24.k.str.startswith(tc.NICKEL_CHAIN)].v.sum()) / float(d24.v.sum()) if len(d24) else None
    return tc.record(
        "TR-5a", "Is Indonesia's rising 'manufactures' share mostly iron and steel?",
        "BACI HS92 exports of Indonesia, Viet Nam, Thailand, Malaysia and the Philippines, mapped to SITC Rev.3 (WITS HS "
        "1988/92 -> SITC Rev.3). Manufactures: SITC sections 5-8 less division 68. Gate: Indonesia's manufactures share "
        "within 3 points of WDI's TX.VAL.MANF.ZS.UN in every year 2012-2024 that WDI reports; if not, not run, with the "
        "gaps. m = (manufactures less division 67) / all exports; delta = m2024 - m2012. Finished goods rose too: "
        "delta >= +3. Without iron and steel, the share fell: delta <= -3. Otherwise without iron and steel, no clear "
        "rise.", r["status"], inputs=tc.inputs_identity("concordances", "wdi") +
        [{"folder": "data/revamp/derived/baci_hs92"}],
        value={k: r[k] for k in ("gate", "m_2012", "m_2024", "delta_pts") if k in r},
        reported={"ours_with_67_by_year": r["ours"], "peers": peers, "windows": windows,
                  "nickel_chain_part_of_division_67_2024": chain67},
        shown_on_page={"tr1b": tr1b_status, "page_may_show": tr1b_status == R.TR1B_LABELS[0]})


def run_tr5b() -> dict:
    p = tc.INPUTS / "un_comtrade_permission" / "permission.json"
    rule = ("Runs only if the UN grants written permission to use reporter-level Comtrade data (decision 3). Ratio: "
            "China's reported exports to Indonesia (FOB) / Indonesia's reported imports from China (BPS, CIF / 1.05), "
            "chapters 61, 62 and 64 together, and 84 and 85 as the control, each year 2012-2025. The records diverge "
            "for clothing and footwear: in at least 3 of 2021-2025 the ratio is above 1.5 and at least 0.3 above the "
            "control's. Otherwise no larger gap than for machinery.")
    if not p.exists():
        return tc.record("TR-5b", "Do China's records of clothing and footwear shipped to Indonesia exceed Indonesia's "
                                  "records of receiving them, more than for machinery?", rule,
                         "Not run: no written permission from the UN (decision 3)")
    raise SystemExit("TR-5b: permission recorded, but its data step is not written; it needs an amendment naming "
                     "the source of China's reported exports")


def run_trm3() -> dict:
    import tr_bps_data as bd
    w1, w2 = (2017, 2018, 2019), (2022, 2023, 2024)
    groups = {"clothing (61, 62)": tc.CLOTHING, "fibres, yarn and fabric (50-60)": tc.FIBRES,
              "footwear (64)": tc.FOOTWEAR}
    out = {}
    for flow in ("X", "M"):
        ch = bd.by_chapter(flow, w1 + w2)
        for g, chs in groups.items():
            yearly = {y: sum(v for c, v in ch[y].items() if c in chs) for y in w1 + w2 if ch.get(y)}
            m1 = sum(yearly[y] for y in w1 if y in yearly) / 3 if all(y in yearly for y in w1) else None
            m2 = sum(yearly[y] for y in w2 if y in yearly) / 3 if all(y in yearly for y in w2) else None
            out[f"{'exports' if flow == 'X' else 'imports'}: {g}"] = {"yearly_usd": yearly, "mean_2017_2019": m1,
                                                                   "mean_2022_2024": m2}
    return tc.record("TR-M3", "Clothing exports and recorded clothing imports (a measurement, not judged)",
                     "BPS, chapters 61 and 62, 2017-2019 against 2022-2024, with fibres, yarn and fabric (50-60) and "
                     "footwear (64) beside.", "Measured", inputs=tc.inputs_identity("bps_books", "bps_api_chapters"),
                     value=out)


if __name__ == "__main__":
    for cid in sys.argv[1:]:
        {"TR-5a": lambda: run_tr5a(None), "TR-5b": run_tr5b, "TR-M3": run_trm3}[cid]()
