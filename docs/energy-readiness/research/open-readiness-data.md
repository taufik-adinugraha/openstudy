# Open data for an energy transition readiness index: provinces and regencies

Research note, 9 October 2026. The question: which open, free data, other than village records, can measure how ready each province or regency is to take part in the energy transition? Village-level sources are in `open-village-data.md` and are not repeated here. CELIOS's method is in `celios-method.md`.

## Summary

1. **Province-level readiness can be built from free data.** Every dimension has at least one open source with a value for all 38 provinces.
2. **Regency-level is possible for people, money and audits.** It is weak for energy itself. The BPS web API has full regency series for HDI, schooling, poverty, spending, unemployment and household electricity (2020–2025). Regency cooking-fuel and lighting tables are patchy.
3. **Two finds matter most:**
   - **Regency fiscal data no longer depend on DJPK.** The fiscal-capacity regulation (PMK 97/2025) and the BPS finance books cover every regency.
   - **ESDM's One Map server has EBTKE's renewable-potential layers.** Each record carries its province and regency, and the server can add them up by province.
4. **DJPK is still unreachable from our network.** On 9 October every kemenkeu.go.id host timed out in the TLS handshake. Through an outside fetcher the portal works and exports per-region XML-Excel files.
5. **Governance indices are mostly closed.** BPK audit opinions are open (all 545 regional governments, 2020–2024). The adopted regional energy plans (RUED) can be listed from JDIH BPK. The innovation index (IID), the government-performance evaluation (EPPD), KPK's MCP and SPI scores are not open as full tables.
6. **Resource rasters are open (CC BY 4.0) but need computing.** These are Global Solar Atlas PVOUT and Global Wind Atlas v4. The official province tables are old: RUEN 2017, 34 provinces.
7. **Grid data sit in PDFs.** Statistik PLN 2024 has reliability (SAIDI/SAIFI) by PLN unit. RUPTL 2025–2034 has planned additions by province and reserve margins. Rooftop solar by province is not published.
8. **Licences are the weak point.** Only the international sources carry open licences. Indonesian regulations (RUED, RUEN, PMK) have no copyright under UU 28/2014 art. 42. BPS's API terms are non-commercial with a required notice.

**Status marks:** **[V]** means checked with a real request, or read from a saved file, on 9 October 2026. **[S]** means seen only in search results or news. **[unverified]** means not confirmed. **[blocked]** means the site refused us; we did not try to get round it.

Downloads are in `sources/`, git-ignored, about 134 MB from this track:
- `bps/` holds API JSON, the SIMDASI coverage scan and the finance books;
- `resource/`, `institutions/`, `grid/` and `djpk/` hold the other files.

Files from the 8 October research are reused from `docs/energy-transition/research/sources/dl/`: HEESI 2025, Statistik PLN 2024, Statistik Ketenagalistrikan 2024 and RUPTL 2025–2034.

---

## 1. Resource potential

