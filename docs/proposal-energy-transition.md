# Indonesia's energy transition, measured from space and open data: a study proposal

*Draft 1.1, 9 October 2026. Data availability verified on 8–9 October 2026 by real requests to each
source; the sample values below are what those requests returned. The research behind this plan is
in `docs/energy-transition/research/`.*

## In short

Several indices already score Indonesia's energy transition. Almost all of them score the country
as a whole. The only ones that go down to provinces, by CELIOS, measure readiness (village
programmes, solar street lights, local government capacity) rather than results. They are built
from BPS village records that BPS sells and that cannot be republished, so no one else can rerun
them.

This study measures what has actually happened, province by province:
- clean power built;
- coal burned, including the captive coal plants that power nickel smelters. ESDM counts their
  capacity, but no one reports their output;
- people connected;
- how much each region depends on fossil revenue.

It uses only data anyone can download and republish: satellite measurements and free official
statistics. Where official figures and independent evidence both exist, it checks one against the
other. The code and the derived data are published.

**The plan, in five phases:**

0. **Freeze before looking:** the indicators, weights, checks and pass marks are fixed and dated
   before any index or check is computed.
1. **The open record:** a province-by-year table for 2015–2025 from BPS, ESDM, PLN, the Ministry
   of Finance and open trackers.
2. **Satellite layers:** NO2 over every large coal plant and smelter park, night lights, the
   footprint of coal and nickel mines, gas flaring, and solar farms.
3. **The index:** three pillars (clean power built, fossil burning, access), plus exposure to
   fossil revenue shown beside them, not mixed in.
4. **Checks:** whether the satellite layers measure what they claim, and whether the ranking
   survives other reasonable weights.

## 1. Why this is worth doing

- **The transition happens in places, but is scored for the nation.** Coal plants stand in Banten
  and East Java, captive coal in Central Sulawesi and North Maluku, coal mines in Kalimantan and
  South Sumatra, and most solar on rooftops in West Java. A national score cannot show where things
  move.
- **The official figures disagree, by definition.**
  - ESDM puts renewables at 15.75% of primary energy and 16.3% of electricity in 2025, above the
    electricity plan's 15.9% target.
  - Ember puts clean sources at 18.09% of generation in 2024, excluding captive plants.
  - IESR puts renewables at 11.5% of on-grid generation in 2024.

  No one sets these side by side and explains the gaps in public.
- **The fastest-growing part is the least reported.** Captive coal at industrial parks appears in
  ESDM's statistics only as capacity. In 2024 that was 5,715 MW of non-PLN coal in Central Sulawesi
  and 5,490 MW in North Maluku. Their output is reported nowhere, and Ember's generation data leave
  them out. Satellites can see them: in August 2025 the air over the Morowali nickel park held about
  eleven times the NO2 of the air around it (section 3).
- **It can be rerun by anyone.** Every input is free and republishable, and nothing comes from
  paid microdata.

## 2. What is already known

| Who, what | Unit | What it measures | Data | What it leaves open |
|---|---|---|---|---|
| WEF Energy Transition Index 2026 | Country | System performance (60%) and readiness (40%), 44 indicators | Partly licensed (IEA, Enerdata) and an executive survey | National only. Indonesia is 54th of 120, score 57.8 (performance 68.5, readiness 41.8) |
| BNEF Climatescope 2025 | Country | Attractiveness for clean-power investment | BNEF proprietary databases | National only |
| World Bank RISE | Country | Policies on paper | Legal review, expert questionnaires | Measures rules, not results |
| Climate Action Tracker; CCPI | Country | Emissions path and policy against a fair share | Modelling; expert panel | National; emissions only |
| IESR, Transition Readiness Framework (IETO 2026) | Country, by sector | Low, medium or high on 11 readiness variables | Desk research, survey, interviews | Ratings, not a measured index; national |
| Bappenas Green Economy Index | Country | Green economy; energy is two indicators | Ministry data | Energy is a small part |
| CELIOS: Energy Transition Readiness Index 2024; Village ETRI 2026 (with Greenpeace); Energy Vulnerability Index 2026 | Village, regency, province | Readiness proxies: village solar and biogas, credit, local government capacity; vulnerability | BPS Podes village records, sold through Silastik and covered by a use agreement; no data or code released | Readiness, not results; every three years (Podes cycle); not reproducible |
| CREA, NOx hotspots across Indonesia (Aug 2026) | 29 sources | NOx emissions from TROPOMI, flux-divergence method, 2018–2025 | Open satellite data | One release; emissions only; dataset licence not stated |
| CREA and GEM, captive coal (Jan 2026) | Plant | Captive coal capacity and its health cost | GEM tracker | Capacity, not operation |
| Global Energy Monitor trackers | Plant, mine | Registers: capacity, status, owner, location | Open (CC BY 4.0) | No output or operation |
| Ember yearly electricity data | Country | Generation by fuel | Open (CC BY 4.0) | National; excludes captive plants; about 18 months' lag |

