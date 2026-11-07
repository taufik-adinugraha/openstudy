#!/usr/bin/env python3
"""The El Niño video's material pack (material.json and material.md), built from the revamped case's records, so every
figure the script says is the record's own value. The case's one main page (cases/el-nino-rice/web/src/pages/index.astro,
rebuilt in October 2026 around the owner's nine questions) reads the same records:
  revamp/checks.json     the checks: the case's earlier ones (G-K0 to G-K10), the new ones of the frozen spec
                         (spec/revamp-2026-10.md: E-1a, E-1b, E-3, E-4) and the daily watch's G-R10
  revamp/series.json     the El Niño indices, Java's onset, BPS's monthly harvest, prices, reserves, imports, terms of
                         trade, the rain-fed provinces and the radar study (pipeline/revamp_export.py)
  revamp/regencies.json  the onset outlook of 25 September 2026 for Java's regencies
  revamp/meta.json       the data window and the honest explanations registered before any check ran
  revamp/context.json    outside facts, each quoted from a saved copy of its source and checked word for word
                         (pipeline/revamp_context.py); BMKG's figures appear only there, in its words, with their dates
  summary.json           the case's earlier summary: the outlook's spread over the months, the thresholds
verify.py checks every figure against its record again. The earlier pack (the 2D video's) is kept in v1-elnino-2d/.

    python3 video/cases/elnino/pack.py
"""
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def resolve(doc, key):
    """verify.py's reading of a record path (dots, [n], [field=value], .length); verify.py runs when imported, so the
    two functions are repeated here, and verify.py checks the result anyway"""
    cur = doc
    for part in re.findall(r"[^.\[\]]+|\[[^\]]+\]", key):
        if part == "length":
            cur = len(cur)
        elif part.startswith("[") and "=" in part:
            field, _, value = part[1:-1].partition("=")
            value = value.strip("'\"")
            cur = next(x for x in cur if str(x.get(field)) == value)
        elif part.startswith("["):
            cur = cur[int(part[1:-1])]
        elif isinstance(cur, list) and part.isdigit():
            cur = cur[int(part)]
        else:
            cur = cur[part]
    return cur


def evaluate(doc, key):
    m = re.fullmatch(r"(.+?)\s*/\s*(.+)", key)
    if m:
        return resolve(doc, m.group(1).strip()) / resolve(doc, m.group(2).strip()), True
    return resolve(doc, key), False


CASE = "cases/el-nino-rice"
CK, SR = f"{CASE}/web/src/data/revamp/checks.json", f"{CASE}/web/src/data/revamp/series.json"
RG, MT = f"{CASE}/web/src/data/revamp/regencies.json", f"{CASE}/web/src/data/revamp/meta.json"
CX, SUM = f"{CASE}/web/src/data/revamp/context.json", f"{CASE}/web/src/data/summary.json"
CLAIMS, PAGE = f"{CASE}/web/src/lib/claims.js", f"{CASE}/web/src/pages/index.astro"
STUDY = "the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests"
NOAA = "NOAA's El Niño and Dipole indices, as the case's pipeline reads them"
BPS = "statistics: BPS, as the case's pipeline reads them"
OUT = "outside source, quoted and checked word for word in context.json"
BMKG = "BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json"
FX = lambda i, k: f"facts[id={i}].{k}"         # a quoted fact's value, claim or date in context.json
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")

