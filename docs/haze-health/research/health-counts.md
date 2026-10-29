# Health counts: what Kemenkes counted, what a fair baseline needs, and the Singapore test (Q3, Q4, Q5)

Research notes for the case "The smoke is back. How many people does it make sick?" (track: health-counts).
Compiled 29 October 2026. Research only: nothing in this file has been computed from any health count. No ratio,
share, excess, correlation or comparison between seasons or places was calculated; the checks in Section 4 are
written before any result.

## How to read this file

- **Tags.** [V] = copied word for word from a saved copy and confirmed by the check script (Section 8).
  [F] = from a fetch tool's summary. [S] = from a search-engine snippet or summary. [T] = a headline only.
  Only [V] quotes should reach a page.
- **Saved copies.** Every source sits in its own folder under
  `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/`
  with a `SOURCE` file (URL, fetch time, HTTP status), the raw download (`raw.html` or `raw.pdf`) and the text the
  quotes were taken from (`<name>.txt`; for PDFs also `<name>.plain.txt`). Probes (metadata reads, a few rows) sit
  under `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/probes/`.
- **Quote check.** A quote matches its file after Unicode NFKC normalisation, straightening curly quote marks,
  unifying dashes, re-joining words hyphenated across a line break and collapsing white space.
- **Indonesian and Malay quotes** keep the original words, followed by an English translation (EN). Where an
  official is named, the date of the statement is given.
- **Health wording.** In our own voice the 2026 figures are "ISPA cases recorded in smoke-affected areas". "Caused
  by the smoke" appears only inside quotes, with their dates. Many headlines say "ISPA akibat karhutla" (ISPA due to
  the fires); Kemenkes's own releases mostly say "kasus ISPA di wilayah terdampak karhutla" (ISPA cases in areas
  affected by the fires). Patients and people who died are never named here, even where a source names them.

### Terms (defined once)

- **ISPA** (infeksi saluran pernapasan akut): acute respiratory infection, upper or lower airways. In clinic
  reporting it is a diagnosis made at a visit; in the household surveys (Riskesdas, SKI) it is a diagnosis or
  symptoms the person reports for the last month. The two are not the same quantity.
- **SKDR** (Sistem Kewaspadaan Dini dan Respons): Kemenkes's early-warning system; health facilities report weekly
  counts of a fixed list of syndromes and diseases, and the system raises an alert when a count passes a threshold.
- **PHEOC**: Kemenkes's Public Health Emergency Operation Centre, which runs SKDR and compiled the 2026 smoke counts.
- **Puskesmas**: community health centre (primary care). **Posko / pos kesehatan**: emergency health post.
- **Balita**: child under five; Kemenkes's 2026 releases write the group as "0–5 tahun".
- **URTI**: acute upper respiratory tract infection (the Singapore and Malaysia term).
- **Epi week**: epidemiological week. Singapore's runs Sunday to Saturday; Indonesia writes it "M" (minggu).
- **PSI**: Singapore's Pollutant Standards Index; a 24-hour PSI above 100 is "Unhealthy".

---

## 1. Summary

1. **Kemenkes's 2026 figure is not one series.** Eighteen dated reports between 21 August and 28 October
   (Kemenkes and BNPB releases, and press accounts of them) give cumulative ISPA counts that start on different days (1 January for West Kalimantan; "since July"; 18 August;
   20 August), cover 37, 63, 65 or 68 regencies, and describe the daily figure both as cases recorded that day and
   as people "still ill". The latest: 333,470 ISPA cases from 18 August to 21 October in 68 regencies of seven
   provinces, 75,172 of them in children aged 0–5 (BNPB release, 22 October).
2. **What it counts.** All ISPA recorded by health facilities in the listed regencies through a special daily
   surveillance compiled by PHEOC; no release says the cases were linked to smoke by a clinician. On 1 September
   Kemenkes described the 63 regencies as those where ISPA rose in 2026, so the list was chosen partly on the outcome.
   The regency list itself was not published. Province breakdowns released on 17 and 20 October name six provinces;
   Jambi is missing.
3. **Kemenkes compared 2026 with the same period of 2025 but released only words.** On 23 October its environmental
   health director said South Sumatra and Riau were higher than the same period last year, Jambi and East Kalimantan
   about the same, West Kalimantan falling. A legislator asked on 16 October for the comparison data to be published.
   No public number answers question 3.
4. **The only public weekly record by province is SKDR's weekly report** (surveilans.kemkes.go.id, PDFs labelled
   M17 of 2025 to M42 of 2026, with gaps; report Mn carries data to week n−1). Kemenkes's own notes in it say ISPA was added to SKDR in 2025, that
   reporting capacity rose in early 2025 and reporting units were added in early 2026, and that ISPA peaks in the
   rainy season. A 2026-against-2025 comparison therefore has one prior year, and that year was still ramping up.
5. **Earlier seasons used different windows.** 2015: BNPB counted 556,945 ISPA cases in six provinces by
   6 November (Riau's figure included pneumonia and asthma). 2019: BNPB's 919,516 was a sum "from February to
   September", and each province had its own window (Jambi: July–August only). 2023: no national series was found,
   only city and provincial Dinkes figures. 1997: the national count could not be verified; the reliable 1997
   evidence is in published studies.
6. **Surveys.** Riskesdas 2013 was fielded in May–June 2013, which overlaps the June 2013 haze episode that reached
   Singapore; SKI 2023
   enumerators were trained until 8 August 2023, so its one-month recall window overlaps the start of the 2023 smoke
   season. Riskesdas 2018 was tied to Susenas March 2018 (no smoke season).
7. **Singapore is a usable clean test.** MOH's weekly average daily polyclinic attendances for acute URTI,
   conjunctivitis and acute diarrhoea are open from 2012 to 2022 (Singapore Open Data Licence) and continue in weekly
   bulletins to week 42 of 2026 (PDF archives found for every year checked from 2015; 2022 and 2024–2026 also as
   XLSX). Haze episodes: 2013 (June),
   2015 (unhealthy bouts 10 September–28 October, 14 straight days 23 September–7 October), 2019 and 2023 (a couple
   of days each), 2026 (first unhealthy day 4 September; daily from 5 October). Traps: influenza A coincided with the
   2026 haze (the health minister said so), the Haze Subsidy Scheme from 12 October 2026 shifts patients to GPs, the
   polyclinic network grew from about 20 to 26, and the 2023–2026 bulletins may not be republished without CDA's
   written permission.
8. **Malaysia has no open health counts.** KKM's weekly counts from 76–78 sentinel facilities (URTI, asthma,
   conjunctivitis) appear only in press statements, and the published weekly figures conflict. Malaysia's open air
   data are national monthly averages (CC BY 4.0). Malaysia cannot serve as a clean test from open data. Brunei: no
   open counts found.
9. **How fast clinics fill (Q4), published evidence.** A Singapore study (JAMA Network Open, 28 September 2026) found
   emergency visits for asthma and lung disease rose within about two days of PM2.5 spikes; a Central Kalimantan
   puskesmas study (2015–2019) found a 36.6% higher risk of respiratory visits on haze days in Pulang Pisau but called
   the overall effect inconclusive; Singapore's 1997 haze raised outpatient attendance for haze-related conditions by
   30%; a 2015 national study found clinic use for young urban children rose while rural hospital visits fell.
10. **Children (Q5).** Kemenkes published under-five counts at most releases (12,600 on 1 September; 75,172 on
    21 October) but no under-five pneumonia series and no under-five baseline. For 1997, the census-based estimate is
    15,600 "missing children" (Jayachandran 2009), and children exposed in the womb were shorter at 10 and 17 years
    (Rosales-Rueda and Triyana 2019).
11. **Main decisions for the owner:** whether to write to Kemenkes for the SKDR series by regency and the 2025
    comparison it already holds; whether to collect the full SKDR weekly-report archive once (on the VM, with OCR);
    whether to ask CDA Singapore for permission to republish 2023–2026 bulletin figures; and whether Malaysia is
    dropped from the clean test (Section 6).

---

## 2. What is known

### 2.1 Kemenkes's 2026 count, release by release

All dates 2026. "Window" is what the release itself states. Tags refer to the quotes listed after the table.

| # | Released (who, where) | Data as of | Window stated | Cumulative ISPA | Age 0–5 | Other groups | Regencies | Daily |
|---|---|---|---|---|---|---|---|---|
| 1 | 21 Aug (Kemenkes release) | 21 Aug | — | none national; Kalteng 402→716 in a week; Kalbar >151,000 "since January" | — | — | 37 directly exposed; fires in 87 | — |
| 2 | 26 Aug (Kemenkes release) | early Aug | Kalbar 1 Jan–early Aug | Kalbar 165,747; Kalsel 18,423; Kalteng >3,000 (10–16 Aug) | — | — | — | — |
| 3 | 28 Aug (Kemenkes release; sitrep per 27 Aug) | 27 Aug | not stated | 13,449 | — | 123 serious/inpatient | 63 | 4,082 (27 Aug) |
| 4 | 31 Aug (DPR member, Metro TV) | 25 Aug | "seven months" | Kalbar 165,747 | — | — | — | — |
| 5 | 1 Sep (Dirjen P2P, BNPB briefing; Kompas) | 1 Sep | "since July–August" | 50,891 | 12,600 | over-five 38,291 | 63 "where ISPA rose" | 451 ("today") |
| 6 | 10 Sep (spokesperson; InfoPublik, Kompas) | 9 Sep | not stated | 113,336 | 26,545 | over-five 86,791 | 63 | 4,080 (9 Sep) |
| 7 | 22–23 Sep (Dir. Kesling; RRI, IDN Times, TVRI) | 21 Sep | "from August" / "since 18 Aug" | 174,694 | 40,363 | — | — | 4,533 "still recorded" (22 Sep) |
| 8 | 14 Oct (Kemenkes Instagram; Detik) | 11 Oct 16:00, PHEOC | not stated | 277,075 | 62,400 | — | 63 | — |
| 9 | 14 Oct (Dir. Kesling; CNN Indonesia) | 13 Oct | 18 Aug–13 Oct | 283,270 | 63,711 | over-five 219,559; Kalsel 74,636; Sumsel 74,458 | 63 | — |
| 10 | 16 Oct (Popmama) | 14 Oct 16:00 | not stated | 288,540 | 64,913 | — | 63 | — |
| 11 | 17 Oct (Kemenkes "update"; Metro TV) | 17 Oct | not stated | 311,363 | 70,239 (under five) | elderly 49,634 | 65 | 3,827 (16 Oct); 2,609 (17 Oct) |
| 12 | 19 Oct (Mediakompeten citing Detik); 27 Oct (Databoks) | 18 Oct 10:00 / 17 Oct | not stated | 306,309 | 69,015 | age 5–9 (or "6–9") 77,022; elderly 49,680; outdoor workers 181; asthma 22; pregnant 4 | — | 2,808 (16 Oct); 2,778 (17 Oct) |
| 13 | 21 Oct (CNA); 23 Oct (CNN, "official statement") | 20 Oct | 20 Aug–20 Oct | 314,124 | 70,890 | over-five 243,234; six provinces listed | 65 | 3,269 (20 Oct) |
| 14 | 22 Oct (BNPB release quoting Kemenkes) | 21 Oct | since 18 Aug | 333,470 | 75,172 | over-five 258,298 | 68 | — |
| 15 | 22–23 Oct (Minister; RRI) | 22 Oct | not stated | 333,470 | — | — | — | "about 3,000, down from 15,000" |
| 16 | 23 Oct (Dir. Kesling; Jawapos) | — | not stated | 333,470 | 75,172 | — | — | 4,520 "still ill" |
| 17 | 24 Oct (Kontan) | 21 Oct | not stated | 333,470 | 75,172 | — | 68 | — |
| 18 | 28 Oct (BKPK media analysis, 19–23 Oct) | — | — | 333,470 | 75,172 | — | — | — |

Quotes, in order:

- **#1, Kemenkes, 21 Aug.**
  - [V] “Berdasarkan Data Kemenkes sampai dengan (21/8), karhutla telah menyebar sampai dengan 87 kabupaten/kota di tujuh provinsi: Jambi, Riau, Sumatera Selatan, Kalimantan Barat, Kalimantan Tengah, Kalimantan Selatan, dan Kalimantan Timur. Dari jumlah tersebut, sekitar 3 juta jiwa di 37 kabupaten/kota terpapar langsung oleh kabut asap.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-menkes-pakai-masker/kemkes-menkes-pakai-masker.txt`
    (EN: According to Kemenkes data up to 21 August, fires had spread to 87 regencies and cities in seven provinces;
    of these, about 3 million people in 37 regencies and cities were directly exposed to the smoke.)
  - [V] “Di Kalimantan Tengah, kasus ISPA melonjak dari 402 kasus menjadi 716 kasus dalam waktu 1 minggu (78,1%). Sementara itu, Kalimantan Barat mencatat lebih dari 151 ribu kasus sejak Januari 2026, dengan lonjakan tertinggi di Pontianak, Kubu Raya, dan Mempawah.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-antisipasi-7prov/kemkes-antisipasi-7prov.txt`
    (EN: In Central Kalimantan ISPA cases jumped from 402 to 716 in one week (78.1%). West Kalimantan recorded more
    than 151 thousand cases since January 2026.) URL: https://kemkes.go.id/id/antisipasi-dampak-karhutla-kemenkes-kerahkan-nakes-dan-logistik-ke-7-provinsi