**What this study adds:**
- results rather than readiness;
- provinces, and regencies where the data allow;
- independence from the figures it checks;
- open inputs and published code.

It does not replace the scorecards. National comparisons with other countries remain theirs, and
readiness remains CELIOS's question. One output sets our results beside CELIOS's provincial
readiness scores (D-1), which neither study can do alone.

## 3. Data, as verified

**Official statistics and trackers:**

| Indicator | Source | Unit | Years | Access and terms | Verified sample |
|---|---|---|---|---|---|
| Electricity distributed | BPS web API, var 859 | Province | 2014–2024 (10 years) | Free key; non-commercial use; each page must show "Layanan ini menggunakan API Badan Pusat Statistik (BPS)" | 2024: Indonesia 306,219 GWh; West Java 61,637; East Kalimantan 5,948; Central Sulawesi 1,805 |
| Population, GDP by industry (mining share) | BPS web API (vars used in the GDP case) | Province | 2010–2025 | As above | In use in the GDP case |
| Installed capacity by plant type, PLN and non-PLN, including captive plants (IUPTLS); sales; customers; electrification ratio | ESDM, Statistik Ketenagalistrikan 2024 (PDF, 80 pages) | Province; some provinces share a row | Editions 2006–2024 | Copyright notice, no licence | 2024 national capacity 100,649 MW: PLN 47,409, non-PLN 53,240. Non-PLN coal: Central Sulawesi 5,715 MW, North Maluku 5,490 MW |
| Renewable capacity by technology; EV chargers | ESDM, HEESI 2025 (PDF, 172 pages) | Province | 2025 (editions back to 2010) | Copyright notice, no licence | 4,778 public EV chargers (SPKLU) and 1,936 battery-swap stations |
| Planned additions by province and project | RUPTL 2025–2034 (PDF, 1,253 pages) | Province, project | 2025–2034 | Government document | 69.5 GW in the higher-renewables scenario (ARED); 52.8 GW in the base scenario |
| National renewable share | ESDM press release, 9 Jan 2026 | Country | 2025 | Public | 15.75% of primary energy; 16.3% of electricity, against a 15.9% target |
| Generation by fuel | Ember yearly release (June 2026) | Country | 2000–2024 | CC BY 4.0 | 2024: coal 61.48%, clean 18.09%, wind and solar 0.49%, solar 0.36% |
| Power plants with location, capacity, owner and modelled output | Climate TRACE API v6 (v5.11.0, Sept 2026) | Plant | Modelled to 2026 | CC BY 4.0 | 182 Indonesian power assets. Coal-burning assets total about 56 GW, against GEM's 60.6 GW operating. Captive plants included, such as Weda Bay (2,260 MW) and Sulawesi Labota at Morowali. Paiton: 4,825 MW, 20.6 TWh modelled |
| Coal power capacity by status | GEM Global Coal Plant Tracker summary (July 2026) | Country | — | CC BY 4.0 | Operating 60,610 MW; construction 5,270; pre-construction 13,080 |
| Coal mine capacity | GEM Global Coal Mine Tracker summary (Aug 2026) | Province | — | CC BY 4.0 | Operating, Mt a year: East Kalimantan 383, South Kalimantan 198, Central Kalimantan 144, South Sumatra 100 |
| Plants, small and rooftop solar, mining permits with commodity, electrification | ESDM One Map geoportal (ArcGIS REST) | Facility, province | Layer dates 2020–2026 | Open service, no licence stated | Service list returned: power plants, PLTS under 10 MW, rooftop PV, electrification ratio and others |
| Fossil revenue sharing (DBH oil, gas, coal and minerals) | Ministry of Finance, DJPK TKDD and APBD portals | Province, regency | 2011–2027 | CSV export; copyright notice | **Not yet verified from here:** the request from this laptop timed out, as it did in the research. To test from the research VM |

