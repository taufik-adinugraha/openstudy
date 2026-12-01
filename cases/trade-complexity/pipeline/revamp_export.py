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
    missing;
  - data/research-2026-11-30/history/calc/: the World Bank series behind the history chapter's chart (Amendment 3);
  - data/revamp/claims/claims_vs_records.json: the claims set beside the records, when it exists.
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
    for r in recs:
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
                 "n_years": b["value"]["n_years"], "years": b["value"]["years"],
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


def nickel(recs: list[dict]) -> dict:
    a, b, c, s7a, s7b = C("TR-4a"), C("TR-4b"), C("TR-4c"), C("TR-7a"), C("TR-7b")
    usgs = {r["year"]: int(r["tonnes_ni"]) for r in rows(INP / "usgs" / "nickel_mine_output.csv")}
    return {
        "tr4a": {"status": a["status"], **a["value"], "price_part": a["reported"]["price_part"], "usgs": usgs},
        "tr4b": {"status": b["status"], "R": b["value"]["R"], "X": b["value"]["X_usd"], "M": b["value"]["M_usd"],
                 "O": b["value"]["O_mt"], "p": b["value"]["p_const_2010_usd_per_t"], "muv": b["value"]["muv"],
                 "R_without_coal": b["reported"]["R_without_coal"], "inputs": b["reported"]["imports_by_input_usd"],
                 "years": b["value"]["scored_years"]},
        "tr4c": {"status": c["status"], "share": c["value"]["share"], "with_matte": c["reported"]["share_with_matte"],
                 "from_2019": c["reported"]["series_from_2019"]},
        "tr7a": {"status": s7a["status"], "n_quarters": s7a["value"]["n_quarters"]},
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
            if _nq(q) not in note(f["note"]):
                raise SystemExit(f"page-facts {where}: quote not found in {f['note']}: {q[:80]}")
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


def claims() -> dict:
    """The claims record as the page needs it: one entry per figure, without the grouping by side (the page never
    labels a finding by side), the saved-copy paths or the working fields."""
    d = load(CLAIMS)
    if d is None:
        return {"available": False}
    out = []
    for c in d["claims"]:
        g = c.get("figure") or {}
        r = c.get("ratio")
        out.append({
            "id": c["id"], "n": c.get("figure_no"), "nf": c.get("n_figures"), "who": c["who"], "role": c.get("role"), "date": c.get("date"),
            "quotes": [q["text"] for q in c.get("quote") or []], "english": c.get("english"),
            "urls": [s["url"] for s in c.get("source") or [] if s.get("url")], "kind": c["kind"],
            "fig": {"text": g.get("text"), "value": g.get("value"), "unit": g.get("unit"), "currency": g.get("currency"),
                    "usd": g.get("figure_usd"), "qualifier": g.get("qualifier_text")} if c["kind"] == "nickel export value" else None,
            "year": c.get("year"), "year_text": c.get("year_text"), "products": (c.get("products") or {}).get("as_named"),
            "counts": [{k: x.get(k) for k in ("name", "value_usd", "year", "record")} for x in c.get("counts") or []],
            "ratio": {"figure": r.get("figure"), "start_year": r.get("start_year"), "end_year": r.get("end_year"),
                      "recomputed": [{"name": x.get("name"), "value": x.get("value")} for x in r.get("recomputed") or []]} if r else None,
            "outcome": c.get("outcome"), "reason": c.get("outcome_reason"), "undecided": (c.get("undecided") or {}).get("question"),
            "check": c.get("check"), "check_status": c.get("check_status"),
            "beside": [{k: x.get(k) for k in ("name", "value", "unit", "year", "record")} for x in c.get("beside") or []],
            "not_reproduced": c.get("not_reproduced")})
    s = d["series"]
    return {"available": True, "claims": out,
            "series": {"years": s["years"], "chain": s["nickel_chain_usd"], "chain72": s["nickel_chain_plus_chapter_72_usd"]},
            "counts": d["about"].get("outcome_counts")}


# A record's rule, as a reader can follow it: the pointers to working notes and to the plan's numbered decisions are
# taken out or said in full; no definition, window or mark is touched.
RULE_SAID = [(" as fuel-food.md 3.2 lists them", ""),
             (" (spec Amendment 2: ESDM's 2021 report is not published and its 2022 figure counts only the smelters that report to ESDM)",
              " (2021 and 2022 are left out: ESDM's 2021 report is not published, and its 2022 figure counts only the smelters that report to ESDM)"),
             (" (decision 3)", ""), ("the old case's complexity definitions", "the complexity definitions of this study's first version"),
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
    return list(seen.values()) + [{"dataset": cx.get("dataset"), "licence": cx.get("licence"), "url": "https://www.cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=37",
                                   "retrieved": None, "baci": {k: baci.get(k) for k in ("dataset", "release", "licence") if baci.get(k)}}]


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
             "context.json": ctx, "claims.json": claims(), "checks.json": checks(spec), "sources.json": sources()}
    sizes = {n: write(n, o) for n, o in files.items()}
    sizes["public/space_2024.json"] = write("space_2024.json", space, PUB)
    sizes["public/explorer.json"] = write("explorer.json", explorer(), PUB)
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
