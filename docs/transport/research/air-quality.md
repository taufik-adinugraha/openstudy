# Transport and air quality in Jabodetabek: research for owner's question (9)

Research date 2026-10-20. All URLs accessed 2026-10-20.

**How this was done**
- I read the main documents myself:
  - DLH DKI's *Grand Design Pengendalian Pencemaran Udara* (ITB FTSL, Nov 2021; posted 2025)
  - DLH DKI's 2025 greenhouse-gas inventory report (dated Mar 2026)
  - the Ministry of Environment's (KLH) slides of 13 Mar 2026
  - the Vital Strategies/ITB source-apportionment briefs
  - the Vital Strategies cost-benefit study (2024)
  - two CREA reports
  - key tables of Santoso 2021, Benchrif 2021, Syuhada 2023, ICCT 2019 and Stavrakou 2020
- Three research sub-agents covered natural experiments, vehicle rules, and health and station data. I re-checked their most important numbers in the primary documents.
- **Not finished:** the shared web-search budget for this turn ran out near the end, so some items stay open (see Gaps). A follow-up turn could close them.
- Nothing was fetched or copied from antaranews.com.
- **Tags:**
  - **V**: I read it in the primary document.
  - **R**: a sub-agent read it in the cited document; I did not re-read it.
  - **N**: press report quoting a named person.
- "(my arithmetic)" marks numbers I computed.

---

## Summary

1. Every study agrees that road traffic is the main source of nitrogen dioxide (NO2) and carbon monoxide (CO) in Jakarta. Inventories put transport at 57–84% of NOx emissions and over 90% of CO.
2. For fine particles (PM2.5) the transport share is real but smaller and disputed.
   - Filters at three Jakarta sites in 2018–19 traced 32–41% of PM2.5 to vehicle exhaust in the wet season and 42–57% in the dry season.
   - A 2025 ITB measurement in West Jakarta found about 59%.
3. Inventories that count only emissions inside Jakarta give transport 46–67% of PM2.5 emissions.
   - Across all of Jabodetabek, ITB's 2026 inventory ranks industry first.
   - About 38.5% of Jakarta's PM2.5 blows in from Bogor, Depok, Tangerang and Bekasi.
4. Real-world tests point the same way.
   - When traffic fell during the April–May 2020 restrictions (PSBB), NO2 dropped by a third to a half.
   - PM2.5 at the US Embassy monitors did not fall.
   - From Saturday to Sunday, congestion falls 45% but PM2.5 falls only 4% (CREA).
5. The honest headline: traffic drives NO2 strongly and PM2.5 only partly. Rain, wind, regional industry, coal plants and burning set much of the PM2.5 level.
6. In August 2023 the environment ministry (KLHK) blamed vehicles, while CREA and one minister blamed coal plants. The two sides were partly talking about different plants: Suralaya to the west versus plants to the east of Jakarta.
7. Transport is also Jakarta's largest source of greenhouse gases: 15.7 million tonnes CO2e in 2024, about 52% of the city's direct emissions (my arithmetic).
8. Health studies estimate about 10,000 deaths a year from Jakarta's air (2019). Only ICCT separates transport: 13.5% of air-pollution deaths in 2015, from exhaust pipes only.
9. We can measure the traffic effect ourselves: daily Sentinel-5P NO2 around Lebaran and on Sundays, adjusted for ERA5 weather. Clouds, the 13:30 overpass and processor changes must be handled, and Jakarta's open ground monitors are now sparse (the US Embassy feeds stopped in 2025).
10. **Premise checks:**
    - Transport is the largest single source inside Jakarta, but not across all of Jabodetabek.
    - Euro 4 rules apply to new cars, but most fuel sold still does not meet the Euro 4 sulfur limit.

---

## 1. How much of Jakarta's air pollution comes from transport

### 1a. Emission inventories (bottom-up: activity × emission factor)

| Number | Data year | Source | Page/table | Note | Tag |
|---|---|---|---|---|---|
| **Transport: PM2.5 67.03%, PM10 57.99%, NOx 72.40%, CO 96.36%.** Manufacturing industry: SO2 61.96%, PM2.5 26.81%, PM10 33.9%, NOx 11.49% | 2018 data; study 2020, published 2021 | DLH DKI with Vital Strategies ("VS-2018") | rendahemisi.jakarta.go.id article 41 (11 Oct 2021); FAQ /learn | Primary emissions inside DKI only. Power plants ≈6% of PM2.5 (GDPPU Fig. 4.4; 5.7% per CNN Indonesia 2023 citing DLH). Greenpeace prints CO as 92.36% | V |
| Same inventory, energy use: transport 190.18 PJ of 396.42 PJ (≈48%) | 2018 | GDPPU (DLH DKI + ITB) | Gambar 4.6, p. 41 | my arithmetic for the share | V |
| Transport PM2.5 by vehicle type: trucks 57%, buses/other 28%, cars 8%, motorcycles 7% | 2018 | GDPPU (VS-2018) | Gambar 4.4 bottom, p. 37 | — | V |
| Transport NOx: diesel trucks 66.7%, buses 12.8%. Motorcycles "significant" because they are 75% of vehicles | likely 2018 | GDPPU | p. 35 | The inventory is not named in the text | V |
| **TCAP/ITB (Lestari), PM2.5:** transport 46%, industry 43%, power 9%, residential 2% | 2015 | GDPPU; Lestari et al. 2022, *Atmos. Pollut. Res.* (per detikFinance 7 Sep 2023); Lestari et al. 2020, IOP EES 489:012014 | GDPPU Gambar 4.2–4.4, pp. 34–37 | GAINS model | V (GDPPU), N |
| TCAP/ITB, other pollutants: NOx transport 57%, power 24%, industry 15%. SO2 industry 67%, power 24%, transport 3%. CO transport 93% | 2015 | same | same | — | V, N |
| TCAP/ITB, transport PM2.5 by vehicle type: cars 33%, trucks 31%, motorcycles 24%, buses 12% | 2015 | same | same | — | V |
| Breathe Easy Jakarta: transport (road, rail, air) ≈46% of PM2.5; waste burning 5%, commercial 5%, road dust 3% | 2012, Greater Jakarta | urbanemissions.info factsheet 3; GDPPU | Gambar 4.4, p. 36 | SIM-air; stated uncertainty ±20–30% | V |
| Older inventories: NOx from transport 84% (DLH 2008), 71% (ADB 1998), 69% (JICA 1995) | 1995–2008 | GDPPU | Gambar 4.2, p. 34 | — | V |
| **Method sensitivity**, transport, 2018 data, EMEP vs GAINS factors: NOx 68,694 vs 121,408 t/yr; CO 773,712 vs 286,269; PM2.5 3,234 vs 3,705; SO2 162 vs 727 | 2018 | GDPPU | Tabel 4.5, p. 43 | Same activity data; the factor choice alone changes NOx 1.77× and CO 0.37× (my arithmetic) | V |
| Road transport 61% of PM2.5; industry 20%, waste 9%, construction 8%, other 2% | 2023 | Systemiq 2024, as shown by KLH | KLH slides 13 Mar 2026, slide 7 | "based on sectoral energy consumption". The Systemiq report itself was not read | V (slide) |
| Jabodetabek PM2.5 emissions: Kab. Bekasi first, DKI Jakarta second. DKI is transport-dominated; Kab. Bogor and Kab. Serang are industry-driven | 2025 study | Clean Air Asia & KLH 2025, as shown by KLH | slide 6 | The slide shows no numbers | V (slide) |
| **Jabodetabek: industry first, transport second, power third.** Jakarta: transport first (≈60% of PM2.5), then industry, then power | inventory base year not stated | ITB (Prof. Puji Lestari, KK PUL-FTSL) with ViriyaENB; press 20 Aug and 7 Oct 2026 | detik 21 Aug 2026; CNN Indonesia 7 Oct 2026 | Jakarta transport PM2.5: trucks 34.96%, diesel passenger cars 21.21% (Jakarta Post /adv/, 24 Aug 2026, sponsored page) | N |
| Within 200 km of Jakarta: biomass and waste burning 47% of PM emissions (largest), transport second. Transport is the largest NOx source | CEDS 2019 | CREA, 25 Aug/12 Sep 2023 | Fig. 4 | Global inventory, coarse | V |
| Jakarta + West Java + Banten: primary PM2.5 is mainly from agricultural burning and residential/commercial fuel; SO2 and NOx mainly from energy and industry. Banten and West Java emit 2–4× Jakarta | EDGAR 5.0, 2015 | CREA, Aug 2020 | pp. 19–20, Figs. 11–12 | — | V |