**Satellite and derived layers:**

| Layer | Source | Resolution | Years | Terms | Verified sample |
|---|---|---|---|---|---|
| Tropospheric NO2 | TROPOMI monthly means, KNMI/TEMIS v1.0 | 0.125° (about 14 km), monthly | May 2018 – Sept 2026 | © KNMI/TEMIS; terms to confirm | August 2025, source vs ring 60–100 km out, 10¹³ molecules/cm²: Morowali nickel park 450 vs 40; Suralaya 695 vs 116; Paiton 532 vs 68; Jakarta 1,109 vs 144; Weda Bay 76 vs 37 |
| Night lights | NASA Black Marble, already processed monthly for 514 regencies in the night-lights case, with gas flares masked | Regency | 2012 – July 2026 | NASA open data | Ledger runs to July 2026 |
| Mine footprints | Xu et al. 2026, mining and reclamation time series | Polygon, 30 m | 1985–2022 | CC BY 4.0 | 74,726 polygons worldwide, 32.8 MB |
| Solar farms | TransitionZero Solar Asset Mapper | Polygon, 10 m | Q1 2024 (latest public release) | CC BY-NC 4.0 | Analysis polygons, 5.0 MB |
| Gas flaring | World Bank Global Flaring and Methane Reduction partnership | Flare site | 2012–2025 | Excel; licence of the 2025 files to confirm | Two 2012–2025 workbooks listed: by flare site, and by country |

**Gaps and breaks, stated before any result:**
- **No official coal production by province or company since August 2025,** when ESDM closed its
  mining-statistics portal (MODI). Its replacement shows no public production data. GEM's mine
  capacity and the mine footprints stand in.
- **Captive power output is reported nowhere.** NO2 and plant capacity are the only measures.
- **Most of Indonesia's solar is rooftop,** below what satellites resolve. Official capacity is
  used for solar, and satellites check only solar farms.
- **No electricity sales by regency.** Electricity indicators are provincial.
- **Four Papua provinces were created in 2022.** Older tables do not separate them; trends use the
  34 earlier provinces.
- **Some provinces share a row** in ESDM and PLN tables: Riau and Riau Islands; Jambi, Bengkulu
  and South Sumatra; Central Java and Yogyakarta.
- **NO2 at 14 km cannot separate a power plant from a smelter or a city beside it.** It measures
  how much more NO2 sits over a source than around it, not its emissions.
- **Government sources show copyright notices but no licences.** Copyright Law 28/2014, article
  43(b), allows reproducing government works unless they are declared protected. The study
  publishes derived figures with sources and links, and does not republish the documents.

**Seen before the checks were written, and disclosed:**
- the August 2025 NO2 samples above;
- the WEF, Ember, ESDM, GEM and Climate TRACE figures in this section;
- CREA's published list of 29 sources;
- the research reports' summaries of CELIOS's indices.

No index value and no check has been computed.

## 4. Approach

- **Phase 0, freeze.** Indicators, transformations, weights, the source list for NO2, checks and
  pass marks are written into the pipeline's configuration and committed with hashes before any
  comparison runs.
- **Phase 1, the open record.**
  - A province-by-year table, 2015–2025.
  - Capacity by plant type, PLN and non-PLN, comes from the Statistik Ketenagalistrikan editions
    for 2015–2024, read from their PDFs. Renewable capacity for 2025 comes from HEESI.
  - Electricity distributed and population come from the BPS API, fossil revenue from DJPK, and
    plant locations and owners from Climate TRACE. GEM's summaries are cross-checks.
  - Plants are counted in the province where they stand, not where their power is used. Java's
    grid shares plants across provinces, and the pages say so.
