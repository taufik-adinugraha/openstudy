"""Score every check and measurement the spec allows now, in the spec's order (Q4-5 integrity first).

    python3 -I pipeline/revamp_score.py            # all of them, in order
    python3 -I pipeline/revamp_score.py Q4-5 ...   # named ones (order kept)

Reads only the frozen national and province figures (WebAPI vintage up to BRS No. 80/08/Th. XXIX and the BRS PDFs),
PIP version 20260922_2021_01_02_PROD, March 2024 regency P0 (Q5-5) and the saved research sources. It never reads the
held-out data. Each check writes data/checks/<id>.json; the log shows only the outcome label.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402
import revamp_pip as pip  # noqa: E402
import revamp_rules as rr  # noqa: E402
import revamp_tables as rt  # noqa: E402

TABLES = rc.INPUTS / "bps_tables"
BRSV = rc.INPUTS / "brs_values"
NAT_VARS = {183: "count_million", 184: "p0", 182: "line", 198: "P1", 199: "P2"}
PROV_VARS = {185: "count_thousand", 192: "p0", 195: "line"}
RESULTS = {}


def tables_ref(*names) -> list[dict]:
    out = [rc.source_ref(TABLES / n) for n in names]
    man = rc.read_json(TABLES / "manifest.json", {})
    out.append({"bps_tables_manifest": rc.rel(TABLES / "manifest.json"), "sources": len(man.get("sources", [])),
                "vars": {k: {"title": v.get("title"), "last_update": v.get("last_update")}
                         for k, v in (man.get("vars") or {}).items()}})
    return out


def brs_ref(*brs_ids) -> list[dict]:
    return [rc.source_ref(rc.RAW / "brs" / f"brs_{b}.pdf") for b in brs_ids]


def reissue_note(*brs_ids) -> dict:
    """Amendment 1, item 6: for a re-issued BRS among a record's sources, both copies' SHA-256 and whether any value
    this pipeline reads differs between them."""
    r = rc.read_json(BRSV / "reissued.json", {}).get("brs", {})
    out = {}
    for b in map(str, brs_ids):
        v = r.get(b)
        if v and not v.get("identical"):
            out[b] = {"round": v["round"], "earlier_copy_sha256": v["earlier_sha256"],
                      "reissued_copy_sha256": v["reissued_sha256"], "read_from": "the re-issued copy",
                      "values_that_differ": sorted(v["values_that_differ"])}
    return out


def rd(year: int, month: int) -> str:
    return f"{year}-{month:02d}"


ROUND_MONTH = {"March": 3, "September": 9}
# var 295 falls 14.0% from December 2020 to January 2021 and stays lower: a likely break of method or sample, which
# the API's metadata does not explain (docs/elnino-rice/research/prices.md, section 2.1 and open question 1)
RICE_BREAK = (2021, 1)


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Q4-5 · integrity (with Amendment 1, items 1, 2 and 6)
def classify(api: float, printed: str) -> str:
    if printed in ("–", "-"):
        return "the WebAPI holds 0 where the BRS prints a dash (no rural area)" if api == 0 else \
            "the BRS prints a dash where the WebAPI holds a value"
    txt = repr(float(api))
    api_dec = len(txt.split(".")[1].rstrip("0")) if "." in txt else 0
    pdec = len(printed.split(",")[1]) if "," in printed else 0
    pv = float(printed.replace(",", "."))
    if api_dec < pdec and abs(pv - api) < 10 ** (-api_dec) - 1e-12:
        return "the WebAPI carries fewer decimals than the BRS prints (within one unit of its last place)"
    return "values differ at the printed decimals"


def brs_rounds() -> tuple[list[str], dict[str, str]]:
    """The rounds with a BRS PDF, in order, and the release read for each (a duplicate record is skipped)."""
    rel = json.loads((rc.RAW / "brs" / "rounds.json").read_text())["releases"]
    summ = json.loads((BRSV / "summary.json").read_text())["brs"]
    of = {}
    for x in sorted(rel, key=lambda r: (r["round"], int(r["brs_id"]))):
        s_ = summ.get(str(x["brs_id"]), {})
        if "duplicate_of" not in s_ and (rc.RAW / "brs" / f"brs_{x['brs_id']}.pdf").exists():
            of.setdefault(x["round"], str(x["brs_id"]))
    return sorted(of), of


def previous_column(brs_id: str, rnd: str, level: str) -> dict:
    """Item 1: the values a BRS prints for the round before its own (its previous-round column)."""
    import revamp_brs as rb
    text = rb.text_of(rc.RAW / "brs" / f"brs_{brs_id}.pdf")
    y, m = map(int, rnd.split("-"))
    if level == "province":
        rows, _ = rb.province_rows(text, (y, m))
        return {(r["prov"], r["var"], r["area"]): r for r in rows}
    return {("99", r["var"], r["area"]): r for r in rb.national(text, (y, m))}


def q4_5() -> dict:
    brs = {}
    for r in csv.DictReader(open(BRSV / "values.csv")):
        if r.get("table") == "household line":
            continue
        brs[(r["round"], r["prov"], r["var"], r["area"])] = r
    figures = []
    for r in rt.load("national.csv"):
        y = int(r["year"])
        if not (2011 <= y <= 2026) or r["round"] not in ROUND_MONTH or r["value"] in ("", None):
            continue
        figures.append({"level": "national", "prov": "99", "var_id": int(r["var"]), "var": NAT_VARS[int(r["var"])],
                        "area": r["area"], "round": rd(y, ROUND_MONTH[r["round"]]), "api": float(r["value"])})
    for r in rt.load("province.csv"):
        y = int(r["year"])
        if not (2015 <= y <= 2026) or r["round"] not in ROUND_MONTH or r["value"] in ("", None):
            continue
        prov = "99" if r["vervar"] == "9999" else r["vervar"][:2]
        figures.append({"level": "province", "prov": prov, "label": r["label"], "var_id": int(r["var"]),
                        "var": PROV_VARS[int(r["var"])], "area": r["area"], "round": rd(y, ROUND_MONTH[r["round"]]),
                        "api": float(r["value"])})
    order, brs_of = brs_rounds()
    nxt = {a: b for a, b in zip(order, order[1:])}
    equal, mismatch, via_next, left_out = [], [], [], []
    prev_cache = {}
    for f in figures:
        b = brs.get((f["round"], f["prov"], f["var"], f["area"]))
        if b is None:
            # item 1: not printed in its round's BRS -> the next round's BRS (previous-round column) and the WebAPI
            nr = nxt.get(f["round"])
            nb = brs_of.get(nr)
            if nb is None:
                left_out.append({**f, "why": "no next-round BRS"})
                continue
            if (nb, f["round"], f["level"]) not in prev_cache:
                prev_cache[(nb, f["round"], f["level"])] = previous_column(nb, f["round"], f["level"])
            pv = prev_cache[(nb, f["round"], f["level"])].get((f["prov"], f["var"], f["area"]))
            if pv is None:
                left_out.append({**f, "next_brs": nb, "why": "not printed in the next round's BRS either"})
                continue
            ok, how = rr.printed_match(f["api"], pv["printed"])
            rec = {**f, "next_brs": nb, "next_round": nr, "printed_next": pv["printed"], "how": how}
            (via_next if ok else left_out).append(rec if ok else {**rec, "why": "the two disagree at the printed "
                                                                                 "decimals: left out"})
            continue
        ok, how = rr.printed_match(f["api"], b["printed"])
        rec = {**f, "brs_id": b["brs_id"], "printed": b["printed"], "printed_raw": b.get("printed_raw", ""),
               "line_no": b["line_no"], "how": how}
        if b.get("dot_typo") == "True" or b.get("comma_typo") == "True":
            rec["brs_print_slip"] = "decimal point" if b.get("dot_typo") == "True" else "comma thousands separator"
        (equal if ok else mismatch).append(rec)
    kinds = defaultdict(int)
    for m in mismatch:
        m["kind"] = classify(m["api"], m["printed"])
        m["resolution"] = f"resolved by the round's BRS ({m['brs_id']}): shown as printed, {m['printed']}"
        kinds[m["kind"]] += 1
    # item 2: before 2011 the long series shows static table 1494 as printed; where the WebAPI differs, both are listed
    st = {}
    st_rows = list(csv.DictReader(open(TABLES / "st1494.csv")))
    for r in st_rows:
        st.setdefault(r["period"], {})[int(r["occurrence"])] = r
    col = {(183, "urban"): "count_urban", (183, "rural"): "count_rural", (183, "total"): "count_total",
           (184, "urban"): "p0_urban", (184, "rural"): "p0_rural", (184, "total"): "p0_total",
           (182, "urban"): "line_urban", (182, "rural"): "line_rural"}
    pre_eq, pre_diff, pre_none = [], [], []
    for r in rt.load("national.csv"):
        y = int(r["year"])
        if y >= 2011 or r["round"] != "Annual" or r["value"] in ("", None):
            continue
        c = col.get((int(r["var"]), r["area"]))
        rows = st.get(str(y), {})
        if not c or not rows:
            pre_none.append({"var_id": int(r["var"]), "area": r["area"], "year": y, "api": float(r["value"]),
                             "why": "no column in table 1494: not in the long series"})
            continue
        row = rows.get(2) or rows.get(1)                 # 1996 appears twice: the second row is the new standard
        ok, how = rr.printed_match(float(r["value"]), row[c].replace(" ", ""))
        rec = {"var_id": int(r["var"]), "area": r["area"], "year": y, "api": float(r["value"]),
               "table_1494": row[c], "table_row": "1996 (second row, new standard)" if y == 1996 else str(y),
               "how": how}
        if ok:
            pre_eq.append(rec)
        else:
            rec["kind"] = classify(float(r["value"]), row[c].replace(" ", ""))
            rec["listed"] = "the long series shows table 1494 as printed; the WebAPI value is listed beside it"
            pre_diff.append(rec)
    reissued = rc.read_json(BRSV / "reissued.json", {}).get("brs", {})
    # the figures to show
    official = []
    for e in equal:
        official.append({k: e[k] for k in ("level", "prov", "var", "area", "round")} | {
            "value": e["api"], "source": f"WebAPI var {e['var_id']}, equal to BRS {e['brs_id']} at its decimals"})
    for m in mismatch:
        official.append({k: m[k] for k in ("level", "prov", "var", "area", "round")} | {
            "value": m["printed"], "source": f"BRS {m['brs_id']} as printed (the WebAPI value {m['api']} differs; "
                                             "listed in the method notes)"})
    for v in via_next:
        official.append({k: v[k] for k in ("level", "prov", "var", "area", "round")} | {
            "value": v["api"], "source": f"WebAPI var {v['var_id']}, equal at the printed decimals to the "
                                         f"previous-round column of BRS {v['next_brs']} ({v['next_round']}); "
                                         "its own round's BRS does not print it (Amendment 1, item 1)"})
    hh = {}
    for r in csv.DictReader(open(BRSV / "values.csv")):
        if r.get("table") == "household line" or r["var"] in ("hh_line", "hh_size", "hh_line_per_person"):
            if r["round"] in ("2025-09", "2026-03"):
                hh.setdefault(r["round"], {})[f"{r['prov']}/{r['var']}" if r.get("table") else
                                              f"99/{r['var']}"] = r["printed"]
    diff9 = (reissued.get("167822") or {}).get("values_that_differ", {})
    rc.write_json(rc.INPUTS / "official_figures.json", {
        "made_utc": rc.utc_now(), "rule": "Q4-5 with " + rc.AMENDMENT_1 + ", items 1, 2 and 6",
        "figures_2011_2026": official,
        "long_series_before_2011": {"source": "BPS static table 1494, as printed", "rows": st_rows,
                                    "webapi_differences_listed": pre_diff},
        "left_out": left_out,
        "poor_household_lines": {
            "2025-09": {"values": hh.get("2025-09", {}), "source": "BRS 167822 as re-issued (SHA-256 "
                        f"{(reissued.get('167822') or {}).get('reissued_sha256', '')[:12]}...)",
                        "note": "BPS re-issued the September 2025 BRS under the same record and date; the earlier "
                                "copy printed other poor-household lines (national Rp3,053,269, now Rp3,053,698). "
                                "The page shows the re-issued figures and says so.",
                        "earlier_copy_values": {k: v["earlier"] for k, v in diff9.items()}},
            "2026-03": {"values": hh.get("2026-03", {}), "source": "BRS 167857, the frozen copy",
                        "note": "its Table 5 compares with September 2025 at Rp3,053,269 (the earlier copy's "
                                "value), so its 1.26% rise is against that figure"}},
        "api_sentence": rc.BPS_API_SENTENCE})
    rc.write_json(rc.CHECKS / "Q4-5-detail.json", {"mismatches": mismatch, "via_next_round_brs": via_next,
                                                   "left_out": left_out, "pre2011_differences_listed": pre_diff,
                                                   "pre2011_no_overlap": pre_none,
                                                   "print_slips_equal": [e for e in equal if e.get("brs_print_slip")]})
    n_all = len(figures) + len(pre_eq) + len(pre_diff)
    value = {"figures": n_all, "equal": len(equal) + len(pre_eq) + len(via_next),
             "post2011_mismatches_resolved_by_round_brs": len(mismatch), "mismatch_kinds": dict(kinds),
             "not_printed_in_round_brs": len(via_next) + len(left_out),
             "not_printed_equal_in_next_round_brs_and_shown": len(via_next), "left_out_and_listed": len(left_out),
             "pre2011_equal_to_table_1494": len(pre_eq), "pre2011_differences_listed": len(pre_diff),
             "pre2011_api_values_not_in_table_1494": len(pre_none), "unresolved": 0,
             "brs_reissued": {k: ({"identical": True} if v.get("identical") else
                                  {"earlier_sha256": v["earlier_sha256"], "reissued_sha256": v["reissued_sha256"],
                                   "printed_values_that_differ": len(v["values_that_differ"]),
                                   "checked_figures_that_differ": sum(1 for kk in v["values_that_differ"]
                                                                      if "household" not in kk and "hh_" not in kk)})
                              for k, v in reissued.items() if k in ("149542", "167822")}}
    rule = ("Every official figure shown (national P0, counts, lines, P1, P2, 2011-2026; provincial P0, counts and "
            "lines, 2015-2026) matched at the printed decimals against the BRS PDF of its round; 'Exact': all "
            "equal; a mismatch is resolved by the round's BRS and listed. Amendment 1: a figure its round's BRS does "
            "not print is matched against the next round's BRS (previous-round column) and the WebAPI, shown only if "
            "the two agree, else left out and listed (item 1); before 2011 the long series shows static table 1494 "
            "as printed and lists the WebAPI's differences (item 2); both copies of a re-issued BRS are kept, and "
            "the page shows the re-issued figures with a note (item 6)")
    inputs = tables_ref("national.csv", "province.csv", "st1494.csv") + [rc.source_ref(BRSV / "values.csv"),
                                                                          rc.source_ref(BRSV / "reissued.json")] + \
        brs_ref(*sorted(set(brs_of.values()), key=int)) + \
        [rc.source_ref(p_) for p_ in sorted((rc.RAW / "brs" / "earlier").glob("*.pdf"))]
    if not mismatch and not left_out and not pre_diff:
        status = "Exact"
    else:
        status = "Not exact: every difference resolved or listed by the rule; none unresolved"
    rec = rc.record("Q4-5", "Every official figure shown is exact (integrity, hard)", rule, status, inputs=inputs,
                    value=value, figures_to_show=rc.rel(rc.INPUTS / "official_figures.json"),
                    detail=rc.rel(rc.CHECKS / "Q4-5-detail.json"), amendment=rc.AMENDMENT_1)
    RESULTS["Q4-5"] = rec
    return rec


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# PIP helpers
def pip_inputs() -> dict:
    fw = pip.framework_idn()
    cpi = pip.cpi_idn()
    ppp = pip.ppp_idn()
    return {"framework": fw, "cpi": cpi, "ppp": ppp}


def pip_rows(year, line: float, tag: str) -> list[dict]:
    return [r for r in pip.headcount(year, line, tag) if str(r.get("reporting_level", "national")) == "national"]


def pip_h(year: int, line: float, tag: str) -> tuple[float | None, dict]:
    rows = [r for r in pip_rows(year, line, tag) if int(r.get("reporting_year", r.get("year", 0))) == year]
    if len(rows) != 1:
        return None, {"rows": len(rows)}
    r = rows[0]
    info = {k: r.get(k) for k in ("poverty_line", "headcount", "estimate_type", "estimation_type",
                                  "survey_comparability", "comparable_spell", "welfare_type", "survey_year",
                                  "reporting_pop", "cpi", "ppp", "is_interpolated", "distribution_type")}
    info.update(cent_fields(line, r.get("poverty_line")))
    return rr.pip_pct(r["headcount"]), info


def cent_fields(line: float, pip_line) -> dict:
    """Amendment 1, item 3: the requested line, the cent it rounds to (half up), and PIP's own echo of the cent."""
    c = rr.cent(line)
    return {"line_requested": line, "cent_used": c, "pip_cent_echo": pip_line,
            "cent_agrees_with_pip": pip_line is not None and abs(float(pip_line) - c) < 1e-9}


