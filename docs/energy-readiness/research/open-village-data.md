# Open, free village data for an energy-transition readiness index

Research note, 9 October 2026. The question was which open, free sources can stand in for the Podes village microdata behind CELIOS's indices (ETRI 2024, Village ETRI 2026, Energy Vulnerability Index (IKE) 2026), and at what level of detail and on what terms.

## Summary

- **No single open source replaces Podes village records.**
- **Podes itself is free at province and regency level, and the numbers match CELIOS's.**
  - BPS's free Podes books cover 2021, 2024 and a new 2025 update round, with one national and 38 provincial books per wave.
  - About 10 of CELIOS's inputs are tabulated as counts of villages, by province and by regency.
  - They reproduce CELIOS's own figures: KKP-E credit in 1,862 villages (2021); corruption in 4 villages in Aceh and 51 in Papua Tengah (2024).
- **Village-level open data exist for desa only, not urban kelurahan, mostly as scores rather than raw counts.**
  - Kemendesa's Indeks Desa 2025 has an open JSON API with answers for 72,243 desa. It covers KKP-E credit, renewable-energy use, street lights, electricity hours, courses, pollution and village meetings.
  - The older IDM gives the same kind of banded scores for 2021–2024.
- **ESDM's One Map server marks the villages that received government energy kit:**
  - 114,923 solar street lights (2019–23);
  - 5,156 solar-lamp (LTSHE) sites covering 363,152 households (2017–19);
  - 675 off-grid plants.
- **No open source has these at village level:** household solar lamps as Podes counts them, biogas use, electric cooking, poverty letters (SKTM) and corruption.
- **Village polygons:** BIG's free 2026 village map (84,503 polygons, Kemendagri codes) plus BPS's public code bridge joins satellite data to both code systems.
- **Licences are the weak point.**
  - Explicit open licences: Aceh's and Jawa Tengah's portals (CC BY) and HDX boundaries (CC BY-IGO).
  - BPS allows reuse with citation; its API is free for non-commercial use with a notice on the page.
  - Kemendesa, ESDM and BIG state no licence.

## How this was checked

- **Every source was opened with a real request** (curl, the BPS web API, an open API, or a downloaded file). Each entry gives what came back and a value read from it.
  - [unverified] marks anything known only from search results or a document's own description.
  - [blocked] marks sites that refused us. We did not try to get round any refusal.
- **Who did the work:**
  - BPS: done directly.
  - Kemendesa, programmes and portals, boundaries: three helper agents.
  - Their key claims were spot-checked: BIG's count of 84,503, the BPS code bridge, ESDM's PJU-TS and LTSHE counts, the Indeks Desa API, and the Aceh licence field.
- **Downloads** (467 MB in total, every file under 200 MB) are in `sources/` (git-ignored), with one folder per group: `bps/`, `kemendesa/`, `programmes/`, `portals/`, `boundaries/`.
- **Two meanings of "IKE":**
  - In CELIOS it is the *Indeks Kerentanan Energi* (energy vulnerability index).
  - In Kemendesa's IDM it is the *Indeks Ketahanan Ekonomi* (economic resilience index).
- **CELIOS's indicators** are taken from its reports (ETRI 2024, "Data and Methodology"; ETRI 2026 ID, p. 3; IKE 2026 ID, pp. 4–5).
  - ETRI 2026 lists village governance as "jumlah kegiatan rapat atau musyawarah desa" (number of village meetings).
  - The IKE uses five measures, each weighted 20%: households without electricity, non-PLN households, villages with no renewable programme, villages with no energy infrastructure, and villages with water pollution.

---

## 1. BPS: Podes books, web API and table pages

**What is new since our earlier notes.**
- **The 2024 wave is fully published.**
  - National book: 10 Dec 2024.
  - All 38 provincial books came out between 11 Dec 2024 and 24 Feb 2025. DKI Jakarta's is titled *Statistik Potensi Kelurahan*.
- **There is also a 2025 wave,** the "Pemutakhiran Data Perkembangan Desa 2025 (Potensi Desa 2025)".
  - National book: 11 Dec 2025. Books for all 38 provinces followed between 10 Dec 2025 and 3 Mar 2026.
  - The book says BPS has run such an update in every non-census year since 2019. Only 2025's has been published as a full book.
  - 152 of 84,291 units were not enumerated "karena kendala keamanan dan lainnya" (because of security and other constraints).
  - Its questionnaire is shorter than the census waves'. It has no household solar lamps, no solar street lights, no SKTM, no crime or corruption and no courses.
  - It adds item 505e: "Pemanfaatan energi baru terbarukan (tenaga surya/angin/mikrohidro/biogas/biomassa/pasang surut/arus laut)" (use of new and renewable energy).

**The hard limit.** Every free BPS product counts *villages* in a category, summed to province, regency or (for a few tables) kecamatan. None gives a value per village. Village records exist only in the Podes microdata, which is sold through Silastik.

### 1a. Sources

