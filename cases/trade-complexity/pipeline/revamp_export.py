"""Export the trade case's records for its pages (web/src/data/revamp/*.json, web/public/data/*.json) and the small
file the site's tools read (web/src/data/summary.json).

    python3 pipeline/revamp_export.py

Standard library only, so it runs on the laptop that builds the page. Everything is read from what the run wrote:
  - data/checks/TR-*.json: each check's outcome, values and rule (the top-level files only);
  - data/revamp/inputs/: BPS's statistics tables, its WebAPI records (2023 onward) and the small official series;
  - data/revamp/derived/complexity/: the 2024 product space and product complexity;
  - spec/revamp-2026-10.md: the ids of its checks table and the dates and titles of its amendments;
  - docs/trade/page-facts.json: the outside facts the page prints (the history chapter and a few rules and statements),
    each tied to a quote in a research note; every quote is looked up in its note here and the export stops if one is
    missing. Its `claims` part says who wrote a figure's sentence, gives one form to a role, takes a company's name out
    of a quote and marks an entry the page shows as not tested, each tied to claims.md in the same way;
  - data/research-2026-11-30/history/calc/: the World Bank series behind the history chapter's chart (Amendment 3);
  - data/revamp/claims/claims_vs_records.json: the claims set beside the records, when it exists;
  - data/checks/TR-N1.json to TR-N3.json and data/revamp/derived/network/viz.json: the three measurements of the trade
    network (spec Amendment 9) and the picture's fixed layout. They leave as ranks, counts and shares only: no dollar
    value of BACI's is written, and a link or a point's size is a share of the largest or of the total shown.
Nothing is typed and nothing is computed beyond sums, shares and ratios of what the records hold. Where a sum here
repeats one a check made (the nickel chain's yearly exports, China's share), the two are compared and the export stops
if they differ. BACI figures leave only as shares (decision 2); UN Comtrade is not read (decision 3).
"""
from __future__ import annotations

import csv
import gzip
import json
import re
import unicodedata
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
DATA = CASE / "data"
CHK, INP, DER = DATA / "checks", DATA / "revamp" / "inputs", DATA / "revamp" / "derived"
WEB = CASE / "web" / "src" / "data"
OUT = WEB / "revamp"
PUB = CASE / "web" / "public" / "data"
SPEC = CASE / "spec" / "revamp-2026-10.md"
DOCS = REPO / "docs"
FACTS = DOCS / "trade" / "page-facts.json"
WDI_TSV = DATA / "research-2026-11-30" / "history" / "calc" / "wdi_idn_trade_composition_1960-2025.tsv"
CLAIMS = DATA / "revamp" / "claims" / "claims_vs_records.json"
QUESTION = "What does Indonesia trade with the world, and did hilirisasi pay off?"
IDS = ["TR-1a", "TR-1b", "TR-1c", "TR-2a", "TR-2b", "TR-2c", "TR-3a", "TR-3b", "TR-4a", "TR-4b", "TR-4c", "TR-5a", "TR-5b",
       "TR-6a", "TR-7a", "TR-7b", "TR-8a", "TR-8b", "TR-M1", "TR-M2", "TR-M3", "TR-M4"]


def load(p: Path):
    return json.loads(p.read_text()) if p.exists() else None


def write(name: str, obj, folder: Path = OUT) -> int:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))
    return (folder / name).stat().st_size


def rows(p: Path) -> list[dict]:
    opener = gzip.open if p.suffix == ".gz" else open
    with opener(p, "rt", newline="") as fh:
        return list(csv.DictReader(fh))


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def close(a: float, b: float, tol: float = 1e-6) -> bool:
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def C(cid: str) -> dict:
    d = load(CHK / f"{cid}.json")
    if d is None:
        raise SystemExit(f"{cid}: no record in data/checks")
    return d


# ── the spec: the ids its checks table holds (every one must have a record), and its dated amendments ───────────
def spec_checks() -> set:
    return {m.group(1) for ln in SPEC.read_text().splitlines() if (m := re.match(r"\|\s*(TR-\d+[a-c])\s*\|", ln))}


def spec_amendments() -> list[dict]:
    out = []
    for ln in SPEC.read_text().splitlines():
        m = re.match(r"\*\*Amendment (\d+), (\d+ \w+ \d{4}): (.*?)\*\*", ln)
        if m:
            out.append({"n": int(m.group(1)), "date": m.group(2), "title": m.group(3).rstrip(".")})
    return out


# ── names ───────────────────────────────────────────────────────────────────────────────────────────────────────
def iso3_names() -> dict:
    return {r["country_iso3"]: r["country_name"] for r in rows(DER / "baci_hs92" / "country_codes.csv")}


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", " ", str(s).upper())).strip()


SHORT = {"United States of America": "United States", "USA": "United States", "Rep. of Korea": "South Korea",
         "Republic of Korea": "South Korea", "Viet Nam": "Vietnam", "Russian Federation": "Russia",
         "China, Hong Kong SAR": "Hong Kong", "Other Asia, nes": "Taiwan", "Türkiye": "Turkey",
         "United Arab Emirates": "United Arab Emirates", "Lao People's Dem. Rep.": "Laos", "Brunei Darussalam": "Brunei"}


def partner_names() -> dict:
    """BPS's partner label (as the WebAPI writes it) -> an English name, through the ISO3 table the run fixed."""
    names = iso3_names()
    out = {}
    for r in rows(INP / "bps_partners" / "partner_iso3.csv"):
        en = names.get(r["iso3"])
        if en:
            out[r["key"]] = SHORT.get(en, en)
    return out


def hs2_names() -> dict:
    """Chapter names in English, as BPS's own annual book prints them (the 2007 import book), in sentence case."""
    out = {}
    for r in rows(INP / "bps_books" / "m_hs2.csv"):
        if r["book"].startswith("M2007") and re.fullmatch(r"\d\d", r["code"]):
            s = r["label"].strip().capitalize()
            out[r["code"]] = s
    return out


# Headings whose name, built from the first words of their first line, misleads (heading 0804 holds dates first and
# mangoes last). Each name below lists what the heading's own lines hold in BACI's product table; hs4_names() checks
# that every word given under "holds" is in those lines and stops if one is not.
HS4_SAID = {
    "0804": ("Dates, figs, pineapples, avocados, guavas, mangoes and mangosteens", ["dates", "figs", "pineapples", "avocados", "guavas, mangoes and mangosteens"]),
    "0302": ("Fish, fresh or chilled", ["fresh or chilled"]),
    "6505": ("Hats and other headgear, knitted or of textile fabric, and hair-nets", ["Hats and other headgear", "Hair-nets"]),
    "0714": ("Cassava, sweet potatoes and similar roots and tubers", ["manioc (cassava)", "sweet potatoes"]),
    "0910": ("Ginger, saffron, turmeric and other spices", ["ginger", "saffron", "turmeric"]),
    "0708": ("Peas and beans, fresh or chilled", ["peas", "beans", "fresh or chilled"]),
    "0713": ("Peas, beans and lentils, dried", ["peas", "beans", "lentils", "dried"]),
    "6307": ("Other made-up textile articles (cleaning cloths, life-jackets and others)", ["cleaning cloths", "Life-jackets", "made up articles"]),
    "1006": ("Rice", ["rice"]),
    "5305": ("Coconut fibre (coir), abaca and other plant fibres", ["Coconut (coir)", "Abaca", "other vegetable textile fibres"]),
    "0501": ("Human hair, unworked", ["hair, human, unworked"]),
    "7108": ("Gold", ["gold"]),
    "2709": ("Crude petroleum oil", ["petroleum oils", "crude"]),
    "2301": ("Flours and meals of meat or fish", ["of meat", "of fish"]),
    "4007": ("Vulcanised rubber thread and cord", ["vulcanised, thread and cord"]),
    "6405": ("Other footwear", ["Footwear"]),
}