| Source | What it holds | Level | Years | Format, bulk access | Licence or terms | Sample value seen | Status |
|---|---|---|---|---|---|---|---|
| **Global Solar Atlas** (World Bank/ESMAP, Solargis). Listing: `api.globalsolaratlas.info/download/Indonesia` | PVOUT, GHI, DNI and others; long-term averages | Raster, about 250 m [S]. **Province and regency means must be computed** | Long-term average, about 1999–2018 [S]; files dated 22 Oct 2019 | GeoTIFF zip 334.4 MB, AAIGRID zip 120.0 MB. A GET redirects to a signed World Bank S3 URL (HEAD returns 404). Not downloaded (over the 200 MB cap) | World Bank catalogue entry (via energydata.info API): "Creative Commons Attribution 4.0". The attribution wording ("…Global Solar Atlas 2.0, a free, web-based application developed and operated by the company Solargis s.r.o. on behalf of the World Bank Group…") is [S] | File list and sizes read from the API (`resource/gsa_indonesia_listing.json`) | [V] |
| **Global Wind Atlas v4** (DTU, World Bank). `globalwindatlas.info/api/gis/country/IDN/wind-speed/100` | Mean wind speed, power density and capacity factors | 250 m raster. **Must be computed** | Model climatology; file dated 12 Jun 2025 | GeoTIFF: wind speed at 100 m is 304 MB, capacity factor (IEC2) is 322 MB (302 redirect to a CDN). Not downloaded | World Bank Data Catalogue 0038957: "License: Creative Commons Attribution 4.0", "Public". The energydata.info Indonesia entry is also CC BY 4.0 | `content-length: 304073904`, `last-modified: Thu, 12 Jun 2025` | [V] |
| **ESDM One Map, EBTKE potential layers** (`geoportal.esdm.go.id/gis5/rest/services/BLK_A/…`) | Solar on settlement, open and savanna land (1,211,243 cells: GWp, kWh/kWp, TWh/yr). Wind (309,458 cells: 50 m speed, km²). Hydro sites (53,111, by class). Floating PV (783 lakes, MW). Also waste and ocean current | Cell or site, with **province and regency fields**. The server returns sums grouped by province (`outStatistics`), so no local raster work is needed | Not stated | ArcGIS REST JSON, 2,000 records a page, server-side statistics | No licence text. The copyright field names "Balai Besar Survei Dan Pengujian … Ditjen EBTKE". UU 28/2014 art. 43(b) lets government works be reused unless declared protected | Solar sum by province: Papua 27,767 GWp; total 199,418 GWp over 34 (old) provinces. That is about 60 times ESDM's headline potential, so it is full-coverage theoretical potential with an undocumented method. Hydro: 21,792 micro-hydro class-A sites, 350 large-hydro sites. Floating PV: Waduk Keuliling, Aceh Besar, 12.93 MW. Wind province names mix cases (48 groups) | [V] |
| **RUEN annex I** (Perpres 22/2017) on JDIH BPK | Potential per province: geothermal (T35), hydro, mini/micro hydro (T40), bioenergy (T42), solar (T44), wind (T46), ocean (T48) | Province (34) | 2017 | Scanned PDF with OCR, 115 pp., 20.6 MB (`resource/ruen_perpres22_2017_lampiran1.pdf`). OCR has errors ("tampung" for Lampung) | A regulation. UU 28/2014 art. 42: "Tidak ada Hak Cipta atas hasil karya berupa: … b. peraturan perundang-undangan" | Solar: Kalimantan Barat 20,113 MW; total 207,898 MW. Bioenergy: Riau 4,195.1 MW. Geothermal: Jawa Barat 3,765 MW | [V] |
| **IESR, "Beyond 443 GW"** (Oct 2021) | GIS technical potential by province: solar, wind, hydro, biomass, pumped hydro | Province (34) | 2021 | PDF, 31 pp. curl got 403; read through an outside fetcher (`resource/iesr_beyond_443gw_2021.pdf`) | No licence. "Please cite as: IESR (2021)…" | Table 8, solar technical capacity: NTT 338.59 GWp (scenario 1), 312.49 GWp (scenario 2) | [V] |
| **ESMAP Indonesia small-hydro GIS database** (energydata.info) | 155 "most promising" sites with province, district, MW, LCOE. Full database is 837 MB | Site, with province and regency | June 2017 | GeoJSON, 115 KB. It has trailing junk text ("System.IO.MemoryStream"), so it needs a lenient parser | "Creative Commons Attribution 4.0" | Meseh-2, Manggarai (NTT): 11.87 MW, LCOE 67.24 | [V] |
| Geothermal working areas (WKP), One Map `gis5/…/Wilayah_Kerja_Panas_Bumi` | Working areas with regency and status | Area | not stated | ArcGIS REST | As One Map | Service still listed on 9 Oct. Count of 63 is from the 8 Oct run | [V] listed |

## 2. Plans and institutions

