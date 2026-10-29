# Harm: what the smoke does to people

Research track "harm" for the case "The smoke is back. How many people does it make sick?", written 29 October 2026,
before any result. It covers question 5 (are children hit hardest?), question 7 (how many lives could the smoke
cost?) and the dose-response that questions 3 and 4 need. Nothing here is computed from the case's data: no smoke
exposure, no comparison of seasons, no ratio of counts (blind rule).

**Where the evidence is kept.** Every saved copy, the text extracted from it, the quote register and the check script
are in the scratch folder
`/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/harm/`
(`sources/<id>/`, `text/<id>.txt`, `quotes.tsv`, `scripts/check_quotes.py`, `sources_index.tsv`, `probes/`).
Quote check: **198 of 198 [V] quotes found in their saved copies** (`check_result.txt`).

**Tags.** [V] copied from a saved copy and checked by the script (the V-number is its row in `quotes.tsv`);
[F] from a fetch summary; [S] from a search snippet; [T] a headline or title only. Source links are at the end;
each source name in the text is a link to its URL.

---

## The answers in brief

1. **Every published death figure for an Indonesian smoke season is a model estimate, not a count, and for the same
   season they range from about 12,000 to 100,000, mostly because of the risk function chosen.** For 2015: 11,880
   deaths from short-term exposure in Indonesia, Malaysia and Singapore over September–October ([Crippa 2016][crippa2016]); about 44,000 from long-term
   exposure with the GEMM risk model ([Kiely 2020][kiely2020]); 100,300 with a steeper function
   ([Koplitz 2016][koplitz2016]). For 2019: more than 87,000 nationwide ([Grosvenor 2024][grosvenor2024]). For 2026
   there is one published estimate so far: 1,700 deaths in August 2026 attributed to short-term exposure to fire smoke
   ([CREA, 14 Sep 2026][crea2026]). No full-season 2026 estimate and no 2023 estimate were found.
2. **For our own 2026 estimate, five choices decide the number:** short-term or long-term functions (never both added
   together); whether smoke is treated as more harmful than other PM2.5; how a season of smoke becomes an annual mean;
   which exposure field is used (CAMS EAC4 stops at 2025-12-31) and how it is corrected against monitors; and the
   baseline death rates. Kiely et al. found *"the largest uncertainty in health impacts is due to uncertainty in
   exposure response function"* [V, V14].
3. **Children.** The 1997 smoke is linked to 15,600 "missing children" in Indonesia, mainly through exposure before
   birth ([Jayachandran 2009][jayachandran2009]), to children who were half a standard deviation shorter at 17
   ([Tan-Soo and Pattanayak 2019][tansoo2019]), and to lower lung capacity
   ([Rosales-Rueda and Triyana 2019][rosales2019]). Pneumonia and lower respiratory infections in young children rise
   with PM2.5 everywhere it has been measured. But a Malaysian study found no clear rise in under-five deaths on haze
   days, and Indonesia's own child-ARI studies are weak monthly correlations.
4. **Is smoke worse than other PM2.5?** Probably for breathing problems: in California, wildfire PM2.5 raised
   respiratory hospital admissions far more per microgram than other PM2.5 ([Aguilera 2021][aguilera2021]). For
   deaths the evidence is thinner. Laboratory work is mixed: smouldering peat smoke was *less* toxic per microgram than
   flaming peat smoke in mice, but smouldering makes far more of it ([Kim 2018][kim2018]). Kalimantan's peat smoke is
   almost pure smouldering, about 72% organic carbon and 1% elemental carbon ([Jayarathne 2018][jayarathne2018]).
5. **Clinic visits.** Published increases per 10 µg/m³ run from under 1% (all-source PM2.5, outpatient respiratory
   visits; a search-snippet figure [S]) through about 4% (biomass-burning PM2.5, respiratory admissions and emergency visits) to 30% (wildfire
   PM2.5, children's emergency and urgent-care visits in San Diego). **No daily or weekly time-series estimate of ISPA
   per 10 µg/m³ exists for Indonesia** that we could find; a 2019 review notes *"a paucity of data from the most
   affected countries"* [V, V142].
6. **Inputs.** Indonesia has no complete death registration, so every baseline death rate is modelled. Open and usable
   here: UN World Population Prospects 2024 (national, by age; CC BY 3.0 IGO), WHO Global Health Estimates 2023
   (national, by cause, age and sex; non-commercial licence) and BPS tables (provincial crude death rates, regency
   infant and under-five mortality, life expectancy). GBD results need an IHME account, which the rules forbid; its
   published papers and CREA's use of it can be quoted instead.

---

## 1. What is known

### 1.1 Published death estimates, by season

All of these are modelled estimates of excess deaths. None is a count of people who died.

| Season | Estimate | Range given | Area, people, window | Source |
|---|---|---|---|---|
| High-fire years 1997–2006 | 10,800 adult cardiovascular deaths a year | 6,800–14,300 | Southeast Asia, adults | [Marlier 2013][marlier2013]: *"During high fire years, fire emissions increase the adult cardiovascular disease mortality burden by approximately 10,800 (6,800–14,300) annual deaths from PM2.5 exposure"* [V, V56] |
| 1997–2006, global average | 339,000 a year; Southeast Asia 110,000; El Niño year 532,000, La Niña year 262,000 | sensitivity interquartile range 260,000–600,000 (global) [V, V198] | world | [Johnston 2012][johnston2012]: *"Our principal estimate for the average mortality attributable to LFS exposure was 339,000 deaths annually."* [V, V48]; *"The regions most affected were sub-Saharan Africa (157,000) and Southeast Asia (110,000). Estimated annual mortality during La Niña was 262,000, compared with 532,000 during El Niño."* [V, V49] |
| 2015 | 11,880 | 6,153–17,270 | Indonesia, Malaysia, Singapore; September–October; all ages; short-term | [Crippa 2016][crippa2016]: *"Short-term exposure to this pollution may have caused 11,880 (6,153–17,270) excess mortalities."* [V, V18] |
| 2015, if repeated every year | about 75,600 a year | — | same area; long-term | [Crippa 2016][crippa2016]: *"We estimate that ~75,600 excess premature mortalities"* [V, V187] *"would occur each year if the population received long-term exposure to the pollutant concentrations experienced in Fall 2015"* [V, V20] |
| 2015 | 44,040 (table: 44,041) | 34,672–53,948 | Equatorial Asia; August–October; adults; long-term, GEMM | [Kiely 2020][kiely2020]: *"We estimate long-term exposure to PM resulted in 44 040 excess deaths in 2015"* [V, V08]; table row *"44 041 (34 672–53 948)"* [V, V185] |
| 2015, Kiely's smoke with Koplitz's function | 106,000 | — | as above | [Kiely 2020][kiely2020]: *"When we apply the same function with our simulated PM concentrations we estimate 106 000 premature mortalities in 2015"* [V, V13] |
| 2015 | 100,300: Indonesia 91,600, Malaysia 6,500, Singapore 2,200 | Indonesia 24,000–159,200 | adults; long-term | [Koplitz 2016][koplitz2016]: [V, V01]; *"For 2015, we estimate these excess deaths to be: 91 600 (24 000–159 200) in Indonesia, 6500 (1700–11 300) in Malaysia, and 2200 (600–3800) in Singapore."* [V, V02] |
| 2004–2015, six big fire years together | 131,700 | — | Equatorial Asia | [Kiely 2020][kiely2020]: [V, V09] |
| 2015 and 2019 | 2015: 75,014 (Kalimantan and Sumatra), 4,910 (Central Kalimantan). 2019: 51,377 (Kalimantan and Sumatra), 3,276 (Central Kalimantan), more than 87,000 nationwide, over 1,200 in the Palangka Raya region | — | long-term (Johnston's chronic method on CAMS EAC4) | [Grosvenor 2024][grosvenor2024]: [V, V26], [V, V27] |
| 2013–2017 average, peatland fires only | 33,100 adults and 2,900 infants a year | adults 31,200–35,700; 19,900–64,800 across risk functions | Sumatra and Kalimantan | [Hein 2022][hein2022]: [V, V193], [V, V36] |
| 2011–2015 average | 648 a year | — | Central Kalimantan, peat smoke | [Uda 2019][uda2019]: [V, V45] |
| 2020–2029, business as usual (projection) | 36,000 adults a year; 1,100 children under five a year (ALRI) | from fewer than 100 to 80,000 depending on the year's weather | Indonesia, Malaysia, Singapore | [Marlier 2019][marlier2019]: [V, V57], [V, V58], [V, V59] |
| 2000–2014 average | 28,900 child deaths a year in Indonesia | 19,100–38,400 | children under 18; fire-sourced PM2.5 | [Xue 2021][xue2021]: *"and Indonesia (28 900 [19 100 to 38 400])"* [V, V70] |
| 2000–2019, global average | 1.53 million a year; Indonesia among the five countries with most deaths | 1.24–1.82 million | PM2.5 and ozone; short- plus long-term | [Xu 2024][xu2024]: [V, V64], [V, V65] |
| August 2026 | 1,700 deaths attributed to fire smoke (and 2,000 to other PM2.5) | not stated in the brief | 15 most affected provinces; short-term only | [CREA 2026][crea2026]: *"While fire smoke from forest and land fires (karhutla) caused 1,700 deaths in August alone"* [V, V154] |
| Review of Southeast Asian burden studies | about 100,000; studies range 1,064–260,000 | — | region | [Phung 2022][phung2022]: [V, V62] |

**What drives the spread.**
- The risk function. Kiely et al. re-ran their 2015 smoke with Koplitz's function and got 106,000 instead of 44,000,
  concluding that *"the largest uncertainty in health impacts is due to uncertainty in exposure response function
  (i.e. the sensitivity of health to PM exposure) rather than uncertainty in emissions or PM concentrations"*
  [V, V14].
- Short-term against long-term. Johnston's global estimate ran from 138,000 (all regions treated as sporadically
  exposed) to 520,000 (all treated as chronically exposed): *"WHO subregions identified as chronically affected
  contributed 53% of the total estimates (138,000 and 520,000, respectively) in both cases."* [V, V54]
- The shape of the function: *"If a log-linear, rather than linear, concentration–response function was assumed, the
  mortality estimates more than doubled."* [V, V55]
- The weather of the year: Marlier's projection ranges from fewer than 100 to 80,000 deaths a year [V, V59].

### 1.2 How each estimate was made

| Study | Exposure | How the season becomes the exposure the function needs | Function | Counterfactual, baseline, ages |
|---|---|---|---|---|
| [Crippa 2016][crippa2016] | WRF-Chem at 10 km, FINN v2 fires | Short-term: daily PM2.5 with fire minus without. Long-term: *"The annual mean for the run including fires was estimated assuming that only two months (i.e. September and October) contributed to fire emissions and that November is representative of PM concentrations during the months without fires."* [V, V21] | Short-term γ = 0.00104 per µg/m³: *"have estimated this parameter as 0.00104, with a 95% confidence interval of (0.00052, 0.00156)"* [V, V22], from Atkinson's meta-analysis (*"a 10 µg/m3 increment in PM2.5 was associated with a 1.04% (95% CI 0.52% to 1.56%) increase in the risk of death"* [V, V82]). Long-term: IER | Baseline: WHO Global Health Observatory 2012 non-communicable deaths [V, V24]. Why short-term: *"the population was exposed to high levels of pollution for <60 days"* [V, V19] |
| [Koplitz 2016][koplitz2016] | GEOS-Chem adjoint with GFAS emissions | July–October population-weighted smoke: *"19 μg m−3 and 14 μg m−3"* for Indonesia and Malaysia [V, V06]; the conversion to an annual mean is in supplement section 2, which we could not read (IOP bot check) | Described by Kiely: *"a 1% increase in baseline mortality for all causes of nonaccidental death, for every 1 µg m−3 increase in annual mean PM2.5 concentration"* [V, V12]; linear to 50 µg/m³ [V, V04] | Adults only: *"due to lack of knowledge on the effects of air pollution on child mortality"* [V, V03] |
| [Kiely 2020][kiely2020] | WRF-Chem, FINNpeatSM | Annual mean with and without fire; *"PM2.5 from August from the simulation with no fires was used to represent January to July and November to December."* [V, V10]; fire share = *"the difference between the simulations with and without fire"* [V, V17] | GEMM non-communicable disease plus lower respiratory infection [V, V11] | GBD 2017 baseline; adults [V, V16] |
| [Hein 2022][hein2022] | Satellite-derived monthly PM2.5 at 4.4 km | *"the 5-year average of the population-weighted, province-specific concentrations from June to December (fire season) minus the concentrations from January to May (the counterfactual)"* [V, V38] | Vodonos meta-analysis: 10.3% per 10 µg/m³ at 15.7 µg/m³ [V, V43]; infants 9.2% per 10 [V, V41] or 8.1% per 10 of fire PM2.5 [V, V42] | WHO GHE 2016 baseline [V, V40]; treats all particles as equally toxic [V, V39] |
| [Uda 2019][uda2019] | HYSPLIT plumes calibrated to Palangka Raya | Averaged over the year, which the authors flag: *"First, we averaged the smoke concentrations over the year to assess the health effects. However, in reality smoke has a seasonal occurrence."* [V, V47] | Ostro (2004) logarithmic function | BPS Central Kalimantan crude death rate, 5.8 per 1,000 [V, V46] |
| [Grosvenor 2024][grosvenor2024] | CAMS EAC4, checked against ten low-cost sensors in Palangka Raya | Smoke-specific annual mean, *"capped at a maximum of 50 µg . m−3"* [V, V34] | Johnston's long-term formula: an all-cause relative rate per µg/m³ of smoke PM2.5 (the value used is not in the main text; supplement not read) | Counterfactual zero: *"since all fires are ignited by human activity"* [V, V28]; World Bank crude death rate |
| [Marlier 2019][marlier2019] | GEOS-Chem adjoint | July–October smoke | Adults: 1.03% per µg/m³ of annual PM2.5 (Vodonos) [V, V60]. Children: 1.2% per µg/m³, linear 0–50 µg/m³, from Mehta's ALRI meta-analysis [V, V61] | Adults and under-fives |
| [Johnston 2012][johnston2012] | GEOS-Chem plus satellite aerosol | Sporadic regions: daily; chronic regions: annual mean. Rule: *"Exposure cells with ≥ 3 smoke-affected months in ≥ 5 of the years were classified as chronically affected"* [V, V51] | Short-term 0.11% per µg/m³, applied between 5 and 200 µg/m³ [V, V52]; long-term 0.64% per µg/m³, capped at 50 [V, V53] | Why the split: *"acute and chronic PM exposures have independent health effects"* [V, V50] |
| [Xu 2024][xu2024] | Machine-learning landscape-fire PM2.5 and ozone | Daily (short-term) and annual (long-term), **added together** | Short-term pooled from 2,267 communities; long-term borrowed from all-source studies: *"assumed that long-term mortality impacts of LFS PM2.5 and O3 were the same as those of all-"* [V, V66] | GBD 2019 baseline |
| [Xue 2021][xue2021] | Fire-sourced PM2.5 at the child's home | Exposure around each child's life | *"Each 1 μg/m3 increment of fire-sourced PM2·5 was associated with a 2·31% (95% CI 1·50-3·13) increased risk of child mortality."* [V, V68]; superlinear [V, V69] | Sibling-matched, 552,155 children, 55 countries [V, V71] |
| [CREA 2026][crea2026] | TAP (Tsinghua) daily PM2.5 with a fire channel, corrected to monitors | Daily, 3-day mean for fire PM2.5 | Fire: *"1.017 (1.013–1.020) 3-day mean, lag 0–2"* [V, V161], marked "South-East Asia figures" from Chen et al. (2021); non-fire 1.0068 per 10 (Liu 2019 / WHO HRAPIE-2) | Baseline *"Provincial deaths are taken from the Global Burden of Disease Study 2023 (GBD 2025)"* [V, V162]; short-term only: *"These figures should not be mistaken for the chronic burden of fire smoke"* [V, V157] |

### 1.3 The 1997 fires: what they did to people

- **Deaths of babies and young children.** [Jayachandran 2009][jayachandran2009] inferred deaths from cohort sizes in
  the 2000 Census: *"I find that the pollution led to 15,600 missing children in Indonesia (1.2 percent of the affected
  birth cohorts). Prenatal exposure to pollution drives the result. The effect size is much larger in poorer areas"*
  [V, V104]. The working paper adds: *"Indonesia's under–3 mortality rate during this period was about 6%; if the
  estimate is driven mainly by child and infant deaths (rather than fetal deaths), this represents a 20% increase in
  under-3 mortality."* [V, V105], and *"Pollution has twice the effect in districts with consumption below the sample
  median compared to those above the median."* [V, V106]. Exposure was a satellite smoke index, not measured PM:
  *"The measure of air pollution is the aerosol index from the Earth Probe Total Ozone Mapping Spectrometer (TOMS), a
  satellite-based monitoring instrument."* [V, V107]. On deaths brought forward: for the result to be harvesting,
  *"all deaths between age 3 and 5 would have to have been pushed forward to the time of the fires"* [V, V108].
  (The NBER working paper allows short quotes with credit: [V, V109].)
