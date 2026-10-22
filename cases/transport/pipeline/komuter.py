"""BPS Statistik Komuter Jabodetabek: tables transcribed from the PDF with their printed page numbers (D-T1), and check T-1.

    python3 pipeline/komuter.py      # transcribe, write data/komuter/<year>/table_<n>.json, check every table's sums, run T-1

Every table is checked against its own printed totals: the parts of each row sum to the row's total column, and the
total row equals the sum of the rows above it. A table that fails is reported, never corrected by hand.
"""
import json
import sys
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdftext  # noqa: E402

CASE = Path(__file__).resolve().parents[1]
RAW = CASE / "data" / "raw" / "bps"
OUT = CASE / "data" / "komuter"
CHECKS = CASE / "data" / "checks"

# The 13 cities and regencies, in BPS's row order. "Bogor", "Bekasi" and "Tangerang" are the regencies (kabupaten).
PLACES = ["Jakarta Selatan", "Jakarta Timur", "Jakarta Pusat", "Jakarta Barat", "Jakarta Utara", "Bogor", "Bekasi",
          "Kota Bogor", "Kota Bekasi", "Kota Depok", "Tangerang", "Kota Tangerang", "Kota Tangerang Selatan"]
TOTAL = "Jabodetabek"
TOTAL_LABELS = (TOTAL, "Jumlah")
# the older editions' names for the same places
NAMES = {"Kab. Bogor": "Bogor", "Kab. Bekasi": "Bekasi", "Kab. Tangerang": "Tangerang", "Depok": "Kota Depok",
         "Tangerang Selatan": "Kota Tangerang Selatan", "Kota Tangerang Selatan": "Kota Tangerang Selatan"}
KNOWN = set(PLACES) | {TOTAL} | set(NAMES)
# 2014 and 2019 Table 2 hold only flows that cross a city line, in this column order
PLACES_OLD = ["Jakarta Selatan", "Jakarta Timur", "Jakarta Pusat", "Jakarta Barat", "Jakarta Utara", "Bogor", "Kota Bogor",
              "Kota Depok", "Tangerang", "Kota Tangerang", "Kota Tangerang Selatan", "Bekasi", "Kota Bekasi"]
SECTIONS = {"Laki-Laki": "male", "Perempuan": "female", "Laki-Laki + Perempuan": "all"}

SOURCES = {
    2023: {
        "pdf": RAW / "komuter2023.pdf",
        "title": "Statistik Komuter Jabodetabek: Hasil Survei Komuter Jabodetabek 2023 (BPS, released 28 March 2024)",
        "url": "https://www.bps.go.id/id/publication/2024/03/28/33b6bef825944e576e7ea3ba/"
               "statistik-komuter-jabodetabek-hasil-survei-komuter-jabodetabek-2023.html",
        "offset": 59,          # PDF page index = printed page + offset (printed p. 14 is index 73)
    },
    2019: {
        "pdf": RAW / "komuter2019.pdf",
        "title": "Statistik Komuter Jabodetabek 2019 (BPS, released 4 December 2019)",
        "url": "https://www.bps.go.id/id/publication/2019/12/04/eab87d14d99459f4016bb057/statistik-komuter-jabodetabek-2019.html",
        "offset": 44,
    },
    2014: {
        "pdf": RAW / "komuter2014.pdf",
        "title": "Statistik Komuter Jabodetabek: Hasil Survei Komuter Jabodetabek 2014 (BPS)",
        "url": "https://www.bps.go.id/id/publication/2014/03/17/c0deaf751b807b56681a9860/"
               "statistik-komuter-jabodetabek--hasil-survei-komuter-jabodetabek-2014-.html",
        "offset": 28,
    },
}

MODES = ["active", "private", "public", "other", "total"]      # Komuter aktif (walk, cycle), kendaraan pribadi, umum, lainnya
INCOME = ["<1m", "1m-2m", "2m-3m", "3m-4m", "4m-5m", "5m+", "total"]   # Rp a month, lower bound inclusive