| Source | What it holds | Level | Years | Format, bulk access | Licence or terms | Sample value seen | Status |
|---|---|---|---|---|---|---|---|
| **JDIH BPK** (`peraturan.bpk.go.id/Search?tentang=…`) | Regional regulations with number, title, date in force and PDF. Used to list **RUED Perdas** | Province (also regency) | 2018–2024 for RUED | HTML search pages, curl works. PDF downloads. List saved as `institutions/rued_perda_list_jdih_bpk.csv` | Regulations have no copyright (art. 42). No site licence seen | 28 provincial RUED Perdas plus Qanun Aceh 4/2019. First: Jawa Tengah Perda 12/2018 (in force 19 Dec 2018). Latest: Papua Barat 2/2024 (18 Jan 2024), Jawa Timur amendment 3/2024. Not indexed: Sumbar, Sumsel, Kepri, Malut, and the original Jatim Perda 6/2019 | [V] |
| ESDM news, 2 Dec 2024 | Count of RUED Perdas | Province | 2024 | Web page | n/a | "Sebanyak 33 provinsi … telah memasukkan RUED ke dalam Perda". Papua is scheduled; Papua Barat Daya is drafting; Papua Tengah, Selatan and Pegunungan have none | [V] |
| **RUED targets** (inside each Perda) | Renewable share of the primary mix, plus capacity goals | Province | 2025, 2050 | PDF text; must be read Perda by Perda. Definitions differ | No copyright | DKI Perda 5/2023: renewables ≥0.67 MTOE in 2025 (4.4% of primary mix) and 2.14 MTOE in 2050 (7.5%); solar ≥20 MW by 2025, 200 MW by 2050 | [V] for DKI |
| Other regional renewable rules (JDIH BPK title search) | Pergub and Perda on renewables or solar | Province, regency | various | As above | No copyright | "energi terbarukan": 28 results, e.g. Pergub Jateng 18/2026, Pergub Kaltim 5/2023. "tenaga surya": 15 results | [V] |
| Provincial energy office (Dinas ESDM) | Whether an energy office exists | Province | — | No open list found | — | Under UU 23/2014 energy affairs sit with provinces, not regencies, so there is little variation | [unverified] |
| **BPK opinions on regional accounts** (IHPS I 2025, annex C.1.1; copy on `jatim.bpk.go.id`) | WTP/WDP/TW/TMP opinion for every regional government | Province, regency, city (545) | 2020–2024 | PDF, 288 pp., 23.9 MB; the annex extracts cleanly with pdftotext (`institutions/bpk_ihps_i_2025.*`) | No licence seen (government report; art. 43(b)) | Kab. Simeulue: WTP in all five years. 2024: 491 WTP of 545 [S] | [V] |
| Regional innovation index (IID, Kemendagri BSKDN) | Score and category for each region | Province, regency | 2018–2025 | Portal's "DATA INDEKS" link is a dead "#". Decree 400.10.11-4898/2024 (annex with all regions) is hosted only on a Papua Barat PPID site whose TLS certificate has expired | — | Top 2024 score: Banyuwangi 98.86 [S] | [blocked] |
| Performance evaluation (EPPD, Kemendagri) | Score, rank, status | Province, regency | yearly | Kepmendagri 100.2.1.7-6646 (21 Dec 2023) [S]. No open table found. jdih.kemendagri.go.id does not resolve | — | Only press releases | [unverified] |
| KPK MCP (prevention monitoring) | Score per regional government | Province, regency | yearly | No open table found | — | 2024: Bali 99, Jawa Barat 97 [S] | [unverified] |
| KPK integrity survey (SPI) | Integrity index per institution | 37 provinces, 508 regencies and cities | 2024 | Press release only. Some regencies post their own reports | — | National 71.53 (2024), read on kpk.go.id | [V] national only |

## 3. Household energy and access

Variable IDs are BPS dynamic tables, domain `0000`. All were fetched through `webapi.bps.go.id/v1/api/list/model/data/…` with the project key; the JSON is saved in `sources/bps/0000/`. SIMDASI tables come through `…/interoperabilitas/datasource/simdasi/id/25/…`.