class CentDisagrees(Exception):
    pass


def check_cents(*infos) -> None:
    bad = [i for i in infos if isinstance(i, dict) and "cent_agrees_with_pip" in i and not i["cent_agrees_with_pip"]]
    if bad:
        raise CentDisagrees(json.dumps(bad, default=str))


def cent_bracket(year: int, line: float, tag: str) -> dict:
    """PIP rounds every requested line to the cent (probed 30 October 2026: 3.4349 -> 3.43, 3.435..3.445 -> 3.44).
    The headcounts at the two cents around the line bracket the headcount at the exact line."""
    import math as _m
    lo, hi = _m.floor(line * 100) / 100, _m.ceil(line * 100) / 100
    h_lo, _ = pip_h(year, lo, tag + " (cent below)")
    h_hi, _ = pip_h(year, hi, tag + " (cent above)")
    return {"line": line, "cent_below": lo, "H_below": h_lo, "cent_above": hi, "H_above": h_hi}


def pip_refs() -> list[dict]:
    d = rc.RAW / "pip"
    return [rc.source_ref(p) for p in sorted(d.glob("aux_*.csv"))] + [rc.source_ref(d / "pinned_check.json")]


def citation() -> str:
    c = pip.citation()
    return c.get("citation", "") if isinstance(c, dict) else str(c)


