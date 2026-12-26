"""Facts from outside the study that the pages quote, each checked against the saved copy of its source.

    python -I hh_context.py

Every entry below names a saved copy in data/research-2026-10-29/<track>/ (the research of 29 October 2026) and the
exact passage the page leans on. The passage is looked up in the saved text (whitespace, quote marks, dashes and the
micro sign normalised); a fact whose passage is not found is left out of web/src/data/facts.json and listed here, so a
page can never cite a source whose words were not seen. The page shows the `claim`, in our words, with the quote and the
source beside it. Nothing in a claim is a result of this study.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hh_common as c  # noqa: E402

R = c.RESEARCH
OUT = c.CASE / "web" / "src" / "data" / "facts.json"

# (id, track, where, quote, claim, source, url or None (then the saved copy's own URL), date)
# where: harm -> a quote id of harm/quotes.tsv; health-counts and protection -> a source slug; exposure -> a file in src/
FACTS = [
    # ── deaths, published estimates (question 7) ──────────────────────────────────────────────────────────────
    ("koplitz_2015", "harm", "V02",
     "For 2015, we estimate these excess deaths to be: 91 600 (24 000–159 200) in Indonesia, 6500 (1700–11 300) in Malaysia, and 2200 (600–3800) in Singapore.",
     "For the 2015 haze, Koplitz and colleagues estimated 91,600 excess deaths in Indonesia (24,000 to 159,200), 6,500 in Malaysia and 2,200 in Singapore: adults, long-term exposure, a model.",
     "Koplitz, S.N. et al. (2016). Public health impacts of the severe haze in Equatorial Asia in September–October 2015. Environmental Research Letters 11, 094023",
     "https://doi.org/10.1088/1748-9326/11/9/094023", "2016"),
    ("crippa_2015", "harm", "V18",
     "Short-term exposure to this pollution may have caused 11,880 (6,153–17,270) excess mortalities.",
     "Crippa and colleagues estimated 11,880 excess deaths (6,153 to 17,270) from short-term exposure in September and October 2015, over Indonesia, Malaysia and Singapore.",
     "Crippa, P. et al. (2016). Population exposure to hazardous air quality due to the 2015 fires in Equatorial Asia. Scientific Reports 6, 37074",
     "https://doi.org/10.1038/srep37074", "2016"),
    ("kiely_2015", "harm", "V08",
     "We estimate long-term exposure to PM resulted in 44 040 excess deaths in 2015",
     "Kiely and colleagues estimated 44,040 excess deaths over the following years from the 2015 smoke, over Equatorial Asia, adults.",
     "Kiely, L. et al. (2020). Air quality and health impacts of vegetation and peat fires in Equatorial Asia during 2004–2015. Environmental Research Letters 15, 094054",
     "https://doi.org/10.1088/1748-9326/ab9a6c", "2020"),
    ("kiely_uncertainty", "harm", "V14",
     "the largest uncertainty in health impacts is due to uncertainty in exposure response function (i.e. the sensitivity of health to PM exposure) rather than uncertainty in emissions or PM concentrations",
     "Kiely and colleagues found that the largest uncertainty lies in the risk function, the rule that turns fine dust into deaths, and not in the fires or the dust itself.",
     "Kiely, L. et al. (2020), as above", "https://doi.org/10.1088/1748-9326/ab9a6c", "2020"),
    ("grosvenor_cams_low", "harm", "V30",
     "On days when the in situ measurements were >100 µg . m−3, the NRT dataset was lower than the in situ data by on average 66%, whilst on other days it was lower by 45%.",
     "Against the sensors in Palangka Raya in 2019, Grosvenor and colleagues found the CAMS forecasts 66 percent low on average on days above 100 micrograms per cubic metre, and 45 percent low on other days.",
     "Grosvenor, M.J. et al. (2024), as above", "https://doi.org/10.1038/s43247-024-01813-w", "2024"),
    ("malaysia_under5", "harm", "V123",
     "We found a null association between haze and U5Y mortality.",
     "In Malaysia from 2014 to 2016, Phung and colleagues found no link overall between haze and deaths of children under five.",
     "Phung, V.L.H. et al. (2022). Investigation of association between smoke haze and under-five mortality in Malaysia, accounting for time lag, duration and intensity. International Journal of Epidemiology 51, 155–165",
     "https://doi.org/10.1093/ije/dyab100", "2022"),
    ("grosvenor_2019", "harm", "V26",
     "Health impacts are substantial with estimates of over 1200 excess deaths in the Palangka Raya region, over 3200 across Central Kalimantan and more than 87,000 nationwide in 2019 due to fire-induced PM2.5 exposure.",
     "For 2019, Grosvenor and colleagues estimated more than 87,000 excess deaths nationwide, over 3,200 in Central Kalimantan and over 1,200 around Palangka Raya, from a model checked against sensors in that city.",
     "Grosvenor, M.J. et al. (2024). Catastrophic impact of extreme 2019 Indonesian peatland fires on urban air quality and health. Communications Earth & Environment 5",
     "https://doi.org/10.1038/s43247-024-01813-w", "2024"),
    ("crea_2026", "harm", "V154",
     "While fire smoke from forest and land fires (karhutla) caused 1,700 deaths in August alone",
     "For August 2026 alone, the Centre for Research on Energy and Clean Air estimated 1,700 deaths from fire smoke, short-term exposure only.",
     "Centre for Research on Energy and Clean Air (CREA), 2026, briefing on the 2026 fire season's health cost", None, "2026"),
    ("crea_not_chronic", "harm", "V157",
     "These figures should not be mistaken for the chronic burden of fire smoke, which repeated seasonal exposure is estimated to cause at 33,000–44,000 deaths per year (Hein et al. 2022; Kiely et al. 2020).",
     "CREA itself warns that its monthly figure is not the long-term burden, which earlier studies put at 33,000 to 44,000 deaths a year.",
     "CREA, 2026, methodology note", None, "2026"),
    ("xue_children", "harm", "V70",
     "and Indonesia (28 900 [19 100 to 38 400])",
     "Xue and colleagues estimated 28,900 deaths a year of children under 18 in Indonesia linked to fire smoke, averaged over 2000 to 2014 (19,100 to 38,400).",
     "Xue, T. et al. (2021). Associations between exposure to landscape fire smoke and child mortality in low-income and middle-income countries: a matched case-control study. The Lancet Planetary Health 5, e588–e598",
     "https://doi.org/10.1016/S2542-5196(21)00153-4", "2021"),
    ("marlier_children", "harm", "V58",
     "This exposure is also associated with 1,100 deaths per year for children under the age of 5 due to ALRI, with 99% of cases in Indonesia",
     "Marlier and colleagues projected about 1,100 deaths a year of children under five from lower respiratory infections over 2020 to 2029 if fires continued as before, almost all in Indonesia.",
     "Marlier, M.E. et al. (2019). Fires, smoke exposure, and public health: an integrative framework to maximize health benefits from peatland restoration. GeoHealth 3, 178–189",
     "https://doi.org/10.1029/2019GH000191", "2019"),
    ("jayachandran_1997", "harm", "V104",
     "I find that the pollution led to 15,600 missing children in Indonesia (1.2 percent of the affected birth cohorts). Prenatal exposure to pollution drives the result. The effect size is much larger in poorer areas",
     "For the 1997 fires, Jayachandran estimated that Indonesia had 15,600 fewer children than it would have had without the smoke, 1.2 percent of the birth cohorts exposed, mostly from exposure before birth and more so in poorer areas.",
     "Jayachandran, S. (2009). Air quality and early-life mortality: evidence from Indonesia's wildfires. Journal of Human Resources 44, 916–954",
     None, "2009"),
    ("marlier_2013", "harm", "V56",
     "During high fire years, fire emissions increase the adult cardiovascular disease mortality burden by approximately 10,800 (6,800–14,300) annual deaths from PM2.5 exposure",
     "Across Southeast Asia's high-fire years of 1997 to 2006, Marlier and colleagues estimated about 10,800 extra adult deaths a year from heart and circulatory disease (6,800 to 14,300).",
     "Marlier, M.E. et al. (2013). El Niño and health risks from landscape fire emissions in Southeast Asia. Nature Climate Change 3, 131–136",
     "https://doi.org/10.1038/nclimate1658", "2013"),
    # ── exposure, published (questions 1 and 6) ──────────────────────────────────────────────────────────────
    ("crippa_69m", "exposure", "crippa2016_pmc.txt",
     "We calculate that high particulate matter concentrations from fires during Fall 2015 were responsible for persistent exposure of 69 million people to unhealthy air quality conditions.",
     "In autumn 2015, by Crippa and colleagues' model, the fires kept 69 million people in persistently unhealthy air.",
     "Crippa, P. et al. (2016), as above", "https://doi.org/10.1038/srep37074", "2016"),
    ("marlier_1997_pm", "exposure", "marlier2013_pmc.txt",
     "In 1997, both models show two distinct areas of fire-derived PM2.5 over Sumatra and Borneo with concentrations elevated by 50–200 μg/m3 and with increases of 50–150 days over the WHO interim targets.",
     "For 1997 two models put fire smoke over Sumatra and Borneo at 50 to 200 micrograms per cubic metre above normal, for 50 to 150 more days above WHO's interim targets.",
     "Marlier, M.E. et al. (2013), as above", "https://doi.org/10.1038/nclimate1658", "2013"),
    ("huijnen_1997", "exposure", "huijnen2016_pmc.txt",
     "represents only a quarter of the most recently reported11 estimate of 866 Tg C calculated for the extreme Sept-Oct 1997 fires in the same region",
     "In September and October 2015 the fires released about a quarter of the carbon they did in the same months of 1997, by Huijnen and colleagues' estimate.",
     "Huijnen, V. et al. (2016). Fire carbon emissions over maritime southeast Asia in 2015 largest since 1997. Scientific Reports 6, 26886",
     "https://doi.org/10.1038/srep26886", "2016"),
    ("cams_low_bias_2015", "exposure", "cams_eqa_2015SON.txt",
     "Note low bias in tropical regions and especially South East Asia in October (missing fire plumes?).",
     "The Copernicus atmosphere service's own evaluation of autumn 2015 noted a low bias over Southeast Asia in October, with missing fire plumes as the suspected cause.",
     "Copernicus Atmosphere Monitoring Service, 2016, validation report of the near-real-time global service for September to November 2015",
     "https://atmosphere.copernicus.eu/sites/default/files/custom-uploads/EQC-global/CAMS84_2015SC1_D.84.1.2-2015SON_201602_APPROVED_Ver1.pdf", "2016"),
    # ── health counts (questions 3 to 5) ─────────────────────────────────────────────────────────────────────
    ("kemenkes_63_rose", "health-counts", "kompas-50891-20260901",
     "Kemenkes mencatat bahwa jumlah kabupaten/kota yang meningkat kasus ISPA di tahun 2026 ini ada sebanyak 63 kabupaten/kota.",
     "On 1 September 2026 the ministry described its 63 regencies and cities as those where ISPA had risen in 2026.",
     "Kompas.com, 1 September 2026, reporting the Director-General of Disease Prevention at a BNPB briefing", None, "2026-09-01"),
    ("bnpb_2019", "health-counts", "kompas-2019-919516",
     "kita bisa lihat akumulatif Februari sampai September 919.516 orang,\" ungkap Agus. Penderita ISPA tersebar di enam provinsi yang terdampak karhutla",
     "For 2019, the disaster agency gave 919,516 ISPA cases, a sum from February to September across six provinces.",
     "Kompas.com, 23 September 2019, quoting BNPB", None, "2019-09-23"),
    ("bnpb_2015", "health-counts", "kompas-2015-556945",
     "Untuk ISPA, jumlah total penderita mencapai 556.945 jiwa, yang tersebar di Sumatera dan Kalimantan,",
     "For 2015, the disaster agency gave 556,945 ISPA cases across Sumatra and Kalimantan.",
     "Kompas.com, November 2015, quoting BNPB", None, "2015-11"),
    ("skdr_2025", "health-counts", "skdr-weekly-m2-2026",
     "Pelaporan kasus ISPA mulai dilaporkan melalui IBS SKDR pada tahun 2025",
     "The ministry's weekly surveillance report says ISPA began to be reported through the system in 2025, so 2025 is the only earlier year with a weekly record.",
     "Kemenkes, Laporan Mingguan SKDR, week 2 of 2026", None, "2026-01"),
    ("kemenkes_2015_research", "health-counts", "kemkes-old-tanggap-darurat-terhadap-kabut",
     "terjadi peningkatan kasus ISPA sebesar 1,8 sampai 3,8 kali pada daerah yang terkena bencana asap kebakaran periode yang sama pada tahun sebelumnya dan terjadi peningkatan ISPA sebesar 12% (setiap kenaikan PM 10 dari 50 ug/m3 menjadi 150 ug/m3).",
     "In 2015 the ministry summarised earlier research: ISPA 1.8 to 3.8 times higher in smoke-hit areas than in the same period a year before, and 12 percent more ISPA for a rise in PM10, dust up to 10 micrometres across, from 50 to 150 micrograms per cubic metre.",
     "Kemenkes, 15 October 2015, 'Tanggap darurat terhadap kabut asap'", None, "2015-10-15"),
    ("hospital_3x", "health-counts", "kemkes-palangkaraya",
     "Berdasarkan laporan pihak rumah sakit, jumlah pasien meningkat hingga tiga kali lipat.",
     "After the minister's visit to Palangka Raya on 23 October 2026, the ministry said the provincial hospital had reported patient numbers up as much as threefold.",
     "Kemenkes, 23 October 2026, press release on the minister's visit to Palangka Raya", None, "2026-10-23"),
    # ── Singapore (question 4) ───────────────────────────────────────────────────────────────────────────────
    ("st_2015_stretch", "health-counts", "thestar-2026-10-16-sg-12days",
     "That year, Singapore experienced a 14-day stretch of bad air between Sept 23 and Oct 7, The Straits Times checks on historical 24-hour PSI readings on government data portal Singstat showed.",
     "In 2015 Singapore had a 14-day stretch of unhealthy air between 23 September and 7 October, by The Straits Times's reading of the PSI record.",
     "The Star (Malaysia), 16 October 2026, carrying The Straits Times", None, "2026-10-16"),
    ("st_2019_2023", "health-counts", "thestar-2026-10-16-sg-12days",
     "In comparison, during the haze episodes in 2019 and 2023, Singapore experienced shorter stretches of unhealthy air, with each lasting a couple of days.",
     "In 2019 and 2023 Singapore's stretches of unhealthy air were shorter, each a couple of days.",
     "The Star (Malaysia), 16 October 2026, carrying The Straits Times", None, "2026-10-16"),
    ("st_rule", "health-counts", "thestar-2026-10-16-sg-12days",
     "A day is considered to have unhealthy air quality when the PSI reading at any point in the day exceeds 100 in any part of Singapore.",
     "The newspaper's rule, which this study adopts for a PSI haze day: any hourly 24-hour PSI reading above 100 in any part of Singapore.",
     "The Star (Malaysia), 16 October 2026, carrying The Straits Times", None, "2026-10-16"),
    ("st_2026_12days", "health-counts", "thestar-2026-10-16-sg-12days",
     "Singapore has registered unhealthy Pollutant Standards Index (PSI) readings daily since Oct 5 – making this 12-day period the longest continuous stretch of poor air quality the country has had to endure since the 2015 haze crisis.",
     "By 16 October 2026 Singapore had recorded unhealthy PSI readings every day since 5 October, its longest stretch since 2015.",
     "The Star (Malaysia), 16 October 2026, carrying The Straits Times", None, "2026-10-16"),
    ("moh_uptick", "health-counts", "asiaone-2026-haze-subsidy",
     "I'm seeing a week-on-week uptick in the number of people visiting the EDs, the emergency departments with respiratory issues, and also more people visiting polyclinics,",
     "On 11 October 2026 Singapore's health minister said he was seeing a week-on-week rise in emergency visits for respiratory problems and in polyclinic visits.",
     "AsiaOne, 11 October 2026, quoting Health Minister Ong Ye Kung", None, "2026-10-11"),
    ("moh_flu", "health-counts", "asiaone-2026-haze-subsidy",
     "Health Minister Ong Ye Kung explained that this is due to the haze and Influenza A seasons coinciding.",
     "He put the rise down to the haze and the influenza A season arriving together.",
     "AsiaOne, 11 October 2026", None, "2026-10-11"),
    ("hss_2015", "health-counts", "asiaone-2026-haze-subsidy",
     "The last time the HSS was activated was in 2015, while the PHPC network was most recently mobilised during the Covid-19 pandemic.",
     "The Haze Subsidy Scheme, which sends patients to subsidised GP clinics, was last used in 2015; from 12 October 2026 it shifts some visits away from the polyclinics this study counts.",
     "AsiaOne, 11 October 2026", None, "2026-10-11"),
    ("moh_slight", "health-counts", "yahoo-2026-small-uptick",
     "The Ministry of Health (MOH) said in a response coordinated with hospitals that it has observed a \"slight uptick\" in emergency room and polyclinic visits. It did not cite figures.",
     "On 13 October 2026 the ministry spoke of a slight uptick in emergency and polyclinic visits, without figures.",
     "The Straits Times, 13 October 2026 (Yahoo News copy)", None, "2026-10-13"),
    ("urti_definition", "health-counts", "wpsar-sg-polyclinic",
     "The definition of URTI in the database includes ILI. Patients are diagnosed with URTI at the polyclinic when they present with acute upper respiratory symptoms including cough or sore throat, with or without fever (> 38 °C).",
     "In the polyclinic series, an upper respiratory infection is a cough or sore throat with or without fever, and the count includes influenza-like illness.",
     "Soh, S.E. et al. (2020). Western Pacific Surveillance and Response Journal, on Singapore's polyclinic surveillance series", None, "2020"),
    ("polyclinics_20", "health-counts", "wpsar-sg-polyclinic",
     "around 20 government polyclinics that provide 20% of Singapore’s primary health care.",
     "The series comes from around 20 government polyclinics, which give about a fifth of Singapore's primary care.",
     "Soh, S.E. et al. (2020), as above", None, "2020"),
    ("polyclinics_26", "health-counts", "moh-sg-expanding-capacity",
     "There are 26 polyclinics as at end-2024.",
     "By the end of 2024 there were 26 polyclinics, so the network grew over the years compared.",
     "Ministry of Health, Singapore, on expanding polyclinic capacity", None, "2025"),
    ("nea_oct9", "health-counts", "nea-haze-update-2026-10-09",
     "As at 6pm, the 1-hr PM2.5 concentration readings were 68 – 123 µg/m3, in (Band 2, Elevated), and the 24-hr PSI was 135 – 192, in the Unhealthy range.",
     "On 9 October 2026 at 6 pm, Singapore's one-hour fine-dust readings were 68 to 123 micrograms per cubic metre and the 24-hour PSI 135 to 192, in the unhealthy range.",
     "National Environment Agency, Singapore, haze update of 9 October 2026", None, "2026-10-09"),
    ("cda_terms", "health-counts", "cda-terms-of-use",
     "Except as otherwise provided, the Contents of this Web Site shall not be reproduced, republished, uploaded, posted, transmitted or otherwise distributed in any way, without the prior written permission of the Agency.",
     "The Communicable Diseases Agency's terms forbid republishing its site's contents without written permission, so its 2023 to 2026 weekly bulletins are not used until it permits.",
     "Communicable Diseases Agency, Singapore, terms of use", None, "2026"),
    # ── protection (question 8) ──────────────────────────────────────────────────────────────────────────────
    ("n95_worn", "protection", "ffe-cloth-medical-respirators-2025",
     "the N95 and CaN99 97-98% without fit testing",
     "Worn by adults without a formal fit test, N95 and CaN99 respirators filtered 97 to 98 percent of small particles in a test room.",
     "Tomkins, A.A. et al. (2025). Measuring the fitted filtration efficiency of cloth masks, medical masks and respirators. PLOS One 20, e0301310",
     "https://doi.org/10.1371/journal.pone.0301310", "2025"),
    ("indoor_pky_2019", "protection", "infiltration-2019-indonesia-pregnant-full",
     "concentration (187 μg/m3) was moderately higher than the indoor concentration (162 μg/m3), indicating that indoor environments provided some protection at this time.",
     "In Palangka Raya's 2019 smoke, the homes one study measured averaged 162 micrograms per cubic metre inside against 187 outside: closed houses kept out only a little.",
     "Ardiyani, V., Wooster, M., Grosvenor, M., Lestari, P. & Suri, W. (2023). The infiltration of wildfire smoke and its potential dose on pregnant women: lessons learned from Indonesia wildfires in 2019. Heliyon 9, e18513",
     "https://doi.org/10.1016/j.heliyon.2023.e18513", "2023"),
    ("pky_mean_274", "protection", "infiltration-2019-indonesia-pregnant-full",
     "the mean PM2.5 concentration measured during the wildfire season studied here was 274 μg/m3",
     "In Palangka Raya a network of sensors averaged 274 micrograms per cubic metre of fine dust outdoors over the 2019 season, five times Indonesia's daily standard.",
     "Ardiyani, V. et al. (2023), as above", "https://doi.org/10.1016/j.heliyon.2023.e18513", "2023"),
    ("indoor_thailand", "protection", "thailand-2025-io-haze",
     "Indoor/Outdoor (I/O) ratios of PM 2.5 varied in Bangkok average was 0.76 for haze and 0.68 for non-haze period. The I/O ratio in Chiang Mai was 0.91",
     "In haze in 2019, fine dust inside the houses one study measured averaged 76 percent of the level outside in Bangkok and 91 percent in Chiang Mai.",
     "Kliengchuay, W. et al. (2025). Seasonal analysis of indoor and outdoor ratios of PM2.5 and PM10 in Bangkok and Chiang Mai. Heliyon",
     "https://doi.org/10.1016/j.heliyon.2025.e42261", "2025"),
    ("hepa_0_19", "protection", "barn-2008-hepa-forest-fire",
     "0.19+/-0.20 were found on corresponding days when HEPA filters were in place.",
     "In forest-fire smoke in Canada, a HEPA air cleaner cut the share of outdoor particles found indoors to about a fifth.",
     "Barn, P. et al. (2008). Infiltration of forest fire and residential wood smoke: an evaluation of air cleaner effectiveness. Journal of Exposure Science and Environmental Epidemiology 18, 503–511",
     "https://doi.org/10.1038/sj.jes.7500640", "2008"),
    ("rooms_198", "protection", "kemkes-jaga-asupan-gizi-ibu-dan-anak-terdampak-",
     "ruang sehat dengan oksigen di Kalimantan Tengah ada 198 tempat",
     "In 2019 Central Kalimantan opened 198 clean-air rooms with oxygen.",
     "Kemenkes, 23 September 2019", None, "2019-09-23"),
    ("rooms_2472", "protection", "kemkes-jaga-asupan-gizi-ibu-dan-anak-terdampak-",
     "Selama beroperasi, ruang sehat telah melayani 2.472 orang di seluruh Provinsi Kalimantan Tengah.",
     "Those rooms served 2,472 people while they ran.",
     "Kemenkes, 23 September 2019", None, "2019-09-23"),
    ("schools_22aug", "protection", "kemendikdasmen-sp-16065",
     "PJJ tersebut dilakukan oleh 3.524 satuan pendidikan dengan jangkauan 571.338 murid",
     "By 22 August 2026, 3,524 schools with 571,338 pupils had moved to remote learning, by the education ministry's count.",
     "Kementerian Pendidikan Dasar dan Menengah, press release, 22 August 2026", None, "2026-08-22"),
    ("schools_2sep", "protection", "infopublik-12874-sekolah",
     "Hingga 2 September 2026, tercatat 12.874 satuan pendidikan dengan sekitar 1,43 juta peserta didik telah melaksanakan pembelajaran dari rumah di enam provinsi terdampak.",
     "By 2 September 2026, 12,874 schools and about 1.43 million pupils in six provinces were learning from home.",
     "InfoPublik (Kominfo), 2 September 2026, reporting the education ministry", None, "2026-09-02"),
    ("moe_300", "protection", "moe-sg-2026-10-16-haze",
     "If the 24-hour PSI forecast the day before for the next day is in the hazardous range and is 300 and above, MOE, MSF and ECDA will strongly encourage parents and guardians to keep their infants and young children at home. MOE will consider closing schools",
     "Singapore's education ministry considers closing schools when the 24-hour index is forecast at 300 or above.",
     "Ministry of Education, Singapore, 16 October 2026, the minister's remarks on the haze", None, "2026-10-16"),
    ("masks_surgical", "protection", "sickbert-bennett-2020-ffe",
     "procedural face masks secured with elastic ear loops showing the lowest efficiency (38.1% overall FFE)",
     "In another study, surgical masks held by ear loops filtered 38 percent, the least of the masks it tested.",
     "Sickbert-Bennett, E.E. et al. (2020). Filtration efficiency of hospital face mask alternatives available for use during the COVID-19 pandemic. JAMA Internal Medicine 180, 1607–1612",
     "https://doi.org/10.1001/jamainternmed.2020.4221", "2020"),
    ("klh_se17", "protection", "infopublik-klh-se17-2026",
     "KLH juga telah menerbitkan Surat Edaran Nomor 17 Tahun 2026 pada 21 Agustus 2026.",
     "The environment ministry issued its circular on the smoke, number 17 of 2026, on 21 August 2026.",
     "InfoPublik (Kominfo), 17 September 2026", None, "2026-09-17"),
    ("school_circular", "protection", "se-mendikdasmen-20-2026",
     "Demikian Surat Edaran ini disampaikan untuk menjadi perhatian dan dilaksanakan dengan penuh tanggung jawab. 28 Agustus 2026",
     "The education ministry's circular on schools under fire smoke, number 20 of 2026, is dated 28 August.",
     "Surat Edaran Mendikdasmen 20/2026, scanned copy hosted by Majelis Tabligh", None, "2026-08-28"),
]


def norm(s: str) -> str:
    s = s.replace(" ", " ").replace(" ", " ").replace(" ", " ")
    s = re.sub(r"[‘’‚‛`´]", "'", s)
    s = re.sub(r"[“”„‟«»]", '"', s)
    s = re.sub(r"[‐-―−]", "-", s)
    s = s.replace("µ", "μ").replace("·", ".")
    return re.sub(r"\s+", " ", s).strip()


def harm_quotes() -> dict:
    out = {}
    with open(R / "harm" / "quotes.tsv", encoding="utf-8") as f:
        for row in csv.reader((l for l in f if not l.startswith("#")), delimiter="\t"):
            if len(row) >= 3:
                out[row[0]] = (row[1], row[2])
    return out


def harm_urls() -> dict:
    out = {}
    p = R / "harm" / "sources_index.tsv"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            bits = line.split("\t")
            if len(bits) >= 4:
                out[bits[0].strip()] = bits[3].strip()
    return out


def saved(track: str, where: str) -> tuple[Path | None, str | None, str]:
    """(text file, the saved copy's own URL, the quote to check) for one fact's source."""
    if track == "harm":
        q = harm_quotes().get(where)
        if not q:
            return None, None, ""
        sid, quote = q
        return R / "harm" / "text" / f"{sid}.txt", harm_urls().get(sid), quote
    if track == "health-counts":
        d = R / "health-counts" / "sources" / where
        url = next((l.split(":", 1)[1].strip() for l in (d / "SOURCE").read_text(errors="replace").splitlines()
                    if l.startswith("URL:")), None) if (d / "SOURCE").exists() else None
        # a PDF source has its text in <slug>.plain.txt beside the HTML-style <slug>.txt: the quote may sit in either
        return [d / f"{where}.txt", d / f"{where}.plain.txt"], url, ""
    if track == "protection":
        d = R / "protection" / "sources" / where
        url = next((l.split(":", 1)[1].strip() for l in (d / "meta.txt").read_text(errors="replace").splitlines()
                    if l.startswith("url:")), None) if (d / "meta.txt").exists() else None
        return d / "text.txt", url, ""
    if track == "exposure":
        return R / "exposure" / "src" / where, None, ""
    raise ValueError(track)


def main() -> int:
    c.setup_log("context")
    facts, failed = [], []
    for fid, track, where, quote, claim, source, url, when in FACTS:
        paths, saved_url, q_from_table = saved(track, where)
        paths = paths if isinstance(paths, list) else [paths]
        q = quote or q_from_table
        path = next((p for p in paths if p is not None and p.exists()
                     and norm(q) in norm(p.read_text(errors="replace"))), None)
        ok = path is not None
        if track == "harm" and ok and q_from_table and norm(q_from_table) != norm(quote):
            ok = False                                  # the quote written here must be the table's own
        if not ok:
            failed.append((fid, track, where, [str(p) for p in paths]))
            continue
        if not (url or saved_url):                      # the page links every fact; a copy without its address file is incomplete
            failed.append((fid, track, where, ["no address: SOURCE or meta.txt is missing beside the saved copy"]))
            continue
        facts.append({"id": fid, "track": track, "quote": q, "claim": claim, "source": source,
                      "url": url or saved_url, "date": when, "saved_copy": c.rel(path),
                      "research": "docs/haze-health/research/" + {"health-counts": "health-counts"}.get(track, track) + ".md"})
    c.write_json(OUT, {"checked_utc": c.utc_now(), "n": len(facts), "facts": facts,
                       "note": "each quote was found in the saved copy named; facts whose quote was not found are not here"})
    c.log(f"facts: {len(facts)} verified, {len(failed)} not found")
    for f_ in failed:
        c.log(f"  NOT FOUND: {f_}")
    return c.OK


if __name__ == "__main__":
    c.main_guard(main)
