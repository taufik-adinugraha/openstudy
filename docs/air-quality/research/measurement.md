# Measurement and apps: who measures Jakarta's air, what the apps show, what a proper network needs

Research for the air-quality revamp ("Your air app says the air is fine. Who measured it?"), questions Q2, Q3 and Q9.
Compiled 2026-10-27. Sources fetched 2026-10-26 between 22:26 and 22:38 UTC.

**Where the saved copies are.** Every quote tagged [V] was copied from a saved file in
`/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/measurement/src/`
(this folder is called `src/` below; the file name follows each quote). The `.txt` beside each `.html` was made by `scripts/h2t.py`, and the `.txt` beside each `.pdf` by `pdftotext -layout`. Two-column CFR quotes come from `pdftotext -raw` (`*.raw.txt`). `manifest.tsv` in the parent folder lists each file's URL, HTTP status and fetch time. The OpenAQ responses are in `openaq/`.

**Tags.** [V] copied from a saved copy. [V*] read by eye from an image in a saved copy, so a script cannot check it. [F] from a fetch tool's summary. [S] from a search snippet or search summary. [T] headline only. Only [V] (and [V*], after a human check) can go on a page.

**Terms used.**
- *Reference monitor*: an instrument approved for regulatory use (in US terms, an FRM or FEM), for example a beta-attenuation monitor (BAM). A BAM weighs particles collected on filter tape by how much beta radiation they block.
- *Low-cost sensor* (LCS): an optical particle counter that estimates PM2.5 from scattered light. It costs hundreds of dollars and has to be corrected against a reference monitor.
- *SPKU / SPKUA*: Indonesian for an air-quality monitoring station (*Stasiun Pemantau Kualitas Udara [Ambien]*).
- *ISPU*: Indonesia's air quality index (*Indeks Standar Pencemar Udara*).
- *AQI*: the US EPA's Air Quality Index.
- *KLHK*: the Ministry of Environment and Forestry until October 2024. Its environment side is now KLH/BPLH (*Kementerian Lingkungan Hidup / Badan Pengendalian Lingkungan Hidup*).
- *DLH DKI*: Jakarta's provincial environment agency.

---

## 1. Summary

1. On 2026-10-26, OpenAQ listed 32 locations in the Jabodetabek box. Five are reporting, and all five are low-cost AirGradient sensors (two of them at the same address). 16 have stopped, and 11 never reported. No reference-grade instrument in the box reports to OpenAQ any more.
2. The reference-grade instruments OpenAQ did carry have all stopped. The three Clean Air Catalyst BAM-1022 monitors fell silent on 2025-06-30. The two US Embassy monitors stopped reaching OpenAQ on 2025-04-09 and 2025-11-04.
3. **Correction to the old case.** The README says the embassy monitors "died in 2016". They did not: in November 2016 their OpenAQ registration moved from "StateAir" to "AirNow", and Jakarta Central kept reporting until April 2025. The State Department stopped transmitting embassy data in March 2025 "due to funding constraints", and the monitors kept running.
4. The official networks exist, but none publishes an open licence or bulk download that we could find:
   - KLH/ISPU: 15 named Jabodetabek stations in a June 2025 KLH release.
   - DLH DKI: 111 SPKU in 2025, a mix of reference stations and low-cost sensors. Its own study said Jakarta needs 71.
   - BMKG: PM2.5 pages, and its terms forbid scraping.
5. The apps use four different methods:
   - IQAir mixes government reference monitors with community low-cost sensors, then validates and calibrates [F].
   - Nafas runs its own low-cost network ("over 200 sensors" across Indonesia).
   - Google runs a fusion model (reference stations, sensor networks, dispersion models, satellites, traffic) on a 500 m grid.
   - ISPU and JAKI show the government stations on Indonesia's ISPU scale.
6. The terms are the binding constraint:
   - IQAir and Nafas allow personal, non-commercial use only, and forbid republishing, aggregating or automated collection without written permission.
   - Google allows Air Quality API data only for "routing" or "environmental risk indices and correlational research", forbids scraping, and caps caching.
   - We found no terms for ISPU or JAKI.
   - The clean route is OpenAQ's per-provider licences: AirGradient CC BY 4.0, AirNow US Public Domain, Clarity CC0.
7. The same air gets different labels on the two scales:
   - 45 µg/m³ (24-hour mean) is ISPU 87 *Sedang* (moderate) but US AQI 124 "Unhealthy for Sensitive Groups".
   - 140 µg/m³ is ISPU 189 *Tidak Sehat* (unhealthy) but AQI 215 "Very Unhealthy".
   - The 2024 US revision moved the top of "Good" down to 9.0 µg/m³. ISPU's "Baik" (good) runs to 15.5.
8. **The August 2023 dispute.** On 13 August 2023, KLHK's Director General called "Jakarta most polluted" a framing that "needs straightening out". On 16 August 2023 its air-pollution director said IQAir uses a different standard, and that an IQAir device on a bus-depot wall "is not ambient air". A year later, the same Director General cited IQAir data to say 2024 was better than 2023.
9. **What the rules require.** US rules require at least 3 PM2.5 monitors per metropolitan area over 1 million people. The EU directive requires at least 8 PM2.5 sampling points in a zone of 6 million or more, plus one urban "supersite" per 10 million people. Both say these are floors, not targets. We found no WHO number and no Indonesian rule on station counts.
10. **Costs.** A reference monitor costs about $15,000–40,000, plus more than $15,000 a year to run. A low-cost sensor costs $100–5,000. These are vendor figures (Clarity). EPA's test for a low-cost PM2.5 sensor runs three units beside a reference monitor for at least 30 days at each of two sites. The pass marks are R² ≥ 0.70 and RMSE ≤ 7 µg/m³.

---

## 2. Q2: Who measures the air in Jabodetabek?

### 2.1 Networks at a glance

