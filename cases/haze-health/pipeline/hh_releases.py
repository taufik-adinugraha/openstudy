"""Kemenkes's and BNPB's 2026 releases as separate dated points (spec "Health records", "Questions 3 and 4").

    python -I hh_releases.py            # writes data/releases/releases-2026.csv and its manifest

Each release keeps its own date, data date, stated window, regency count and figures, exactly as the research
transcribed them from saved copies (docs/haze-health/research/health-counts.md §2.1, all [V]); every row names its
saved copies, whose SHA-256 is recorded. A line may join two releases only where both state the same start date
and regency count (joinable_with). The headline sentence is the spec's. Figures are cited as published, under
UU 28/2014 article 44(1) (use for research with the full source cited); whole texts are never republished.

Checked again on 30 October 2026 (kemkes.go.id search "karhutla", saved in data/releases/sources/; press search):
no release newer than #18 with a figure; the top search item is an agenda entry without text.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hh_common as c  # noqa: E402

SRC = c.RESEARCH / "health-counts" / "sources"
HEADLINE = ("333,470 ISPA cases recorded in 68 regencies and cities of seven provinces from 18 August to 21 October "
            "2026 (Kemenkes, via BNPB, 22 October)")
COLS = ("id", "released", "who_where", "data_as_of", "window_start", "window_end", "window_text", "cumulative_ispa",
        "age_0_5", "over_5", "other_groups", "regencies", "daily", "daily_meaning", "sources", "notes")
# Transcribed from health-counts.md §2.1 (table and [V] quotes). Blank = the release does not state it.
ROWS = [
    ("1", "2026-08-21", "Kemenkes release", "2026-08-21", "", "", "-", "", "", "", "Kalteng 402 -> 716 in one week; "
     "Kalbar >151,000 since January", "37 directly exposed; fires in 87", "", "",
     "kemkes-menkes-pakai-masker;kemkes-antisipasi-7prov", "no national cumulative"),
    ("2", "2026-08-26", "Kemenkes release", "early Aug", "2026-01-01", "", "Kalbar 1 Jan-early Aug", "", "", "",
     "Kalbar 165,747; Kalsel 18,423; Kalteng >3,000 (10-16 Aug)", "", "", "", "kemkes-kelompok-rentan",
     "provincial figures only"),
    ("3", "2026-08-28", "Kemenkes release (sitrep per 27 Aug)", "2026-08-27", "", "", "not stated", "13449", "", "",
     "123 serious or inpatient", "63", "4082 (27 Aug)", "cases recorded that day", "kemkes-848-nakes-20260828", ""),
    ("4", "2026-08-31", "DPR member (Metro TV)", "2026-08-25", "", "", "seven months", "", "", "", "Kalbar 165,747",
     "", "", "", "metrotv-lapor-usia", "province figure only"),
    ("5", "2026-09-01", "Dirjen P2P at BNPB briefing (Kompas)", "2026-09-01", "", "", "since July-August", "50891",
     "12600", "38291", "", "63 'where ISPA rose'", "451 ('today')", "cases today", "kompas-50891-20260901",
     "selection on the outcome: the 63 were described as regencies where ISPA rose"),
    ("6", "2026-09-10", "Spokesperson (InfoPublik, Kompas)", "2026-09-09", "", "", "not stated", "113336", "26545",
     "86791", "", "63", "4080 (9 Sep)", "cases recorded that day",
     "infopublik-113336-20260910;kompas-113336-20260910", ""),
    ("7", "2026-09-22", "Dir. Kesling (RRI, IDN Times, TVRI)", "2026-09-21", "2026-08-18", "2026-09-21",
     "from August / since 18 Aug", "174694", "40363", "", "", "", "4533 (22 Sep)", "still recorded ('sisanya sudah "
     "sembuh')", "rri-174694;idntimes-174694;tvri-174ribu", ""),
    ("8", "2026-10-14", "Kemenkes Instagram (Detik)", "2026-10-11 16:00 (PHEOC)", "", "", "not stated", "277075",
     "62400", "", "", "63", "", "", "detik-277ribu", ""),
    ("9", "2026-10-14", "Dir. Kesling (CNN Indonesia)", "2026-10-13", "2026-08-18", "2026-10-13", "18 Aug-13 Oct",
     "283270", "63711", "219559", "Kalsel 74,636; Sumsel 74,458", "63", "", "", "cnn-283270-20261014", ""),
    ("10", "2026-10-16", "Popmama (secondary)", "2026-10-14 16:00", "", "", "not stated", "288540", "64913", "", "",
     "63", "", "", "popmama-64913", ""),
    ("11", "2026-10-17", "Kemenkes update (Metro TV)", "2026-10-17", "", "", "not stated", "311363",
     "70239 (under five)", "", "elderly 49,634", "65", "3827 (16 Oct); 2609 (17 Oct)", "cases recorded that day",
     "metrotv-311363-20261017", "a second cumulative (306,309, #12) was published for the same day"),
    ("12", "2026-10-19", "Mediakompeten citing Detik; Databoks 27 Oct", "2026-10-18 10:00 / 2026-10-17", "", "",
     "not stated", "306309", "69015", "", "age 5-9 (or 6-9) 77,022; elderly 49,680; outdoor workers 181; asthma 22; "
     "pregnant 4; provinces to 17 Oct: Sumsel 82,001, Kalsel 78,486, Kalbar 55,585, Riau 36,272, Kaltim 27,441, "
     "Kalteng 26,524 (Jambi not listed)", "", "2808 (16 Oct); 2778 (17 Oct)", "added that day",
     "mediakompeten-306309;databoks-306ribu-20261027;rcti-306309", ""),
    ("13", "2026-10-21", "CNA; CNN Indonesia 23 Oct ('keterangan resmi')", "2026-10-20", "2026-08-20", "2026-10-20",
     "20 Aug-20 Oct", "314124", "70890", "243234", "provinces: Sumsel 82,177, Kalsel 78,894, Kalbar 55,686, Riau "
     "36,433, Kaltim 27,688, Kalteng 26,740 (Jambi not listed); Kalteng pneumonia 1,400, ILI 81; Kalbar acute "
     "diarrhoea 4,314; Riau skin 720, eye 232, heat stroke 52", "65", "3269 (20 Oct)", "cases in one day",
     "cna-314ribu;cnn-314ribu-20261023", "reposted 29 Oct (TribrataNews, via kompas1.net and headline.co.id)"),
    ("14", "2026-10-22", "BNPB release 19:00 WIB quoting Dir. Kesling", "2026-10-21", "2026-08-18", "2026-10-21",
     "since 18 Aug", "333470", "75172", "258298", "", "68", "", "",
     "bnpb-akses-pelayanan-20261022;kompas-333470-20261022", "the headline release"),
    ("15", "2026-10-22", "Minister (RRI)", "2026-10-22", "", "", "not stated", "333470", "", "", "", "",
     "about 3,000, down from 15,000", "daily", "rri-turun-oksigen",
     "no other release gives a daily figure near 15,000"),
    ("16", "2026-10-23", "Dir. Kesling (Jawapos)", "", "", "", "not stated", "333470", "75172", "", "comparison with "
     "the same period of 2025 in words only (per province)", "", "4520 'still ill'", "people still ill",
     "jawapos-333470-20261023", "seen: Kemenkes's 2026-vs-2025 comparison in words (Q3-1, Q3-3, Q4-1 partly blind)"),
    ("17", "2026-10-24", "Kontan", "2026-10-21", "", "", "not stated", "333470", "75172", "", "", "68", "", "",
     "kontan-insight-333470;kontan-333470", ""),
    ("18", "2026-10-28", "BKPK media analysis for 19-23 Oct", "", "", "", "-", "333470", "75172", "", "", "", "", "",
     "bkpk-isu-40040", ""),
]


def joinable(rows: list[dict]) -> dict[str, list[str]]:
    """Releases that state the same start date and regency count (the only ones a line may join)."""
    out = {}
    for a in rows:
        out[a["id"]] = [b["id"] for b in rows if b["id"] != a["id"] and a["window_start"] and a["regencies"]
                        and b["window_start"] == a["window_start"] and b["regencies"] == a["regencies"]]
    return out


def main() -> int:
    c.setup_log("releases")
    folder = c.RELEASES
    folder.mkdir(parents=True, exist_ok=True)
    rows = [dict(zip(COLS, r)) for r in ROWS]
    assert len(rows) == 18
    jn = joinable(rows)
    missing = []
    for r in rows:
        r["joinable_with"] = ";".join(jn[r["id"]])
        shas = []
        for slug in r["sources"].split(";"):
            d = SRC / slug
            raw = next((p for p in (d / "raw.html", d / "raw.pdf") if p.exists()), None)
            if raw is None:
                missing.append(slug)
                shas.append(f"{slug}:MISSING")
                continue
            url = next((l.split(":", 1)[1].strip() for l in (d / "SOURCE").read_text().splitlines()
                        if l.startswith("URL:")), "") if (d / "SOURCE").exists() else ""
            shas.append(f"{slug}:{c.sha256_file(raw)}:{url}")
        r["saved_copies"] = " | ".join(shas)
    dest = folder / "releases-2026.csv"
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(COLS) + ["joinable_with", "saved_copies"])
        w.writeheader()
        w.writerows(rows)
    c.add_to_manifest(folder, dest.name, "transcribed from docs/haze-health/research/health-counts.md §2.1 ([V])",
                      rows=len(rows), missing_saved_copies=missing)
    c.manifest_meta(folder, dataset="Kemenkes and BNPB 2026 ISPA releases, each a dated point", headline=HEADLINE,
                    terms="cited with the full source under UU 28/2014 art. 44(1); derived figures only",
                    later_check="2026-10-30: kemkes.go.id search and press search found no newer release with a "
                                "figure (sources/kemkes-search-karhutla-20261030)")
    c.log(f"releases: {len(rows)} dated points; joinable pairs "
          f"{sorted({tuple(sorted((a, b))) for a, bs in jn.items() for b in bs})}; missing copies {missing}")
    return c.OK


if __name__ == "__main__":
    c.main_guard(main)
