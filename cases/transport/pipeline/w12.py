"""W-1 (riders) and W-2 (share of trips), the two parts of "winning" that need no routing, exactly as the spec defines
them (spec/plan-2026-10.md, "The answer, defined before it is measured"; D-T2, D-T3). Adds "W-1" and "W-2" to
data/measurements/W.json and the two wordings to its headline_parts; W-3, W-4, W-5 and everything else already in the
file are left exactly as they were (checked before writing).

    python3 pipeline/w12.py

W-1. Boardings on KRL, TransJakarta, MRT, both LRTs and the airport train, 2025 against 2019 (D-T2). Wording: a ratio
above 1.05 "more riders than before the pandemic"; 0.95-1.05 "as many riders as before the pandemic"; below 0.95
"fewer riders than before the pandemic". Where each count comes from:
  - KRL: BPS variable 72 (data/records/riders_bps.json), both years;
  - TransJakarta, MRT, LRT Jakarta: 2025 from BPS Jakarta's monthly table (riders_dki.json, the case's record);
    2019 from BPS Jakarta's yearbook (riders_books.json), because the monthly table starts in 2023;
  - LRT Jabodebek: 2025 from its operator's statement (fact lrt_jabodebek_riders_2025_rri); in 2019 the line was not
    running (it opened on 28 August 2023, fact lrt_jabodebek_opened_2023), so it carried no one;
  - the airport train: 2025 from KAI Commuter's statement (fact krl_riders_2025_kci); 2019 from Railink's statement,
    a round "two million" (fact airport_train_riders_2019_railink), the only count found for that year.

W-2. The latest official public-transport share in Jakarta's own series (D-T3) against the straight path from its 2019
value to the master plan's 60% at the end of 2029: "on the path to 60%" at or above the path, else "behind the path to
60%". Always shown with what the share counts. Inputs:
  - 2020-2025 and the twelve modes: the transport agency's 2025 performance report (facts dki_share_series_lkip_2020_2025,
    dki_share_2025_lkip, dki_share_twelve_modes, dki_pt_trips_by_mode_2025);
  - 2019: printed only on the agency's own chart (pipeline/dki_share_chart.json, a transcription), used only if that
    chart's 2020-2024 labels all equal the report's text;
  - the target: fact ritj_target_60_by_2029.
Beside it: 2025 boardings on the six scheduled systems, as a calendar-day average, divided by trips a day, labelled as
an upper bound for trains and TransJakarta (a trip with a transfer is two boardings). D-T3 names BPTJ's 75.18 million
(2023) as the main trips figure and JICA's 88 million (2018) as the other; each is used only if it is in the case's
verified facts.

Nothing is estimated. A count or value that is not in the records is listed under "missing", with the official source
that would fill it, and the part is marked incomplete. Figures are compared unrounded.
"""
from __future__ import annotations

import calendar
import json
import re
from datetime import datetime, timezone
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REC = CASE / "data" / "records"
W_PATH = CASE / "data" / "measurements" / "W.json"
CHART = CASE / "pipeline" / "dki_share_chart.json"
SPEC = CASE / "spec" / "plan-2026-10.md"

Y0, Y1 = 2019, 2025
W1_BANDS = [(1.05, "more riders than before the pandemic"), (0.95, "as many riders as before the pandemic"),
            (None, "fewer riders than before the pandemic")]
SYSTEMS = ["krl", "transjakarta", "mrt", "lrt_jakarta", "lrt_jabodebek", "airport_train"]
NAMES = {"krl": "KRL Commuter Line", "transjakarta": "TransJakarta", "mrt": "MRT Jakarta", "lrt_jakarta": "LRT Jakarta",
         "lrt_jabodebek": "LRT Jabodebek", "airport_train": "Soekarno-Hatta airport train"}
# Indonesian number words, for an operator's statement given in words ("dua juta" = two million)
UNITS = {"satu": 1, "se": 1, "dua": 2, "tiga": 3, "empat": 4, "lima": 5, "enam": 6, "tujuh": 7, "delapan": 8,
         "sembilan": 9, "sepuluh": 10}
SCALES = {"ribu": 10 ** 3, "juta": 10 ** 6, "miliar": 10 ** 9}