- **Height and lungs.** [Tan-Soo and Pattanayak 2019][tansoo2019]: *"mean exposure to air pollution during the
  prenatal stage is associated with a half-SD decrease in height-for-age z score at age 17"* [V, V110], which they
  value at *"a loss of 4% of average monthly wages for approximately one million Indonesian workers born during this
  period"* [V, V111]. [Rosales-Rueda and Triyana 2019][rosales2019]: *"Children exposed to the fires are shorter on
  average three years post-exposure and have lower lung capacity 10 years post-exposure, but only children who were
  exposed in utero continue to exhibit shorter stature at 10 and 17 years post-exposure."* [V, V112], possibly
  because *"expectant mothers experiencing poorer respiratory health during the fires"* [V, V113].
- **A counterweight.** [Kim 2017][kim2017], using the same family survey (1997 and 2007): *"Men and the elderly are
  impacted the most, while children seem to recover almost completely from these early shocks."* [V, V115].
- **Adults.** [Frankenberg, McKee and Thomas 2005][frankenberg2005]: *"individuals who were exposed to haze
  experienced greater increases in difficulty with activities of daily living than did their counterparts in nonhaze
  areas"* [V, V114].
- **Schooling.** A 2019 sibling study reports that *"childhood height positively affects completed schooling and
  school readiness"* with *"no significant effect on cognitive test scores"* [S] ([Lo Bue 2019][lobue2019], title
  confirmed [T]); conference versions of Rosales-Rueda and Triyana report no significant effect on cognitive skills
  [S]. Neither was read in full.