- **Phase 2, satellite layers.**
  - **NO2 at sources.**
    - The list: every coal-burning plant of 300 MW or more in Climate TRACE, plus the nickel parks.
    - For each source and month: the highest value in the 3×3 cells around it, minus the median of
      the ring 60–100 km out.
    - Annual means are taken from months with data, and change is measured from 2019 to 2025.
  - **Night lights.** From the night-lights case: province sums per person, with flares masked.
  - **Mines.** Xu et al. polygons within Indonesia, split into coal and nickel by overlap with
    ESDM's permit areas, which carry the commodity. Area is measured by province and year to 2022.
  - **Flaring.** World Bank site volumes, assigned to provinces; offshore flares go to the nearest
    province.
  - **Solar farms.** TZ-SAM polygons within Indonesia, by province, with estimated capacity.
- **Phase 3, the index.**
  - **A. Clean power built:**
    - renewable capacity per 1,000 people;
    - its share of the province's capacity, including non-PLN;
    - its growth since 2019.
  - **B. Fossil burning** (lower is better):
    - coal capacity per 1,000 people, captive included;
    - its growth since 2019;
    - the change in NO2 over the province's large sources since 2019;
    - flared gas.
  - **C. Access:**
    - electrification ratio;
    - electricity distributed per person.
  - **Scoring.** Each indicator is scaled across provinces from 0 to 100, after capping the
    extremes at the 5th and 95th percentiles. Indicators are averaged with equal weights within a
    pillar, and the overall score averages A, C and the inverse of B.
  - **Exposure (shown beside the index, not inside it):**
    - natural-resource revenue sharing from oil, gas, coal and minerals, as a share of the
      province's and its regencies' revenue;
    - mining's share of provincial GDP;
    - coal mine capacity.
- **Phase 4, checks.** G-1 to G-8 below, then the descriptive comparisons D-1 and D-2.
- **Phase 5, publish.** The three standard pages, the derived data and the code.

## 5. Pre-registered checks

Thresholds are fixed in Phase 0, with these reasons. A failed check is published as failed, and
what it rules out is said plainly.

- **G-1, NO2 sees the large sources.** Sources are coal-burning plants or parks of 1,000 MW or
  more, operating before 2023. Each passes if its 2023–2025 mean at the source exceeds its
  surrounding ring by at least 30%. The check passes if at least 80% of sources do.
  - *Why:* a 14 km monthly grid dilutes plumes. A 30% excess is modest. The 20% allowance covers
    cloudy and coastal sources.
  - *If it fails:* NO2 does not enter the index.
- **G-2, NO2 rises with size.** Across the same sources, Spearman ρ between capacity and excess NO2
  is at least 0.4.
  - *Why:* load, pollution controls and nearby cities all add noise. Below 0.4, excess NO2 is not a
    usable signal of activity.
- **G-3, agreement with CREA.** For sources in both lists, Spearman ρ between our 2018–2025 mean
  excess and CREA's NOx estimate is at least 0.5.
  - *Why:* the two methods differ (column excess against flux divergence). Moderate agreement shows
    they see the same sources.
  - *Not testable* if CREA's per-source numbers cannot be read from its release.
- **G-4, captive coal growth is visible.** At each nickel park whose captive coal came online after
  2019 (Morowali, Weda Bay, Obi, Konawe), excess NO2 is higher in 2025 than in 2019. The check
  passes if this holds at 3 of 4 parks.
  - *Why:* this is the claim that sets the study apart. If satellites cannot see the parks grow,
    the study does not claim to measure captive coal.
- **G-5, a known cut.** Suralaya's output was cut by 1,600 MW from 29 August 2023 during Jakarta's
  smog. Its September 2023 excess is at least 15% below the mean of September 2022 and September
  2024.
  - *Outcomes:* seen, not seen, or inconclusive if either comparison month lacks data.
  - *Why:* this tests whether one plant's change can be seen. Reports say output was restored later
    that month, so a monthly mean may miss it. If it does, the pages say single-plant changes
    shorter than a month are out of reach.
