# Video material: El Niño is back. Will Indonesia's rice harvest shrink, or just arrive late?

Case `cases/el-nino-rice`, at openstudy.id/elnino (one main page, story first, rebuilt in October 2026 around the owner's nine questions). Built by `pack.py` from the case's records; `verify.py elnino` checks every figure against its record. The script reads figures only by id.

**Records** (paths from the repository root):

- `cases/el-nino-rice/web/src/data/revamp/checks.json`
- `cases/el-nino-rice/web/src/data/revamp/series.json`
- `cases/el-nino-rice/web/src/data/revamp/regencies.json`
- `cases/el-nino-rice/web/src/data/revamp/meta.json`
- `cases/el-nino-rice/web/src/data/revamp/context.json`
- `cases/el-nino-rice/web/src/data/summary.json`

Key syntax: dots between names, [n] for a list item ([-1] the last), [field=value] for the list item whose field is value, .length for a count, 'a / b' for a ratio of two record values.

## The question and the site's answer

**Question** (openstudy/src/data/cases.js, slug elnino (the register), and the page's h1):

> El Niño is back. Will Indonesia's rice harvest shrink, or just arrive late?

**Answer** (cases/el-nino-rice/web/src/pages/index.astro, STANDFIRST, its first two sentences, rebuilt here from series.json national.falls.2024 with the page's own rounding. The register's answer in openstudy/src/data/cases.js still gives the case's September 2026 answer (the 2023/24 harvest about 7 days late): it is not used here.):

> If this season follows the last one, partly later, partly less. In 2024 the January–April harvest fell by 15%; counted over the crop year, October to September, the fall was 4.9%, and the rest of that crop year made up only about 20% of the January–April shortfall.

## Word rules for this case

- Name the El Niño index wherever a value is said: NOAA's official relative index, or the traditional one. 'Record' or 'highest' only of the index on which it holds (the traditional weekly index).
- Never 'shortage', 'crisis' or 'failure' about national rice supply.
- BMKG's figures only as the page quotes them, in its words, with their dates.
- No retail prices (PIHPS forbids republishing).
- No collaborator named.
- The 2027 checks are not scored: say what will be checked and when, never a result.
- Every result within lib/claims.js and the spec's claim table, the failed and the cannot-tell ones too.
- Prices: world and domestic side by side, no split into causes; not 'prices are set at home'.

## Figures, by the page's chapters

### the window

| Id | What | Value | Record → key | Basis |
| --- | --- | ---: | --- | --- |
| win_from | First year of the data window (the page's 'data … to …' line) | 1981 | `meta.json` → `window.from` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| win_to | Last month of the data window | 2026-10 | `meta.json` → `window.to` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| harv_first | First month of BPS's monthly harvest series | 2018-01 | `series.json` → `harvest_monthly.points[0].ym` | statistics: BPS, as the case's pipeline reads them |

### 1. How strong is this El Niño?

| Id | What | Value | Record → key | Basis |
| --- | --- | ---: | --- | --- |
| relative_text | What NOAA's official index is, and since when | Since 1 February 2026 NOAA's official El Niño index has been a relative one: the sea temperature of the Niño 3.4 box minus the average over the whole tropics. | `context.json` → `facts[id=noaa_relative].claim` | outside source, quoted and checked word for word in context.json |
| roni_2026 | NOAA's official relative index, July–September 2026, °C | 1.69 | `context.json` → `facts[id=roni_jas].values.jas_2026` | outside source, quoted and checked word for word in context.json |
| roni_1997 | The same, July–September 1997, °C | 1.84 | `context.json` → `facts[id=roni_jas].values.jas_1997` | outside source, quoted and checked word for word in context.json |
| roni_2015 | The same, July–September 2015, °C | 1.54 | `context.json` → `facts[id=roni_jas].values.jas_2015` | outside source, quoted and checked word for word in context.json |
| roni_2023 | The same, July–September 2023, °C | 0.79 | `context.json` → `facts[id=roni_jas].values.jas_2023` | outside source, quoted and checked word for word in context.json |
| roni_rank | Rank of July–September 2026 among every July–September on the relative index | 2 | `series.json` → `enso_seasonal.relative_jas_rank_2026` | NOAA's El Niño and Dipole indices, as the case's pipeline reads them |
| roni_first | First year of the relative index | 1950 | `series.json` → `enso_seasonal.relative_jas_first` | NOAA's El Niño and Dipole indices, as the case's pipeline reads them |
| roni_above_n | July–Septembers that stood higher than 2026's on the relative index | 1 | `series.json` → `enso_seasonal.relative_jas_above_2026.length` | NOAA's El Niño and Dipole indices, as the case's pipeline reads them |
| roni_above | The one that did | 1997 | `series.json` → `enso_seasonal.relative_jas_above_2026[0]` | NOAA's El Niño and Dipole indices, as the case's pipeline reads them |
| weekly_v | NOAA's traditional weekly Niño 3.4, the latest week, °C | 3.4 | `series.json` → `enso_weekly.latest.v` | NOAA's El Niño and Dipole indices, as the case's pipeline reads them |
| weekly_d | The week it was centred on | 2026-10-28 | `series.json` → `enso_weekly.latest.d` | NOAA's El Niño and Dipole indices, as the case's pipeline reads them |
| weekly_v_before | The same index, the week before the latest, °C | 3.4 | `series.json` → `enso_weekly.years.2026[-2].v` | NOAA's El Niño and Dipole indices, as the case's pipeline reads them |
| weekly_d_before | The week it was centred on | 2026-10-21 | `series.json` → `enso_weekly.years.2026[-2].d` | NOAA's El Niño and Dipole indices, as the case's pipeline reads them |
| weekly_read | When the study read NOAA's weekly table | 2026-11-07 | `context.json` → `facts[id=weekly_oct].source_date` | NOAA's El Niño and Dipole indices, as the case's pipeline reads them |
| roni_aso_2026 | NOAA's official relative index, August–October 2026, °C | 1.97 | `context.json` → `facts[id=roni_aso].values.aso_2026` | outside source, quoted and checked word for word in context.json |
| roni_aso_1997 | The same, August–October 1997, °C | 2.07 | `context.json` → `facts[id=roni_aso].values.aso_1997` | outside source, quoted and checked word for word in context.json |
| roni_aso_2015 | The same, August–October 2015, °C | 1.8 | `context.json` → `facts[id=roni_aso].values.aso_2015` | outside source, quoted and checked word for word in context.json |
| roni_aso_2023 | The same, August–October 2023, °C | 1.04 | `context.json` → `facts[id=roni_aso].values.aso_2023` | outside source, quoted and checked word for word in context.json |
| weekly_record | Whether that week is the highest on the weekly index | true | `series.json` → `enso_weekly.record` | NOAA's El Niño and Dipole indices, as the case's pipeline reads them |
| weekly_first | First week of the weekly index | 1981-09-02 | `series.json` → `enso_weekly.first` | NOAA's El Niño and Dipole indices, as the case's pipeline reads them |
| weekly_prev | The highest week before 2026, °C | 3 | `series.json` → `enso_weekly.previous_max.v` | NOAA's El Niño and Dipole indices, as the case's pipeline reads them |
| weekly_prev_d | Its week | 2015-11-18 | `series.json` → `enso_weekly.previous_max.d` | NOAA's El Niño and Dipole indices, as the case's pipeline reads them |
| noaa_chance | NOAA's chance that October–December 2026 reaches the threshold on its official index, percent | 83 | `context.json` → `facts[id=noaa_historic].values.chance_ond_pct` | outside source, quoted and checked word for word in context.json |
| noaa_threshold | That threshold, °C (stronger than any El Niño since 1950) | 2.5 | `context.json` → `facts[id=noaa_historic].values.threshold_c` | outside source, quoted and checked word for word in context.json |
| noaa_date | When NOAA said so | 2026-10-08 | `context.json` → `facts[id=noaa_historic].as_of` | outside source, quoted and checked word for word in context.json |
| noaa_text | NOAA's statement | NOAA puts an 83% chance on October–December reaching +2.5 °C or more on its official index, which would make it stronger than any El Niño since 1950. | `context.json` → `facts[id=noaa_historic].claim` | outside source, quoted and checked word for word in context.json |
| noaa_until_text | How long NOAA expects it to last | NOAA expects a strong to very strong El Niño to last through January–March 2027. | `context.json` → `facts[id=noaa_status].claim` | outside source, quoted and checked word for word in context.json |
| iod_text | The Indian Ocean Dipole and Indonesia's rain | In a positive Dipole, which usually peaks in September–November, the sea west of Indonesia is cooler than normal and Indonesia tends to be drier. 1994 and 19… | `context.json` → `facts[id=iod_drier].claim` | outside source, quoted and checked word for word in context.json |
| iod_trigger_text | El Niño can start a positive Dipole | El Niño's own winds can start a positive Dipole, as they did in 1997. | `context.json` → `facts[id=iod_trigger].claim` | outside source, quoted and checked word for word in context.json |
| iod_date | When Australia's Bureau of Meteorology called the Dipole neutral | 2026-10-22 | `context.json` → `facts[id=iod_bom].as_of` | outside source, quoted and checked word for word in context.json |
| iod_weeks | Weeks in a row the weekly Dipole values had been above the positive threshold | 6 | `context.json` → `facts[id=iod_bom].values.weeks` | outside source, quoted and checked word for word in context.json |
| iod_bom_text | The Bureau's call | On 22 October 2026 the Bureau called the Indian Ocean Dipole neutral, although its weekly values had been above the positive threshold for six weeks in a row. | `context.json` → `facts[id=iod_bom].claim` | outside source, quoted and checked word for word in context.json |
| iod_expect_text | What the Bureau expects next | It expects a positive Dipole to develop and last into early summer, though its strength is uncertain. | `context.json` → `facts[id=iod_bom_expect].claim` | outside source, quoted and checked word for word in context.json |

### 2. How does it reach the rice fields?

| Id | What | Value | Record → key | Basis |
| --- | --- | ---: | --- | --- |
| walker_text | The loop of air over Indonesia | Indonesia sits under the rising, rainy side of the great loop of air along the equator that climate scientists call the Walker circulation. | `context.json` → `facts[id=walker_rising].claim` | outside source, quoted and checked word for word in context.json |
| naylor_months | How far El Niño can delay the start of the monsoon rains, months | 2 | `context.json` → `facts[id=naylor_delay].values.months` | outside source, quoted and checked word for word in context.json |
| naylor_delay_text | El Niño delays the rains and the main harvest | El Niño can delay the start of the monsoon rains by as much as two months, which postpones the main rice harvest. | `context.json` → `facts[id=naylor_delay].claim` | outside source, quoted and checked word for word in context.json |
| naylor_planting_text | When Java's main crop is planted in a normal year | In years without El Niño or La Niña, Java's main rice crop is planted between late October and early December. | `context.json` → `facts[id=naylor_planting].claim` | outside source, quoted and checked word for word in context.json |
| bmkg_rule_text | BMKG's rule for the start of the rainy season | BMKG dates the start of the rainy season to the first ten-day period (a dasarian) with at least 50 mm of rain, followed by the next two. | `context.json` → `facts[id=bmkg_onset_rule].claim` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_mm | Rain in one ten-day period (dasarian) that can start the season, mm | 50 | `context.json` → `facts[id=bmkg_onset_rule].values.mm` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| seasons | Seasons in the study's record of when Java's rains began | 45 | `series.json` → `mechanism.seasons.length` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| first_season | The first of them | 1981 | `series.json` → `mechanism.seasons[0].s` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| last_season | The last of them | 2025 | `series.json` → `mechanism.seasons[-1].s` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| slope | Days later Java's rains begin for each degree of July–September Niño 3.4 (NOAA PSL's traditional index) | 24.54 | `series.json` → `mechanism.slope` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| g1_share | Share of Java's rice regencies where the same pattern holds | 0.979 | `checks.json` → `earlier.G-K1.regency_share` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| g1_regencies | Java's rice regencies in that test | 96 | `checks.json` → `earlier.G-K1.regencies` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |

### 3. Less rice, or later rice?

| Id | What | Value | Record → key | Basis |
| --- | --- | ---: | --- | --- |
| f24_janapr | January–April 2024 production against January–April 2023 | -0.147497 | `series.json` → `national.falls.2024.jan_apr_change` | statistics: BPS, as the case's pipeline reads them |
| f24_year | Production in the whole of 2024 against 2023 | -0.01553 | `series.json` → `national.falls.2024.whole_year_change` | statistics: BPS, as the case's pipeline reads them |
| f24_back | Share of the January–April 2024 fall that May–December made up | 0.7479 | `series.json` → `national.falls.2024.recovered_share` | statistics: BPS, as the case's pipeline reads them |
| f24_season | The late season before it | 2023 | `series.json` → `national.falls.2024.season` | statistics: BPS, as the case's pipeline reads them |
| f20_janapr | January–April 2020 production against January–April 2019 | -0.159067 | `series.json` → `national.falls.2020.jan_apr_change` | statistics: BPS, as the case's pipeline reads them |
| f20_year | Production in the whole of 2020 against 2019 | 0.00083 | `series.json` → `national.falls.2020.whole_year_change` | statistics: BPS, as the case's pipeline reads them |
| f20_season | The late season before it | 2019 | `series.json` → `national.falls.2020.season` | statistics: BPS, as the case's pipeline reads them |
| apr_mar_2018 | April 2018's production against March 2018's (times; above 1, April was the bigger month) | 0.785597 | `series.json` → `harvest_monthly.points[ym=2018-04].t / harvest_monthly.points[ym=2018-03].t` | statistics: BPS, as the case's pipeline reads them |
| apr_mar_2019 | April 2019's production against March 2019's (times; above 1, April was the bigger month) | 0.974751 | `series.json` → `harvest_monthly.points[ym=2019-04].t / harvest_monthly.points[ym=2019-03].t` | statistics: BPS, as the case's pipeline reads them |
| apr_mar_2020 | April 2020's production against March 2020's (times; above 1, April was the bigger month) | 1.54977 | `series.json` → `harvest_monthly.points[ym=2020-04].t / harvest_monthly.points[ym=2020-03].t` | statistics: BPS, as the case's pipeline reads them |
| apr_mar_2021 | April 2021's production against March 2021's (times; above 1, April was the bigger month) | 0.803493 | `series.json` → `harvest_monthly.points[ym=2021-04].t / harvest_monthly.points[ym=2021-03].t` | statistics: BPS, as the case's pipeline reads them |
| apr_mar_2022 | April 2022's production against March 2022's (times; above 1, April was the bigger month) | 0.81114 | `series.json` → `harvest_monthly.points[ym=2022-04].t / harvest_monthly.points[ym=2022-03].t` | statistics: BPS, as the case's pipeline reads them |
| apr_mar_2023 | April 2023's production against March 2023's (times; above 1, April was the bigger month) | 0.712379 | `series.json` → `harvest_monthly.points[ym=2023-04].t / harvest_monthly.points[ym=2023-03].t` | statistics: BPS, as the case's pipeline reads them |
| apr_mar_2024 | April 2024's production against March 2024's (times; above 1, April was the bigger month) | 1.56827 | `series.json` → `harvest_monthly.points[ym=2024-04].t / harvest_monthly.points[ym=2024-03].t` | statistics: BPS, as the case's pipeline reads them |
| apr_mar_2025 | April 2025's production against March 2025's (times; above 1, April was the bigger month) | 1.00074 | `series.json` → `harvest_monthly.points[ym=2025-04].t / harvest_monthly.points[ym=2025-03].t` | statistics: BPS, as the case's pipeline reads them |
| apr_mar_2026 | April 2026's production against March 2026's (times; above 1, April was the bigger month) | 0.876374 | `series.json` → `harvest_monthly.points[ym=2026-04].t / harvest_monthly.points[ym=2026-03].t` | statistics: BPS, as the case's pipeline reads them |
| yield_23 | Rice harvested per hectare, 2023, quintals (100 kg) of grain | 52.85 | `context.json` → `facts[id=bps_yield_2023].values.yield` | statistics: BPS, as the case's pipeline reads them |
| yield_24 | The same, 2024 | 52.9 | `context.json` → `facts[id=bps_yield_2024].values.yield` | statistics: BPS, as the case's pipeline reads them |
| area_23 | Rice area harvested, 2023, hectares | 10,213,705.17 | `context.json` → `facts[id=bps_yield_2023].values.area_ha` | statistics: BPS, as the case's pipeline reads them |
| area_24 | The same, 2024 | 10,046,135.47 | `context.json` → `facts[id=bps_yield_2024].values.area_ha` | statistics: BPS, as the case's pipeline reads them |
| jan_apr_2026 | January–April 2026 production against January–April 2025 | 0.001182 | `series.json` → `national.years[year=2026].jan_apr_change` | statistics: BPS, as the case's pipeline reads them |
| pot_date | When BPS published its projection for October–November 2026 | 2026-10-01 | `context.json` → `facts[id=bps_potential_2026].as_of` | statistics: BPS, as the case's pipeline reads them |
| sep26_release | When BPS published September 2026's production as measured | 2026-11-02 | `context.json` → `facts[id=bps_sep_2026_release].source_date` | statistics: BPS, as the case's pipeline reads them |
| sep26_mt | Production, September 2026, million tonnes of grain (BPS's release) | 4.88 | `context.json` → `facts[id=bps_sep_2026_release].values.sep_2026_mt` | statistics: BPS, as the case's pipeline reads them |
| sep25_mt | Production, September 2025, million tonnes of grain (the same release) | 5.97 | `context.json` → `facts[id=bps_sep_2026_release].values.sep_2025_mt` | statistics: BPS, as the case's pipeline reads them |
| sep26_fall | September 2026's production below September 2025's, percent (the same release) | 18.29 | `context.json` → `facts[id=bps_sep_2026_release].values.fall_pct` | statistics: BPS, as the case's pipeline reads them |
| sep26_t | Production, September 2026, tonnes of grain (BPS's monthly table) | 4,877,505 | `series.json` → `harvest_monthly.points[ym=2026-09].t` | statistics: BPS, as the case's pipeline reads them |
| sep26_potential | Whether September 2026 is still a projection in the monthly table | false | `series.json` → `harvest_monthly.points[ym=2026-09].potential` | statistics: BPS, as the case's pipeline reads them |
| jan_apr_2023_t | January–April 2023 production, tonnes of grain | 22,546,386 | `series.json` → `national.years[year=2023].jan_apr_t` | statistics: BPS, as the case's pipeline reads them |
| jan_apr_2024_t | January–April 2024 production, tonnes of grain | 19,220,854 | `series.json` → `national.years[year=2024].jan_apr_t` | statistics: BPS, as the case's pipeline reads them |
| pot26_oct | BPS's projection, October 2026, tonnes of grain | 3,997,367 | `context.json` → `facts[id=bps_potential_2026].values.oct` | statistics: BPS, as the case's pipeline reads them |
| pot26_nov | The same, November 2026 | 2,838,264 | `context.json` → `facts[id=bps_potential_2026].values.nov` | statistics: BPS, as the case's pipeline reads them |
| act25_sep | Production, September 2025, tonnes of grain | 5,969,147.26 | `context.json` → `facts[id=bps_sepnov_2025].values.sep` | statistics: BPS, as the case's pipeline reads them |
| act25_oct | The same, October 2025 | 4,738,398.46 | `context.json` → `facts[id=bps_sepnov_2025].values.oct` | statistics: BPS, as the case's pipeline reads them |
| act25_nov | The same, November 2025 | 3,195,693.55 | `context.json` → `facts[id=bps_sepnov_2025].values.nov` | statistics: BPS, as the case's pipeline reads them |
| g4_years | The simple rule the study's forecast lost to: the average of the last … years | 3 | `checks.json` → `earlier.G-K4.climatology_years` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| g2_shift_weeks | The study's check of the 2023/24 harvest: how much later the main harvest came, the regencies' median, weeks | 1.01 | `checks.json` → `earlier.G-K2.median_shift_weeks` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| g2_weeks_needed | The shift that check required, weeks | 2 | `checks.json` → `earlier.G-K2.weeks_needed` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| scen_like24 | January–April 2027 if it fell as January–April 2024 did, tonnes of grain (a scenario) | 20,764,535 | `series.json` → `national.scenarios.rows[like=2024].jan_apr_t` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| scen_like20 | January–April 2027 if it fell as January–April 2020 did (a scenario) | 20,482,723 | `series.json` → `national.scenarios.rows[like=2020].jan_apr_t` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| scen_from | January–April 2026, tonnes of grain | 24,357,140 | `series.json` → `national.scenarios.from_t` | statistics: BPS, as the case's pipeline reads them |
| scen_from_year | The year the scenarios start from | 2026 | `series.json` → `national.scenarios.from_year` | statistics: BPS, as the case's pipeline reads them |
| e1a_when | When the 2027 peak-month check is expected to be scored (BPS's first release with April 2027 measured) | 2027-06 | `checks.json` → `new.E-1a.expected` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e1a_needs | The month the 2027 peak-month check needs measured | 2027-04 | `checks.json` → `new.E-1a.needs_month` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e1b_when | When the 2027 later-or-less check is expected to be scored (BPS's first release with December 2027 measured; Amendment 2) | 2028-02 | `checks.json` → `new.E-1b.expected` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e1b_needs | The month that check needs measured | 2027-12 | `checks.json` → `new.E-1b.needs_month` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e1b_amended | When the check was amended (spec Amendment 2) | 2026-11-08 | `checks.json` → `new.E-1b.amended` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e1b_ref_year | The check's reference year: January–April and May–December 2027 are set against this year's | 2025 | `checks.json` → `new.E-1b.reference_year` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e1b_pass_share | Its pass mark: the share of January–April's shortfall that May–December must bring back | 0.5 | `checks.json` → `new.E-1b.pass_share` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e1b_short_from | The shortfall's months: from | 1 | `checks.json` → `new.E-1b.shortfall_months[0]` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e1b_short_to | The shortfall's months: to | 4 | `checks.json` → `new.E-1b.shortfall_months[1]` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e1b_back_from | The months that bring it back: from | 5 | `checks.json` → `new.E-1b.made_up_months[0]` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e1b_back_to | The months that bring it back: to | 12 | `checks.json` → `new.E-1b.made_up_months[1]` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| ref25_janapr_t | January–April 2025 production, tonnes of grain (the check's reference) | 24,328,375 | `series.json` → `national.years[year=2025].jan_apr_t` | statistics: BPS, as the case's pipeline reads them |
| ref25_maydec_t | May–December 2025 production, tonnes of grain (the check's reference) | 35,878,725 | `series.json` → `national.years[year=2025].may_dec_t` | statistics: BPS, as the case's pipeline reads them |
| fao_share | Share of the 1997/98 fall in paddy that came from area left unplanted after the late rains, percent (more than) | 90 | `context.json` → `facts[id=fao_1998].values.share_pct` | outside source, quoted and checked word for word in context.json |
| fao_text | 1997/98, in FAO and WFP's words | In 1997/98, planting was delayed by up to two months, and over 90% of the fall in paddy came from the area left unplanted after the late rains. | `context.json` → `facts[id=fao_1998].claim` | outside source, quoted and checked word for word in context.json |

### 4. When will the rains reach my regency?

| Id | What | Value | Record → key | Basis |
| --- | --- | ---: | --- | --- |
| bmkg_zones | BMKG's season zones in Indonesia | 699 | `context.json` → `facts[id=bmkg_699].values.zones` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_zom_text | What a season zone is | BMKG's season zone (ZOM) is an area whose average rainfall has a clear wet and dry season. A zone is not a regency: one zone can cover several regencies, and… | `context.json` → `facts[id=bmkg_zom].claim` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_late | Season zones where BMKG expects the rains to start later than normal | 529 | `context.json` → `facts[id=bmkg_late].values.zones_late` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_late_land | Their share of Indonesia's land, percent | 61.08 | `context.json` → `facts[id=bmkg_late].values.land_pct` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_late_date | The date of that outlook | 2026-09-22 | `context.json` → `facts[id=bmkg_late].as_of` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_nov | Zones expected to enter the rainy season in November 2026 | 185 | `context.json` → `facts[id=bmkg_when].values.nov` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_dec | Zones expected to enter it in December 2026 | 266 | `context.json` → `facts[id=bmkg_when].values.dec` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_when_date | The date of that statement | 2026-10-02 | `context.json` → `facts[id=bmkg_when].as_of` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_shorter | Zones where BMKG expects a shorter rainy season than normal | 482 | `context.json` → `facts[id=bmkg_shorter].values.zones_shorter` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_normal_amount | Zones where it expects a normal amount of rain | 510 | `context.json` → `facts[id=bmkg_shorter].values.zones_normal_amount` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_begun | Season zones that had entered the rainy season | 59 | `context.json` → `facts[id=bmkg_begun].values.zones` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_begun_date | By when | 2026-10-31 | `context.json` → `facts[id=bmkg_begun].as_of` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_begun_text | BMKG's report, in the page's words | By 31 October 2026 only 59 season zones (8.4% of the country) had entered the rainy season. On Java, only a small part of Bogor had. | `context.json` → `facts[id=bmkg_begun].claim` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_until_text | How long BMKG expects El Niño to last | BMKG expects El Niño to last until early 2027. | `context.json` → `facts[id=bmkg_until_2027].claim` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| bmkg_until_date | The date of that statement | 2026-10-02 | `context.json` → `facts[id=bmkg_until_2027].as_of` | BMKG, quoted by hand in its own words with the date (its terms forbid scraping), checked in context.json |
| outlook_issued | When the study's onset outlook was issued | 2026-09-25 | `regencies.json` → `outlook.issued` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| outlook_regencies | Java's rice regencies in the outlook | 96 | `regencies.json` → `outlook.regencies` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| outlook_later | Days later than usual the outlook puts the median regency's rains | 51.8 | `regencies.json` → `outlook.median_days_later` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| outlook_begun | Regencies whose rains had begun on the study's rain record | 0 | `regencies.json` → `outlook.begun` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| rain_through | The study's rain record runs to | 2026-10-31 | `regencies.json` → `outlook.rain_through` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| latest_median_season | The season with the latest median regency on the record | 1994 | `summary.json` → `outlook.beyond.record_median_regency.season` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| latest_median_days | Its median regency's rains, days later than usual | 42.1 | `summary.json` → `outlook.beyond.record_median_regency.days` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| out_nov | Regencies whose central outlook date falls in November 2026 | 13 | `summary.json` → `outlook.beyond.central_by_month.2026-11` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| out_dec | … in December 2026 | 37 | `summary.json` → `outlook.beyond.central_by_month.2026-12` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| out_jan | … in January 2027 | 42 | `summary.json` → `outlook.beyond.central_by_month.2027-01` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| out_feb | … in February 2027 | 4 | `summary.json` → `outlook.beyond.central_by_month.2027-02` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| g10_by | The outlook is scored against the real rains by this date at the latest | 2027-04-30 | `checks.json` → `earlier.G-K10.score_by` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| normal_from | The usual dates: each regency's own record from | 1991 | `summary.json` → `thresholds.climate_normal[0]` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| normal_to | … to | 2020 | `summary.json` → `thresholds.climate_normal[1]` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |

### 5. Will rice cost more?

| Id | What | Value | Record → key | Basis |
| --- | --- | ---: | --- | --- |
| mill_date | Month of the mill-gate prices | 2026-09 | `context.json` → `facts[id=mill_prices].as_of` | statistics: BPS, as the case's pipeline reads them |
| mill_premium | Premium rice at the mill, rupiah a kilogram | 15,185 | `context.json` → `facts[id=mill_prices].values.premium_rp` | statistics: BPS, as the case's pipeline reads them |
| mill_premium_yoy | Its change on a year earlier, percent | 10.52 | `context.json` → `facts[id=mill_prices].values.premium_yoy_pct` | statistics: BPS, as the case's pipeline reads them |
| mill_medium | Medium rice at the mill, rupiah a kilogram | 14,018 | `context.json` → `facts[id=mill_prices].values.medium_rp` | statistics: BPS, as the case's pipeline reads them |
| mill_medium_yoy | Its change on a year earlier, percent | 4.72 | `context.json` → `facts[id=mill_prices].values.medium_yoy_pct` | statistics: BPS, as the case's pipeline reads them |
| price_ym | Month of the world and wholesale prices compared | 2026-09 | `series.json` → `prices.latest_both.ym` | World Bank (Thai 5%, CC BY 4.0) at ECB rates; BPS wholesale |
| world_rp | World rice (Thai white, 5% broken) in rupiah a kilogram, before shipping and duty | 8,552.00 | `series.json` → `prices.latest_both.world` | World Bank (CC BY 4.0) at the month's ECB rates |
| wholesale_rp | Wholesale rice in Indonesia, rupiah a kilogram | 14,992.00 | `series.json` → `prices.latest_both.wholesale` | statistics: BPS, as the case's pipeline reads them |
| world_ratio | World rice in rupiah against Indonesia's wholesale price | 0.57 | `series.json` → `prices.latest_both.ratio` | World Bank, ECB, BPS: the page's arithmetic |
| world_yoy | The world price in dollars against a year earlier | 0.2888 | `series.json` → `prices.world_yoy.change` | World Bank (CC BY 4.0) |
| india_ban_d | India bans exports of non-basmati white rice | 2023-07-20 | `series.json` → `policy_steps[kind=export_ban_india].d` | outside source, quoted and checked word for word in context.json |
| india_lift_d | India lifts the ban | 2024-09-28 | `series.json` → `policy_steps[kind=export_ban_india_lifted].d` | outside source, quoted and checked word for word in context.json |

### 6. Do pumps, reserves and imports soften the blow?

| Id | What | Value | Record → key | Basis |
| --- | --- | ---: | --- | --- |
| bulog_2023 | Rice held by Bulog in late September 2023, million tonnes | 1.7 | `context.json` → `facts[id=bulog_2023].values.mt` | outside source, quoted and checked word for word in context.json |
| bulog_2023_date | When | 2023-09-27 | `context.json` → `facts[id=bulog_2023].as_of` | outside source, quoted and checked word for word in context.json |
| reserve_jul | The government rice reserve held by Bulog, July 2026, million tonnes (Indef's count) | 5.4 | `context.json` → `facts[id=reserve_2026].values.jul_mt` | outside source, quoted and checked word for word in context.json |
| reserve_feb | The same, February 2026 | 3.53 | `context.json` → `facts[id=reserve_2026].values.feb_mt` | outside source, quoted and checked word for word in context.json |
| stock_times | Bulog's whole stock on 7 October 2026 against 27 September 2023 (times; the page's comparison) | 2.64706 | `context.json` → `facts[id=bulog_oct7].values.mt / facts[id=bulog_2023].values.mt` | outside source, quoted and checked word for word in context.json |
| bulog_oct | Rice Bulog held on 7 October 2026, reserve and commercial stock, million tonnes (about) | 4.5 | `context.json` → `facts[id=bulog_oct7].values.mt` | outside source, quoted and checked word for word in context.json |
| bulog_oct_date | When | 2026-10-07 | `context.json` → `facts[id=bulog_oct7].as_of` | outside source, quoted and checked word for word in context.json |
| stock_to_may_text | The agriculture minister on how long the rice in stock would last | In June 2026 the agriculture minister said the rice in stock would last until May 2027. | `context.json` → `facts[id=stock_to_may].claim` | outside source, quoted and checked word for word in context.json |
| stock_to_may_date | When he said so | 2026-06-23 | `context.json` → `facts[id=stock_to_may].as_of` | outside source, quoted and checked word for word in context.json |
| imports_2023 | Rice imported in 2023, million tonnes | 3.06 | `context.json` → `facts[id=imports_2024].values.mt_2023` | outside source, quoted and checked word for word in context.json |
| imports_2024 | Rice imported in 2024, million tonnes | 4.52 | `context.json` → `facts[id=imports_2024].values.mt_2024` | outside source, quoted and checked word for word in context.json |
| imports_2025 | Rice imported in 2025, tonnes (BPS, all origins) | 450,734.00 | `series.json` → `imports.total.2025` | statistics: BPS, as the case's pipeline reads them |
| no_imports_text | The government on imports in 2026 | The government says no rice for consumption will be imported in 2026. | `context.json` → `facts[id=no_imports_2026].claim` | outside source, quoted and checked word for word in context.json |
| selfsuff_date | When self-sufficiency in rice was declared | 2026-01-07 | `context.json` → `facts[id=selfsuff_declared].as_of` | outside source, quoted and checked word for word in context.json |
| selfsuff_text | The declaration | President Prabowo declared rice self-sufficiency on 7 January 2026. | `context.json` → `facts[id=selfsuff_declared].claim` | outside source, quoted and checked word for word in context.json |
| selfsuff_tests_text | The National Food Agency's three tests | The National Food Agency gave three tests: no rice for consumption imported in 2025, production above consumption, and Bulog's stock above 3 million tonnes a… | `context.json` → `facts[id=selfsuff_tests].claim` | outside source, quoted and checked word for word in context.json |
| critic_tonnes | Rice imported January–October 2025 by BPS's records, as critics cite them, tonnes | 364,300 | `context.json` → `facts[id=selfsuff_critic_imports].values.tonnes` | outside source, quoted and checked word for word in context.json |
| critic_text | The critics' point | Critics point to BPS's own records: 364,300 tonnes of rice imported in January–October 2025, though not medium rice, while the government said it issued no i… | `context.json` → `facts[id=selfsuff_critic_imports].claim` | outside source, quoted and checked word for word in context.json |
| pumps | Water pumps the agriculture ministry reports distributing in 2024 | 27,548 | `context.json` → `facts[id=pumps_ministry].values.pumps` | outside source, quoted and checked word for word in context.json |
| pumps_ha | Hectares they irrigate, by the ministry's report | 275,480 | `context.json` → `facts[id=pumps_ministry].values.ha` | outside source, quoted and checked word for word in context.json |
| pumps_ksp_text | The President's staff office on where pumps went | The President's staff office found pumps sent to places with almost no rice fields, such as the highlands of Temanggung. | `context.json` → `facts[id=pumps_ksp].claim` | outside source, quoted and checked word for word in context.json |

### 7. Who loses?

| Id | What | Value | Record → key | Basis |
| --- | --- | ---: | --- | --- |
| rainfed_share | Share of Indonesia's rice fields that are rain-fed | 0.409366 | `context.json` → `facts[id=rainfed_area].values.rainfed_ha / facts[id=rainfed_area].values.total_ha` | outside source, quoted and checked word for word in context.json |
| rainfed_ha | Rain-fed rice fields, hectares (agriculture ministry) | 3,055,487 | `context.json` → `facts[id=rainfed_area].values.rainfed_ha` | outside source, quoted and checked word for word in context.json |
| rice_ha | All rice fields, hectares | 7,463,948 | `context.json` → `facts[id=rainfed_area].values.total_ha` | outside source, quoted and checked word for word in context.json |
| j23_jakarta | Rice production 2023, Jakarta, tonnes of grain | 2,674.28 | `context.json` → `facts[id=bps_java_2023].values.jakarta` | statistics: BPS, as the case's pipeline reads them |
| j23_west_java | Rice production 2023, West Java, tonnes of grain | 9,140,039.20 | `context.json` → `facts[id=bps_java_2023].values.west_java` | statistics: BPS, as the case's pipeline reads them |
| j23_central_java | Rice production 2023, Central Java, tonnes of grain | 9,084,107.53 | `context.json` → `facts[id=bps_java_2023].values.central_java` | statistics: BPS, as the case's pipeline reads them |
| j23_yogyakarta | Rice production 2023, Yogyakarta, tonnes of grain | 534,113.69 | `context.json` → `facts[id=bps_java_2023].values.yogyakarta` | statistics: BPS, as the case's pipeline reads them |
| j23_east_java | Rice production 2023, East Java, tonnes of grain | 9,710,661.33 | `context.json` → `facts[id=bps_java_2023].values.east_java` | statistics: BPS, as the case's pipeline reads them |
| j23_banten | Rice production 2023, Banten, tonnes of grain | 1,686,483.29 | `context.json` → `facts[id=bps_java_2023].values.banten` | statistics: BPS, as the case's pipeline reads them |
| j23_indonesia | Rice production 2023, Indonesia, tonnes of grain | 53,980,993.19 | `context.json` → `facts[id=bps_java_2023].values.indonesia` | statistics: BPS, as the case's pipeline reads them |
| j24_jakarta | Rice production 2024, Jakarta, tonnes of grain | 2,306.54 | `context.json` → `facts[id=bps_java_2024].values.jakarta` | statistics: BPS, as the case's pipeline reads them |
| j24_west_java | Rice production 2024, West Java, tonnes of grain | 8,626,879.91 | `context.json` → `facts[id=bps_java_2024].values.west_java` | statistics: BPS, as the case's pipeline reads them |
| j24_central_java | Rice production 2024, Central Java, tonnes of grain | 8,891,297.05 | `context.json` → `facts[id=bps_java_2024].values.central_java` | statistics: BPS, as the case's pipeline reads them |
| j24_yogyakarta | Rice production 2024, Yogyakarta, tonnes of grain | 452,831.77 | `context.json` → `facts[id=bps_java_2024].values.yogyakarta` | statistics: BPS, as the case's pipeline reads them |
| j24_east_java | Rice production 2024, East Java, tonnes of grain | 9,270,435.29 | `context.json` → `facts[id=bps_java_2024].values.east_java` | statistics: BPS, as the case's pipeline reads them |
| j24_banten | Rice production 2024, Banten, tonnes of grain | 1,550,623.46 | `context.json` → `facts[id=bps_java_2024].values.banten` | statistics: BPS, as the case's pipeline reads them |
| j24_indonesia | Rice production 2024, Indonesia, tonnes of grain | 53,142,726.94 | `context.json` → `facts[id=bps_java_2024].values.indonesia` | statistics: BPS, as the case's pipeline reads them |
| e3_n | Provinces in the rain-fed test (January–April 2024) | 34 | `checks.json` → `new.E-3_2024.n` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e3_rho | Its rank correlation (the test needed −0.3 or below for 'lost more') | 0.22 | `checks.json` → `new.E-3_2024.rho` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| rainfed_year | The year of the rain-fed shares by province | 2019 | `series.json` → `rainfed.share_years[0]` | outside source, quoted and checked word for word in context.json |
| g6_rose | Provinces where the rice crop was worth more than usual in 2024 | 22 | `checks.json` → `earlier.G-K6.rose` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| g6_measured | Provinces measured | 25 | `checks.json` → `earlier.G-K6.measured` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| g6_year | The year | 2024 | `checks.json` → `earlier.G-K6.event_year` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| ntp_feb | Food-crop farmers' terms of trade, February 2024 (2018 = 100) | 120.3 | `context.json` → `facts[id=ntp_2024].values.feb` | statistics: BPS, as the case's pipeline reads them |
| ntp_may | The same, May 2024 | 104.63 | `context.json` → `facts[id=ntp_2024].values.may` | statistics: BPS, as the case's pipeline reads them |
| ntp_sep26 | The same, September 2026 | 119.24 | `context.json` → `facts[id=ntp_2026].values.sep` | statistics: BPS, as the case's pipeline reads them |
| feb_2024_t | Rice harvested in February 2024, tonnes of grain | 2,409,080 | `series.json` → `harvest_monthly.points[ym=2024-02].t` | statistics: BPS, as the case's pipeline reads them |
| apr_2024_t | Rice harvested in April 2024, tonnes of grain | 9,340,068 | `series.json` → `harvest_monthly.points[ym=2024-04].t` | statistics: BPS, as the case's pipeline reads them |
| net_land | Farm households with land that buy more rice than they sell, percent (2003 census) | 65 | `context.json` → `facts[id=net_buyers].values.with_land_pct` | outside source, quoted and checked word for word in context.json |
| net_landless | Farm households without land that do, percent (almost) | 90 | `context.json` → `facts[id=net_buyers].values.landless_pct` | outside source, quoted and checked word for word in context.json |
| net_text | Net buyers, in the source's terms | About 65% of farm households with land, and almost 90% of those without, buy more rice than they sell. These figures come from the 2003 Agricultural Census, … | `context.json` → `facts[id=net_buyers].claim` | outside source, quoted and checked word for word in context.json |

### 8. Can satellites watch the crop?

| Id | What | Value | Record → key | Basis |
| --- | --- | ---: | --- | --- |
| imerg_text | Rain from space against rain gauges over Indonesia | Over Indonesia, NASA's IMERG rain estimates agree with rain gauges fairly well month by month (correlations of 0.62–0.79) but weakly day by day (0.39–0.44), … | `context.json` → `facts[id=imerg_skill].claim` | outside source, quoted and checked word for word in context.json |
| cloud_wet | Share of Sentinel-2 pictures with under 30% cloud, December–March, over the radar study's regencies | 0.067 | `series.json` → `radar.cloud.wet_usable` | Copernicus Sentinel-2 scene counts (Earth Search): the study's arithmetic |
| cloud_dry | The same, June–September | 0.532 | `series.json` → `radar.cloud.dry_usable` | Copernicus Sentinel-2 scene counts (Earth Search): the study's arithmetic |
| cloud_max | The cloud limit for a usable picture, percent | 30 | `series.json` → `radar.cloud.cloud_max_pct` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| riice_lo | Accuracy of radar rice maps at 13 sites in six Asian countries, lowest, percent | 85 | `context.json` → `facts[id=riice].values.lo_pct` | outside source, quoted and checked word for word in context.json |
| riice_hi | The same, highest | 95 | `context.json` → `facts[id=riice].values.hi_pct` | outside source, quoted and checked word for word in context.json |
| riice_text | The radar rice maps | Radar mapped 1.6 million hectares of rice at 13 sites in six Asian countries with 85–95% accuracy. | `context.json` → `facts[id=riice].claim` | outside source, quoted and checked word for word in context.json |
| radar_regencies | Java regencies in the study's radar test | 6 | `series.json` → `radar.regencies` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| radar_lo | Share of BPS's harvested area the radar found, 2023 (the lowest year) | 0.253 | `series.json` → `radar.years[year=2023].found_share` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| radar_hi | The same, 2025 (the highest year) | 0.35 | `series.json` → `radar.years[year=2025].found_share` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| radar_cell | Size of the radar study's cells, metres | 100 | `series.json` → `radar.cell_m` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| s1b_text | Sentinel-1B lost | Sentinel-1B stopped delivering radar data after a fault on 23 December 2021, leaving one satellite to cover the same ground. | `context.json` → `facts[id=s1b_lost].claim` | outside source, quoted and checked word for word in context.json |
| s1d_text | Sentinel-1C and 1D | Sentinel-1C and Sentinel-1D now fly in tandem on opposite sides of the globe. | `context.json` → `facts[id=s1d_tandem].claim` | outside source, quoted and checked word for word in context.json |
| thorp_points | BPS survey points used as ground examples in a West Java study | 21,696 | `context.json` → `facts[id=thorp_labels].values.points` | outside source, quoted and checked word for word in context.json |
| thorp_pct | Its rice growth stages named correctly on test data, percent | 75.9 | `context.json` → `facts[id=thorp_labels].values.test_pct` | outside source, quoted and checked word for word in context.json |

### 9. Are Java's rains arriving later over the decades?

| Id | What | Value | Record → key | Basis |
| --- | --- | ---: | --- | --- |
| e4_value | Trend in the start of Java's rains with El Niño (relative index) and the Dipole held fixed, days a decade | -3.81 | `checks.json` → `new.E-4.value` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e4_ci_lo | Its 95% interval, the end furthest below zero | -7.48 | `checks.json` → `new.E-4.ci[0]` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e4_ci_hi | Its 95% interval, the end nearest zero | -0.14 | `checks.json` → `new.E-4.ci[1]` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e4_n | Seasons in that test | 45 | `checks.json` → `new.E-4.n` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e4_nodip | The same trend with the Dipole left out, days a decade | 0.89 | `checks.json` → `new.E-4.without_dipole.value` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e4_nodip_lo | Its interval, low end | -3.06 | `checks.json` → `new.E-4.without_dipole.ci[0]` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e4_nodip_hi | Its interval, high end | 4.85 | `checks.json` → `new.E-4.without_dipole.ci[1]` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e4_touches | Worked out with slightly different conventions, the interval touches zero | true | `checks.json` → `new.E-4.interval_touches_zero_elsewhere` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| e4_detect_text | What 45 seasons can detect (registered before the check ran) | Forty-five seasons can detect only a drift faster than about 4 days a decade. | `meta.json` → `explanations.E-4[2]` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| oj_first | First season of that test | 1981 | `series.json` → `onset_java.seasons[0].s` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |
| oj_last | Last season of that test | 2025 | `series.json` → `onset_java.seasons[-1].s` | the study's own analysis (the case's pipeline and spec/revamp-2026-10.md), from CHIRPS rain, NOAA's indices and BPS's harvests |

### What this cannot tell you

| Id | What | Value | Record → key | Basis |
| --- | --- | ---: | --- | --- |
| ksa_2018 | BPS's corrected rice production for 2018, million tonnes of grain | 56.54 | `context.json` → `facts[id=ksa_2018_cut].values.mt_2018` | outside source, quoted and checked word for word in context.json |
| ksa_claimed | What the agriculture ministry had claimed, million tonnes | 83.03 | `context.json` → `facts[id=ksa_2018_cut].values.mt_claimed` | outside source, quoted and checked word for word in context.json |
| stock_text | Stock figures differ by what they count | Stock figures differ by what they count: the national stock of 12.529 million tonnes at the start of 2026 included Bulog's government reserve of 3.248 millio… | `context.json` → `facts[id=stock_national].claim` | outside source, quoted and checked word for word in context.json |
| chirps_end_text | The rain record's version 2 ends | Production of version 2 of CHIRPS ends after December 2026, and its makers ask users to move to version 3, the version of the rain record from space used here. | `context.json` → `facts[id=chirps_v2_end].claim` | outside source, quoted and checked word for word in context.json |

## Checks

What each may say is fixed in `lib/claims.js` and the spec's claim table; no check id, pass mark or tally is said in the video.

| Id | Name on the page | Group | Verdict | Record |
| --- | --- | --- | --- | --- |
| G-K0 | Our rain record against BMKG's dates | the case's earlier checks | pending | {"normal_within_one_dasarian": 0.721, "zones": 165} |
| G-K1 | El Niño delays Java's rains | the case's earlier checks | pass | {"rho": 0.674, "rho_needed": 0.5, "loyo_gain": 0.254, "loyo_needed": 0.2, "regency_share": 0.979, "regency_share_needed": 0.6, "regencies": 96, "seasons": 45} |
| G-K2 | The 2023/24 harvest came later | the case's earlier checks | fail | {"median_shift_weeks": 1.01, "later_count": 51, "regencies": 57, "weeks_needed": 2.0, "share_needed": 0.6, "share_reached": 0.228, "rho": 0.13} |
| G-K3a | Later rains, less harvested area | the case's earlier checks | fail | {"pct_per_10d": 0.426, "mark_pct_per_10d": 0.5} |
| G-K3b | Rain-fed regencies lose more | the case's earlier checks | disclosed | {"mde_pct": 2.0} |
| G-K4 | The harvest forecast beats the average | the case's earlier checks | fail | {"skill": -0.4, "skill_needed": 0.2, "climatology_years": 3} |
| G-K5 | World prices explain the price rise | the case's earlier checks | fail | {"elasticity": 0.0431, "band": 0.1, "months_within": 2, "test_months": 24} |
| G-K6 | Rain-fed farmers' crop is worth less | the case's earlier checks | fail | {"event_year": 2024, "rose": 22, "measured": 25, "irrigated_median": 0.1137, "rainfed_median": 0.062} |
| G-K7 | The effect survives other causes | the case's earlier checks | pending | {} |
| G-K8 | Pumps soften the dry season | the case's earlier checks | pending | {} |
| G-K9 | Reserves soften the price rise | the case's earlier checks | pending | {} |
| G-K10 | This season's onset outlook | the case's earlier checks | pending | {"score_by": "2027-04-30", "added": "2026-09-26"} |
| E-1a | Does the 2027 harvest peak move to April? | set before the 2026/27 season (spec/revamp-2026-10.md) | pending | {"needs_month": "2027-04", "expected": "2027-06"} |
| E-1b | 2027: later, or less? | set before the 2026/27 season (spec/revamp-2026-10.md) | pending | {"needs_month": "2027-12", "expected": "2028-02", "amended": "2026-11-08", "reference_year": 2025, "shortfall_months": [1, 4], "made_up_months": [5, 12], "pa… |
| E-3_2027 | Do rain-fed provinces lose more in 2027? | set before the 2026/27 season (spec/revamp-2026-10.md) | pending | {"needs_month": "2027-04", "expected": "2028-08"} |
| E-3_2024 | Did rain-fed provinces lose more in 2024? | set before the 2026/27 season (spec/revamp-2026-10.md) | No sign | {"rho": 0.22, "n": 34, "ci": [-0.132, 0.522], "rainfed_source": "Kementerian Pertanian (Pusdatin), Statistik Lahan Pertanian 2015-2019: paddy land and irriga… |
| E-4 | Are Java's rains drifting over the decades? | set before the 2026/27 season (spec/revamp-2026-10.md) | Earlier | {"value": -3.81, "ci": [-7.48, -0.14], "half_width": 3.67, "n": 45, "roni_days_per_degree": 14.1, "dmi_days_per_degree": 33.8, "resid_sd_days": 15.9, "tradit… |
| G-R10 | Rain dates called early hold up | the daily watch (ended; spec Amendment 1) | not_run | {"ended": "2026-10-26", "last_run": "2026-10-20", "calls": 1, "units": 119, "min_regencies": 60} |

## What the video must not be used for

- A forecast of 2027's harvest: the study's harvest forecast did worse than a three-year average when tested on past years, so the page shows scenarios (arithmetic: a size, not a likelihood) and checks set for 2027.
- The study's onset outlook is a research test, not a forecast and not BMKG's: it extends a straight line past every season since 1981. It is scored against the real rains by 30 April 2027 at the latest.
- How much of a price rise comes from abroad: the study's split did not hold, so it cannot be told.
- BMKG's own record of when each season zone's rains began in past seasons: no public archive was found.
- Rice figures before 2018 were eye estimates; the harvest comparisons start in 2018.
- Who buys and who sells rice rests on the 2003 agricultural census, the latest such count found.
- Stock figures differ by what they count (the national stock, the government reserve, Bulog's whole stock).
- The rain-fed shares by province are from 2019.

## Not in the records, or held back: never narrated

- **Where in Indonesia El Niño bites hardest (south against north)**: held back on the page: the saved text is a reconstruction, not the publisher's words (context_check.json regions_aldrian).
- **That dry-season rain follows El Niño closely and wet-season rain barely does**: held back on the page (context_check.json hendon_seasons).
- **That mill-gate prices on Java sit above the retail ceiling**: held back on the page: the saved copy was a robot check (context_check.json ceiling_2025).
- **That rice prices are 'set at home'**: the claim table allows only 'world rice in rupiah costs a little over half the wholesale price'.
- **BMKG's own El Niño index value (+2.63 for July–September, on BMKG's basis)**: in summary.json, but the page does not quote it.
- **Retail rice prices**: PIHPS's terms forbid republishing; the page shows world, wholesale and mill-gate prices only.
- **Whether the pumps or the reserves helped**: checks set for 2026/27; where the pumps went has not been made public.
- **Any 2027 result (the peak month, later or less, rain-fed provinces)**: not scored until BPS publishes: about June 2027, February 2028, August 2028.
- **The daily watch on the rains**: ended on 26 October 2026 (spec Amendment 1); its check was not run. Process, not story.

## Assets and credits

- The Earth: NASA Blue Marble and Black Marble on the 3D stage (public domain), credited in type
- The Pacific's sea temperature against normal, weekly frames for 2026, 1997 and 2015: cases/el-nino-rice/web/public/data/hero/sst-*.png (NOAA NCEI OISST v2.1, doi 10.25921/RE9P-PT57, public domain; normal: NOAA PSL 1991–2020)
- Java and Bali's rain against normal: cases/el-nino-rice/web/public/data/hero/rain-*.png (CHIRPS, UC Santa Barbara Climate Hazards Center, public domain)
- Where rice grows: NESEA-Rice10 (doi 10.5281/zenodo.5645344, CC BY 4.0); regency boundaries: HDX COD-AB (OCHA; source BPS), CC BY-IGO
- World rice prices: World Bank Commodity Price Data (CC BY 4.0) at ECB reference rates
- Radar and optical pictures: contains modified Copernicus Sentinel data (Sentinel-1 via Microsoft Planetary Computer, CC BY 4.0; Sentinel-2 via Earth Search)
- BMKG's statements: quoted with 'Sumber: BMKG' and their dates, never drawn as data
- BPS web API: the end credits carry 'Layanan ini menggunakan API Badan Pusat Statistik (BPS)'
