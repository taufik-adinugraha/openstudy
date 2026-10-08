# Indonesia energy-transition studies and indices: what exists, how it was built, and what is missing (checked 8 Oct 2026)

*Research report, 8 October 2026, from one of three research tracks for the planned energy transition
study (existing studies, satellite data, open data). Written by a research agent and not yet
reviewed. Items marked UNVERIFIED could not be opened; the agent used up its web-search budget before
checking academic papers, TransitionZero and WRI Indonesia. Saved verbatim when the work was paused.*

## Bottom line

- **CELIOS has built three composite indices, and all three rest on BPS Podes village data:**
  - the Energy Transition Readiness Index (ETRI) 2024, by province;
  - the Village ETRI 2026, made with Greenpeace, scored by village and rolled up to regency and province;
  - a rural Energy Vulnerability Index (IKE, May 2026) for 38 provinces.

  CELIOS has also published about a dozen modelling and policy reports on coal retirement, nickel and captive coal, gas, green jobs and JETP.
- **The "CELIOS relies on paid BPS data" claim is only partly true.**
  - Its indices use Podes village records. BPS sells these through Silastik, and CELIOS, as a private think tank, does not qualify for BPS's zero-rupiah tariff. But none of the reports says the data was bought, so the purchase itself is unverified.
  - Most other CELIOS work uses BPS's free 2016 input-output tables. One report uses proprietary Bloomberg data, and a September 2026 report uses open satellite data.
- **Every other index that scores Indonesia works at national level:** WEF, BNEF, World Bank RISE, CAT, CCPI, IESR's readiness framework and Bappenas's green economy index. Several rely on licensed data or expert surveys.
- **No one tracks measured outcomes below national level in an open, reproducible way.** That means renewable generation and capacity, captive coal, and plant operation by province or regency. Official renewable-share figures also conflict, because each uses a different definition.

---

## 1. CELIOS (Center of Economic and Law Studies)

The publication list comes from CELIOS's Just Energy Transition desk (four pages, 2022–2026): https://celios.co.id/desk/just-energy-transition/

### 1a. CELIOS indices

