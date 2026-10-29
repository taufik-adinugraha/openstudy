"""Question 1: TR-1b (computed first), TR-1a, TR-1c and the measurement TR-M1.

    python3 -I pipeline/tr_check_basket.py TR-1b|TR-1a|TR-1c|TR-M1

compute_* functions take plain frames and dicts (tested on synthetic data in tests/); run_* functions read the inputs
and write data/checks/<id>.json. BACI values are thousand US$ and are used only as shares (spec decision 2).
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402
import tr_rules as R  # noqa: E402

BACI92 = tc.DERIVED / "baci_hs92"


# ── shared readers ───────────────────────────────────────────────────────────────────────────────────────────
def baci_idn():
    import pandas as pd
    return pd.read_parquet(BACI92 / "idn.parquet")


def baci_iso3() -> dict[int, str]:
    import tr_complexity
    return tr_complexity.country_iso3("HS92")


def bps_partner_rows(name: str) -> dict[str, dict[int, float | None]]:
    """{normalised label: {year: US$ million}} from a parsed BPS statistics table."""
    out = {}
    for r in csv.DictReader(open(tc.INPUTS / "bps_tables" / f"{name}.csv")):
        key = norm_label(r["partner"])
        v = r["value_musd"]
        out.setdefault(key, {})[int(r["year"])] = float(v) if v not in ("", None) else None
    return out


def norm_label(s: str) -> str:
    s = re.sub(r"\d+\)?$", "", s.strip())
    return re.sub(r"\s+", " ", s).strip().lower()


BPS_LABELS = {"China": "tiongkok", "Japan": "jepang", "United States": "amerika serikat", "ASEAN": "asean",
              "Total": "jumlah"}


# ── TR-1b ────────────────────────────────────────────────────────────────────────────────────────────────────
def compute_tr1b(bx, iso3, bps_x, bps_m, brs_rows) -> dict:
    """bx: BACI rows for Indonesia (t, i, j, k, v); iso3: BACI code -> ISO3; bps_x / bps_m: {label: {year: value}};
    brs_rows: dicts (release_year, hs2, value_jan_dec_musd, nonmigas_total_musd)."""
    X = bx[bx.i == tc.BACI_IDN]
    M = bx[bx.j == tc.BACI_IDN]
    xp = X.assign(p=X.j.map(iso3)).groupby(["t", "p"]).v.sum()
    xt = X.groupby("t").v.sum()
    mp = M.assign(p=M.i.map(iso3)).groupby(["t", "p"]).v.sum()
    mt = M.groupby("t").v.sum()
    pairs = []
    for y in tc.TR1B["export_years"]:
        for name, isos in tc.TR1B_PARTNERS.items():
            num = sum(float(xp.get((y, i3), 0.0)) for i3 in isos)
            baci = 100.0 * num / float(xt[y]) if y in xt.index else None
            row, tot = bps_x.get(BPS_LABELS[name], {}).get(y), bps_x.get(BPS_LABELS["Total"], {}).get(y)
            bps = 100.0 * row / tot if (row is not None and tot) else None
            pairs.append({"id": f"exports {name} {y}", "group": "a", "baci": baci, "bps": bps})
    for y in tc.TR1B["import_years"]:
        baci = 100.0 * float(mp.get((y, "CHN"), 0.0)) / float(mt[y]) if y in mt.index else None
        row, tot = bps_m.get(BPS_LABELS["China"], {}).get(y), bps_m.get(BPS_LABELS["Total"], {}).get(y)
        bps = 100.0 * row / tot if (row is not None and tot) else None
        pairs.append({"id": f"imports China {y}", "group": "b", "baci": baci, "bps": bps})
    nonmig = X[~X.k.str.startswith(tc.MIGAS)]
    for y in tc.TR1B["chapter_release_years"]:
        rel = sorted((r for r in brs_rows if int(r["release_year"]) == y),
                     key=lambda r: -float(r["value_jan_dec_musd"]))[:tc.TR1B["top"]]
        ny = nonmig[nonmig.t == y]
        tot = float(ny.v.sum())
        for r in rel:
            ch = r["hs2"]
            baci = 100.0 * float(ny[ny.k.str[:2] == ch].v.sum()) / tot if tot else None
            bps = 100.0 * float(r["value_jan_dec_musd"]) / float(r["nonmigas_total_musd"])
            pairs.append({"id": f"non-oil-and-gas chapter {ch} {y}", "group": "c", "baci": baci, "bps": bps})
    out = R.tr1b_outcome(pairs, tc.TR1B["n_pairs"], tc.TR1B["pass_pairs"], tc.TR1B["tol_pts"])
    out["pairs"] = pairs
    return out


def run_tr1b() -> dict:
    import tr_bps_data as bd
    bx = baci_idn()
    iso3 = baci_iso3()
    brs_rows = list(csv.DictReader(open(tc.INPUTS / "bps_brs" / "top10_nonmigas.csv")))
    r = compute_tr1b(bx, iso3, bps_partner_rows("exports_by_destination"), bps_partner_rows("imports_by_origin"),
                     brs_rows)
    # reported: India's export share from BPS's records where they reach, beside BACI's
    india = {}
    try:
        years = [y for y in range(2011, 2025)]
        by, _ = bd.exports_by_partner(years)
        X = bx[bx.i == tc.BACI_IDN]
        xt = X.groupby("t").v.sum()
        xin = X[X.j.map(iso3) == "IND"].groupby("t").v.sum()
        for y in years:
            tot = sum(by.get(y, {}).values())
            if tot:
                india[y] = {"bps_pct": 100.0 * by[y].get("IND", 0.0) / tot,
                            "baci_pct": 100.0 * float(xin.get(y, 0.0)) / float(xt[y]) if y in xt.index else None}
    except FileNotFoundError as e:
        india = {"not available": str(e)}
    return tc.record(
        "TR-1b", "Do BACI's shares agree with BPS's, though its levels do not?",
        "Pairs of BACI and BPS shares, in percentage points: (a) China, Japan, the United States and ASEAN as shares "
        "of all exports, 2002-2024 (92 pairs); (b) China as a share of all imports, 2017-2024 (8); (c) the five largest "
        "HS2 chapters of non-oil-and-gas exports in BPS's release for December of 2015, 2020 and 2024, as shares of "
        "non-oil-and-gas exports (in BACI, all exports less HS 2709-2711) (15). BACI's shares agree with BPS's: at "
        "least 104 of the 115 pairs differ by 2 points or less. Otherwise BACI's shares differ from BPS's, with every "
        "pair that differs.", r["status"],
        inputs=tc.inputs_identity("bps_tables", "bps_brs", "bps_books", "bps_api_chapters") +
        [{"folder": "data/revamp/derived/baci_hs92"}],
        value={"n_agree": r["n_agree"], "n_pairs": r["n_pairs"], "differing": r["differing"],
               "missing": r["missing"]},
        reported={"pairs": r["pairs"], "india_export_share": india,
                  "decides": "If it passes, TR-1a, TR-3a and TR-5a are shown and the page may draw Indonesia's "
                             "structure from BACI as shares; if it fails, the page draws no Indonesian share from "
                             "BACI (spec, 'What TR-1b decides')."},
        conventions=["China is BACI 156; Hong Kong, Macao and Taiwan are separate partners (D-P3)",
                     "ASEAN in BACI: the nine other members by ISO3", "BPS shares: the partner row over the "
                     "table's 'Jumlah' row", "chapter shares in BACI exclude HS 2709-2711 from the chapter and the "
                     "total"])


# ── TR-1a ────────────────────────────────────────────────────────────────────────────────────────────────────
def stage_frame(exp6, bec_map: dict[str, str]):
    """exp6: (t, k, v, q) Indonesia's HS92 exports; adds 'stage' by BEC Rev.4."""
    groups = (tc.BEC_RAW, tc.BEC_PROCESSED, tc.BEC_FINISHED)
    return exp6.assign(stage=exp6.k.map(lambda k: R.stage_of(bec_map.get(k), *groups)))


