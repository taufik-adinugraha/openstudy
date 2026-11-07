#!/usr/bin/env python3
"""figures.json for the El Niño video (the kit reads figures only from it): the case's pack (material.json, built by pack.py from the
case's records and checked by video/cases/verify.py), its checks with their verdicts, and the few figures the November lines work out
from the pack, each with its inputs named, the way the case's main page works them out (cases/el-nino-rice/web/src/pages/index.astro:
LOSS_MEANS, DELAY_MEANS, the reserve's like-for-like ratio).

    python3 video/cases/elnino/pack.py && python3 video/cases/elnino/make_figures.py
"""
import datetime
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
M = json.loads((HERE / "material.json").read_text())
figs = [{"id": f["id"], "value": f["value"], "label": f["label"], "source": f.get("basis") or f["source"]} for f in M["figures"]]
for c in M["checks"]:
    figs.append({"id": c["id"], "value": c["verdict"], "verdict": c["verdict"], "label": c["what"], "source": c["source"]})
V = {f["id"]: f["value"] for f in figs}
BPS = "statistics: BPS, as the case's pipeline reads them"
STUDY = "the study's own analysis (the case's pipeline and spec/revamp-2026-10.md)"


def add(fid, value, label, source):
    assert fid not in V, f"{fid} is already a figure"
    figs.append({"id": fid, "value": value, "label": label, "source": source})
    V[fid] = value


# ── harvest.2: what the 2024 falls mean in rice (BPS's national totals; the page's LOSS_MEANS) ──
add("loss_janapr_2024_mt", (V["jan_apr_2023_t"] - V["jan_apr_2024_t"]) / 1e6,
    "January–April 2024 against January–April 2023: the grain lost, million tonnes",
    f"BPS monthly production: {V['jan_apr_2023_t']:,} − {V['jan_apr_2024_t']:,} tonnes (the pack's jan_apr_2023_t, jan_apr_2024_t)")
add("loss_year_2024_mt", (V["j23_indonesia"] - V["j24_indonesia"]) / 1e6,
    "The whole of 2024 against 2023: the grain lost, million tonnes",
    f"BPS national production: {V['j23_indonesia']:,.0f} − {V['j24_indonesia']:,.0f} tonnes (facts bps_java_2023, bps_java_2024)")
add("avg_month_2024_mt", V["j24_indonesia"] / 12 / 1e6, "One average month's harvest in 2024, million tonnes",
    f"BPS national production 2024, {V['j24_indonesia']:,.0f} tonnes ÷ 12")
add("loss_year_month_share", V["loss_year_2024_mt"] / V["avg_month_2024_mt"],
    "The year's loss as a share of one average month's harvest in 2024", "loss_year_2024_mt ÷ avg_month_2024_mt")
assert abs((1 - V["jan_apr_2024_t"] / V["jan_apr_2023_t"]) + V["f24_janapr"]) < 1e-4, "January–April's tonnes no longer give the fall the line says"

# ── harvest.5b: the month the release reports, and the one it is set against ──
add("sep26_month", "2026-09", "The month BPS's release of 2 November 2026 reports as measured", "BPS, Berita Resmi Statistik of 2 November 2026")
add("sep25_month", "2025-09", "The month it is set against", "the same release")
assert V["sep26_potential"] is False and abs(V["sep26_t"] / 1e6 - V["sep26_mt"]) < 0.006, "September 2026 in the monthly table no longer matches BPS's release"
assert abs((1 - V["sep26_mt"] / V["sep25_mt"]) * 100 - V["sep26_fall"]) < 0.2, "the release's fall no longer follows from its two months"

# ── rains.4 and rains.6: the outlook's delay in weeks, and the typical regency's dates (the page's DELAY_MEANS) ──
RG = json.loads((ROOT / "cases/el-nino-rice/web/src/data/revamp/regencies.json").read_text())
O = RG["outlook"]
assert O["median_days_later"] == V["outlook_later"]
normals = sorted(datetime.date.fromisoformat(r["normal"]) for r in RG["regencies"] if r["st"] == "outlook" and r.get("normal"))
assert len(normals) == V["outlook_regencies"], "the outlook's regencies no longer all have a usual start"
typ = normals[len(normals) // 2]                                   # the page's rule: the middle of the sorted usual starts
add("outlook_weeks", round(V["outlook_later"] / 7), "The outlook's delay for the typical regency, in whole weeks",
    f"the outlook's median delay, {V['outlook_later']} days ÷ 7, rounded")
add("typ_normal", typ.isoformat(), "When the typical regency's rains usually start (the median of the 96 regencies' usual starts)",
    "the study's outlook (revamp/regencies.json), the page's rule")
add("typ_expected", (typ + datetime.timedelta(days=round(V["outlook_later"]))).isoformat(),
    "When the outlook expects them: that date plus the median delay, rounded to a day", "the study's outlook, the page's rule")

# ── prices.2: what 10.5 percent means on a 10-kilogram bag of premium rice at the mill (BPS, September 2026) ──
add("bag_kg", 10, "The bag in the example, kilograms", "an example: a common size of rice bag (the rise is worked out per kilogram)")
prev = V["mill_premium"] / (1 + V["mill_premium_yoy"] / 100)
add("mill_premium_prev", prev, "Premium rice at the mill a year before September 2026, rupiah a kilogram",
    f"BPS: {V['mill_premium']:,} ÷ (1 + {V['mill_premium_yoy']}%)")
add("bag_rise_rp", (V["mill_premium"] - prev) * V["bag_kg"], "How much more a 10-kilogram bag of premium rice cost at the mill than a year earlier, rupiah",
    f"BPS: ({V['mill_premium']:,} − {prev:,.0f}) × {V['bag_kg']}")

# ── prices.3: world rice in rupiah against the wholesale price, from the two prices (the record keeps the ratio rounded) ──
add("world_share", V["world_rp"] / V["wholesale_rp"], "World rice in rupiah, before shipping and duty, as a share of Indonesia's wholesale price",
    f"World Bank (CC BY 4.0) at ECB rates, and BPS: {V['world_rp']:,} ÷ {V['wholesale_rp']:,} rupiah a kilogram ({V['price_ym']})")
assert abs(V["world_share"] - V["world_ratio"]) < 0.005

# ── the In-short line of the strength chapter says the official index's rank as a word ──
assert V["roni_rank"] == 2 and V["roni_above_n"] == 1
(HERE / "figures.json").write_text(json.dumps({"figures": figs}, indent=1, ensure_ascii=False) + "\n")
print(len(figs), "figures")
