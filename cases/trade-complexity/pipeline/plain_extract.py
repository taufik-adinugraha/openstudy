#!/usr/bin/env python3
"""One compact record for the plain-language page: "what could Indonesia make next?"

The dashboard answers that question with a 3-D product-space explorer and a 0.6 MB
bag of embedding vectors. That is the right trade for a page someone came to operate.
It is the wrong one for a reader who has never heard of a product space and wants to
know whether the country they live in has anywhere to go.

So this reduces the case to the one table that actually answers the question —
`adjacency.json`, the 400 products Indonesia does NOT yet export competitively, ordered
by how much of the surrounding know-how it already has — and lays it out as a scatter
at build time. Two numbers per product decide everything:

  density   the share of a product's near neighbours in the trade network that
            Indonesia already exports competitively. Plain words: how many similar
            things it already makes. This is the x axis.
  pci       how much know-how the product embodies, inferred from which countries
            manage to export it at all. Plain words: how hard it is to make. y axis.

WHAT THE LAYOUT IS FOR. Those two are correlated at -0.699 across the 400 (computed
here, emitted as `corrFmt`). The consequence is the finding, and it is a picture rather
than a sentence: split each axis at its upper quartile and 98 products fall in the
closest quarter, 98 in the hardest-to-make quarter, and **2** in both. The top-right
corner of the plot is empty, and it is empty because the easy steps are the simple ones.
The two exceptions are vulcanised rubber thread and hat linings, whose world markets add
up to about 0.3% of what Indonesia already exports — emitted as `bothWorldFmt` and
`bothShareFmt` so the page can say so without doing arithmetic in a template.

WHAT IS EMITTED
  web/src/data/plain.json          inlined at build (~90 KB)
    products[]   one row per candidate: id, label, plot x/y/r, the three view fills,
                 both ranks, its pile, formatted world market and chapter figures
    views[]      per-view legend swatches, read out of the same ramp the fills use, so
                 a legend cannot come to disagree with the plot it explains
    axis, quart  tick positions and the upper-quartile box, in plot coordinates
    anchors[]    six named products drawn on the plot itself, so the axes are read
                 against things a person recognises rather than against an index
    nickel       two small build-time sparklines: what Indonesia shipped, and what a
                 tonne of it fetched
    facts        every figure the prose quotes, pre-formatted (see A5, below)
  web/public/data/plain-products.json   fetched on the first pick (~70 KB)
    the full HS descriptions for all 400. Only wanted once a reader has chosen a
    product, so the plot, the search and every headline figure work without it.

WHAT IS LEFT OUT, AND WHY
  * product_space.json's 1,217 node positions and 2,758 edges. The dashboard renders
    them in WebGL; a 2-D projection of a 3-D force layout is a hairball, and the
    positions carry no meaning a reader can name.
  * product_vectors.json (0.6 MB of int8 embeddings) and search_text.json's full
    700-character strings. Lexical search over 400 short labels is enough here.
  * A VIEW THAT WAS PLANNED AND ABANDONED: "of the products most like this one, how
    many does Indonesia already make?" — the countable, plain-language version of
    density. It does not survive contact with the data. product_space.json's graph is a
    maximum-spanning-tree backbone plus edges above a proximity threshold, so the median
    candidate has 2 neighbours, and 266 of the 400 have ZERO neighbours Indonesia
    already exports. Coloured by that count the plot is two-thirds one flat category,
    and the count would be measuring the layout's pruning rather than Indonesia's
    capability. The abstract density index stays, explained in words instead.
  * The per-year product sets in space_states.json, except as counts — how many products
    Indonesia sold competitively in each year is a fact the page uses (257 in 1995,
    241 in 2024); which ones is a different article.

ON A5 (every number in the prose must trace to a record). ops/article pools every
number in web/src/data/*.json and web/public/data/*.json, including numbers inside
strings. So every figure the page prints is emitted here already formatted — "17.9",
"$302.6bn", "-0.699" — and the page interpolates the string. Nothing is rounded,
converted or added up in the template, which is how a figure with no record behind it
gets published.

    python3 cases/trade-complexity/pipeline/plain_extract.py
"""

from __future__ import annotations

import json
import math
import pathlib
import re

CASE = pathlib.Path(__file__).resolve().parent.parent
PUB = CASE / "web/public/data"
SRC = CASE / "web/src/data"
OUT = SRC / "plain.json"
PAYLOAD = PUB / "plain-products.json"
BENCH = SRC / "benchmark.json"