def window_shares(staged, years, measure="v") -> dict:
    w = staged[staged.t.between(*years)]
    by = {s: float(w[w.stage == s][measure].fillna(0.0).sum()) for s in
          ("raw", "processed", "finished", "bec7", "unmapped")}
    tot = sum(by.values())
    return {"by_stage": by, "S": R.tr1a_share(by), "finished_pct": 100.0 * by["finished"] / tot,
            "bec7_pct": 100.0 * by["bec7"] / tot, "unmapped_pct": 100.0 * by["unmapped"] / tot}


def compute_tr1a(exp6, bec_map) -> dict:
    st = stage_frame(exp6, bec_map)
    a = window_shares(st, tc.TR1A["before"])
    b = window_shares(st, tc.TR1A["after"])
    d = b["S"] - a["S"]
    return {"status": R.tr1a_outcome(d, tc.TR1A["toward"], tc.TR1A["raw"], tc.TR1A["none"]), "delta_pts": d,
            "before": a, "after": b, "staged": st}


def bec5_stage(desc: str) -> str:
    """BEC5 leaf description 'sector |Goods|End use|Primary or Processed|durability' -> raw/processed/finished."""
    parts = [p.strip().lower() for p in desc.split("|")]
    prim = "primary" in parts
    proc = "processed" in parts
    end = next((p for p in parts if p in ("intermediate consumption", "final consumption",
                                          "gross fixed capital formation")), "")
    if prim:
        return "raw"
    if end == "intermediate consumption":
        return "processed"
    if end in ("final consumption", "gross fixed capital formation") or proc:
        return "finished"
    return "unmapped"


