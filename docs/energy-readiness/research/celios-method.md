# CELIOS's energy transition readiness index: what they did

*Research note, 9 October 2026. First step of the energy-readiness study: document CELIOS's method so the plan can decide what to keep, replace or change. Read-only review; nothing in the repository was changed except this file.*

## Summary

- CELIOS's ETRI scores regencies and provinces on three pillars: clean-energy initiatives (7 indicators), economic resilience (4) and government capacity (3). All come from BPS Podes village data, 2021 and 2024.
- Neither edition defines readiness beyond the pillars or prints Podes codes, coding, weights or aggregation rules. The 2026 edition says only "polychoric PCA"; the 2024 method link is dead.
- Our checks: the overall score is an exact linear mix of the pillar scores, but the mix differs by table. Economic resilience weighs 0.64 per point in the 2021 province table, 0.10 in 2024.
- That shift drives the headline decline: with the 2021 mix, 32 of 34 provinces rise and 19 flip (DI Yogyakarta 73.1, not 53.9).
- Province scores are not built from regency scores: 27 of 34 and 28 of 38 lie outside their regencies' range.
- In the 2021 province scores, household solar has no weight, and lacking electricity raises "economic resilience".
- Each desa or kelurahan counts once; Jakarta's 267 urban wards top a "village" index. No robustness test is reported.
- The sister index IKE (May 2026) is equal-weight min–max; its method lists five measures, its results seven, and its headline numbers disagree.

---

## 0. How to read this note

**Sources and short names**

| Short name | Report | Date | Data | Pages | Saved copy |
|---|---|---|---|---|---|
| **E24** | CELIOS, *Energy Transition Readiness Index in Indonesia: Mapping Current Conditions and Navigating the Future of the Energy Sector*. Authors Media Wahyudi Askar, Achmad Hanif Imaduddin; reviewer Bhima Yudhistira Adhinegara; data analyst Bara Setiadi (E24 p. 2). | 1 Jan 2024 (p. 2) | Podes 2021 | 93 | `sources/celios/CELIOS_ETRI_2024.pdf` (Indonesian: `CELIOS_ETRI_2024_ID.pdf`, 94 pp.) |
| **E26** | CELIOS, *Energy Transition Readiness Index (ETRI) 2026*; Indonesian title *Indeks Kesiapan Transisi Energi Desa 2026*. Authors Media Wahyudi Askar, Aulia Lianasari, Bhima Yudhistira Adhinegara, Jaya Darmawan (PDF 2). CELIOS's web page (31 Mar 2026) says it was released "in collaboration with Greenpeace". | March 2026 | Podes 2021 and 2024 | 92 | `docs/energy-transition/research/sources/dl/celios/CELIOS_Energy-Transition-Readiness-Index_English-Version.pdf`; Indonesian text version and slide deck in `sources/celios/` |
| **I26** | Indonesian version of E26. Same page numbers. Its regency table is text; in E26 it is an image. | 2026 | same | 92 | `sources/celios/CELIOS_ETRI_2026_ID.pdf` |
| **Deck** | CELIOS slide deck for E26, *PPT_Indeks Kesiapan Transisi Energi 2026*. | 31 Mar 2026 | same | 39 slides | `sources/celios/CELIOS_ETRI_2026_PPT.pdf` |
| **IKE** | CELIOS, *High Potential, Low Prosperity: Structural and Regulatory Gaps in Rural Renewable Energy Transition* (Indonesian: *Potensi Besar, Kesejahteraan Tertinggal*). Authors Mhd Zakiul Fikri, Muhamad Saleh; editors Bhima Yudhistira Adhinegara, Media Wahyudi Askar. | May 2026 | Podes 2021 and 2024 | 53 | `sources/celios/CELIOS_IKE_2026_Sharing-Prosperity.pdf` (Indonesian: `CELIOS_IKE_2026_ID.pdf`, 52 pp.) |

`sources/` means `docs/energy-readiness/research/sources/` (git-ignored).

**Page numbers** are the numbers printed on the pages. PDF page = printed page + 2 in E24, + 8 in E26 and I26, + 3 in IKE. Unnumbered front pages are cited by PDF page.

**Labels.** *Stated* = CELIOS says it. *Our check* = we derived it from CELIOS's printed numbers; CELIOS does not say it. **[unverified]** = we could not confirm it.

**Pillars.** CEI = clean energy initiative; ER = economic resilience; GC = government capacity; ETRI = the overall score.

---

## 1. What "readiness" means to CELIOS

**No formal definition.** Readiness is whatever the three pillars measure.

- E26 p. 4: "At least three key aspects of energy transition in villages can be identified: clean energy initiatives, economic resilience, and government capacity."
- E26 p. 4: "The index is designed to describe and map the energy transition readiness of regencies and provinces in Indonesia ... with a focus on the shift from fossil fuels to renewable energy."
- E24 p. 14 frames it as three questions:
  1. "What is the progress of initiatives related to energy transition?"
  2. "How resilient is the economic capacity of communities in facing energy transition?"
  3. "What is the government's capacity to support sustainable energy transition?"
- Only one direction is stated in words: "a higher index score indicates stronger village initiatives in developing clean energy" (E26 p. 11).

**What the index is meant to tell a reader**

- Where regions stand and how they changed. Deck slide 6: the index "maps and compares energy transition readiness across regions and over time (2021–2024) to identify dynamics and gaps" (our translation).
- Where to act. E24 p. 13 lists four uses: guide policy, signal to ESG investors, raise public awareness, and target regions with unequal energy access.
- How many regions are not ready. E24 p. 17: "90% of provinces in Indonesia do not yet have good readiness to implement the energy transition agenda".
- E24 p. 14 claims novelty: "There is currently no index capable of capturing the progress of energy transition in Indonesia at the smallest level, rural areas."

**What it does not measure.** No input is an energy outcome. Installed renewable capacity, generation, reliability and energy cost are all absent. Readiness here means preconditions, proxied by what villages report.

---

## 2. Indicators

Neither ETRI report prints a Podes question code. The IKE prints the only codes in the three reports (section 8).

The "coding" column is our reading of E24's province profiles. These profiles print each province's mean value for every indicator (E24 pp. 54–87). They are checked against counts printed in E26.