# ── plot geometry, in the units the page's viewBox uses ──────────────────────────
VW, VH = 1000, 620
ML, MR, MT, MB = 74, 30, 30, 62          # margins: room for axis labels
PW, PH = VW - ML - MR, VH - MT - MB
RMIN, RMAX = 3.0, 14.5                   # dot radius, linear in log10(world market)

NIC_W, NIC_H = 480, 200                  # each of the two nickel sparklines
NIC_ML, NIC_MR, NIC_MT, NIC_MB = 8, 8, 14, 22

# ── sectors ─────────────────────────────────────────────────────────────────────
# Six groups over the HS chapters, in rising order of how much know-how the chapter
# typically embodies. The fills rise with it — which matters mechanically as well as
# narratively: the plot's glow layers composite with mix-blend-mode: screen, so a fill's
# brightness decides how hard it blooms. "Food, farming and fishing" is 102 of the 400
# and "Minerals, metals and fuels" 83, so those two must stay matte or a quarter of the
# plot washes the rest out. Machinery is 29 dots and can be electric.
SECTORS: list[tuple[str, set[str], str]] = [
    ("Food, farming and fishing", {f"{c:02d}" for c in range(1, 25)}, "#1B3B22"),
    ("Minerals, metals and fuels",
     {f"{c:02d}" for c in list(range(25, 28)) + list(range(72, 84))}, "#402A10"),
    ("Clothing, textiles, footwear", {f"{c:02d}" for c in range(50, 68)}, "#4A1A40"),
    ("Wood, paper and everything else", set(), "#2A3040"),          # the remainder
    ("Chemicals, plastics, rubber", {f"{c:02d}" for c in range(28, 41)}, "#0F6E80"),
    ("Machines, electronics, vehicles",
     {"84", "85", "86", "87", "88", "89", "90", "91"}, "#41F0FF"),
]
OTHER = "Wood, paper and everything else"

# world market bands, in kUSD (BACI values are thousands of US dollars)
WORLD_BANDS = [
    (1_000_000, "#20242E", "under $1bn a year"),
    (10_000_000, "#4A3312", "$1bn – $10bn"),          # 180 of 400: must stay matte
    (50_000_000, "#9A5F14", "$10bn – $50bn"),
    (200_000_000, "#E08B2A", "$50bn – $200bn"),
    (float("inf"), "#FFD37A", "over $200bn a year"),
]

# the four piles, split at each axis's upper quartile
PILE = {
    "neither": ("#22262F", "in neither quarter"),
    "close": ("#7E3813", "only in the closest quarter"),
    "hard": ("#155163", "only in the hardest-to-make quarter"),
    "both": ("#DFFCFF", "in both — close AND hard to make"),
}

# ── anchors ─────────────────────────────────────────────────────────────────────
# Six products drawn on the plot itself, so a reader reads the axes against things they
# recognise instead of against an index. Each is CHOSEN BY RULE (below), and each short
# label is checked word-by-word against that product's own HS description before it is
# written out, so a compression cannot quietly become an invention.
ANCHOR_LABEL = {
    "0714": "Cassava and other roots",
    "1801": "Cocoa beans",
    "6109": "Cotton T-shirts",
    "8542": "Integrated circuits",
    "2709": "Crude petroleum",
    "4007": "Rubber thread and cord",
}
STOP = {"and", "or", "of", "the", "a", "other", "no"}


def sector_of(hs2: str) -> tuple[str, str]:
    for name, chapters, colour in SECTORS:
        if hs2 in chapters:
            return name, colour
    for name, _, colour in SECTORS:
        if name == OTHER:
            return name, colour
    raise AssertionError


def world_fill(v: float) -> tuple[str, str]:
    for cut, colour, text in WORLD_BANDS:
        if v < cut:
            return colour, text
    raise AssertionError


def money_k(v: float) -> str:
    """A BACI value in thousands of USD, as a string a reader can read aloud."""
    d = v * 1_000.0
    if d >= 1e12:
        return f"${d / 1e12:.2f}tn"
    if d >= 1e9:
        return f"${d / 1e9:.1f}bn"
    if d >= 1e6:
        return f"${d / 1e6:.0f}m"
    return f"${d / 1e3:.0f}k"