| Network | Instruments | Where | Years | Still reports? | Data access | Licence / terms |
|---|---|---|---|---|---|---|
| **KLH/BPLH (formerly KLHK) ISPU network** (SPKUA) | At least 15 named stations in Jabodetabek (list below); reference-grade AQMS. Nationally: 46 in 2022, and 60 more contracted in 2024 | DKI 7, Bekasi 3, Tangerang + South Tangerang 2, Depok 1, Bogor 2 | Not established (ISPU dates from 1997; P.14/2020 is the current rule) | Yes. A KLH release cites control-room data to 12 June 2025 | ispu.menlhk.go.id no longer connects; ispu.kemenlh.go.id serves a script-only page. No bulk download or API found | None found. P.14/2020 obliges hourly public information for PM2.5 |
| **DLH DKI SPKU** | 5 reference stations before 2023 [S]; 31 SPKU (Aug 2024); 111 SPKU (Apr and Oct 2025), "a combination of reference stations and low-cost sensors" | Across DKI Jakarta | Expanded since 2023 | Yes (shown live in JAKI and udara.jakarta.go.id, 2025) | Portal udara.jakarta.go.id and the JAKI app; the old case found that Jakarta Satu needs registration | None found; the JAKI terms page now shows an admin login |
| **BMKG** | PM2.5 concentration pages per city; beta-attenuation method [S]; number of Jakarta instruments not verified | Not verified | Not verified | Presumably (pages live) [S] | Web pages only; the terms forbid scraping [S] | BMKG Ketentuan Penggunaan [S]; see 3.4 |
| **US Embassy (State Department)** | 2 government monitors (PM2.5; Central also O₃) | Jakarta Central (embassy, −6.1825, 106.8342); Jakarta South (−6.2367, 106.7932) | Central 2016-01-30 → 2025-04-09; South 2016, then 2022-10-03 → 2025-11-04 (OpenAQ) | **No.** Transmission stopped in March 2025; monitors "are running"; State said in Sept 2026 it is "restoring" reporting [S] | Historic data via OpenAQ (AirNow provider) | US Public Domain (OpenAQ licence field) |
| **AirGradient** (low-cost, open hardware) | 13 OpenAQ registrations; 5 reporting | Depok (3), West/Central Jakarta (4, including 2 at one address), Bogor (1), others | 2023-08 → now | Yes, 5 | OpenAQ API | CC BY 4.0 |
| **Clarity** (low-cost) | 1 node | North Jakarta coast (−6.0966, 106.9614) | 2024-01-25 → 2026-08-31 | Stopped | OpenAQ API | CC0 1.0 |
| **Nafas** (low-cost) | 46 sensors in Jabodetabek (2020) [S]; 130 across Jabodetabek, Bali and Yogyakarta (Oct 2021) [S]; "over 200 sensors" across Indonesian cities (2025–26) | Jabodetabek and other cities | 2020 → at least Nov 2025 (last monthly report listed) | Unclear (see Open questions) | Free monthly PDF reports; detailed data "on request" | Personal, non-commercial only (see 3.4) |
| **IQAir / AirVisual community sensors** | Count not known; CNBC (Sept 2023) said IQAir's Jakarta index had 22 contributors including KLHK and BMKG [S] | Includes at least one device on a TransJakarta bus-depot wall (KLHK, Aug 2023) | Not verified | Not verified (we did not open IQAir's city page) | IQAir API (free "Community" plan) [S] | Personal, non-commercial only (see 3.4) |
| **PurpleAir** | None in OpenAQ; the count on PurpleAir's own map needs an API key, which we did not create | Not verified | Not verified | Not verified | PurpleAir API (key) | Not checked |
| **HabitatMap / AirBeam** | 7 registrations | Cipete/Cilandak, South Jakarta | Not established | **Never reported** to OpenAQ | Not available | Not available |
| **Clean Air Catalyst** (research programme) | 3 BAM-1022 reference-grade PM2.5 monitors (+ met); 4 black-carbon-only registrations that never reported | West Jakarta Mayor Office, East Jakarta Mayor Office, Rusunawa Marunda | 2023-09-30 → 2025-06-30 | Stopped | OpenAQ API | Licence field empty; ask the programme |

### 2.2 KLH/BPLH (formerly KLHK) and the ISPU network

**Jabodetabek stations named by KLH.** A KLH/BPLH release of 13 June 2025 counts, for each station, the "Unhealthy" days between 1 April and 12 June 2025. It cites the AQMS control room:
> "Pada periode waktu 01 April - 12 Juni 2025, hasil Tidak Sehat terjadi pada lokasi: Bekasi Kayu Ringin, Bekasi Sukamahi dan Bekasi Bantar Gebang terjadi sebanyak 19 hari, 12 hari dan 20 hari." [V] `klh-2025-mitigasi.txt`
> *(English: In 1 April – 12 June 2025, Unhealthy results occurred at Bekasi Kayu Ringin, Bekasi Sukamahi and Bekasi Bantar Gebang on 19, 12 and 20 days.)*

> "Untuk wilayah DKI, secara berurutan, yaitu di Kelapa Gading, Marunda, Lubang Buaya, Bundaran HI, GBK, Kebon Jeruk dan Jakarsa secara berurutan adalah 7, 33, 11, 6, 4, 9 dan 10 hari." [V] `klh-2025-mitigasi.txt`
> *(English: For DKI, in order, Kelapa Gading, Marunda, Lubang Buaya, Bundaran HI, GBK, Kebon Jeruk and Jagakarsa had 7, 33, 11, 6, 4, 9 and 10 days.)*

> "Kawasan Tangerang terjadi di Tangerang Curug dan Tangerang Selatan Serpong adalah sejumlah 17 dan 6 hari." [V] `klh-2025-mitigasi.txt`
> *(English: In the Tangerang area, Tangerang Curug and South Tangerang Serpong had 17 and 6 days.)*

> "Kemudian di Depok Pancoran Mas sejumlah 20 hari; dan Kawasan berada di wilayah Bogor Tegar Beriman dan Tanah Sereal sejumlah 12 dan 13 hari (Sumber: Ruang Kendali AQMS-KLH, 12 Juni 2025, Jam 22.49 WIB)." [V] `klh-2025-mitigasi.txt`
> *(English: Then Depok Pancoran Mas had 20 days, and Bogor Tegar Beriman and Tanah Sereal had 12 and 13 days. Source: KLH AQMS control room, 12 June 2025, 22:49 WIB.)*

What this shows and doesn't:
- The release names 15 stations. The list may not be complete: it names only stations that had Unhealthy days.
- The five DKI names Bundaran HI, Kelapa Gading, Jagakarsa, Lubang Buaya and Kebon Jeruk match DLH DKI's long-standing reference stations, so ISPU appears to carry local-government stations. This is not verified.
- The release gives no instrument types or start dates.

