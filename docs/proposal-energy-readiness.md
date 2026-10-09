# Ready for the energy transition? An open readiness index for Indonesia's regencies: a study proposal

*Draft 1.0, 9 October 2026. Data availability verified on 9 October 2026 by real requests to each
source; the sample values below are what those requests returned. The research behind this plan is
in `docs/energy-readiness/research/` (`celios-method.md`, `open-village-data.md`,
`open-readiness-data.md`).*

## In short

CELIOS's Energy Transition Readiness Index (ETRI; 2024, and 2026 with Greenpeace) asks how ready
each regency and province of Indonesia is to take part in the shift from fossil fuels to renewable
energy. It scores three pillars: clean-energy initiatives, economic resilience and government
capacity. It is the only subnational readiness index, and the most cited.

It cannot be rerun or checked by anyone else:
- it is built from BPS's village census microdata (Podes), which BPS sells and which cannot be
  republished;
- its weights, coding and aggregation are not published, and the one method document it linked to
  is gone.

This study has **the same objective, with open data and a documented method**. It scores every
regency and city (514) and every province, in 2021 and 2024, on the same three pillars, from
data anyone can download:
- BPS's free village-census books, which count villages by regency;
- BPS's free web tables;
- ESDM's open map of government solar street lights;
- BPK's audit opinions and the Ministry of Finance's fiscal-capacity map.

Every indicator, weight and pass mark below is fixed and committed before any of these data are
loaded into the case.

**What it adds beyond CELIOS:**
- Anyone can rerun it: open inputs, published code, a fingerprint of both.
- One scale across years and levels, so a change between 2021 and 2024 is a change in the
  villages, not in the method, and a province's score sits on the same scale as its regencies'.
- A province is the aggregate of its regencies, by construction.
- Every indicator's direction is stated in advance.
- Six checks fixed before loading, published whether they pass or fail. They include agreement
  with CELIOS's own scores, and whether one ranking survives other weights.

## 1. Why this is worth doing

- **The question matters.** Where the energy transition can happen depends on whether villages
  and local governments can take part: install and maintain new systems, afford them, raise and
  spend money, keep accounts. A map of readiness tells programmes and investors where support is
  needed first.
- **The only answer is closed.** CELIOS's index is the reference for this question. Its inputs are
  fee-bearing microdata, and its method is not published, so its scores cannot be checked,
  updated or extended by anyone else.
- **The published numbers depend on unpublished choices.** From our own arithmetic on CELIOS's
  printed tables (`celios-method.md`, section 4; to be re-verified during the build before any page
  cites it):
  - the overall score is an exact linear mix of the three pillar scores, but a different mix in
    each table. Economic resilience weighs 0.64 points per point in the 2021 province table and
    0.10 in 2024. Applying the 2021 mix to the 2024 pillar scores, 32 of 34 provinces rise
    instead of 21 falling;
  - province scores are not built from regency scores: 27 of 34 provinces (2021) and 28 of 38
    (2024) score outside the range of their own regencies;
  - in the 2021 province scores, households without electricity raise economic resilience, and
    household solar use has no detectable weight.
  These are method choices, not errors in the data. An open, documented version lets readers see
  which results hold under which choices.
- **It completes the energy case.** "Energy Transition, Measured" (`/energy/`) measures outcomes:
  what was built and burned. This case measures readiness. Together they show where the
  transition is ready to happen and where it is happening, and whether the two meet.

## 2. What is already known

- **CELIOS ETRI 2024** (Askar and Imaduddin, January 2024; Podes 2021) and **ETRI 2026**
  (Askar, Lianasari, Adhinegara and Darmawan, with Greenpeace, March 2026; Podes 2021 and 2024).
  Three pillars and 14 indicators, all from Podes village answers:
  - clean-energy initiatives: household solar lighting, solar street lights, biogas, electric
    cooking, foreign-language, computer and electronics courses;
  - economic resilience: food and energy security credit (KKP-E), poverty letters (SKTM), main
    income source, households without electricity;
  - government capacity: corruption cases, village financial system, village meetings.
  The 2026 edition names "polychoric PCA" and nothing more. No data or code are released.