def hs4_names() -> dict:
    """An HS4 heading's name, from BACI's own HS6 descriptions: the part before the colon, then what the heading's
    lines have in common after it (or, where they share nothing, the first line's first clause, marked "and similar")."""
    lines = defaultdict(list)
    for r in rows(DER / "baci_hs92" / "product_codes.csv"):
        lines[r["code"].zfill(6)[:4]].append(r["description"])
    out = {}
    for h, ds in lines.items():
        head = ds[0].split(":")[0].strip()
        tails = [d.split(":", 1)[1].strip() for d in ds if ":" in d and d.split(":")[0].strip() == head]
        if not tails:
            out[h] = head
            continue
        words = [re.split(r"\s+", re.split(r"[,;(]", t)[0].strip()) for t in tails]
        common = []
        for ws in zip(*words):
            if len(set(ws)) != 1:
                break
            common.append(ws[0])
        clause = " ".join(common) if common else " ".join(words[0])
        clause = clause[:60].rstrip()
        clause = re.sub(r"\s+(of|with|for|in)$", "", clause)
        clause = "" if clause in ("of", "with", "for", "in") else clause
        out[h] = f"{head}: {clause}" + ("" if common or len(tails) == 1 else " and similar") if clause else head
    for h, (said, holds) in HS4_SAID.items():
        text = " ".join(lines.get(h, []))
        for w in holds:
            if w not in text:
                raise SystemExit(f"HS4_SAID {h}: {w!r} is not in the heading's lines")
        out[h] = said
    return out


# ── BPS's statistics tables ─────────────────────────────────────────────────────────────────────────────────────
GROUPS = [("china", "China", "Tiongkok"), ("asean", "ASEAN", "ASEAN"), ("japan", "Japan", "Jepang"),
          ("usa", "United States", "Amerika Serikat"), ("eu", "European Union", "Uni Eropa"),
          ("korea", "South Korea", "Korea Selatan")]


def bps_table(name: str) -> dict:
    t = defaultdict(dict)
    for r in rows(INP / "bps_tables" / f"{name}.csv"):
        v = num(r["value_musd"])
        if v is not None:
            t[r["partner"]][int(r["year"])] = v
    return t


def flows() -> dict:
    """The opening picture: BPS's exports by destination and imports by origin, year by year, US$ million."""
    x, m = bps_table("exports_by_destination"), bps_table("imports_by_origin")
    man = load(INP / "bps_tables" / "manifest.json")

    def side(t):
        years = sorted(y for y in t["Jumlah"] if all(y in t[lab] for _, _, lab in GROUPS))
        out = {}
        for y in years:
            parts = {k: t[lab][y] for k, _, lab in GROUPS}
            parts["rest"] = round(t["Jumlah"][y] - sum(parts.values()), 1)
            out[y] = {"total": t["Jumlah"][y], "parts": parts}
        return out
    X, M = side(x), side(m)
    return {"groups": [{"k": k, "say": say} for k, say, _ in GROUPS] + [{"k": "rest", "say": "Everyone else"}],
            "exports": X, "imports": M,
            "exports_total": {y: v for y, v in sorted(x["Jumlah"].items())},
            "imports_total": {y: v for y, v in sorted(m["Jumlah"].items())},
            "tables": {"exports": "BPS, exports by main destination country (table MTAxMCMx), FOB",
                       "imports": "BPS, imports by main country of origin (table MTAzNiMx), CIF"},
            "dataset": man.get("dataset")}


def migas() -> dict:
    v = {int(r["year"]): {k: num(r[k]) for k in r if k != "year"} for r in rows(INP / "bps_tables" / "migas_value.csv")}
    w = {int(r["year"]): {k: num(r[k]) for k in r if k != "year"} for r in rows(INP / "bps_tables" / "migas_weight.csv")}
    out = {}
    for y in sorted(v):
        a = v[y]
        out[y] = {"x": a["crude_x"] + a["products_x"] + a["gas_x"], "m": a["crude_m"] + a["products_m"] + a["gas_m"],
                  "oil_x": a["crude_x"] + a["products_x"], "oil_m": a["crude_m"] + a["products_m"], "gas_x": a["gas_x"],
                  "oil_x_kt": w[y]["crude_x"] + w[y]["products_x"], "oil_m_kt": w[y]["crude_m"] + w[y]["products_m"],
                  "crude_m": a["crude_m"], "products_m": a["products_m"]}
    return out


# ── the WebAPI records ──────────────────────────────────────────────────────────────────────────────────────────
CHAIN_GROUPS = [("npi", "Ferronickel and nickel pig iron", ("720260",)),
                ("stainless", "Stainless steel", ("7218", "7219", "7220", "7221", "7222", "7223")),
                ("matte", "Nickel matte", ("750110",)),
                ("mhp", "MHP and other intermediates", ("750120",)),
                ("metal", "Unwrought nickel", ("7502",)),
                ("sulphate", "Nickel sulphate", ("283324",)),
                ("other", "Other nickel articles", ("75",))]


def chain_group(code: str) -> str | None:
    for k, _, pre in CHAIN_GROUPS[:-1]:
        if code.startswith(pre):
            return k
    return "other" if code.startswith("75") else None


def api_codes() -> list[dict]:
    return rows(INP / "bps_api_codes" / "records.csv.gz")


def nickel_series(recs: list[dict], tr4b: dict, tr4c: dict) -> dict:
    """The nickel chain's exports from BPS's 8-digit records: by month and product group, value and net weight; the
    yearly sums must equal the ones TR-4b used."""
    pn = partner_names()
    month = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))
    year = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))
    dest = defaultdict(lambda: defaultdict(float))
    cells = defaultdict(float)
    ore = defaultdict(lambda: [0.0, 0.0])
    ore_m = defaultdict(lambda: defaultdict(float))
    for r in recs:
        if r["flow"] == "M" and r["code"].startswith("2604"):
            ore_m[int(r["year"])][pn.get(_norm(r["partner"]), r["partner"])] += num(r["netweight_kg"]) or 0.0
        if r["flow"] != "X":
            continue
        y, mth, code = int(r["year"]), int(r["month"]), r["code"]
        v, kg = num(r["value_usd"]) or 0.0, num(r["netweight_kg"]) or 0.0
        if code.startswith("850760"):
            cells[y] += v
        if code.startswith("2604"):
            ore[y][0] += v
            ore[y][1] += kg
        g = chain_group(code)
        if not g:
            continue
        a = month[f"{y}-{mth:02d}"][g]
        a[0] += v
        a[1] += kg
        b = year[y][g]
        b[0] += v
        b[1] += kg
        if y == 2025:
            dest[g][pn.get(_norm(r["partner"]), r["partner"])] += v
    for y, want in tr4b["value"]["X_usd"].items():
        got = sum(v[0] for v in year[int(y)].values())
        if not close(got, want):
            raise SystemExit(f"nickel chain {y}: the export's sum {got:.0f} differs from TR-4b's {want:.0f}")
    # TR-4c's share, made again from the same records
    for y, want in tr4c["value"]["share"].items():
        yy = year[int(y)] if int(y) >= 2023 else None
        if yy:
            batt = yy["mhp"][0] + yy["sulphate"][0] + yy["metal"][0] + cells[int(y)]
            chain = sum(v[0] for v in yy.values())
            if not close(batt / (chain + cells[int(y)]), want, 1e-5):
                raise SystemExit(f"battery share {y}: {batt / (chain + cells[int(y)]):.5f} differs from TR-4c's {want:.5f}")
    months = sorted(month)
    full = {y: len([m for m in months if m.startswith(str(y))]) == 12 for y in year}
    top = {}
    for g, d in dest.items():
        tot = sum(d.values())
        top[g] = {"total": tot, "partners": [[k, v] for k, v in sorted(d.items(), key=lambda kv: -kv[1])[:5]]}
    return {"groups": [{"k": k, "say": say, "codes": list(pre)} for k, say, pre in CHAIN_GROUPS],
            "months": months,
            "monthly": {g: {"usd": [round(month[m][g][0]) for m in months], "kg": [round(month[m][g][1]) for m in months]}
                        for g, _, _ in CHAIN_GROUPS},
            "yearly": {y: {g: {"usd": round(v[0]), "kg": round(v[1])} for g, v in d.items()} for y, d in sorted(year.items())},
            "complete_years": sorted(y for y, ok in full.items() if ok),
            "cells_usd": {y: round(v) for y, v in sorted(cells.items())},
            "ore_exports": {y: {"usd": round(v[0]), "kg": round(v[1])} for y, v in sorted(ore.items())},
            "ore_imports": {y: {"kg": sum(d.values()), "top": max(d, key=d.get), "top_share": max(d.values()) / sum(d.values())}
                            for y, d in sorted(ore_m.items()) if sum(d.values()) > 0},
            "destinations_2025": top}


