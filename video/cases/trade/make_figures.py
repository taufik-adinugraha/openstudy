#!/usr/bin/env python3
"""figures.json for the trade video ("What does Indonesia trade with the world, and did hilirisasi pay off?", 1 December
2026): every figure the narration says and every label the direction's section 3 names, read from the trade study's
records, each with its source. Nothing is typed.

The records (written by the study's export, cases/trade-complexity/pipeline/):
  web/src/data/revamp/meta.json      the question and the data window
  web/src/data/revamp/kpi.json       2025's totals and China's shares (BPS)
  web/src/data/revamp/history.json   the turns in world trade (sourced facts) and the World Bank's export shares
  web/src/data/revamp/basket.json    China's share by year (TR-M1)
  web/src/data/revamp/flows.json     exports and imports by partner (BPS)
  web/src/data/revamp/fuel.json      the oil and gas tables, the fuel bill (TR-2b) and biodiesel (TR-2a)
  web/src/data/revamp/food.json      rice imports (TR-M4)
  web/src/data/revamp/nickel.json    nickel: TR-4a, TR-4b, TR-4c, TR-7a, TR-7b and the export series
  web/src/data/revamp/palm.json      palm oil (TR-3a)
  web/src/data/revamp/claims.json    the claims set beside the records, their counts and BPS's counts by year
  web/src/data/revamp/context.json   verified outside facts, each quoted from a saved copy
  web/src/data/revamp/network.json   the page's export of the three network measurements (TR-N1 to TR-N3)
  web/public/data/explorer.json      BPS's exports and imports by HS chapter (the page's top groups)
  web/public/data/network.json       the page's network: the 60 economies, their groups in each window, the links
  data/checks/*.json                 the checks' own records (rules, values), TR-N1 to TR-N3 among them
  web/src/lib/claims.js              the plan's marks and the plain names of the HS chapters, as the page uses them
  web/src/components/Claims.astro    the page's own sentences on the claims (who was collected; the 5% rule)
  web/src/pages/index.astro          BPS's API notice, as the page shows it

Figures that are shown arithmetic say their formula in "key" (the direction's section 2 shows the same sums).

    python3 video/cases/trade/make_figures.py
"""
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CASE = "cases/trade-complexity"
RV = f"{CASE}/web/src/data/revamp"
CK = f"{CASE}/data/checks"
MT, KP, HI, BK, FL, FU, FD, NK, PA, CL, CX, NW = (f"{RV}/{n}.json" for n in
                                                  ("meta", "kpi", "history", "basket", "flows", "fuel", "food", "nickel", "palm",
                                                   "claims", "context", "network"))
EXP = f"{CASE}/web/public/data/explorer.json"
NETP = f"{CASE}/web/public/data/network.json"
CLJS = f"{CASE}/web/src/lib/claims.js"
CLAST = f"{CASE}/web/src/components/Claims.astro"
INDEX = f"{CASE}/web/src/pages/index.astro"

BPS = "BPS, Statistics Indonesia"
BPS_CUSTOMS = "BPS customs records (exports FOB, imports CIF)"
BACI = "CEPII, BACI HS92 (release V202601, 1995-2024)"
STUDY = "the trade study's own analysis (cases/trade-complexity/spec/revamp-2026-10.md), from the records named"
USGS = "US Geological Survey, Mineral Commodity Summaries (nickel)"
ESDM = "ESDM, the energy ministry: ore processed at home (performance reports, LAKIN)"

_cache = {}


def load(src):
    if src not in _cache:
        p = ROOT / src
        _cache[src] = json.loads(p.read_text()) if src.endswith(".json") else p.read_text()
    return _cache[src]


def resolve(doc, key):
    """A record value by its path: dots between names, [n] for a list item, [field=value] for the item whose field is value."""
    cur = doc
    for part in re.findall(r"[^.\[\]]+|\[[^\]]+\]", key):
        if part.startswith("[") and "=" in part:
            field, _, value = part[1:-1].partition("=")
            cur = next(x for x in cur if str(x.get(field)) == value.strip("'\""))
        elif part.startswith("["):
            cur = cur[int(part[1:-1])]
        elif isinstance(cur, list) and part.isdigit():
            cur = cur[int(part)]
        else:
            cur = cur[part]
    return cur


FIGS = []


def add(fid, value, label, source, record=None, key=None, **extra):
    assert fid not in {f["id"] for f in FIGS}, f"{fid} twice"
    if isinstance(value, float):
        value = round(value, 6)
    row = {"id": fid, "value": value, "label": label, "source": source}
    if record:
        row["record"] = record
    if key:
        row["key"] = key
    row.update(extra)
    FIGS.append(row)
    return value


def rec(fid, src, key, label, source, **extra):
    return add(fid, resolve(load(src), key), label, f"{source} ({src.split('/')[-1]}: {key})", src, key, **extra)


def one(pattern, text, what, group=1, flags=0):
    """The one match of a pattern in a record's text (a fact, a rule, a page sentence): it must be there."""
    m = re.search(pattern, text, flags)
    assert m, f"{what}: '{pattern}' not found in the record's text"
    return m.group(group)


def fact(fid):
    return load(CX)["facts"][fid]


def era(eid):
    return next(e for e in load(HI)["eras"] if e["id"] == eid)


def era_fact(eid, pattern):
    """The fact of a history era whose text matches the pattern (the text, its source)."""
    hits = [f for f in era(eid)["facts"] if re.search(pattern, f["text"])]
    assert len(hits) == 1, f"history era {eid}: {len(hits)} facts match '{pattern}'"
    return hits[0]


WORDNUM = {w: i for i, w in enumerate(("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"))}


def largest_remainder(shares, total):
    """Whole counts for shares (in percent of 100) that add up to `total`: floors first, then one more to the largest
    remainders. The pictures' hundreds (containers, tanks, pulses) are split this way."""
    raw = [s * total / sum(shares) for s in shares]
    out = [math.floor(r) for r in raw]
    for i in sorted(range(len(raw)), key=lambda i: -(raw[i] - out[i]))[: total - sum(out)]:
        out[i] += 1
    return out


# ── the question, the window ──────────────────────────────────────────────────────────────────────────────────────────
rec("title", MT, "question", "The study's question", "the study's page")
rec("data_from", MT, "window.from", "First year of the study's data window", "the study's page")
rec("data_to", MT, "window.to", "Last month of the study's data window", "the study's page")

# ── 1. the question (hook) ────────────────────────────────────────────────────────────────────────────────────────────
Y = rec("year", KP, "year", "The latest full year of BPS's customs records", BPS)
rec("exports_musd", KP, "exports_musd", f"Goods sold abroad in {Y}, US$ million", f"{BPS}, exports by destination (FOB)")
rec("imports_musd", KP, "imports_musd", f"Goods bought from abroad in {Y}, US$ million", f"{BPS}, imports by origin (CIF)")
A4 = resolve(load(NK), "tr4a")
add("nickel_x_ratio", A4["V_after"] / A4["V_before"], "Nickel ore and nickel products: yearly export value, 2023-2025 over 2017-2019",
    f"{BPS_CUSTOMS} (TR-4a)", NK, "tr4a.V_after / tr4a.V_before")
add("nickel_x_floor", math.floor(A4["V_after"] / A4["V_before"]), "'more than N times as much': the ratio's whole part",
    f"{BPS_CUSTOMS} (TR-4a)", NK, "floor(tr4a.V_after / tr4a.V_before)")
N = resolve(load(CL), "n")
rec("n_claims", CL, "n.claims", "Claims about hilirisasi collected", STUDY)
rec("n_entries", CL, "n.entries", "Entries those claims make (a claim can give more than one figure)", STUDY)
rec("n_scored", CL, "n.scored", "Figures for nickel exports that could be scored by the rule", STUDY)
rec("n_match", CL, "n.match", "Of those, figures that match a BPS count (within the rule)", STUDY)
rec("n_unscored", CL, "n.unscored", "Figures for nickel exports that could not be scored", STUDY)
add("n_beside", N["scored"] - N["match"], "Scored figures shown with the record beside them, no verdict", STUDY, CL, "n.scored - n.match")
add("match_pct", 100 * N["match"] / N["scored"], "Share of the scorable figures that match ('most')", STUDY, CL, "n.match / n.scored x 100")

# ── 2. the turns in world trade (history) ────────────────────────────────────────────────────────────────────────────
H = load(HI)
WDI = {r["year"]: r for r in H["wdi"]}
first = min(y for y, r in WDI.items() if r["x"]["agri"] is not None)
add("wdi_first_year", first, "First year of the World Bank's export shares by group", H["wdi_credit"], HI, "wdi: first year with x shares")
for g in ("agri", "fuel", "food", "ores", "manuf"):
    add(f"x1962_{g}" if first == 1962 else f"xfirst_{g}", WDI[first]["x"][g], f"Share of exports, {first}: {g} (World Bank group)",
        H["wdi_credit"], HI, f"wdi[year={first}].x.{g}")
add("wdi_first_largest", max(WDI[first]["x"], key=lambda g: WDI[first]["x"][g]), f"The largest group sold in {first}", H["wdi_credit"], HI,
    f"wdi[year={first}].x: the largest")
F = era_fact("oil", r"benchmark crude")
m = re.search(r"US\$([\d.]+) a barrel in (\d{4}) and US\$([\d.]+) by (\w+) (\d{4})", F["text"])
assert m, "the oil era's crude prices"
add("crude_p0", float(m.group(1)), "Indonesia's benchmark crude, US$ a barrel (first year)", F["source"], HI, "eras[id=oil].facts: 'US$<p0> a barrel in <y0>'")
add("crude_y0", int(m.group(2)), "The year of the first crude price", F["source"], HI, "eras[id=oil].facts")
add("crude_p1", float(m.group(3)), "Indonesia's benchmark crude, US$ a barrel (after the boom)", F["source"], HI, "eras[id=oil].facts: 'US$<p1> by <month> <y1>'")
add("crude_m1", m.group(4), "The month of the second crude price", F["source"], HI, "eras[id=oil].facts")
add("crude_y1", int(m.group(5)), "The year of the second crude price", F["source"], HI, "eras[id=oil].facts")
add("crude_rise", float(m.group(3)) / float(m.group(1)), "The crude price's rise (times)", F["source"], HI, "crude_p1 / crude_p0")
add("crude_rise_floor", math.floor(float(m.group(3)) / float(m.group(1))), "'more than N times': the rise's whole part", F["source"], HI,
    "floor(crude_p1 / crude_p0)")