- **CELIOS's Energy Vulnerability Index (IKE, May 2026)**: five to seven Podes measures, equal
  weights. A sister index; not used here.
- **Every other readiness index is national**: WEF's Energy Transition Index (readiness
  sub-index), IESR's Transition Readiness Framework, World Bank RISE.
- **BPS/Bappenas's Village Development Index (2018)** and **Kemendesa's village indices** (IDM to
  2024, Indeks Desa from 2025) score village development in general, not energy readiness.

## 3. Data, as verified

All sources below were opened on 9 October 2026. "Regency" means one row per regency or city.

| Source | What it gives | Level | Years | Terms | Sample seen |
|---|---|---|---|---|---|
| BPS, *Statistik Potensi Desa Provinsi …* (one free PDF per province per wave) | Counts of villages per regency with each feature (tables below) | Regency | 2024 and 2025: all 38 provinces. 2021: 28 of 34 found (not yet found: North Sumatra, Lampung, DI Yogyakarta, Bali, West Nusa Tenggara, South Sulawesi) | BPS website terms: free reuse with citation (title, access date, link) | NTT 2024, Table 3.1, Sumba Timur: 131 villages with PLN-using families |
| BPS, *Statistik Potensi Desa Indonesia* (national books) | The same tables by province, with national totals | Province | 2021, 2024, 2025 | As above | 2021 Table 9.2: KKP-E credit in 1,862 villages (CELIOS gives the same) |
| BPS web API | Households with electricity (var 2832), adjusted spending per person (416), mean years of schooling (415), population | Regency | 2020–2025 | Free for non-commercial use; every page shows "Layanan ini menggunakan API Badan Pusat Statistik (BPS)" | Nduga: 76.5% of households with electricity |
| ESDM One Map, solar street lights (PJU-TS) | One point per government solar street light, with year, province and regency | Point; regency by name | 2019–2023 (114,923 points) | No licence; ESDM's internal access decree marks the layer view-only. **Regency counts only are published, never the points.** | First record: Gunung Kidul, 2019, 300 W |
| BPK, *Ikhtisar Hasil Pemeriksaan Semester I 2025*, annex C.1.1 | Audit opinion (WTP and others) on every regional government's accounts | Regency, province | 2020–2024 | Government report | — |
| Ministry of Finance, fiscal-capacity map (PMK 97/2025 and earlier years) | Fiscal-capacity ratio and category | Regency, province | 2023–2026 found; 2021 to be checked | Regulation; no copyright (UU 28/2014 art. 42) | — |
| CELIOS ETRI 2024 and 2026 (PDF) | Published regency and province scores | Regency, province | 2021, 2024 | Cited; scores used for a check, not reproduced as a table | Jakarta 84.24 (2021), 92.3 (2024) |
| Kemendesa Indeks Desa 2025 (open JSON API) | Village scores (1–5) for street lighting (id 159), electricity service (166) and others | Village (desa only, 72,243) | 2025 | Open by regulation (Permendesa 9/2024 art. 31); no data licence | Pucanganom, Gunungkidul: electricity >12 hours |
| Global Solar Atlas and Global Wind Atlas | Solar output (PVOUT) and wind speed rasters | Computed by regency | Long-term | CC BY 4.0 | Shown as context, not scored |

**The Podes tables used** (national numbering; the provincial books use the same numbers by
regency):

