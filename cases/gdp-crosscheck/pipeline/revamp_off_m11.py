"""M-11: first-release steadiness (Appendix A of docs/gdp/research/measurement.md).

The figures are re-read from BPS's own sentences, not retyped: each Appendix A row's verbatim sentence is parsed for
its first "<number> persen" (negative where the sentence says "kontraksi"), checked against the row's number column,
and the sentence itself is looked up in the saved WebAPI press-release abstracts of 25 October 2026 (HTML stripped,
whitespace collapsed). Steadiness is then measured over the research's windows, beside the same quarters in the
current vintage (BPS var 104, y-on-y, total GDP).
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from revamp_off_common import OFFICIAL, REPO, bps_input, sha256_file, write_result  # noqa: E402

APPX = REPO / "docs" / "gdp" / "research" / "measurement.md"
PR_DIR = Path("/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/"
              "scratchpad/gdp-research/measurement/dl/bpsapi")
WINDOWS = {"2015 Q1-2019 Q4": ((2015, 1), (2019, 4)), "2023 Q1-2025 Q3": ((2023, 1), (2025, 3)),
           "2022 Q1-2026 Q2": ((2022, 1), (2026, 2))}
NUM = re.compile(r"(-?\d+(?:,\d+)?)\s*persen")


def parse_appendix() -> pd.DataFrame:
    text = APPX.read_text()
    sec = text[text.index("## Appendix A."):]
    rows = []
    for line in sec.splitlines():
        m = re.match(r"\|\s*(\d{4}) Q([1-4])\s*\|\s*(-?[\d.]+)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*(\d+)\s*\|\s*(.+?)\s*\|\s*$",
                     line)
        if not m:
            continue
        y, q, col, date, brs, sent = m.groups()
        first = NUM.search(sent)
        val = float(first.group(1).replace(",", "."))
        if "kontraksi" in sent[:first.start()].lower():
            val = -val
        rows.append({"year": int(y), "quarter": int(q), "first_release_pct": val, "appendix_number_column": float(col),
                     "release_date": date, "brs_id": int(brs), "sentence": sent})
    return pd.DataFrame(rows)


def abstracts() -> dict[int, str]:
    out = {}
    for p in sorted(PR_DIR.glob("pr_*.json")):
        j = json.loads(p.read_text())
        for r in (j.get("data") or [None, []])[1]:
            a = html.unescape(re.sub(r"<[^>]+>", " ", r.get("abstract") or ""))
            out[int(r["brs_id"])] = re.sub(r"\s+", " ", a).strip()
    return out


def stats(x: pd.Series) -> dict:
    return {"quarters": int(x.size), "mean_pct": round(float(x.mean()), 3),
            "sd_population_pp": round(float(x.std(ddof=0)), 3), "sd_sample_pp": round(float(x.std(ddof=1)), 3),
            "min_pct": float(x.min()), "max_pct": float(x.max()),
            "mean_abs_change_between_quarters_pp": round(float(x.diff().abs().mean()), 3)}


def main() -> None:
    a = parse_appendix()
    assert len(a) == 47, len(a)
    mismatch = a[(a.first_release_pct - a.appendix_number_column).abs() > 1e-9]
    ab = abstracts()
    found = []
    for _, r in a.iterrows():
        s = re.sub(r"\s+", " ", r.sentence).strip()
        found.append(s in ab.get(r.brs_id, ""))
    a["sentence_found_in_saved_abstract"] = found

    gr = pd.read_csv(OFFICIAL / "bps_gdp_growth_industry_2010.csv")
    g = gr[(gr.item_code == 99003) & (gr.measure == "growth_yoy") & gr.period.str.startswith("Q")].copy()
    g["quarter"] = g.period.str[1].astype(int)
    latest = g.set_index(["year", "quarter"]).value
    a = a.set_index(["year", "quarter"])
    a["current_vintage_pct"] = latest.reindex(a.index)
    a["revision_pp"] = a["current_vintage_pct"] - a["first_release_pct"]
    a.reset_index().to_csv(OFFICIAL / "first_release_growth.csv", index=False)

    win = {}
    for name, (lo, hi) in WINDOWS.items():
        sub = a.loc[lo:hi]
        win[name] = {"first_release": stats(sub["first_release_pct"]),
                     "current_vintage": stats(sub["current_vintage_pct"].dropna())}
    rev = a.loc[(2015, 1):(2026, 2), "revision_pp"].dropna()
    rec = {
        "id": "M-11",
        "status": None,
        "outcome": "measured (no pass mark)",
        "value": win,
        "ci": None,
        "pass_mark": None,
        "revisions_first_release_to_current_vintage_2015Q1_2026Q2": {
            "quarters": int(rev.size), "mean_pp": round(float(rev.mean()), 3),
            "mean_abs_pp": round(float(rev.abs().mean()), 3), "max_abs_pp": round(float(rev.abs().max()), 3),
            "largest": {f"{y} Q{q}": round(float(v), 2) for (y, q), v in
                        rev.reindex(rev.abs().sort_values(ascending=False).index[:5]).items()},
            "share_unrevised_at_two_decimals": round(float((rev.abs() < 0.005).mean()), 3)},
        "verification": {
            "rows_parsed": int(len(a)), "sentence_number_equals_number_column": int(len(a) - len(mismatch)),
            "sentences_found_verbatim_in_saved_bps_abstracts": int(sum(found)),
            "not_found": [f"{y} Q{q}" for (y, q), ok in a["sentence_found_in_saved_abstract"].items() if not ok]},
        "inputs": [
            {"dataset": "BPS first-release y-on-y growth sentences, Appendix A of docs/gdp/research/measurement.md",
             "publisher": "BPS-Statistics Indonesia (press-release abstracts via the WebAPI, fetched 2026-10-25)",
             "vintage": {"appendix_sha256": sha256_file(APPX)}, "dates": "2014 Q4-2026 Q2 (47 first releases)",
             "url": "https://webapi.bps.go.id/v1/api/list/model/pressrelease/lang/ind/domain/0000/key/{key}/",
             "licence": "BPS terms of use (attribution)"},
            bps_input(104, "GDP growth y-on-y, total row 99003, current vintage (for revisions)", "2014 Q4-2026 Q2")],
        "notes": [
            "Each figure is taken from BPS's verbatim sentence (first '<number> persen'; negative where the sentence "
            "says 'kontraksi'), not from the appendix's number column; the two agree in every row.",
            "Standard deviations: population (as in measurement.md section 4.1) and sample, both given.",
            "The current-vintage columns put the same quarters as BPS now publishes them (update of 5 August 2026) "
            "beside the first releases; 'revision' is current minus first release.",
            "Status is null: a measure has no pass mark.",
        ],
        "output_table": "data/revamp/official/first_release_growth.csv",
    }
    print(write_result("measures", rec))
    print(json.dumps({k: rec[k] for k in ("value", "revisions_first_release_to_current_vintage_2015Q1_2026Q2",
                                          "verification")}, indent=1))


if __name__ == "__main__":
    main()