add("oil_src", F["source"], "The crude prices' source (a plaque)", F["source"], HI, "eras[id=oil].facts.source")
fy = max((r["x"]["fuel"], y) for y, r in WDI.items() if r["x"]["fuel"] is not None)
add("fuel_peak", fy[0], "Fuel's share of exports at its peak (%)", H["wdi_credit"], HI, "wdi: the largest x.fuel")
add("fuel_peak_year", fy[1], "The year fuel's share peaked", H["wdi_credit"], HI, "wdi: the year of the largest x.fuel")
F = era_fact("factories", r"^Oil fell")
m = re.search(r"Oil fell from US\$(\d+) to US\$(\d+) a barrel in (\d{4})", F["text"])
assert m, "the oil crash's prices"
add("oil_fall_p0", int(m.group(1)), "Oil price before the 1986 crash, US$ a barrel", F["source"], HI, "eras[id=factories].facts: 'from US$<p0>'")
add("oil_fall_p1", int(m.group(2)), "Oil price after it, US$ a barrel", F["source"], HI, "eras[id=factories].facts: 'to US$<p1>'")
add("oil_fall_year", int(m.group(3)), "The year oil fell", F["source"], HI, "eras[id=factories].facts: 'a barrel in <year>'")
add("oil_fall_pct", 100 * (int(m.group(1)) - int(m.group(2))) / int(m.group(1)), "How far oil fell (%): 'fell sharply'", F["source"], HI,
    "(oil_fall_p0 - oil_fall_p1) / oil_fall_p0 x 100")
add("crash_src", F["source"], "The oil crash's source (a plaque)", F["source"], HI, "eras[id=factories].facts.source")
my = max((r["x"]["manuf"], y) for y, r in WDI.items() if r["x"]["manuf"] is not None)
add("manuf_peak", my[0], "Manufactured goods' share of exports at its peak (%)", H["wdi_credit"], HI, "wdi: the largest x.manuf")
add("manuf_peak_year", my[1], "The year manufactured goods' share peaked", H["wdi_credit"], HI, "wdi: the year of the largest x.manuf")
F = era_fact("logs", r"banned the export of logs")
add("logs_decade", one(r"in the early (\d{4}s)", F["text"], "the log ban's decade"), "The log export ban: the decade ('the early ...')",
    F["source"], HI, "eras[id=logs].facts: 'in the early <decade>'")
add("logs_dates", one(r"The sources date the ban differently: (.+?)\.$", F["text"], "the log ban's dates"), "The log ban's dates, as the sources differ",
    F["source"], HI, "eras[id=logs].facts")
add("logs_purpose", one(r"to build (a plywood[\w ]*industry)", F["text"], "the log ban's purpose"), "What the log ban was to build", F["source"], HI,
    "eras[id=logs].facts: 'to build <...>'")
F = era_fact("logs", r"plywood plants rose")
FOLD = one(r"rose (\w+fold)", F["text"], "the plywood capacity's rise")
add("plywood_fold", FOLD, "Plywood capacity's rise, as the source words it", F["source"], HI, "eras[id=logs].facts: 'rose <n>fold'")
add("plywood_times", WORDNUM[FOLD[:-len("fold")]], "Plywood capacity's rise (times), for the label", F["source"], HI, "plywood_fold as a number")
add("plywood_src", F["source"], "The plywood capacity's source (a plaque)", F["source"], HI, "eras[id=logs].facts.source")
F = era_fact("logs", r"net loss")
add("loss_studies", WORDNUM[one(r"^(\w+) earlier studies", F["text"], "how many studies").lower()], "Earlier studies that counted the log ban's cost",
    F["source"], HI, "eras[id=logs].facts: '<n> earlier studies'")
add("loss_article_year", int(one(r"as a (\d{4}) journal article cites them", F["text"], "the article's year")), "The year of the journal article that cites them",
    F["source"], HI, "eras[id=logs].facts: 'as a <year> journal article cites them'")
add("loss_said", one(r"(a net loss, because .+?lost)\.", F["text"], "the net loss"), "What the two studies counted, in the source's words",
    F["source"], HI, "eras[id=logs].facts")
add("loss_src", F["source"], "The net loss's source (a plaque: 'cited in Kurniadi and others')", F["source"], HI, "eras[id=logs].facts.source")
F = era_fact("rattan", r"1987 study")
add("rattan_ban_year", int(one(r"raw rattan to (\d{4})", F["text"], "the first rattan ban")), "The first ban on exporting raw rattan", F["source"], HI,
    "eras[id=rattan].facts: 'raw rattan to <year>'")
F = era_fact("rattan", r"WTO Secretariat wrote")
add("rattan_again_year", int(one(r"In (\d{4}) Indonesia banned exports of raw and semi-processed rattan again", F["text"], "the second rattan ban")),
    "The year raw rattan exports were banned again", F["source"], HI, "eras[id=rattan].facts")
add("wto_year", int(one(r"The WTO Secretariat wrote in (\d{4})", F["text"], "the WTO's year")), "The year the WTO Secretariat wrote of rattan prices",
    F["source"], HI, "eras[id=rattan].facts: 'wrote in <year>'")
add("wto_quote", one(r"\"(was designed .+?down)\"", F["text"], "the WTO's words"), "The WTO Secretariat's words (moving type)", F["source"], HI,
    "eras[id=rattan].facts: the quoted words")
add("wto_src", F["source"], "The rattan quote's source (a plaque)", F["source"], HI, "eras[id=rattan].facts.source")
add("wdi_credit", H["wdi_credit"], "The World Bank's shares: credit", H["wdi_credit"], HI, "wdi_credit")
add("history_eras", [e["id"] for e in H["eras"]], "The page's history eras, in order", "the study's page", HI, "eras[].id")

# ── 3. sold and bought, and with whom (today) ────────────────────────────────────────────────────────────────────────
E = load(EXP)
SAY = dict(re.findall(r'"(\d\d)": "([^"]+)"', one(r"export const CHAPTER_SAY = \{(.+?)\};", load(CLJS), "CHAPTER_SAY", flags=re.S)))
SHORT = dict(re.findall(r'"(\d\d)": "([^"]+)"', one(r"export const CHAPTER_SHORT = \{(.+?)\};", load(CLJS), "CHAPTER_SHORT", flags=re.S)))
for fl, side in (("X", "x"), ("M", "m")):
    tot = E[fl][str(Y)]["total"]
    rows = sorted(((v[0], c) for c, v in E[fl][str(Y)]["ch"].items()), reverse=True)
    add(f"{side}_ch_total", tot, f"{'Exports' if side == 'x' else 'Imports'} {Y} by HS chapter: the chapter table's total, US$", BPS_CUSTOMS, EXP,
        f"{fl}.{Y}.total")
    top = rows[:int(one(r"const top3 = \(rows\) => rows\.slice\(0, (\d+)\)", load(INDEX), "the page's top groups"))]
    for k, (v, c) in enumerate(top, 1):
        add(f"{side}_top{k}_ch", c, f"{'Sold' if side == 'x' else 'Bought'} {Y}: the {k}. largest HS chapter", BPS_CUSTOMS, EXP, f"{fl}.{Y}.ch (by value)")
        add(f"{side}_top{k}_usd", v, f"... its value, US$", BPS_CUSTOMS, EXP, f"{fl}.{Y}.ch.{c}[0]")
        add(f"{side}_top{k}_pct", 100 * v / tot, f"... its share of the total (%)", BPS_CUSTOMS, EXP, f"{fl}.{Y}.ch.{c}[0] / {fl}.{Y}.total x 100")
        add(f"{side}_top{k}_say", SAY[c], f"... its plain name (the page's)", "the study's page (claims.js CHAPTER_SAY)", CLJS, f"CHAPTER_SAY['{c}']")
        add(f"{side}_top{k}_short", SHORT[c], f"... its short name (the page's chart label)", "the study's page (claims.js CHAPTER_SHORT)", CLJS,
            f"CHAPTER_SHORT['{c}']")
    s3 = sum(100 * v / tot for v, c in top)
    add(f"{side}_three_pct", s3, f"The three largest chapters together, share of the total (%)", BPS_CUSTOMS, EXP, "top1 + top2 + top3 (shares)")
    lit = round(s3)
    add(f"{side}_containers", largest_remainder([100 * v / tot for v, c in top], lit),
        f"The deck's hundred: containers lit for the three ({lit}, the spoken share, split by largest remainder)", BPS_CUSTOMS, EXP,
        f"largest remainder of the three shares to round({side}_three_pct)")
add("top_n", int(one(r"const top3 = \(rows\) => rows\.slice\(0, (\d+)\)", load(INDEX), "the page's top groups")), "How many groups each list names",
    "the study's page (index.astro top3)", INDEX, "top3 = rows.slice(0, <n>)")
FX, FM = E["X"][str(Y)]["ch"]["27"][0], E["M"][str(Y)]["ch"]["27"][0]
MG = resolve(load(FU), f"migas.{Y}")
add("fuel_x_usd", FX, f"Fuels sold {Y} (HS chapter 27), US$", BPS_CUSTOMS, EXP, f"X.{Y}.ch.27[0]")
add("fuel_m_usd", FM, f"Fuels bought {Y} (HS chapter 27), US$", BPS_CUSTOMS, EXP, f"M.{Y}.ch.27[0]")
for k in ("x", "oil_x", "gas_x", "m", "oil_m", "crude_m", "products_m"):
    rec(f"migas_{k}", FU, f"migas.{Y}.{k}", f"Oil and gas {Y}: {k}, US$ million", f"{BPS}, oil and gas trade by value (table 1004)")