### 2a. 2024 edition (E24, Podes 2021)

Indicator lists: E24 p. 14 (diagram), p. 19 (CEI), p. 22 (ER), p. 26 (GC).

| # | Pillar | Indicator (E24 wording) | What the village answer records | Coding (our check) | Direction |
|---|---|---|---|---|---|
| 1 | CEI | Household with solar lighting; "the number of households using solar lighting" | Whether families use solar lamps. Three answers: most families / a few / none. The answer list is shown in E26 Fig. 5, p. 16. | Ordinal 1–3 (1 = none). Province means run 1.03–1.84. Bali's 1.03 (p. 55) equals its 2021 counts (E26 p. 51) coded this way. | Meant to be positive. In the published 2021 scores it has no detectable weight (§4d). |
| 2 | CEI | Main village street with solar lighting | Solar lamps light the main village road: yes/no (E26 Fig. 5) | Binary. Bali 0.20 = 145 of 716 villages. | Positive |
| 3 | CEI | Initiation of biogas use, as cooking fuel (p. 19) | Biogas used as fuel in the village | Binary. National 0.01 ≈ 749 of 84,096 villages. | Positive |
| 4 | CEI | Electrical fuel initiation, electricity as cooking fuel (p. 19) | Electricity used as cooking fuel | Binary. National 0.28 ≈ 23,697 of 84,096. | Positive |
| 5 | CEI | Availability of foreign language classes | Foreign-language courses | Looks like a count of course providers: Jakarta averages 1.50 per ward (p. 59). **[unverified]** | Positive |
| 6 | CEI | Accessible computer literacy courses | Computer courses | Count-like (Jakarta 1.00). **[unverified]** | Positive |
| 7 | CEI | Accessible skills development courses in electronics | Electronics courses | Count or binary (maximum 0.34). **[unverified]** | Positive |
| 8 | ER | Availability of KKP-E (Kredit Ketahanan Pangan dan Energi, Food and Energy Security Credit) | Villagers received this credit | Binary. National 0.02 ≈ 1,862 of 84,096. | Stated positive (p. 23) |
| 9 | ER | Availability of Poor Certificate (SKTM, *surat keterangan tidak mampu*) | The village issues poverty certificates | Binary-like. Province values run 0.00–1.00; Jakarta is 1.00. | Not stated. In the published scores it **raises** ER (§4d). E26 p. 20 reads certificate counts as a sign of vulnerability. |
| 10 | ER | Main sources of income (pre-industrial, industrial, post-industrial) | Main income source of most residents, in three groups | Ordinal 1–3 (post-industrial = 3). Province means run 1.05–2.35; Jakarta is 2.35. | Positive (E26 p. 4: diverse income helps) |
| 11 | ER | Household as non-consumer of electricity; "the number of families not using electricity" (p. 22) | Families without electricity | Unclear. Province means run 0.00–0.42 (Papua 0.42). **[unverified]** | Meant to be negative: "provinces with better electricity access also have higher levels of economic resilience" (p. 24). In the published scores it **raises** ER (§4d). |
| 12 | GC | Corruption cases in local government | A corruption case in local government: yes/no (E26 Table 9, p. 30) | Binary, reverse-coded (1 = no case). Province means are 0.99–1.00. | Fewer cases = more capacity (p. 27) |
| 13 | GC | Availability of local financial systems | Village finance system: available and updated / available, not updated / not available / unknown (E26 Figs. 12–13, p. 30; Fig. 27, p. 51) | Ordinal 1–3. "Unknown", which marks urban wards, is scored like "not available". Bali's 2.70 fits this coding, not "unknown" = 0 or "unknown" left out; Jakarta scores 1.00 (§4e). | Positive |
| 14 | GC | Coordination of village leaders; "the number of village head meetings held annually" (p. 26). Indonesian: *jumlah kegiatan rapat atau musyawarah desa*. | Village meetings or deliberations | Unclear. Province means run 0.73–2.04. | Positive (p. 27) |

### 2b. 2026 edition (E26, Podes 2021 and 2024)

The same 14 indicators. Only the names changed (E26 p. 3; I26 p. 3). The 2024 data's coding and weights are not published.

| # | Pillar | Indicator (E26 wording, p. 3) | Change from E24 | What E26 shows of the answers |
|---|---|---|---|---|
| 1 | CEI | Number of households utilizing solar power | Renamed. It is a three-level village answer, not a household count. | Fig. 5 (p. 16). Villages answering most / few / none: 4,176 / 7,895 / 72,025 in 2021; 3,076 / 8,019 / 73,181 in 2024. |
| 2 | CEI | Number of village roads utilizing solar power | Renamed; still yes/no | Fig. 5: villages answering yes, 24,766 → 30,476 |
| 3 | CEI | Biogas fuel initiatives | Same | Fig. 6 (p. 17): 749 → 601 villages |
| 4 | CEI | Electric-based fuel initiatives | Same | Fig. 6: 23,697 → 27,310 villages |
| 5 | CEI | Availability of foreign language classes | Same | Fig. 7 (p. 17): villages with classes, 3,405 → 4,139 |
| 6 | CEI | Availability of computer classes | Same | Fig. 7: 6,173 → 4,235 |
| 7 | CEI | Availability of electronics skills classes | Same (Indonesian *elektrik* → *elektronika*) | Fig. 7: 2,187 → 1,193 |
| 8 | ER | Availability of Food and Energy Security Credit ("KPP-E") | Same item; acronym written KPP-E | 1,862 → 1,645 villages (key-findings page, PDF 8). Page 20 says 1,643. |
| 9 | ER | Availability of Poverty Certificate (SKTM) | Same | 6.3 million → 5.7 million certificates (PDF 8; p. 20) |
| 10 | ER | Main source of income (pre-industrial, industrial, or post-industrial) | Same | Fig. 9 (p. 21): 73,323 / 8,093 / 2,680 → 66,939 / 14,842 / 2,495 villages |
| 11 | ER | Electrification rate or household access to electricity | Relabelled. The Indonesian label moved from *jumlah keluarga bukan pengguna listrik* to *tingkat elektrifikasi atau akses listrik rumah tangga*. Not stated whether the variable or its direction changed. | none |
| 12 | GC | Incidents of corruption at the local or regional government level | Same | 369 → 222 incidents (PDF 8); Table 9 (p. 30) |
| 13 | GC | Availability of local financial systems | Same | 62,848 → 66,324 villages with a system (PDF 8). Four answer categories, including "unknown". |
| 14 | GC | Number of village meetings or deliberation activities | Same item (identical Indonesian wording in both editions) | none |

