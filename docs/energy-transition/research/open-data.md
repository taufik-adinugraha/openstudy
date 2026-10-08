# Open, non-satellite data on Indonesia's energy transition: source map, checked 8 October 2026

*Research report, 8 October 2026, from one of three research tracks for the planned energy transition
study (existing studies, satellite data, open data). Written by a research agent and not yet
reviewed. Saved verbatim when the work was paused. The pages and files the agent downloaded are kept
locally in `sources/dl/` (not in git).*

**How to read the status marks**
- **[V]**: the agent opened the page, file or API and checked it.
- **[S]**: seen only in search-engine text, because the site blocks automated access.
- **[NV]**: not verified.

Dates are the ones shown on each source.

The web-search budget (shared across agents) ran out partway through. After that the agent worked only by opening official pages, files and APIs directly.

## Key findings

1. **A provincial index can be built entirely from free data. A regency index is only partly possible.**
   - Strong at regency level: fiscal dependence (DJPK revenue-sharing, downloadable as CSV), facility locations (GEM trackers, ESDM One Map layers, MinerbaOne permits) and BPS published tables.
   - Weak at regency level: energy use, fuel and vehicles, and jobs.
2. **BPS: free reuse with credit, but the website blocks scripts.**
   - www.bps.go.id and every regional subdomain sit behind a Cloudflare "Just a moment" challenge [V].
   - The web API works with a free key [V]. curl's default User-Agent is blocked by BPS's firewall; a browser-like User-Agent gets through.
   - The website terms allow commercial and non-commercial reuse with citation [S]. The API terms allow free, non-commercial use and require a notice on the page [V].
3. **Nothing official and open has replaced MODI for coal production by province or company.**
   - MODI closure notice: circular of 29 August 2025 [V].
   - MinerbaOne was launched on 15 October 2025 [V, Antara].
   - Its public API lists 7,569 companies with their permits [V].
   - Its "public dashboard" API currently returns test placeholders: "Produksi … Batubara 550.000 Ton", with the description "test" [V].
   - The Ditjen Minerba website shows "Sistem sedang dalam perbaikan" (under maintenance) [V].
4. **No machine-readable "Satu Data ESDM" portal exists today.**
   - satudata.esdm.go.id, data.esdm.go.id and onemap.esdm.go.id do not resolve on public DNS (Google or Cloudflare) [V].
   - ESDM's provincial detail sits in two PDFs (Statistik Ketenagalistrikan 2024 and HEESI 2025) and in the queryable ESDM One Map geoportal.
5. **Ember has no monthly series for Indonesia.** The July 2026 monthly file has 0 rows for Indonesia; the yearly file covers 2000–2024 [V].
6. **Open licences come almost only from international sources.**
   - CC BY 4.0: GEM, Climate TRACE, Ember, OWID's own data, WRI GPPD, the Global Solar and Wind Atlases, energydata.info.
   - Indonesian government sites show copyright notices but no licence.
   - Copyright Law UU 28/2014 art. 43(b) [V text]: publishing, distributing or reproducing "segala sesuatu yang dilaksanakan oleh atau atas nama pemerintah" (anything done by or on behalf of the government) is not infringement, "kecuali dinyatakan dilindungi" (unless declared protected).
   - ESDM's "Copy Right ©" and DJPK's "Hak Cipta" footers could be read as such a declaration. Get a legal view, or ask permission, before bulk republication. This is not legal advice.

---

## 1. BPS (Statistics Indonesia)

**Web API (webapi.bps.go.id)** [V]
- Covers: dynamic tables (variables and periods), static tables, census data, foreign trade and publications.
- Geography: national, province and regency domains. The developer page, footer-dated 2020, says 549 domains: 1 national, 34 provincial, 514 regency. Check how the four new Papua provinces are handled.
- Access: JSON, free registration, 2–3 keys per user.
- Terms (December 2022):
  - "BPS berkomitmen pada akses gratis dan terbuka ke API BPS untuk tujuan non-komersial" (BPS commits to free, open API access for non-commercial purposes).
  - Every view must display "Layanan ini menggunakan API Badan Pusat Statistik (BPS)" (this service uses the BPS API).
  - No selling, sublicensing or earning revenue from the API without a cooperation agreement.
  - Use of the content follows the website terms.