| Feature | 2021 | 2024 | 2025 |
|---|---|---|---|
| Villages whose river is used for power | 3.8 | 3.8 | — |
| Villages with foreign-language, computer and electronics courses | 4.1 | 4.2 | — |
| Villages where residents received KKP-E credit | 9.2 | 9.5 | 5.5 |
| Villages by main income source | 2.1 | 2.1 | 1.5 |
| Desa by village financial system (updated / not updated / none) | 10.1 | 10.1 | 6.2 |
| Villages with a corruption case in the past year | 18.4 | 18.4 | — |
| Villages by families' electricity use; street lighting | 3.1 | 3.1 | 2.1, 2.2 |
| Villages using new and renewable energy | — | — | 2.8 |

**Not available openly** (so not used): household solar lamps and solar street lights as Podes asks
them, biogas use, electric cooking (the books count only the fuel *most* families use: 0 villages
in 2024), village meetings, any value for a single village.

## 4. Approach

### 4a. Units and waves

- **Regencies and cities** are the base unit: 514, on BPS's codes. The four Papua provinces created
  in 2022 keep their regencies; provinces are shown as 38 for 2024 and 34 for 2021, and folded to
  34 where the two waves are compared.
- **Two waves:** 2021 and 2024, the Podes census years, with every indicator from the same year
  (or the nearest year listed below). The 2025 update round is used only for check R-5 and R-6.
- **Desa and kelurahan.** Items that apply only to desa (the village financial system) use desa as
  the denominator. A city with no desa has no value for that item.

### 4b. Indicators (direction: higher = more ready, for every one)

**A. Clean-energy initiatives** (what villages already do)

| | Indicator | Source |
|---|---|---|
| A1 | Share of villages whose river is used for power | Podes 3.8 |
| A2 | Government solar street lights installed since 2019, per village (cumulative to the end of 2021; to the end of 2023 for the 2024 wave) | ESDM PJU-TS, counted by regency |
| A3 | Share of villages with skills courses: the mean of the shares with foreign-language, computer and electronics courses | Podes 4.1 / 4.2 |

**B. Economic resilience** (whether households can afford and absorb change)

| | Indicator | Source |
|---|---|---|
| B1 | Share of villages where residents received KKP-E credit | Podes 9.2 / 9.5 |
| B2 | Share of villages whose main income is from industry or services (not agriculture or mining) | Podes 2.1 |
| B3 | Households with electricity (%) | BPS var 2832 |
| B4 | Adjusted spending per person | BPS var 416 |
| B5 | Mean years of schooling | BPS var 415 |

**C. Government capacity** (whether local government can deliver)

| | Indicator | Source |
|---|---|---|
| C1 | Share of desa with an up-to-date village financial system | Podes 10.1 |
| C2 | Share of villages without a corruption case in the past year | Podes 18.4 |
| C3 | Clean audit record: the regional government's WTP opinions in the two years to the wave (2020–21; 2023–24), 0–2 | BPK IHPS I 2025 |
| C4 | Fiscal-capacity ratio | PMK fiscal-capacity map in force in the wave year |

**Left out, and why:**
- **Poverty letters (SKTM):** their direction is ambiguous. CELIOS's published scores rise with
  them, its text reads them as vulnerability.
- **Solar-lamp kits (LTSHE):** they mark villages without the grid, so they would reward lacking
  access.
- **Village meetings, household solar, biogas, electric cooking:** no open source (section 3).
- **Resource potential** (solar, wind, hydro): it is opportunity, not readiness, and CELIOS leaves it
  out. It is shown beside the index as context.

### 4c. From indicators to scores

1. **Values.** Podes shares are villages with the feature over all villages (or all desa) in the
   regency. Province values from Podes are computed from the summed counts of their regencies, so
   a province's share is the share across all its villages. BPS series, BPK opinions and the
   fiscal ratio are taken at regency and province level as published.
2. **One scale.** Each indicator is capped at the 5th and 95th percentiles of the pooled 2021 and
   2024 regency values, then scaled 0–100 between those caps. The same caps place 2021, 2024 and
   the provinces on one scale.