def run_tr1a(tr1b_status: str | None) -> dict:
    import pandas as pd
    bx = baci_idn()
    exp6 = bx[bx.i == tc.BACI_IDN].groupby(["t", "k"], as_index=False)[["v", "q"]].sum()
    bec = {r["hs6"]: r["bec"] for r in csv.DictReader(open(tc.INPUTS / "concordances" / "hs92_bec4.csv"))}
    r = compute_tr1a(exp6, bec)
    st = r.pop("staged")
    yearly = {int(t): window_shares(st, (t, t)) for t in sorted(st.t.unique())}
    tonnes = {"before": window_shares(st, tc.TR1A["before"], "q"), "after": window_shares(st, tc.TR1A["after"], "q"),
              "note": "BACI quantities are missing for some flows; those flows are left out of the tonnes shares"}
    tonnes["q_missing_value_share"] = {
        w: float(st[st.t.between(*tc.TR1A[w]) & st.q.isna()].v.sum() / st[st.t.between(*tc.TR1A[w])].v.sum())
        for w in ("before", "after")}
    # BEC5 on BACI HS12, 2012-2014 against 2022-2024 (reported)
    bec5 = {}
    p12 = tc.DERIVED / "baci_hs12" / "exp6.parquet"
    if p12.exists():
        e12 = pd.read_parquet(p12)
        e12 = e12[e12.i == tc.BACI_IDN]
        hs12 = {r["hs12"]: r["bec5"] for r in csv.DictReader(open(tc.INPUTS / "concordances" / "hs12_bec5.csv"))}
        desc = {r["code"]: r["description"] for r in csv.DictReader(open(tc.INPUTS / "concordances" / "bec5_codes.csv"))}
        e12 = e12.assign(stage=e12.k.map(lambda k: bec5_stage(desc.get(hs12.get(k, ""), "")) if k in hs12
                                        else "unmapped"))
        for w in ("bec5_before", "bec5_after"):
            bec5[w] = window_shares(e12, tc.TR1A[w])
        bec5["rule"] = ("BEC5 attributes from UNSD's code descriptions: Primary -> raw; Processed for intermediate "
                        "consumption -> processed; final consumption or capital formation -> finished")
    shown = {"tr1b": tr1b_status, "page_may_show": tr1b_status == R.TR1B_LABELS[0]}
    return tc.record(
        "TR-1a", "Did processed and finished goods take a larger share of exports?",
        "BACI HS92 exports of Indonesia on BEC Rev.4 stages (WITS HS 1988/92 -> BEC). S = processed plus finished / "
        "all exports on each window's summed values, 2000-2002 and 2022-2024; delta = S(2022-24) - S(2000-02) in "
        "points. Moved toward processed and finished goods: delta >= +10. Moved toward raw goods: delta <= -10. No "
        "clear change: |delta| < 5. Otherwise a small shift, not clear.", r["status"],
        inputs=tc.inputs_identity("concordances") + [{"folder": "data/revamp/derived/baci_hs92"}],
        value={"delta_pts": r["delta_pts"], "S_2000_2002": r["before"]["S"], "S_2022_2024": r["after"]["S"],
               "bec7_and_unmapped": {"2000_2002": [r["before"]["bec7_pct"], r["before"]["unmapped_pct"]],
                                     "2022_2024": [r["after"]["bec7_pct"], r["after"]["unmapped_pct"]]}},
        reported={"finished_alone": {"2000_2002": r["before"]["finished_pct"], "2022_2024": r["after"]["finished_pct"]},
                  "tonnes": tonnes, "yearly_1995_2024": yearly, "bec5_on_hs12": bec5},
        shown_on_page=shown)