- **G-6, lights follow electricity.**
  - Across the 34 provinces with stable borders, Spearman ρ between the year's night-light sum and
    electricity distributed is at least 0.85 in every year from 2015 to 2024.
  - Growth from 2015 to 2024 correlates at ρ of at least 0.4.
  - *Why:* levels are known to agree strongly. Change is harder, because LED street lighting and
    saturated city centres distort it. We found no published test of this for Indonesia's
    provinces.
- **G-7, solar farms are found.**
  - Known ground-mounted plants of 5 MW or more operating by end-2023 come from ESDM's geoportal,
    plus Cirata.
  - TZ-SAM (Q1 2024) must detect at least 70% of them within 1 km.
  - *Why:* TZ-SAM reports high accuracy worldwide, but none is published for Indonesia.
- **G-8, the ranking survives other weights.** Spearman ρ between the equal-weight ranking and each
  alternative is at least 0.8. The alternatives are weights from principal components, each pillar
  left out in turn, and ranks in place of 0–100 scaling.
  - *If any falls below:* the pages show the three pillars and no single ranking.

**Descriptive, with no pass mark:**
- **D-1, readiness against results.** CELIOS's provincial readiness scores for 2024 (Village
  ETRI 2026) set beside our pillars, with Spearman ρ. This asks whether the provinces rated most
  ready are the ones moving.
- **D-2, three renewable shares.** ESDM's, Ember's and IESR's figures, with what each counts
  (captive or not; "new" energy such as coal gasification or not; capacity or generation). The
  table shows how much of the gap each difference explains.

## 6. Visualizations

Three pages, as for every case: a dashboard, a plain page and a technical article. They follow
one chain: what is built, what is burned, who is connected, who depends on coal money.

- **Hero (dashboard):**
  - Monthly NO2 over Indonesia, May 2018 to now, as a canvas animation.
  - Coal plants and smelter parks are marked, and the nickel parks of Sulawesi and Halmahera
    brighten year by year. A toggle switches to night lights.
  - Reduced motion shows a still. The summary and a table are read from records. Labels say
    "satellite measurement" for NO2 and lights, and "modelled" for Climate TRACE output.
- **Dashboard:**
  1. Provinces on the three pillars, with exposure beside them. A single ranking appears only if
     G-8 passes.
  2. Coal you can see from space: excess NO2 at each large source by year, captive and on-grid
     apart.
  3. Clean power built, by province and technology, with detected solar farms.
  4. Who is connected: electrification and electricity per person.
  5. Who depends on coal money: revenue sharing as a share of regional revenue.
  6. The checks and their verdicts.
- **Plain page:** where Indonesia's energy transition is happening, in five short panels, with a
  still of the hero.
- **Technical article:**
  - the method behind each layer;
  - the checks;
  - the three renewable shares (D-2);
  - readiness against results (D-1);
  - limits and sources.
- **Card tile:** the nickel parks' NO2 brightening, as an animated SVG.

## 7. How results will be published

- **Measurement, not blame.** Plants and parks are named as public registers name them, with their
  owners as listed. The pages describe what was measured and do not say anyone broke a rule.
- **Fixed verdict wording** for every check, written in Phase 0.
- **Sources credited on every chart.**
  - The BPS API notice appears wherever BPS data are shown.
  - Copernicus Sentinel data, KNMI/TEMIS, NASA Black Marble, Climate TRACE, GEM, Ember, TZ-SAM and
    the World Bank are credited as their terms require.
- **Findings first.** Any policy reading is separate and signed by whoever writes it.

## 8. Who would use it

- ESDM, PLN and the provinces' energy offices, for an outside view of what was built where.
- Bappenas, for regional low-carbon reporting.
- The JETP secretariat and its partners, for captive coal, which their baseline debates.
- Ministry of Finance and regional governments, for exposure to fossil revenue.
- Researchers and NGOs, CELIOS and IESR among them, who can rerun or extend it.
- Journalists and the public.

## 9. Limits and risks

- Plants are counted where they stand, which favours provinces that import power from the Java
  grid.
- NO2 is a monthly 14 km average. It cannot attribute a smelter park's NO2 between power plant and
  furnaces, and clouds thin the wet-season months.