**Website terms** [S]
- Free, worldwide, non-exclusive.
- Allows commercial and non-commercial use, copying, distribution and modification.
- Citation must give the title, date accessed, author and a direct link.

**Free tables and publications**

| Item | What was found | Status |
|---|---|---|
| Electricity distributed by province | Table "Listrik yang Didistribusikan Menurut Provinsi (GWh)". Its URL code decodes to variable 859. Years not checked. | [S] |
| Statistik Listrik 2020–2024 | Released 31 Dec 2025. Annual survey of electricity companies: capacity, production, energy distributed. | [S] |
| Electrification ratio | BPS "Rasio Elektrifikasi" and "Konsumsi Listrik per Kapita" listed on data.go.id as open CSV. The primary source is ESDM. | [V] listing |
| Lighting source and cooking fuel (Susenas aggregates) | Province tables on bps.go.id. Regency tables on provincial BPS sites, e.g. Jawa Tengah lighting by regency (2018–2023 editions) and Jawa Timur cooking fuel by regency (2022). Years and latest release not checked. | [S] |
| Podes 2024 (village census) | Enumerated May 2024; 84,276 village-level units. Publication "Statistik Potensi Desa Indonesia 2024" (10 Dec 2024), plus regency editions. Records families using PLN, non-PLN or no electricity. | [S] |
| Mining share of GDP | "PDRB Provinsi-Provinsi … menurut Lapangan Usaha 2021–2025", released 13 Apr 2026, base year 2010. Each regency office publishes its own GDP-by-industry book (e.g. Berau). Whether the coal sub-category shows at regency level: [NV]. | [S] |
| Mining employment (Sakernas) | Province by main industry. Sakernas went quarterly again from November 2025; the Nov 2025 results came out 5 Feb 2026. Regency-level industry detail: [NV]. | [S] |
| Energy Balances of Indonesia 2020–2024 | Released 31 Dec 2025. | [S] |
| Statistik Pertambangan Non Migas 2020–2024 | Released 31 Dec 2025. Labour, pay, production volume and value, sales. Geographic detail [NV]. | [S] |

**Paid microdata through Silastik (Susenas, Sakernas, Podes and others)** [V]
- Tariff (PP 7/2015), per 1,000 bytes:
  - Rp100 up to 50 MB
  - Rp50 for 50–100 MB
  - Rp25 for 100–500 MB
  - Rp15 for 500–1,000 MB
  - Rp5 above 1,000 MB
- Buyers must submit an abstract and sign a data use agreement (SPPD). Under it:
  - the buyer is the end user and makes no copies for others;
  - use is limited to research and analysis;
  - no profit-seeking use;
  - BPS must be cited and results handed to BPS;
  - the data stay confidential BPS property.
- Zero tariff (Peraturan BPS 2/2019) applies only to:
  - government bodies and state institutions;
  - domestic education institutions (500 MB of microdata a year);
  - foreign missions and international organisations;
  - and only for non-commercial use.
- Consequence: microdata can never be republished. Only your own aggregates can, with BPS cited.

*(Note added when saving: the existing-studies report cites PP 13/2024, in force since 14 Mar 2024, as having replaced PP 7/2015, with a different tariff. The two reports disagree on which tariff applies; check before relying on either.)*

## 2. ESDM (Ministry of Energy and Mineral Resources)

**HEESI 2025** [V] — Pusdatin ESDM
- Posted 12 Aug 2026; PDF, 172 pages; no Excel file on the page. Editions back to 2010.
- National: energy balance; supply and consumption; coal production, exports and imports; fuel sales by type; LPG supply and demand; biodiesel; greenhouse-gas emissions.
- Provincial tables (2025):
  - coal resources and reserves (December 2025);
  - refinery capacity;
  - public EV chargers (SPKLU, 4,778) and battery-swap stations (SPBKLU, 1,936);
  - renewable capacity by technology (hydro, mini, micro, geothermal, solar, wind, biogas, biomass);
  - geothermal plants with owner;
  - biofuel production capacity.