# ── TR-1c ────────────────────────────────────────────────────────────────────────────────────────────────────
def compute_tr1c(baci_dest: dict[str, float], baci_chap: dict[str, float], bps_dest: dict[str, float],
                 bps_chap: dict[str, float]) -> dict:
    """All values in US$ over 2022-2024. Gaps = BACI - BPS over the union of keys."""
    gd = {k: baci_dest.get(k, 0.0) - bps_dest.get(k, 0.0) for k in set(baci_dest) | set(bps_dest)}
    gc = {k: baci_chap.get(k, 0.0) - bps_chap.get(k, 0.0) for k in set(baci_chap) | set(bps_chap)}
    G = sum(baci_dest.values()) - sum(bps_dest.values())
    out = R.tr1c_outcome(gd, gc, G, tc.TR1C["share"])
    out["gaps_by_destination"], out["gaps_by_chapter"] = gd, gc
    out["G_by_chapter_view"] = sum(baci_chap.values()) - sum(bps_chap.values())
    return out


def run_tr1c() -> dict:
    import tr_bps_data as bd
    years = tc.TR1C["years"]
    bx = baci_idn()
    iso3 = baci_iso3()
    X = bx[(bx.i == tc.BACI_IDN) & bx.t.isin(years)]
    bd_dest = (X.assign(p=X.j.map(iso3).fillna("BACI:" + X.j.astype(str))).groupby("p").v.sum() * 1000).to_dict()
    bd_chap = (X.groupby(X.k.str[:2]).v.sum() * 1000).to_dict()
    try:
        dest_y, unmatched = bd.exports_by_partner(years)
        chap_y = bd.by_chapter("X", years)
    except FileNotFoundError as e:
        return tc.record("TR-1c", "Where does BACI's export excess over BPS sit?", RULE_1C,
                         "Not run: BPS's records by destination and chapter cannot be had for all three years",
                         missing=str(e))
    if not all(dest_y.get(y) and chap_y.get(y) for y in years):
        return tc.record("TR-1c", "Where does BACI's export excess over BPS sit?", RULE_1C,
                         "Not run: BPS's records by destination and chapter cannot be had for all three years",
                         have={"destination": [y for y in years if dest_y.get(y)],
                               "chapter": [y for y in years if chap_y.get(y)]})
    bps_dest, bps_chap = {}, {}
    for y in years:
        for k, v in dest_y[y].items():
            bps_dest[k] = bps_dest.get(k, 0.0) + v
        for k, v in chap_y[y].items():
            bps_chap[k] = bps_chap.get(k, 0.0) + v
    try:
        r = compute_tr1c(bd_dest, bd_chap, bps_dest, bps_chap)
    except ValueError as e:                     # the question assumes an excess; without one the rule has no answer
        return tc.record("TR-1c", "Where does BACI's export excess over BPS sit?", RULE_1C,
                         "Not scored: BACI's 2022-2024 total does not exceed BPS's, which the rule assumes; the lead "
                         "decides by a dated amendment", why=str(e),
                         value={"G_usd": sum(bd_dest.values()) - sum(bps_dest.values())},
                         inputs=tc.inputs_identity("bps_books", "bps_api_chapters", "bps_partners"))
    each = {}
    for y in years:
        Xy = X[X.t == y]
        dy = (Xy.assign(p=Xy.j.map(iso3).fillna("BACI:" + Xy.j.astype(str))).groupby("p").v.sum() * 1000).to_dict()
        cy = (Xy.groupby(Xy.k.str[:2]).v.sum() * 1000).to_dict()
        try:
            each[y] = compute_tr1c(dy, cy, dest_y[y], chap_y[y])
            for k in ("gaps_by_destination", "gaps_by_chapter"):
                each[y].pop(k)
        except ValueError as e:
            each[y] = {"not computed": str(e)}
    return tc.record(
        "TR-1c", "Where does BACI's export excess over BPS sit?", RULE_1C, r["status"],
        inputs=tc.inputs_identity("bps_books", "bps_api_chapters", "bps_partners") +
        [{"folder": "data/revamp/derived/baci_hs92"}],
        value={"G_usd": r["G"], "by_destination": r["by_destination"], "by_chapter": r["by_chapter"],
               "G_by_chapter_view_usd": r["G_by_chapter_view"]},
        reported={"each_year": each, "singapore_gap_usd": r["gaps_by_destination"].get("SGP"),
                  "gaps_by_destination": r["gaps_by_destination"], "gaps_by_chapter": r["gaps_by_chapter"],
                  "bps_partner_labels_unmatched": unmatched},
        conventions=["BPS 2022: the 2023 annual book's tables by country and by HS2 (the latest book holding 2022); "
                     "2023-2024: the WebAPI's chapter records summed over ports", "the largest gaps are the largest "
                     "values of BACI - BPS", "naming where the records differ says nothing about why"])