---

## 3. The method, step by step

1. **Data years.**
   - E24 says it uses "Micro Village Potential Mapping (Potensi Desa or Podes) Data in 2022" (p. 14). Its regency table note says "Podes Statistics 2021" (p. 52). E26 reprints the same numbers as 2021.
   - E26 uses Podes 2021 and 2024 (p. 4).
   - Village totals: 84,096 in 2021 and 84,276 in 2024. These are the sums of E26 Fig. 5's categories and match IKE p. 5.
2. **Units.**
   - Inputs: every desa and kelurahan, the urban ward (E26 contents: "Village and Urban Village").
   - Outputs: 514 regencies and cities, plus 34 provinces (2021) or 38 (2024). E26 p. 4: the index maps "regencies and provinces". No village scores are published.
3. **Coding.** Not stated. Our reading is in the tables above.
4. **From villages to regencies and provinces.** Not stated: whether CELIOS averages villages, weights them by population or households, or uses shares. What the printed numbers show:
   - Province indicator values are plain village means. Each desa or kelurahan weighs the same; there is no population weight (§4e, Bali check).
   - Province CEI and ER scores are exact linear functions of those means (§4d).
   - Province and regency tables come from separate runs (§4b).
5. **Polychoric PCA.**
   - *Stated* (E26 p. 4): polychoric PCA is used "to calculate indices for initiatives, community economic resilience levels, and government capacity". It is chosen because the data are ordinal, "such as survey data collected using a Likert scale".
   - *Not stated*: whether correlations are computed on villages or on aggregates; how many components are kept; how loadings become weights; how signs are set; whether 2021 and 2024 share weights.
   - E24 never names its method. It refers readers to `tinyurl.com/ETRICelios` "for details regarding the methodology used, specific questions, the rationale for each indicator, and index development estimates" (p. 15).
   - That short link returns HTTP 403 to scripts. A Wayback Machine capture of 28 May 2024 shows it redirected to Google Drive file `1mS6ar71TTGLbP-sRso7t9VHNuc78DW5I`. On 9 Oct 2026 the file returns "not found", and the archive holds no copy of it. **The only method document is gone.**
6. **Pillars into ETRI.** Not stated. Our check: ETRI is a fixed linear mix of the three pillar scores, with a different mix in each table (§4a). So ETRI is a second step built on the pillars, not one PCA over all 14 indicators.
7. **Scaling to 0–100.** Not stated. No printed table spans 0–100, so the scaling is not min–max over the units in each table:

   | Table | Observed range |
   |---|---|
   | Province ETRI, 2021 | 3.48–84.24 |
   | Province ETRI, 2024 | 16.8–92.3 |
   | Regency ETRI, 2021 | 27.07–93.83 |
   | Regency ETRI, 2024 | 26.8–97.5 |

   One regency, Intan Jaya, has GC 0.00 in 2021.
8. **Readiness bands.** The same fixed cut-offs are used in both editions, for ETRI and for each pillar (E24 Table 1, p. 18; E26 Table 1, p. 9):

   | Band | Score |
   |---|---|
   | Very high | 80–100 |
   | High | 60–79 |
   | Medium | 40–59 |
   | Low | 20–39 |
   | Very low | 0–19 |

9. **2021 compared with 2024.**
   - E26 calls the comparison "longitudinal analysis" (p. 4).
   - It reprints E24's 2021 scores unchanged (for example Jakarta 84.24 and Papua 3.48) and computes 2024 separately. So the two years were not estimated together.
   - New Papuan provinces have no 2021 score; Figs. 1, 4, 10 and 11 plot them at 0.
   - The 2021 "Papua" is the province before it was split.
10. **Robustness, validation, weight sensitivity.**
    - None is reported for the ETRI.
    - Both editions show scatter plots against other variables and call them descriptive, not causal (E24 pp. 29–35; E26 pp. 31–33).
    - The deck says polychoric PCA makes the results "more representative and robust" (slide 6) but reports no test.

---

## 4. What CELIOS's printed numbers show (our checks)

Method for these checks: appendix B.

### 4a. ETRI is a fixed mix of the three pillars, but a different mix in each table

| Table | Units | Fitted ETRI | Fit | ETRI points spanned by each pillar's observed range (CEI / ER / GC) |
|---|---|---|---|---|
| Provinces 2021 (E24 Tables 1–4, pp. 18–28) | 34 | −33.19 + 0.278 CEI + 0.642 ER + 0.662 GC | R² 1.0000, largest error 0.01 | 16 / 40 / 40 |
| Provinces 2024 (E26 Tables 1, 4, 6, 8, pp. 9–28) | 38 | −21.97 + 0.827 CEI + 0.104 ER + 0.449 GC | R² 1.0000, largest error 0.09 | 52 / 6 / 37 |
| Regencies 2021 (E24 pp. 37–52) | 509 | −13.55 + 0.643 CEI + 0.950 ER + 0.129 GC | R² 1.0000, largest error 0.05 | 27 / 59 / 12 |
| Regencies 2024 (I26 pp. 70–78) | 507 | −30.65 + 0.777 CEI + 0.980 ER + 0.341 GC | R² 0.9999; one row off by 1.5 (Majalengka, p. 72) | 31 / 57 / 30 |

- "Readiness" means something different in each table.
  - Provinces 2024: mostly clean-energy initiatives.
  - Provinces 2021: mostly resilience and governance.
  - Regencies, both years: mostly economic resilience.
- We cannot tell whether CELIOS changed the weights or rescaled the pillars differently. Either way, the published 2021 and 2024 ETRIs do not combine the published pillars the same way.

### 4b. Province scores are not built from regency scores

- Any mean, weighted mean or median of a province's regency scores must fall between the lowest and highest of those scores. The printed province scores often do not.

  | Year | Province ETRIs outside their regencies' range | Average gap: province minus mean of its regencies |
  |---|---|---|
  | 2021 | 27 of 34 | −13.2 points |
  | 2024 | 28 of 38 | −7.6 points |