### 1b. Receptor studies (chemical fingerprints on filters)

| Number | Period | Source | Page/table | Note | Tag |
|---|---|---|---|---|---|
| **Vehicle exhaust 32–41% of PM2.5 in the wet season and 42–57% in the dry season** | Wet Oct 2018–Mar 2019; dry Jul–Sep 2019 | Vital Strategies & ITB, technical brief (Sept 2020) | pp. 6–8, Figs. 3–4 | CMB 8.2, with PMF as a check. 24-h filters at GBK, Kebon Jeruk (KJ) and Lubang Buaya (LB). Read from the chart: wet GBK 41, KJ 32, LB 38; dry GBK 42, KJ 57, LB 43 | V |
| Other sources: secondary aerosol 6–16% (wet), 1–7% (dry). **Coal 14% (LB, wet).** Construction 13% (KJ, wet). Open burning 11% (KJ and LB, wet), 9% (LB, dry). Sea salt 19–22% (dry). Soil 10–18% (dry). Road dust ≤6% (wet), 9% (KJ, dry). Unidentified 22–31% (wet), <1–17% (dry) | same | same | pp. 7–8 | — | V |
| Mean PM2.5 during sampling: 39 (GBK), 41 (KJ), 56 µg/m³ (LB); higher in the dry season | 2018–19 | same | Table 2, p. 5 | The brief once calls LB "west"; it is in East Jakarta | V |
| Petrol vehicles outweigh diesel everywhere except LB in the dry season (diesel ≈25%, petrol ≈18%, read from chart) | 2018–19 | same | Fig. 4, p. 7 | The brief says exhaust "may include off-road" (see quote below) | V |
| **Transport ≈59% of PM2.5** (diesel 33.1%, petrol 26.2%); secondary sulfate 20.4%; coal ≈5.5%; waste burning ≈5%. Mean PM2.5 34.1 µg/m³ | Feb–Dec 2025, one West Jakarta site | ITB with ViriyaENB | CNN Indonesia 7 Oct 2026; Katadata 20 Aug 2026; detik 21 Aug 2026 | Method not reported in the press. Inventory ≈60% versus receptor 59%. The full report is not public | N |
| Power plants ≈10% of PM2.5 in the wet season; no coal signal in the dry season | 2019–20, KJ and LB | Puji Lestari, via detikFinance 7 Sep 2023 | — | — | N |

Quote from the Vital Strategies/ITB brief: "it is unclear how much of these came from on-road vehicles and how much from off-road emissions" (p. 7).

### 1c. Dispersion models and real-world tests

| Number | Period | Source | Page | Note | Tag |
|---|---|---|---|---|---|
| Coal plants added 2–12 µg/m³ (average 4), i.e. **5–31% (average 9%) of daily PM2.5 in Central Jakarta**. Largest contributors: Indramayu, Cilacap, Cikarang Babelan (east of Jakarta) | Jul–Aug 2023 | CREA (Myllyvirta, Thieriot, Hasan) | Figs. 5–6 | HYSPLIT with GDAS 1°; R² 0.30 against US Embassy data | V |
| "Congestion drops 45% from Saturday to Sunday, but PM2.5 pollution levels only fall by 4%." | Jan–Jul 2021–23 | same | Fig. 8 | TomTom congestion and US Embassy PM2.5 (Central and South) | V |
| Congestion rose 47% from 2021 to 2023 while PM2.5 fell at both US Embassy monitors | Jan–Jul | same | Fig. 8 | — | V |
| Bodetabek supplies **38.51%** of Jakarta's PM2.5 even if Jakarta emitted nothing | model | ITB/ViriyaENB 2026 | Katadata 20 Aug 2026 | Model not named | N |
| Dry season (May–Oct): sources east of Jakarta (Bekasi–Karawang–Purwakarta) dominate. Wet season (Dec–Mar): Suralaya in Banten | 2014 weather | CREA, Aug 2020 | key messages; pp. 14–15 | TAPM-CALPUFF | V |
| Back-trajectories: wet-season air comes from the west (Banten), dry-season air from the east (Bekasi) | 2025 | Clean Air Asia & KLH, as shown by KLH | slide 5 | — | V |
| **13.5% of Jakarta's PM2.5 and ozone deaths come from transport exhaust** | 2015 | ICCT, Anenberg et al. 2019 | Table A2, p. 38 | GEOS-Chem at 2°×2.5°; exhaust only, no road dust | V |

### 1d. The 2023 debate: who said what, and when

| Date | Who (role) | Claim | Source | Tag |
|---|---|---|---|---|
| 11 Aug 2023 | Sigit Reliantoro, Director General of PPKL, KLHK | Transport 44%, industry 31%, manufacturing 10%, residential 14%, commercial 1%; coal 0.42% of fuel. "peluang terbesar untuk memperbaiki kualitas udara itu adalah kalau kita menyentuh dari sektor transportasi" | detik 11 Aug 2023 | N |
| Aug 2023 | Sigit Reliantoro | Pollution is local. Satellite images of 27 Jul–9 Aug 2023 show Suralaya's plume not reaching Jakarta; Sentinel-5P shows coal-plant (PLTU) emissions drifting to the Sunda Strait. 78% of DKI's 24.5 million vehicles are motorcycles | Mongabay 17 Aug 2023; CNN Indonesia (Aug/Sep 2023) | N |
| 14 Aug 2023 | President Joko Widodo, limited cabinet meeting | Blamed a long dry season that worsened vehicle and industrial emissions; asked power plants and industry around Jabodetabek to tighten supervision | Jakarta Post 14/15 Aug 2023 (paraphrase) | N |
| 14 Aug 2023 | Siti Nurbaya Bakar, Minister of KLHK (report to the cabinet) | The claim that Suralaya causes the pollution is inaccurate: "pergerakan pencemaran ke Selat Sunda bukan ke Jakarta" | CNBC Indonesia 21 Aug 2023 | N |
| ≈21 Aug 2023 | Bahlil Lahadalia, Minister of Investment | "Sekarang di Jakarta salah satu polusi udara terjelek di dunia karena PLTU batu bara kita." | CNBC Indonesia 21 Aug 2023, citing CNN Indonesia | N |
| Aug 2023 | Ridwan Kamil, Governor of West Java | Vehicles ≈75% of PM2.5; coal plants "cuma 25%" (no study named) | CNBC Indonesia 21 Aug 2023 | N |
| 25 Aug / 12 Sep 2023 | CREA (Lauri Myllyvirta) | Coal plants 9% on average (5–31%); working from home and other "gimmicks" cannot clear the air; plants east of Jakarta matter most in the dry season | CREA article | V |
| Aug 2023 | Daniel Kass, Vital Strategies | Coal plants are likely very significant sources (paraphrase) | Mongabay 17 Aug 2023 | N |
| 7 Sep 2023 | Puji Lestari, ITB | "Sehingga emisi PLTU tidak berdampak signifikan terhadap polusi di Jakarta." | detikFinance 7 Sep 2023 | N |
| 28 Aug 2023 | Budi Gunadi Sadikin, Minister of Health | 24–34% of pneumonia, ARI (ISPA) and asthma cases are caused by air pollution | Republika 28 Aug 2023 | R |

