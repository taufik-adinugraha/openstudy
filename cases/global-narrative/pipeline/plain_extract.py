#!/usr/bin/env python3
"""One small record for the plain-language page, and one lazy payload beside it.

WHY THIS PAGE IS ABOUT SHARES AND NOT ABOUT COUNTS
--------------------------------------------------
The case's published headline is a negative result.  Gate G-D1 measured the size of
the news archive these curves are drawn from and it collapses: 627,593 monitored
articles a day in 2017 against 142,709 in 2026, a drift of 4.4x.  Raw counts on top
of that are worse than useless — they tell a confident and false story.  The raw
Indonesia count and the normalised share of the same archive rank together at 0.0836,
which is to say not at all.  Counted raw, the world's interest in Indonesia fell 71%.
Measured as a share of what was monitored, it rose 29%.  Same archive, same days.

That invalidates LEVELS.  It does not invalidate SHARES, and this script checks that
claim rather than asserting it, because a per-month per-country normalisation could
still be dragged around by which outlets survived in each country:

  * `median_share_by_year` — the median foreign country's share of its own news given
    to Indonesia, year by year.  0.2296 in 2017, 0.2256 in 2026, while the archive
    behind it lost three quarters of its volume.  Ranked against archive size across
    all 116 months it comes out at 0.044: no relationship.
  * `rho_rank_early_late` — rank the 169 named countries on the first three years, rank
    them again on the last three, and compare: 0.8608.  Two archives that differ by a
    factor of four put the same countries in nearly the same order.

Both are computed here, printed here, and emitted so the page can show its work.
Indonesia's own share is the one exception and is emitted separately: it moves against
archive size at -0.6521, because per-country normalisation removes the *global* archive
effect and not a change in which Indonesian outlets were monitored.  A country
reporting on itself is not attention from the world anyway, so it is off the chart.

WHAT THE PAGE DRAWS, AND THE ONE VIEW THAT DOES NOT EXIST
---------------------------------------------------------
There is no world map on this page and there cannot be one.  Nothing in this case
carries country geometry: `sources.json` has 170 country series with no code, centroid
or outline, and `map.json` — the only geographic file — is a 0.25 degree point grid of
places mentioned INSIDE Indonesia.  A world choropleth would have meant importing
outlines from outside the case and calling them part of the finding.  So the 168
identified foreign countries are drawn as a ranked field of bars, which is what the
data is.

And 168 rather than 169 because of a bug found on the way: ONE of the 170 series in
sources.json has an EMPTY NAME.  It is real data — 116 months, mean 0.1536%, eight
months at zero — that the API labelled with a blank string.  An unnamed bar cannot be
searched for, hovered usefully or explained, and Astro serialises `data-id=""` as a
bare attribute, so it was also the one shape on the figure whose script hooks silently
did not bind.  It is dropped, counted, and named as dropped on the page; every figure
here is then computed on the same set of identified countries.

`map.json` was then checked as a view in its own right and abandoned.  Its top 25 cells
by mention count include six that are not what they are labelled — a news agency, the
national ideology, a police chief's surname, and three provinces placed in the wrong
province — carrying 581,062 mentions between them.  The audit list is a literal
constant below and is meant to be checked and extended.  A map coloured by mention
count would have put its second-brightest cell on a mislocated Bali.

Three views, all on the same 168 bars:

    v0  each country's mean share of its OWN news given to Indonesia
    v1  where that has moved in nine years, masked where the feed goes blank
    v2  months in which that country's monitored press mentioned Indonesia not once

v2 is the caveat made visible rather than written down.  East Timor — a land border —
is blank in 112 of 116 months, which is a fact about who GDELT monitors and not about
Timorese interest, and a reader can see that before believing v0's ranking.

WHAT IS COMPUTED HERE AND NOT IN THE TEMPLATE
---------------------------------------------
Every band assignment, every percentage, every ratio, every rank, both robustness
statistics, the era theme mix, the day tables, the archive-drift series and the map
audit.  House rule A5 rejects arithmetic in a template; the template projects bars to
an SVG grid and does nothing else.

Two things are derived here for the first time in this case, because nothing upstream
had a reason to compute them:

  * per-country early/late means, blank-month counts and rank, and the two robustness
    statistics above.  The case publishes the country curves and never asks whether the
    ranking survives its own archive collapse.
  * the linkage from each extreme tone day to (a) a pre-registered anchor whose own tone
    extreme fell on that day, and (b) the theme query whose all-time peak fell on it.
    Neither is an assertion about what happened.  There is no headline or link anywhere
    in this case — `darkest[].articles`, `brightest[].articles` and `anchors[].articles`
    are empty lists and `article.json`'s `darkest[].title` is null in every row — so the
    page names the day and what the words were, and says the record does not carry the
    event.  Three of the ten darkest days carry a label because the pipeline registered
    that event in advance and its own tone extreme landed there.  The darkest day of the
    ten years, 2018-05-13, carries no label anywhere.

WHAT IS DELIBERATELY LEFT OUT
-----------------------------
  * `map.json` (369 KB) — see the audit above.
  * `events.json`'s 8,051,627-row monthly aggregates, root-code mix and actor table.
    They are about who acts on whom, which is a different question from who is looking.
  * `tone.json`'s `foreign_tone` and `domestic_tone`: 3,529 nulls each.  They are the
    empty half of gate G-D4, whose PASS condition is that `api_foreign_share_mean` be
    computable, and it is absent from stats.json.  The foreign/domestic split the page
    does use comes from `attribution.json`, which builds it from publisher origin
    instead, and that route is stated on the page along with its own weakness.
  * `themes.json`'s `share_mean` for `coal`.  Coal has 13 of 116 months and its mean is
    a 2017 figure; `era_rank` already excludes it from every era and the page says why
    rather than printing a number that looks comparable and is not.
  * per-country monthly series — 169 x 116 values go to public/ for lazy fetch, because
    the field, the ranking, the search and every printed figure work without them.

    python3 cases/global-narrative/pipeline/plain_extract.py
"""