- Examples:
  - **Bali, 2021.** Province 42.65 (E24 p. 18). Its nine regencies run 55.19–69.69 (pp. 38–45).
  - **Jakarta, 2024.** Province 92.3 (E26 p. 9). Its six cities and regency run 50.7–77.1 (p. 42; I26 pp. 70–78).
  - **Jakarta GC, 2021.** Province 60.00 (E24 p. 28). All six units score 86.81 (pp. 37–52).
- So the two levels come from separate runs, with their own weights or scaling. CELIOS does not say so. Province and regency scores cannot be compared.

### 4c. The 2021–2024 trend depends on the mix

- **Published.** ETRI fell in 21 of 34 provinces and rose in 13 (E26 Fig. 1, p. 6).
- **By pillar** (comparable provinces):

  | Pillar | Rose | Fell | Median change |
  |---|---|---|---|
  | CEI | 6 | 28 | −9.2 |
  | ER | 18 | 16 | +0.5 |
  | GC | 31 | 3 | +17.5 |

- **With the 2021 mix applied to the 2024 pillar scores,** 32 of 34 provinces rise. Nineteen change direction:

  | Province | 2021 | Published 2024 | 2024 pillars, 2021 mix |
  |---|---|---|---|
  | DI Yogyakarta | 66.74 | 53.9 | 73.1 |
  | Central Java | 55.22 | 42.7 | 60.6 |
  | Banten | 58.57 | 46.0 | 65.7 |
  | West Java | 55.19 | 46.7 | 67.5 |

- Neither series is "the true change", because the pillar scores may not be comparable across years either. The point: the published trend comes from method choices the reports do not show.
- **Rough check on the CEI fall.** Nationally, three of the seven CEI inputs rose and four fell (E26 pp. 16–17). Under the 2021 province weights (§4d), those changes imply a net rise of about one point. The published provincial CEIs fell by a median of about 9 points. This is approximate: course numbers are inferred from village counts.

### 4d. Implied indicator weights, provinces, 2021

E24's province profiles (pp. 54–87) print every province's mean for all 14 indicators. We regressed the published pillar scores on these means (34 provinces):

- CEI: R² 0.998
- ER: R² 0.9997
- GC: R² 0.60. GC cannot be recovered, because the corruption means are rounded to 0.99 or 1.00.

Effect on the pillar score of moving one indicator from the lowest to the highest provincial value, others held fixed:

| CEI indicator | Points | ER indicator | Points |
|---|---|---|---|
| Solar street lighting | +19.4 | Poverty certificates (SKTM) | +35.9 |
| Biogas | +17.4 | Income source (pre / industrial / post) | +30.2 |
| Foreign-language classes | +13.3 | Households without electricity | **+10.0** |
| Computer classes | +13.3 | KKP-E credit | +6.1 |
| Electric cooking | +12.1 | | |
| Electronics classes | +6.0 | | |
| Household solar | **−0.6 ± 0.4** (no detectable weight) | | |

- **Household solar, the item both reports discuss most, does not move the 2021 CEI.**
- **More households without electricity raise ER.** This lifts Papua's 2021 ER from about 23 to its published 33.43. Papua and West Papua differ mainly on this item, and Papua comes out ahead.
- Issuing poverty certificates raises ER. Jakarta, where every ward issues them, sits 36 points above a province where no village does.
- **Caveat.** These weights come from rounded published means. The check cannot be repeated for 2024, because E26 prints no indicator means.

### 4e. Coding clues and the urban-ward problem

- E24's "national average" for each indicator is the unweighted mean of the 34 province values. All 14 indicators match.
- Bali's 2021 counts (E26 Fig. 27, p. 51) reproduce its E24 profile values (p. 55):

  | Indicator | Calculation | Result |
  |---|---|---|
  | Household solar | (695×1 + 20×2 + 1×3) / 716 | 1.03 |
  | Solar street lighting | 145 / 716 | 0.20 |
  | Finance system | (588×3 + 38×2 + 10×1 + 80×1) / 716 | 2.70 |

- The 80 "unknown" units in the finance item are Bali's 80 kelurahan. BPS Bali counts 636 desa and 80 kelurahan, 716 in all ([BPS Bali, Podes 2018](https://bali.bps.go.id/en/pressrelease/2019/01/16/717254/membangun-indonesia-dari-pinggiran-melalui-pendataan-potensi-desa-podes-2018-provinsi-bali)).
- So urban wards seem to be scored as having **no** village finance system. Wards have no village budget, so the item does not apply to them.
- Jakarta has only urban wards: 267 kelurahan (E26 p. 32). It scores 1.00 on this item, the minimum (E24 p. 59). E24 notes this pulls Jakarta's GC down (p. 26).
- In 2021 all six Jakarta units have the same GC, 86.81, and no other regency has that value. GC carries no information within Jakarta.

---

## 5. Other data sources

The index uses only Podes. E26 p. 4: it "was developed using indicators from the 2021 and 2024 Village Potential data (PODES)". Every index figure is sourced to Podes "processed by authors". The sources below are context only.