add("fuel_x_rest_pct", 100 * (FX - MG["x"] * 1e6) / FX, "Fuels sold: the part that is not oil or gas (mainly coal), %", BPS_CUSTOMS, FU,
    "(fuel_x_usd - migas.x x 1e6) / fuel_x_usd x 100")
add("fuel_m_oil_pct", 100 * MG["oil_m"] * 1e6 / FM, "Fuels bought: the part that is oil, %", BPS_CUSTOMS, FU, "migas.oil_m x 1e6 / fuel_m_usd x 100")
add("oil_m_refined_pct", 100 * MG["products_m"] / MG["oil_m"], "Oil bought: the part that arrives refined (products), %", BPS, FU,
    "migas.products_m / migas.oil_m x 100")
M1 = resolve(load(BK), "trm1")
cy = min(M1["exports_by_year"], key=int)
add("china_x_first_year", int(cy), "The first year BPS's table names China as a destination", f"{BPS} (TR-M1)", BK, "trm1.exports_by_year (first key)")
rec("china_x_first", BK, f"trm1.exports_by_year.{cy}", f"China's share of Indonesia's exports, {cy} (%)", f"{BPS} (TR-M1)")
rec("china_x_pct", KP, "china_x_pct", f"China's share of Indonesia's exports, {Y} (%)", BPS)
rec("china_m_pct", KP, "china_m_pct", f"China's share of Indonesia's imports, {Y} (%)", BPS)
FLW = load(FL)
add("lanes", [g["say"] for g in FLW["groups"] if g["k"] != "rest"], "The partners' lanes on the Earth (the page's groups)", BPS, FL, "groups[].say (not 'rest')")
for side in ("exports", "imports"):
    d = FLW[side][str(Y)]
    add(f"lane_{side}", {g: 100 * v / d["total"] for g, v in d["parts"].items()}, f"Each partner's share of {side}, {Y} (%), the lanes' widths", BPS, FL,
        f"{side}.{Y}.parts / total x 100")
SINGLE = ("china", "japan", "usa", "korea")
add("china_largest_both", all(max(FLW[sd][str(Y)]["parts"], key=lambda g: FLW[sd][str(Y)]["parts"][g] if g != "rest" else -1) == "china"
                              for sd in ("exports", "imports")),
    f"China is the largest partner both ways in {Y} (against every other partner group, ASEAN and the EU included)", BPS, FL,
    f"exports.{Y}.parts, imports.{Y}.parts: the largest but 'rest'")

# ── 4. the trade network (graph) ─────────────────────────────────────────────────────────────────────────────────────
N1, N2, N3 = (load(f"{CK}/TR-N{i}.json") for i in (1, 2, 3))
W1 = N1["value"]["summary_mean_rank"]
wk = list(W1)
assert len(wk) == 2
for i, w in enumerate(wk):
    a, b = (int(x) for x in w.split("-"))
    add(f"rank_w{i}_from", a, f"The rank's window {i + 1}: first year", BACI, f"{CK}/TR-N1.json", f"value.summary_mean_rank (key {w})")
    add(f"rank_w{i}_to", b, f"The rank's window {i + 1}: last year", BACI, f"{CK}/TR-N1.json", f"value.summary_mean_rank (key {w})")
    rec(f"rank_w{i}", f"{CK}/TR-N1.json", f"value.summary_mean_rank.{w}.mean_export_rank", f"Indonesia's mean PageRank place (selling side), {w}", BACI)
    add(f"rank_w{i}_round", round(W1[w]["mean_export_rank"]), f"... rounded ('about Nth'), {w}", BACI, f"{CK}/TR-N1.json", "round(mean_export_rank)")
    rec(f"econ_w{i}", f"{CK}/TR-N1.json", f"value.summary_mean_rank.{w}.mean_economies", f"Economies in the network, {w} (mean)", BACI)
    rec(f"buy_rank_w{i}", f"{CK}/TR-N1.json", f"value.summary_mean_rank.{w}.mean_import_rank", f"Indonesia's mean PageRank place, buying side, {w}", BACI)
    rec(f"partners10m_w{i}", f"{CK}/TR-N1.json", f"value.summary_mean_rank.{w}.mean_partners_10m",
        f"Buyers of at least US$10 million a year (current dollars), {w} (mean)", BACI)
    yrs = W1[w]["years"]
    add(f"rank_w{i}_years", [N1["value"]["indonesia_by_year"][str(y)]["export_rank"] for y in yrs], f"Indonesia's PageRank place in each year of {w}",
        BACI, f"{CK}/TR-N1.json", f"value.indonesia_by_year.<{w}>.export_rank")
    vr = N1["reported"]["rank_by_value_for_scale"]["by_year"]
    add(f"value_rank_w{i}", sum(vr[str(y)]["export_rank"] for y in yrs) / len(yrs), f"Indonesia's rank by export value alone, {w} (mean)", BACI,
        f"{CK}/TR-N1.json", f"reported.rank_by_value_for_scale.by_year.<{w}>.export_rank (mean)")
add("econ_floor100", 100 * math.floor(min(W1[w]["mean_economies"] for w in wk) / 100), "'more than N hundred economies': the fewer, floored to hundreds",
    BACI, f"{CK}/TR-N1.json", "floor(min(mean_economies) / 100) x 100")
add("rank_decade", f"{10 * (int(wk[0][:4]) // 10)}s", "The decade of the first window ('in the 1990s')", BACI, f"{CK}/TR-N1.json",
    "the first window's first year, its decade")
IBY = N1["value"]["indonesia_by_year"]
add("rank_by_year", {y: IBY[y]["export_rank"] for y in sorted(IBY)}, "Indonesia's PageRank place each year (the plate beside its point)", BACI,
    f"{CK}/TR-N1.json", "value.indonesia_by_year.<year>.export_rank")
add("partners10m_by_year", {y: IBY[y]["partners_10m"] for y in sorted(IBY)}, "Buyers of at least US$10 million each year (the rays)", BACI,
    f"{CK}/TR-N1.json", "value.indonesia_by_year.<year>.partners_10m")
add("top10", N1["reported"]["ten_highest_ranked"], "The ten highest-ranked economies, 1995 and 2024 (name plates)", BACI, f"{CK}/TR-N1.json",
    "reported.ten_highest_ranked")
PW = resolve(load(NW), "records.TR-N1.windows")
assert [round(w["export_rank"], 6) for w in PW] == [round(W1[w]["mean_export_rank"], 6) for w in wk], "the page's ranks differ from TR-N1"
add("net_years", [int(min(IBY)), int(max(IBY))], "The network's years (the credit 'CEPII, BACI · 1995-2024')", BACI,
    f"{CK}/TR-N1.json", "value.indonesia_by_year (first, last)")
rec("net_shown", NW, "view.shown", "Economies drawn (the 60 with the most trade in 2022-2024)", BACI)
rec("net_links", NW, "view.links", "Links drawn (the largest among them)", BACI)
rec("net_links_window", NW, "view.links_window", "The window the links are drawn for", BACI)
G = N2["value"]
gw = [w for w in G if re.fullmatch(r"\d{4}-\d{4}", w)]
assert len(gw) == 2
for i, w in enumerate(gw):
    a, b = (int(x) for x in w.split("-"))
    add(f"grp_w{i}_from", a, f"The groups' window {i + 1}: first year", BACI, f"{CK}/TR-N2.json", f"value (key {w})")
    add(f"grp_w{i}_to", b, f"The groups' window {i + 1}: last year", BACI, f"{CK}/TR-N2.json", f"value (key {w})")
    ig = G[w]["indonesia_group"]
    page3 = resolve(load(NW), f"records.TR-N2.windows.{w}.three")
    assert page3[:2] == [x["name"] for x in ig["three_largest"]][:2], f"the page's group differs from TR-N2, {w}"
    add(f"grp_w{i}_three", page3, f"Indonesia's group, {w}: its three largest economies (names as the page shows them)", BACI, NW,
        f"records.TR-N2.windows.{w}.three (TR-N2 value.{w}.indonesia_group.three_largest)")
    assert resolve(load(NW), f"records.TR-N2.windows.{w}.stable") == G[w]["stability"]["stable"]
    add(f"grp_w{i}_stable", G[w]["stability"]["stable"], f"Indonesia's group, {w}: the same three at every setting",
        BACI, f"{CK}/TR-N2.json", f"value.{w}.stability.stable")
    add(f"grp_w{i}_n", G[w]["groups"], f"Trading groups found, {w}", BACI, f"{CK}/TR-N2.json", f"value.{w}.groups")
    ov = N2["reported"]["indonesia_five_largest_partners_overall"]["by_window"][w]
    add(f"partners_w{i}", [{"name": p["name"], "share": 100 * p["share_of_indonesia_trade"]} for p in ov],
        f"Indonesia's five largest partners overall, {w} (% of its trade, both ways)", BACI, f"{CK}/TR-N2.json",
        f"reported.indonesia_five_largest_partners_overall.by_window.{w}")
    add(f"partner1_w{i}", ov[0]["name"], f"Indonesia's largest partner overall, {w}", BACI, f"{CK}/TR-N2.json",
        f"reported.indonesia_five_largest_partners_overall.by_window.{w}[0].name")
    add(f"partner1_w{i}_pct", 100 * ov[0]["share_of_indonesia_trade"], f"... its share of Indonesia's trade, both ways, {w} (%)", BACI,
        f"{CK}/TR-N2.json", f"... [0].share_of_indonesia_trade x 100")
    jp = next(p for p in ov if p["iso3"] == "JPN")
    add(f"japan_w{i}_pct", 100 * jp["share_of_indonesia_trade"], f"Japan's share of Indonesia's trade, both ways, {w} (%)", BACI, f"{CK}/TR-N2.json",
        f"... [iso3=JPN].share_of_indonesia_trade x 100")
PG = load(NW)["records"]["TR-N2"]["windows"]
add("grp_settings", {w: PG[w]["settings"] for w in PG}, "The group's three largest at each resolution (0.8, 1.0, 1.2), by window", BACI, NW,
    "records.TR-N2.windows.<w>.settings")