# Each table: printed pages, what it holds, its value columns in order across pages and panels (column (1) is the row
# label), and which columns sum to which. Names are read from the printed headers.
TABLES = {
    2023: {
        1: {"pages": [11], "what": "commuters by city or regency of residence",
            "columns": ["commuters", "commuters_pct", "non_commuters", "non_commuters_pct", "total", "total_pct"],
            "sums": [(["commuters", "non_commuters"], "total")]},
        2: {"pages": [12, 13, 14], "what": "residents aged 5+ who travel daily to work or school, by residence (rows) "
                                           "and place of activity (columns); the diagonal is travel within one's own city",
            "columns": PLACES + ["Luar Jabodetabek", TOTAL], "sums": [(PLACES + ["Luar Jabodetabek"], TOTAL)]},
        15: {"pages": [33], "what": "commuters by residence and one-way distance to the main activity (km)",
             "columns": ["<10", "10-19", "20-29", "30-39", "40-49", "50-59", "60+", "total"]},
        19: {"pages": [36], "what": "commuters by residence and the time they leave home",
             "columns": ["00:00-05:59", "06:00-06:59", "07:00-07:59", "08:00-08:59", "09:00-11:59", "12:00-23:59", "total"]},
        20: {"pages": [37], "what": "commuters by residence and one-way travel time to the main activity (minutes)",
             "columns": ["<30", "30-59", "60-89", "90-119", "120+", "total"]},
        25: {"pages": [42], "what": "commuters by residence and the days a week they usually travel",
             "columns": ["<5", "5", "6", "7", "total"]},
        26: {"pages": [43], "what": "commuters by residence and how many modes they use to get to the main activity",
             "columns": ["none", "1", "2", "3", "4+", "total"]},
        27: {"pages": [44], "what": "commuters by residence and main mode going to the main activity", "columns": MODES},
        28: {"pages": [45], "what": "commuters by one-way distance and main mode going (rows: distance bands, km)",
             "columns": MODES},
        29: {"pages": [46], "what": "commuters by residence and main mode coming home", "columns": MODES},
        31: {"pages": [48, 49, 50], "what": "commuters who use no public transport either way, by residence and whether "
                                            "they want to switch to it, by sex",
             "columns": ["yes", "no", "total"]},
        33: {"pages": [53, 54], "what": "commuters who use no public transport and do not want to switch, by residence "
                                        "and main reason",
             "columns": ["unsafe", "uncomfortable", "impractical", "far_to_reach", "long_travel_time", "long_wait",
                         "costs_more", "other", "total"]},
        35: {"pages": [56], "what": "commuters by residence and the daily cost of the round trip (Rp)",
             "columns": ["<5000", "5000-9999", "10000-14999", "15000-24999", "25000+", "total"]},
        52: {"pages": [92], "what": "working commuters by main mode going (rows) and monthly income (Rp; unpaid family "
                                    "workers left out)", "columns": INCOME},
        53: {"pages": [93], "what": "working commuters by main mode coming home (rows) and monthly income (Rp)",
             "columns": INCOME},
        54: {"pages": [94], "what": "working commuters by daily round-trip cost (rows, Rp) and monthly income (Rp)",
             "columns": INCOME},
        57: {"pages": [103], "what": "households by residence: commuter households and others",
             "columns": ["commuter", "commuter_pct", "noncommuter", "noncommuter_pct", "total", "total_pct"],
             "sums": [(["commuter", "noncommuter"], "total")]},
        62: {"pages": [109], "what": "commuter households by residence, walking distance to the nearest stop of fixed-route "
                                     "mass public transport, and its type",
             "columns": ["walk_<=500m", "walk_501-1000m", "walk_>1000m", "walk_unknown",
                         "type_bus", "type_bus_transjakarta", "type_train", "type_mrt_lrt"], "sums": []},
        64: {"pages": [111], "what": "commuter households by residence and the vehicles they have the use of "
                                     "(households with at least one of each kind)",
             "columns": ["car", "motorbike", "other_motorised", "bicycle", "other_nonmotorised"], "sums": []},
        69: {"pages": [119], "what": "Jakarta residents whose main activity is outside Jakarta, by where it is, activity "
                                     "and sex", "columns": ["work", "school", "total"]},
        70: {"pages": [120], "what": "residents outside Jakarta whose main activity is in Jakarta, by residence, activity "
                                     "and sex", "columns": ["work", "school", "total"]},
    },
    2019: {
        1: {"pages": [1], "what": "commuters by city or regency of residence",
            "columns": ["commuters", "commuters_pct", "non_commuters", "non_commuters_pct", "total", "total_pct"],
            "sums": [(["commuters", "non_commuters"], "total")]},
        2: {"pages": [2, 3], "what": "commuters by residence (rows) and place of activity (columns); only flows that "
                                     "cross a city or regency line", "columns": PLACES_OLD + ["Luar Jabodetabek", "total"]},
        19: {"pages": [21], "what": "commuters by residence and one-way travel time going (minutes)",
             "columns": ["<30", "30-59", "60-89", "90-119", "120+", "total"]},
        20: {"pages": [22], "what": "commuters by residence and one-way travel time coming home (minutes)",
             "columns": ["<30", "30-59", "60-89", "90-119", "120+", "total"]},
        27: {"pages": [29], "what": "commuters by residence and main mode going",
             "columns": ["walk", "bicycle", "motorbike", "ojek_online", "car", "car_online_or_rented", "shuttle",
                         "public_vehicle", "bus", "train", "transjakarta", "other", "total"]},
        34: {"pages": [37], "what": "commuters by residence and the daily cost of the round trip (Rp)",
             "columns": ["<5000", "5000-9999", "10000-14999", "15000-24999", "25000+", "total"]},
    },
    2014: {
        1: {"pages": [1], "what": "commuters by city or regency of residence",
            "columns": ["commuters", "commuters_pct", "non_commuters", "non_commuters_pct", "total", "total_pct"],
            "sums": [(["commuters", "non_commuters"], "total")]},
        2: {"pages": [2, 3], "what": "commuters by residence (rows) and place of activity (columns); only flows that "
                                     "cross a city or regency line", "columns": PLACES_OLD + ["Luar Jabodetabek", "total"]},
        14: {"pages": [16], "what": "commuters by residence and one-way travel time going (minutes)",
             "columns": ["<30", "30-59", "60-89", "90-119", "120+", "total"]},
        19: {"pages": [21], "what": "commuters by residence and main mode going (motorbike includes ojek)",
             "columns": ["walk", "bicycle", "motorbike", "car", "public_vehicle", "train", "transjakarta_aptb",
                         "shuttle", "other", "total"]},
        21: {"pages": [23], "what": "commuters by residence and the daily cost of the round trip (Rp)",
             "columns": ["<5000", "5000-9999", "10000-14999", "15000-24999", "25000+", "total"]},
    },
}