| Source | Where | Used for |
|---|---|---|
| PLN RUPTL 2025–2034 | E26 p. 18 (Fig. 8); p. 34 (Fig. 18); p. 35 (Fig. 19a–b) | Number and capacity mix of PLN-owned plants, 2020–2024 (project plants and Batam excluded). Planned generation mix: coal 66.4% in 2025, 47.1% in 2034. |
| ESDM, 2025 | E26 p. 35 (Fig. 20); p. 36 (Fig. 21 and tables) | PLN household electrification by province, Q1 2025. 1,287,164 households without electricity; 10,068 unelectrified locations; Rp 42.26 tn to reach them. |
| World Bank, ESMAP and Solargis (2019), Global Solar Atlas | E26 p. 44; p. 49 (Fig. 26) | Solar output map. National averages: GHI 4.75 kWh/m²/day; PVOUT 3.77 kWh/kWp/day. |
| Global Energy Monitor | E26 p. 41 | 11 gas plant projects, 2.68 GW, due by 2030 |
| CREA (2023) | E26 p. 37 | Suralaya health toll: 1,470 deaths a year, Rp 14.2 tn |
| CELIOS and CERAH (2024) | E26 p. 39 | Economic effect of retiring coal plants |
| BPS, processed | E26 p. 32 | About 98% of Jakarta's income from trade, industry and services |
| Greenpeace Indonesia | E26 pp. 38–39; photographs | Quotes from Celukan Bawang residents |
| Bali regulations; IESR | E26 p. 50 | Bali case study |
| News articles (85 endnotes) | E26 pp. 79–83 | Narrative in Tables 2, 3, 5 and 7 |
| BPS per-capita consumption, 2021 | E24 pp. 29–30 | Scatter plot against regency ETRI |
| Podes 2021 hazard and pollution items ("CEV") | E24 p. 32; profiles pp. 54–87 | Scatter plot. Nine items: air pollution, industrial air pollution, drought, landslide, flood, flash flood, tidal flood, forest fire, local mining. |
| Podes 2021 women in the village council (BPD) ("WLI") | E24 p. 34 | Scatter plot |
| BPS Sakernas, August 2020 (published table) | E24 p. 34 | Women's employment |
| BPS provincial government finance, 2021 | E24 pp. 22–23 | Revenue realisation |
| ESDM Handbook of Energy and Economic Statistics 2018–2022; ESDM rooftop-solar customer counts | E24 p. 11; pp. 30–31 | National context |
| Population 2022; area 2021 | E24 profiles | Context |

---

## 6. Published results

### Where they are printed

| What | E24 (Podes 2021) | E26 (2021 vs 2024) |
|---|---|---|
| ETRI by province | Table 1, p. 18 | Fig. 1, p. 6 (2021 vs 2024); Table 1, p. 9 (2024) |
| CEI by province | Table 2, p. 21 | Table 4, p. 14; Fig. 4, p. 15 |
| ER by province | Table 3, p. 25 | Table 6, p. 23; Fig. 10, p. 24 |
| GC by province | Table 4, p. 28 | Table 8, p. 28; Fig. 11, p. 29 |
| Band shares and maps | Maps pp. 16, 19, 22, 26 | Fig. 2, p. 7; Fig. 3, p. 8 |
| Regencies and cities, all four scores | Appendix a, pp. 37–52: 514 rows, ranked, 5 incomplete | Appendix, pp. 70–78: 514 rows, 7 without ER or ETRI. An image in E26; text in I26. |
| Province profiles | Appendix b, pp. 54–87: all 14 indicator means vs the national average, hazard items, top and bottom 3 regencies | Appendix, pp. 60–69: radar charts with the four scores only |
| Jakarta's six units | — | Fig. 22, p. 42 |
| Top-10 narratives | — | Tables 3, 5, 7 (pp. 13, 22, 27) |

All 38 provinces are tabulated in appendix A.

### Headline findings

**E24 (2021 data)**

- Jakarta leads at 84.24 ("very high"), then DI Yogyakarta at 66.74 ("high"). Next come Banten 58.57, Central Java 55.22, West Java 55.19 and East Java 52.89 (p. 16).
- The lowest are Papua 3.48, Central Sulawesi 28.97, Bangka Belitung 30.71 and West Papua 32.27 (p. 16).
- 24 provinces are medium, 7 low and 1 very low, hence "90% ... not yet ready" (p. 17).
- Pillar leaders: Jakarta tops CEI (75.24, p. 19) and ER (88.43, p. 22). Central Java tops GC (76.55); Papua is lowest (15.56) (p. 26).
- Descriptive pattern: readiness is higher where per-capita consumption, climate vulnerability and women's involvement are higher (p. 3; pp. 29–35).

**E26 (2021 vs 2024)**

- Rises: Jakarta 84.24 → 92.3; East Kalimantan 43.56 → 49.6; Riau Islands +7; Bengkulu up (p. 5).
- Falls (p. 7):

  | Province | 2021 | 2024 |
  |---|---|---|
  | DI Yogyakarta | 66.74 | 53.9 |
  | Central Java | 55.22 | 42.7 |
  | Banten | 58.57 | 46.0 |
  | Aceh | 49.13 | 39.7 |
  | Lampung | 52.19 | 41.3 |
  | West Nusa Tenggara | 50.33 | 44.8 |

- Lowest in 2024: Central Papua 16.8 ("very low"). Also low: South Papua 29.6, Southwest Papua 26.1, Highland Papua 36.5, Maluku 32.4 and North Maluku 31.9 (pp. 7, 9).
- 2024 bands in Table 1: 1 very high, 18 medium, 18 low, 1 very low (p. 9).
- Pillars:
  - CEI fell in most provinces, from the 35–45 range to 25–33 (p. 11).
  - ER rose most in DI Yogyakarta, 55.91 → 72.2 (p. 19).
  - Most provinces' GC passed 80 (p. 25). Central Papua's GC is 5.8 (p. 26).
- Solar: villages where most households use solar fell from 4,176 to 3,076. Villages with solar street lights rose from 24,766 to 30,476 (p. 16). Hence "clean energy policies are more effective in public projects than at the household level" (p. 1).
- Overall message: the transition "remains top-down and biased toward large cities" (p. 1).

---

## 7. Limitations

### 7a. Stated by CELIOS

- E24 p. 15 gives three reasons the index is hard to build:
  - a just energy transition is a new, unsettled concept;
  - data availability, and "the high costs associated with obtaining nationally representative data";
  - shifting policy priorities.
- Some regencies are "unavailable or incomplete" (E24 p. 52).
- Correlations are not causal. Jakarta does not fit the vulnerability pattern (E24 p. 29 and the footnote on p. 32; E26 pp. 32–33).
- Water-source counts are numbers of sources, not technical potential (E26 p. 44).

Neither report discusses the limits of the index itself.

### 7b. What we see

1. **It cannot be reproduced.** Coding, weights, scaling and aggregation are unpublished. The one method document has been removed (§3.5). No data or code is released.
2. **Each table has its own scale.** Province and regency scores, and 2021 and 2024 scores, are not comparable (§4a, §4b). The headline trend is largely an artefact of the method (§4c).
3. **Some directions look wrong.** More households without electricity raise ER. Household solar has no weight. Poverty-certificate issuance counts as resilience (§4d).
4. **It counts villages, not people.**
   - A dense Jakarta ward and a small highland village weigh the same.
   - Count items, such as course providers, grow with ward size and so favour big urban units.