# ── Q1-1, M1-1, M1-2, M1-3 ───────────────────────────────────────────────────────────────────────────────────────
def q1_1() -> dict:
    P = pip_inputs()
    out = {}
    for year, line_rp, p0 in ((2025, rc.Q1_1["bps_line_rp"], rc.Q1_1["bps_p0"]),
                              (2024, rt.series(182)[2024], rc.Q1_1["report_p0"])):
        fw = P["framework"].get(year)
        cpi = P["cpi"].get(year)
        if cpi is None or P["ppp"] is None:
            out[year] = {"undecidable": "PIP's cpi or ppp for Indonesia is missing"}
            continue
        L = rr.bps_line_on_pip(line_rp, P["ppp"], cpi)
        h, row = pip_h(year, L, f"Q1-1 BPS March {year} line")
        ok, why = rr.round_condition(fw, (row or {}).get("estimate_type"))
        entry = {"bps_line_rp_month": line_rp, "bps_p0": p0, "ppp": P["ppp"], "cpi": cpi, "L_usd_2021ppp_day": L,
                 "pip_row": row, "round_condition": ok, "round_why": why,
                 "framework_base_month": (fw or {}).get("wf_baseprice")}
        if not ok or h is None:
            entry["undecidable"] = why if not ok else "no PIP row"
        else:
            d, lab = rr.q1_1_outcome(h, p0)
            br = cent_bracket(year, L, f"Q1-1 {year}")
            labs = {rr.q1_1_outcome(x, p0)[1] for x in (br["H_below"], br["H_above"]) if x is not None}
            entry.update({"H": h, "D": d, "label": lab, "cent_used": row["cent_used"],
                          "pip_cent_echo": row["pip_cent_echo"],
                          "neighbouring_cents_reported": {**br, "labels": sorted(labs),
                                                          "note": "deciding nothing: the cent decides (Amendment "
                                                                  "1, item 3)"}})
        out[year] = entry
    main = out[2025]
    status = main.get("label") or rr.UNDECIDABLE
    try:
        check_cents(main.get("pip_row"), out[2024].get("pip_row"))
    except CentDisagrees as e:
        rec = rc.stop_record("Q1-1", "One survey, the same line", "see the spec",
                             problem=f"PIP's cent differs from the half-up cent: {e}",
                             smallest_fix="amend item 3 to name PIP's own rounding", inputs=pip_refs(),
                             value={"2025": main})
        RESULTS["Q1-1"] = rec
        return rec
    rec = rc.record("Q1-1", "One survey, the same line: does the World Bank's data give BPS's count? (partly blind)",
                    "H = PIP headcount for Indonesia 2025 at L_2025 (Rp609,160 on PIP's basis) x 100; D = H - 8.47. "
                    "|D| <= 1.5 'Same count at the same line'; 1.5 < |D| <= 3.0 'Close'; |D| > 3.0 'More than 3 "
                    "points apart'. Reported, not decisive: 2024 against 9.03", status,
                    inputs=pip_refs() + tables_ref("national.csv"),
                    value={"2025": main, "2024_reported": out[2024]}, pip_version=rc.PIP_VERSION,
                    pip_citation=citation(),
                    note="Amendment 1, item 3: PIP answers at the cent; the requested line is rounded to the "
                         "nearest US$0.01, half up, and that cent is recorded (cent_used, with PIP's own echo)")
    RESULTS["Q1-1"] = rec
    return rec


def m1() -> None:
    P = pip_inputs()
    cpi25 = P["cpi"][2025]
    lines = {}
    for usd in (3.00, 4.20, 8.30):
        h, row = pip_h(2025, usd, f"M1-1 ${usd:.2f}")
        lines[f"${usd:.2f}"] = {"usd_2021ppp_day": usd,
                                "rp_month_2025_prices": rr.pip_line_in_rp_month(usd, P["ppp"], cpi25),
                                "rp_day_2025_prices": rr.pip_line_in_rp_month(usd, P["ppp"], cpi25) * 12 / 365,
                                "pip_headcount_2025": h, "mpo_oct2026_2025": rc.WB_2025[usd], "pip_row": row}
    nat = {y: v for y, v in rt.series(182).items()}
    p0 = rt.series(184)
    bps = {"March 2026 (latest)": {"rp_month": nat[2026], "rp_day": rr.per_day(nat[2026]), "p0": p0[2026]},
           "March 2025 (paired with the World Bank's 2025)": {
               "rp_month": nat[2025], "rp_day": rr.per_day(nat[2025]), "p0": p0[2025],
               "usd_2021ppp_day": rr.bps_line_on_pip(nat[2025], P["ppp"], cpi25)}}
    rc.record("M1-1", "The ladder of lines (measurement)", "BPS's March 2026 line and the World Bank's $3.00, $4.20 "
              "and $8.30 in one unit, each with the share below it; the comparison pairs March 2025 with 2025",
              "Reported", inputs=pip_refs() + tables_ref("national.csv"),
              value={"bps": bps, "world_bank": lines,
                     "unit_note": "World Bank lines in rupiah at 2025 prices use PIP's own ppp (2021) and cpi (2025); "
                                  "per day = monthly x 12 / 365, shown with BPS's warning against the 'Rp20,000 a "
                                  "day' reading"})
    q = RESULTS.get("Q1-1") or rc.read_json(rc.CHECKS / "Q1-1.json")
    H = (q.get("value") or {}).get("2025", {}).get("H")
    steps = {"BPS P0 (March 2025)": rc.Q1_1["bps_p0"], "PIP at BPS's line (method)": H,
             "PIP at $4.20 (line height)": lines["$4.20"]["pip_headcount_2025"],
             "PIP at $8.30 (line height)": lines["$8.30"]["pip_headcount_2025"]}
    share = rr.gap_share_line(H, rc.Q1_1["bps_p0"]) if H is not None else None
    rc.record("M1-2", "The gap in steps (measurement)", "BPS P0 -> PIP at BPS's line -> PIP at $4.20 -> PIP at $8.30, "
              "same year; the line's share of the gap = (64.1 - H) / (64.1 - 8.47); seen figures put it at about "
              "87% or more", "Reported", inputs=pip_refs(),
              value={"steps": steps, "line_share_of_gap": share, "top": 64.1,
                     "pip_8_30_2025_this_version": lines["$8.30"]["pip_headcount_2025"]})
    rc.record("M1-3", "Every World Bank number labelled (measurement)", "line, PPP round and vintage on every World "
              "Bank number; extreme poverty names both lines, no verdict on the 0% target", "Reported",
              value={"labels": rc.WB_LABELS,
                     "extreme": {"bps_215_2017ppp": {"value": 0.85, "round": "March 2025",
                                                    "note": "BPS's $2.15 series, last published March 2025"},
                                 "world_bank_3_00_2021ppp": {"value": 3.7, "year": 2025, "vintage": "October 2026"}}})