### 1e. Why the studies disagree

- **Inventory versus receptor.** An inventory counts tonnes emitted inside a border; 67% is a share of tonnes, not of what people breathe. A receptor study measures what lands on one filter, including secondary particles formed from gases emitted far away.
- **Boundary.** The transport share depends on the area drawn:
  - Jakarta only: 46–67%.
  - All of Jabodetabek: industry ranks first (ITB 2026).
  - A 200 km circle: burning ranks first (CEDS).
- **Season and wind.** Dry-season easterlies bring Bekasi–Karawang industry and the eastern coal plants. Wet-season westerlies bring Banten and Suralaya. The coal signal (14%) appeared only in the wet season at Lubang Buaya.
- **Secondary sulfate.**
  - In ITB 2026, coal is 5.5% but secondary sulfate is 20.4%. Sulfate forms from SO2, and inventories attribute 87–91% of SO2 to industry and power plants (GDPPU p. 35).
  - Counting sulfate by its origin would raise the coal and industry share. Receptor models cannot do this on their own.
- **Emission factors.** For the same fuel data, EMEP versus GAINS factors change transport NOx 1.77× and CO 0.37×.
- **Category definitions.** CMB "vehicle exhaust" may include off-road engines. Road dust is counted separately (≤9%). Up to 31% of the mass stays unidentified.
- **The 2023 sides talked past each other.** KLHK rebutted Suralaya, in the west. CREA's dry-season culprits were plants to the east.
- **KLHK's 44% is very likely a share of fuel use, not of PM2.5** (my inference). CNBC reports it as fuel use, and the 2018 inventory's energy split gives transport 43–48%, energy industry 31% and manufacturing 10% (my arithmetic).

**(a) Safe on screen:**
- The Vital Strategies/ITB ranges (32–41% wet, 42–57% dry).
- The DLH/Vital Strategies inventory shares (2018 data).
- CREA's Sunday result: congestion −45%, PM2.5 −4%.
- ICCT 13.5%.
- ITB 2026's 59% and 38.51%, attributed as "ITB study presented in Aug/Oct 2026" until the report is public.

**(b) Measure:** whether NO2 and PM2.5 respond to traffic drops (see "What we can measure ourselves").

**(c) Cite only:**
- Systemiq's 61% (report not read).
- The Clean Air Asia/KLH ranking (no numbers shown).
- Lestari's 10% from field work.
- Ridwan Kamil's 75/25.
- The 2023 quotes.

**(d) Contradictions:** coal at 9% (CREA) vs "not significant" (Lestari) vs 14% (wet season, Vital Strategies/ITB) vs 5.5% plus 20.4% sulfate (ITB 2026). Transport is 67% of emissions inside DKI, yet industry ranks first across Jabodetabek.

**(e) Gaps:**
- No DLH inventory newer than 2018 data was found.
- The full ITB 2026 report, its method and its base year are unknown.
- The Systemiq report was not read.

---

## 2. Transport's share of greenhouse gases, and fuel

| Number | Year | Source | Page/table | Note | Tag |
|---|---|---|---|---|---|
| DKI direct GHG emissions 30,322 Gg CO2e; indirect emissions from electricity (Jamali grid) 34,509 Gg | 2024 | DLH DKI, *Laporan Akhir Inventarisasi Emisi GRK 2025* (dated Mar 2026, posted 18 May 2026) | Executive summary, p. iii | — | V |
| **Transport (IPCC 1A3): 15,694 Gg CO2e (2024).** 15,992 (2023), 15,543 (2022), 12,642 (2021), 11,903 (2020), 15,364 (2019), 15,325 (2018), 7,258 (2010) | 2010–24 | same | Tabel 1, p. iv | History revised with BPH Migas data (pp. 32–33) | V |
| Transport = **51.8% of direct emissions** in 2024 (51.2% in 2019) and 57.0% of energy-sector emissions | 2024 | same | Tabel 1 | my arithmetic | V |
| Counting electricity: electricity use 53%, direct emissions excluding power plants (industry, transport, commercial, households) 30%, power plants 12%, waste 4%, AFOLU 1% | 2024 | same | p. iii | On this basis transport is ≈24% of 64.8 Mt (my arithmetic). Possible double counting of in-city plants and grid electricity | V |
| **Transport emissions fell 22.5% from 2019 to 2020** and recovered by 2022 | 2019–22 | same | Tabel 1 | my arithmetic; a fuel-sales measure of COVID activity | V |
| Transport energy, fuel plus electricity: ≈240 thousand TJ | 2024 | same | §3.4.1.3, pp. 32–33, Gambar 3.16 | Data: BPH Migas, Pertamina, PLN, MRT, KCI, LRT. Biodiesel blend B35 in 2023–24 | V |
| Fleet: 12,057,335 vehicles, of which **9,167,512 motorcycles (76%)**, 2,333,391 cars, 520,051 trucks, 36,381 buses | 2024 | same, citing Statistik Transportasi & JDA 2024 | §2.4, p. 3 | my arithmetic for the share | V |
| Commuters: 4.41 million; **79% by private vehicle**, 19.5% public transport | 2023 | same, citing BPS *Statistik Komuter Jabodetabek 2023* | Tabel 2.1, p. 4 | my arithmetic | V |
| Claimed 2024 mitigation: electric buses 8,800 t CO2e; car-free day 7,029 t; ITS traffic management 8.79 Mt | 2024 | same | Tabel 2, p. vi | The ITS "baseline" of 67.7 Mt is 4× the whole transport sector. Do not show | V |

- **(a) Safe:** transport 15.7 Mt CO2e in 2024, about half of direct emissions; the 2020 dip of −22.5%; 76% motorcycles.
- **(b) Measure:** use the annual transport CO2 series as an activity check against NO2 trends.
- **(c) Cite only:** the mitigation claims.
- **(d) Contradictions:** vehicle counts of 12.06 million (2024 statistics) vs 21 million (DLH 2023) vs 24.5 million (KLHK 2023). The definitions differ: active/taxed vehicles vs cumulative registrations, and the Polda Metro Jaya area includes parts of Bodetabek (my inference).
- **(e) Gaps:** the C40 Climate Action Plan and RPRKD (Pergub 90/2021) figures were not checked.

---

## 3. Natural experiments

### 3.1 COVID restrictions (PSBB from 10 Apr 2020)