- Licence: site footer "Copy Right © 2026 The Ministry of Energy and Mineral Resources"; no licence.

**Statistik Ketenagalistrikan 2024** [V] — Ditjen Gatrik
- Uploaded 15 Sep 2025; PDF, 80 pages. No 2025 edition yet. Editions back to 2006.
- Province tables:
  - electrification ratio (Table 7; 99.83% nationally);
  - village electrification (Table 9);
  - installed and capable capacity by plant type, split national / PLN / non-PLN (Tables 22–29; the non-PLN table has an owner column whose text extraction was garbled);
  - PLN production by type (Table 35);
  - PLN sales by customer group (Table 37);
  - customers (Table 42).
- Caveat: some provinces share one row because PLN units span them (Riau/Kepulauan Riau; Jambi/Bengkulu/Sumatera Selatan; Jawa Tengah/DIY).
- National: 100,649 MW installed (PLN 47,409; non-PLN 53,240); 73,814 kms of transmission.
- Download list: gatrik.esdm.go.id API `/gatrik/gatrik-api/api/kategori-download-index`.

**ESDM One Map geoportal (geoportal.esdm.go.id)** [V]
- Public ArcGIS REST services, queryable, maximum 2,000 records per request.
- Electricity server (gis5):

| Layer | Features | Data date |
|---|---|---|
| Power plants (name, MW, type, fuel, year, ownership) | 3,588 | Dec 2021 |
| Grid lines (voltage, length, status) | 1,595 | Dec 2021 |
| Substations | not counted | Dec 2020 |
| Geothermal working areas (WKP: name, area, regency, province, status, stage) | 63 | not stated |
| Geothermal survey and exploration assignment areas | not counted | not stated |
| SPKLU (operator, scheme, province, regency, coordinates, transactions) | 2,462 | latest record 25 Apr 2025 |
| Electrification ratio by province ("RE TW II 2026") | 38 | Q2 2026 |
| Government rooftop PV | 791 | not stated |

  The same server also has layers for small hydro, PV under 10 MW, off-grid plants, users above 6,000 TOE, and potential maps for wind, hydro, floating PV and waste.
- Mining server (gis1): mining permit areas (WIUP) overlaid on forest areas, March 2026. 10,474 features with province, regency, company, permit number, dates, stage and commodity.
- Oil and gas server (gis3):
  - "BBM Satu Harga" one-price fuel outlets: 452
  - LPG bulk filling stations (SPBE): 576
  - household gas network by city/regency: 119
  - oil and gas working areas: 226
  - terminals and refineries
- No licence text. Sharing is governed by Kepmen 700.K/03/SJN/2020, which the agent did not read.

**EBTKE (renewables directorate)** [V]
- No standalone statistics book in its e-library (ebtke.esdm.go.id/api/api/kategori-elibrary).
- Laporan Kinerja 2025 (27 Feb 2026, 250 pages) gives national potential: wind 154.6 GW (60.4 onshore, 94.2 offshore) and hydro 75 GW, plus surveys of measured potential in three provinces.
- It points to a potential map at onemap.esdm.go.id, which does not resolve.
- Renewable capacity by province is best taken from HEESI and Statistik Ketenagalistrikan.

**Minerba (coal and minerals)** [V]
- The MODI page says MODI closed by a circular dated 29 August 2025 and moved to MinerbaOne.
- MinerbaOne's public API (`/api/common/v2/publik/badan-usaha`) gives the company registry and permits: commodity, stage (exploration or production), hectares, validity dates and regency.
- It also returns directors' names, e-mails and phone numbers. Do not republish that personal data.
- No production data is public.
- Open proxies:
  - GEM Global Coal Mine Tracker (below);
  - HEESI (national production, reserves by province);
  - the EITI Indonesia portal (portaldataekstraktif.esdm.go.id): "Data dan informasi … diperbolehkan untuk digunakan, dengan mencantumkan sumber dan tautan" (use allowed with source and link). Its production page was updated 24 Dec 2024; the pivot export returned zero rows in the agent's test. eiti.org shows Indonesia's latest data year as 2021.

