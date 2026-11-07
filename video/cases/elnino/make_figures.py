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

# ── on screen only (the review of 7 November 2026): what the pictures need beside the spoken figures ──
SER = json.loads((ROOT / "cases/el-nino-rice/web/src/data/revamp/series.json").read_text())
ES = SER["enso_seasonal"]
jas, aso = ES["seasons"].index("JAS"), ES["seasons"].index("ASO")
assert ES["relative"]["2026"][jas] == V["roni_2026"] and ES["relative"]["2026"][aso] == V["roni_aso_2026"]
add("trad_jas_2026", ES["traditional"]["2026"][jas], "NOAA's traditional index, July–September 2026, °C",
    "NOAA CPC oni.ascii.txt, as the case's series has it (revamp/series.json enso_seasonal)")
add("trad_aso_2026", ES["traditional"]["2026"][aso], "NOAA's traditional index, August–October 2026, °C",
    "NOAA CPC oni.ascii.txt, as the case's series has it (revamp/series.json enso_seasonal)")
# strength.7: the official index of August to October against the traditional one, the warming the official index takes out
assert V["trad_aso_2026"] > V["roni_aso_2026"] and V["trad_jas_2026"] > V["roni_2026"]

# rains.4 to rains.6 (ST-4): the outlook was issued on September's estimates of July to September; the measured values came in lower
ISS = json.loads((ROOT / "cases/el-nino-rice/web/public/data/outlook_onset_issues.json").read_text())
last = ISS[-1]
assert last["issued"][:10] == V["outlook_issued"] and abs(last["beyond"]["median_days_later"] - V["outlook_later"]) < 0.06
NB = last["nino_bases"]
add("out_est_roni", round(NB["roni"]["estimate"], 2), "The outlook's September estimate of July–September 2026 on NOAA's official (relative) index, °C",
    f"the study's outlook issue of {last['issued']} (web/public/data/outlook_onset_issues.json, nino_bases.roni), weekly data to {NB['roni']['through']}")
add("out_est_trad", round(NB["cpc_v6"]["estimate"], 2), "The same estimate on NOAA CPC's traditional index, °C",
    f"the same issue, nino_bases.cpc_v6, weekly data to {NB['cpc_v6']['through']}")
add("out_est_through", NB["roni"]["through"], "The weekly data those estimates were made from ran to", "the same issue")
assert V["out_est_roni"] > V["roni_2026"] and V["out_est_trad"] > V["trad_jas_2026"], "the estimates no longer came in higher than measured"