# id, label, record, key, basis; grouped by the chapter that says them
FIGS = {
    "the window": [
        ("win_from", "First year of the data window (the page's 'data … to …' line)", MT, "window.from", STUDY),
        ("win_to", "Last month of the data window", MT, "window.to", STUDY),
        ("harv_first", "First month of BPS's monthly harvest series", SR, "harvest_monthly.points[0].ym", BPS),
    ],
    "1. How strong is this El Niño?": [
        ("relative_text", "What NOAA's official index is, and since when", CX, FX("noaa_relative", "claim"), OUT),
        ("roni_2026", "NOAA's official relative index, July–September 2026, °C", CX, FX("roni_jas", "values.jas_2026"), OUT),
        ("roni_1997", "The same, July–September 1997, °C", CX, FX("roni_jas", "values.jas_1997"), OUT),
        ("roni_2015", "The same, July–September 2015, °C", CX, FX("roni_jas", "values.jas_2015"), OUT),
        ("roni_2023", "The same, July–September 2023, °C", CX, FX("roni_jas", "values.jas_2023"), OUT),
        ("roni_rank", "Rank of July–September 2026 among every July–September on the relative index", SR, "enso_seasonal.relative_jas_rank_2026", NOAA),
        ("roni_first", "First year of the relative index", SR, "enso_seasonal.relative_jas_first", NOAA),
        ("roni_above_n", "July–Septembers that stood higher than 2026's on the relative index", SR, "enso_seasonal.relative_jas_above_2026.length", NOAA),
        ("roni_above", "The one that did", SR, "enso_seasonal.relative_jas_above_2026[0]", NOAA),
        ("weekly_v", "NOAA's traditional weekly Niño 3.4, the latest week, °C", SR, "enso_weekly.latest.v", NOAA),
        ("weekly_d", "The week it was centred on", SR, "enso_weekly.latest.d", NOAA),
        ("weekly_v_before", "The same index, the week before the latest, °C", SR, "enso_weekly.years.2026[-2].v", NOAA),
        ("weekly_d_before", "The week it was centred on", SR, "enso_weekly.years.2026[-2].d", NOAA),
        ("weekly_read", "When the study read NOAA's weekly table", CX, FX("weekly_oct", "source_date"), NOAA),
        ("roni_aso_2026", "NOAA's official relative index, August–October 2026, °C", CX, FX("roni_aso", "values.aso_2026"), OUT),
        ("roni_aso_1997", "The same, August–October 1997, °C", CX, FX("roni_aso", "values.aso_1997"), OUT),
        ("roni_aso_2015", "The same, August–October 2015, °C", CX, FX("roni_aso", "values.aso_2015"), OUT),
        ("roni_aso_2023", "The same, August–October 2023, °C", CX, FX("roni_aso", "values.aso_2023"), OUT),
        ("weekly_record", "Whether that week is the highest on the weekly index", SR, "enso_weekly.record", NOAA),
        ("weekly_first", "First week of the weekly index", SR, "enso_weekly.first", NOAA),
        ("weekly_prev", "The highest week before 2026, °C", SR, "enso_weekly.previous_max.v", NOAA),
        ("weekly_prev_d", "Its week", SR, "enso_weekly.previous_max.d", NOAA),
        ("noaa_chance", "NOAA's chance that October–December 2026 reaches the threshold on its official index, percent", CX, FX("noaa_historic", "values.chance_ond_pct"), OUT),
        ("noaa_threshold", "That threshold, °C (stronger than any El Niño since 1950)", CX, FX("noaa_historic", "values.threshold_c"), OUT),
        ("noaa_date", "When NOAA said so", CX, FX("noaa_historic", "as_of"), OUT),
        ("noaa_text", "NOAA's statement", CX, FX("noaa_historic", "claim"), OUT),
        ("noaa_until_text", "How long NOAA expects it to last", CX, FX("noaa_status", "claim"), OUT),
        ("iod_text", "The Indian Ocean Dipole and Indonesia's rain", CX, FX("iod_drier", "claim"), OUT),
        ("iod_trigger_text", "El Niño can start a positive Dipole", CX, FX("iod_trigger", "claim"), OUT),
        ("iod_date", "When Australia's Bureau of Meteorology called the Dipole neutral", CX, FX("iod_bom", "as_of"), OUT),
        ("iod_weeks", "Weeks in a row the weekly Dipole values had been above the positive threshold", CX, FX("iod_bom", "values.weeks"), OUT),
        ("iod_bom_text", "The Bureau's call", CX, FX("iod_bom", "claim"), OUT),
        ("iod_expect_text", "What the Bureau expects next", CX, FX("iod_bom_expect", "claim"), OUT),
    ],
    "2. How does it reach the rice fields?": [
        ("walker_text", "The loop of air over Indonesia", CX, FX("walker_rising", "claim"), OUT),
        ("naylor_months", "How far El Niño can delay the start of the monsoon rains, months", CX, FX("naylor_delay", "values.months"), OUT),
        ("naylor_delay_text", "El Niño delays the rains and the main harvest", CX, FX("naylor_delay", "claim"), OUT),
        ("naylor_planting_text", "When Java's main crop is planted in a normal year", CX, FX("naylor_planting", "claim"), OUT),
        ("bmkg_rule_text", "BMKG's rule for the start of the rainy season", CX, FX("bmkg_onset_rule", "claim"), BMKG),
        ("bmkg_mm", "Rain in one ten-day period (dasarian) that can start the season, mm", CX, FX("bmkg_onset_rule", "values.mm"), BMKG),
        ("seasons", "Seasons in the study's record of when Java's rains began", SR, "mechanism.seasons.length", STUDY),
        ("first_season", "The first of them", SR, "mechanism.seasons[0].s", STUDY),
        ("last_season", "The last of them", SR, "mechanism.seasons[-1].s", STUDY),
        ("slope", "Days later Java's rains begin for each degree of July–September Niño 3.4 (NOAA PSL's traditional index)", SR, "mechanism.slope", STUDY),
        ("g1_share", "Share of Java's rice regencies where the same pattern holds", CK, "earlier.G-K1.regency_share", STUDY),
        ("g1_regencies", "Java's rice regencies in that test", CK, "earlier.G-K1.regencies", STUDY),
    ],
    "3. Less rice, or later rice?": [
        ("f24_janapr", "January–April 2024 production against January–April 2023", SR, "national.falls.2024.jan_apr_change", BPS),
        ("f24_year", "Production in the whole of 2024 against 2023", SR, "national.falls.2024.whole_year_change", BPS),
        ("f24_back", "Share of the January–April 2024 fall that May–December made up", SR, "national.falls.2024.recovered_share", BPS),
        ("f24_season", "The late season before it", SR, "national.falls.2024.season", BPS),
        ("f20_janapr", "January–April 2020 production against January–April 2019", SR, "national.falls.2020.jan_apr_change", BPS),
        ("f20_year", "Production in the whole of 2020 against 2019", SR, "national.falls.2020.whole_year_change", BPS),
        ("f20_season", "The late season before it", SR, "national.falls.2020.season", BPS),
        *[(f"apr_mar_{y}", f"April {y}'s production against March {y}'s (times; above 1, April was the bigger month)", SR,
           f"harvest_monthly.points[ym={y}-04].t / harvest_monthly.points[ym={y}-03].t", BPS) for y in range(2018, 2027)],
        ("yield_23", "Rice harvested per hectare, 2023, quintals (100 kg) of grain", CX, FX("bps_yield_2023", "values.yield"), BPS),
        ("yield_24", "The same, 2024", CX, FX("bps_yield_2024", "values.yield"), BPS),
        ("area_23", "Rice area harvested, 2023, hectares", CX, FX("bps_yield_2023", "values.area_ha"), BPS),
        ("area_24", "The same, 2024", CX, FX("bps_yield_2024", "values.area_ha"), BPS),
        ("jan_apr_2026", "January–April 2026 production against January–April 2025", SR, "national.years[year=2026].jan_apr_change", BPS),
        ("pot_date", "When BPS published its projection for October–November 2026", CX, FX("bps_potential_2026", "as_of"), BPS),
        # September 2026 is measured since BPS's release of 2 November 2026 (the records' refresh of 7 November)
        ("sep26_release", "When BPS published September 2026's production as measured", CX, FX("bps_sep_2026_release", "source_date"), BPS),
        ("sep26_mt", "Production, September 2026, million tonnes of grain (BPS's release)", CX, FX("bps_sep_2026_release", "values.sep_2026_mt"), BPS),
        ("sep25_mt", "Production, September 2025, million tonnes of grain (the same release)", CX, FX("bps_sep_2026_release", "values.sep_2025_mt"), BPS),
        ("sep26_fall", "September 2026's production below September 2025's, percent (the same release)", CX, FX("bps_sep_2026_release", "values.fall_pct"), BPS),
        ("sep26_t", "Production, September 2026, tonnes of grain (BPS's monthly table)", SR, "harvest_monthly.points[ym=2026-09].t", BPS),
        ("sep26_potential", "Whether September 2026 is still a projection in the monthly table", SR, "harvest_monthly.points[ym=2026-09].potential", BPS),
        ("jan_apr_2023_t", "January–April 2023 production, tonnes of grain", SR, "national.years[year=2023].jan_apr_t", BPS),
        ("jan_apr_2024_t", "January–April 2024 production, tonnes of grain", SR, "national.years[year=2024].jan_apr_t", BPS),
        ("pot26_oct", "BPS's projection, October 2026, tonnes of grain", CX, FX("bps_potential_2026", "values.oct"), BPS),
        ("pot26_nov", "The same, November 2026", CX, FX("bps_potential_2026", "values.nov"), BPS),
        ("act25_sep", "Production, September 2025, tonnes of grain", CX, FX("bps_sepnov_2025", "values.sep"), BPS),
        ("act25_oct", "The same, October 2025", CX, FX("bps_sepnov_2025", "values.oct"), BPS),
        ("act25_nov", "The same, November 2025", CX, FX("bps_sepnov_2025", "values.nov"), BPS),
        ("g4_years", "The simple rule the study's forecast lost to: the average of the last … years", CK, "earlier.G-K4.climatology_years", STUDY),
        # harvest.4 (approved 8 November 2026): the study's own check of when the 2023/24 harvest came
        ("g2_shift_weeks", "The study's check of the 2023/24 harvest: how much later the main harvest came, the regencies' median, weeks", CK, "earlier.G-K2.median_shift_weeks", STUDY),
        ("g2_weeks_needed", "The shift that check required, weeks", CK, "earlier.G-K2.weeks_needed", STUDY),
        ("scen_like24", "January–April 2027 if it fell as January–April 2024 did, tonnes of grain (a scenario)", SR, "national.scenarios.rows[like=2024].jan_apr_t", STUDY),
        ("scen_like20", "January–April 2027 if it fell as January–April 2020 did (a scenario)", SR, "national.scenarios.rows[like=2020].jan_apr_t", STUDY),
        ("scen_from", "January–April 2026, tonnes of grain", SR, "national.scenarios.from_t", BPS),
        ("scen_from_year", "The year the scenarios start from", SR, "national.scenarios.from_year", BPS),
        ("e1a_when", "When the 2027 peak-month check is expected to be scored (BPS's first release with April 2027 measured)", CK, "new.E-1a.expected", STUDY),
        ("e1a_needs", "The month the 2027 peak-month check needs measured", CK, "new.E-1a.needs_month", STUDY),
        # E-1b as amended on 8 November 2026 (spec Amendment 2): in tonnes, January–April 2027 against the reference year's, and
        # what May–December 2027 brings back of that gap; scored on the first release with December 2027 measured
        ("e1b_when", "When the 2027 later-or-less check is expected to be scored (BPS's first release with December 2027 measured; Amendment 2)", CK, "new.E-1b.expected", STUDY),
        ("e1b_needs", "The month that check needs measured", CK, "new.E-1b.needs_month", STUDY),
        ("e1b_amended", "When the check was amended (spec Amendment 2)", CK, "new.E-1b.amended", STUDY),
        ("e1b_ref_year", "The check's reference year: January–April and May–December 2027 are set against this year's", CK, "new.E-1b.reference_year", STUDY),
        ("e1b_pass_share", "Its pass mark: the share of January–April's shortfall that May–December must bring back", CK, "new.E-1b.pass_share", STUDY),
        ("e1b_short_from", "The shortfall's months: from", CK, "new.E-1b.shortfall_months[0]", STUDY),
        ("e1b_short_to", "The shortfall's months: to", CK, "new.E-1b.shortfall_months[1]", STUDY),
        ("e1b_back_from", "The months that bring it back: from", CK, "new.E-1b.made_up_months[0]", STUDY),
        ("e1b_back_to", "The months that bring it back: to", CK, "new.E-1b.made_up_months[1]", STUDY),
        ("ref25_janapr_t", "January–April 2025 production, tonnes of grain (the check's reference)", SR, "national.years[year=2025].jan_apr_t", BPS),
        ("ref25_maydec_t", "May–December 2025 production, tonnes of grain (the check's reference)", SR, "national.years[year=2025].may_dec_t", BPS),
        ("fao_share", "Share of the 1997/98 fall in paddy that came from area left unplanted after the late rains, percent (more than)", CX, FX("fao_1998", "values.share_pct"), OUT),
        ("fao_text", "1997/98, in FAO and WFP's words", CX, FX("fao_1998", "claim"), OUT),
    ],
    "4. When will the rains reach my regency?": [
        ("bmkg_zones", "BMKG's season zones in Indonesia", CX, FX("bmkg_699", "values.zones"), BMKG),
        ("bmkg_zom_text", "What a season zone is", CX, FX("bmkg_zom", "claim"), BMKG),
        ("bmkg_late", "Season zones where BMKG expects the rains to start later than normal", CX, FX("bmkg_late", "values.zones_late"), BMKG),
        ("bmkg_late_land", "Their share of Indonesia's land, percent", CX, FX("bmkg_late", "values.land_pct"), BMKG),
        ("bmkg_late_date", "The date of that outlook", CX, FX("bmkg_late", "as_of"), BMKG),
        ("bmkg_nov", "Zones expected to enter the rainy season in November 2026", CX, FX("bmkg_when", "values.nov"), BMKG),
        ("bmkg_dec", "Zones expected to enter it in December 2026", CX, FX("bmkg_when", "values.dec"), BMKG),
        ("bmkg_when_date", "The date of that statement", CX, FX("bmkg_when", "as_of"), BMKG),
        ("bmkg_shorter", "Zones where BMKG expects a shorter rainy season than normal", CX, FX("bmkg_shorter", "values.zones_shorter"), BMKG),
        ("bmkg_normal_amount", "Zones where it expects a normal amount of rain", CX, FX("bmkg_shorter", "values.zones_normal_amount"), BMKG),
        ("bmkg_begun", "Season zones that had entered the rainy season", CX, FX("bmkg_begun", "values.zones"), BMKG),
        ("bmkg_begun_date", "By when", CX, FX("bmkg_begun", "as_of"), BMKG),
        ("bmkg_begun_text", "BMKG's report, in the page's words", CX, FX("bmkg_begun", "claim"), BMKG),
        ("bmkg_until_text", "How long BMKG expects El Niño to last", CX, FX("bmkg_until_2027", "claim"), BMKG),
        ("bmkg_until_date", "The date of that statement", CX, FX("bmkg_until_2027", "as_of"), BMKG),
        ("outlook_issued", "When the study's onset outlook was issued", RG, "outlook.issued", STUDY),
        ("outlook_regencies", "Java's rice regencies in the outlook", RG, "outlook.regencies", STUDY),
        ("outlook_later", "Days later than usual the outlook puts the median regency's rains", RG, "outlook.median_days_later", STUDY),
        ("outlook_begun", "Regencies whose rains had begun on the study's rain record", RG, "outlook.begun", STUDY),
        ("rain_through", "The study's rain record runs to", RG, "outlook.rain_through", STUDY),
        ("latest_median_season", "The season with the latest median regency on the record", SUM, "outlook.beyond.record_median_regency.season", STUDY),
        ("latest_median_days", "Its median regency's rains, days later than usual", SUM, "outlook.beyond.record_median_regency.days", STUDY),
        ("out_nov", "Regencies whose central outlook date falls in November 2026", SUM, "outlook.beyond.central_by_month.2026-11", STUDY),
        ("out_dec", "… in December 2026", SUM, "outlook.beyond.central_by_month.2026-12", STUDY),
        ("out_jan", "… in January 2027", SUM, "outlook.beyond.central_by_month.2027-01", STUDY),
        ("out_feb", "… in February 2027", SUM, "outlook.beyond.central_by_month.2027-02", STUDY),
        ("g10_by", "The outlook is scored against the real rains by this date at the latest", CK, "earlier.G-K10.score_by", STUDY),
        ("normal_from", "The usual dates: each regency's own record from", SUM, "thresholds.climate_normal[0]", STUDY),
        ("normal_to", "… to", SUM, "thresholds.climate_normal[1]", STUDY),
    ],
    "5. Will rice cost more?": [
        ("mill_date", "Month of the mill-gate prices", CX, FX("mill_prices", "as_of"), BPS),
        ("mill_premium", "Premium rice at the mill, rupiah a kilogram", CX, FX("mill_prices", "values.premium_rp"), BPS),
        ("mill_premium_yoy", "Its change on a year earlier, percent", CX, FX("mill_prices", "values.premium_yoy_pct"), BPS),
        ("mill_medium", "Medium rice at the mill, rupiah a kilogram", CX, FX("mill_prices", "values.medium_rp"), BPS),
        ("mill_medium_yoy", "Its change on a year earlier, percent", CX, FX("mill_prices", "values.medium_yoy_pct"), BPS),
        ("price_ym", "Month of the world and wholesale prices compared", SR, "prices.latest_both.ym", "World Bank (Thai 5%, CC BY 4.0) at ECB rates; BPS wholesale"),
        ("world_rp", "World rice (Thai white, 5% broken) in rupiah a kilogram, before shipping and duty", SR, "prices.latest_both.world", "World Bank (CC BY 4.0) at the month's ECB rates"),
        ("wholesale_rp", "Wholesale rice in Indonesia, rupiah a kilogram", SR, "prices.latest_both.wholesale", BPS),
        ("world_ratio", "World rice in rupiah against Indonesia's wholesale price", SR, "prices.latest_both.ratio", "World Bank, ECB, BPS: the page's arithmetic"),
        ("world_yoy", "The world price in dollars against a year earlier", SR, "prices.world_yoy.change", "World Bank (CC BY 4.0)"),
        ("india_ban_d", "India bans exports of non-basmati white rice", SR, "policy_steps[kind=export_ban_india].d", OUT),
        ("india_lift_d", "India lifts the ban", SR, "policy_steps[kind=export_ban_india_lifted].d", OUT),
    ],
    "6. Do pumps, reserves and imports soften the blow?": [
        ("bulog_2023", "Rice held by Bulog in late September 2023, million tonnes", CX, FX("bulog_2023", "values.mt"), OUT),
        ("bulog_2023_date", "When", CX, FX("bulog_2023", "as_of"), OUT),
        ("reserve_jul", "The government rice reserve held by Bulog, July 2026, million tonnes (Indef's count)", CX, FX("reserve_2026", "values.jul_mt"), OUT),
        ("reserve_feb", "The same, February 2026", CX, FX("reserve_2026", "values.feb_mt"), OUT),
        ("stock_times", "Bulog's whole stock on 7 October 2026 against 27 September 2023 (times; the page's comparison)", CX, f"{FX('bulog_oct7', 'values.mt')} / {FX('bulog_2023', 'values.mt')}", OUT),
        ("bulog_oct", "Rice Bulog held on 7 October 2026, reserve and commercial stock, million tonnes (about)", CX, FX("bulog_oct7", "values.mt"), OUT),
        ("bulog_oct_date", "When", CX, FX("bulog_oct7", "as_of"), OUT),
        ("stock_to_may_text", "The agriculture minister on how long the rice in stock would last", CX, FX("stock_to_may", "claim"), OUT),
        ("stock_to_may_date", "When he said so", CX, FX("stock_to_may", "as_of"), OUT),
        ("imports_2023", "Rice imported in 2023, million tonnes", CX, FX("imports_2024", "values.mt_2023"), OUT),
        ("imports_2024", "Rice imported in 2024, million tonnes", CX, FX("imports_2024", "values.mt_2024"), OUT),
        ("imports_2025", "Rice imported in 2025, tonnes (BPS, all origins)", SR, "imports.total.2025", BPS),
        ("no_imports_text", "The government on imports in 2026", CX, FX("no_imports_2026", "claim"), OUT),
        ("selfsuff_date", "When self-sufficiency in rice was declared", CX, FX("selfsuff_declared", "as_of"), OUT),
        ("selfsuff_text", "The declaration", CX, FX("selfsuff_declared", "claim"), OUT),
        ("selfsuff_tests_text", "The National Food Agency's three tests", CX, FX("selfsuff_tests", "claim"), OUT),
        ("critic_tonnes", "Rice imported January–October 2025 by BPS's records, as critics cite them, tonnes", CX, FX("selfsuff_critic_imports", "values.tonnes"), OUT),
        ("critic_text", "The critics' point", CX, FX("selfsuff_critic_imports", "claim"), OUT),
        ("pumps", "Water pumps the agriculture ministry reports distributing in 2024", CX, FX("pumps_ministry", "values.pumps"), OUT),
        ("pumps_ha", "Hectares they irrigate, by the ministry's report", CX, FX("pumps_ministry", "values.ha"), OUT),
        ("pumps_ksp_text", "The President's staff office on where pumps went", CX, FX("pumps_ksp", "claim"), OUT),
    ],
    "7. Who loses?": [
        ("rainfed_share", "Share of Indonesia's rice fields that are rain-fed", CX, f"{FX('rainfed_area', 'values.rainfed_ha')} / {FX('rainfed_area', 'values.total_ha')}", OUT),
        ("rainfed_ha", "Rain-fed rice fields, hectares (agriculture ministry)", CX, FX("rainfed_area", "values.rainfed_ha"), OUT),
        ("rice_ha", "All rice fields, hectares", CX, FX("rainfed_area", "values.total_ha"), OUT),
        *[(f"j23_{k}", f"Rice production 2023, {k.replace('_', ' ').title()}, tonnes of grain", CX, FX("bps_java_2023", f"values.{k}"), BPS)
          for k in ("jakarta", "west_java", "central_java", "yogyakarta", "east_java", "banten", "indonesia")],
        *[(f"j24_{k}", f"Rice production 2024, {k.replace('_', ' ').title()}, tonnes of grain", CX, FX("bps_java_2024", f"values.{k}"), BPS)
          for k in ("jakarta", "west_java", "central_java", "yogyakarta", "east_java", "banten", "indonesia")],
        ("e3_n", "Provinces in the rain-fed test (January–April 2024)", CK, "new.E-3_2024.n", STUDY),
        ("e3_rho", "Its rank correlation (the test needed −0.3 or below for 'lost more')", CK, "new.E-3_2024.rho", STUDY),
        ("rainfed_year", "The year of the rain-fed shares by province", SR, "rainfed.share_years[0]", OUT),
        ("g6_rose", "Provinces where the rice crop was worth more than usual in 2024", CK, "earlier.G-K6.rose", STUDY),
        ("g6_measured", "Provinces measured", CK, "earlier.G-K6.measured", STUDY),
        ("g6_year", "The year", CK, "earlier.G-K6.event_year", STUDY),
        ("ntp_feb", "Food-crop farmers' terms of trade, February 2024 (2018 = 100)", CX, FX("ntp_2024", "values.feb"), BPS),
        ("ntp_may", "The same, May 2024", CX, FX("ntp_2024", "values.may"), BPS),
        ("ntp_sep26", "The same, September 2026", CX, FX("ntp_2026", "values.sep"), BPS),
        ("feb_2024_t", "Rice harvested in February 2024, tonnes of grain", SR, "harvest_monthly.points[ym=2024-02].t", BPS),
        ("apr_2024_t", "Rice harvested in April 2024, tonnes of grain", SR, "harvest_monthly.points[ym=2024-04].t", BPS),
        ("net_land", "Farm households with land that buy more rice than they sell, percent (2003 census)", CX, FX("net_buyers", "values.with_land_pct"), OUT),
        ("net_landless", "Farm households without land that do, percent (almost)", CX, FX("net_buyers", "values.landless_pct"), OUT),
        ("net_text", "Net buyers, in the source's terms", CX, FX("net_buyers", "claim"), OUT),
    ],
    "8. Can satellites watch the crop?": [
        ("imerg_text", "Rain from space against rain gauges over Indonesia", CX, FX("imerg_skill", "claim"), OUT),
        ("cloud_wet", "Share of Sentinel-2 pictures with under 30% cloud, December–March, over the radar study's regencies", SR, "radar.cloud.wet_usable", "Copernicus Sentinel-2 scene counts (Earth Search): the study's arithmetic"),
        ("cloud_dry", "The same, June–September", SR, "radar.cloud.dry_usable", "Copernicus Sentinel-2 scene counts (Earth Search): the study's arithmetic"),
        ("cloud_max", "The cloud limit for a usable picture, percent", SR, "radar.cloud.cloud_max_pct", STUDY),
        ("riice_lo", "Accuracy of radar rice maps at 13 sites in six Asian countries, lowest, percent", CX, FX("riice", "values.lo_pct"), OUT),
        ("riice_hi", "The same, highest", CX, FX("riice", "values.hi_pct"), OUT),
        ("riice_text", "The radar rice maps", CX, FX("riice", "claim"), OUT),
        ("radar_regencies", "Java regencies in the study's radar test", SR, "radar.regencies", STUDY),
        ("radar_lo", "Share of BPS's harvested area the radar found, 2023 (the lowest year)", SR, "radar.years[year=2023].found_share", STUDY),
        ("radar_hi", "The same, 2025 (the highest year)", SR, "radar.years[year=2025].found_share", STUDY),
        ("radar_cell", "Size of the radar study's cells, metres", SR, "radar.cell_m", STUDY),
        ("s1b_text", "Sentinel-1B lost", CX, FX("s1b_lost", "claim"), OUT),
        ("s1d_text", "Sentinel-1C and 1D", CX, FX("s1d_tandem", "claim"), OUT),
        ("thorp_points", "BPS survey points used as ground examples in a West Java study", CX, FX("thorp_labels", "values.points"), OUT),
        ("thorp_pct", "Its rice growth stages named correctly on test data, percent", CX, FX("thorp_labels", "values.test_pct"), OUT),
    ],
    "9. Are Java's rains arriving later over the decades?": [
        ("e4_value", "Trend in the start of Java's rains with El Niño (relative index) and the Dipole held fixed, days a decade", CK, "new.E-4.value", STUDY),
        ("e4_ci_lo", "Its 95% interval, the end furthest below zero", CK, "new.E-4.ci[0]", STUDY),
        ("e4_ci_hi", "Its 95% interval, the end nearest zero", CK, "new.E-4.ci[1]", STUDY),
        ("e4_n", "Seasons in that test", CK, "new.E-4.n", STUDY),
        ("e4_nodip", "The same trend with the Dipole left out, days a decade", CK, "new.E-4.without_dipole.value", STUDY),
        ("e4_nodip_lo", "Its interval, low end", CK, "new.E-4.without_dipole.ci[0]", STUDY),
        ("e4_nodip_hi", "Its interval, high end", CK, "new.E-4.without_dipole.ci[1]", STUDY),
        ("e4_touches", "Worked out with slightly different conventions, the interval touches zero", CK, "new.E-4.interval_touches_zero_elsewhere", STUDY),
        ("e4_detect_text", "What 45 seasons can detect (registered before the check ran)", MT, "explanations.E-4[2]", STUDY),
        ("oj_first", "First season of that test", SR, "onset_java.seasons[0].s", STUDY),
        ("oj_last", "Last season of that test", SR, "onset_java.seasons[-1].s", STUDY),
    ],
    "What this cannot tell you": [
        ("ksa_2018", "BPS's corrected rice production for 2018, million tonnes of grain", CX, FX("ksa_2018_cut", "values.mt_2018"), OUT),
        ("ksa_claimed", "What the agriculture ministry had claimed, million tonnes", CX, FX("ksa_2018_cut", "values.mt_claimed"), OUT),
        ("stock_text", "Stock figures differ by what they count", CX, FX("stock_national", "claim"), OUT),
        ("chirps_end_text", "The rain record's version 2 ends", CX, FX("chirps_v2_end", "claim"), OUT),
    ],
}


