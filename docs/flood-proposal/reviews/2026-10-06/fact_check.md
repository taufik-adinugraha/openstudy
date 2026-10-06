# Fact check: ASEAN Flood Early Warning and Prevention (draft of 6 October 2026)

**Verdict: the disaster figures and the cited research hold up well, but several descriptions of other services overreach, so check every sentence about a named service before submission. Of 30 load-bearing claims, 18 are supported, 10 are partly supported, 1 is not supported and 1 could not be checked. Two "We found no ..." claims are weakened: the Mekong River Commission publishes weekly forecast accuracy for each station, and a Vietnamese government portal publishes a reliability figure for flood warnings.**

## Claims that are not supported or only partly supported

| # | Claim (section, ref) | Problem | Suggested wording |
| --- | --- | --- | --- |
| 18 | "GloFAS uses land use only to estimate a flood's impact" (S2, [23]) | **Not supported.** GloFAS's hydrological model, LISFLOOD, uses forest, urban and other land-cover fractions as inputs (Copernicus land cover, 2015). The cited page doesn't say "only". | "GloFAS's model uses a fixed land-cover map (about 2015), so recent forest loss does not enter its forecasts" |
| 7 | "November 2025 was the region's worst disaster month in five years" (S7, [9]) | **Partly.** The source gives 23.22 million affected, 5.3 times the five-year average, and calls November "exceptionally high-impact". It never says "worst month in five years". | "In November 2025, disasters affected 23.22 million people across ASEAN, 5.3 times the five-year average [9]" |
| 11 | "alerts based on AI forecasts improved preparation in a randomized trial in India" (S8, [15]) | **Partly.** Every community had Google's AI alerts. The trial randomized only the volunteer outreach. Section 1's wording is accurate. | "volunteers passing on AI-based alerts improved preparation in a randomized trial in India [15]" |
| 15 | "Flood Hub's pages give no scores for individual countries" (S2, [32]); "What they do not do is publish scores for each country's rivers" (S12) | **Partly.** Flood Hub labels every gauge "higher" or "lower" confidence, and "Verified model: Yes/No", from a check against past observations. For GloFAS, the Section 12 sentence is simply wrong: GloFAS maps skill at every reporting point, which Section 2 itself says [23]. | "Flood Hub labels each gauge's confidence but publishes no numeric scores; GloFAS maps skill at each reporting point" |
| 17 | "GloFAS measures its skill against its own simulated river flows, not against gauges" (S2, S7, [33]) | **Partly.** Its forecast skill is scored against its own reanalysis. However, its viewer also publishes "Hydrological Model Performance" (KGE) "for all stations for which in situ discharge measurements are available". | "GloFAS scores its forecasts against its own reanalysis, and checks that reanalysis against gauges only where it has gauge data [23, 33]" |
| 19 | "Thailand's new One Map, reported on 6 October 2026, uses AI and states within how many hours water will reach an area" (S2, [34]) | **Partly.** The article was published on **17 September 2026**; "6 October 2569" on the page is the site's date header. The "how many hours" is the government's stated aim, not a demonstrated feature. Reference [34]'s date is also wrong. | "Thailand's One Map Water, launched in September 2026, combines four agencies' data and uses AI; the government says it aims to show where water will flood and within how many hours [34]" |
| 20 | "GISTDA maps water hyacinth and other obstructions in rivers" (S2, [36]) | **Partly.** The only obstruction the article names is water hyacinth ("สิ่งกีดขวางทางน้ำ (ผักตบชวา)", "waterway obstructions (water hyacinth)"). | "GISTDA maps water hyacinth blocking rivers from satellite images so that agencies can clear channels before the flood season [36]" |
| 21 | "BMKG issues impact-based forecasts up to ten days ahead, down to village level, and AI nowcasts one to six hours ahead" (S2, [24]) | **Partly.** BMKG is "designing" the village-level service, and it will start as a pilot in Greater Jakarta (Jabodetabek-Punjur) before national roll-out. | "BMKG is designing village-level impact-based forecasts up to ten days ahead, with AI nowcasts one to six hours ahead, and is piloting them around Jakarta [24]" |
| 25 | "catchments under about 10,000 km², where GloFAS is weakest" (S6.1, [45]) | **Partly.** The finding comes from GloFAS version 2.1 (2019), with only 39 to 53 small catchments per size class, which the paper flags as under-represented. GloFAS is now at version 4 (0.05°). Section 2's past-tense wording is fine. | "where an earlier version of GloFAS was least skilful [45]" |
| 27 | "cites China's MAZU agent" (S2, [69]) | **Partly.** The report calls MAZU a "framework" that aligns "governance, infrastructure, and AI technologies"; it doesn't call it an agent. The report's agent example is AI4SIDS (Trinidad and Tobago). The human-oversight point and the three accountability parts (the report's "attribution, authority, and redress") are supported. | "cites China's MAZU framework, and multi-agent flood warning such as AI4SIDS, and recommends human oversight for life-safety decisions [69]" |
| 28 | "ECMWF verifies its rain forecasts only outside the tropics [88], and its model underestimates rain on mountains [89]" (Table 1) | **Partly.** The 2026 evaluation verifies rain "against synoptic observations in the extratropics", which does not show that ECMWF never verifies tropical rain. The known-issues page lists underestimated orographic rain, but also says marine convective rain on mountains "can be over-predicted by a factor of x2 or x3". | "ECMWF's annual evaluation scores rain only in the extratropics [88], and its model can under- or over-predict rain on mountains [89]" |

**Could not check:**
- Claim 30, the evidence in Section 5.6 [82]. The cited page doesn't mention the seven review agents, the "more than ten problems" or the 57-page corpus. It says "Audited adversarially, by its own author." An assistant script (`/assistant.js`) does load on the page.
- In claim 26, the figure "71.1% of Asia's land". The published paper returned HTTP 403, and the open preprint doesn't contain the figure.

## How I checked

I read the whole proposal, chose the 30 claims that the argument rests on most (headline numbers, named services, policy quotations, and the papers behind the gap analysis), and opened each cited source. I quote the source's own words below. Where a site blocked automated access I did not work around it; I used an official open copy instead (see "Access notes"). I also checked about 60 further claims more briefly (listed at the end), and searched for counter-examples to every "We found no ..." claim.

## The 30 claims

### 1. Exposure to floods. Supported
- **Claim (S1, [1]):** "Floods are the most common disaster on record in Southeast Asia, and 13% of ASEAN's people and USD 926 billion of its capital stock are exposed to them."
- **Source:** "Floods are the most common disaster event on record in the region, with 13 percent of the ASEAN population and USD 926 billion capital stock exposed." https://asean.org/wp-content/uploads/2022/06/ASEAN-Framework-on-Anticipatory-Action-in-Disaster-Management.pdf
- The same document contains the two quotations used in S1 and S12 word for word: "an increased availability of forecasts does not always lead to adequate and timely action", and (Figure 4) "Impact-based forecasting using AI and big data".

### 2. Thailand 2011. Supported
- **Claim (S1, [2]):** "affected more than 13 million people, killed more than 680 and caused USD 46.5 billion in damage and losses."
- **Source:** "the floods affected more than 13 million people and resulted in more than 680 deaths"; "The total damage and losses from the 2011 floods in Thailand amounted to THB 1.43 trillion (USD 46.5 billion)". https://documents1.worldbank.org/curated/en/677841468335414861/pdf/698220WP0v10P106011020120Box370022B.pdf

### 3. Thailand 2011 against ASEAN's 100-year loss. Supported (with a caveat)
- **Claim (S1, [3]):** "Their damage alone was greater than the World Bank's estimate of the damage that all ASEAN members together could expect from every hazard once in 100 years."
- **Source (Box 2.4):** "the damage caused by the 2011 floods in Thailand is estimated to be more than 200 percent higher than this, at US$22 billion. Moreover, the damage from this flooding is estimated to be greater than even the 100-year damage across all ASEAN Member States and across all perils." https://documents1.worldbank.org/curated/en/265831468205180872/pdf/714530v10ESW0W00ASEAN0REPORT0June12.pdf
- **Caveat:** the same box says the report's method "may have led to the underestimation of catastrophic flood risk". The comparison is accurate, but the 100-year figure it is measured against is known to be low.

### 4. Typhoon Yagi. Supported
- **Claim (S1, [4]):** "In September 2024, Typhoon Yagi and the monsoon affected over 5 million people in five ASEAN countries and killed 701."
- **Source:** "As of 27 September 2024, Tropical Cyclone Yagi, combined with the enhanced Southwest Monsoon, had affected over 5 million people in the five countries, including 701 fatalities." https://ahacentre.org/publication/annual-report-2024/

### 5. Central Viet Nam, October 2025. Supported
- **Claim (S1, S6.1, [5]):** "a station on Bach Ma Peak in central Viet Nam recorded 3,211 mm of rain in less than four days, and the Thu Bon River passed its 1964 record."
- **Source:** "between 1900H 26 October and 0700H 30 October 2025 ... Bach Ma Peak in Thua Thien Hue (3,211 mm)"; "At 0200H on 30 October, the Thu Bon River at Cau Lau Station reached a peak level of 5.62 m, surpassing the 1964 historical flood by 0.14 m." https://ahacentre.org/flash-update/flash-update-no-01-flooding-in-central-viet-nam-30-october-2025/
- **Note:** the record was passed at Cau Lau. At Hoi An the peak was "slightly below the 1964 record".

### 6. Sumatra, November 2025. Supported
- **Claim (S1, [7]):** "floods and landslides in Aceh, North Sumatra and West Sumatra killed 1,189 people, by Indonesia's count of 12 January 2026."
- **Source:** "BNPB recorded a total of 1,189 deaths from floods and landslides in Aceh, North Sumatra, and West Sumatra provinces, based on updated data as of Monday, January 12." https://en.antaranews.com/news/399801/bnpb-records-1189-fatalities-from-sumatra-floods-as-of-january-12

### 7. November 2025 across ASEAN. Partly supported
- **Claim (S1, [9]):** "disasters affected 23.22 million people, 5.3 times the five-year average, and floods made up 67.5% of all events." **(S7, [9]):** "November 2025 was the region's worst disaster month in five years."
- **Source:** "The number of affected persons reached 23.22 million, a figure 5.3x higher than the five-year average of 4.36 million"; "Floods were the most dominant disaster type, accounting for 67.5% of all occurrences (137 events)"; "November 2025 was a exceptionally high-impact month". https://ahacentre.org/monthly-update/november-2025/
- **Verdict:** Section 1 is supported. Section 7's "worst disaster month in five years" is not in the source; being 5.3 times the average does not show that no other month was higher.

### 8. Thailand, 2026 season. Supported
- **Claim (S1, [10]):** "floods have affected 4.1 million people in Bangkok and 47 provinces of Thailand since 16 September, as of 5 October."
- **Source:** "In Thailand, widespread flooding has affected 47 provinces and Bangkok since 16 Sep. According to DDPM, a total of 1.46 million households (4.1 million people) were affected ... As of 5 Oct at 0600H UTC+7, flooding remains ongoing in 26 provinces and Bangkok". https://ahacentre.org/weekly-disaster-update/weekly-disaster-update-28-september-4-october-2026/

### 9. IPCC. Supported
- **Claim (S1, [13]):** "The IPCC finds no consistent trend in observed rainfall across Southeast Asia, but projects more heavy rain over much of Asia, and higher, longer floods in the Mekong Delta from climate change, land subsidence and local human activity."
- **Source:** "Observed mean rainfall trends are not spatially coherent or consistent across datasets and seasons (high confidence)"; "Average and heavy precipitation will increase over much of Asia (high to medium confidence)"; "Compound impacts of climate change, land subsidence, and local human activities will lead to higher flood levels and prolonged inundation in the Mekong Delta (high confidence)." https://www.ipcc.ch/report/ar6/wg1/downloads/factsheets/IPCC_AR6_WGI_Regional_Fact_Sheet_Asia.pdf

### 10. Europe's flood alerts return 400 to 1. Supported
- **Claim (S1, [14]):** "Europe's flood alert service was estimated to return about 400 euros for every euro invested, assuming that every alert was acted on."
- **Source:** "The benefits are of the order of 400 Euro for every 1 Euro invested"; "In this study, it is assumed that all EFAS warnings have been treated as operational messages by national authorities and at the EU level. Therefore, the response to warnings is assumed to lead, at least to some degree, to flood preparedness actions". Author copy: https://centaur.reading.ac.uk/40264/1/PappenbergerMonetaryBenefit.pdf (DOI 10.1016/j.envsci.2015.04.016)

### 11. Bihar trial. Supported in S1, partly supported in S8
- **Claim (S1, [15]):** "villages that received alerts based on AI flood forecasts, passed on by volunteers, prepared better and cut household medical costs by 30%." **(S8):** "alerts based on AI forecasts improved preparation in a randomized trial in India."
- **Source:** "led to better preparedness and health outcomes, with treatment households exhibiting higher adaptation and health scores and a 30% reduction in medical costs compared to control communities"; "While all communities have access to Google's flood-forecasting system, the community-based outreach was randomized to selected 160 treatment communities". https://bpb-us-w2.wpmucdn.com/campuspress.yale.edu/dist/7/2986/files/2024/04/Google_Floods-bcdf49042e23059a.pdf
- **Verdict:** Section 8 credits the AI alerts with an effect the trial attributes to the volunteer outreach.

### 12. AADMER work programme. Supported
- **Claim (S1, [17]):** "Its work programme for 2026 to 2030 makes risk assessment, monitoring and early warning the first of its five priority programmes."
- **Source (21 Oct 2025):** "The AADMER Work Programme 2026–2030 sets a transformative agenda with five Priority Programmes (PP), 15 outcomes and 44 outputs", the first being "PP1 Risk Assessment, Monitoring, and Early Warning". https://jaif.asean.org/en/news/explaining-aadmer-result-framework-structure
- **Note:** this is a secondary page (JAIF news). Citing the work programme itself would be stronger.

### 13. Ministers' 2025 commitment. Supported
- **Claim (S1, S7, [18]):** "ministers committed in 2025 to invest in 'innovative technologies for end-to-end multi-hazard early warning systems'."
- **Source:** "DO HEREBY AGREE TO: ... 6. Increase investment in disaster resilience initiatives at all levels, including the development and implementation of innovative technologies for end-to-end multi-hazard early warning systems"; "ADOPTED through ad-referendum by the ASEAN Ministers-in-Charge of Disaster Management on 31 July 2025". https://asean.org/wp-content/uploads/2025/10/ASEAN-Ministerial-Statement-on-the-20-Years-of-AADMER_Adopted-by-AMMDM-on-31-July-2025.pdf

### 14. Flood Hub coverage and lead time. Supported (one omission)
- **Claim (S2, [31, 32]):** "Google's Flood Hub forecasts river floods up to seven days ahead with AI, in every ASEAN country but Singapore."
- **Source:** the coverage list includes Brunei, Cambodia, Indonesia, Laos, Malaysia, Myanmar, Philippines, Thailand, Timor-Leste and Vietnam, and not Singapore (https://support.google.com/flood-hub/answer/16508958?hl=en). The research page says: "With forecasts up to 7 days in advance for riverine floods and up to 24 hours in advance for urban flash floods" (https://sites.research.google/gr/floodforecasting/).
- **Omission:** Flood Hub now also forecasts urban flash floods up to 24 hours ahead. This matters for Section 11, which says flash floods will be left to the Flash Flood Guidance System.

### 15. Flood Hub "gives no scores". Partly supported
- **Claim (S2, [32]):** "Flood Hub's pages give no scores for individual countries." **(S12):** "What they [Flood Hub and GloFAS] do not do is publish scores for each country's rivers."
- **Source:** Flood Hub help: "Higher-confidence - Locations where the quality assessment of the model was possible and yielded high metrics"; "Lower-confidence - Locations where quality assessment was not possible due to lack of data necessary for evaluation, or the evaluation did not produce sufficiently high metrics"; "The evaluation is based on historical streamflow observations, or on satellite imagery"; the gauge panel shows "Verified model: Yes/No". https://support.google.com/flood-hub/answer/15636998 and https://support.google.com/flood-hub/answer/15637289
- **Verdict:** it is true that there are no numeric scores, but each gauge carries a published quality label. For GloFAS, Section 12 contradicts Section 2 ("GloFAS maps the skill of its forecasts for each river point [23]").

### 16. GloFAS outlooks and skill maps. Supported
- **Claim (S2, [23]):** "GloFAS gives outlooks of river flow up to seven months ahead" and "maps the skill of its forecasts for each river point".
- **Source:** "monthly updated Seasonal Outlooks are provided for the water basins, reporting points and river network, giving a river flow forecast up to 7 months"; "The Forecast Skill and Seasonal Forecast Skill layer make use of the Continuous Ranked Probability Skill Score (CRPSS)". https://confluence.ecmwf.int/spaces/CEMS/pages/315561489/3.2.2+GloFAS+Map+Viewer+-+Layer+categories+explained

### 17. GloFAS skill "not against gauges". Partly supported
- **Claim (S2, [33]):** "GloFAS measures its skill against its own simulated river flows, not against gauges". The S7 table says the same.
- **Source [33]:** "verified against GloFAS-ERA5 river discharge reanalysis used as proxy observations ... at each of the 5997 GloFAS diagnostic river points" (https://hess.copernicus.org/articles/27/1/2023/hess-27-1-2023.pdf). The same paper also says: "An evaluation of GloFAS-ERA5 against a global network of 1801 in-situ river discharge observation stations was undertaken". The viewer page [23] has: "The Hydrological Model Performance layer depicts the Modified Kling-Gupta Efficiency (KGE) and its components for all stations for which in situ discharge measurements are available."
- **Verdict:** right about forecast skill, but wrong to say GloFAS publishes nothing against gauges.

### 18. GloFAS and land use. Not supported
- **Claim (S2, [23]):** "GloFAS uses land use only to estimate a flood's impact."
- **Source [23]:** land use appears there in the impact layer ("The layer Rapid Impact Assessment gives information on the potential impact of floods on population, land use (agriculture and urban) and critical infrastructure"). The page does not say "only". The LISFLOOD model documentation says: "The LISFLOOD hydrological model can distinguish the following land cover types: forest, inland water, sealed surface (impervious urban area), irrigated land, rice, and other land cover type"; "Forest fraction is used to identify forested areas where main hydrological processes are canopy interception, evapotranspiration from canopies, canopies drainage and evapotranspiration". For the global domain, forest, water and sealed fractions come from "Copernicus Global Land Cover Layers: CGLS-LC100 collection 2" for 2015. https://ec-jrc.github.io/lisflood-code/4_Static-Maps_land-use/
- **Verdict:** land cover, including forest, is a model input to GloFAS. The defensible point is narrower: the map is fixed (about 2015), so recent forest loss does not enter the forecasts.

### 19. Thailand's One Map. Partly supported
- **Claim (S2, [34]):** "Thailand's new One Map, reported on 6 October 2026, uses AI and states within how many hours water will reach an area."
- **Source:** the page metadata says `article:published_time 2026-09-17T16:11:00+07:00`; "วันอังคาร ที่ 6 ตุลาคม 2569" ("Tuesday, 6 October 2569") is the site's header showing today's date. The text: "รัฐบาลจึงได้มุ่งเน้นการสร้าง 'มาตรฐานข้อมูลหนึ่งเดียว' เพื่อให้ประชาชนสามารถประเมินความเสี่ยงได้อย่างชัดเจนว่า น้ำจะท่วมในจุดใด มีระดับความสูงเท่าใด และปริมาณน้ำจะเดินทางมาถึงพื้นที่ภายในระยะเวลากี่ชั่วโมง" ("the government therefore focused on building a single data standard so that people can clearly assess where water will flood, how high, and within how many hours the water will reach the area"). It also says the Big Data Institute (BDI) uses "เทคโนโลยีปัญญาประดิษฐ์ (AI) มาช่วยประมวลผลและวิเคราะห์สถานการณ์ภัยพิบัติ" ("AI to help process and analyse disaster situations"). https://www.bangkokbiznews.com/news/news-update/1252365
- **Verdict:** AI use is supported. The arrival time in hours is an aim, not a demonstrated feature, and the date is wrong in both the text and reference [34]. Sections 7 and 8 also lean on this ("adds to Thailand's new One Map").

### 20. GISTDA and river obstructions. Partly supported
- **Claim (S2, S7, [36]):** "GISTDA, maps water hyacinth and other obstructions in rivers from satellite images, so that agencies can dredge before the flood season."
- **Source:** "โดยเฉพาะการสกัดข้อมูลสิ่งกีดขวางทางน้ำ (ผักตบชวา) ในลำน้ำจากภาพถ่ายดาวเทียม เพื่อเป็นข้อมูลให้กับหน่วยงานที่เกี่ยวข้องไปใช้ในการขุดลอกลำน้ำ" ("especially extracting data on waterway obstructions (water hyacinth) in rivers from satellite images, as information for the agencies concerned to dredge the waterways"), as part of preparing "before entering the flood season". https://mgronline.com/science/detail/9680000056663 (16 June 2025). A second report, https://mgronline.com/greeninnovation/detail/9680000057221 (18 June 2025), says the same.
- **Verdict:** only water hyacinth is named. The article doesn't mention sandbars, sediment or buildings encroaching on the banks.

### 21. BMKG impact-based forecasts. Partly supported
- **Claim (S2, [24]):** "BMKG issues impact-based forecasts up to ten days ahead, down to village level, and AI nowcasts one to six hours ahead", and pushes alerts "by mass text message".
- **Source (23 June 2026):** "BMKG terus mematangkan transformasi layanan peringatan dini" ("BMKG continues to mature the transformation of its early-warning services"); "Melalui IBF, BMKG merancang layanan informasi yang jauh lebih spesifik hingga tingkat kelurahan/desa" ("through IBF, BMKG is designing far more specific information services, down to village level"); "prakiraan dampak hingga 10 hari ke depan ... Nowcasting ... (1—6 jam ke depan) ... dengan memanfaatkan teknologi kecerdasan buatan" ("impact forecasts up to 10 days ahead ... nowcasting (1–6 hours ahead) ... using artificial intelligence"); "Sebagai langkah awal, kawasan Jabodetabek-Punjur dipilih sebagai wilayah percontohan sebelum sistem ini diadopsi secara masif di seluruh wilayah Indonesia" ("as a first step, Jabodetabek-Punjur was chosen as a pilot area before the system is adopted across Indonesia"); "pesan singkat massal (SMS Blast)" ("mass text messages"). https://www.bmkg.go.id/berita/bmkg-perkuat-aksi-merespons-peringatan-dini-melalui-sistem-prakiraan-berbasis-dampak
- **Verdict:** the content and the text-message channel are supported, but the service is being designed and piloted, not issued nationwide.

### 22. Mekong River Commission forecasts. Supported
- **Claim (S2, [28]):** "The MRC forecasts water levels at 22 points on the Mekong every day of the wet season."
- **Source:** "During the wet season (June to October), the RFDMC issues daily flood forecasts and warnings. Data from 138 hydro-meteorological stations, including two stations in China, is used to predict water levels at 22 forecast points on the Mekong mainstream." https://www.mrcmekong.org/flood-and-drought-forecasting/
- **But:** the MRC also publishes the accuracy of these forecasts each week (see counter-example A). The proposal doesn't mention this.

### 23. Malaysia's national programme (PRAB). Supported (as of 2022)
- **Claim (S2, [29]):** "forecasts monsoon floods seven days ahead and warns agencies two days ahead; in 2022 it ran in three river basins, with 74 planned by 2030."
- **Source (18 Oct 2022):** "membolehkan JPS membuat ramalan banjir monsun tujuh hari lebih awal dan memberi amaran banjir dua hari lebih awal kepada agensi berkaitan" ("enables the Department of Irrigation and Drainage (JPS) to forecast monsoon floods seven days ahead and give relevant agencies flood warnings two days ahead"); "di 74 lembangan sungai ... dijangka siap pada 2030" ("in 74 river basins ... expected to be complete by 2030"); "fasa pertama projek telah beroperasi di lembangan Sungai Kelantan, Sungai Terengganu dan Sungai Pahang" ("the first phase is operating in the Kelantan, Terengganu and Pahang river basins"). https://www.sinarharian.com.my/article/226507/berita/semasa/jps-bangunkan-model-program-ramalan-amaran-banjir-negara
- **Note:** this is four years old. A current status would be stronger.

### 24. Google's model against GloFAS. Supported
- **Claim (S2, [44]):** it forecast "extreme flows five days ahead about as reliably as GloFAS describes the same day"; "In Asia, Google's model was not significantly better than GloFAS for floods expected once in 5 or 10 years. It did better in smaller basins"; "the countries with the least river data are the hardest to forecast well."
- **Source:** "reliability in predicting extreme riverine events in ungauged watersheds at up to a five-day lead time that is similar to or better than the reliability of nowcasts (zero-day lead time)" from GloFAS; "three exceptions where there is no statistical difference: Africa over 1-year return period events (P = 0.07, d = 0.03) and Asia over 5-year (P = 0.04, d = 0.12) and 10-year (P = 0.18, d = 0.12) return period events"; "The AI model is more correlated with basin size (drainage area) and generally performs better in smaller basins"; "high-quality forecasts are especially challenging in areas that are most vulnerable to the human impacts of flooding". https://www.nature.com/articles/s41586-024-07145-1

### 25. Where GloFAS is weak. Supported for the study, partly as used in S6.1
- **Claim (S2, [45]):** "GloFAS's simulations of river flow were poor in patches that include Thailand, and weakest in catchments under 10,000 km²". **(S6.1):** "catchments under about 10,000 km², where GloFAS is weakest."
- **Source:** "GloFAS-ERA5 reanalysis performance is poor (i.e. KGESS < 0) in many catchments in Africa and the North American Great Plains extending into Mexico with notable patches in eastern Brazil, Thailand, and southern Spain"; "skill is lowest for catchments in the three categories < 10 000 km2 with median KGESS = 0.21 (n = 39), 0.4 (n = 41), and 0.42 (n = 53) ... smaller catchments being under-represented". The paper evaluates the version 2.1 release of November 2019. https://essd.copernicus.org/articles/12/2043/2020/essd-12-2043-2020.pdf
- **Verdict:** Section 6.1 states in the present tense something measured on a superseded version with small samples. The pilot-basin criterion rests on it.

### 26. Copernicus Global Flood Monitoring. Supported, except one figure
- **Claim (S2, [51]):** "typically delivers maps within five hours of an image, yet a significant share of floods goes undetected". **(Table 1, [98], [51]):** "a critical success index of 87.3% in northern Thailand in July 2025 ... But it excludes 71.1% of Asia's land, and cities by design, and in 2022 to 2024, with one satellite, it detected 73 of 104 test floods worldwide."
- **Source:** "GFM typically delivers flood maps within five hours of image acquisition. However, a significant percentage of floods may go undetected due to coverage gaps" (abstract, DOI 10.1016/j.rse.2025.115108, read through OpenAlex). The open preprint's Table 4 gives "Detected ... 73", "Events ... 104", and says "during this period only Sentinel-1A was operational". The exclusion mask covers areas of "no sensitivity (e.g. urban areas, dense vegetation)" (https://repositum.tuwien.at/bitstream/20.500.12708/213255/1/Wagner%20Wolfgang%20-%202025-01-24%20-%20The%20Fully-Automatic%20Sentinel-1%20Global%20Flood...pdf). From the quality report, Table 11: "9 Northern Thailand (24.07.2025) 87.3" (https://publications.jrc.ec.europa.eu/repository/bitstream/JRC146857/JRC146857_01.pdf).
- **Could not check:** "71.1% of Asia's land". It is not in the preprint, and the published article returned HTTP 403.
- **Context the proposal omits:** the same quality report rates GFM's reference water mask for that northern Thailand case as poor (CSI 38.9%).

### 27. The 2026 UN report on AI in early warning. Partly supported
- **Claim (S2, [69]):** "cites China's MAZU agent for multi-hazard early warnings and recommends keeping human oversight for life-safety decisions". **(S5.3):** "the three parts of accountability that the UN's 2026 report ... sets out: who is responsible, who can overrule, what happens when it goes wrong."
- **Source:** "the MAZU (Multi-hazard, Alert, Zero-gap, Universal) framework in China stands out as one of the most comprehensive operational implementation of an integrated approach to the MHEWS value cycle. Rather than focusing on a single technological innovation, MAZU demonstrates how governance, infrastructure, and AI technologies can be aligned across the entire early warning value cycle"; "AI integration needs strong governance: national focal points, human oversight for life-safety decisions, and clear accountability frameworks"; "This can create three distinct accountability challenges: attribution, authority, and redress." The report's agent example is "AI4SIDS Multi-Agent Flood Warning System ... A conversational interface allows disaster managers to query conditions in natural language while maintaining human oversight of alerts". https://www.itu.int/en/ITU-D/Emergency-Telecommunications/Documents/2026/EW4All/AI-EW4All-Report_%20final.pdf
- **Verdict:** MAZU is not described as an agent. The oversight point and the three-part accountability are fair, although the report's own labels are attribution, authority and redress.

### 28. ECMWF rain forecasts. Partly supported
- **Claim (Table 1, [88], [89]):** "ECMWF verifies its rain forecasts only outside the tropics, and its model underestimates rain on mountains."
- **Source [88]:** "The evaluation is for 24-hour total precipitation verified against synoptic observations in the extratropics." https://www.ecmwf.int/sites/default/files/elibrary/092026/81748-evaluation-of-ecmwf-forecasts.pdf
- **Source [89]:** "P2. Underestimation of orographically-enhanced precipitation ... both the orographic enhancement of precipitation and the rain shadow effect tend to be underestimated in the IFS". But also: "P11 ... Marine-based convective precipitation impinging on mountainous areas can be over-predicted by a factor of x2 or x3". https://confluence.ecmwf.int/display/FCST/Known+IFS+forecasting+issues
- **Verdict:** both halves are one-sided. Over-prediction of sea-borne convective rain on coastal mountains is directly relevant to central Viet Nam.

### 29. The WMO on national services and AI. Supported
- **Claim (S5.3, S7, [76], [111]):** national services "must remain the authoritative source of public warnings", and "AI should complement existing forecasting".
- **Source:** "uphold the role of National Meteorological and Hydrological Services as the authoritative source of public warnings" (20 June 2025, https://wmo.int/news/media-centre/wmo-faces-future-action-plan-artificial-intelligence); "AI will complement – not replace – traditional forecasting tools" (24 October 2025, https://wmo.int/news/media-centre/world-meteorological-congress-endorses-actions-promote-ai-forecasts-and-warnings).

### 30. Evidence from the earlier pilot. Could not check
- **Claim (S5.6, S12, [82]):** "seven review agents with different roles checked the study's reported results ... found more than ten problems that earlier checks had missed", and "the site ... runs an AI assistant on its pages. It answers visitors' questions from 57 published pages and records any figure in an answer that does not appear in its sources."
- **Source:** https://openstudy.id/haze/ loads `/assistant.js`, so an assistant is present. But the page says "Audited adversarially, by its own author." and doesn't describe the seven agents, the problems they found, or a 57-page corpus.
- **Verdict:** this is the only evidence offered for the AI ecosystem, and a reviewer who follows [82] will not find it. Cite a public record of the review (findings and dates) or reword.

## Testing the "We found no ..." claims

**A. "We found no national flood service in ASEAN that publishes how accurate its forecasts have been" (S2), and "We found no national service that publishes its accuracy" (S7). Weakened.**
- **Mekong River Commission weekly situation reports.** These are regional rather than national, but they cover the very forecasts cited at [28]. The report for 16 to 22 September 2025 has "Annex C: Performance of the weekly flood forecasting": "Flood forecasting performance presented in the graph below shows the average flood forecasting accuracy at each key station along the Mekong mainstream from 16 to 22 September 2025 ... the overall accuracy is fair for a four-day to five-day forecast in lead time (less than 250 cm) for all of the stations". https://ffw.mrcmekong.org/weekly_report/2025/Weekly%20flood%20&%20drought%20situation%20report_16_22_September_2025.pdf
- **Viet Nam (national).** An article on the Ministry of Science and Technology's information portal (8 December 2025) states: "Cảnh báo mưa lớn và lũ trước 2-3 ngày đạt độ tin cậy khoảng 75%" ("warnings of heavy rain and floods 2 to 3 days ahead reach a reliability of about 75%"). https://vista.gov.vn/vi/news/cac-linh-vuc-khoa-hoc-va-cong-nghe/du-bao-khi-tuong-thuy-van-viet-nam-trong-ky-nguyen-bien-doi-khi-hau-va-tri-tue-nhan-tao-12475.html
- The proposal's own source [25] quotes the director of Viet Nam's national forecasting centre with an accuracy figure for typhoons: "Sai số vị trí tâm bão 24 giờ khoảng 90-110 km" ("the 24-hour error in the storm-centre position is about 90 to 110 km").
- **Suggested wording:** "Accuracy is published only as headline figures (Viet Nam) or for mainstream water levels (the MRC's weekly reports); we found no national service that publishes station-by-station scores for its flood warnings."

**B. "We found no national service that publishes how often its rain-driven flood warnings came true" (S2). Weakened by the same Vietnamese figure.**
- The 75% reliability figure above covers "cảnh báo mưa lớn và lũ" ("warnings of heavy rain and floods"). It is a single headline number, not a record per warning.
- The MRC's 2014 annual flood report evaluates its flash-flood guidance each year ("RFMMC has evaluated the annual performance of the FFGS since 2011") and gives a success rate for its rainfall estimates. However, it says that a missing flash-flood database "makes it difficult to put a number on the success rate". https://www.mrcmekong.org/wp-content/uploads/2024/08/Annual-Mekong-Flood-Report-2014.pdf

**C. "We found no alert that comes with a record of how often such warnings came true" (S2, S7). Stands, with a near miss.**
- **Google Flood Hub** shows a confidence label with every gauge's forecast: "Higher-confidence" or "Lower-confidence", and "Verified model: Yes/No", based on "historical streamflow observations, or on satellite imagery". That is a published quality signal, not a track record of alerts. https://support.google.com/flood-hub/answer/15636998

**D. "We found no flood service in ASEAN with an AI assistant that answers questions about its forecasts" (S2, S7). Stands, but fragile.**
- **น้ำ.aiya.ai (water.aiya.ai).** It has an experimental AI assistant ("ผู้ช่วย AI ทดลอง") that answers conversational Thai questions about water levels at 805 ThaiWater stations and Bangkok canals, giving "ที่มาและเวลาที่วัด" ("source and measurement time"). It answers only about current readings ("ไม่เดาตัวเลขล่วงหน้า", "doesn't guess numbers ahead") and names no operator. https://water.aiya.ai/
- **MRC One Mekong app.** RFA (9 October 2024): "A chatbot called Nong Nam would answer questions about the weather." The current App Store description mentions only "AI technology for autogenerated weather reports and impact simulations". https://www.rfa.org/english/news/environment/mekong-flood-warning-app-delay-10092024003730.html; https://apps.apple.com/in/app/one-mekong/id6737837864. **Check whether Nong Nam is live before submission.** The proposal cites this app at [41].
- **Google Earth (Gemini).** It answers questions on floods, but "will currently be available in the US for Google Earth Professional and Professional Advanced users" (October 2025). https://english.amarujaladigital.com/technology/google-earth-will-use-gemini-ai-to-answer-questions-on-flood-and-drought-2025-10-24
- **Outside ASEAN.** The proposal's own source [69] describes AI4SIDS in Trinidad and Tobago, a multi-agent flood warning system with a conversational interface and human oversight. It is a close precedent for the design, and the proposal should acknowledge it.

**E. "We found no service that tracks channel narrowing, sandbars or buildings on riverbanks from satellite images to assess flood risk" (S2, S7). Stands.**
- GISTDA maps water hyacinth only (claim 20). Its new Risk Map was on trial in September 2026, and its inputs are not stated (https://www.thansettakij.com/economy/670125).
- Viet Nam's Department of Water Resources Management published a one-off Landsat study (27 January 2026) of erosion and sandbar deposition ("các bãi bồi") on the Red River at Hanoi, described as a basis for water planning and "công tác phòng chống thiên tai" ("disaster prevention work"). It is research, not a recurring service, and has no flood-risk ranking. https://dwrm.mae.gov.vn/khoa-hoc--cong-nghe/nghien-cuu-ung-dung-anh-vien-tham-va-gis-danh-gia-dien-bien-boi-xoi-sat-lo-long-dan-song-hong-doan-qua-ha-noi-16228.htm

**F. "We found no flood forecasting or warning service in the region that uses forest loss in a catchment as a sign of rising flood risk" (S2, S7). Stands.** I found no counter-example. GloFAS uses fixed land cover (claim 18), not forest loss as a warning sign.

**G. "We found no national service that publishes how accurate its onset forecasts have been" (S2). Stands, but was only lightly tested.** BMKG's national 2020/2021 rainy-season book and a 2024/2025 provincial bulletin (South Sumatra) contain forecasts but no verification section. https://content.bmkg.go.id/wp-content/uploads/Buku_PMH20-21.pdf; https://staklim-sumsel.bmkg.go.id/wp-content/uploads/2023/09/Buletin-PMH-2024-2025.pdf

**H. "We found no service that links the season ahead, the rain, the river flow and the flood's reach and timing in one chain, tested in each basin" (S2, S7). Stands because of "tested in each basin".** GloFAS already links seasonal outlooks (up to 7 months), medium-range river flow and "Rapid Flood Mapping" in one service [23], so the novelty lies in basin-level testing, not in the chain itself.

**I. The combined claim in Section 7** ("no flood service in the region, national or global, that combines ..."). **Stands.** I found nothing that combines all four elements.

## Other claims checked (briefly)

**Supported:**
- [6] 102 dead or missing and 202,567 houses flooded.
- [8] Southern Thailand: 168 deaths and 2.9 million affected, as of 30 November 2025 (add the date).
- [11] Lao PDR: 414,450 affected and about USD 224.7 million in losses.
- [12] The rise in reported floods, with the caveat about CRED's reporting.
- [16] AADMER Article 7.
- [19] MRC plan: "Enhancing data, monitoring, and predictive capabilities for decision support".
- [20] The ASTIF call: Category 2, at least two member states, submissions from 1 August to 16 October 2026, start on 1 April 2027.
- [21] ASEANCOF-26 outlook and monsoon-onset statement.
- [22] BMKG onset and peak forecasts by season zone.
- [25] Viet Nam's machine-learning short-range rain forecasts.
- [26], [27] Flash-flood guidance from the MRC and the Viet Nam-led system.
- [30] Citarum system.
- [35] GFM processes "all incoming Sentinel-1 SAR acquisitions over land".
- [38]–[41] Alert channels and the One Mekong app's AI features.
- [42] Kratzert et al.: median NSE 0.69 against 0.64. The model simulated flow from observed weather, so "forecast" is loose.
- [43], [46], [47], [48], [49], [50].
- [52]: "Landsat imagery cannot reliably measure changing widths on rivers narrower than 90 m", read in the Europe PMC copy PMC9541693.
- [53]: RMSE of 4.12 to 6.00 m.
- [55]: 91% accuracy.
- [56], [57], [58]: extraction is about 7 times supply, with bed lowering and bank instability.
- [59]: Southeast Asia is among "the cloudiest regions of the world".
- [60]–[65]: Blum et al.'s 3.3% per percentage point; van Dijk et al.'s "up to 83%" for population density.
- [66]: lead times "up to six hours".
- [67], [68]: "more than 60 countries".
- [73], [74]: human-in-the-loop, and automation bias described as "rubber stamping risk".
- [78]: 17% to 33%.
- [83]: "No redistribution of the data by the user".
- [84], [85]: "fine-tune' bias adjustment with regional gauges".
- [86], [87]: fully open data since 1 October 2025.
- [90]–[93], [94]: 250 calibration points in Asia.
- [97]: Sentinel-1A ended operations on 29 June 2026.
- [99]: "only five images are available between July and December 2024".
- [102], [104]: 63.3% for Sentinel-1-only detections.
- [109]: "the V07 record ends in September 2025".
- [110]: listed as a "core domain".
- [112], [113]: "projected to affect more than 8.8 million people".

**Partly supported:**
- [70]: the plan mentions the "last mile", but its AI passage is about analysing forecast and vulnerability data "to support warning decision making", not about delivery.
- [81]: the study is about false-alarm rates; "lowering the false alarm rate slightly did not significantly affect compliance".
- [103]: 89.0% is the overall accuracy of the "single-date classification algorithm", not of the forest-change maps.

**Could not check in the cited paper:**
- [95]: Wiley blocked access. NASA says SWOT was "designed to measure every major river wider than about 300 feet (100 meters)", which supports the claim.

## Access notes

- **asean.org** ([1], [12], [18], [73], [74]): a firewall (Sucuri) blocks command-line downloads. The documents came back through the standard web-fetch tool, with no bypass.
- **MGR Online** ([36]): command-line access hit a bot check, which I did not bypass. The text came through the standard web-fetch tool.
- **ScienceDirect** ([51]): returned 403. I used the OpenAlex abstract and the TU Wien repository preprint (submitted version of January 2025; its figures may differ from the published paper).
- **Wiley** ([52], [95]): blocked. I used the Europe PMC copy for [52]; for [95] I used NASA's mission statement.
- **Elsevier** ([14]): I used the University of Reading's repository copy.
- **Springer** ([60], [67]): I used the abstracts on the publisher pages.
- **GISTDA's own site:** a TLS certificate error, so I used news reports.
- **The UN report** ([69], 60.7 MB): downloaded and searched in full.