- **Clinics and wards at the time.** WHO's account, as republished by FAO: *"The number of cases of pneumonia
  increased from 1.5 to 25 times in Southeast Kalimantan, Indonesia, while in Malaysia the number of outpatient visits
  with respiratory diseases increased two- to threefold."* [V, V121]. In Indonesia, [Aditama 2000][aditama2000]
  compiled reports (*"Data were collected from personal reports from pulmonologists working in the area as well as
  from province/district health offices and hospitals."* [V, V188]) and found *"a significant increase in respiratory
  conditions, lung function complaints and other related impacts"* [V, V189]. [Kunii 2002][kunii2002] interviewed 543
  people: *"More than 90% of the respondents had respiratory symptoms, and elderly individuals suffered a serious
  deterioration of overall health."* [V, V120].
- **Not found.** The Indonesian Ministry of Health's own 1997 tallies (in WHO's 1999 background papers, Dawud's chapter)
  could not be opened (WHO/IPCC copy blocked). Numbers that circulate for 1997 ARI and asthma cases must not be used
  without that primary source.

### 1.4 Children

**Lower respiratory infection and pneumonia rise with PM2.5.**
- Long-term exposure: *"a summary estimate of 1.12 (1.03, 1.30) increased risk in ALRI occurrence per 10 μg/m3
  increase in annual average PM2.5 concentration"* [V, V127] ([Mehta 2013][mehta2013]), with the caveat *"Most
  studies, however, have been conducted in settings with relatively low levels of PM2.5."* [V, V128].
- Short-term, hospital admissions for pneumonia in children: *"1.8% (95% CI: 0.5%-3.1%) for PM2.5"* per 10 µg/m³
  [V, V124] ([Nhung 2017][nhung2017]), and *"lack of studies from low-and middle-income countries limits the
  quantitative generalizability"* [V, V125].
- Short-term, all health-care visits for lower respiratory infection in children aged 0–2 (Utah): *"increased within 1
  week of elevated PM2.5 and peaked after 3 weeks with a cumulative 28-day odds ratio of 1.15 per +10 μg/m3"*
  [V, V126] ([Horne 2018][horne2018]).
- Wildfire smoke and children (San Diego): *"the effect of PM2.5 attributable to wildfire was estimated to be a 30.0%
  (95% confidence interval: 26.6% to 33.4%) increase in visits"*, against 3.7% for other PM2.5 [V, V85];
  *"Wildfire-specific PM2.5 was found to be ∼10 times more harmful on children's respiratory health than PM2.5 from
  other sources, particularly for children aged 0 to 5 years."* [V, V86] ([Aguilera 2021, Pediatrics][aguilera2021ped]).
  In the 2007 San Diego fires (P1 = 22–26 October), *"Among children aged 0–4, emergency department presentations for respiratory
  diagnoses increased by 70% in P1"* [V, V150] ([Hutchinson 2018][hutchinson2018]).
- Indonesia: [Haryanto 2026][haryanto2026] used 10 years of Palembang records (*"366,632 ARI cases and 27,574
  pneumonia cases among children"* [V, V145]) but only monthly correlations (*"Pearson correlation analyses with a
  one-month lag were performed, followed by linear regression modeling."* [V, V146]), and *"In Palembang, associations
  were generally weaker and more variable, with both positive and negative values across the period."* [V, V147].
  It cannot supply a dose-response.

**Deaths of children: the published estimates are far apart.** They differ in outcome, ages, years and exposure as
well as in the function (1.2% against 2.31% per µg/m³).
- Marlier's ALRI function (1.2% per µg/m³ of annual PM2.5 [V, V61]) gives 1,100 under-five deaths a year in the
  business-as-usual projection [V, V58].
- Xue's all-cause child-mortality function (2.31% per µg/m³ of fire PM2.5 [V, V68]) gives 28,900 a year for Indonesia,
  2000–2014 [V, V70].
- Hein: 2,900 infant deaths a year (2013–2017, peatland fires only) [V, V193].
- Pooled surveys of 43 countries: *"We find little evidence that early-life exposure to overall PM2.5 is associated
  with higher odds of mortality relative to low exposure to PM2.5."* [V, V190], but *"a very strong association
  between exposure to carbonaceous PM2.5 and infant mortality, particularly neonatal mortality"* [V, V103]
  ([Goyal 2019][goyal2019]). Smoke PM2.5 is carbonaceous (section 1.5).
- Malaysia 2014–2016, 12 districts: *"We found a null association between haze and U5Y mortality."* [V, V123]
  ([Phung 2022, IJE][malaysiau5]).

**Before birth.**
- 2003 California wildfires: *"mean birth weight was estimated to be 7.0 g lower [95% confidence interval (CI): –11.8,
  –2.2] when the wildfire occurred during the third trimester, 9.7 g lower when it occurred during the second
  trimester"* [V, V129] ([Holstius 2012][holstius2012]).
- Palangka Raya 2015–2019 (9,652 newborns [V, V131]): *"the birth weight of infants delivered to mothers exposed to
  high concentrations of PM2.5 in the third trimester decreased by 19.96%"* [V, V130]
  ([Ardiyani 2024][ardiyani2024]). This is a conference paper; a 20% fall in birth weight is far larger than anything
  else in this literature (compare grams in California). Do not put it on the page without the full text.
- The 2006 fires and Indonesian births (family survey): fire intensity lowered newborn weight but not gestation [S]
  (Caro-Burnett, Kaneko and Perdananugraha; not read).
- UNICEF, 23 September 2019: *"Small children are especially vulnerable to air pollution because they breathe more
  rapidly, and their physical defenses and immunities are not fully developed."* [V, V133]; *"It is estimated that
  2.4million children under five live in the areas most affected by the haze and wild fires"* [V, V134]
  ([UNICEF 2019][unicef2019]).

**2026, for context only (counts belong to the health-counts track).** CREA reports: *"on 1 September 2026, the
Ministry also declared that there have been 50,891 confirmed cases of acute respiratory infections (Infeksi Saluran
Pernapasan Akut, ISPA), with 12,600 cases involving children aged 5 years old or younger."* [V, V184].

### 1.5 Is smoke worse than other PM2.5?

**Epidemiology: probably yes for breathing problems; less clear for deaths.**
- Southern California, 14 years: *"We found increases in respiratory hospitalizations ranging from 1.3 to up to 10%
  with a 10 μg m−3 increase in wildfire-specific PM2.5, compared to 0.67 to 1.3% associated with non-wildfire
  PM2.5."* [V, V83] ([Aguilera 2021][aguilera2021]).
- Children in San Diego: about ten times (section 1.4) [V, V86].
- A WHO-framework review of biomass-burning smoke: *"The pooled effect estimates were 4.10% (95% CI 2.86, 5.34) and
  4.83% (95% CI 0.06, 9.60) increased risk of total respiratory admissions/emergency visits, per 10 μg m-3 increases
  in PM2.5 and PM10, respectively."* [V, V87]. For deaths the PM2.5 estimate was uncertain: *"1.92% (95% CI -1.19,
  5.03)"* [V, V88]. And *"High risk of bias was related with poor estimation of BB exposure and lack of adjustment for
  important confounders."* [V, V89] ([Karanasiou 2021][karanasiou2021]).
- Deaths within days, 749 cities: wildfire PM2.5 *"1·019 (95% CI 1·016-1·022) for all-cause mortality"* per
  10 µg/m³ over lag 0–2 [V, V72] ([Chen 2021][chen2021]). All-source PM2.5 in 652 cities: *"0.68% (95% CI, 0.59 to
  0.77)"* per 10 µg/m³ over lag 0–1 [V, V74] ([Liu 2019][liu2019]); WHO's review: *"PM2.5 (RR: 1.0065; 95% CI:
  1.0044-1.0086)"* [V, V76] ([Orellano 2020][orellano2020]). The two kinds of study differ in cities, years and lags,
  so the gap is suggestive, not a measured ratio.
- Review of wildfire smoke: *"Consistent evidence documents associations between wildfire smoke exposure and general
  respiratory health effects, specifically exacerbations of asthma and chronic obstructive pulmonary disease. Growing
  evidence suggests associations with increased risk of respiratory infections and all-cause mortality."* [V, V90];
  *"Insufficient research exists to identify specific population subgroups that are more susceptible to wildfire smoke
  exposure."* [V, V91] ([Reid 2016][reid2016]).
- What the death studies assumed: Koplitz did not adjust (*"there is little evidence quantifying the relationship
  between PM2.5 composition and toxicity, and so we do not consider this factor"* [V, V05]); Hein assumed equal
  toxicity as the conservative choice [V, V39]; Xu notes that the evidence *"suggests that the LFS PM2.5 tends to
  have"* [V, V67] stronger effects; CREA chose *"Fire and non-fire particles are not assumed to be equally toxic."*
  [V, V160].
- Peat smoke specifically (North Carolina, 2008): *"significant increases in cumulative RR for asthma [1.65 (95%
  confidence interval, 1.25–2.1)], chronic obstructive pulmonary disease [1.73 (1.06–2.83)], and pneumonia and acute
  bronchitis [1.59 (1.07–2.34)] were observed"* [V, V152] ([Rappold 2011][rappold2011]).

**Laboratory work: mixed.**
- Mice given equal masses: *"PM from eucalyptus and peat burned under flaming conditions induced significant lung
  toxicity potencies (neutrophil/mass of PM) compared to smoldering PM"* [V, V92]; but *"the smoldering combustion
  emitted 4–49 times more PM (or dried smoke condensate) mass than flaming combustion"* [V, V93] ([Kim 2018][kim2018],
  United States peat).
- Singapore haze of October 2010: *"Out of the seven PAHs known as potential or suspected carcinogens, five were found
  in significantly higher levels in smoke haze aerosols"* [V, V101] ([Pavagadhi 2013][pavagadhi2013]). Indonesia,
  1997: *"Concentrations of the polycyclic aromatic hydrocarbons were 6-14 times higher than levels in
  the unaffected area."* [V, V102] ([Kunii 2002][kunii2002]).

**What peat smoke is made of (measured in Indonesia).**
- Central Kalimantan, 2015: the fires were *"essentially pure smoldering combustion"* [V, V94]; *"the emissions of BC
  were negligible"* [V, V97]; *"Formaldehyde is probably the air toxic gas most likely to cause local exposures that
  exceed recommended levels."* [V, V95]; PM10 in Palangka Raya *"reached 3741 µg m−3 on 20 October 2015 (BMKG,
  2015)"* [V, V96] ([Stockwell 2016][stockwell2016]).
- Same campaign, particles: emission factors *"ranged from 6.0 to 29.6 g kg−1 with an average of 17.3 ± 6.0 g
  kg−1"* [V, V98]; *"high OC mass fractions (72 %), primarily water-insoluble OC (84 ± 11 %C), low EC mass fractions
  (1 %)"* [V, V100] ([Jayarathne 2018][jayarathne2018]).
- Sumatra: near peat fires PM2.5 reached 1,600 µg/m³ [V, V174]; *"The major components of PM2.5 in peat smoke haze
  were carbonaceous particles, particularly organic carbon"* [V, V175] ([See 2007][see2007]).

**Verdict for the spec.** The evidence supports "smoke may be more harmful per microgram for breathing problems"; it
does not settle deaths, and no study has measured the per-microgram toxicity of Indonesian peat smoke in people. A
smoke-specific death coefficient is a defensible choice (CREA made it), but it should be one named end of the range,
or the owner's explicit choice for the centre.

### 1.6 Global studies of smoke and deaths

- [Johnston 2012][johnston2012]: 339,000 a year [V, V48]; El Niño years 532,000 [V, V49]; *"No studies have yet reported
  on the mortality impacts of long-term exposure to LFS."* [V, V178].
- [Chen 2021][chen2021]: wildfire PM2.5 short-term relative risk 1.019 per 10 µg/m³ [V, V72]; *"Overall, 0·62% (95% CI
  0·48-0·75) of all-cause deaths"* in the 749 cities were attributable to acute wildfire PM2.5 [V, V73].
- [Xu 2024][xu2024]: 1.53 million a year in 2000–2019 [V, V64]; *"LFS PM2·5 and O3 contributed to 77·6% and 22·4% of
  the total attributable deaths, respectively."* [V, V192].
- Roberts and Wooster (as cited by Grosvenor): *"~678,000 premature deaths annually, ~39% of which are in the
  under-fives"* [V, V31].