| Number | Window | Source | Page/table | Weather control | Tag |
|---|---|---|---|---|---|
| Central Jakarta roadside station (Bundaran HI area, 5 m from the road). **NO2 22.7 vs 43.8 µg/m³ (−48%)**; NOx −60%; NO −73%; CO −69%; SO2 −40%; **PM2.5 26.5 vs 45.4 (−42%)**; PM10 +7%; O3 +33% | 16 Mar–31 May 2020 vs the same dates in 2019 | Santoso et al. 2021, *AAQR* 21:200645 | Table 1, p. 6 | None. Rainfall was similar in both windows (≈0.11 mm/h). % are my arithmetic | V |
| Same station, against 1 Jan–15 Mar 2020: PM2.5 +12%, PM10 +20%, NO2 −53% | 2020 | same | Table 1; p. 5 | Authors cite 836 mm of rain in early 2020 | V |
| OMI NO2 −33% vs 2018–19 average; **US Embassy PM2.5 48.8 µg/m³, +21%** | 30 Mar–5 Jun 2020 | Benchrif et al. 2021, *Sustain. Cities Soc.* 74:103170 | Table 3 | None; same calendar window | V |
| Same study, before the lockdown: PM2.5 +62%, NO2 −12%. After: PM2.5 +42%, NO2 −17% | 2020 | same | Table 3 | — | V |
| TROPOMI NO2 ≈−40% vs 2019; PM2.5 "consistent" with earlier years | 12 Mar–5 May 2020 | CREA blog 8 May 2020; CREA 2023, Fig. 10 | — | None | R/V |
| Five DLH stations, PSBB vs early 2020: CO −39.9%, NO2 −7.5%, SO2 −5.7%, PM10 +10.9% | 10 Apr–4 Jun vs 1 Jan–9 Apr 2020 | Anugerah et al. 2021, *Environ. Res.* 197:111164 | Table 1 | None. Values appear to be ISPU index units | R |
| US Embassy PM2.5 (US AQI) in the PSBB window: 117.7 (2016), 102.3 (2017), 122.8 (2018), 113.9 (2019), 110.7 (2020) | 10 Apr–4 Jun | Jakob et al. 2022, *Environ. Res.* 208:112391 | Table 1 | Rainfall correlation only | R |
| Grand Design: 2020 (El Niño and pandemic) did not lower particulate levels; the annual mean tended to rise | 2020 | GDPPU | p. 54 | — | V |

### 3.2 Lebaran (Eid al-Fitr)

| Number | Year | Source | Note | Tag |
|---|---|---|---|---|
| Pollutant concentrations over 24 Mar–6 Apr 2025 were **43–75% lower than Lebaran 2024** and 18–69% lower than 2023. ISPU "Baik" (good) on the first day of Eid. "Konsentrasi PM 2.5 tertinggi justru tercatat pada 26 dan 27 Maret 2025". PM2.5 rose again at H+4 and H+5 | 2025 | DLH DKI (Asep Kuswanto), 8 Apr 2025 | 9 stations (SPKU), 6 pollutants. No µg/m³ values, no weather adjustment, and the comparison crosses seasons | V |
| Mudik survey ("potential movement", a projection): 2023 national 123.8 M, from Jabodetabek 18.3 M (14.8%). 2024: 193.6 M, Jabodetabek 28.43 M | 2023–24 | Kemenhub (Minister Budi Karya Sumadi) | Includes local trips | R |
| Mudik survey: 2025 146.48 M, DKI 6.7 M. 2026 143.91 M, DKI 19.93 M | 2025–26 | Kemenhub (Minister Dudy Purwagandhi) | Definitions change between years | R |
| **Observed:** 1.2 M vehicles left Jakarta through the four main toll gates, +20.3% vs normal | 21–28 Mar 2025 (H-10 to H-4) | Kemenhub, 28 Mar 2025 | — | R |
| OMI NO2 1.74 / 1.53 / 1.91 ×10¹⁵ molec/cm² before, during and after Ramadan 2020 | 2020 | Benchrif 2021 | Table 4. Overlaps PSBB | V |

- **No peer-reviewed TROPOMI or OMI study of a Jakarta Lebaran was found.** This is a gap and a good first for us.
- **Eid dates (day 1):**
  - 5 Jun 2019 and 24 May 2020 (mudik banned in 2020).
  - 13 May 2021 (mudik banned).
  - 2 May 2022, 22 Apr 2023, 10 Apr 2024, 31 Mar 2025.
  - **20 or 21 Mar 2026**: sources differ; Kemenhub's H-count implies 21 Mar.
  - Source: id.wikipedia plus Kemenhub (R).
- **Cuti bersama (collective leave) dates** must be taken from each year's joint ministerial decree (SKB); not verified here.

### 3.3 Weekday vs weekend

| Number | Years | Source | Page/table | Tag |
|---|---|---|---|---|
| Indonesia, mean OMI NO2 weekly profile (Mon–Sun): 1.07, 1.00, 1.06, 1.00, 0.99, 0.97, **0.91**. Sunday is ≈11% below the Monday–Friday mean (my arithmetic) | 2005–17 | Stavrakou et al. 2020, *Sci. Rep.* 10:10066 | SI Table S3 | V |
| **Jakarta is not among the cities with a significant weekly minimum** in OMI. Bangkok is: Sunday 0.87 in OMI, 0.83 in TROPOMI | 2005–17 | same | SI Table S1 | V |
| Saturday to Sunday: congestion −45%, PM2.5 −4% | 2021–23 | CREA 2023 | Fig. 8 | V |

### 3.4 Car-free day (HBKB, Sudirman–Thamrin, Sundays 06:00–11:00)

- The route is about 6.53 km.
- DLH's 2019 monitoring report says HBKB data "cannot be trended" because the monitoring sites moved.
- CO, NO2 and NMHC peak at 06:00–08:30 as participants arrive by vehicle (GDPPU pp. 61–62, V).
- DKI1 Bundaran HI sits on the route (DLH, 16 Jul 2023, R).
- No published concentration change was found.

### 3.5 Odd-even (ganjil-genap) number-plate rule

- No measured air-quality effect was found.
- Traffic only: lifting the 3-in-1 rule in 2016 raised delays about 39% in the morning and 69% in the evening (Hanna, Kreindler & Olken, NBER w23295, R).
- Odd-even dates, from memory and unverified: started 30 Aug 2016; expanded for the Asian Games in 2018; extended to 25 roads from 9 Sep 2019.

### 3.6 Civil-servant work from home (from 21 Aug 2023) and the ASEAN summit

- No measured change was found.
- Other measures ran at the same time:
  - 21 Aug: vehicles without an emission test barred from DKI offices.
  - 31 Aug: two factories stopped.
  - 1 Sep: roadside emission raids began (DLH news listing, R).
- CREA argued that working from home cannot clear the air (V).

### What satellite and ground data allow for each experiment

| Experiment | TROPOMI (≈13:30, daily) | OMI (2004–, 0.25° daily) | Open ground data | Main pitfalls |
|---|---|---|---|---|
| PSBB 2020 | Yes. 2019 and 2020 both use processor v1.3 (20 Mar 2019–29 Nov 2020), so they compare cleanly | Yes | US Embassy hourly PM2.5 (OpenAQ archive); DLH daily ISPU | 2019 was a bad year (172 unhealthy days vs 101 in 2018, CREA 2020); industry also slowed; DKI1's PM2.5 monitor only started in 2019 (GDPPU p. 50) |
| Lebaran | Yes. About 33 pixels over DKI (my arithmetic); few clear days in Mar–Apr (2023–26) | Yes, about 20 events from 2005 to 2024 | US Embassy (to 2025); DLH ISPU (2010–23) | Factories close too; Ramadan habits in the baseline; exodus and return peaks; clouds |
| Weekly cycle | Yes, many Sundays | Yes, but no significant Jakarta signal | same | Saturday is a half working day; Sunday malls and car-free day |
| Car-free day | **No**: it ends at 11:00 on one 6.5 km strip | No | DKI1 hourly data, not open | Traffic diverted to parallel roads |
| Odd-even | Weak: the change is gradual and small | Weak | ISPU | The Sept 2019 fire haze; other policies at the same time |
| Work from home 2023 | Tiny signal | — | Sparse | Raids, factory stops and El Niño at the same time |