def clip(s: str, n: int) -> str:
    """Trim to n characters on a word boundary.

    Not a plain slice: several HS descriptions carry a code in them ("heading no. 8469",
    "of heading no. 7003, 7004"), and cutting one mid-digit publishes a number — 846 —
    that traces to no record and fails A5 for a reason nobody would find.
    """
    if len(s) <= n:
        return s
    cut = s[:n]
    if " " in cut:
        cut = cut[:cut.rindex(" ")]
    return cut.rstrip(" ,;:-—") + "…"


def label_of(hs4: str, names: dict, text: dict, dup: dict) -> str:
    """The HS4 heading, with its first sub-line appended when the heading is vague.

    names.json trims each heading to its first clause, which leaves 119 of them shared
    between several products — "Oils", "Metals", "Fruit, edible". Where that happens, or
    where the heading is very short, the first HS6 description supplies the distinguishing
    half. Nothing is invented: both halves come out of the products table.
    """
    head = names.get(hs4, hs4)
    first = text.get(hs4, "").split(" | ")[0]
    tail = first.split(":", 1)[1].strip() if ":" in first else ""
    if (len(head) < 18 or dup.get(head, 0) > 1) and tail:
        return clip(f"{head} — {tail[0].lower()}{tail[1:]}", 68)
    return clip(head, 68)


def check_anchor(short: str, description: str) -> None:
    """Every content word of an anchor label must appear in the product's own text."""
    hay = description.lower()
    for w in re.findall(r"[a-z]+", short.lower()):
        if w in STOP or len(w) < 3:
            continue
        if w not in hay:
            raise SystemExit(f"[plain] anchor label {short!r} invents the word {w!r}; "
                             f"description is {description[:120]!r}")


