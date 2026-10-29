# How many Indonesians are poor: 8% or 60%? A revamp proposal

*Draft 1, 29 October 2026. The decisions in section 7 are open.*
- **Status:** written blind. No trend, ranking, share, correlation or model score about poverty was computed for it. The only arithmetic, on file sizes, is marked "our arithmetic".
- **Research:** four reports in `docs/poverty/research/`:
  - `measurement.md`: how poverty is counted, the World Bank's lines, the long series (Q1, Q2, Q4);
  - `who-where.md`: where the poor are, who they are, who sits just above the line, and welfare outcomes by regency (Q3, Q5, Q6);
  - `help.md`: whether social assistance reaches the poor, DTSEN and gentengisasi (Q7);
  - `satellites.md`: satellite and AI poverty maps, and whether new roofs can fool them (Q8).
- **Quotes:** 769 were found word for word in saved copies (155, 243, 224 and 147). Each was checked by script twice, by the researcher and again by me. The copies are in `cases/poverty-map/data/research-2026-10-29/<track>/` (git-ignored), moved there from the session scratchpad.
- **It replaces the current case** (/poverty/, "Can a satellite tell you which districts are poor?"). That question becomes the first half of question 8.

## In short

**The plan.** It answers the eight questions from published, open records:
- BPS's poverty releases, books and WebAPI tables, 1976 to March 2026;
- the World Bank's Poverty and Inequality Platform (PIP), which can count Indonesians below any line from the same survey BPS uses;
- BPS's tables of who receives aid by spending level;
- open satellite data (AlphaEarth embeddings, Open Buildings Temporal, night lights) for question 8.

About 30 checks are fixed in a spec before any result. National checks run on the laptop. The satellite run takes under half a day on the research VM. The regency checks and the aid checks wait for BPS's two late-November books, which nobody on the project has seen. The result is one main page at /poverty/, story first, with a "find your regency" tool.