NP = load(NETP)
slots = {w: {g["slot"]: g["three"] for g in NP["groups"][w]} for w in NP["groups"]}
add("net_groups", NP["groups"], "The groups among the sixty, by window (slot, three largest, size, share, how many drawn)", BACI, NETP, "groups")
w0, w1 = list(NP["groups"])
movers = [{"name": n["n"], "from": slots[w0][n["g"][w0]][0], "to": slots[w1][n["g"][w1]][0]} for n in NP["nodes"] if n["g"][w0] != n["g"][w1]]
add("net_movers", movers, f"Economies among the sixty whose group changes, {w0} to {w1} (named by each group's largest economy)", BACI, NETP,
    "nodes[].g (the slot differs between the windows)")
S1 = N3["value"]["stage1"]
n3w = re.search(r"each the mean of (\d{4})–(\d{4})", N3["rule"])
assert n3w and [int(x) for x in n3w.groups()] == resolve(load(NW), "records.TR-N3.years"), "TR-N3's window"
add("n3_y0", int(n3w.group(1)), "The nickel flow's window: first year", BACI, f"{CK}/TR-N3.json", "rule: 'each the mean of <a>–<b>'")
add("n3_y1", int(n3w.group(2)), "The nickel flow's window: last year", BACI, f"{CK}/TR-N3.json", "rule: 'each the mean of <a>–<b>'")
add("n3_china", 100 * S1["by_destination"][0]["share"], "Nickel ore and nickel products: China's share of Indonesia's exports, 2022-2024 (%)", BACI,
    f"{CK}/TR-N3.json", "value.stage1.by_destination[0].share x 100")
assert S1["by_destination"][0]["iso3"] == "CHN"
dests = S1["by_destination"]
pulses = largest_remainder([100 * d["share"] for d in dests] + [100 * (1 - sum(d["share"] for d in dests))], 100)
add("n3_pulses", [{"name": d["name"], "pulses": p} for d, p in zip(dests, pulses)] + [{"name": "others", "pulses": pulses[-1]}],
    "The hundred pulses of nickel by destination (largest remainder)", BACI, f"{CK}/TR-N3.json", "value.stage1.by_destination[].share")
LF = resolve(load(NW), "records.TR-N3.stage2.largest_flows")
cells = [x for x in LF if x["exporter"] == "China" and x["good"] == "lithium-ion cells"]
add("n3_cells", [{"to": x["destination"], "share": x["share"]} for x in cells[:5]], "China's lithium-ion cells: the largest buyers (% of China's cells)",
    BACI, NW, "records.TR-N3.stage2.largest_flows[exporter=China, good=lithium-ion cells]")
add("n3_left_out", N3["left_out"], "Left out of the flow (no code in these releases)", BACI, f"{CK}/TR-N3.json", "left_out")

# ── 4b. the network as the pictures draw it (stage B1, 2 December 2026): the page's own export of the sixty (the page and the
#    video cannot differ), checked against the layout record it was made from ──
VZ = f"{CASE}/data/revamp/derived/network/viz.json"
VIZ = load(VZ)
EV = {e["iso3"]: e for e in VIZ["economies"]}
assert VIZ["years"] == NP["years"], "the page's years differ from viz.json"
assert len(NP["nodes"]) == resolve(load(NW), "view.shown") and len(NP["links"]) == resolve(load(NW), "view.links")
NODES = []
for n in NP["nodes"]:
    e = EV[n["id"]]
    assert [round(a, 4) for a in e["pos"]] == n["p"], f"the page's layout differs from viz.json: {n['id']}"
    assert e["pagerank"]["export_rank"] == n["xr"], f"the page's ranks differ from viz.json: {n['id']}"
    assert all((a is None and b is None) or abs(a - b) < 6e-6 for a, b in zip(e["pagerank"]["export_score"], n["xs"])), n["id"]
    NODES.append({"iso3": n["id"], "name": n["n"], "pos": n["p"], "g": [n["g"][w0], n["g"][w1]], "xs": n["xs"], "xr": n["xr"]})
add("net_nodes", NODES, "The sixty economies as the page draws them: name, place in the one seeded 3D layout, group slot in each window, "
    "PageRank (selling side) score and place each year 1995-2024 (null: no score that year)", BACI, NETP,
    "nodes[]: id, n, p, g, xs, xr (checked against viz.json economies[].pos, pagerank)")
mxw = max(w for _, _, w in NP["links"])
assert abs(mxw - 1) < 1e-9
add("net_pairs", NP["links"], f"The threads: [i, j, trade both ways over the largest link's], {w1} (widths go by its square root, the layout's "
    "own spring weight)", BACI, NETP, "links (viz.json links.pairs, value over the largest)")
# each group slot's colour, by the economy it holds (the direction's rule: violet holds Indonesia, rose Germany, pale sky the
# United States, sand the southern African group); found from the members, never from the slot's number
ANCH = (("Indonesia", "violet"), ("Germany", "rose"), ("United States", "sky"), ("South Africa", "sand"))
SLOTC = {}
for w in (w0, w1):
    SLOTC[w] = {}
    for nm, col in ANCH:                               # in this order: sand only for a group that holds none of the other three
        s = next(n["g"][w] for n in NP["nodes"] if n["n"] == nm)
        if col == "sand" and s in SLOTC[w]:
            continue
        assert s not in SLOTC[w], f"two of Indonesia, Germany and the United States share a group in {w}"
        SLOTC[w][s] = col
    assert set(SLOTC[w]) == {g["slot"] for g in NP["groups"][w]}, f"a group in {w} holds none of the four anchors"
add("net_slot_colour", SLOTC, "Each group's colour by window: the group holding Indonesia violet, Germany rose, the United States pale sky, "
    "South Africa sand", BACI, NETP, "nodes[name=Indonesia|Germany|United States|South Africa].g")
PAGE = {n["id"]: n["n"] for n in NP["nodes"]}
for i, w in enumerate(gw):
    inside = G[w]["indonesia_group"]["five_largest_partners_inside"]
    add(f"partners_in_w{i}", [{"iso3": p["iso3"], "name": PAGE.get(p["iso3"], p["name"]), "share": 100 * p["share_of_indonesia_trade"]} for p in inside],
        f"Indonesia's five largest partners inside its group, {w} (% of its trade, both ways): its threads in graph.4", BACI, f"{CK}/TR-N2.json",
        f"value.{w}.indonesia_group.five_largest_partners_inside")
add("n3_dests", [{"iso3": d["iso3"], "name": PAGE.get(d["iso3"], d["name"]), "pulses": p} for d, p in zip(dests, pulses)]
    + [{"iso3": None, "name": "other buyers", "pulses": pulses[-1]}],
    "The hundred pulses of nickel by destination, with each destination's code (the same split as n3_pulses)", BACI, f"{CK}/TR-N3.json",
    "value.stage1.by_destination[].iso3, share")
S2 = N3["value"]["stage2"]["by_exporter_and_good"]
X3 = {d["name"]: d["iso3"] for d in dests[:3]}
assert list(S2) == list(X3), "stage 2's exporters are not stage 1's three largest"
add("n3_stage2", [{"from": X3[x], "good": g, "to": [{"iso3": d["iso3"], "name": PAGE.get(d["iso3"], d["name"]), "share": 100 * d["share"]}
                                                    for d in S2[x][g]["largest"][:5]]} for x in S2 for g in S2[x]],
    "Stage 2: each of the three largest buyers' own exports of stainless steel and lithium-ion cells, their five largest destinations (%)",
    BACI, f"{CK}/TR-N3.json", "value.stage2.by_exporter_and_good.<exporter>.<good>.largest[:5]")

# ── today.5's lanes on the Earth: each partner group's share of exports, every year the table names China (BPS) ──
add("lane_x_by_year", {y: {g: 100 * v / FLW["exports"][y]["total"] for g, v in FLW["exports"][y]["parts"].items() if g != "rest"}
                       for y in sorted(FLW["exports"]) if FLW["exports"][y] and int(y) >= int(cy)},
    "Each partner group's share of exports by year (%), from the first year BPS's table names China: the sold lanes' widths", BPS, FL,
    "exports.<year>.parts / total x 100")
add("lane_keys", [g["k"] for g in FLW["groups"] if g["k"] != "rest"], "The lanes' keys, in the page's order (as 'lanes')", BPS, FL, "groups[].k")

# ── the history deck: the hundred containers by the World Bank's five groups, at the turns the lines name ──
HY = [first, fy[1], int(one(r"a barrel in (\d{4})", era_fact("factories", r"^Oil fell")["text"], "the crash's year")), my[1], max(WDI)]
GRP = ("agri", "fuel", "food", "ores", "manuf")
add("wdi_containers", {str(y): dict(zip(GRP, largest_remainder([WDI[y]["x"][g] for g in GRP], 100))) for y in HY},
    "The leaving deck's hundred by the World Bank's five groups (largest remainder) in 1962, at fuel's peak, in the crash's year, at "
    "manufactures' peak and in the latest year", H["wdi_credit"], HI, "wdi[year].x, largest remainder to 100")
add("wdi_years", {str(y): WDI[y]["x"] for y in HY}, "The World Bank's export shares in those years (%)", H["wdi_credit"], HI, "wdi[year].x")