# rains.4 to rains.6 (ST-5): the outlook's 80% range for the typical regency: the medians of each regency's low and high ends,
# in days after its usual start
d = datetime.date.fromisoformat
lo_d = sorted((d(r["lo"]) - d(r["normal"])).days for r in RG["regencies"] if r["st"] == "outlook" and r.get("lo"))
hi_d = sorted((d(r["hi"]) - d(r["normal"])).days for r in RG["regencies"] if r["st"] == "outlook" and r.get("hi"))
assert len(lo_d) == len(hi_d) == V["outlook_regencies"]
med = lambda xs: (xs[len(xs) // 2] + xs[(len(xs) - 1) // 2]) / 2
add("typ_lo_days", med(lo_d), "The outlook's 80% range for the typical regency: its low end, days after the usual start (the median of the 96 regencies' low ends)",
    "the study's outlook (revamp/regencies.json, lo and normal); the range is 'the 80% range if the straight line holds'")
add("typ_hi_days", med(hi_d), "Its high end, days after the usual start (the median of the 96 regencies' high ends)",
    "the study's outlook (revamp/regencies.json, hi and normal)")
assert V["typ_lo_days"] < V["outlook_later"] < V["typ_hi_days"]
add("typ_lo", (typ + datetime.timedelta(days=round(V["typ_lo_days"]))).isoformat(), "The typical regency's usual start plus that low end",
    "the study's outlook, the same arithmetic as typ_expected")
add("typ_hi", (typ + datetime.timedelta(days=round(V["typ_hi_days"]))).isoformat(), "The typical regency's usual start plus that high end",
    "the study's outlook, the same arithmetic as typ_expected")

# harvest.6 (ST-6): September 2026 against every September in BPS's monthly table, 2018 to 2025
HM = {p["ym"]: p for p in SER["harvest_monthly"]["points"]}
sep = {y: HM[f"{y}-09"]["t"] for y in range(2018, 2027)}
assert all(sep.values()) and not HM["2026-09"].get("potential") and sep[2026] == V["sep26_t"] and abs(sep[2025] - V["act25_sep"]) < 1
avg = sum(sep[y] for y in range(2018, 2026)) / 8
add("sep_avg_1825_mt", avg / 1e6, "The average September, 2018 to 2025, million tonnes of grain",
    "BPS's monthly production (revamp/series.json harvest_monthly), the eight Septembers 2018–2025 averaged")
add("sep26_vs_avg", (sep[2026] / avg - 1) * 100, "September 2026 against that average, percent", "the same table")
add("sep25_biggest_since", min(sep), "September 2025 is the biggest September in BPS's monthly table since this year (the table's first)",
    "the same table")
assert sep[2025] == max(sep.values()), "September 2025 is no longer the biggest September in the table"
add("sep26_rank", sorted(sep.values(), reverse=True).index(sep[2026]) + 1, "September 2026's rank among the Septembers 2018–2026 (1 the biggest)",
    "the same table")
add("sep_n", len(sep), "Septembers in the table, 2018 to 2026", "the same table")

# harvest.2 and harvest.4 (approved 8 November 2026): the crop year, October to September, from BPS's monthly table (the spec's
# "seen before" list gives 2023/24 as -4.9%); and how much of January to April's fall the crop year made up
months = lambda y: [f"{y}-{m:02d}" for m in (10, 11, 12)] + [f"{y + 1}-{m:02d}" for m in range(1, 10)]
assert all(HM[m]["t"] and not HM[m].get("potential") for m in months(2022) + months(2023)), "a month of the two crop years is missing or projected"
c22, c23 = (sum(HM[m]["t"] for m in months(y)) for y in (2022, 2023))
add("cy24_fall", (c23 - c22) / c22, "The crop year 2023/24 (October 2023 to September 2024) against 2022/23, production",
    f"BPS's monthly production (revamp/series.json harvest_monthly): {c23:,} against {c22:,} tonnes of grain")
add("cy24_loss_t", c22 - c23, "The grain the crop year 2023/24 lost against 2022/23, tonnes", "the same table")
ja_loss = V["jan_apr_2023_t"] - V["jan_apr_2024_t"]
assert abs(ja_loss / 1e6 - V["loss_janapr_2024_mt"]) < 1e-9 and ja_loss == sum(HM[f"2023-0{m}"]["t"] - HM[f"2024-0{m}"]["t"] for m in range(1, 5))
add("cy24_made_up", 1 - (c22 - c23) / ja_loss, "Share of the January–April 2024 fall that the crop year 2023/24 made up",
    f"BPS's monthly production: 1 − {c22 - c23:,} ÷ {ja_loss:,} tonnes")

# rains.2 and you.3 (TV-3): BMKG's own words for a season zone and the title of its rainy-season outlook, from the hand-checked
# quotes in the case's context.json (BMKG's terms forbid scraping, so nothing is fetched here)
import re
CTX = {f["id"]: f for f in json.loads((ROOT / "cases/el-nino-rice/web/src/data/revamp/context.json").read_text())["facts"]}
zq = re.search(r"Zona Musim \(ZOM\)", " ".join(CTX["bmkg_zom"]["quotes"]))
assert zq, "BMKG's quote no longer names the Zona Musim (ZOM)"
add("bmkg_zom_term", zq.group(0), "BMKG's own term for a season zone", CTX["bmkg_zom"]["source"] + ", " + CTX["bmkg_zom"]["url"])
tq = re.search(r"'([^']+)'", CTX["bmkg_when"]["source"])
assert tq and CTX["bmkg_when"]["url"].startswith("https://www.bmkg.go.id/") and tq.group(1).lower().replace(" ", "-").replace("/", "-") in CTX["bmkg_when"]["url"]
add("bmkg_outlook_title", tq.group(1), "The title of BMKG's rainy-season outlook, as BMKG published it", CTX["bmkg_when"]["source"] + ", " + CTX["bmkg_when"]["url"])
add("bmkg_outlook_site", "bmkg.go.id", "Where BMKG publishes it", CTX["bmkg_when"]["url"])

# harvest.8 (approved 8 November 2026): E-1b as its Amendment 2 (spec, 8 November 2026) words it. The record's parameters
# (checks.json new.E-1b, through the pack) are checked word for word against the amendment's own text, the way the fire video
# checks its quotes: the reference year, the two windows, the pass mark (half) and the scoring release
SPEC = (ROOT / "cases/el-nino-rice/spec/revamp-2026-10.md").read_text()
a0 = SPEC.index("**Amendment 2, 8 November 2026: E-1b")
ends = [i for i in (SPEC.find("\n**", a0 + 10), SPEC.find("\n#", a0 + 10)) if i > 0]
AM2 = SPEC[a0:min(ends) if ends else len(SPEC)]                  # the amendment's block, to the next heading (or the spec's end)
norm = lambda t: " ".join(t.split())
MON = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
ry, ty = V["e1b_ref_year"], int(str(V["e1b_needs"])[:4])
sf, st, bf, bt = (MON[V[k] - 1] for k in ("e1b_short_from", "e1b_short_to", "e1b_back_from", "e1b_back_to"))
for q in (f"**Reference:** {ry}, the last calendar year before this El Niño's dry season",
          f"**A** = {sf}–{st} {ry} minus {sf}–{st} {ty}: the shortfall",
          f"**B** = {bf}–{bt} {ty} minus {bf}–{bt} {ry}: what came later",
          "A > 0 and B ≥ A/2 (at least half of the shortfall made up by December 2027)",
          f"reports {MON[int(str(V['e1b_needs'])[5:7]) - 1]} {ty} as measured",
          f"expected about 1 {MON[int(str(V['e1b_when'])[5:7]) - 1]} {str(V['e1b_when'])[:4]}"):
    assert norm(q) in norm(AM2), f"the spec's Amendment 2 no longer says: {q}"
assert V["e1b_pass_share"] == 0.5 and "B ≥ A/2" in AM2, "the pass mark is no longer half of the shortfall"
assert V["e1b_when"] == "2028-02" and V["e1b_needs"] == "2027-12" and V["e1b_amended"] == "2026-11-08", "E-1b's dates changed"
assert V["e1a_when"] == "2027-06" and V["e1a_needs"] == "2027-04", "E-1a's dates changed"
assert V["e1b_ref_year"] == 2025, "the reference year changed: the pack's ref25_* figures read 2025's row"
# the tally on the home page reads the same month
GATES = json.loads((ROOT / "openstudy/src/data/gates.json").read_text())
assert json.dumps(GATES).count('"E-1b": "2028-02"') == 1, "the home tally's month for E-1b is no longer February 2028"
(HERE / "figures.json").write_text(json.dumps({"figures": figs}, indent=1, ensure_ascii=False) + "\n")
print(len(figs), "figures")