**The owner's eight questions** (approved 29 October 2026, before the research):
1. How many Indonesians are poor: 8% or 60%?
2. What does the poverty line buy?
3. Where are the poor?
4. Is poverty falling, and how fast?
5. Who is poor?
6. How many live just above the line?
7. Does help reach the poor? (including DTSEN, and whether gentengisasi could make families look less poor on paper)
8. Can satellites and AI map poverty, and can they be fooled? (including gentengisasi's places as a test)

**What the research found:**
- **8% and 60% come from one survey.** BPS counts people whose spending is below the cost of a basic Indonesian basket: 8.07% in March 2026. The World Bank counts people below the line typical of upper-middle-income countries, US$8.30 a day: 64.1% in 2025. BPS and the World Bank said together on 10 September 2026 that the gap is «mainly about the poverty line, not worsening living conditions». BPS's line is «about US$3.60 per day», between the World Bank's $3.00 and $4.20 lines.
- **The "60%" in circulation is an older measure:** 60.3% for 2024 at $6.85 a day in 2017 prices. World Bank figures move between releases: its 2024 rate at $8.30 was 68.3 in June 2025 and 68.1 in October 2026.
- **The line buys a basic diet and a small allowance.** In March 2026 it was Rp669,235 per person a month, three quarters of it food (2,100 kcal a day, priced from what households just above the line buy). Rice is the largest item, and filter clove cigarettes the second. For the average poor household of 4.62 people it is Rp3,091,866 a month.
- **The long series breaks several times.** It runs from 1976, but the method changed in 1998, reference months changed, there was no September round in 2023, and February fieldwork replaced March in 2025 and 2026. National and provincial figures share one method only since 2007. BPS says a new method is under study, with nothing decided as of 8 September 2026.
- **Regency figures are softer than they look.** BPS carries each regency's line forward from last year and anchors its rate to the province's change. It publishes no regency standard errors.
- **Rate and count point to different places.** In March 2026 Maluku–Papua had the highest rate (18.06%) but 1.44 million poor; Java had 12.02 million of the 22.93 million.
- **Who:** in March 2025, poor households were larger (4.72 people against 3.73), 45.67% lived mainly off farming, and 62.29% of poor household heads worked informally.
- **Just above the line:** BPS put 24.42% of people between 1 and 1.5 times the line in September 2024. No published figure gives the share within 10% or 20% of the line; PIP can.
- **Aid by spending level** is published by BPS only in its annual macro-poverty book (editions 2017–2025). The 2026 edition, due around late November, is unseen.
- **Two yardsticks give different "error" rates.** BPS reported a 0.06% inclusion error for early 2026, measured against DTSEN's own ranking. Calculations against Susenas spending put PKH's exclusion error at 76.6% (CORE, citing Yusuf, Susenas 2025). They measure different things.
- **DTSEN** ranks families with a proxy-means test of 39 variables, including "housing conditions". The weights are unpublished, and no official document found names roof material.
- **Roof type barely marks poverty in BPS's own table.** In March 2025, 6.61% of households under concrete, tile or shingle roofs were poor, against 6.89% under zinc or asbestos.
- **Gentengisasi is a supply of clay tiles into the home-repair programme (BSPS, Rp20 million a house), not a list of houses.** Announced on 2 February 2026, it started on 11 March in Jatiwangi, Majalengka. The Menteng Tenggulun pilot in Jakarta (152 houses) is the only finished cluster known to include roofs. The big launches are 8 November (Majalengka) and 4 December (Kebumen).
- **A 10 m satellite can probably not see one village's new roofs.** Clay roofs look like clay soil, and even 3 m imagery separated asbestos from tile roofs with only 68% accuracy in North Bandung. A Kenyan cash-transfer trial did show that roofs upgraded by a programme bias satellite wealth estimates.
- **Newer satellite data are open but big.** AlphaEarth embeddings (2017–2025, 10 m, CC BY 4.0) are about 1.2 TB a year over Indonesia; Open Buildings Temporal (2016–2023) about 0.53 TB a year. Both carry overviews, so averages can be read without moving the full files.
- **Published work agrees that holding whole regions out costs accuracy.** The newest Indonesian map (ADB with BPS, December 2025) states no held-out design and is calibrated to official totals. No study was found, other than the old case, that held out Indonesian provinces for a satellite model of BPS's poverty rate.

**What came before.**
- The current case trained a model on 110 million building footprints, WorldPop, night lights and land cover, against BPS's regency rates for 2016–2025.
- Its deciding check (G-F1) failed. With one whole province held out at a time it scored R² 0.395 (ρ 0.546, RMSE 5.38 points); a random split of the same rows scored 0.653. Night lights alone scored 0.394.
- Inside a province it ordered regencies at ρ 0.50, and 57% of its squared error was a constant offset per province. The page publishes official rates only, no model map.
- Its README's closing sentence blames the poverty line for the province offsets, which its own review measured at R² 0.014. The new page does not repeat it.
- Its data (192 MB) are in the backup bucket. Its BPS code sends a browser user-agent; BPS's current API terms forbid hiding or faking an application's identity.

**New:**
- the BPS–World Bank statement as the frame for question 1, tested by counting with PIP at BPS's own line;
- what the line buys, and its real value over time;
- the near-poor within 10% and 20% of the line;
- who receives aid by spending level, on the unseen 2026 edition;
- DTSEN and gentengisasi, measured and quoted;
- newer satellite data, scored before any calibration, with both kinds of R²;
- a roof test pre-registered now, scored when the roofs are on;
- "find your regency".

## 1. The questions and what answers them

| Question | Evidence | Checks |
|---|---|---|
| 1. 8% or 60% | BPS releases; PIP at BPS's line and at $3.00, $4.20, $8.30; the joint statement | Q1-1 |
| 2. What the line buys | BPS line composition; regency lines; a cost-of-diet benchmark | Q2-1 |
| 3. Where | BPS regency counts and rates; island and province tables | Q3-1 to Q3-3 |
| 4. Falling, how fast | BPS March rounds 2011–2026; PIP at a fixed line; CPI; P1 and P2 | Q4-1 to Q4-5 |
| 5. Who | BPS household profiles (var 207), rates by age (var 1539), BPS–UNICEF; SSGI 2024 stunting | Q5-1 to Q5-5 |
| 6. Just above the line | BPS's published bands; PIP calibrated to BPS's count; rice's share of the line | Q6-1, Q6-2 |
| 7. Does help reach the poor | BPS aid tables by spending (2026 edition); official statements; budget documents; housing-ministry releases | Q7-1 to Q7-3 |
| 8. Satellites and AI | Old features against AlphaEarth, Open Buildings Temporal, night lights; Sentinel-2 and AlphaEarth at gentengisasi places | Q8-S1 to Q8-S5, Q8-G1 to Q8-G5 |

## 2. Candidate checks (final marks fixed in the spec)

**Seen before the checks** (named in the spec):
- **The old case's records:**
  - every result in `satellites.md` §1.1: LOPO, random and block skill; feature-family scores; within-province ρ; offset share; persistence; noise; calibration; RWI checks;
  - the 2025 regency line spread (Rp344,125 to Rp1,253,343);
  - the 2025 between-province share of variance (0.7155).
- **BPS's published figures:**
  - every poverty round 2015–2026 (BRS Figure 1); line composition and household lines 2024–2026; P1 and P2 for the last three rounds; extreme poverty 0.85% (March 2025);
  - the vulnerable band (24.42% in September 2024; 20.56% in 2019 and 24.23% in 2024);
  - the March 2025 household profiles; roof headcounts 2025;
  - the aid tables in the 2017–2025 editions (food aid by decile; PKH and PIP by quintile, 2025 and the ends of 2020);
  - aid coverage 2022–2026 (SKR 2026); child poverty 2019–2022 at several multiples of the line.
- **In passing:**
  - the first rows of several DIKK 2025 tables;
  - SSGI 2024 rows for Aceh and North Sumatra;
  - some province rows of the March 2026 tables;
  - PAKMI 2025's urban sampling errors from Aceh to East Kalimantan.
- **Others:**
  - the World Bank's rates by vintage, 2023–2028;
  - the World Bank's coverage of the poorest fifth, 2009–2022 (a probe returned values);
  - CORE's error rates and officials' error statements;
  - FAO's healthy-diet figure;
  - the literature values in `satellites.md` §5.2.

**Partly blind** because of these: Q3-2, Q4-1 to Q4-4, Q5-1 to Q5-5, Q6-1, Q7-1, Q7-2 and Q8-S2. Q3-1 joins them if the fallback to March 2025 is used. The rest are blind.

### 2.1 Questions 1 and 2

| Id | What | Pass mark (proposed) |
|---|---|---|
| Q1-1 (C1-1) | One survey, two cut-offs | D = PIP headcount at BPS's March 2025 national line, converted with PIP's own ppp and cpi tables, minus BPS's 8.47%. \|D\| ≤ 1.5 points: "the gap is about the line"; \|D\| > 3.0: "the line explains part; method and prices the rest"; between: "mostly the line". Undecidable if PIP's 2025 is a nowcast, its round cannot be named, or the cpi table lacks the months. 2024 repeated as a sensitivity |
| Q2-1 (C2-1) | Does the food line buy a healthy diet? | R = food line per person per day (March 2025) ÷ cost of a healthy diet, same year and conversion. ≥ 1.0 "buys it"; < 0.9 "does not"; between "about the cost". Runs only if the cost-of-diet series may be shown (decision 5); the local-price study that finds healthy diets within reach of over 98% is shown beside it |

Displays: the ladder of lines with the share below each; the gap split into method and line height (C1-2); every World Bank number labelled with its line, price round and vintage (C1-3); the line per person and per household, and what is inside it. A per-day figure, if shown, is monthly × 12 ÷ 365, with BPS's own warning against the "Rp20,000 a day" reading.

### 2.2 Questions 3 and 5 (BPS regency and household tables)

"Latest March" means March 2026 for regencies if BPS publishes it by the fallback date (decision 2), else March 2025, with the check marked partly blind.

| Id | What | Pass mark (proposed) |
|---|---|---|
| Q3-1 (W-1) | Rate and count point to different regencies | Of the 51 regencies with the highest rates and the 51 with the most poor people: overlap ≤ 12, and the most-poor list holds ≥ 2 × the poor of the highest-rate list. Undecidable if > 5 regencies lack either variable |
| Q3-2 (W-3) | Which province explains most of the gaps | Between-province share of the variance in regency P0 ≥ 0.6 in every March 2016–latest, 38 current provinces. Undecidable with < 8 of 10 years. The 34 old provinces as a sensitivity |
| Q3-3 (W-4) | Regencies add up to provinces (integrity) | Regency counts sum to the province count within ±2% in every province-year; else the page calls them separate estimates |
| Q5-1 (H-1) | Poor households are bigger | ≥ 0.5 people larger than non-poor households in every year 2013–2025 (var 207); undecidable with < 10 years |
| Q5-2 (H-2) | Households headed by women are less often poor | Share among poor households lower than among non-poor in ≥ 10 of 13 years. BPS–UNICEF's finding that children in such households are more often poor is shown beside it, with the unit named |
| Q5-3 (H-3) | Children are more often poor | Under-18 rate ≥ 1 point above the 18-and-over rate in every March 2015–2025 (var 1539); undecidable with < 8 Marches |
| Q5-4 (H-4) | Farming is the largest livelihood of poor households | Largest of the four categories in every year 2013–2025. The page may say "the largest group", never "most" |
| Q5-5 (O-1) | Poorer regencies have more stunting | SSGI 2024 against March 2024 P0: Spearman ρ ≥ 0.30, and median within-province ρ ≥ 0.20 (provinces with ≥ 8 regencies). Undecidable if < 480 regencies match or the median 95% interval is wider than 15 points. Regency association only, never households |

Rules and measures:
- **W-2:** how many regencies hold half the poor.
- **H-5:** "most poor people are rural" only for years where the rural count is larger, with the World Bank's urban-majority result on its own lines beside it.
- **O-2 and O-3:** HDI (var 2205) and electricity (var 2832) as measures with no marks.
- **The tool:** W-5's change labels, W-6's long-series rule, H-6's missing-cell rule, and T-1 to T-6 (section 4).

### 2.3 Question 4

Spans are fixed by the World Bank's comparability spells and the survey history, not the data: 2011–2014, 2015–2019, 2019–2022 and 2022–2026. Pace is the least-squares slope of March P0 on year, in points a year. Percent of the level a year is shown beside it.

| Id | What | Pass mark (proposed) |
|---|---|---|
| Q4-1 (C4-A) | Has the decline slowed? | Q = slope 2022–2026 ÷ slope 2015–2019. < 0.75 "slowed"; ≥ 1.0 "not slowed"; between "about the same pace"; a recent slope ≥ 0 "stopped falling". February fieldwork and 2015-based weights disclosed. Undecidable if BPS revises a March value in either span |
| Q4-2 (C4-B) | Does the decline hold at a fixed standard? | PIP headcount at BPS's March 2015 line, held fixed in real terms: "holds" if it falls over 2015–2019 and over 2022–2025. The ratio of BPS's slope to it is reported (0.67–1.5 "similar pace"). Undecidable if PIP's spell breaks inside 2015–2025 |
| Q4-3 (C4-C) | Has BPS's line kept its real value? | (line 2026 ÷ line 2015) ÷ (CPI March 2026 ÷ CPI March 2015), CPI chained across its base changes. Within ±5% "kept"; above "rose in real terms"; below "fell in real terms". Food CPI and the urban and rural lines as sensitivities. Undecidable without an overlapping month to chain |
| Q4-4 (C4-D) | Did the poorest gain as much? | P2 fell by at least P0's proportion, March 2015 to March 2026: "the poorest gained at least as much"; the same for P1 |
| Q4-5 (C4-F) | Integrity (hard) | Every national and provincial P0 and line shown, 2015–2026, equals the BRS PDF of its round. Pre-2011 values equal static table 1494 where they overlap. A mismatch is resolved by the round's BRS and listed in the method notes |

Displays:
- **The long series, 1976–2026,** broken into eras. No line and no slope crosses an era, 1996 is marked twice, and September 2023 is left empty. PIP's spells sit underneath. SMERU's crisis series is quoted as a different reconstruction.
- **The COVID dent,** already seen, with BPS's words.
- **Regency changes** never judge pace.

### 2.4 Question 6

| Id | What | Pass mark (proposed) |
|---|---|---|
| Q6-1 (V-2a) | PIP stands in for BPS near the line | For each PIP year, find the line z* that reproduces BPS's headcount (`popshare`). Pass if PIP's 1.0–1.5 band for 2024 is within ±4 points of BPS's 24.23%. Fail: only BPS's published bands are shown, and Q6-2 is not run. Undecidable if PIP refuses `popshare` for Indonesia or has no 2024 row |
| Q6-2 (V-2c) | The count is sensitive to the line | Only if Q6-1 passes: the headcount at 1.2 z* ≥ 1.5 × the headcount at z*, 2025 |

Measures, with no mark:
- the shares and millions of people within 10% and 20% above the line, 2025 (V-2b);
- BPS's published bands with their dates (V-1);
- rice's share of the urban and rural lines in every March release (R-1).

Rules:
- **Rice arithmetic (R-2).** Rice's contribution to the change in the food line is its earlier share × the change in BPS's wholesale rice price (var 295). The page may say "rice prices added about X% to the line". It may say "pushed N people into poverty" only by quoting a published model with its data year (R-3).
- **Old panel studies (V-3)** are quoted as history, not as now.

### 2.5 Question 7

The 2026 edition of *Penghitungan dan Analisis Kemiskinan Makro* (Susenas March 2026) is the held-out data. Every check says which "decile" it means: Susenas spending deciles rank people by measured spending, while DTSEN deciles rank families by a formula.

| Id | What | Pass mark (proposed) |
|---|---|---|
| Q7-1 (help H-1) | Sembako goes mostly to the poorest 40% by spending | Share of recipient households in spending deciles 1–4 (national column, Table 5.1) ≥ 50%. The spec confirms household or person deciles first. The share in deciles 8–10 is reported. Undecidable if the edition is not out by the fallback date or the table changes form |
| Q7-2 (help H-2) | The poorer the fifth, the more of it receives PKH | The five quintile values fall strictly from Q1 to Q5. This holds whichever way BPS defines them (trap 2 in `help.md`) |
| Q7-3 (help H-8) | Is roof material a DTSEN variable? | Documentary. "Yes" only if BPS publishes the variable list or confirms it in writing before the page is fixed; otherwise "not public" |

Shown as figures, not tests (their 2025 values make the 2026 result predictable):
- PKH coverage of the poorest fifth (H-3);
- poverty by roof type (H-6).

Page rules:
- **H-5:** every error figure names its yardstick (DTSEN rank, field check, or Susenas spending).
- **H-9:** free meals are described by design only.
- **Officials' statements** on errors are quoted with names and dates.
- **Not run without Susenas microdata (decision 9):**
  - H-4: errors measured against spending;
  - H-7: a stand-in ranking formula, which asks whether a tile roof alone can move a family's decile on paper.

### 2.6 Question 8

**Part A, provinces a model has never seen.**
- **Target:** BPS regency P0 for the latest March (decision 2), 514 regencies, 38 leave-one-province-out folds.
- **Scoring:** before any calibration to province or national totals, with no coordinates and no province variables. Tuning stays inside training folds.
- **Feature sets:**
  - F0: the old 31 features, restored;
  - F1: population and night lights;
  - F2: AlphaEarth only, population-weighted per regency, for the calendar year before the March round (2.7, pick 8);
  - F3, the pre-named primary set: F2 plus Open Buildings Temporal 2023, Black Marble (NOAA-20 series), WorldPop and GHSL 2020;
  - F4: F0 plus F3.
- **Reported for every set:** both R² (1 − SSE/SST, and the squared correlation), ρ, RMSE, MAE, within-province R² and ρ, the offset share, and random and 200 km block scores for disclosure.

| Id | What | Pass mark (proposed) |
|---|---|---|
| Q8-S1 (S-1) | Usable on unseen provinces | F3: R² ≥ 0.50, ρ ≥ 0.70 and RMSE ≤ 4.0 points, the old G-F1 bar kept like for like. Undecidable if > 5% of regencies lack a feature |
| Q8-S2 (S-2) | Newer data beat the old stack | ΔR² (F3 − F0, same folds) ≥ +0.05, with a 95% bootstrap interval above 0 (2,000 resamples, fixed seed) |
| Q8-S3 (S-3) | The AI embedding adds to lights and people | ΔR² (F2 − F1) ≥ +0.05, interval above 0; if F2 is below F1, the page says so |
| Q8-S4 (S-4) | Ordering inside a province | Within-province ρ (regency-weighted mean, provinces with ≥ 5 regencies) ≥ 0.60, against the old 0.502 |
| Q8-S5 (S-5) | Finding the poorest | Of the 103 regencies with the highest official P0, ≥ 0.60 also in the predicted top fifth (chance 0.20) |

Disclosed with no marks:
- **S-6:** how much a random split flatters;
- **S-7:** subgroups, any with R² < 0.35 labelled "indicative";
- **S-8:** predicted against official change;
- **S-9:** regencies outside the training range.

The page says "no" to Part A if Q8-S1 fails, even when Q8-S2 passes: newer data help, but not enough to map an unseen province.

**Part B, gentengisasi.** "Fooled" means the model misreads a roof change, not that anyone acted in bad faith. Every test is two-sided, because the roof signal's sign changes from place to place.

| Id | What | Pass mark (proposed) |
|---|---|---|
| Q8-G1 (G-1) | The treated-place list is good enough | ≥ 10 sites, each with ≥ 20 re-roofed houses within 2 ha, finished ≥ 3 months before the "after" window. Undecidable otherwise: the page says the places are not public at the needed detail |
| Q8-G2 (G-2) | Sentinel-2 sees the new roofs | A pre-named roof index over building pixels, dry-season median before against after. Treated sites against ≥ 100 matched controls; "visible" if outside the 2.5–97.5 band of 1,000 placebo draws. Undecidable with < 5 clear observations per pixel |
| Q8-G3 (G-3) | AlphaEarth's picture of the place moves | Cosine distance before against after over the same pixels, with the same placebo band |
| Q8-G4 (G-4) | Fooled at the programme's real scale | Difference-in-differences of the frozen model's estimate, treated against matched units: "not fooled" if \|DiD\| < 0.5 points or inside the placebo band |
| Q8-G5 (G-5) | Fooled if the programme were big | The measured per-pixel change applied to 10%, 30% and 60% of building pixels: "fooled at scale" if 30% moves the estimate ≥ 0.5 points either way. Runs only if Q8-G2 or Q8-G3 measured a change |

- **G-0** (which inputs could carry roof colour) is a desk list at launch.
- **G-6** (do building products read new roofs as fewer buildings) runs only if Google produces new years.

### 2.7 Where the tracks disagree, and the pick

1. **Menteng Tenggulun's completion.** `satellites.md` has a 15 June target and "completion unconfirmed". `help.md` has later reports: 62 of 152 done on 14 June, all 152 reported done by 14 September 2026. Pick: help's dated reports, quoted as reports. Its clean "after" window is therefore the 2027 dry season.
2. **Roof material in DTSEN.** `satellites.md` (trap 4.16) assumes the targeting database records roofs. `help.md` found no official document naming it: BPS lists only "housing conditions", and the Regsosek questionnaire copy returned 403. Pick: help's. Q7-3 settles it only on BPS's word.
3. **Check names.** `who-where.md` and `help.md` both use H-1 to H-6 for different things. Pick: renumbered by question; the research id stays in brackets.
4. **When to anchor the regency figures.** Three tracks ask whether to wait for late November; the satellites track uses whatever is latest at the freeze. Pick: one rule for all (decision 2).
5. **BPS's API terms.** `who-where.md` cites the December 2022 terms (non-commercial, free); `measurement.md` read the current text (commercial use by agreement; the non-commercial sentence gone). Pick: the current text. Both require the attribution sentence.
6. **H-6 and H-3 in `help.md`.** Proposed as checks, but 2025 values make the 2026 answers predictable. Pick: shown as figures.
7. **Within-province ρ.** Two versions are seen (0.502 regency-weighted mean; 0.573 median over larger provinces). Pick: the weighted mean for Q8-S4, the median shown beside it.
8. **AlphaEarth's year.** `satellites.md` proposed the target year. For a March 2026 target that layer will not exist until about February 2027, and fieldwork was in February 2026. Pick: the calendar year before the March round (2025 for March 2026, 2024 for March 2025), the last full year before fieldwork.

Left open by the research and filled here:
- the fallback date for BPS's November books (31 December 2026);
- Part A's target moves to March 2026 if it is out by the fallback date.

## 3. Data, once (no schedule)

- **BPS WebAPI** (free key, read-only, in `.env`):
  - national: P0, count, line, P1, P2, by area (vars 182–199);
  - province: vars 185, 192, 195, 503–506;
  - regency: vars 619 and 621–624, 2015 onward;
  - households by poverty status (207), rates by age (1539);
  - HDI (2205), electricity (2832), CPI (1, 2, 1709) and wholesale rice (295).

  The pipeline sends the descriptive user-agent `openstudy.id research (non-commercial; https://openstudy.id)`, never a browser's. The key never appears in code, logs or URLs we keep. Cached tables carry their vintage. The API's opaque download links are never published.
- **BPS PDFs:**
  - every "Profil Kemiskinan" release, March and September 2015–2026 (integrity and rice shares);
  - *Penghitungan dan Analisis Kemiskinan Makro* 2017–2026;
  - *Data dan Informasi Kemiskinan Kabupaten/Kota* 2025 and 2026;
  - static table 1494; *Statistik Kesejahteraan Rakyat* 2026; *Statistik Perumahan* 2026; the 2022 census roof table; BPS–UNICEF child poverty 2022.

  Each PDF's SHA-256 is stored, and the March 2026 release is rechecked before the build (its record was updated after release).
- **World Bank:**
  - PIP, pinned to version `20260922_2021_01_02_PROD`; returns fractions;
  - the October 2026 Macro Poverty Outlook, the June 2025 factsheet and the 2023 Poverty Assessment, quoted;
  - WDI's social-protection coverage (ASPIRE, 2009–2022) as context.
- **Kemenkes:** SSGI 2024 *Dalam Angka* (regency stunting with 95% intervals), parsed by name through one reviewed crosswalk, each interval validated (low ≤ estimate ≤ high).
- **This repo:** the old case's records; the GDP case's distribution research; the El Niño case's rice prices; the night-lights case's Black Marble series and its NOAA-20 splice.
- **On the VM, streamed, nothing kept but aggregates:**
  - AlphaEarth v1 (`DATASET_VERSION` 1.1) at the 160 m overview, for 2017, 2023, 2024 and 2025. That is about 4.7 GB a year (our arithmetic: 1.21 TB ÷ 256), checksums recorded.
  - Open Buildings Temporal 2016 and 2023 from 20 m overviews, about 0.33 GB a year (our arithmetic).
  - WorldPop R2025A and GHSL R2023A (2020 epoch).
  - The old case's features, restored from the backup bucket (192 MB).
- **Later, for Part B:**
  - Sentinel-2 L2A windows from Earth Search (anonymous);
  - AlphaEarth 10 m windows at the sites;
  - Open Buildings v3 roof masks for the site windows only;
  - housing-ministry house lists, only if it answers.
- **Not used:**
  - Susenas microdata (paid; decision 9);
  - DTSEN microdata (government users only);
  - Planet imagery (needs an account);
  - SMERU's map data (needs registration; linked only);
  - aggregator sites that republish BPS tables;
  - antaranews.com, never fetched.

**Terms the build keeps:**
- **BPS WebAPI:** every page built on its data shows «Layanan ini menggunakan API Badan Pusat Statistik (BPS).». Our results are never presented as official BPS products. Commercial use needs an agreement, and openstudy.id is non-commercial.
- **BPS content:** cited with title, access date and link. The books forbid only commercial reproduction.
- **PIP:** CC BY 4.0, with the API's citation.
- **World Bank Poverty Assessment:** non-commercial reproduction with attribution.
- **Kemenkes:** states no licence (decision 8).
- **Meta's Relative Wealth Index:** CC BY-NC 4.0, used as a comparison only, never a feature.
- **AlphaEarth:** CC BY 4.0 with its fixed attribution text.
- **Open Buildings Temporal:** CC BY 4.0 or ODbL.
- **WorldPop:** CC BY 4.0.
- **GHSL:** reuse with acknowledgement.
- **Sentinel-2:** free, with the Copernicus attribution line.
- **NASA:** CC0 unless marked.
- **SMERU:** CC BY-NC, link only.

## 4. What the page shows

- **One main page, story first** (the energy and forest pattern):
  - /poverty/ keeps its address, and /poverty/plain/ forwards to it;
  - the article is retold, and the video follows;
  - the page says "Built <date> · data 1976 to March 2026" (the regency tool states its own March).
- **Hero, "the ladder":** Indonesia's people as a field of dots, which fills up to each line in turn: BPS's line, then $3.00, $4.20 and $8.30. The share below each line counts up, and the hero ends on question 1's answer: one survey, different lines.
- **KPI strip:**
  - poor on BPS's line (March 2026);
  - below the World Bank's $8.30 line (2025);
  - the line for an average poor household per month;
  - people within 20% above the line (if Q6-1 passes);
  - the satellite score on unseen provinces.
- **Chapters:** one per question, each opening with its answer:
  - question 3 as a map of dots sized by the number of poor and coloured by the rate;
  - question 8 with the satellite layers;
  - gentengisasi shown as "pending until <date>" where its checks are.
- **"Find your regency":**
  - **T-1 to T-6:** BPS figures cited, the regency's own line in rupiah, the household line at province level only, BPS codes, and Papua never joined on Kemendagri codes;
  - **W-5:** "rose" or "fell" only past 1 point, 15% of the earlier rate and twice the regency's own noise; else "about the same";
  - **H-6:** profile cells shown only when BPS publishes them;
  - stunting with its 95% interval.
- **The close:** the answer, its limits, and the hopeful fact.

## 5. Limits and risks

- **Different lines in different places.** A regency rate is the share below its own local line (3.64 times apart in 2025). Maps say so.
- **Regency figures are anchored** to last year and the province's change. They have no standard errors, come from March rounds only, and use 2015-based weights. Rates, not counts, carry trends.
- **Breaks:**
  - the 1998 standard and changing reference months;
  - East Timor before 1999;
  - North Kalimantan inside East Kalimantan in 2013–2014;
  - no September 2023 round;
  - February fieldwork in 2025 and 2026;
  - the Papua split in 2024 (BPS and Kemendagri codes collide for all six Papua provinces);
  - the 2014 regency figures pooled four quarters.
- **A pending BPS method change** may arrive before the page ships. It is shown as a second, labelled series.
- **Vintages move.** Every World Bank figure carries its line, price round and release.
- **Households are not persons.** BPS's headcounts by household type are shares of households. Urban or rural depends on the line, and villages are reclassified as urban.
- **The near-poor bands are not a BPS table.** They come from a news piece and a parliamentary presentation.
- **Aid figures:**
  - two meanings of "decile", and two yardsticks for "error";
  - self-reported receipt; programmes renamed over the years; area deciles that are not national deciles;
  - DTSEN changing every quarter, and 36 or 39 variables in two official sources.
- **Gentengisasi:**
  - a supply channel, not a house list;
  - roofs bundled with walls, floors and sanitation;
  - "genteng" in BPS's sense includes metal and fibre tiles, and new tiles may be blue or grey;
  - clay roofs look like clay soil;
  - most roofs go on from November 2026, so the clean "after" window is mid-2027, and AlphaEarth's 2027 layer comes in early 2028.
- **Satellites:**
  - two kinds of R²; calibration that leaks the held-out province;
  - asset indices that are not consumption poverty;
  - AlphaEarth's catalogue and bucket disagree on years (pinned by version and checksums);
  - Suomi NPP night lights stop on 2 November 2026;
  - Meta's RWI is trained on surveys, so it is not a satellite-only feature.
- **Stunting** is a regency association (an ecological reading), and SSGI's "economic status" is asset-based.
- **Sites that blocked us:** Bisnis (403), SMERU (certificate), TNP2K (unreachable). Claims from them stay unverified.
- **Wording:**
  - BPS's figures are what they measure, never "hidden" or "wrong";
  - critics (CELIOS, the National Economic Council) are quoted in their words, with dates;
  - the July 2025 release delay is reported with BPS's own explanation;
  - programmes are measured, never judged;
  - "fooled" is about a model, not about people.

## 6. Compute and timeline

**VM, one session of under half a day (our arithmetic):**
1. **Timing run:** read one AlphaEarth overview and one temporal-building overview, then fix the plan.
2. **Reads:** AlphaEarth overviews (about 19 GB for four years) and temporal-building overviews (under 1 GB), streamed into regency and kecamatan averages.
3. **Models:** 38 folds × 5 feature sets and the bootstrap, in minutes.

The kept tables go to the laptop and the backup bucket. The owner hears when the run starts, its length, and when the VM is idle. Part B adds two short window reads in 2027 and early 2028.

**Laptop:** the BPS API and PDFs, PIP, the crosswalks, scoring and the page.

**Order** (rough working days):
1. Spec frozen (1–2).
2. National and province checks scored, Q1, Q2, Q4, Q5-1 to Q5-5 and Q6 (1–2).
3. VM run for Part A, after or between the trade, news and coast runs (half a day).
4. BPS's November books: Q3, Q7 and the tool; Part A on March 2026 if it is out (1–2).
5. Page and article (about 5), in December 2026. The video follows.
6. Part B: Q8-G1 now; Q8-G2 to Q8-G5 after the 2027 dry season.

## 7. Decisions for the owner (defaults in brackets)

1. **One page:** [/poverty/, story first; working title "How many Indonesians are poor: 8% or 60%?"; article retold; video after; the old question kept as Q8's first half].
   - Alternative: keep the old satellite dashboard beside a story page, which leaves two pages to maintain.
2. **Data and timing:** [freeze the spec now. National and province figures from BPS's 5 August 2026 release, PIP 20260922 and the October 2026 MPO. The regency checks, Q7 and Part A's target wait for BPS's late-November 2026 books, held-out data nobody has seen. If those are not out by 31 December 2026, the regency checks and Part A use March 2025, marked partly blind; the Q7 checks become undecidable, and the 2025 tables are shown as figures. A BPS method change is shown as a separate labelled series, never an overwrite].
   - Alternative: build now on March 2025. It is faster, but Q3, Q7 and Part A then rest on seen data.
3. **Q1's numbers:** [the comparison pairs the same survey year (BPS March 2025 beside the World Bank's 2025); the opening line gives BPS's latest (March 2026); conversions use PIP's own ppp and cpi tables; extreme poverty names both lines (BPS's $2.15 series, last published March 2025, and the World Bank's $3.00), with no verdict on the 0% target].
   - Alternative: latest against latest, with the year gap said.
4. **Pace:** [the four spans; March rounds only; points a year first, percent of the level beside].
   - Alternative: other spans, fixed now.
5. **Healthy diet (Q2-1):** [run only if the cost-of-diet series may be shown, checked at spec time; else FAO's figure quoted as context, with the local-price study beside it].
   - Alternative: drop it.
6. **Regency series and the tool:** [2015 onward only; W-5's change floors; BPS codes; the indicators listed in section 4].
   - Alternatives: add 2004–2014 with marked breaks; ask BPS for regency standard errors first (a wait).
7. **The near-poor:** [PIP calibrated to BPS's count, used only if Q6-1 passes; else BPS's published band alone].
   - Alternative: BPS's band alone from the start.
8. **Stunting, Kemenkes and SMERU:** [SSGI 2024 against March 2024 poverty; SSGI 2022 and SKI 2023 not shown; Kemenkes figures shown per regency with attribution and a link, under our reading of the copyright law for government works, no bulk download; SMERU linked only].
   - Alternative: write to Kemenkes's policy agency first, which means a wait.
9. **Susenas microdata:** [not bought; H-4 and H-7 not run; the page says what testing them would need].
   - Alternative: buy the March 2026 files through BPS's Silastik service. It is paid. BPS's terms require handing results to BPS and forbid sharing the files. The error yardstick (deciles 1–4 or the poverty line) would be fixed in an amendment before the files are opened.
10. **Q7:** [Q7-1, Q7-2 and Q7-3 as checks; PKH coverage of the poorest fifth and poverty by roof type shown as figures; free meals by design only].
    - Alternative: keep H-3 and H-6 as checks, knowing their answers are predictable.
11. **Letters:** [none sent; drafts ready for the owner to send]:
    - BPS: DTSEN's variable list and regency standard errors;
    - the housing ministry: treated-house lists with dates, which Q8-G1 needs;
    - Google: new temporal-building years, for G-6.

    Each dependent check stays "not public" or "pending" until answered.
12. **Q8 Part A:** [the old bar as "usable" (Q8-S1) and Q8-S2 as "better than before"; F3 pre-named as primary; the old features restored at spec time; Meta's RWI a comparison only].
    - Alternative: a new bar, set now.
13. **Q8 Part B, gentengisasi:** [pre-registered now; Q8-G1 and the desk list at launch; Q8-G2 to Q8-G5 shown as "pending" with dates; Menteng Tenggulun and West Java BSPS villages as the first sites, Jakarta and Bangka Belitung asbestos areas if the programme reaches them; Majalengka's and Purwakarta's own villages not used, since they are tile centres that already use tiles].
    - Alternative: limit Part B to Menteng Tenggulun.
14. **The VM:** [one session of under half a day, after or between the trade, news and coast runs; on only while computing].
    - Alternative: none on the laptop; the files are too big.
15. **Checks, seen items and wording:** [section 2's checks and marks (0.5 points; the 10/30/60% stress levels; recall and within-province ρ at 0.60; the ±4-point validation; the 1.5-point Q1 band); every seen item in 2.0 named in the spec; officials quoted exactly with dates; programmes measured, never judged; the hopeful fact picked after the checks from the case's own records, and the same in the video].
    - Alternative: other marks, set now.