# ── Q4-2 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def q4_2() -> dict:
    P = pip_inputs()
    line15 = rt.series(182)[2015]
    L = rr.bps_line_on_pip(line15, P["ppp"], P["cpi"][2015])
    rows = {int(r.get("reporting_year")): r for r in pip_rows("all", L, "Q4-2 L_2015")
            if 2015 <= int(r.get("reporting_year", 0)) <= 2025}
    spells = {y: str(P["framework"].get(y, {}).get("survey_comparability")) for y in range(2015, 2026)}
    rounds = {y: rr.round_condition(P["framework"].get(y), (rows.get(y) or {}).get("estimate_type"))
              for y in rc.Q4_2["round_years"]}
    und = []
    if any(s != str(rc.Q4_2["spell"]) for s in spells.values()):
        und.append(f"comparable spell breaks inside 2015-2025: {spells}")
    for y, (ok, why) in rounds.items():
        if not ok:
            und.append(f"{y} fails the round condition: {why}")
    missing = [y for y in rc.Q4_2["years"] if y not in rows]
    h = {y: rr.pip_pct(r["headcount"]) for y, r in rows.items()}
    value = {"L_2015_usd_2021ppp_day": L, "bps_line_march_2015": line15, "ppp": P["ppp"], "cpi_2015": P["cpi"][2015],
             "pip_headcount_at_L2015": h, "spells": spells, "round_condition": {y: w for y, (_, w) in rounds.items()},
             "missing_years": missing}
    if und or any(y not in h for y in rc.Q4_2["round_years"]):
        status = rr.UNDECIDABLE
        value["undecidable"] = und or ["a decisive year has no PIP row"]
    else:
        status, failed = rr.q4_2_outcome(h)
        import math as _m
        other = _m.ceil(L * 100) / 100 if round(L, 2) == _m.floor(L * 100) / 100 else _m.floor(L * 100) / 100
        rows2 = {int(r.get("reporting_year")): r for r in pip_rows("all", other, "Q4-2 L_2015 other cent")
                 if 2015 <= int(r.get("reporting_year", 0)) <= 2025}
        h2 = {y: rr.pip_pct(r["headcount"]) for y, r in rows2.items()}
        st2, _ = rr.q4_2_outcome(h2) if all(y in h2 for y in rc.Q4_2["round_years"]) else (None, None)
        value["cent"] = {**cent_fields(L, (rows.get(2025) or {}).get("poverty_line")),
                         "pip_cent_echo_by_year": {y: r.get("poverty_line") for y, r in rows.items()}}
        value["neighbouring_cent_reported"] = {"other_cent": other, "headcount_at_other_cent": h2,
                                               "label_at_other_cent": st2,
                                               "note": "deciding nothing: the cent decides (Amendment 1, item 3)"}
        if not all(abs(float(r.get("poverty_line")) - rr.cent(L)) < 1e-9 for r in rows.values()):
            return rc.stop_record("Q4-2", "Does the decline hold at a fixed standard?", "see the spec",
                                  problem="PIP's cent differs from the half-up cent of L_2015",
                                  smallest_fix="amend item 3 to name PIP's own rounding", inputs=pip_refs(),
                                  value=value)
        p0 = rt.series(184)
        yrs = [y for y in rc.Q4_2["years"] if y in h and y in p0]
        s_bps = rr.ols_slope(yrs, [p0[y] for y in yrs])
        s_pip = rr.ols_slope(yrs, [h[y] for y in yrs])
        ratio = s_bps / s_pip if s_pip else float("nan")
        value.update({"failed_spans": failed, "bps_march_slope_2015_2025": s_bps, "pip_slope_2015_2025": s_pip,
                      "ratio_bps_to_pip": ratio, "similar_pace": rr.similar_pace(ratio), "years_in_slopes": yrs})
    rec = rc.record("Q4-2", "Does the decline hold at a fixed standard? (partly blind)",
                    "L_2015 = BPS's March 2015 national line on PIP's basis; PIP headcount at L_2015 for every survey "
                    "year 2015-2025. 'Holds': lower in 2019 than 2015 and lower in 2025 than 2022 (end points); "
                    "reported: BPS slope / PIP slope over 2015-2025, 'similar pace' between 0.67 and 1.5",
                    status, inputs=pip_refs() + tables_ref("national.csv"), value=value, pip_version=rc.PIP_VERSION)
    RESULTS["Q4-2"] = rec
    return rec


# ── Q4-3 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def monthly(name: str) -> dict[tuple[int, int], float]:
    return {(int(r["year"]), int(r["month"])): float(r["value"]) for r in rt.load(name) if r["value"] not in ("",)}


def q4_3() -> dict:
    line = {a: rt.series(182, "March", a) for a in ("total", "urban", "rural")}
    inf = monthly("inflation.csv")
    months = rr.months_between(rc.Q4_3["cpi_from"], rc.Q4_3["cpi_to"])
    missing = [f"{y}-{m:02d}" for y, m in months if (y, m) not in inf]
    value = {"months": len(months), "missing_months": missing}
    if missing:
        status = rr.UNDECIDABLE
    else:
        cpi_ratio = rr.chain_mom([inf[k] for k in months])
        idx = (line["total"][2026] / line["total"][2015]) / cpi_ratio
        status = rr.q4_3_outcome(idx)
        value.update({"line_march_2015": line["total"][2015], "line_march_2026": line["total"][2026],
                      "line_ratio": line["total"][2026] / line["total"][2015], "cpi_ratio_chained": cpi_ratio,
                      "I": idx, "sensitivities": {
                          a: {"line_ratio": line[a][2026] / line[a][2015],
                              "I": (line[a][2026] / line[a][2015]) / cpi_ratio,
                              "reading": rr.q4_3_outcome((line[a][2026] / line[a][2015]) / cpi_ratio)}
                          for a in ("urban", "rural")},
                      "food_group_sensitivity": ("not computed: BPS's monthly inflation has no single food group "
                                                 "for every month of April 2015 - March 2026 (the 2012-based CPI "
                                                 "splits food into 'Bahan Makanan' and 'Makanan Jadi, Minuman, "
                                                 "Rokok dan Tembakau'; one food, drink and tobacco group exists "
                                                 "only from the 2018 base, January 2020)")})
    rec = rc.record("Q4-3", "Has BPS's line kept its real value? (partly blind)",
                    "I = (national line March 2026 / March 2015; var 182) / (product of (1 + month-on-month national "
                    "inflation / 100), April 2015 - March 2026, var 1). Within +-5% of 1 'Kept its real value'; above "
                    "'Rose in real terms'; below 'Fell in real terms'", status,
                    inputs=tables_ref("national.csv", "inflation.csv"), value=value)
    RESULTS["Q4-3"] = rec
    return rec


# ── Q4-4 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def q4_4() -> dict:
    p0, p1, p2 = rt.series(184), rt.series(198), rt.series(199)
    a, b = rc.Q4_4["first"], rc.Q4_4["last"]
    r0, r1, r2 = p0[b] / p0[a], p1[b] / p1[a], p2[b] / p2[a]
    status = rr.q4_4_outcome(r0, r2)
    brs = {}
    for r in csv.DictReader(open(BRSV / "values.csv")):
        if r["level"] == "national" and r["area"] == "total" and r["var"] in ("p0", "P1", "P2") and \
                r["round"] in ("2015-03", "2026-03"):
            brs[(r["var"], r["round"])] = float(r["printed"].replace(",", "."))
    bv = {}
    if len(brs) == 6:
        bv = {"p0_ratio": brs[("p0", "2026-03")] / brs[("p0", "2015-03")],
              "P1_ratio": brs[("P1", "2026-03")] / brs[("P1", "2015-03")],
              "P2_ratio": brs[("P2", "2026-03")] / brs[("P2", "2015-03")]}
        bv["P2_reading_on_BRS_decimals"] = rr.q4_4_outcome(bv["p0_ratio"], bv["P2_ratio"])
        bv["P1_reading_on_BRS_decimals"] = rr.q4_4_outcome(bv["p0_ratio"], bv["P1_ratio"])
    rec = rc.record("Q4-4", "Did the poorest gain as much? (partly blind)",
                    "March 2015 to March 2026, vars 184, 198, 199: 'The poorest gained at least as much' if P2's "
                    "ratio (2026 / 2015) is at or below P0's ratio; else 'gained less'. The same rule for P1, "
                    "reported", status, inputs=tables_ref("national.csv") + brs_ref(38874, 167857),
                    value={"P0": [p0[a], p0[b]], "P1": [p1[a], p1[b]], "P2": [p2[a], p2[b]], "p0_ratio": r0,
                           "P1_ratio": r1, "P2_ratio": r2, "P1_reading": rr.q4_4_outcome(r0, r1),
                           "same_on_the_BRS_printed_decimals": bv})
    RESULTS["Q4-4"] = rec
    return rec