def explorer() -> dict:
    """What Indonesia sold and bought, by HS chapter and partner, 2023-2025 (BPS WebAPI, yearly by chapter)."""
    pn, hn = partner_names(), hs2_names()
    recs = rows(INP / "bps_api_chapters" / "records.csv.gz")
    man = load(INP / "bps_api_chapters" / "manifest.json")
    cube = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))     # (flow, year) -> chapter -> partner -> usd
    for r in recs:
        p = pn.get(_norm(r["partner"]), r["partner"].title())
        cube[(r["flow"], int(r["year"]))][r["code"].zfill(2)][p] += num(r["value_usd"]) or 0.0
    partners = sorted({p for d in cube.values() for c in d.values() for p in c})
    pid = {p: i for i, p in enumerate(partners)}
    out = {"years": man["years"], "partners": partners, "chapters": {c: hn.get(c, f"Chapter {c}") for c in man["chapters"]},
           "X": {}, "M": {}, "retrieved": man["retrieved"][:10]}
    for (flow, y), chs in cube.items():
        tot = sum(sum(c.values()) for c in chs.values())
        byp = defaultdict(lambda: defaultdict(float))
        for c, ps in chs.items():
            for p, v in ps.items():
                byp[p][c] += v
        out[flow][y] = {
            "total": round(tot),
            "ch": {c: [round(sum(ps.values())), [[pid[p], round(v)] for p, v in sorted(ps.items(), key=lambda kv: -kv[1])[:8]]]
                   for c, ps in sorted(chs.items())},
            "pt": {pid[p]: [round(sum(cs.values())), [[c, round(v)] for c, v in sorted(cs.items(), key=lambda kv: -kv[1])[:8]]]
                   for p, cs in sorted(byp.items(), key=lambda kv: -sum(kv[1].values()))[:60]}}
    return out


# ── the chapters ────────────────────────────────────────────────────────────────────────────────────────────────
def basket(fl: dict) -> dict:
    a, b, c, m1 = C("TR-1a"), C("TR-1b"), C("TR-1c"), C("TR-M1")
    names, hn = iso3_names(), hs2_names()
    stages = {}
    for y, d in a["reported"]["yearly_1995_2024"].items():
        s = d["by_stage"]
        tot = sum(s.values())
        stages[y] = {k: 100 * s[k] / tot for k in ("raw", "processed", "finished")} | {"other": 100 * (s["bec7"] + s["unmapped"]) / tot}
    bps_total = sum(fl["exports_total"][y] for y in (2022, 2023, 2024)) * 1e6
    G = c["value"]["G_usd"]
    xs, ms = m1["reported"]["exports_by_year"], m1["reported"]["imports_by_year"]
    # China's share of 2025, made again from the tables the opening picture uses
    for side, ser in (("exports", xs), ("imports", ms)):
        got = 100 * fl[side][2025]["parts"]["china"] / fl[side][2025]["total"]
        if not close(got, ser["2025"], 1e-4):
            raise SystemExit(f"China's {side} share 2025: {got:.4f} differs from TR-M1's {ser['2025']:.4f}")
    top = lambda v, f: [[f(k), val] for k, val in v["top3"]]  # noqa: E731
    return {
        "tr1a": {"status": a["status"], "delta": a["value"]["delta_pts"], "S_before": a["value"]["S_2000_2002"],
                 "S_after": a["value"]["S_2022_2024"], "finished": a["reported"]["finished_alone"],
                 "tonnes": {"before": a["reported"]["tonnes"]["before"]["S"], "after": a["reported"]["tonnes"]["after"]["S"]},
                 "bec5": {"before": a["reported"]["bec5_on_hs12"]["bec5_before"]["S"], "after": a["reported"]["bec5_on_hs12"]["bec5_after"]["S"]},
                 "stages": stages, "may_show": a["shown_on_page"]["page_may_show"]},
        "tr1b": {"status": b["status"], "n_agree": b["value"]["n_agree"], "n_pairs": b["value"]["n_pairs"],
                 "differing": [{"id": d["id"], "baci": d["baci"], "bps": d["bps"], "diff": d["diff_pts"]} for d in b["value"]["differing"]],
                 "india": b["reported"]["india_export_share"]},
        "tr1c": {"status": c["status"], "excess_pct": 100 * G / bps_total,
                 "by_destination": {"share": 100 * c["value"]["by_destination"]["share_of_G"],
                                    "top3": top(c["value"]["by_destination"], lambda k: SHORT.get(names.get(k, k), names.get(k, k)))},
                 "by_chapter": {"share": 100 * c["value"]["by_chapter"]["share_of_G"],
                                "top3": top(c["value"]["by_chapter"], lambda k: hn.get(k, k))},
                 "top3_share_of_G": {"by_destination": [100 * v / G for _, v in c["value"]["by_destination"]["top3"]],
                                     "by_chapter": [100 * v / G for _, v in c["value"]["by_chapter"]["top3"]]},
                 "singapore_share": 100 * c["reported"]["singapore_gap_usd"] / G},
        "trm1": {"exports": m1["value"]["exports"], "imports": m1["value"]["imports"],
                 "exports_by_year": xs, "imports_by_year": ms, "notes": m1["notes"]},
    }


def oil_split(b: dict) -> dict:
    """TR-2b's own sum (its rule: u = value / weight per group; P = sum (u1 - u0) q0; V = sum (q1 - q0) u0), made once
    between the first and the last year the check reads. The yearly parts are made again here first and must equal the
    check's, or the export stops."""
    v = {int(r["year"]): r for r in rows(INP / "bps_tables" / "migas_value.csv")}
    w = {int(r["year"]): r for r in rows(INP / "bps_tables" / "migas_weight.csv")}

    def parts(y0: int, y1: int) -> tuple[float, float, float]:
        P = V = ch = 0.0
        for g in ("crude_m", "products_m"):
            q0, q1, v0, v1 = num(w[y0][g]), num(w[y1][g]), num(v[y0][g]), num(v[y1][g])
            P += (v1 / q1 - v0 / q0) * q0
            V += (q1 - q0) * (v0 / q0)
            ch += v1 - v0
        return P, V, ch
    for r in b["value"]["years"]:
        P, V, ch = parts(r["year"] - 1, r["year"])
        if not (close(P, r["P"], 1e-6) and close(V, r["V"], 1e-6) and close(ch, r["change"], 1e-6)):
            raise SystemExit(f"TR-2b {r['year']}: the export's split ({P:.1f}, {V:.1f}) differs from the check's ({r['P']:.1f}, {r['V']:.1f})")
    y0, y1 = b["value"]["years"][0]["year"] - 1, b["value"]["years"][-1]["year"]
    P, V, ch = parts(y0, y1)
    kt = lambda y: num(w[y]["crude_m"]) + num(w[y]["products_m"])  # noqa: E731
    return {"from": y0, "to": y1, "P": P, "V": V, "change": ch, "remainder": ch - P - V, "kt_from": kt(y0), "kt_to": kt(y1)}