| Source | What it holds | Level | Years | Format, bulk access | Licence or terms | Sample value seen | Status |
|---|---|---|---|---|---|---|---|
| BPS **var 2832** | % households using electricity (PLN or non-PLN), Susenas | **Regency (514)** and province | 2020–2025 | API JSON | BPS API terms (see note) | 2025: Nduga 76.52; Sumba Timur 99.1; Indonesia 99.55 | [V] |
| BPS var 87 / 772 / 853 / 856 | % households lit by PLN / by any electricity / split urban-rural | Province | 2016–2025 | API JSON | as above | 2025: PLN 98.46, any electricity 99.55 (Indonesia) | [V] |
| BPS **var 150** | % households by main cooking fuel: electricity, LPG, kerosene, charcoal, wood, other | Province | 2012–2025 (10 yrs) | API JSON | as above | 2025 Indonesia: LPG 89.71, wood 6.83, kerosene 2.63, electricity 0.43 | [V] |
| BPS SIMDASI 4.3.3 / 4.3.5 | Lighting source (PLN / non-PLN / none) and cooking fuel by regency | Regency | Patchy, see note | API JSON per province and year | as above | Jawa Tengah 2025: every regency 100% PLN | [V] |
| BPS var 398, 406 | % households / % people aged 5+ who used the internet in the last 3 months, urban and rural | Province | 2015–2024 | API JSON | as above | 2024, people: Papua Pegunungan 6.76; DKI 87.84; Indonesia 72.78 | [V] |
| BPS var 1693–1695 | Household internet use by lighting source | Province | Susenas years | API JSON | as above | not read | [V] listed |
| **ESDM electrification ratio**, One Map `gis5/…/Rasio_Elektrifikasi` ("RE TW II 2026") | Electrified households ÷ households | Province (38) | Q2 2026 | ArcGIS REST JSON (`grid/geoportal_rasio_elektrifikasi_tw2_2026.json`) | No licence text | 14 provinces at 100%. Lowest: Papua Pegunungan 93.73, Papua Tengah 93.88, NTT 97.26 | [V] |
| Statistik Ketenagalistrikan 2024, Table 7 (Gatrik) | Households electrified by PLN or non-PLN; ratio | Province | 2024 | PDF | No licence | NTT: 1,209,067 PLN and 99,794 non-PLN households; ratio 96.35% | [V] |
| Rooftop solar in household data | — | — | — | Susenas has no solar category: "non-PLN" lumps solar with diesel and micro-hydro | — | — | not found |

**Note on SIMDASI regency coverage.** We scanned all 38 provinces (`bps/simdasi/coverage_summary.json`).
- The latest regency lighting table is from 2025 in only 6 provinces. Most stop in 2023.
- Some stop earlier: NTT in 2020, Sulawesi Tengah in 2019, Maluku in 2019.
- The four new Papua provinces have no regency table.
- Var 2832 is the complete regency electricity series.
- Papua regencies appear twice in the regency series (vars 2205, 416, 2832): once under the old province, empty, and once under the new one.

**BPS terms (verified, API terms of use, December 2022):**
- §7: "BPS berkomitmen pada akses gratis dan terbuka ke API BPS untuk tujuan non-komersial."
- §4B: every view must show "Layanan ini menggunakan API Badan Pusat Statistik (BPS)".
- §4E: no selling, renting or sublicensing, nor "mencari pendapatan dari penggunaan … API BPS … kecuali telah diatur dalam Perjanjian Kerja Sama".
- §12: content use follows the website terms (`bps.go.id/website/fileMenu/S&K.pdf`). That PDF returned 403 (Cloudflare) on 9 Oct [blocked]. The 8 Oct run saw it, in search text only, as allowing reuse with citation [S].

## 4. Human capital and economy