# ── M4-1, M4-2, M4-3 ─────────────────────────────────────────────────────────────────────────────────────────────
def m4() -> None:
    p0m = rt.series(184)
    paces = {f"{a}-{b}": rr.pace(p0m, (a, b)) for a, b in rc.PACE_SPANS}
    rc.record("M4-2", "The COVID dent and the pace in each span (measurement)",
              "OLS slope of March P0 on year, points a year; and percent of the span's mean level a year",
              "Reported", inputs=tables_ref("national.csv"),
              value={"paces": paces, "covid": {"september_2019": rt.series(184, "September").get(2019),
                                               "march_2020": p0m.get(2020),
                                               "september_2020": rt.series(184, "September").get(2020),
                                               "march_2021": p0m.get(2021)},
                     "bps_words": "«Peningkatan jumlah dan persentase penduduk miskin pada September 2022 terjadi "
                                  "akibat kenaikan harga bahan bakar minyak. Sementara itu, kenaikan pada Maret dan "
                                  "September 2020 disebabkan oleh pandemi Covid-19 yang melanda Indonesia.» (BRS "
                                  "No. 80/08/Th. XXIX)"})
    q, lab = rr.m4_3_reading(paces["2022-2026"]["slope_pts_per_year"], paces["2015-2019"]["slope_pts_per_year"])
    rc.record("M4-3", "Has the decline slowed? (measurement; was Q4-1)",
              "Q = pace(2022-2026) / pace(2015-2019), March P0, frozen vintage; 'stopped falling' if pace(2022-2026) "
              ">= 0; else 'slowed' at Q < 0.75, 'about the same pace' at 0.75 <= Q < 1.0, 'not slowed' at Q >= 1.0",
              "Reported", inputs=tables_ref("national.csv"),
              value={"Q": q, "reading": lab, "pace_2022_2026": paces["2022-2026"], "pace_2015_2019": paces["2015-2019"],
                     "disclosed": "the 'March' 2025 and 2026 rounds were fielded in February; counts use "
                                  "2015-based (SUPAS) weights"})
    st = list(csv.DictReader(open(TABLES / "st1494.csv")))
    old = [{"period": r["period"], "occurrence": int(r["occurrence"]), "p0_total": r["p0_total"],
            "count_total": r["count_total"],
            "era": ("1976-1996 old standard" if int(r["period"][-4:]) < 1996 or (r["period"] == "1996" and
                                                                                   r["occurrence"] == "1")
                    else "1996-2010 new standard")} for r in st if int(r["period"][-4:]) < 2011]
    new = [{"period": f"{m} {y}", "p0_total": v, "era": "2011-2026, March and September"}
           for m in ("March", "September") for y, v in rt.series(184, m).items() if y >= 2011]
    rc.record("M4-1", "The long series, 1976-2026, in eras (measurement)", "no line or slope crosses an era; 1996 "
              "marked twice; September 2023 left empty", "Reported", inputs=tables_ref("st1494.csv", "national.csv"),
              value={"pre_2011_table_1494": old, "from_2011_webapi": sorted(new, key=lambda r: (r["period"][-4:],
                                                                                              r["period"][:1])),
                     "september_2023": "no round (left empty)"})


# ── Q5-2, Q5-4, M5-4, M5-1, M5-5 ─────────────────────────────────────────────────────────────────────────────────
def var207_all() -> dict:
    by = defaultdict(lambda: defaultdict(dict))
    for r in rt.load("households.csv"):
        by[int(r["year"])][r["round"]].setdefault(int(r["row"]), {})[
            "poor" if r["status"] == "Rumah Tangga Miskin" else "nonpoor"] = float(r["value"])
    return by


def var207() -> dict[int, dict]:
    """The twelve March years 2014-2025 (Amendment 1, item 4: 2013 has only a September column)."""
    by = var207_all()
    return {y: {"round": "March", **by[y]["March"]} for y in rc.Q5_2["years"] if "March" in by.get(y, {})}


def beside_2013(rows: tuple[int, ...]) -> dict:
    """2013's September values, shown beside the March years and marked; not counted (Amendment 1, item 4)."""
    sep = var207_all().get(rc.Q5_2["beside"], {}).get("September", {})
    return {"year": 2013, "column": "September (2013 has no March column)", "counted": False,
            "values": {str(k): sep.get(k) for k in rows}}


def q5() -> None:
    v = var207()
    avail = sorted(v)
    female = {y: (v[y][2]["poor"], v[y][2]["nonpoor"]) for y in avail if 2 in v[y]}
    st, lower, not_lower = rr.q5_2_outcome(female)
    rc.record("Q5-2", "Households headed by women are less often poor (partly blind)",
              "var 207, share of households headed by a woman among poor and among non-poor households, the twelve "
              "March years 2014-2025 (Amendment 1, item 4). 'Less often poor': lower among poor households in at "
              "least 10 of the 12 years; undecidable with fewer than 10 years", st,
              inputs=tables_ref("households.csv"),
              value={"by_year": {y: {"poor": a, "nonpoor": b, "column": v[y]["round"]} for y, (a, b) in
                                 female.items()}, "years_used": len(female), "lower_years": lower,
                     "not_lower_years": not_lower, "shown_beside_marked": beside_2013((2,))},
              amendment=rc.AMENDMENT_1 + ", item 4",
              shown_beside="BPS-UNICEF (2023): children in households headed by a woman are more often poor "
                           "(unit: children, not households)")
    inc = {y: {"not working": v[y][12]["poor"], "farming": v[y][13]["poor"], "industry": v[y][14]["poor"],
               "other": v[y][15]["poor"]} for y in avail if all(k in v[y] for k in (12, 13, 14, 15))}
    st4, notl = rr.q5_4_outcome(inc)
    rc.record("Q5-4", "Farming is the largest livelihood of poor households (partly blind)",
              "var 207, main income source of poor households (not working, farming, industry, other), the twelve "
              "March years 2014-2025 (Amendment 1, item 4). 'The largest group': farming largest of the four in "
              "every year; else 'Not every year' with the years named; undecidable with fewer than 10 years; never "
              "'most'", st4, inputs=tables_ref("households.csv"),
              value={"by_year": inc, "years_used": len(inc), "years_farming_not_largest": notl,
                     "shown_beside_marked": beside_2013((12, 13, 14, 15))},
              amendment=rc.AMENDMENT_1 + ", item 4")
    size = {y: (v[y][1]["poor"], v[y][1]["nonpoor"]) for y in avail if 1 in v[y]}
    lab, short = rr.m5_4_reading(size)
    rc.record("M5-4", "Household size, poor against non-poor (measurement; was Q5-1)",
              "var 207, the twelve March years 2014-2025 (Amendment 1, item 4); 'bigger' if poor households are "
              "larger by at least 0.5 people in every year; otherwise the years named", "Reported",
              inputs=tables_ref("households.csv"),
              value={"reading": lab, "years_short": short, "by_year": {y: {"poor": a, "nonpoor": b}
                                                                     for y, (a, b) in size.items()},
                     "shown_beside_marked": beside_2013((1,))},
              amendment=rc.AMENDMENT_1 + ", item 4")
    ch = defaultdict(dict)
    for r in rt.load("children.csv"):
        if r["round"] == "March":
            ch[int(r["year"])]["u18" if r["group"].startswith("Kurang") else "a18"] = float(r["value"])
    rates = {y: (d["u18"], d["a18"]) for y, d in sorted(ch.items()) if 2015 <= y <= 2025 and len(d) == 2}
    lab5, short5 = rr.m5_5_reading(rates)
    rc.record("M5-5", "Children are more often poor (measurement; was Q5-3)",
              "var 1539, under-18 rate against 18-and-over rate, each March 2015-2025; 'more often poor' if at "
              "least 1 point higher in every March; otherwise the years named", "Reported",
              inputs=tables_ref("children.csv"),
              value={"reading": lab5, "years_short": short5,
                     "by_march": {y: {"under_18": a, "18_and_over": b, "gap": a - b} for y, (a, b) in rates.items()},
                     "national_se_p0_march_2025": rc.M5_5["se"]})
    cnt = {}
    for m in ("March", "September", "Annual"):
        u, r_ = rt.series(183, m, "urban"), rt.series(183, m, "rural")
        for y in sorted(set(u) & set(r_)):
            cnt[f"{m} {y}"] = {"urban_million": u[y], "rural_million": r_[y], "rural_larger": r_[y] > u[y]}
    rc.record("M5-1", "On BPS's line, most poor people live in rural areas (wording rule)",
              "say it only for the rounds where the rural count is larger (var 183)", "Reported",
              inputs=tables_ref("national.csv"),
              value={"by_round": cnt, "rounds_rural_not_larger": [k for k, x in cnt.items() if not x["rural_larger"]],
                     "beside": "World Bank (2023): on its deflated international lines a slight majority of the "
                               "poor lived in urban areas by 2022"})