5. **Urban wards break a "village" index.**
   - Jakarta is all kelurahan.
   - The village-finance item does not apply to wards, which seem to get its lowest score (§4e).
   - Jakarta still ranks first on the strength of courses, electric cooking, post-industrial income and poverty certificates (E24 p. 59).
6. **Several indicators are weak proxies for energy readiness.**
   - KKP-E is a Ministry of Agriculture farm credit with subsidised interest, run through banks since 2007, for food crops, livestock and biofuel feedstock. It is not a clean-energy loan ([Pedoman Teknis KKP-E 2015](https://psp.pertanian.go.id/storage/182/Pedoman-Teknis-Kredit-Ketahanan-Pangan-dan-Energi-KKP-E-2015.pdf)). Whether it still runs is **[unverified]**.
   - Foreign-language and computer classes measure general education.
   - Poverty certificates measure poverty paperwork.
   - Corruption cases are rare: 222 incidents across 84,276 villages in 2024.
7. **No outcomes.** Nothing tests whether "readiness" predicts later adoption.
8. **Results hinge on fixed cut-offs.**
   - Four provinces sit just under 40 in 2024 (39.9, 39.9, 39.7, 39.5).
   - E26 counts them as Low in Table 1 (p. 9) but as Medium in Fig. 2 (p. 7), which rounds them.
9. **Big cities silently drop out.**
   - 2021: Surakarta, Balikpapan, Mataram, Mamberamo Tengah and Yalimo have no ETRI (E24 p. 52).
   - 2024: Kota Yogyakarta, Kota Surabaya, Kota Sukabumi, Mamberamo Tengah, Lanny Jaya, Mamberamo Raya and Yalimo have no ER or ETRI (E26 p. 78).
10. **Province splits.**
    - The 2021 Papua and West Papua cover land that now forms six provinces.
    - E26 compares Central Papua (16.8) with the old Papua (3.48) (p. 7) and plots the new provinces at 0 for 2021.
11. **"Annual" with three-yearly data.** E26 calls itself "an annual follow-up assessment" (p. 1), but Podes is collected only every few years (here 2021 and 2024). The drafts were labelled "2025" (contents page; PDF metadata).
12. **Licensed microdata.** The index needs Podes village records, which BPS sells. Republishing village values is probably restricted; see `docs/energy-transition/research/existing-studies.md` §1c. Not re-checked here.

### 7c. Internal inconsistencies, for the record

- **E26 key-findings page (PDF 7–8)**
  - Swaps the biogas and electric-fuel counts. Fig. 6 (p. 17) and the text assign 749 → 601 to biogas.
  - Its course counts (3,258 → 3,908; 3,631 → 3,365; 1,921 → 1,084) differ from Fig. 7 (3,405 → 4,139; 6,173 → 4,235; 2,187 → 1,193).
- **KPP-E villages, 2024:** 1,645 on the key-findings page, 1,643 on p. 20 and in IKE p. 40.
- **E26 Table 7 (p. 27)** gives North Sumatra 37.8 (2024) and 60.9 (2021). Table 8 (p. 28) and p. 26 give 83.9 and 66.4. It also gives Central Java's 2021 score as 70.6; p. 26 says 76.6.
- **E26 p. 30** calls Aceh "the only province" with "Very High" government capacity. Table 8 lists 16.
- **E26 p. 38** scores Cilegon at 57.59 and Probolinggo regency at 39.52. The appendix has 60.3 (p. 70) and 47.6 (p. 74). The text figures also fit neither table's formula.
- **E26 p. 30** says "51 out of 1,157 villages (4.22%)". 4.22% is 51 of 1,208, the sum of Table 9's two columns.
- **E26 Fig. 4 (p. 15)** lists East Kalimantan twice.
- **E24 p. 17** calls Banten "high"; its Table 1 (p. 18) puts it at 58.57, medium.

---

## 8. The sister index: Energy Vulnerability Index (IKE)

**Aim** (IKE p. 5). Three objectives:

1. measure renewable infrastructure adoption;
2. compare mining and non-mining villages;
3. build a composite index ranking provinces' energy vulnerability.

**Data** (p. 5)

- Data "derive exclusively from the PODES": 84,096 villages in 2021 and 84,276 in 2024, in 38 provinces.
- Ten Podes variables: solar for street lighting and households, biogas, micro-hydro, renewable programmes, energy infrastructure, natural energy assets, non-PLN supply, no electricity, environmental damage.
- These are "cross-tabulated against a binary Mining Village Index (R403a / R518)". **These are the only Podes codes printed in the three reports.**

**Method as stated** (p. 6)

- IKE = Σ 0.20 × (Xᵢ − min) / (max − min), scaled 0 (least) to 100 (most vulnerable).
- Five measures:
  1. households without electricity;
  2. non-PLN households;
  3. villages without renewable programmes;
  4. villages without energy infrastructure;
  5. villages with water pollution.
- Min–max is presumably across the 38 provinces. **[unverified]**
- Validation: Spearman correlation with a first-component PCA composite (p. 6), reported as "very strong (>0.9)" (p. 14).
- A text-similarity and keyword-network exercise is offered as "method legitimacy" (p. 6). It tests wording, not scores.

**Results use a different version**

- Page 15: the index "is built on seven key indicators":
  1. share of households without electricity;
  2. dependence on non-grid power;
  3. villages without renewable programmes;
  4. villages without energy infrastructure;
  5. villages with slums;
  6. villages without adequate sanitation;
  7. villages with water, soil or air pollution.
- Scores run 20.8–64.3, mean 34.7 ± 8.8. Bands at ±1 SD give 4 high (> 43.5), 32 moderate and 2 low (< 25.9) (pp. 15–16).
- Map (p. 14): Central Papua 64.3; DI Yogyakarta lowest at 20.8; Jakarta 37.3.

**The key-findings page gives other numbers** (p. 3)

- Central Papua most vulnerable at 75.1; average 40.5; Jakarta least at 15.2.
- Five most vulnerable: Central Papua, Highland Papua, Papua, South Papua, North Maluku.
- The ranking on p. 16 instead puts Jakarta 11th most vulnerable and North Maluku 29th.
- Both sets cannot be right. Page 3 probably reflects the five-measure version **[unverified]**. The Indonesian edition has the same split (its PDF pp. 6, 9, 17).

**Other points**

- **Year.** Not stated. Renewable programmes, energy infrastructure and sanitation are zero for 2021 in the p. 18 chart, so they seem to exist only in Podes 2024. The IKE is then a 2024 index **[unverified]**.
- **Other analyses**
  - Growth rates classed at ±5%, not weighted by village numbers (pp. 6, 27).
  - Chi-square tests and odds ratios for mining villages (p. 6). We found no test statistics printed.
  - Gap ratios, Spearman and Pearson correlations, and a quadrant analysis.
- **Useful national sums** (p. 17): households without electricity 991,671 → 658,782; non-PLN households 1,526,832 → 1,175,304. ESDM counts 1,287,164 households without electricity in Q1 2025 (E26 p. 35), on a different basis.
- **Mixed-up units**
  - "120,546 villages with water resources" (p. 19) exceeds the 84,276 villages. It is the sum of water sources by type: 67,050 + 36,685 + 5,954 + 10,857 (E26 Fig. 23, p. 43).
  - Micro-hydro use is 1,039 on pp. 6 and 21 but 4,102 on p. 19.

---

## 9. Corrections to `existing-studies.md` §1a

| Note says | Correction |
|---|---|
| IKE: "Central Papua most vulnerable (40.5); Jakarta least (15.2)" | 40.5 is the 38-province average. Central Papua is 75.1 on p. 3, but 64.3 in the results, where Jakarta is 37.3 and 11th most vulnerable (pp. 14–16). |
| IKE: five measures, equal 20% weights | That is the stated method (p. 6). The results section uses seven measures (p. 15). |
| ETRI 2026: village data "rolled up to regencies and 38 provinces" | CELIOS never says how. Province scores are not roll-ups of regency scores (§4b). |
| ETRI 2026: "does not say whether the two waves share the same PCA weights" | Correct, and the printed numbers show the pillar mix differs between years (§4a, §4c). |
| ETRI 2024: method in an external link "that returned HTTP 403" | The link pointed to a Google Drive file that now returns "not found" (§3.5). |
| ETRI 2026: "roughly 14 indicators" | Exactly 14 in both editions: 7, 4 and 3. |
| IKE: "about 658,000 households still lack PLN power" | 658,782 households have no electricity at all. Another 1,175,304 rely on non-PLN sources (p. 17). |
| IKE: "only 1,039 of 120,546 villages with water sources use micro-hydro" | 120,546 counts water sources, not villages. The report gives 1,039 or 4,102 users depending on the page. |
| ETRI 2026: KPP-E villages 1,862 → 1,645 | The report also says 1,643 (p. 20). |

Confirmed as written in the notes:

- Jakarta 84.24 → 92.3, DI Yogyakarta 66.74 → 53.9, and the other headline scores.
- Banten is called "high" but tabled as medium.
- E24's text says "2022" data, but the data are Podes 2021.
- The solar and credit village counts.
- The 0–19 to 80–100 bands.

---

## 10. Points for the plan (suggestions, not findings)

- **Keep the three-pillar frame as a starting point.** Podes has relevant village items, including new 2024 items on renewable programmes and energy infrastructure (E26 pp. 45–48; IKE p. 18).
- **Use fixed, published weights and goalposts** instead of per-table PCA and scaling. Then levels and years share one scale. Report a weight-sensitivity test.
- **Weight by households or population** where an item is about people. Decide explicitly how kelurahan are treated.
- **Fix directions and drop weak proxies:** KKP-E, language and computer classes, poverty certificates.
- **Add open outcome and access data:** ESDM electrification by province, solar output (PVOUT), plant registers (GEM), RUPTL.
- **Validate.** Compare with CELIOS's province scores (appendix A). Test whether readiness predicts later adoption.
- **Settle data access early.** CELIOS used Podes microdata, which BPS sells. Under our open-data rule, check which Podes tables BPS publishes at regency or village level.

---

## Appendix A. CELIOS province scores, 2021 and 2024

| Source | Columns |
|---|---|
| E24 Tables 1–4 (pp. 18, 21, 25, 28) | 2021 scores |
| E26 Tables 1, 4, 6, 8 (pp. 9, 14, 23, 28) | 2024 scores |
| Our calculation (§4c) | Last column: 2024 pillar scores combined with the 2021 province mix |

Sorted by 2024 ETRI. The 2021 Papua and West Papua are the provinces before they were split.

| # | Province | ETRI 2021 | CEI 2021 | ER 2021 | GC 2021 | ETRI 2024 | CEI 2024 | ER 2024 | GC 2024 | 2024 pillars, 2021 mix |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Jakarta | 84.24 | 75.24 | 88.43 | 60.00 | 92.3 | 84.6 | 84.5 | 79.3 | 97.1 |
| 2 | DI Yogyakarta | 66.74 | 57.71 | 55.91 | 72.50 | 53.9 | 43.3 | 72.2 | 72.4 | 73.1 |
| 3 | East Kalimantan | 43.56 | 43.54 | 45.67 | 53.37 | 49.6 | 37.8 | 40.6 | 80.2 | 56.5 |
| 4 | Riau Islands | 41.35 | 41.28 | 41.00 | 55.51 | 48.4 | 35.8 | 43.7 | 80.7 | 58.2 |
| 5 | Bali | 42.65 | 38.51 | 49.61 | 50.28 | 48.2 | 34.4 | 50.5 | 81.3 | 62.6 |
| 6 | East Java | 52.89 | 43.50 | 44.88 | 68.24 | 48.2 | 33.3 | 50.8 | 83.2 | 63.8 |
| 7 | West Java | 55.19 | 45.29 | 52.34 | 63.72 | 46.7 | 31.0 | 58.3 | 82.5 | 67.5 |
| 8 | Riau | 41.48 | 40.45 | 43.16 | 53.95 | 46.2 | 29.5 | 45.1 | 87.0 | 61.6 |
| 9 | Banten | 58.57 | 35.93 | 51.40 | 73.68 | 46.0 | 31.6 | 58.3 | 79.6 | 65.7 |
| 10 | Central Kalimantan | 42.19 | 26.84 | 33.91 | 69.71 | 45.3 | 33.4 | 29.2 | 81.5 | 48.8 |
| 11 | West Nusa Tenggara | 50.33 | 41.76 | 46.71 | 63.34 | 44.8 | 30.7 | 53.3 | 79.9 | 62.5 |
| 12 | West Kalimantan | 42.12 | 27.20 | 36.43 | 67.01 | 44.7 | 33.7 | 31.2 | 79.0 | 48.5 |
| 13 | Central Java | 55.22 | 35.92 | 43.23 | 76.55 | 42.7 | 26.8 | 48.5 | 83.4 | 60.6 |
| 14 | South Sulawesi | 41.49 | 41.12 | 43.36 | 53.49 | 42.2 | 27.3 | 44.4 | 82.2 | 57.3 |
| 15 | North Sumatra | 46.55 | 35.38 | 40.39 | 66.43 | 41.3 | 26.3 | 37.7 | 83.9 | 53.9 |
| 16 | Lampung | 52.19 | 37.81 | 40.39 | 73.93 | 41.3 | 26.9 | 39.5 | 82.2 | 54.1 |
| 17 | West Sumatra | 41.73 | 38.15 | 53.36 | 45.39 | 41.0 | 27.1 | 60.3 | 76.4 | 63.6 |
| 18 | East Nusa Tenggara | 43.01 | 26.61 | 40.28 | 64.87 | 40.7 | 28.4 | 36.7 | 78.6 | 50.3 |
| 19 | Gorontalo | 46.82 | 40.46 | 39.78 | 65.30 | 40.4 | 23.6 | 44.0 | 85.3 | 58.1 |
| 20 | North Kalimantan | 33.49 | 31.45 | 32.47 | 56.03 | 39.9 | 30.3 | 28.7 | 75.5 | 43.6 |
| 21 | South Sumatra | 44.81 | 38.21 | 39.19 | 63.78 | 39.9 | 28.0 | 37.8 | 77.4 | 50.1 |
| 22 | Aceh | 49.13 | 30.59 | 38.10 | 74.57 | 39.7 | 21.4 | 38.5 | 89.0 | 56.4 |
| 23 | South Kalimantan | 41.95 | 25.81 | 35.52 | 68.23 | 39.5 | 24.4 | 36.9 | 83.5 | 52.6 |
| 24 | Central Sulawesi | 28.97 | 35.16 | 36.82 | 43.42 | 39.2 | 26.1 | 35.2 | 79.9 | 49.6 |
| 25 | West Sulawesi | 44.58 | 37.83 | 41.57 | 61.28 | 38.6 | 25.2 | 40.3 | 79.2 | 52.1 |
| 26 | Bengkulu | 34.96 | 28.42 | 38.58 | 53.59 | 38.1 | 24.1 | 36.1 | 81.1 | 50.4 |
| 27 | Jambi | 39.60 | 37.67 | 36.43 | 58.81 | 37.6 | 23.9 | 34.9 | 80.5 | 49.2 |
| 28 | Bangka Belitung Islands | 30.71 | 43.82 | 46.55 | 32.97 | 37.4 | 28.8 | 45.7 | 68.6 | 49.6 |
| 29 | Highland Papua | — | — | — | — | 36.5 | 35.3 | 29.0 | 58.6 | 34.0 |
| 30 | Southeast Sulawesi | 42.93 | 32.68 | 34.98 | 67.35 | 36.0 | 23.2 | 35.5 | 78.2 | 47.8 |
| 31 | North Sulawesi | 41.31 | 39.10 | 36.32 | 60.90 | 35.3 | 22.1 | 39.3 | 77.8 | 49.7 |
| 32 | Maluku | 36.39 | 35.91 | 34.63 | 56.44 | 32.4 | 26.1 | 31.0 | 66.0 | 37.7 |
| 33 | North Maluku | 45.39 | 38.42 | 38.34 | 65.38 | 31.9 | 26.0 | 39.2 | 63.1 | 41.0 |
| 34 | South Papua | — | — | — | — | 29.6 | 24.7 | 39.0 | 60.4 | 38.7 |
| 35 | Papua | 3.48 | 17.61 | 33.43 | 15.56 | 28.2 | 24.4 | 32.7 | 59.3 | 33.8 |
| 36 | West Papua | 32.27 | 23.20 | 25.49 | 64.44 | 26.8 | 24.6 | 26.9 | 57.0 | 28.7 |
| 37 | Southwest Papua | — | — | — | — | 26.1 | 22.8 | 27.2 | 58.8 | 29.5 |
| 38 | Central Papua | — | — | — | — | 16.8 | 38.0 | 45.6 | 5.8 | 10.5 |

## Appendix B. How the checks were done

1. **Extract the text.** We ran `pdftotext -layout` on E24, I26, the deck and the IKE. E26's regency appendix is an image, so we used I26's text version of the same table.
2. **Parse the tables.**
   - E24: province Tables 1–4, the 514-row regency appendix (pp. 37–52) and the 34 province profiles (pp. 54–87, 14 indicator means each).
   - I26: province Tables 1, 4, 6 and 8, and the 514-row regency appendix (pp. 70–78).
   - Five regencies in E24 and seven in I26 lack some scores and were left out.
3. **Fit the models.** We fitted ordinary least squares in plain Python on the printed values:
   - ETRI on the three pillar scores, for each table (§4a);
   - province pillar scores on the province indicator means, 2021 only (§4d).
4. **Compare levels.** For each province we compared its score with the range and mean of its own regencies' scores (§4b).
5. **Rendered pages.** We viewed six pages as images to confirm what the text layer garbles:
   - E26 Fig. 2 (p. 7) and the regency table (pp. 70–71);
   - IKE key findings, map and ranking (pp. 3, 14, 16).
6. **Recover the method link.** We traced `tinyurl.com/ETRICelios` through the Wayback Machine (CDX capture of 28 May 2024) to Google Drive file `1mS6ar71TTGLbP-sRso7t9VHNuc78DW5I`. On 9 Oct 2026 the file returned "not found", and the archive reported no snapshot.

The scripts lived in the session scratchpad, not the repository. The steps above are enough to redo the checks.