| Source | What it holds | Level | Years | Format | Licence | Sample value seen | Status |
|---|---|---|---|---|---|---|---|
| BPS **var 2205** / 2207 | HDI (new method, life expectancy from the 2020 census long form) | Regency / province | 2020–2025 | API JSON | BPS terms | 2025: Kota Surabaya 85.65; Nduga 40.35; Indonesia 75.9 | [V] |
| BPS var 413 / 494 | HDI, older series | Regency / province | 2015–2024 | API JSON | BPS terms | 2024 Indonesia 74.2 | [V] |
| BPS **var 415** | Mean years of schooling | Regency and province | 2016–2025 | API JSON | BPS terms | 2025: Nduga 2.19; Surabaya 11.15; Indonesia 9.07 | [V] |
| BPS var 1443 | Gross enrolment in higher education (ages 19–23) | Province | 2016–2025 | API JSON | BPS terms | 2025: Aceh 42.81; Indonesia 32.89 | [V] |
| BPS SIMDASI 3.2.4 | Adults 15+ by highest schooling (SD, SMP, SMA incl. SMK, tertiary) and labour status | Province | 2018–2025 | API JSON | BPS terms | Jawa Barat 2025: 3,545,586 tertiary of 39,237,385 (9.0%) | [V] |
| Vocational (SMK) graduates separately | — | — | — | Not in the dynamic tables; SMA and SMK are grouped. SIMDASI 4.1.8 counts SMK schools and pupils (Kemendikbud) | — | — | not found |
| BPS **var 621** / 192 | Poverty rate P0 | Regency (2016–2025) / province (2017–Mar 2026) | — | API JSON | BPS terms | Regency 2025: Nduga 32.89, Surabaya 3.56. Province Mar 2026: Papua 18.39, Indonesia 8.07 | [V] |
| BPS **var 416** | Adjusted per-capita expenditure (HDI component), '000 Rp per person per year | Regency and province | 2016–2025 | API JSON | BPS terms | 2025: Surabaya 20,679; Nduga 4,773; Indonesia 12,802 | [V] |
| BPS var 288 | GRDP per capita, current and 2010 prices | Province | 2016–2025 | API JSON | BPS terms | 2025, current prices: Kalimantan Timur 208,331; Indonesia 83,748 ('000 Rp) | [V] |
| BPS SIMDASI 15.2.5; var 2533; var 2776 / 2836 | Regency GRDP per capita (2025 in all 38 provinces); regency GRDP in 3 broad sectors (2022–2025); 17 industries (2026 quarters only) | Regency | as stated | API JSON | BPS terms | Kutai Kartanegara 2025: primary sector 146,765 of 210,653 bn Rp. In 2026, mining is 52.74% of GRDP; Morowali manufacturing 76.42% | [V] |
| BPS **var 2824** / 543 | Open unemployment rate | Regency (2017–2025) / province | — | API JSON | BPS terms | 2025: Simeulue 5.31; Indonesia 4.85 | [V] |
| BPS var 2333 | Employed by 17 industries, incl. **D Electricity and gas** and **B Mining**, Sakernas Feb/Aug | Province | 2021–Feb 2026 | API JSON | BPS terms | Aug 2025, D: Indonesia 363,987; Aceh 6,954. **Feb 2026 province values look wrong**: Aceh D 60,222 against 2,500 a year earlier; Aceh mining 329,772 against 21,431. Use August 2025 or check the publication | [V] |
| BPS var 2825 | Employed by regency, in 3 broad sectors only | Regency | 2017–2025 | API JSON | BPS terms | Morowali 2025: manufacturing 25,516 | [V] |
| Green jobs | — | — | — | No BPS table or publication found (catalogue of 1,758 variables searched: `bps/var_catalogue_0000.tsv`) | — | — | not found |

## 5. Fiscal capacity and spending

| Source | What it holds | Level | Years | Format, bulk access | Licence or terms | Sample value seen | Status |
|---|---|---|---|---|---|---|---|
| **DJPK portal** (`djpk.kemenkeu.go.id/portal/data/apbd`, `/tkdd`, Dana Desa) | Budget and realisation (revenue incl. PAD, transfers, spending, financing). Transfers: DBH, DAU, DAK, special autonomy | Province, regency, all regions | 2011–2027 | Export `portal/csv_apbd?type=apbd&periode=12&tahun=2024&provinsi=01&pemda=00` returns XML Spreadsheet 2003 | No licence seen on 9 Oct (8 Oct run saw a "Hak Cipta Direktorat Jenderal Perimbangan Keuangan" footer) | provinsi=01, pemda=00, 2024 (probably Aceh province): revenue realised Rp 11,396,038,068,930; PAD Rp 3,225,685,925,856 (106.85% of budget). All regions: PAD Rp 383.3 trillion (97.06%). Files in `djpk/` | **[blocked] from our network** (HTTPS to djpk, sikd, www, data and data-apbn .kemenkeu.go.id all time out; plain HTTP gives 301). **[V] through an outside fetcher** |
| **PMK 97/2025, "Peta Kapasitas Fiskal Daerah"** (JDIH BPK) | Fiscal-capacity ratio and category for every province and regency | 38 provinces, 508 regencies | Set 22 Dec 2025. Earlier maps: PMK 65/2024, 84/2023 and back to 2017 | PDF, 26 pp., text layer; about 536 rows parse with pdftotext (`djpk/pmk97_2025*`) | A regulation: no copyright (art. 42) | Aceh province 0.788 "Sedang"; Papua Barat 2.545 "Sangat Tinggi"; Kab. Simeulue 0.073 "Rendah"; Kab. Nduga 0.244 "Tinggi" | [V] |
| **BPS, Statistik Keuangan Pemerintah Kabupaten/Kota 2024 dan 2025** (31 Dec 2025) and the province book | Per-regency ratios: decentralisation degree (PAD ÷ revenue), independence, tax ratio, spending by function | Regency (by province); province | 2024 realisation, 2025 budget | PDF, 520 pp. and 106 pp., via `webapi.bps.go.id/download.php` (`bps/pub/`). Text extracts with a watermark | BPS terms. Source line: "DJPK-Kemenkeu diolah BPS" | Table 4.4.1, decentralisation 2024: Kab. Simeulue 9.70%; Kota Banda Aceh 24.07% | [V] |
| BPS SIMDASI 2.4.3 | Regency government revenue, spending and financing totals | Regency | 2022–2024 | API JSON | BPS terms | Kutai Kartanegara 2024 revenue: Rp 12,702,146,936 thousand | [V] |
| BPS SIMDASI 2.4.4 | Village governments' revenue and spending, summed by regency | Regency | 2020–2024 | API JSON | BPS terms | Sumba Timur 2024: revenue Rp 210.4 bn | [V] |
| Kemendagri Keuda "Realisasi APBD" / e-database (PELITA) | Budget posture, realisation, BPK opinions | Regional | to about 2021 | Pages load but show menus only | — | — | [unverified] |
| Satu Data Indonesia (data.go.id) | Possible mirror | — | — | Now a Next.js site; the old CKAN API path returns 404. No DJPK mirror found | — | — | [unverified] |

## 6. Grid and market

| Source | What it holds | Level | Years | Format | Licence | Sample value seen | Status |
|---|---|---|---|---|---|---|---|
| **Statistik PLN 2024** (pln.co.id, June 2025) | Customers (T4), energy sold by customer group (T6), waiting list (T15), **SAIDI/SAIFI (T16)**, isolated-system power balance (T1) | PLN unit (UID/UIW). Some units span provinces; several tables split by province | 2024, plus 2015–2024 series | PDF, 106 pp. (reused from the 8 Oct download). The 2025 edition (76 MB) exists; pln.co.id timed out on 9 Oct | No licence found | SAIDI 2024: UID Lampung 27.75 h per customer (SAIFI 6.33); Indonesia 5.34 (3.23). Energy sold: Riau 8,815.68 GWh | [V] |
| **RUPTL 2025–2034** (Gatrik) | Annexes A–C per province: plant additions by type and year (RE Base and ARED scenarios), demand, transmission, per-system power balance; Java–Bali regional reserve margins | Province, system | 2025–2034 | PDF, 1,253 pp.; tables need extraction | Government plan approved by ministerial decree; art. 43(b) | Table A1.9 (Aceh, RE Base): 3,567.7 MW added 2025–2034, incl. 2,544 MW hydro. Table 5.90, reserve margin 2024: Jawa Tengah 113.34%, Bali 2.88%, Java–Bali 42.32% | [V] |
| Rooftop solar (PLTS Atap) by province | — | — | — | Not published. National only: 538 MWp and 10,882 customers to July 2025 [S]. Quota decree 279.K/TL.03/DJL.2/2024 sets quotas for 11 clusters (901 MW in 2024, 1,593 MW in 2028) [S]; its PDF was not found | — | — | not found |
| One Map `gis5/…/PLTS_Rooftop` | 791 **government-funded** rooftop PV units with regency and village | Point | 2019 onward | ArcGIS REST | Copyright field names the EBTKE planning unit | 10 kWp at Ponpes Sunan Drajat, Lamongan (2019) | [V] |
| **HEESI 2025**, Table 6.4.6 | Public EV chargers (SPKLU) and battery-swap stations (SPBKLU) | Province (38) | 2025 | PDF | "Copy Right © 2026 The Ministry of Energy and Mineral Resources" | DKI Jakarta 1,438 chargers; Papua 23; total 4,778 chargers and 1,936 swap stations | [V] |
| BPS var 869 / 864 / 859 | Installed capacity, generation, and electricity distributed by province | Province | 2014–2024 | API JSON | BPS terms | 2024 capacity: NTT 627.85 MW; Indonesia 75,936 MW | [V] |

## 7. Satellite-derived and other spatial layers (brief)

Readiness inputs only. Outcome layers (TZ-SAM, Global Renewables Watch, night lights, NO2) are in `docs/energy-transition/research/satellite-data.md`.

| Source | Use for readiness | Level | Licence (quoted) | Check | Status |
|---|---|---|---|---|---|
| Google Open Buildings v3 (inference May 2023) | Roof area, for rooftop-PV room per regency | Building polygons | "shared under the Creative Commons Attribution (CC BY-4.0) license and the Open Data Commons Open Database License (ODbL) v1.0 license" | GCS listing `open-buildings-data/v3/` returns the polygon and point folders; Indonesia is covered | [V] |
| Global rooftop-area projections (Zenodo 11085013, V2, 29 Apr 2024; Joshi et al.) | Rooftop area and rooftop-PV capacity factor on a 1/8° grid, 2020–2050 | Grid | `cc-by-4.0` | Zenodo API; zip is 353.9 MB, not downloaded | [V] |
| GHSL R2023A (JRC): built-up surface, settlement model | Urban and rural settlement, population exposure | 100 m and 1 km rasters | "Reuse of this data is authorised with proper acknowledgment of the source." | JRC FTP directory lists the files | [V] |
| HREA (University of Michigan) electricity access | Settlement-level electrification | Raster | — | Site returns a "Security Challenge" (403) | [blocked] |

---

## Recommended indicators

Fifteen candidates, chosen to cover all seven dimensions with sources that reach every province. The level shown is the finest with complete coverage. Each is a readiness input, not a transition outcome. Mining share of GRDP (var 2776/2836) and poverty (var 621) are better kept as context than scored, because their direction is ambiguous.

| # | Indicator | Source | Level | Years | Licence | Why it is a fair measure | Weakness |
|---|---|---|---|---|---|---|---|
| 1 | Solar resource: mean PVOUT (kWh/kWp) over buildable land | Global Solar Atlas raster | Province, regency (computed) | Long-term average | CC BY 4.0 | Physical, one method everywhere, independent of politics | Small spread across Indonesia. Needs a land mask and raster work, deferred for now |
| 2 | Wind resource: share of land with mean speed ≥6 m/s at 100 m | Global Wind Atlas v4 | Province, regency (computed) | Model climatology | CC BY 4.0 | Same method everywhere; separates the few windy places (NTT, south Sulawesi, Maluku) | Model error in complex terrain. Speed is not a buildable site |
| 3 | Hydro and geothermal potential per person | RUEN annex (province MW); One Map hydro-site counts by class (regency) | Province; regency for site counts | 2017; undated | Public domain; One Map no licence | The only official province tables; dispatchable renewables matter for the grid | Old, OCR errors, 34 provinces, undocumented method. Potential is not bankable |
| 4 | Regional energy plan in force (years since adoption) and its renewable target | JDIH BPK RUED Perdas; ESDM 2024 count | Province | 2018–2024 | No copyright | Shows formal commitment and a planning base | 33 of 38 provinces have one, so low spread. Targets use different definitions. Paper is not action |
| 5 | Clean audit record: count of WTP opinions 2020–2024 | BPK IHPS I 2025, annex C.1.1 | Province, regency | 2020–2024 | Government report | Independent, annual, complete, comparable | Ceiling effect: about 90% get WTP. Measures accounting, not delivery |
| 6 | Fiscal room: fiscal-capacity ratio | PMK 97/2025 (and earlier maps) | Province, regency | 2023–2026 maps | No copyright | Official, complete, yearly; the ministry's own measure of what a region can spend | High in Papua because of transfers per person; it is room, not self-reliance |
| 7 | Own-source revenue share (PAD ÷ revenue) | BPS finance books (DJPK data), or DJPK export | Regency, province | 2024 (yearly) | BPS terms | Shows capacity to raise and steer local money | PDF parsing (or DJPK access). Inflated by resource and urban tax bases |
| 8 | Households with electricity, PLN or other (%) | BPS var 2832; ESDM ratio for provinces | Regency | 2020–2025 | BPS terms | Basic access; separates eastern regencies sharply (Nduga 76.5%) | Near 100% in most places. "Non-PLN" includes diesel |
| 9 | Households cooking with LPG or electricity (%) | BPS var 150 (SIMDASI 4.3.5 for regencies) | Province | 2012–2025 | BPS terms | Fuel switching already done is a step toward electric cooking | LPG is a subsidised fossil fuel. Regency tables are patchy |
| 10 | People using the internet (%) | BPS var 406 | Province | 2015–2024 | BPS terms | Digital access underpins smart meters, apps and prepaid PV; huge spread (6.8% to 87.8%) | Province only. Access is not skill |
| 11 | Mean years of schooling | BPS var 415 | Regency | 2016–2025 | BPS terms | Complete, yearly; skills for installing and maintaining new systems | Correlates with income. Not energy-specific skills |
| 12 | Higher-education enrolment (gross) | BPS var 1443 (or SIMDASI 3.2.4 tertiary share) | Province | 2016–2025 | BPS terms | Pipeline of engineers and planners | Students move between provinces. SMK is not separable |
| 13 | Adjusted per-capita expenditure | BPS var 416 | Regency | 2016–2025 | BPS terms | Ability of households to pay for PV, efficient appliances, EVs | PPP-adjusted HDI input. Overlaps with schooling and HDI |
| 14 | Grid reliability: SAIDI (hours per customer) | Statistik PLN 2024, Table 16 | PLN unit, mapped to provinces | Yearly | No licence found | A weak grid hampers new loads and distributed PV | Units span several provinces. Distribution reliability is not hosting capacity |
| 15 | Planned renewable additions 2025–2034 per person, and public EV chargers per 100,000 people | RUPTL annexes A–C (RE Base); HEESI 2025 Table 6.4.6 | Province | 2025–2034; 2025 | Government documents | Shows where the system operator and the market are already building | Plans are not delivery. PDF extraction. Chargers concentrate in Java |

## Main gaps

- Rooftop solar customers or capacity by province or regency.
- Full innovation-index, performance-evaluation, MCP and SPI tables.
- Green or energy-sector jobs below province level.
- SMK graduates by region in the dynamic tables.
- Regency cooking-fuel series after 2023 outside a few provinces.
- Machine-readable RUPTL and PLN tables.
- A licence for any ESDM, PLN or DJPK dataset.