**Ditjen Migas (oil and gas directorate) website**: returned HTTP 500 on 8 Oct 2026 [V].

## 3. PLN (state electricity company)

**Statistik PLN** [V]
- Listed at pln.co.id (Investor Relations, Statistical Reports) for 2014–2025.
- 2024 edition: June 2025, 106 pages, bilingual.
  - Tables by PLN regional unit (UID/UIW). Some units span several provinces.
  - Time series 2015–2024 and a captive-power table.
  - National capacity including IPPs and leased plants: 75,936 MW.
  - Transmission: 72,656 kmc.
- 2025 edition: a 76 MB PDF. The server kept cutting the download, so its contents are [NV]. *(Note added when saving: the copy kept in `sources/dl/pln/stat2025.pdf` is about 12 MB, so it is probably incomplete.)*
- The old web.pln.co.id links are dead (no DNS).

**RUPTL 2025–2034** [V]
- PDF of 1,253 pages on Gatrik, uploaded 3 June 2025.
- Approved by Kepmen 188.K/TL.03/MEM.L/2025 [S].
- Plans 69.5 GW of additions: 42.6 GW renewable, 10.3 GW storage, 16.6 GW fossil [S; renewable and storage figures also in the EBTKE report, V].
- Two scenarios: RE Base and ARED.
- Annexes A–C have one chapter per province:
  - actual sales and customers, and existing plants;
  - demand projections;
  - project-by-project plant additions (type, MW, commercial operation year);
  - transmission (kms) and substations (MVA).
- Annex E covers supply to economic zones, industrial estates and smelters.
- Tables are in the PDF only, not machine-readable.

**SPKLU (EV charging)**
- HEESI table by province for 2025 [V].
- Geoportal points layer [V].
- Statistik Ketenagalistrikan counts SPKLU business areas [V].
- No open list from PLN itself [NV].

## 4. Fiscal

**DJPK TKDD portal (djpk.kemenkeu.go.id/portal/data/tkdd)** [V, via WebFetch]
- Allocations and realised transfers for every province, regency and city, 2011–2027.
- Includes revenue sharing from natural resources (DBH SDA): oil, gas, mineral and coal royalties and fixed fees, geothermal, forestry and fisheries. Also DAU, DAK, special autonomy and village funds.
- CSV export.
- Notice: "Hak Cipta Direktorat Jenderal Perimbangan Keuangan"; no licence.
- The APBD portal (regional budgets and realisation, 2011–2027, CSV) supplies the denominator for a fossil-revenue dependence ratio.
- curl from this machine timed out in the TLS handshake. WebFetch worked, so test scripted access before relying on it.

## 5. Trackers and international sources