FOOTER = ("Catatan", "Sumber", "Statistik Komuter", "Tabel-Tabel", "Komuter Jabodetabek", "Hasil Survei",
          "Rumah Tangga Komuter di", "Komuter Per Kabupaten")


def canon(label: str) -> str:
    """Row labels as printed, with the ones the parser cannot decode named by position rules."""
    lab = " ".join(label.split())
    if lab.startswith("g~"):              # "Jabodetabek" in the subset that does not decode
        return TOTAL
    return NAMES.get(lab, lab)


def is_header(texts: list[str]) -> bool:
    return len(texts) >= 2 and all(t.startswith("(") and t.endswith(")") and t[1:-1].isdigit() for t in texts)


def page_rows(doc: pymupdf.Document, printed: int, offset: int) -> list[dict]:
    """The labelled rows of one table page, [{"section", "label", "cells"}], one entry per row per column panel."""
    recs, section, started, pending, numbers_only = [], "", False, None, False
    for r in pdftext.rows(doc[printed + offset]):
        texts = [t for _, t in r]
        if is_header(texts):                                   # a column-number row starts a panel
            started, pending, numbers_only = True, None, False
            continue
        if not started:
            continue
        if any(t.startswith(("Catatan", "Sumber")) for t in texts):
            started = False                                    # notes; a second panel may follow on the same page
            continue
        texts = [t for t in texts if not t.startswith(FOOTER)]  # a running footer can sit inside a rotated row
        if not texts:
            continue
        if len(texts) == 1 and texts[0].isdigit() and len(texts[0]) <= 3:
            break                                              # the page number
        joined = " ".join(texts)
        if joined in SECTIONS:
            section, pending, numbers_only = SECTIONS[joined], None, False
            continue
        nums = [pdftext.number(t) for t in texts]
        if all(v is None for v in nums):                      # a label on its own line
            lab = " ".join(texts)
            if recs and recs[-1]["label"] != lab and recs[-1]["label"].endswith(" " + lab):   # already completed below
                numbers_only = False
            elif recs and f"{recs[-1]['label']} {lab}" in KNOWN:  # "Kota Tangerang" + "Selatan"
                recs[-1]["label"] += " " + lab
                numbers_only = False
            elif numbers_only and recs:                        # the second line of the previous row's label
                recs[-1]["label"] += " " + lab
                numbers_only = False
            else:
                pending = f"{pending} {lab}" if pending else lab
            continue
        if nums[0] is None:
            label, cells = texts[0], texts[1:]
            if pending:
                # a place name stays itself unless the pending words complete it ("Kota Tangerang" + "Selatan")
                if canon(label) in KNOWN and canon(f"{pending} {label}") not in KNOWN:
                    pending = None
                else:
                    label, pending = f"{pending} {label}", None
            numbers_only = False
        else:
            label, cells, pending, numbers_only = pending or "", texts, None, True
        # BPS's rows come in a fixed order: a second "Kota Tangerang" in a section is Kota Tangerang Selatan, whose
        # second word some pages lose from the text layer
        if any(r["section"] == section and canon(r["label"]) == canon(label) for r in recs) \
                and canon(f"{label} Selatan") in KNOWN:
            label = f"{label} Selatan"
        recs.append({"section": section, "label": label, "cells": cells})
    for rec in recs:
        rec["label"] = canon(rec["label"])
    return recs