def fuel(mg: dict) -> dict:
    a, b, c, m2 = C("TR-2a"), C("TR-2b"), C("TR-2c"), C("TR-M2")
    lines = {k: [{"code": x["code"], "description": x["description"]} for x in v if x["included"]]
             for k, v in c["lines"]["lines"].items()}
    mp = c["months_present_at_the_run"]
    last = max(int(y) for y in mp)
    return {
        "tr2a": {"status": a["status"], "n": a["value"]["n_counting"], "years": a["value"]["years"],
                 "biodiesel": a["reported"]["biodiesel_million_kl"],
                 "usda": {"status": a["reported"]["usda_series_in_place_of_esdm"]["status"],
                          "n": a["reported"]["usda_series_in_place_of_esdm"]["n_counting"]}},
        "tr2b": {"status": b["status"], "n_price": b["value"]["n_price"], "n_volume": b["value"]["n_volume"],
                 "n_years": b["value"]["n_years"], "years": b["value"]["years"], "whole": oil_split(b),
                 "apart": b["reported"]["crude_and_products_apart"], "exports": b["reported"]["exports"],
                 "corr_tonnes": b["reported"]["correlation_balance_vs_oil_deficit_tonnes"],
                 "corr_price": b["reported"]["correlation_balance_vs_crude_price"]},
        "tr2c": {"status": c["status"], "diesel": c["value"]["diesel"], "rice": c["value"]["rice"],
                 "corn": c["value"]["corn"], "statements": c["statements"], "lines": lines,
                 "last_month": f"{last}-{max(mp[str(last)]):02d}"},
        "trm2": {"imports_musd": m2["value"]["bps_oil_gas_imports_musd_cif"], "gasoil": m2["value"]["esdm_gasoil_imports_million_kl"],
                 "claims": [{k: x[k] for k in ("year", "amount", "unit", "who_when", "volume_stated")} for x in m2["value"]["esdm_savings_claims"]],
                 "bi": {k: m2["value"]["bank_indonesia_wp_05_2025"][k] for k in ("ref", "quote")}, "labels": m2["labels"]},
        "migas": mg,
    }


def food() -> dict:
    m4, a = C("TR-M4"), C("TR-6a")
    idr = defaultdict(dict)
    for k, v in a["kementan_idr"].items():
        mm = re.match(r"\('(\w+)', (\d{4})\)", k)
        idr[mm.group(1)][mm.group(2)] = v
    return {"trm4": {"rice_tonnes": {y: v for y, v in m4["value"]["rice_imports_tonnes"].items() if v is not None},
                     "table_1043": m4["value"]["bps_table_1043_tonnes"], "notes": m4["notes"]},
            "tr6a": {"status": a["status"], "kementan": idr}}


def palm() -> dict:
    a, b = C("TR-3a"), C("TR-3b")
    return {"tr3a": {"status": a["status"], **a["value"], "yearly": a["reported"]["yearly"],
                     "values": a["reported"]["values_in_place_of_volumes"], "bps_split": a["reported"]["bps_split_2019_2023"],
                     "no_quantity_share": a["reported"]["value_share_of_flows_without_a_quantity"]},
            "tr3b": {"status": b["status"]}}


def ore_count(b: dict, usgs: dict) -> dict:
    """TR-4b's ratio with its parts, and what the ratio would be on two other ore counts the study's records hold: the
    energy minister's figure for 2023 (claim G-24, read from the claims record), and ore growing from 2024 to 2025 as
    the nickel mined did (USGS). The check's own outcome is not touched; these are shown beside it."""
    v = b["value"]
    R, X, M, O, p, muv = v["R"], v["X_usd"], v["M_usd"], v["O_mt"], v["p_const_2010_usd_per_t"], v["muv"]
    parts = {}
    for y in R:
        price = p * muv[y] / 100                      # the 2017-2019 ore price in that year's dollars
        ore_value = O[y] * 1e6 * price
        if not close((X[y] - M[y]) / ore_value, R[y], 1e-6):
            raise SystemExit(f"TR-4b {y}: the export's ratio {(X[y] - M[y]) / ore_value:.4f} differs from the check's {R[y]:.4f}")
        parts[y] = {"net_usd": X[y] - M[y], "ore_price_usd_t": price, "ore_value_usd": ore_value}
    g24 = [c for c in (load(CLAIMS) or {"claims": []})["claims"] if c["id"] == "G-24"]
    m = re.search(r"smelter need (\d+) Mt \(2023\)", (g24[0].get("figure") or {}).get("text") or "") if g24 else None
    if not m:
        raise SystemExit("claim G-24's 2023 smelter figure is not in the claims record")
    minister_2023 = float(m.group(1))
    grown_2025 = O["2024"] * usgs["2025"] / usgs["2024"]
    return {"parts": parts,
            "O_rise": O["2025"] / O["2024"] - 1, "mined_rise": usgs["2025"] / usgs["2024"] - 1, "X_rise": X["2025"] / X["2024"] - 1,
            "minister_2023_mt": minister_2023, "R_2023_at_minister": R["2023"] * O["2023"] / minister_2023,
            "grown_2025_mt": grown_2025, "R_2025_at_mined_growth": R["2025"] * O["2025"] / grown_2025}


def nickel(recs: list[dict]) -> dict:
    a, b, c, s7a, s7b = C("TR-4a"), C("TR-4b"), C("TR-4c"), C("TR-7a"), C("TR-7b")
    usgs = {r["year"]: int(r["tonnes_ni"]) for r in rows(INP / "usgs" / "nickel_mine_output.csv")}
    return {
        "tr4a": {"status": a["status"], **a["value"], "price_part": a["reported"]["price_part"], "usgs": usgs},
        "tr4b": {"status": b["status"], "R": b["value"]["R"], "X": b["value"]["X_usd"], "M": b["value"]["M_usd"],
                 "O": b["value"]["O_mt"], "p": b["value"]["p_const_2010_usd_per_t"], "muv": b["value"]["muv"],
                 "R_without_coal": b["reported"]["R_without_coal"], "inputs": b["reported"]["imports_by_input_usd"],
                 "years": b["value"]["scored_years"], "ore_count": ore_count(b, usgs)},
        "tr4c": {"status": c["status"], "share": c["value"]["share"], "with_matte": c["reported"]["share_with_matte"],
                 "from_2019": c["reported"]["series_from_2019"]},
        "tr7a": {"status": s7a["status"], "n_quarters": s7a["value"]["n_quarters"], "yearly": (s7a.get("reported") or {}).get("yearly_version")},
        "tr7b": {"status": s7b["status"], **s7b["value"], "provinces": s7b["reported"]["each_province"]},
        "series": nickel_series(recs, b, c),
    }


def goods() -> dict:
    a, m3 = C("TR-5a"), C("TR-M3")
    wdi = {r["year"]: num(r["pct"]) for r in rows(INP / "wdi" / "manf_share.csv") if r["iso3"] == "IDN"}
    return {"tr5a": {"status": a["status"], "gaps": a["value"]["gate"]["gaps_pts"], "wdi": wdi},
            "tr5b": {"status": C("TR-5b")["status"]},
            "trm3": {k: {"yearly": v["yearly_usd"], "before": v["mean_2017_2019"], "after": v["mean_2022_2024"]}
                     for k, v in m3["value"].items()}}


def nextp() -> tuple[dict, dict]:
    a, b = C("TR-8a"), C("TR-8b")
    n4, hn = hs4_names(), hs2_names()
    name = lambda h: n4.get(h, h)  # noqa: E731
    space = load(DER / "complexity" / "product_space_2024.json")
    nodes = [{"id": n["id"], "n": name(n["id"]), "x": n["x"], "y": n["y"], "z": n["z"], "c": n["hs2"],
              "t": round(n["trade_kusd"] / 1e3), "p": n["pci"], "l": 1 if n["idn_lit"] else 0} for n in space["nodes"]]
    lit = sum(n["l"] for n in nodes)
    lists = b["reported"]["lists"]
    return ({"tr8a": {"status": a["status"], "n": a["value"]["n"], "median_pci": a["value"]["median_pci_2024"],
                      "products": [{**p, "name": name(p["hs4"])} for p in a["reported"]["new_products"]],
                      "density": a["reported"]["density_of_the_50_most_complex_not_exported"]["windows"],
                      "density_sd": a["reported"]["density_of_the_50_most_complex_not_exported"]["yoy_change_sd_1996_2024"]},
             "tr8b": {"status": b["status"], "overlap_years": 100 * b["value"]["overlap_years"],
                      "overlap_classifications": 100 * b["value"]["overlap_classifications"],
                      "top100": {k: 100 * v for k, v in b["reported"]["top_100"].items()},
                      "list": [{"hs4": h, "name": name(h), "chapter": hn.get(h[:2], h[:2]),
                                "in_all": all(h in lists[k] for k in lists)} for h in lists["HS92 2022-2024"]]},
             "space": {"year": space["year"], "products": len(nodes), "lit": lit, "links": len(space["edges"])}},
            {"year": space["year"], "nodes": nodes, "edges": space["edges"], "chapters": hn})


