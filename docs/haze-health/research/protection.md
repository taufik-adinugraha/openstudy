# Protection: what protects people from the smoke, and what was done in 2026

Research track "protection" for the haze-health case, question 8 ("What protects people? Masks, staying indoors,
clean-air rooms, school closures; what was done in 2026"). Written 29 October 2026, before any result.

**Blind.** Nothing here is computed from data. Every number is quoted from its source, with its date and scope.
Government responses are measured, never judged. Health guidance appears only inside quotes from WHO, Kemenkes or
Singapore's Ministry of Health.

**Tags.** [V] = copied from a saved copy and checked by script; the slug after `V:` is the folder under
`/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/protection/sources/`
(its `meta.txt` holds the URL and fetch time; the index of all 106 saved sources is `sources_index.md` in the same
scratch folder). [F] = from a fetch summary. [S] = from a search snippet. [T] = a headline only. Indonesian quotes stay
in the original; "≈" introduces our own English gloss, which is not a quote.

---

## The answer first

- **Masks.** Worn by adults in a test room, N95s filtered 97–98% of small particles without a formal fit test;
  surgical masks with ear loops, cloth masks and most KN95s let much more through, largely around the edges. KN95s
  sold for children did not fit Indonesian children well: most reduced exposure by less than 90%. No study measured
  how much masks cut what people in Indonesia actually breathed during a haze.
- **Indoors.** Closing up a house helped a little: in Palangka Raya in 2019, during the fires, the average PM2.5 was
  162 μg/m³ inside low-income homes and 187 μg/m³ outside. A HEPA cleaner cut indoor smoke in every study found: in
  forest-fire smoke the share of outdoor particles found indoors fell from 0.61 to 0.19 on average (Canada); exposure
  fell 62% (Singapore, 2015). A box fan with a good filter also works, less well than HEPA; four filters in a
  "Corsi-Rosenthal" cube raised the clean-air rate by 261% over one filter. Wet cloth over windows, advised by Kemenkes
  since 2015, has one industry test behind it.
- **Clean-air rooms.** Indonesia opened them in 2015 (shelters for babies, sealed tents), 2019 (198 "ruang sehat" in
  Central Kalimantan that served 2,472 people) and 2026 ("rumah oksigen" at every puskesmas in smoke areas, ordered on
  17 October). No 2026 count of users was found.
- **School rules.** Since 28 August 2026 a national circular (SE Mendikdasmen 20/2026) ties the school mode to the
  daily air index (ISPU): partial remote learning from ISPU 101, remote learning for all above 200, all gatherings
  stopped above 300, each decision for at most 3 days. Malaysia closed schools when its API passed 200; Singapore
  considers closing only when the next day's PSI forecast is 300 or more.
- **What was done in 2026.** Kemenkes and regional governments mobilised 848 health workers by 27 August; the centre
  sent 1,210,230 masks by 23 October (besides regional stocks), oxygen concentrators and three air purifiers; health
  posts and oxygen rooms opened. At least 12,874 schools (about 1.43 million pupils) had moved to learning from home by 2 September.
  Six of seven provinces were on alert status by 21 August; Central Kalimantan declared an emergency response on
  31 August. Members of parliament asked for an outbreak (KLB) status; none was found declared.
- **The check the spec can fix:** set each regency's dated school orders against its smoke days, using the
  government's own trigger (ISPU above 200) as the yardstick, both ways round, and report "matched / not matched /
  undecidable" without verdict words. It is decidable only if the order register has start and end dates and the
  2026 smoke series is trusted at regency level (section 3).

---

## 1. What is known

### 1.1 Masks

**What tests measured (fit included).** Filtration of the mask material alone overstates protection; the numbers
below include leaks around the face.

| Mask, wearer | Measured | Source |
|---|---|---|
| N95, adults (no formal fit test) | “the N95 and CaN99 97-98% without fit testing” [V:ffe-cloth-medical-respirators-2025] | Tomkins et al., PLoS One 2025 (0.02–1 µm particles, 12 people) |
| N95, adults; wrong size | “The performance of N95 respirators in the wrong size had slightly decreased performance (90%-95% FFE).” [V:sickbert-bennett-2020-ffe] | Sickbert-Bennett et al., JAMA Intern Med 2020 |
| KN95/KF94, adults | “two KF94s, and three KN95s filtered 57-77%” [V:ffe-cloth-medical-respirators-2025] | Tomkins 2025 |
| Masks sold in Beijing, adults | “In the volunteer tests, the average total inward leakage (TIL) of BC ranged from 3% to 68% in the sedentary tests and from 7% to 66% in the active tests.” [V:cherrie-2018-beijing-masks] | Cherrie et al., Occup Environ Med 2018 (diesel exhaust) |
| Surgical/procedure masks, adults | “procedural face masks secured with elastic ear loops showing the lowest efficiency (38.1% overall FFE)” [V:sickbert-bennett-2020-ffe]; “for level 1 masks 52-60%, for level 3 masks 60-77%” [V:ffe-cloth-medical-respirators-2025] | Sickbert-Bennett 2020; Tomkins 2025 |
| Cloth masks | “Filtration efficiency for the cloth mask was 47-55%” [V:ffe-cloth-medical-respirators-2025]; against diesel particles, “the filtration efficiency for three particle sizes (30, 100, and 500 nm) ranged from 15% to 57%” [V:shakya-2017-cloth-masks] | Tomkins 2025; Shakya et al., JESEE 2017 (material on a test rig) |
| KN95 sold for children, Indonesian and Nepali children aged 6–13 | “Most fit factors were less than 10, i.e. less than 90 % reduction in exposure.” and “the respirators were generally too large for the children's faces to achieve a good fit.” [V:kn95-children-indonesia-nepal-fit-2025] | Sleeuwenhoek et al., Int J Hyg Environ Health 2025; tested in “Kathmandu, Nepal and Bandung, Indonesia.” [V:kn95-children-indonesia-nepal-fit-2025] |
| Paediatric N95 (Singapore, AIR+), children aged 7–14 | “The mask, with or without the MF, was found to be well fitting, comfortable and safe for use in children at rest and on mild exertion.” [V:goh-2019-child-n95] | Goh et al., Sci Rep 2019 (106 children; the trial Singapore's MOH cites) |

Children's own choices pull the other way: in focus groups in Bandung and Kathmandu, “the most popular types of
respirators had ear-loops rather than head-straps” [V:kn95-children-preferences-indonesia-nepal-2025] (Nila et al.,
PLoS One 2025), while the fit study found an extra ear-loop clip “was associated with increases in fit factor of 42
and 50 % for Indonesian and Nepalese respirators, respectively.” [V:kn95-children-indonesia-nepal-fit-2025]

The main reason masks under-perform is fit: “Many commercially available face masks may not provide adequate
protection, primarily due to poor facial fit.” [V:cherrie-2018-beijing-masks]. A modelling study for wildfire smoke
puts the factors in one line: “The filtration efficiency, bypass rate, and compliance rate (fraction of time and
population wearing the device) are the key factors governing exposure reduction potential and health benefits during
severe wildfire smoke events.” [V:kodros-2021-masks-geohealth] It estimates that N95s worn with a 5% leak cut
exposure “by more than a factor of 14” and that “natural-fiber and surgical masks offer reductions in the exposure of
1.9 and 1.7, respectively.” [V:kodros-2021-masks-geohealth] (both modelled, not measured on people).

**Field use.** No study was found that measured how much masks reduced what people breathed during an Indonesian
haze (Europe PMC searches in section 5). What exists on behaviour: in Sarawak, a state-wide survey of 481 adults found
“Only 25.6% achieved good self-care, while 49.3% were moderate” [V:sarawak-2026-haze-selfcare] (protective
behaviours in general, not masks alone). In 2016 Kemenkes said: “Masih banyak yang belum mengerti manfaat
menggunakan masker, terutama saat beraktifitas di luar rumah.” [V:kemkes-kemenkes-tanggapi-hasil-studi-kematian-a]
(≈ many still do not understand the benefit of masks outdoors; Kemenkes, 21 September 2016).

**What WHO says (quoted).**
- WHO fact sheet, 31 July 2026: “During heavy smoke conditions, it is important for individuals to reduce exposure to
  particle pollution from wildfire by:” [V:who-factsheet-wildfires-health] followed by “reducing activities
  outdoors” [V:who-factsheet-wildfires-health], “protecting indoor air from wildfire smoke”
  [V:who-factsheet-wildfires-health] and “seeking cleaner air spaces” [V:who-factsheet-wildfires-health]. The fact
  sheet does not mention masks.
- WHO Health Guidelines for Vegetation Fire Events, 1999 (written after the 1997 Indonesian haze): “The public should
  be advised that surgical masks are not very useful in preventing the inhalation of fine particle emission from
  vegetation fires. These masks generally cannot filter out particles less than 10 µm in size.”
  [V:who-1999-vegetation-fire-guidelines] and “During intense haze, the public should avoid outdoor activity, rather
  than put on a mask and stay outdoors for prolonged periods.” [V:who-1999-vegetation-fire-guidelines] (The 1999 line
  on surgical masks predates the fitted-filtration tests above, which measured 38–77% for surgical masks.)

**What Kemenkes says (quoted, with dates).**
- 15 October 2015: “penggunaan masker N95 tidak direkomendasikan pada anak-anak, Ibu hamil, Orang tua (lansia),
  Pasien dengan penyakit kardiovaskuler, penyakit paru kronik serta untuk penggunaan di dalam rumah.”
  [V:kemkes-penggunaan-masker-pada-asap-kebakaran-hu] (≈ N95 not recommended for children, pregnant women, the
  elderly, heart and chronic lung patients, or indoors) and, on surgical masks, “penetrasinya sekitar 60-70% partikel
  masih dapat masuk ke saluran napas.” [V:kemkes-penggunaan-masker-pada-asap-kebakaran-hu] (≈ about 60–70% of
  particles still get through).
- 21 August 2026, Menkes Budi Gunadi Sadikin: Kemenkes reports that he called masks “garis pertahanan pertama yang
  paling mudah diakses masyarakat ketika langit mulai kelabu tertutup asap” [V:kemkes-menkes-masker] (≈ the first and
  most accessible line of defence).
- 26 August 2026, Kemenkes's three-tier strategy, first tier: “pengurangan aktivitas di luar ruangan, penutupan rapat
  sirkulasi udara luar, penggunaan penyaring udara di dalam ruangan, kewajiban memakai masker respirator seperti N95,
  serta penerapan Perilaku Hidup Bersih dan Sehat” [V:kemkes-kemenkes-perkuat-perlindungan-kelompok-r] (≈ less
  outdoor activity, seal off outside air, indoor air filters, respirator masks such as N95, hygiene).
- 15 October 2026, Menkes: “Pesan saya, terutama untuk kelompok rentan, jangan keluar rumah.”
  [V:kemkes-menkes-imbau-kelompok-rentan-batasi-akti] and outdoors “masyarakat dianjurkan menggunakan masker, terutama
  masker N95 jika tersedia” [V:kemkes-menkes-imbau-kelompok-rentan-batasi-akti].
- 23 October 2026, Menkes in Palangka Raya: “Kalau tidak perlu, jangan keluar rumah, terutama balita, ibu hamil, dan
  orang tua. Kalau memang harus keluar, gunakan masker N95 dan pastikan dipakai dengan benar agar tidak ada celah dari
  sisi atas, bawah, maupun samping,” [V:kemkes-palangkaraya] (≈ if not necessary do not go out, especially toddlers,
  pregnant women and the elderly; if you must, use an N95 worn with no gaps).

**What Singapore's Ministry of Health says (quoted; page last updated 21 October 2026).**
- “N95 masks (or equivalent) are not needed for commuting from home to school or work.” [V:moh-sg-haze]
- “Our first advice is always to reduce exposure by staying indoors or reducing the duration and intensity of outdoor
  activity.” [V:moh-sg-faq-masks]
- On children: “Although there are currently no international certification standards for masks meant for use in
  children, the AIR+ KN95 Mask can be used (only where necessary) by children without heart and lung conditions to
  protect against the effect of haze, provided it maintains a well-fitted seal at all times.” [V:moh-sg-haze] and
  “For N95 masks (or equivalent) to be effective, it needs to maintain a well-fitted seal at all times, which may be
  difficult to achieve in young children.” [V:moh-sg-faq-masks]
- On other masks: “Surgical masks can also provide a barrier against larger irritant particles and can reduce
  discomfort and risk of infections during this time.” [V:moh-sg-haze] and “Cloth masks are generally not effective in
  filtering fine particles” [V:moh-sg-faq-masks].

### 1.2 Indoors

**How much smoke gets in (measured in Southeast Asia during smoke).**
- Palangka Raya, 2019 fire season, low-income homes: “during the wildfire season, the average outdoor PM2.5
  concentration (187 μg/m3) was moderately higher than the indoor concentration (162 μg/m3), indicating that indoor
  environments provided some protection at this time.” [V:infiltration-2019-indonesia-pregnant-full] The homes: “No
  homes had powered ventilation systems, and only 5% had air conditioners.” [V:infiltration-2019-indonesia-pregnant-full]
  and “windows and doors were shut whenever possible during the wildfire season, so indoor-outdoor air exchange
  occurred via uncontrolled leakages.” [V:infiltration-2019-indonesia-pregnant-full] Wooden houses fared worse than
  brick ones: “The concentrations of PM2.5 were found to be comparatively higher indoors in residential buildings with
  wood material than in brick houses.” [V:infiltration-2019-indonesia-pregnant-full] (Ardiyani et al., Heliyon 2023.
  A small sample, counted two ways in the paper: “9 low-income homes in Palangka Raya during the 2019 wildfire season”
  [V:infiltration-2019-indonesia-pregnant] in the abstract, “twelve during the wildfire season (August–October 2019)”
  [V:infiltration-2019-indonesia-pregnant-full] in the methods.)
- Bangkok and Chiang Mai, 2019 haze: “Indoor/Outdoor (I/O) ratios of PM 2.5 varied in Bangkok average was 0.76 for
  haze and 0.68 for non-haze period. The I/O ratio in Chiang Mai was 0.91 and 1.16 for haze and non-haze episode,
  respectively.” [V:thailand-2025-io-haze] (Kliengchuay et al., Heliyon 2025; 17 houses.)
- WHO 1999: “For non-air-conditioned homes or buildings, only limited protection from fine particle air pollution is
  gained by remaining indoors.” [V:who-1999-vegetation-fire-guidelines]

**Portable HEPA cleaners (measured).**
- Forest-fire smoke, British Columbia: “We found mean F(inf)+/-SD was 0.27+/-0.18 and 0.61+/-0.27 in winter (n=19) and
  summer (n=13), respectively, for days when HEPA filters were not used. Lower F(inf)+/-SD values of 0.10+/-0.08 and
  0.19+/-0.20 were found on corresponding days when HEPA filters were in place.” [V:barn-2008-hepa-forest-fire]
  (F(inf) = the share of outdoor particles that end up indoors; summer homes were the forest-fire ones.)
- Singapore, 2015 haze, naturally ventilated rooms: exposure to PM2.5 and its carcinogenic components “was reduced
  substantially by 62% ( p < 0.05) while using an air cleaner” [V:sharma-2017-erl-indoor-haze], but “extremely small
  hazardous particles were only partially removed by the air cleaner” [V:sharma-2017-erl-indoor-haze].
- Singapore, 2019 haze: “indoor air cleaners are more effective at mitigating human exposure to airborne particles and
  reducing health risk with less consumption of electricity and better cost-effectiveness compared to AC.”
  [V:singapore-2021-indoor-haze-mitigation]
- Health effects of air cleaners in general (not smoke-specific): a 2026 systematic review found “air purifiers
  significantly reduce indoor pollution levels, leading to substantial respiratory and cardiovascular benefits,
  particularly in high-risk populations.” [V:airpurification-health-sr-2026]

**Home-made fan filters (measured).**
- US EPA chamber with simulated wildfire smoke: the simplest box-fan-plus-filter unit “had a CADR of 111.2 ± 1.3 ft 3
  /min (CFM)” [V:holder-2022-diy-cleaner-smoke]; four filters in a cube raised it most: “using four filters in a
  Corsi-Rosenthal (CR) box design (261%)” [V:holder-2022-diy-cleaner-smoke]; and “The CADR was greatly reduced with
  filters heavily loaded with smoke, pointing to the need for frequent filter changes during smoke events.”
  [V:holder-2022-diy-cleaner-smoke] (CADR = clean air delivered per minute.)
- Homes in Washington State, 2024 smoke season: “HEPA portable air cleaners associated with a greater reduction than
  DIY box fan filters” [V:kingcounty-2026-clean-air-interventions].
- Indonesia (grey literature, Kopernik, 28 January 2018): “The FFU reduced 93% of PM2.55 while wet dacron and wet
  t-shirts reduced 33%6 and 7% respectively.” [V:kopernik-hazehacks] (the "5" and "6" are footnote markers; FFU = a fan
  with a HEPA filter). The wet-dacron figure is not Kopernik's own: “The test results for the wet dacron experiments
  originate from Surefilter, an Indonesia-based company that manufactures filters for the automobile market.”
  [V:kopernik-hazehacks] Test conditions are not given on the page.
- UNICEF and a local NGO tested a fan-and-filter unit in Palangka Raya homes with smoke from burnt wood chips (2017):
  “it is clear the challenge is greater in wooden homes than the more modern concrete ones in Palangka Raya because of
  issues related to over-heating once the rooms are sealed.” [V:unicef-2017-haze-proofing] No numbers published.
- A University of Tasmania trial of air cleaners in a Pontianak classroom (SMPN 14) was planned in 2021 and postponed:
  “due to the COVID-19 pandemic, as students are still studying online from their homes - this has resulted in
  postponing the project implementation” [V:kopernik-utas-classroom-air-cleaners]. No result was found.

**Wet cloth (dakron basah), the Indonesian official method.** Kemenkes has advised it since 2015 (home vents
“ditutup dengan kain basah” [V:kemkes-37806-4-ton-bantuan-telah-dikirimkan-ke-], 26 October 2015) and trained on it
in 2016 (“ruang/rumah aman asap dengan teknologi tepat guna” [V:kemkes-kemenkes-lakukan-upaya-cepat-tanggap-kur]). In 2019
a Kemenkes official said a trial with ITB measured air inside and outside classrooms: “Setelah diuji coba di beberapa
sekolah dan dilakukan pengukuran ISPU di dalam dan di luar kelas, ternyata udara lebih baik di dalam kelas karena
terpasang kain dakron,” [V:kemkes-cegah-masalah-kesehatan-akibat-karhutla-] (≈ after trials in several schools with
ISPU measured inside and outside, the air was better inside the classroom fitted with dacron cloth; 16 September 2019).
No published numbers from that trial were found. SE Mendikdasmen 20/2026 (28 August 2026) now prescribes it for every
school in a smoke area (section 1.3).

**Clean-air rooms and shelters in Indonesia.**

| Year | What | Use recorded | Source |
|---|---|---|---|
| 2015 | Social-affairs shelter in Palangka Raya used for babies and children: “rumah singgah di Palangkaraya digunakan untuk menjadi rumah tinggal sementara bagi bayi dan anak-anak yang terkena dampak asap.” [V:kemkes-rumah-singgah-lindungi-bayi-dari-kabut-a]; Kemenkes isolation tents “dilengkapi pendingin udara dan kedap asap” [V:kemkes-rumah-singgah-lindungi-bayi-dari-kabut-a] in “5 Provinsi yaitu Kalteng, Riau, Sumsel, Kalsel, Kalbar” [V:kemkes-darurat-kesehatan-kabut-asap-kemenkes-te] | none found | Kemenkes, 15 and 23 October 2015 |
| 2019 | Central Kalimantan: “ruang sehat dengan oksigen di Kalimantan Tengah ada 198 tempat” [V:kemkes-jaga-asupan-gizi-ibu-dan-anak-terdampak-] | “Selama beroperasi, ruang sehat telah melayani 2.472 orang di seluruh Provinsi Kalimantan Tengah.” [V:kemkes-jaga-asupan-gizi-ibu-dan-anak-terdampak-] (≈ served 2,472 people) | Kemenkes, 23 September 2019 |
| 2019 | Riau: “Pemerintah Provinsi Riau sediakan 75 ruang aman asap” [V:kemkes-pemprov-riau-sediakan-75-ruang-aman-asap], “dilengkapi dengan kipas pembuang udara, AC, air purifier, dan kain untuk menutup jendela.” [V:kemkes-pemprov-riau-sediakan-75-ruang-aman-asap]; also “kurang lebih 22 rumah singgah” [V:kemkes-pemda-riau-bangun-rumah-singgah-bagi-war] | none found | Kemenkes, 17 and 20 September 2019 |
| 2019 | Palangka Raya city: “Total ada 14 ruang oksigen yang disiagakan bagi warga terdampak Karhutla.” [V:kemkes-ruang-oksigen-upaya-dinkes-kota-palangka] | none found | Kemenkes, 18 September 2019 |
| 2026 | Oxygen rooms: “Kemenkes menyiagakan Rumah Oksigen, yakni ruangan kedap asap yang dilengkapi penyaring udara dan oksigen konsentrator untuk memulihkan pernapasan warga yang mengalami keluhan sesak napas akut.” [V:kemkes-kemenkes-perkuat-perlindungan-kelompok-r] (26 Aug); on 17 Oct Menkes ordered “Seluruh Puskesmas di wilayah terdampak wajib membuka layanan rumah oksigen” [V:kemkes-tambahan-masker-rumah-oksigen]; posts and oxygen rooms in “Kabupaten Barito Utara, Barito Timur, dan Kota Palangkaraya” [V:kemkes-7prov]; a youth group: “Karang Taruna Provinsi Kalimantan Tengah membuka rumah oksigen di Kelurahan Petuk Katimpun, Kota Palangka Raya” [V:infopublik-rumah-oksigen-palangkaraya] (25 August); no 2026 count of rooms found (trap 18) | none found | Kemenkes, 21 and 26 Aug, 18 Oct 2026 |
| 2026 | Schools: “ruang kelas aman asap di sekolah rujukan tiap kecamatan terdampak” [V:kemendikdasmen-sp-16065] | none found | Kemendikdasmen, 22 Aug 2026 |

Kemenkes's 2019 definition of who the shelters are for: “Rumah singgah bukan tempat memindahkan orang dari rumah ke
satu ruangan, melainkan khusus bagi warga yang bagian dalam rumahnya memang sudah dipenuhi asap,”
[V:kemkes-pemda-riau-bangun-rumah-singgah-bagi-war] (≈ not for moving people out of their homes, only for those whose
homes are already full of smoke; Menkes Nila Moeloek, 17 September 2019). WHO 1999 on shelters: “Susceptible
individuals who do not have access to other air-conditioned environments should be allowed free access to emergency
shelters.” [V:who-1999-vegetation-fire-guidelines] and “However, the risk of infection from over-crowding within these
premises has also to be considered.” [V:who-1999-vegetation-fire-guidelines]

**Singapore, 2026.** “All classrooms of primary and secondary schools, junior colleges/Millennia Institute, MOE
Kindergartens and Special Education schools have been equipped with air purifiers” [V:nea-haze-measures-aug2026];
community rooms: “Air-conditioned rooms in all Community Centres/Clubs (CC) and selected Residents’ Committee (RC)
Centres/Residents’ Network (RN) Centres will be on standby for members of the public who want to seek respite from the
haze, should the 24-hour PSI reading cross into the Very Unhealthy level (PSI >200).” [V:nea-haze-measures-aug2026]
(NEA, 4 September 2026). N95 masks were handed out to vulnerable groups from 14 October and haze shelters opened
[S: https://www.thestar.com.my/aseanplus/aseanplus-news/2026/10/15/singapore-haze-shelters-to-open-n95-masks-to-be-distributed-amid-worsening-haze].

### 1.3 School closures and warnings: the rules

**Indonesia's air index (ISPU).** Permen LHK P.14/2020 sets five categories and is computed hourly:
“Perhitungan ISPU sebagaimana dimaksud dalam Pasal 4 dan Pasal 5 dilakukan setiap 1 (satu) jam dari data pemantauan 24
(dua puluh empat) jam secara terusmenerus.” [V:permen-lhk-14-2020-ispu] (BN 774/2020; “Ditetapkan di Jakarta pada
tanggal 13 Juli 2020” [V:permen-lhk-14-2020-ispu]). The annex tables in the official PDF are images; the PM2.5 bands
are given in text by BMKG: “0-15,5 µg/m³ Baik 15,6-55,4 µg/m³ Sedang 55,5-150,4 µg/m³ Tidak Sehat 150,5-250,4 µg/m³
Sangat Tidak Sehat >250,5 µg/m³ Berbahaya” [V:bmkg-pm25-page]. So the school triggers below correspond to 24-hour
PM2.5 of about 55.4 (ISPU 100), 150.4 (ISPU 200) and 250.4 μg/m³ (ISPU 300); an opinion piece states the same
equivalence for ISPU 300: “yang secara konsentrasi setara dengan PM2,5 di atas kurang lebih 250,4 mikrogram per meter
kubik” [V:greennetwork-permenlh-5-2026]. The official annex should be read before the spec fixes these numbers.

The advice the KLH portal attaches to each category (text extracted from the portal's code, 29 October 2026):

| ISPU | Category definition (portal) | Advice (portal) |
|---|---|---|
| 0–50 Baik | “Tingkat kualitas udara yang sangat baik, tidak memberikan efek negatif terhadap manusia, hewan, tumbuhan.” [V:ispu-portal-advice] | “Sangat baik untuk melakukan kegiatan di luar ruangan.” [V:ispu-portal-advice] |
| 51–100 Sedang | “Tingkat kualitas udara masih dapat diterima pada kesehatan manusia, hewan dan tumbuhan.” [V:ispu-portal-advice] | “Kelompok sensitif: Kurangi aktivitas fisik yang terlalu lama atau berat.” [V:ispu-portal-advice] |
| 101–200 Tidak Sehat | “Tingkat kualitas udara yang bersifat merugikan pada manusia, hewan dan tumbuhan.” [V:ispu-portal-advice] | “Setiap orang: Kurangi aktivitas fisik yang terlalu lama di luar ruangan.” [V:ispu-portal-advice] |
| 201–300 Sangat Tidak Sehat | “Tingkat kualitas udara yang dapat meningkatkan resiko kesehatan pada sejumlah segmen populasi yang terpapar.” [V:ispu-portal-advice] | “Kelompok sensitif: Hindari semua aktivitas di luar ruangan, perbanyak aktivitas di dalam ruangan atau jadwalkan ulang.” [V:ispu-portal-advice] |
| ≥301 Berbahaya | “Tingkat kualitas udara yang dapat merugikan kesehatan serius pada populasi dan perlu penanganan cepat.” [V:ispu-portal-advice] | “Kelompok sensitif: Tetap di dalam ruangan dan hanya melakukan sedikit aktivitas. Setiap orang: Hindari seluruh aktivitas di luar ruangan.” [V:ispu-portal-advice] |

**The national school rules, 2015 to 2026.**
- **2015.** SE Mendikbud 90623/MPK/LL/2015, 23 October 2015: “Nilai ambang batas ISPU berbahaya adalah 200 untuk PAUD
  dan sekolah dasar/sederajat, serta 300 untuk seluruh tingkat mulai dari PAUD sampai sekolah menengat atas/sederajat”
  [V:setkab-2015-mendikbud-ispu] (≈ close PAUD and primary above ISPU 200, all levels above 300), with an exception:
  “Satuan pendidikan yang telah dipastikan aman dapat digunakan untuk kegiatan belajar mengajar walau ISPU di atas
  ambang berbahaya” [V:setkab-2015-mendikbud-ispu] (Setkab, 25 October 2015). This ISPU was the 1997 index, not the
  2020 one (trap 5).
- **2019.** Mendikbud Muhadjir Effendy, 11 September 2019: “Ya kalau memang tidak mungkin masuk sekolah ya jangan
  sekolah tetapi belajar tetap jalan.” [V:detik-2019-se8-mendikbud] A circular, “Surat Edaran Mendikbud Nomor 8 Tahun 2019
  tentang Penanganan Pendidikan pada Daerah Terdampak Bencana Asap”, signed 16 September 2019, is reported
  [S: https://m.jpnn.com/news/2-skema-penentuan-libur-sekolah-di-daerah-terdampak-kabut-asap]; its text was not
  obtained.
- **2026.** SE Mendikdasmen 20/2026, signed “28 Agustus 2026” [V:se-mendikdasmen-20-2026] (scanned copy hosted by
  majelistabligh.id; the Sanggau regent's circular cites it: “sesuai dengan Surat Edaran Menteri Pendidikan Dasar dan
  Menengah Nomor 20 Tahun 2026” [V:se-bupati-sanggau-2026-09-03]).
  Its table, transcribed from the scan:

| ISPU | Mode | Key lines (quoted from the scan) |
|---|---|---|
| 1–50 Baik | full face-to-face | (normal) |
| 51–100 Sedang | full face-to-face | outdoor activity limited, masks ready (OCR text broken; not quoted) |
| 101–200 Tidak Sehat | limited face-to-face; remote for vulnerable groups | “PAUD, SD kelas I-III, SLB, dan peserta didik dengan penyakit penyerta beralih ke pembelajaran jarak jauh.” [V:se-mendikdasmen-20-2026] |
| 201–300 Sangat Tidak Sehat | remote learning | “Tatap muka dihentikan sementara.” [V:se-mendikdasmen-20-2026] |
| >300 Berbahaya | remote learning | “Seluruh kegiatan berkumpul di satuan pendidikan dihentikan.” [V:se-mendikdasmen-20-2026] “Prioritas evakuasi dan perlindungan kesehatan.” [V:se-mendikdasmen-20-2026] |

  Other rules in the circular that matter for any check:
  - Which value counts: the daily regency ISPU from KLH and/or BMKG, and if they differ, “menggunakan nilai dengan
    kategori paling berisiko sebagai dasar pengambilan keputusan (prinsip kehati-hatian).” [V:se-mendikdasmen-20-2026]
  - Where there is no station: “Dalam hal wilayah belum memiliki stasiun pemantau kualitas udara, digunakan nilai ISPU
    kabupaten/kota terdekat disertai pengamatan visual jarak pandang.” [V:se-mendikdasmen-20-2026]
  - Who decides: “Penetapan perubahan moda pembelajaran dilakukan oleh bupati/wali kota melalui dinas pendidikan
    kabupaten/kota untuk satuan pendidikan anak usia dini, sekolah dasar, dan sekolah menengah pertama, serta oleh
    gubernur melalui dinas pendidikan provinsi untuk sekolah menengah atas, sekolah menengah kejuruan, dan sekolah luar
    biasa” [V:se-mendikdasmen-20-2026]; heads of school may act at once: “kepala satuan pendidikan dapat mengambil
    langkah pengamanan segera berupa penghentian kegiatan luar ruangan, pemulangan lebih awal, atau pengalihan pada
    pembelajaran jarak jauh” [V:se-mendikdasmen-20-2026].
  - How long: “Keputusan perubahan moda pembelajaran ditetapkan untuk jangka waktu paling lama 3 (tiga) hari dan
    dievaluasi setiap hari berdasarkan perkembangan nilai ISPU.” [V:se-mendikdasmen-20-2026]
  - Records: schools monitor twice a day (“Pemantauan kualitas udara dilakukan paling sedikit 2 (dua) kali sehari,
    yaitu sebelum kegiatan pembelajaran dimulai dan pada pertengahan hari, serta dicatat oleh satuan pendidikan.”
    [V:se-mendikdasmen-20-2026]) and report daily: “Kepala satuan pendidikan melaporkan status pembelajaran harian yang
    paling sedikit memuat nilai ISPU, moda pembelajaran yang diterapkan, jumlah peserta didik terdampak, dan kejadian
    gangguan kesehatan” [V:se-mendikdasmen-20-2026]. These daily reports would be the ideal record; they are not public
    (section 2).
  - Smoke-safe classroom: “Satuan pendidikan pada daerah terdampak menyiapkan paling sedikit 1 (satu) ruang kelas aman
    asap sebagai ruang perlindungan sementara, dengan menutup ventilasi menggunakan busa/dakron lembap, memasang tirai
    kain lembap” [V:se-mendikdasmen-20-2026].
- **KLH's circular to regional heads, SE 17/2026 of 21 August 2026** (“KLH juga telah menerbitkan Surat Edaran Nomor 17
  Tahun 2026 pada 21 Agustus 2026.” [V:infopublik-klh-se17-2026]). Its text was not obtained; Katadata quotes it: “pemda
  diminta bertindak dengan menghentikan kegiatan luar ruangan yang tidak esensial, menerapkan sistem pembelajaran jarak
  jauh atau meliburkan sementara kegiatan belajar mengajar apabila kondisi terus menerus berlangsung dan meluas, serta
  menerapkan work from home bagi ASN atau pekerja yang memungkinkan melakukan pekerjaannya dari rumah.”
  [V:katadata-klh-se17-2026] (≈ stop non-essential outdoor activity, move schools to remote learning or close them if
  conditions persist and spread, let civil servants work from home; 9 October 2026).
- **A new emergency ladder, reported only.** Permen LH/BPLH 5/2026 (“Ditetapkan: 12 Mei 2026”
  [V:paralegal-permenlh-5-2026]) is said to add an air-pollution emergency status in three levels. An opinion piece by a party to the Jakarta air case
  reports the thresholds: “Status peringatan dini, tingkatan paling ringan dari tiga jenjang darurat, baru ditetapkan
  ketika PM2,5 di satu atau lebih stasiun pemantauan mencapai 255 mikrogram per meter kubik dalam 24 jam”
  [V:greennetwork-permenlh-5-2026] and “Status siaga baru aktif di 310, dan darurat penuh di 365.”
  [V:greennetwork-permenlh-5-2026] The regulation's own text was not obtained (a JDIH file that looked like it turned
  out to be Permen LH 6/2026). Not to be used until read.
- **Malaysia.** Schools were closed when the API passed 200: “A total of 107 schools in Serian were ordered to close
  temporarily after the Air Pollutant Index (API) reading exceeded 200 in the division.” [V:thestar-serian-107-schools]
  (13 August 2026); the same instruction was reported in 2019 [S: https://www.malaysiakini.com/news/492188]. The haze
  emergency followed an API above 500: “He said this was in accordance with the National Disaster Management Agency
  (Nadma) Directive No. 1, which stipulates the declaration of a haze emergency by the federal government with consent
  from the Yang di-Pertuan Agong.” [V:thestar-serian-emergency], “the emergency is confined to Serian, where the air
  pollutant index (API) exceeded the very hazardous level of 500 yesterday.” [V:thestar-serian-emergency] and “The
  emergency will remain in place until the API drops below 500” [V:thestar-serian-emergency] (5 September 2026). Malaysia's API is a 24-hour running average: “Note: API is calculated
  based on 24hr running average of the most dominant parameter.” [V:thestar-johor-schools-oct8-9]
- **Singapore.** Minister for Education Desmond Lee, 16 October 2026: “If the 24-hour PSI forecast the day before for
  the next day is in the hazardous range and is 300 and above, MOE, MSF and ECDA will strongly encourage parents and
  guardians to keep their infants and young children at home. MOE will consider closing schools and transitioning to
  home-based learning for younger students from preschool up to secondary school.” [V:moe-sg-2026-10-16-haze] Below
  that, schools stay open with purifiers: “When the 1-hour PM2.5 reading reaches the high range [151 - 250], students
  will remain in enclosed indoor spaces with air purifiers operating.” [V:moe-sg-2026-10-16-haze]
- **WHO 1999 on schools:** “Depending upon building designs, exposure inside schools are likely to be similar to those
  in homes or businesses.” [V:who-1999-vegetation-fire-guidelines]

### 1.4 School orders in 2026

**National counts (Kemendikdasmen).**
- By 22 August: “PJJ tersebut dilakukan oleh 3.524 satuan pendidikan dengan jangkauan 571.338 murid”
  [V:kemendikdasmen-sp-16065] in seven jurisdictions of Kalimantan (exposure data “per 11 Agustus 2026”
  [V:kemendikdasmen-sp-16065]).
- By 2 September: “Hingga 2 September 2026, tercatat 12.874 satuan pendidikan dengan sekitar 1,43 juta peserta didik
  telah melaksanakan pembelajaran dari rumah di enam provinsi terdampak.” [V:infopublik-12874-sekolah], of which
  “sebanyak 9.683 satuan pendidikan berada di Kalimantan Barat” [V:infopublik-12874-sekolah]. The Director-General:
  “Belajar di rumah bukan berarti libur.” [V:infopublik-12874-sekolah] (≈ learning at home is not a holiday).
- No national count after 2 September was found.

**Dated orders found (a start for the register, not the register).** Mode words matter: PJJ = remote learning,
BDR = learning from home, libur = closed.

| Province | Place | Order | Window | Source |
|---|---|---|---|---|
| Kalimantan Tengah | Palangka Raya | Disdik letter 27 Jul (masks, less outdoor activity); SE 29 Jul: heads of school may adjust “apabila kualitas udara di lingkungan sekolah berada pada kategori tidak sehat, sangat tidak sehat, atau berbahaya” [V:rri-palangkaraya-se-disdik-2] | from 29 Jul | RRI, 31 Jul; the earlier letter: “Imbauan tersebut tertuang dalam surat Dinas Pendidikan Kota Palangka Raya tertanggal 27 Juli 2026” [V:rri-palangkaraya-se-disdik-1] |
| Kalimantan Tengah | Palangka Raya | letter “Nomor 100.3.4.4/4415/Disdik.Umpeg/X/2026 yang diterbitkan pada 14 Oktober 2026” [V:pojoksatu-palangkaraya-pjj-19okt]; PJJ PAUD–SMP “berlaku selama tiga hari, terhitung sejak 19 Oktober 2026” [V:pojoksatu-palangkaraya-pjj-19okt], based on ISPU checks “pada 15, 16, 17, dan 18 Oktober 2026” [V:pojoksatu-palangkaraya-pjj-19okt] | 19–21 Oct | Pojoksatu, 19 Oct |
| Kalimantan Tengah, Barat, Selatan | seven jurisdictions | PJJ by 22 Aug, “meliputi wilayah Pemerintah Provinsi Kalimantan Barat, Pemerintah Kota Pontianak, Pemerintah Kabupaten Kubu Raya, Pemerintah Kabupaten Kayong Utara, Pemerintah Kota Palangka Raya, Pemerintah Kabupaten Kotawaringin Timur, dan Pemerintah Kota Banjarbaru” [V:kemendikdasmen-sp-16065] | by 22 Aug | Kemendikdasmen |
| Kalimantan Selatan | Banjarbaru | Disdik SE of 21 Aug: “seluruh satuan pendidikan memberlakukan PJJ mulai tanggal 24 s.d. 28 Agustus 2026” [V:kemendikdasmen-sp-16065] | 24–28 Aug | Kemendikdasmen |
| Kalimantan Barat | Pontianak | Mayor, 30 Aug: “belajar untuk saat ini secara daring, sampai cuaca membaik” [V:koranjakarta-pontianak-banjar-daring] (open-ended); province letter to SMA/SMK/SLB “tertanggal 29 Agustus 2026” [V:koranjakarta-pontianak-banjar-daring]; face-to-face again “mulai Senin, 28 September 2026” [V:infopublik-pontianak-28sep] under edaran “B/400.7.15.5/1166/DISDIKBUD/2026” [V:infopublik-pontianak-28sep] | to 27 Sep; start date conflicts (trap 9) | Koran Jakarta 31 Aug; InfoPublik 28 Sep |
| Kalimantan Barat | Sanggau | SE Bupati 400.3.1/54/DIKBUD-B/2026, set 4 Sep: BDR “yang mulai dilaksanakan dari tanggal 7 s.d 11 September 2026 dan masuk kembali pada tanggal 14 September 2026” [V:se-bupati-sanggau-2026-09-03], following “penetapan status TANGGAP DARURAT” [V:se-bupati-sanggau-2026-09-03] and ISPU “SANGAT TIDAK SEHAT” [V:se-bupati-sanggau-2026-09-03] | 7–11 Sep (an extension) | Sanggau regent (primary) |
| Riau | Pekanbaru | SE Disdik “Nomor B.400.3.1/Disdik/30/2026” [V:infopublik-pekanbaru-pjj-perpanjang]: PJJ extended “selama satu hari, yakni pada Rabu (9/9/2026)” [V:infopublik-pekanbaru-pjj-perpanjang]; later PJJ PAUD–SMP “diperpanjang hingga 10 Oktober 2026” [V:infopublik-pekanbaru-pjj-10okt]; first SE of 23 Aug, PJJ from 24 Aug [S: https://achmadnurhidayat.id/kabut-asap-pekanbaru-liburkan-sekolah] | Aug–Oct, several windows | InfoPublik 10 Sep, 8 Oct |
| Jambi | Province | Governor, 25 Aug: “mulai hari ini kami akan meliburkan sekolah, baik tingkat PAUD, SD, SMP hingga SMA di Jambi” [V:cna-jambi-sekolah-libur], with “Surat Edaran Gubernur Jambi Nomor 1835/SE/DLH-3/2026” [V:cna-jambi-sekolah-libur] | from 25 Aug; end not found | CNA Indonesia, 25 Aug |
| Kalimantan Selatan | Banjar regency | “Pemerintah Kabupaten (Pemkab) Banjar, Kalimantan Selatan (Kalsel) juga menyiapkan Pembelajaran Jarak Jauh (PJJ)” [V:koranjakarta-pontianak-banjar-daring]; “271 Sekolah di Banjar Terapkan PJJ” [T: https://www.rctiplus.com/news/detail/nasional/5463718/kabut-asap-karhutla-makin-pekat--271-sekolah-di-banjar-terapkan-pjj] | late Aug | Koran Jakarta; RCTI+ |
| Kalimantan Selatan | Banjarmasin | PJJ TK–SMP extended 21–23 Sep [S: https://www.metrotvnews.com/read/NLMC8gxJ-kualitas-udara-berbahaya-disdik-banjarmasin-perpanjang-pjj] | 21–23 Sep | Metro TV |
| Sumatera Utara, Sulawesi Tenggara | Sumut province; Samosir; Kendari | PJJ 16–21 Oct (Sumut), 19–21 Oct (Samosir), 16–23 Oct (Kendari) [S: https://pojoksatu.id/edugov/kabut-asap-karhutla-sekolah-di-sumut-pjj-hingga-21-oktober-simak-lagi-aturan-kemendikdasmen; T: https://www.rctiplus.com/news/detail/inews/5495655/dampak-kabut-asap-karhutla--siswa-di-kendari-pjj-hingga-23-oktober] | mid-Oct | outside Kemenkes's seven provinces |

**Statements around closures (quoted, not interpreted).** A video of a meeting of Central Kalimantan's education
office circulated in late August; detikHealth quotes it: “Ketika sekolah libur dikarenakan asap, akan mengakibatkan
dapur-dapur MBG mati, kantin-kantin mati,” [V:detik-menkes-sekolah-mbg] (≈ when schools close for smoke, the free-meal
kitchens and canteens stop). Menkes, 1 September 2026: “Kalau sekolah nggak sekolah itu bukan wewenang saya,”
[V:detik-menkes-sekolah-mbg] (≈ whether schools open is not my authority) and “Dia sekolah maupun tinggal di rumah sama
saja, terkena eksposur terhadap udara,” [V:detik-menkes-sekolah-mbg] (≈ at school or at home, the child is exposed
either way).

**Malaysia and Singapore, 2026.**
- Sarawak: 107 schools in Serian closed (reported 13 August, quoted in 1.3) [V:thestar-serian-107-schools]; “HAZE
  has forced the closure of 591 schools across 10 districts in Sarawak, affecting nearly 200,000 students.” [F:
  https://www.thevibes.com/articles/news/126388/sarawak-haze-shuts-591-schools-across-10-districts, 20 August]; for
  7–11 September, “563 primary schools involving 108,477 pupils and 84 secondary schools with a total of 90,082
  students” [V:thestar-serian-emergency]; a haze emergency: “A state of emergency has been declared in Serian,
  Sarawak, due to the worsening haze situation there.” [V:thestar-serian-emergency] (reported 5 September; the request
  was made on 4 September), lifted on 7 September [S: https://www.theborneopost.com/2026/09/07/emergency-declaration-in-serian-lifted-as-haze-situation-improves/].
- Johor: “All schools in Johor will be closed for two days on Thursday and Friday (Oct 8 and 9) due to the worsening
  haze and deteriorating air quality across the state.” [V:thestar-johor-schools-oct8-9]; extended to 12–16 October
  and 19–23 October; schools in Johor, Melaka and Negeri Sembilan closed on 14 October [S: https://www.thestar.com.my/news/nation/2026/10/10/haze-all-schools-in-johor-to-remain-closed-for-another-five-days-from-oct-12-16;
  https://www.thestar.com.my/news/nation/2026/10/13/haze-schools-in-johor-melaka-negri-and-several-other-districts-to-close-oct-14].
- Singapore: no school closure found up to 16 October; at the start, “While schools remain open and national
  examinations proceed as scheduled” [V:nea-haze-measures-aug2026]. Its 24-hour PSI entered the unhealthy range on
  4 September: “This is the first time the PSI has entered the Unhealthy range due to haze since 8 October 2023.”
  [V:nea-haze-measures-aug2026]

**How closures can be set against smoke days without judging them.**
1. Use the government's own trigger as the yardstick (SE 20/2026: ISPU above 200 for all pupils; 101–200 for the
   vulnerable), not a threshold of ours.
2. Count both ways: smoke days with an order, and order days without smoke. Both have lawful reasons (forecasts,
   visibility, the 3-day window, a head of school's call).
3. Say which value we used and that the dinas may have used another (the worse of KLH and BMKG, or a neighbour's
   station, or visibility). A mismatch is first a measurement difference.
4. Mark days near the threshold "undecidable" rather than forcing a call.
5. Show days on a calendar per regency, not a score or a ranking of regencies.
6. Report wording: "Schools in X were learning from home on N of the M school days when the air was above the rule's
   trigger, and on K days when it was below", with no "late", "failed" or "too slow".

### 1.5 The 2026 health response, dated

| Date (2026) | Action or statement | Source |
|---|---|---|
| May | Kemenkes alert circular to all regional heads: “ketika Kemenkes menerbitkan Surat Edaran Kewaspadaan terkait potensi krisis akibat kemarau dan polusi udara kepada seluruh kepala daerah.” [V:kemkes-kemenkes-perkuat-perlindungan-kelompok-r] (number not found) | Kemenkes, 26 Aug |
| 21 Aug | “Lebih dari 3 juta warga di 37 kabupaten/kota terpapar langsung kabut asap” [V:kemkes-7prov]; “Kementerian Kesehatan (Kemenkes) mengerahkan 314 tenaga medis/tenaga kesehatan” [V:kemkes-7prov]; logistics “278.940 buah masker, 56 unit Oxygen Concentrator (OC)” [V:kemkes-7prov]; “Enam diantaranya telah menetapkan status siaga darurat bencana” [V:kemkes-7prov] (six of seven provinces on alert); “program "Oase Udara" juga dijalankan di fasilitas kesehatan Kalimantan Barat” [V:kemkes-7prov] | Kemenkes |
| 21 Aug | KLH circular to regional heads: “KLH juga telah menerbitkan Surat Edaran Nomor 17 Tahun 2026 pada 21 Agustus 2026.” [V:infopublik-klh-se17-2026] (content in 1.3) | InfoPublik, 17 Sep |
| 22 Aug | Kemendikdasmen to activate “Posko Pendidikan Darurat Karhutla di lima provinsi prioritas, memberlakukan pelaporan status pembelajaran harian melalui Dapodik, dan mendistribusikan bantuan berupa masker medis dan paket kesehatan kepada satuan pendidikan terdampak.” [V:kemendikdasmen-sp-16065] | Kemendikdasmen |
| 26 Aug | “Kemenkes telah memobilisasi 321 tenaga kesehatan tambahan” [V:kemkes-kemenkes-perkuat-perlindungan-kelompok-r]; “262.000 masker medis dan N95, 119 unit oksigen konsentrator, 40.000 pasang sarung tangan medis, serta 4.900 set Alat Pelindung Diri” [V:kemkes-kemenkes-perkuat-perlindungan-kelompok-r] | Kemenkes |
| 27–28 Aug | Situation report: “Total penduduk terdampak mencapai 10.674.201 orang.” [V:kemkes-kemenkes-siap-siaga-hadapi-dampak-karhut]; “tercatat 848 tenaga kesehatan telah dimobilisasi di tujuh provinsi terdampak Karhutla.” [V:kemkes-kemenkes-siap-siaga-hadapi-dampak-karhut]; regional governments “telah dimobilisasi 394.385 masker” [V:kemkes-kemenkes-siap-siaga-hadapi-dampak-karhut]; “Pusat Krisis Kesehatan Kemenkes telah mendistribusikan 432.000 masker, 169 unit oksigen konsentrator, 40.000 pasang handscoon, 4.900 APD, serta tiga unit air purifier ke sejumlah wilayah terdampak” [V:kemkes-kemenkes-siap-siaga-hadapi-dampak-karhut]; “penyiapan 1.691 Puskesmas, 360 rumah sakit rujukan, dan 87 Labkesmas” [V:kemkes-kemenkes-siap-siaga-hadapi-dampak-karhut]; Riau: “kami sudah membagikan sekitar 69.000 masker di 12 kabupaten/kota” [V:kemkes-kemenkes-siap-siaga-hadapi-dampak-karhut] | Kemenkes, 28 Aug |
| 28 Aug | Vice-Minister Dante, orally: “Kita sudah mengirimkan kira-kira 5,3 juta masker ke seluruh provinsi yang terdampak tersebut secara total. Itu ada yang sudah ada di Dinas Provinsi, sudah ada di Dinas Kesehatan Kabupaten” [V:investortrust-53juta-masker] (a different scope from the written release the same day; trap 1) | Investortrust |
| 28 Aug | SE Mendikdasmen 20/2026 signed: “28 Agustus 2026” [V:se-mendikdasmen-20-2026] | scan of the circular |
| 31 Aug | Central Kalimantan emergency response: “Tanggap darurat selama satu bulan, sejak hari ini 31 Agustus sampai dengan 29 September,” [V:rcti-kalteng-tanggap-darurat] (Governor Agustiar Sabran) | iNews via RCTI+, 1 Sep |
| 1 Sep | Menkes: “kita sudah kirim lebih dari 5 juta masker dan juga oksigen konsentrator” [V:detik-menkes-sekolah-mbg] | detikHealth |
| 2 Sep and 16 Oct | Members of Komisi IX DPR ask for an outbreak (KLB) or national health-crisis status [S: https://rmol.id/read/2026/10/16/725176/kasus-ispa-akibat-karhutla-tembus-283-ribu-komisi-ix-dpr-desak-klb-nasional; https://www.rctiplus.com/news/detail/terkini/5464320/dpr-minta-pemerintah-tetapkan-status-klb-di-daerah-terdampak-ispa-imbas-karhutla]; no declaration found | press |
| 22 Sep | KLH and Kemenkes put air-quality data into SatuSehat: “resmi mengintegrasikan data pemantauan kualitas udara ke dalam platform SatuSehat” [V:klh-kemenkes-satusehat-2026]; KLH: “Khusus untuk Kalimantan Tengah dan Kalimantan Selatan, kondisinya terpantau berada pada posisi berbahaya,” [V:klh-kemenkes-satusehat-2026] | KLH, 23 Sep |
| 15 Oct | Menkes advice to vulnerable groups (section 1.1) | Kemenkes |
| 15 Oct | New BNPB head on a national disaster status: it would depend on the assessment, “apakah nasional atau daerah” [S: https://www.rctiplus.com/news/detail/idxchannel/5494668/tanggapan-kepala-bnpb-yang-baru-soal-desakan-karhutla-ditetapkan-sebagai-bencana-nasional]; no national status found | press |
| 17 Oct | Daily coordination meeting with the seven provinces (“Pertemuan harian ini” [V:kemkes-tambahan-masker-rumah-oksigen]); Menkes: “Kirimkan segera 500 ribu masker tambahan untuk setiap provinsi terdampak, beserta oxygen concentrator, dan pasokan obat-obatan yang jumlahnya disesuaikan dengan kebutuhan daerah. Seluruh Puskesmas di wilayah terdampak wajib membuka layanan rumah oksigen dan menjamin ketersediaan obat-obatan, khususnya untuk penanganan ISPA dan diare” [V:kemkes-tambahan-masker-rumah-oksigen]; Posyandu home visits “saat masyarakat diimbau bertahan di dalam rumah” [V:kemkes-tambahan-masker-rumah-oksigen] | Kemenkes, 18 Oct |
| 23 Oct | Palangka Raya: “penyaluran tambahan 137 ribu masker N95” [V:kemkes-palangkaraya]; “Hingga saat ini, pemerintah pusat telah menyalurkan 1.210.230 masker ke berbagai daerah terdampak karhutla, terdiri atas 1.001.680 masker medis 3-ply dan 208.550 masker KN95/N95. Distribusi ini di luar ketersediaan dan diatribusi yang dilakukan oleh pemerintah daerah.” [V:kemkes-palangkaraya]; at RSUD dr. Doris Sylvanus “jumlah pasien meningkat hingga tiga kali lipat” [V:kemkes-palangkaraya] | Kemenkes |

**Emergency statuses found (BNPB's own list was not found; these are provincial and regency decisions).**

| Place | Status and dates | Source |
|---|---|---|
| Kalimantan Barat (province) | siaga darurat bencana asap “sudah dimulai sejak 2 Februari dan akan berakhir sampai 15 November 2026” [V:rri-kalbar-siaga-15nov]; tanggap darurat extended to 20 Sep [S: https://www.metrotvnews.com/read/NP6CLGp0-pemprov-kalbar-perpanjang-status-darurat-asap-karhutla-hingga-20-september] | RRI, 28 Jul |
| Kalbar regencies | by 28 Jul, “ada 8 kabupaten yang juga telah menetapkan status siaga darurat bencana asap” and “terdapat 2 kabupaten sudah pernah menetapkan status tanggap darurat bencana asap yaitu Sambas dan Mempawah” [V:rri-kalbar-siaga-15nov]; Bengkayang emergency response 31 Aug–14 Sep [S: https://www.metrotvnews.com/read/b3JC51xZ-bengkayang-naikkan-status-karhutla-jadi-tanggap-darurat]; Sanggau: “Menindaklanjuti penetapan status TANGGAP DARURAT” [V:se-bupati-sanggau-2026-09-03] (by 4 Sep) | RRI, 28 Jul |
| Jambi (province) | “Status Siaga Darurat Karhutla telah ditetapkan sejak April dan berlaku hingga November 2026.” [V:rri-jambi-siaga-apr-nov] | RRI, 8 Jul |
| Kalimantan Tengah (province) | emergency response 31 Aug–29 Sep (quoted in 1.5) [V:rcti-kalteng-tanggap-darurat]; alert 26 May–31 Oct under Kepgub 100.3.31/142/2026 [S: https://mongabay.co.id/2026/08/28/gambut-kalimantan-tengah-terus-membara/] | |
| Kalteng cities/regencies | Palangka Raya emergency response extended to 9 Nov; Kotawaringin Timur to 15 Oct; Kapuas to 13 Oct [S: https://kabar24.bisnis.com/read/20261019/15/2013642/karhutla-sebaran-asap-dan-mitigasi-pemerintah; https://journalarta.com/news/2026/09/29/karhutla-masih-parah-kotim-kembali-perpanjang-status-tanggap-darurat/] | |
| Riau (province) | alert 13 Feb–30 Nov 2026 [S: https://www.jawapos.com/berita-daerah/2602140110/pemprov-riau-tetapkan-status-siaga-darurat-karhutla]; another report gives other dates (conflict) | |
| Kalimantan Selatan (province) | alert for fires and drought 6 Jul–31 Oct [S: https://www.rctiplus.com/news/detail/idxchannel/5431906/karhutla-hanguskan-107-465-ha-lahan-hingga-juni-2026--kalsel-siaga-darurat-hingga-oktober] | |
| Malaysia, Serian Division | haze emergency 4–7 Sep (declaration quoted in 1.4) [V:thestar-serian-emergency]; lifting [S: https://www.theborneopost.com/2026/09/07/emergency-declaration-in-serian-lifted-as-haze-situation-improves/] | |

**The outbreak (KLB) question.** Indonesia's KLB rule lists the diseases it covers: “Jenis-jenis penyakit menular
tertentu yang dapat menimbulkan wabah adalah sebagai berikut:” [V:permenkes-1501-2010-klb] (17 diseases, from cholera
to chikungunya; ISPA is not among them) and “Penyakit menular tertentu lainnya yang dapat menimbulkan wabah ditetapkan
oleh Menteri.” [V:permenkes-1501-2010-klb] One of its criteria: “Jumlah penderita baru dalam periode waktu 1 (satu)
bulan menunjukkan kenaikan dua kali atau lebih dibandingkan dengan angka rata-rata per bulan dalam tahun sebelumnya.”
[V:permenkes-1501-2010-klb] Whether the 2023 Health Law changed this list was not checked.

### 1.6 2015, 2019 and 2023 for comparison

| | 2015 | 2019 | 2023 |
|---|---|---|---|
| Health emergency words | Menkes, 22 Oct: “Darurat kesehatan, iya. Ini tidak bisa dibiarkan.” [V:kemkes-darurat-kesehatan-kabut-asap-kemenkes-te] | Aug: “Hanya Provinsi Kalimantan Tengah yang sudah menyatakan kondisi Tanggap Darurat” [V:kemkes-hindarkan-korban-karhutla-gangguan-perna] | Kalteng: “Terhitung mulai 6 Oktober sampai dengan 15 Oktober 2023 status siaga darurat dinaikkan menjadi tanggap darurat” [V:republika-kalteng-2023-tanggap] |
| Masks | “Kami akan distribusikan kembali 125 ribu masker per kabupaten/kota, di mana ada 97 kabupaten/kota yang akan mendapatkannya,” [V:kemkes-darurat-kesehatan-kabut-asap-kemenkes-te] | to Riau alone by 19 Sep: “Kemenkes telah mengirimkan masker sebanyak 1.586.000 pcs, 202.200 masker N95, 3 purifier, 2 oksigen konsentrator” [V:kemkes-pemprov-riau-sediakan-75-ruang-aman-asap]; earlier “Kemenkes telah mengirimkan 300 ribu pcs masker” [V:kemkes-hindarkan-korban-karhutla-gangguan-perna] | not found |
| Posts and rooms | isolation tents, babies' shelter (1.2) | “15 pos di Palangkaraya, 39 pos di Jambi dan menyiagakan 168 Puskesmas, 16 pos di Kalimantan Selatan” [V:kemkes-korban-karhutla-diminta-manfaatkan-pos-k]; 198 rooms in Kalteng, 75 in Riau (1.2) | not found |
| Advice by index | “Khusus untuk bayi, tidak keluar rumah ketika ISPU di atas angka 50.” [V:kemkes-37806-4-ton-bantuan-telah-dikirimkan-ke-]; home ventilation “ditutup dengan kain basah” [V:kemkes-37806-4-ton-bantuan-telah-dikirimkan-ke-] | wet dacron rooms (1.2) | not found |
| Schools | “jumlah siswa terpapar kabut asap hingga 23 Oktober 2015 sebanyak 4.692.537 jiwa.” [V:republika-2015-46juta-pelajar]; “jumlah sekolah yang terpapar asap di sembilan provinsi tersebut mencapai 24.773 sekolah” [V:republika-2015-46juta-pelajar]; national rule ISPU 200/300 (1.3) | Muhadjir, 11 Sep (1.3); Malaysia closed over 2,400 schools with about 1.73 million pupils on 18–19 Sep [S: https://www.malaysiakini.com/news/492188] | Palembang: “mulai Senin (2/10/2023) aktivitas belajar dan mengajar dilakukan secara daring. Untuk batas waktunya kita lihat perkembangan nilai ISPU,” [V:detik-palembang-2023-daring]; Singapore's last unhealthy haze day before 2026 was 8 October 2023 (quoted in 1.4) [V:nea-haze-measures-aug2026] |
| Deaths reported by Kemenkes (the harm track's material) | “26 korban jiwa di 8 provinsi dari sejumlah 17 provinsi terdampak” [V:kemkes-kemenkes-tanggapi-hasil-studi-kematian-a] (Kemenkes, 2016) | not checked | not checked |

---

## 2. The data

| Source | Coverage | Access | Limits | Licence and what it allows | Question |
|---|---|---|---|---|---|
| Kemenkes press releases, kemkes.go.id (search `/id/search?s=`) | 2015–2026, dated; 2026: 21 Aug to 23 Oct | HTML, no API; old sehatnegeriku host no longer resolves; releases moved to kemkes.go.id | counts change scope between releases (centre vs region; mobilised vs added) | “Hak Cipta”/© notice on pages. UU 28/2014 Art. 43(b): publishing “segala sesuatu yang dilaksanakan oleh atau atas nama pemerintah” is not infringement “kecuali dinyatakan dilindungi” [V:uu-28-2014-hak-cipta-batang]; Art. 44(1) allows use “jika sumbernya disebutkan atau dicantumkan secara lengkap untuk keperluan:” [V:uu-28-2014-hak-cipta-batang] research, reports and reviews. So: quote with full source, cite figures; do not republish whole texts | 8 |
| Kemenkes situation reports (Pusat Krisis Kesehatan) | dated reports in 2026 (one cited: “Situation Report Kemenkes per 27 Agustus 2026” [V:kemkes-kemenkes-siap-siaga-hadapi-dampak-karhut]) | not found online | the release quotes them; no archive found | as above | 8 |
| Kemendikdasmen releases and SE 20/2026 | 22 Aug and 2 Sep counts; the rule | HTML; SE as a scan on majelistabligh.id (official JDIH copy not found); ministry search needs a POST token | no national count after 2 Sep | circular: government work (Art. 43(b)); quote with source | 8 |
| Dapodik daily learning-status reports (SE 20/2026, point 9) | every school, daily, with ISPU and mode | not public | would settle the school check | unknown; would need a request | 8 |
| Regency, city and provincial circulars (JDIH sites, Disdik pages) | scattered; e.g. Sanggau SE of 4 Sep (PDF) | per-site PDFs and posts | many orders known only from press; Antara (barred) carries much regional news | government works (Art. 43(b)); quote | 8 |
| InfoPublik (Komdigi) and RRI | dated government and public-broadcaster reports | HTML | secondary to the orders | “All Rights Reserved” / © RRI; quote with source (Art. 44(1)) | 8 |
| Private press (detik, Republika, Kompas, Metro TV, iNews/RCTI+, Pojoksatu, Investortrust, Katadata, CNA, The Star, NST, Malay Mail) | daily | HTML (some behind bot checks) | aggregators repost; dates and numbers conflict | ©; quote short passages with full source (Art. 44(1)(a)) | 8 |
| KLH ISPU portal, ispu.kemenlh.go.id | all KLH stations, refreshed “setiap 30 menit” [V:klh-kemenkes-satusehat-2026] | an Angular app calling `/apiweb` and `/brin/api/` with a token embedded in the page code | no history download found; no API for us; values above 500 appear | no stated licence (as the fire case found); the category text is quotable; data not to be harvested | 1, 8 |
| BMKG PM2.5 page, bmkg.go.id/kualitas-udara/pm25 | 24 stations at 19:00 WIB on 29 Oct, hourly, beta attenuation | HTML; a station page graphs the current day only | no history online | © BMKG; quote; not usable for 2026 retrospectively | 1, 6, 8 |
| BMKG page named in SE 20/2026 (iklim.bmkg.go.id) | — | on 29 Oct: “Situs dalam perbaikan” [V:bmkg-kualitas-udara] | the schools' second official source was offline | — | 8 |
| Permen LHK 14/2020 (ISPU), BN 774/2020 | the index | PDF; annex tables are images | breakpoints need the annex or BMKG's page | a regulation: no copyright (Art. 42: “peraturan perundang-undangan” [V:uu-28-2014-hak-cipta-batang]) | 1, 8 |
| Permen LH 5/2026 (air-quality planning, emergency ladder) | from 4 Jun 2026 | text not found | thresholds known only from an opinion piece | regulation (Art. 42) once found | 8 |
| Permenkes 1501/2010 (KLB) | the outbreak rule | PDF (BN 503/2010) | 2023 Health Law not checked | regulation (Art. 42) | 3, 8 |
| Singapore NEA, MOH, MOE pages | 2026 advisories and rules | HTML/PDF | — | © Government of Singapore; quote. PSI and PM2.5 data via data.gov.sg under the Singapore Open Data Licence (which the fire case records as allowing commercial use) | 4, 8 |
| Malaysian press and Sarawak government (UKAS) | closures, emergency | HTML (UKAS page looped on redirects) | district API history not found open (fire case: APIMS host 404s; aggregator non-commercial only) | quote | 8 |
| Journal papers on masks and indoor air | lab, chamber and home studies | Europe PMC abstracts; full text where open | few in Southeast Asia; none on masks in Indonesian haze | per paper: CC BY (Cherrie, Tomkins, Goh, Holder, Kliengchuay, Jiee, King County, Xue; Sleeuwenhoek marked CC BY but not open in Europe PMC), CC BY-NC-ND (Kodros; Ardiyani), closed (Barn, Shakya, Sickbert-Bennett, Tran), DOAJ-listed with no licence in the record (Sharma). All: quote and cite numbers; CC BY allows reuse with attribution | 8 |
| Grey literature: Kopernik (2018, 2021), UNICEF Indonesia blog (2017) | Indonesian DIY tests | HTML; Kopernik's full report host has an expired certificate | test conditions not published | © ; quote | 8 |
| WHO fact sheet (31 Jul 2026) and 1999 Health Guidelines for Vegetation Fire Events | guidance | HTML; PDF on eird.org | 1999 text predates fitted-mask tests | © WHO; quote | 8 |
| BPS population by age and regency | for pupil-days (PT-3) | BPS API (key in .env; not probed) | — | BPS terms (not checked here) | 2, 8 |

---

## 3. Proposed measures and candidate checks

Prefix PT- (protection), to avoid the fire case's PR- checks. Gates decide whether a measure can be reported; measures
are descriptive; only PT-1 carries an optional claim with a pass mark, and its wording is neutral.

**PT-G1 Order register (gate).** Build a register of every 2026 school-mode order: issuer, number, date issued, start,
end, levels covered (PAUD/SD/SMP vs SMA/SMK/SLB vs madrasah), mode (closed, PJJ/BDR, limited, shorter hours), stated
trigger, area (province, regency, kecamatan). Sources: JDIH and Disdik sites, InfoPublik, RRI, Kemendikdasmen, press
(not Antara). *Pass:* at least 80% of regencies with any order have a start and an end date for at least 80% of their
orders, and at least 10 regencies qualify. *Reason:* the overlap in PT-1 needs closed intervals; below this the result
would mostly measure missing dates. *Undecidable/fail:* open-ended orders (Pontianak's mayor: “sampai cuaca membaik”
[V:koranjakarta-pontianak-banjar-daring]), per-school decisions (allowed by the SE and reported only to the dinas),
madrasah under Kemenag, conflicting start dates.

**PT-G2 Smoke-day series (gate, shared with the exposure track).** A daily 24-hour PM2.5 value per regency for 2026
(model or satellite, from the exposure track), mapped to ISPU bands with the PM2.5 breakpoints above. *Pass:* the
exposure track's validation of that series meets its own pass mark where ground PM2.5 exists for 2026 (Singapore NEA;
any Indonesian series that turns up). *Reason:* the check compares orders with smoke; a smoke series that cannot be
trusted at regency level would make every mismatch uninterpretable. *Undecidable:* no 2026 ground series in Indonesia
(BMKG and KLH show live values only), CAMS EAC4 ending 2025-12-31.

**PT-1 Rule match (measure, with an optional neutral claim).** For each regency passing PT-G1, on school days:
(a) the share of days above the SE's all-pupil trigger (ISPU > 200, PM2.5 > 150.4 μg/m³) covered by an order of
PJJ or closure for PAUD–SMP; (b) the share of order days with PM2.5 at or below 55.4 μg/m³ (ISPU ≤ 100, where the SE
prescribes full face-to-face). Days within ±20% of a threshold are "undecidable" and left out of both shares.
*Optional claim, fixed now:* "Orders followed the rule's own trigger" if, pooled over qualifying regencies, (a) ≥ 2/3
and (b) ≤ 1/5. *Reason:* the SE lets a decision run up to 3 days before re-evaluation, so a regency following it can
be a day out of step on each turn (about 2 of 3 days matched at worst); orders may lawfully rest on forecasts or
visibility, so a minority of clean-air order days is expected. Page words: "matched", "partly matched", "not
matched", "undecidable"; never "late" or "failed". *Undecidable:* PT-G1 or PT-G2 fail; fewer than 10 qualifying
regencies; more than 30% of school days undecidable. Orders before 28 August were not under the SE; report them
separately (trap 21).

**PT-2 Timing (measure, no pass mark).** Per regency: days from the first two consecutive days above ISPU 200 to the
first order; days from the last such day to the order's end. Report median and range. *Reason for no pass mark:* a
time target would be our judgement, not the rule's. *Undecidable:* as PT-1.

**PT-3 Pupil-days (measure, no pass mark).** School-age person-days in regencies above the trigger, split by whether
an order was active that day. Needs BPS school-age population by regency. *Undecidable:* PT-G1 fails; BPS ages not
available by regency.

**PT-4 Rule match where the rule is published and data are open (Singapore; Malaysia only if decidable).**
Singapore: did the 24-hour PSI (data.gov.sg) reach 300 on any 2026 day, set against MOE's rule (closure considered
at a forecast of 300 or more)? *Pass/fail does not apply;* it states whether the rule's trigger was reached.
Malaysia: closure dates by district against API > 200. *Undecidable* unless a district API history with a usable
licence is found.

**PT-5 Indoor illustration (computed only after the spec; labelled "illustration").** For one or more cities, days
above 55 μg/m³ outdoors and the same days indoors under three published settings: closed house (Palangka Raya 2019
indoor and outdoor means; Bangkok and Chiang Mai I/O), HEPA running (Barn F(inf) with filter; Singapore 2015
reduction). *Gate:* at least two independent smoke-period measurements from Southeast Asian homes for the closed-house
setting (met: Palangka Raya, Bangkok, Chiang Mai). *No pass mark* (no claim is tested).

**PT-6 Mask table (no computation).** One row per mask type and wearer with the fitted (worn) filtration measured in
studies; a row needs two independent fitted measurements or says "one study". Rows for children say what was tested
(KN95 sold for children; one paediatric N95 trial).

**PT-7 Clean-air room reach (measure if published).** Rooms opened and users recorded, by year. 2019 Kalteng is
known (198 rooms, 2,472 users). For 2026, report only if Kemenkes or a Dinkes publishes counts; otherwise "not
published".

**PT-8 Response timeline (measure).** Dated official actions (section 1.5) against each province's smoke onset from
the exposure track. Descriptive; no pass mark.

**Not recommended.** (a) Testing ISPA counts against the KLB criteria: ISPA is not on the KLB list, so the test would
apply a rule that does not cover it and would read as judging a decision. Report the requests and the rule's text
only. (b) Masks per exposed person: the published mask counts have different scopes (trap 1).

**Decisions for the owner.**
1. PT-1: descriptive only, or with the neutral claim and pass marks above.
2. Which 2026 smoke series defines smoke days (the exposure track's choice), and whether ISPU values quoted in the
   press may be used (no licence; point-in-time).
3. Register scope: Kemenkes's seven provinces, or every province with an order (Sumatera Utara, Sumatera Barat,
   Sulawesi Tenggara and Kalimantan Utara also had orders; trap 19).
4. Years: 2026 only, or also 2019 and 2023 registers (EAC4 covers their smoke).
5. Whether to write to Kemendikdasmen for the Dapodik daily status data, and to Kemenkes for the situation reports.
6. Whether PT-5 (indoor illustration) appears on the page at all.
7. Permen LH 5/2026: obtain the official text before its thresholds are used anywhere.

---

## 4. Risks and traps

1. **Mask counts have different scopes.** On 28 August the written release said the centre distributed 432,000 masks
   and regions 394,385 [V:kemkes-kemenkes-siap-siaga-hadapi-dampak-karhut]; the Vice-Minister said about 5.3 million
   "secara total", including stocks at provincial and district offices [V:investortrust-53juta-masker]; on 1 September
   Menkes said more than 5 million [V:detik-menkes-sekolah-mbg]; on 23 October the centre had sent 1,210,230, “di luar”
   regional stocks [V:kemkes-palangkaraya]. Never add or compare them; quote each with its date and scope.
2. **Staff counts too:** 314 deployed (21 Aug), 321 additional (26 Aug), 848 mobilised including regional (27 Aug).
3. **"Exposed" is defined three ways:** 3 million directly exposed in 37 regencies (21 Aug) [V:kemkes-7prov];
   10,674,201 affected (27 Aug sitrep) [V:kemkes-kemenkes-siap-siaga-hadapi-dampak-karhut]; and 2015's 4,692,537
   pupils "terpapar". Different measures.
4. **School counts measure different things:** 2015 counted pupils and schools exposed; 2026 counts schools in PJJ.
   Not comparable.
5. **The ISPU changed in 2020.** The 2015 school thresholds (ISPU 200/300) used the 1997 index (PM10-based), the 2026
   ones use P.14/2020 with PM2.5. Compare thresholds only as concentrations. Officials sometimes cite the regulation as
   “Peraturan Menteri Lingkungan Hidup Nomor 14 Tahun 2021” [V:infopublik-klh-se17-2026] (it is 2020).
6. **ISPU values above the scale.** KLH listed “Kota Palangka Raya, Kalimantan Tengah, nilai ISPU 3.970 dengan polutan
   utama PM10” [V:katadata-klh-se17-2026] (9 Oct). The highest published band is “≥ 301”; how the portal turns
   concentrations into values in the thousands is not documented in what we read. Treat such values as "above the
   scale", not as numbers to average.
7. **Hourly versus daily.** The SE uses "nilai ISPU harian", the portal refreshes every 30 minutes, press quotes a
   point in time (e.g. Pontianak “nilai ISPU 328” at a given hour [V:kemkes-kemenkes-siap-siaga-hadapi-dampak-karhut]),
   Malaysia's API is a 24-hour running average, Singapore separates 1-hour PM2.5 from the 24-hour PSI, and a BMKG
   press release on Jakarta is reported to use different hourly bands under a BMKG regulation [S:
   https://www.bmkg.go.id/siaran-pers/perkembangan-terakhir-kondisi-kualitas-udara-di-wilayah-jakarta-dan-sekitarnya].
   Some officials and press cite IQAir (“Berdasarkan data pemantauan IQAir”
   [V:infopublik-pekanbaru-pjj-10okt]).
8. **"Libur" is used loosely.** The SE says remote learning is not a holiday; the press says "diliburkan" for PJJ.
   Code the mode from the order's text, not the headline.
9. **Start dates conflict.** Pontianak's PJJ is reported from 24 August by some [S:
   https://www.popmama.com/big-kid/10-12-years-old/pembelajaran-online-di-kota-pontianak-imbas-asap-karhutla-00-hcd5f-gkq7qk],
   but Kemendikdasmen listed Pontianak as already in PJJ on 22 August [V:kemendikdasmen-sp-16065],
   and Koran Jakarta wrote on 31 August: “dalam Agustus 2026 proses pembelajaran secara daring karena adanya kabut asap,
   sudah berlangsung selama tiga pekan.” [V:koranjakarta-pontianak-banjar-daring]
10. **Split authority.** Regencies decide for PAUD–SMP, provinces for SMA/SMK/SLB, Kemenag for madrasah (SE Dirjen
    Pendis 3/2026 is reported, not read [S: https://www.rctiplus.com/news/detail/nasional/5463356/kaltara-dikepung-kabut-asap-karhutla--siswa-madrasah-diminta-belajar-dari-rumah]),
    heads of school for same-day steps. One regency can have several orders.
11. **Non-school days.** Weekends, holidays and exams; 5-day and 6-day school weeks differ by region.
12. **The free-meal programme (MBG).** Statements tie closures to school kitchens; quote them, infer no motive.
13. **Guidance changed over time.** Kemenkes 2015 advised against N95 for children and the vulnerable; 2026 advice
    names N95 for those who must go out. WHO 1999 says surgical masks “generally cannot filter out particles less than
    10 µm” [V:who-1999-vegetation-fire-guidelines]; later fitted tests measured 38–77%. Quote each with its date; do
    not harmonise.
14. **Children's masks.** No international standard (MOH); poor fit in Indonesian children; one paediatric trial, of
    which MOH says: “A clinical trial conducted by the manufacturer (i.e. Innosparks Pte Ltd) on the impact of the AIR+
    KN95 Mask on children aged 7 to 14 years found that the AIR+ KN95 Mask, can be used safely in children without
    existing heart and lung conditions.” [V:moh-sg-faq-masks] Do not imply children's masks protect like a fitted adult
    N95.
15. **Filtration is not protection.** Fit, wear time and compliance decide the dose. No field study of masks in
    Indonesian haze was found.
16. **Wet cloth evidence is thin.** One industry test (33%) via Kopernik; the 2017 ITB classroom trial has no
    published numbers; sealed rooms overheat in wooden houses (UNICEF 2017).
17. **Indoor sources.** Cooking, mosquito coils and smoking push indoor PM2.5 up. In Palangka Raya, “all I/O24 h
    ratios during the non-wildfire season were >1, suggesting the influence of indoor sources.”
    [V:infiltration-2019-indonesia-pregnant-full] Use the study's night-time ratios or F(inf), not raw I/O.
18. **No 2026 count of oxygen rooms was found, and summaries mix years.** A search summary gave Palangka Raya "11
    puskesmas and 1 hospital" for 2026; that is the 2019 release: “kami surati 11 Puskesmas dan 1 rumah sakit untuk
    mengaktifkan ruang oksigen” [V:kemkes-ruang-oksigen-upaya-dinkes-kota-palangka] (18 September 2019). Every figure
    must be traced to a dated primary page.
19. **The seven-province frame.** Kemenkes counts seven provinces; school orders also came from Sumatera Utara and
    Kendari in Sulawesi Tenggara (table in 1.4), Padang in Sumatera Barat [T:
    https://www.metrotvnews.com/read/ba4CvOL8-pemkot-padang-terapkan-pjj-untuk-paud-hingga-smp] and madrasah in
    Kalimantan Utara [S: https://www.rctiplus.com/news/detail/nasional/5463356/kaltara-dikepung-kabut-asap-karhutla--siswa-madrasah-diminta-belajar-dari-rumah].
    A register limited to seven provinces will miss them.
20. **KLB is a legal category.** ISPA is not on its list; requests by members of parliament are requests.
21. **The rule changed mid-season.** Orders before 28 August followed local judgement, the ISPU categories and, from
    21 August, KLH's SE 17/2026. Judge nothing against a rule not yet in force.
22. **Source gaps.** Antara (barred) carries much regional news; some sites block scripts (IOP, Dhaka Tribune) or have
    gone (sehatnegeriku, ppkl.menlhk); the coverage of the register will be uneven by province.
23. **Unread regulations.** Permen LH 5/2026, SE Dirjen Pendis 3/2026, SE Mendikbud 8/2019 and the Kemenkes May 2026
    circular were not read in full.

---

## 5. Seen

### 5.1 Probes (shape only; nothing computed)
1. KLH ISPU portal `https://ispu.kemenlh.go.id/` and its script `app/main.e5d59608bcce508f.js` (one page, one script):
   an Angular app; API bases `https://ispu.kemenlh.go.id/apiweb` and `https://ispu.kemenlh.go.id/brin/api/`; a token is
   embedded in the public script (not reproduced, not used; the script was deleted after the advice text was
   extracted); a per-category advice list (quoted in 1.3). No history download seen. The API was not called.
2. BMKG `https://www.bmkg.go.id/kualitas-udara/pm25` (one page): 24 PM2.5 stations listed at 19:00 WIB on 29 October,
   including Palembang (two), Kubu Raya, Kota Jambi, Muaro Jambi, Palangkaraya, Sintang, Banjarbaru, Samarinda and
   Kotabaru; links of the form `pm25_bjb2.json` redirect to a station page (Banjarbaru) that graphs the current day
   only, method beta attenuation. No retrospective series online.
3. BMKG `https://iklim.bmkg.go.id/id/kualitas-udara-indonesia/` (named in SE 20/2026): “Situs dalam perbaikan”
   [V:bmkg-kualitas-udara].
4. KLH regulation portal `https://ppmu.kemenlh.go.id/portal/peraturan-nasional/`: lists P.14/2020; its PDF returned
   403. `ppkl.menlhk.go.id` and `mail.ppkl.menlhk.go.id` do not resolve. A JDIH KLH file
   (`file_6a2ff38e445a54.76083883.pdf`) was Permen LH 6/2026, not 5/2026; discarded.
5. Kemenkes site search (`/id/search?s=karhutla`, `kabut+asap`, `asap`): returned the 2015, 2016, 2019, 2025 and 2026
   releases used here; `sehatnegeriku.kemkes.go.id` does not resolve.
6. Kemendikdasmen search: POST with a CSRF token; not used.
7. Europe PMC searches (titles and abstracts): children's mask fit (972 hits; two Indonesia–Nepal papers used);
   "(mask) AND (personal exposure OR inward leakage OR fit factor) AND (haze OR peat fire OR biomass smoke OR wildfire
   smoke)" (101 hits, none measuring masks in Southeast Asian haze); "(Indonesia …) AND (haze …) AND (mask …) AND
   (survey …)" (71 hits, none on mask use in Indonesian haze); indoor/outdoor haze in Southeast Asia (357 hits; used
   Ardiyani 2023, Kliengchuay 2025, Tran 2021); HEPA and smoke (773 hits; used Barn 2008, King County 2026).
8. Failed fetches: iopscience.iop.org (bot check; Sharma 2017 abstract taken from the DOAJ API instead),
   dhakatribune.com (challenge page), v1.kopernik.info (expired certificate), ukas.sarawak.gov.my (redirect loop).

### 5.2 Published figures that bear directly on a question
- Q8 masks: N95 97–98% worn [V:ffe-cloth-medical-respirators-2025]; KN95/KF94 57–77% [V:ffe-cloth-medical-respirators-2025];
  ear-loop procedure masks 38.1% [V:sickbert-bennett-2020-ffe]; cloth 47–55% [V:ffe-cloth-medical-respirators-2025] and
  15–57% on diesel particles [V:shakya-2017-cloth-masks]; Beijing masks' inward leakage 3–68% [V:cherrie-2018-beijing-masks];
  children's KN95 fit factors mostly below 10 [V:kn95-children-indonesia-nepal-fit-2025].
- Q8 indoors: Palangka Raya 2019 outdoor 187 vs indoor 162 μg/m³ [V:infiltration-2019-indonesia-pregnant-full]; Bangkok
  I/O 0.76 and Chiang Mai 0.91 in haze [V:thailand-2025-io-haze]; F(inf) 0.61 without and 0.19 with HEPA in forest-fire
  smoke [V:barn-2008-hepa-forest-fire]; 62% exposure cut with an air cleaner in Singapore 2015
  [V:sharma-2017-erl-indoor-haze]; Kopernik FFU 93%, wet dacron 33%, wet T-shirt 7% [V:kopernik-hazehacks]; CR box
  +261% CADR [V:holder-2022-diy-cleaner-smoke].
- Q8 rooms: Kalteng 2019, 198 rooms, 2,472 users [V:kemkes-jaga-asupan-gizi-ibu-dan-anak-terdampak-]; Riau 2019, 75
  rooms [V:kemkes-pemprov-riau-sediakan-75-ruang-aman-asap].
- Q8 schools 2026: 3,524 schools and 571,338 pupils in PJJ by 22 Aug [V:kemendikdasmen-sp-16065]; 12,874 schools and
  about 1.43 million pupils by 2 Sep [V:infopublik-12874-sekolah]; Sarawak 563 primary and 84 secondary schools for
  7–11 Sep [V:thestar-serian-emergency]; all Johor schools 8–9 Oct [V:thestar-johor-schools-oct8-9].
- Q8 schools 2015: 4,692,537 pupils and 24,773 schools exposed by 23 Oct [V:republika-2015-46juta-pelajar].
- Q8 health response 2026: masks, staff, posts and rooms in section 1.5, each [V].
- Q1 and Q6 context: Pontianak ISPU 328 on 27 Aug [V:kemkes-kemenkes-siap-siaga-hadapi-dampak-karhut]; Palangka Raya
  ISPU 3,970 (PM10) on 9 Oct [V:katadata-klh-se17-2026]; Palangka Raya 2019 outdoor fire-season mean from a sensor
  network: “the mean PM2.5 concentration measured during the wildfire season studied here was 274 μg/m3”
  [V:infiltration-2019-indonesia-pregnant-full].
- Q4 context: RSUD dr. Doris Sylvanus patients up to three times (23 Oct) [V:kemkes-palangkaraya].
- Q7 context: Kemenkes's 2015 count of 26 deaths in 8 of 17 affected provinces
  [V:kemkes-kemenkes-tanggapi-hasil-studi-kematian-a].

---

## 6. Quote check

Script: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/protection/scripts/check_quotes.py`
(run with `python3 -I check_quotes.py <this report> <sources dir>`). It finds every quotation in curly quotes that is
followed by a V tag, normalises whitespace, quote marks, dashes and zero-width characters, and looks the quotation up
in the saved copy `sources/<slug>/text.txt`. V tags without a quotation in front (in the summaries of sections 4 and
5.2) point back to a quotation given earlier in this report. Result of the last run:

`[V] quotes: 222; verified exactly: 222; case-only: 0; failed: 0` (run on 29 October 2026). The [F], [S] and [T]
items carry their URLs inline and were not checked by the script.