- **(a) Safe:**
  - The roadside NO2 drop: −48% (Santoso, Table 1).
  - Satellite NO2 about −33% to −40% during PSBB.
  - US Embassy PM2.5 +21% (Benchrif).
  - Sunday PM2.5 −4% (CREA).
- **(c) Cite only:** DLH's Lebaran 2025 percentages (no weather control; crosses seasons).
- **(d) Contradiction:** PM2.5 during PSBB was −42% at the roadside station (vs 2019), +21% at the US Embassy (vs 2018–19), and about −3% in AQI units (Jakob).
- **(e) Gaps:**
  - No Lebaran satellite study.
  - No measured car-free-day, odd-even or work-from-home effect.
  - Cuti bersama dates not verified.

---

## 4. Vehicle emission rules and the fleet

### 4.1 Standards and fuel

| Number | Source | Note | Tag |
|---|---|---|---|
| Euro 4 for new-type M, N and O vehicles (Permen LHK P.20/2017, promulgated 7 Apr 2017). **Petrol from Oct 2018** (1.5-year transition). **Diesel from 7 Apr 2022**, delayed from Apr 2021 by KLHK letter S-786 (20 May 2020) | pasal.id; ESDM press release 30 Mar 2022; ICCT | Some sources say "September 2018" | R |
| Motorcycles: still **Euro 3** (Permen LH 23/2012; new types 2013, all 2015). No Euro 4 rule found as of 2024 | ICCT 2022; detikOto 3 Sep 2024 | 2025–26 not checked | R |
| In-use limits for vehicles over 3 years old: Permen LHK 8/2023, in force 14 Aug 2023 | BPK legal database | — | R |
| **Fuel: Solar 51 ≤50 ppm sulfur from 1 Apr 2022.** But Biosolar (CN48) was 2,500 ppm in Pertamina's 2024 list. The B50 specification (Kepdirjen Migas 75.K/MG.06/DJM/2026) allows ≤2,000 ppm, with **50 ppm only from 1 Dec 2027** | ESDM; detikOto 20 Sep 2024; migas.esdm.go.id | — | R |
| Pertalite 500 ppm. Pertamax 400 ppm (2023), 350 (2025), **50 ppm from 1 Jan 2028** | Kepdirjen 110.K/2022 | Euro 4 needs 50 ppm | R |
| Rachmat Kaimuddin (Kemenko Marves), 12 Sep 2024: Pertamina fuel "belum dapat memenuhi sulfur 50 ppm"; low-sulfur fuel nationwide by 2028 | Kompas 13 Sep 2024 | — | N |

### 4.2 Emission tests (uji emisi)

| Number | Source | Tag |
|---|---|---|
| Pergub DKI 66/2020: an annual test for cars and motorcycles over 3 years old; the highest parking rate for untested vehicles | detikOto | R |
| Sarjoko (DLH), 27 Aug 2023: over 21 million vehicles, "hanya lima persen saja yang sudah dilakukan uji emisi" | detikOto | N |
| Tests recorded to 20 Oct 2023: 1,152,942 cars and 123,090 motorcycles (Ani Ruspitawati, DKI air-pollution task force) | Kompas TV 21 Oct 2023 | N |
| Pulogadung spot check, 24 Aug 2023: 75 of 139 failed (54%, my arithmetic) | detikOto | N |
| 1–7 Sep 2023 raids: 850 failed, 66 ticketed (Asep Kuswanto) | Republika 13 Sep 2023 | N |
| Ticketing for failed tests started 1 Sep 2023 and stopped after about 11 days. It restarted 1 Nov 2023 (57 of 257 ticketed) and stopped on 2 Nov 2023 after "banyak masyarakat yang komplain" (Kombes Latif Usman) | detikOto; Kompas TV | N |
| KLH (2026): "the majority of vehicles that fail the emission test are diesel-fueled" | KLH slides 13 Mar 2026 | V |

### 4.3 Who emits: motorcycles versus diesel

| Number | Source | Tag |
|---|---|---|
| Diesel buses and trucks (≈15% of vehicles) produce **43–85% of transport PM2.5**; petrol cars and motorcycles (≈85%) produce 15–57% | GDPPU pp. 6, 37 | V |
| Trucks 57% of transport PM2.5 and motorcycles 7% (2018 inventory); motorcycles 24% (2015 inventory) | GDPPU Gambar 4.4 | V |
| ICCT/ITB remote sensing, 93,188 valid readings (Jan–Apr 2021, 20 sites, mostly toll gates). Per kg of fuel, heavy trucks emit **13.5× the NOx of petrol cars**. Over 50% of diesel trucks exceed China's high-emitter threshold. Motorcycles emit 20× the NOx of 2017–21 petrol cars (only 135 measured). Euro 4 petrol cars on the road: NOx about 30% above the lab limit | TRUE/ICCT report, Nov 2022, pp. i, 9–15 | R |
| Breathe Easy (2012): most transport CO comes from motorcycles and three-wheelers | urbanemissions factsheet 3 | V |

### 4.4 Electric buses and electric vehicles

| Number | Date | Source | Tag |
|---|---|---|---|
| 30 TransJakarta e-buses | Mar 2022 | ICCT | R |
| 74 e-buses; target 50% by 2027, 100% by 2030 | 23 Nov 2023 | Jakarta Post (Welfizon Yuza; Syafrin Liputo) | N |
| KLH plan: 2024 about 200–300 of 4,661 (the slide says 4.7% and is internally inconsistent); 2025 1,874 (32%); 2027 2,631 (50%); 2030 5,262 (100%) | 2026 slide | KLH | V |
| 470 e-buses | 6 Feb 2026 | Metro TV (Welfizon Yuza) | R |
| **500 e-buses.** 3,782 buses to be electrified with up to Rp5.07 trillion; target 2029 for "bus ramah lingkungan" (electric, hybrid or hydrogen) | 13 Oct 2026 | TransJakarta press release | V |

- **(a) Safe:** the Euro 4 dates; the fuel-sulfur facts; 76% motorcycles; 500 e-buses; the diesel share (43–85%).
- **(c) Cite only:** the task-force testing counts; the ticketing episodes.
- **(d) Contradiction:** the plan was 1,874 e-buses by 2025; the actual count was 470 in Feb 2026.
- **(e) Gaps:**
  - Electric motorcycle registrations and uptake of the Rp7 million subsidy.
  - Official pass/fail statistics by fuel type.
  - Kepgub 576/2023 and 1053/2022 texts, including the "10,047 e-buses" target (unverified).
  - The measured effect of the Kota Tua low-emission zone (in force since 8 Feb 2021).

---

## 5. Health and economic burden