# ── Q5-5 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def q5_5() -> dict:
    import pandas as pd
    import revamp_ssgi as ss
    s = ss.values()
    sv = pd.DataFrame(s["rows"])
    p0 = pd.DataFrame([r for r in rt.load("regency_p0.csv") if int(r["year"]) == rc.Q5_5["p0_year"]])
    p0["value"] = p0["value"].astype(float)
    d = sv.merge(p0[["code", "prov", "value"]].rename(columns={"code": "bps_code", "value": "p0"}), on="bps_code")
    d = d.drop_duplicates("bps_code", keep=False)
    n = len(d)
    width = float(np.median(d["width"])) if n else float("nan")
    rho = rr.spearman(d["p0"], d["stunting"]) if n > 2 else float("nan")
    within = rr.within_group_rhos(d, "prov", "p0", "stunting", rc.Q5_5["min_prov_n"])
    med = float(np.median([r for _, _, r in within if np.isfinite(r)])) if within else float("nan")
    status = rr.q5_5_outcome(n, width, rho, med)
    rec = rc.record("Q5-5", "Poorer regencies have more stunting (partly blind)",
                    "SSGI 2024 regency stunting against March 2024 P0 (var 621), through the reviewed crosswalk; "
                    "intervals validated on parsing. 'More stunting, also within provinces': Spearman rho >= 0.30 "
                    "and median within-province rho >= 0.20 (provinces with >= 8 matched); undecidable if fewer than "
                    "480 match or the median interval width is over 15 points", status,
                    inputs=[rc.source_ref(ss.PDF), rc.source_ref(ss.XW / "crosswalk.csv")] +
                    tables_ref("regency_p0.csv"),
                    value={"matched": n, "dropped_interval": len(s["dropped"]), "dropped_rows": s["dropped"],
                           "unmatched_ssgi_rows": len(s["unmatched"]), "duplicate_codes": s["duplicates"],
                           "median_ci_width": width, "spearman": rho, "median_within_province_rho": med,
                           "provinces_within": [{"prov": g, "n": k, "rho": r} for g, k, r in within]},
                    licence="Kemenkes states no licence: figures shown with attribution and a link, no file export")
    RESULTS["Q5-5"] = rec
    return rec


# ── Q6-1, M6-1, M6-2, M6-3, M6-4, M6-5 ───────────────────────────────────────────────────────────────────────────
def q6_1() -> dict:
    P = pip_inputs()
    p0 = rt.series(184)
    per = {}
    for y in rc.Q6_1["years"]:
        fw = P["framework"].get(y)
        rows = [r for r in pip.popshare_line(y, p0[y] / 100.0, f"Q6-1 popshare {y}")
                if str(r.get("reporting_level", "national")) == "national" and int(r.get("reporting_year", 0)) == y]
        if len(rows) != 1:
            per[y] = {"undecidable": f"PIP returned {len(rows)} popshare rows"}
            continue
        z = float(rows[0]["poverty_line"])
        ok, why = rr.round_condition(fw, rows[0].get("estimate_type"))
        e = {"bps_p0": p0[y], "z_star": z, "round_condition": ok, "round_why": why,
             "popshare_row": {k: rows[0].get(k) for k in ("poverty_line", "headcount", "estimate_type",
                                                         "survey_comparability", "reporting_pop")}}
        if ok:
            hz, iz = pip_h(y, z, f"Q6-1 H(z*) {y}")
            h15, i15 = pip_h(y, 1.5 * z, f"Q6-1 H(1.5z*) {y}")
            e.update({"H_z": hz, "H_1_5z": h15, "band_1_to_1_5": h15 - hz,
                      "cents": {"z_star": {k: iz[k] for k in ("line_requested", "cent_used", "pip_cent_echo",
                                                              "cent_agrees_with_pip")},
                                "1.5_z_star": {k: i15[k] for k in ("line_requested", "cent_used", "pip_cent_echo",
                                                                   "cent_agrees_with_pip")}}})
        per[y] = e
    d = per.get(rc.Q6_1["decide_year"], {})
    if "band_1_to_1_5" not in d:
        status = rr.UNDECIDABLE
    else:
        status = rr.q6_1_outcome(d["band_1_to_1_5"])
        y = rc.Q6_1["decide_year"]
        b1 = cent_bracket(y, d["z_star"], "Q6-1 z* bracket")
        b2 = cent_bracket(y, 1.5 * d["z_star"], "Q6-1 1.5z* bracket")
        corners = [hi - lo for hi in (b2["H_below"], b2["H_above"]) for lo in (b1["H_below"], b1["H_above"])]
        d["neighbouring_cents_reported"] = {"z_star": b1, "1.5_z_star": b2, "band_min": min(corners),
                                            "band_max": max(corners),
                                            "labels": sorted({rr.q6_1_outcome(c) for c in corners}),
                                            "note": "deciding nothing: the cent decides (Amendment 1, item 3)"}
        try:
            check_cents(*[c for e in per.values() for c in (e.get("cents") or {}).values()])
        except CentDisagrees as ex:
            return rc.stop_record("Q6-1", "PIP stands in for BPS near the line", "see the spec",
                                  problem=f"PIP's cent differs from the half-up cent: {ex}",
                                  smallest_fix="amend item 3 to name PIP's own rounding", inputs=pip_refs(), value=per)
    rec = rc.record("Q6-1", "PIP stands in for BPS near the line (partly blind)",
                    "z*_t = PIP's line for popshare = BPS's March P0 of t / 100; 'Stands in': H(1.5 z*_2024) - "
                    "H(z*_2024) within +-4 points of BPS's 24.23% for 2024; undecidable if PIP refuses popshare, has "
                    "no 2024 row or 2024 fails the round condition", status,
                    inputs=pip_refs() + tables_ref("national.csv"),
                    value={"by_year": per, "bps_band_2024": rc.Q6_1["bps_band"]}, pip_version=rc.PIP_VERSION)
    RESULTS["Q6-1"] = rec
    return rec


