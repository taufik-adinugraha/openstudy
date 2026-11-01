"""Track SHADOW: write G-S0, G-S1, G-S2 and G-S3 in the RULES.md format from shadow_summary.json.

Status mapping (RULES.md): agrees -> pass; disagrees -> fail; inconclusive -> inconclusive. G-S0 is a
gate: passes -> pass, fails -> fail. G-S3 is not run (the spec's "second step").
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "revamp" / "raw" / "shadow"
OUT = ROOT / "data" / "revamp"
SPEC = "cases/gdp-crosscheck/spec/revamp-2026-10.md (commit f022d48)"


def _sha(paths) -> str:
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(Path(p).read_bytes())
    return h.hexdigest()


def _bps(var: int) -> dict:
    paths = sorted((RAW / "bps" / "0000").glob(f"var{var}_th*.json"))
    j = json.loads(paths[-1].read_text())
    return {"last_update": j.get("last_update"), "pulled_utc": j.get("_pulled_utc"), "sha256_raw": _sha(paths)}


def inputs() -> list[dict]:
    b = {v: _bps(v) for v in (1634, 1956, 104, 1, 314)}
    pull = "pulled 2026-10-25"
    return [
        {"dataset": "GDP by expenditure at constant 2010 prices, quarterly and annual (var 1956): household "
                    "consumption (item 100) + GFCF (item 400); 2010-base", "publisher": "BPS-Statistics Indonesia",
         "version": f"WebAPI last_update {b[1956]['last_update']}; sha256 of raw blocks {b[1956]['sha256_raw']}",
         "dates": "2010Q1-2026Q2 (2024 provisional, 2025 very provisional, 2026 very very provisional)",
         "url": "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/1956/th/{th}/key/{key}/",
         "licence": "BPS terms of use (attribution)"},
        {"dataset": "GDP by expenditure at constant 2000 prices (var 1634): household consumption (item 100) + "
                    "GFCF (item 300), annual 'Jumlah'; 2000-base, used for growth 2001-2010",
         "publisher": "BPS-Statistics Indonesia",
         "version": f"WebAPI last_update {b[1634]['last_update']}; sha256 {b[1634]['sha256_raw']}",
         "dates": "2000-2014 (used 2000-2010)",
         "url": "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/1634/th/{th}/key/{key}/",
         "licence": "BPS terms of use (attribution)"},
        {"dataset": "GDP growth y-on-y (var 104, row 99003), headline, reported beside", "publisher": "BPS",
         "version": f"WebAPI last_update {b[104]['last_update']}; sha256 {b[104]['sha256_raw']}",
         "dates": "2011-2026Q2", "url": "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/"
                                        "var/104/th/{th}/key/{key}/", "licence": "BPS terms of use"},
        {"dataset": "CPI, monthly inflation m-to-m, INDONESIA (var 1), chained into an index (deflator only)",
         "publisher": "BPS", "version": f"WebAPI last_update {b[1]['last_update']}; sha256 {b[1]['sha256_raw']}",
         "dates": "1999-01 to 2026-09", "url": "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/"
                                             "0000/var/1/th/{th}/key/{key}/", "licence": "BPS terms of use"},
        {"dataset": "Car wholesales, units: 'Indonesia motor vehicle population (4-W) by category 2000-2011', "
                    "row SALES TOTAL", "publisher": "GAIKINDO", "version": "archived copy of 2012-06-17",
         "dates": "2000-2011", "url": "http://web.archive.org/web/20120617014932/http://gaikindo.or.id:80/"
                                      "download/statistic/02-past/01-by-category/bycat_00_11.pdf",
         "licence": "none stated: computed from and credited, not republished"},
        {"dataset": "Motor vehicle sales by country (Gaikindo's figure for Indonesia), AAF Statistics 2013-2023 "
                    "(prior-year column) and December 2024", "publisher": "ASEAN Automotive Federation",
         "version": f"PDFs {pull}", "dates": "2012-2024",
         "url": "http://www.asean-autofed.com/statistics.html", "licence": "none stated: computed and credited"},
        {"dataset": "Car wholesales by brand, January-December 2025 (sum = 803,687)", "publisher": "GAIKINDO",
         "version": "post of 2026-01-14", "dates": "2025",
         "url": "https://www.gaikindo.or.id/indonesias-vehicle-whole-sales-january-december-2025/",
         "licence": "none stated: computed and credited"},
        {"dataset": "Motorcycle domestic sales, units (Statistic page: annual 1996-2020, monthly 2021-2026)",
         "publisher": "AISI", "version": f"page {pull}", "dates": "1996-2026 Sep",
         "url": "https://www.aisi.or.id/statistic/", "licence": "none stated: computed and credited"},
        {"dataset": "Domestic cement supply, million tonnes (2018-2025), Indonesia Cement Statistics 2024 and "
                    "2025 (the association cites the Ministry of Industry)", "publisher": "ASPERSSI (formerly ASI)",
         "version": "2024 edition (2025-09) and 2025 edition (2026-06)", "dates": "2018-2025",
         "url": "https://asperssi.id/wp-content/uploads/2026/06/Indonesia-Cement-Statistic-2025.pdf",
         "licence": "none stated: computed and credited"},
        {"dataset": "National cement consumption/demand as the association's figures are restated in "
                    "Indocement annual reports (verbatim quotes in raw/shadow/cement/intp)",
         "publisher": "PT Indocement Tunggal Prakarsa Tbk (citing ASI)", "version": f"annual reports, {pull}",
         "dates": "2001-2017", "url": "https://www.indocement.co.id/id/investor/reports-presentations/laporan-tahunan",
         "licence": "copyright of the publisher; figures quoted with attribution"},
        {"dataset": "SEKI Table I.4, loans outstanding of commercial and rural banks by bank group; commercial "
                    "banks = total (1-5) minus BPR", "publisher": "Bank Indonesia",
         "version": "TABEL1_4.xls saved 2026-10-05", "dates": "2002-01 to 2026-08",
         "url": "https://www.bi.go.id/SEKI/tabel/TABEL1_4.xls", "licence": "Bank Indonesia website terms "
                                                                         "(public statistics, attribution)"},
        {"dataset": "SEKI Table IV.1 Government revenue, realisation, VAT (PAN to 2004, LKPP from 2005)",
         "publisher": "Ministry of Finance, as restated by Bank Indonesia", "version": "TABEL4_1.xls saved "
                                                                                       "2026-10-13",
         "dates": "2000-2025", "url": "https://www.bi.go.id/SEKI/tabel/TABEL4_1.xls",
         "licence": "Bank Indonesia website terms (attribution)"},
        {"dataset": "Electricity distributed to customers by customer group - PLN (var 314), all customers, GWh",
         "publisher": "PLN, as restated by BPS", "version": f"WebAPI last_update {b[314]['last_update']}; "
                                                          f"sha256 {b[314]['sha256_raw']}",
         "dates": "1995-2024 (2016 absent; 2024 provisional)",
         "url": "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/314/th/{th}/key/{key}/",
         "licence": "BPS terms of use"},
        {"dataset": "PLN electricity sales 2025: 317.69 TWh (2024: 306.22 TWh)", "publisher": "PLN, reported by "
         "Republika", "version": "article of 2026-02-01", "dates": "2024-2025",
         "url": "https://ekonomi.republika.co.id/berita/t9re7p522/pln-catat-penjualan-31769-twh-di-2025",
         "quote": "PT PLN (Persero) mencatat penjualan listrik mencapai 317,69 terawatt hour (TWh), tumbuh 3,75 "
                  "persen secara year on year (YoY) dibandingkan 2024 yang sebesar 306,22 TWh.",
         "licence": "news article; figure quoted with attribution"},
        {"dataset": "Partners' exports to Indonesia (partner 360), BEC Rev.4 41 + 521 (capital goods), annual",
         "publisher": "UN Comtrade (public preview API, classification B4)", "version": f"{pull}",
         "dates": "2000-2025", "url": "https://comtradeapi.un.org/public/v1/preview/C/A/B4?period={year}&"
                                      "partnerCode=360&flowCode=X&cmdCode=41,521",
         "licence": "UN Comtrade terms of use (attribution)"},
        {"dataset": "Import price index, end use, capital goods (EIUIR40000), monthly", "publisher": "US BLS",
         "version": f"public API v1, {pull}", "dates": "2000-01 to 2026-09",
         "url": "https://api.bls.gov/publicAPI/v1/timeseries/data/EIUIR40000", "licence": "public domain"},
    ]


def status_of(outcome: str) -> str:
    return {"agrees": "pass", "disagrees": "fail", "inconclusive": "inconclusive",
            "passes": "pass", "fails": "fail"}[outcome]


def write(summary: dict, notes_common: list[str]) -> None:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    a = summary["annual"]
    ins = inputs()
    (OUT / "checks").mkdir(parents=True, exist_ok=True)
    gate = "passes" if a["r2_loo"] >= 0.5 else "fails"
    gs0 = {"id": "G-S0", "status": status_of(gate), "outcome": gate, "value": round(a["r2_loo"], 4), "ci": None,
           "pass_mark": "Leave-one-year-out R^2 >= 0.5 on the annual training window (2001-2019). Otherwise G-S1 "
                        "and G-S2 are inconclusive",
           "inputs": ins,
           "series_entered_annual": summary["entry_rule"]["entered_annual"],
           "entry_rule_annual": summary["entry_rule"]["annual"],
           "filled_cells_annual": summary["entry_rule"]["filled_annual"],
           "loadings_annual": a["loadings"], "pc1_variance_share": a["pc1_variance_share"],
           "mapping_ols": a["ols"], "r2_in_sample": a["ols"]["r2_in_sample"],
           "notes": notes_common + [
               "LOO R^2 = 1 - sum of squared leave-one-year-out errors / sum of squared deviations of official "
               "growth from its 2001-2019 mean. Each left-out year refits standardisation, the principal "
               "component (car sales loading positive) and the OLS mapping."],
           "computed_utc": now}
    test = a["test"]
    n_out = sum(not t["inside"] for t in test)
    if gate == "fails":
        out1 = "inconclusive"
    else:
        out1 = "agrees" if n_out == 0 else ("disagrees" if n_out >= 2 else "inconclusive")
    q = summary.get("quarterly")
    ungated1 = "agrees" if n_out == 0 else ("disagrees" if n_out >= 2 else "inconclusive")
    gs1 = {"id": "G-S1", "status": status_of(out1), "outcome": out1,
           "reading_if_gate_had_passed": {"not_an_outcome": True, "reading": ungated1,
                                          "why_not_used": "G-S0 failed; the spec makes G-S1 inconclusive"}
           if gate == "fails" else None,
           "value": {"years_outside_pi90": n_out, "of": len(test), "by_year": test},
           "ci": None,
           "pass_mark": "Agrees: all four years 2022-2025 inside the 90% interval. Disagrees: two or more outside. "
                        "One outside: inconclusive. G-S0 failed: inconclusive. Quarterly version (18 quarters) "
                        "reported, not decisive",
           "inputs": ins, "gate_G-S0": gate,
           "pi90_from_loo_errors": {"q05": a["loo_q05"], "q95": a["loo_q95"]},
           "quarterly_reported_not_decisive": None if q is None else {
               "series_entered": summary["entry_rule"]["entered_quarterly"],
               "entry_rule": summary["entry_rule"]["quarterly"],
               "quarters_inside_pi90": q["test_inside"], "of": q["test_n"], "r2_loo": q["r2_loo"],
               "loadings": q["loadings"], "mapping_ols": q["ols"], "by_quarter": q["test"]},
           "notes": notes_common + [
               "Interval = point prediction + the 5th and 95th percentiles of the 19 leave-one-year-out errors "
               "(numpy linear interpolation); a year is inside when lo <= official <= hi.",
               "Official growth: BPS household consumption + GFCF at constant prices, percent; 2001-2010 from "
               "the 2000 base, 2011 on from the 2010 base, joined by growth rates. Headline GDP growth is in "
               "data/revamp/shadow/index_annual.csv beside it, not decisive."],
           "computed_utc": now}
    s2 = summary["gs2"]
    r2, r3 = s2["ratio_W2_W1"], s2["ratio_W3_W1"]
    u2, u3 = s2["ci90_W2_W1"][1], s2["ci90_W3_W1"][1]
    if gate == "fails":
        out2 = "inconclusive"
    elif (r2 < 0.5 and u2 < 1) or (r3 < 0.5 and u3 < 1):
        out2 = "disagrees"
    elif r2 >= 0.8 and r3 >= 0.8:
        out2 = "agrees"
    else:
        out2 = "inconclusive"
    if (r2 < 0.5 and u2 < 1) or (r3 < 0.5 and u3 < 1):
        ungated2 = "disagrees"
    elif r2 >= 0.8 and r3 >= 0.8:
        ungated2 = "agrees"
    else:
        ungated2 = "inconclusive"
    gs2 = {"id": "G-S2", "status": status_of(out2), "outcome": out2,
           "reading_if_gate_had_passed": {"not_an_outcome": True, "reading": ungated2,
                                          "why_not_used": "G-S0 failed; the spec makes G-S2 inconclusive"}
           if gate == "fails" else None,
           "value": {"R": s2["R"], "R_W2_over_W1": r2, "R_W3_over_W1": r3},
           "ci": {"R_W2_over_W1": s2["ci90_W2_W1"], "R_W3_over_W1": s2["ci90_W3_W1"]},
           "pass_mark": "R(W) = SD of official growth / SD of the index component in W (W1 2001-2012, W2 "
                        "2013-2019, W3 2022-2025). Disagrees: R(W2)/R(W1) or R(W3)/R(W1) below 0.5, with its 90% "
                        "bootstrap upper bound below 1. Agrees: both ratios >= 0.8. Otherwise inconclusive",
           "inputs": ins, "gate_G-S0": gate, "n_years": s2["n_years"],
           "bootstrap": {"resamples": 2000, "seed": 20261025, "draws_used": s2["bootstrap_draws_used"],
                         "scheme": "years resampled with replacement within each window, official and index "
                                   "kept together; 90% interval = 5th-95th percentiles"},
           "notes": notes_common + [
               "SDs with ddof=1. A bootstrap draw in which a window's SD is zero (all draws the same year) gives "
               "no ratio and is dropped; the count used is reported.",
               "The index component is the first principal component itself (the ratio of ratios does not depend "
               "on the OLS mapping)."],
           "computed_utc": now}
    gs3 = {"id": "G-S3", "status": "not_run", "outcome": "not run", "value": None, "ci": None,
           "pass_mark": "Median Spearman correlation between official provincial growth and a provincial index, "
                        "2022-2025: >= 0.3 agrees; <= 0.1 disagrees (index: mean of standardised growth in credit "
                        "by province (SEKDA), electricity distributed and urban night-light radiance, with at least "
                        "two series per province)",
           "inputs": [], "notes": ["Not run: the spec names G-S3 'the second step' (Checks table: 'Provinces, "
                                   "annual (second step)'; 'What each check waits for': 'The second step: G-S3 "
                                   "(provincial series and the night-lights case's urban radiance)'). This "
                                   "track's brief says G-S3 is not_run."],
           "computed_utc": now}
    for rec in (gs0, gs1, gs2, gs3):
        (OUT / "checks" / f"{rec['id']}.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False,
                                                                      default=float))