def pearson(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sx = math.sqrt(sum((v - mx) ** 2 for v in xs) / n)
    sy = math.sqrt(sum((v - my) ** 2 for v in ys) / n)
    return sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / (n * sx * sy)


def quartile(sorted_vals: list[float]) -> float:
    return sorted_vals[int(0.75 * len(sorted_vals))]


def spark(series: list[tuple[float, float]], w: int, h: int,
          zero_base: bool = True) -> dict:
    """A tiny line, laid out at build time. Returns points, and the extremes it used."""
    xs = [p[0] for p in series]
    ys = [p[1] for p in series]
    x0, x1 = min(xs), max(xs)
    y0 = 0.0 if zero_base else min(ys)
    y1 = max(ys)
    iw = w - NIC_ML - NIC_MR
    ih = h - NIC_MT - NIC_MB
    pts = []
    for x, y in series:
        px = NIC_ML + (x - x0) / (x1 - x0) * iw
        py = NIC_MT + ih - (y - y0) / (y1 - y0) * ih
        pts.append(f"{px:.1f},{py:.1f}")
    return {
        "line": " ".join(pts),
        "area": f"{NIC_ML:.1f},{NIC_MT + ih:.1f} " + " ".join(pts)
                + f" {NIC_ML + iw:.1f},{NIC_MT + ih:.1f}",
        "x0": int(x0), "x1": int(x1),
        "baseY": round(NIC_MT + ih, 1),
    }


BENCH_SOURCE = ("Growth Lab, Harvard University — Growth Projections and Complexity Rankings, "
                "doi:10.7910/DVN/XTAQMC, column eci_rank_hs92")
BENCH_NOTE = ("The replication succeeds and that is not the reassuring news it sounds like. Matching "
              "the published ranking closely says the arithmetic is right; it says nothing about "
              "whether the ranking means anything where Indonesia sits. Mealy, Farmer and Teytelboym "
              "proved ECI is a spectral clustering — built to separate the ends of a distribution, "
              "not to order the middle — and the density figure is what that costs here: ten places "
              "of rank are worth about a tenth of an index point.")
BENCH_SRC_NOTE = ("Growth Lab, Harvard University — published HS92-based ECI and rank for every "
                  "country and year, the same product classification this case uses, which is what "
                  "makes the replication like-for-like. Hidalgo & Hausmann (2009) for the index, "
                  "Mealy, Farmer & Teytelboym (2019) for what it is equivalent to.")


def write_benchmark(A: dict) -> None:
    """The plain page's replication record, read from article.json so it cannot drift
    from the technical article. It used to be written by hand and carried an older
    comparison (one correlation and a 2.4-place gap) that no longer matched the page."""
    rec = {
        "spearman_min": A["gateB1"]["min"],
        "spearman_max": A["gateB1"]["max"],
        "spearman_years": len(A["gateB1"]["rows"]),
        "atlas_mean_gap": A["atlas"]["meanGapOnSameSample"],
        "atlas_years_lower": A["atlas"]["yearsWorseThanAtlas"],
        "rank_now": A["rank"]["now"],
        "rank_n_now": A["rank"]["nNow"],
        "rank_decade_ago": A["rank"]["decadeAgo"],
        "rank_decade_change": A["rank"]["decadeChange"],
        "mean_abs_yoy": A["rank"]["meanAbsYoY"],
        "max_abs_yoy": A["rank"]["maxAbsYoY"],
        "eci_per_ten_places": A["density"]["eciTenPlaces"],
        "atlas_source": BENCH_SOURCE,
        "_note": BENCH_NOTE,
        "_source": BENCH_SRC_NOTE,
    }
    BENCH.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")


def main() -> int:
    adj = json.loads((PUB / "adjacency.json").read_text())
    names = json.loads((PUB / "names.json").read_text())
    text = json.loads((PUB / "search_text.json").read_text())
    space = json.loads((PUB / "product_space.json").read_text())
    states = json.loads((PUB / "space_states.json").read_text())
    treemap = json.loads((PUB / "treemap.json").read_text())
    A = json.loads((SRC / "article.json").read_text())
    G = json.loads((PUB / "gates_partners.json").read_text())

    dup: dict[str, int] = {}
    for v in names.values():
        dup[v] = dup.get(v, 0) + 1

    latest = str(A["vintage"])
    chapters = {d["hs2"]: d for d in treemap[latest]}
    chap_total = sum(d["v"] for d in treemap[latest])

    # ── axis extents and the quartile cuts ──────────────────────────────────────
    dens = sorted(r["density"] for r in adj)
    pcis = sorted(r["pci"] for r in adj)
    worlds = [r["world"] for r in adj]
    d0, d1 = dens[0], dens[-1]
    p0, p1 = pcis[0], pcis[-1]
    dq, pq = quartile(dens), quartile(pcis)
    lw0, lw1 = math.log10(max(1, min(worlds))), math.log10(max(worlds))

    def X(v: float) -> float:
        return ML + (v - d0) / (d1 - d0) * PW

    def Y(v: float) -> float:
        return MT + PH - (v - p0) / (p1 - p0) * PH

    def R(v: float) -> float:
        f = (math.log10(max(1.0, v)) - lw0) / (lw1 - lw0)
        return RMIN + f * (RMAX - RMIN)

    # ── rank each candidate on both axes ────────────────────────────────────────
    by_dens = sorted(adj, key=lambda r: -r["density"])
    by_pci = sorted(adj, key=lambda r: -r["pci"])
    by_world = sorted(adj, key=lambda r: -r["world"])
    d_rank = {r["hs4"]: i + 1 for i, r in enumerate(by_dens)}
    p_rank = {r["hs4"]: i + 1 for i, r in enumerate(by_pci)}

    def pile_of(r: dict) -> str:
        close, hard = r["density"] >= dq, r["pci"] >= pq
        return "both" if close and hard else "close" if close else "hard" if hard else "neither"

    # ── one row per product; drawn largest-first so small dots stay clickable ───
    rows = []
    counts = {k: 0 for k in PILE}
    sect_n: dict[str, int] = {}
    for r in sorted(adj, key=lambda r: -r["world"]):
        h = r["hs4"]
        sect, sfill = sector_of(h[:2])
        wfill, _ = world_fill(r["world"])
        pile = pile_of(r)
        counts[pile] += 1
        sect_n[sect] = sect_n.get(sect, 0) + 1
        ch = chapters.get(h[:2], {"name": f"HS {h[:2]}", "v": 0})
        rows.append([
            h,                                   # 0 id
            label_of(h, names, text, dup),        # 1 label
            round(X(r["density"]), 1),            # 2 x
            round(Y(r["pci"]), 1),                # 3 y
            round(R(r["world"]), 1),              # 4 r
            sfill,                                # 5 fill, view 0
            wfill,                                # 6 fill, view 1
            PILE[pile][0],                        # 7 fill, view 2
            d_rank[h],                            # 8 rank on "already close"
            p_rank[h],                            # 9 rank on "hard to make"
            money_k(r["world"]),                  # 10 world market, formatted
            pile,                                 # 11 which pile
            sect,                                 # 12 sector
            ch["name"],                           # 13 its HS chapter
            money_k(ch["v"]),                     # 14 what Indonesia sells in that chapter
        ])

    # ── the anchors, each picked by a rule and then checked ─────────────────────
    def first_usable(ordered: list[dict]) -> dict:
        for r in ordered:
            if r["hs4"] in ANCHOR_LABEL:
                return r
        raise SystemExit("[plain] no anchor candidate in the ordering")

    both = [r for r in by_dens if pile_of(r) == "both"]
    anchor_rules = [
        ("closest of the 400", by_dens),
        ("least hard to make", list(reversed(by_pci))),
        ("largest world market", by_world),
        ("largest market among the ten hardest to make",
         sorted(by_pci[:10], key=lambda r: -r["world"])),
        ("in both upper quarters", sorted(both, key=lambda r: -r["world"])),
        ("fourth closest of the 400", by_dens),
    ]
    anchors, seen = [], set()
    for why, ordered in anchor_rules:
        r = first_usable([x for x in ordered if x["hs4"] not in seen])
        seen.add(r["hs4"])
        short = ANCHOR_LABEL[r["hs4"]]
        check_anchor(short, text.get(r["hs4"], names.get(r["hs4"], "")))
        x, y = X(r["density"]), Y(r["pci"])
        # a label on the right half of the plot must hang to the left of its dot
        right = x > ML + PW * 0.62
        anchors.append({
            "id": r["hs4"], "t": short, "why": why,
            "x": round(x, 1), "y": round(y, 1),
            "lx": round(x + (-1 if right else 1) * (R(r["world"]) + 7), 1),
            "ly": round(y + (14 if y < MT + 40 else -9), 1),
            "align": "end" if right else "start",
        })

    # ── how many products Indonesia sells competitively, over time ──────────────
    sold = {int(y): len(v) for y, v in states.items()}
    peak_year = max(sold, key=lambda y: sold[y])
    n_sold = sold[int(latest)]
    n_first = sold[A["firstYear"]]
    n_not_sold = len(space["nodes"]) - n_sold

    # ── the finding, as numbers, formatted once ─────────────────────────────────
    corr = pearson([r["density"] for r in adj], [r["pci"] for r in adj])
    both_world = sum(r["world"] for r in both)
    total_exp = A["context"]["totalExp"]
    nickel, inputs, gap = A["nickel"], A["inputs"], A["gap"]
    ore = A["nickel"]["series"]

    # the first year ore shipments fell below a hundredth of their base-window level
    ore_series = {int(y): v for y, v in json.loads((PUB / "nickel.json").read_text())["ore"].items()}
    base_ore = nickel["oreBase"]
    ore_stop = min((y for y in sorted(ore_series)
                    if y >= nickel["base"][0] and ore_series[y] < base_ore / 100.0),
                   default=None)

    # A true minus sign, not a hyphen, on the two figures the prose prints as negative.
    # ops/article's token regex accepts either, so this costs nothing and stops the page
    # printing "-0.699" three words after it has printed "−1".
    def signed(v: float, dp: int) -> str:
        return f"{v:.{dp}f}".replace("-", "−")

    facts = {
        # the plot's own finding
        "corrFmt": signed(corr, 3),
        # the horizontal axis is truncated at the 400th product, so the page has to be
        # able to say how much of a spread it is actually showing.
        "densRatioFmt": f"{d1 / d0:.1f}",
        "nBoth": counts["both"],
        "nClose": counts["close"],
        "nHard": counts["hard"],
        "nNeither": counts["neither"],
        "bothWorldFmt": money_k(both_world),
        "bothShareFmt": f"{100.0 * both_world / total_exp:.1f}",
        "closestFive": [label_of(r["hs4"], names, text, dup) for r in by_dens[:5]],
        # where Indonesia stands
        "rankNow": A["rank"]["now"], "rankN": A["rank"]["nNow"],
        "rankDecadeAgo": A["rank"]["decadeAgo"], "rankNThen": A["rank"]["nThen"],
        "rankMoveSdFmt": f"{100.0 * A['density']['decadeMoveInSd']:.1f}",
        "rankBandN": A["density"]["within005"],
        "rankNoiseFmt": f"{A['rank']['meanAbsYoY']:.1f}",
        "atlasGapFmt": f"{A['atlas']['meanGapOnSameSample']:.1f}",
        "atlasYears": A["atlas"]["yearsWorseThanAtlas"],
        "agreeLoFmt": f"{A['gateB1']['min']:.2f}",
        "agreeHiFmt": f"{A['gateB1']['max']:.2f}",
        # what it already sells
        "nSold": n_sold, "nSoldFirst": n_first,
        "nSoldPeak": sold[peak_year], "peakYear": peak_year,
        "nNotSold": n_not_sold, "nCandidates": len(adj),
        "totalExpFmt": money_k(total_exp),
        "expFirstFmt": money_k(sum(d["v"] for d in treemap[str(A["firstYear"])])),
        # the nickel gambit
        "valueFmt": f"{nickel['value']:.1f}",
        "tonnesFmt": f"{nickel['tonnes']:.1f}",
        "priceFallFmt": f"{100.0 * (1.0 - nickel['unitValue']):.0f}",
        "uvBaseFmt": f"{nickel['uvBase']:,.0f}",
        "uvPeakFmt": f"{nickel['uvPeak']:,.0f}",
        "oreStopYear": ore_stop,
        "gainFmt": money_k(nickel["gain"]),
        "oreGivenUpFmt": money_k(nickel["oreForegone"]),
        "inputBillFmt": money_k(inputs["added"]),
        "inputShareFmt": f"{100.0 * inputs['shareOfGain']:.1f}",
        "baseWindow": f"{nickel['base'][0]}–{nickel['base'][-1]}",
        "peakWindow": f"{nickel['peak'][0]}–{nickel['peak'][-1]}",
        # the gates, pass and fail
        "capGrowthFmt": f"{100.0 * inputs['capGrowth']:.1f}",
        "totalGrowthFmt": f"{100.0 * inputs['totalGrowth']:.1f}",
        "chromeGrowthFmt": f"{100.0 * next(r['growth'] for r in inputs['rows'] if r['code'] == '2610'):,.0f}",
        "coalGrowthFmt": f"{100.0 * next(r['growth'] for r in inputs['rows'] if r['code'] == '2701'):,.0f}",
        "scrapFallFmt": f"{abs(100.0 * next(r['growth'] for r in inputs['rows'] if r['code'] == '7204')):.0f}",
        "exportGapFmt": f"{100.0 * gap['deviation']:.1f}",
        "exportTolFmt": f"{100.0 * gap['tolerance']:.0f}",
        "importGapFmt": signed(100.0 * gap["importDeviation"], 2),
        "importTolFmt": f"{100.0 * gap['importTolerance']:.0f}",
        "gapYear": gap["year"],
        # peers, over the same decade
        "peers": [{"iso3": p["iso3"], "gain": p["gain"], "to": p["to"]}
                  for p in A["peerLadder"]],
        "vintage": A["vintage"], "firstYear": A["firstYear"], "nYears": A["nYears"],
    }
    facts["gates"] = [
        {"name": "Do the export totals match Indonesia's own published figure?",
         "pass": bool(gap["pass"]),
         "said": f"{facts['exportGapFmt']}% above, against a {facts['exportTolFmt']}% tolerance"},
        {"name": "Do the import totals match?",
         "pass": bool(gap["importPass"]),
         "said": f"{facts['importGapFmt']}% off, against a {facts['importTolFmt']}% tolerance"},
        {"name": "Did building the smelters show up as machinery imports?",
         "pass": bool(G["G-B7"]["pass"]),
         "said": f"machinery up {facts['capGrowthFmt']}% while all imports rose "
                 f"{facts['totalGrowthFmt']}% — invisible"},
    ]

    # ── legends, read out of the same tables the fills came from ────────────────
    views = [
        {"key": "What kind of thing it is",
         "legend": [{"c": c, "t": f"{n} · {sect_n.get(n, 0)}"}
                    for n, _, c in SECTORS]},
        {"key": "How big the world market is",
         "legend": [{"c": c, "t": t} for _, c, t in WORLD_BANDS]},
        {"key": "Close, hard, or both",
         "legend": [{"c": PILE[k][0], "t": f"{PILE[k][1]} · {counts[k]}"}
                    for k in ("neither", "close", "hard", "both")]},
    ]

    # ── the two nickel sparklines ──────────────────────────────────────────────
    proc = [(float(p["year"]), float(p["v"])) for p in ore]
    orep = [(float(y), float(v)) for y, v in sorted(ore_series.items())]
    price = [(float(p["year"]), float(p["uv"])) for p in ore]
    nic = {
        "processed": spark(proc, NIC_W, NIC_H),
        "ore": spark([(y, v) for y, v in orep], NIC_W, NIC_H),
        "price": spark(price, NIC_W, NIC_H),
        "w": NIC_W, "h": NIC_H,
        "procTopFmt": money_k(max(v for _, v in proc)),
        "oreTopFmt": money_k(max(v for _, v in orep)),
        "priceTopFmt": f"{max(v for _, v in price):,.0f}",
    }
    # the ore line is drawn on the PROCESSED scale, so the collapse is legible against
    # the thing that replaced it rather than being restretched to fill its own panel.
    top = max(v for _, v in proc)
    ih = NIC_H - NIC_MT - NIC_MB
    iw = NIC_W - NIC_ML - NIC_MR
    y0, y1 = orep[0][0], orep[-1][0]
    nic["ore"]["line"] = " ".join(
        f"{NIC_ML + (y - y0) / (y1 - y0) * iw:.1f},{NIC_MT + ih - v / top * ih:.1f}"
        for y, v in orep)

    def band_x(years: list[int]) -> dict:
        a = NIC_ML + (years[0] - y0) / (y1 - y0) * iw
        b = NIC_ML + (years[-1] - y0) / (y1 - y0) * iw
        return {"x": round(a, 1), "w": round(max(3.0, b - a), 1)}

    # the two comparison windows the case pre-registered, so both panels can shade them
    nic["baseBand"] = band_x(nickel["base"])
    nic["peakBand"] = band_x(nickel["peak"])
    nic["top"] = round(NIC_MT, 1)
    nic["innerH"] = round(ih, 1)

    quart = {
        "x": round(X(dq), 1), "y": round(MT, 1),
        "w": round(ML + PW - X(dq), 1), "h": round(Y(pq) - MT, 1),
    }
    # Tick labels are words, not values. The two indices behind the axes are
    # standardised scores whose numbers mean nothing to a reader, and printing them would
    # put figures on the page that carry no information — the dashed box marks where each
    # upper quarter begins, which is the only cut the page actually reasons about.
    axis = {
        "xlab": "How many similar things Indonesia already makes  →",
        "ylab": "How hard the product is to make  →",
        "xticks": [{"x": round(X(d0), 1), "t": "fewest", "align": "start"},
                   {"x": round(X(d1), 1), "t": "most", "align": "end"}],
        "yticks": [{"y": round(Y(p0), 1), "t": "least"},
                   {"y": round(Y(p1), 1), "t": "hardest"}],
    }
    picks = {
        "both": [r["hs4"] for r in sorted(both, key=lambda r: -r["world"])],
        "closest": [r["hs4"] for r in by_dens[:10]],
        "biggest": [r["hs4"] for r in by_world[:10]],
        "hardest": [r["hs4"] for r in by_pci[:10]],
    }

    out = {
        "view": {"vw": VW, "vh": VH, "ml": ML, "mt": MT, "pw": PW, "ph": PH},
        "axis": axis, "quart": quart, "views": views, "anchors": anchors,
        "products": rows, "picks": picks, "nickel": nic, "facts": facts,
        "soldByYear": sold,
        # opens on the better of the two products that are in both upper quarters:
        # the card is populated from the start, and the opening example is the finding.
        "openId": picks["both"][0],
        "payloadUrl": "data/plain-products.json",
    }
    OUT.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False) + "\n")
    write_benchmark(A)
    PAYLOAD.write_text(json.dumps(
        {r[0]: text.get(r[0], names.get(r[0], ""))[:340] for r in rows},
        separators=(",", ":"), ensure_ascii=False) + "\n")

    print(f"[plain] {len(rows)} candidate products, {n_not_sold} not sold competitively")
    print(f"[plain] closeness vs difficulty correlate at {facts['corrFmt']}")
    print(f"[plain] upper quarters: {counts['close']} close, {counts['hard']} hard, "
          f"{counts['both']} both, {counts['neither']} neither")
    for a in anchors:
        print(f"[plain]   anchor {a['t']:24} ({a['why']})")
    print(f"[plain] {OUT.relative_to(CASE)}  {OUT.stat().st_size / 1024:.0f} KB  (inlined)")
    print(f"[plain] {PAYLOAD.relative_to(CASE)}  {PAYLOAD.stat().st_size / 1024:.0f} KB  (lazy)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