def claims_names():
    """The checks' names as the page gives them (claims.js NAME), so the pack and the page say the same."""
    js = (ROOT / CLAIMS).read_text()
    block = js[js.index("export const NAME = {"):]
    block = block[:block.index("};")]
    return dict(re.findall(r'"([A-Z]-[A-Z0-9_a-z-]+)":\s*"([^"]*)"', block))


def main():
    docs = {}
    figures = []
    for chapter, rows in FIGS.items():
        for fid, label, src, key, basis in rows:
            if src not in docs:
                docs[src] = json.loads((ROOT / src).read_text())
            value, _ = evaluate(docs[src], key)
            figures.append({"id": fid, "label": label, "value": value, "source": src, "key": key, "basis": basis, "chapter": chapter})
    ids = [f["id"] for f in figures]
    assert len(ids) == len(set(ids)), "two figures share an id"

    ck, names = docs.get(CK) or json.loads((ROOT / CK).read_text()), claims_names()
    checks = []
    for group, label in (("earlier", "the case's earlier checks"), ("new", "set before the 2026/27 season (spec/revamp-2026-10.md)")):
        for cid, c in ck[group].items():
            outcome = c.get("outcome")
            field = "outcome" if outcome else "status"
            checks.append({"id": cid, "what": names.get(cid, c.get("name", cid)), "group": label, "kind": c.get("kind"),
                           "status": c["status"], "outcome": outcome, "verdict": outcome or c["status"],
                           "result": c[field], "source": CK, "key": f"{group}.{cid}.{field}",
                           "record": {k: v for k, v in c.items() if k not in ("status", "outcome", "name", "kind", "coef")}})
    w = ck["watch"]
    checks.append({"id": "G-R10", "what": names.get("G-R10", "the daily watch"), "group": "the daily watch (ended; spec Amendment 1)",
                   "kind": "preregistration", "status": w["status"], "outcome": None, "verdict": w["status"], "result": w["status"],
                   "source": CK, "key": "watch.status", "record": {k: v for k, v in w.items() if k != "status"}})

    f24 = docs[SR]["national"]["falls"]["2024"]
    answer = (f"If this season follows the last one, partly later, partly less. In {f24['season'] + 1} the January–April harvest "
              f"fell by {round(abs(f24['jan_apr_change']) * 100)}%; counted over the crop year, October to September, the fall was "
              f"{abs(f24['crop_year_change']) * 100:.1f}%, and the rest of that crop year made up only about "
              f"{round(f24['rest_of_crop_year_made_up_share'] * 100)}% of the January–April shortfall.")
    pack = {
        "slug": "elnino", "dir": "el-nino-rice",
        "title": "El Niño is back. Will Indonesia's rice harvest shrink, or just arrive late?",
        "title_source": f"{PAGE}, QUESTION (the page's h1; the title stays, the owner's decision of 26 October 2026)",
        "question": "El Niño is back. Will Indonesia's rice harvest shrink, or just arrive late?",
        "question_source": "openstudy/src/data/cases.js, slug elnino (the register), and the page's h1",
        "answer": answer,
        "answer_source": (f"{PAGE}, STANDFIRST, its first two sentences, rebuilt here from series.json national.falls.2024 with the "
                          "page's own rounding. The register's answer in openstudy/src/data/cases.js still gives the case's "
                          "September 2026 answer (the 2023/24 harvest about 7 days late): it is not used here."),
        "key_syntax": "dots between names, [n] for a list item ([-1] the last), [field=value] for the list item whose field is "
                      "value, .length for a count, 'a / b' for a ratio of two record values",
        "word_rules": [
            "Name the El Niño index wherever a value is said: NOAA's official relative index, or the traditional one. "
            "'Record' or 'highest' only of the index on which it holds (the traditional weekly index).",
            "Never 'shortage', 'crisis' or 'failure' about national rice supply.",
            "BMKG's figures only as the page quotes them, in its words, with their dates.",
            "No retail prices (PIHPS forbids republishing).",
            "No collaborator named.",
            "The 2027 checks are not scored: say what will be checked and when, never a result.",
            "Every result within lib/claims.js and the spec's claim table, the failed and the cannot-tell ones too.",
            "Prices: world and domestic side by side, no split into causes; not 'prices are set at home'.",
        ],
        "figures": figures, "checks": checks,
        "not_for": [
            "A forecast of 2027's harvest: the study's harvest forecast did worse than a three-year average when tested on "
            "past years, so the page shows scenarios (arithmetic: a size, not a likelihood) and checks set for 2027.",
            "The study's onset outlook is a research test, not a forecast and not BMKG's: it extends a straight line past "
            "every season since 1981. It is scored against the real rains by 30 April 2027 at the latest.",
            "How much of a price rise comes from abroad: the study's split did not hold, so it cannot be told.",
            "BMKG's own record of when each season zone's rains began in past seasons: no public archive was found.",
            "Rice figures before 2018 were eye estimates; the harvest comparisons start in 2018.",
            "Who buys and who sells rice rests on the 2003 agricultural census, the latest such count found.",
            "Stock figures differ by what they count (the national stock, the government reserve, Bulog's whole stock).",
            "The rain-fed shares by province are from 2019.",
        ],
        "unsourced": [
            {"what": "Where in Indonesia El Niño bites hardest (south against north)", "why": "held back on the page: the saved text is a reconstruction, not the publisher's words (context_check.json regions_aldrian)"},
            {"what": "That dry-season rain follows El Niño closely and wet-season rain barely does", "why": "held back on the page (context_check.json hendon_seasons)"},
            {"what": "That mill-gate prices on Java sit above the retail ceiling", "why": "held back on the page: the saved copy was a robot check (context_check.json ceiling_2025)"},
            {"what": "That rice prices are 'set at home'", "why": "the claim table allows only 'world rice in rupiah costs a little over half the wholesale price'"},
            {"what": "BMKG's own El Niño index value (+2.63 for July–September, on BMKG's basis)", "why": "in summary.json, but the page does not quote it"},
            {"what": "Retail rice prices", "why": "PIHPS's terms forbid republishing; the page shows world, wholesale and mill-gate prices only"},
            {"what": "Whether the pumps or the reserves helped", "why": "checks set for 2026/27; where the pumps went has not been made public"},
            {"what": "Any 2027 result (the peak month, later or less, rain-fed provinces)", "why": "not scored until BPS publishes: about " +
             ", ".join(f"{MONTHS[int(docs[CK]['new'][k]['expected'][5:7]) - 1]} {docs[CK]['new'][k]['expected'][:4]}" for k in ("E-1a", "E-1b", "E-3_2027"))},
            {"what": "The daily watch on the rains", "why": "ended on 26 October 2026 (spec Amendment 1); its check was not run. Process, not story"},
        ],
        "assets": [
            "The Earth: NASA Blue Marble and Black Marble on the 3D stage (public domain), credited in type",
            "The Pacific's sea temperature against normal, weekly frames for 2026, 1997 and 2015: "
            f"{CASE}/web/public/data/hero/sst-*.png (NOAA NCEI OISST v2.1, doi 10.25921/RE9P-PT57, public domain; normal: NOAA PSL 1991–2020)",
            f"Java and Bali's rain against normal: {CASE}/web/public/data/hero/rain-*.png (CHIRPS, UC Santa Barbara Climate Hazards Center, public domain)",
            "Where rice grows: NESEA-Rice10 (doi 10.5281/zenodo.5645344, CC BY 4.0); regency boundaries: HDX COD-AB (OCHA; source BPS), CC BY-IGO",
            "World rice prices: World Bank Commodity Price Data (CC BY 4.0) at ECB reference rates",
            "Radar and optical pictures: contains modified Copernicus Sentinel data (Sentinel-1 via Microsoft Planetary Computer, CC BY 4.0; Sentinel-2 via Earth Search)",
            "BMKG's statements: quoted with 'Sumber: BMKG' and their dates, never drawn as data",
            "BPS web API: the end credits carry 'Layanan ini menggunakan API Badan Pusat Statistik (BPS)'",
        ],
    }
    (HERE / "material.json").write_text(json.dumps(pack, indent=1, ensure_ascii=False) + "\n")
    write_md(pack)
    print(f"  wrote material.json and material.md: {len(figures)} figures, {len(checks)} checks")