| Number | Year | Source | Page/table | Assumptions | Transport separated? | Tag |
|---|---|---|---|---|---|---|
| **10,002 deaths** (9,692 from PM2.5, 310 from ozone); 5,037 hospitalisations; 327 infant deaths; 6,153 stunting cases; **US$2,943 million a year (2.2% of GRDP)** | 2019 | Syuhada et al. 2023, *IJERPH* 20:2916 (Vital Strategies with DLH) | Tables 5–7 | 5 DLH stations, PM2.5 mean 52 µg/m³; counterfactual 4.2 µg/m³; GBD 2019 response functions | No | V |
| Rp52.1 trillion total loss in 2020: 79% premature deaths, 21% lost productivity | 2020 | Vital Strategies, *Jakarta Air Pollution Impact Assessment* 2021, as cited in GDPPU | GDPPU p. 4 | Original not read | No | V (citation) |
| Clean-air measures 2019–2030 would avert 32,064 deaths. **Transport measures avert 25,379 (79%)**: emission testing 10,131; shift to public transport 8,093; Euro 4 microbuses 3,925; e-buses 2,320; government EV fleet 910 | 2019–30 | Permadi et al. 2024, Vital Strategies cost-benefit analysis | Table 9 | AERMOD, **primary PM2.5 only**, no stationary sources. Scenario benefits, not shares of today's burden | Yes, as scenarios | V |
| **Jakarta: 13.5% of PM2.5 and ozone deaths from transport exhaust**, ≈1,090 deaths (my arithmetic: 15.4% of Indonesia's 7,100) | 2015 | ICCT, Anenberg et al. 2019 | Tables 4, A2 | GEOS-Chem 2°×2.5°; exhaust only | **Yes** | V |
| Coal plants within 100 km: **2,450 deaths a year** (1,260–3,470) in Jabodetabek; IDR 5.1 trillion a year | 2019 standards | CREA, Aug 2020 | Tables 1–2 | CALPUFF; emissions set at the legal limits | Coal only | V/R |
| 5.5 million illness cases (2010); IDR 60.8 trillion in 2020 prices | 2010 | Ministry of Environment 2010 CBA, as cited by the Vital Strategies policy brief | brief p. 2 | Incidence × cost of treatment | No | V |
| Jakarta ≈36 deaths per 100,000 from ambient PM2.5, vs 20 nationally | 2017 | Vital Strategies policy brief, citing State of Global Air | p. 2 | — | No | V |
| BPJS spent Rp10 trillion on six respiratory diseases; "Antara 24-34 persen dari tiga penyakit utama tadi pneumonia, ISPA, dan asma itu disebabkan oleh polusi udara." | 2022 | Budi Gunadi Sadikin, 28 Aug 2023 | Republika | Basis not stated | No | R |
| Euro 4 fuel would save Rp550–609 billion a year in Jakarta BPJS claims by 2030 | 2030 | Haryanto (UI), IESR Nov 2024 / *AAQR* 2026 | — | Ecological claims time series | Yes (fuel) | R |
| ≈13,000 deaths and US$3.4 billion | 2020 | Greenpeace SEA & IQAir, 18 Feb 2021 | — | IQAir cost estimator | No | R |

- **(a) Safe:** about 10,000 deaths a year (2019); ICCT 13.5% from transport exhaust; CREA's coal 2,450.
- **(c) Cite only:** the Rp52.1 trillion figure (seen only as a citation); the KPBB (Ahmad Safrudin) estimate of Rp51.2 trillion (2016, method unpublished); KLH's "Rp45 trillion = 22% of GDP" (30 Jul 2025; about 1.6% is plausible, my arithmetic).
- **(d) Do not multiply.** Multiplying 10,000 deaths by the receptor shares is not valid: response curves are non-linear and the shares are specific to sites and seasons.
- **(e) Gap:** no Jakarta study splits today's burden by sector except ICCT (coarse, 2015).

---

## 6. Open ground stations and traffic data, 2026

| Network | Pollutants | From–to | Where | Licence | Note | Tag |
|---|---|---|---|---|---|---|
| DLH DKI reference stations DKI1–5 (Bundaran HI roadside, Kelapa Gading, Jagakarsa, Lubang Buaya, Kebon Jeruk) | PM10, SO2, NO2, CO, O3, HC; PM2.5 since 2019 (DKI1–3) and 2020 (DKI4–5) | 2007/2010– | Daily ISPU datasets for 2010–2023 on Satu Data Jakarta, mirrored on data.go.id | Only "Terbuka" (open); no licence text | Values are probably ISPU sub-indices, not µg/m³ (not confirmed; check on download). Hourly data only by request | V (GDPPU p. 50) / R |
| DLH expanded network, udara.jakarta.go.id | Mostly PM2.5 | Live | 123 locations (102 DKI-coded, 21 low-cost) | "Copyright" | No download; request via PPID | R |
| KLH national network | — | — | ispu.kemenlh.go.id (JavaScript app) | Not stated | 133 stations nationally in 2025, 17 local ones integrated. Jabodetabek list not verified | V (slide) / R |
| BMKG PM2.5, Kemayoran | PM2.5 (beta attenuation) | Live | bmkg.go.id; 26 stations nationally | Not stated | No download; request via PTSP | R |
| US Embassy Central (Patung Tani) and South (Hang Jebat) | PM2.5 | 2015–2025 | OpenAQ: IDs 2537/2538 (2016), then 8637 Central (**last 9 Apr 2025**) and 8320 South (**last 4 Nov 2025**) | US government data, generally public domain (no statement found) | AirNow embassy pages return 404 (2026-10-20). The March 2025 programme shutdown was not verified | V (GDPPU; our own inventory) / R |
| Other OpenAQ providers: Clean Air Catalyst (3 sites, Sep 2023–Jun 2025), AirGradient (intermittent), Clarity "Jakarta" (Marunda, live since Jan 2024), HabitatMap (silent) | PM2.5 | 2023– | OpenAQ | Per location (/v3/licenses needs a key; not queried by me) | Our air case (inventory of 2026-08-30): 24 locations, 2 reporting in the last 14 days; low-cost sensors read 39% above reference | V (internal) |
| IQAir; Nafas | PM2.5 | — | Apps | Not open (IQAir: all rights reserved) | — | R |
| Traffic | — | — | — | — | TomTom index (used by CREA; values not verified); Google mobility (to 15 Oct 2022); Kemenhub toll-gate counts at Lebaran. No open Dishub traffic counts found | R |

---

## What we can measure ourselves

**Data**
- **TROPOMI L2 NO2**, daily, from NASA GES DISC with our Earthdata access. Use one consistent processor version per comparison. The monthly TEMIS product cannot resolve a week.
- **OMI OMNO2d** (0.25°, Oct 2004–): about 20 Lebaran events, coarse.
- **ERA5 hourly** (already in our air case): 10 m wind, boundary-layer height, solar radiation, rain.
- **PM2.5:** US Embassy hourly data 2016–2025 from the OpenAQ archive; DLH daily ISPU 2010–2023; the surviving low-cost sensors.

**Pre-registerable checks** (to be fixed before running)

**A. Lebaran NO2 (the main test).**
- **Claim:** if traffic drives NO2, the TROPOMI tropospheric NO2 column over DKI Jakarta falls **at least 20%** on H-1 to H+3, compared with the column that day's weather predicts.
- **Data rules:** qa_value ≥ 0.75; a day counts only if at least 50% of DKI's area has valid pixels.
- **Baseline:** days H-42 to H-15 and H+15 to H+42.
- **Weather model:** regression of log NO2 on ERA5 at 06 UTC (wind speed, 8 wind sectors, boundary-layer height, solar radiation, 24-h rain) plus day of week.
- **Years:** 2019 and 2022–2026. Keep 2020 and 2021, when mudik was banned, as separate cases.
- **Pass:** a pooled ratio ≤ 0.80 with the 95% block-bootstrap upper bound < 0.95, and a ratio < 0.90 in at least 4 of 6 years.
- **Control:** a Suralaya–Cilegon box should fall less than 10%, because the power plants keep running.
- **Why 20%:** PSBB, a smaller traffic cut, gave −33% to −48%, and Indonesia's typical Sunday dip is about −11%.
- **Power (my estimate):** assuming a residual spread of about 0.25–0.35 log units and about 4 valid days a year, the pooled interval is roughly ±10–14%.

**B. Sunday NO2.**
- **Claim:** the Sunday / Tue–Thu ratio over DKI for 2019–2026, weather-adjusted, is ≤ 0.92.
- **Control:** a smaller or no dip over the Suralaya box.
- **Why it is a real test:** OMI found no significant Jakarta minimum, so failure is possible and would be informative.

**C. PM2.5 barely follows traffic.**
- **Claim:** in the same Lebaran days and Sundays, the weather-adjusted PM2.5 drop at reference monitors is less than half the NO2 drop.
- **Reading the result:** if PM2.5 falls ≥ 15%, that supports inventory-sized transport shares (≥ 46%) for the air people breathe. If it falls < 5%, inventories overstate transport's share of exposure at background sites.

**D. PSBB replication.**
- **Claim:** TROPOMI NO2 over DKI for 10 Apr–4 Jun 2020 vs the same dates in 2019 (both processor v1.3) is ≥ 25% lower after weather adjustment.
- **Paired check:** US Embassy PM2.5 falls < 10%.

**E. Descriptive check, the coal debate.** Use Sentinel-5P SO2 and NO2 with ERA5 trajectories on Jakarta's worst PM2.5 days of Jul–Aug 2023. Did the air pass the eastern plants or Suralaya?

**Pitfalls**
- **Overpass time.** The overpass is about 13:00–14:00 WIB, which misses the 06–09 rush hour. Car-free day is invisible to the satellite.
- **Clouds.**
  - Requiring qa ≥ 0.75 keeps mostly clear-sky days, so the sample is biased toward them.
  - Lebaran in 2023–26 fell in the wet-to-dry transition; 2019 fell in the dry season.
- **Processor changes:**
  - v1.2 from 30 Apr 2018, v1.3 from 20 Mar 2019, v1.4 from 29 Nov 2020, v2.2 from 1 Jul 2021.
  - v2 columns are 10–40% higher in polluted areas.
  - Pixels shrank to 5.6 × 3.6 km on 6 Aug 2019.
  - These details come from van Geffen 2022, read by a sub-agent (R).
  - Never compare years across a version change. The S5P-PAL NO2 reprocessing was reportedly withdrawn in Feb 2024 (R).
- **Low bias over cities.** v1.x columns read low against ground instruments over polluted areas, by as much as −51% (Verhoelst 2021, R). Use ratios, not absolute values.
- **Upwind sources.**
  - Suralaya and Cilegon to the west.
  - Cikarang–Karawang industry and the Muara Karang/Priok plants to the north and east.
  - Sea breezes.
  - Stratify by wind sector.
- **Lebaran is not traffic alone.** Factories close. Ramadan changes daily habits in the "before" baseline. The exodus and return surges sit at H-7 to H-2 and H+4 onwards.
- **ISPU data.** ISPU is a piecewise index and the method changed in 2020 (Permen LHK 14/2020; from memory). The US Embassy feed ended in 2025, so recent years need other stations.

---

## Cross-checks

1. **NO2.** Inventories put 57–84% of NOx on transport. The observed NO2 response to traffic cuts is −33% to −48%. Consistent.
2. **PM2.5.** Inventories put 46–67% of PM2.5 emissions on transport. The observed PM2.5 response is small: −4% on Sundays; flat or up at the US Embassy during PSBB. Receptor studies (32–59%) sit between. This suggests inventory shares overstate transport's share of the PM2.5 people breathe at background sites (my inference).
3. **Fuel vs NO2.** Transport CO2 (a fuel-sales measure) fell 22.5% in 2020, smaller than the NO2 drop in the PSBB months. That is plausible, because the annual figure dilutes the strict months.
4. **Concentration levels.** Reference-grade monitors averaged 38.0 µg/m³ in 2023–25 (our air case). ITB measured 34.1 µg/m³ (2025). The 2018–19 Vital Strategies/ITB study measured 39–56. The levels are consistent with a gradual decline; KLH (2026) also reports a falling trend.
5. **Long-term NO2.** DLH stations show a significant NO2 decline over 2007–2020; DKI1's annual NO2 exceeded the standard in 2010–15 but not in 2016–20 (GDPPU pp. 51, 56). This fits the ICCT result that Euro 2 cut petrol-car NOx by 94%.

---

## Unverified or contradicted

- **Vehicle counts:** 12.06 million (2024 statistics) vs 21 million (DLH 2023) vs 24.5 million (KLHK 2023).
- **CO share:** 96.36% (DLH) vs 92.36% (Greenpeace).
- **"2020 inventory":** the study was done in 2020 but uses 2018 data.
- **KLHK 44%:** a fuel-use share, not PM2.5 (my inference).
- **PSBB PM2.5:**
  - −42% at DKI1 vs 2019 (2019 was the first year of that monitor and a high-pollution year).
  - +21% at the US Embassy vs 2018–19.
- **Coal share:** 9% (CREA) vs "not significant" (Lestari) vs 14% (Vital Strategies/ITB wet season) vs 5.5% plus 20.4% sulfate (ITB 2026).
- **Health cost:**
  - Rp52.1 trillion (2020) vs US$2.94 billion (2019) vs KPBB Rp51.2 trillion (2016).
  - The same Rp38.5 trillion is attributed both to an ADB 2003 estimate (GDPPU) and to a 2010 Ministry estimate (IESR slides).
  - KLH's "22% of GDP" is implausible.
- **E-buses:** the plan said 1,874 by 2025; the count was 470 in Feb 2026. The KLH slide is internally inconsistent for 2024.
- **Retracted:** Rendana et al. 2022, *Air Soil Water Res.* Do not use it.
- **Not verified:**
  - The Eid date for 2026 (20 or 21 March).
  - Cuti bersama dates.
  - The odd-even start dates.
  - The US Embassy shutdown in March 2025.
  - The column definitions of the DKI ISPU datasets.
  - The ITB 2026 methods.
  - The Systemiq 2024 figures, seen only on a KLH slide.

## Gaps (a follow-up turn could fill these)

- Electric motorcycle numbers.
- Systemiq 2024.
- DLH statements for Lebaran 2023 and 2024.
- The KLH station list for Jabodetabek.
- The Kepgub 576/2023 text.
- The C40 Climate Action Plan figures.
- OpenAQ licences per provider. Our pipeline already holds the key; I did not use it.
- Any published odd-even, car-free-day or work-from-home 2023 effect on air quality.
- Official emission-test pass/fail statistics by fuel type.

## Sources (all accessed 2026-10-20)

**Official**
- DLH DKI / ITB, *Grand Design Pengendalian Pencemaran Udara DKI Jakarta* (Nov 2021): https://lingkunganhidup.jakarta.go.id/uploads/images/galery/publikasi_data_20250710081938.pdf
- DLH DKI, *Laporan Akhir Inventarisasi GRK 2025* (Mar 2026): https://lingkunganhidup.jakarta.go.id/uploads/images/galery/2025%20laporan%20akhir%20dki%20-%20signed%20final_compressed-1_20260518085226.pdf
- Jakarta Rendah Emisi:
  - https://rendahemisi.jakarta.go.id/article/41/transportasi-dan-industri-pengolahan-menjadi-kontributor-terbesar-polusi-udara-di-jakarta
  - https://rendahemisi.jakarta.go.id/learn
  - https://rendahemisi.jakarta.go.id/article/37/mencari-sumber-polusi-di-udara-melalui-source-apportionment
- DLH, Lebaran 2025: https://lingkunganhidup.jakarta.go.id/detail-artikel/kualitas-udara-jakarta-selama-lebaran-2025-lebih-bersih-dari-tahun-sebelumnya
- KLH (Annisa Zahara), 13 Mar 2026: https://events.development.asia/system/files/materials/2026/04/003-annisa-zahara_trends-in-air-quality-and-sources-of-air-pollution.pdf
- ESDM press release, 30 Mar 2022: https://esdm.go.id/id/media-center/arsip-berita/dukung-transisi-energi-bbm-solar-51-setara-euro-iv-siap-diimplementasikan-di-seluruh-indonesia
- Kepdirjen Migas 110.K/2022: https://migas.esdm.go.id/uploads/regulasi/regulasi-kkkl/2022/kepdirjen-standar-dan-mutu-(spesifikasi)-bensin-ron-91-dan-95.pdf
- Kepdirjen Migas 75.K/2026: https://migas.esdm.go.id/cms/uploads/perpustakaan/buku-referensi/09e3e975615548a62972357133b351d4.pdf
- Permen LHK P.20/2017: https://pasal.id/peraturan/permen/permen-lhk-no-p-20-menlhk-setjen-kum-1-3-2017-tahun-2017
- Permen LHK 8/2023: https://peraturan.bpk.go.id/Details/262504
- TransJakarta, 13 Oct 2026: https://transjakarta.co.id/berita/wujudkan-jakarta-bebas-emisi-transjakarta-jajaki-kerja-sama-strategis-bersama-pertamina-dan-bank-jakarta
- Kemenhub mudik pages:
  - https://dephub.go.id/post/read/pergerakan-masyarakat-selama-lebaran-2023-diprediksi-capai-123,8-juta-orang,-kemenhub-siapkan-langkah-antisipasi
  - https://dephub.go.id/post/read/pantau-puncak-mudik-dari-jmtc-jatiasih-bersama-menko-ahy,-menhub-dudy-volume-kendaraan-naik
- Open-data pages:
  - https://data.go.id/dataset/dataset/data-indeks-standar-pencemar-udara-ispu-di-provinsi-dki-jakarta-2023
  - https://udara.jakarta.go.id/lokasi-spku
  - https://www.bmkg.go.id/kualitas-udara/informasi-partikulat-pm25.bmkg

**Research**
- Vital Strategies/ITB technical brief: https://www.vitalstrategies.org/wp-content/uploads/Air-Pollution-in-Jakarta-A-Source-Apportionment-Study_Technical-Brief_ENG.pdf
- Vital Strategies/ITB policy brief: https://www.vitalstrategies.org/wp-content/uploads/Air-Pollution-in-Jakarta-A-Source-Apportionment-Study_Policy-Brief_ENG.pdf
- Syuhada et al. 2023: https://pmc.ncbi.nlm.nih.gov/articles/PMC9963985/
- Permadi et al. 2024 (cost-benefit analysis): https://vitalstrategies.org/wp-content/uploads/Cost-Benefit-Analysis-for-Air-Pollution-Control-Strategies-in-Jakarta.pdf
- Santoso et al. 2021: https://doi.org/10.4209/aaqr.200645
- Benchrif et al. 2021: https://pmc.ncbi.nlm.nih.gov/articles/PMC8277957/
- Anugerah et al. 2021: https://pmc.ncbi.nlm.nih.gov/articles/PMC8639219
- Jakob et al. 2022: https://pmc.ncbi.nlm.nih.gov/articles/PMC8595973
- Stavrakou et al. 2020, supplement: https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-020-66891-0/MediaObjects/41598_2020_66891_MOESM1_ESM.pdf
- van Geffen et al. 2022: https://amt.copernicus.org/articles/15/2037/2022/
- Verhoelst et al. 2021: https://amt.copernicus.org/articles/14/481/2021/
- ICCT 2019: https://theicct.org/publications/health-impacts-transport-emissions-2010-2015 (copy read: https://www.wecanfigurethisout.org/ENERGY/Web_notes/Energy_Consumption/Transportation_Supporting_Files/Global%20Snapshot%20of%20Air%20Pollution%20Related%20Health%20Impacts%20of%20Transportation%20Sectors%20-%20ICCT%202019.pdf)
- TRUE/ICCT Jakarta remote sensing: https://trueinitiative.org/wp-content/uploads/2024/11/true-jakarta-report-en.pdf
- Breathe Easy factsheet: https://urbanemissions.info/wp-content/uploads/docs/2017-01-Jakarta-Facsheet3-Emissions-Inventory.pdf
- EGU23 abstract (Lestari et al.): https://meetingorganizer.copernicus.org/EGU23/EGU23-6686.html
- Hanna, Kreindler & Olken: https://www.nber.org/papers/w23295

**CREA**
- 2020 report: https://energyandcleanair.org/wp/wp-content/uploads/2020/08/Jakarta-Transboundary-Pollution_FINALEnglish.pdf
- 2023 article: https://energyandcleanair.org/work-from-home-wfh-and-other-gimmicks-cannot-clear-jakartas-air/
- 2020 blog: https://energyandcleanair.org/covid19-lockdowns-across-southeast-asia/

**Press**
- detik, 11 Aug 2023: https://news.detik.com/berita/d-6871414/klhk-jelaskan-sumber-polusi-udara-dki-emisi-transportasi-paling-tinggi
- CNBC Indonesia, 21 Aug 2023: https://www.cnbcindonesia.com/news/20230821145313-4-464709/apa-iya-pltu-jadi-sumber-utama-polusi-jakarta-cek-faktanya
- CNN Indonesia (CREA): https://www.cnnindonesia.com/teknologi/20230830140507-199-992409/daftar-daerah-penyumbang-polusi-udara-ke-jakarta
- Jakarta Post, Aug 2023: https://www.thejakartapost.com/indonesia/2023/08/15/govt-scrambles-to-curb-jakarta-air-pollution
- Mongabay, 17 Aug 2023: https://news.mongabay.com/2023/08/jakarta-snags-most-polluted-title-as-air-quality-plunges-and-officials-dither/
- detikFinance, 7 Sep 2023: https://finance.detik.com/energi/d-6918444/ini-daftar-sumber-polusi-di-jakarta
- ITB 2026:
  - https://news.detik.com/berita/d-8628721/studi-itb-ungkap-polusi-jabodetabek-tak-kenal-batas-wilayah-ini-pemicunya
  - https://katadata.co.id/ekonomi-hijau/ekonomi-sirkular/6a86f5529049b/studi-itb-perlu-koordinasi-lintas-sektor-untuk-atasi-polusi-udara-jabodetabek
  - https://www.cnnindonesia.com/teknologi/20261007175150-641-1412789/studi-itb-polusi-jakarta-hampir-7-kali-lipat-dari-batas-aman-who
  - https://www.thejakartapost.com/adv/2026/08/24/itb-study-greater-jakarta-air-pollution-cannot-be-solved-by-single-region-sector
- Emission tests:
  - https://oto.detik.com/berita/d-6897779/ada-21-juta-kendaraan-di-jakarta-tapi-yang-uji-emisi-baru-5-persen
  - https://www.kompas.tv/regional/457455/dikomplain-banyak-masyarakat-polisi-tiadakan-tilang-uji-emisi-di-jakarta
- TransJakarta e-buses:
  - https://www.thejakartapost.com/indonesia/2023/11/24/transjakarta-to-operate-more-electric-buses-by-end-of-2023.html
  - https://www.metrotvnews.com/read/b3JC5dBY-transjakarta-layani-413-juta-penumpang-selama-2025
- Health Minister, 28 Aug 2023: https://news.republika.co.id/berita/s03pj5484/menkes-polusi-udara-jadi-penyebab-dominan-penyakit-pernapasan

**Internal**
- `cases/air-quality/web/public/data/network.json`: OpenAQ inventory pulled 2026-08-30.
- `cases/air-quality/README.md`: the reference-grade vs low-cost finding.