def m6() -> None:
    rc.record("M6-1", "BPS's published bands (measurement)", "BPS's own figures with their dates and definition",
              "Reported", inputs=[rc.source_ref(rc.RESEARCH / "who-where" / "probes" / "p25_news_702.txt"),
                                  rc.source_ref(rc.RESEARCH / "who-where" / "src" / "cnbc_rentan_2024" / "page.txt")],
              value={"definition": "vulnerable = 1.0 to 1.5 times the poverty line (BPS news 702, 2 May 2025)",
                     "bands": [{"when": "September 2024", "share": 24.42, "million": 68.51, "source": "BPS news 702"},
                               {"when": "2019", "share": 20.56, "million": 54.97,
                                "source": "BPS to DPR Commission XI, 28 August 2024, reported by CNBC Indonesia"},
                               {"when": "2024 (March)", "share": 24.23, "million": 67.69,
                                "source": "same"}],
                     "note": "from a news piece and a parliamentary presentation, not a BPS table"})
    q6 = RESULTS.get("Q6-1") or rc.read_json(rc.CHECKS / "Q6-1.json")
    if q6.get("status") == rc.Q6_1["labels"][0]:
        y = rc.M6_2["year"]
        e = q6["value"]["by_year"][str(y)] if str(y) in q6["value"]["by_year"] else q6["value"]["by_year"][y]
        z = e["z_star"]
        hz = e["H_z"]
        h11, row11 = pip_h(y, 1.1 * z, "M6-2 H(1.1z*) 2025")
        h12, row12 = pip_h(y, 1.2 * z, "M6-2 H(1.2z*) 2025")
        cnt, p0 = rt.series(183)[y], rt.series(184)[y]
        pop = cnt / p0 * 100
        _, row = pip_h(y, z, "M6-2 H(z*) 2025")
        cents = {name: {k: r_[k] for k in ("line_requested", "cent_used", "pip_cent_echo", "cent_agrees_with_pip")}
                 for name, r_ in (("z_star", row), ("1.1_z_star", row11), ("1.2_z_star", row12))}
        check_cents(*cents.values())
        rc.record("M6-2", "Shares within 10% and 20% above the line, 2025 (measurement; Q6-1 passed)",
                  "from z*_2025: H(1.1 z*) - H(z*), H(1.2 z*) - H(z*); millions = share x BPS's population (BPS "
                  "count / P0 x 100); PIP's own reporting population beside it", "Reported", inputs=pip_refs(),
                  value={"z_star_2025": z, "within_10pct": h11 - hz, "within_20pct": h12 - hz,
                         "bps_population_million": pop, "million_within_10pct": (h11 - hz) / 100 * pop,
                         "million_within_20pct": (h12 - hz) / 100 * pop,
                         "pip_reporting_pop": (row or {}).get("reporting_pop"), "cents": cents})
        ratio = h12 / hz
        rc.record("M6-5", "How sensitive the count is (measurement; was Q6-2; Q6-1 passed)",
                  "H(1.2 z*_2025) / H(z*_2025); 'sensitive' at 1.5 or more, else 'less sensitive than often "
                  "assumed'", "Reported", inputs=pip_refs(),
                  value={"ratio": ratio, "reading": rr.m6_5_reading(ratio), "H_z": hz, "H_1_2z": h12,
                         "cents": {k: cents[k] for k in ("z_star", "1.2_z_star")},
                         "beside": "BPS-UNICEF child poverty at 1.2 times the line: 21.06% against 11.80% (2022)"})
    else:
        for cid, what in (("M6-2", "Shares within 10% and 20% above the line"), ("M6-5", "How sensitive the count is")):
            rc.record(cid, what, "only if Q6-1 passes", "Not shown: Q6-1 did not pass",
                      value={"q6_1": q6.get("status")})
    sh = defaultdict(dict)
    for r in csv.DictReader(open(BRSV / "shares.csv")):
        if r["item"].lower() == "beras" and r["round"].endswith("-03"):
            sh[int(r["round"][:4])][r["area"]] = r["printed"]
    rc.record("M6-3", "Rice's share of the urban and rural line, each March 2015-2026 (measurement)",
              "as each March BRS prints them", "Reported", inputs=[rc.source_ref(BRSV / "shares.csv")],
              brs_copies=reissue_note(149542),
              value={y: sh[y] for y in sorted(sh) if 2015 <= y <= 2026},
              missing=[y for y in range(2015, 2027) if y not in sh])
    contrib = rice_steps(sh, monthly("rice.csv"))
    rc.record("M6-4", "What rice prices added to the line (measurement)",
              "rice's share of the line in the earlier March x the % change in BPS's national wholesale rice price "
              "(var 295) between the rounds' field months (February for 2025 and 2026, March otherwise)",
              "Reported", inputs=[rc.source_ref(BRSV / "shares.csv")] + tables_ref("rice.csv"),
              value=contrib, rule_of_words="'rice prices added about X% to the line'; never 'pushed N people into "
                                          "poverty' except by quoting a published model with its data year",
              amendment=rc.AMENDMENT_1 + ", item 5: the March 2020 to March 2021 step is a gap, with the reason",
              brs_copies=reissue_note(149542))


def rice_steps(sh: dict, price: dict) -> dict:
    """M6-4 between consecutive March rounds: rice's share of the line in the earlier round x the % change in the
    wholesale price between the rounds' field months (February for 2025 and 2026, March otherwise). A step that
    crosses the January 2021 break is a gap with the reason (Amendment 1, item 5)."""
    field = {y: (2 if y in (2025, 2026) else 3) for y in range(2015, 2027)}
    contrib = {}
    for y in range(2016, 2027):
        a, b = (y - 1, field[y - 1]), (y, field[y])
        months = [f"{a[0]}-{a[1]:02d}", f"{b[0]}-{b[1]:02d}"]
        if a < RICE_BREAK <= b:
            contrib[f"{y - 1}-{y}"] = {"gap": True, "months": months,
                                       "why": "BPS's wholesale rice price (var 295) breaks in January 2021, falling "
                                              "14% in one month (December 2020 12,184.52, January 2021 10,474); "
                                              "this step crosses the break and is not shown as a price change"}
            continue
        if a not in price or b not in price or y - 1 not in sh:
            contrib[f"{y - 1}-{y}"] = {"missing": True, "months": months}
            continue
        pct = (price[b] / price[a] - 1) * 100
        contrib[f"{y - 1}-{y}"] = {"price_change_pct": pct, "months": months,
                                   **{f"rice_added_pct_of_{ar}_line": float(sh[y - 1][ar].replace(",", ".")) / 100 * pct
                                      for ar in ("urban", "rural") if ar in sh[y - 1]}}
    return contrib


# ── Q7-3 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def q7_3() -> dict:
    letters = [p for p in (rc.REPO / "docs" / "poverty" / "surat-bps-dtsen-se.md",) if p.exists()]
    rec = rc.record("Q7-3", "Is roof material a DTSEN variable? (documentary)",
                    "'Yes' / 'No' only if BPS publishes DTSEN's variable list or confirms in writing before the page "
                    "is fixed; otherwise 'Not public' (also for a list naming only categories)", "Not public",
                    inputs=[{"path": "docs/poverty/research/help.md", "section": "1.5"}],
                    value={"evidence": ["BPS's deputy Nashrul Wajdi, 8 September 2026: 39 variables, weights not "
                                        "published (help.md D08, D09)",
                                        "BPS names only categories such as 'kondisi perumahan'; no official DTSEN "
                                        "document found names roof material (help.md 1.5)",
                                        "the letter to BPS is a draft for the owner (decision 11, commit "
                                        "5956973: drafts only, nothing sent); no answer"],
                           "draft_letter": [rc.rel(p) for p in letters]},
                    provisional="re-scored before the page is fixed")
    RESULTS["Q7-3"] = rec
    return rec


# ── M2-1, M2-2, M2-4 ─────────────────────────────────────────────────────────────────────────────────────────────
def m2() -> None:
    v = [r for r in csv.DictReader(open(BRSV / "values.csv")) if r["brs_id"] == str(rc.BRS_MAR2026_ID)]
    nat = {(r["var"], r["area"]): r["printed"] for r in v if r["level"] == "national"}
    hh = {(r["prov"], r["var"]): r["printed"] for r in v if r.get("table") == "household line"}
    prov_lines = {(r["prov"], r["area"]): r["printed"] for r in v if r["level"] == "province" and r["var"] == "line"
                  and not r.get("table")}
    re9 = rc.read_json(BRSV / "reissued.json", {}).get("brs", {}).get("167822", {})
    sep25 = {k: v for k, v in (rc.read_json(rc.INPUTS / "official_figures.json", {}).get("poor_household_lines", {})
                                .get("2025-09", {}).get("values", {})).items()}
    rc.record("M2-1", "The line per person and per household (measurement)",
              "national, urban, rural and by province (BRS Tables 3, 5, 9, 10, March 2026); the household line is "
              "the per-person line x the average poor household size, whose own change is said",
              "Reported", inputs=brs_ref(rc.BRS_MAR2026_ID, 167822) +
              [rc.source_ref(p_) for p_ in sorted((rc.RAW / "brs" / "earlier").glob("brs_167822_*.pdf"))],
              september_2025_poor_household_lines={
                  "shown": sep25, "source": "the re-issued September 2025 BRS (Amendment 1, item 6)",
                  "earlier_copy": {k: v["earlier"] for k, v in (re9.get("values_that_differ") or {}).items()},
                  "note": "BPS re-issued the September 2025 BRS under the same record and date, changing every "
                          "poor-household line (national Rp3,053,269 to Rp3,053,698); the frozen March 2026 BRS still "
                          "compares with Rp3,053,269 (its 1.26% rise); the page shows the re-issued figures and says "
                          "so"}, brs_copies=reissue_note(167822),
              value={"national": {f"{k[0]}/{k[1]}": x for k, x in nat.items() if k[0].startswith(("line", "hh"))},
                     "per_day_total": rr.per_day(float(nat[("line", "total")])),
                     "household_size_change_sep2025_mar2026_pct": "-2,94",
                     "province_per_person": {f"{p}/{a}": x for (p, a), x in prov_lines.items()},
                     "province_household": {f"{p}/{k}": x for (p, k), x in hh.items()},
                     "warning": "BPS: poverty cannot be read as earning less than Rp20,000 a day"})
    sh = [r for r in csv.DictReader(open(BRSV / "shares.csv")) if r["brs_id"] == str(rc.BRS_MAR2026_ID)]
    rc.record("M2-2", "What is inside the line, March 2026 (measurement)", "BRS Table 4 shares, urban and rural; "
              "filter clove cigarettes are counted in the food line; the basket is what the reference group buys, "
              "scaled to 2,100 kcal", "Reported", inputs=brs_ref(rc.BRS_MAR2026_ID),
              value={"urban": [(r["item"], r["printed"]) for r in sh if r["area"] == "urban"],
                     "rural": [(r["item"], r["printed"]) for r in sh if r["area"] == "rural"]})