def words_to_int(s: str) -> int:
    """'dua juta' -> 2,000,000. Only the simple '<unit> <scale>' form an operator says aloud; anything else raises."""
    m = re.fullmatch(r"\s*(\w+)\s+(ribu|juta|miliar)\s*", s.lower())
    if not m or m.group(1) not in UNITS:
        raise ValueError(f"cannot read {s!r} as a number")
    return UNITS[m.group(1)] * SCALES[m.group(2)]


def load(name: str):
    p = REC / name
    return json.loads(p.read_text()) if p.exists() else None


def w1_word(r: float) -> str:
    if r > 1.05:
        return W1_BANDS[0][1]
    if r >= 0.95:
        return W1_BANDS[1][1]
    return W1_BANDS[2][1]


def comma(s: str) -> float:
    return float(s.replace(",", "."))


def main() -> None:
    bps, dki, books = load("riders_bps.json"), load("riders_dki.json"), load("riders_books.json")
    ctx = load("context.json") or {"facts": []}
    FX = {f["id"]: f for f in ctx["facts"]}
    V = lambda fid, k: (FX.get(fid) or {}).get("values", {}).get(k)  # noqa: E731
    cite = lambda fid: {"fact": fid, "source": FX[fid]["source"], "url": FX[fid]["url"]} if fid in FX else None  # noqa: E731
    missing: list[dict] = []

    # ── W-1 ───────────────────────────────────────────────────────────────────────────────────────────────────────
    counts: dict[str, dict] = {s: {} for s in SYSTEMS}

    def put(sys_: str, year: int, value, source: dict | None, fill: str, note: str | None = None):
        if value is None:
            missing.append({"part": "W-1", "input": f"{NAMES[sys_]}, {year}", "would_be_filled_by": fill})
            counts[sys_][str(year)] = None
        else:
            counts[sys_][str(year)] = {"riders": value, **(source or {}), **({"note": note} if note else {})}

    krl = (bps or {}).get("lines", {}).get("krl_jabodetabek", {}).get("years", {})
    for y in (Y0, Y1):
        c = krl.get(str(y))
        put("krl", y, c and c["riders"], {"source": "BPS, Jumlah Penumpang Kereta Api, variable 72 (thousands)",
                                           "url": bps["source"]["url"] if bps else None, "from": c and c["from"]},
            "BPS variable 72")
    for sys_, key in (("transjakarta", "transjakarta"), ("mrt", "mrt_jakarta"), ("lrt_jakarta", "lrt_jakarta")):
        c = (dki or {}).get("lines", {}).get(key, {}).get("years", {}).get(str(Y1))
        put(sys_, Y1, c and c["riders"], {"source": f"BPS Provinsi DKI Jakarta, monthly table (variable {dki['lines'][key]['bps_var']})" if dki else None,
                                          "url": "https://jakarta.bps.go.id", "from": c and c["from"]},
            "BPS Jakarta's monthly table (riders_dki.py) or its Statistik Transportasi 2025")
        b = (books or {}).get("counts", {}).get(f"{sys_}_2019")
        bk = books["books"][b["book"]] if b else None
        put(sys_, Y0, b and b["riders"], b and {"source": f"{bk['title']}, {b['table']} (PDF p. {b['pdf_page']})",
                                               "url": bk["url"], "released": bk["released"],
                                               "months_running": b.get("months_running")},
            "BPS Jakarta, Statistik Transportasi DKI Jakarta 2019 (TransJakarta) or 2020 (MRT, LRT Jakarta)")
    # LRT Jabodebek: 2025 from its operator; 2019 none, because it was not running
    put("lrt_jabodebek", Y1, V("lrt_jabodebek_riders_2025_rri", "riders_2025"), cite("lrt_jabodebek_riders_2025_rri"),
        "an operator statement (KAI) of LRT Jabodebek's 2025 total, with date and speaker")
    opened = V("lrt_jabodebek_opened_2023", "opened_year")
    put("lrt_jabodebek", Y0, 0 if (opened and opened > Y0) else None, cite("lrt_jabodebek_opened_2023"),
        "a source dating LRT Jabodebek's opening", note=f"not running in {Y0}: the line opened in {opened}" if opened else None)
    # the airport train: 2025 from KAI Commuter; 2019 from Railink, a round figure said in words
    put("airport_train", Y1, V("krl_riders_2025_kci", "airport_train_2025"), cite("krl_riders_2025_kci"),
        "KAI Commuter's 2025 total for Commuter Line Basoetta")
    said = V("airport_train_riders_2019_railink", "riders_2019_said")
    put("airport_train", Y0, words_to_int(said) if said else None, cite("airport_train_riders_2019_railink"),
        "an operator statement (Railink, now KAI Bandara) of the 2019 total, or PT KAI's 2019 annual report",
        note=f"the operator's round figure, said as '{said}'" if said else None)

    have = {s: all(counts[s].get(str(y)) is not None for y in (Y0, Y1)) for s in SYSTEMS}
    w1: dict = {"what": "Boardings on KRL, TransJakarta, MRT, LRT Jakarta, LRT Jabodebek and the Soekarno-Hatta airport train, "
                        f"{Y1} against {Y0} (D-T2). Boardings, not trips: a trip with a transfer counts twice.",
                "counts": counts}
    if all(have.values()):
        t0 = sum(counts[s][str(Y0)]["riders"] for s in SYSTEMS)
        t1 = sum(counts[s][str(Y1)]["riders"] for s in SYSTEMS)
        r = t1 / t0
        w1.update({"status": "complete", "total_2019": t0, "total_2025": t1, "ratio": round(r, 4), "wording": w1_word(r),
                   "bands": {"more": "ratio above 1.05", "as_many": "0.95 to 1.05", "fewer": "below 0.95"}})
        w1["by_system_ratio"] = {s: (round(counts[s][str(Y1)]["riders"] / counts[s][str(Y0)]["riders"], 4)
                                     if counts[s][str(Y0)]["riders"] else None) for s in SYSTEMS}
        # how far the 2019 total would have to move for the wording to change (the round airport figure is 2019's
        # least exact count): the 2019 total at which the ratio reaches 1.05
        w1["wording_holds_unless_2019_total_were_above"] = round(t1 / 1.05)
        # the two systems whose counts are operator statements, left out: does the wording change?
        op = ["lrt_jabodebek", "airport_train"]
        a0 = sum(counts[s][str(Y0)]["riders"] for s in SYSTEMS if s not in op)
        a1 = sum(counts[s][str(Y1)]["riders"] for s in SYSTEMS if s not in op)
        w1["sensitivity"] = {"without_the_two_operator_statements": {"ratio": round(a1 / a0, 4), "wording": w1_word(a1 / a0)}}
        # the yearbook's 2025 counts for TransJakarta, MRT and LRT Jakarta in place of the monthly table's
        ck = (books or {}).get("checks", {})
        alt = {"transjakarta": ck.get("transjakarta_2025_yearbook", {}).get("riders"),
               "mrt": ck.get("mrt_2025_yearbook", {}).get("riders"),
               "lrt_jakarta": ck.get("lrt_jakarta_2025_yearbook", {}).get("riders")}
        if all(alt.values()):
            b1 = t1 + sum(alt[s] - counts[s][str(Y1)]["riders"] for s in alt)
            w1["sensitivity"]["yearbook_2025_counts"] = {"ratio": round(b1 / t0, 4), "wording": w1_word(b1 / t0),
                                                          "counts": alt}
        k19 = ck.get("krl_2019_yearbook", {}).get("riders")
        if k19:
            w1["checks"] = {"krl_2019_yearbook_vs_variable_72": {"yearbook": k19, "variable_72": counts["krl"][str(Y0)]["riders"],
                                                                 "gap_share": round(abs(k19 - counts["krl"][str(Y0)]["riders"]) / k19, 6)}}
        days = 366 if calendar.isleap(Y1) else 365
        w1["boardings_per_day_2025"] = round(t1 / days)
    else:
        w1.update({"status": "incomplete", "wording": None, "systems_with_both_years": [s for s in SYSTEMS if have[s]]})

    # ── W-2 ───────────────────────────────────────────────────────────────────────────────────────────────────────
    series = {}
    lk = FX.get("dki_share_series_lkip_2020_2025")
    if lk:
        for k, v in lk["values"].items():
            series[int(k[1:5])] = {"pct": v, **cite("dki_share_series_lkip_2020_2025"), "where": "report"}
    chart = json.loads(CHART.read_text()) if CHART.exists() else None
    chart_check = None
    if chart:
        labels = {int(y): comma(s) for y, s in chart["labels_as_printed"].items()}
        both = [y for y in labels if y in series]
        agree = [y for y in both if abs(labels[y] - series[y]["pct"]) < 1e-9]
        chart_check = {"years_compared": sorted(both), "years_equal": sorted(agree), "all_equal": len(agree) == len(both) and len(both) >= 3}
        if chart_check["all_equal"] and Y0 in labels and Y0 not in series:
            series[Y0] = {"pct": labels[Y0], "source": chart["source"], "url": chart["url"], "how": chart["how"],
                          "slide": chart["pdf_page"], "where": "chart"}
    tgt, tgt_year = V("ritj_target_60_by_2029", "target_share_pct"), V("ritj_target_60_by_2029", "target_year")
    latest_year = max(series) if series else None
    w2: dict = {"what": "Jakarta's own public-transport share of trips (the transport agency's series, D-T3), its latest "
                        f"value against the straight line from its {Y0} value to the master plan's 60% at the end of 2029.",
                "series": {str(y): series[y] for y in sorted(series)}, "chart_check": chart_check,
                "target": tgt and {"pct": tgt, "year": tgt_year, **cite("ritj_target_60_by_2029")}}
    if Y0 not in series:
        missing.append({"part": "W-2", "input": f"Jakarta's public-transport share, {Y0}",
                        "would_be_filled_by": "Dishub DKI's 2019 performance report (LKIP 2019) or the governor's 2019 accountability report (LKPJ)"})
    if not tgt:
        missing.append({"part": "W-2", "input": "the master plan's 60% target and its year", "would_be_filled_by": "Perpres 55/2018 or BPTJ's terms of reference"})
    if Y0 in series and tgt and latest_year and latest_year > Y0:
        v0, vl = series[Y0]["pct"], series[latest_year]["pct"]
        path = v0 + (tgt - v0) * (latest_year - Y0) / (tgt_year - Y0)
        on = vl >= path
        w2.update({"status": "complete", "latest_year": latest_year, "latest_pct": vl, "start_pct": v0,
                   "path_pct_at_latest_year": round(path, 3), "points_from_path": round(vl - path, 3),
                   "wording": "on the path to 60%" if on else "behind the path to 60%",
                   "path": {str(y): round(v0 + (tgt - v0) * (y - Y0) / (tgt_year - Y0), 3) for y in range(Y0, tgt_year + 1)}})
        # the wording does not hang on the transcribed 2019 value: the path's value at the latest year is
        # v0 + (60 - v0) * f with f the share of the way, which for any v0 from 0 to 60 is at least 60 * f
        f = (latest_year - Y0) / (tgt_year - Y0)
        # the path at the latest year runs from tgt * f (a 2019 value of 0) to tgt (a 2019 value of tgt)
        w2["wording_for_any_2019_value_0_to_60"] = ("behind the path to 60%" if vl < tgt * f
                                                    else "on the path to 60%" if vl >= tgt else None)
        w2["lowest_possible_path_pct_at_latest_year"] = round(tgt * f, 3)
    else:
        w2.update({"status": "incomplete", "wording": None})
    # what the share counts
    tw = FX.get("dki_share_2025_lkip")
    bm = FX.get("dki_pt_trips_by_mode_2025")
    if tw and bm:
        modes = {k: v for k, v in bm["values"].items() if not k.startswith("total")}
        sched = ["transjakarta", "krl", "mrt", "lrt_jakarta", "lrt_jabodebek", "railink"]
        hailed = ["ojek_online", "ask", "taxi_bajaj"]
        tot, alltrips = bm["values"]["total"], tw["values"]["all_trips_per_day"]
        w2["what_it_counts"] = {
            "trips_by_mode_per_day": modes, "public_trips_per_day": tot, "all_trips_per_day": alltrips,
            "area": "Jakarta (the province); the 60% target is for all of Jabodetabek",
            "scheduled_systems_share_of_public_trips": round(sum(modes[m] for m in sched) / tot, 4),
            "ojek_ridehailing_taxi_share_of_public_trips": round(sum(modes[m] for m in hailed) / tot, 4),
            "scheduled_systems_share_of_all_trips": round(sum(modes[m] for m in sched) / alltrips, 4),
            "sum_check": sum(modes.values()) == tot,
            **{"source": tw["source"], "url": tw["url"]}}
    # beside it: boardings a day against trips a day, an upper bound for trains and TransJakarta
    ub: dict = {"what": f"{Y1} boardings on the six scheduled systems, as a calendar-day average, divided by trips a day. "
                        "An upper bound on the share of trips made by train or TransJakarta: a trip with a transfer is two boardings.",
                "boardings_per_day": w1.get("boardings_per_day_2025"), "against": {}}
    jica = V("trips_per_day_jutpi_88m", "trips_per_day_million")
    if jica and ub["boardings_per_day"]:
        ub["against"]["jica_2018"] = {"trips_per_day": jica * 1e6, "upper_bound_pct": round(100 * ub["boardings_per_day"] / (jica * 1e6), 3),
                                      **cite("trips_per_day_jutpi_88m")}
    # the spec's main trips figure (D-T3 names it), read from the spec, and whether any verified fact holds it
    named = re.search(r"Trips a day: (BPTJ)'s ([\d.]+) million \((\d{4})\) is the main figure", SPEC.read_text())
    ub["main_figure_named"] = {"who": named.group(1), "million": float(named.group(2)), "year": int(named.group(3))} if named else None
    bptj = None
    for f in FX.values():
        if named and re.search(re.escape(named.group(2)).replace("\\.", "[.,]"), json.dumps(f.get("values", {}))):
            bptj = f
    if bptj is None:
        missing.append({"part": "W-2 (beside it)", "input": "BPTJ's 75.18 million trips a day (2023), the spec's main trips figure",
                        "would_be_filled_by": "BPTJ's 2023 study of the master plan's indicators (Studi Capaian IKU RITJ 2023), now with the transport "
                                              "ministry's Ditjen Integrasi Transportasi dan Multimoda; the verified BPTJ statement says only 'more "
                                              "than 75 million' trips, with no period"})
        ub["status"] = "incomplete: shown against JICA's 88.2 million (2018) only"
    else:
        ub["status"] = "complete"
    w2["upper_bound_beside_it"] = ub

    # ── write, leaving the rest of W.json as it was ─────────────────────────────────────────────────────────────
    W = json.loads(W_PATH.read_text())
    keep = {k: json.dumps(v, sort_keys=True) for k, v in W.items() if k in ("W-3", "W-4", "W-5", "computed_utc", "notes")}
    hp_before = dict(W.get("headline_parts", {}))
    W["W-1"], W["W-2"] = w1, w2
    W["W-1"]["missing"] = [m for m in missing if m["part"] == "W-1"]
    W["W-2"]["missing"] = [m for m in missing if m["part"].startswith("W-2")]
    hp = W.setdefault("headline_parts", {})
    hp["riders"] = w1.get("wording")
    hp["share"] = w2.get("wording")
    W["w12_computed_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    W["w12_notes"] = ("W-1 and W-2 by pipeline/w12.py; W-3 to W-5 by the access run. The headline is assembled from the "
                      "five wordings in the spec's order: riders, share, reach, time, cost.")
    for k, v in keep.items():
        assert json.dumps(W[k], sort_keys=True) == v, f"{k} changed"
    for k, v in hp_before.items():
        assert hp[k] == v, f"headline_parts.{k} changed"
    W_PATH.write_text(json.dumps(W, indent=1, ensure_ascii=False))
    print(f"W-1: {w1.get('status')}; ratio {w1.get('ratio')}: {w1.get('wording')}")
    print(f"W-2: {w2.get('status')}; {w2.get('latest_year')} {w2.get('latest_pct')}% against the path's "
          f"{w2.get('path_pct_at_latest_year')}%: {w2.get('wording')}")
    print(f"beside W-2: {ub['status']}; {json.dumps({k: v['upper_bound_pct'] for k, v in ub['against'].items()})}")
    for m in missing:
        print(f"  missing ({m['part']}): {m['input']} <- {m['would_be_filled_by']}")


if __name__ == "__main__":
    main()