def transcribe(year: int, n: int) -> dict:
    src, spec = SOURCES[year], TABLES[year][n]
    doc = pymupdf.open(src["pdf"])
    merged: dict[tuple[str, str], list[str]] = {}
    for p in spec["pages"]:
        for rec in page_rows(doc, p, src["offset"]):
            merged.setdefault((rec["section"], rec["label"]), [])
            merged[(rec["section"], rec["label"])] += rec["cells"]
    rows, problems = [], []
    for (sec, lab), cells in merged.items():
        if len(cells) != len(spec["columns"]):
            problems.append(f"{sec or '-'} / {lab}: {len(cells)} cells, expected {len(spec['columns'])}: {cells}")
            continue
        vals = [pdftext.number(c) for c in cells]
        bad = [c for c, v in zip(cells, vals) if v is None]
        if bad:
            problems.append(f"{sec or '-'} / {lab}: unreadable cells {bad}")
        rows.append({"section": sec, "label": lab, **dict(zip(spec["columns"], vals))})
    return {"year": year, "table": n, "what": spec["what"], "pages": spec["pages"], "source": src["title"],
            "url": src["url"], "columns": spec["columns"], "rows": rows, "problems": problems}


def check_sums(t: dict, spec: dict) -> list[str]:
    """Every row's parts against its total column, and every total row against the rows above it in its section."""
    sums = spec.get("sums")
    if sums is None:                                           # by default: all columns but the last sum to the last
        cols = [c for c in spec["columns"] if not c.endswith("_pct")]
        sums = [(cols[:-1], cols[-1])]
    bad = []
    for parts, tot in sums:
        for r in t["rows"]:
            s = sum(r[c] for c in parts if r.get(c) is not None)
            if r.get(tot) is not None and abs(s - r[tot]) > 0.5:
                bad.append(f"row {r['section'] or '-'} / {r['label']}: parts {s:,.0f} vs {tot} {r[tot]:,.0f}")
    for sec in {r["section"] for r in t["rows"]}:
        body = [r for r in t["rows"] if r["section"] == sec and r["label"] not in TOTAL_LABELS]
        tots = [r for r in t["rows"] if r["section"] == sec and r["label"] in TOTAL_LABELS]
        for tr in tots:
            for c in spec["columns"]:
                if c.endswith("_pct") or tr.get(c) is None:
                    continue
                s = sum(r[c] for r in body if r.get(c) is not None)
                if abs(s - tr[c]) > 0.5:
                    bad.append(f"total {sec or '-'} / {c}: rows {s:,.0f} vs printed {tr[c]:,.0f}")
    return bad