from __future__ import annotations

import json
import math
import pathlib
import statistics as st

CASE = pathlib.Path(__file__).resolve().parent.parent
PUB = CASE / "web/public/data"
SRC = CASE / "web/src/data"
DATA = CASE / "data"
OUT = SRC / "plain.json"
SERIES_OUT = PUB / "plain-countries.json"

# Indonesia's own press reporting on Indonesia is not attention from the world.  It is
# named on the page as a reference figure and kept out of the ranked field.
SELF = "Indonesia"

# ── band edges, emitted so the legend the page renders is itself traceable ──────
# v0: mean share of a country's own news, in percent.  152 of the 168 foreign countries
# sit below 1%, so the two lowest bands must be the matte ones — the page screen-blends a bloom
# layer over these fills and a bright mass would wash the whole field out.
V0_EDGES = [0.2, 0.5, 1.0, 2.0, 4.0]
# v1: change in percentage points, last three years against first three.  Masked
# entirely where a country has any blank month, because a three-year mean over a feed
# that can drop to zero is partly a measure of feed outages.
V1_EDGES = [-0.3, -0.1, 0.1, 0.3]
# v2: months out of 116 with no Indonesia mention at all.
V2_EDGES = [0, 11, 34, 71]
# Every bar below this share is drawn at the same minimum length.
BAR_FLOOR = 0.5

# Long names, shortened for a 92-unit label column.  Explicit rather than truncated so
# nothing reads as a different country.
SHORT = {
    "Democratic Republic of the Congo": "DR Congo",
    "Central African Republic": "Central African Rep.",
    "United Arab Emirates": "UAE",
    "Bosnia-Herzegovina": "Bosnia-Herz.",
    "Dominican Republic": "Dominican Rep.",
    "Slovak Republic": "Slovakia",
}

# ── map.json audit ─────────────────────────────────────────────────────────────
# Hand-checked against the coordinates map.json itself carries.  Every entry here is
# either not a place at all or is placed in a province it is not in.  The list is a
# literal constant so it can be audited and extended; the page prints the count and the
# mention total it accounts for, never a claim about the rest of the grid.
MAP_BAD = {
    "Bali, Jawa Timur, Indonesia":
        "the island of Bali, placed in East Java at 112.25 E — Bali is 115 E",
    "Antara, Aceh, Indonesia":
        "ANTARA is the national news agency, not a town in Aceh",
    "Pancasila, Riau, Indonesia":
        "Pancasila is the national ideology",
    "Riau, Indonesia (general), Indonesia":
        "the province of Riau, placed in the Java Sea at 1.75 S, 106 E",
    "Lampung, Kalimantan Tengah, Indonesia":
        "Lampung is in Sumatra, not Central Kalimantan",
    "Sigit, Jawa Timur, Indonesia":
        "Sigit is a personal name, not a town in East Java",
}
MAP_TOP_N = 25