| Source | Content and Indonesian coverage | Latest | Licence | Status |
|---|---|---|---|---|
| GEM Global Coal Plant Tracker | Units of 30 MW or more, captive plants included; capacity, status, owner, technology, CO2, location. Indonesia: 60,610 MW operating, 5,270 MW under construction, 13,080 MW pre-construction. | Jul 2026 (twice a year) | CC BY 4.0 [V]; free download behind a form [S] | [V] |
| GEM Global Coal Mine Tracker | Mines of 1 Mtpa or more; ownership, status, coal type, workforce, location. Indonesia: 911 Mtpa by province (East Kalimantan 383, South Kalimantan 198, Central Kalimantan 144, South Sumatra 100). Workforce at operating mines: 172,625. | Aug 2026 | CC BY 4.0 | [V] |
| Other GEM trackers | Solar (1 MW or more), Feb 2026. Wind (10 MW or more), Feb 2026. Geothermal, Mar 2026. Hydro, Mar 2026. Bioenergy, Sep 2026. Oil and gas plants, Aug 2026. Integrated power, Sep 2026. Iron and steel, Mar 2026. Gas infrastructure, Nov 2025. Ownership, Sep 2026. | as listed | CC BY 4.0 | [V] |
| Climate TRACE | Asset-level emissions estimates plus subnational totals. Free API returns Indonesian assets with capacity, activity, owners and confidence. Modelled estimates, not measurements. | v5.11.0, 24 Sep 2026; monthly data to Jul 2026 | CC BY 4.0; external inputs carry their own terms | [V] |
| Ember | Yearly data for Indonesia 2000–2024: generation, capacity, emissions, demand. No monthly data. Bulk CSVs public; API needs a key. | yearly file Jun 2026 | CC BY 4.0 | [V] |
| IRENA | RE Statistics 2026: Indonesia renewable capacity to 2025 (15,180 MW) and generation to 2024. | Jul 2026 | Free to use with attribution and a "© IRENA year" notice; third-party material excepted | [V] |
| IEA | World Energy Balances Highlights is a free extract under "Terms of Use for Non-CC Material". The full balances are paid. iea.org blocked the agent's requests. | — | Not an open licence | [S] |
| Our World in Data | National energy dataset. | 10 Sep 2026 | CC BY 4.0 for OWID's own work; third-party data keep their original terms | [V] |
| energydata.info | Only 15 datasets tagged Indonesia (small-hydro GIS, wind maps); global grid layers. | — | CC BY 4.0 | [V] |
| Global Solar Atlas / Global Wind Atlas 3.0 | Resource rasters, model and satellite derived. | — | CC BY 4.0 (World Bank catalogue) | [V] |
| OpenStreetMap (OpenInfraMap stats) | 629 plants, 74,533 MW; 39,382 km of lines. | 8 Oct 2026 | ODbL (share-alike) | [V] |
| WRI Global Power Plant Database | v1.3.0. The repository says it is not maintained, with no updates since early 2022. | 2021 | CC BY 4.0 | [V] |

**How complete OSM is (compare with care)**
- Lines: OSM measures route km (132–219 kV: 26,264 km; 330–549 kV: 4,816 km). PLN reports circuit km (150 kV: 54,043; 500 kV: 7,718), and double-circuit lines count twice. So high-voltage coverage looks substantial, but the totals cannot quantify it.
- Medium voltage is almost unmapped: 442 km in OSM against 450,208 kmc.
- Small plants are mostly missing: 629 plants in OSM against 3,588 points in ESDM's 2021 layer.

## 6. Transport and fuel

- **Gaikindo (car industry association)** [V]: national car wholesales, retail and EV wholesales, January–August 2026. Published as images. "© Gaikindo"; no regional split.
- **AISI (motorcycle industry association)** [V]: national monthly motorcycle distribution and exports to September 2026, back to 1998 (from Kemenperin data). No EV split, no provinces. © AISI.
- **Korlantas ERI (police vehicle registry)** [V]: registered vehicle stock by police region (roughly province) and type; 179.2 million in total; updated 7 Oct 2026. No fuel-type split; no licence.
- **BPH Migas (downstream regulator)** [V]: its 2024 list of public information names quota decrees for subsidised fuel (JBT and JBKP) per regency, plus quota and realisation by company. No files are posted, so these would need a request to its information office (PPID).
- **Pertamina**: [NV].
- **LPG**: HEESI national supply and demand [V]; geoportal LPG filling stations and household gas network [V]; BPS cooking-fuel tables [S]. No data found on the conversion programme or 3-kg LPG by regency.
- **Biodiesel**: HEESI national production, exports and domestic use, plus capacity by province [V]. APROBI "Realisasi Implementasi Biodiesel 2025" infographic, © APROBI [V]. Per-company allocation decrees: [NV].

## 7. Jobs and just transition