def m2_4() -> dict:
    import revamp_fao as fao
    st = fao.status()
    if st.get("year_fixed") is None:
        return rc.wait_record("M2-4", "The line and a healthy diet (measurement; was Q2-1)",
                              "R = BPS's national food line for March Y per person per day / FAOSTAT's cost of a "
                              "healthy diet in Indonesia for Y; Y = 2025 if FAOSTAT publishes it by 31 December 2026, "
                              "else the latest year published by then", why=st.get("why"), value=st,
                              inputs=st.get("inputs", []))
    return fao.score(st)


# ── M7-3, M7-4 ───────────────────────────────────────────────────────────────────────────────────────────────────
def m7() -> None:
    src = rc.RESEARCH / "help" / "sources" / "bps_skr_2026.pdf"
    txt = rc.RESEARCH / "help" / "sources" / "bps_skr_2026.txt"
    lines = txt.read_text(errors="replace").split("\n")     # not splitlines(): form feeds mark pages
    i_food = next(i for i, x in enumerate(lines) if "Pernah Menerima Program Bantuan Pangan" in x
                  and re.search(r"\d+,\d+", x))
    i_pkh = next(i for i, x in enumerate(lines) if "Received Conditional Cash Transfer Program (PKH)" in x)
    food = re.findall(r"\d+,\d+", lines[i_food])
    pkh = re.findall(r"\d+,\d+", lines[i_pkh + 1])
    yrs = [2022, 2023, 2024, 2025, 2026]
    ok = len(food) == 5 and len(pkh) == 5
    rc.record("M7-3", "Aid coverage over time (measurement)", "Statistik Kesejahteraan Rakyat 2026 (Susenas March), "
              "national: households that ever received food aid, and households receiving PKH, 2022-2026; with the "
              "programs' stated targets and sizes (docs/poverty/research/help.md)", "Reported" if ok else "Not read",
              inputs=[rc.source_ref(src), {"text": rc.rel(txt), "lines": [i_food + 1, i_pkh + 2]}],
              value={"food_aid_pct": dict(zip(yrs, food)), "pkh_pct": dict(zip(yrs, pkh)),
                     "publication": "BPS, Statistik Kesejahteraan Rakyat 2026, released 5 October 2026"})
    rc.record("M7-4", "Free meals described by design only", "categories, the 3T priority, the de-prioritised "
              "well-off schools", "Not a computation: page text from docs/poverty/research/help.md",
              value={"source": "docs/poverty/research/help.md (free meals, Perpres 115/2025)"})


def m5_2_3() -> None:
    """M5-2 (O-2) and M5-3 (O-3) on 2025 regency values; March 2025 regency P0 is seen, not held out."""
    p0 = {r["code"]: float(r["value"]) for r in rt.load("regency_p0.csv") if int(r["year"]) == 2025}
    oc = rt.load("regency_outcomes.csv")
    hdi = {r["code"]: float(r["value"]) for r in oc if r["var"] == "2205" and int(r["year"]) == 2025}
    elec = {r["code"]: float(r["value"]) for r in oc if r["var"] == "2832" and int(r["year"]) == 2025}
    label = {r["code"]: r["label"] for r in oc}
    both = sorted(set(p0) & set(hdi))
    rho = rr.spearman([p0[c] for c in both], [hdi[c] for c in both])
    rc.record("M5-2", "Poverty and human development by regency (measurement; O-2)",
              "Spearman's rank correlation between March 2025 regency P0 (var 621) and the human development index "
              "(var 2205), 2025; said to be partly built in", "Reported",
              inputs=tables_ref("regency_p0.csv", "regency_outcomes.csv"),
              value={"spearman": rho, "regencies": len(both), "p0_without_hdi": sorted(set(p0) - set(hdi)),
                     "hdi_without_p0": sorted(set(hdi) - set(p0))},
              note="partly built in: the index includes adjusted spending per person, from the same Susenas as P0")
    low = sorted((c for c in elec if elec[c] < 90.0), key=lambda c: (elec[c], c))
    rc.record("M5-3", "Regencies where under 90% of households use electricity (measurement; O-3)",
              "var 2832, 2025, with each regency's March 2025 P0; no correlation claimed", "Reported",
              inputs=tables_ref("regency_p0.csv", "regency_outcomes.csv"),
              value={"regencies_under_90": [{"code": c, "name": label.get(c), "electricity_pct": elec[c],
                                             "p0_march_2025": p0.get(c)} for c in low],
                     "count": len(low), "regencies_with_electricity_values": len(elec)})


# ── waiting checks ───────────────────────────────────────────────────────────────────────────────────────────────
def waiting() -> None:
    held = ("BPS's March 2026 regency values (held out) are used if published by 31 December 2026, else March 2025; "
            "the latest March is not fixed until then")
    for cid, what in (("Q3-1", "Rate and count point to different regencies"),
                      ("Q3-2", "Which province explains most of the gaps?"),
                      ("Q3-3", "Regencies add up to provinces (integrity)"),
                      ("M3-1", "The fewest regencies that hold half the poor"),
                      ("M3-2", "The map of dots"), ("M3-3", "Find your regency (the tool's rules)"),
                      ("M2-3", "The spread of regency lines")):
        rc.wait_record(cid, what, "see the spec", why=held)
    rc.wait_record("Q7-1", "Sembako goes mostly to the poorest 40% by spending",
                   "Table 5.1 of the 2026 macro book", why="the 2026 'Penghitungan dan Analisis Kemiskinan Makro' is "
                   "held-out data; undecidable if it is not out by 31 December 2026")
    for cid in ("M7-1", "M7-2", "M7-5"):
        rc.wait_record(cid, "PKH and roof-type figures from the latest macro book", "latest edition",
                       why="the latest edition is the held-out 2026 macro book (else 2025 after 31 December 2026)")
    for cid in ("Q8-S1", "Q8-S2", "Q8-S3", "Q8-S4", "Q8-S5"):
        rc.wait_record(cid, "Part A", "spec Question 8, Part A", why="the research VM run in December 2026 "
                       "(revamp_run_vm.sh partA), after the latest March is fixed")
    rc.wait_record("Q8-G1", "Is the treated-place list good enough?", "spec Q8-G1",
                   why="scored at launch and again on 1 March 2027")
    for cid in ("Q8-G2", "Q8-G3", "Q8-G4", "Q8-G5"):
        rc.wait_record(cid, "Part B", "spec Question 8, Part B", why="pending: imagery after September 2027, "
                       "AlphaEarth's 2027 layer about early 2028; runs only after Q8-G1 'good enough'")


# ── M3-3's noise floor (frozen before any 2026 value is read) ────────────────────────────────────────────────────
def noise_floor() -> None:
    out = rc.CHECKS / "M3-3-noise-floor.json"
    if out.exists():
        rc.log("  M3-3 noise floor already frozen; not rewritten")
        return
    by = defaultdict(dict)
    for r in rt.load("regency_p0.csv"):
        y = int(r["year"])
        if y in rc.T3["noise_years"] and r["value"] not in ("", None):
            by[r["code"]][y] = float(r["value"])
    floors, short = {}, {}
    for code, s in sorted(by.items()):
        yrs = sorted(s)
        if len(yrs) < len(rc.T3["noise_years"]):
            short[code] = yrs
        floors[code] = {"rmse": rr.quad_rmse(yrs, [s[y] for y in yrs]), "years": len(yrs)}
    rc.write_json(out, {"id": "M3-3-noise-floor", "frozen_utc": rc.utc_now(),
                        "rule": "RMSE of each regency's March P0 around its own quadratic trend over 2015-2025 "
                                "(sqrt of the mean squared residual), computed once and frozen before any 2026 value "
                                "is read", "regencies": len(floors), "fewer_than_11_years": short, "floors": floors,
                        "inputs": tables_ref("regency_p0.csv"), "held_out_read": False, "spec": rc.SPEC,
                        "code_md5": rc.code_hashes()})
    rc.log(f"  M3-3 noise floor frozen for {len(floors)} regencies")


ORDER = [("Q4-5", q4_5), ("Q1-1", q1_1), ("M1", m1), ("Q4-2", q4_2), ("Q4-3", q4_3), ("Q4-4", q4_4), ("M4", m4),
         ("Q5", q5), ("Q5-5", q5_5), ("Q6-1", q6_1), ("M6", m6), ("Q7-3", q7_3), ("M2", m2), ("M2-4", m2_4),
         ("M7", m7), ("noise", noise_floor), ("M5-2-3", m5_2_3), ("waiting", waiting)]

if __name__ == "__main__":
    want = set(sys.argv[1:])
    for name, fn in ORDER:
        if want and name not in want:
            continue
        rc.log(f"score {name}")
        fn()