def r(x, n=4):
    return None if x is None else round(float(x), n)


def spearman(a: list[float], b: list[float]) -> float | None:
    """Rank correlation, ties averaged.  Used twice, on 116 months and on 170 ranks."""
    n = len(a)
    if n < 3 or len(b) != n:
        return None

    def ranks(v):
        order = sorted(range(n), key=lambda i: v[i])
        out = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1.0
            for k in range(i, j + 1):
                out[order[k]] = avg
            i = j + 1
        return out

    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / n, sum(rb) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return None if den == 0 else num / den


def band(v: float, edges: list[float]) -> int:
    """0 = at or below the first edge, then one band per edge."""
    for i, e in enumerate(edges):
        if v <= e:
            return i
    return len(edges)


def main() -> int:
    stats = json.loads((DATA / "stats.json").read_text())
    src = json.loads((PUB / "sources.json").read_text())
    tone = json.loads((PUB / "tone.json").read_text())
    themes = json.loads((PUB / "themes.json").read_text())
    pulse = json.loads((PUB / "pulse.json").read_text())
    mapj = json.loads((PUB / "map.json").read_text())
    art = json.loads((SRC / "article.json").read_text())
    attr = json.loads((SRC / "attribution.json").read_text())

    months = src["months"]
    nm = len(months)
    # One of the 170 publishing-country series in sources.json has an EMPTY NAME. It is
    # a real series — 116 months, a mean of 0.1536% — that the API labelled with a blank
    # string, so it cannot be searched for, labelled on a figure, or explained to a
    # reader. Drawing it as an unnamed bar would be worse than dropping it, so it is
    # dropped and counted, and the page says it was dropped. Everything else on the page
    # is then computed on the same set of identified countries.
    named = [c for c in src["countries"] if str(c["name"]).strip()]
    n_unnamed = len(src["countries"]) - len(named)
    unnamed_mean = r(max((c["mean"] for c in src["countries"]
                          if not str(c["name"]).strip()), default=None), 4)
    gd1 = stats["gates"]["G-D1"]
    archive_by_year = {int(k): v for k, v in
                       gd1["monitored_articles_per_day_by_year"].items()}

    # ── the ranked field of publishing countries ───────────────────────────────
    E = L = 36                      # first three years, last three years
    self_row = None
    rows = []
    for c in named:
        v = c["values"]
        present = [x for x in v if x is not None]
        early = st.mean([x for x in v[:E] if x is not None])
        late = st.mean([x for x in v[-L:] if x is not None])
        blank = sum(1 for x in v if x == 0.0)
        rec = {
            "name": c["name"],
            "short": SHORT.get(c["name"], c["name"]),
            "mean": r(c["mean"], 4),
            "early": r(early, 3),
            "late": r(late, 3),
            "chg": r(late - early, 3),
            "blank": blank,
            "peak": r(max(present), 3),
            "peak_month": months[v.index(max(present))],
            "low": r(min(present), 3),
        }
        if c["name"] == SELF:
            self_row = rec
        else:
            rows.append(rec)
    rows.sort(key=lambda x: -x["mean"])
    for i, x in enumerate(rows):
        x["rank"] = i + 1

    med_foreign = st.median([x["mean"] for x in rows])
    bar_max = rows[0]["mean"]
    for x in rows:
        x["x_median"] = r(x["mean"] / med_foreign, 1)
        masked = x["blank"] > 0
        x["masked"] = masked
        # Bar length is the share itself on one linear scale for all 169, with a floor
        # so no country vanishes into a hairline.  Below the floor the differences are
        # inside the noise of how many outlets each country has monitored, which is
        # what view 2 is for; the floor is emitted so the legend can say so.
        x["w"] = r(max(x["mean"], BAR_FLOOR) / bar_max, 4)
        x["v"] = [
            band(x["mean"], V0_EDGES),
            -1 if masked else band(x["chg"], V1_EDGES),
            band(x["blank"], V2_EDGES),
        ]
        # tags for the page's quick filters, so the template never re-derives a
        # threshold and cannot disagree with the counts printed beside the buttons
        tags = []
        if x["mean"] >= V0_EDGES[3]:
            tags.append("top")
        if x["blank"] == 0:
            tags.append("solid")
        if x["blank"] * 2 > nm:
            tags.append("sparse")
        x["tags"] = " ".join(tags)

    # ── does the ranking survive the archive collapse? ─────────────────────────
    foreign = [c for c in named if c["name"] != SELF]
    med_by_month, arch_by_month = [], []
    for i in range(nm):
        vals = [c["values"][i] for c in foreign if c["values"][i] is not None]
        med_by_month.append(st.median(vals))
        arch_by_month.append(archive_by_year[int(months[i][:4])])
    med_by_year = []
    for y in sorted(archive_by_year):
        idx = [i for i in range(nm) if int(months[i][:4]) == y]
        med_by_year.append({
            "year": y,
            "monitored": int(archive_by_year[y]),
            "median_share": r(st.mean([med_by_month[i] for i in idx]), 4),
        })
    rho_med_vs_archive = spearman(med_by_month, arch_by_month)
    all_rows = rows + [self_row]
    rho_rank = spearman([x["early"] for x in all_rows], [x["late"] for x in all_rows])
    self_vals = [c for c in named if c["name"] == SELF][0]["values"]
    rho_self_vs_archive = spearman(self_vals, arch_by_month)

    # ── levels lie, shares survive: the same archive counted three ways ────────
    levels = [{
        "year": y["year"],
        "monitored": int(round(y["monitored"])),
        "idn": int(round(y["idn"])),
        "share": r(y["share"], 4),
        "tone": r(y["tone"], 4),
    } for y in art["crawl"]["by_year"]]
    lv0, lv1 = levels[0], levels[-1]
    # Indexed to the first year so all three series share one axis and a reader can see
    # two of them fall while the third rises.  Done here, not in the template.
    for y in levels:
        for k in ("monitored", "idn", "share"):
            y[k + "_idx"] = r(y[k] / lv0[k] * 100.0, 1)

    def pc_change(a, b):
        return r((b - a) / a * 100.0, 1)

    levels_say = {
        "first_year": lv0["year"],
        "last_year": lv1["year"],
        "monitored_first": lv0["monitored"],
        "monitored_last": lv1["monitored"],
        "monitored_change_pct": pc_change(lv0["monitored"], lv1["monitored"]),
        "idn_first": lv0["idn"],
        "idn_last": lv1["idn"],
        "idn_change_pct": pc_change(lv0["idn"], lv1["idn"]),
        "share_first": lv0["share"],
        "share_last": lv1["share"],
        "share_change_pct": pc_change(lv0["share"], lv1["share"]),
        "drift": gd1["crawl_size_drift_max_over_min"],
        "rho_raw_vs_share": gd1["spearman_raw_vs_normalized"],
    }

    # ── when does the world's press actually turn up? ──────────────────────────
    # attribution.py re-ran each pre-registered anchor on foreign publishers only and
    # on Indonesian publishers only, against the same trailing baseline.  Both ratios
    # are relative to that publisher group's OWN normal level, so neither is affected
    # by the size of the archive.
    events = []
    for a in attr["anchor_foreign"]:
        fo = r(a["foreign"]["ratio"], 3)
        pub = r(a["published_api_ratio"], 4)
        events.append({
            "day": a["day"],
            "label": a["label"],
            "foreign": fo,
            "all": r(a["all"]["ratio"], 3),
            "idn": r(a["indonesian"]["ratio"], 3),
            "published": pub,
            # the two layers point opposite ways: one says the coverage rose, the
            # other says it did not
            "flip": (fo >= 1.0) != (pub >= 1.0),
            "verdict": a["published_verdict"],
        })
    ev_max = max(e["foreign"] for e in events)
    for e in events:
        e["wf"] = r(e["foreign"] / ev_max, 4)
        e["wi"] = r(e["idn"] / ev_max, 4)
    events_say = {
        "n": len(events),
        "n_foreign_over_2x": sum(1 for e in events if e["foreign"] >= 2.0),
        "n_foreign_flat": sum(1 for e in events if e["foreign"] < 1.2),
        "n_idn_flat": sum(1 for e in events if e["idn"] < 1.2),
        "loudest": max(events, key=lambda e: e["foreign"])["label"],
        "loudest_foreign": ev_max,
        "loudest_idn": max(events, key=lambda e: e["foreign"])["idn"],
        "quietest": min(events, key=lambda e: e["foreign"])["label"],
        "quietest_foreign": min(e["foreign"] for e in events),
        "quietest_idn": min(events, key=lambda e: e["foreign"])["idn"],
        "quietest_published": min(events, key=lambda e: e["foreign"])["published"],
        "n_flip": sum(1 for e in events if e["flip"]),
        "max_bar": ev_max,
    }

    # ── the darkest and brightest days, with what the record does and does not say ──
    # A day gets a label only if the pipeline registered that event in advance and its
    # own tone extreme landed on this exact day.  Nothing here is inferred.
    anchor_on_day: dict[str, str] = {}
    for a in stats["gates"]["G-D2"]["anchors"]:
        td = a["signatures"].get("tone_drop") or {}
        if td.get("extreme_day"):
            anchor_on_day[td["extreme_day"]] = a["label"]
    # and the theme query whose all-time peak day is this day — what the words were,
    # which is not the same as what happened.
    # Where two theme queries both peak on one day, the one with the larger share of
    # that day's coverage wins — deterministic, and never a guess about the cause.
    theme_on_day: dict[str, tuple] = {}
    for key in themes["order"]:
        t = themes["themes"][key]
        for i, d in enumerate(t["top_days"]):
            cand = (t["label"], i + 1, r(d["share"] * 100, 1), d["share"])
            prev = theme_on_day.get(d["day"])
            if prev is None or cand[3] > prev[3]:
                theme_on_day[d["day"]] = cand

    def day_row(d):
        lab = anchor_on_day.get(d["day"])
        th = theme_on_day.get(d["day"])
        return {
            "day": d["day"],
            "tone": r(d["tone"], 4),
            "vol": r(d["vol"], 4),
            "anchor": lab,
            "theme": th[0] if th else None,
            "theme_rank": th[1] if th else None,
            "theme_share": th[2] if th else None,
            "month_day": int(d["day"][8:10]),
            "month": int(d["day"][5:7]),
        }

    darkest = [day_row(d) for d in tone["darkest"]]
    brightest = [day_row(d) for d in tone["brightest"]]
    tv = [x for x in tone["tone"] if x is not None]
    # 17 August is Indonesian Independence Day.  Flagged here rather than in the page so
    # the template holds no calendar knowledge and prints only what the record says.
    for b in brightest:
        b["indep"] = b["month"] == 8 and b["month_day"] == 17
    aug17 = sorted((b for b in brightest if b["indep"]), key=lambda b: b["day"])
    day_bar = max(max(abs(d["tone"]) for d in darkest),
                  max(d["tone"] for d in brightest))
    for d in darkest + brightest:
        d["w"] = r(abs(d["tone"]) / day_bar, 4)
    days_say = {
        "n_days": len(tv),
        "mean": r(tone["mean"], 4),
        "worst": darkest[0]["day"],
        "worst_tone": darkest[0]["tone"],
        "best": brightest[0]["day"],
        "best_tone": brightest[0]["tone"],
        "n_dark": len(darkest),
        "n_bright": len(brightest),
        "n_dark_labelled": sum(1 for d in darkest if d["anchor"]),
        "n_dark_worded": sum(1 for d in darkest if d["theme"] and not d["anchor"]),
        "n_dark_silent": sum(1 for d in darkest if not d["anchor"] and not d["theme"]),
        "n_aug17": len(aug17),
        "aug17_day": 17,
        "aug17_years": [int(b["day"][:4]) for b in aug17],
        "worst_theme": darkest[0]["theme"],
        "worst_theme_share": darkest[0]["theme_share"],
        "span": r(brightest[0]["tone"] - darkest[0]["tone"], 3),
        "bar_max": r(day_bar, 4),
        "n_negative": sum(1 for x in tv if x < 0),
        "n_articles_on_record": sum(len(d.get("articles") or [])
                                    for d in tone["darkest"] + tone["brightest"]),
        "yearly": [{"year": int(y), "tone": r(v, 4)}
                   for y, v in sorted(tone["yearly_tone"].items())],
    }

    # ── the theme mix, era by era ──────────────────────────────────────────────
    label_of = {k: themes["themes"][k]["label"] for k in themes["themes"]}
    era_meta = {e["label"]: e for e in pulse["eras"]}
    eras = []
    for e in themes["era_rank"]:
        m = era_meta.get(e["era"], {})
        y0, y1 = m.get("start", "")[:4], m.get("end", "")[:4]
        eras.append({
            "label": e["era"],
            "start": m.get("start"),
            "end": m.get("end"),
            "years": y0 if y0 == y1 else f"{y0}–{y1}",
            "tone": r(m.get("tone_mean"), 4),
            "themes": [{"key": t["key"], "label": label_of.get(t["key"], t["key"]),
                        "pct": r(t["share"] * 100, 2)} for t in e["themes"]],
            "excluded": [label_of.get(k, k) for k in e["excluded"]],
        })
    era_max = max(t["pct"] for e in eras for t in e["themes"])
    for e in eras:
        for t in e["themes"]:
            t["w"] = r(t["pct"] / era_max, 4)
    theme_health = [{
        "key": k,
        "label": themes["themes"][k]["label"],
        "months": sum(1 for x in themes["themes"][k]["share"] if x is not None),
    } for k in themes["order"]]
    theme_health.sort(key=lambda t: t["months"])
    gappy = [t for t in theme_health if t["months"] < nm]
    themes_say = {
        "n_themes": len(theme_health),
        "n_months": nm,
        "n_gappy": len(gappy),
        "worst_key": gappy[0]["label"] if gappy else None,
        "worst_months": gappy[0]["months"] if gappy else None,
        "max_bar": era_max,
    }

    # ── the map that is not on this page ───────────────────────────────────────
    top = sorted(mapj["all"], key=lambda c: -c[2])[:MAP_TOP_N]
    bad = [c for c in top if c[5] in MAP_BAD]
    map_say = {
        "n_cells": len(mapj["all"]),
        "top_n": MAP_TOP_N,
        "n_bad": len(bad),
        "bad_mentions": sum(c[2] for c in bad),
        "top_mentions": sum(c[2] for c in top),
        "biggest": top[0][5].split(",")[0],
        "biggest_n": top[0][2],
        "second": bad[0][5].split(",")[0] if bad else None,
        "second_n": bad[0][2] if bad else None,
        "centroid_only": mapj["country_level_only"],
        "located": mapj["located"],
        "outside_pct": r(attr["geocoding"]["outside_share"] * 100, 1),
        "centroid_pct": r(attr["geocoding"]["centroid_share"] * 100, 1),
        "examples": [{"label": c[5].rsplit(", Indonesia", 1)[0],
                      "n": c[2], "why": MAP_BAD[c[5]]}
                     for c in sorted(bad, key=lambda c: -c[2])],
    }

    # ── who publishes it: the split gate G-D4 could not make ───────────────────
    origin = [{
        "year": o["year"],
        "idn_pct": r(o["indonesia_share"] * 100, 1),
        "tone_idn": r(o["tone_indonesia"], 4),
        "tone_foreign": r(o["tone_foreign"], 4),
    } for o in attr["origin_by_year"]]
    origin_say = {
        "first_year": origin[0]["year"],
        "last_year": origin[-1]["year"],
        "idn_pct_first": origin[0]["idn_pct"],
        "idn_pct_last": origin[-1]["idn_pct"],
        "n_sites": attr["publishers"]["n_sites"],
        "top10_pct": r(attr["publishers"]["top10_share"] * 100, 1),
        "state_pct": r(attr["publishers"]["state_share"] * 100, 1),
        "curated": attr["publishers"]["curated_list_size"],
        "curated_pct": r(attr["publishers"]["curated_covers"] * 100, 1),
        "n_darker": sum(1 for o in origin if o["tone_foreign"] < o["tone_idn"]),
        "n_years": len(origin),
        "gap_worst": r(max(o["tone_idn"] - o["tone_foreign"] for o in origin), 3),
    }

    # ── gates, as they actually stand ──────────────────────────────────────────
    g2 = stats["gates"]["G-D2"]
    g3 = stats["gates"]["G-D3"]
    pending = [a["label"] for a in g2["anchors"] if a["verdict"] == "PENDING"]
    gates = [
        {"id": "G-D1", "name": "Shares, not raw counts", "verdict": gd1["verdict"],
         # 4.4 was typed here. It is in the record as crawl_size_drift_max_over_min, and
         # a figure typed into PIPELINE SOURCE is the hardest kind to notice: it reaches
         # the page through a generated JSON, so it looks derived all the way down.
         "plain": ("The archive these curves come from shrank "
                   f"{gd1['crawl_size_drift_max_over_min']} times over the record, "
                   "so every attention figure on this page is a share and never "
                   "a count."),
         # The rule string (validate.py) restates the plain sentence in lower case; the
         # page shows the plain sentence only.
         "why": ""},
        {"id": "G-D2", "name": "Events written down in advance", "verdict": g2["verdict"],
         "plain": f"Of {g2['pass'] + g2['fail'] + g2['pending']} events written down "
                  f"before the data was looked at, {g2['pass']} show up unprompted, "
                  f"{g2['fail']} contradict the record and "
                  f"{g2['pending']} cannot be decided.",
         "why": ("Undecided: the " + pending[0] + ", because GDELT's API never returned "
                 "the cyber-theme series it needs") if pending else ""},
        {"id": "G-D3", "name": "Two sources agree", "verdict": g3["verdict"],
         "plain": "Two independent measurements of the same thing agree at "
                  f"{g3['share_all']['spearman_rho']}, where 1.0 would be perfect "
                  f"agreement; the check required {g3['threshold']}.",
         "why": f"English-only articles agree at just "
                f"{g3['share_en']['spearman_rho']} and translated ones at "
                f"{g3['share_trans']['spearman_rho']} — the agreement is carried by "
                f"the press that is not in English"},
        {"id": "G-D4", "name": "Indonesia's press against the world's",
             "verdict": stats["gates"]["G-D4"]["verdict"],
         "plain": "The split between what Indonesia's own press writes and what the "
                  "rest of the world's press writes was never computed, because GDELT's "
                  "API never returned it, so this check reports and decides nothing.",
         "why": "The two daily series it needs are empty on all 3,529 days"},
    ]

    out = {
        "generated": art["generated"],
        "vintage": art["vintage"],
        "window": art["window"],
        "n_months": nm,
        "months": months,
        "n_countries": len(named),
        "n_unnamed": n_unnamed,
        "unnamed_mean": unnamed_mean,
        "n_foreign": len(rows),
        "median_foreign": r(med_foreign, 4),
        "self": self_row,
        "countries": rows,
        "v0_edges": V0_EDGES,
        "v1_edges": V1_EDGES,
        "v2_edges": V2_EDGES,
        "bar_floor": BAR_FLOOR,         # every bar below this is drawn at one length
        "bar_max": bar_max,
        "field_say": {
            "top": rows[0]["name"],
            "top_mean": rows[0]["mean"],
            "top_x_median": rows[0]["x_median"],
            "n_over_2": sum(1 for x in rows if x["mean"] >= 2.0),
            "n_over_1": sum(1 for x in rows if x["mean"] >= 1.0),
            "n_under_floor": sum(1 for x in rows if x["mean"] < BAR_FLOOR),
            "n_under_half": sum(1 for x in rows if x["mean"] < V0_EDGES[1]),
            "n_blank_any": sum(1 for x in rows if x["blank"] > 0),
            "n_blank_half": sum(1 for x in rows if x["blank"] * 2 > nm),
            "n_solid": sum(1 for x in rows if x["blank"] == 0),
            "n_up": sum(1 for x in rows if not x["masked"] and x["chg"] > 0),
            "n_down": sum(1 for x in rows if not x["masked"] and x["chg"] < 0),
            "n_flat": sum(1 for x in rows if not x["masked"]
                          and V1_EDGES[1] < x["chg"] <= V1_EDGES[2]),
            "self_mean": self_row["mean"],
            "english_mean": r([l for l in src["languages"]
                               if l["name"] == "English"][0]["mean"], 4),
            "n_languages": len(src["languages"]),
            "named": {x["name"]: {"mean": x["mean"], "rank": x["rank"],
                                  "blank": x["blank"], "chg": x["chg"]}
                      for x in rows if x["name"] in (
                          "Singapore", "Malaysia", "Brunei", "Myanmar", "Cambodia",
                          "North Korea", "Philippines", "Timor-Leste", "East Timor",
                          "Netherlands", "United States", "United Kingdom", "France",
                          "China", "Japan", "Australia", "India", "Thailand", "Chile")},
        },
        "robust": {
            "median_by_year": med_by_year,
            "rho_median_vs_archive": r(rho_med_vs_archive, 4),
            "rho_rank_early_late": r(rho_rank, 4),
            "rho_self_vs_archive": r(rho_self_vs_archive, 4),
            "med_first": med_by_year[0]["median_share"],
            "med_last": med_by_year[-1]["median_share"],
            "n_ranked": len(all_rows),
            "early_years": E // 12,
            "late_years": L // 12,
        },
        "levels": levels,
        "levels_say": levels_say,
        "events": events,
        "events_say": events_say,
        "darkest": darkest,
        "brightest": brightest,
        "days_say": days_say,
        "eras": eras,
        "theme_health": theme_health,
        "themes_say": themes_say,
        "map_say": map_say,
        "origin": origin,
        "origin_say": origin_say,
        # the two-source agreement, so the page cites a field rather than digging a
        # number back out of a sentence
        "coherence": {
            "rho_all": g3["share_all"]["spearman_rho"],
            "rho_en": g3["share_en"]["spearman_rho"],
            "rho_trans": g3["share_trans"]["spearman_rho"],
            "threshold": g3["threshold"],
            "n_days": g3["share_all"]["n_days"],
        },
        "gates": gates,
        "verdict": stats["verdict"],
        "coverage": stats["coverage"],
        # 169 x 116 monthly shares.  Not inlined: the field, the ranking, the search and
        # every printed figure work without them, and they are wanted only once a reader
        # picks a country and asks what its line looks like.
        "series_url": "data/plain-countries.json",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False) + "\n")

    series = {c["name"]: [r(x, 3) for x in c["values"]] for c in named}
    SERIES_OUT.write_text(json.dumps(
        {"months": months, "series": series},
        separators=(",", ":"), ensure_ascii=False) + "\n")

    kb = OUT.stat().st_size / 1024
    skb = SERIES_OUT.stat().st_size / 1024
    fs = out["field_say"]
    print(f"[plain] {len(rows)} foreign publishing countries ranked; "
          f"{SELF} held out at {self_row['mean']}% of its own news")
    print(f"[plain] {fs['top']} leads at {fs['top_mean']}% — {fs['top_x_median']}x the "
          f"median country; {fs['n_over_2']} countries above 2%, "
          f"{fs['n_under_floor']} below {BAR_FLOOR}% and drawn at one bar length")
    print(f"[plain] archive {levels_say['monitored_first']:,} -> "
          f"{levels_say['monitored_last']:,} articles/day "
          f"({levels_say['monitored_change_pct']}%), raw Indonesia count "
          f"{levels_say['idn_change_pct']}%, share "
          f"{levels_say['share_change_pct']:+}% — raw vs share rank at "
          f"{levels_say['rho_raw_vs_share']}")
    print(f"[plain] shares survive it: median foreign share "
          f"{out['robust']['med_first']}% -> {out['robust']['med_last']}% "
          f"(vs archive size {out['robust']['rho_median_vs_archive']}), "
          f"early-vs-late ranking {out['robust']['rho_rank_early_late']}")
    print(f"[plain] {fs['n_blank_any']} of {len(rows)} countries have a blank month, "
          f"{fs['n_blank_half']} are blank more often than not — v1 masks all of them")
    print(f"[plain] extreme days: {days_say['n_dark_labelled']} of "
          f"{days_say['n_dark']} darkest carry a pre-registered label, "
          f"{days_say['n_dark_worded']} only a word peak, "
          f"{days_say['n_dark_silent']} nothing; "
          f"{days_say['n_articles_on_record']} headlines on record")
    print(f"[plain] {days_say['n_aug17']} of {days_say['n_bright']} brightest days are "
          f"{days_say['aug17_day']} August ({days_say['aug17_years']})")
    print(f"[plain] map abandoned: {map_say['n_bad']} of the top {MAP_TOP_N} cells "
          f"mislabelled or misplaced, {map_say['bad_mentions']:,} mentions")
    print(f"[plain] themes: {themes_say['n_gappy']} of {themes_say['n_themes']} have "
          f"month gaps, worst is {themes_say['worst_key']} at "
          f"{themes_say['worst_months']} of {nm}")
    print(f"[plain] gates " + ", ".join(f"{g['id']} {g['verdict']}" for g in gates)
          + f" — overall {out['verdict']}")
    print(f"[plain] {OUT.relative_to(CASE)}  {kb:.0f} KB  (inlined at build)")
    print(f"[plain] {SERIES_OUT.relative_to(CASE)}  {skb:.0f} KB  (fetched on demand)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