- **Province level**: BPS Sakernas mining employment [S]; GEM workforce per mine [V]; the EITI portal lists a "WorkForceMinerba" dataset, but it returned no rows in the agent's test [V].
- **Coal dependence by regency**: no official list was found. It can be built from:
  - DBH minerba as a share of regency revenue (DJPK) [V];
  - production-stage coal permits and permit area by regency (MinerbaOne API, geoportal permit layer) [V];
  - GEM mine locations, output and workforce [V];
  - regency GDP mining share (BPS) [S].

---

## Ranked table: most useful open sources for a provincial or regency index

| # | Source | Geographic unit | Latest | Access | Licence / republish |
|---|---|---|---|---|---|
| 1 | BPS API and published tables (GDP by industry, Sakernas, Susenas, Podes) | National, province, regency | 2025–26 releases | API (key), web tables, PDF | Free; reuse with citation [S]; API non-commercial with notice |
| 2 | DJPK TKDD and APBD portals | Province, regency | 2011–2027 | CSV | Copyright notice, no licence |
| 3 | Statistik Ketenagalistrikan 2024 | Province (some merged rows) | Sep 2025 | PDF | Copyright, no licence |
| 4 | HEESI 2025 | National, province | Aug 2026 | PDF | Copyright, no licence |
| 5 | GEM trackers (coal plants, coal mines, solar, wind, geothermal, bioenergy, oil and gas, integrated power) | Facility, with coordinates | Jul–Sep 2026 | XLSX via form | CC BY 4.0 |
| 6 | ESDM One Map geoportal | Facility, regency, province | 2020–2026 by layer | ArcGIS REST | No licence stated |
| 7 | RUPTL 2025–2034 | Province, project | Jun 2025 | PDF | Government document |
| 8 | MinerbaOne public API | Company, permit, regency | live | JSON | No licence; contains personal data |
| 9 | Climate TRACE | Asset, subnational | Sep 2026 | API, CSV | CC BY 4.0 |
| 10 | Statistik PLN 2024/2025 | PLN unit | 2025–26 | PDF | No licence found |
| 11 | Korlantas ERI | Province (police region) | daily | Web table | No licence |
| 12 | OSM / OpenInfraMap | Line and plant geometry | daily | OSM extracts | ODbL |
| 13 | EITI Indonesia portal and EITI summary data | Company, region | data to 2021 | Web, Excel | Use with source and link |
| 14 | Provincial CKAN portals (e.g. data.kaltimprov.go.id) | Regency | varies | CSV | Mixed: cc-by, cc-nc, "other-open", unspecified |
| 15 | Global Solar / Wind Atlas | Raster, for regency averages | 2024 metadata | GeoTIFF | CC BY 4.0 |
| 16 | Ember yearly | National | 2024 data | CSV, API | CC BY 4.0 |
| 17 | IRENA | National | 2025 capacity | PDF, IRENASTAT | Attribution, © IRENA |
| 18 | OWID energy | National | Sep 2026 | CSV | CC BY 4.0 for OWID's own work |

## Gaps

**Exists, but only as paid microdata (and cannot be republished)**
- Household energy use, spending, lighting and cooking beyond the published cuts (Susenas).
- Worker-level coal and mining jobs and wages by regency (Sakernas).
- Village-level electrification (Podes).
- IEA detailed balances.

**Not openly available, or not found**
- Official coal production by province or company after MODI (MinerbaOne's public dashboard holds placeholders).
- Electricity sales by regency: PLN's sub-provincial units do not publish them nationally; only scattered figures exist.
- EV registrations by province and by powertrain.
- Fuel and subsidised-fuel sales by regency (BPH Migas files not posted).
- 3-kg LPG distribution by regency.
- An official list of captive plants.
- Current official grid GIS (the geoportal grid layers are from 2020–21).
- Official renewable potential by regency (the EBTKE map host is offline).
- A working Satu Data ESDM portal.
- Ember monthly data for Indonesia.
- An official list of coal-dependent regencies.

**Not verified**
- BPS table years and latest releases.
- Contents of Statistik PLN 2025.
- The GEM download form.
- The exact IEA terms.
- Pertamina regional data.
- Electricity subsidy by province.
- Regency-level Sakernas industry detail and the coal sub-category in regency GDP tables.