def check_t1(t2: dict) -> dict:
    """T-1, first part: every residence row of Table 2 sums exactly to its printed total, and so does every column."""
    rows = {r["label"]: r for r in t2["rows"]}
    dest = PLACES + ["Luar Jabodetabek"]
    out = {"rows": [], "columns": []}
    for p in PLACES:
        r = rows[p]
        s = sum(r[c] for c in dest)
        out["rows"].append({"residence": p, "sum": s, "printed": r[TOTAL], "ok": s == r[TOTAL]})
    tot = rows.get(TOTAL)
    for c in dest + [TOTAL]:
        s = sum(rows[p][c] for p in PLACES)
        out["columns"].append({"place": c, "sum": s, "printed": tot[c] if tot else None,
                               "ok": bool(tot) and s == tot[c]})
    out["pass"] = all(x["ok"] for x in out["rows"] + out["columns"]) and not t2["problems"]
    return out


UNOPS = {
    "pdf": CASE / "data" / "raw" / "unops" / "unops2024.pdf",
    "title": "Kajian Sosial Ekonomi Integrasi Transportasi Umum Massal (Kemenko Marves – UNOPS, 2024), Tabel 3, p. 15",
    "url": "https://maritim.go.id/uploads/magazine/20241021153633-2024-10-21magazine153629.pdf",
    "page_index": 25,
    # its columns and rows, in its own order
    "order": ["Jakarta Selatan", "Jakarta Timur", "Jakarta Pusat", "Jakarta Barat", "Jakarta Utara", "Bogor",
              "Kota Bogor", "Kota Depok", "Tangerang", "Kota Tangerang", "Kota Tangerang Selatan", "Bekasi",
              "Kota Bekasi", "Luar Jabodetabek", TOTAL],
    "names": {"Kota Adm. Jakarta Selatan": "Jakarta Selatan", "Kota Adm. Jakarta Timur": "Jakarta Timur",
              "Kota Adm. Jakarta Pusat": "Jakarta Pusat", "Kota Adm. Jakarta Barat": "Jakarta Barat",
              "Kota Adm. Jakarta Utara": "Jakarta Utara", "Kabupaten Bogor": "Bogor", "Kota Bogor": "Kota Bogor",
              "Kota Depok": "Kota Depok", "Kabupaten Tangerang": "Tangerang", "Kota Tangerang": "Kota Tangerang",
              "Kota Tangerang Selatan": "Kota Tangerang Selatan", "Kabupaten Bekasi": "Bekasi",
              "Kota Bekasi": "Kota Bekasi", "Jabodetabek": TOTAL},
}


def unops_table3() -> dict[str, dict[str, float]]:
    """UNOPS 2024 Table 3: each cell of BPS 2023 Table 2 as a percentage of the 17.44 million total."""
    doc = pymupdf.open(UNOPS["pdf"])
    toks = [t.strip() for t in doc[UNOPS["page_index"]].get_text().split("\n") if t.strip()]
    out, i = {}, 0
    while i < len(toks):
        if toks[i] in UNOPS["names"] and i + 15 < len(toks) and all(pdftext.number(t) is not None for t in toks[i + 1:i + 16]):
            vals = [pdftext.number(t) for t in toks[i + 1:i + 16]]
            out[UNOPS["names"][toks[i]]] = dict(zip(UNOPS["order"], vals))
            i += 16
        else:
            i += 1
    return out