# ── hook.9's tags: the scored figures for nickel exports that are exact sums (no "about", no floor, no range: the floor is never shown
#    as a figure), in order of the claims' dates, each with whether it matches a count (the clip). No name on any ──
MON = {m: i for i, m in enumerate(("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                                   "November", "December"), 1)}


def dkey(s):
    """A claim's date as (year, month, day) from its first date in the text ("12 August 2023", "October 2023", "2024"); undated last."""
    m = re.search(r"(?:(\d{1,2}) )?(" + "|".join(MON) + r") (\d{4})", s)
    if m:
        return (int(m.group(3)), MON[m.group(2)], int(m.group(1) or 0))
    y = re.search(r"\b(\d{4})\b", s)
    return (int(y.group(1)), 0, 0) if y else (9999, 0, 0)


TAGS = []
for c in sorted(load(CL)["claims"], key=lambda c: dkey(c["date"])):
    for f in c.get("figures", []):
        if f.get("group") == "scored" and f.get("kind") == "nickel" and f.get("usd") and not f.get("qualifier"):
            assert f["outcome"] in ("matches the records", "beside the records"), f["outcome"]
            TAGS.append({"bn": f["usd"] / 1e9, "match": f["outcome"] == "matches the records", "year": f["year"]})
add("tags_h9", TAGS, "hook.9's tags: the exact scored figures for nickel exports in US$ billion, by the claims' dates, and whether each matches "
    "a BPS count", STUDY, CL, "claims[].figures[group=scored, kind=nickel, usd, no qualifier]: usd / 1e9, outcome, year")

# ── 5. nickel: more nickel, or higher prices? (ore) ──────────────────────────────────────────────────────────────────
F = era_fact("ore", r"all nickel ore exports stopped")
add("ore_ban_month", one(r"all nickel ore exports stopped from (\w+ \d{4})", F["text"], "the ore ban's start"), "When all nickel ore exports stopped",
    F["source"], HI, "eras[id=ore].facts: 'all nickel ore exports stopped from <month year>'")
add("ore_ban_rule", F["source"], "The ore ban's rule (energy ministry regulation)", F["source"], HI, "eras[id=ore].facts.source")
US = A4["usgs"]
uy = sorted(US, key=int)
q0, q1 = uy[:3], uy[-3:]
assert abs(sum(US[y] for y in q0) / 3 - A4["Q_before"]) < 1 and abs(sum(US[y] for y in q1) / 3 - A4["Q_after"]) < 1, "the windows of TR-4a"
add("x4a_w0_from", int(q0[0]), "TR-4a's window before the ban: first year", f"{USGS}; {BPS_CUSTOMS}", NK, "tr4a.usgs (its first three years)")
add("x4a_w0_to", int(q0[-1]), "... last year", f"{USGS}; {BPS_CUSTOMS}", NK, "tr4a.usgs (its first three years)")
add("x4a_w1_from", int(q1[0]), "TR-4a's window after the ban: first year", f"{USGS}; {BPS_CUSTOMS}", NK, "tr4a.usgs (its last three years)")
add("x4a_w1_to", int(q1[-1]), "... last year", f"{USGS}; {BPS_CUSTOMS}", NK, "tr4a.usgs (its last three years)")
rule4a = load(f"{CK}/TR-4a.json")["rule"]
assert f"{q0[0]}-{q0[-1]} and {q1[0]}-{q1[-1]}" in rule4a, "TR-4a's rule names other windows"
rec("x4a_v0", NK, "tr4a.V_before", "Nickel ore and nickel products: yearly export value before the ban, US$", f"{BPS_CUSTOMS} (TR-4a)")
rec("x4a_v1", NK, "tr4a.V_after", "... after the ban, US$", f"{BPS_CUSTOMS} (TR-4a)")
rec("x4a_q0", NK, "tr4a.Q_before", "Nickel mined, tonnes a year, before (mean)", f"{USGS} (TR-4a)")
rec("x4a_q1", NK, "tr4a.Q_after", "Nickel mined, tonnes a year, after (mean)", f"{USGS} (TR-4a)")
add("x4a_q_ratio", A4["Q_after"] / A4["Q_before"], "Nickel mined: after over before (times)", f"{USGS} (TR-4a)", NK, "tr4a.Q_after / tr4a.Q_before")
rec("x4a_share", NK, "tr4a.share", "Counted in nickel: the share of the export rise that came from shipping more nickel", f"{STUDY} (TR-4a)")
rec("x4a_price_part", NK, "tr4a.price_part", "The world price's part of the rise (a label left to the website)", f"{STUDY} (TR-4a)")
rec("x4a_status", NK, "tr4a.status", "TR-4a's outcome", f"{STUDY} (TR-4a)")
add("x4a_vol_mark", 2 / 3 if "Volume-led: at least two-thirds" in rule4a else None, "TR-4a: 'Volume-led' needs at least this share", STUDY,
    f"{CK}/TR-4a.json", "rule: 'Volume-led: at least two-thirds'")
add("smelter_inputs", list(resolve(load(NK), "tr4b.inputs")), "The imported inputs the sum subtracts", f"{BPS_CUSTOMS} (TR-4b)", NK, "tr4b.inputs (keys)")
add("provinces_bps", list(resolve(load(NK), "tr7b.provinces.2014")), "The three nickel provinces, BPS's names", f"{BPS} (TR-7b)", NK,
    "tr7b.provinces.2014 (keys)")
rule7b = load(f"{CK}/TR-7b.json")["rule"]
add("provinces_say", one(r"summed over (.+?), \d{4} and \d{4}", rule7b, "the provinces in English"), "The three nickel provinces, in English",
    f"{STUDY} (TR-7b)", f"{CK}/TR-7b.json", "rule: 'summed over <provinces>'")
add("n_provinces", len(resolve(load(NK), "tr7b.provinces.2014")), "How many nickel provinces", f"{BPS} (TR-7b)", NK, "len(tr7b.provinces.2014)")

# ── 6. nickel: against the ore (net) ─────────────────────────────────────────────────────────────────────────────────
B4 = resolve(load(NK), "tr4b")
ys = B4["years"]
add("r_years", ys, "The years the sum is scored", f"{STUDY} (TR-4b)", NK, "tr4b.years")
for y in ys:
    rec(f"r_{y}", NK, f"tr4b.R.{y}", f"After imported inputs, times the ore's value, {y}", f"{STUDY} (TR-4b)")
    rec(f"ore_mt_{y}", NK, f"tr4b.O.{y}", f"Ore processed at home, {y}, million tonnes", f"{ESDM} (TR-4b)")
rule4b = load(f"{CK}/TR-4b.json")["rule"]
MARK = float(one(r"R >= ([\d.]+) in every year", rule4b, "TR-4b's mark"))
MARK_JS = float(one(r"r_ladder: ([\d.]+)", load(CLJS), "claims.js r_ladder"))
assert MARK == MARK_JS, "the mark differs between the check's rule and the page"
add("r_mark", MARK, "The mark set beforehand (the industry ministry's smallest multiple)", f"{STUDY} (TR-4b rule; claims.js MARKS.r_ladder)",
    f"{CK}/TR-4b.json", "rule: 'R >= <mark> in every year'")
add("r_ore_window", one(r"p: BPS's nickel ore export value in (\d{4}-\d{4})", rule4b, "the ore price's window"),
    "The window of the ore's price, before the ban", f"{STUDY} (TR-4b rule)", f"{CK}/TR-4b.json", "rule: 'p: ... in <window>'")
rec("r_status", NK, "tr4b.status", "TR-4b's outcome", f"{STUDY} (TR-4b)")
K = fact("kemenperin_ladder")
add("kem_month", one(r"^In (\w+ \d{4}) the industry ministry", K["text"], "the ministry's example's date"), "When the industry ministry gave its example",
    K["source"], CX, "facts.kemenperin_ladder.text: 'In <month year>'")
add("kem_npi", float(one(r"it is worth ([\d.]+) times as much as nickel pig iron", K["text"], "the ministry's example")),
    "The ministry's example: nickel pig iron over ore (times), a ratio of selling prices", K["source"], CX, "facts.kemenperin_ladder.text")
add("kem_src", K["source"], "The ministry's example: source", K["source"], CX, "facts.kemenperin_ladder.source")
OC = B4["ore_count"]
for k in ("O_rise", "mined_rise", "minister_2023_mt", "R_2023_at_minister", "grown_2025_mt", "R_2025_at_mined_growth"):
    rec(f"oc_{k}", NK, f"tr4b.ore_count.{k}", f"The ore count: {k}", f"{ESDM}; {USGS} (TR-4b, Amendment 7)")
add("oc_far_faster", OC["O_rise"] / OC["mined_rise"], "The ore count's rise over the nickel mined's rise (times): 'far faster'", f"{ESDM}; {USGS}",
    NK, "tr4b.ore_count.O_rise / tr4b.ore_count.mined_rise")
L = fact("lakin_basis")
add("lakin_basis", L["text"], "Why the ore count is not on one clear basis (the ministry's own reports)", L["source"], CX, "facts.lakin_basis.text")

# ── 7. nickel: batteries, jobs and profits (gain) ────────────────────────────────────────────────────────────────────
C4 = resolve(load(NK), "tr4c")
by = sorted(C4["share"], key=int)
for y in by:
    rec(f"batt_{y}", NK, f"tr4c.share.{y}", f"Battery materials and cells, share of the nickel products exported, {y}", f"{BPS_CUSTOMS} (TR-4c)")
add("batt_y0", int(by[0]), "The battery share's first year", f"{BPS_CUSTOMS} (TR-4c)", NK, "tr4c.share (first key)")
add("batt_y1", int(by[-1]), "The battery share's last year", f"{BPS_CUSTOMS} (TR-4c)", NK, "tr4c.share (last key)")
add("batt_lit", [round(100 * C4["share"][y]) for y in by], "Containers lit on the deck of a hundred, year by year", f"{BPS_CUSTOMS} (TR-4c)", NK,
    "round(tr4c.share x 100)")
SM = resolve(load(NK), "series")
MSUM = [sum(g["usd"][i] for g in SM["monthly"].values()) for i in range(len(SM["months"]))]
assert all(len(g["usd"]) == len(SM["months"]) for g in SM["monthly"].values()) and set(SM["monthly"]) == {g["k"] for g in SM["groups"]}
for _y in SM["complete_years"]:
    assert abs(sum(v for m, v in zip(SM["months"], MSUM) if m.startswith(str(_y))) - sum(g["usd"] for g in SM["yearly"][str(_y)].values())) < 10, _y
add("nickel_months", [{"m": m, "usd": v} for m, v in zip(SM["months"], MSUM)], "Nickel products exported, US$, month by month (the chain's seven groups together, without ore)",
    BPS_CUSTOMS, NK, "series.monthly: the groups' usd summed, month by month (checked against series.yearly)")
rec("batt_status", NK, "tr4c.status", "TR-4c's outcome", f"{STUDY} (TR-4c)")
D = resolve(load(NK), "series.destinations_2025.mhp")
add("mhp_china_pct", 100 * dict(D["partners"])["China"] / D["total"], "MHP exported, 2025: the share that went to China (%)", BPS_CUSTOMS, NK,
    "series.destinations_2025.mhp: China / total x 100")
B7 = resolve(load(NK), "tr7b")
JY = sorted(int(re.fullmatch(r"sum_(\d{4})", k).group(1)) for k in B7 if re.fullmatch(r"sum_\d{4}", k))
assert len(JY) == 2
add("jobs_y0", JY[0], "The jobs count's first year", f"{BPS} (TR-7b)", NK, "tr7b.sum_<year> (the first)")
add("jobs_y1", JY[1], "The jobs count's last year", f"{BPS} (TR-7b)", NK, "tr7b.sum_<year> (the last)")
rec("jobs_0", NK, f"tr7b.sum_{JY[0]}", "People working in manufacturing in the three provinces (first year)", f"{BPS}, Sakernas, August (TR-7b)")
rec("jobs_1", NK, f"tr7b.sum_{JY[1]}", "... (last year)", f"{BPS}, Sakernas, August (TR-7b)")
rec("jobs_ratio", NK, "tr7b.ratio", "The jobs count's rise (times): 'more than tripled'", f"{BPS} (TR-7b)")
rec("jobs_status", NK, "tr7b.status", "TR-7b's outcome", f"{STUDY} (TR-7b)")
add("jobs_hats", [round(B7[f"sum_{y}"] / 1000) for y in JY], "Hard hats on the rack, one for every thousand workers",
    f"{BPS} (TR-7b)", NK, "round(tr7b.sum_<year> / 1000)")
add("survey_rounds", one(r"\(Sakernas\), (\w+ rounds)", rule7b, "the survey's rounds"), "The labour survey's rounds", f"{STUDY} (TR-7b)",
    f"{CK}/TR-7b.json", "rule: '(Sakernas), <rounds>'")
rec("q_had", NK, "tr7a.n_quarters", "Complete quarters of matching records the profits test had", f"{STUDY} (TR-7a)")
add("q_needed", int(one(r"Not run with fewer than (\d+) complete quarters", load(f"{CK}/TR-7a.json")["rule"], "TR-7a's quarters")),
    "Complete quarters the profits test needed", f"{STUDY} (TR-7a rule)", f"{CK}/TR-7a.json", "rule: 'Not run with fewer than <n> complete quarters'")
add("seki_src", one(r"(Bank Indonesia SEKI table V\.4)", json.dumps(load(f"{CK}/TR-7a.json")["inputs"]), "the profits' source"), "The profits test's source",
    f"{STUDY} (TR-7a)", f"{CK}/TR-7a.json", "inputs[].dataset")
rec("q_status", NK, "tr7a.status", "TR-7a's outcome", f"{STUDY} (TR-7a)")

# ── 8. palm oil (palm) ───────────────────────────────────────────────────────────────────────────────────────────────
P = fact("pmk128")
add("duty_year", int(one(r"set on \d+ \w+ (\d{4})", P["text"], "the duty's year")), "The year the export duty on palm oil was restructured", P["source"],
    CX, "facts.pmk128.text: 'set on <day> <month> <year>'")
assert FIGS[-1]["value"] == int(one(r"palm_duty_year: (\d{4})", load(CLJS), "claims.js palm_duty_year")), "the duty's year differs from the page"
rates = re.search(r"top rate was ([\d.]+)% on crude palm oil, against ([\d.]+)% on refined palm olein and ([\d.]+)% on other refined", P["text"])
assert rates, "the duty's rates"
add("duty_crude", float(rates.group(1)), "Top export duty on crude palm oil (%)", P["source"], CX, "facts.pmk128.text")
add("duty_olein", float(rates.group(2)), "... on refined palm olein (%)", P["source"], CX, "facts.pmk128.text")
add("duty_refined", float(rates.group(3)), "... on other refined products (%)", P["source"], CX, "facts.pmk128.text")
add("duty_src", P["source"], "The duty's rule (a label)", P["source"], CX, "facts.pmk128.source")
A3 = resolve(load(PA), "tr3a")
rule3a = load(f"{CK}/TR-3a.json")["rule"]
wa = re.search(r"window means of the three yearly shares, (\d{4})-(\d{4}) and (\d{4})-(\d{4})", rule3a)
assert wa, "TR-3a's windows"
pw = [int(x) for x in wa.groups()]
for cc in ("IDN", "MYS"):
    for nm, (a, b) in (("before", pw[:2]), ("after", pw[2:])):
        mean = sum(A3["yearly"][cc][str(y)] for y in range(a, b + 1)) / (b - a + 1)
        assert abs(mean - A3["windows"][cc][nm]) < 1e-9, f"TR-3a's {cc} {nm} window is not {a}-{b}"
for k, v in zip(("palm_w0_from", "palm_w0_to", "palm_w1_from", "palm_w1_to"), pw):
    add(k, v, "TR-3a's windows: before, after (years)", f"{BACI} (TR-3a)", f"{CK}/TR-3a.json", "rule: 'window means ..., <a>-<b> and <c>-<d>'")
for cc in ("IDN", "MYS"):
    for nm in ("before", "after"):
        rec(f"palm_{cc.lower()}_{nm}", PA, f"tr3a.windows.{cc}.{nm}", f"Refined oil, share of {cc}'s palm oil exports by weight, {nm} (%)", f"{BACI} (TR-3a)")
rec("palm_status", PA, "tr3a.status", "TR-3a's outcome", f"{STUDY} (TR-3a)")
YI = A3["yearly"]["IDN"]
l3 = sorted(YI, key=int)[-3:]
add("palm_last_from", int(l3[0]), "The hopeful fact's window: first year (the series' last three)", f"{BACI} (TR-3a)", PA, "tr3a.yearly.IDN (its last three years)")
add("palm_last_to", int(l3[-1]), "... last year", f"{BACI} (TR-3a)", PA, "tr3a.yearly.IDN (its last three years)")
add("palm_idn_last3", sum(YI[y] for y in l3) / 3, "Refined oil, share of Indonesia's palm oil exports by weight, the last three years (%)", f"{BACI} (TR-3a)",
    PA, "mean of tr3a.yearly.IDN over its last three years")
add("palm_tanks", {"IDN": [round(A3["windows"]["IDN"]["before"]), round(A3["windows"]["IDN"]["after"]), round(sum(YI[y] for y in l3) / 3)],
                   "MYS": [round(A3["windows"]["MYS"]["before"]), round(A3["windows"]["MYS"]["after"])]},
    "Clear tanks of a hundred: Indonesia before, after, the last three years; Malaysia before, after", f"{BACI} (TR-3a)", PA, "round(the window shares)")

# ── 9. fuel and rice (bought) ────────────────────────────────────────────────────────────────────────────────────────
B2 = resolve(load(FU), "tr2b")
rec("tr2b_n_price", FU, "tr2b.n_price", "Years in which prices moved the oil import bill more than volumes", f"{BPS} (TR-2b)")
rec("tr2b_n_years", FU, "tr2b.n_years", "Years tested", f"{BPS} (TR-2b)")
add("tr2b_y0", B2["years"][0]["year"], "The first year tested", f"{BPS} (TR-2b)", FU, "tr2b.years[0].year")
add("tr2b_y1", B2["years"][-1]["year"], "The last year tested", f"{BPS} (TR-2b)", FU, "tr2b.years[-1].year")
add("tr2b_price_years", [r["year"] for r in B2["years"] if abs(r["P"]) > abs(r["V"])], "The years prices moved the bill more (lit tiles)", f"{BPS} (TR-2b)",
    FU, "tr2b.years: |P| > |V|")
rec("tr2b_status", FU, "tr2b.status", "TR-2b's outcome", f"{STUDY} (TR-2b)")
rec("whole_from", FU, "tr2b.whole.from", "The whole period: first year", f"{BPS} (TR-2b)")
rec("whole_to", FU, "tr2b.whole.to", "The whole period: last year", f"{BPS} (TR-2b)")
rec("kt_from", FU, "tr2b.whole.kt_from", "Crude oil and oil products bought, first year, thousand tonnes", f"{BPS}, oil and gas trade by weight (table 1003)")
rec("kt_to", FU, "tr2b.whole.kt_to", "... last year, thousand tonnes", f"{BPS}, oil and gas trade by weight (table 1003)")
rec("whole_v", FU, "tr2b.whole.V", "The whole period: what buying more added to the bill, US$ million", f"{BPS} (TR-2b)")
rec("whole_p", FU, "tr2b.whole.P", "The whole period: what prices did to the bill, US$ million", f"{BPS} (TR-2b)")
MGA = resolve(load(FU), "migas")
since = max(int(y) for y in MGA if MGA[y]["m"] <= MGA[y]["x"]) + 1
assert all(MGA[str(y)]["m"] > MGA[str(y)]["x"] for y in range(since, Y + 1))
add("oilgas_deficit_since", since, "Oil and gas: bought more than sold in every year since", f"{BPS}, oil and gas trade by value (table 1004)", FU,
    "migas.<year>: m > x from this year on")
A2 = resolve(load(FU), "tr2a")
rec("tr2a_n", FU, "tr2a.n", "Blend-step years in which diesel imports fell enough", f"ESDM (TR-2a)")
add("tr2a_years", len(A2["years"]), "Blend-step years tested", "ESDM (TR-2a)", FU, "len(tr2a.years)")
add("tr2a_steps", [r["year"] for r in A2["years"]], "The blend-step years (tiles)", "ESDM (TR-2a)", FU, "tr2a.years[].year")
add("tr2a_counting", [r["year"] for r in A2["years"] if r["counts"]], "The years that count (lit tiles)", "ESDM (TR-2a)", FU, "tr2a.years[counts]")
rec("tr2a_status", FU, "tr2a.status", "TR-2a's outcome", f"{STUDY} (TR-2a)")
rule2a = load(f"{CK}/TR-2a.json")["rule"]
half = one(r"fell from the year before by at least (\w+) the rise in biodiesel use", rule2a, "TR-2a's share")
add("tr2a_share_pct", {"half": 50}[half], "A year counts when diesel imports fell by at least this share of the rise in biodiesel use (%)", f"{STUDY} (TR-2a rule)",
    f"{CK}/TR-2a.json", "rule: 'by at least <half> the rise' (half = 50%)")
assert all((r["gasoil_fall"] >= 0.5 * r["biodiesel_rise"]) == r["counts"] for r in A2["years"]), "TR-2a's years do not follow its rule"
BL = fact("blend_steps")
steps = {int(y): int(b) for b, y in re.findall(r"B(\d+) on 1 January (\d{4})", BL["text"])}
add("blend_b", steps[Y], f"The blend in force in {Y} (B<n>: n% biodiesel)", BL["source"], CX, f"facts.blend_steps.text: 'B<n> on 1 January {Y}'")
R = resolve(load(FD), "trm4.rice_tonnes")
ry = sorted(R, key=int)
peak = max(ry, key=lambda y: R[y])
big = next(i for i, y in enumerate(ry) if R[y] > 1e6)                   # the first year in millions of tonnes: the rise
pre = ry[:big]
add("rice_base_years", [int(y) for y in pre], "The years before the rise ('about 0.4 million tonnes a year')", f"{BPS} (TR-M4)", FD,
    "trm4.rice_tonnes: the record's years before its first year over a million tonnes")
add("rice_base", sum(R[y] for y in pre) / len(pre), "Rice imports a year before the rise (mean), tonnes", f"{BPS} (TR-M4)", FD,
    "mean of trm4.rice_tonnes over rice_base_years")
add("rice_peak_year", int(peak), "The year rice imports peaked", f"{BPS} (TR-M4)", FD, "trm4.rice_tonnes: the largest")
rec("rice_peak", FD, f"trm4.rice_tonnes.{peak}", "Rice imports at the peak, tonnes", f"{BPS} (TR-M4)")
rec("rice_2023", FD, "trm4.rice_tonnes.2023", "Rice imports, 2023, tonnes", f"{BPS} (TR-M4)")
last = ry[-1]
add("rice_last_year", int(last), "The last year of rice imports in the record", f"{BPS} (TR-M4)", FD, "trm4.rice_tonnes (last key)")
rec("rice_last", FD, f"trm4.rice_tonnes.{last}", "Rice imports in the last year, tonnes", f"{BPS} (TR-M4)")

MGY = resolve(load(FU), "migas")
add("oil_bill_by_year", {str(y): MGY[str(y)]["oil_m"] for y in range(resolve(load(FU), "tr2b.whole.from"), Y + 1)},
    "Oil bought from abroad (crude and products), US$ million, year by year", f"{BPS}, oil and gas trade by value (table 1004)", FU, "migas.<year>.oil_m")
add("rice_by_year", {y: R[y] for y in ry}, "Rice imports, tonnes, year by year", f"{BPS} (TR-M4)", FD, "trm4.rice_tonnes")
# ── 10. the numbers in the debate (said) ─────────────────────────────────────────────────────────────────────────────
CA = load(CLAST)
WHO = one(r"The study collected \{int\(N\.claims\)\} claims about hilirisasi from (.+?), each checked", CA, "who was collected")
add("claims_who", WHO, "Who the claims came from, in the page's words and order", "the study's page (Claims.astro)", CLAST, "'The study collected ... from <who>, each checked'")
NT = add("n_tickets", WORDNUM[one(r"the (\w+) tickets of the \d{4} election", WHO, "the tickets")], "The tickets of the election",
         "the study's page (Claims.astro)", CLAST, "'the <n> tickets of the <year> election'")
add("election_year", int(one(r"tickets of the (\d{4}) election", WHO, "the election's year")), "The election's year", "the study's page (Claims.astro)", CLAST,
    "'the tickets of the <year> election'")
TK = {re.search(r"ticket (\d)", c["who"] + " " + (c.get("role") or "")).group(1) for c in load(CL)["claims"]
      if re.search(r"ticket (\d)", c["who"] + " " + (c.get("role") or ""))}
assert len(TK) == NT, "the claims record names another number of tickets"
parts = WHO.split(", ")
add("claims_groups", parts[:-1] + parts[-1].split(" and "), "The five plaques of speakers, in the page's words and order",
    "the study's page (Claims.astro)", CLAST, "who, split at the commas and the last 'and'")
RULE = one(r'A figure "matches the records" when it is within (\d+)% of a count of BPS\'s export records for the same year', CA, "the 5% rule")
add("claims_rule_pct", int(RULE), "A figure matches when it is within this many percent of a BPS count for the same year", "the study's page (Claims.astro)",
    CLAST, "'within <n>% of a count of BPS's export records for the same year'")
reasons = [f["reason"] for c in load(CL)["claims"] for f in c.get("figures", []) if f.get("outcome") == "matches the records"]
assert len(reasons) == N["match"] and all(f"within {RULE}%" in r for r in reasons), "a match's reason does not name the rule"
CNT = {}
for c in load(CL)["claims"]:
    for f in c.get("figures", []):
        for k in f.get("counts") or []:
            if k["year"] == Y:
                CNT.setdefault(k["name"], set()).add(round(k["value_usd"], 2))
assert all(len(v) == 1 for v in CNT.values()), "two values for one count of 2025"
add("counts_2025", {k: next(iter(v)) for k, v in CNT.items()}, f"BPS's counts of 'nickel exports' for {Y}, US$", f"{BPS_CUSTOMS} (claims.json)", CL,
    "claims[].figures[].counts[year=2025]")
add("ch75_2025", next(iter(CNT["chapter 75"])), f"Nickel and nickel articles alone (HS chapter 75), {Y}, US$", BPS_CUSTOMS, CL,
    "claims[].figures[].counts[name='chapter 75', year=2025].value_usd")
add("chain_2025", next(iter(CNT["the nickel chain with nickel ore"])), f"The whole nickel chain, with ore, {Y}, US$", BPS_CUSTOMS, CL,
    "claims[].figures[].counts[name='the nickel chain with nickel ore', year=2025].value_usd")
add("chain72_2025", next(iter(CNT["the nickel chain with all iron and steel"])), f"The nickel chain with all iron and steel, {Y}, US$ (shown faintly)",
    BPS_CUSTOMS, CL, "claims[].figures[].counts[name='the nickel chain with all iron and steel', year=2025].value_usd")
assert abs(next(iter(CNT["the nickel chain with nickel ore"])) - resolve(load(CL), f"series.chain.{Y}")) < 1, "the chain's count differs from the series"
MB = sorted({f["matched_by"]["name"] for c in load(CL)["claims"] for f in c.get("figures", []) if f.get("matched_by")})
add("matched_counts", MB, "The counts the 18 matches matched (the teal clips' names)", STUDY, CL, "claims[].figures[].matched_by.name (distinct)")
add("matched_holds", {f["matched_by"]["name"]: f["matched_by"]["holds"] for c in load(CL)["claims"] for f in c.get("figures", []) if f.get("matched_by")},
    "What each matched count holds", STUDY, CL, "claims[].figures[].matched_by.holds")
S25 = [f for c in load(CL)["claims"] for f in c.get("figures", []) if f.get("group") == "scored" and f.get("year") == Y and f.get("kind") == "nickel"]
add("scored_2025_usd", sorted(f["usd"] for f in S25 if f.get("usd")), f"The scored figures for {Y}, US$ (they differ by billions)", STUDY, CL,
    "claims[].figures[group=scored, year=2025].usd")

CLD = sorted(load(CL)["claims"], key=lambda c: dkey(c["date"]))
add("claims_dates", [c["date"] for c in CLD], "The claims' dates, in order", STUDY, CL, "claims[].date, by date")
T27 = []
for c in CLD:
    for f in c.get("figures", []):
        if f.get("group") == "scored" and f.get("kind") == "nickel":
            T27.append({"date": c["date"], "match": f["outcome"] == "matches the records", "count": f["matched_by"]["name"] if f.get("matched_by") else None,
                        "year": f.get("year"), "usd": f.get("usd")})
assert len(T27) == N["scored"] if "scored" in N else len(T27) == 27
assert sum(t["match"] for t in T27) == N["match"]
DUO = [i for i, t in enumerate(T27) if t["match"] and t["year"] == Y and t["usd"]]
assert len(DUO) == 2
add("tags_duo", DUO, f"The two matching figures for {Y}: their places among the 27", STUDY, CL, "tags_27: match, year and usd")
T27 = [{k: t[k] for k in ("date", "match", "count")} if i not in DUO else {k: t[k] for k in ("date", "match", "count", "usd")} for i, t in enumerate(T27)]
add("tags_27", T27, "The 27 scored figures' tags, in order of date: the date, whether it matches, the count it matched", STUDY, CL,
    "claims[].figures[group=scored, kind=nickel]: date, outcome, matched_by.name")
# ── the study's own words, for the lines with no number (the page, its word list, the plan) ──────────────────────────
GL = load(f"{CASE}/web/src/data/glossary_main.js")
GLF = f"{CASE}/web/src/data/glossary_main.js"
for k in ("hilirisasi", "smelter", "npi", "mhp", "cpo", "biodiesel", "pagerank"):
    add(f"gloss_{k}", one(rf'\n\s*{k}: \{{[^\n]*?plain: "([^"]+)"', GL, f"the word list's {k}"), f"The study's word list: {k}",
        "the study's word list (glossary_main.js)", GLF, f"{k}.plain")
PX, CJ, SPEC = load(INDEX), load(CLJS), load(f"{CASE}/spec/revamp-2026-10.md")


def page(fid, pattern, text, record, label):
    add(fid, one(pattern, text, label), label, "the study's page" if record != f"{CASE}/spec/revamp-2026-10.md" else "the study's plan",
        record, f"'{pattern}'")


page("page_bps", r"(BPS, Statistics Indonesia)", PX, INDEX, "BPS, glossed as the page does")
page("page_what", r"(read from the customs records of BPS, Statistics Indonesia)", PX, INDEX, "What the study is (the page's 'What this is')")
add("kem_cost", one(r"(These are ratios of selling prices, before any cost is paid\.)", K["text"], "the ministry's example's caution"),
    "The ministry's example: ratios of selling prices, before any cost", K["source"], CX, "facts.kemenperin_ladder.text")
page("page_hs", r"(Customs offices sort goods into numbered chapters of the HS code\.)", PX, INDEX, "HS chapters, as the page explains them")
page("page_mix", r'<span class="ptitle">(From rubber, to oil, to factories, to a mix)</span>', PX, INDEX, "The history chart's title")
page("page_coal", r"(the rest is mainly coal)", PX, INDEX, "Fuels sold: the rest is mainly coal (the page)")
page("page_china", r"(China is the largest partner both ways)", PX, INDEX, "China, the largest partner both ways (the page)")
page("page_paid", r'const head = "(The records answer part of it, for nickel only\.)"', CJ, CLJS, "The page's answer on hilirisasi")
page("page_mostly", r'is\(s, /\^Volume-led/\) \? "(Mostly more nickel\.)"', CJ, CLJS, "TR-4a's allowed answer")
page("page_weak", r"(The ore count is the weakest part of this sum\.)", PX, INDEX, "The ore count, the weakest part of the sum")
page("page_same", r"(Whether the three years count the same smelters could not be confirmed)", PX, INDEX, "The same smelters, not confirmed")
page("page_plant", r"(not every one of these jobs is in a nickel plant)", PX, INDEX, "The jobs count's limit: not every job is in a nickel plant")
page("page_dorm", r"(workers who live in dormitories, Indonesian or foreign, may be missed)", PX, INDEX, "The survey's limit: dormitories")
page("spec_dorm", r"(Sakernas samples households, so workers living in dormitories may be missed\.)", SPEC, f"{CASE}/spec/revamp-2026-10.md",
     "The plan's limit: dormitories")
page("page_border", r"(Trade records count the value of what crosses the border, not who keeps it)", PX, INDEX, "Trade records and who keeps the money")
page("page_caused", r"(It shows what happened after the change, not that the duty caused it\.)", PX, INDEX, "Palm oil: after the change, not caused by it")
page("page_malaysia", r"(Malaysia, which also sells palm oil, made no such change that year)", PX, INDEX, "Malaysia made no such change")
page("page_hopeful", r"(Indonesia now sells most of its palm oil refined, not crude\.)", PX, INDEX, "The page's hopeful fact")
page("page_tonne", r"(so more of the work on each tonne is done at home\.)", PX, INDEX, "The hopeful fact: more of the work done at home")
page("page_policy", r'const MISUSE_B = "(This page does not say whether hilirisasi is good policy\.)"', PX, INDEX, "Not a verdict on policy")
page("page_counted", r"(paid inside Indonesia, taxes forgone, pollution and health are not counted)", CJ, CLJS, "What the records do not count")
page("page_lookup", r'const GL_USE = "([^"]+)"', PX, INDEX, "What the site lets a viewer do (close.6)")
page("page_wtw", r"(Did hilirisasi pay off in nickel\?)", PX, INDEX, "The nickel part's question")
add("shape_not_why", one(r"(It does not say why the shape changed)", N1["does_not_say"], "TR-N1's limit"), "A rank or a group: the shape of trade, not why",
    BACI, f"{CK}/TR-N1.json", "does_not_say")
add("not_bloc", one(r"(it is not a bloc, an agreement or a policy)", N2["does_not_say"], "TR-N2's limit"), "A trading group is not a bloc",
    BACI, f"{CK}/TR-N2.json", "does_not_say")
add("cannot_follow", one(r"(It cannot follow Indonesia's nickel itself\.)", N3["does_not_say"], "TR-N3's limit"), "Trade records cannot follow the nickel",
    BACI, f"{CK}/TR-N3.json", "does_not_say")

# ── 11. the answer (close) and the end card ──────────────────────────────────────────────────────────────────────────
add("bps_notice", one(r'const BPS_NOTICE = "([^"]+)"', load(INDEX), "BPS's notice"), "BPS's notice for its API, as the page shows it",
    "the study's page (index.astro BPS_NOTICE)", INDEX, "BPS_NOTICE")
USED = [("oil", r"US\$1\.70 a barrel"), ("factories", r"Oil fell from"), ("logs", r"banned the export of logs"), ("logs", r"rose eightfold"), ("logs", r"Two earlier studies"),
        ("ore", r"From 11 January 2014"), ("ore", r"From 11 January 2017"), ("ore", r"all nickel ore exports stopped")]
add("history_sources", list(dict.fromkeys(era_fact(e, p)["source"] for e, p in USED)), "The history's sources that a line or a label of the video uses (the end card)",
    "the study's page (history.json)", HI, "eras[oil, factories, logs, ore].facts (the eight the video uses).source")
# ── stage C (the review panel's labels) ──────────────────────────────────────────────────────────────────────────────
LG = era_fact("logs", r"Two earlier studies")
add("log_earn_pct", int(one(r"foreign-exchange earnings from wood (\d+)% lower than without a ban", LG["text"], "the first log study")),
    "The log ban, one study: wood export earnings lower than without a ban (%)", LG["source"], HI, "eras[id=logs].facts: 'Two earlier studies ...'")
add("log_net_loss", one(r"and (a net loss), because the processing industry's income did not make up", LG["text"], "the second log study"),
    "The log ban, the other study: a net loss", LG["source"], HI, "eras[id=logs].facts: 'Two earlier studies ...'")
O14, O17 = era_fact("ore", r"From 11 January 2014"), era_fact("ore", r"From 11 January 2017")
add("ore_ban1_month", one(r"From 11 (January 2014),.*stopped exports of nickel", O14["text"], "the first ore ban"), "Nickel ore exports first banned", O14["source"], HI,
    "eras[id=ore].facts: 'From 11 January 2014 ...'")
add("ore_eased_year", int(one(r"From 11 January (\d{4}),.*less than 1\.7% nickel again", O17["text"], "the ore ban's easing")), "Low-grade nickel ore allowed out again from",
    O17["source"], HI, "eras[id=ore].facts: 'From 11 January 2017 ...'")
YR25 = load(NK)["series"]["yearly"][str(Y)]
GR72 = [g["k"] for g in load(NK)["series"]["groups"] if all(c.startswith("72") for c in g["codes"])]
add("chain72_share_pct", 100 * sum(YR25[k]["usd"] for k in GR72) / next(iter(CNT["the nickel chain with nickel ore"])),
    f"The {Y} nickel chain's share counted in HS chapter 72, iron and steel (%)", BPS_CUSTOMS, NK,
    "series.yearly.2025: the groups whose codes are all in chapter 72 / the chain with ore x 100")
PN = {"Sulawesi Tengah": "Central Sulawesi", "Sulawesi Tenggara": "Southeast Sulawesi", "Maluku Utara": "North Maluku"}
add("jobs_prov", {PN[k]: [resolve(load(NK), f"tr7b.provinces.{JY[0]}")[k], resolve(load(NK), f"tr7b.provinces.{JY[1]}")[k]] for k in PN},
    "People working in manufacturing, by province: the first and the last year", f"{BPS}, Sakernas, August (TR-7b)", NK, "tr7b.provinces.<year>.<province>")
assert sum(v[1] for v in FIGS[-1]["value"].values()) == resolve(load(NK), f"tr7b.sum_{JY[1]}")
rec("claims_entries", CL, "n.entries", "The figures in the claims", STUDY)
add("claims_nickel", N["scored"] + N["unscored"], "... of them, nickel export values", STUDY, CL, "n.scored + n.unscored")
add("claims_scored", N["scored"], "... of them, with a year and so scored", STUDY, CL, "n.scored")
MALL = [f["matched_by"] for c in load(CL)["claims"] for f in c.get("figures", []) if f.get("outcome") == "matches the records"]
add("match_all_steel", sum(m["holds"].startswith("all iron and steel") for m in MALL), "The matches whose count holds all iron and steel", STUDY, CL,
    "claims[].figures[outcome=matches the records].matched_by.holds begins 'all iron and steel'")
rec("whole_change", FU, "tr2b.whole.change", "The whole period: the oil bill's own change, US$ million", f"{BPS} (TR-2b)")
rec("whole_rem", FU, "tr2b.whole.remainder", "The whole period: the two effects' overlap (the remainder), US$ million", f"{BPS} (TR-2b)")
add("kem_outlet", one(r"as reported by (\w+),", K["source"], "the ministry's example's outlet"), "The outlet that reported the ministry's example", K["source"], CX,
    "facts.kemenperin_ladder.source")
add("kem_date", one(r"as reported by \w+, (\d+ \w+ \d{4})", K["source"], "the ministry's example's date"), "The date of the report", K["source"], CX,
    "facts.kemenperin_ladder.source")
add("kem_who", one(r"^(Industry ministry spokesman)'s written statement", K["source"], "the ministry's speaker"), "Who gave the example", K["source"], CX,
    "facts.kemenperin_ladder.source")
PG = "docs/trade/research/palm-goods.md"
MYT = one(r"«(Malaysia lowered its export tax rates on crude palm oil on January 1, 2013[^»]*)»", load(PG), "Malaysia's own change")
add("my_duty_when", one(r"on (January) 1, 2013", MYT, "Malaysia's change: month") + " " + one(r"on January 1, (\d{4})", MYT, "Malaysia's change: year"),
    "Malaysia lowered its own duty on crude palm oil", "US Trade Representative, 2014 National Trade Estimate report, Malaysia", PG, "4.x: 'Malaysia lowered its export tax rates on crude palm oil ...'")
add("usgs_est", one(r"USGS, (Mineral Commodity Summaries 2020 and 2026), nickel", era_fact("ore", r"66\.7% in 2025")["source"], "USGS's 2025 value"),
    f"{Y}'s mined nickel is USGS's estimate ('both estimates when published')", USGS, HI, "eras[id=ore].facts: '... 66.7% in 2025, both estimates when published'")


out = {"note": "Written by make_figures.py from the trade study's records; do not edit by hand.", "figures": FIGS}
(HERE / "figures.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print(f"figures.json: {len(FIGS)} figures")