- [Xue 2021][xue2021]: child deaths in low- and middle-income countries; Indonesia is in the list of *"the five countries with the largest number of child deaths associated with fire-sourced PM2·5 were Nigeria"* [V, V194] ... *"and Indonesia (28 900 [19 100 to 38 400])"* [V, V70].

### 1.7 Clinic visits: the dose-response questions 3 and 4 need

| Outcome | Place, years | Exposure | Published effect | Lag | Source |
|---|---|---|---|---|---|
| Respiratory admissions and emergency visits | review, many places | biomass-burning PM2.5 | +4.10% (2.86–5.34) per 10 µg/m³ | short-term | [Karanasiou 2021][karanasiou2021] [V, V87] |
| Respiratory hospital admissions | Southern California 1999–2012 | wildfire PM2.5 vs other PM2.5 | +1.3% to 10% vs +0.67% to 1.3% per 10 µg/m³ | days | [Aguilera 2021][aguilera2021] [V, V83] |
| Children's emergency and urgent-care respiratory visits | San Diego 2011–2017 | wildfire PM2.5 vs other | +30.0% vs +3.7% per 10 µg/m³ | days | [Aguilera 2021, Pediatrics][aguilera2021ped] [V, V85] |
| Health-care visits for lower respiratory infection, ages 0–2 | Utah 1999–2016 | all-source PM2.5 | odds ratio 1.15 per 10 µg/m³, cumulative over 28 days; peak after 3 weeks | weeks | [Horne 2018][horne2018] [V, V126] |
| Children's pneumonia admissions | review | all-source PM2.5 | +1.8% (0.5–3.1) per 10 µg/m³ | days | [Nhung 2017][nhung2017] [V, V124] |
| Outpatient visits, chronic lower respiratory disease | northern Thailand 2014–2017 | PM10 (burning season) | IRR 1.020 (1.012–1.028) per 10 µg/m³ PM10 | same day | [Mueller 2020][mueller2020] [V, V143]; no exposure-response on burning days [V, V144] |
| Respiratory outpatient visits | China, review | all-source PM2.5 | +0.90% (0.62–1.18) per 10 µg/m³ | days | [Sun 2020][sun2020] [S] |
| Respiratory hospitalisation | review of wildfire smoke (Gould et al. 2024) as cited by Grosvenor | smoke PM2.5 | *"a 0.25% increase per 1 µg.m−3 in risk of hospitalisation for respiratory issues from short term (same day) exposure"* | same day | [Grosvenor 2024][grosvenor2024] [V, V33] |
| Outpatient attendances, upper respiratory illness, asthma, rhinitis | Singapore 1997 | PM10 50 → 150 µg/m³ | +12%, +19%, +26%; outpatient attendance for haze-related conditions +30%; no rise in admissions or deaths | days | [Emmanuel 2000][emmanuel2000] [V, V118], [V, V119] |
| Polyclinic attendances, acute respiratory infection and conjunctivitis | Singapore 2010–mid-2016, weekly | Indonesian fire power as instrument for PSI | one SD of fires → 0.7 SD of attendances (published); fires → 1.8% of ARI visits over the period, 4.1% in 2015 (draft) | weekly; lagged fires weaker | [Sheldon and Sankaran 2017][sheldon2017] [V, V135]; draft [V, V136], [V, V137], [V, V139] |
| Emergency visits, respiratory | Singapore 2010–2015 | PSI | +2.3% per 30 PSI units (RR 1.023; 99.2% CI 1.011–1.036); no change in total visits | days | [Ho 2020][ho2020] [V, V140], [V, V141] |
| Outpatient visits for acute bronchitis; asthma emergency visits | San Diego 2007 fires | smoke periods; modelled wildfire PM2.5 | outpatient bronchitis +72% in the second 5-day period; asthma emergency visits OR 1.08 per 10 µg/m³ (72-hour mean) | days | [Hutchinson 2018][hutchinson2018] [V, V149], [V, V151] |
| Emergency visits for asthma, COPD, pneumonia and bronchitis | North Carolina 2008 peat fire | exposed vs unexposed counties | RR 1.65, 1.73, 1.59 | days | [Rappold 2011][rappold2011] [V, V152] |
| ISPA (monthly) | Pekanbaru 2011–2015; Palembang 2011–2020 | ISPU / PM | correlations only, no effect per µg/m³ | months | [BKM Pekanbaru 2017][bkm2017] [V, V148]; [Haryanto 2026][haryanto2026] [V, V146] |

**Lags.** Most visits follow smoke within a day or two (same day in Thailand [V, V143]; lag 0–2 days for deaths
[V, V72]; asthma emergency visits on a 72-hour mean [V, V151]); lower respiratory infections in small children build
over weeks [V, V126]. In Singapore's weekly data, lagged fire power gave smaller coefficients [V, V139].

**Why ISPA is hard to match.** Indonesia's ISPA counts are mostly diagnoses at puskesmas and include upper respiratory
infections. The closest published outcomes are Singapore's polyclinic acute respiratory infections and the 1997
outpatient study; hospital admission coefficients are a different, sicker outcome.

### 1.8 Singapore and Malaysia (the clean test)

- **Singapore.** Weekly polyclinic counts already carry a clean causal design: Sheldon and Sankaran used fires as an
  instrument, a negative control (*"for chickenpox as the health variable, since there is no medical evidence that air
  pollution impacts chickenpox. We find no statistically significant impact of the Indonesian fires on chickenpox."*
  [V, V138]) and found *"polyclinic attendances for acute respiratory tract infections and acute conjunctivitis in
  Singapore increased as a result of the deterioration in air quality"* [V, V176]. In 1997, outpatient attendance for
  haze-related conditions rose 30% with no rise in admissions or deaths [V, V118], [V, V119].
- **Malaysia.** Sastry studied daily deaths in Kuala Lumpur and Kuching in 1997 and tested whether deaths were only
  brought forward: *"I also investigate whether the mortality effects were persistent or whether they represented a
  short-term, mortality-harvesting effect."* [V, V116]. Second-hand summaries give about 70% more non-traumatic deaths
  among 65–74-year-olds in Kuala Lumpur after a high-pollution day, and about 20% more deaths overall [S]; the two
  summaries define the threshold differently, so neither should be used without the paper. In Kuching, *"statistically
  significant fire-related increases were observed in respiratory hospitalizations, specifically those for chronic
  obstructive pulmonary disease (COPD) and asthma"* [V, V117] ([Mott 2005][mott2005]). Under-five deaths 2014–2016:
  null [V, V123].

---

## 2. The data

| Source | Coverage | Access | Limits | Licence and what it allows | Question |
|---|---|---|---|---|---|
| **UN World Population Prospects 2024** | Indonesia, national; deaths and population by single year of age and sex; estimates 1950–2023, projections 2024–2100 (medium variant), so 2026 is a projection | CSV.gz downloads, no account. Probed: deaths 1950–2023 45 MB; deaths 2024–2100 48 MB; population 2024–2100 67 MB; abridged life tables 144–149 MB (over the 100 MB limit, do not use) | National only; 2026 values are projected, not observed | *"2024 United Nations, DESA, Population Division. Licensed under [Creative Commons license CC BY 3.0 IGO]"* [V, V172]: compute, quote and republish with attribution | 7 (age structure of baseline deaths), 5 |
| **WHO Global Health Estimates 2023** (released 2026) | Deaths by cause, age and sex, by country, for 2000, 2010, 2015, 2019–2023 [V, V168]; citation *"Global Health Estimates 2023: Deaths by Cause, Age, Sex, by Country and by Region, 2000-2023. Geneva, World Health Organization; 2026."* [V, V169] | xlsx, no account; 2023 country file 9.7 MB (probed) | National only; modelled; latest year 2023 | WHO materials: *"Creative Commons Attribution-NonCommercial-ShareAlike 3.0 Intergovernmental Organization (CC BY-NC-SA 3.0 IGO)"* [V, V170]; data policy allows *"non-commercial, not-for-profit use of the Data for public health purposes"* [V, V171]. Allows computing and quoting for non-commercial use; tables we republish from it must carry the same NC-SA terms and credit WHO. Fits openstudy.id (non-commercial); the spec should read the licence line inside the file on first download | 7 (natural-cause, NCD+LRI and LRI baseline rates), 5 |
| **BPS WebAPI** | var 2809 crude death rate by province (SUPAS 2015); 2810/2811 infant mortality by province/regency (SUPAS 2015); 2814 under-five mortality by province (SUPAS); 2206 life expectancy (Long Form SP2020 method); regency mortality indicators from the 2020 census Long Form in provincial domains (Central Kalimantan var 1049; West Kalimantan var 391) | Free key in `.env`; probed (section 5) | No age-specific death rates for regencies; SUPAS 2015 is old; regency tables differ by province; Riau's domain returned "list-not-available" for "kematian" | Terms clause 13: use *"for both commercial and non-commercial purposes"*, copying and distributing, with citation of title, access date and author [F] ([BPS terms][bpsterms]): compute, quote and republish with credit | 7 (scaling national rates to provinces and regencies), 5 (child mortality baselines) |
| **Sample Registration System** (Kemenkes) | Verbal-autopsy causes of death; GBD used it for *"all provinces in 2014 and 2015 and with partial coverage in 2013"* [V, V177] | Reports; open microdata not found (not verified) | Partial coverage; years old | not checked | 7 (cross-check only) |
| **GBD (IHME)** | Provincial deaths and rates for Indonesia | *"We require registration before you can search and download data."* [V, V166]: **not allowed under the rules** | — | Non-commercial user agreement: *"User further declares that User will not make commercial use of the IHME Data and Data Sets"* [V, V167] | Quote instead: the GBD 2019 Indonesia paper (CC BY 4.0; [GBD Indonesia 2022][gbdindo]), for example that *"lower respiratory infections have remained a main source of DALYs in Indonesia"* [V, V196] and that *"The differences in health outcomes between the highest-performing and lowest-performing provinces have also widened since 1990."* [V, V197]; CREA's use of GBD 2023 [V, V162]; State of Global Air's 129,000 deaths from PM2.5 in Indonesia in 2021 [S] ([Databoks][soga]), unverified |
| **CREA analysis, August 2026** | Published 2026 estimate and method | Article and methodology PDF, open | Short-term, August only, 15 provinces | Licence not stated; quoting is fine. Its exposure data: TAP *"used under its non-commercial research licence"* [V, V164] | 7 |
| **Ground monitors used by CREA** | *"171 Indonesia's ground monitors from the Ministry of Environment's national network (133), the Agency for Meteorology, Climatology and Geophysics (26), and Provincial Environmental Agency's reference sites (12)"* [V, V191] | Through CREA's tracker; terms not checked | — | unknown | lead for the exposure track (6, 1, and the bias correction in 7) |
| **Published coefficients** (section 1) | Short- and long-term mortality, child mortality, visits | Papers | Mostly from richer, cleaner places | Quoting with citation | 3, 4, 5, 7 |