| Source | What it holds | Level | Years | Format and bulk route | Terms | Sample value seen |
|---|---|---|---|---|---|---|
| Statistik Potensi Desa Indonesia 2024 (BPS pub_id 2f5217e2d6a695a0830290a7) | Podes 2024 census tables (84,276 units: 75,753 desa, 8,486 kelurahan, 37 UPT/SPT) | Province | 2024 | PDF, 15.3 MB, 270 pp. Get the link from the API (`list/model/publication/…/keyword/potensi desa` then `view/model/publication/…/id/{pub_id}`); the `download.php?f=…` link needs no key. HTTP 200. | BPS website terms (below) | Table 3.1, Indonesia: 77,352 villages with PLN-using families, 14,535 with non-PLN users, 16,618 with families not using electricity |
| Statistik Potensi Desa Indonesia 2025 (df409d461277ba686888b7f6) | 2025 update round | Province | 2025 | PDF, 30.6 MB, 182 pp; same route. HTTP 200. | Same | Table 2.8: 9,007 villages use new and renewable energy, 75,132 do not |
| Statistik Potensi Desa Indonesia 2021 (ceab4ec9f942b1a4fdf4cd08) | Podes 2021 census tables. The full questionnaire is printed as an appendix. | Province | 2021 | PDF, 18.8 MB, 261 pp | Same | Table 9.2: KKP-E credit in 1,862 villages. CELIOS ETRI 2026 gives the same 1,862. |
| Statistik Potensi Desa Provinsi … (one per province per wave) | Same tables, by regency | Regency | 2024 and 2025 for all 38 provinces. 2021 found for 28 of 34; none found for Sumut, Lampung, DIY, Bali, NTB or Sulsel. | PDF, 4–35 MB; same route on each provincial domain. The new Papua provinces are under domain 9400 (Papua Barat Daya under 9100). The full list of 2024/2025 books with IDs is in `api_survey/provincial_podes_books.json`. | Same | NTT 2024, Table 3.1, Sumba Timur: 131 villages with PLN users, 181 with non-PLN users, 68 with non-users. Jawa Tengah 2025, Table 2.8, Kebumen: 185 villages using renewables, 275 not. |
| Kecamatan … Dalam Angka 2026 (e.g. Kec. Pandawai, Sumba Timur, released 28 Sep 2026) | Podes counts per kecamatan (street lighting, cooking fuel) for 2023–2025. Village rows only for non-Podes topics such as area and population. | Kecamatan | 2023–2025 | PDF, 1–2 MB, one per kecamatan (about 7,000) | Same | Pandawai street lighting, 2025: 3 villages on government electricity, 4 on non-government electricity |
| Indeks Pembangunan Desa 2018 (BPS/Bappenas) | Village development index built from Podes 2018. Energy infrastructure weight is 0.051 (electrification 0.014, road lighting 0.019, cooking fuel 0.018). | Province and regency only (annexes 1–2) | 2018 | PDF, 5.5 MB | Same | Simeulue: IPD 60.43, infrastructure 40.39, 138 villages |
| BPS web API (webapi.bps.go.id), dynamic tables | Subject 168 "Potensi Desa" has 16 national variables, by province. Relevant: 950 electricity users (PLN / non-PLN / none, 2018–2025), 940 cooking fuel, 941 fuel sellers, 959 pollution (2014–2025), 1104 toilets, 1109 slums. The data call needs a year id: `…/var/950/th/124/…` (118 = 2018, 121 = 2021, 124 = 2024, 125 = 2025). | Province | 2014–2025 | JSON; free key (this project has one; never printed) | API terms (below) | Papua Tengah 2025, var 950: 258 villages with PLN users, 854 with non-PLN users, 788 with non-users |
| Same API, provincial domains | Podes-derived regency tables in only 8 of 38 provinces: Sumbar, DKI, Jateng, NTT, Kalteng, Kaltim, Sultra, Malut. Examples: Sumbar var 84 (electricity, 2008–2024); NTT var 667 (street lighting, 2018/2021/2024); Jateng 2958, 2953, 2941 and 2985 (2025). Static tables come with an .xls link, e.g. Jateng table 2615 (2021). | Regency | Varies | JSON; xls for static tables | API terms | Jateng static table 2615, Cilacap 2021: 284 villages with PLN users, 12 with non-users. **Caution:** Jateng var 2953 is shifted by one row (Cilacap shows Banyumas's total of 331). |
| Same API: programme tables that BPS republishes | Jateng var 2669 "Jumlah Desa Mandiri Energi" by stage, 2024–2025, from the provincial energy office (Dinas ESDM). Jateng 2654/2671, free house connections by funder, 2022–2025. Jateng 2653, PLN-electrified villages and household customers, 2021–2025. Kaltim 398, village electrification ratio, 2017–2020. | Regency | As stated | JSON | API terms | Cilacap 2025: 80 villages at the "inisiatif" stage, 4 "berkembang", 1 "mapan" |
| Same API: Susenas household tables | Share of households by main lighting source: national vars 87 and 772 (province); provincial tables by regency, e.g. Jateng var 1562 (2019–2025: PLN / non-PLN / non-electric). Share of households by main cooking fuel: var 150 (province). Electricity is its own category; biogas falls under "other". SIMDASI tables 4.3.3 and 4.3.5 give the same by regency, with uneven years by province. | Province, regency | Annual | JSON | API terms | Indonesia 2025: 0.43% of households cook mainly with electricity; NTT 0.60% |
| Same API: SIMDASI (`interoperabilitas/datasource/simdasi/id/25/…`) | "Dalam Angka" tables. A few Podes items by kecamatan, e.g. villages by mobile-internet signal. No kecamatan-level electricity table. | Kecamatan | 2024–2025 | JSON | API terms | Kec. Lewa, Sumba Timur, 2025: 8 villages with 4G/LTE signal |
| bps.go.id table and terms pages | Same dynamic tables as the API | — | — | **[blocked]** HTTP 403 Cloudflare "Just a moment..." for every bps.go.id page tried (statistics-table var 950, term-of-use pages) | — | — |

**Terms.**
- **API** (scanned "Term of Use Application Programming Interface (API) Badan Pusat Statistik", Dec 2022, read in full):
  - §7: "BPS berkomitmen pada akses gratis dan terbuka ke API BPS untuk tujuan non-komersial" (free, open access for non-commercial use).
  - §4B: every view must show "Layanan ini menggunakan API Badan Pusat Statistik (BPS)" (this service uses the BPS API).
  - §4E: no selling, renting or sublicensing, and no earning revenue from the API, without a cooperation agreement.
  - §12: use of the data follows the website's content terms.
- **Website** [unverified]: the pages are blocked, so the terms are known only from search snippets of the regional term-of-use pages. They grant free, worldwide, perpetual, non-exclusive use to copy, distribute and transform the content. Citation must give title, access date, author and a direct link.

### 1b. Which Podes tables match CELIOS (national book numbering; provincial books use the same numbers, by regency)

| CELIOS indicator | 2021 | 2024 | 2025 | Unit, and what to watch for |
|---|---|---|---|---|
| Households without electricity; non-PLN households | 3.1 | 3.1 "…Keberadaan Keluarga Pengguna Listrik dan Sumber Penerangan Jalan Utama Desa" (p. 33) | 2.1 (p. 22) | Villages with at least one family in each category; the categories overlap. Not household counts (CELIOS used family counts from the microdata). |
| Street lighting | 3.1 | 3.1 | 2.2 | Villages by lighting source: government, non-government, non-electric, none. **No solar category.** |
| Electric cooking; biogas | 3.2 | 3.2 (p. 34) | 2.3 | Villages by the fuel *most* families use. Electricity: 74 villages (2021), 0 (2024), 0 (2025). Biogas: 0 in all three. **Unusable for "initiation".** |
| Foreign-language, computer and electronics courses | 4.1 | 4.2 "…Lembaga Keterampilan" (p. 54) | — | Villages with each course. 2024: 4,139 language, 4,235 computer, 1,193 electronics. |
| KKP-E credit | 9.2 (p. 104) | 9.5 (p. 106) | 5.5 (p. 68) | Villages where residents received KKP-E: 1,862 (2021), 1,643 (2024), 1,475 (2025) |
| SKTM poverty letters | 17.1 | 17.1 (p. 178) | — | Villages with SKTM recipients: 74,820 (letters issued in 2023) |
| Main income source | 2.1 | 2.1 (p. 23) | 1.5 | Villages by sector of the main income. 2024: 66,002 agriculture, 5,457 manufacturing. |
| Corruption cases | 18.4 | 18.4 (p. 187) | — | Villages with a corruption incident in the past year: 369 (2021), 222 (2024). 2024 matches CELIOS: Aceh 4, Papua Tengah 51. |
| Village financial system (Siskeudes) | 10.1 | 10.1 (p. 116) | 6.2 (p. 75) | Desa only. 2024: 66,324 updated, 2,939 not updated, 6,527 without. |
| Village meetings ("coordination") | — | — | — | Asked ("Jumlah kegiatan musyawarah desa/kelurahan…", 2021 and 2025 questionnaires) but never tabulated. |
| Water pollution | 14.2 | 14.2 (p. 153) | 2.5 (p. 27) | Villages with water pollution: 10,683 (2021), 11,019 (2024), 8,112 (2025) |
| Renewable-energy programme | — | — | 2.8 (p. 30) | Villages using new and renewable energy: 9,007 (2025) |
| Energy infrastructure (micro-hydro) | 3.8 | 3.8 (p. 42) | — | Villages whose river is used for power: 743 (2024) |
| Household solar lamps; solar street lights | Asked (items 501c, 502a), not tabulated | Not tabulated | Not asked | Microdata only |
| Slums; sanitation (IKE 2026) | 13.x; 3.4 | 13.2 (p. 146); 3.4 (p. 38) | — | Villages with slums; villages by toilet use. Also API vars 1109 and 1104. |

---

## 2. Kemendesa village indices (Indeks Desa and IDM)

Both cover **desa only**: Kemendesa's remit excludes about 8,500 urban kelurahan, so Jakarta and other cities drop out. Both use Kemendagri village codes (10 digits without dots, e.g. 3403112005).

| Source | What it holds | Level | Years | Format and bulk route | Terms | Sample value seen |
|---|---|---|---|---|---|---|
| **Indeks Desa (ID)**, id.kemendesa.go.id (Permendesa 9/2024) | **Method:** 6 dimensions, 48 indicators, each scored 1–5 (from the Permendesa).<br>**Relevant indicator ids:**<br>• 133: renewable-energy use (Q385)<br>• 159/160: main-road street lighting and hours<br>• 166/167: electricity service (>50% connected) and hours<br>• 169/170: phone and internet signal<br>• 96/97: courses<br>• 121–126: bank and credit; **124: KKP-E yes/no**<br>• 139: pollution (water, soil and air combined)<br>• 22: economic diversity<br>• 114–119: BUMDes, KUD, UMKM<br>• 172–194: governance, incl. "Musyawarah Desa", village revenue and Dana Desa, and village assets<br>**Raw answers are not public:** houses on PLN or non-PLN, non-PLN source (PLTS, biogas, micro-hydro…), households without electricity, street-light energy source. | Village (desa) | Scores **2025 only**. 2024 returns 404. 2026 returns 403 "belum dipublikasikan" (not yet published). | JSON, no key. `GET /api/v1/rekomendasi/rumusan-pokok?tahun=2025&id_pertanyaan={id}&per_page=1000&page=N` (73 pages per indicator). Also `/api/v1/rekomendasi/skor-desa?kodedesa=&tahun=` and `/api/v1/kuesioner`. OpenAPI document at `/api-docs`. | Permendesa 9/2024 Pasal 31(1): the village information system "bersifat terbuka dan dapat diakses oleh masyarakat Desa dan pihak lain" (open to villagers and others who need the data). Site footer "© 2025 Kementerian Desa…". No data licence; the MIT licence in the OpenAPI file covers the documentation only. | Our own call, HTTP 200: id 133 has 72,243 rows for 2025. Pucanganom, Gunungkidul: total 93.39 (Mandiri); KKP-E present; >50% of houses electrified; power >12 h. **Data-quality flag:** on page 1 of id 133, 985 of 1,000 rows pair score 5 with the text "Tidak Terdapat Pemanfaatan EBT" (no renewable use). Check score against text. |
| **Indeks Desa Membangun (IDM)**, idm.kemendesa.go.id (Permendesa 2/2016) | **Composite:** IKS, IKE (economic resilience), IKL and IDM, plus status.<br>**50 indicators, each banded 0–5.** Relevant:<br>• "Akses Ke Fasilitas Listrik": share of families with electricity, from PLN, non-PLN and unconnected counts<br>• phone signal; internet at the village office and for residents<br>• "Kegiatan Kursus" (number of course centres)<br>• "Akses Penduduk ke Kredit" (KUR, KKP-E, KUK; banded on the number of credit types)<br>• banks, cooperatives and BUMDes<br>• "Pencemaran Air, Tanah dan Udara"<br>**No street lighting and no governance dimension.** | Village (desa) | Composite 2019–2024. Indicators 2021–2024. No IDM after 2024 (replaced by ID). | **Indicators per village:** `GET /open/api/desa/rumusan/{kode_desa}/{tahun}` (JSON).<br>**All villages per province:** `GET /open/api/provinsi/rekomendasi/{prov}/{tahun}`, which classes each indicator's villages as terpenuhi (met), prioritas or super_prioritas.<br>**Composite list:** `/users/list_idm?…`; deduplicate, as each village appears about 4 times.<br>**Excel:** one per province on Google Drive (2023: 36 files; 2024: 32).<br>**Decree:** PDF listing every village (Kepmendesa 400/2024, 5,051 pp).<br>The site's TLS certificate expired on 15 Aug 2026 (a lapsed but genuine certificate, not a block). | No licence. Footer "© 2023 Direktorat Jenderal Pembangunan Desa dan Perdesaan". | Taebesa, Timor Tengah Selatan, 2024: IDM 0.6549 (Berkembang); electricity band "antara 0,5 s.d 0,59" (score 2); credit "Jumlah fasilitas kredit = 0". 2024 covers 75,265 desa. |

**Podes link.**
- IDM was seeded from Podes. Permendesa 2/2016 Pasal 6: "untuk pertama kali bersumber dari data Potensi Desa yang dihasilkan oleh Badan Pusat Statistik" (first compiled from BPS Podes data). The 2015 baseline covered 73,709 villages from Podes 2014.
- Since 2019 IDM has been self-reported by villages and verified by districts.
- Indeks Desa makes no mention of Podes; it runs its own survey of every desa.
- So these are independent village-reported data, not republished Podes.

---

## 3. SDGs Desa, Prodeskel, Epdeskel

| Source | What it holds | Level | Years | Format and bulk route | Terms | Sample value seen |
|---|---|---|---|---|---|---|
| SDGs Desa via **sid.kemendesa.go.id** (the old sdgsdesa site is dead) | **18 goal scores** per village (Goal 7 "Desa Berenergi Bersih dan Terbarukan").<br>**Family counts by lighting source:** PLN, non-PLN, oil lamp or candle, other.<br>**By cooking fuel:** "Gas kota/LPG/biogas" combined, kerosene, firewood. Source: "Data SDGs Desa Kuisioner Keluarga" (family questionnaire). | Village, regency, province | Collection from 2021; last update March 2025 | JSON, no login, one call per area: `/sdgs/searching/score-sdgs?…village_id=`, `/profile/data_analisis_sdgs?…&on=tcre`. No bulk route; the national call returns 500. | "Hak Cipta 2025 © Kementerian Desa, PDT"; no licence | Pucanganom: Goal 7 score 98.63; families on PLN 1,148, non-PLN 43, lamp or candle 2. DIY province: non-PLN 8,681. **Coverage is partial:** DIY 276 of 392 desa. |
| SID region lookup, sid.kemendesa.go.id | BPS village code paired with Kemendesa (Kemendagri) code | Village | Current | JSON, `/region/selected?param=village&code={BPS kecamatan}` | Same | 3403050016 (BPS) = 3403112005 (Kemendagri), Pucanganom |
| Prodeskel, prodeskel.binapemdes.kemendagri.go.id/mpublik | Population and family counts per desa and kelurahan (66,807 rows); village typology summary. **No public energy fields;** the rest needs a login. | Village | Entries up to 2026 | Web tables with CSV/XLS buttons. Scripted export returned HTML [unverified]. | No licence | Village rows with Kemendagri code, population and families |
| Epdeskel | Village development evaluation | — | — | **[login]** redirects to `/app_Login/` | — | — |

---

## 4. Programme data that marks villages or regencies

| Source | What it holds | Level | Years | Format and bulk route | Terms | Sample value seen |
|---|---|---|---|---|---|---|
| **ESDM One Map, PJU-TS** (geoportal.esdm.go.id/gis5/rest/services/Penerangan_Jalan_Umum_Tenaga_Surya__PJUTS_/MapServer/0) | One point per solar street light: install year, capacity, province, regency, kecamatan, desa, coordinates, contract package | **Village + point** | 2019–2023 (22,490 / 18,764 / 21,015 / 29,834 / 22,435; 385 with no year). No 2024 points. | ArcGIS REST JSON. `returnCountOnly` = **114,923** (our own call, HTTP 200). Page 2,000 at a time; server-side grouped counts work. Names, not codes: about 17,115 village name strings. | copyrightText "Ditjen EBTKE…"; footer "Hak Cipta © 2024 Kementerian ESDM"; no licence. ESDM's internal access decree (Kepmen 700.K/2020) marks PJU-TS and LTSHE "Melihat" (view only) for its own units, so **ask before republishing the points.** | First record: DIY, Gunung Kidul, Wonosari, Wonosari, 300 W. Kab. Sumba Timur: 200 points in 2022. |
| **ESDM One Map, LTSHE** (…/gis5/…/DJE_SER_backup/Lampu_Tenaga_Surya_Hemat_Energi/MapServer/0) | Solar-lamp kit sites: desa, households (jumlah_kk), capacity, year, coordinates | **Village + point** | 2017 (1,208 sites), 2018 (1,602), 2019 (1,251); 1,095 "2021" rows with 0 households | ArcGIS REST. `returnCountOnly` = **5,156** (our own call). 363,152 households in total; Papua has 3,021 sites. | As above | Sulawesi Barat, Mamasa, Mambi, Pamoseang: 56 households, 2018 |
| **ESDM One Map, off-grid APBN plants** (…/Pembangkit_Offgrid_APBN/MapServer/0) | Village plants: 561 central solar plants (PLTS terpusat), 64 micro-hydro (PLTMH), 25 hybrids, others. Fields: kW and year. | Village + point | 2011–2016 (stale) | ArcGIS REST; all 675 saved | As above; this layer is marked "download" in the access decree | PLTMH, Ciamis, Cigugur, Harumandala, 24.4 kW, 2011 |
| ESDM One Map, other layers | Rooftop solar on 791 government buildings, with village (2019–22). Small-hydro permits by regency (138). Electrification ratio by province "TW II 2026" (38 polygons). **No layers** for desa berlistrik, Lisdes or BPBL. | Village / province | As stated | ArcGIS REST | As above | Electrification ratio: Papua Pegunungan 93.73, NTT 97.26 |
| EBTKE performance reports 2022–2024 (ebtke.esdm.go.id/api/storage/…) | Annual PJU-TS and LTSHE totals; regency tables for APDAL battery kits (Papua) and solar-plant sites | National; some regency and site tables | 2021–2024 | PDF, HTTP 200 | No licence | PJU-TS 2022: 26,403 units. APDAL 2023, Puncak: 32 desa, 4,668 units. |
| Gatrik performance report 2025 | BPBL free connections and the Lisdes roadmap | National only | 2025–2029 | PDF | No licence | BPBL 2025: 220,857 households. Roadmap: 9,786 Lisdes locations, 1,287,164 BPBL households. No named list found [unverified]. |
| RUPTL 2025–2034, province chapters (already held) | Village electrification ratio, non-PLN villages, LTSHE villages, takeover plans | Province | Q3 2024 | PDF | — | Sumut: RDB 100%, 48 non-PLN villages, 4 LTSHE villages |
| Statistik Ketenagalistrikan 2024, Table 9 (already held) | Electrified villages by province | Province | 2019–2024 | PDF | — | 83,693 of 83,763 villages electrified (LTSHE included); 70 left, all in Papua |
| Dinas ESDM Sumatera Selatan public info (desdm.sumselprov.go.id/storage/public-info/KTj6J7….pdf) | **Named list** of 23 villages without PLN power, with obstacle and planned fix | Village | to Dec 2025 | PDF, 3 pp | — | OKI: 15 villages without PLN (RDB 95.41%) |
| **Dana Desa per village**, sid.kemendesa.go.id `/village-fund/datatable?by=pdd&…` | Allocation; earmarks for cash aid (BLT), food security and stunting; disbursement tranches; IDM status. **No energy field.** | Village (walk province → regency → kecamatan) | 2024 (others likely) | JSON. The national call returns 500. | "Hak Cipta 2025 © Kementerian Desa"; no licence | Bokonusan, Kab. Kupang, 2024: allocation Rp814,851,000; BLT Rp194,400,000 |
| **KPK JAGA**, `jaga.id/api/v5/desa/summary/{kode_desa}/{tahun}` | Village budget execution by line item (bidang → kegiatan → rincian, with volume and output) and a facilities block (e.g. "listrik") | Village | 2024 seen | JSON, no login by code; search needs a login; one call per village | None found [unverified] | Bokonusan 2024: 10 activities, none energy-related. Whether street-light or energy items appear elsewhere is [unverified]. |
| DJPK "Rincian Dana Desa per Desa TA 2025" (djpk.kemenkeu.go.id/?p=57440) | Per-village allocations, as 34 provincial PDFs | Village | 2025 | curl TLS handshake times out; the Bali PDF fetched another way was blank [unverified] | "Hak Cipta DJPK" | — |
| Desa Mandiri Energi / Desa Energi Berdikari | No national village list. Desa Energi Berdikari is a Pertamina CSR programme (about 252 villages) [unverified]. Jawa Tengah publishes counts (§1 and §5). | Regency (Jateng) | 2022–2025 | — | — | Jateng 2023, Klaten: 215 villages at the "inisiatif" stage |
| DAK energi skala kecil (small-scale energy grants) | Guidelines only; no allocation lists found [unverified] | — | — | — | — | — |

---

## 5. Satu Data Indonesia and provincial portals

| Portal | What is there | Level | Years | Format and bulk route | Licence | Sample value seen |
|---|---|---|---|---|---|---|
| **data.go.id** | Searchable catalogue: "desa berlistrik" 48 hits, LTSHE 5, PJUTS 2, "sumber penerangan" 742. Relevant: ESDM's LTSHE recipients and electrification ratio; BPS village electricity counts; Kalbar unelectrified-village ratio and PLTS lists (cc-by); many regency tables from Podes, e.g. families by electricity type per desa (Gresik, Purwakarta, Sumedang). | Mixed | Mixed | The CKAN API returns 404. The working route is `data.go.id/dataset?q=` (embedded JSON). **ESDM and BPS files point to private 10.42.x addresses and cannot be downloaded;** harvested regional records link to their own portals. | Mostly none; some cc-by, cc-zero, cc-nc | Riau "Jumlah Desa Belum Berlistrik": 0 in every regency, 2022–2026 (rumahdata.riau.go.id, HTTP 200) |
| **Aceh**, data.acehprov.go.id (CKAN) | **959 "(IDM)" datasets republishing raw IDM 2024 village answers.** Includes families on PLN or non-PLN, households without electricity, street-light energy source (PLN / diesel / renewable non-PLN), KKP-E, KUR and KUK credit, pollution, distance to courses, BUMDes. | **Village (6,497 gampong)** | 2024 | CKAN API, CSV (`;`), Kemendagri codes | **"Creative Commons Attribution"** (license_url opendefinition.org/licenses/cc-by). Confirmed by our own call. | Pulo Kambing, Aceh Selatan: 10 non-PLN families. 279 gampong have renewable-powered street lights. **Caution:** the column names are wrong (the non-PLN file's value column is called `jumlah_kk_listrik_pln`). |
| **Jawa Tengah**, data.jatengprov.go.id (CKAN) | Desa Mandiri Energi by regency and stage (2022–2023); connection-aid recipients (2019–2023); **village-level lists of biogas digesters** (per regency, with size, households and year) and **solar home systems**; LISMUR connection aid per village (one branch office only) | Village / regency | 2010–2024 | CKAN API, XLSX, PDF | **"Creative Commons Attribution"** | Biogas: Kab. Banyumas, Kalisari, 15 m³, 18 households, 2010. Solar home systems: Purwanegara, Banjarnegara, 100 units. |
| Jawa Timur, opendata.jatimprov.go.id | Energy-office and regency tables, e.g. "Data Wilayah yang Belum Teraliri Listrik" | Province / village tables via regency portals | 2024 | `/api/datasets?search=`, `/api/bigdata/<schema>/<table>?download=csv`. One BPS-derived file returned 500. | None stated | 2024: 0, "semua wilayah … sudah teraliri listrik" (all areas electrified) |
| NTB, data.ntbprov.go.id | Village solar plants (PLTS komunal) by regency, 2014–2024; solar home systems | Regency | 2014–2024 | `/api/dataset/download/<uuid>.json` | "License Not Specified" | Lombok Utara 2014: 3 units, 50 kW |
| Jawa Barat (opendata/satudata/data.jabarprov.go.id) | Per data.go.id metadata: village-level IDM tables (families by electricity source, families using solar or micro-hydro, KKP-E, street lighting, cooking fuel) | Village | 2022 | **[blocked]** HTTP 403 "JabarCloud" challenge on every host | None on records | — |
| NTT Sasando | — | — | — | Search paths 404; data.nttprov.go.id no connection | — | — |

---

## 6. Village boundaries and code bridges

| Source | What it holds | Features; codes | Vintage | Format and bulk route | Licence or terms | Sample record seen |
|---|---|---|---|---|---|---|
| **BIG village boundaries, 2026 edition** (drive.big.go.id/s/549RG7QoXoJ7Hry; service geoservices.big.go.id/rbi/rest/services/BATASWILAYAH/BATAS_DESAKEL_AR/MapServer/0) | Desa/kelurahan polygons at 1:10,000 | **84,503** (our own `returnCountOnly`, HTTP 200): 75,041 desa, 8,495 kelurahan, 967 undefined areas. **Kemendagri code** in `KDEPUM`; BPS fields are effectively empty. Status: 58,312 indicative, 19,842 agreed, 6,349 definitive. | June 2026 | File geodatabase zip, 443 MB (over our 200 MB cap, so only Kab. Bogor was saved, 24 MB GeoJSON); or REST at 1,000 per page (about 85 calls) | No licence stated. UU 4/2011: base geospatial information is "bersifat terbuka" (open, Pasal 42); permission is needed only for derived products "untuk diperjualbelikan" (for sale, Pasal 50). Non-commercial maps look allowed with attribution. | Cibadak, Kec. Ciampea, Kab. Bogor, KDEPUM 32.01.15.2008. **The area field labelled HA looks like km² in 2026.** |
| BIG 2023 edition (RBI10K_ADMINISTRASI_DESA_20230928) | Same, older | 83,486; Kemendagri codes | Sep 2023 | gdb zip 259 MB; REST | Same | — |
| **BPS–Kemendagri code bridge**, `sig.bps.go.id/rest-bridging/getwilayah?level=desa&parent={BPS kecamatan}&periode_merge=2025_2.2025` | BPS 10-digit code paired with Kemendagri code and names | One call per kecamatan (about 7,285) | BPS 2025 semester 2 / Kemendagri 2025 | JSON, no key (our own call, HTTP 200) | None found [unverified] | `{"kode_bps":"3201050004","nama_bps":"CIAMPEA UDIK","kode_dagri":"32.01.15.2013"}`. In Kab. Bogor, all 435 BIG codes and all 435 HDX codes matched. |
| HDX COD-AB Indonesia (cod-ab-idn) | Admin levels 1–4 from BPS, via OCHA | Admin 4: **81,912 villages**; **BPS codes** (P-code "ID" + 10 digits) | 2020 (34 provinces) | shp 498 MB, gdb 219 MB, xlsx gazetteer 14 MB (saved) | **CC BY-IGO** | "1 Ilir", ID1671060006, Kota Palembang |
| geoBoundaries IDN | gbOpen ADM0–2 only. gbHumanitarian ADM4 is a repackage of COD-AB 2019 with **no codes**. | 81,912; no codes | 2019/2020 | zip/geojson | CC BY 3.0 IGO / ODbL | — |
| GADM 4.1 level 4 | Villages, BPS-style code in `CC_4` | 77,473 | 2022 release | shp 234 MB | "freely available for academic use and other non-commercial use. Redistribution or commercial use is not allowed without prior permission." Not suitable for republishing. | Alue Bagok, Aceh Barat, 1107062026 |
| OpenStreetMap, admin_level 7 | Village relations tagged `ref:kemendagri` | Kab. Bogor: 435 of 435; national completeness [unverified] | Live | Overpass | ODbL (share-alike) | Relation 19957772, Cibadak, 32.01.15.2008 |
| BPS Wilkerstat village map | Official statistical village map | — | — | **Paid:** PP 13/2024 lists "Peta Indonesia per desa" at Rp36,000,000 | — | — |
| Kemendagri code list | Kepmendagri 300.2.2-2138/2025 (replaces 100.1.1-6117/2022): 75,266 desa and 8,496 kelurahan [unverified]. No Kemendagri polygons. | — | Apr 2025 | PDF attachments; community copies (cahyadsn/wilayah, MIT) | — | — |

---

## 7. Which CELIOS indicators can be rebuilt from open data, and at what level

**Confidence:**
- **High:** the same item, from an open source.
- **Medium:** a close proxy, or the same item with partial coverage.
- **Low:** a weak proxy.

"Regency" means a share of villages per regency computed from the provincial Podes books (PDF tables).

| CELIOS indicator | Best open source(s) | Level | Years | Confidence |
|---|---|---|---|---|
| **Clean energy:** households using solar lighting | ESDM LTSHE points (villages that received kits, with household counts). Aceh IDM non-PLN family counts. SDGs Desa non-PLN family counts (partial coverage). Not in any Podes book. | Village (programme exposure, not current use); province via RUPTL LTSHE village counts | 2017–2019; 2024 (Aceh) | Low–medium |
| Main village road with solar street lights | ESDM PJU-TS points (114,923, village names and coordinates). Indeks Desa ids 159/160 (any street light and hours, not solar-specific). Aceh IDM "PJU dari EBT Non PLN". | Village | 2019–2023; 2025 | Medium (government programme only; misses village-funded lamps) |
| Biogas use | Podes books show only the fuel most families use (0 villages). Jateng village biogas lists. SDGs Desa counts gas, LPG and biogas together. Indeks Desa id 133 (any renewable). | Village in Jateng only | Varies | Low |
| Electric cooking | Susenas share of households cooking mainly with electricity (var 150; regency tables in some provinces). Podes books unusable (0 villages in 2024 and 2025). | Province; regency in some provinces | Annual | Low–medium (different unit; tiny shares) |
| Foreign-language, computer and electronics courses | **Podes books Table 4.2 (2024) / 4.1 (2021).** Village proxies: IDM "Kegiatan Kursus" (2021–24), Indeks Desa id 96/97 (type of course not given). | Province, regency; village (proxy) | 2021, 2024; 2025 (ID) | High (regency); low (village) |
| **Economic resilience:** KKP-E credit | **Indeks Desa id 124 (KKP-E yes/no).** Podes books 9.2 / 9.5 / 5.5. IDM credit band. Aceh raw IDM. | **Village (desa)**; province, regency | 2025 (village); 2021, 2024, 2025 | High |
| SKTM poverty letters | Podes books Table 17.1 | Province, regency | 2021, 2024 | High (regency); none at village level |
| Main income source | Podes books 2.1 / 1.5. Indeks Desa id 22 (economic diversity) as a village proxy. | Province, regency; village (proxy) | 2021, 2024, 2025 | High (regency); low (village) |
| Households without electricity | **Susenas household share by lighting source** (province, annual; regency in some provinces). ESDM electrification ratio (province). Podes books 3.1 / 2.1 (villages with non-user families). Village: Indeks Desa ids 166/167, IDM electricity band, SDGs Desa counts (partial), Aceh raw counts. Sumsel named list. | Province, regency; village | Annual; 2021–2025 | Medium–high (regency); medium (village) |
| **Government capacity:** corruption cases | Podes books Table 18.4 | Province, regency | 2021, 2024 | High (regency); none at village level |
| Village financial system (Siskeudes) | Podes books 10.1 / 6.2. Village proxies: Indeks Desa governance ids (village revenue and Dana Desa, assets, use of technology); JAGA spending absorption. | Province, regency; village (proxy) | 2021, 2024, 2025 | High (regency); low (village) |
| Coordination: village meetings (musyawarah) | Indeks Desa "Musyawarah Desa" (governance block, ids 172–194). Not in Podes books. | Village | 2025 | Medium |
| **IKE:** non-PLN households | Podes books 3.1 / 2.1 (villages with non-PLN users). Susenas non-PLN share. Village: Aceh raw IDM, SDGs Desa counts (partial). | Province, regency; village (Aceh; partial elsewhere) | 2021–2025 | Medium |
| Villages with no renewable programme | **Indeks Desa id 133** (renewable use yes/no; check score against text). Podes 2025 Table 2.8. | Village; province, regency | 2025 | Medium–high |
| Villages with no energy infrastructure | ESDM points (PJU-TS, LTSHE, off-grid plants, rooftop solar) joined to BIG polygons. Indeks Desa ids 166/167 and 159/160. Podes 3.8 (river used for power). | Village; regency | 2011–2025 | Medium (absence is inferred) |
| Water pollution | **Podes books 14.2 / 2.5** and API var 959. Indeks Desa id 139 and IDM pollution score (water, soil and air combined). Aceh raw IDM (water only). | Province, regency; village | 2014–2025 | High (regency); medium (village) |
| Slums; sanitation (IKE 2026 version) | Podes books 13.2, 3.4; API vars 1109, 1104 | Province, regency | 2014–2024 | High (regency) |

**What this means for the build.**
1. **Regency index, high confidence.** A regency-level replica of ETRI and IKE can be built from the provincial Podes books for 2021 and 2024. It would cover about 10 of CELIOS's indicators as shares of villages, with Susenas for household electricity. The numbers check against CELIOS's own.
   - It costs PDF table extraction for 38 books per wave.
   - The two clean-energy items that only exist in microdata (household solar and solar street lights) can be replaced by ESDM's programme points.
2. **Village index, desa only, 2025.** A village-level index can be built from the Indeks Desa 2025 API, covering 72,243 desa. It would include KKP-E, renewable use, electricity hours, street lights, courses, pollution and village meetings, plus ESDM points joined through BIG polygons.
   - Kelurahan, SKTM and corruption drop out.
   - The scores are banded, not counts.
   - Check that Kemendesa is content with republication of the scores, since it states no licence.
3. **Joining satellite data.** Use BIG 2026 polygons (Kemendagri codes) and the sig.bps.go.id bridge for BPS codes. HDX COD-AB (CC BY-IGO, BPS codes, 2020) is the clearly licensed fallback.

---

## 8. Dead ends and blocked sites

- **bps.go.id** (all pages, including term-of-use and statistics tables): HTTP 403 Cloudflare challenge. The API works.
- **BPS geoportal.bps.go.id:** connection reset. The sig.bps.go.id API-management area needs a BPS staff login.
- **Jawa Barat open-data hosts:** HTTP 403 "JabarCloud" challenge.
- **data.go.id:** the CKAN API returns 404, datahub returns 502, and ESDM/BPS files sit on private addresses.
- **DJPK:** the TLS handshake times out.
- **sdgsdesa.kemendesa.go.id:** dead (expired certificate, then 404). The SDGs dashboard needs a login.
- **Epdeskel:** login. Prodeskel: no public energy fields.
- **Indeks Desa:** 2024 scores 404; 2026 scores 403 (not yet published). IDM indicator data before 2021 is not served.
- **ESDM One Map:** gis2 is down, three folders need a token, and there are no village-electrification, Lisdes or BPBL layers.
- **No named national lists** of BPBL recipients, Lisdes locations, Desa Mandiri Energi or DAK energy projects.
- **BPS census-data API** (SP2020 long form): no lighting or cooking tables.
- **Silastik Podes microdata** (fee-bearing) and **BPS's village map** (Rp36 million): not used, by design.

## 9. Files saved (under `sources/`)

- `bps/publications/`:
  - national books 2021, 2024 and 2025;
  - provincial books NTT 2024 and Jawa Tengah 2025;
  - Kec. Pandawai Dalam Angka 2026;
  - IPD 2018;
  - Potensi Kabupaten/Kota dan Kecamatan 2021.
- `bps/api_survey/`:
  - national Podes variables and the electricity table for each year;
  - the provincial book list (`provincial_podes_books.json`);
  - the keyword survey across 38 provincial domains;
  - sample regency tables and a static .xls;
  - SIMDASI kecamatan samples.
  - No file contains the API key; checked.
- `kemendesa/`:
  - Indeks Desa API samples, including id 133 page 1, the OpenAPI document, the 2025 questionnaire, Permendesa 9/2024 and the 2026 guide;
  - IDM API samples, the DIY 2024 Excel, Permendesa 2/2016 and Kepmendesa 400/2024;
  - Aceh IDM CSVs;
  - SID SDGs samples and the code crosswalk.
- `programmes/`:
  - ESDM One Map layer metadata, samples and grouped counts (PJU-TS, LTSHE, all off-grid plants, electrification ratio) and the access decree;
  - EBTKE performance reports 2022–2024 and the Gatrik report 2025;
  - the Sumsel list;
  - SID Dana Desa sample;
  - JAGA sample;
  - DJPK Bali PDF (blank).
- `portals/`: Jawa Tengah xlsx/pdf, NTB JSON, Jatim and Riau CSV.
- `boundaries/`:
  - BIG 2026 Kab. Bogor GeoJSON;
  - BPS bridge for Kab. Bogor;
  - HDX gazetteer xlsx;
  - PP 13/2024.

Other folders in `sources/` (`celios/`, `celios-method-drive/`, `djpk/`, `resource/`, `bps/0000`, `bps/simdasi`, `bps/pub`) belong to parallel agents.