# ── the outside facts: the history chapter and a few rules and statements ───────────────────────────────────────
def _nq(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    for ch in "‘’":
        s = s.replace(ch, "'")
    for ch in "“”":
        s = s.replace(ch, '"')
    return re.sub(r"\s+", " ", s)


def facts() -> tuple[dict, dict]:
    d = load(FACTS)
    notes: dict[str, str] = {}

    def note(n: str) -> str:
        if n not in notes:
            p = DOCS / n if "/" in n else DOCS / "trade" / "research" / n
            notes[n] = _nq(p.read_text())
        return notes[n]

    def one(f: dict, where: str) -> dict:
        for q in f["quotes"]:
            n, q = (q["note"], q["q"]) if isinstance(q, dict) else (f["note"], q)
            if _nq(q) not in note(n):
                raise SystemExit(f"page-facts {where}: quote not found in {n}: {q[:80]}")
        s = d["sources"][f["src"]]
        return {"text": f["text"], "source": s["label"], "url": s["url"]}
    eras = [{"id": e["id"], "years": e["years"], "title": e["title"], "kind": e["kind"], "sold": e["sold"], "bought": e["bought"],
             "facts": [one(f, e["id"]) for f in e["facts"]], "table": e.get("table")} for e in d["history"]]
    ctx = {f["id"]: one(f, f["id"]) for f in d["context"]}
    wdi, head = [], None
    updated = None
    for ln in WDI_TSV.read_text().splitlines():
        if ln.startswith("#"):
            m = re.search(r"lastupdated (\d{4}-\d{2}-\d{2})", ln)
            updated = m.group(1) if m else updated
            continue
        cells = ln.split("\t")
        if head is None:
            head = cells
            continue
        r = dict(zip(head, cells))
        wdi.append({"year": int(r["year"]), "x_bn": num(r["X_bn"]), "m_bn": num(r["M_bn"]),
                    "x": {k: num(r[c]) for k, c in (("fuel", "X_fuel%"), ("food", "X_food%"), ("agri", "X_agriraw%"), ("ores", "X_oresmet%"), ("manuf", "X_manuf%"))},
                    "m": {k: num(r[c]) for k, c in (("food", "M_food%"), ("fuel", "M_fuel%"), ("manuf", "M_manuf%"))}})
    return ({"eras": eras, "wdi": wdi, "wdi_updated": updated,
             "wdi_credit": "World Bank, World Development Indicators (CC BY 4.0); the World Bank builds these shares from UN Comtrade"},
            {"facts": ctx})


THEMES = [("export value", "Export value"), ("value added / multiplier", "Value added"), ("who benefits", "Who benefits"), ("jobs", "Jobs"),
          ("investment", "Investment"), ("imports and inputs", "Imports and inputs"), ("environment and health", "Environment and health"),
          ("trade disputes", "Trade disputes")]
CHAIN72 = ("the nickel chain plus all of chapter 72", "the nickel chain with all iron and steel")
ORGS = [("BPS", "BPS"), ("USGS", "US Geological Survey"), ("World Bank", "World Bank"), ("ESDM", "ESDM")]


def claims(nk: dict) -> dict:
    """The claims record as the page needs it: one entry per claim, holding every quoted piece once and its figures
    under it, without the grouping by side (the page never labels a finding by side), the saved-copy paths or the
    working fields. No outcome word is changed. docs/trade/page-facts.json (`claims`) adds what the record does not
    carry as a field, each item tied to a string in claims.md: who wrote a figure's sentence, one form for a role, a
    company's name taken out of a campaign spokesman's quote (decision 7), a quote given in words where the saved copy
    holds page code, and one entry shown as not tested because its check counts another thing."""
    d = load(CLAIMS)
    if d is None:
        return {"available": False}
    F = load(FACTS)["claims"]
    note = _nq((DOCS / "trade" / "research" / "claims.md").read_text())
    for part in ("figure_text_by", "roles", "dates", "names_out", "two_versions", "in_words", "not_tested"):
        for it in F[part]:
            for q in it["quotes"]:
                if _nq(q) not in note:
                    raise SystemExit(f"page-facts claims.{part} {it.get('id') or it.get('ids')}: not found in claims.md: {q[:80]}")
    by_fig = {(it["id"], n): it for it in F["figure_text_by"] for n in it["figures"]}
    roles = {i: it["role"] for it in F["roles"] for i in it["ids"]}
    dates = {it["id"]: it["date"] for it in F["dates"]}
    names_out = {it["id"]: it for it in F["names_out"]}
    two = {it["id"]: it["say"] for it in F["two_versions"]}
    words = {it["id"]: it for it in F["in_words"]}
    untested = {it["id"]: it["say"] for it in F["not_tested"]}
    first = {}
    for c in d["claims"]:
        first.setdefault(c["id"], c)

    def outlet(url: str) -> str | None:
        host = re.sub(r"^https?://(www\.)?", "", url).split("/")[0]
        return next((v for k, v in F["outlets"].items() if host == k or host.endswith("." + k)), None)

    def who_role(c: dict) -> tuple[str, str | None]:
        who, role = c["who"], roles.get(c["id"], c.get("role") or None)
        m = re.search(r"\s*\(same \w+(?: as ([A-Z]-\d+))?\)", f"{who} | {role or ''}")
        if m:                                           # a pointer to another entry: say whose report it is, in words
            who = re.sub(r"\s*\(same \w+(?: as [A-Z]-\d+)?\)", "", who)
            role = re.sub(r"\s*\(same \w+(?: as [A-Z]-\d+)?\)", "", role or "") or None
            ref = first.get(m.group(1)) if m.group(1) else None
            if ref and not role:
                role = roles.get(ref["id"], ref.get("role"))
        return who, role

    def src(record: str) -> str:
        return ", ".join(say for k, say in ORGS if k in (record or ""))

    out, seen = [], {}
    for c in d["claims"]:
        cid = c["id"]
        if cid not in seen:
            who, role = who_role(c)
            quotes = []
            saved_url = {sv: s_["url"] for s_ in c.get("source") or [] for sv in s_.get("saved") or []}
            outlets = {outlet(u) for u in saved_url.values()}
            for q in c.get("quote") or []:
                t = q["text"]
                if cid in names_out:
                    t = t.replace(names_out[cid]["find"], names_out[cid]["put"])
                quotes.append({"text": t, "outlet": outlet(saved_url.get(q.get("saved"), "")) if len(outlets) > 1 else None})
            en = c.get("english")
            if cid in names_out:
                o = names_out[cid]
                if o["find"] not in " ".join(q["text"] for q in c["quote"]) or o["english_find"] not in (en or ""):
                    raise SystemExit(f"{cid}: the name to take out is not in the quote")
                en = en.replace(o["english_find"], o["english_put"])
                if o["find"] in en or any(o["find"] in q["text"] for q in quotes):
                    raise SystemExit(f"{cid}: the name is still in the quote")
            if cid in words:
                quotes, en = [], words[cid]["english"]
            marks = re.findall(r"\[([^\]]*?)(?:'s)? (?:own )?(?:words|paraphrase):\]", en or "")
            told = sorted({o for o in outlets if o} if any(not re.match(r"(His|Her|Their)$", m) for m in marks) else set())
            theme = c["theme"].split(" (")[0]
            seen[cid] = {"id": cid, "slug": f"claim-{len(out) + 1}", "who": who, "role": role, "date": dates.get(cid, c.get("date")),
                         "reported_by": told[0] if len(told) == 1 and "as reported by" not in (role or "") else None,
                         "quotes": quotes, "english": en, "urls": [s_["url"] for s_ in c.get("source") or [] if s_.get("url")],
                         "theme": dict(THEMES)[theme], "in_words": (words.get(cid) or {}).get("say"),
                         "note": (names_out.get(cid) or {}).get("note_on_page") or two.get(cid), "figures": []}
            out.append(seen[cid])
        g = c.get("figure") or {}
        r = c.get("ratio")
        nickel = c["kind"] == "nickel export value"
        scored = nickel and c.get("outcome") in ("matches the records", "beside the records")
        checked = (not nickel) and bool(c.get("check")) and c.get("outcome") == "beside the records" and cid not in untested
        joined = " ".join(q["text"] for q in c.get("quote") or [])
        text = g.get("text")
        exact = bool(text) and all(piece.strip() in joined for piece in text.split(" … "))
        by = by_fig.get((cid, c.get("figure_no")))
        reason = untested.get(cid, c.get("outcome_reason"))
        seen[cid]["figures"].append({
            "n": c.get("figure_no"), "kind": "nickel" if nickel else ("other" if c["kind"] == "other figure" else "none"),
            "group": "scored" if scored else "unscored" if nickel else "checked" if checked else "rest",
            "text": text if exact else None, "part": g.get("part"), "by": by["by"] if by else None, "how": by["how"] if by else None,
            "value": g.get("value"), "unit": g.get("unit"), "currency": g.get("currency"), "usd": g.get("figure_usd"),
            "qualifier": g.get("qualifier"), "qualifier_text": g.get("qualifier_text"),
            "year": c.get("year"), "years": c.get("years"), "year_text": c.get("year_text"), "products": (c.get("products") or {}).get("as_named"),
            "counts": [{"name": (x.get("name") or "").replace(*CHAIN72), "value_usd": x.get("value_usd"), "year": x.get("year")} for x in c.get("counts") or []],
            "ratio": {"figure": r.get("figure"), "start_year": r.get("start_year"), "end_year": r.get("end_year"),
                      "recomputed": [{"name": (x.get("name") or "").replace(*CHAIN72), "value": x.get("value")} for x in r.get("recomputed") or []]} if r else None,
            "outcome": "not tested" if cid in untested else c.get("outcome"), "reason": (reason or "").replace(*CHAIN72) or None,
            "check": c.get("check") if checked else None,
            "beside": [{"name": re.sub(r"\((\d{4})\)", r"(HS \1)", x.get("name") or "").replace(*CHAIN72), "value": x.get("value"), "unit": x.get("unit"), "year": x.get("year"),
                        "src": src(x.get("record"))} for x in c.get("beside") or []],
            "not_reproduced": c.get("not_reproduced"),
            # Amendment 6: the count a match was made on and what that count holds. The record's `first_outcome` is
            # not exported: pages show the latest version only.
            "matched_by": ({k: (str(v).replace(*CHAIN72) if k in ("name", "holds") and v else v) for k, v in c["matched_by"].items() if k in ("name", "holds", "year", "years", "value_usd")}
                           if isinstance(c.get("matched_by"), dict) else None)})
    for c in out:
        kinds = {f["group"] for f in c["figures"]}
        c["group"] = "nickel" if kinds & {"scored", "unscored"} else "checked" if "checked" in kinds else "rest"
    # the ore imports the record sets beside claim G-20, made again from the 8-digit lines the nickel chapter reads
    g20 = next((f for c in out if c["id"] == "G-20" for f in c["figures"]), None)
    oi = nk["series"]["ore_imports"].get(2025)
    if g20 and oi and not (close(g20["beside"][0]["value"], oi["kg"] / 1e3, 1e-6) and close(g20["beside"][1]["value"], oi["top_share"], 1e-6)):
        raise SystemExit("nickel ore imports 2025: the export's sum differs from the claims record's")
    figs = [f for c in out for f in c["figures"]]
    n = lambda grp: sum(1 for f in figs if f["group"] == grp)  # noqa: E731
    sr = d["series"]
    return {"available": True, "claims": out, "themes": [say for _, say in THEMES],
            "n": {"claims": len(out), "entries": len(figs), "scored": n("scored"), "unscored": n("unscored"), "checked": n("checked"), "rest": n("rest"),
                  "match": sum(1 for f in figs if f["outcome"] == "matches the records")},
            "amended": any(f["matched_by"] for f in figs),
            # the two yearly counts the chart draws; Amendment 6 makes the first one the chain with nickel ore
            "series": {"years": sr["years"], "chain": sr["nickel_chain_plus_ore_usd"], "chain_has_ore": True, "chain72": sr["nickel_chain_plus_chapter_72_usd"]}}


# A record's rule, as a reader can follow it: the pointers to working notes and to the plan's numbered decisions are
# taken out or said in full; no definition, window or mark is touched.
RULE_SAID = [(" as fuel-food.md 3.2 lists them", ""),
             (" (spec Amendment 2: ESDM's 2021 report is not published and its 2022 figure counts only the smelters that report to ESDM)",
              " (2021 and 2022 are left out: ESDM's 2021 report is not published, and its 2022 figure counts only the smelters that report to ESDM)"),
             (" (decision 3)", ""), ("the old case's complexity definitions", "this study's fixed definitions of product complexity"),
             ("ESDM's LAKIN", "ESDM's minerals and coal performance report")]


def checks(spec: dict) -> dict:
    out = {}
    for cid in IDS:
        rec = C(cid)
        rule = rec.get("rule") or ""
        for a, b in RULE_SAID:
            rule = rule.replace(a, b)
        out[cid] = {"what": rec["what"], "status": rec["status"], "rule": rule, "computed_utc": rec.get("computed_utc")}
    return out


# A source line, as a reader can follow it: the working pointers in the records' own labels (the plan's check ids, the
# names of working notes and files, request parameters) are taken out or said in words. A line that names no outside
# source (a table the study wrote itself) is left out. No dataset, licence or date is changed.
SRC_SAID = [("BPS partner -> ISO3", None), ("TR-2c tariff lines", None),
            ("ESDM's foreign-exchange savings claims for biodiesel", "ESDM's yearly statements of the foreign exchange saved by biodiesel, one for each year"),
            ("USGS nickel content of Indonesia's mine output", "US Geological Survey: nickel content of Indonesia's mine output (Minerals Yearbook and Mineral Commodity Summaries)"),
            ("World Bank Pink Sheet, nickel (LME cathodes), annual nominal US$/t", "World Bank commodity price data (\"Pink Sheet\"): nickel, yearly average price in US dollars a tonne"),
            ("ESDM LAKIN Ditjen Minerba", "ESDM, performance reports of the Directorate General of Minerals and Coal: nickel ore processed at home, in million tonnes"),
            ("Bank Indonesia SEKI table V.4, row 13", "Bank Indonesia, balance-of-payments statistics (SEKI table V.4): equity income paid on direct investment, US$ million, by quarter"),
            ("Complexity tables on BACI HS92", "CEPII, BACI (HS 1992, 1995-2024, and HS 2012, 2020-2024): product complexity and the product space, computed for this study"),
            ("WDI TX.VAL.MANF.ZS.UN", "World Bank, World Development Indicators: manufactures exports as a share of goods exports"),
            ("Product concordances:", "Tables that link product classifications: HS 1992 to the Broad Economic Categories and to SITC Rev.3, and HS 2012 to HS 1992 (World Bank WITS); HS 2012 to the Broad Economic Categories, Rev.5 (UN Statistics Division)")]
SRC_CUT = [r" \(MTAxMCMx, updated 2026-08-03\)", r" \(MTAzNiMx\)", r" \(1004\)", r" \(1003\)", r" \(WebAPI dataexim, jenishs \d, periode \d\)", r" \(report ID2025-0029, 13 August 2025\)"]


def source_said(label: str) -> str | None:
    for key, said in SRC_SAID:
        if label.startswith(key):
            return said
    for pat in SRC_CUT:
        label = re.sub(pat, "", label)
    return label


def sources() -> list[dict]:
    seen = {}
    for cid in IDS:
        for i in C(cid).get("inputs") or []:
            k = i.get("folder")
            if k and k not in seen and i.get("dataset"):
                seen[k] = {"dataset": i["dataset"], "licence": i.get("licence"),
                           "url": i.get("source") if isinstance(i.get("source"), str) and i["source"].startswith("http") else
                           (i.get("urls") or [None])[0] if isinstance(i.get("urls"), list) else None,
                           "retrieved": (i.get("retrieved") or "")[:10] or None}
    baci = load(DER / "baci_hs92" / "manifest.json") or {}
    cx = load(DER / "complexity" / "manifest.json") or {}
    every = list(seen.values()) + [{"dataset": cx.get("dataset"), "licence": cx.get("licence"), "url": "https://www.cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=37",
                                    "retrieved": None}]
    out = []
    for x in every:
        said = source_said(x["dataset"] or "")
        if said:
            out.append({**x, "dataset": said})
    return out


# ── the trade network (spec Amendment 9): three measurements, as ranks, counts and shares only ──────────────────
NET = DER / "network"
NIDS = ["TR-N1", "TR-N2", "TR-N3"]
# the rule's pointer to the video is taken out; the sentence it closes stays whole
NET_RULE_SAID = [(" It cannot follow Indonesia's nickel itself, and the page and the video say so.", " It cannot follow Indonesia's nickel itself.")]
NOT_SAID_HEAD = "What these do not say. "


def network() -> tuple[dict, dict]:
    """(what the pages print, what the picture draws). BACI's dollar values never leave: a destination is a share of
    its total, a link is its trade over the largest link's, a point's trade is its share of the trade of the economies
    shown. Every mean the records give is made again from their yearly values and compared."""
    n1, n2, n3 = (C(i) for i in NIDS)
    viz = load(NET / "viz.json")
    if viz is None:
        raise SystemExit("the trade network: no viz.json in data/revamp/derived/network")
    nm = lambda x: SHORT.get(x, x)  # noqa: E731
    mean = lambda xs: sum(xs) / len(xs)  # noqa: E731

    def said(rec: dict) -> dict:
        rule = rec["rule"]
        for a, b in RULE_SAID + NET_RULE_SAID:
            rule = rule.replace(a, b)
        dns = rec["does_not_say"]
        return {"what": rec["what"], "status": rec["status"], "rule": rule, "computed_utc": rec.get("computed_utc"),
                "does_not_say": dns[len(NOT_SAID_HEAD):] if dns.startswith(NOT_SAID_HEAD) else dns}

    # TR-N1: Indonesia's rank each year, both ways, and its partners above the rule's floor
    by, val = n1["value"]["indonesia_by_year"], n1["reported"]["rank_by_value_for_scale"]["by_year"]
    years = sorted(by, key=int)
    if [int(y) for y in years] != viz["years"]:
        raise SystemExit("the trade network: TR-N1's years are not the picture's")
    floor = re.search(r"at least US\$(\d+) million", n1["rule"])
    windows = []
    for label, sm in n1["value"]["summary_mean_rank"].items():
        ys = [str(y) for y in sm["years"]]
        for k_mean, k_year in (("mean_export_rank", "export_rank"), ("mean_import_rank", "import_rank"),
                               ("mean_partners_10m", "partners_10m"), ("mean_economies", "economies")):
            if not close(sm[k_mean], mean([by[y][k_year] for y in ys])):
                raise SystemExit(f"TR-N1: {k_mean} for {label} is not the mean of its years")
        alt = n1["reported"]["with_490_left_out_too"]["summary_mean_rank"][label]
        windows.append({"label": label, "years": sm["years"], "export_rank": sm["mean_export_rank"], "import_rank": sm["mean_import_rank"],
                        "partners": sm["mean_partners_10m"], "economies": sm["mean_economies"],
                        "value_export_rank": mean([val[y]["export_rank"] for y in ys]), "value_import_rank": mean([val[y]["import_rank"] for y in ys]),
                        "without_taiwan": {"export_rank": alt["mean_export_rank"], "import_rank": alt["mean_import_rank"]}})
    o1 = {**said(n1), "years": [int(y) for y in years], "partner_floor_musd": int(floor.group(1)) if floor else None,
          "export_rank": [by[y]["export_rank"] for y in years], "import_rank": [by[y]["import_rank"] for y in years],
          "partners": [by[y]["partners_10m"] for y in years], "economies": [by[y]["economies"] for y in years],
          "value_export_rank": [val[y]["export_rank"] for y in years], "value_import_rank": [val[y]["import_rank"] for y in years],
          "windows": windows,
          "top10": {y: {k: [nm(x) for x in v[k]] for k in ("export", "import")} for y, v in n1["reported"]["ten_highest_ranked"].items()}}

    # TR-N2: Indonesia's group in each window
    over = n2["reported"]["indonesia_five_largest_partners_overall"]["by_window"]
    wins = {}
    for label, w in n2["value"].items():
        g, st = w["indonesia_group"], w["stability"]
        res = sorted(st["three_largest_by_resolution"], key=float)
        if st["stable"] != (len({frozenset(st["three_largest_by_resolution"][r]) for r in res}) == 1):
            raise SystemExit(f"TR-N2: 'stable' for {label} does not follow from the three settings")
        wins[label] = {
            "years": w["years"], "economies": w["economies"], "links": w["links"], "modularity": w["modularity"], "groups": w["groups"],
            "size": g["size"], "share": 100 * g["share_of_all_trade_in_the_network"], "three": [nm(x["name"]) for x in g["three_largest"]],
            "inside": [{"name": nm(x["name"]), "share": 100 * x["share_of_indonesia_trade"]} for x in g["five_largest_partners_inside"]],
            "overall": [{"name": nm(x["name"]), "share": 100 * x["share_of_indonesia_trade"], "inside": bool(x["in_indonesia_group"])} for x in over[label]],
            "stable": st["stable"], "runs": len(w["runs_modularity"]), "distinct_runs": w["distinct_partitions_in_10_runs"],
            "settings": [{"resolution": float(r), "three": [nm(x) for x in st["three_largest_by_resolution"][r]],
                          "groups": st["by_resolution"][r]["groups"], "size": st["by_resolution"][r]["indonesia_group_size"]} for r in res],
            "all_groups": [{"three": [nm(x) for x in x_["three_largest"]], "size": x_["size"], "share": 100 * x_["share_of_all_trade_in_the_network"],
                            "indonesia": x_["group"] == g["group"]} for x_ in w["all_groups"]]}
    o2 = {**said(n2), "windows": wins}

    # TR-N3: the nickel chain, one step and then the next goods of the three largest destinations
    s1, s2 = n3["value"]["stage1"], n3["value"]["stage2"]
    for x in s1["by_destination"]:
        if not close(x["share"], x["usd"] / s1["total_usd"]):
            raise SystemExit(f"TR-N3: stage 1 share of {x['name']} is not its value over the total")
    prod = n3["reported"]["stage1_by_product_usd"]
    if not close(sum(prod.values()), s1["total_usd"]):
        raise SystemExit("TR-N3: stage 1 by product does not add up to its total")
    if s1["three_largest_destinations"] != [x["name"] for x in s1["by_destination"][:3]] or s2["exporters"] != s1["three_largest_destinations"]:
        raise SystemExit("TR-N3: the three largest destinations are not the first three of stage 1")
    plain = lambda k: re.sub(r" \([\d\-]+\)$", "", k)  # noqa: E731
    mix = n3["reported"]["stage1_mix_of_the_three_largest_destinations_usd"]
    beg = s2["by_exporter_and_good"]
    all2 = sum(v["total_usd"] for e in beg.values() for v in e.values())
    stage2 = []
    for e in s2["exporters"]:
        for good, v in beg[e].items():
            for x in v["largest"]:
                if not close(x["share"], x["usd"] / v["total_usd"]):
                    raise SystemExit(f"TR-N3: stage 2 share of {e}, {good}, {x['name']} is not its value over the total")
            stage2.append({"exporter": nm(e), "good": good, "of_all": 100 * v["total_usd"] / all2, "destinations": v["destinations"],
                           "largest": [{"name": nm(x["name"]), "share": 100 * x["share"]} for x in v["largest"]]})
    flows = [{"exporter": nm(x["exporter"]), "good": x["good"], "destination": nm(x["destination"]),
              "share": 100 * x["usd"] / beg[x["exporter"]][x["good"]]["total_usd"], "of_all": 100 * x["usd"] / all2} for x in s2["largest_flows"]]
    lead = 0
    while lead < len(flows) and (flows[lead]["exporter"], flows[lead]["good"]) == (flows[0]["exporter"], flows[0]["good"]):
        lead += 1
    o3 = {**said(n3), "years": [int(y) for y in re.findall(r"each the mean of (\d{4})–(\d{4})", n3["rule"])[0]],
          "stage1": {"destinations": s1["destinations"], "codes": s1["product_list_hs12"], "three": [nm(x) for x in s1["three_largest_destinations"]],
                     "by_destination": [{"name": nm(x["name"]), "share": 100 * x["share"]} for x in s1["by_destination"]],
                     "by_product": [{"name": plain(k), "share": 100 * v / s1["total_usd"]} for k, v in prod.items()],
                     "mix": {nm(e): [{"name": plain(k), "share": 100 * v / sum(d.values())} for k, v in d.items()] for e, d in mix.items()}},
          "stage2": {"goods": {k: v for k, v in s2["goods"].items()}, "by_exporter_and_good": stage2, "largest_flows": flows, "leading_run": lead},
          "left_out": sorted(n3.get("left_out") or {})}

    # the picture: the economies shown, their rank and score each year, their group in each window, the links
    econ = viz["economies"]
    at = {e["code"]: i for i, e in enumerate(econ)}
    shown_trade = sum(e["total_trade_usd_2022_2024"] for e in econ)
    labels = list(viz["groups"]["by_window"])
    base = labels[-1]
    idn = next(e for e in econ if e["iso3"] == "IDN")
    # one colour slot for a group in both windows: Indonesia's group is slot 0; in the latest window the others follow
    # in the record's order, and an earlier window's group takes the slot of the latest group it shares most of the
    # economies shown with, or the next free slot
    slots = {base: {}}
    slots[base][idn["group"][base]] = 0
    for g in viz["groups"]["by_window"][base]:
        slots[base].setdefault(g["group"], len(slots[base]))
    members = {lab: {g["group"]: set(g["in_view"]) for g in viz["groups"]["by_window"][lab]} for lab in labels}
    for lab in labels[:-1]:
        slots[lab] = {idn["group"][lab]: 0}
        for g in viz["groups"]["by_window"][lab]:
            if g["group"] in slots[lab]:
                continue
            best = max(members[base], key=lambda b: len(members[base][b] & members[lab][g["group"]]))
            want = slots[base][best]
            slots[lab][g["group"]] = want if want not in slots[lab].values() and members[base][best] & members[lab][g["group"]] else \
                next(k for k in range(len(econ)) if k not in slots[lab].values() and k not in slots[base].values())
    for lab in labels:
        if viz["groups"]["by_window"][lab] and [nm(x) for x in next(g for g in viz["groups"]["by_window"][lab] if g["group"] == idn["group"][lab])["three_largest"]] != wins[lab]["three"]:
            raise SystemExit(f"the trade network: the picture's group for Indonesia in {lab} is not TR-N2's")
    for e in econ:
        if e["iso3"] == "IDN" and e["pagerank"]["export_rank"] != o1["export_rank"]:
            raise SystemExit("the trade network: the picture's ranks for Indonesia are not TR-N1's")
    top = max(p[2] for p in viz["links"]["pairs"])
    r5 = lambda v: None if v is None else round(v, 5)  # noqa: E731
    view = {"years": viz["years"], "economies": o1["economies"], "links_window": viz["links"]["window"],
            "nodes": [{"id": e["iso3"], "n": nm(e["name"]), "p": e["pos"], "t": round(100 * e["total_trade_usd_2022_2024"] / shown_trade, 3),
                       "xr": e["pagerank"]["export_rank"], "mr": e["pagerank"]["import_rank"],
                       "xs": [r5(v) for v in e["pagerank"]["export_score"]], "ms": [r5(v) for v in e["pagerank"]["import_score"]],
                       "g": {lab: slots[lab][e["group"][lab]] for lab in labels}} for e in econ],
            "links": [[at[a], at[b], round(v / top, 4)] for a, b, v in viz["links"]["pairs"]],
            "groups": {lab: sorted(({"slot": slots[lab][g["group"]], "three": [nm(x) for x in g["three_largest"]], "size": g["size"],
                                     "share": 100 * g["share_of_all_trade"], "shown": len(g["in_view"])} for g in viz["groups"]["by_window"][lab]),
                                   key=lambda x: x["slot"]) for lab in labels}}
    page = {"records": {"TR-N1": o1, "TR-N2": o2, "TR-N3": o3},
            "view": {"shown": len(econ), "links": len(viz["links"]["pairs"]), "links_window": viz["links"]["window"], "windows": labels,
                     "years": [viz["years"][0], viz["years"][-1]], "indonesia_links": sum(1 for a, b, _ in viz["links"]["pairs"] if idn["code"] in (a, b)),
                     "slots": max(s for lab in labels for s in slots[lab].values()) + 1}}
    return page, view


def main() -> None:
    spec = spec_checks()
    if not spec <= set(IDS):
        raise SystemExit(f"the spec's table names checks the export does not: {sorted(spec - set(IDS))}")
    run = load(CHK / "_run.json")
    fl, mg = flows(), migas()
    recs = api_codes()
    nk = nickel(recs)
    nx, space = nextp()
    hist, ctx = facts()
    net, net_view = network()
    bk, fu = basket(fl), fuel(mg)
    months = nk["series"]["months"]
    stage_years = sorted(bk["tr1a"]["stages"])
    meta = {"question": QUESTION, "window": {"from": stage_years[0], "to": max(months[-1], fu["tr2c"]["last_month"])},
            "run_finished_utc": run["finished_utc"], "amendments": spec_amendments(),
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    y = 2025
    kpi = {"year": y, "exports_musd": fl["exports_total"][y], "imports_musd": fl["imports_total"][y],
           "china_x_pct": bk["trm1"]["exports_by_year"][str(y)], "china_m_pct": bk["trm1"]["imports_by_year"][str(y)],
           "migas_balance_musd": mg[y]["x"] - mg[y]["m"], "nickel_chain_usd": nk["tr4b"]["X"][str(y)]}
    files = {"meta.json": meta, "kpi.json": kpi, "flows.json": fl, "basket.json": bk, "fuel.json": fu, "food.json": food(),
             "palm.json": palm(), "nickel.json": nk, "goods.json": goods(), "next.json": nx, "history.json": hist,
             "context.json": ctx, "claims.json": claims(nk), "checks.json": checks(spec), "sources.json": sources(), "network.json": net}
    sizes = {n: write(n, o) for n, o in files.items()}
    sizes["public/space_2024.json"] = write("space_2024.json", space, PUB)
    sizes["public/explorer.json"] = write("explorer.json", explorer(), PUB)
    sizes["public/network.json"] = write("network.json", net_view, PUB)
    ck = files["checks.json"]
    summary = {"question": QUESTION, "checks": {k: {"status": v["status"]} for k, v in ck.items()},
               "figures": {"kpi": kpi, "TR-1a": {k: bk["tr1a"][k] for k in ("delta", "S_before", "S_after")},
                           "TR-1b": {k: bk["tr1b"][k] for k in ("n_agree", "n_pairs")},
                           "TR-2a": {"n": fu["tr2a"]["n"]}, "TR-2b": {k: fu["tr2b"][k] for k in ("n_price", "n_volume", "n_years")},
                           "TR-3a": {k: files["palm.json"]["tr3a"][k] for k in ("delta_idn", "delta_mys", "D")},
                           "TR-4a": {"share": nk["tr4a"]["share"]}, "TR-4b": {"R": nk["tr4b"]["R"]}, "TR-4c": {"share": nk["tr4c"]["share"]},
                           "TR-7b": {k: nk["tr7b"][k] for k in ("sum_2014", "sum_2025", "rise", "ratio")},
                           "TR-8a": {"n": nx["tr8a"]["n"]}, "TR-8b": {k: nx["tr8b"][k] for k in ("overlap_years", "overlap_classifications")}},
               "generated_utc": meta["generated_utc"]}
    (WEB / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    print("exported:", ", ".join(f"{n} {s / 1024:.0f} KB" for n, s in sizes.items()))
    if not files["claims.json"]["available"]:
        print("claims: data/revamp/claims/claims_vs_records.json is not there yet; the claims chapter will say so")


if __name__ == "__main__":
    main()