**Dependencies on the other tracks.** The 2026 estimate needs (a) a daily fire-PM2.5 field for 2026 by regency, with
a defined fire share and a bias correction fixed in advance (exposure track; EAC4 ends 2025-12-31, so 2026 needs CAMS
near-real-time analyses or another product); (b) regency population by age (exposure track); (c) ISPA counts by
regency, week and age for 2026 and quiet years (health-counts track).

---

## 3. Proposed measures and candidate checks

### 3.1 Question 7: our 2026 death estimate

**Three rules from the literature, to fix first.**
1. **Two numbers, never added.** (A) "deaths within days" from short-term exposure; (B) "deaths over the following
   years" from the season's addition to the 2026 annual mean. Reason: Hein: *"these short-term effects are implicitly
   included in the epidemiological assessment of the average long-term health consequences"* [V, V37]; CREA:
   *"The distinction follows the convention set by Johnston et al. (2012): short-term functions for episodic exposure,
   long-term functions for chronic exposure."* [V, V158]. Xu et al. add the two; we should not.
2. **Same exposure field, population and fire share as questions 1 and 2**, so the person-days and the deaths agree.
3. **Labelled as an estimate**, with its range on the page, beside the published estimates.

**(A) Deaths within days (short-term).**
- Exposure: daily population-weighted fire PM2.5 per regency; 3-day mean (lag 0–2); season window fixed in the spec
  (for example 1 June to the last data day, stated on the page).
- Function: central, wildfire-specific all-cause RR 1.019 per 10 µg/m³ ([Chen 2021][chen2021], [V, V72]); low end,
  all-source 1.0065 ([Orellano 2020][orellano2020], [V, V76]); high end, Chen's upper bound 1.022 [V, V72]. CREA's
  "South-East Asia" value 1.017 (1.013–1.020) [V, V161] is an alternative centre.
- Form: attributable fraction 1 − exp(−β × exposure), times daily baseline deaths (as CREA did).
- Baseline: natural (non-external) deaths, WHO GHE 2023 national rate by age applied to regency population, optionally
  scaled by BPS provincial crude death rates, applied to all ages as CREA did.