| Index | Unit, years, frequency | Method | Data and access | Key Indonesia result | Gap |
|---|---|---|---|---|---|
| **Indonesia's Energy Transition Readiness Index**, Jan 2024 (Askar & Imaduddin). [Page](https://celios.co.id/indonesias-energy-transition-readiness-index/) · [PDF](https://celios.co.id/wp-content/uploads/2024/12/CELIOS_Transition_Energy_Readiness_Index_96d3177666.pdf) | Village data rolled up to 34 provinces; the appendix scores every regency and city. Single wave: Podes 2021 (the text calls it "2022" data). | Three dimensions. Clean-energy initiatives: household solar lighting, solar street lights, biogas, electric cooking fuel, language, computer and electronics courses. Economic resilience: KKP-E credit, poverty letters (SKTM), main income source, households without electricity. Government capacity: corruption cases, village financial systems, coordination of village heads. Bands run from 0–19 (very low) to 80–100 (very high). Weighting is in an external link (tinyurl.com/ETRICelios) that returned HTTP 403. | Podes microdata ("Micro Village Potential") — a fee-bearing BPS dataset; BPS per-capita consumption (published); Sakernas Aug 2020 published table. The report cites "the high costs associated with obtaining nationally representative data". | Jakarta 84.24 (very high); DI Yogyakarta 66.74 (high); Papua 3.48 (very low). 24 provinces medium and 7 low, so "90% of provinces not ready". The text says Banten is "high", but its own table puts Banten at 58.57, which is medium. | Measures readiness proxies, not energy outcomes. No data or code released. Input survey runs every three years. Correlations are presented without causal tests. |
| **Village Energy Transition Readiness Index 2026** (Indeks Kesiapan Transisi Energi Desa; "ETRI 2026"), CELIOS with Greenpeace, Mar 2026. [Page](https://celios.co.id/village-energy-transition-readiness-index-2026/) · [EN PDF](https://celios.co.id/wp-content/uploads/2026/03/CELIOS_Energy-Transition-Readiness-Index_English-Version.pdf) · [ID PDF](https://celios.co.id/wp-content/uploads/2026/03/Indeks-Kesiapan-Transisi-Energi-Desa-2026.pdf) | About 84,000 villages and urban wards (desa/kelurahan), rolled up to regencies and 38 provinces; 2021 vs 2024. Described as "annual", but tied to the three-year Podes cycle. | Same three pillars and roughly 14 indicators. Polychoric principal component analysis (PCA) on ordinal data, scaled 0–100. | Podes 2021 and 2024 village records, "processed by authors"; RUPTL 2025–34; ESDM electrification Q1 2025; World Bank/ESMAP/Solargis solar output map (open). | Jakarta rose 84.24 → 92.3; East Kalimantan 43.56 → 49.6. DI Yogyakarta fell 66.74 → 53.9, Central Java 55.22 → 42.7, Banten 58.57 → 46.0. Central Papua is lowest at 16.8 (2024). Villages mainly using household solar fell 4,176 → 3,076; villages with solar street lights rose 24,766 → 30,476; villages with KPP-E credit fell 1,862 → 1,645. | Does not say whether the two waves share the same PCA weights, so the change between them may not be comparable. Jakarta has only urban wards yet tops a "village" index. Not reproducible without Podes microdata. |
| **Energy Vulnerability Index (IKE)**, in "High Potential, Low Prosperity: Structural and Regulatory Gaps in Rural Renewable Energy Transition" (ID: *Potensi Besar, Kesejahteraan Tertinggal*), CELIOS, 20 May 2026. [Page](https://celios.co.id/high-potential-low-prosperity-structural-and-regulatory-gaps-in-rural-renewable-energy-transition/) · [PDF](https://celios.co.id/wp-content/uploads/2026/05/Sharing-Prosperity-on-Reneweable-Energy-2.pdf) | 38 provinces, from Podes 2021 (84,096 villages) and 2024 (84,276). | Min–max scaling with equal 20% weights on five measures: households without electricity, non-PLN households, villages with no renewable programme, villages with no energy infrastructure, villages with water pollution. 0 = least and 100 = most vulnerable. Checked against a PCA version; chi-square tests on mining villages. | "Data derive exclusively from the PODES" (BPS). | Central Papua most vulnerable (40.5); Jakarta least (15.2). Household solar −26.3%, biogas −19.8%, micro-hydro −10.1% (2021–24). About 658,000 households still lack PLN power. Only 1,039 of 120,546 villages with water sources use micro-hydro. | Counts villages, not capacity or generation. Weights are arbitrary. Same Podes constraints as above. |

### 1b. CELIOS modelling and policy reports

| Report (year, URL) | What it measures, and at what unit | Method | Data and access | Key findings |
|---|---|---|---|---|
| *Antisipasi Dampak Ekonomi Pensiun Dini PLTU Batu Bara* ("Anticipating the economic impact of early coal-plant retirement": Cirebon-1, Pelabuhan Ratu, Suralaya). Yayasan Indonesia CERAH × CELIOS, Jan 2024. [Page](https://celios.co.id/the-economic-impact-of-early-retirement-of-coal-fired-power-plants/) · [PDF](https://celios.co.id/wp-content/uploads/2024/12/CERA_Hx_CELIOS_Dampak_Ekonomi_Pensiun_PLTU_batu_bara_a97f10c47c.pdf) | National, with West Java and Banten effects. | Inter-regional input-output model (IRIO), using BPS's "latest IRIO, 2016". Two scenarios. | BPS IRIO 2016 and regional BPS publications (free); DJPK regional budget data (open); JETP investment plan (CIPP). | Closure with no replacement: GDP −Rp3.96 tn, −14,022 jobs, +3,373 poor. Closure plus Rp53 tn of renewables: GDP +Rp82.6 tn, +639,269 jobs, −153,755 poor. |
| *Percepatan Transisi Energi di Daerah* ("Accelerating the energy transition in the regions"). CELIOS × CERAH, Jul 2023. [Page](https://celios.co.id/impact-of-coal-fired-power-plant-closures-on-local-communities-workers-smes-and-regional-revenue/) | Three regencies: Langkat, Cilacap, Probolinggo. | Mixed methods: interviews, FGDs, survey of local governments. | Primary data. | About 4,666 direct plant workers affected. Local governments were unaware of JETP. The 2024 follow-up puts local revenue (PAD) loss at 1.2–6.4%. |
| *Dampak Transisi Ekonomi Hijau…* ("The positive effects of the green economy transition"). Greenpeace × CELIOS, Dec 2023. [Page](https://celios.co.id/the-positive-effects-of-the-green-economy-transition-on-economic-indicators/) · [PDF](https://celios.co.id/wp-content/uploads/2024/12/Efek_Positif_Transisi_Ekonomi_Hijau_terhadap_Indikator_Ekonomi_5f5e92fe46.pdf) | National. | Input-output model, 10-year scenario. Investment assumptions include JETP at US$20 bn and the Green Belt and Road at US$56 bn. | BPS (free); assumed investments. | Green path adds Rp2,943 tn to GDP over 10 years, versus Rp1,843 tn under business as usual. **19.4 million jobs**; worker income +Rp902 tn. This is CELIOS's main "green jobs" number. |
| *Debunking the value-added myth in nickel downstream industry*. CREA × CELIOS, 20 Feb 2024. [Page](https://energyandcleanair.org/publication/debunking-the-value-added-myth-in-nickel-downstream-industry/) · [PDF](https://energyandcleanair.org/wp/wp-content/uploads/2024/02/CREA_CELIOS-Indonesia-Nickel-Development_EN.pdf) | Central Sulawesi, Southeast Sulawesi, North Maluku. | IRIO; CALPUFF air-dispersion modelling and health-impact assessment (CREA). | GEM Global Coal Plant Tracker, Jul 2023, for captive plants (open); BPS IRIO (free). | US$4 bn of output by year 5, eroded by ecological losses after year 8. About 3,800 deaths in 2025 and about 5,000 in 2030; health burden US$2.63–3.42 bn a year. Of 10.8 GW captive coal, 8.2 GW serves metal processing. |
| *Fossil Gas Delaying Energy Transition* (ID: *Kajian Transisi Palsu Gas*). Greenpeace × CELIOS, Apr 2025. [Page](https://celios.co.id/the-triple-impact-of-gas-power-plant-expansion-economic-growth-public-health-and-environmental-consequences/) · [PDF](https://celios.co.id/wp-content/uploads/2025/04/Fossil-Gas-Delaying-Energy-Transition.pdf) | National; 22 GW gas scenario to 2040. | Input-output model with 185 products; health impact assessment. | BPS input-output table (free); RUPTL. | Output −Rp941 tn to 2040; up to −6.7 million jobs; health burden Rp89.8–249.8 tn; +49 Mt CO₂ a year. The renewable alternative adds Rp2,627 tn. |
| Critique of the 2025 Energy Transition Roadmap (Permen ESDM 10/2025). May 2025. [Page](https://celios.co.id/3-critique-of-the-2025-energy-transition-roadmap-the-fallacy-of-techno-financial-logic-behind-coal-power-plant-pltu-closures/) | Policy review. | Document analysis. | The regulation. | The rule's retirement-scoring method (AHP) weights financing at 27.1%, environment at 9.3% and just transition at 10.1%. Retirement is voluntary and PLN-led. |
| *Funding Climate Crisis: How Indonesian Banks Back Coal*. Aug 2025. [Page](https://celios.co.id/indonesian-banks-disburse-us7-2-b-for-coal-industry/) · [PDF](https://celios.co.id/wp-content/uploads/2025/08/ENG-REPORT-BBMU-JULI-2025.pdf) | National banks. | Financing compilation. | **Bloomberg (proprietary)**; bank annual reports. | US$7.2 bn of bank lending to coal. Includes a list of captive coal plants over 500 MW planned for 2025–2033. |
| Economic-diversification reports for Morowali, Konawe and North Maluku. Sep 2025. [Morowali](https://celios.co.id/morowalis-economic-diversification-potential-for-non-mining-products/) | Regency shocks, provincial effects. | Input-output model on Central Sulawesi's 2016 provincial table (17 sectors). | BPS provincial input-output table (free); **Sakernas 2016 and 2023** — the report does not say whether microdata or published tables. | Non-mining diversification scenarios. |
| **Toxic Twenty** (*Daftar Hitam 20 PLTU Paling Berbahaya*, "the 20 most dangerous coal plants"). CELIOS, CREA, Trend Asia, Nov 2025. [Page](https://celios.co.id/toxic-twenty-unmasking-indonesias-most-toxic-coal-fired-power-plants/) · [PDF](https://celios.co.id/wp-content/uploads/2025/11/Laporan-Lengkap-Toxic20-.pdf) | Plant level: 20 of 38 on-grid plants or complexes (PLN and private producers). | Equal-weighted composite of three measures: pollution cost per unit of generation, annual CO₂ (from GEM), plant age. CALPUFF v7 with GEOS-Chem and WRF 2021 weather; IRIO for economic effects. | GEM Global Coal Plant Tracker (open); open-source models. | 156,000 deaths from 2026 to 2050; US$109 bn; economic loss Rp52.4 tn a year; 1.45 million jobs lost. |
| *Indonesia's Nickel: What Is Seen and What Remains Buried*. May 2026. [Page](https://celios.co.id/indonesiasnickel-what-is-seen-and-what-remains-buried/) | National trade, 2020–24. | Mirror-trade gaps (trade misinvoicing). | **UN Comtrade (open)**. | Leakage of billions of dollars through export/import misinvoicing. |
| *Melampaui Batas* ("Beyond Limits", Sulawesi environmental carrying capacity). Sep 2026. [Page](https://celios.co.id/sulawesi-has-exceeded-its-environmental-carrying-capacity-as-extractive-industries-continue-to-expand/) · [Methods PDF](https://celios.co.id/wp-content/uploads/2026/09/MELAMPAUI-BATAS-Metodologi-1.pdf) | Sulawesi, 2014–24. | Island-wide carrying-capacity score, 0–5 (Sulawesi scores 4.5). | **Sentinel-5P TROPOMI NO₂ via Google Earth Engine, Global Forest Watch (open satellite)**; GEM 2026; BPS environmental statistics; environment ministry (KLHK). | Per the CELIOS page summary (not checked in the PDF): 9,825 MW of captive coal, 93.9% of it in Central and Southeast Sulawesi; 574 new mining permits. |
| JETP and planning papers: JETP & ETM (Nov 2022); public-opinion survey (Jul 2023, CELIOS's own survey); CSO white paper (Oct 2023); response to the CIPP (Nov 2023); Ijen geothermal (Feb 2025); expert testimony on RUPTL 2025–34 (Dec 2025). Listed on the desk page above. | National. | Qualitative work and an own survey. | Primary data. | Critical of JETP's narrow scope: only two plants were slated for retirement. |

### 1c. Does CELIOS rely on paid BPS data?

**For the indices, probably yes, but it is not documented.**

- **The indices.** ETRI 2024, ETRI 2026 and the IKE are built from Podes village records, and the IKE says so outright: "exclusively" Podes.
- **BPS does sell Podes microdata through Silastik.**
  - Silastik listings show prices, for example *Pendataan Potensi Desa 2021 (Kabupaten)* at Rp20,000 for a 43.79 KB file ([listing](https://silastik.bps.go.id/v3/index.php/mikrodata/cetak_info/STIzek1xcmhYZ3VEV1ZGMDE0OHFvQT09)).
  - Under **PP 13/2024** (in force since 14 Mar 2024, replacing PP 7/2015), unprocessed microdata costs Rp20,000 for the first MB of each dataset plus Rp20 per further 1,000 bytes, roughly Rp20,000 per MB ([PP](https://peraturan.bpk.go.id/Details/277803)).
  - Buyers submit an abstract and sign a data-use agreement (SPPD).
- **CELIOS does not qualify for the zero-rupiah tariff.** Peraturan BPS 2/2019 ([leaflet](https://ppid.bps.go.id/upload/doc/Leaflet_Tarif_Nol_Rupiah_1720586123.pdf)) grants it only to:
  - central government, local government and state institutions;
  - domestic educational institutions (500 MB a year);
  - foreign missions and international organisations (10 MB);

  and only for non-commercial work. A private think tank is not on the list unless it obtains the data through a partner that is.
- **What is not documented.** No report says how the data was obtained or that it was paid for. The 2024 report only mentions "high costs" of nationally representative data.
- **Most other CELIOS work does not use paid BPS data.**
  - The input-output studies use BPS's 2016 IO and IRIO tables, published free. BPS's download page was not reopened to confirm this. Note that PP 13/2024 also prices some electronic publications sold through Silastik.
  - One report uses Bloomberg (proprietary).
  - The September 2026 report uses open satellite data.
  - Sakernas appears once, in the Morowali report, in an unstated form.
  - No Susenas use was found in the energy reports opened.
- **Practical point for openstudy.**
  - The data-use agreement probably matters more than the price. Its terms were not read, so do not assume village-level Podes records can be republished.
  - BPS also charges **Rp36 million** for its national village-boundary map (PP 13/2024 annex).

---

## 2. Other indices and scorecards

| Publisher, name, edition, URL | Unit, years, frequency | Indicators and method | Data and access | Indonesia result | Gap |
|---|---|---|---|---|---|
| **WEF Energy Transition Index 2026**, June 2026. [PDF](https://reports.weforum.org/docs/WEF_Energy_Transition_Index_2026.pdf) | 120 countries; annual; series back to 2017. | 44 indicators, min–max scaled. System performance (60%): equity, security, sustainability. Transition readiness (40%): regulation and political commitment, finance and investment, innovation, infrastructure, education and human capital. 2026 drops SAIDI/SAIFI and adds AI readiness and clean-tech mineral import exposure. | World Bank (incl. RISE), **IEA and Enerdata (licensed)**, Ember, IMF, OECD, UNCTAD, WTO, IGU, plus the **WEF Executive Opinion Survey**. | **54th, score 57.8** (system performance 68.5, readiness 41.8). 2025: 58th, 55.5. | National only; part licensed and part survey, so not fully reproducible; method changes yearly. |
| **IESR Indonesia Energy Transition Outlook (IETO) 2026**, launched 20 Nov 2025, with its **Transition Readiness Framework (TRF)**. [PDF](https://iesr.or.id/wp-content/uploads/2025/11/Indonesia-Energy-Transition-Outlook-IETO-2026-IESR-1.pdf) | National, by sector (power, industry, transport, buildings); annual; TRF since 2021. | Four dimensions and 11 variables, each rated Low/Medium/High against a published rubric. Sources are desk research, a 1,000-person public survey and interviews. | Public data plus IESR analysis; open PDF. | **Low** on 4 of 11: political commitment, regulatory framework, institutions and governance, finance for renewables. Domestic supply chain rose Low → Medium; cost competitiveness fell High → Medium. Renewable share of on-grid generation fell from 13.1% (2020) to 11.5% (2024). | Qualitative ratings, not a numeric index; national only. |
| IESR subnational work | Provinces and regencies. | IETO 2026 chapter 4 has case studies (Bali, East Kalimantan, Jakarta) and a tally of provincial renewable budgets: 33 of 38 provinces allocated Rp426.7 bn in 2025. Separate regency case studies of coal regions: *Just Transition in Indonesia's Coal-Producing Regions* (Muara Enim, Paser) ([page](https://iesr.or.id/en/pustaka/just-transition-in-indonesias-coal-producing-regions-full-report/), blocked). | Public data. | Bali reached under 3% of its 11.15% renewable target. Coal revenue-sharing makes up about 20% of Muara Enim's budget and about 27% of Paser's (from search extract; coal-study year UNVERIFIED). | **No IESR provincial index found.** |
| **BNEF Climatescope 2025**, Nov 2025. [Indonesia](https://www.global-climatescope.org/markets/indonesia) · [PDF](https://www.global-climatescope.org/downloads/CS2025_20251103.pdf) | 110 emerging markets (140 in total); annual. | Power score 0–5 built from fundamentals, opportunities and experience; about 220 indicators. | **BNEF proprietary databases** plus official sources; results free online. | **Power score 2.20/5, 35th among emerging markets**, 15th in Asia-Pacific (fundamentals 3.10, opportunities 1.62, experience 1.00). Indonesia added 8.9 GW of fossil capacity in 2024, nearly a third of all emerging-market fossil additions. | National; measures investment attractiveness; underlying data proprietary. |
| **World Bank RISE 2024** (published 2025). [Country page](https://rise.esmap.org/country/indonesia) | About 140 economies; every two years. | De jure policy scores, 0–100, across electricity access, clean cooking, renewables and efficiency. | Legal review plus expert questionnaires. | **UNVERIFIED (site blocked, HTTP 403).** A search extract gives overall 60, renewables 47, efficiency 50, access 74, cooking 68. | Measures policy on paper, not results. |
| **IRENA**, *Indonesia Energy Transition Outlook*, Oct 2022. [Page](https://www.irena.org/Publications/2022/Oct/Indonesia-Energy-Transition-Outlook) | National scenarios. | Planned scenario vs 1.5°C scenario; socio-economic follow-up (Jan 2023). | IRENA models. | **UNVERIFIED (site blocked).** Reported: renewables about two-thirds of the energy mix by 2050; over 1,000 GW renewable capacity. | One-off, scenario-based. |
| **IEA**, *An Energy Sector Roadmap to Net Zero Emissions in Indonesia*, launched 2 Sep 2022 at the G20 in Bali. [Page](https://www.iea.org/reports/an-energy-sector-roadmap-to-net-zero-emissions-in-indonesia) | National. | Net zero by 2060 pathway plus a net zero by 2050 case. | **IEA data (licensed).** | **Specific numbers UNVERIFIED (site blocked).** | One-off; licensed data. |
| **Ember** yearly electricity data. [Open CSV](https://storage.googleapis.com/emb-prod-bkt-publicdata/public-downloads/yearly_full_release_long_format.csv) (updated 23 Jun 2026) | National; annual. | Generation by fuel. | Free download (the country page blocks automated access). | **2024:** 371.5 TWh. Coal 61.5%, gas 18.5%, hydro 7.4%, bioenergy 5.7%, geothermal and other 4.5%, solar 0.36%, wind 0.13%; clean total 18.1%. **No 2025 row yet.** | About 18-month lag. **Excludes captive plants**, per GEM's tracker page. |
| **Climate Action Tracker**. [Indonesia](https://climateactiontracker.org/countries/indonesia/) (update 28 Sep 2026; previous 8 Dec 2025) | National. | Ratings against fair share and modelled pathways. | CAT modelling; assessment spreadsheet downloadable. | **Critically insufficient** overall; policies and action highly insufficient. Its Paris-aligned benchmark: 57–69% of power from renewables by 2030. Notes the Cirebon-1 retirement was dropped and RUPTL front-loads fossil plants. | National; focused on emissions. |
| **Climate Transparency**. [Country profiles](https://www.climate-transparency.org/dl_country/indonesia) | G20 country profiles. | About 100 indicators. | Mixed sources. | **The latest Indonesia profile is from 2022.** | Stale. |
| **CCPI 2026** (Germanwatch), 18 Nov 2025. [Indonesia](https://ccpi.org/country/idn/) | About 60 countries; annual. | Four categories: emissions, renewables, energy use, policy. Policy draws on national expert input. | Mixed; expert panel. | **43rd, "low"**, and low in all four categories. | National; partly expert judgement. |
| **CREA × GEM**, *Out of sight, out of control: 31 GW of captive coal*, 27 Jan 2026. [Page](https://energyandcleanair.org/publication/31-gw-of-captive-coal-is-jeopardizing-indonesias-economic-and-emissions-goals/) · [PDF](https://energyandcleanair.org/wp/wp-content/uploads/2026/02/EN-CREA_GEM_Indonesia-captive-coal-in-2025_REV.pdf) | Plant level; series 2023–2025. | Tracker analysis, health modelling. | GEM tracker (open). | See section 3. Also: excluding captive coal from retirement means about 27,000 extra deaths and US$20 bn in costs. | Measures capacity, not generation. |
| **GEM Global Coal Plant Tracker**. [Page](https://globalenergymonitor.org/projects/global-coal-plant-tracker/) | Unit level, coal units of 30 MW and above; updated each January and July (latest July 2026). | Plant register with status, owner and coordinates. | Free download; licence not re-checked. | Covers both on-grid and captive plants. | Excludes units under 30 MW; no generation figures. |
| **TransitionZero** | — | — | **UNVERIFIED.** Site returned HTTP 429. IETO 2026 cites its TZ-OSeMOSYS-STEEL model (2024). | — | — |
| **Purnomo Yusgiantoro Center**. [Research list](https://purnomoyusgiantorocenter.org/research-report-page/) | — | Research reports, for example on regional branding for renewable energy and regional energy security. | — | **No composite index found.** | — |
| **Bappenas Green Economy Index** (Indeks Ekonomi Hijau, IEH). [Page](https://lcdi-indonesia.id/ekonomi-hijau/) | National, 2011–2024. A provincial version is offered on the page; not examined. | 15 indicators in three pillars. Energy appears as the renewable mix and final energy intensity. | Ministry data. | **2024: 61.46** ("good"); RPJMN target 68.34 for 2025. Renewable mix is the lowest-scoring environment indicator. | Energy is a small part of the index. |
| **Bappenas low-carbon development report 2024** (PRK). [Page](https://lcdi-indonesia.id/books/laporan-capaian-target-pembangunan-rendah-karbon-tahun-2024/) | National, plus regions reporting through the AKSARA platform. | Emission cuts against a business-as-usual baseline. | Self-reported. | Cumulative cut 30.35% against a 27.27% target. | Relative to business as usual; self-reported. |
| **Dewan Energi Nasional / ESDM** | National. | National energy mix; an annual "Penilaian Ketahanan Energi" (energy-security assessment) is listed in DEN's annual reports. | [DEN publications](https://www.den.go.id/publikasi/Laporan-DEN); documents sit behind a viewer form. | 2022 renewable share 12.30% against a 15.69% target ([DEN](https://www.den.go.id/publikasi/Bauran-Energi-Nasional)). **Energy-security index score and method UNVERIFIED.** | National. |
| **Others** | — | — | — | **Koaksi (Coaction) Indonesia** labour-market readiness study ([page](https://coaction.id/laporan/studi-analisis-kesiapan-pasar-tenaga-kerja-indonesia-dalam-menghadapi-transisi-energi/)): 6.31–10.19 million net jobs by 2060 under RUKN; date not confirmed. **Yayasan Indonesia CERAH**: co-author with CELIOS; no index found. **WRI Indonesia**: blocked. **JETP Secretariat**: Progress Report 2025 (1 Dec 2025) and a captive-power study (17 Dec 2025); figures sit in Google Drive and were not opened. | — |
| **Academic provincial energy-transition indices** | — | — | — | **UNVERIFIED — not searched.** The search budget ran out first. | — |

---

## 3. Context needed to judge progress

**Renewable targets**
- Old target: the 2014 national energy policy aimed for 23% new and renewable energy by 2025 (per IESR's IETO 2026; PP 79/2014 not reopened).
- New policy: **PP 40/2025** on the national energy policy (KEN), signed 15 Sep 2025 ([PDF](https://peraturan.go.id/files/pp-no-40-tahun-2025.pdf)). New and renewable energy share of primary energy:

  | Year | New and renewable | Coal |
  |---|---|---|
  | 2030 | 19–23% | 40.7–41.6% |
  | 2040 | 36–40% | 28.9–31.0% |
  | 2050 | 53–55% | 19.1–20.9% |
  | 2060 | 70–72% | 7.8–11.9% |

- The policy has no 2025 target.
- Coal-plant phase-out and any ban on new plants are conditioned on "national energy security".

**Actual renewable share**
- **2025: 15.75% of primary energy; 16.3% in electricity**, against an electricity-plan target of 15.9% (ESDM, 9 Jan 2026, [press release](https://www.esdm.go.id/id/media-center/arsip-berita/bauran-ebt-di-sektor-listrik-lampaui-target-rukn)).
- ESDM's 15,630 MW breakdown (hydro 7,587, bioenergy 3,148, geothermal 2,744, solar 1,494 MW) also counts 450 MW of coal gasification as new and renewable energy. The total looks like cumulative installed capacity, although the release calls it an addition (the agent's reading).
- Definitions conflict:
  - IESR puts renewables at 11.5% of on-grid generation in 2024.
  - Ember puts them at 18.1% of generation in 2024, excluding captive plants.

**RUPTL 2025–2034** (ESDM, 27 May 2025, [press release](https://www.esdm.go.id/id/media-center/arsip-berita/dongkrak-energi-bersih-menteri-esdm-tekankan-pentingnya-komitmen-laksanakan-ruptl))
- **69.5 GW** of new capacity: renewables 42.6 GW (61%), storage 10.3 GW (15%), fossil 16.6 GW (24%). Investment Rp2,133.7 tn.
- Fossil split: coal 6.35 GW (CREA). Gas is about 10.3 GW, derived by subtraction.
- Fossil plants come early. In 2025–29, 12.7 GW of 27.9 GW is fossil (45%); in 2030–34, only 3.9 GW of 41.6 GW (10%). These figures come from CELIOS's bank report, which cites ESDM.
- A revision to fit the 100 GWp solar programme is due before the end of 2026 ([Kontan, 22 Sep 2026](https://industri.kontan.co.id/news/esdm-revisi-ruptl-2025-2034-target-rampung-sebelum-akhir-2026)).

**JETP**
- Initial commitment: US$20 bn ([Secretariat](https://jetp-id.org/)).
- IESR (Nov 2025): **US$3 bn approved out of US$21.4 bn committed, supporting 143 MW.**
- CAT says JETP is "not yet a decisive driver" of the power transition.
- The **Cirebon-1 early retirement was cancelled**, announced by Coordinating Minister Airlangga on 5 Dec 2025 ([CNBC Indonesia](https://www.cnbcindonesia.com/news/20251231095418-4-698558/pltu-cirebon-1-batal-pensiun-dini)).
- The US withdrawal from JETP: **UNVERIFIED in this pass.**

**Official coal phase-out statements**
- Prabowo at the G20 (Nov 2024): fossil power phased out "within ten to fifteen years", with 100% renewables (IESR); CCPI renders this as "by 2040".
- The KEN 2025 clause is conditional (see above).
- Permen ESDM 10/2025 makes retirement voluntary.
- CAT describes the shift as "phase-out → phase-down".

**Captive coal** (CREA × GEM)
- **19.3 GW operating** as of GEM's July 2025 data. 4.49 GW was added between July 2024 and July 2025, about 80% of all coal additions in that year.
- More than 31 GW counting plants under construction and planned, about triple the 2023 total.
- 2010–2025: captive coal added 18.4 GW, against 28.3 GW of on-grid coal.
- IESR: captive emissions grew 19.1% a year from 2019 to 2024, against 3.9% for on-grid. Renewables' share of captive capacity fell from 26.6% (2021) to 20.9% (2024).
- Perpres 112/2022 exempts captive plants from the ban on new coal plants.

---

## 4. Synthesis

**Well covered**
- National scorecards. WEF, BNEF, RISE, CAT, CCPI and IESR's framework agree: Indonesia is mid-table on how its energy system performs and weak on readiness and policy.
- The on-grid and captive coal fleet, plant by plant, from GEM and CREA.
- Many scenario studies of coal retirement, gas, nickel and green jobs (CELIOS, CREA, IRENA, IEA, IESR).

**Not well covered**
- **Measured outcomes below national level.** CELIOS's Podes indices are the only provincial or village scores. They measure readiness proxies (solar street lights, biogas, computer classes) rather than energy outcomes, appear every three years, use fee-bearing microdata, and publish no data or code.
- **No independent check of the official renewable share.** The figures conflict: ESDM 15.75% / 16.3% (2025), IESR 11.5% on-grid and Ember 18.1% (2024).
- **Captive generation.** Only capacity is tracked; Ember excludes captive plants; JETP and GEM baselines differ.
- **Plant operation and retirement follow-through.**
- **Old economic structure.** CELIOS's input-output studies use 2016 tables, which predate the nickel boom.
- **Jobs and household energy burden.** These need paid Sakernas and Susenas microdata.

**Where independent satellite data and open data could add something**
- **Captive clusters.** Track activity at Morowali/IMIP, Weda Bay and Konawe with Sentinel-5P NO₂ and SO₂, VIIRS night lights and thermal data, Landsat thermal and Sentinel-2 imagery, keyed to GEM's plant register. Smelter and power-plant emissions overlap and clouds interfere, so results need validation; CELIOS's September 2026 report shows the approach works.
- **Retirements and utilisation.** Check whether on-grid plants such as Cirebon-1 and Suralaya are actually running.
- **Solar build-out.** Detect utility-scale solar and track the 100 GW solar programme with Sentinel-2.
- **Electrification by village.** Use annual VIIRS night-light composites in place of Podes proxies; open village boundaries still need sourcing.
- **An open provincial tracker.** Combine free BPS tables, ESDM and PLN statistics, DJPK budgets, GEM trackers, Ember and satellite indicators, with published code and explicit definitions, including a reconciliation of the conflicting renewable shares.

---

## 5. Not verified or not reached

- **Sites that blocked automated access:** IEA, IRENA, World Bank RISE and its Open Knowledge Repository, Ember's website, IESR's web pages (its PDFs did open), WRI Indonesia, TransitionZero.
- **Not searched (budget spent):** academic provincial indices, the US JETP withdrawal, DEN's energy-security index score, the WEC Energy Trilemma Index, and Kemendesa's village index as an open alternative to Podes.
- **Items to treat as reported, not confirmed:** the RISE and IRENA numbers, the date of IESR's coal-region study, and the JETP captive-study figure of 25.9 GW.
