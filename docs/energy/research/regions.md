# Question 9: the best clean source for each region. Data and method inventory

Research note, 5 November 2026. Case: "Sun, wind, rivers, volcanoes. Why does Indonesia still run on coal?" Owner's decision: regency level (514 regencies) for resources, province level for demand. Nothing was computed for this note and no raster was downloaded.

**How to read this.** IDs in square brackets, such as [S1], point to the evidence register at the end. Each entry gives the URL, the date read, the saved copy and the exact quote. A script checked every quote word for word against its copy. File sizes come from `_file-sizes-2026-11-05.tsv` (one-byte range requests, no download) or from the listing named in the row. Copies are in `cases/energy/data/research-2026-11/regions/`. "Not read" means I did not open that item.

## 1. Summary

1. Every resource can get a regency figure from open data, but the figures are not equally solid. Solar and wind come from global model rasters that cover every regency. Hydro, geothermal and palm residues come from lists of places. Ocean is a list of 17 straits plus a wave model.
2. The most useful find is on the energy ministry's own map server. It holds official potential layers with a regency name on each record: solar (1,211,243 cells), wind (309,458 cells), hydro (53,111 points). A separate Badan Geologi layer holds 369 geothermal points. None of them states a licence, and the hydro points carry a size class but no MW.
3. Solar has a trap. The Global Solar Atlas file for Indonesia is dated October 2019, while the world file was refreshed in May 2026. Use the world file.
4. Most layers are safe to republish as derived figures: Global Solar Atlas, Global Wind Atlas, WorldCover, HydroATLAS, gridfinder, PEATGRIDS, GEM, WorldPop. The palm mill list on Harvard Dataverse is CC0.
5. Three licences need a decision. WDPA bars sub-licensing and downloads, even of derived work. The Forestry Ministry gives the public map images only and wants a report on use within 6 months. OpenStreetMap is share-alike. One more to avoid: Global Forest Watch's palm concession layer excludes Indonesia from its licence.
6. Demand exists by province or PLN unit, not by regency. Statistik PLN 2024 gives energy sold, fuel used and fuel price by PLN unit. Statistik Ketenagalistrikan 2024 gives PLN generation by plant type for 38 provinces. Together they say what each province burns today.
7. Our own earlier check G-T6 failed night lights as a stand-in for electricity use: levels followed well, growth did not. The default should stay with the owner's choice, province-level demand.
8. Generation cost per system (BPP) is old. The last full table I could read covers 2017. The 2020 decree is online only as an abstract, and I found none for later years.
9. The 2024 cost report from the Indonesian-Danish energy partnership puts large hydro at 60 and ground-mounted solar at 62 US dollars per MWh, with wind at 92 and geothermal at 87. A "cheapest kWh" map may therefore be mostly one colour. That is why the method below gives two answers per regency.
10. I recommend a filter and a cost ranking with no weighted score. Section 5 gives the method and four checks to fix in advance.
11. The job needs about 13 GB of downloads and about one working day on the current research VM, working tile by tile.

## 2. Datasets by resource

### Solar

| Dataset, provider | URL | Resolution, years | Format, size | Licence | Getting it; account? | What it really measures; regency figure | Evidence |
|---|---|---|---|---|---|---|---|
| Global Solar Atlas PVOUT, world yearly file `World_PVOUT_GISdata_LTAy_AvgDailyTotals_GlobalSolarAtlas-v2_GEOTIFF.zip`. World Bank/ESMAP, Solargis | https://api.globalsolaratlas.info/download/World/World_PVOUT_GISdata_LTAy_AvgDailyTotals_GlobalSolarAtlas-v2_GEOTIFF.zip | 30 arcsec (about 1 km). Long-term average; the app's period for East Asia and Western Oceania is 2007-2025. The page does not say which region holds Indonesia, so read the metadata in the zip | GeoTIFF in zip, 361.7 MB, modified 6 May 2026 | CC BY 4.0, plus a mediation and arbitration clause. Citation text requested | No account. A GET redirects to a signed S3 link (a HEAD gets 404). Terms bar robots: take the one file; do not loop 514 regencies through the point API | Modelled kWh a year per kWp for a generic system. It knows nothing about land. Regency: mean over land left after exclusions | [S1] [S2] [S3] [S4] [S8] |
| Global Solar Atlas, Indonesia pack `Indonesia_GISdata_LTAym_AvgDailyTotals_GlobalSolarAtlas-v2_GEOTIFF.zip` | https://api.globalsolaratlas.info/download/Indonesia | As above | 334.4 MB, dated 22 Oct 2019 | As above | No account | Older than the world file by more than six years. The earlier note's "about 250 m" for PVOUT is wrong: the atlas lists 9 arcsec for irradiation and 30 arcsec for PVOUT | [S5] [S3] |
| One Map, "Potensi Surya di Lahan Permukiman Tanah Terbuka Savana". ESDM | https://geoportal.esdm.go.id/gis5/rest/services/BLK_A/Potensi_Surya_di_Lahan_Permukiman_Tanah_Terbuka_Savana/MapServer/0 | Cells of about 1 km². No date | ArcGIS REST JSON, 1,211,243 polygons, 2,000 a page, server-side statistics | None stated; description and copyright fields are empty | No account | GWp, kWh/kWp, TWh/year, regency (`wadmkk`), province (`wadmpr`). The sample cell holds 0.18 GWp on 1 km², so it is close to full cover. The October note summed 199,418 GWp, about 60 times the headline figure. Cross-check of PVOUT only | [S6] |

### Wind

| Dataset, provider | URL | Resolution, years | Format, size | Licence | Getting it; account? | What it really measures; regency figure | Evidence |
|---|---|---|---|---|---|---|---|
| Global Wind Atlas 4.0, Indonesia GeoTIFFs. DTU, World Bank | https://globalwindatlas.info/api/gis/country/IDN/wind-speed/100 and https://globalwindatlas.info/api/gis/country/IDN/capacity-factor_IEC3 | 250 m. Weather of 2008-2017. Speed at 10 to 200 m; capacity factor at 100 m | GeoTIFF, dated 12 Jun 2025. Speed 304.1 MB, power density 317.7 MB, air density 76.9 MB, capacity factor IEC1, IEC2, IEC3 about 322 MB each | CC BY 4.0 | No account. API redirects to a CDN. The capacity-factor path takes no height; with `/100` the CDN answers 403. Terms bar robots: take the files once | Modelled mean wind and estimated capacity factor for a turbine class; site suitability is left to the user. Regency: mean capacity factor over land left, and share of land above a floor | [W1] [W2] [W3] [W4] [W10] |
| One Map, "Potensi Angin". ESDM | https://geoportal.esdm.go.id/gis5/rest/services/BLK_A/Potensi_Angin/MapServer/0 | Map scale 1:5,000,000. No date | ArcGIS REST, 309,458 polygons | None stated | No account | Wind speed at 50 m and area, with regency and province names. The October note found province names in mixed case (48 groups). Cross-check only | [W5] |
| ERA5 hourly, single levels. ECMWF, Copernicus C3S | https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels ; public copy `gs://gcp-public-data-arco-era5` | 0.25 degrees in the public copy (about 30 km). 1940 to 30 October 2026 in the catalogue | NetCDF or Zarr | CC BY 4.0 | CDS needs a login. The ARCO bucket answered without one (`.zmetadata`, 132,785 bytes, see the sizes file) | Reanalysis, too coarse for siting. Langer et al. use it bias-corrected with the wind atlas. Not needed for the ranking | [W6] [W7] [M3] |

### Hydro, large and small