RULE_1C = ("2022-2024, summed. By destination: BACI's exports to a country less BPS's (BPS's records summed over all "
           "codes). By chapter: BACI's exports in an HS2 chapter less BPS's. G is BACI's total less BPS's. "
           "Concentrated: the three largest gaps by destination, or the three largest by chapter, add up to at least "
           "two-thirds of G. Otherwise spread. Not run if BPS's records by destination and chapter cannot be had for "
           "all three years.")


# ── TR-M1 ────────────────────────────────────────────────────────────────────────────────────────────────────
def run_trm1() -> dict:
    import tr_bps_data as bd
    bx = bps_partner_rows("exports_by_destination")
    bm = bps_partner_rows("imports_by_origin")
    xs = {y: 100.0 * v / bx["jumlah"][y] for y, v in bx.get("tiongkok", {}).items()
          if v is not None and bx["jumlah"].get(y)}
    ms = {y: 100.0 * v / bm["jumlah"][y] for y, v in bm.get("tiongkok", {}).items()
          if v is not None and bm["jumlah"].get(y)}
    src_m = {y: "statistics table MTAzNiMx" for y in ms}
    try:                                   # imports before 2017: the annual books' table by country of origin
        b = bd.book("m_country")
        for y in sorted(set(b.year)):
            if y >= 2017:
                continue
            rows = bd._pick_book_rows(b, y, kind="m_country")
            tot = rows[rows.code == "TOTAL"].value_usd
            cn = rows[rows.code == "CN"].value_usd
            if len(tot) and len(cn) and float(tot.iloc[0]):
                ms[y] = 100.0 * float(cn.iloc[0]) / float(tot.iloc[0])
                src_m[y] = f"annual book {int(rows.book_year.iloc[0])}, table 1"
    except FileNotFoundError:
        pass

    def window(s, ys):
        have = [y for y in ys if y in s]
        return {"years": have, "mean_pct": sum(s[y] for y in have) / len(have) if have else None}
    first_m = sorted(ms)[:3]
    return tc.record(
        "TR-M1", "The shift to China (a measurement, not judged)",
        "China's share of Indonesia's exports and imports, BPS, 2000-2002 against 2023-2025. Imports start with BPS's "
        "own first year if BPS gives none before 2017.", "Measured",
        inputs=tc.inputs_identity("bps_tables", "bps_books"),
        value={"exports": {"first": window(xs, (2000, 2001, 2002)), "last": window(xs, (2023, 2024, 2025))},
               "imports": {"first": window(ms, first_m), "last": window(ms, (2023, 2024, 2025))}},
        reported={"exports_by_year": xs, "imports_by_year": ms, "imports_source_by_year": src_m},
        notes=["BPS's destination table leaves China blank for 2000-2001; the export window then holds the years "
               "the table gives", "imports: BPS's own first three years in its tables and annual books"])


if __name__ == "__main__":
    for cid in sys.argv[1:]:
        {"TR-1b": run_tr1b, "TR-1a": lambda: run_tr1a(None), "TR-1c": run_tr1c, "TR-M1": run_trm1}[cid]()