3. **Pillars.** The mean of a pillar's scaled indicators, with equal weights; at least two must be
   present.
4. **Overall score.** The mean of the three pillars. It is published, and regencies are ranked, only
   if check R-3 passes. Otherwise the pages show the three pillars side by side and no single
   ranking.
5. **Change.** 2024 minus 2021, per pillar and overall, for regencies with both waves.

### 4d. Village view (shown, not scored)

A map of desa from Kemendesa's Indeks Desa 2025 (street lighting, electricity service, renewable
use), joined through BIG's open village polygons. It shows the detail inside regencies; it enters
no score.

## 5. Pre-registered checks

Each check has a rule, a pass mark and a sentence for every outcome, fixed before loading. Each is
published with what a failure rules out.

- **R-1, the open tables are the same census.** For every Podes table and wave used, the sum of the
  regency counts equals the province total printed in the national book, and the provinces sum to
  the printed national total, each within 0.5%.
  - *Passes* if every table in every wave does.
  - *Inconclusive* if fewer than six tables could be read for a wave.
  - *If it fails:* the failing tables are left out, and the index is published without them.
- **R-2, agreement with CELIOS.** Spearman ρ between this study's overall regency score and CELIOS's
  regency ETRI is at least 0.50 in 2021 and in 2024.
  - *Not testable* if fewer than 300 regencies can be matched in either year.
  - *If it fails:* the two indices rank regencies differently, and readers should not take one for
    the other.
  - Province scores are compared descriptively (D-1): CELIOS's province scores are not built from
    its regency scores.
- **R-3, the ranking survives other weights.** In 2024, Spearman ρ between the registered overall
  regency score and each alternative is at least 0.85. The alternatives:
  - weights from the first principal component of the scaled indicators;
  - each pillar left out in turn;
  - percentile ranks in place of 0–100 scaling;
  - CELIOS's indicator set only (A3, B1, B2, B3, C1, C2).
  - *If it fails:* no overall score or ranking is published; the three pillars are shown apart.
- **R-4, stable between waves.** Spearman ρ between 2021 and 2024 overall regency scores is at least
  0.70, over regencies with both waves.
  - *Not testable* if fewer than 300 regencies have both.
  - *If it fails:* the index is too unsteady to track a regency's change; changes are shown only
    for provinces and pillars.
- **R-5, two independent village surveys agree.** At regency level, in 2025, BPS's census round and
  Kemendesa's Indeks Desa (a separate survey by the villages themselves) give similar pictures:
  - the share of villages with electric street lighting (Podes 2.2) against the mean Indeks Desa
    street-lighting score (id 159): ρ ≥ 0.60;
  - the share of villages with families not using electricity (Podes 2.1) against the mean
    Indeks Desa electricity-service score (id 166): ρ ≤ −0.60 (more villages without electricity,
    lower service score).
  - Regencies where at least 90% of units are desa.
  - *Passes* if both hold.
  - *If it fails:* village-reported data are not consistent enough to stand in for the census, and
    the village view is shown only as each source reports itself.
- **R-6, readiness comes before renewable use.** Spearman ρ between the 2021 overall regency score
  and the share of villages using new and renewable energy in 2025 (Podes 2.8) is at least 0.30.
  - *If it fails:* readiness as measured does not predict where villages took up renewables. That
    would be a finding: renewables in villages may follow the absence of the grid, not readiness.

**Descriptive comparisons** (no pass mark; never counted as checks):
- **D-1:** province scores against CELIOS's, 2021 and 2024, with each method's construction stated.
- **D-2:** province readiness (2024) against the energy case's three outcome pillars (clean power
  built, coal and gas flaring, access).
- **D-3:** change from 2021 to 2024 by pillar, beside CELIOS's published direction of change.

## 6. Visualizations

- **Hero:** a map of Indonesia's 514 regencies that plays from 2021 to 2024, pillar by pillar,
  with the village view's lit and unlit desa as fine dots when zoomed in. A still on the plain page.