- Solar on rooftops is invisible to satellites, and TZ-SAM's public data stop at Q1 2024.
- The mine time series ends in 2022.
- Official capacity tables come from PDFs, with merged provinces and changing layouts. Each table
  read is checked against the edition's own national totals.
- Climate TRACE output is modelled, not measured. It is used for location, capacity and ownership,
  not as evidence of operation.
- Equal weights are a choice. G-8 tests whether the ranking depends on it.
- The topic is sensitive: captive coal, nickel, and regional revenue. The study's protection is the
  frozen checks, the fixed wording and open code.
- Dependencies: the BPS API, DJPK's portal (to be tested from the research VM), ESDM's geoportal,
  the Climate TRACE API and the TEMIS archive.

## Decisions taken by default (the user can change any)

1. **A partner:** none for the measurement. CELIOS's readiness scores are used as published, for
   D-1. Inviting CELIOS to write the policy reading is the user's call.
2. **Index form:** three pillars, with one overall ranking only if G-8 passes. Exposure is kept
   beside the index.
3. **Unit:** province for the index, regency for maps of NO2 sources, mines and revenue.
4. **Name:** "Energy Transition, Measured", at `/energy/`.

## Sources

- **BPS:** web API, var 859 (webapi.bps.go.id) and its terms of use (December 2022).
- **ESDM:**
  - Statistik Ketenagalistrikan 2024 (gatrik.esdm.go.id);
  - Handbook of Energy & Economic Statistics of Indonesia 2025;
  - RUPTL 2025–2034;
  - press release "Bauran EBT di sektor listrik lampaui target RUKN" (9 January 2026);
  - One Map geoportal (geoportal.esdm.go.id).
- **Ministry of Finance:** DJPK TKDD and APBD portals.
- **Ember:** yearly full release (June 2026).
- **Climate TRACE:** API v6, data v5.11.0.
- **Global Energy Monitor:** Global Coal Plant Tracker (July 2026) and Global Coal Mine Tracker
  (August 2026) summary tables.
- **KNMI/TEMIS:** monthly mean tropospheric NO2 from TROPOMI, v1.0 (temis.nl).
- **NASA Black Marble:** VNP46A3 and VJ146A3.
- **Xu et al. (2026):** Global surface mining and land reclamation time series 1985–2022, Zenodo
  10.5281/zenodo.17085099.
- **TransitionZero:** Solar Asset Mapper Q1 2024, Zenodo 10.5281/zenodo.11368204.
- **World Bank:** GFMR flare volume estimates 2012–2025.
- **CREA:** NOx hotspots in Indonesia, press release and methodology (August 2026).
- **WEF:** Energy Transition Index 2026.
- **CELIOS:**
  - Energy Transition Readiness Index (2024);
  - Village Energy Transition Readiness Index 2026;
  - High Potential, Low Prosperity (2026).
- **IESR:** Indonesia Energy Transition Outlook 2026.
- **Copyright Law** 28/2014, article 43(b).

## Corrections, 9 October 2026

Six independent reviews found three statements of fact above to be wrong. They are corrected here and
change no check, pass mark or definition.

- **Captive output** (In short; section 1; limits). ESDM does publish the output of plants for their
  owners' own use (IUPTLS) and of private utilities (PPU), as one national total and only from 2025:
  its Handbook of Energy & Economic Statistics 2025, table 6.4.2B, gives 144,470 GWh of 494,353 GWh
  in 2025, 101,720 GWh of it from steam plants. Nothing is published by plant, park or province,
  which is the gap the satellite measure fills.
- **Ember's 2024 share** (section 1; the source table). Ember's 18.09% matches ESDM's generation
  series with the handbook's off-grid part added. That part prints renewable and hybrid plants
  only, so the share counts captive renewables (mostly biomass at mills) and no captive fossil
  generation. It does not leave out captive plants altogether.
- **Climate TRACE's modelled output** (limits). Besides location, capacity and ownership, decision
  D2 uses it once: to tell whether a plant ran in 2022.

The descriptive comparison D-2 was first implemented as capacity shares by owner, which cannot
explain published shares of generation. Amendment A9 (in the case's `pipeline/definitions.py`)
rebuilds it from the handbook's generation tables, as section 5 registered it.