- **#2, Kemenkes, 26 Aug (Agus Jamaludin, head of the Health Crisis Centre; Then Suyanti, environmental health director).**
  - [V] “Di Kalimantan Barat, penderita ISPA menembus 165.747 kasus sejak 1 Januari hingga awal Agustus 2026. Kalimantan Selatan melaporkan 18.423 kasus, disusul Kalimantan Tengah yang mencatat lebih dari 3.000 kasus hanya dalam rentang 10 hingga 16 Agustus.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-kelompok-rentan/kemkes-kelompok-rentan.txt`
    (EN: In West Kalimantan ISPA patients passed 165,747 cases from 1 January to early August 2026. South Kalimantan
    reported 18,423 cases, followed by Central Kalimantan with more than 3,000 cases in 10–16 August alone.)
  - [V] “Saat ini, Sistem Kewaspadaan Dini dan Respons Kemenkes terus memantau tren penyakit harian secara langsung untuk mempercepat respons lintas sektor di wilayah terdampak.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-kelompok-rentan/kemkes-kelompok-rentan.txt`
    (EN: Kemenkes's Early Warning and Response System is monitoring daily disease trends directly.)
  - [V] “Langkah antisipatif ini secara terstruktur telah disiapkan sejak Mei 2026, ketika Kemenkes menerbitkan Surat Edaran Kewaspadaan terkait potensi krisis akibat kemarau dan polusi udara kepada seluruh kepala daerah.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-kelompok-rentan/kemkes-kelompok-rentan.txt`
    (EN: These steps were prepared from May 2026, when Kemenkes issued an alert circular on drought and air pollution
    to all regional heads.) URL: https://kemkes.go.id/id/kemenkes-perkuat-perlindungan-kelompok-rentan-hadapi-karhutla
- **#3, Kemenkes, 28 Aug (Deputy Minister Dante Saksono Harbuwono's briefing; sitrep per 27 Aug).**
  - [V] “Data Kemenkes menunjukkan terdapat 4.082 kasus ISPA pada 27 Agustus 2026, dengan total kumulatif mencapai 13.449 kasus. Kasus tersebut dilaporkan dari 63 kabupaten/kota di tujuh provinsi terdampak Karhutla.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-848-nakes-20260828/kemkes-848-nakes-20260828.txt`
    (EN: Kemenkes data show 4,082 ISPA cases on 27 August 2026, with a cumulative total of 13,449, reported from 63
    regencies and cities in seven provinces.)
  - [V] “Total penduduk terdampak mencapai 10.674.201 orang. Dari jumlah tersebut, tercatat 123 orang mengalami luka berat atau menjalani rawat inap, serta 2 orang mengalami luka ringan atau menjalani rawat jalan.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-848-nakes-20260828/kemkes-848-nakes-20260828.txt`
    (EN: The affected population was 10,674,201; 123 people were seriously ill or admitted, 2 treated as outpatients.)
    URL: https://kemkes.go.id/id/kemenkes-siap-siaga-hadapi-dampak-karhutla-848-tenaga-kesehatan-dimobilisasi
- **#4, DPR member Yahya Zaini, 31 Aug.**
  - [V] “Berdasarkan data Kemenkes per 25 Agustus 2026, kasus infeksi saluran pernapasan akut (ISPA) melambung tinggi, seperti di Kalimantan Barat yang menyentuh angka 165.747 kasus dalam kurun waktu tujuh bulan.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/metrotv-lapor-usia/metrotv-lapor-usia.txt`
- **#5, Andi Saguni, Director General of Disease Prevention and Control, 1 Sep (Kompas).**
  - [V] “pemantauan melalui sistem surveilans tersebut dilakukan sejak Juli ketika karhutla mulai meningkat.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kompas-50891-20260901/kompas-50891-20260901.txt`
    (EN: monitoring through the surveillance system has run since July, when the fires began to rise.)
  - [V] “Terkumpul total kumulatif kasus ISPA sejak bulan Juli-Agustus itu sebanyak 50.891 kasus. Dan kasus ISPA pada hari ini itu sebanyak 451,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kompas-50891-20260901/kompas-50891-20260901.txt`
  - [V] “dari total 50.891 kasus ISPA tersebut, sebanyak 12.600 ISPA terjadi pada anak berusia di bawah lima tahun dan di atas lima tahun sebesar 38.291.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kompas-50891-20260901/kompas-50891-20260901.txt`
  - [V] “Andi menuturkan, data kasus ISPA tahun 2026 dibandingkan tahun 2025 menunjukan ada peningkatan kasus di semua provinsi.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kompas-50891-20260901/kompas-50891-20260901.txt`
    (EN: 2026 ISPA data compared with 2025 show an increase in all provinces.)
  - [V] “Kemenkes mencatat bahwa jumlah kabupaten/kota yang meningkat kasus ISPA di tahun 2026 ini ada sebanyak 63 kabupaten/kota.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kompas-50891-20260901/kompas-50891-20260901.txt`
    (EN: Kemenkes recorded that the number of regencies and cities where ISPA cases rose in 2026 is 63.)
    URL: https://nasional.kompas.com/read/2026/09/01/19004531/kemenkes-ungkap-kasus-ispa-akibat-karhutla-tembus-50891-sejak-juli-agustus
- **#6, spokesperson Widyawati, 10 Sep (InfoPublik, the government news portal).**
  - [V] “berdasarkan pembaruan data per 9 September 2026, terdapat 4.080 kasus ISPA yang tercatat pada hari tersebut. Dari total kumulatif, sebanyak 26.545 kasus terjadi pada kelompok usia 0–5 tahun dan 86.791 kasus pada kelompok usia lebih dari 5 tahun.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/infopublik-113336-20260910/infopublik-113336-20260910.txt`
  - [V] “Selain ISPA, Kemenkes memantau sejumlah gangguan kesehatan yang berkaitan dengan paparan asap karhutla, antara lain pneumonia, asma, serta iritasi mata dan kulit.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/infopublik-113336-20260910/infopublik-113336-20260910.txt`
    (EN: Besides ISPA, Kemenkes monitors pneumonia, asthma, and eye and skin irritation.)
    URL: https://infopublik.id/kategori/bencana/988506/karhutla-berdampak-pada-63-kabupaten-kota-kasus-ispa-capai-113-336
- **#7, Then Suyanti, 22 Sep (RRI; IDN Times; TVRI).**
  - [V] “Kasus ISPA pada wilayah terdampak kebakaran hutan dan lahan ini, kita lihat ada 174.694 kasus ISPA dari Agustus sampai 21 September kemarin. Dan untuk hari ini ada 4.533, jadi yang sisanya sudah sembuh atau sehat kembali,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/rri-174694/rri-174694.txt`
    (EN: ISPA cases in the fire-affected areas: 174,694 from August to 21 September. Today there are 4,533, so the
    rest have recovered.)
  - [V] “Kemenkes menemukan 174.694 kasus ISPA di wilayah terdampak karhutla sejak 18 Agustus 2026 hingga 21 September 2026.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/idntimes-174694/idntimes-174694.txt`
  - [V] “Dari total kasus tersebut, sebanyak 40.363 kasus dialami balita. Data itu diperoleh melalui pemantauan surveilans kesehatan yang dilakukan di wilayah terdampak karhutla.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/tvri-174ribu/tvri-174ribu.txt`
- **#8, Kemenkes Instagram via Detik, 14 Oct.**
  - [V] “Berdasarkan laporan PHEOC Kementerian Kesehatan RI per 11 Oktober 2026 pukul 16.00 WIB, sebanyak 277.075 kasus infeksi saluran pernapasan akut (ISPA) dilaporkan di 63 kabupaten/kota di 7 provinsi terdampak. Adapun kasus ISPA yang dialami oleh balita 0-5 tahun tercatat ada 62.400 kasus.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/detik-277ribu/detik-277ribu.txt`
- **#9, Then Suyanti, 14 Oct (CNN Indonesia).**
  - [V] “Kementerian Kesehatan (Kemenkes) mencatat secara akumulatif pada 18 Agustus-13 Oktober 2026 sebanyak 283.270 orang di tujuh provinsi terpapar penyakit Infeksi Saluran Pernapasan Akut (ISPA) akibat kebakaran hutan dan lahan (karhutla).” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/cnn-283270-20261014/cnn-283270-20261014.txt`
  - [V] “Secara kumulatif ini ada 283.270, dengan kasus terbanyaknya di usia di atas 5 tahun yaitu 219.559 di 7 provinsi, 63 kabupaten kota,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/cnn-283270-20261014/cnn-283270-20261014.txt`
  - [V] “angka paling banyak penderita ISPA itu berasal di Kalimantan Selatan sebanyak 74.636, diikuti Sumatra Selatan dengan sebanyak 74.458 penderita ISPA.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/cnn-283270-20261014/cnn-283270-20261014.txt`
- **#10, Popmama, 16 Oct (secondary).**
  - [V] “Berdasarkan data Kementerian Kesehatan (Kemenkes) hingga Rabu (14/10/2026) pukul 16.00 WIB, tercatat sebanyak 288 ribu kasus ISPA imbas dari kebakaran hutan dan lahan (karhutla).” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/popmama-64913/popmama-64913.txt`
  - [V] “Hingga 14 Oktober 2026, Kemenkes mencatat sebanyak 288.540 ribu kasus ISPA imbas dari kebakaran hutan dan lahan, dan 64.913 balita termasuk di dalamnya.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/popmama-64913/popmama-64913.txt`
- **#11, Kemenkes "update Penanganan Dampak Kesehatan Akibat Karhutla", 17 Oct (Metro TV).**
  - [V] “Total kumulatif kasus ISPA di wilayah terdampak karhutla mencapai 311.363 kasus, dengan 70.239 kasus pada anak berusia di bawah lima tahun dan 49.634 kasus pada kelompok lanjut usia,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/metrotv-311363-20261017/metrotv-311363-20261017.txt`
  - [V] “Kasus ISPA yang tercatat pada 17 Oktober 2026 sebanyak 2.609 kasus, sedangkan pada 16 Oktober 2026 mencapai 3.827 kasus,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/metrotv-311363-20261017/metrotv-311363-20261017.txt`
  - [V] “Karhutla saat ini terjadi di tujuh provinsi yang mencakup 65 kabupaten/kota.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/metrotv-311363-20261017/metrotv-311363-20261017.txt`
  - [V] “data kasus ISPA pada ibu hamil serta penderita asma dan penyakit paru obstruktif kronis (PPOK) masih dalam proses pemisahan data, sehingga belum tercantum angka kumulatif untuk kelompok tersebut.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/metrotv-311363-20261017/metrotv-311363-20261017.txt`
    (EN: data on ISPA among pregnant women and people with asthma or COPD were still being separated, so no
    cumulative figure is given for those groups.) URL: https://www.metrotvnews.com/read/kqYC0VdQ-kasus-ispa-di-wilayah-terdampak-karhutla-tembus-311-ribu
- **#12, the 306,309 release (Mediakompeten, 19 Oct, citing Detik; Databoks, 27 Oct).**
  - [V] “mencapai 306.309 kasus hingga 18 Oktober 2026 pukul 10.00.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/mediakompeten-306309/mediakompeten-306309.txt`
  - [V] “Berdasarkan kelompok usia, sebanyak 77.022 kasus terjadi pada anak-anak berusia 6 hingga 9 tahun. Sementara itu, balita berusia 0 hingga 5 tahun menyumbang 69.015 kasus, sedangkan kelompok lanjut usia (lansia) tercatat mengalami 49.680 kasus.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/mediakompeten-306309/mediakompeten-306309.txt`
  - [V] “Penambahan kasus harian pada 17 Oktober 2026 tercatat sebanyak 2.778 kasus. Angka ini lebih rendah 30 kasus dibandingkan penambahan pada 16 Oktober 2026 yang mencapai 2.808 kasus, berdasarkan data Kemenkes.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/mediakompeten-306309/mediakompeten-306309.txt`
  - [V] “Menurut laporan Kementerian Kesehatan (Kemenkes), terdapat 306.309 kasus infeksi saluran pernapasan akut (ISPA) di wilayah terdampak kebakaran hutan dan lahan (karhutla) di Indonesia sampai 17 Oktober 2026.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/databoks-306ribu-20261027/databoks-306ribu-20261027.txt`
  - [V] “Peningkatan ISPA mulai terlihat pada awal musim kemarau, seiring meningkatnya kewaspadaan karhutla sejak Juli 2026,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/databoks-306ribu-20261027/databoks-306ribu-20261027.txt`
    (EN, Kemenkes as quoted: "The rise in ISPA began to show at the start of the dry season, as fire alertness rose
    from July 2026.")
  - [V] “Anak-anak berusia 5-9 tahun memiliki kasus tertinggi, yakni mencapai 77.022 kasus.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/databoks-306ribu-20261027/databoks-306ribu-20261027.txt`
  - [V] “Kemudian di kelompok lansia ada 49.680 kasus ISPA akibat karhutla, pekerja luar lapangan 181 kasus, penderita asma 22 kasus, dan ibu hamil 4 kasus.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/databoks-306ribu-20261027/databoks-306ribu-20261027.txt`
  - Databoks lists six provinces to 17 October: [V] “Sumatera Selatan: 82.001 kasus” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/databoks-306ribu-20261027/databoks-306ribu-20261027.txt`;
    [V] “Kalimantan Selatan: 78.486 kasus” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/databoks-306ribu-20261027/databoks-306ribu-20261027.txt`;
    [V] “Kalimantan Barat: 55.585 kasus” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/databoks-306ribu-20261027/databoks-306ribu-20261027.txt`;
    [V] “Riau: 36.272 kasus” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/databoks-306ribu-20261027/databoks-306ribu-20261027.txt`;
    [V] “Kalimantan Timur: 27.441 kasus” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/databoks-306ribu-20261027/databoks-306ribu-20261027.txt`;
    [V] “Kalimantan Tengah: 26.524 kasus” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/databoks-306ribu-20261027/databoks-306ribu-20261027.txt`. Jambi is not listed.
- **#13, the 314,124 release (CNA, 21 Oct; CNN Indonesia, 23 Oct, "keterangan resmi").**
  - [V] “Kementerian Kesehatan (Kemenkes) mencatat 314.124 kasus infeksi saluran pernapasan akut (ISPA) secara kumulatif di wilayah terdampak kebakaran hutan dan lahan (karhutla) sepanjang 20 Agustus hingga 20 Oktober 2026.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/cna-314ribu/cna-314ribu.txt`
  - [V] “Data Kemenkes tercatat mencakup 7 provinsi dan 65 kabupaten/kota terdampak karhutla. Sebanyak 243.234 kasus terjadi pada kelompok usia di atas lima tahun, sementara 70.890 kasus dialami anak usia di bawah lima tahun.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/cnn-314ribu-20261023/cnn-314ribu-20261023.txt`
  - [V] “Kemenkes juga mencatat 3.269 kasus ISPA dalam satu hari pada Selasa (20/10) di wilayah terdampak.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/cna-314ribu/cna-314ribu.txt`
  - Provinces: [V] “Sumatra Selatan menjadi provinsi dengan jumlah kasus tertinggi, yakni 82.177 kasus, disusul Kalimantan Selatan sebanyak 78.894 kasus.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/cna-314ribu/cna-314ribu.txt`;
    [V] “Kalimantan Barat berada di posisi berikutnya dengan 55.686 kasus, sedangkan Riau mencatat 36.433 kasus.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/cna-314ribu/cna-314ribu.txt`;
    [V] “Sementara itu, Kalimantan Timur melaporkan 27.688 kasus dan Kalimantan Tengah sebanyak 26.740 kasus.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/cna-314ribu/cna-314ribu.txt`. Jambi again not listed.
  - Other conditions: [V] “Selain ISPA, Kemenkes juga mencatat penyakit lain di wilayah terdampak karhutla. Di antaranya pneumonia, diare akut, penyakit kulit, sakit mata, influenza like-illness, hingga heat stroke.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/cnn-314ribu-20261023/cnn-314ribu-20261023.txt`;
    [V] “Kalimantan Tengah melaporkan 1.400 kasus pneumonia dan 81 kasus ILI, sedangkan Kalimantan Barat mencatat 4.314 kasus diare akut.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/cna-314ribu/cna-314ribu.txt`;
    [V] “Di Riau, tercatat 720 kasus penyakit kulit seperti gatal-gatal dan kudis, 232 kasus gangguan mata yang ditangani puskesmas, serta 52 kasus heat stroke.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/cna-314ribu/cna-314ribu.txt`
- **#14, BNPB release, 22 Oct 19:00 WIB, quoting Then Suyanti.**
  - [V] “Berdasarkan data Kemenkes per 21 Oktober 2026, akumulasi kasus ISPA di wilayah terdampak karhutla telah menembus angka 333.470 kasus, yang dihitung sejak 18 Agustus 2026. Dari total angka tersebut, 258.298 kasus ISPA menimpa warga dengan usia di atas 5 tahun, sedangkan 75.172 kasus pada usia 0 – 5 tahun.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/bnpb-akses-pelayanan-20261022/bnpb-akses-pelayanan-20261022.txt`
    (EN: According to Kemenkes data as of 21 October 2026, cumulative ISPA cases in fire-affected areas passed
    333,470, counted from 18 August 2026; 258,298 in people over 5 and 75,172 in children aged 0–5.)
  - [V] “Sebaran kasus ISPA yang tercatat berada pada 68 kabupaten/kota di 7 provinsi.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/bnpb-akses-pelayanan-20261022/bnpb-akses-pelayanan-20261022.txt`
    URL: https://www.bnpb.go.id/berita/akses-pelayanan-kesehatan-warga-terdampak-asap-karhutla
  - Kompas carries the same release with the director's words: [V] “Sebaran kasus ISPA yang tercatat berada pada 68 kabupaten/kota di 7 provinsi. Lonjakan drastis penderita ISPA ini sejalan dengan pekatnya kabut asap yang mencemari udara,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kompas-333470-20261022/kompas-333470-20261022.txt`
    (EN, Then Suyanti, 22 October 2026: "This sharp rise in ISPA patients is in line with the thickness of the smoke
    polluting the air.")
- **#15, Minister Budi Gunadi Sadikin, 22–23 Oct (RRI).**
  - [V] “Kementerian Kesehatan mencatat kasus harian Infeksi Saluran Pernapasan Akut (ISPA) akibat karhutla turun menjadi sekitar 3.000 kasus, dari sebelumnya 15 ribu kasus.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/rri-turun-oksigen/rri-turun-oksigen.txt`
    No other release gives a daily figure near 15,000; the highest published daily figures are about 4,500.
- **#16, Then Suyanti, 23 Oct (Jawapos).**
  - [V] “Secara kumulatif itu ada 333.470 kasus ISPA, dengan kasus hariannya yang masih menderita ISPA adalah 4.520,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/jawapos-333470-20261023/jawapos-333470-20261023.txt`
    (EN: cumulatively 333,470 ISPA cases, with daily cases of people still ill with ISPA at 4,520.)
  - The same-period comparison with 2025, given only in words:
    [V] “Then menjelaskan, perkembangan kasus ISPA di tujuh wilayah terdampak karhutla menunjukkan tren yang berbeda jika dibandingkan dengan periode yang sama tahun lalu.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/jawapos-333470-20261023/jawapos-333470-20261023.txt`;
    [V] “Kalimantan Barat mulai mencatat penurunan, sedangkan Kalimantan Selatan dan Kalimantan Tengah masih mengalami peningkatan meskipun terdapat tren penurunan.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/jawapos-333470-20261023/jawapos-333470-20261023.txt`;
    [V] “Sementara itu, kasus ISPA di Kalimantan Timur relatif setara dengan tahun lalu. Adapun Sumatera Selatan dan Riau mencatat kasus yang lebih tinggi dibandingkan periode yang sama tahun sebelumnya, sedangkan tren di Jambi disebut relatif sama dengan tahun lalu.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/jawapos-333470-20261023/jawapos-333470-20261023.txt`
    (EN: compared with the same period last year, West Kalimantan has started to fall; South and Central Kalimantan
    are still rising; East Kalimantan is about level with last year; South Sumatra and Riau are higher; Jambi about
    the same.)
- **#17, Kontan, 24 Oct.** [V] “Kementerian Kesehatan (Kemenkes) mencatat akumulasi kasus infeksi saluran pernapasan akut (ISPA) di wilayah terdampak kebakaran hutan dan lahan (karhutla) mencapai 333.470 kasus per 21 Oktober 2026. Kasus tersebut tersebar di 68 kabupaten dan kota di tujuh provinsi terdampak kabut asap.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kontan-insight-333470/kontan-insight-333470.txt`
- **#18, BKPK (Kemenkes policy agency), media analysis for 19–23 Oct, posted 28 Oct.** [V] “Isu didominasi Pilar 3 Ketahanan Kesehatan (73,8%), terutama kebakaran hutan dan lahan (Karhutla), dengan 333.470 kasus ISPA dan 75.172 balita terdampak.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/bkpk-isu-40040/bkpk-isu-40040.txt`

Headline-only items not retrieved: Media Indonesia, "Kemenkes Kasus ISPA 2026 Tembus 400 Ribu per Minggu akibat
Karhutla" [T] (refused our fetch, then asked for payment); Tirto, "Sebaran Kasus ISPA akibat Karhutla di 7 Provinsi di
Indonesia" [T] (refused). Antara items were not fetched (rules).

**Kemenkes's own caution about its numbers** (BKPK essay, 6 September):
[V] “Kita juga perlu berhati-hati membaca angka kasus. Angka dalam situation report dan angka yang diberitakan setelahnya dapat berbeda karena periode dan cakupan pelaporan tidak sama.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/bkpk-saat-asap-datang/bkpk-saat-asap-datang.txt`
(EN: We must be careful reading case numbers. Numbers in the situation report and numbers reported afterwards can
differ because the reporting period and coverage are not the same.)
URL: https://www.badankebijakan.kemkes.go.id/karhutla-di-indonesia-saat-asap-datang-kita-siap/

**The request for a same-period baseline** (Arzeti Bilbina, Komisi IX DPR, 16 October):
[V] “Kemenkes harus membuka data pembanding kasus ISPA periode yang sama tahun lalu. Data tersebut diperlukan untuk mengukur lonjakan kasus secara objektif dan menilai apakah kriteria KLB telah terpenuhi,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/rmol-283ribu-20261016/rmol-283ribu-20261016.txt`
(EN: Kemenkes must open comparison data on ISPA for the same period last year; it is needed to measure the surge
objectively and to judge whether outbreak criteria are met.)

**Local counts that sit beside the national series (Central Kalimantan).**
- Palangka Raya city health office, 20 October: [V] “Dinas Kesehatan setempat mencatat jumlah kasus naik dari 10.233 menjadi 11.276 kasus sejak Juni 2026.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/rcti-palangka-11276/rcti-palangka-11276.txt`;
  [V] “Yang banyak itu di bulan Agustus, yaitu 3.104 kasus. Kalau Oktober sampai kemarin ada 1.743 kasus,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/rcti-palangka-11276/rcti-palangka-11276.txt`
  (EN: the most was August, 3,104 cases; October to yesterday, 1,743.) This is a monthly city series from June 2026.
- One puskesmas in the same city, 16 October: [V] “Puskesmas Pahandut mencatat 975 kasus infeksi saluran pernapasan akut (ISPA) selama Agustus hingga Oktober 2026, dengan jumlah tertinggi terjadi pada September.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/rcti-palangka-975/rcti-palangka-975.txt`
- The provincial referral hospital, as reported by Kemenkes after the minister's visit on 23 October: [V] “Berdasarkan laporan pihak rumah sakit, jumlah pasien meningkat hingga tiga kali lipat.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-palangkaraya/kemkes-palangkaraya.txt`
  (EN: according to the hospital, patient numbers rose up to threefold.) No baseline period is stated.

### 2.2 What the 2026 count is

- **Reporting system.** Kemenkes names three pieces: SKDR "monitoring daily disease trends" (26 August, above), a
  PHEOC report (11 October, above) and a situation report (27 August, above). TVRI's report says the data came from
  health surveillance in the affected areas. A daily coordination meeting with provincial and district health offices
  ran from at least 17 October:
  [V] “Pertemuan harian ini bertujuan memperkuat koordinasi pusat dan daerah dalam memetakan kondisi terkini masyarakat di lapangan sekaligus memastikan bantuan medis tiba tepat waktu dan tepat sasaran.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-tambahan-masker/kemkes-tambahan-masker.txt`
  No release names the facilities that report (puskesmas only, or also hospitals and posko), and no public dashboard
  exists: the Health Crisis Centre's EOC page redirects to a login and its monitoring list returns HTTP 401 (Seen).
  A legislator asked on 31 August for a dedicated daily surveillance by sub-district and age group:
  [V] “Puskesmas dan rumah sakit harus melaporkan kasus ISPA, asma, pneumonia, iritasi mata, gangguan kulit, serta perburukan penyakit jantung dan paru berdasarkan kecamatan dan kelompok usia,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/metrotv-lapor-usia/metrotv-lapor-usia.txt`
  Age groups beyond under-five and over-five appear only from 17 October (#11, #12), and some groups were "still
  being separated" then. The reporting format changed during the season.
- **Start date.** "Since July" (1 September), "since 18 August" (21 September, 13 October, 21 October), "20 August"
  (the 314,124 release), 1 January (West Kalimantan's 165,747). Because they start on different days, the
  cumulative counts are not one series: 13,449 on 27 August, 50,891 ("since July") on 1 September and 113,336 on
  9 September come with daily figures of 4,082, 451 and 4,080, which do not chain into one running total. On 17 October two different cumulatives (311,363 and 306,309) were
  published for the same day.
- **All ISPA, not smoke-linked ISPA.** Kemenkes's releases count ISPA "in fire-affected areas"; none says a
  clinician linked a case to smoke. The counts include ISPA that would have occurred anyway.
- **Which regencies.** 37 regencies "directly exposed" (21 August); 63 regencies (27 August to 14 October), which
  on 1 September were described as the regencies where ISPA rose in 2026 (selection on the outcome); 65 (17 and 20
  October); 68 (21 October). No list was found. Seven provinces are named in every release, but the province
  breakdowns of 17 and 20 October list six and leave out Jambi.
- **What the daily figure means.** "Recorded that day" (9 September, 17 October) or "still ill" (22 September,
  23 October). The daily figures for 16–17 October differ between two outlets citing Kemenkes (3,827 and 2,609 against
  2,808 and 2,778).
- **Other conditions are counted.** Pneumonia, acute diarrhoea, skin disease, eye disease, ILI and heat stroke
  (#13), with provincial examples only. The minister ordered medicines "khususnya untuk penanganan ISPA dan diare"
  (17 October): [V] “Seluruh Puskesmas di wilayah terdampak wajib membuka layanan rumah oksigen dan menjamin ketersediaan obat-obatan, khususnya untuk penanganan ISPA dan diare,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-tambahan-masker/kemkes-tambahan-masker.txt`
  This matters for using diarrhoea as a control illness (Section 4).
- **A concurrent epidemic.** BKPK's media analysis for 18–23 September notes influenza A alongside the smoke:
  [V] “terutama karena penanganan ISPA akibat kebakaran hutan dan lahan (174.694 kasus di 7 provinsi) serta kewaspadaan Influenza A (H3N2 subclade K) di 13 provinsi.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/bkpk-isu-40040/bkpk-isu-40040.txt`
  (EN: ... and alertness to influenza A (H3N2 subclade K) in 13 provinces.)

### 2.3 Earlier seasons

**2015.**
- BNPB, 6 November 2015 (Sutopo Purwo Nugroho, via Kompas):
  [V] “Untuk ISPA, jumlah total penderita mencapai 556.945 jiwa, yang tersebar di Sumatera dan Kalimantan,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kompas-2015-556945/kompas-2015-556945.txt`
  [V] “Rincian mereka yang terkena ISPA, yakni sebanyak 81.958 penderita di Riau. Jumlah tersebut terdiri dari 1.307 penderita pneumonia, dan 3.764 menderita asma.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kompas-2015-556945/kompas-2015-556945.txt`
  (EN: Riau's 81,958 included 1,307 pneumonia and 3,764 asthma patients: a different definition from the others.)
  [V] “Kemudian, di Jambi sebanyak 151.839 penderita, dan Sumatera Selatan sebanyak 115.484 penderita.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kompas-2015-556945/kompas-2015-556945.txt`
  [V] “Sedangkan di Kalimantan Barat mencapai 46.672 jiwa, Kalimantan Tengah 62.963 jiwa, dan Kalimantan Selatan mencapai 98.029 penderita.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kompas-2015-556945/kompas-2015-556945.txt`
  URL: https://nasional.kompas.com/read/2015/11/06/12233971/556.945.Orang.Kena.ISPA.Dampak.Kabut.Asap
- BNPB, late October 2015 (Tempo; fetch refused): 503,874 ISPA cases in six provinces, counted from 1 July to
  23 October 2015, with an undercount warning that people who treated themselves were not recorded [S].
- Kemenkes, 8 October 2015 (Minister Nila Moeloek): [V] “Menkes mengatakan terjadi peningkatan kasus ISPA dengan rata-rata sebesar 15-20% di beberapa provinsi, antara lain Riau, Jambi, Sumatera Selatan, Kalimantan Barat, Kalimantan Selatan dan Kalimantan Tengah.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-old-penanggulangan-darurat-kabut-a/kemkes-old-penanggulangan-darurat-kabut-a.txt`
  (EN: ISPA rose by an average of 15–20% in several provinces. No baseline is stated.)
- Kemenkes, 15 October 2015, summarising earlier research: [V] “terjadi peningkatan kasus ISPA sebesar 1,8 sampai 3,8 kali pada daerah yang terkena bencana asap kebakaran periode yang sama pada tahun sebelumnya dan terjadi peningkatan ISPA sebesar 12% (setiap kenaikan PM 10 dari 50 ug/m3 menjadi 150 ug/m3).” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-old-tanggap-darurat-terhadap-kabut/kemkes-old-tanggap-darurat-terhadap-kabut.txt`
  (EN: ISPA rose 1.8 to 3.8 times in smoke-hit areas against the same period of the previous year, and 12% per rise
  in PM10 from 50 to 150 µg/m³.) The 12% figure matches Singapore's 1997 result for upper respiratory illness
  (Emmanuel 2000, below); the 1.8–3.8 times figure has no named study.
- Kemenkes on Riau, 18 September 2015 (Achmad Yurianto): [V] “Sebagaimana diketahui sejak 1 Maret 2015 sampai dengan saat ini terjadi bencana kabut asap di Provinsi Riau.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-old-penanggulangan-kabut-asap-di-p/kemkes-old-penanggulangan-kabut-asap-di-p.txt`;
  [V] “Sedangkan data sampai tanggal 17 September mengenai jumlah penduduk yang menderita penyakit sebanyak 31.518 jiwa terdiri dari ; ISPA sebanyak 25.834 jiwa, iritasi kulit 2.246 jiwa, iritasi mata 1.656 jiwa dan pneumonia sebanyak 538 jiwa.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-old-penanggulangan-kabut-asap-di-p/kemkes-old-penanggulangan-kabut-asap-di-p.txt`

**2019.**
- BNPB, 23 September 2019 (Agus Wibowo; Kompas, VOA Indonesia):
  [V] “Posisi jumlah penderita ISPA ini angka penjumlahan, kita bisa lihat akumulatif Februari sampai September 919.516 orang,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kompas-2019-919516/kompas-2019-919516.txt`
  (EN: this ISPA figure is a sum; cumulatively February to September, 919,516 people.)
  [V] “Agus mengatakan berdasarkan data dari Kementerian Kesehatan, di Riau selama Februari-September 2019 terdapat 275.793 orang mengalami ISPA, Jambi selama Juli-Agustus sebanyak 63.554 penderita ISPA, Sumatera Selatan selama Maret-September sebanyak 291.807 penderita ISPA, Kalimantan Barat selama Februari-September sebanyak 180.695 penderita ISPA, Kalimantan Tengah selama Mei-September sebanyak 40.374 penderita ISPA, dan Kalimantan Selatan selama Juni-September sebanyak 67.293 penderita ISPA.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/voa-2019-919ribu/voa-2019-919ribu.txt`
  Six provinces, six different windows. The same briefing named a person who died; that line is not quoted here.
- Kemenkes, 15 September 2019: [V] “Data Pusat Krisis Kesehatan Kemenkes hari ini, penderita ISPA di Riau pada 1-15 September 2019 mencapai 15.346 orang, di Jambi selama Juli-Agustus mencapai 15.047 orang, Sumatera Selatan dari Maret-September tertinggi ada di Palembang dengan jumlah 76.236 orang.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-old-korban-karhutla-diminta-manfaa/kemkes-old-korban-karhutla-diminta-manfaa.txt`
  Note: Kemenkes's Jambi figure for July–August (15,047) differs from BNPB's for the same window eight days later
  (63,554).
- Kemenkes on Riau, 15 August 2019: [V] “Berdasarkan laporan kunjungan pasien pada Senin (12/8), jumlah pasien yang mengeluhkan ISPA sebanyak 9.630 orang, yang berasal dari 12 kabupaten/kota” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-old-hindarkan-korban-karhutla-gang/kemkes-old-hindarkan-korban-karhutla-gang.txt`

**2023.** No national Kemenkes smoke series was found. City and provincial health offices published monthly or
weekly figures:
- Palembang, 5 September 2023: [V] “Sebanyak 12.286 warga di Kota Palembang, Sumatra Selatan (Sumsel), terpapar Infeksi Saluran Pernafasan Akut (ISPA) akibat kualitas udara buruk. Jumlah itu tercatat selama periode Agustus 2023.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/medcom-2023-palembang-12286/medcom-2023-palembang-12286.txt`;
  [V] “Jumlah ini meningkat cukup signifikan jika dibandingkan periode Juli 2023 dengan 8.653 penderita,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/medcom-2023-palembang-12286/medcom-2023-palembang-12286.txt`
- The same city office, as reported three weeks later: [V] “Berdasarkan data Dinas Kesehatan Kota Palembang, dari Agustus hingga pekan pertama September 2023, kasus Infeksi Saluran Pernapasan Akut [ISPA] di Kota Palembang mencapai 4.325 kasus.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/mongabay-2023-palembang/mongabay-2023-palembang.txt`
  The two figures from one office cannot both describe all ISPA in August.
- South Sumatra, 18 October 2023 (Trisnawarman, head of the provincial health office): [V] “Trisnawarman mengatakan kasus ISPA di Sumsel pada pekan ketiga Oktober ini mencapai 31.816 kasus. Angka kasus ISPA tertinggi di Palembang mencapai 3 ribu lebih per pekan” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/medcom-2023-sumsel-posko/medcom-2023-sumsel-posko.txt`
- South Kalimantan (Databoks, 13 September 2023): [V] “Based on data from the South Kalimantan Provincial Health Office (Dinkes), there were 189,111 cases of acute respiratory infection (ARI) experienced by residents of South Kalimantan during January-September 2023.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/databoks-2023-kalsel-189111/databoks-2023-kalsel-189111.txt`
- Kota Jambi monthly ISPA for July–September 2023 and a January–September comparison with 2022 appear in a search
  summary of an Antara report (not fetched under the rules) [S].
- SKDR's own note on 2023 pneumonia (weekly report for week 46 of 2025): [V] “Tahun 2023 mengalami kenaikan di M34 dikarenakan elnino.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/skdr-weekly-m46-2025/skdr-weekly-m46-2025.txt`
  (EN: 2023 rose in week 34 because of El Niño.)

**1997.**
- UN DHA situation report, 18 December 1997: [V] “Indonesian health officials estimate that the health of some 20 million of the country's people has suffered over the course of the past few months. The Ministry of Health is in the process of compiling statistics related to the number of reported cases of upper respiratory tract infections from August until November 1997.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/reliefweb-1997-sitrep8/reliefweb-1997-sitrep8.txt`;
  [V] “The Singapore Ministry of Health reports that the number of respiratory, skin and eye ailments rose nearly 14 percent from August to October 1997.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/reliefweb-1997-sitrep8/reliefweb-1997-sitrep8.txt`
- A widely repeated count of "1,446,120 cases of acute respiratory infection", with 298,125 asthma and 58,095
  bronchitis cases and 527 haze-related deaths, appears in a search snippet attributed to a study abstract [S].
  Its original (probably Indonesia's Ministry of Health, via WHO's 1998 background papers) could not be retrieved:
  WHO's old docstore path returns 404 and the IRIS copy 403 (Seen). Do not use it on a page. A review attributes a
  different total (about 1.8 million among 12.36 million people exposed in eight provinces) to Aditama (2000) [S].
- Aditama (2000), Respirology, on how the Indonesian 1997 data were gathered: [V] “Data were collected from personal reports from pulmonologists working in the area as well as from province/district health offices and hospitals.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/pubmed-aditama-2000/pubmed-aditama-2000.txt`
- Kunii et al. (2002), a survey of 543 people: [V] “More than 90% of the respondents had respiratory symptoms, and elderly individuals suffered a serious deterioration of overall health.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/pubmed-kunii-2002/pubmed-kunii-2002.txt`
- Frankenberg, McKee and Thomas (2005), adults in the Indonesian Family Life Survey: [V] “Between 1993 and 1997, individuals who were exposed to haze experienced greater increases in difficulty with activities of daily living than did their counterparts in nonhaze areas.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/pubmed-frankenberg-2005/pubmed-frankenberg-2005.txt`
- Children: see Section 2.6. Malaysia 1997 (Sastry 2002; Mott et al. 2005): see Section 2.8.

### 2.4 Ordinary ISPA: what a baseline can be built from

- **SKDR, the weekly system.**
  [V] “SKDR (Sistem Kewaspadaan Dini dan Respons) adalah sistem yang dikembangkan sejak tahun 2009 oleh Kementerian Kesehatan bekerja sama dengan World Health Organization (WHO) dan Centers for Disease Control and Prevention (CDC) untuk memantau 24 penyakit potensial KLB/wabah secara mingguan.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/skdr-tentang/skdr-tentang.txt`
  ISPA is new in it. From the weekly report for week 2 of 2026:
  [V] “Pelaporan kasus ISPA mulai dilaporkan melalui IBS SKDR pada tahun 2025” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/skdr-weekly-m2-2026/skdr-weekly-m2-2026.txt`
  (EN: ISPA cases began to be reported through SKDR's indicator-based surveillance in 2025.)
  [V] “Peningkatan kasus ISPA terjadi saat musim hujan atau musim dingin, saat suhu lebih rendah dan kelembapan tinggi” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/skdr-weekly-m46-2025/skdr-weekly-m46-2025.txt`
  (EN: ISPA rises in the rainy or cold season, when temperatures are lower and humidity high.) The smoke season is
  the dry season, so ISPA's ordinary seasonal low and the smoke overlap.
  Reporting grew: [V] “Peningkatan pada awal 2025 terjadi karena adanya peningkatan kapasitas unit pelapor dalam melaporkan penyakit.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/skdr-weekly-m46-2025/skdr-weekly-m46-2025.txt`
  (EN, on pneumonia: the rise in early 2025 came from more reporting capacity among reporting units.) And for 2026,
  on hand, foot and mouth disease: [V] “Awal tahun 2026 menunjukkan lonjakan signifikan, dimungkinkan karena adanya penambahan jumlah unit pelapor di SKDR” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/skdr-weekly-m2-2026/skdr-weekly-m2-2026.plain.txt`
  (EN: early 2026 shows a significant jump, possibly because reporting units were added to SKDR.) And 2025 itself was
  not quiet for pneumonia: [V] “Secara nasional mengalami peningkatan dari M-29 sampai dengan” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/skdr-weekly-m46-2025/skdr-weekly-m46-2025.txt`
  (the sentence continues "M-36 tahun 2025": nationally pneumonia rose from week 29 to week 36 of 2025, i.e.
  mid-July to early September 2025.)
  National weekly ISPA totals have been quoted from these reports by a third-party compilation (citing GoodStats):
  [V] “Total nasional 14.088.945 laporan hingga minggu epidemiologi ke-38 tahun 2026.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/github-ispa2026-sources/github-ispa2026-sources.txt`
  with "more than 400,000" a week in weeks 27–31 and "about 420,000" in weeks 32–37 (same file; unverified against
  the reports).
- **The 2025 alert circular.** Kemenkes's Surat Edaran PM.03.01/C/28/2025 (signed electronically, January 2025):
  [V] “Di Indonesia, ISPA terjadi sepanjang tahun, namun pada awal, pertengah dan akhir tahun biasanya mulai terjadi peningkatan karena adanya musim hujan dan pergantian musim.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-se-ispa-add3/kemkes-se-ispa-add3.txt`
  [V] “Berdasarkan laporan rutin ISPA di Indonesia tahun 2024, tren ISPA tidak menunjukkan peningkatan kasus yang signifikan.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-se-ispa-add3/kemkes-se-ispa-add3.txt`
  (EN: ISPA occurs all year, usually rising at the start, middle and end of the year with the rains and the change of
  season; routine ISPA reports for 2024 showed no significant rise.) The circular also asks health offices to raise
  ISPA reporting through the routine ISPA reports and SKDR: a second, older system ("laporan rutin ISPA") exists, but
  it is not published.
- **Kemenkes's yearly health profile.** Profil Kesehatan Indonesia gives under-five pneumonia found, by province,
  age and sex, each year (Appendix 58 in the 2024 edition) and diarrhoea served by province (Appendix 61). It has no
  ISPA table. Two breaks: [V] “Sejak tahun 2015 terdapat perubahan angka perkiraan kasus dari 10% menjadi 3,55%, hal tersebut yang menyebabkan pada tahun 2015 cakupannya tinggi.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/profil-kesehatan-2024/profil-kesehatan-2024.plain.txt`
  (EN: since 2015 the estimated number of cases changed from 10% to 3.55% [of under-fives], which is why 2015's
  coverage is high.) And: [V] “Penurunan yang cukup signifikan terlihat pada tahun 2020-2021 jika dibandingkan dengan cakupan 5 tahun terakhir, penurunan ini disebabkan dampak dari pandemi COVID-19” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/profil-kesehatan-2024/profil-kesehatan-2024.plain.txt`
  Counts (not coverage percentages) should be used, and 2020–2021 treated as broken years.
- **Household surveys: definition and fieldwork.**
  - Riskesdas 2013: [V] “Pelaksanaan pengumpulan data Riskesdas 2013 dilakukan pada bulan Mei-Juni 2013” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2013-nasional/riskesdas2013-nasional.txt`;
    [V] “Period prevalence ISPA dihitung dalam kurun waktu 1 bulan terakhir.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2013-nasional/riskesdas2013-nasional.txt`.
    Haze from fires reached Singapore in the week before 25 June 2013 (MOH statement, Section 2.5), inside this
    fieldwork window. Which Indonesian provinces had smoke during their interviews is for the exposure track to
    check; any that did may carry smoke in their 2013 prevalence.
  - Riskesdas 2018: [V] “data dilaksanakan Tahun 2018 yang diintegrasikan dengan pelaksanaan Susenas Maret 2018 oleh BPS” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`.
    A secondary source gives March–May 2018 [S]. No smoke season.
    Definition (Central Kalimantan report): [V] “ISPA ditanyakan pada semua responden semua umur dalam kurun waktu 1 bulan sebelum enumerasi.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-kalteng/riskesdas2018-kalteng.txt`
  - SKI 2023: enumerators in Central Java were trained until 8 August 2023: [V] “telah dilaksanakan Workshop Enumerator SKI 2023 selama 9 hari sejak tanggal 31 Juli s.d 8 Agustus 2023” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/dinkes-jateng-ski2023/dinkes-jateng-ski2023.txt`.
    A secondary study states fieldwork in "August and September 2023" [S]. The official English report (964 pages,
    saved) states no fieldwork months; interview dates would come only from the microdata. SKI's ISPA question uses the same
    one-month recall: [V] “Infeksi Saluran Pernapasan Akut (ISPA) ditanyakan pada semua responden semua umur dalam kurun waktu 1 (satu) bulan sebelum pengumpulan data” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-faq/ski2023-faq.txt`.
    SKI's own headline on children: [V] “Prevalensi ISPA pada balita meningkat hampir 3 kali lipat dibandingkan dengan hasil Riskesdas tahun 2018 (ISPA: 12,8% menjadi 34,2%)” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-faq/ski2023-faq.txt`.
    The FAQ does not attribute this to smoke, and SKI 2023 was not tied to Susenas: [V] “SKI 2023 tidak terintegrasi dengan Susenas seperti Riskesdas 2018.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-faq/ski2023-faq.txt`
- **Published survey figures by province** (smoke provinces and Papua or South Papua; D = diagnosed by a health
  worker in the last month; D/G = diagnosed or with symptoms; the rows are copied as printed, so decimal commas are
  Indonesian and decimal points English). These are survey prevalences, not clinic counts. Levels should not be
  set against each other across the three surveys without each report's method notes. The SKI 2023 English report
  (964 pages, saved) was searched for fieldwork months and gives none.
  - **Riskesdas 2013, Tabel 6.1 (period prevalence ISPA D, D/G; pneumonia columns follow), all ages:**
    [V] “Riau 10,9 17,1 0,1 0,9 1,0 2,1” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2013-dalam-angka/riskesdas2013-dalam-angka.txt`
    [V] “Jambi 9,8 17,0 0,1 0,9 1,7 3,1” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2013-dalam-angka/riskesdas2013-dalam-angka.txt`
    [V] “Sumatera Selatan 11,3 20,2 0,1 0,9 0,9 2,4” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2013-dalam-angka/riskesdas2013-dalam-angka.txt`
    [V] “Kalimantan Barat 11,1 18,2 0,1 1,1 1,1 2,7” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2013-dalam-angka/riskesdas2013-dalam-angka.txt`
    [V] “Kalimantan Tengah 14,3 25,0 0,2 2,0 1,4 4,4” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2013-dalam-angka/riskesdas2013-dalam-angka.txt`
    [V] “Kalimantan Selatan 10,6 26,7 0,1 2,4 1,1 4,8” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2013-dalam-angka/riskesdas2013-dalam-angka.txt`
    [V] “Kalimantan Timur 14,8 22,7 0,2 1,0 1,2 3,0” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2013-dalam-angka/riskesdas2013-dalam-angka.txt`
    [V] “Papua 17,2 33,1 0,5 2,6 2,9 8,2” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2013-dalam-angka/riskesdas2013-dalam-angka.txt`
    [V] “Indonesia 13,8 25,0 0,2 1,8 1,6 4,5” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2013-dalam-angka/riskesdas2013-dalam-angka.txt`
  - **Riskesdas 2018, Tabel 5.1.1 (ISPA D, 95% CI, D/G, 95% CI, weighted N), all ages:**
    [V] “Riau 2,2 1,9-2,6 7,1 6,6-7,7 26.085” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Jambi 3,2 2,7-3,8 5,5 4,9-6,2 13.692” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Sumatera Selatan 3,5 3,1-4,0 6,9 6,4-7,5 32.126” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Kalimantan Barat 3,2 2,8-3,6 8,4 7,8-9,0 19.190” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Kalimantan Tengah 6,2 5,5-7,0 8,9 8,1-9,7 10.189” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Kalimantan Selatan 2,3 1,9-2,7 7,1 6,6-7,7 16.043” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Kalimantan Timur 3,8 3,2-4,6 8,1 7,3-9,1 13.977” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Papua 10,5 9,5-11,7 13,1 12-14,3 12.736” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “INDONESIA 4,4 4,3-4,5 9,3 9,2-9,4 1.017.290” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
  - **Riskesdas 2018, Tabel 5.1.3 (same columns), children under five:**
    [V] “Riau 3,2 2,4-4,3 7,3 6,2-8,7 2.813” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Jambi 5,0 3,8-6,4 7,3 6,0-8,9 1.279” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Sumatera Selatan 5,5 4,5-6,7 8,6 7,3-10,0 3.079” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Kalimantan Barat 5,5 4,4-6,9 9,7 8,3-11,4 1.928” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Kalimantan Tengah 11,8 9,9-13,9 15,1 12,9-17,5 1.000” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Kalimantan Selatan 3,3 2,6-4,3 7,2 6,0-8,6 1.563” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Kalimantan Timur 6,5 4,9-8,7 10,8 8,8-13,3 1.368” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “Papua 11,9 10,1-14,1 14,0 12,1-16,3 1.302” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
    [V] “INDONESIA 7,8 7,5-8,2 12,8 12,5-13,2 93.620” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/riskesdas2018-nasional/riskesdas2018-nasional.txt`
  - **SKI 2023, Table 6.6 (ARI D, 95% CI, D/G, 95% CI, weighted N), all ages:**
    [V] “Riau 0.8 0.6 - 1.0 13.6 12.5 - 14.7 20,925” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “Jambi 0.9 0.7 - 1.1 14.1 12.9 - 15.5 11,588” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “South Sumatra 1.7 1.4 - 2.0 16.8 15.8 - 17.9 27,532” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “West Kalimantan 1.0 0.8 - 1.3 18.7 17.3 - 20.1 17,713” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “Central Kalimantan 1.3 1.1 - 1.6 15.4 13.8 - 17.0 8,737” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “South Kalimantan 0.7 0.6 - 0.9 16.7 15.6 - 17.9 13,299” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “East Kalimantan 1.3 1.1 - 1.7 21.5 19.9 - 23.1 12,360” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “South Papua 3.6 2.9 - 4.6 27.7 24.5 - 31.2 1,684” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “INDONESIA 2.2 2.1 - 2.3 23.5 23.3 - 23.8 877,531” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
  - **SKI 2023, Table 6.8 (same columns), children under five:**
    [V] “Riau 1.4 0.9 – 2.0 19.4 17.3 - 21.6 2,290” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “Jambi 1.5 0.9 - 2.4 18.8 16.5 - 21.4 1,229” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “South Sumatra 3.8 2.8 - 5.1 25.4 23.1 - 27.8 2,856” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “West Kalimantan 1.88 1.2 - 2.9 23.8 21.2 - 26.5 1,892” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “Central Kalimantan 1.50 1.0 - 2.3 18.4 15.8 - 21.4 923” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “South Kalimantan 1.87 1.3 - 2.7 24.8 22.4 - 27.4 1,389” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “East Kalimantan 3.01 2.1 - 4.3 33.5 30.4 - 36.9 1,247” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “South Papua 5.8 3.9 - 8.7 37.7 32.2 - 43.6 288” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
    [V] “INDONESIA 4.8 4.6 - 5.1 34.2 33.6 - 34.8 86,364” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/ski2023-english/ski2023-english.txt`
- **Open-data portals and BPS: nothing usable.** No ISPA dataset on the Kalimantan Barat and Kalimantan Timur CKAN
  portals; Palembang's portal returns zero; the other regional portals refused or did not answer; the national
  catalogue's API host no longer resolves; BPS's API holds no "ISPA", "penyakit" or "pneumonia" static table for the
  smoke provinces (Seen). The provincial "Dalam Angka" yearbooks were not checked page by page; where they have a
  health chapter it is annual.
- **City offices in the press** (Palangka Raya 2026 monthly from June; Palembang 2023 monthly) are the only monthly
  local series found, and their figures are not consistent from one report to the next (2023 Palembang above).

### 2.5 How fast clinics fill when smoke arrives (Q4): published evidence

- **Singapore, 2026.** A nationwide study of 74,839 asthma and COPD emergency visits (JAMA Network Open, published
  28 September 2026, Duke-NUS, SGH and others) found the effect concentrated in the two days after PM2.5 rose: a 4.4%
  cumulative increase over lag 0–2 days for asthma visits [S]. The Straits Times' account, as carried by The Star:
  [V] “The study had linked small spikes in fine-particle air pollution to an increase in emergency department visits in Singapore for asthma and chronic respiratory disease just a few days later.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/thestar-2026-10-16-sg-12days/thestar-2026-10-16-sg-12days.txt`;
  and ST/Yahoo: [V] “The study published on Sept 28 found that for every 10 microgram per cubic m increase in pollutant PM2.5 above a reference level, emergency visits for asthma and lung disease increased by 3.2% over the following two days.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/yahoo-2026-small-uptick/yahoo-2026-small-uptick.txt`
  The 3.2% (press) and 4.4% (abstract summary, [S]) refer to different outcomes; the paper itself was not retrieved.
- **Central Kalimantan puskesmas, 2015–2019** (Phung et al., International Journal of Epidemiology, 2025):
  [V] “A space-time-stratified case-crossover design was used through a conditional quasi-Poisson regression model to examine the effects of haze vs. non-haze days in each subdivision, with lags of up to five days” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/pubmed-ckalteng-clinic-visits/pubmed-ckalteng-clinic-visits.txt`;
  [V] “There was a 36.6% (95% confidence interval: 10.2%, 69.3%) and 74.4% (18.9%, 164.6%) increased risk of respiratory visits in Pulang Pisau Regency during haze and fire haze, respectively.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/pubmed-ckalteng-clinic-visits/pubmed-ckalteng-clinic-visits.txt`;
  [V] “Our findings suggest inconclusive effects of haze on respiratory visits to primary healthcare centers, although they appeared to be prominent in the area mainly dominated by fire haze.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/pubmed-ckalteng-clinic-visits/pubmed-ckalteng-clinic-visits.txt`
- **Singapore, 2010–mid-2016, the same polyclinic series this case would use** (Sheldon and Sankaran, American
  Economic Review P&P, 2017): [V] “We find that a one standard deviation increase in the Indonesian fire radiative power increases Singaporean pollution by 1.4 standard deviations and causes a 0.7 standard deviation increase in polyclinic attendance for each of the illnesses examined in this paper.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/repec-sheldon-sankaran-2017/repec-sheldon-sankaran-2017.txt`
  (the illnesses: acute upper respiratory tract infections and acute conjunctivitis.)
- **Singapore, 1997** (Emmanuel 2000, Respirology): [V] “Findings from the health impact of the haze showed that there was a 30% increase in outpatient attendance for haze-related conditions. An increase in PM10 levels from 50 microg/m3 to 150 microg/m3 was significantly associated with increases of 12% of upper respiratory tract illness, 19% asthma and 26% rhinitis.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/pubmed-emmanuel-2000/pubmed-emmanuel-2000.txt`;
  [V] “There was no significant increase in hospital admissions or in mortality.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/pubmed-emmanuel-2000/pubmed-emmanuel-2000.txt`
- **Singapore, June 2013** (MOH statement, 25 June 2013): total attendances fell while haze-related cases rose.
  [V] “There’s been a drop in the number of people turning up at hospital emergency departments (ED) and polyclinics for all conditions, despite an increase in cases with respiratory or eye conditions due to the haze.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/moh-statement-2013-06-25/moh-statement-2013-06-25.txt`;
  [V] “Last week, ED attendances across the island fell 3.1%, while polyclinic attendances dropped 1.9% compared to the previous week.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/moh-statement-2013-06-25/moh-statement-2013-06-25.txt`;
  [V] “This was despite an increase of 546 cases with respiratory or eye conditions due to the haze from the previous week’s tally of 3,307.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/moh-statement-2013-06-25/moh-statement-2013-06-25.txt`
- **Indonesia, 2015, national insurance claims** (Sambodo et al., Environmental Health, 2024): BPJS Kesehatan
  records for 203 districts in Sumatra and Kalimantan, January 2015–April 2016.
  [V] “We find little effects for adults. For young children we estimate positive effects for care related to respiratory problems in primary health care facilities in urban areas. Hospital care visits in general, on the other hand, are negatively affected in rural areas.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/pubmed-2015-fires-healthcare-use/pubmed-2015-fires-healthcare-use.txt`;
  [V] “We argue that these patterns arise because accessibility of care during fires is more restricted for rural than for urban areas.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/pubmed-2015-fires-healthcare-use/pubmed-2015-fires-healthcare-use.txt`
- **Malaysia, 1997, a forecast baseline** (Mott et al. 2005, Kuching): [V] “we used Holt-Winters time-series analyses to determine whether the total number of monthly hospitalizations during the forest fire period (August 1 to October 31, 1997), or post-fire period (November 1, 1997 to December 31, 1997) exceeded forecasted estimates established from a historical baseline period of January 1, 1995 to July 31, 1997.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/pubmed-mott-2005/pubmed-mott-2005.txt`
  This is the design question 3 needs: an expected count from the years before, compared with what came.

### 2.6 Are children hit hardest? (Q5): published evidence

- **2026 counts.** Under-five counts appear in most releases (Section 2.1). No release gives under-five pneumonia,
  and no release gives an under-five count for a baseline period. Kemenkes's Director General on 1 September:
  12,600 of 50,891 (above). Do not set the under-five share of the count against the under-five share of the
  population: under-fives dominate ordinary ISPA visits too, so such a ratio says nothing about the smoke (and the
  rules forbid computing it now).
- **1997, early-life mortality** (Jayachandran 2009, Journal of Human Resources):
  [V] “Exploiting the sharp timing and spatial patterns of the pollution and inferring deaths from “missing children” in the 2000 Indonesian Census, I find that the pollution led to 15,600 missing children in Indonesia (1.2 percent of the affected birth cohorts). Prenatal exposure to pollution drives the result.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/jhr-jayachandran-abstract/jhr-jayachandran-abstract.txt`;
  the working paper adds: [V] “it implies that 15,600 child, infant and fetal deaths are attributable to the fires.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/nber-w14011-jayachandran/nber-w14011-jayachandran.plain.txt`
  (Deaths are the harm track's subject; listed here because the owner's question 5 names "what the 1997 fires did to
  children".)
- **1997, growth and lungs** (Rosales-Rueda and Triyana 2019, Journal of Human Resources):
  [V] “Children exposed to the fires are shorter on average three years post-exposure and have lower lung capacity 10 years post-exposure, but only children who were exposed in utero continue to exhibit shorter stature at 10 and 17 years post-exposure.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/jhr-rosales-triyana-2019/jhr-rosales-triyana-2019.txt`
- **2015, care for children** (Sambodo et al. 2024, above): more primary care for respiratory problems among urban
  under-fives; fewer hospital visits in rural areas.
- **Palembang 2011–2020, children** (Haryanto et al., Annals of Global Health, 2026): [V] “The dataset included 366,632 ARI cases and 27,574 pneumonia cases among children.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/pubmed-palembang-child-haze/pubmed-palembang-child-haze.txt`;
  [V] “Pearson correlation analyses with a one-month lag were performed, followed by linear regression modeling.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/pubmed-palembang-child-haze/pubmed-palembang-child-haze.txt`.
  A monthly city series of children's ISPA and pneumonia for ten years exists in Palembang's health office; the
  study's correlations are weak evidence (monthly, no control for season).

### 2.7 Singapore: the clean test

- **The series.** data.gov.sg dataset d_5d5508f1c954f5630d7b3aa7875d01f9, managed by MOH, coverage 1 January 2012 to
  31 December 2022, last updated 6 June 2024. [V] “Average daily polyclinic attendances for selected diseases - Acute Upper Respiratory Tract infections, Acute Conjunctivitis, Acute Diarrhoea ,Chickenpox and HFMD (from 2018).” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/probes/sg/polyclinic-metadata.json`.
  Columns: `epi_week` (text, "2012-W01"), `disease`, `no._of_cases` (described as average daily polyclinic
  attendances). Epi weeks run Sunday to Saturday.
- **What "URTI" means there** (Soh et al., WPSAR 2020, using the same series 2012–2017):
  [V] “The definition of URTI in the database includes ILI. Patients are diagnosed with URTI at the polyclinic when they present with acute upper respiratory symptoms including cough or sore throat, with or without fever (> 38 °C).” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/wpsar-sg-polyclinic/wpsar-sg-polyclinic.plain.txt`;
  [V] “around 20 government polyclinics that provide 20% of Singapore’s primary health care.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/wpsar-sg-polyclinic/wpsar-sg-polyclinic.plain.txt`;
  [V] “Public holidays affect the hours that polyclinics are open each week and thus the number of weekly attendances.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/wpsar-sg-polyclinic/wpsar-sg-polyclinic.plain.txt`
  The network grew: [V] “There are 26 polyclinics as at end-2024.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/moh-sg-expanding-capacity/moh-sg-expanding-capacity.txt`
- **After 2022: the weekly bulletins.** Now published by the Communicable Diseases Agency (CDA). Archive pages
  answered for every year checked from 2015 (2015, 2019, 2022, 2023, 2024, 2025, 2026); 2012 and 2013 return 404;
  2014, 2016–2018, 2020 and 2021 were not checked. XLSX files exist for 2022, 2024, 2025 and 2026 (Seen). The week-2 2026 bulletin's table "POLYCLINIC ATTENDANCES - AVERAGE DAILY NUMBER" gives, for each
  disease, the current week, the same week a year earlier and the 2021–2025 median, and the text gives the number of
  working days: [V] “(over 5.5 working days)” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/sg-widb-2026-ew02/sg-widb-2026-ew02.txt`.
  The bulletins also carry influenza positivity, a covariate the clean test needs:
  [V] “CDA monitors the trends of respiratory pathogens in the community through our sentinel surveillance programme for Acute Respiratory Infections” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/sg-widb-2026-ew02/sg-widb-2026-ew02.txt`.
  Current-year figures are marked provisional, and several 2026 bulletins were re-issued ("update_2", "update_3").
- **Licences.** data.gov.sg: [V] “You can use, access, download, copy, distribute, transmit, modify and adapt the datasets, or any derived analyses or applications, whether commercially or non-commercially (“Use”).” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/sg-open-data-licence/sg-open-data-licence.txt`,
  with an attribution notice required. CDA's website (the 2023–2026 bulletins) is different:
  [V] “Except as otherwise provided, the Contents of this Web Site shall not be reproduced, republished, uploaded, posted, transmitted or otherwise distributed in any way, without the prior written permission of the Agency.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/cda-terms-of-use/cda-terms-of-use.txt`
- **Singapore's haze episodes.** Daily exposure for the test: NEA's "Historical 24-hr PSI" on data.gov.sg, five
  regions, 1 April 2014 to 30 September 2026 (Seen); the fire case already has NEA hourly PM2.5 from March 2016.
  - 2013: the MOH statement of 25 June 2013 (above) dates the episode to the week before 25 June; the PSI dataset
    starts later (April 2014).
  - 2015 and the comparison with 2019, 2023 and 2026 (Straits Times analysis carried by The Star, 16 October 2026):
    [V] “That year, Singapore experienced a 14-day stretch of bad air between Sept 23 and Oct 7, The Straits Times checks on historical 24-hour PSI readings on government data portal Singstat showed.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/thestar-2026-10-16-sg-12days/thestar-2026-10-16-sg-12days.txt`;
    [V] “In comparison, during the haze episodes in 2019 and 2023, Singapore experienced shorter stretches of unhealthy air, with each lasting a couple of days.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/thestar-2026-10-16-sg-12days/thestar-2026-10-16-sg-12days.txt`;
    [V] “A day is considered to have unhealthy air quality when the PSI reading at any point in the day exceeds 100 in any part of Singapore.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/thestar-2026-10-16-sg-12days/thestar-2026-10-16-sg-12days.txt`;
    [V] “The historical PSI data showed that the Republic started experiencing bouts of haze from Sept 10, when unhealthy air quality was first registered, to Oct 28.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/thestar-2026-10-16-sg-12days/thestar-2026-10-16-sg-12days.txt`;
    [V] “Singapore has registered unhealthy Pollutant Standards Index (PSI) readings daily since Oct 5 – making this 12-day period the longest continuous stretch of poor air quality the country has had to endure since the 2015 haze crisis.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/thestar-2026-10-16-sg-12days/thestar-2026-10-16-sg-12days.txt`;
    [V] “Air quality first entered the unhealthy range on Sept 4, and Singapore has since been plagued by periodic bouts of poor air quality.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/thestar-2026-10-16-sg-12days/thestar-2026-10-16-sg-12days.txt`
  - 2026 per NEA: [V] “As at 7pm, the 1-hr PM2.5 concentration readings were 41-83 µg/m3, in Band I - 2 (Normal - Elevated), and the 24-hr PSI was 83-116, in the Moderate – Unhealthy range.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/nea-haze-update-2026-09-04/nea-haze-update-2026-09-04.txt` (4 September);
    [V] “As at 6pm, the 1-hr PM2.5 concentration readings were 68 – 123 µg/m3, in (Band 2, Elevated), and the 24-hr PSI was 135 – 192, in the Unhealthy range.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/nea-haze-update-2026-10-09/nea-haze-update-2026-10-09.txt` (9 October);
    [V] “The PSI forecast for 17 Oct 2026 is 150 – 230 (Unhealthy to Very Unhealthy).” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/nea-haze-update-2026-10-16/nea-haze-update-2026-10-16.txt` (16 October).
- **What MOH said about clinic visits in 2026.**
  - Health Minister Ong Ye Kung, 11 October (AsiaOne): [V] “I'm seeing a week-on-week uptick in the number of people visiting the EDs, the emergency departments with respiratory issues, and also more people visiting polyclinics,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/asiaone-2026-haze-subsidy/asiaone-2026-haze-subsidy.txt`;
    the same report gives his explanation: [V] “Health Minister Ong Ye Kung explained that this is due to the haze and Influenza A seasons coinciding.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/asiaone-2026-haze-subsidy/asiaone-2026-haze-subsidy.txt`;
    and the subsidy: [V] “The last time the HSS was activated was in 2015, while the PHPC network was most recently mobilised during the Covid-19 pandemic.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/asiaone-2026-haze-subsidy/asiaone-2026-haze-subsidy.txt`
    (HSS: Haze Subsidy Scheme, from 12 October 2026; PHPC: Public Health Preparedness Clinics, GP clinics.)
  - MOH via The Straits Times, 13 October: [V] “The Ministry of Health (MOH) said in a response coordinated with hospitals that it has observed a "slight uptick" in emergency room and polyclinic visits. It did not cite figures.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/yahoo-2026-small-uptick/yahoo-2026-small-uptick.txt`;
    [V] “We are not aware of any cases requiring intensive care unit admission or any mortalities due to the haze,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/yahoo-2026-small-uptick/yahoo-2026-small-uptick.txt`

### 2.8 Malaysia and Brunei

- **No open health series.** data.gov.my and data.moh.gov.my list no respiratory, ILI or haze dataset (Seen). KKM's
  haze surveillance figures reach the public only through statements:
  - 27 August 2026 (The Star): [V] “In a statement on Thursday (Aug 27), the Health Ministry said URTI cases rose to 3,674 in epidemiological week (EW) 33 from 1,637 in EW 32.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/thestar-2026-08-27-my-spike/thestar-2026-08-27-my-spike.txt`;
    [V] “The Health Ministry continues to intensify daily monitoring of haze-related illnesses through haze sentinel health facilities, comprising 58 health clinics and 18 hospital outpatient departments nationwide, to assess the impact on the health of people in affected areas,” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/thestar-2026-08-27-my-spike/thestar-2026-08-27-my-spike.txt`
  - 26 August (RTM, Minister Dzulkefly Ahmad): [V] “Bagi kes asma, berlaku peningkatan daripada 61 kepada 219 kes, manakala jangkitan saluran pernafasan atas (URTI) turut meningkat daripada 1,673 kepada 2,037 kes.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/rtm-kkm-kesiapsiagaan-2026/rtm-kkm-kesiapsiagaan-2026.txt`
    (EN: asthma rose from 61 to 219 cases and URTI from 1,673 to 2,037.) These conflict with the statement of the
    next day (asthma 61 to 158; URTI 1,637 to 3,674).
  - 29 August (RTM, KKM statement, week 34): [V] “Kes asma meningkat kepada 1,811 kes berbanding 219 kes minggu sebelumnya, manakala konjunktivitis atau sakit mata melonjak kepada 720 kes berbanding 146 kes.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/rtm-kkm-pemantauan-2026/rtm-kkm-pemantauan-2026.txt`;
    [V] “Bagaimanapun, kes Jangkitan Saluran Pernafasan Akut menurun hampir 50 peratus kepada 1,857 kes.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/rtm-kkm-pemantauan-2026/rtm-kkm-pemantauan-2026.txt`
  - 10 October (Bernama, KKM statement): [V] “KKM memaklumkan kes jangkitan saluran pernafasan atas meningkat daripada 3,509 kes pada Minggu Epidemiologi (ME) 39 kepada 3,875 kes pada ME40, iaitu peningkatan sebanyak 10.43 peratus.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/bernama-2618094/bernama-2618094.txt`;
    [V] “Menurut KKM, kes konjunktivitis pula meningkat daripada 102 kepada 129 kes bagi tempoh sama, manakala kes asma menunjukkan penurunan sebanyak 13.64 peratus daripada 535 kepada 462 kes.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/bernama-2618094/bernama-2618094.txt`
  - 15 October (Bernama, Minister in parliament): [V] “Dzulkefly berkata pemantauan menerusi 78 fasiliti kesihatan sentinel di seluruh negara menunjukkan kes URTI melonjak 167.21 peratus, iaitu kepada 7,065 kes pada Minggu Epidemiologi (ME) ke-36 berbanding 2,644 kes pada minggu sebelumnya akibat kemerosotan kualiti udara.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/bernama-2620661/bernama-2620661.txt`
    (EN, Minister Dzulkefly Ahmad, 15 October 2026: monitoring through 78 sentinel facilities showed URTI up 167.21%
    to 7,065 cases in week 36 from 2,644 the week before "due to the deterioration in air quality".);
    [V] “Beliau berkata KKM turut mengaktifkan Bilik Gerakan Jerebu Kebangsaan sejak 4 Sept” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/bernama-2620661/bernama-2620661.txt`
  - 2019: [V] “Monitoring by the Health Ministry at 31 sentinel clinics found soaring cases of asthma and conjunctivitis.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/thestar-2019-09-20-my-spike/thestar-2019-09-20-my-spike.txt`.
    The sentinel network changed size between seasons (31 in 2019; 76 in August 2026; 78 in October 2026).
- **Malaysia 1997** (published): Sastry (2002) on mortality in Malaysia (harm track); Mott et al. (2005) on Kuching
  hospital admissions with a forecast baseline (Section 2.5).
- **Malaysia's open air data**: "Monthly Air Pollution" on data.gov.my, national monthly concentrations of six
  pollutants, Department of Environment and DOSM, CC BY 4.0, last updated 30 September 2026 (Seen). Too coarse in
  time and space for a weekly test.
- **Brunei**: [V] “Haze conditions worsened across Brunei Saturday morning (Sept 5), with all four districts recording unhealthy air quality as Pollutant Standards Index (PSI) readings rose above 100.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/thestar-2026-09-05-brunei/thestar-2026-09-05-brunei.txt`.
  No open health counts were found.

---

## 3. The data

| Source | Coverage | Access | Limits | Licence: compute / quote / republish | Question |
|---|---|---|---|---|---|
| Kemenkes and BNPB releases, press reports of them (Section 2.1) | 21 Aug–28 Oct 2026; national, some provinces; under-five, over-five, a few groups | kemkes.go.id search ("karhutla", "kabut asap"), bnpb.go.id, press | Not one series: start dates, regency counts, daily definitions differ; no regency list; no baseline | No licence stated. Quote with attribution; use the numbers as published facts; do not plot them as one line | Q3 (what was counted), Q5 (under-five counts) |
| SKDR weekly reports, surveilans.kemkes.go.id/publikasi | Report labels 2025 M17, M25–M53; 2026 M1–M9, M14–M21, M23–M29, M31–M32, M34–M42 (126 files listed). Report Mn carries data to week n−1 | Public PDFs, about 5–6 MB each, about 60–90 pages | ISPA only since 2025; reporting units grew; year-to-date by province (text in some weeks, image in others); late reports revise earlier weeks; national weekly trend as charts; no regency, no age | No licence stated. Compute and show derived results with attribution; quote | Q3, Q4 (province-week); control illnesses (diare akut, GHPR) |
| SKDR application (skdr.surveilans.org) and PHEOC daily karhutla data | Regency, weekly or daily; ISPA since 2025; pneumonia, ILI, diarrhoea longer | Login only (not attempted) | Needs a request to Kemenkes | By agreement | Q3, Q4, Q5 if obtained |
| Profil Kesehatan Indonesia (yearly) | Under-five pneumonia found by province, age, sex; diarrhoea by province; 2015–2024 editions | kemkes.go.id pages linking Google Drive PDFs (2024 edition 11.9 MB, 534 pages) | Annual; case-finding ("penemuan") is programme-driven; 2015 denominator change; COVID 2020–21 | No licence stated; quote and compute | Q5 (pneumonia, coarse) |
| Riskesdas 2013, 2018; SKI 2023 reports | ISPA period prevalence by province (D and DG), under-five ISPA; 1-month recall | BKPK repository PDFs; SKI on Google Drive; microdata by request (BKPK "data mikro") | Fieldwork May–June 2013 and Aug–Sep 2023 overlap smoke; one point every five years | No licence stated on reports; microdata terms by request | Baseline context; optional survey check |
| Dinkes city/province figures in the press | Palangka Raya monthly 2026; Palembang 2023; Kalsel 2023; Riau 2015, 2019 | Press | Scattered; inconsistent within one office | Quote only | Context |
| MOH Singapore polyclinic series, data.gov.sg | Weekly 2012-W01 to 2022; URTI, conjunctivitis, diarrhoea, chickenpox, HFMD (2018+) | API, no key; rate limits announced from 31 Dec 2025 [S] | Average daily attendances; holidays; network growth; COVID years | Singapore Open Data Licence v1.0: compute, republish, attribution notice | Q4 Singapore test |
| CDA weekly bulletins | PDFs 2015–2026; XLSX 2022, 2024, 2025, 2026; same rows plus 2021–2025 median and flu positivity | cda.gov.sg resource pages | Provisional current-year figures; re-issued weeks | Terms forbid reproduction or republishing without written permission (even hyperlinking needs permission, clause 26). Compute privately; ask before publishing figures | Q4 Singapore test 2023–2026 |
| NEA historical 24-hr PSI, data.gov.sg | 1 Apr 2014–30 Sep 2026, five regions | API | Starts after June 2013; October 2026 not yet in it | Open Data Licence | Singapore haze weeks |
| KKM Malaysia sentinel figures | 2019 (31 clinics); 2026 (76–78 facilities), URTI, asthma, conjunctivitis | Press statements only | Conflicting weekly numbers; network size changed | Quote only | Q4 Malaysia (undecidable) |
| data.gov.my "Monthly Air Pollution" | National monthly, six pollutants | Open CSV/Parquet | No state or week detail | CC BY 4.0 | Context only |
| Published studies (Sections 2.3–2.6) | 1997–2026 | Abstracts saved | Abstract-level only for most | Quote | Q3–Q5 context, pass-mark reasons |

---

## 4. Proposed measures and candidate checks

Every check below is written so the spec can fix it before any count is opened. "Smoke weeks" and "quiet years"
come from the exposure track (person-days above Indonesia's 24-hour PM2.5 standard per regency or province per week);
this track does not define them.

### G-1 to G-3: gates (run before any check)

- **G-1, one series or many.** A Kemenkes cumulative may be drawn as a line only between releases that state the
  same start date and the same regency count. Otherwise releases are shown as separate dated points with their own
  windows. Reason: Section 2.2 shows at least three start dates and four regency counts in nine weeks.
- **G-2, SKDR extraction.** For each weekly report used, province values (text or OCR) must add up to the national
  total printed in the same report within 1%. A report that fails is re-extracted or dropped. Reason: charts are
  images in some weeks; a silent misread would look like a smoke effect. Weeks are always the data week, not the
  report label: [V] “Data s.d M45 (2 s.d. 8 November 2025) per tanggal 15 November 2025 pukul 12.00 WIB” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/skdr-weekly-m46-2025/skdr-weekly-m46-2025.txt`
  (EN: data to week 45, 2–8 November 2025, as of 15 November 2025; this is report M46.)
- **G-3, baseline exists.** A province enters C-1 only if the same weeks of at least one quiet year exist in the
  same data system with values for at least 80% of those weeks. Reason: without the same weeks of a quiet year there
  is no expected count to compare with.

### C-1 (Q3): extra ISPA in smoke weeks over the same weeks of quiet years

- **Measure.** For each smoke province p, over the smoke window W of 2026 (first to last smoke data week, from the
  exposure track): observed(p) = the ISPA count in W; expected(p) = the count in the same data weeks of the quiet
  year × R(p), where R(p) = the province's 2026 count over its quiet-year count in data weeks 17–26 (before any
  smoke). Excess(p) = observed − expected. Every count is a difference of two year-to-date totals (the report
  carrying data to the last week minus the report carrying data to the week before the first), which absorbs late
  reports inside the window. With the reports that exist, R(p) uses reports M17 and M27 of each year. The same
  calculation is run on every placebo province (no smoke weeks in 2026; excluding the provinces Kemenkes lists as
  hit by the 2026 Anak Krakatau ash, and NTT for the 2026 earthquake). The page reports the excess as an estimate with a range: (a) with
  R(p) and (b) with R(p) = 1.
- **Data, public route.** SKDR weekly reports: ISPA year-to-date by province. The only quiet year available is
  2025 (ISPA entered SKDR in 2025). The bracketing reports must exist in both years (2026 M30 and M33 are missing).
- **Data, requested route.** Regency-week SKDR ISPA for 2025–2026 and the PHEOC daily series with its 2025
  comparison (Kemenkes described it in words on 23 October), plus pneumonia, ILI and diarrhoea for 2016–2026.
- **Pass mark.** "The smoke weeks carried extra ISPA" passes if, in at least 4 of the 7 smoke provinces that clear
  G-3, observed/expected over the smoke weeks is above the 95th percentile of the same ratio across placebo
  provinces. Reason: placebo provinces absorb what hits everyone at once (reporting growth, influenza A H3N2, public
  holidays); a majority of the seven provinces guards against one province's reporting quirk.
- **Fail.** Fewer than 4 provinces above the placebo 95th percentile.
- **Undecidable.** Fewer than 4 smoke provinces clear G-3; fewer than 10 placebo provinces; the exposure track
  marks 2025's same weeks as smoky in a province (SKDR's own note says pneumonia rose nationally in weeks 29–36 of
  2025), which removes that province; a report bracketing the smoke window, or M17 or M27, is missing in either year
  (2026 reports M30 and M33, carrying data weeks 29 and 32, are missing now; a window must then start or end at a
  neighbouring report).
- **What the page may then say.** "In smoke weeks, recorded ISPA in [n] provinces was about [range] above what the
  same weeks of 2025 predict" for whole provinces, not for the 68 regencies; never "the smoke caused [n] cases"
  unless quoting.

### C-2 (Q3, Q4): a control illness the smoke should not move

- **Measure.** C-1 run unchanged on (a) acute diarrhoea and (b) animal bites (GHPR) from the same SKDR reports.
- **Pass mark.** The control passes (is quiet) if its observed/expected stays inside the placebo 95th percentile in
  at least 5 of the 7 provinces. Reason: animal bites are reported by the same units but have no link to air, so a
  rise in them marks more reporting, not more illness; diarrhoea is reported the same way as ISPA.
- **Reading.** If ISPA passes C-1 and both controls are quiet, the ISPA rise is not a reporting artefact. If a
  control rises in 4 or more smoke provinces, C-1's claim is downgraded to "recorded ISPA rose; the cause cannot be
  separated from more reporting".
- **Why diarrhoea is imperfect.** The 2026 drought can raise diarrhoea through water shortage, Kemenkes counted
  acute diarrhoea among fire-season illnesses (4,314 in West Kalimantan, #13) and the minister ordered diarrhoea
  medicines (17 October). A diarrhoea rise therefore does not prove an artefact; GHPR is the cleaner control but its
  weekly counts per province are small (tens), so it may be undecidable for small provinces.

### C-3 (Q4): how fast ISPA follows smoke

- **Measure.** Weekly, by province: weekly excess = (difference of consecutive year-to-date totals) − (the same
  data week of 2025 × R(p)); then the correlation between weekly smoke exposure (exposure track) and weekly excess at
  lags of 0, 1, 2 and 3 weeks. Weekly differences carry late reports into later weeks, which smears effects toward
  longer lags; the spec should state this before reading the result. The same at weekly resolution for Singapore
  (C-4 series), where the bulletins are complete each week.
- **Pass mark.** "Clinics fill within a week" passes if the largest positive correlation is at lag 0 or 1 week and
  its 95% interval (by block bootstrap over weeks) excludes 0. Reason: the published effects arrive within about two
  days in Singapore (JAMA Network Open 2026) and within five days in Central Kalimantan (Phung et al. 2025); at
  weekly resolution both fall in the same or the next week.
- **Fail.** Largest positive correlation at lag 2–3 weeks, or none positive.
- **Undecidable.** Fewer than 8 province-weeks above the exposure threshold; daily resolution is undecidable with
  public data (Kemenkes's daily figures are scattered and conflict, Section 2.2).

### C-4 (Q4): the Singapore clean test

- **Haze weeks.** Epi weeks with at least one day of 24-hour PSI above 100 in any region (the Straits Times
  definition), from NEA's historical PSI (April 2014 onward) and NEA's 2026 readings. Pre-declared episodes: 2015,
  2019, 2023, 2026. 2013 is outside the PSI record and is reported only from MOH's 2013 statement.
- **Measure.** Weekly average daily attendances for acute URTI (outcome) and acute diarrhoea (control). Expected
  values from the same epi weeks of years with no haze week in those weeks (decided from the PSI record, not from
  memory; 2020–2022 excluded as COVID years),
  adjusted for public holidays (working days per week), the long-term trend (polyclinic count 20 to 26) and weekly
  influenza positivity from the bulletins. Excess = observed − expected in haze weeks.
- **Pass mark.** Passes if the URTI excess in haze weeks is positive with a 95% interval excluding 0 AND exceeds the
  diarrhoea excess (interval of the difference excludes 0), pooled over 2015, 2019, 2023 and 2026. Reason: the same
  series moved with the fires in 2010–2016 (Sheldon and Sankaran 2017: 0.7 standard deviations per standard deviation
  of fire power), so a real effect should be visible weekly; diarrhoea guards against anything that moves all
  attendances (holidays, people staying home, which made totals fall in June 2013).
- **Fail.** URTI excess interval includes 0, or diarrhoea moves as much as URTI.
- **Undecidable for 2026 alone** if weekly influenza positivity cannot be read for the haze weeks (the minister said
  influenza A coincided). The Haze Subsidy Scheme from 12 October 2026 sends patients to GP clinics: the spec should
  stop the 2026 window at the epi week ending Saturday 10 October (the scheme started on Monday 12 October) or report
  later weeks separately. 2019 and 2023 contribute only
  a few haze days each.
- **Licence step.** 2012–2022 is open. For 2023–2026 the figures come from CDA bulletins; derived results can be
  computed, but publishing the weekly figures needs CDA's written permission.

### C-5 (Q5): are children hit harder?

- **Public data cannot decide it.** Kemenkes's 2026 series splits under-five and over-five but has no baseline in
  the same split; SKDR's weekly reports have no age split; Singapore's series has no age split. The page should
  answer Q5 from published studies (Section 2.6) and from the 2026 under-five counts as counts.
- **If Kemenkes provides age-split regency data for 2025 and 2026:** run C-1 separately for ages 0–5 and over 5. Pass
  if the under-five observed/expected exceeds the over-five ratio with a 95% interval of the difference excluding 0.
  Reason: comparing each age group with its own baseline removes the fact that under-fives always have more ISPA.
- **Annual pneumonia check (optional, public).** Under-five pneumonia found (counts, not coverage) by province from
  the yearly Profil Kesehatan, 2015–2024: in each smoke year (2015, 2019, 2023) compare smoke provinces with all
  other provinces against the nearest earlier year the exposure track rates quiet for that province (2020–2021
  excluded for COVID). Pass if the smoke
  provinces' ratio is above the 90th percentile of other provinces' ratios in at least 2 of the 3 smoke years.
  Reason: annual case-finding counts are programme-driven and noisy, so only a large effect would show, and 2 of 3
  years avoids a one-off. Undecidable if a Profil edition lacks the provincial table, or 2022 is still COVID-affected.

### C-6 (optional): the 2023 survey window

- **Measure.** In SKI 2023 microdata, ISPA prevalence (DG, one-month recall) by interview date and regency smoke
  exposure in the 30 days before interview. Pass if prevalence is higher in exposed regency-months than in unexposed
  ones of the same province, interval excluding 0. Needs microdata (a request through BKPK, which means registering:
  the owner's call). Undecidable without interview dates.

### C-7: Malaysia

- **Undecidable from open data.** KKM's sentinel series is not published as data, its weekly figures conflict, and
  the network size changed. The page quotes KKM's dated statements as statements. A request to KKM for the weekly
  76–78-facility series would make a Malaysian version of C-4 possible.

---

## 5. Risks and traps

1. **Calling 333,470 "cases caused by the smoke".** It is every ISPA case recorded in 68 regencies from 18 August
   to 21 October, including the ordinary ones. Use "ISPA cases recorded in smoke-affected areas".
2. **Joining releases into one curve.** Start dates (July, 18 August, 20 August), regency counts (63, 65, 68) and
   the meaning of the daily figure all change; two different cumulatives exist for 17 October. Gate G-1.
3. **Selection on the outcome.** The 63 regencies were described as those where ISPA rose in 2026. Any comparison
   built only on those regencies is biased upward; use whole provinces or a list fixed by exposure.
4. **More looking, more finding.** A crisis brings daily reporting, posko, free care, house visits by posyandu
   staff (18 October release), masks and attention. Recorded ISPA can rise with no change in illness. Hence C-2.
5. **SKDR's young ISPA series.** ISPA only since 2025; reporting capacity rose in early 2025 and units were added in
   early 2026 (Kemenkes's own notes). 2026 against 2025 is biased upward by design; C-1 scales by pre-season weeks.
6. **2025 may not be quiet.** SKDR notes pneumonia rising nationally in weeks 29–36 of 2025. The exposure track must
   say whether 2025 had smoke in each province before 2025 is used as a baseline.
7. **Season.** ISPA peaks in the rainy season; the smoke comes in the dry season. Comparing smoke weeks with the
   months before or after (instead of the same weeks of another year) mixes the season in.
8. **People stay home, or cannot reach care.** Singapore's total attendances fell in the June 2013 haze week;
   rural hospital visits fell in Indonesia in 2015 (Sambodo et al. 2024). Clinic counts measure care-seeking.
9. **Influenza.** Influenza A (H3N2 subclade K) was flagged in 13 Indonesian provinces in September 2026; in
   Singapore the minister linked October's rise to haze and influenza A together.
10. **Other ISPA drivers in 2026.** Anak Krakatau's ash (ISPA counts in affected areas reported by Kemenkes, [S]) and
    the NTT earthquake: exclude those provinces from placebo pools.
11. **Different "ISPA"s.** SKDR (clinic syndrome), Riskesdas and SKI (reported diagnosis or symptoms in the last
    month), Singapore URTI (physician diagnosis, includes ILI), Malaysia URTI (sentinel). Never compare levels across
    systems; compare each with itself.
12. **Survey fieldwork in smoke.** Riskesdas 2013 (May–June 2013; haze reached Singapore in June) and SKI 2023 (from August 2023)
    recall windows overlap smoke; SKI's tripled under-five ISPA prevalence must not be read as a smoke effect or as a
    clean baseline.
13. **Earlier seasons' windows.** 2015 (1 July–23 October, then to 6 November; Riau including pneumonia and asthma),
    2019 (each province its own window, February to September), 2023 (no national series). Any season-to-season
    comparison of these totals compares windows, not smoke.
14. **The 1997 count.** "1,446,120 ARI cases" is unverified; do not use it.
15. **Singapore structure.** Polyclinic network about 20 → 26; COVID years 2020–2022; public holidays; provisional
    and re-issued bulletin figures; HSS from 12 October 2026 shifting patients to GPs.
16. **Licences.** CDA's bulletins (2023–2026) may not be republished without permission; Kemenkes, BNPB and SKDR
    documents state no licence (quote and attribute; show derived results).
17. **Malaysia's numbers do not chain.** URTI 2,037 or 3,674 in week 33, 1,857 in week 34, 2,644 in week 35, 7,065
    in week 36: the definitions behind the press figures are unclear.
18. **Names.** Several sources name a patient or a person who died (2019 BNPB briefing; a 2026 Palangka Raya
    report). Never repeat names.
19. **Daily figures that do not fit.** The minister's "down to about 3,000 from 15,000" (22 October) matches no
    published daily count. Quote it only with its date and without our arithmetic.
20. **SKDR week labels.** Report "M46 2025" carries data to week 45. Mixing labels and data weeks shifts every
    lag by a week. Year-to-date totals are also revised as late reports arrive, so a weekly difference is not the
    count first reported for that week.
21. **Sites that moved.** sehatnegeriku.kemkes.go.id no longer resolves; Kemenkes's old releases (2015, 2019) are
    now on kemkes.go.id. Cite the kemkes.go.id copies.

---

## 6. Decisions for the owner

1. **Write to Kemenkes** (Ditjen P2P or PHEOC) for: the regency list behind 63, 65 and 68; the daily karhutla series
   with its definition and start date; SKDR weekly ISPA, pneumonia, ILI, acute diarrhoea and GHPR by regency for
   2025–2026 (pneumonia, ILI and diarrhoea from 2016); and the same-period 2025 comparison Kemenkes already described
   on 23 October. Without it, Q3 rests on province-level SKDR with one baseline year.
2. **Collect the SKDR weekly-report archive once** (about 60 PDFs, about 6 MB each), on the VM, with OCR for image
   charts. These are already-published, dated documents, not a periodic ingestion.
3. **Singapore 2023–2026:** ask CDA for permission to republish bulletin figures, or publish derived results only.
4. **Singapore 2026 window:** stop at the week before the Haze Subsidy Scheme (12 October) or include later weeks
   with a flag.
5. **Malaysia:** drop from the clean test (no open data), or write to KKM for the sentinel series.
6. **SKI 2023 microdata** for C-6 needs registration with BKPK; the rules forbid registering without the owner.
7. **Quiet years** are to be fixed by the exposure track; the owner should confirm whether 2025 counts as quiet.
8. **Wording of the headline number:** "333,470 ISPA cases recorded in 68 regencies of seven provinces from
   18 August to 21 October 2026 (Kemenkes, via BNPB, 22 October)".

---

## 7. Seen

### 7.1 Probes (each a few calls; what came back)

| Probe (29 Oct 2026) | Returned |
|---|---|
| kemkes.go.id/id/search?s= karhutla, kabut+asap, ispa+karhutla, asap | Lists of release titles; 2026 karhutla releases dated 21 Aug (two), 26 Aug, 28 Aug, 15 Oct, 18 Oct, 23 Oct; older ones from 2015, 2016, 2019 |
| sehatnegeriku.kemkes.go.id/?s=karhutla | Host does not resolve |
| pusatkrisis.kemkes.go.id (home) | Event list with "Total Penduduk Terdampak"; latest events to 10 Oct 2026 |
| pusatkrisis …/detail-bencana/fpjoa (Bangka Selatan fire, 10 Oct) | Fields: affected population, deaths, outpatients, inpatients, evacuees, nearest facilities; no ISPA counts |
| pusatkrisis …/pantauan_bencana | HTTP 401 Unauthorized |
| pusatkrisis …/eoc/ | Redirect to /eoc/login/ |
| surveilans.kemkes.go.id (home, /publikasi, /tentang) | Weekly reports listed to M42 2026 (26 Oct); 126 files; SKDR description |
| SKDR weekly report M2 2026 (87 pages) | National year-to-date totals for 20+ diseases; ISPA, ILI, pneumonia, diarrhoea by province as text bars; notes on ISPA from 2025 and on added reporting units |
| SKDR weekly report M46 2025 (64 pages) | Same layout; the ISPA-by-province chart has no extractable text (image) |
| SKDR "pola tren ... pernafasan" 2024–W14 2025 (1 page) | Pneumonia and ILI trends only (no ISPA) |
| api.github.com baghizash/ispa-indonesia-2026-analysis | Repo created 16 Oct 2026, licence null; compiled CSVs of published figures; SOURCES.md |
| katalog.data.go.id API | Host does not resolve |
| data.go.id/api/3/action/package_search | HTTP 404 (Next.js site) |
| data.kalbarprov.go.id CKAN, q=ISPA / pneumonia | 0 / 4 datasets (under-five pneumonia 2021–2023, no licence) ; a later query HTTP 403 |
| data.kaltimprov.go.id CKAN, q=ISPA / pneumonia | 0 / 8 datasets (morbidity rates 2016–2023, under-five pneumonia 2023–2025, no licence) |
| data.kalselprov.go.id, satudata.kalteng.go.id, data.riau.go.id, data.jambiprov.go.id, data.pekanbaru.go.id, data.pontianak.go.id | 403, 404, no answer, no answer, 404, no answer |
| satudata.palembang.go.id CKAN | 0 ISPA datasets |
| BPS WebAPI static tables, keyword ISPA (Riau, Jambi, Sumsel, Kalbar, Kalteng, Kalsel, Kaltim; Papua Selatan error) | "list-not-available" for all; keyword "penduduk" returns a table, so the API works |
| data.gov.sg polyclinic metadata + 6 rows | Coverage 2012-01-01 to 2022-12-31; columns epi_week, disease, no._of_cases; rows 2012-W01/W02 only |
| data.gov.sg historical 24-hr PSI metadata | 2014-04-01 to 2026-09-30, five regions, updated 2026-10-20 |
| cda.gov.sg bulletin archive pages 2026, 2025, 2024, 2023, 2022, 2019, 2015, 2013, 2012 | Files: 45+, 54, 53, 52, 53, 52, 52, 404, 404; XLSX for 2026, 2025, 2024, 2022 |
| CDA bulletin EW 2 2026 | Table layout: current week, same week 2025, median 2021–2025; working days; flu positivity |
| data.gov.my catalogue; data.moh.gov.my catalogue | No respiratory/ILI/haze datasets; "Monthly Air Pollution" (CC BY 4.0) |
| api.data.gov.my?id=air_pollution | HTTP 301 (not followed) |
| WHO docstore BackgrPap12.pdf; IRIS bitstream | 404; 403 |
| Semantic Scholar search | HTTP 429 |
| BKPK repository eprints 3514, 4467, 4428 | Riskesdas 2018 and 2013 national report PDFs; the 2013 numbers book (11 MB) |
| SKI 2023 English report via Google Drive (44 MB, 964 pages) | Province tables 6.6 and 6.8; no fieldwork months stated |

Fetches refused (not retried with another identity): Tirto (403), Media Indonesia (403, then 402), fin.co.id (403),
Tempo (403), FMT (403), Physicians Weekly (403), eScholarship (403), CORE (403), ScienceDirect (403), medRxiv (403),
BC working paper (certificate error), dinkes.sumbarprov.go.id bulletins (404), mutupelayanankesehatan.net (no answer).

### 7.2 Published figures that bear directly on a question

- Q3, 2026 cumulative ISPA in smoke-affected areas: 13,449 (27 Aug); 50,891 (1 Sep, "since July"); 113,336 (9 Sep);
  174,694 (21 Sep, from 18 Aug); 277,075 (11 Oct, PHEOC); 283,270 (18 Aug–13 Oct); 288,540 (14 Oct); 311,363 and
  306,309 (17 Oct); 314,124 (20 Aug–20 Oct); 333,470 (18 Aug–21 Oct, 68 regencies). West Kalimantan 165,747
  (1 Jan–early Aug). Provinces to 17 Oct and to 20 Oct (six, no Jambi) as quoted in Section 2.1.
- Q3, Kemenkes's own comparisons with 2025: "increase in all provinces" (1 Sep); per-province words (23 Oct).
- Q3, earlier seasons: 2015, 503,874 (1 Jul–23 Oct) [S] and 556,945 (to 6 Nov); 2019, 919,516 (Feb–Sep sum, six
  windows); 2023, Palembang 8,653 (Jul) and 12,286 (Aug) or 4,325 (Aug to first week of Sep), South Sumatra 31,816
  (third week of Oct), South Kalimantan 189,111 (Jan–Sep); 1997, "20 million" health suffered (UN DHA) and the
  unverified 1,446,120 [S].
- Q3, research figures quoted by Kemenkes in 2015: ISPA 1.8–3.8 times the same period of the previous year; +12% per
  PM10 rise from 50 to 150 µg/m³; ministerial estimate of a 15–20% rise (8 Oct 2015).
- Q4: Singapore 2026 study, effects within about two days (3.2% per 10 µg/m³ PM2.5 for asthma and lung disease
  emergency visits, press; 4.4% at lag 0–2 for asthma, [S]); Pulang Pisau +36.6% (haze days), +74.4% (fire haze);
  Singapore 1997 +30% outpatient haze-related attendance, +12% URTI per PM10 50→150; Singapore 2010–2016 +0.7 SD per
  SD of fire power; Singapore June 2013 +546 haze-related cases on 3,307 while total polyclinic attendance fell 1.9%;
  Malaysia's 2026 sentinel figures as quoted (Section 2.8); Singapore GP chains +20–30% patients with haze-linked
  symptoms (13 Oct 2026, press).
- Q4, daily figures: 4,082 (27 Aug), 451 (1 Sep), 4,080 (9 Sep), 4,533 (22 Sep), 3,827 or 2,808 (16 Oct), 2,609 or
  2,778 (17 Oct), 3,269 (20 Oct), 4,520 or 4,522 (21–23 Oct), "about 3,000 from 15,000" (22 Oct).
- Q5: under-five counts 12,600 (1 Sep), 26,545 (9 Sep), 40,363 (21 Sep), 62,400 (11 Oct), 63,711 (13 Oct), 64,913
  (14 Oct), 70,239 (17 Oct), 69,015 (17/18 Oct), 70,890 (20 Oct), 75,172 (21 Oct); age 5–9 (or 6–9) 77,022; elderly
  49,634 / 49,680; pregnant 4; asthma group 22; pneumonia 1,400 in Central Kalimantan (20 Aug–20 Oct); provincial
  referral hospital patients up to threefold (23 Oct); 1997 15,600 missing children; SKI under-five ISPA 12.8% (2018)
  → 34.2% (2023).
- Baseline context (Q3, Q5): survey ISPA prevalence by province for 2013, 2018 and 2023, all ages and under-fives,
  as quoted row by row in Section 2.4.
- Coordination for the harm track (not counted here): BKPK's media analysis of 9–16 October mentions reported deaths
  of two infants in Central and East Kalimantan; Kemenkes's 2016 response to the 100,300 premature-deaths estimate
  for 2015 is saved (`/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/sources/kemkes-old-kemenkes-tanggapi-hasil-studi/kemkes-old-kemenkes-tanggapi-hasil-studi.txt`).

---

## 8. Quote check

A script extracts every [V] quote in this file with the path that follows it, normalises both sides (NFKC, curly
quotes straightened, dashes unified, hyphenated line breaks re-joined, white space collapsed) and searches the
saved copy. Script: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/health-counts/scripts/check_quotes.py`.

QUOTE-CHECK-RESULT (2026-10-29): ok=211 fail=0. A self-test that altered two quoted numbers in a copy of this file
returned ok=163 fail=2 on an earlier version with 165 quotes, so the check does catch changed figures.