def show(v):
    if isinstance(v, float):
        return f"{v:,.2f}" if abs(v) >= 1000 else f"{v:.6g}"
    if isinstance(v, int) and not isinstance(v, bool) and abs(v) >= 10000:
        return f"{v:,}"
    s = json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict, bool)) else str(v)
    return s if len(s) <= 160 else s[:157] + "…"


def write_md(p):
    md = [f"# Video material: {p['title']}", "",
          f"Case `{CASE}`, at openstudy.id/elnino (one main page, story first, rebuilt in October 2026 around the owner's nine "
          "questions). Built by `pack.py` from the case's records; `verify.py elnino` checks every figure against its record. "
          "The script reads figures only by id.", "",
          "**Records** (paths from the repository root):", ""]
    md += [f"- `{r}`" for r in (CK, SR, RG, MT, CX, SUM)]
    md += ["", f"Key syntax: {p['key_syntax']}.", "",
           "## The question and the site's answer", "",
           f"**Question** ({p['question_source']}):", "", f"> {p['question']}", "",
           f"**Answer** ({p['answer_source']}):", "", f"> {p['answer']}", "",
           "## Word rules for this case", ""] + [f"- {r}" for r in p["word_rules"]] + [""]
    by = {}
    for f in p["figures"]:
        by.setdefault(f["chapter"], []).append(f)
    md += ["## Figures, by the page's chapters", ""]
    for chapter, rows in by.items():
        md += [f"### {chapter}", "", "| Id | What | Value | Record → key | Basis |", "| --- | --- | ---: | --- | --- |"]
        md += [f"| {f['id']} | {f['label']} | {show(f['value'])} | `{Path(f['source']).name}` → `{f['key']}` | {f['basis']} |" for f in rows]
        md.append("")
    md += ["## Checks", "", "What each may say is fixed in `lib/claims.js` and the spec's claim table; no check id, pass mark "
           "or tally is said in the video.", "", "| Id | Name on the page | Group | Verdict | Record |", "| --- | --- | --- | --- | --- |"]
    md += [f"| {c['id']} | {c['what']} | {c['group']} | {c['verdict']} | {show(c['record'])} |" for c in p["checks"]]
    md += ["", "## What the video must not be used for", ""] + [f"- {x}" for x in p["not_for"]]
    md += ["", "## Not in the records, or held back: never narrated", ""] + [f"- **{u['what']}**: {u['why']}." for u in p["unsourced"]]
    md += ["", "## Assets and credits", ""] + [f"- {a}" for a in p["assets"]]
    (HERE / "material.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