- Cap: decide whether to stop at 200 µg/m³ as Johnston did (*"with minimum and maximum concentrations of 5 and 200
  μg/m3"* [V, V52]).

**(B) Deaths over the following years (long-term).**
- Exposure: the 2026 fire contribution to the **calendar-year mean** (season total spread over 365 days), as Crippa
  [V, V21] and Kiely [V, V10] did; never the season mean.
- Method: deaths with fire minus deaths without fire (subtraction), as Kiely [V, V17].
- Functions (all computed, one named centre): GEMM non-communicable disease plus lower respiratory infection, adults
  over 25 (*"Adult (>25 y) mortality rates based on this subgroup are used"* [V, V195]), counterfactual 2.4 µg/m³
  ([Burnett 2018][burnett2018], [V, V78]; used by Kiely [V, V11]); WHO's linear 1.08 per
  10 µg/m³ ([Chen and Hoek 2020][chenhoek2020], [V, V77]); 1% per µg/m³ (Koplitz, [V, V12]) or 1.03% per µg/m³
  (Vodonos, [V, V60]). Linear functions capped at 50 µg/m³ annual mean, as Johnston, Koplitz and Grosvenor did
  [V, V53], [V, V04], [V, V34].
- Timing: the page says "over the following years", because these deaths are spread out. The US EPA's lag assumes
  *"30% of the risk reduction in Year 1, reflecting short-term effects; 50% of the risk reduction distributed across
  Years 2-5; i.e. at 12.5% per year, reflecting other cardiovascular effects; and 20% of the risk reduction
  distributed across Years 6-20, reflecting lung cancer effects"* [V, V173] ([COMEAP][comeap]).

**(C) Children under five, a separate line.** Kiely's GEMM estimate covers adults only [V, V16], so child deaths are
not already inside (B).
Two published functions: Mehta's ALRI function as Marlier used it (1.2% per µg/m³ of annual PM2.5, [V, V61]) and
Xue's fire-specific child-mortality function (2.31% per µg/m³, [V, V68]). Their published results are far apart:
1,100 under-five ALRI deaths a year (projection, three countries) against 28,900 child deaths a year (Indonesia,
2000–2014) (section 1.4). The owner picks the centre; the other is the named other end.

**The range.** Build it as a named grid, not a black box: {functions above} × {exposure bias correction: low, central,
high, fixed by the exposure track} × {baseline: WHO GHE vs UN WPP}. Report the central cell and the lowest and highest
cells, each with its plain-words recipe. Inside each cell carry the function's own 95% interval. Reason: the function
dominates the uncertainty [V, V14], and a named grid lets the page say which choice gives which end.

**Checks for question 7** (each computed only after the spec is frozen):

| Check | What is computed | Pass mark | Reason for the mark | Fails or undecidable when |
|---|---|---|---|---|
| R7-1 Replicate Crippa 2015 | Our short-term pipeline with Crippa's γ (0.00104 per µg/m³ [V, V22]), September–October 2015, Indonesia + Malaysia + Singapore, on the CAMS EAC4 field | Inside 6,153–17,270 [V, V18] | Same function, window and area: landing inside their interval shows our exposure field and arithmetic are not off by a factor | Fails: report the factor and widen our range by it. Undecidable: the 2015 fire share cannot be built from EAC4 (it has no fire-only PM2.5), or the archived fields are not restored |
| R7-2 Replicate Kiely 2015 | Our long-term GEMM pipeline on 2015, Kiely's area and months | Inside 34,672–53,948 [V, V185] | Same function; tests the annual-mean conversion and the subtraction method | Undecidable if Kiely's domain (population 477 million) cannot be matched; then report ours for Indonesia beside theirs, without a pass or fail |
| R7-3 Consistency with CREA, August 2026 | Our short-term August 2026 number with CREA's coefficients | Within a factor of 2 of 1,700 [V, V154] | CREA found its uncorrected field about half the measured values and corrected it [V, V159]; a factor of 2 is the honest tolerance between fields | Fails: the exposure fields disagree; show both and say so |
| S7-4 Baseline sanity | Our summed baseline deaths in the study regencies against BPS crude death rate × population | Within ±15% | Two respected baselines for Indonesia give 12.56 and 11.09 natural deaths per 1,000 adults aged 30+ [V, V181], [V, V182]; ±15% allows a gap of that size | Undecidable for provinces with no BPS rate |
| S7-5 Extrapolation guard | Share of (B) deaths arising where the annual fire-plus-background mean exceeds 50 µg/m³ (and of (A) on days above 200) | ≤ 25% | Most of the number should rest on concentrations the studies observed; Grosvenor notes Palangka Raya is *"beyond the scope of most studies that have correlated PM exposure and mortality"* [V, V32] | Above 25%: the page says the estimate leans on concentrations beyond the studies |
| S7-6 Exposure bias (exposure track) | Corrected field against held-out monitors | Median error within ±30% | Uncorrected fields were 35% high to 66% low in fire areas [V, V29], [V, V30], [V, V159] | Undecidable with no monitor in a province; the page names those provinces |

### 3.2 Question 5: are children hit hardest?

| Check | What is computed | Pass mark | Reason | Fails or undecidable when |
|---|---|---|---|---|
| C5-1 Child excess ratio | (extra ISPA per 1,000 children under five) ÷ (extra ISPA per 1,000 people of all ages), same regencies and weeks, extra = above the same weeks of quiet years | "Children hit harder" if the ratio's 95% interval lies above 1; "not harder" if it lies at or below 1; otherwise "unclear" | Under-fives make up a large share of ISPA in every month, so a raw share compared with their population share would mislead; only the excess over quiet years speaks to the smoke | Undecidable without an age split for both 2026 and quiet years, or if counts are cumulative from 1 January without a dated breakdown (health-counts track) |
| C5-2 Pneumonia against the literature | Measured extra child pneumonia (if weekly or monthly counts exist) against the predicted band from 1.8% per 10 µg/m³ ([V, V124]) to an odds ratio of 1.15 per 10 over 28 days ([V, V126]) | "Consistent" if inside the band; otherwise "above" or "below", with the likely reasons named in advance (reporting surges, active case finding, exposure error) | The band spans the two best-measured child coefficients | Undecidable without pneumonia counts |
| C5-3 What 1997 did | Quote-only section | Every 1997 number on the page traces to a [V] quote; verbs are the authors' ("linked to", "associated with") | Health is sensitive; 1997 studies are natural experiments, not counts | — |
| C5-4 Child deaths in 2026 | Line (C) of question 7 | The page shows both functions and names which gives which end | The published child-death estimates are far apart (section 1.4) | — |

### 3.3 Dose-response for questions 3 and 4

| Check | What is computed | Pass mark | Reason | Fails or undecidable when |
|---|---|---|---|---|
| D3-1 Literature band for extra ISPA | Predicted extra ISPA = sum over weeks of quiet-year ISPA × (exp(β × fire PM2.5) − 1), for β at 0.9% per 10 µg/m³ PM2.5 ([S, Sun 2020]), 2% per 10 µg/m³ PM10 ([V, V143]; needs a PM10-to-PM2.5 rule), 4.1% ([V, V87]) and 30% ([V, V85]) per 10 µg/m³ PM2.5 | Measured extra (question 3) ÷ predicted at the central β (owner picks: 4.1% recommended) between 0.5 and 2 = "about what the literature predicts"; above 2 = "more than predicted"; below 0.5 = "less than predicted" | Published coefficients run from 0.9% to 30% per 10 µg/m³; a factor of 2 keeps the statement informative without pretending precision | Undecidable if question 3's extra is undefined (no quiet-year baseline), or if ISPA counts mix several months without dates |
| D4-1 Lag | Distributed-lag response of weekly ISPA to weekly fire PM2.5 | "Clinics fill within days" if the peak is at lag 0–1 week; a peak beyond 3 weeks is reported as unexpected | Published lags: same day to 2 days for visits [V, V143], [V, V151]; up to 3 weeks for lower respiratory infection in small children [V, V126] | Undecidable with monthly data only |
| D4-2 Singapore clean test | Weekly polyclinic acute respiratory infections against weekly NEA PM2.5 (2016–2026), with seasonality and influenza terms; negative controls acute diarrhoea and chickenpox | Pass: respiratory association positive with 95% interval above 0, and both negative controls' intervals include 0 | Repeats Sheldon and Sankaran's design, which used chickenpox as a falsification test [V, V138] and diarrhoea as a health-trend control | Fails: if a negative control also rises, the design is confounded and the smoke effect is undecidable |

---

## 4. Risks and traps

1. **Adding short-term and long-term deaths.** Long-term functions already contain the short-term deaths [V, V37]. Xu
   et al. added them; CREA and Johnston kept them apart [V, V158].
2. **Using the season mean as an annual mean.** A three-month smoke mean treated as a year's exposure inflates long-term
   deaths several-fold. Crippa and Kiely spread the season over the year [V, V21], [V, V10]; Uda averaged over the
   year [V, V47]; Hein subtracted January–May from June–December and averaged five years [V, V38], which is easy to
   misread.
3. **Applying a long-term function to one year.** Those deaths are spread over years [V, V173]; the page must say
   "over the following years", not "in 2026".
4. **Functions far beyond their data.** Exposure near the fires exceeds what the cohorts saw: Palangka Raya is
   *"beyond the scope of most studies"* [V, V32]; GEMM's widest cohort spanned 15–84 µg/m³ [V, V80]; Crippa's
   short-term function has no Equatorial Asian studies (*"since they don't exist"* [V, V23]); the ALRI evidence comes
   from *"relatively low levels of PM2.5"* [V, V128]. Caps (50 annual, 200 daily) must be fixed in advance.
5. **Smoke toxicity.** Epidemiology leans "worse" for breathing [V, V83], [V, V86], [V, V87]; mice say smouldering
   peat is less toxic per microgram [V, V92]. Treat a smoke-specific coefficient as a named choice.
6. **Deaths brought forward by days.** Short-term deaths include some that would have happened weeks later; Sastry
   tested this in Malaysia [V, V116]. Do not convert short-term deaths into years of life lost.
7. **The 2026 exposure field.** EAC4 ends 2025-12-31. In Palangka Raya 2019, CAMS near-real-time PM2.5 was 66% below
   the sensors on days above 100 µg/m³ and 45% below on other days [V, V30], while EAC4 was 35% above on the worst days
   [V, V29]; CREA found TAP 53% low and SILAM 61% low across fire provinces [V, V159]. The fire belt has no open PM2.5
   monitor (fire-haze case). The correction must be fixed before any 2026 number is seen.
8. **Baseline deaths are modelled.** GBD's authors used verbal autopsies *"because of the lack of a comprehensive death
   registration system"* [V, V165]. Sources disagree (12.56 against 11.09 natural deaths per 1,000 adults aged 30+
   [V, V181], [V, V182]); islands differ from the national rate (*"5.50 and 6.41 natural deaths per 1000 population (compared to 6.71 per 1000 at the national-level
   from WHO's GHE database)"* [V, V180]).
9. **No GBD download.** CREA used GBD 2023 provincial deaths [V, V162]; ours will use WHO and UN rates, so the two will
   differ by baseline alone.
10. **Child deaths: published estimates far apart** ([V, V58] against [V, V70]), a null study in Malaysia [V, V123], and
    no clear link for overall PM2.5 in pooled surveys [V, V190] but a strong one for carbonaceous PM2.5 [V, V103].
11. **Like with like.** Published estimates cover different areas (Indonesia + Malaysia + Singapore; Sumatra and
    Kalimantan; 15 provinces), windows (September–October; August–October; July–October; a calendar year; one month)
    and ages (adults; all ages; children). Every comparison on the page states them.
12. **El Niño confounding.** Koplitz did not remove effects of heat and dust, *"such as heat waves or excess airborne
    dust from the drier conditions"* [V, V183]. ISPA has its own seasons (rains, influenza, RSV).
13. **Weak Indonesian dose-response studies.** Monthly correlations [V, V146], [V, V147], [V, V148] cannot supply β.
14. **An implausible birth-weight figure.** The 19.96% fall [V, V130] is a conference result; do not quote it on the
    page without the full paper.
15. **Ozone and gases left out.** Ozone carried 22.4% of landscape-fire deaths in Xu et al. [V, V192]; a PM2.5-only
    estimate is lower for that reason.
16. **Second-hand numbers.** Sastry's effect sizes [S] and the Sheldon and Sankaran percentages (preliminary draft)
    stay off the page; the published abstract's standard-deviation result [V, V135] can be quoted.
17. **Words.** "Estimated excess deaths", "linked to"; never "killed". Kemenkes counts are "ISPA cases recorded in
    smoke-affected areas". Officials and CREA's report of them are quoted with dates.
18. **The season is not over.** As of late October 2026 the season may still be running; fix the window and say "to
    <date>" on the page.

---

## 5. Seen

### 5.1 Probes run (data services; metadata or one small slice)

| # | Service and call | What it returned |
|---|---|---|
| 1 | UN WPP 2024, HEAD on `WPP2024_Life_Table_Abridged_Medium_1950-2023.csv.gz` | 200; 144,479,958 bytes; last modified 13 Dec 2024 (over 100 MB, not to be used) |
| 2 | UN WPP 2024, HEAD on `WPP2024_DeathsBySingleAgeSex_Medium_1950-2023.csv.gz` | 200; 45,178,348 bytes |
| 3 | UN WPP 2024, HEAD on `WPP2024_Demographic_Indicators_Medium.csv.gz` | 200; 16,557,272 bytes |
| 4 | UN WPP 2024, HEAD on `WPP2024_DeathsBySingleAgeSex_Medium_2024-2100.csv.gz` | 200; 48,452,229 bytes |
| 5 | UN WPP 2024, HEAD on `WPP2024_PopulationBySingleAgeSex_Medium_2024-2100.csv.gz` | 200; 66,954,143 bytes |
| 6 | UN WPP 2024, HEAD on `WPP2024_Life_Table_Abridged_Medium_2024-2100.csv.gz` | 200; 148,739,104 bytes (over 100 MB) |
| 7 | WHO GHE page (saved) | Lists country files by age and sex for 2000, 2010, 2015, 2019–2023, dated 2026-10-01 |
| 8 | WHO GHE, HEAD on the 2023 country-by-age-and-sex xlsx | 200; 9,684,522 bytes; last modified 2 Oct 2026 |
| 9 | BPS WebAPI `list/model/var`, domain 0000, keyword "angka kematian" | 23 variables; 2809 crude death rate by province (SUPAS); 2810/2811 infant mortality by province/regency (SUPAS); 2812/2813 child mortality; 2814 under-five mortality by province (SUPAS); SDG tables 1349, 1373, 1374, 1379 |
| 10 | same, keyword "kematian bayi" | 12 variables (2810, 2811, 1383–1388, 1568, 1569, 1572) |
| 11 | same, domain 6200 (Central Kalimantan), keyword "kematian" | 1029 (projection: TFR and IMR by regency); 1049 (SP2020 Long Form: infant, under-five and child mortality by regency) |
| 12 | same, domain 0000, keyword "Long Form" | 2205, 2206 (life expectancy, Long Form SP2020), 2207 |
| 13 | same, domain 0000, keyword "kematian kasar" | 2809 only |
| 14 | same, domain 1400 (Riau), keyword "kematian" | "list-not-available" |
| 15 | same, domain 6100 (West Kalimantan), keyword "kematian" | 391 (infant and under-five mortality by regency, percent) |
| 16 | IOP supplementary page for Koplitz 2016 | Bot check (Radware); supplement not read |
| 17 | IPCC-hosted copy of WHO's 1999 background papers, HEAD | 403 |

BPS responses are saved with the key removed (`probes/bps_probe_kematian.json`, `probes/bps_probe_lf.json`). Literature
services used: Europe PMC REST (search and full text), NCBI E-utilities (abstracts), Crossref and DOAJ (metadata).

### 5.2 Published figures that bear directly on a question

- **Question 7, deaths by season:** 2015: 11,880 (6,153–17,270) [V, V18]; 75,600 a year if repeated [V, V187];
  44,040 (34,672–53,948) [V, V08], [V, V185]; 106,000 with Koplitz's function [V, V13]; 100,300, Indonesia 91,600
  (24,000–159,200) [V, V01], [V, V02]; Kalimantan and Sumatra 75,014, Central Kalimantan 4,910 [V, V27]. 2019: more
  than 87,000 nationwide; 51,377; 3,276; over 1,200 in the Palangka Raya region [V, V26], [V, V27]. 2004–2015:
  131,700 [V, V09]. 2013–2017 average: 33,100 adults (31,200–35,700) and 2,900 infants, 19,900–64,800 across functions
  [V, V193], [V, V36]. 2011–2015 Central Kalimantan: 648 a year [V, V45]. 2020–2029 projection: 36,000 adults and
  1,100 under-fives a year [V, V57], [V, V58]. August 2026: 1,700 attributed to fire smoke [V, V154]; Kalimantan
  residents' risk *"three to four times higher than those in Java"* [V, V156]; about 120 a day [V, V163]. Global: 339,000 a year
  [V, V48]; 1.53 million a year [V, V64]; review: about 100,000 in Southeast Asia [V, V62]. Chronic burden of fire
  smoke as summarised by CREA: 33,000–44,000 a year [V, V157].
- **Question 5, children:** 15,600 missing children in 1997 [V, V104]; a 20% rise in under-3 mortality if mostly child
  and infant deaths [V, V105]; half a standard deviation in height at 17 [V, V110]; lower lung capacity 10 years on
  [V, V112]; 28,900 child deaths a year in Indonesia 2000–2014 [V, V70]; 2,900 infant deaths a year [V, V193]; 1,100
  under-five deaths a year (projection) [V, V58]; Malaysia null [V, V123]; pneumonia 1.5 to 25 times in Southeast
  Kalimantan, 1997 [V, V121]; nearly 10 million children at risk in 2019 [V, V132], 2.4 million under five [V, V134];
  12,600 of 50,891 ISPA cases among children 5 or under by 1 September 2026, as reported by CREA [V, V184].
- **Questions 3 and 4, dose-response:** see the table in section 1.7 (V83, V85, V87, V118, V124, V126, V135–V141,
  V143, V149, V151, V152; Sun 2020 [S]).
- **Question 6 (for the exposure track):** CAMS EAC4 35% high on the worst days in Palangka Raya 2019 [V, V29]; NRT
  66% and 45% low [V, V30]; TAP 53% low and SILAM 61% low in fire provinces [V, V159]; 171 monitors in CREA's tracker
  [V, V191]; PM10 3,741 µg/m³ in Palangka Raya on 20 October 2015 [V, V96].

### 5.3 Not reached or not verified

- Koplitz 2016 supplement (health method details): IOP bot check.
- WHO 1999 background papers (Indonesian 1997 health counts, Dawud's chapter): IPCC copy 403; WHO copy not found.
- Sastry 2002 full text (RAND copies 403; DTIC 403); effect sizes only from second-hand summaries [S].
- Rosales-Rueda and Triyana full text (paywall); abstract via RePEc [V].
- Lo Bue 2019 (schooling) [S]/[T]; Caro-Burnett et al. (2006 fires and birth weight) [S], Hiroshima link 404.
- Ardiyani 2024 full text (E3S site 403); abstract via DOAJ [V].
- Sun et al. 2020 (China outpatient meta-analysis) [S]; Springer login redirect.
- Wooster et al. 2018 (peat emission factors; MDPI 403).
- UN WPP licence on population.un.org (JavaScript page); confirmed through the UN's own wpp2024 R package README [V].
- BPS terms of use: fetch summary only [F].
- State of Global Air figure for Indonesia (129,000 PM2.5 deaths in 2021) [S], from a news site.
- 2023 season: no published death estimate found.

### 5.4 The quote check

`python3 -I scripts/check_quotes.py quotes.tsv text` → `[V] quotes checked: 198; found: 198; missing: 0`.
Normalisation: Unicode NFKC, dashes and quotes unified, soft hyphens removed, whitespace collapsed, and line-break
hyphens tried both joined and kept.

A second script checks this report itself: every inline quote followed by a V-number must appear in that V-number's
saved copy. `python3 -I scripts/check_report_quotes.py <this report> quotes.tsv text` → `inline quotes tied to a
V-id: 129; found in saved copy: 129; problems: 0`; two inline quotes are tagged [S] and [F] and cannot be checked.

---

## Decisions for the owner

1. **Headline for question 7.** Show both "deaths within days" (short-term) and "deaths over the following years"
   (long-term) as two separate numbers, never summed (recommended); or only one of them.
2. **Smoke toxicity.** Centre on a smoke-specific coefficient (Chen 2021, as CREA did) or on equal toxicity (all-source
   coefficients, as Hein and Kiely did), with the other as an end of the range.
3. **Long-term centre.** GEMM (as Kiely), WHO's linear 1.08 per 10 µg/m³, or 1% per µg/m³ (as Koplitz); the others
   become the ends.
4. **Children.** Which child-death function is the centre (Mehta's ALRI, as Marlier; or Xue's fire-specific
   function), and whether to show child deaths at all, given how far apart the published estimates are.
5. **Baseline deaths.** WHO GHE 2023 rates applied to regency populations, scaled by BPS provincial crude death rates
   or not; UN WPP 2026 projection as the alternative.
6. **Exposure correction** (with the exposure track): which monitors, which method, fixed before the 2026 numbers.
7. **Season window** for 2026 and the quiet years used as the baseline for questions 3 and 5.
8. **Area.** Indonesia only for our estimate (recommended), with Malaysia and Singapore kept for the clinic clean test.
9. **Central β for the ISPA literature band** (D3-1): 4.1% per 10 µg/m³ (biomass-burning respiratory visits)
   recommended.

---

## Sources

Saved copies are under `sources/<id>/` in the scratch folder; `sources_index.tsv` lists each fetched URL, status and
size.

| ID (saved copy) | Reference | URL |
|---|---|---|
| koplitz2016 | Koplitz S.N. et al. (2016). Public health impacts of the severe haze in Equatorial Asia in September–October 2015. Environ. Res. Lett. 11:094023 | [koplitz2016] |
| kiely2020 | Kiely L. et al. (2020). Air quality and health impacts of vegetation and peat fires in Equatorial Asia during 2004–2015. Environ. Res. Lett. 15:094054 (NOAA repository copy) | [kiely2020] |
| crippa2016 | Crippa P. et al. (2016). Population exposure to hazardous air quality due to the 2015 fires in Equatorial Asia. Sci. Rep. 6:37074 | [crippa2016] |
| grosvenor2024 | Grosvenor M.J. et al. (2024). Catastrophic impact of extreme 2019 Indonesian peatland fires on urban air quality and health. Commun. Earth Environ. 5:649 | [grosvenor2024] |
| hein2022 | Hein L. et al. (2022). The health impacts of Indonesian peatland fires. Environ. Health 21:62 | [hein2022] |
| uda2019 | Uda S.K., Hein L., Atmoko D. (2019). Assessing the health impacts of peatland fires: Central Kalimantan. Environ. Sci. Pollut. Res. 26:31315 | [uda2019] |
| johnston2012 | Johnston F.H. et al. (2012). Estimated global mortality attributable to smoke from landscape fires. EHP 120:695 | [johnston2012] |
| marlier2013 | Marlier M.E. et al. (2013). El Niño and health risks from landscape fire emissions in Southeast Asia. Nat. Clim. Change 3:131 | [marlier2013] |
| marlier2019 | Marlier M.E. et al. (2019). Fires, smoke exposure, and public health. GeoHealth 3:178 | [marlier2019] |
| phung2022 | Phung V.L.H. et al. (2022). A scoping review on the health effects of smoke haze in Southeast Asia. PLoS ONE 17:e0274433 | [phung2022] |
| xu2024, xu2024_abs | Xu R. et al. (2024). Global, regional, and national mortality burden attributable to air pollution from landscape fires. Lancet 404:2447 (LSHTM accepted manuscript; PubMed abstract) | [xu2024] |
| xue2021_abs | Xue T. et al. (2021). Landscape fire smoke and child mortality in LMICs. Lancet Planet. Health 5:e588 | [xue2021] |
| chen2021_abs | Chen G. et al. (2021). Mortality risk attributable to wildfire-related PM2.5: 749 locations. Lancet Planet. Health 5:e579 | [chen2021] |
| liu2019_abs | Liu C. et al. (2019). Ambient particulate air pollution and daily mortality in 652 cities. NEJM 381:705 | [liu2019] |
| orellano2020_abs | Orellano P. et al. (2020). Short-term exposure to PM and mortality: systematic review. Environ. Int. 142:105876 | [orellano2020] |
| chenhoek2020_abs | Chen J., Hoek G. (2020). Long-term exposure to PM and mortality: systematic review. Environ. Int. 143:105974 | [chenhoek2020] |
| burnett2018 | Burnett R. et al. (2018). Global estimates of mortality associated with long-term exposure to outdoor PM2.5. PNAS 115:9592 | [burnett2018] |
| atkinson2014 | Atkinson R.W. et al. (2014). PM2.5 and daily mortality and hospital admissions: meta-analysis. Thorax 69:660 | [atkinson2014] |
| aguilera2021 | Aguilera R. et al. (2021). Wildfire smoke impacts respiratory health more than fine particles from other sources. Nat. Commun. 12:1493 | [aguilera2021] |
| aguilera2021ped_abs | Aguilera R. et al. (2021). Fine particles in wildfire smoke and pediatric respiratory health in California. Pediatrics 147:e2020027128 | [aguilera2021ped] |
| karanasiou2021_abs | Karanasiou A. et al. (2021). Short-term health effects from outdoor exposure to biomass burning emissions: a review. Sci. Total Environ. 781:146739 | [karanasiou2021] |
| reid2016 | Reid C.E. et al. (2016). Critical review of health impacts of wildfire smoke exposure. EHP 124:1334 | [reid2016] |
| kim2018 | Kim Y.H. et al. (2018). Mutagenicity and lung toxicity of smoldering vs. flaming emissions. EHP 126:017011 | [kim2018] |
| stockwell2016 | Stockwell C.E. et al. (2016). Field measurements of trace gases and aerosols emitted by peat fires in Central Kalimantan. ACP 16:11711 | [stockwell2016] |
| jayarathne2018 | Jayarathne T. et al. (2018). Chemical characterization of PM2.5 emitted by peat fires in Central Kalimantan. ACP 18:2585 | [jayarathne2018] |
| see2007_abs | See S.W. et al. (2007). PM2.5 in Sumatra during a peat fire episode. Environ. Sci. Technol. 41:3488 | [see2007] |
| pavagadhi2013_abs | Pavagadhi S. et al. (2013). Urban aerosols during an Indonesian biomass burning episode. Environ. Sci. Pollut. Res. 20:2569 | [pavagadhi2013] |
| kunii2002_abs | Kunii O. et al. (2002). The 1997 haze disaster in Indonesia. Arch. Environ. Health 57:16 | [kunii2002] |
| goyal2019_abs | Goyal N., Karra M., Canning D. (2019). Early-life PM2.5 and infant mortality in 43 LMICs. Int. J. Epidemiol. 48:1125 | [goyal2019] |
| jayachandran2009_jhr, jayachandran2008wp | Jayachandran S. (2009). Air quality and early-life mortality: Indonesia's wildfires. J. Hum. Resour. 44:916; NBER WP 14011 (2008) | [jayachandran2009] |
| tansoo2019_abs | Tan-Soo J.-S., Pattanayak S.K. (2019). Forest fires, haze, and early-life exposure in Indonesia. PNAS 116:5239 | [tansoo2019] |
| rosales2019_repec | Rosales-Rueda M., Triyana M. (2019). The persistent effects of early-life exposure to air pollution. J. Hum. Resour. 54:1037 | [rosales2019] |
| frankenberg2005_abs | Frankenberg E., McKee D., Thomas D. (2005). Health consequences of forest fires in Indonesia. Demography 42:109 | [frankenberg2005] |
| kim2017_abs | Kim Y., Knowles S., Manley J., Radoias V. (2017). Long-run health consequences of air pollution: Indonesia's 1997 fires. Econ. Hum. Biol. 26:186 | [kim2017] |
| sastry2002_abs | Sastry N. (2002). Forest fires, air pollution, and mortality in Southeast Asia. Demography 39:1 | [sastry2002] |
| mott2005_abs | Mott J.A. et al. (2005). Cardiorespiratory hospitalizations, 1997 fires, Kuching. Int. J. Hyg. Environ. Health 208:75 | [mott2005] |
| emmanuel2000_abs | Emmanuel S.C. (2000). Impact to lung health of haze from forest fires: the Singapore experience. Respirology 5:175 | [emmanuel2000] |
| aditama2000_abs | Aditama T.Y. (2000). Impact of haze from forest fire to respiratory health: Indonesian experience. Respirology 5:169 | [aditama2000] |
| fao_a0789e10 | FAO, "Forests and human health: health guidelines for vegetation fire events" (citing WHO 2000, Vegetation fires) | [fao] |
| malaysia_u5_2022_abs | Phung V.L.H. et al. (2022). Smoke haze and under-five mortality in Malaysia. Int. J. Epidemiol. 51:155 | [malaysiau5] |
| nhung2017_abs | Nhung N.T.T. et al. (2017). Short-term air pollution and pneumonia in children: meta-analysis. Environ. Pollut. 230:1000 | [nhung2017] |
| horne2018_abs | Horne B.D. et al. (2018). Short-term elevation of PM2.5 and acute lower respiratory infection. AJRCCM 198:759 | [horne2018] |
| mehta2013 | Mehta S. et al. (2013). Ambient particulate air pollution and ALRI: systematic review. Air Qual. Atmos. Health 6:69 | [mehta2013] |
| holstius2012 | Holstius D.M. et al. (2012). Birth weight following pregnancy during the 2003 Southern California wildfires. EHP 120:1340 | [holstius2012] |
| ardiyani2024_doaj | Ardiyani V. et al. (2024). Prenatal exposure to wildfire smoke and birth weight, 2015–2019. E3S Web Conf. 485:07010 (DOAJ record) | [ardiyani2024] |
| unicef2019 | UNICEF press release, 23/24 September 2019 | [unicef2019] |
| sheldon2017_abs, sheldon_aea_page | Sheldon T.L., Sankaran C. (2017). The impact of Indonesian forest fires on Singaporean pollution and health. AER P&P 107:526 (abstract; AEA 2017 preliminary draft) | [sheldon2017] |
| ho2020_abs | Ho A.F.W. et al. (2020). Air pollution, haze and emergency department visits in Singapore. Ann. Acad. Med. Singap. 49:78 | [ho2020] |
| ho2019review | Ho A.F.W. et al. (2019). Acute health impacts of the Southeast Asian transboundary haze problem: a review. IJERPH 16:3286 | [ho2019review] |
| mueller2020 | Mueller W. et al. (2020). PM and biomass burning: respiratory and cardiovascular hospital visits in northern Thailand. Environ. Health 19:77 | [mueller2020] |
| haryanto2026 | Haryanto B. et al. (2026). Climate change adaptation to smoke haze for improved child health in Southeast Asia: Palembang. Ann. Glob. Health 92(1):52 | [haryanto2026] |
| bkm_pekanbaru | Irawan A., Sutomo A.H., Sukandarrumidi (2017). ISPU, meteorology and ISPA in Pekanbaru. Berita Kedokteran Masyarakat 33(5):225 | [bkm2017] |
| hutchinson2018 | Hutchinson J.A. et al. (2018). The San Diego 2007 wildfires and Medi-Cal visits. PLoS Med. 15:e1002601 | [hutchinson2018] |
| rappold2011 | Rappold A.G. et al. (2011). Peat bog wildfire smoke and cardiopulmonary emergency visits. EHP 119:1415 | [rappold2011] |
| crea2026_article, crea2026_method, crea2026_pers | CREA (14 Sep 2026). Choking on inaction: Indonesia's fires led to 1,700 deaths in August; methodology PDF; Indonesian press release | [crea2026]; [crea2026method] |
| gbd2019indo | GBD 2019 Indonesia Subnational Collaborators (2022). The state of health in Indonesia's provinces. Lancet Glob. Health 10:e1632 | [gbdindo] |
| ihme_account_support, ihme_user_agreement | IHME account support page; Free-of-Charge Non-Commercial User Agreement | [ihme]; [ihmeagreement] |
| who_ghe_page, who_permissions, who_data_policy | WHO Global Health Estimates page; WHO copyright and licensing; WHO data policy | [whoghe]; [whoperm]; [whodata] |
| wpp2024_rpkg_readme | UN DESA wpp2024 R package README (data copyright line) | [wppreadme] |
| comeap_cessation | Walton H.A., COMEAP working paper: cessation lags | [comeap] |
| — [F] | BPS Terms of Use (fetch summary) | [bpsterms] |
| — [S] | Sun et al. (2020), PM2.5 and respiratory diseases in China, Stoch. Environ. Res. Risk Assess. | [sun2020] |
| lobue2019_crossref [T] | Lo Bue M.C. (2019). Early childhood during Indonesia's wildfires. Econ. Dev. Cult. Change | [lobue2019] |
| — [S] | Databoks citing State of Global Air 2024 | [soga] |

[koplitz2016]: https://doi.org/10.1088/1748-9326/11/9/094023
[kiely2020]: https://repository.library.noaa.gov/view/noaa/32242/noaa_32242_DS1.pdf
[crippa2016]: https://doi.org/10.1038/srep37074
[grosvenor2024]: https://doi.org/10.1038/s43247-024-01813-w
[hein2022]: https://doi.org/10.1186/s12940-022-00872-w
[uda2019]: https://doi.org/10.1007/s11356-019-06264-x
[johnston2012]: https://doi.org/10.1289/ehp.1104422
[marlier2013]: https://doi.org/10.1038/nclimate1658
[marlier2019]: https://doi.org/10.1029/2019GH000191
[phung2022]: https://doi.org/10.1371/journal.pone.0274433
[xu2024]: https://doi.org/10.1016/S0140-6736(24)02251-7
[xue2021]: https://doi.org/10.1016/S2542-5196(21)00153-4
[chen2021]: https://doi.org/10.1016/S2542-5196(21)00200-X
[liu2019]: https://doi.org/10.1056/NEJMoa1817364
[orellano2020]: https://doi.org/10.1016/j.envint.2020.105876
[chenhoek2020]: https://doi.org/10.1016/j.envint.2020.105974
[burnett2018]: https://doi.org/10.1073/pnas.1803222115
[atkinson2014]: https://doi.org/10.1136/thoraxjnl-2013-204492
[aguilera2021]: https://doi.org/10.1038/s41467-021-21708-0
[aguilera2021ped]: https://doi.org/10.1542/peds.2020-027128
[karanasiou2021]: https://doi.org/10.1016/j.scitotenv.2021.146739
[reid2016]: https://doi.org/10.1289/ehp.1409277
[kim2018]: https://doi.org/10.1289/EHP2200
[stockwell2016]: https://doi.org/10.5194/acp-16-11711-2016
[jayarathne2018]: https://doi.org/10.5194/acp-18-2585-2018
[see2007]: https://doi.org/10.1021/es061943k
[pavagadhi2013]: https://doi.org/10.1007/s11356-012-1157-9
[kunii2002]: https://doi.org/10.1080/00039890209602912
[goyal2019]: https://doi.org/10.1093/ije/dyz090
[jayachandran2009]: https://jhr.uwpress.org/content/44/4/916
[tansoo2019]: https://doi.org/10.1073/pnas.1802876116
[rosales2019]: https://econpapers.repec.org/RePEc:uwp:jhriss:v:54:y:2019:i:4:p:1037-1080
[frankenberg2005]: https://doi.org/10.1353/dem.2005.0004
[kim2017]: https://doi.org/10.1016/j.ehb.2017.03.006
[sastry2002]: https://doi.org/10.1353/dem.2002.0009
[mott2005]: https://doi.org/10.1016/j.ijheh.2005.01.018
[emmanuel2000]: https://doi.org/10.1046/j.1440-1843.2000.00247.x
[aditama2000]: https://doi.org/10.1046/j.1440-1843.2000.00246.x
[fao]: https://www.fao.org/4/a0789e/a0789e10.htm
[malaysiau5]: https://doi.org/10.1093/ije/dyab100
[nhung2017]: https://doi.org/10.1016/j.envpol.2017.07.063
[horne2018]: https://doi.org/10.1164/rccm.201709-1883OC
[mehta2013]: https://doi.org/10.1007/s11869-011-0146-3
[holstius2012]: https://doi.org/10.1289/ehp.1104515
[ardiyani2024]: https://doi.org/10.1051/e3sconf/202448507010
[unicef2019]: https://www.unicef.org/press-releases/indonesia-10-million-children-risk-air-pollution-due-wild-forest-fires
[sheldon2017]: https://doi.org/10.1257/aer.p20171134
[ho2020]: https://pubmed.ncbi.nlm.nih.gov/32246709/
[ho2019review]: https://doi.org/10.3390/ijerph16183286
[mueller2020]: https://doi.org/10.1186/s12940-020-00629-3
[haryanto2026]: https://doi.org/10.5334/aogh.5211
[bkm2017]: https://journal.ugm.ac.id/bkm/article/download/12669/20379
[hutchinson2018]: https://doi.org/10.1371/journal.pmed.1002601
[rappold2011]: https://doi.org/10.1289/ehp.1003206
[crea2026]: https://energyandcleanair.org/indonesias-fires-led-to-1700-deaths-in-august-but-regular-air-pollution-even-more/
[crea2026method]: https://energyandcleanair.org/wp/wp-content/uploads/2026/09/EN-Methodology_Choking-on-inaction-August-2026.pdf
[gbdindo]: https://doi.org/10.1016/S2214-109X(22)00371-0
[ihme]: https://www.healthdata.org/account-support
[ihmeagreement]: https://www.healthdata.org/sites/default/files/files/free-of-charge_non-commercial_user_agreement.pdf
[whoghe]: https://www.who.int/data/gho/data/themes/mortality-and-global-health-estimates/ghe-leading-causes-of-death
[whoperm]: https://www.who.int/about/policies/publishing/copyright
[whodata]: https://www.who.int/about/policies/publishing/data-policy
[wppreadme]: https://raw.githubusercontent.com/PPgp/wpp2024/main/README.md
[comeap]: https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/304655/COMEAP_development_of_proposals_for_cessation_lags.pdf
[bpsterms]: https://www.bps.go.id/en/term-of-use
[sun2020]: https://link.springer.com/article/10.1007/s00477-020-01786-0
[lobue2019]: https://doi.org/10.1086/700099
[soga]: https://databoks.katadata.co.id/en/economics-macro/statistics/ce95119ecb91f5a/deaths-from-pm25-pollution-in-indonesia-have-shown-an-increasing-trend-since-1990