- **Dashboard:** headline tiles; a regency map with tabs (the three pillars, the overall score if
  R-3 passes, and change); a province list and a "find your regency" card; the pillar-by-pillar
  comparison with CELIOS; readiness against outcomes from the energy case; the six check cards with
  their pass marks.
- **Plain page:** four or five plain charts: where readiness is highest and lowest; what changed
  since 2021; readiness against what was actually built; the checks.
- **Technical article:** every rule, decision and data step; the check records; the comparison with
  CELIOS's construction.

## 7. How results will be published

As every openstudy case: a dashboard, a plain-language page and a technical article at `/readiness/`;
code and derived data in the repository; a fingerprint of code and inputs taken before any check;
every check published with its outcome; figures on the pages imported from the records, never
typed. Linked both ways with `/energy/`.

## 8. Who would use it

- Programmes that support village and regional energy projects (ESDM's EBTKE, Kemendesa,
  development partners), to see where support is needed first.
- CELIOS and other researchers, to rerun, extend or challenge the index with open data.
- Regional governments, to see where they stand and which pillar holds them back.

## 9. Limits and risks

- **Villages, not households.** The free books count villages with a feature, not people. A large
  village and a hamlet count the same, as in CELIOS's index.
- **Six provinces lack 2021 regency books so far.** If they cannot be found, their regencies have
  no 2021 Podes values; checks using 2021 count only the regencies with both waves.
- **Proxies.** Courses, credit and audit opinions stand in for skills, finance and governance;
  none measures energy readiness directly. The same is true of CELIOS's inputs.
- **Programme data.** Solar street lights mark where the government delivered lights, not where
  villages chose them.
- **Licences.** BPS's API is free for non-commercial use only; ESDM, Kemendesa and BIG state no
  licence. ESDM's street-light points are shown only as regency counts.
- **The topic is sensitive.** Scores rank regencies and their governments. The pages measure; they
  do not blame. Low readiness is reported as a need, not a failing.

## Decisions taken by default (the user can change any)

1. **A new case**, as the user decided: "Ready for the Energy Transition?" at `/readiness/`,
   directory `cases/energy-readiness`, dev port 4343.
2. **Same objective and pillars as CELIOS**, different data and method. Resource potential and
   regional energy plans are context, not scored.
3. **Unit:** regency, with provinces aggregated from regencies; the village view is shown, not
   scored.
4. **Weights:** equal within and across pillars, tested by R-3.
5. **CELIOS:** its published scores are used for R-2 and D-1 and cited in full; its score tables are
   not reproduced. The pages describe the differences in construction neutrally, as method choices.

## Sources

- CELIOS, *Energy Transition Readiness Index in Indonesia*, January 2024 (Askar and Imaduddin).
- CELIOS, *Energy Transition Readiness Index (ETRI) 2026* / *Indeks Kesiapan Transisi Energi Desa
  2026*, March 2026 (Askar, Lianasari, Adhinegara and Darmawan), with Greenpeace.
- CELIOS, *High Potential, Low Prosperity*, May 2026 (Fikri and Saleh).
- BPS, *Statistik Potensi Desa Indonesia* 2021, 2024 and 2025, and the provincial books of the same
  titles.
- BPS web API: vars 2832, 416, 415 and population.
- ESDM One Map, *Penerangan Jalan Umum Tenaga Surya (PJU-TS)* layer.
- BPK, *Ikhtisar Hasil Pemeriksaan Semester I 2025*.
- Ministry of Finance, regional fiscal-capacity maps (PMK 97/2025 and earlier years).
- Kemendesa, Indeks Desa 2025 (Permendesa 9/2024).
- BIG, village boundaries, 2026 edition.
- World Bank/ESMAP/Solargis, Global Solar Atlas; DTU/World Bank, Global Wind Atlas (CC BY 4.0).