| Dataset, provider | URL | Resolution, years | Format, size | Licence | Getting it; account? | What it really measures; regency figure | Evidence |
|---|---|---|---|---|---|---|---|
| HydroATLAS, RiverATLAS v1.0. HydroSHEDS (Linke et al. 2019) | https://www.hydrosheds.org/products/hydroatlas ; file https://figshare.com/ndownloader/files/20087321 | River reaches at 15 arc-seconds. Discharge is a 1971-2000 average | Global geodatabase 2.33 GB, shapefile 2.55 GB | CC BY 4.0 | No account. Figshare answered my one-byte script check with 202 and no size, so test it on the VM | Modelled discharge downscaled from a 0.5-degree model. Regency: sum of flow times drop along each reach gives gross theoretical power, not buildable sites. Attribute names are in a 67 MB catalogue, not read | [H1] [H2] |
| One Map, "Potensi Hidro". ESDM EBTKE | https://geoportal.esdm.go.id/gis5/rest/services/BLK_A/Potensi_Hidro/MapServer/0 | Map scale 1:50,000. Year field empty in the sample | ArcGIS REST, 53,111 points | None stated; copyright field names the EBTKE survey centre | No account | Points with province, regency, district and village. Classes: micro A 21,792, B 8,348, C 10,610, D 3,418; mini 7,134; medium 1,410; large 350. Only 49 dam records carry MW (376 MW in all). Class definitions not found. Regency: site counts by class | [H7] [H8], counts in `esdm/Potensi_Hidro-by-class.json` |
| Indonesia Small Hydro GIS Database. ESMAP, World Bank | https://energydata.info/dataset/indonesia-small-hydro-gis-database-2017 ; list https://datacatalogfiles.worldbank.org/ddh-published/0042082/DR0052662/listmostpromisingsites.geojson | Sites. June 2017 (file name) | List GeoJSON 115 KB; full database 836.9 MB | CC BY 4.0 (energydata field) | No account. The list has trailing text, so it needs a lenient parser | 155 promising sites with province, district, MW, flow, head, cost and LCOE. The project validated its mapping in NTT, Maluku, Maluku Utara and Sulawesi. The only open site-level LCOE I found | [H9] [H10] |
| RUEN annex I (Perpres 22/2017). Government | https://www.esdm.go.id/assets/media/content/content-rencana-umum-energi-nasional-ruen-1 | 34 provinces, status 2015 | Scanned PDF with OCR, 31 MB; text in `held-from-potential/` | No copyright on regulations (UU 28/2014 art. 42) | No account | Official province tables. T37 hydro by region (line 4151 of the text), T40 mini and micro hydro by province (line 4341). Method not given in the tables. OCR errors need hand checks | [B12] [D17] |
| RUPTL 2025-2034, annexes A to C. PLN, ESDM | Held in `docs/energy-transition/research/sources/dl/ruptl/` | Province, 2024 base | PDF, 1,253 pages | Government document (UU 28/2014 art. 43(b)) | Held | Each province annex has a "Potensi" paragraph (for example Aceh's hydro) and named planned plants. The paragraphs are uneven: a word search finds solar named in about 15 of 34 | [H12] [D18] |
| GloFAS historical. Copernicus CEMS | https://ewds.climate.copernicus.eu/datasets/cems-glofas-historical | Daily, 1979 to November 2026 | Format and size not read | "CEMS-FLOODS datasets licence" (PDF saved) | **Needs an account** (same login route as CDS, page saved) | Modelled river discharge. Would refine seasons, not needed for the first screen | [H3] |
| Global Pumped Hydro Atlas. ANU RE100 | https://re100.eng.anu.edu.au/global/ | Sites of 2 to 5,000 GWh (Greenfield, Bluefield and others) | Map viewer; 55 KB global summary | No data licence text on the page | Spreadsheets **by request** | Storage, not a source of energy. No site has been studied on the ground. Note on the page only after asking ANU | [H13] [H14] |
| Global potential hydropower locations (Hoes et al. 2017). TU Delft | https://data.4tu.nl/articles/_/12708413/1 | Global | `data.zip`, 3.57 GB | "4TU General Terms of Use" per the API; terms not read | No account | Slope and discharge at every location. Gross theoretical. Method precedent for HydroATLAS use, not a source to republish | [H5] |

### Geothermal

| Dataset, provider | URL | Resolution, years | Format, size | Licence | Getting it; account? | What it really measures; regency figure | Evidence |
|---|---|---|---|---|---|---|---|
| "Potensi Sumber Daya dan Cadangan Panas Bumi". Badan Geologi, PSDMBP, on One Map | https://geoportal.esdm.go.id/gis4/rest/services/BGD_TU/Potensi_Sumber_Daya_dan_Cadangan_Panas_Bumi/MapServer/0 | Points. Map status December 2020, published 29 Nov 2021 | ArcGIS REST, 369 points | None stated; copyright field names PSDMBP | No account | Name, temperature class, MW by class (field codes `spekpb`, `hippb`, `mgkinpb`, `tdugapb`, `tbuktipb`, `tpaspb`; my reading: speculative, hypothetical, possible, probable, proven, installed), survey stage. Stages: 77 early, 82 preliminary, 169 detailed, 15 ready, 26 installed. No regency field: use point in polygon | [G1] [G2], counts in `esdm/Panas_Bumi-by-status.json` |
| Geothermal working areas (WKP). Dit. Panas Bumi on One Map | https://geoportal.esdm.go.id/gis5/rest/services/Wilayah_Kerja_Panas_Bumi/MapServer/0 | Polygons. No date | 63 polygons | None stated | No account | Name, area, regency, province, status, stage. Licensing area, not resource | [G3] |
| RUPTL Table 3.4 and Table 3.5 | Held (`ruptl.txt`, lines 7656 onward) | By island; Table 3.5 lists named sites by province | PDF | As RUPTL | Held | 23,592 MW in all, by resource and reserve class. Table 3.5 lists sites that need more study | [G5] |
| GEM Global Geothermal Power Tracker. Also hydro, wind, bioenergy trackers | https://globalenergymonitor.org/projects/global-geothermal-power-tracker/ | Units of 1 MW or more, any status | XLSX | CC BY 4.0 | **Form** before download (October note) | Plants with coordinates. For the "plants" check | [G6] [G7] |
| RUEN T35 | As above | 34 provinces | OCR text | As above | Held | Geothermal by province | [D17], `held-from-potential/ruen-lampiran.txt` line 3941 |

### Bioenergy

| Dataset, provider | URL | Resolution, years | Format, size | Licence | Getting it; account? | What it really measures; regency figure | Evidence |
|---|---|---|---|---|---|---|---|
| Characteristics of Indonesian palm oil mills v3.1. Benedict, Carlson, Febrian, Heilmayr | https://doi.org/10.7910/DVN/SMPITC ; file https://dataverse.harvard.edu/api/access/datafile/11720274 | 1,452 mills, to June 2025 | Tab file, 177 KB; codebook saved | CC0 1.0 | No account | Location, owner, capacity in tonnes of fruit per hour (`cap`, missing for some), status. Capacity is not throughput. Regency: point in polygon, then residues per tonne | [B1] [B2], `bio/IDN_PO_Mills_Codebook.txt` |
| Indonesia palm oil mills. Trase (same authors) | https://trase.earth/open-data/datasets/indonesia-palm-oil-mills | Mills, 1922-2025 | CSV, GeoJSON 0.97 MB | CC BY 4.0 for "charts, graphics, maps" and representations; commercial users must ask | No account | Same lineage. Use the CC0 file first | [B3] |
| Universal Mill List v202508. WRI and partners, on Global Forest Watch | https://data-api.globalforestwatch.org/dataset/gfw_universal_mill_list | Mills worldwide | Under 1 MB | CC BY 4.0 | **Needs a free GFW key** (project holds one); already in the forest case's backup | Cross-check of the mill file | [B5] [B6] |
| Palm area: `gfw_planted_forests` (SDPT v2) | Forest case backup | 30 m tiles | About 205 MB | CC BY 4.0, no carve-out. **Not** `gfw_oil_palm`: "CC BY 4.0 (excluding Indonesia)" | Key, or restore from our bucket | Mapped plantation extent, for smallholder fruit that a mill list misses | [B7] [B8] |
| Rice: BPS harvested area by regency; production by regency confirmed only for West and East Java (`cases/rice-security/pipeline/config.py`) | Rice case backup (`cases/rice-security/data`) | Regency, yearly | Parquet | BPS API terms (notice required on the page; see October note) | **BPS key** (project holds one); I did not use it. BPS's website blocks scripts | Measured statistic. Husk is a share of grain. No open regency table of residues found | [B13] |
| Other crops: SPAM 2020 V2r2. IFPRI | https://doi.org/10.7910/DVN/SWPENT | 5 arc-minutes (about 10 km), 2020 | GeoTIFF zip 75.2 MB (production) | CC BY 4.0, plus a set sentence on any adaptation | No account via Dataverse API; mapspam.info answered 403 | Modelled crop maps, for sugar cane, coconut, cassava | [B9] |
| RUEN T42 | As above | 34 provinces | OCR text | As above | Held | Biomass and biogas MW by province | [B12] |
| Palm residue ratio: Harahap et al. 2019, Energies 12, 420 | https://pure.iiasa.ac.at/15715/1/energies-12-00420.pdf | Sumatra | PDF | Not read | Open | About 5 t of solid residue per tonne of crude palm oil. Mill-level power figures still need a stated conversion | [B10] |

One Map also has `Potensi_Sampah_Kota` (975 landfill records with regency codes, 2021), which gives waste as a further bioenergy line.

### Wave and tidal

| Dataset, provider | URL | Resolution, years | Format, size | Licence | Getting it; account? | What it really measures; which coasts | Evidence |
|---|---|---|---|---|---|---|---|
| "Potensi Energi Arus Laut Indonesia". Badan Geologi marine centre, on One Map | https://geoportal.esdm.go.id/gis5/rest/services/BLK_A/Potensi_Energi_Arus_Laut_Indonesia/MapServer/0 | 17 straits. Title says 1:50,000. No date | ArcGIS REST, 17 points | None stated | No account | Power density, top speed, area, and theoretical, technical and practical kW. Practical sums to about 20,016 MW. Largest: Alas, Lombok, Sunda, Pantar. Also Larantuka, Molo, Boleng, Alor, Toyapakeh, Riau, Mansuar, Lembeh, Lirung, Patinti, Lampa, Sugi, Sinaboi | [O1], `esdm/Arus_Laut-all17.json` |
| Orhan 2020, PhD thesis, University of Kiel | https://tethys-engineering.pnnl.gov/publications/strategies-assessment-tidal-current-energy-resources-through-numerical-models | Model of seven straits | Thesis | Not read | Open abstract | Technically extractable above 5,000 MW across Bali, Larantuka, Boling, Alas, Lombok, Sunda, Badung. The ministry's practical sum is about four times this, across more straits | [O2] |
| ERA5 waves through ARCO | `gs://gcp-public-data-arco-era5` | 0.25 degrees, hourly | Each time step is a global chunk, so about 6 GB of transfer per year at 3-hourly (my estimate) | CC BY 4.0 | No account | Wave height and period, from which wave power can be computed. No national wave-power raster found. Optional | [W6] [W9] |
| Wahyudie et al. 2020, Energies 13(10), 2633 | https://repository.adu.ac.ae/items/a31878ff-2e85-4308-a62e-e09d921ec4f7 | 15-year hindcast, one coast | Abstract | Not read | Open abstract | Best spot on the south coast of central Java: 30 kW/m. A single study, no national map | [O3] |
| WAVERYS (`GLOBAL_MULTIYEAR_WAV_001_032`). Copernicus Marine | https://data.marine.copernicus.eu/product/GLOBAL_MULTIYEAR_WAV_001_032/description | 0.2 degrees, 1980 to August 2026 | Not read | Licence page not read | **Needs an account** | Wave reanalysis, finer than ERA5 | [O8] |
| TPXO tide model. Oregon State University | https://www.tpxo.net/tpxo-products-and-registration | Global | Not read | Academic and non-commercial use; commercial by licence | **Registration by request** | Tidal currents, modelled | [O6] |

Ocean is not ready to compete with the other sources. The JRC puts tidal at 200 and wave at 270 euros per MWh, and calls both early-stage [O5]. Perpres 112/2022 sets no ceiling price for ocean energy, only negotiated prices [O9].

### Regency boundaries

| Dataset | Units | Licence | Where | Note | Evidence |
|---|---|---|---|---|---|
| geoBoundaries gbOpen IDN ADM2 (`cases/nightlights-pulse/data/crosswalk/region_crosswalk.csv` maps it to BPS codes) | 519, of which 5 are lakes, reservoirs and a forest area, leaving 514 | CC BY 3.0 IGO. Source: BPS, WFP, OCHA | https://www.geoboundaries.org/api/current/gbOpen/IDN/ADM2/ (159 MB per project config) | Same units as our night-light ledger. Recommended | [X1] [X3] |
| HDX COD-AB Indonesia (`cases/poverty-map/data/boundaries/adm2.parquet`, 55 MB, held) | 522, reduced to 514 BPS codes by `adm2_recode.csv` | CC BY-IGO | https://data.humdata.org/dataset/cod-ab-idn | Alternative. Same BPS lineage | [X2] |
| geoBoundaries ADM1 as used in `presentation/geo.py` | 34 | From OpenStreetMap, ODbL | Held | If the page needs province outlines, dissolve the regency polygons instead, to avoid share-alike | [X4] [N3] |

Generation Table 35 has 38 provinces. RUEN and the 2020 boundaries have 34, so the new Papua provinces need a crosswalk.

### Accounts and licence flags, for the owner

| Item | What is needed or restricted | Evidence |
|---|---|---|
| CDS and EWDS (ERA5 direct, GloFAS) | Free account. ERA5 has a public copy; GloFAS does not, as far as I found | [W7] |
| Copernicus Marine (WAVERYS); TPXO | Account; registration by request, non-commercial | [O8] [O6] |
| GEM trackers | Form before download (`docs/energy-transition/research/open-data.md`). Licence is CC BY 4.0 | [G7] |
| ANU pumped hydro spreadsheets | By request; no data licence on the page | [H13] |
| BPS API; GFW Data API | Keys the project already holds; I used neither. BPS terms require a notice on the page (`open-data.md`) | [B6] |
| WDPA | Non-commercial use is allowed, but no sub-licensing "including within Derivative Works" and data must not be downloadable. Our code is public, so the polygons and any table that recreates them must stay out of the repository | [L2] [L3] |
| Forest estate and peat units (Forestry Ministry) | Public gets web map service, JPEG or PDF; GIS files only for ministries, agencies and universities; analysis may be published with the source named and a report within 6 months | [L4] [L5] |
| One Map `Kawasan Hutan 20251018` | ESDM serves the forest estate as queryable polygons, with no licence stated. Whether that route fits the Forestry Ministry's rule is a question for the owner | [L6] [L4] |
| One Map layers in general | No licence. Government works may be reused "kecuali dinyatakan dilindungi" unless declared protected. Kepmen 700.K/03/SJN/2020 on sharing still not read | [D18] |
| OpenStreetMap | Share-alike. A table of distance to the grid per regency may count as a derived database | [N3] |
| GFW `gfw_oil_palm` | Licence excludes Indonesia | [B7] |
| Global Solar and Wind Atlases | Open data, but their app terms bar robots. Download files once; no scripted loop over the point API | [S2] [W2] |
| SPAM 2020 | Any adaptation must carry IFPRI's set sentence | [B9] |

## 3. What rules land out

| Layer | Dataset, URL | Resolution, date, size | Licence, access | What it really says | Evidence |
|---|---|---|---|---|---|
| Land cover (trees, crops, built-up, bare, water, mangrove) | ESA WorldCover 2021 v200, https://esa-worldcover.org/en/data-access | 10 m, 2021. 3-degree tiles; a sample tile is 46.8 MB; about 102 tiles and 2.2 GB for Indonesia (poverty and fire cases) | CC BY 4.0. S3 with no sign-in | What is on the ground in 2021, not who may use it | [L1] |
| Forest estate (legal status: conservation, protection, production) | SIGAP web map service, layer `kwshutan_ar_250k_jun2026`, https://sigap.kehutanan.go.id ; recipe in `cases/fire-haze/pipeline/fetch_sigap.py` | 1:250,000, June 2026. Map images at 3 arc-seconds; the fire case covered Sumatra, Java, Bali and Kalimantan, so Sulawesi, Maluku, Nusa Tenggara and Papua remain | Map images only, report use within 6 months. The old geoportal.menlhk.go.id does not resolve | The legal line. Its conservation and protection classes should carry most protected land (my reading) | [L4] [L5] |
| Forest estate, other copies | One Map `Kawasan Hutan 20251018`, https://geoportal.esdm.go.id/gis1/rest/services/Kawasan_Hutan/MapServer/0 (12,196 polygons) | Dated 18 Oct 2025 in the layer name | No licence; see flags | Same subject, as polygons | [L6] |
| Peat extent | `gfw_peatlands` v20230315 (Miettinen et al. 2016 for Indonesia), in the forest case's backup, 49 MB | 30 m after rasterising | CC BY 4.0. Key needed from the API; restore from our bucket | Mapped peat | [L8] [B6] |
| Peat depth | PEATGRIDS, https://zenodo.org/records/12559239, `global_peatThickness_v1.tif` 57.5 MB | 1 km | CC BY 4.0. Zenodo with curl's default user agent | Modelled thickness. The ministry's 1:50,000 peat map on BIG has no stated licence, per the fire case | [L9] |
| Protected areas | WDPA Nov 2026, Indonesia, https://d1gam3xoknrgr2.cloudfront.net/current/WDPA_WDOECM_Nov2026_Public_IDN_shp.zip | 64.2 MB, 2 Nov 2026 | Terms above. No account; downloading accepts the terms | Optional, as the forest estate's conservation and protection classes cover the land side. I would not take it unless the owner wants the marine or non-forest areas | [L2] [L3] |
| Slope, elevation | Copernicus DEM GLO-90, https://registry.opendata.aws/copernicus-dem/ | 90 m. A full-land tile is 4.9 MB (GLO-30: 41.8 MB) | Free under its licence (not opened). S3 with no sign-in | Surface height, slope derived. GLO-90 is enough for a screen | [L10] |
| Water for floating solar | One Map `Potensi_PLTS_Terapung`, https://geoportal.esdm.go.id/gis5/rest/services/BLK_A/Potensi_PLTS_Terapung/MapServer/0 | 783 lakes with MW and regency text | None stated | Counts 5% of each lake's area, the old rule. ESDM reported in 2024 that the minister agreed to raise 5% to 25%. Permen PUPR 7/2023's own text not read. Treat the MW as old-rule figures | [L13] [L14] |
| Thresholds others used | Langer et al. 2023 for wind: slope 30 degrees, elevation 2,000 m. World Bank for solar: tree cover 50%. Silalahi et al. 2021 for solar: no forest, urban or protected land | | | Copy these rules rather than invent new ones, and run a strict and a lenient version | [L15] [L17] [L16] |
| Grid lines, modelled | gridfinder (Arderne et al. 2020), https://zenodo.org/records/3628142 | `grid.gpkg` 724.6 MB, `targets.tif` 29 MB, global, 2020 | CC BY 4.0 | Predicted lines, with OSM lines tagged. 75% accuracy over 14 countries; the paper's list of those countries does not include Indonesia | [N1] [N2] |
| Grid lines, mapped | OpenStreetMap Indonesia, https://download.geofabrik.de/asia/indonesia.html | `.osm.pbf`, 1.6 GB, updated daily | ODbL | The October note found high voltage well covered, medium voltage almost absent | [N3] |
| Grid lines, official | One Map `Jaringan_Listrik` (1,595 lines) and `Sebaran_Lokasi_Gardu_Induk` (2,913 substations) | December 2021 and December 2020 | None stated | Best official distance measure, but nearly five years old | [N5] |
| System maps | RUPTL annexes, for example Figure C1.1 for North Sulawesi | Images in PDF | As RUPTL | Maps only, no coordinates | read directly (`ruptl.txt`, line 58818) |
| Benchmark | "10 km" to the grid | | | Expert advice recorded by Langer et al. Use it for a flag, not an exclusion, since off-grid areas are part of the question | [N6] |

## 4. Demand and what it would replace

| What | Source (held in `docs/energy-transition/research/sources/dl/`) | Level | Note | Evidence |
|---|---|---|---|---|
| Energy sold by customer group, 2024 | Statistik PLN 2024, Table 6 (`pln/stat2024.txt`) | PLN unit, with province rows. Kaltim and Kaltara stay together; Papua is two rows | Best single table for demand. PLN only | [D2] |
| Customers | Statistik PLN Table 4; RUPTL tables like C1.2 | As above | Household counts by customer | read directly (`pln/stat2024.txt`, line 1333) |
| Sales 2015-2024 and forecast to 2034 | RUPTL annexes A to C (`ruptl/ruptl.txt`), tables like C1.1 and C1.6 | Province. Annex C.9 lumps four Papua provinces; C.10 lumps two | 2024 is a forecast in the plan | [D5] |
| PLN generation by plant type, 2024 | Statistik Ketenagalistrikan 2024, Table 35 (`gat2/stat2024.txt`) | 38 provinces | Includes own, leased and purchased IPP power. This is the "what it would replace" line by province | [D1] |
| Sales by province in the same book, Table 37 | `gat2/stat2024.txt`, lines 1786 onward | Merged rows | A trap: titled GWh but the figures read as kWh, several provinces share a row, and row 27 is labelled Sulawesi Utara beside "South Sulawesi". Use PLN Table 6 | read directly |
| Fuel used and made, by PLN unit | Statistik PLN Tables 24 and 26 | PLN unit, with province rows | Covers PLN, leased, IPP and project plants. HSD, Bio HSD, FAME, MFO, coal, gas, biomass | [D3] |
| Fuel price, with transport | Statistik PLN Table 25 | PLN unit | Check two values: HSD at UID Sulselbar reads Rp 5,583.83 per litre and at Tanjung Jati B Rp 30,944.49, against 11,000 to 15,500 at most units | [D4] |
| Province capacity by plant type, 2019 and 2024; electricity distributed, 2014-2024 | `cases/energy-transition/web/src/data/layers.json` (already built) | 34 provinces | Ready for the checks and for a first province view | read directly |
| Cost by plant type | Statistik PLN Tables 37 and 38 | National | PLTD with PLTMG: fuel Rp 4,797.14 per kWh | read directly |
| Diesel plants by system | RUPTL tables like C1.3; text naming regencies on isolated systems | System; some regencies | A hand crosswalk from system to regency is possible, province by province. The plan counts 5,270 units, 3.48 GW, in 1,234 centres; 3,378 units are in the diesel-removal programme, 2,230 of them to go renewable | [D6] [D7] [D8] |
| First 94 diesel sites | RUPTL Table 3.9 | Named site, province, kW | Conversion criteria mention fuel use above 0.274 litre per kWh | [D9] [D10] |
| Plants as points | One Map `Sebaran_Pembangkit_Listrik` | 3,588 points with type and fuel, December 2021 | Gives "this regency has a diesel plant". No output, old | `esdm/Sebaran_Pembangkit_Listrik-sample.json` |
| Generation cost (BPP) by system | Kepmen 1772 K/20/MEM/2018, BPP 2017 (saved, full table) ; Kepmen 169.K/HK.02/MEM.M/2021, BPP 2020 (abstract only) | System and sub-system | In the 2017 table many small systems show the same Rp 2,677 (20.00 US cents), which looks like a cap, not a measured cost. The 2020 figures were valid to 31 March 2022. None found after that. Langer et al. used the 2020 table at 85% | [D11] [D12] [M5] |
| Local price rule | Perpres 112/2022, Annex I ceilings and Annex II location factor F | Region. F, read from the page image: Java-Bali 1.00; Sumatra, Kalimantan, Sulawesi 1.10; Kepulauan Riau and Mentawai 1.20; Nusa Tenggara 1.20; Maluku, Maluku Utara 1.25; Papua 1.50; small islands higher | Annex II gives one F for all capacities, and the Annex I ceilings for hydro, solar, wind, biomass, biogas and geothermal all multiply by it. So F should not change which source is cheapest in a region | [D13] |
| Captive power | Statistik PLN Table 27; Statistik Ketenagalistrikan Table 25 | Unit; province | Not in PLN sales. "Local demand" will understate places with captive industry | read directly |
| Regency proxy: night lights | `cases/nightlights-pulse` ledger (514 regencies, monthly from January 2018; in the bucket) | Regency | Check G-T6: rank correlation with electricity by province was 0.93 to 0.97 in levels (mark 0.85) and 0.30 in growth (mark 0.40), so it failed and the case ruled lights out as a stand-in | [D15] |
| Regency proxy: people | `cases/nightlights-pulse/data/bps_people.parquet` (BPS, held) ; WorldPop 100 m and 1 km, 2015-2030, https://hub.worldpop.org/project/categories?id=3 | Regency | WorldPop is CC BY 4.0. BPS is enough for regency totals | [D16] |

## 5. Method options and recommendation

### What published work does

| Option | Who uses it | What it answers | Where it fails |
|---|---|---|---|
| Highest resource | Solar and wind atlases; the "theoretical" layer in the World Bank's PV study | Where a given source is strongest | Units differ by source, so it cannot compare solar with wind. PVOUT varies little: 1,306 kWh/kWp in Medan, 1,695 in Kupang [S7]. Geothermal and hydro have no such surface |
| Lowest estimated cost per kWh | Langer et al. 2023 for wind [M2] [M3]; OnSSET for electrification [M7]; the 2024 cost report | Which source makes a kWh most cheaply here | Leaves out system costs [M8]. Catalogue hours are for good sites [M10]. Hydro numbers are "very site sensitive" [M12]. Solar and wind cannot replace firm plant without storage [M11]. It can give one colour across the map |
| Most of local demand met | Langer et al.: "more than 50%" of 2030 demand [M3]; Silalahi et al. 2021 | Whether the resource is big enough | A year's kWh is not an hour's kWh. Results swing with land rules: 207 to 1,994 TWh in Langer et al. Land-rich regencies are likely to show far above 100%. No regency sales exist |
| What it displaces | Langer et al. compare LCOE with 85% of local BPP [M5]; RUPTL's diesel programme [M13]; off-grid hybrids [M15] | Whether it saves money or fuel | Local cost data are old. A grid-connected regency displaces the system mix, not a plant of its own. In Langer et al., the part of wind that beats local tariffs is only 16 TWh a year [M3] |
| Weighted score (AHP, multi-criteria) | Ruiz et al. 2020 for West Kalimantan solar | A suitability grade | Results are "highly determined" by the criteria and weights [M6]. The World Bank lists "arbitrary weights" as a cause of divergence [M1]. The score has no unit, so a reader cannot check it |
| Least-cost system model | RUPTL | What to build, when | Needs hourly load and network; not possible by regency with open data. Use the RUPTL plan as a comparison |

I found no study that names one best source per regency in Indonesia.

### Cost inputs

Workbook `cost/dea-data-sheet.xlsx` (Technology Data for the Indonesian Power Sector, February 2021, US$2019), 2020 and 2030 values, with the 2020 range:

| Technology | Investment, million US$/MW, 2020 / 2030 | Range 2020 | Fixed O&M, US$/MW/year, 2020 | Capacity factor used, % |
|---|---|---|---|---|
| Ground-mounted PV | 0.792 / 0.562 | 0.7-1.2 | 14,400 | 19.4 |
| Floating PV | 0.891 / 0.659 | 0.833-1.428 | 16,200 | 21.0 |
| Onshore wind | 1.5 / 1.275 | 1.2-2.35 | 60,000 | 34.0 |
| Geothermal, large | 4 / 3.44 | 2.7-5.75 | 50,000 | 80 |
| Geothermal, small | 5 / 4.3 | 3.75-6.25 | 65,000 | 80 |
| Large hydro | 2.08 / 1.997 | 1.65-2.25 | 37,700 | 35.9 |
| Medium and small hydro | 2.29 / 2.198 | 1.4-5.2 | 41,900 | 75.9 |
| Mini and micro hydro | 2.7 / 2.592 | 1.2-4 | 53,000 | 75.9 |
| Biomass, small | 2 / 1.82 | 1.3-2.25 | 47,600 | none given |
| Biogas, small | 2.15 / 1.956 | 1.55-2.15 | 97,000 | none given |
| Diesel | 0.8 / 0.8 | 0.7-0.9 | 8,000 | none given |
| Tidal stream | 5.3 / 4.6 | 3-7.1 | 283,000 | 33 |

The 2024 cost report, at 10% real WACC [M9] and US$2022, page 12, read from the figure, for new plants in 2023 in US$ per MWh: large hydro 60, ground solar 62, floating solar 75, large geothermal 87, onshore wind 92, small biomass 119, diesel 137, supercritical coal 69. For 2030 it gives solar 42 (36 to 51 across 2,174 and 1,522 hours) and wind 60 (47 to 75 across 3,504 and 2,190 hours). Perpres 112/2022 ceilings, before F, for the first ten years, in US cents per kWh, read from the OCR text (`cost/perpres-112-2022.txt`, lines 1477 onward): hydro 11.23 up to 1 MW and 6.74 above 100 MW; solar 11.47 up to 1 MW and 6.95 above 20 MW; wind 11.22 up to 5 MW and 9.54 above 20 MW; biomass 11.55 up to 1 MW and 9.29 above 10 MW; biogas 10.18 up to 1 MW; geothermal 9.76 up to 10 MW and 7.65 above 100 MW. These are the most PLN may pay, not costs, and they ignore local resource. The 2024 catalogue itself I could not open: the printed ens.dk link gives 404 and the ministry's link returns a web page shell. IRENA's 2024 cost report is in the sibling folder `potential/irena-costs-2024/` and gives world averages, not Indonesian costs.

### Recommended method

**The sentence for the page:** "Best here means the clean source with the lowest estimated cost per kWh among those our data show exist in this regency, using one national cost list. It is a first screen, not a project plan."

1. **Gate.** A source competes in a regency only if the data show it there.
   - Solar: land left after exclusions, with a floor of area fixed in advance.
   - Wind: land left and a capacity factor at or above a floor fixed in advance, from the atlas's low-wind class (IEC3).
   - Small hydro: at least one mini or micro point in the One Map layer, or a site on the ESMAP list.
   - Large hydro: at least one medium or large point, or a plant named in RUPTL or GEM.
   - Geothermal: at least one Badan Geologi point with reserve classes (possible, probable, proven), or a working area. Points with only speculative or hypothetical values are shown as "needs exploring" and do not compete.
   - Bioenergy: a mill with stated capacity, or rice harvest above a floor.
   - Ocean: never competes. Shown as a note where a listed strait touches the regency, with the reason from [O5] and [O9].
2. **Cost.** One formula for all, the report's annuity form: investment times capital recovery plus fixed O&M, over a year's output, plus variable O&M and fuel. Local capacity factor for solar and wind, catalogue values for the rest, and site LCOE where ESMAP gives one.
3. **Two answers, no score.**
   - "Cheapest clean kWh here."
   - "Cheapest clean source that also runs at night": geothermal, hydro, bioenergy, or solar with a battery (catalogue battery sheet).
   - If the two cheapest overlap across the catalogue's low-to-high range, the page says "too close to call" and names both.
4. **How much of demand.** A year's output from the listed sites, or from 1% of land left, as a share of the province's PLN sales. Above 100% it says "more than the whole province". This keeps to the owner's province-level decision.
5. **What it would replace.** The province's top plant types in 2024 (Table 35), with the diesel share. A regency gets a diesel flag where One Map or RUPTL shows a diesel plant on an isolated system. Diesel fuel cost per kWh comes from the unit's fuel price (Table 25) times its litres per kWh (Tables 24 and 26, with 0.274 as a marker), dated. BPP stays as dated context only.

What it cannot say: whether land can actually be had, whether the local grid can take the power, who pays, and hour-by-hour supply. Those limits go on the page.

### Checks to fix in advance

Pass marks below are proposals, to be set in the spec before any regency result exists.

| Check | Test | Pass mark | If it fails, the page says |
|---|---|---|---|
| C1. Official tables | Rank correlation of our province totals with RUEN T35 (geothermal), T40 (mini and micro hydro), T42 (bioenergy). At regency level, atlas PVOUT against One Map `kwh_kwp`, atlas wind against One Map `wspd_50m`. IESR's province table is a further comparison if restored from our bucket | 0.6 by province; 0.7 by regency | "Our figure and the official table disagree" for that source, with both numbers. Its MW and demand share come off, leaving yes or no presence |
| C2. Where plants are | Share of operating plants (GEM, One Map) in regencies that pass the gate; for wind, whether wind-farm regencies rank in the top quarter by capacity factor. The World Bank tested its solar thresholds the same way [M16] | 90% geothermal, 80% hydro and bioenergy, all wind-farm regencies | The gate misses real plants for that source. Its label becomes "indicative", and it cannot be the single best pick. A pass does not prove best, because plants also follow policy |
| C3. Does the answer hold | Rerun with low and high catalogue costs, WACC of 8% and 12%, strict and lenient land | The cheapest-kWh label holds in 70% of regencies | No single-source map. The page shows the two cheapest for each regency, and unstable regencies read "too close to call" |
| C4. Only if regency demand is ever shown | Lights share against peak load of isolated systems named in RUPTL, levels only, at least 30 systems; G-T6 is cited | 0.7 | Regency demand stays off the page. Province only |

### Downloads and computing

| Item | Size |
|---|---|
| Solar world PVOUT | 0.36 GB |
| Wind speed plus capacity factor IEC2 and IEC3 | 0.95 GB |
| WorldCover, about 102 tiles | about 2.2 GB |
| Copernicus GLO-90, about 450 tiles at up to 4.9 MB | up to 2.2 GB |
| RiverATLAS | 2.33 GB |
| OSM Indonesia | 1.7 GB |
| gridfinder grid and targets | 0.75 GB |
| ESMAP small hydro database | 0.84 GB |
| Forest estate map images for the remaining islands | about 0.3 GB (estimate) |
| One Map pulls: hydro points, plants, lines, substations, WKP, geothermal, straits | about 0.2 GB (estimate) |
| Peat, palm, mills from our bucket; PEATGRIDS | about 0.3 GB |
| Mill file, GEM, SPAM production | about 0.1 GB |
| **Core total** | **about 13 GB** |
| Optional: WDPA 0.06 GB; ERA5 wave subset 1 to 2 GB kept, 6 GB transfer per year; GLO-30 instead of GLO-90, 10 to 15 GB more; Hoes et al. 3.6 GB | up to about 20 GB |

Computing, my estimates for the current VM (2 vCPU, 3.8 GB RAM; disk was 58 GB on 28 October, and the sinking-coast study has claims on it until about 11 November):

- Downloads: 1 to 2 hours.
- Land mask at 3 arc-seconds, tile by tile (WorldCover, slope, peat, forest estate, using the fire case's tile recipe): 3 to 5 hours.
- Sums per regency for solar and wind, reach sums for rivers, point-in-polygon for sites and mills: 1 to 2 hours.
- Cost table and all reruns: minutes.
- In all, about one working day. Peak disk about 25 to 30 GB with working files. RAM holds only if rasters are read tile by tile and RiverATLAS is cut to Indonesia first. No GPU. Nothing here belongs on the laptop, and the VM goes off when the run ends.

## 6. What I could not find

- **Official electricity sales by regency.** None public. RUPTL gives isolated-system plants and some regency names, not sales.
- **MW per regency for hydro.** One Map gives classes only. The class definitions and the source atlas books ("Buku 5 Atlas Bali, NTB, NTT") were not found online.
- **BPP after 2020.** The 2020 annex is not on JDIH (abstract only). No decree for later years found. Statistik PLN gives no BPP by system.
- **A national wave-power raster** and a national tidal-current atlas with an open licence.
- **Regency tables of crop residues**, and a single agreed conversion from mill capacity to MW.
- **Palm area by regency from BPS or the agriculture ministry.** Not verified; satellite extent used instead.
- **A licence for any One Map layer.** Kepmen 700.K/03/SJN/2020 still unread.
- **The 2024 technology catalogue PDF.** Links dead or shell pages; 2021 catalogue and the 2024 cost report used.
- **Permen PUPR 7/2023's own text** on floating solar. Only a JDIH summary and an ESDM release read.
- **Statistik PLN 2025.** The held copy is truncated (12 MB of a reported 76 MB). The link is live, but needs a VM download.
- **A study naming a best source per regency**, or an open Indonesian regency-level LCOE table.

Sources that refused me or did not answer, noted and left alone: IESR "Beyond 443 GW" (403 in the sibling track; a copy from October is in our bucket under `laptop-archive/2026-10-12/docs/energy-readiness/research/sources/resource/`), irena.org landing page (403), mdpi.com (403), mapspam.info (403), esmap.org (403), e3s-conferences.org (403), preprints.org (403), World Bank data catalogue API (429), geoportal.menlhk.go.id (no DNS), mapre.lbl.gov (no DNS), repository.tudelft.nl (no connection, so the thesis "Hydropower Potential in Indonesia" is unread), the figshare RiverATLAS link (202 to a script check), Global Forest Watch download endpoints (key required). The full log is `_fetch-log.tsv`.

## Evidence register

All quotes were checked by script (`_verify_quotes.py.txt`, result `_quote-check.tsv`, register `_quotes.json`). Paths are relative to the repository root. Date is the day the copy was read. OCR errors in the copies are kept as they stand.

**Solar**

- **[S1]** "The Works are licensed under the Creative Commons 4.0 Attribution International license"  
  Source: https://globalsolaratlas.info/support/terms-of-use (text served by https://api.globalsolaratlas.info/cms/terms-of-use). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/gsa/gsa-cms-terms.json`.
- **[S2]** "Use any robot, spider or other automatic device, process or means to access the GSA App for any purpose, including monitoring or copying any of the material on the GSA App"  
  Source: https://globalsolaratlas.info/support/terms-of-use (text served by https://api.globalsolaratlas.info/cms/terms-of-use). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/gsa/gsa-cms-terms.json`.
- **[S3]** "PV Electricity Output PVOUT kWh/kWp or kWh 12 x 24 (month x hour) profiles 30 arcsec (~1 km) Solargis"  
  Source: https://globalsolaratlas.info/support/data-outputs (text served by https://api.globalsolaratlas.info/cms/data-outputs). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/gsa/gsa-cms-data-outputs.json`.
- **[S4]** `` "name":"World_PVOUT_GISdata_LTAy_AvgDailyTotals_GlobalSolarAtlas-v2_GEOTIFF.zip","size":361720317 ``  
  Source: https://api.globalsolaratlas.info/download/World. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/gsa/gsa-listing-world.json`.
- **[S5]** `` "name":"Indonesia_GISdata_LTAym_AvgDailyTotals_GlobalSolarAtlas-v2_GEOTIFF.zip","size":334403293,"lastModified":"2019-10-22T15:31:59.000Z" ``  
  Source: https://api.globalsolaratlas.info/download/Indonesia. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/gsa/gsa-listing-indonesia.json`.
- **[S6]** `` "pot_gwp":0.182019,"kwh_kwp":3.61591005,"watt_m2":683.0,"kwh_m2":4.43949986,"luas_km2":0.99596697,"twh_tahun":0.24022999,"wadmkk":"Berau","wadmpr":"Kalimantan Timur" ``  
  Source: https://geoportal.esdm.go.id/gis5/rest/services/BLK_A/Potensi_Surya_di_Lahan_Permukiman_Tanah_Terbuka_Savana/MapServer/0/query?where=1%3D1&outFields=*&returnGeometry=false&resultRecordCount=2&f=json. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/esdm/Potensi_Surya_di_Lahan_Permukiman_Tanah_Terbuka_Savana-sample.json`.
- **[S7]** `` "PVOUT_csi":1695.147216796875 ``  
  Source: https://api.globalsolaratlas.info point reading for Kupang, held by the electric-car case (read 4 Nov 2026). Read 2026-11-04, re-read 2026-11-05. Copy: `cases/energy-transition/data/raw/sources/ev-2026-11/gsa-lta-kupang-2026-11-04.json`.
- **[S8]** "D) 2007-2025 for East Asia, Australia and Western Oceania"  
  Source: https://globalsolaratlas.info/support/data-outputs (text served by https://api.globalsolaratlas.info/cms/data-outputs). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/gsa/gsa-cms-data-outputs.json`.

**Wind and ERA5**

- **[W1]** "The Works are licensed under the Creative Commons Attribution 4.0 International license"  
  Source: https://globalwindatlas.info/mapframe.bundle.js (the app text behind https://globalwindatlas.info/en/about/). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/gwa/gwa-mapframe.bundle.js`.
- **[W2]** "Use any robot, spider or other automatic device, process or means to access the GWA App for any purpose, including monitoring or copying any of the material on the GWA App"  
  Source: https://globalwindatlas.info/mapframe.bundle.js (the app text behind https://globalwindatlas.info/en/about/). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/gwa/gwa-mapframe.bundle.js`.
- **[W3]** "Wind resource mapping at 250 m horizontal grid spacing"  
  Source: https://globalwindatlas.info/mapframe.bundle.js (the app text behind https://globalwindatlas.info/en/about/). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/gwa/gwa-mapframe.bundle.js`.
- **[W4]** "in GWA version 4, the ERA5 dataset from the European Centre for Medium-Range Weather Forecasts (ECMWF) is used for the simulation period 2008-2017"  
  Source: https://globalwindatlas.info/mapframe.bundle.js (the app text behind https://globalwindatlas.info/en/about/). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/gwa/gwa-mapframe.bundle.js`.
- **[W5]** "Nilai kecepatan angin (meter per second) dan hasil perhitungan potensi energi angin (mega watt) yang bisa dibangkitkan"  
  Source: https://geoportal.esdm.go.id/gis5/rest/services/BLK_A/Potensi_Angin/MapServer?f=pjson. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/esdm/Potensi_Angin-service.json`.
- **[W6]** `` "license":"CC-BY-4.0" ``  
  Source: https://cds.climate.copernicus.eu/api/catalogue/v1/collections/reanalysis-era5-single-levels. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/era5/cds-era5-single-levels.json`.
- **[W7]** "If you do not have an account yet, please register"  
  Source: https://cds.climate.copernicus.eu/how-to-api. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/era5/cds-how-to-api.html`.
- **[W9]** `` |significant_height_of_combined_wind_waves_and_swell ``  
  Source: https://github.com/google-research/arco-era5 (README). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/era5/arco-era5-readme.md`.
- **[W10]** "Note that the capacity factor maps show estimated capacity factors and that wind turbine site suitability must be considered separately."  
  Source: https://globalwindatlas.info/mapframe.bundle.js (the app text behind https://globalwindatlas.info/en/about/). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/gwa/gwa-mapframe.bundle.js`.

**Hydro**

- **[H1]** "The HydroATLAS database is licensed under a Creative Commons Attribution (CC-BY) 4.0 International License"  
  Source: https://www.hydrosheds.org/products/hydroatlas. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/hydro/hydrosheds-products-hydroatlas.html`.
- **[H2]** "The estimates of long-term (1971–2000) discharge averages provided in HydroATLAS were derived through a geospatial downscaling procedure"  
  Source: https://www.nature.com/articles/s41597-019-0300-6. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/hydro/linke-2019-scidata.html`.
- **[H3]** "This dataset provides gridded modelled daily hydrological time series forced with meteorological reanalysis data."  
  Source: https://ewds.climate.copernicus.eu/api/catalogue/v1/collections/cems-glofas-historical. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/era5/ewds-glofas-historical.json`.
- **[H5]** "This study is the first to formally present a detailed evaluation of the hydropower potential of each location, based on slope and discharge of each river in the world."  
  Source: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0171844. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/method/hoes-2017-plos.html`.
- **[H7]** "Peta yang menunjukkan sebaran kelas hidro dan potensi hidro bendungan di wilayah Indonesia dan perhitungan potensi menggunakan debit andalan Q90 sesuai SNI 8396:2019"  
  Source: https://geoportal.esdm.go.id/gis5/rest/services/BLK_A/Potensi_Hidro/MapServer?f=pjson. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/esdm/Potensi_Hidro-service.json`.
- **[H8]** `` "atlas":"Buku 5 Atlas Bali, NTB, NTT","provinsi":"Nusa Tenggara Timur","kab_kota":"Rote Ndao","kecamatan":"Rote Tengah","desa_kel":"Suebela","kelashidro":"Mikro Hidro Kelas A (PLTMH)" ``  
  Source: https://geoportal.esdm.go.id/gis5/rest/services/BLK_A/Potensi_Hidro/MapServer/0/query?where=1%3D1&outFields=*&returnGeometry=false&resultRecordCount=2&f=json. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/esdm/Potensi_Hidro-sample.json`.
- **[H9]** "building up a central database on smal hydro at national scale and validating the mapping of small hydro in NTT, Maluku, Maluku Utara and Sulawesi"  
  Source: https://energydata.info/dataset/indonesia-small-hydro-gis-database-2017. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/energydata/energydata-indonesia.json`.
- **[H10]** `` "mw_o": 11.87, "flow_o": 9.77, "head_o": 143.0, "annual_o": 67.48, "musd_o": 29.0, "capex_o": 2.45, "lcoe_o": 67.24 ``  
  Source: https://datacatalogfiles.worldbank.org/ddh-published/0042082/DR0052662/listmostpromisingsites.geojson. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/hydro/esmap-promising-sites.geojson`.
- **[H12]** "Diperkirakan potensi sumber tenaga air mencapai 5.062 MW yang tersebar di Provinsi Aceh."  
  Source: https://gatrik.esdm.go.id (RUPTL 2025-2034, annex A1; copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/ruptl/ruptl.txt`.
- **[H13]** "Detailed spreadsheets for any part of the world are available upon request."  
  Source: https://re100.eng.anu.edu.au/global/. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/hydro/anu-global.html`.
- **[H14]** "None of the PHES sites discussed in this study have been the subject of geological, hydrological, environmental, heritage and other studies"  
  Source: https://re100.eng.anu.edu.au/global/. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/hydro/anu-global.html`.

**Geothermal**

- **[G1]** "Sebaran titik lokasi keterdapatan sumber daya dan cadangan panas bumi dari hasil survei Pusat Sumber Daya Mineral, Batubara dan Panas Bumi (PSDMBP) dan pelaku usaha"  
  Source: https://geoportal.esdm.go.id/gis4/rest/services/BGD_TU/Potensi_Sumber_Daya_dan_Cadangan_Panas_Bumi/MapServer?f=pjson. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/esdm/Potensi_Sumber_Daya_dan_Cadangan_Panas_Bumi-service.json`.
- **[G2]** "Status PetaDesember 2020Tanggal Publish29 November 2021"  
  Source: https://geoportal.esdm.go.id/gis4/rest/services/BGD_TU/Potensi_Sumber_Daya_dan_Cadangan_Panas_Bumi/MapServer?f=pjson. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/esdm/Potensi_Sumber_Daya_dan_Cadangan_Panas_Bumi-service.json`.
- **[G3]** `` "nama":"WKP JABOI","luas":6969,"kab_kota":"Kota Sabang","provinsi":"Aceh","status_wil":"Ditetapkan","tahap_wil":"Eksplorasi" ``  
  Source: https://geoportal.esdm.go.id/gis5/rest/services/Wilayah_Kerja_Panas_Bumi/MapServer/0/query?where=1%3D1&outFields=*&returnGeometry=false&resultRecordCount=2&f=json. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/esdm/WKP-sample.json`.
- **[G5]** "Total 5.714 3.467 9.575 1.494 3.342 23.592"  
  Source: https://gatrik.esdm.go.id (RUPTL 2025-2034, chapter III, Table 3.4). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/ruptl/ruptl.txt`.
- **[G6]** "The objective of the tracker is to provide information on geothermal power plant units with capacities of 1 megawatt (MW) or more."  
  Source: https://globalenergymonitor.org/projects/global-geothermal-power-tracker/. Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/gem_global-geothermal-power-tracker.html`.
- **[G7]** "Creative Commons Attribution 4.0 International Public License"  
  Source: https://globalenergymonitor.org/creative-commons-license/. Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/gem_ce.html`.

**Bioenergy**

- **[B1]** "Version 3.1 of this dataset has been updated to include information about all palm oil mills operating in Indonesia through the end of June 2025."  
  Source: https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/SMPITC. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/bio/dataverse-SMPITC.json`.
- **[B2]** `` "license":{"name":"CC0 1.0" ``  
  Source: https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/SMPITC. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/bio/dataverse-SMPITC.json`.
- **[B3]** "You may use charts, graphics, maps, and other representations of data on the Trase website, under the Creative Commons CC BY 4.0 license."  
  Source: https://trase.earth/open-data/datasets/indonesia-palm-oil-mills. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/bio/trase-idn-palm-mills.html`.
- **[B5]** `` "license":"[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)","data_language":"English" ``  
  Source: https://data-api.globalforestwatch.org/dataset/gfw_universal_mill_list. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/land/gfw-uml.json`.
- **[B6]** "Needs `GFW_API_KEY` in the repo-root `.env` (free, expires yearly)."  
  Source: cases/forest-watch/README.md (project note, held). Read 2026-11-05. Copy: `cases/forest-watch/README.md`.
- **[B7]** `` | `gfw_oil_palm` | `CC BY 4.0 (excluding Indonesia)` | ``  
  Source: cases/forest-watch/README.md (project note, from https://data-api.globalforestwatch.org dataset metadata). Read 2026-11-05. Copy: `cases/forest-watch/README.md`.
- **[B8]** `` | **`gfw_planted_forests`** (SDPT v2) | **`CC BY 4.0`** — no carve-out | ``  
  Source: cases/forest-watch/README.md (project note, from https://data-api.globalforestwatch.org dataset metadata). Read 2026-11-05. Copy: `cases/forest-watch/README.md`.
- **[B9]** "This data was provided by the International Food Policy Research Institute (IFPRI). IFPRI bears no responsibility for the analyses or interpretations of the data presented here."  
  Source: https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/SWPENT. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/bio/dataverse-SPAM2020.json`.
- **[B10]** "One ton (t) of CPO production results in nearly 5 t of solid biomass waste"  
  Source: https://pure.iiasa.ac.at/15715/1/energies-12-00420.pdf. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/bio/harahap-2019-energies.raw.txt`.
- **[B12]** "Tabel 42. Potensi Bioenergi untuk Listrik per Provinsi"  
  Source: https://www.esdm.go.id/assets/media/content/content-rencana-umum-energi-nasional-ruen-1 (Perpres 22/2017, annex I; OCR text). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/held-from-potential/ruen-lampiran.txt`.
- **[B13]** "BPS harvested area by regency and year, incl. Central Java"  
  Source: cases/el-nino-rice/pipeline/config.py (project note on cases/rice-security/data). Read 2026-11-05. Copy: `cases/el-nino-rice/pipeline/config.py`.

**Wave and tidal**

- **[O1]** "Potensi arus laut adalah data arah dan kecepatan arus laut yang dikonversikan menjadi potensi praktis yang akan digunakan untuk pembangkit EBT arus laut."  
  Source: https://geoportal.esdm.go.id/gis5/rest/services/BLK_A/Potensi_Energi_Arus_Laut_Indonesia/MapServer?f=pjson. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/esdm/Potensi_Energi_Arus_Laut_Indonesia-service.json`.
- **[O2]** "The technically extractable power potential of all the investigated straits is estimated to exceed a total of 5,000MW."  
  Source: https://tethys-engineering.pnnl.gov/publications/strategies-assessment-tidal-current-energy-resources-through-numerical-models. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/ocean/orhan-tethys.html`.
- **[O3]** "The best prospective location reached 30 kW/m of mean wave power intensity"  
  Source: https://repository.adu.ac.ae/items/a31878ff-2e85-4308-a62e-e09d921ec4f7. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/held-from-potential/wave-java-energies-2020.html`.
- **[O5]** "both remain costly due to their early-stage development. Specifically, the reported average LCOE of tidal energy is 200 EUR/MWh, and 270 EUR/MWh for wave energy"  
  Source: https://publications.jrc.ec.europa.eu/repository/bitstream/JRC144366/JRC144366_01.pdf. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/held-from-potential/jrc-ocean-2025.txt`.
- **[O6]** "TPXO and TPXO-atlas models are available for academic research and other non-commercial uses and require registration."  
  Source: https://www.tpxo.net/tpxo-products-and-registration. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/ocean/tpxo-registration.html`.
- **[O8]** "The login command creates a configuration file called .copernicusmarine-credentials that grants access to all Copernicus Marine Data Store services."  
  Source: https://toolbox-docs.marine.copernicus.eu/en/stable/usage/login-usage.html. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/ocean/cmems-login-docs.html`.
- **[O9]** "kesepakatan sebagaimana dimaksud dalam Pasal 6 ayat (3) dilakukan untuk pembelian Tenaga Listrik dari: a. PLTA yang berfungsi sebagai pealcer, b. PLT BBN; dan c. PLT Energi Laut, untuk semua kapasitas pembangkit."  
  Source: https://peraturan.bpk.go.id/Download/219946/Perpres%20Nomor%20112%20Tahun%202022.pdf (Pasal 9; OCR text). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/cost/perpres-112-2022.txt`.

**Land**

- **[L1]** "The ESA WorldCover product is provided free of charge, without restriction of use."  
  Source: https://esa-worldcover.org/en/data-access. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/land/worldcover-access.html`.
- **[L2]** "The WDPCA and GD-PAME Materials may not be sub-licensed in whole or in part including within Derivative Works without the prior written permission of UNEP-WCMC."  
  Source: https://www.protectedplanet.net/en/legal. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/land/protectedplanet-legal.html`.
- **[L3]** "You may publish the WDPCA and GD-PAME Materials in whole or in part, including on-line, providing (a) the WDPCA and GD-PAME Data are not downloadable and (b) the proper attribution is clearly visible"  
  Source: https://www.protectedplanet.net/en/legal. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/land/protectedplanet-legal.html`.
- **[L4]** "Penyebarluasan IGT untuk Pengguna IGT kehutanan pada Kementerian, instansi pemerintah, dan perguruan tinggi dapat diberikan dalam format: a. sistem informasi geografis"  
  Source: https://www.peraturan.go.id/files/permenhut-no-2-tahun-2026.pdf (Permenhut 2/2026, Pasal 28; copy held since 18 Oct 2026). Read 2026-10-18, re-read 2026-11-05. Copy: `cases/fire-haze/data/research-2026-10-18/tenure/datasets/permenhut-2-2026-igt/source.layout.txt`.
- **[L5]** "melaporkan hasil penggunaan IGT kehutanan kepada walidata Geospasial dalam jangka waktu paling lama 6 (enam) bulan terhitung sejak IGT kehutanan diterima."  
  Source: https://www.peraturan.go.id/files/permenhut-no-2-tahun-2026.pdf (Permenhut 2/2026, Pasal 31). Read 2026-10-18, re-read 2026-11-05. Copy: `cases/fire-haze/data/research-2026-10-18/tenure/datasets/permenhut-2-2026-igt/source.layout.txt`.
- **[L6]** "Kawasan Hutan 20251018"  
  Source: https://geoportal.esdm.go.id/gis1/rest/services/Kawasan_Hutan/MapServer?f=pjson. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/esdm/gis1-Kawasan_Hutan-service.json`.
- **[L8]** "Miettinen et al. 2016 was used for Indonesia and Malaysia"  
  Source: https://data-api.globalforestwatch.org/dataset/gfw_peatlands. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/land/gfw-peatlands.json`.
- **[L9]** `` "license": {"id": "cc-by-4.0"} ``  
  Source: https://zenodo.org/api/records/12559239. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/land/peatgrids-zenodo-12559239.json`.
- **[L10]** "GLO-30 Public and GLO-90 are available on a free basis for the general public under the terms and conditions of the Licence"  
  Source: https://registry.opendata.aws/copernicus-dem/. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/land/aws-copernicus-dem.html`.
- **[L13]** "Perhitungan lokasi potensi PLTS terapung berdasarkan 5 persen luasan danau sesuai dengan Permen PUPR Nomor 6 tahun 2020"  
  Source: https://geoportal.esdm.go.id/gis5/rest/services/BLK_A/Potensi_PLTS_Terapung/MapServer?f=pjson. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/esdm/Potensi_PLTS_Terapung-service.json`.
- **[L14]** "memperbesar cakupan persentase luasan danau atau waduk yang bisa dimanfaatkan, dari yang sebelumnya hanya 5 persen menjadi 25 persen"  
  Source: https://esdm.go.id/en/media-center/news-archives/kementerian-pupr-beri-lampu-hijau-optimalisasi-plts-terapung-di-permukaan-waduk. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/land/esdm-pupr-floating-25pct.html`.
- **[L15]** "Slope ≥30◦ No buffer Elevation ≥2,000 m No buffer"  
  Source: https://tethys.pnnl.gov/sites/default/files/publications/Langer_et_al_2023.pdf. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/method/langer-2023-wind.raw.txt`.
- **[L16]** "We exclude the use of forested land, urban land (except on rooftops), and environmentally protected land such as national parks."  
  Source: https://mdpi-res.com/d_attachment/energies/energies-14-05424/article_deploy/energies-14-05424-v2.pdf (Silalahi et al. 2021). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/held-from-potential/silalahi-2021.txt`.
- **[L17]** "Compact forests, which include forest areas where the density of tree cover is 50% and more."  
  Source: https://documents1.worldbank.org/curated/en/466331592817725242/pdf/Global-Photovoltaic-Power-Potential-by-Country.pdf (copy held since 4 Nov 2026). Read 2026-11-04, re-read 2026-11-05. Copy: `cases/energy-transition/data/raw/sources/ev-2026-11/wb-global-pv-potential-2020.txt`.

**Grid**

- **[N1]** `` "license": {"id": "cc-by-4.0"} ``  
  Source: https://zenodo.org/api/records/3628142. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/grid/gridfinder-zenodo-3628142.json`.
- **[N2]** "We show an accuracy of 75% across our validation set of 14 countries"  
  Source: https://www.nature.com/articles/s41597-019-0347-4. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/method/arderne-2020-scidata.html`.
- **[N3]** "may distribute the result only under the same license"  
  Source: https://www.openstreetmap.org/copyright. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/grid/osm-copyright.html`.
- **[N5]** "Status Peta31 Desember 2021Tanggal Publish5 Januari 2022"  
  Source: https://geoportal.esdm.go.id/gis5/rest/services/Jaringan_Listrik/MapServer?f=pjson. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/esdm/Jaringan_Listrik-service.json`.
- **[N6]** "Expert consultation has indicated that a maximum distance to the electricity grid of 10 km is used in Indonesia."  
  Source: https://tethys.pnnl.gov/sites/default/files/publications/Langer_et_al_2023.pdf. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/method/langer-2023-wind.raw.txt`.

**Demand, diesel, cost by system, law**

- **[D1]** "PRODUKSI TENAGA LISTRIK PLN PER JENIS PEMBANGKIT DAN PER WILAYAH 2024 (GWh)"  
  Source: https://gatrik.esdm.go.id (Statistik Ketenagalistrikan 2024; copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/gat2/stat2024.txt`.
- **[D2]** "Tabel/Table 6 : Energi Terjual per Kelompok Pelanggan (GWh)"  
  Source: https://www.pln.co.id (Statistik PLN 2024; copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/pln/stat2024.txt`.
- **[D3]** "Pemakaian bahan bakar dari pembangkit milik PLN, Sewa, IPP dan Proyek"  
  Source: https://www.pln.co.id (Statistik PLN 2024; copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/pln/stat2024.txt`.
- **[D4]** "Harga satuan BBM (HSD, IDO, MFO) termasuk ongkos angkut dan harga bahan bakar campur (biodiesel, dll)"  
  Source: https://www.pln.co.id (Statistik PLN 2024; copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/pln/stat2024.txt`.
- **[D5]** "Tabel C1.1. Realisasi Penjualan Tenaga Listrik (GWh)"  
  Source: https://gatrik.esdm.go.id (RUPTL 2025-2034; copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/ruptl/ruptl.txt`.
- **[D6]** "Tabel C1.3. Pembangkit Tenaga Listrik Eksisting"  
  Source: https://gatrik.esdm.go.id (RUPTL 2025-2034; copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/ruptl/ruptl.txt`.
- **[D7]** "kV melayani kota/daerah yang berlokasi di kepulauan yaitu Kabupaten Kepulauan Sitaro, Kepulauan Sangihe, dan Kepulauan Talaud"  
  Source: https://gatrik.esdm.go.id (RUPTL 2025-2034; copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/ruptl/ruptl.txt`.
- **[D8]** "Saat ini, terdapat PLTD sebanyak 5.270 unit dengan kapasitas total 3,48 GW"  
  Source: https://gatrik.esdm.go.id (RUPTL 2025-2034; copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/ruptl/ruptl.txt`.
- **[D9]** "dengan konsumsi bahan bakar di atas 0,274 liter/kWh"  
  Source: https://gatrik.esdm.go.id (RUPTL 2025-2034; copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/ruptl/ruptl.txt`.
- **[D10]** "Tabel 3.9 Daftar Pembangkit Program Dedieselisasi Tahap I"  
  Source: https://gatrik.esdm.go.id (RUPTL 2025-2034; copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/ruptl/ruptl.txt`.
- **[D11]** "b.2.4 Anambas 2.677 20,00"  
  Source: https://jdih.esdm.go.id/storage/document/Kepmen-esdm-1772-Thn%202018.pdf. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/bpp/kepmen-1772-2018.txt`.
- **[D12]** "BPP Pembangkitan PT PLN (Persero) Tahun 2020 berlaku sampai dengan tanggal 31 Maret 2022."  
  Source: https://jdih.esdm.go.id/dokumen/download?id=Abstrak+Kepmen+ESDM+No.+169.K_HK.02_MEM.M_2021.pdf. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/bpp/kepmen-169-2021-abstrak.txt`.
- **[D13]** "BESARAN ANGKA FAKTOR LOKASI (F)"  
  Source: https://peraturan.bpk.go.id/Download/219946/Perpres%20Nomor%20112%20Tahun%202022.pdf. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/cost/perpres-112-2022.txt`.
- **[D15]** "Night lights do not follow electricity closely enough (weakest year 0.93, growth 0.30). They are not used to stand in for electricity use."  
  Source: cases/energy-transition/web/src/data/checks.json (project check G-T6). Read 2026-11-05. Copy: `cases/energy-transition/web/src/data/checks.json`.
- **[D16]** "WorldPop datasets are licensed under the"  
  Source: https://hub.worldpop.org/project/categories?id=3. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/pop/worldpop-pop.html`.
- **[D17]** "Tidak ada Hak Cipta atas hasil karya berupa:"  
  Source: UU 28/2014 on copyright, Pasal 42 (copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/law/uu28.txt`.
- **[D18]** "segala sesuatu yang dilaksanakan oleh atau atas nama pemerintah, kecuali dinyatakan dilindungi oleh peraturan perundang-undangan"  
  Source: UU 28/2014 on copyright, Pasal 43(b) (copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/law/uu28.txt`.

**Boundaries**

- **[X1]** `` "boundaryLicense": "Creative Commons Attribution 3.0 Intergovernmental Organisations (CC BY 3.0 IGO)" ``  
  Source: https://www.geoboundaries.org/api/current/gbOpen/IDN/ADM2/. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/bound/geoboundaries-idn-adm2.json`.
- **[X2]** "Admin 2: 522 city, district, regency (kota, kabupaten)"  
  Source: https://data.humdata.org/api/3/action/package_show?id=cod-ab-idn. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/bound/hdx-cod-ab-idn.json`.
- **[X3]** `` "The crosswalk lists five geoBoundaries units with no BPS code: lakes, reservoirs and a forest area " ``  
  Source: cases/energy-transition/pipeline/definitions.py (project note A7). Read 2026-11-05. Copy: `cases/energy-transition/pipeline/definitions.py`.
- **[X4]** "The province polygons are the ones the layers use (geoBoundaries ADM1, from OpenStreetMap, ODbL;"  
  Source: cases/energy-transition/pipeline/presentation/geo.py (project note). Read 2026-11-05. Copy: `cases/energy-transition/pipeline/presentation/geo.py`.

**Method and cost**

- **[M1]** "arbitrary weights, thresholds, or classifications applied to each data set"  
  Source: https://documents1.worldbank.org/curated/en/466331592817725242/pdf/Global-Photovoltaic-Power-Potential-by-Country.pdf (copy held since 4 Nov 2026). Read 2026-11-04, re-read 2026-11-05. Copy: `cases/energy-transition/data/raw/sources/ev-2026-11/wb-global-pv-potential-2020.txt`.
- **[M2]** "In this paper, the economic potential is the part of the technical potential for which LCOE ≤ local electricity tariff."  
  Source: https://tethys.pnnl.gov/sites/default/files/publications/Langer_et_al_2023.pdf. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/method/langer-2023-wind.raw.txt`.
- **[M3]** "We report a technical potential of 207–1,994 TWh/year in Indonesia, which could cover more than 50% of 2030 electricity demand on all islands. LCOEs range between 5.8 and 24.5 US¢(2021)/kWh with an economic potential of 16 TWh/year"  
  Source: https://tethys.pnnl.gov/sites/default/files/publications/Langer_et_al_2023.pdf. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/method/langer-2023-wind.raw.txt`.
- **[M5]** "we assume that all wind farms receive 85% of the regional BPP, resulting in a tariff range of 5.37–16.59 US¢(2021)/kWh."  
  Source: https://tethys.pnnl.gov/sites/default/files/publications/Langer_et_al_2023.pdf. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/method/langer-2023-wind.raw.txt`.
- **[M6]** "results highly determined by the different criteria that could have been selected in the study factors, and their corresponding weighting"  
  Source: https://arxiv.org/abs/2007.15351. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/method/arxiv-2007.15351.raw.txt`.
- **[M7]** "We present least-cost electrification strategies on a country-by-country basis for Sub-Saharan Africa."  
  Source: https://iopscience.iop.org/article/10.1088/1748-9326/aa7b29. Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/method/mentis-2017-erl.html`.
- **[M8]** "System-wide aspects are not captured due to an absence of detailed power system modelling"  
  Source: https://ens.dk/media/5064/download (Technology Cost Perspectives in the Indonesian Power Sector, May 2024). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/cost/dea-cost-perspectives-2024.txt`.
- **[M9]** "A uniform Weighted Average Cost of Capital (WACC) of 10% in real terms has been utilised"  
  Source: https://ens.dk/media/5064/download (Technology Cost Perspectives in the Indonesian Power Sector, May 2024). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/cost/dea-cost-perspectives-2024.raw.txt`.
- **[M10]** "FLHs of weather-dependent units represent locations with good resource potential"  
  Source: https://ens.dk/media/5064/download (Technology Cost Perspectives in the Indonesian Power Sector, May 2024). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/cost/dea-cost-perspectives-2024.raw.txt`.
- **[M11]** "VRE technologies can be considered for such replacement options only when coupled to storage units"  
  Source: https://ens.dk/media/5064/download (Technology Cost Perspectives in the Indonesian Power Sector, May 2024). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/cost/dea-cost-perspectives-2024.raw.txt`.
- **[M12]** "Numbers are very site sensitive."  
  Source: https://ens.dk/media/5051/download (Technology Data for the Indonesian Power Sector, February 2021). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/cost/dea-catalogue-2021.txt`.
- **[M13]** "Metode pelaksanaannya menggunakan analisis geospasial, mulai dari pemetaan titik-titik sebaran PLTD eksisting"  
  Source: https://gatrik.esdm.go.id (RUPTL 2025-2034; copy held since 8 Oct 2026). Read 2026-10-08, re-read 2026-11-05. Copy: `docs/energy-transition/research/sources/dl/ruptl/ruptl.txt`.
- **[M15]** "Diversified off-grid hybrid plant combinations such as coupled existing diesel generators / solar PV / electric storage systems could lead to reduced system costs (BPP) on the long run."  
  Source: https://ens.dk/media/5064/download (Technology Cost Perspectives in the Indonesian Power Sector, May 2024). Read 2026-11-05. Copy: `cases/energy/data/research-2026-11/regions/cost/dea-cost-perspectives-2024.raw.txt`.
- **[M16]** "we empirically tested the correctness of the abovementioned thresholds by location analyses of the 10,000+ existing utility-scale PV projects"  
  Source: https://documents1.worldbank.org/curated/en/466331592817725242/pdf/Global-Photovoltaic-Power-Potential-by-Country.pdf (copy held since 4 Nov 2026). Read 2026-11-04, re-read 2026-11-05. Copy: `cases/energy-transition/data/raw/sources/ev-2026-11/wb-global-pv-potential-2020.txt`.