def check_t1_part2(t2: dict) -> dict:
    """T-1, second part: our cells as a share of the total agree with UNOPS's within 0.1 point, cell by cell."""
    u = unops_table3()
    rows = {r["label"]: r for r in t2["rows"]}
    grand = rows[TOTAL][TOTAL]
    cells, worst = [], 0.0
    for res in PLACES + [TOTAL]:
        for dest in UNOPS["order"]:
            ours = 100 * rows[res][dest] / grand
            theirs = u.get(res, {}).get(dest)
            if theirs is None:
                cells.append({"residence": res, "place": dest, "ours": round(ours, 3), "unops": None, "ok": False})
                continue
            d = abs(ours - theirs)
            worst = max(worst, d)
            cells.append({"residence": res, "place": dest, "ours": round(ours, 3), "unops": theirs, "ok": d <= 0.1})
    return {"source": UNOPS["title"], "url": UNOPS["url"], "rows_found": len(u), "cells": len(cells),
            "largest_difference_points": round(worst, 3), "pass": all(c["ok"] for c in cells),
            "mismatches": [c for c in cells if not c["ok"]]}


def main() -> None:
    gate = {}
    for year, tables in TABLES.items():
        d = OUT / str(year)
        d.mkdir(parents=True, exist_ok=True)
        for n, spec in tables.items():
            t = transcribe(year, n)
            t["sum_check"] = check_sums(t, spec)
            (d / f"table_{n}.json").write_text(json.dumps(t, indent=1, ensure_ascii=False))
            ok = not t["problems"] and not t["sum_check"]
            gate[f"{year}/{n}"] = ok
            print(f"{year} table {n:>2} (p. {','.join(map(str, spec['pages']))}): {len(t['rows']):>3} rows, "
                  f"{len(t['problems'])} problems, {len(t['sum_check'])} sum mismatches {'' if ok else '  <-- look'}")
            for pr in (t["problems"] + t["sum_check"])[:6]:
                print("      ", pr)
    CHECKS.mkdir(parents=True, exist_ok=True)
    (CHECKS / "komuter_sums.json").write_text(json.dumps(gate, indent=1))
    t2 = json.loads((OUT / "2023" / "table_2.json").read_text())
    t1 = json.loads((OUT / "2023" / "table_1.json").read_text())
    res = check_t1(t2)
    # Table 1's commuters are the residents of Table 2 who leave their own city: the row total minus the diagonal
    r2 = {r["label"]: r for r in t2["rows"]}
    res["table1_vs_table2"] = [{"residence": r["label"], "commuters": r["commuters"],
                                "table2_off_diagonal": r2[r["label"]][TOTAL] - r2[r["label"]][r["label"]],
                                "ok": r["commuters"] == r2[r["label"]][TOTAL] - r2[r["label"]][r["label"]]}
                               for r in t1["rows"] if r["label"] in PLACES]
    res["pass"] = res["pass"] and all(x["ok"] for x in res["table1_vs_table2"])
    (CHECKS / "T-1_part1.json").write_text(json.dumps(res, indent=1))
    bad = [x for x in res["rows"] + res["columns"] + res["table1_vs_table2"] if not x["ok"]]
    print(f"T-1 part 1 (sums and Table 1 against Table 2): {'PASS' if res['pass'] else 'FAIL'}; {len(bad)} mismatches")
    for x in bad:
        print("   ", x)
    res2 = check_t1_part2(t2)
    (CHECKS / "T-1_part2.json").write_text(json.dumps(res2, indent=1))
    print(f"T-1 part 2 (against UNOPS 2024 Table 3): {'PASS' if res2['pass'] else 'FAIL'}; {res2['cells']} cells, "
          f"{res2['rows_found']} rows found, largest difference {res2['largest_difference_points']} points")
    for x in res2["mismatches"][:10]:
        print("   ", x)
    t1_all = {"check": "T-1", "pass": res["pass"] and res2["pass"], "part1": "T-1_part1.json", "part2": "T-1_part2.json"}
    (CHECKS / "T-1.json").write_text(json.dumps(t1_all, indent=1))
    print(f"T-1: {'PASS' if t1_all['pass'] else 'FAIL'}")


if __name__ == "__main__":
    main()