**National network size.**
- 2022 (Mongabay, a secondary source):
  > "Kementerian Lingkungan Hidup dan Kehutanan (KLHK) memiliki 46 stasiun pemantauan ISPU di kota-kota besar di Indonesia, dengan 5 lokasi pemantauan di DKI Jakarta." [V] `mongabay-20220714.txt`
  > "Stasiun-stasiun ini sejumlah 37 stasiun dimiliki oleh KLHK dan 7 lokasi merupakan stasiun integrasi yang dimiliki pemerintah daerah." [V] `mongabay-20220714.txt`
  > *(English: KLHK has 46 ISPU stations in Indonesia's big cities, 5 of them in DKI Jakarta. Of these, 37 are owned by KLHK and 7 are integrated stations owned by local governments.)*
  37 + 7 = 44, not 46. The source is inconsistent.
- 5 September 2024 (Katadata):
  > "GreenTeams kembali mendapatkan kepercayaan dari Kementerian Lingkungan Hidup dan Kehutanan (KLHK) untuk menambah jumlah Air Quality Monitoring System (AQMS) di seluruh Indonesia sebanyak 60 unit." [V] `katadata-greenteams-60.txt`
  > *(English: GreenTeams was again trusted by KLHK to add 60 AQMS units across Indonesia.)*
  This is a contract. We have not verified how many units were installed.
- Databoks reports from 2023–24 say ISPU is tracked at "72 stations across 31 provinces" [S].

**What the rule says (PermenLHK P.14/2020).** Set 13 July 2020 and promulgated 15 July 2020 (BN 2020 No. 774).
- Definition of a station:
  > "Stasiun Pemantau Kualitas Udara Ambien yang selanjutnya disingkat SPKUA adalah perangkat yang terdiri atas peralatan pemantau kualitas udara ambien yang beroperasi secara terus-menerus dan datanya dapat dipantau secara langsung." [V] `permenlhk-14-2020-bn774.txt`
  > *(English: An ambient air quality monitoring station (SPKUA) is a set of ambient air monitoring equipment that operates continuously and whose data can be monitored directly.)*
- Hourly publication for PM2.5 (Article 10):
  > "setiap jam selama 24 (dua puluh empat) jam untuk parameter partikulat (PM2,5); dan" [V] `permenlhk-14-2020-bn774.txt`
  > *(English: every hour for 24 hours for the particulate parameter PM2.5.)*
- Siting criteria, with no station count (Article 4):
  > "ditempatkan pada udara terbuka dengan sudut terbuka 120° (seratus dua puluh derajat) terhadap penghalang;" [V] `permenlhk-14-2020-bn774.txt`
  > "ketinggian sampling inlet dari permukaan tanah untuk partikel dan gas paling sedikit 2 (dua) meter; dan" [V] `permenlhk-14-2020-bn774.txt`
  > *(English: placed in open air with a 120° open angle to obstructions; sampling inlet at least 2 m above the ground.)*
- Data-completeness rule (Article 7(3)):
  > "Dalam hal hasil penjaminan mutu menunjukkan data valid sebesar ≥75% (lebih besar atau sama dengan tujuh puluh lima persen), data digunakan sebagai dasar penentuan kategori ISPU." [V] `permenlhk-14-2020-bn774.txt`
  > *(English: If quality assurance shows ≥75% valid data, the data are used to set the ISPU category.)*

### 2.3 DLH DKI (Jakarta's environment agency)

**31 stations in August 2024, against a need of 71.** Kompas, 14 August 2024, quoting the agency's head, Asep Kuswanto, on 13 August 2024:
> "Pemerintah Provinsi DKI Jakarta menyampaikan, pihaknya memerlukan 71 titik stasiun pemantau kualitas udara (SPKU)." [V] `kompas-20240814-71-spku.txt`
> "Saat ini baru terealisasi 31 titik," [V] `kompas-20240814-71-spku.txt`
> "kebutuhan SPKU di DKI mencapai 71 unit atau sekitar empat SPKU per kecamatan." [V] `kompas-20240814-71-spku.txt`
> *(English: The provincial government needs 71 SPKU sites. "So far only 31 sites have been built." The need is 71 units, or about four SPKU per district.)*

DKI has about 44 *kecamatan* (districts; the count is not verified here), so 71 is nearer 1.6 per district than four. Treat "four per kecamatan" as a reporting slip, or ask DLH.

Jakarta Smart City's undated blog post agrees with the August 2024 count:
> "akan terlihat data dari 31 SPKU di Jakarta" [V] `jsc-portal-udara.html`
> *(English: you will see data from 31 SPKU in Jakarta.)*

**111 stations in 2025, a mix of reference and low-cost.**
- Kompas, 18 April 2025:
  > "Pemerintah Provinsi (Pemprov) DKI Jakarta memasang 111 stasiun pemantau kualitas udara (SPKU) yang tersebar di berbagai wilayah di Jakarta." [V] `kompas-20250418-111-spku.txt`
  > *(English: The DKI Jakarta provincial government has installed 111 SPKU across Jakarta.)*
- Berita Jakarta (the provincial news portal), quoting Asep Kuswanto on "Friday (10/17)", which is 17 October 2025 (year inferred):
  > "with 111 Air Quality Monitoring Stations (SPKU) active throughout the city." [V] `beritajakarta-integrated.txt`
  > "the monitoring system is a combination of reference stations and low-cost sensors (LCS) installed at various strategic points." [V] `beritajakarta-integrated.txt`
  > "this monitoring network is the result of collaboration between the Jakarta Environmental Agency, the Ministry of Environment and Forestry (KLHK), BMKG, civil society organizations, universities, and partners from the private sector." [V] `beritajakarta-integrated.txt`

**Gap.** No source found gives the split between reference stations and low-cost sensors among the 111, their instruments, or their calibration. None of them appears in OpenAQ.

### 2.4 BMKG

According to search results:
- BMKG publishes PM2.5 concentrations per city at bmkg.go.id/kualitas-udara/pm25, with categories from "Baik (0–15,5 µg/m³)" to "Berbahaya (>250,5 µg/m³)", measured by beta attenuation [S].
- BMKG issued press releases on Jakarta's air in 2023 [T].
- Bisnis (26 Sept 2023) mentions BMKG responding to the difference between ISPU and IQAir [V] (`bisnis-20230926-kpbb-iqair.txt`, wording not quoted here).

The owner's rule is that BMKG pages are read by hand only, so no BMKG page was fetched. To upgrade these to [V], the owner needs to save the PM2.5 page and the terms page by hand.

OpenAQ also lists a low-cost AirGradient unit named "BMKG 1" at −6.1558, 106.8424, close to BMKG's Kemayoran headquarters. It reported from 2026-07-22 to 2026-10-07, and its owner field says AirGradient. It may be a co-location test; this is not verified.

### 2.5 The US Embassy monitors

What OpenAQ's registrations show (`openaq/locations_bbox.json`):

| ID | Name | Provider | First → last |
|---|---|---|---|
| 2538 | US Diplomatic Post: Jakarta Central | StateAir | 2016-01-30 → 2016-11-09 |
| 8637 | Jakarta Central | AirNow | 2016-11-09 → 2025-04-09 |
| 2537 | US Diplomatic Post: Jakarta South | StateAir | 2016-01-30 → 2016-11-09 |
| 8320 | Jakarta South | AirNow | 2022-10-03 → 2025-11-04 |

All four carry `isMonitor = true` and "Government Monitor" as the instrument. The AirNow ones are licensed "US Public Domain".

**This contradicts the old case README.** It says:
> "the two US-Embassy monitors died in 2016" [V] `~/Documents/MyWork/Demo/demo-lab/cases/air-quality/README.md`

The registry shows the Central monitor continuing under the AirNow provider from the exact day the StateAir record ends.

**The 2025 halt.** CBS News (the saved page is timestamped 7 March 2025):
> "the air quality monitors are running, but the effort to transmit air pollution data from embassies and consulates is no longer happening" [V] `cbs-embassy.txt`
> "due to funding constraints that have caused the Department to turn off the underlying network." [V] `cbs-embassy.txt`

**Since then:**
- NPR, via WYPR, 15 September 2026, said the State Department is "in the process of restoring public reporting" with no timeframe given [S]. The page returned HTTP 403 and was not saved.
- Jakarta South's last OpenAQ hour, 2025-11-04, is *after* the March 2025 halt. This is unexplained.
- AirNow's embassy page (airnow.gov/international/us-embassies-and-consulates/) and its international page returned HTTP 404 on 2026-10-26.

### 2.6 OpenAQ v3 inventory, 2026-10-26

- **Request.** `/v3/locations?bbox=106.3,-6.9,107.2,-5.9&limit=1000`, one page, 32 results. The key was read from `.env` and sent as `X-API-Key`. Two further small calls (`/v3/licenses`, `/v3/providers`) were made.
- **Saved files** (in the scratchpad folder above):
  - `openaq/locations_bbox.json` (raw response)
  - `openaq/locations_bbox_summary.csv` (one row per location)
  - `openaq/licenses.json`
  - `openaq/providers.json`
- **Status** is measured from the retrieval time, 2026-10-26 22:26 UTC.
  - Reporting means the last hour was within 14 days. 5 locations.
  - Stopped means silent for more than 14 days. 16 locations.
  - Never means no reading at all. 11 locations.
  - The 28 locations that have a PM2.5 sensor split 5 reporting, 16 stopped and 7 never.

| ID | Name | Provider (owner) | Instrument | Ref.? | Measures | First → last | Status |
|---|---|---|---|---|---|---|---|
| 1367443 | Depok | AirGradient (Unknown Person) | AirGradient Open Air (O-1PP) | no | PM1, PM10, PM2.5, T, RH, particle count | 2023-08-01 → 2026-10-26 | reporting |
| 6539694 | Griya Tugu Asri | AirGradient (GTA) | Open Air Gen 1 (O-1PST) | no | PM1, PM2.5, T, RH, count | 2026-09-14 → 2026-10-26 | reporting |
| 6551316 | Lab. Lingkungan | AirGradient (Unknown Person) | O-1PST | no | same | 2026-09-29 → 2026-10-26 | reporting |
| 6551345 | Lab. Lingkungan 3 | AirGradient (Unknown Person) | O-1PST | no | same; **same coordinates as 6551316** | 2026-10-01 → 2026-10-26 | reporting |
| 6551512 | Patra | AirGradient (Patra Tomang) | O-1PST | no | same | 2026-10-12 → 2026-10-26 | reporting |
| 6455006 | BMKG 1 | AirGradient (AirGradient) | O-1PST | no | same | 2026-07-22 → 2026-10-07 | stopped (19 d) |
| 1894639 | Jakarta | Clarity (Clarity) | Clarity Sensor | no | PM1, PM10, PM2.5, T | 2024-01-25 → 2026-08-31 | stopped (56 d) |
| 5599584 | Bogor Selatan | AirGradient (AirGradient) | O-1PST | no | PM1, PM2.5, T, RH, count | 2025-08-29 → 2026-03-02 | stopped |
| 6095641 | D'Mall Depok | AirGradient (AirGradient) | O-1PST | no | same | 2025-10-14 → 2025-11-22 | stopped |
| 8320 | Jakarta South | AirNow (Unknown Governmental Org.) | Government Monitor | **yes** | PM2.5 | 2022-10-03 → 2025-11-04 | stopped |
| 1563313 | Qoryah Darussalam | AirGradient (Unknown Governmental Org.) | Unknown AirGradient | no | PM1, PM10, PM2.5, T, RH, count | 2023-09-12 → 2025-10-17 | stopped |
| 6051931 | West Jakarta Mayor Office | Clean Air Catalyst | BAM 1022 | **yes** | PM2.5, T, RH, wind | 2023-09-30 → 2025-06-30 | stopped |
| 6051932 | East Jakarta Mayor Office | Clean Air Catalyst | BAM 1022 | **yes** | PM2.5, black carbon, T, RH, wind | 2023-09-30 → 2025-06-30 | stopped |
| 6051933 | Rusunawa Marunda | Clean Air Catalyst | BAM 1022 | **yes** | PM2.5, T, RH, wind | 2023-09-30 → 2025-06-30 | stopped |
| 8637 | Jakarta Central | AirNow (Unknown Governmental Org.) | Government Monitor | **yes** | O₃, PM2.5 | 2016-11-09 → 2025-04-09 | stopped |
| 3084738 | Jaja | AirGradient (Unknown Person) | Unknown AirGradient | no | PM1, PM10, PM2.5, T, RH, count | 2024-09-29 → 2024-10-01 | stopped |
| 2071976 | Krukut | AirGradient (Unknown Person) | Unknown AirGradient | no | same | 2024-01-09 → 2024-09-10 | stopped |
| 2849176 | Margonda Residence 3 | AirGradient (Unknown Person) | Unknown AirGradient | no | same | 2024-05-16 → 2024-09-04 | stopped |
| 1776543 | (a personal name) | AirGradient (Unknown Person) | Unknown AirGradient | no | same | 2023-10-30 → 2024-05-26 | stopped |
| 2538 | US Diplomatic Post: Jakarta Central | StateAir | Government Monitor | **yes** | PM2.5 | 2016-01-30 → 2016-11-09 | stopped |
| 2537 | US Diplomatic Post: Jakarta South | StateAir | Government Monitor | **yes** | PM2.5 | 2016-01-30 → 2016-11-09 | stopped |
| 223262, 223824 | Cilandek (×2) | HabitatMap | HabitatMap Sensor | no | PM2.5 | none | never |
| 1489107 | Cipete | HabitatMap | Aerosol Black Carbon Detector | no | PM2.5 | none | never |
| 3276989, 3280117, 3294802 | Cipete Jakarta (×2), Cipete Dec | HabitatMap | HabitatMap Sensor | no | PM2.5 | none | never |
| 6409860 | Jakarta home open storage room | HabitatMap | HabitatMap Sensor | no | PM2.5 | none | never |
| 6051934–6051937 | North, South, East, West Jakarta | Clean Air Catalyst | N/A | no | black carbon only | none | never |

Notes on the table:
- "Ref.?" is OpenAQ's `isMonitor` flag.
- Location 1776543 is registered under a person's name. It is not reproduced here, and should not go on a page.
- Licences in the response:
  - AirGradient: CC BY 4.0.
  - AirNow: US Public Domain.
  - Clarity: CC0 1.0.
  - Clean Air Catalyst, HabitatMap and StateAir: none listed.

**Compared with the old case (README, 2026-08):**
> "24 PM2.5 stations exist in the Jabodetabek bbox; 2 have reported in the last 14 days, 15 are stale, 7 have never returned a reading." [V] `~/Documents/MyWork/Demo/demo-lab/cases/air-quality/README.md`

There are now 28 PM2.5 locations, and 5 report. All the growth is new AirGradient units registered from September 2026 on.

The old case also measured how far low-cost sensors drift from reference monitors:
> "Consumer-grade stations read 39% above the two reference-grade ones (52.8 vs 38.0 µg/m³)" [V] `~/Documents/MyWork/Demo/demo-lab/cases/air-quality/README.md`

---

## 3. Q3: What the apps show, and how they get the number

### 3.1 Each app's stated method

| App | Stated method | Source and tag |
|---|---|---|
| **IQAir / AirVisual** | Government reference monitors plus low-cost sensors (public AirVisual Pro units and PurpleAir). All data validated against nearby stations, history and weather; low-cost data also put through "a data calibration algorithm based on environmental conditions"; satellite imagery used in calibration | IQAir newsroom, "How is air quality data validated before publishing on the AirVisual platform", dated 4 Feb 2026 [F]. iqair.com answered curl with HTTP 429, so the page was not saved |
| **Nafas** | Its own low-cost sensor network; monthly reports from "over 200 sensors" | Nafas Buka Data page [V] (below). Its co-founder said Nafas co-locates with reference-grade monitors and reported r = 0.951 (April 2023) [S, Fortune IDN; the figure was not found in our saved copy] |
| **Google** (Air Quality API, and the Maps layer it feeds) | Fusion model: reference stations, commercial sensor networks, dispersion models, smoke and dust models, satellites, traffic, land cover, weather; 500 × 500 m grid, 100+ countries | Google Air Quality help centre and API overview [V] (below) |
| **ISPU website / ISPUnet (KLH)** | KLH's continuous stations (SPKUA), converted to ISPU under P.14/2020; PM2.5 published hourly | P.14/2020 [V]; site content not readable without scripts |
| **BMKG** | PM2.5 concentrations per city from beta-attenuation monitors [S] | Not fetched (owner rule) |
| **JAKI** (Jakarta Smart City super-app) and udara.jakarta.go.id | DLH DKI's SPKU network (reference + low-cost), shown on the ISPU scale per P.14/2020; station map, rankings, advice | Kompas 18 Apr 2025 [V]; Berita Jakarta Oct 2025 [V] |

**Quotes behind the table.**

Google's stated method:
> "Google’s air quality model is based on a multi-layered approach (fusion approach) that combines data from various input sources and weights the layers in a sophisticated way." [V] `google-aq-support.txt`
> "The input layers are governmental reference monitoring stations, commercial sensor networks, global and regional dispersion models, fire smoke and dust models, satellite information, traffic data, and auxiliary information, such as land cover and meteorology." [V] `google-aq-support.txt`
> "The Air Quality API provides access to real-time, historical, and forecasted air quality data for over 100 countries with a resolution of 500 x 500 meters." [V] `gaq-overview.txt` (the page says "Last updated 2026-10-23 UTC")

Nafas's open-data page:
> "Nafas Buka Data is a monthly air quality report in Indonesia created by Nafas Foundation, utilizing information from over 200 sensors distributed across several cities in Indonesia." [V] `nafas-buka-data.txt`
> "You can download all the reports below for free, or if you need more detailed data for a special purpose, please click here to request it." [V] `nafas-buka-data.txt`

JAKI and the ISPU scale, Kompas 18 April 2025:
> "Informasi kualitas udara yang disajikan mengacu pada Indeks Standar Pencemar Udara (ISPU), sesuai Peraturan Menteri Lingkungan Hidup dan Kehutanan Nomor 14 Tahun 2020." [V] `kompas-20250418-111-spku.txt`
> *(English: The air quality information shown follows the ISPU, under Minister of Environment and Forestry Regulation No. 14 of 2020.)*

**What we have not verified about what each app displays:**
- IQAir's default scale is the US AQI. This is widely known but not checked in a saved copy.
- Google's API shows its "Universal AQI" by default and offers local indexes. Whether Indonesia's ISPU is one of them is not checked (the "laqis" page was not fetched).

### 3.2 Why two apps disagree

1. **Different scales.** The same 24-hour concentration gets a different number and label; see 3.3.
2. **Different averaging.** The ISPU table is written for 24-hour means, yet PM2.5 ISPU must be published every hour. Whether the ISPU site uses an hourly value or a rolling 24-hour mean is not verified. App "live" numbers are usually hourly or short-window values.
3. **Different instruments.**
   - Reference monitors, low-cost sensors and model output disagree.
   - In the old case, consumer-grade stations read 39% above reference stations.
   - Clean Air Asia's Indonesia director said in April 2025 that most sensors on IQAir are installed by individuals, and that their upkeep and validation are unknown:
     > "Menurut Ririn, sebagian besar sensor pada platform internasional seperti IQAir dipasang oleh individu." [V] `kompas-20250418-111-spku.txt`
     > "Sistem perawatan serta validasinya belum tentu diketahui." [V] `kompas-20250418-111-spku.txt`
     > *(English: According to Ririn, most sensors on international platforms such as IQAir are installed by individuals. "How they are maintained and validated is not necessarily known.")*
4. **Different places.** A street-side or depot sensor is not the same as an urban-background station (KLHK's depot example in 3.5).
5. **Models and measurements.** Google's value is a modelled 500 m grid cell, not a reading.

### 3.3 The two scales

**Indonesia: ISPU (PermenLHK P.14/MENLHK/SETJEN/KUM.1/7/2020, Annex I).**
- Category names, Article 7(4):
  > "a. kategori baik; b. kategori sedang; c. kategori tidak sehat; d. kategori sangat tidak sehat; atau e. kategori berbahaya." [V] `permenlhk-14-2020-bn774.txt`
  > *(English: good; moderate; unhealthy; very unhealthy; or hazardous.)*
- The conversion table is an image in the official gazette PDF (page 10, "A. Tabel Konversi Nilai Konsentrasi Parameter ISPU"). It was read by eye from `src/ocr-permen14/p-10.png`, a render of the saved PDF [V*]. A rough OCR copy is `permenlhk-14-2020-bn774-annex-ocr.txt`. The column is headed "24 Jam partikulat (PM2.5) µg/m³".
  - ISPU 0–50: up to **15,5**
  - ISPU 51–100: up to **55,4**
  - ISPU 101–200: up to **150,4**
  - ISPU 201–300: up to **250,4**
  - ISPU >300: up to **500**
- Note under the table [V*]: "Hasil perhitungan ISPU parameter partikulat (PM2.5) disampaikan tiap jam selama 24 jam" *(the PM2.5 ISPU result is reported every hour for 24 hours)*.
- Worked example on page 11 [V*]: 31.4 µg/m³ gives I = (100−50)/(55.4−15.5) × (31.4−15.5) + 50 = 69.92, rounded to 70, *Sedang*.
- Colours (Annex II, read by OCR, needs a check by eye on page 14): Baik green, Sedang blue, Tidak Sehat yellow, Sangat Tidak Sehat red, Berbahaya black.

**United States: AQI after the 2024 revision (40 CFR Part 58, Appendix G, Table 2; 7-1-25 edition).** The table's title and the revision citation:
> "TABLE 2 TO SECTION 3.4 OF APPENDIX G—BREAKPOINTS FOR THE AQI" [V] `cfr40-58-appG-2025.txt`
> "[89 FR 16403, Mar. 6, 2024]" [V] `cfr40-58-appG-2025.raw.txt`

PM2.5 24-hour rows, copied from `cfr40-58-appG-2025.txt` lines 184–190:

| PM2.5 µg/m³ | AQI | Category |
|---|---|---|
| 0.0–9.0 | 0–50 | Good |
| 9.1–35.4 | 51–100 | Moderate |
| 35.5–55.4 | 101–150 | Unhealthy for Sensitive Groups |
| 55.5–125.4 | 151–200 | Unhealthy |
| 125.5–225.4 | 201–300 | Very Unhealthy |
| 225.5+ | 301+ | Hazardous |

AQI 500 is set at 325.4 µg/m³:
> "PM2.5 24-hour—325.4 μg/m3" [V] `cfr40-58-appG-2025.txt`

**Where the same concentration lands.** These are 24-hour means. Each index is interpolated linearly within its band and rounded.
- ISPU uses (50,15.5), (100,55.4), (200,150.4), (300,250.4), (500,500), as in the regulation's worked example.
- The US AQI uses the Appendix G formula.

| PM2.5 (µg/m³, 24 h) | ISPU | ISPU category | US AQI (2024) | US category |
|---|---|---|---|---|
| 5 | 16 | Baik (good) | 28 | Good |
| 12 | 39 | Baik | 56 | Moderate |
| 15 | 48 | Baik | 62 | Moderate |
| 25 | 62 | Sedang (moderate) | 81 | Moderate |
| 35 | 74 | Sedang | 99 | Moderate |
| 45 | 87 | Sedang | 124 | Unhealthy for Sensitive Groups |
| 55 | 99 | Sedang | 149 | Unhealthy for Sensitive Groups |
| 75 | 121 | Tidak Sehat (unhealthy) | 165 | Unhealthy |
| 100 | 147 | Tidak Sehat | 182 | Unhealthy |
| 140 | 189 | Tidak Sehat | 215 | Very Unhealthy |
| 200 | 250 | Sangat Tidak Sehat (very unhealthy) | 275 | Very Unhealthy |
| 240 | 290 | Sangat Tidak Sehat | 330 | Hazardous |
| 300 | 340 | Berbahaya (hazardous) | 449 | Hazardous |

How the scales differ:
- Between 9.1 and 15.5 µg/m³, ISPU says "good" and the AQI says "moderate".
- Between 35.5 and 55.4, ISPU still says "moderate", while the AQI warns sensitive groups.
- Between 125.5 and 150.4, ISPU says "unhealthy" and the AQI says "very unhealthy".
- An app showing "AQI 120" and the government site showing "ISPU 85" can describe the same air.

### 3.4 Terms of use (checked before any app data is used)

**IQAir: Terms of Use, IQAir North America, Inc., "Last updated July 14, 2026"** [V] `iqair-shop-terms.txt`. This copy covers "https://www.iqair.com/us/".

What it allows:
> "download or print a copy of any portion of the Content to which you have properly gained access, solely for your personal, non-commercial use." [V] `iqair-shop-terms.txt`

What it forbids:
> "no part of the Services and no Content or Marks may be copied, reproduced, aggregated, republished, uploaded, posted, publicly displayed, encoded, translated, transmitted, distributed, sold, licensed, or otherwise exploited for any commercial purpose whatsoever, without our express prior written permission." [V] `iqair-shop-terms.txt`
> "you will not access the Services through automated or non-human means, whether through a bot, script or otherwise" [V] `iqair-shop-terms.txt`
> "Systematically retrieve data or other content from the Services to create or compile, directly or indirectly, a collection, compilation, database, or directory without written permission from us." [V] `iqair-shop-terms.txt`
> "use, launch, develop, or distribute any automated system, including without limitation, any spider, robot, cheat utility, scraper, or offline reader that accesses the Services" [V] `iqair-shop-terms.txt`

Gaps:
- The global terms (IQAir AG, iqair.com/legal/terms-conditions) returned HTTP 429. A search snippet shows the same "copied, reproduced, aggregated, republished" clause, and a regional copy dated "Last updated June 1, 2024" [S].
- The API's own terms were not checked.

**Nafas: Terms & Conditions, "Last updated: August 27, 2020"** [V] `nafas-terms.txt`. The terms are now hosted at nafas.com (© Nafas Technologies Pte. Ltd.).

What it allows:
> "access or use content, data, information and related materials available on the Application solely for personal and not for commercial purposes." [V] `nafas-terms.txt`

What it forbids:
> "Any duplication, distribution, creation of derivative works, sale or offer to sell, display either in part or in full, and use of the Application and/or Services, either digitally or otherwise, including but not limited to the use of additional applications such as modifiers, emulators, etc., which diverge from this Terms and Conditions, as well as the intended purposes determined by Us, is a violation of Our intellectual property rights." [V] `nafas-terms.txt`

**Google: Air Quality API (Maps Service Specific Terms; the page shows "Last modified October 15, 2026").**

What it allows:
> "2.1 Permitted Use. Customer may only use the data retrieved from Air Quality API in (a) air quality based routing solutions developed by Customer, and (b) Customer environmental risk indices and correlational research." [V] `gmp-service-terms.txt`
> "2.2 Caching. Customer may temporarily cache the applicable Google Maps Content from the Air Quality API for the applicable Caching Period pursuant to Table 2.2.1 (Air Quality API Caching Permissions)." [V] `gmp-service-terms.txt`

Under Table 2.2.1:
- Current conditions and hourly forecast values may be kept for "One hour, after which Customer must delete the cached Google Maps Content" [V] `gmp-service-terms.txt`.
- Historic values for a location and time range may be kept "Until the Agreement is terminated" [V] `gmp-service-terms.txt`.

What it forbids. From the Google Maps Platform Terms of Service ("Last modified August 26, 2026"):
> "(a) No Scraping. Customer will not export, extract, or otherwise scrape Google Maps Content for use outside the Services." [V] `gmp-terms.txt`
> "(b) No Caching. Customer will not cache Google Maps Content except as expressly permitted under the Maps Service Specific Terms." [V] `gmp-terms.txt`

From the Air Quality API policies page:
> "Air Quality API results displayed on a map must be shown on a Google Map, and Google attribution is required when displaying this data without a Google Map." [V] `gaq-policies.txt`

**BMKG: Ketentuan Penggunaan (bmkg.go.id/ketentuan-penggunaan).** Not fetched, because of the owner's rule. The search result quotes it as forbidding "program, skrip, agen pengumpul data, atau 'robot' untuk pengambilan data otomatis, pemindaian, atau 'scraping'" *(programs, scripts, data-collecting agents or "robots" for automated retrieval, scanning or scraping)*. It also says BMKG's data, maps and infographics are copyright-protected, and that logos and watermarks must not be removed [S]. The date is unknown.

**ISPU (KLH) and JAKI (Jakarta Smart City).** We found no terms:
- ispu.menlhk.go.id did not connect.
- ispu.kemenlh.go.id is a script-only page, and the saved HTML holds only its title.
- jaki.jakarta.go.id/en/terms-of-use/ now shows an admin login page ("Panel Admin Super-App JAKI") [V] `jaki-terms.txt`.

### 3.5 Disputes over whose number is right

| Date | Who | What (original, then English) | Source |
|---|---|---|---|
| 13 Aug 2023 (KLHK YouTube; reported 14 Aug) | Sigit Reliantoro, Director General of Pollution and Environmental Damage Control, KLHK | > "Menurut Sigit, itu pembingkaian atau framing yang keliru dan perlu diluruskan." *(Sigit says it is a wrong framing that needs straightening out.)* > "Kalau kita lihat mulai tahun 2018 sampai dengan 2023 itu sebetulnya kondisi di Jakarta itu lebih banyak di antara baik dan di sedang ya." *(From 2018 to 2023, Jakarta's conditions were mostly between good and moderate.)* > "Sigit menjelaskan pengukuran kondisi kualitas udara di Jakarta itu tak bisa mengacu pada satu atau dua sumber." *(Measuring Jakarta's air cannot rely on one or two sources.)* | CNN Indonesia, 14 Aug 2023 [V] `cnnid-20230814-framing.txt` |
| 16 Aug 2023 | Luckmi Purwandari, Director of Air Pollution Control, KLHK | > "Kementerian Lingkungan Hidup dan Kehutanan (KLHK) meragukan indeks kualitas udara yang dipublikasi oleh perusahaan teknologi pemantau kualitas udara, IQAir setiap harinya." *(KLHK doubts the air quality index IQAir publishes daily.)* > "Standar yang dipakai IQAir sendiri mengacu pada WHO, yakni konsentrasi polutan 5 mikrogram per meter kubik." *(IQAir's standard refers to WHO, a concentration of 5 µg/m³.)* > "Ia sendiri mengaku sempat melihat langsung alat milik IQAir yang terpasang di salah satu depo bus Transjakarta." *(She says she saw an IQAir device installed at a TransJakarta bus depot.)* > "Nggak bisa, itu bukan udara ambient" *(That won't do, it isn't ambient air.)* | Suara.com, 16 Aug 2023 [V] `suara-20230816-standar.txt` |
| 8 Sep 2023 | CNBC Indonesia Research | Headline: "Bukan IQAir! RI Punya Pengukur Kualitas Udara, Secanggih Apa?" *(Not IQAir! Indonesia has its own air gauge; how advanced is it?)* | [V] `cnbc-20230908-bukan-iqair.txt` |
| 23 Sep 2023 | Puji Lestari, ITB professor | > "Standar konsentrasi baku mutu Indonesia memakai 55 mikrogram berbeda dengan IQAir" *(Indonesia's standard uses 55 µg/m³, different from IQAir.)* > "Puji mengatakan adanya acuan kualitas udara dari produsen air purifier, IQAir, sekitar kawasan Jakarta tidak sesuai dengan standar yang ada di Indonesia." *(Puji says the air-quality reference from air-purifier maker IQAir does not match Indonesia's standards.)* | Republika, 23 Sep 2023 [V] `republika-ispu-only.txt` |
| 26 Sep 2023 | KPBB (Ahmad Safrudin) | > "Komite Penghapusan Bensin Bertimbal (KPBB) meminta kepada pemerintah terutama Ombudsman dan DPR RI segera bertindak mengatasi persoalan data kualitas udara IQAir yang dituding tak akurat karena sarat kepentingan komersial." *(KPBB asked the government, especially the Ombudsman and parliament, to act on IQAir's air data, accused of being inaccurate because of commercial interests.)* | Bisnis.com, 26 Sep 2023 [V] `bisnis-20230926-kpbb-iqair.txt` |
| Aug 2024 | Sigit Reliantoro (KLHK), now citing IQAir | > "Sigit Reliantoro mengatakan kualitas udara di Jakarta berdasarkan data situs pemantau kualitas udara IQAir pada awal Agustus 2024 masuk dalam kategori sedang dengan nilai konsentrasi 61,77 persen." *(Sigit said that, by IQAir's data, Jakarta's air in early August 2024 was in the moderate category.)* | Metro TV (page dated 21 August 2024) [V] `metrotv-sigit-2024.txt` |
| 17 Apr 2025 | Ririn Radiawati Kusuma, Clean Air Asia | Most IQAir sensors are installed by individuals; their maintenance and validation are unknown (quotes in 3.2) | Kompas, 18 Apr 2025 [V] |

Points to check against our own sources before anything goes on a page:
- **Luckmi's "5 µg/m³".** This is WHO's *annual* guideline. IQAir uses it in its annual city rankings. Its live display is an hourly US-AQI-style index. The remark mixes the two; this is our reading.
- **The "25 µg/m³" US figure in the Republika coverage** [S]. It does not match the US AQI, whose "Moderate" band ends at 35.4 µg/m³ for 24 hours (Appendix G above).
- **Sigit's comparison with other cities.** He quoted readings for other cities ("Kopenhagen itu 500") from an "Index Visual Map" [V] `cnnid-20230814-framing.txt`. A reading of 500 in Copenhagen is implausible as an ambient city value, and may be a single faulty sensor. Not verified.

---

## 4. Q9: What a proper network needs

### 4.1 Rules and guidance on how many monitors and where

**United States: 40 CFR Part 58, Appendix D, Table D-5 (7-1-25 edition).** The table's title:
> "TABLE D–5 OF APPENDIX D TO PART 58—PM 2.5" [V] `cfr40-58-appD-2025.txt`

Minimum PM2.5 monitors per Metropolitan Statistical Area (MSA), copied from `cfr40-58-appD-2025.txt` around line 376:

| MSA population | Design value ≥ 85% of a PM2.5 NAAQS | < 85% |
|---|---|---|
| >1,000,000 | 3 | 2 |
| 500,000–1,000,000 | 2 | 1 |
| 50,000–<500,000 | 1 | 0 |

The rule says the minimum is a floor:
> "will include more sites than the minimum numbers required in table D–5 to this appendix." [V] `cfr40-58-appD-2025.raw.txt`
> "At least one monitoring station is to be sited at neighborhood or larger scale in an area of expected maximum concentration." [V] `cfr40-58-appD-2025.raw.txt`

Applied to Jakarta:
- Jakarta's PM2.5 is far above the 9.0 µg/m³ US annual standard. This is our inference; Q1 holds the measured levels. On US rules, Jakarta would therefore need at least 3 PM2.5 monitors per metro area.
- A further PM2.5 monitor goes at a near-road site in metro areas of 1 million or more (paragraph 4.7.1(b)(2), not quoted here).

**European Union: Directive (EU) 2024/2881 of 23 October 2024 (OJ L, 20.11.2024), Annex III, Table 1.**
> "Table 1 – Minimum number of sampling points for fixed measurement to assess compliance with limit values and target values for the protection of human health, and alert thresholds and information thresholds (for all pollutants except ozone)" [V] `eu-2024-2881.txt`

PM2.5 column, applying where concentrations exceed the assessment threshold. Copied from `eu-2024-2881.txt` lines 1826–1983, as transcribed rows:

| Zone population (thousands) | 0–749 | 750–999 | 1,000–1,499 | 1,500–1,999 | 2,000–2,749 | 2,750–3,749 | 3,750–4,749 | 4,750–5,999 | 6,000+ |
|---|---|---|---|---|---|---|---|---|---|
| Min. PM2.5 sampling points | 2 | 2 | 3 | 4 | 4 | 5 | 6 | 7 | 8 |

Related rules in the directive:
> "In each zone where the level of pollutants exceeds the assessment threshold specified in Annex II, the number of sampling points for each pollutant shall not be less than the minimum number of sampling points specified in Points A and C of Annex III." [V] `eu-2024-2881.txt`

Where limit values are met, the minimum may be cut if modelling or indicative measurements are added:
> "the minimum number of sampling points for fixed measurements may be reduced by up to 50 %" [V] `eu-2024-2881.txt`

Supersites:
> "Each Member State shall establish at least one monitoring supersite per 10 million inhabitants at an urban background location." [V] `eu-2024-2881.txt`

Annex III Part B also sets points for the "average exposure indicator". A secondary summary says one per million inhabitants [S]; this was not checked in the text.

**WHO.** No WHO document found sets a minimum number of stations per population [S]. The WHO Air Quality Guidelines (2021) set concentration levels, not network size. WHO's older "Monitoring ambient air quality for health impact assessment" covers network design in general terms [S].

**Indonesia.**
- P.14/2020 sets station requirements and siting (2.2) but no count [V; read the full text layer].
- SNI 19-7119.6-2005 sets how to choose sampling locations [S]. A table of stations by population is often attributed to it but was not found. The standard is sold by BSN and was not read.
- SNI 9178:2023 covers low-cost air sensors: calibration, field co-location and data validation [S, via university theses]. It is also a BSN standard and was not read.
- DKI's own study (August 2024) says Jakarta needs 71 SPKU [V], as in 2.3.

### 4.2 What other Southeast Asian capitals run

This part is weakly sourced: each entry needs a primary-source pass.

| City | Reference stations | Other sensors | Data open? | Source and tag |
|---|---|---|---|---|
| Bangkok | Pollution Control Department (PCD) count not found | City (BMA): "70 BMA air quality monitoring stations across Bangkok" | PCD's Air4Thai is a public website; API not checked | BMA press release on pr-bangkok.com, 4 March 2025 [V] `prbangkok-470865.txt`; PCD not verified |
| Singapore (NEA) | Current count not found; a 2002 NEA report listed 16 stations [S] | none known | NEA publishes PSI/PM2.5 by region; data.gov.sg not checked | [S] |
| Kuala Lumpur (DOE) | National network of 68 stations (a news report from October 2026 citing the government AQI system) [S]; KL's share not found | none known | DOE's APIMS website; not checked | thesun.my page did not load [S] |
| Hanoi | "24 automatic air monitoring stations" received on 27 May 2020 (sponsored by Korea's THT Co.); 35 automatic stations in the city in 2020 [S]; more than 40 fixed and 5 mobile stations in 2025 per a commercial market report [S, weak] | not known | Hanoi publishes an AQI site; not checked | Vietnam Pictorial / VNA, 29 May 2020 [V] `vnanet-447561.txt` |
| Metro Manila (DENR-EMB) | A 2019 paper's table lists 93 stations, including 27 continuous PM10/PM2.5 monitors [S] | not known | EMB's air-quality pages; aqicn notes EMB's PM page moved [S] | [S] |

The Hanoi quote:
> "The Hanoi People’s Committee held a ceremony on May 27 to receive 24 automatic air monitoring stations sponsored by the Republic of Korea’s THT Co., Ltd." [V] `vnanet-447561.txt`

The Bangkok quote:
> "The data is measured from 70 BMA air quality monitoring stations across Bangkok." [V] `prbangkok-470865.txt`

### 4.3 Costs and calibration

**Prices.** These come from a vendor of low-cost sensors (Clarity), so the source has an interest in the comparison. The saved page shows the date 11 October 2026, which may be an update date.
> "The purchase cost of a regulatory-grade reference monitor usually ranges between $15,000 to $40,000." [V] `clarity-cost-guide.txt`
> "Low-cost sensors offer a more affordable alternative; however, they can greatly vary in price, ranging from $100 to $5,000." [V] `clarity-cost-guide.txt`

On running costs, its table says regulatory monitors "Can be more than $15,000 per year" [V] `clarity-cost-guide.txt`.

A Lawrence Berkeley National Laboratory news release (18 Aug 2020) put reference monitors at "$20,000 or more" [S]; the page returned HTTP 403.

**What calibration takes.** US EPA, *Performance Testing Protocols, Metrics, and Target Values for Fine Particulate Matter Air Sensors*, EPA/600/R-20/280, February 2021. Our saved copy is a third-party upload of the EPA report, hosted by Clarity; check it against EPA's own file before publishing.
- **Base testing** (field), from Table ES-1:
  > "Consists of field deployments of at least three replicate PM2.5 air sensors with collocated FRM/FEM monitors for a minimum of 30 days each, at two test sites within different climate regions." [V] `epa-pm25-sensor-targets-2021.raw.txt`
- **Target values**, from Table ES-2:
  > "Table ES-2. Base and Enhanced Testing – Recommended Performance Metrics and Target Values" [V] `epa-pm25-sensor-targets-2021.txt`
  - precision SD ≤ 5 µg/m³ or CV ≤ 30%
  - slope 1.0 ± 0.35
  - intercept −5 ≤ b ≤ 5 µg/m³
  - R² ≥ 0.70
  - RMSE ≤ 7 µg/m³ or NRMSE ≤ 30%

**Jakarta's own evidence:**
- In the old case, low-cost stations averaged 52.8 against 38.0 µg/m³ for reference stations.
- The two co-located registrations diverged before one went silent (README).
- A permanent co-location site beside a reference monitor is therefore not optional.

### 4.4 What a neighbourhood network would take (synthesis, for the page writer)

1. **A reference backbone that publishes openly.**
   - The official stations exist: at least 15 KLH stations in Jabodetabek, and DKI's reference subset of its 111.
   - The missing piece is open, machine-readable publishing with a licence. Today nothing official reaches OpenAQ.
2. **Low-cost density, tied to the backbone.**
   - DKI's own figure of 71 sites is far above any legal minimum: the US needs 3 per metro area and the EU 8 per 6-million zone.
   - Neighbourhood coverage implies hundreds of sensors.
   - Each needs co-location (EPA base testing, or SNI 9178:2023) and recalibration in the field.
3. **Upkeep is the hard part.**
   - Of 28 PM2.5 registrations in the box, 16 stopped and 7 never reported.
   - The Clean Air Catalyst BAMs ran 21 months.
   - Running costs, not purchase, decide survival: more than $15,000 a year per reference monitor.

---

## 5. Apps' terms at a glance

| App | What it allows | What it forbids | Quote (shortened; full text in 3.4) | Date of terms |
|---|---|---|---|---|
| IQAir / AirVisual (IQAir North America ToU) | Personal, non-commercial download or print | Copying, aggregating or republishing for commercial purposes without written permission; automated access; systematic retrieval into a database; scrapers | "solely for your personal, non-commercial use" … "Systematically retrieve data or other content from the Services to create or compile, directly or indirectly, a collection, compilation, database, or directory without written permission from us." [V] | Last updated 14 Jul 2026 (global IQAir AG terms: 1 Jun 2024 [S]) |
| Nafas | Personal, non-commercial use of data in the app; monthly reports free to download; detailed data on request | Duplication, distribution, derivative works, display "either in part or in full" | "solely for personal and not for commercial purposes" [V] | Last updated 27 Aug 2020 |
| Google Air Quality API (and Maps) | Use in air-quality routing and "environmental risk indices and correlational research"; cache current or forecast values 1 h, history until the agreement ends | Scraping or exporting outside Google's services; caching beyond the table; showing results on a non-Google map; display without attribution | "Customer may only use the data retrieved from Air Quality API in (a) air quality based routing solutions developed by Customer, and (b) Customer environmental risk indices and correlational research." [V] | Service terms modified 15 Oct 2026; ToS 26 Aug 2026 |
| ISPU (KLH) site / ISPUnet | Not stated (public information duty under P.14/2020) | Not stated | none found | none found |
| BMKG | Human reading via browser or official apps [S] | Programs, scripts, robots, scraping; removing logos or watermarks [S] | "program, skrip, agen pengumpul data, atau 'robot' … 'scraping'" [S] | unknown |
| JAKI (Jakarta Smart City) | Not found | Not found | Terms URL shows an admin login [V] | none found |
| OpenAQ (for comparison; the data route) | Per provider: AirGradient CC BY 4.0; AirNow US Public Domain; Clarity CC0 1.0 | Per provider; Clean Air Catalyst and HabitatMap list no licence | `openaq/locations_bbox.json`, `openaq/licenses.json` [V] | retrieved 26 Oct 2026 |

**Bottom line.** openstudy.id is non-commercial, which matters because IQAir's and Nafas's restrictions are written around commercial use and automated collection. Even so, republishing their numbers on a page needs written permission:
- IQAir forbids aggregating and republishing, and forbids building databases "without written permission".
- Nafas grants personal use only.

Google's terms allow "correlational research", which could cover Q8. Showing Google's values on our pages is constrained, and needs a billed Maps Platform account.

---

## 6. Data we could use

| Dataset | Publisher | Coverage | Access | Licence or terms |
|---|---|---|---|---|
| OpenAQ v3, AirGradient sensors | AirGradient via OpenAQ | 13 registrations in the box; 2023-08 → now; hourly PM2.5 (low-cost, uncorrected) | API with key (we have one) | CC BY 4.0 (attribute AirGradient and OpenAQ) |
| OpenAQ v3, US Embassy monitors | US State Department via AirNow/OpenAQ | Central 2016-01 → 2025-04; South 2016, then 2022-10 → 2025-11 | API | US Public Domain |
| OpenAQ v3, Clean Air Catalyst BAM-1022 ×3 | Clean Air Catalyst (Vital Strategies / WRI programme; the partner list is not verified) | 2023-09-30 → 2025-06-30; reference-grade | API | **No licence listed. Ask before publishing** |
| OpenAQ v3, Clarity node | Clarity | 2024-01 → 2026-08, one site | API | CC0 1.0 |
| KLH ISPU station data | KLH/BPLH | At least 15 Jabodetabek stations; hourly | No bulk or API found; formal request via KLH's PPID under the Public Information Act (UU 14/2008) is the route (not yet tried) | None found |
| DKI SPKU data (111 sites) | DLH DKI / Jakarta Smart City | DKI only; 2023 → now | udara.jakarta.go.id, JAKI (view only); Jakarta Satu (registration); PPID DKI request | None found |
| Nafas Buka Data monthly reports | Nafas Foundation | Monthly PDFs, Sept 2023 → Nov 2025 listed; "over 200 sensors" | Free download; detailed data on request | Nafas T&C: personal, non-commercial; ask in writing |
| BMKG PM2.5 | BMKG | Per-city pages | By hand only; a formal data request is the route | Ketentuan Penggunaan forbids scraping [S] |
| Google Air Quality API (history, forecasts) | Google | 500 m grid; "hourly history (up to 30 days)" [V] `gaq-overview.txt` | Billed Google Maps Platform account | Research use allowed; display rules and caching limits apply |
| IQAir / AirVisual | IQAir | City and station data | API (Community plan) [S] | No republishing or aggregation without written permission; not usable as is |

---

## 7. Open questions

1. **KLH ISPU.**
   - The full Jabodetabek station list, with start dates and instruments.
   - Whether hourly PM2.5 ISPU uses the hourly value or a rolling 24-hour mean.
   - Any API or licence. A PPID request would settle all three.
2. **DKI's 111 SPKU.** How many are reference monitors and how many low-cost sensors, what instruments they use, how they are calibrated, and on what terms the data can be reused.
3. **Terms not seen.**
   - JAKI, udara.jakarta.go.id and the ISPU site.
   - IQAir's global (Swiss) terms and its API terms (HTTP 429 to curl).
   - Google's consumer Maps layer terms.
   - The owner could save these pages by hand.
4. **BMKG.** Save the Ketentuan Penggunaan and PM2.5 pages by hand, to upgrade the [S] quotes, and confirm BMKG's Jakarta instrument(s). Is the AirGradient "BMKG 1" unit a co-location test?
5. **US Embassy.**
   - Has reporting resumed (State said in Sept 2026 that it is "restoring" it [S])?
   - Why does OpenAQ show Jakarta South reporting until 2025-11-04, after the March 2025 halt?
6. **The old case README** says the embassy monitors died in 2016. The registry shows otherwise (2.5); the README needs a correction note.
7. **PurpleAir.** The count in Jabodetabek needs an API key, which we did not create.
8. **Nafas.** Is the outdoor network still running? The last monthly report listed is November 2025, and the site now sells indoor "Clean Air Zone" services.
9. **Clean Air Catalyst.** The data licence, and whether the three BAMs were moved or stopped.
10. **"Lab. Lingkungan" (×2).** Who runs these two co-located AirGradient units in West Jakarta? They may be a co-location test.
11. **Southeast Asia (4.2).** Every count needs a primary source: PCD, NEA, DOE, Hanoi's environment department, EMB.
12. **Indonesian standards.** SNI 19-7119.6-2005 and SNI 9178:2023 are paid BSN standards, not read. Also check whether PP 22/2021 says anything on station numbers.
13. **Inconsistent figures.**
    - Mongabay: 46 stations, but 37 + 7 = 44.
    - DLH: 71 SPKU "about four per kecamatan", but DKI has about 44 kecamatan.
    - The Berita Jakarta year (2025) is inferred from "Friday (10/17)".
14. **Keeping the sources.** The saved sources sit in a session scratchpad (`manifest.tsv` lists them). If the quote check is to run later, copy `src/`, `openaq/` and `manifest.tsv` into the repository first.
