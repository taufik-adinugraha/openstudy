# Transport model v2: is there data for an ojek ride to the station, and for the buses and angkot of Bodetabek? (checked 1 December 2026)

Research note for the transport case. Brief: `docs/transport/MODEL-V2-DATA-CHECK.md`. Written 1 December 2026. It changes
nothing in the model, the records, the pages or the video, and nothing was committed.

**How to read this note**
- Saved copies are in `cases/transport/data/research-2026-12-01/model-v2/`. Its `manifest.json` gives each file's URL,
  fetch time, sha256 and size. A path in "(file: …)" is relative to that folder.
- A line tagged "saved" (in square brackets) quotes its source exactly, between guillemets. Every such quote was
  checked against its saved copy by `scripts/check_quotes.py` (result under "Checks" at the end). Several quotes on
  one line, separated by "…", are each checked against the same saved copy.
- Text in brackets after an Indonesian quote is our English.
- [our count] is a number computed here by a script from a saved file; the script is named. [our arithmetic] is a sum
  done here.
- UNVERIFIED marks anything not confirmed from a saved copy.
- No Antara page and no Antara copy is used. Three pages that turned out to be Antara copy were deleted; the manifest
  names them.
- No logins or forms; the searches of the transport ministry's legal database are plain links. The largest download is
  JICA's JUTPI 2 annex (13.9 MB). ITDP's report on online-ojek users (30.3 MB) was not downloaded.
- OpenStreetMap: 14 Overpass queries (one list of boundaries, one route query per city or regency), run one at a time
  on overpass-api.de, each waiting for a free slot. Queries and answers are in `overpass/`.

## (a) Verdict

**Yes for an ojek ride to the station, with two values that would have to be assumed.** The transport ministry's fare
decree for Jabodetabek (KP 667/2022: Rp 2,550–2,800 a km, at least Rp 10,200–11,200 for the first 4 km) is still in
force and the model already has motorbike road times, but no source publishes how long riders wait for an ojek or how
far they will ride one to a station. **Poorly for Bodetabek's own buses**: no timetable feed was found for any of the
seven services, OpenStreetMap maps only some of their routes (Trans Tangerang's four corridors and one
corridor each of BisKita Trans Pakuan, Trans Depok and Trans Wibawa Mukti), and only two publish a frequency
(12 minutes in Kabupaten Bekasi; a 30-minute wait for Kabupaten Bogor's first electric bus), so most headways would be
assumed. **Not for angkot**: OpenStreetMap has 113 angkot route relations in Bodetabek, mostly in the two Bogors and on
the Tangerang side and almost none in Depok or Tangerang Selatan; none of its 436 route relations carries a headway,
and no city publishes angkot headways, so an angkot layer would rest on an assumed wait for every route and on where
volunteers happened to map. In short, the ojek ride rests on data except for its wait and its longest ride; the buses
rest mostly, and angkot almost entirely, on assumptions.

**Key counts**

- **Ojek fare in force**: KP 667/2022, zone II (Jabodetabek), set 7 September 2022 and amended only by KP 1001/2022:
  Rp 2,550–2,800 a km; Rp 10,200–11,200 for the first 4 km; the app's fee at most 15%. No later fare decree in the
  ministry's legal database (0 hits for 2025 and 2026).
- **Ojek waits and ride lengths published**: none. Shares only: online ojek carried 25.9%, 12.5% and 27.6% of riders
  to edge-of-region stations on the East, South and West lines (JICA, 2018); ride-hailing carried 24% of first-mile
  trips on the Jakarta–Bogor line (932 riders, 2022) and takes over between 1.2 and 3 km.
- **The model today**: 61% of commuter-weighted trips find no bus or train (walking only, at most 1.44 km).
- **Bodetabek's own buses**: 7 services found running or on trial; timetable feeds found 0; routes on ModaHub 23
  [our arithmetic]; OpenStreetMap relations 15; services that publish a headway 2.
- **Transjabodetabek**: 18 routes in TransJakarta's feed of 20 November 2026 (the model uses the 27 July copy; in the
  new copy 72 of 98 Mikrotrans routes are still a flat 6 minutes).
- **Angkot in OpenStreetMap** (13 areas, each relation once): 178 relations, 102 distinct routes. Jakarta 81 relations
  (70 Mikrotrans); Bodetabek 113 (67 named, 46 by context); of the 97 that do not touch Jakarta, none has stops. Relations of any
  kind with a headway tag: 0 of 436. Last edited in 2026: 146 of the 178.
- **Official angkot route lists**: the ministry's PM 1/2017 (cross-boundary routes, 2017, no frequencies); Tangerang
  Selatan's 16 routes with vehicle counts (2021); Kota Tangerang's 9 Si Benteng routes (2023). Angkot headways
  published by any city: none.

## (b) Findings

### 1. Buses outside Jakarta

#### 1.1 Timetable feeds

- **No timetable feed was found for any bus service of Bodetabek's cities and regencies.** The Mobility Database
  catalogue of 1 December 2026 lists 9 Indonesian entries [our count, rows with country code ID in the saved CSV]. In
  Jabodetabek they are TransJakarta's own feed, three unofficial rail feeds (MRT, LRT Jakarta, LRT Jabodebek) and a
  community feed of Bogor's angkot from 2019, marked inactive.
  - The Bogor angkot entry, its catalogue row in part (name, not official, the creator's address) [saved]: «mdb-1229,gtfs,,ID,West Java,,Bogor Angkots,False,,,,,http://michielbdejong.com/angkots-gtfs.zip» (file: sources/mobilitydatabase-catalog/feeds_v2.csv)
  - The same row's licence and status [saved]: «https://creativecommons.org/share-your-work/public-domain/cc0/,-6.6616,-6.5205,106.7285,106.8651,2025-06-17 02:19:08.130769+00:00,inactive» (file: sources/mobilitydatabase-catalog/feeds_v2.csv)
  - Only the Mobility Database catalogue was checked; Transitland's list was not (UNVERIFIED that it holds nothing more).
- **TransJakarta's feed changed on 20 November 2026; the model uses the copy of 27 July.** The served file is dated
  20 November 2026, still has no `feed_info.txt` and states no licence. It has 241 routes: 98 Mikrotrans, 64 integrated,
  31 BRT, 18 Transjabodetabek, 14 public-housing (Rusun), 13 Royaltrans and 3 tourist routes [our count,
  `scripts/tj_gtfs_counts.py` → `analysis/tj_gtfs_2026-11-20_counts.json`]. The July copy had 240 routes, 18 of them
  Transjabodetabek (`docs/transport/research/public-transport.md`).
  - The 18 Transjabodetabek routes reach Bekasi (B11, B21, B25, B41, B51), Depok (D11, D21, D41), Bogor (P11) and the
    Tangerang side (S11, S21, S22, S61, SH1, SH2, T11, T12, T31) [our count].
  - **Mikrotrans is no longer all at one placeholder frequency.** 72 of the 98 Mikrotrans routes still run every
    6 minutes all day; 21 mix 6 and 20 minutes, 4 run every 20 minutes and 1 mixes 6 and 60 minutes [our count]. The
    plan (D-T4) treats the flat 6 minutes as a placeholder. Whether the new 20-minute values are measured is not
    stated (UNVERIFIED).

#### 1.2 Service by service

| Service | Where | Running on its latest dated record | Routes as data | Frequency published by the operator or city |
|---|---|---|---|---|
| BisKita Trans Pakuan | Kota Bogor | 4 corridors (1, 2, 5, 6), 05:00–21:00, about 49 buses (6 Oct 2025); paused from 1 Jan 2026 while a new one-year contract was signed | OSM: K1 (1 relation), and perhaps corridor 2 mapped as an angkot ("TPK-2"); ModaHub: 5 routes plus 1 feeder | None found |
| BisKita Trans Depok, now "Teman Bus" | Kota Depok | 1 corridor, Terminal Margonda–LRT Harjamukti (30 Apr 2026) | OSM: K1 both ways, and the D10A minibus (4 relations); ModaHub: 1 route; the ministry's MitraDarat app shows the route (app only) | None found |
| Trans Beken and Trans Patriot | Kota Bekasi | Trans Beken launched 10 Feb 2026: 9 buses, 47 stops, 05:00–21:00; fares from 1 Mar 2026 | OSM: none; ModaHub: 2 Trans Beken routes | None found |
| BisKita Trans Wibawa Mukti | Kabupaten Bekasi | Corridor 1, Stasiun Cikarang–LRT Jatimulya, 50 stops, 15 buses (Dec 2024); 7 corridors planned | OSM: corridor 1 both ways (2 relations); ModaHub: 1 route | **About 12 minutes** (Dec 2024) |
| Bus Tegar Beriman; "KaBogor" electric bus trial | Kabupaten Bogor | 2 electric buses, Sentul–Bojonggede, about 12 km, 06:00–19:00, free (17 Dec 2024); a trial of 4 electric buses from 5 Apr 2026 | OSM: none | **A 30-minute wait** (Dec 2024) |
| Bus Tayo (BRT Trans Tangerang) and Si Benteng | Kota Tangerang | 4 BRT corridors of 10 buses each; Si Benteng 80 vehicles on 9 routes; 05:00–19:00; Rp 2,000 (Jun 2023); both running in March 2026 | OSM: BRT K1–K4 both ways (8 relations); Si Benteng none; ModaHub: 4 BRT and 9 Si Benteng routes | None found |
| Kota Tangerang Selatan | — | No bus of the city's own found. Served by TransJakarta: 8 routes from 6 origins; Royaltrans 13 buses on 4 routes; Transjabodetabek 4 routes, 74 buses (Oct 2025) | In TransJakarta's feed | (TransJakarta's feed) |
| Kabupaten Tangerang | — | No regular bus of the regency's own found (search only; UNVERIFIED) | — | — |
| Transjabodetabek | Across the region | 18 routes in TransJakarta's feed of 20 Nov 2026 | TransJakarta's feed (no licence stated) | In the feed |
| JR Connexion | Housing estates to Jakarta | No 2026 route list or timetable found | OSM: none | None found |

**Licences.** OpenStreetMap: ODbL. TransJakarta's feed: none stated (computed from, never republished, as the plan
says). The city and regency pages: none stated; they name corridors and end points, not stop lists. ModaHub: unknown
(section 1.3). The ministry's MitraDarat app shows Teman Bus routes and live positions, but only inside the app.

The quotes behind the table:

- **BisKita Trans Pakuan.**
  - Four corridors back in service [saved]: «Saat ini, total koridor Biskita yang sudah kembali operasional yaitu koridor 1, 2, 5 dan 6.» [Now the Biskita corridors back in operation are corridors 1, 2, 5 and 6.] (file: sources/buses-bogor/kotabogor_koridor_5_6_kembali.txt)
  - Date, hours and fleet [saved]: «Senin (6/10/2025)» … «Akan melayani sejak pukul 05.00 WIB sampai dengan pukul 21.00 WIB» … «sekitar 49 bis» (file: sources/buses-bogor/kotabogor_koridor_5_6_kembali.txt)
  - The pause of January 2026 [saved]: «mulai 1 Januari 2026 hingga waktu yang belum ditentukan» [from 1 January 2026 until a date not yet set] (file: sources/buses-bogor/kotabogor_dishub_pastikan_biskita_kembali.txt)
  - Why: a contract of one budget year [saved]: «Pengadaan tersebut dilakukan selama satu tahun anggaran dan akan berakhir pada setiap 31 Desember» (file: sources/buses-bogor/kotabogor_dishub_pastikan_biskita_kembali.txt)
  - Fare, and the date of that statement [saved]: «tarif yang sama sebesar Rp 4.000» … «Jumat (2/1/2026)» (file: sources/buses-bogor/kotabogor_dishub_pastikan_biskita_kembali.txt)
  - The two corridors still planned, as defined in 2022 [saved]: «Dimana trayek yang dilayani pada koridor 3 adalah Terminal Bubulak - Sukasari/Lawang Gintung. Sedangkan koridor 4 melayani Ciawi - Pomad/Ciparigi.» (file: sources/buses-bogor/kotabogor_bts_koridor_3_4.txt)
  - Source: Kota Bogor's government site, 6 October 2025, 2 January 2026 and 28 November 2022. Whether service resumed
    after 2 January 2026 is not on a saved official page; ModaHub lists it running (section 1.3).
- **BisKita Trans Depok.**
  - One corridor [saved]: «saat ini layanan BISKITA Trans Depok masih melayani satu koridor, yakni rute Terminal Margonda menuju Stasiun LRT Harjamukti» (file: sources/buses-depok/depok_tambah_koridor_biskita.txt)
  - Renamed and tracked in the ministry's app [saved]: «Seiring perubahan layanan BisKita Trans Depok menjadi Teman Bus, masyarakat kini dapat memantau layanan tersebut melalui menu Teman Bus di aplikasi MitraDarat.» (file: sources/buses-depok/depok_teman_bus_mitradarat.txt)
  - Source: Kota Depok's government news site, 30 April 2026 and 28 January 2026.
- **Trans Beken, Kota Bekasi.**
  - Fleet, stops and hours [saved]: «Trans Beken dioperasikan dengan sembilan armada, delapan unit operasional dan satu cadangan, melayani 47 titik pemberhentian dengan jam operasional pukul 05.00 hingga 21.00 WIB» (file: sources/buses-bekasi/metrotv_tolak_transbeken_angkot.txt)
  - Launch [saved]: «bertepatan dengan peresmian Trans Beken di Stadion Patriot Candrabhaga» (file: sources/buses-bekasi/metrotv_tolak_transbeken_angkot.txt)
  - Fares [saved]: «Bus Trans Bekasi Keren (Beken) akan mulai berbayar pada 1 Maret 2026 mendatang.» (file: sources/buses-bekasi/metrotv_transbeken_tak_gratis_20260301.txt)
  - Source: Metro TV's own reports of 12 February 2026 (no Antara credit). Trans Patriot is named there beside Trans
    Beken; its routes are not given.
- **BisKita Trans Wibawa Mukti, Kabupaten Bekasi.**
  - Route and stops [saved]: «dengan rute dari Stasiun KRL Cikarang menuju Stasiun LRT Jabodebek Jati Mulya» … «pemberhentian bus sejumlah 50» (file: sources/buses-bekasi/kontan_biskita_kab_bekasi_rute_jadwal.txt)
  - Headway, round trip and fleet [saved]: «Headway atau jarak kendaraan berkisar 12 menit, dan waktu tempuh pulang pergi 163 menit, serta jumlah armada 15 unit.» (file: sources/buses-bekasi/kontan_biskita_kab_bekasi_rute_jadwal.txt)
  - Plan [saved]: «BISKITA Trans Wibawa Mukti terdiri dari tujuh koridor.» (file: sources/buses-bekasi/kontan_biskita_kab_bekasi_rute_jadwal.txt)
  - Source: Kontan, 3 December 2024, which says it draws on the government's news portal [saved]: «Melansir Infopublik.id» (file: sources/buses-bekasi/kontan_biskita_kab_bekasi_rute_jadwal.txt)
- **Kabupaten Bogor.**
  - The first electric bus and its wait [saved]: «dengan kapasitas penumpang sebanyak 28 orang dengan waktu tunggu 30 menit» [28 passengers, with a waiting time of 30 minutes] (file: sources/buses-kab-bogor/setda_bus_listrik_sentul_bojonggede.txt)
  - Date and fleet [saved]: «pada Selasa (17/12/24)» … «Ada dua unit bus listrik» (file: sources/buses-kab-bogor/setda_bus_listrik_sentul_bojonggede.txt)
  - The 2026 trial [saved]: «Saat ini kami memulai uji coba dengan empat unit bus yang 100 persen elektrik dan gratis bagi masyarakat.» (file: sources/buses-kab-bogor/setda_bus_listrik_gratis_2026.txt)
  - Its date [saved]: «Minggu, (5/4/2026)» (file: sources/buses-kab-bogor/setda_bus_listrik_gratis_2026.txt)
  - Source: Kabupaten Bogor's regional secretariat site. Whether the 2026 trial became a permanent service is not
    known (UNVERIFIED). The ministry's Cibinong–Puncak bus was reported postponed in January 2025 (UNVERIFIED: the
    reports found were Antara or refused scripts).
- **Kota Tangerang.**
  - BRT corridors [saved]: «Bus Tayo memiliki empat koridor dengan 10 unit disetiap koridornya.» (file: sources/buses-tangerang/tangerangkota_hanya_rp2ribu.txt)
  - Si Benteng [saved]: «Si Benteng, kata Edi memiliki 80 unit dengan sembilan rute dengan empat warna.» (file: sources/buses-tangerang/tangerangkota_hanya_rp2ribu.txt)
  - Hours [saved]: «Setiap hari beroperasi mulai dari 05.00 hingga 19.00 WIB.» (file: sources/buses-tangerang/tangerangkota_hanya_rp2ribu.txt)
  - Running in 2026: flood diversions on «Minggu (8/3/26)» [saved] named BRT corridor 3 and Si Benteng routes A, C, E and H (file: sources/buses-tangerang/tangerangkota_banjir_pengalihan_tayo_sibenteng.txt)
  - Source: Kota Tangerang's government site, 7 June 2023 and 8 March 2026. A later count of 11 Si Benteng routes
    (September 2025) was seen only in a search summary (UNVERIFIED).
- **Kota Tangerang Selatan.**
  - [saved]: «Saat ini, Kota Tangsel dilayani delapan rute dengan enam titik origin layanan Transjakarta.» (file: sources/buses-tangsel/jawapos_tangsel_usul_transjabodetabek.txt)
  - [saved]: «Untuk layanan Royaltrans, tersedia 13 bus yang beroperasi di empat rute.» (file: sources/buses-tangsel/jawapos_tangsel_usul_transjabodetabek.txt)
  - [saved]: «untuk Transjabodetabek terdapat empat rute dengan total 74 bus» (file: sources/buses-tangsel/jawapos_tangsel_usul_transjabodetabek.txt)
  - Source: Jawa Pos, 30 October 2025.
- **The ministry's own sites.** The Teman Bus address (temanbus.com) now forwards to an unrelated parking company's
  site, and the Jabodetabek transport agency's site (bptj.dephub.go.id) did not resolve on 1 December 2026 [observed
  with curl; not a saved copy]. A report that the ministry's buy-the-service programme reaches only five cities in 2026,
  Bekasi and Depok among them (Bisnis, 17 April 2026), could not be saved: the site refused scripts (UNVERIFIED).
- **JR Connexion.** Only a 2024 plan to add routes for 117 housing estates over 2024–2026 was found, in search
  summaries (UNVERIFIED). No current route list or timetable was found.

#### 1.3 ModaHub, a community site with Bodetabek routes and schedules

- **What it is.** An independent site listing routes, stops, hours, fares and departure intervals across Indonesia
  [saved]: «ModaHub adalah proyek independen dan tidak berafiliasi dengan, atau didukung oleh, operator transportasi mana pun.» (file: sources/modahub/index-BceOc71i.js.txt)
- **Jabodetabek** [saved]: «418 rute di Jabodetabek» (file: sources/modahub/rute_jabodetabek.txt)
- **Bodetabek's own buses on it**, each group with its route count:
  - [saved]: «Biskita Trans Pakuan (5 rute)» (file: sources/modahub/rute_jabodetabek.txt)
  - [saved]: «Biskita Trans Depok (1 rute)» (file: sources/modahub/rute_jabodetabek.txt)
  - [saved]: «Biskita Trans Wibawa Mukti (1 rute)» (file: sources/modahub/rute_jabodetabek.txt)
  - [saved]: «BRT Trans Tangerang (4 rute)» (file: sources/modahub/rute_jabodetabek.txt)
  - [saved]: «Trans Beken (2 rute)» (file: sources/modahub/rute_jabodetabek.txt)
  - [saved]: «Si Benteng (9 rute)» (file: sources/modahub/rute_jabodetabek.txt)
- **Angkot on it**: Kota Bogor 30, Tangerang 8, Depok 1, and none for the other cities.
  - [saved]: «Angkot Bogor (30 rute)» (file: sources/modahub/rute_jabodetabek.txt)
  - [saved]: «Angkot Tangerang (8 rute)» (file: sources/modahub/rute_jabodetabek.txt)
  - [saved]: «Dishub Depok (1 rute)» (file: sources/modahub/rute_jabodetabek.txt)
- **Its intervals are its own schedule, partly estimated.**
  - BisKita K1 [saved]: «keberangkatan setiap 15 menit» … «Menurut jadwal di ModaHub; periksa juga informasi resmi operator.» [departures every 15 minutes … by ModaHub's schedule; also check the operator's official information] (file: sources/modahub/route_tpk1.txt)
  - Depok K1 [saved]: «keberangkatan setiap 15–20 menit» (file: sources/modahub/route_depok_k1.txt)
  - Bogor angkot 01, with its sources [saved]: «keberangkatan setiap 20 menit» … «Berdasarkan: lovelybogor.com (Nov 2025) · OpenStreetMap» (file: sources/modahub/route_angkot_bogor_01.txt)
  - Si Benteng AP.1B, with its sources [saved]: «keberangkatan setiap 20 menit» … «Berdasarkan: Forum Diskusi Transportasi Jakarta (Transport for Jakarta) · OpenStreetMap · MitraDarat (Nov, 2026)» (file: sources/modahub/route_sibenteng_ap1b.txt)
  - Its own warning, in its trip planner's text [saved]: «sebagian angkot dan bus daerah memakai perkiraan frekuensi, dan kemacetan tidak dihitung» [some angkot and regional buses use estimated frequencies, and congestion is not counted] (file: sources/modahub/index-BceOc71i.js.txt)
- **Licence: UNVERIFIED.** Its attribution page is drawn by script and its text was not readable without running the
  page; its data service sits behind a browser check, which was not used. Before any use, the owner would need its
  terms, or to ask.

### 2. Angkot

#### 2.1 OpenStreetMap in the 13 cities and regencies

- **How it was counted.** One Overpass query for each of BPS's 13 cities and regencies (their OpenStreetMap boundary
  relations are listed in `overpass/r00_admin5_boundaries.json`) took every route relation tagged `route=bus`,
  `minibus` or `share_taxi` with at least one member inside the area, and kept its tags, version, last-edit time,
  members by role and drawn length. The data are OpenStreetMap's as of 1 December 2026, 06:48–07:28 UTC (ODbL).
- **How each relation was classed** (rules in the header of `scripts/osm_routes_summary.py`, applied to the words in
  its name, network, operator and ref): Mikrotrans (Jakarta's integrated angkot); named angkot (a word such as
  "angkot", "angkutan kota", "mikrolet" or "KWK", or the tag `route=share_taxi` or `minibus`); Si Benteng; the cities'
  and the ministry's buses; TransJakarta; JR Connexion; other buses (operators such as Mayasari, or estate shuttles
  such as BSD Link); and **angkot by context**: relations whose only operator is a city or regency, with a local route
  number, for example "05 Ciampea", Terminal Laladon–Ciampea, or "D16A", Serpong–Prumpung. They are angkot by their
  numbers and terminals, though no tag says so, and are counted apart. The rules were changed three times after the
  first answers were read, each time because a relation had been read wrongly: "kampus" was dropped from the bus
  words (it named an angkot, "17 Kampus Dalam"), Mikrotrans was tested first (OpenStreetMap tags it
  `network=Transjakarta`), and the by-context class was added. Every relation and its class is in
  `analysis/osm_routes_all.csv`.
- **Counts by class.** A relation crossing a boundary counts in each area it touches, and once in the region rows.
  "Distinct routes" counts each (network or operator, ref) pair once, so two directions make one route; a route whose
  ref is written two ways counts twice.

| Area | All | Angkot, named (of which Mikrotrans; Si Benteng) | Angkot by context | Distinct angkot routes (named + by context) | City and BTS buses | TransJakarta | JR Connexion | Other buses | Unclear |
|---|---|---|---|---|---|---|---|---|---|
| Jakarta Selatan | 156 | 18 (15; 0) | 2 | 12 + 1 | 0 | 134 | 0 | 0 | 2 |
| Jakarta Timur | 134 | 36 (35; 0) | 0 | 19 + 0 | 2 | 95 | 0 | 1 | 0 |
| Jakarta Pusat | 139 | 23 (23; 0) | 0 | 14 + 0 | 0 | 116 | 0 | 0 | 0 |
| Jakarta Barat | 64 | 17 (15; 0) | 0 | 9 + 0 | 0 | 47 | 0 | 0 | 0 |
| Jakarta Utara | 65 | 21 (18; 0) | 0 | 13 + 0 | 0 | 44 | 0 | 0 | 0 |
| Kota Bogor | 40 | 21 (0; 0) | 18 | 14 + 9 | 1 | 0 | 0 | 0 | 0 |
| Kabupaten Bogor | 59 | 11 (0; 0) | 46 | 8 + 24 | 2 | 0 | 0 | 0 | 0 |
| Kota Depok | 28 | 5 (4; 0) | 4 | 3 + 2 | 4 | 13 | 0 | 0 | 2 |
| Kota Tangerang | 35 | 12 (0; 0) | 0 | 6 + 0 | 8 | 10 | 0 | 5 | 0 |
| Kabupaten Tangerang | 38 | 22 (0; 0) | 2 | 11 + 2 | 2 | 3 | 0 | 9 | 0 |
| Kota Tangerang Selatan | 38 | 2 (0; 0) | 10 | 2 + 6 | 0 | 17 | 0 | 9 | 0 |
| Kota Bekasi | 27 | 11 (3; 0) | 0 | 8 + 0 | 2 | 13 | 0 | 1 | 0 |
| Kabupaten Bekasi | 9 | 4 (0; 0) | 0 | 4 + 0 | 2 | 3 | 0 | 0 | 0 |
| Jakarta (5 cities), each relation once | 312 | 79 (70; 0) | 2 | 45 + 1 | 2 | 226 | 0 | 1 | 2 |
| Bodetabek (8 cities and regencies), each relation once | 192 | 67 (7; 0) | 46 | 42 + 24 | 15 | 47 | 0 | 15 | 2 |
| All 13, each relation once | 436 | 132 (70; 0) | 46 | 78 + 24 | 15 | 226 | 0 | 15 | 2 |

- **Tagging and dates of the angkot relations** (named and by context, Mikrotrans and Si Benteng included):

| Area | Angkot relations | route=share_taxi or minibus | With PTv2 tag | With stop members | With an interval (headway) tag | With opening hours | With a fare tag | Median length (km) | Under 1 km | Last edited, by year |
|---|---|---|---|---|---|---|---|---|---|---|
| Jakarta Selatan | 20 | 0 | 14 | 3 | 0 | 14 | 14 | 11.7 | 1 | 2024: 3, 2025: 3, 2026: 14 |
| Jakarta Timur | 36 | 1 | 31 | 13 | 0 | 31 | 31 | 11.6 | 0 | 2024: 10, 2025: 8, 2026: 18 |
| Jakarta Pusat | 23 | 0 | 23 | 13 | 0 | 21 | 23 | 12.2 | 0 | 2026: 23 |
| Jakarta Barat | 17 | 0 | 17 | 7 | 0 | 16 | 15 | 12.2 | 0 | 2024: 1, 2026: 16 |
| Jakarta Utara | 21 | 1 | 18 | 8 | 0 | 18 | 16 | 14.1 | 0 | 2024: 3, 2025: 1, 2026: 17 |
| Kota Bogor | 39 | 0 | 0 | 0 | 0 | 0 | 0 | 10.9 | 0 | 2026: 39 |
| Kabupaten Bogor | 57 | 4 | 6 | 0 | 0 | 2 | 0 | 12.9 | 0 | 2026: 57 |
| Kota Depok | 9 | 1 | 4 | 2 | 0 | 4 | 4 | 13.6 | 0 | 2024: 2, 2025: 3, 2026: 4 |
| Kota Tangerang | 12 | 0 | 12 | 0 | 0 | 12 | 0 | 17.4 | 0 | 2026: 12 |
| Kabupaten Tangerang | 24 | 0 | 22 | 0 | 0 | 22 | 0 | 17.2 | 0 | 2024: 2, 2026: 22 |
| Kota Tangerang Selatan | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 13.5 | 0 | 2024: 1, 2026: 11 |
| Kota Bekasi | 11 | 8 | 7 | 3 | 0 | 3 | 3 | 6.3 | 0 | 2024: 1, 2025: 2, 2026: 8 |
| Kabupaten Bekasi | 4 | 2 | 0 | 0 | 0 | 0 | 0 | 10.1 | 0 | 2025: 1, 2026: 3 |
| Jakarta (5 cities), each relation once | 81 | 2 | 69 | 27 | 0 | 67 | 65 | 12.0 | 1 | 2024: 16, 2025: 11, 2026: 54 |
| Bodetabek (8 cities and regencies), each relation once | 113 | 9 | 37 | 5 | 0 | 33 | 7 | 12.9 | 0 | 2024: 6, 2025: 6, 2026: 101 |
| All 13, each relation once | 178 | 10 | 95 | 27 | 0 | 89 | 65 | 12.2 | 1 | 2024: 18, 2025: 14, 2026: 146 |

- **What the counts say.**
  - **Jakarta**: most relations are TransJakarta's. Its angkot are mostly Mikrotrans (70 relations, 36 of the feed's
    98 route numbers [our count, `analysis/osm_extra.json`]), which TransJakarta's feed already carries.
  - **Bodetabek**: 113 angkot relations, 97 of which do not touch Jakarta [our count]. They sit in two clusters.
    73 touch one of the two Bogors, 46 of them only "by context" (mostly Kabupaten Bogor's numbered routes from
    Laladon and Parung) [our count]. The Tangerang side has the "Angkutan Tangerang" network (A, B, E and F routes,
    13 in all). Kota Bekasi has about five routes (K02A, K11A, K11B, K39, K43); Kabupaten Bekasi two of its own;
    Kota Depok and Kota Tangerang Selatan almost none of their own.
  - **Against the lists that exist.**
    - Kota Bogor: ModaHub lists 30 city angkot routes (its page for route 01 credits a blog and OpenStreetMap,
      November 2025). OpenStreetMap has 11 numbered city routes there, 01 to 12 without 03 [our count], and some
      numbers name different routes in the two lists. Number 02 in OpenStreetMap [saved]: «Sukasari–Bubulak» (file: overpass/r08_routes_kota-bogor.json)
    - Number 02 in ModaHub's list [saved]: «02 Warung Nangka – Lawang Saketeng /Bogor Trade Mall» (file: sources/modahub/rute_jabodetabek.txt)
    - So even the mapped routes may not be today's network.
    - The Tangerang side: ModaHub's 8 "Angkot Tangerang" routes carry the same codes and ends as OpenStreetMap's, so
      they are probably the same data (an inference). OpenStreetMap [saved]: «Angkot A01A: Terminal Cimone → Daon» (file: overpass/r11_routes_kab-tangerang.json)
    - ModaHub [saved]: «A01A Terminal Cimone – Daon» (file: sources/modahub/rute_jabodetabek.txt)
    - Tangerang Selatan: its official list has 16 routes (2021); OpenStreetMap has 2 with the city as operator, D16A
      (Serpong–Prumpung) and D20 (Serpong–Cicangkal) [our count].
    - Kota Tangerang: Si Benteng (9 routes in 2023) is not mapped at all.
  - **Tagging**: of the 97 Bodetabek-only angkot relations, 89 are tagged `route=bus` and 8 `route=share_taxi`; none
    has stop members and none has an interval tag [our count]. Not one of the 436 relations counted, of any kind,
    carries an `interval` (headway) tag; 298 carry opening hours [our count]. The paths are drawn; the stops and
    frequencies are not.
  - **Dates**: 146 of the 178 angkot relations were last edited in 2026, and 92 of the 97 Bodetabek-only ones. The
    query gives each relation's last edit, not its creation; the low version numbers (median 3 in Kota Bogor
    [our count]) suggest recent work rather than a long-kept map (an inference).
  - **Bodetabek's own buses in OpenStreetMap**: Trans Tangerang's BRT K1–K4 (8 relations, both directions); BisKita
    Trans Depok K1 and its D10A minibus (4); Trans Wibawa Mukti corridor 1 (2); BisKita Trans Pakuan K1 (1), and
    perhaps its corridor 2, mapped as a Bogor angkot with ref "TPK-2" and BisKita K2's two ends (Terminal Ciawi–Terminal
    Bubulak); none for Trans Beken, Trans Patriot, Si Benteng, Kabupaten Bogor's electric bus or JR Connexion [our
    count, `analysis/osm_services.json`].
- **Context from the OpenStreetMap wiki.** `route=share_taxi` is meant for services without fixed timetables, and
  Jakarta's own page notes the gap in route relations:
  - [saved]: «This tag is used on relations which map the route of a share taxi service (jitneys, dollar vans).» (file: sources/osm-wiki/tag_route_share_taxi.txt)
  - [saved]: «Many bus stops are mapped but the route relation is missing.» (file: sources/osm-wiki/bus_routes_in_jakarta.txt)

#### 2.2 Official route lists

- **The ministry's route plan for Jabodetabek, PM 1/2017**, lists cross-boundary routes: main routes and feeder routes,
  each with a code, its path, its length and the fleet it needs. It gives no timetable or frequency. It is a scan, from
  January 2017.
  - [saved]: «NOMOR PM 1 TAHUN 2017» (file: sources/pm1-2017/text.txt)
  - [saved]: «TANGGAL: 6 JANUARI 2017» (file: sources/pm1-2017/text.txt)
  - The two lists [saved]: «JARINGAN TRAYEK UTAMA» … «JARINGAN TRAYEK PENGUMPAN (FEEDER)» (file: sources/pm1-2017/text.txt)
  - One feeder row, as read by OCR of PDF page 40 [saved]: «DH 03 Terminal Depok - Kampung Rambutan Terminal Depok - Cimanggis - Cisalak - Kampung Rambutan 19,1 91» (file: sources/pm1-2017/ocr_pdf_page40.txt)
  - The last two columns are headed "Panjang Lintasan (Km)" and "Kebutuhan Armada" (length in km; fleet needed). This
    was read from the page image: neither the scan's text layer nor the OCR carries the header row, so it is not
    script-checked.
  - Fleet is set from an expected frequency, which the plan does not print [saved]: «frekuensi pelayanan per satuan waktu yang diharapkan» (file: sources/pm1-2017/text.txt)
  - Each city sets the routes inside its own borders; PM 1/2017 does not list them.
- **BPTJ's book of figures for 2021** counts the routes it licensed, month by month, without paths or frequencies. In
  December 2021: 96 regular and 52 premium cross-boundary urban routes, and 43 housing-estate services, the category
  of JR Connexion (read from Table A.5.1.01 on PDF page 53; the text layer scatters the numbers).
  - Row labels [saved]: «Angkutan Perkotaan Jabodetabek Reguler» … «Angkutan Perkotaan Jabodetabek Premium» … «Angkutan Permukiman Jabodetabek» (file: sources/bptj-dalam-angka-2021/text.txt)
- **Kota Tangerang Selatan** publishes its angkot routes with the number of vehicles on each, for 2021: 16 routes
  [our count of rows], licensed Creative Commons Attribution.
  - First row [saved]: «CIPUTAT - LEMBAH BUKIT PP;31» (file: sources/angkot-official-lists/tangsel_jumlah_trayek_2021.csv)
  - Licence [saved]: «Creative Commons Attribution» (file: sources/angkot-official-lists/tangsel_opendata_trayek_2021.html)
- **Kota Tangerang** names its 9 Si Benteng routes on its own site (June 2023; section 1.2).
- **Kota Bogor, Kota Depok, Kota Bekasi and the three regencies**: no official list of angkot routes was found online.
  ModaHub's 30 Bogor routes rest on a local blog and OpenStreetMap (section 1.3). Jakarta's open-data route list
  (data.jakarta.go.id) did not answer on 1 December 2026 (UNVERIFIED).

#### 2.3 Frequencies

- **No city or regency publishes angkot headways.** None was found for any of the eight Bodetabek cities and regencies.
- **ModaHub's intervals** (20 minutes for Bogor angkot 01 and for Si Benteng) are its own schedule, and it says some are
  estimates (section 1.3).
- **TransJakarta's feed** gives Jakarta's Mikrotrans a flat 6 minutes on 72 of its 98 routes (section 1.1).
- **Single-route field studies** that measured an angkot headway exist for Bogor (for example the Salabenda–Pasar Anyar
  route), seen only in search summaries; both journal sites refused scripts (UNVERIFIED).
- **The ministry's 2002 technical guideline** for urban routes (SK.687/AJ.206/DRJD/2002), which studies cite for
  headway standards, is not in the ministry's legal database and was not found in an official copy (UNVERIFIED).
  - Search by number 687 and year 2002 [saved]: «Terdapat 0 data» (file: sources/jdih-searches/search_nomor_687_2002.txt)
- An angkot wait would therefore be an assumption for every city, except where an operator states one (Trans Wibawa
  Mukti, 12 minutes; Kabupaten Bogor's electric bus, 30 minutes), and those are buses, not angkot.

#### 2.4 Fares

- **Fares are set by local decree, and only one statement of one was saved.** Kabupaten Bogor's transport office,
  6 September 2022 [saved]: «Kenaikan tarif angkutan umum di Kabupaten Bogor maksimal sebesar Rp2.000,- sebagaimana telah tertuang dalam Keputusan Bupati Bogor Nomor 551.2/264/Kpts/Per-UU/2022 tentang Tarif Angkutan Penumpang Umum.» [fares rose by at most Rp 2,000, under the regent's decree 551.2/264/Kpts/Per-UU/2022] (file: sources/angkot-fares/dishub_kabbogor_kenaikan_tarif.txt)
  - The decree's own file did not download (its link served a web page), so the fares themselves are not saved.
- **ModaHub's fares**: Rp 5,000 for Bogor's angkot; for Tangerang's, an estimate.
  - [saved]: «01 Cipinang Gading – Perumahan Yasmin – tarif Rp 5.000» (file: sources/modahub/rute_jabodetabek.txt)
  - [saved]: «A01A Terminal Cimone – Daon – tarif Rp10.000 (perkiraan)» [estimate] (file: sources/modahub/rute_jabodetabek.txt)
- Kota Bogor's 2022 fare decree (SK Wali Kota 551.2/KEP.280-DISHUB/2022) was seen only in a search summary
  (UNVERIFIED).

### 3. Ojek to the station

#### 3.1 The fare in force: KP 667/2022, amended by KP 1001/2022

- **The decree in force** is the transport minister's decree KP 667 of 2022, set on 7 September 2022. The ministry's
  legal database lists it as in force, amended once, by KP 1001/2022.
  - Effective [saved]: «7 September 2022 s.d Dicabut» [7 September 2022 until revoked] (file: sources/kp667-2022/jdih_detail.txt)
  - Status [saved]: «Status Berlaku» [in force] (file: sources/kp667-2022/jdih_detail.txt)
  - Amended by [saved]: «Perubahan Atas Keputusan Menteri Perhubungan Nomor KP 667 Tahun 2022» (file: sources/kp667-2022/jdih_detail.txt)
- **Zone II is Jabodetabek** [saved]: «Zona II meliputi wilayah Jakarta, Bogor, Depok, Tangerang, dan Bekasi» (file: sources/kp667-2022/text.txt)
- **Per km**:
  - [saved]: «Biaya jasa batas bawah sebesar Rp 2.550/km» [lower bound Rp 2,550 a km] (file: sources/kp667-2022/text.txt)
  - [saved]: «Biaya jasa batas atas sebesar Rp 2.800/km» [upper bound Rp 2,800 a km] (file: sources/kp667-2022/text.txt)
- **Minimum fare** (the OCR in the decree's text layer splits "11.200" as "11. 200"):
  - [saved]: «Biaya jasa minimal dengan rentang biaya jasa antara Rp 10.200 s.d Rp 11. 200» [minimum between Rp 10,200 and Rp 11,200] (file: sources/kp667-2022/text.txt)
  - It covers the first 4 km [saved]: «biaya jasa minimal yang harus dibayarkan oleh penumpang untuk jarak tempuh pertama 4 (empat) kilometer» (file: sources/kp667-2022/text.txt)
- **The app's fee** [saved]: «biaya sewa penggunaan aplikasi paling tinggi 15% (lima belas persen)» (file: sources/kp667-2022/text.txt)
- **KP 1001/2022** (set 22 November 2022) only rewrote that fee clause, adding a driver-welfare fee; the fare annex is
  unchanged.
  - Set [saved]: «Tanggal Penetapan 22 November 2022» (file: sources/kp1001-2022/jdih_detail.txt)
  - What it changed [saved]: «Ketentuan Diktum KEDELAPAN diubah» … «kesejahteraan mitra pengemudi paling tinggi 5% (lima persen)» (file: sources/kp1001-2022/text.txt)
- **No later fare decree.** The legal database has no decree from 2025 or 2026 with "aplikasi" or "sepeda motor" in its
  title, and none numbered 532 in 2026. The same search on 2022 finds 6 decrees, including KP 667 and KP 1001, so the
  search works.
  - 2026, "aplikasi" [saved]: «Terdapat 0 data» (file: sources/jdih-searches/search_aplikasi_2026.txt)
  - 2025, "aplikasi" [saved]: «Terdapat 0 data» (file: sources/jdih-searches/search_aplikasi_2025.txt)
  - 2026, "sepeda motor" [saved]: «Terdapat 0 data» (file: sources/jdih-searches/search_sepeda_motor_2026.txt)
  - 2026, number 532 [saved]: «Terdapat 0 data» (file: sources/jdih-searches/search_nomor_532_2026.txt)
  - 2022, "aplikasi" (the control) [saved]: «Terdapat 6 data» (file: sources/jdih-searches/search_aplikasi_2022_control.txt)
- **The 2026 change was the platform's cut, not the fare band.**
  - [saved]: «Menteri Perhubungan (Menhub) Dudy Purwagandi mengkonfirmasi bahwa aturan pemotongan maksimal 8% bagi pengemudi ojek online (ojol) sudah terbit dan mulai berlaku sejak 1 Juli 2026.» (file: sources/ojek-2026-news/kontan_komisi8_terbit.txt)
  - Its date [saved]: «kata Dudy di Istana Kepresidenan, Rabu (8/7/2026)» (file: sources/ojek-2026-news/kontan_komisi8_terbit.txt)
  - A decree number appears only in a company's statement [saved]: «menyusul diterbitkannya Keputusan Menteri Perhubungan Nomor KP-PHB 532 Tahun 2026» (file: sources/ojek-2026-news/katadata_komisi8_celah.txt)
  - Sources: Kontan, 8 July 2026; Katadata, 27 July 2026. That decree is not in the legal database (above), so its
    text is UNVERIFIED.
- **What riders pay may differ from the band.** A drivers' association reported that apps cut trip fares and raised the
  service and app fees charged to riders [saved]: «adanya dugaan penurunan tarif perjalanan secara sepihak yang diikuti peningkatan berbagai komponen biaya layanan maupun biaya aplikasi yang dibebankan kepada konsumen» (file: sources/ojek-2026-news/katadata_komisi8_celah.txt)
- **The model already uses this band** for its motorbike-taxi cost line (amendment A1; `acc_common.OJEK`). Amendment A1
  left the platform's passenger fee out as unverified; it is still not in any saved regulation.

#### 3.2 Waiting and pickup times

- **No published average wait or pickup time for an ojek in Jabodetabek was found.**
- The only figure is relative, from Gojek, about its queue at stations [saved]: «This feature has reduced average waiting time by 40%» (file: sources/ojek-access-studies/gojek_blog_integrasi_transportasi_umum.txt)
- An ojek wait would be an assumption.

#### 3.3 How far riders take an ojek to a station

- **JICA, JUTPI 2 (survey of 2018), already in the records.** At the stations surveyed on the region's edge, the
  survey's text says most riders reached the station by online ojek at the East line's local stations and on the West
  line's commuter stations. Its figure gives online ojek 25.9% on the East line (after taxis, 30.4%), 12.5% on the
  South line and 27.6% on the West line, the largest share there (read from the figure on printed page 122, PDF page
  168).
  - [saved]: «most of the passengers ride online motorcycle taxi in East Line – Local Railway and West Line – Commuterline» (file: sources/jutpi2-annex02/text.txt)
  - The West line's stations [saved]: «Surveyed stations are Maja, Citeras, and Rangkas Bitung Stations.» (file: sources/jutpi2-annex02/text.txt)
  - The labels [saved]: «Online Motorcycle Taxi 25.9%» … «Online Motorcycle Taxi 12.5%» … «Online Motorcycle Taxi 27.6%» (file: sources/jutpi2-annex02/text.txt)
  - Bus terminals too [saved]: «Online motorcycle taxi and small/medium bus hold the largest share for access mode to the bus terminal» (file: sources/jutpi2-annex02/text.txt)
  - These are shares of riders at edge-of-region and long-distance stations, not commuter stations in the core, and
    they give no distance.
- **A survey of 932 riders at the 24 stations of the Jakarta–Bogor line (June–August 2022).** Ride-hailing (motorbike
  and car, online and street, not split) was the second way to reach the station, after private vehicles; it takes
  over between 1.2 and 3 km; walking stops at about 600 m. It gives distance bands, not a distribution of ojek rides.
  - [saved]: «In first-mile travel (Figure 2), the survey shows that private vehicles are the dominant mode (51%), followed by ride-hailing (24%), walking (13%), microtransit (9%), and BRT with the lowest percentage (3%).» (file: sources/ojek-access-studies/ijtdi_09.02_05.txt)
  - [saved]: «Private motorcycles and ride-hailing services increase significantly for respondents at longer distances (1,200-3,000 meters).» (file: sources/ojek-access-studies/ijtdi_09.02_05.txt)
  - [saved]: «walking is only viable within a 600-meter radius of the station» (file: sources/ojek-access-studies/ijtdi_09.02_05.txt)
  - Survey and sample [saved]: «The survey period was from June to August 2022.» … «The present study considered a cleared sample set of 932» (file: sources/ojek-access-studies/ijtdi_09.02_05.txt)
  - Source: Sari, Ismiyati, Handajani and Basuki, International Journal of Transport Development and Integration 9(2),
    June 2025, pp. 259–269, CC BY 4.0. Its Table 2 is labelled with distances but its numbers (walking 0.64,
    ride-hailing 11.96) cannot be read as distances, so it is not used.
- **Gojek's own claims (2 April 2025; company figures, not checkable).**
  - [saved]: «1 in 5 GoRide trips in the city are either to or from a public transportation hub» (file: sources/ojek-access-studies/gojek_blog_integrasi_transportasi_umum.txt)
  - [saved]: «Gojek trips to Stasiun Sudimara in the morning come from as far as 5 km away» (file: sources/ojek-access-studies/gojek_blog_integrasi_transportasi_umum.txt)
- **Combining ojek with public transport is common.** A Litbang Kompas survey (14–28 March 2025, 1,000 respondents
  chosen on purpose, not at random), as summarised by Databoks:
  - [saved]: «71.7% of public transport users in Greater Jakarta (Jabodetabek) in 2025 also use online transportation services» (file: sources/ojek-access-studies/databoks_litbang_kompas_2025.txt)
- **BPS's commuter survey does not record the ride to the station**: it records the longest leg (the page's own limits
  say so), and none of the 2023 tables transcribed in `cases/transport/data/komuter/2023/` gives an access mode.

### 4. What the model would need

The model today (`cases/transport/pipeline/acc_pt.py`, `acc_common.py`): public transport is r5py over TransJakarta's
feed of 27 July 2026 and the hand-entered rail timetable; a commuter reaches the first stop only on foot, at 4.8 km/h,
for at most 18 minutes (1.44 km); 61% of the commuter-weighted trips find no bus or train (M-B: 60.94%).

| Addition | Inputs | Choices that would be assumptions | Work | Data support |
|---|---|---|---|---|
| **Ojek to the station** (home end; optionally the work end) | Fare: KP 667/2022 zone II (have). Road times: the model's own motorbike times (D-T7, k = 1.25; have). Stations: the rail timetable's stations and TransJakarta's stops (have). | The longest ojek ride (km or minutes); the wait for an ojek; which stops an ojek may serve (rail only, or rail and BRT); whether the work end also gets an ojek; the fare end of the band; app fees in or out. | Medium. For each trip: motorbike times from home to the stations within the limit (the road graph exists, `acc_roads.py`), then public-transport times from each station (a second r5py matrix), keep the best total. r5py can also start a trip with a car leg to the first stop, but at its own road speeds, not TomTom's (to be tested; UNVERIFIED). Then T-5, T-6, W-4, W-5 rerun. | **Good** for fare and ride time; **poor** for the wait and the longest ride, which no source gives |
| **Bodetabek's own buses** (BisKita Trans Pakuan, Trans Depok, Trans Beken, Trans Wibawa Mukti, BRT Trans Tangerang, Si Benteng, Kabupaten Bogor's electric bus) | Paths and stops: OSM relations where they exist (section 2.1), ModaHub's stop lists (licence unknown), operators' corridor names. Hours and fares: city pages and ModaHub. | Headways for every service except Trans Wibawa Mukti (12 min) and Kabupaten Bogor's bus (30-min wait); which services count as running on the model's service day (Bogor's paused in January 2026; Kabupaten Bogor's a trial). | Medium to large. Hand-encode about 20 routes as a frequency-based feed, as was done for rail, from OSM paths and named stops; record each headway's source. | **Poor**: routes exist for most, frequencies mostly do not |
| **Angkot** (outside Jakarta's Mikrotrans) | Paths: OSM relations (section 2.1); Tangerang Selatan's official list of routes; PM 1/2017 for cross-boundary routes (2017). | Headway or wait for every route; where an angkot may be boarded (anywhere on its path, or only at mapped stops); fares (no official city tariffs saved); how to treat cities with few or no mapped routes. | Large, and uneven: the result would depend on which cities mappers have covered. | **Poor to none**: mapped in a few places, timed nowhere |

Two effects to know before choosing:
- **An ojek ride costs more than most fares.** Its minimum is Rp 10,200–11,200 for the first 4 km, so an ojek at the
  home end, there and back, adds at least Rp 20,400–22,400 a day [our arithmetic: 2 × the minimum]. No trip that uses
  it can fall under Rp 10,000 a day, the band in which the second run already had too few trips (T-6: 4.05% against
  BPS's 22.88%).
- **BPS counts what commuters actually pay and how long the whole trip takes** (the plan's A2 notes BPS's daily cost
  counts whatever a commuter pays). Adding the ride to the station brings the model closer to what BPS measured; it
  does not change what T-5 and T-6 compare.

## (c) Sketch of the amendment the owner would approve (A3)

A draft in the plan's own form (`cases/transport/spec/plan-2026-10.md`, Amendments). Nothing here is decided; every
value in brackets is a choice for the owner, to be fixed before any rerun and before any result is seen.

**A3, [date]: a ride to the station, after T-5 and T-6 failed twice.**
- **Why.** In the second run, 61% of the commuter-weighted trips found no bus or train, because the model lets a
  commuter reach a stop only on foot, up to 1.44 km. BPS's survey counts the whole trip and whatever the commuter pays,
  ride to the station included. The owner chose on 1 December 2026 to check the data first (this note).
- **This would be a third run, after two failed.** The first two runs stay on record and on the page. The pass marks
  of T-5, T-6 and T-9, and the wording rules of W-4 and W-5, do not change.
- **What changes.**
  1. **An ojek ride to the station.** A commuter may ride an ojek from home to any [rail station | rail station or
     TransJakarta BRT stop] within [X km | Y minutes] of motorbike road time at the trip's hour (D-T7 speeds,
     k = 1.25), after a wait of [W] minutes. The trip keeps whichever start is faster, walking or ojek. The fare is
     KP 667/2022 zone II, both ends of the band, before app fees and surcharges, as A1 already sets for the ojek
     cost line. [The work end gets the same option | stays walk-only.]
  2. **[Optional] Bodetabek's own buses**, entered by hand as frequency-based routes, as the rail timetable was:
     [BisKita Trans Pakuan K1, K2, K5, K6, K7; Teman Bus Depok K1; Trans Beken BK1, BK3; Trans Wibawa Mukti WM1;
     BRT Trans Tangerang K1–K4; Si Benteng (9); Kabupaten Bogor's electric bus], with paths from OpenStreetMap where
     mapped and stops named by the operators. Each headway is recorded with its source; where none is published, one
     declared value [H minutes] for all, with a sensitivity.
  3. **Angkot: [left out | a sensitivity only].** The data do not support a network (section 2).
  4. **TransJakarta's feed: [keep the 27 July 2026 copy | use the 20 November 2026 copy].** Keeping it changes one thing
     at a time; the new copy changes the frequencies of 26 Mikrotrans routes, and its route counts differ by
     type (public housing 17 → 14, Royaltrans 10 → 13, integrated 63 → 64).
- **What stays fixed.** The 134 pairs and 6,700 trips of A2 (seed 20261028) and their departure hours; road speeds and
  k = 1.25; the time at each end for motorbike and car; fuel, parking (A1, with A2's reported variants) and tolls; the
  fares of A1; the modes' weights for T-5 and T-6 (BPS 2023 Table 27); M-A, W-3, T-3 and T-4 (they measure walking
  access and stay as they are); the rule that the finder ships only if T-5 and T-6 pass.
- **Reported beside the result, not judged.** The share of trips that gain a public-transport route, and how many of
  them use the ojek; the result with the ojek limit at [half] and [double]; with the wait at [low] and [high]; with each
  added piece alone (ojek only; buses only), so the page can say what moved the result.
- **Choices to make before any rerun.**
  1. **The longest ojek ride.** No source gives one. The 2022 Bogor-line survey shows ride-hailing taking over between
     1.2 and 3 km; Gojek says riders come to Sudimara from as far as 5 km. Candidates: [3 km | 5 km | a time limit].
  2. **The wait for an ojek.** No source gives one: a declared value with a range.
  3. **Which stops an ojek can reach**, and whether the work end gets an ojek too.
  4. **The fare**: both ends of the band (as A1), app fees left out (as A1). An ojek there and back at the home end costs
     at least Rp 20,400–22,400 a day [our arithmetic], so it cannot help the share under Rp 10,000 that T-6 found too
     small.
  5. **Bodetabek's buses: in or out**; if in, which services count as running on the model's service day (Bogor's
     contract pause, Kabupaten Bogor's trial), the headway source for each, and whether ModaHub's stop lists may be
     used (its licence is unknown; ask first, or use OpenStreetMap and the operators' own lists only).
  6. **Angkot: out or a sensitivity.**
  7. **TransJakarta's feed version.**
  8. **The finder (M-B b)**: whether its trips get the same ojek option.
  9. **How the page says it**: a third run, with both earlier failures kept beside it.

## Unverified or not found

- **The 2026 ojek decree (KP-PHB 532/2026, the 8% platform cut).** Named only in a company statement; not in the
  ministry's legal database on 1 December 2026. Reports say it changed the platform's cut, not the fare band.
- **What riders pay on top of the band** (app and service fees): not in any saved regulation; A1 already leaves it out.
- **Any published ojek wait or pickup time**: none found.
- **ModaHub's licence and how its intervals were set**, route by route: its attribution page could not be read without
  running the page; it says some frequencies are estimates.
- **Whether BisKita Trans Pakuan resumed after 2 January 2026** (official page): not on a saved official page;
  ModaHub lists it running.
- **Kabupaten Bogor's electric-bus trial after April 2026**, and the ministry's Cibinong–Puncak bus (reported
  postponed in January 2025; the reports found were Antara or refused scripts).
- **The ministry's buy-the-service cities in 2026** (Bisnis, 17 April 2026: five cities including Bekasi and Depok):
  the site refused scripts.
- **Si Benteng's 11 routes** (September 2025) and **JR Connexion's 2024–2026 expansion plan** (117 housing estates):
  search summaries only.
- **Kabupaten Tangerang**: that it runs no regular bus of its own rests on searches, not on a saved statement.
- **Trans Patriot's routes** (Kota Bekasi): named, not listed.
- **Measured angkot headways** (single-route studies in Bogor): both journal sites refused scripts.
- **The ministry's 2002 urban-route guideline** (SK.687/AJ.206/DRJD/2002): not found in an official copy.
- **Jakarta's open-data route list** (data.jakarta.go.id): did not answer.
- **Transitland's feed list**: not checked; only the Mobility Database catalogue was.
- **Whether the 20-minute Mikrotrans frequencies in TransJakarta's November feed are measured.**
- **Whether r5py (the version the pipeline pins, 1.1.7) can start a transit trip with a car leg at speeds the model
  controls**: not tested.

## Checks

- **Quotes.** From the `demo-lab` folder:
  `python3 -I cases/transport/data/research-2026-12-01/model-v2/scripts/check_quotes.py docs/transport/research/model-v2-data-2026-12-01.md cases/transport/data/research-2026-12-01/model-v2`
  Result: 109 quotes verified, 0 not found, 0 tagged lines without a file (on 94 tagged lines).
- **Counts.** `scripts/tj_gtfs_counts.py` (TransJakarta's feed), `scripts/osm_routes_summary.py` and
  `scripts/osm_section_md.py` (OpenStreetMap; the tables in section 2.1 are its output). Outputs in `analysis/`; every
  relation with its class is listed in `analysis/osm_routes_all.csv`.
- **Manifest.** `scripts/manifest.py` rebuilt `manifest.json` after the last fetch: 62 fetched files (48 saved sources and 14 Overpass answers, all HTTP 200, 37.8 MB in all), 44 text copies made here, 14 Overpass queries, 6 analysis outputs and 10 scripts, each with its sha256 and size.
- **Antara.** Every saved page was searched for "antara" in any case; the three pages that were Antara copy were deleted
  (named in the manifest). In the pages kept, the word is Indonesian "antara" ("between"), part of "Nusantara", or an
  "ANTARA FOTO" photo credit on Kontan's own reports.
- **Nothing else changed.** No file in the model's code, the records, the pages or the video was edited; the only files
  written outside the research folder are this note. No commit was made.

## Sources (all fetched on 1 December 2026; details in `manifest.json`)

- Kabupaten Bogor transport office, 6 Sep 2022: fare rise under decree 551.2/264/Kpts/Per-UU/2022. https://dishub.bogorkab.go.id/berita/Seputar-OPD/kenaikan-tarif-angkutan-umum-di-wilayah-kabupaten-bogor (fetched 2026-12-01T07:18:20Z; saved as `sources/angkot-fares/dishub_kabbogor_kenaikan_tarif.html`)
- Tangerang Selatan open data: angkot routes 2021 (CSV). https://data.tangerangselatankota.go.id/dataset/e4d60755-d6ba-4e51-81cb-f1f7dd0085c1/resource/01ba6013-f01f-4450-94ce-260ed48b9fc9/download/7h.-jumlah-trayek-angkutan-kota-di-kota-tangerang-seatan-tahun-2021.csv (fetched 2026-12-01T07:07:39Z; saved as `sources/angkot-official-lists/tangsel_jumlah_trayek_2021.csv`)
- Tangerang Selatan open data: angkot routes 2021 (record page). https://data.tangerangselatankota.go.id/dataset/jumlah-trayek-angkutan-kota-di-kota-tangerang-seatan-tahun-2021/resource/01ba6013-f01f-4450-94ce-260ed48b9fc9 (fetched 2026-12-01T07:07:33Z; saved as `sources/angkot-official-lists/tangsel_opendata_trayek_2021.html`)
- BPTJ in figures 2021 (Kemenhub PPID). https://ppid.kemenhub.go.id/fileupload/informasi-berkala/20241104105557.BUKU_BPTJ_DALAM_ANGKA_SEMESTER_I_DAN_II_2021_PDF.pdf (fetched 2026-12-01T07:00:02Z; saved as `sources/bptj-dalam-angka-2021/BUKU_BPTJ_DALAM_ANGKA_2021.pdf`)
- Kontan, 3 Dec 2024: BisKita Trans Wibawa Mukti (from Infopublik). https://industri.kontan.co.id/news/biskita-resmi-beroperasi-di-kabupaten-bekasi-catat-rute-dan-jadwalnya?page=all (fetched 2026-12-01T06:56:17Z; saved as `sources/buses-bekasi/kontan_biskita_kab_bekasi_rute_jadwal.html`)
- Metro TV, 12 Feb 2026: Trans Beken, angkot drivers' protest. https://www.metrotvnews.com/read/NxGCPO4L-tolak-trans-beken-ratusan-sopir-angkot-blokir-jalan-ahmad-yani-kota-bekasi (fetched 2026-12-01T06:56:17Z; saved as `sources/buses-bekasi/metrotv_tolak_transbeken_angkot.html`)
- Metro TV, 12 Feb 2026: Trans Beken fares from 1 Mar 2026. https://www.metrotvnews.com/read/kELCnY0m-naik-bus-trans-beken-tak-lagi-gratis-mulai-1-maret-2026 (fetched 2026-12-01T06:56:15Z; saved as `sources/buses-bekasi/metrotv_transbeken_tak_gratis_20260301.html`)
- Kota Bogor, 28 Nov 2022: corridors 3 and 4. https://kotabogor.go.id/berita-detail/bts-terus-dikembangkan-percepat-tambahan-koridor-3-dan-4 (fetched 2026-12-01T06:57:35Z; saved as `sources/buses-bogor/kotabogor_bts_koridor_3_4.html`)
- Kota Bogor, 2 Jan 2026: BisKita paused for a new contract. https://kotabogor.go.id/berita-detail/dishub-pastikan-layanan-biskita-segera-berjalan-kembali (fetched 2026-12-01T06:57:35Z; saved as `sources/buses-bogor/kotabogor_dishub_pastikan_biskita_kembali.html`)
- Kota Bogor, 6 Oct 2025: BisKita corridors 5 and 6 back. https://kotabogor.go.id/berita-detail/koridor-5-dan-6-biskita-kembali-mengaspal (fetched 2026-12-01T06:57:35Z; saved as `sources/buses-bogor/kotabogor_koridor_5_6_kembali.html`)
- Kota Depok, 30 Apr 2026: one BisKita corridor, more proposed. https://berita.depok.go.id/pemkot-depok-tambah-koridor-biskita-trans-target-pengelolaan-tahun-ini (fetched 2026-12-01T06:57:35Z; saved as `sources/buses-depok/depok_tambah_koridor_biskita.html`)
- Kota Depok, 28 Jan 2026: renamed Teman Bus, tracked in MitraDarat. https://berita.depok.go.id/sobat-depok-begini-cara-lacak-posisi-teman-bus-real-time-via-mitradarat (fetched 2026-12-01T06:57:36Z; saved as `sources/buses-depok/depok_teman_bus_mitradarat.html`)
- Kabupaten Bogor secretariat, 5 Apr 2026: electric-bus trial. https://setda.bogorkab.go.id/berita/seputar-opd/wujudkan-kabupaten-bogor-bebas-emisi-rudy-susmanto-hadirkan-bus-listrik-gratis-untuk-mobilitas-berkelanjutan (fetched 2026-12-01T07:07:33Z; saved as `sources/buses-kab-bogor/setda_bus_listrik_gratis_2026.html`)
- Kabupaten Bogor secretariat, 17 Dec 2024: electric bus Sentul-Bojonggede. https://setda.bogorkab.go.id/berita/seputar-opd/novasi-transportasi-pemkab-bogor-luncurkan-bus-listrik-sentul-bojong-gede-jadi-rute-perdana (fetched 2026-12-01T07:04:26Z; saved as `sources/buses-kab-bogor/setda_bus_listrik_sentul_bojonggede.html`)
- Kota Tangerang, 8 Mar 2026: flood diversions. https://www.tangerangkota.go.id/berita/detail/62721/akses-terdampak-banjir-ini-daftar-pengalihan-rute-bus-tayo-dan-si-benteng (fetched 2026-12-01T06:57:37Z; saved as `sources/buses-tangerang/tangerangkota_banjir_pengalihan_tayo_sibenteng.html`)
- Kota Tangerang, 7 Jun 2023: Bus Tayo and Si Benteng. https://www.tangerangkota.go.id/berita/detail/34891/hanya-rp2-ribu-bisa-naik-transportasi-umum-ber-ac-dan-nyaman-di-kota-tangerang (fetched 2026-12-01T06:57:37Z; saved as `sources/buses-tangerang/tangerangkota_hanya_rp2ribu.html`)
- Jawa Pos, 30 Oct 2025: Tangerang Selatan's TransJakarta routes. https://jawapos.com/jabodetabek/2510300363/tangsel-usulkan-penambahan-armada-dan-rute-transjabodetabek (fetched 2026-12-01T06:56:29Z; saved as `sources/buses-tangsel/jawapos_tangsel_usul_transjabodetabek.html`)
- JDIH Kemenhub search: 'aplikasi', 2022 (control). https://jdih.dephub.go.id/peraturan/index?PencarianPeraturanForm%5BkataKunci%5D=aplikasi&PencarianPeraturanForm%5BtahunPeraturan%5D=2022&pencarian-cepat-button=Cari (fetched 2026-12-01T06:54:45Z; saved as `sources/jdih-searches/search_aplikasi_2022_control.html`)
- JDIH Kemenhub search: 'aplikasi', 2025. https://jdih.dephub.go.id/peraturan/index?PencarianPeraturanForm%5BkataKunci%5D=aplikasi&PencarianPeraturanForm%5BtahunPeraturan%5D=2025&pencarian-cepat-button=Cari (fetched 2026-12-01T06:54:41Z; saved as `sources/jdih-searches/search_aplikasi_2025.html`)
- JDIH Kemenhub search: 'aplikasi', 2026. https://jdih.dephub.go.id/peraturan/index?PencarianPeraturanForm%5BkataKunci%5D=aplikasi&PencarianPeraturanForm%5BtahunPeraturan%5D=2026&pencarian-cepat-button=Cari (fetched 2026-12-01T06:54:41Z; saved as `sources/jdih-searches/search_aplikasi_2026.html`)
- JDIH Kemenhub search: number 532, 2026. https://jdih.dephub.go.id/peraturan/index?PencarianPeraturanForm%5BnomorPeraturan%5D=532&PencarianPeraturanForm%5BtahunPeraturan%5D=2026&pencarian-cepat-button=Cari (fetched 2026-12-01T06:54:44Z; saved as `sources/jdih-searches/search_nomor_532_2026.html`)
- JDIH Kemenhub search: number 687, 2002. https://jdih.dephub.go.id/peraturan/index?PencarianPeraturanForm%5BnomorPeraturan%5D=687&PencarianPeraturanForm%5BtahunPeraturan%5D=2002&pencarian-cepat-button=Cari (fetched 2026-12-01T07:20:17Z; saved as `sources/jdih-searches/search_nomor_687_2002.html`)
- JDIH Kemenhub search: 'sepeda motor', 2026. https://jdih.dephub.go.id/peraturan/index?PencarianPeraturanForm%5BkataKunci%5D=sepeda+motor&PencarianPeraturanForm%5BtahunPeraturan%5D=2026&pencarian-cepat-button=Cari (fetched 2026-12-01T06:54:43Z; saved as `sources/jdih-searches/search_sepeda_motor_2026.html`)
- JICA, JUTPI 2 Annex 02 (Detailed RITJ); survey of 2018. https://openjicareport.jica.go.jp/pdf/12356366.pdf (fetched 2026-12-01T06:51:00Z; saved as `sources/jutpi2-annex02/12356366.pdf`)
- JDIH Kemenhub record of KP 1001/2022. https://jdih.dephub.go.id/peraturan/detail?data=EnUUAwj5fOs9ium7YhAKlt8W6K3JcfTsq4q9Hw34l1Nu8lwtPpgEiGM4qBqHiJ4Jwy4fWjw2I3DXw8LWNSqx1TL18Wzka8SnDqn8bURev8f7IX7AC8OA8cmUx5i52nkQsfqO6qLy6TaIsnXJGCELssy2iq (fetched 2026-12-01T06:54:45Z; saved as `sources/kp1001-2022/jdih_detail.html`)
- Kepmenhub KP 1001/2022, amending KP 667/2022 (JDIH Kemenhub file). https://jdih.dephub.go.id/api/media?data=CSFsalujb5E9FwsUvraKPp4pElayA1HIh8RhEjGav7YW4qC4HOokN4W4PVr9G5GDlJ4Uv18epgXUG8W6X6Y8ga6y8LTXwVjdY3y4KFh632kbDcFtJljLaxAY473Y0hMtwnPhCFG9C4cM4m94ibwGFUjJ9WD4NQoebtd6J2PqhhFKw6sNCgYxwElglV39Gx5ria1hLSF4kGLwkhmnB5OwjLCkgf814JEsQgs2S22G2LeEAoZnYf (fetched 2026-12-01T06:54:53Z; saved as `sources/kp1001-2022/kp1001-2022.pdf`)
- Kepmenhub KP 667/2022, the ojek fare decree (JDIH Kemenhub file). https://jdih.dephub.go.id/api/media?data=Fho1967SU50KeVb6NRIJpK8Qie73hn1RX48Y95k6CcAp4p8JxYbTboQ48ZQxOhCLbC8W8rf5AHrkr4DsAcFFrTvw4uQoJe6rlGT8LTX0WiFEI9KwVh1owc3TJ95BkyO3sfI2BDS1bJu3pqd4lueqZfY74pKXlawH36Zsj73SV3tYveB83xCR3FYS4PFHPCgIwWnEs7BRh8iY4MWBnK5Mr9nlOB8S (fetched 2026-12-01T06:53:45Z; saved as `sources/kp667-2022/2022kpkemenhub667.pdf`)
- JDIH Kemenhub record of KP 667/2022: dates, status, amendment. https://jdih.dephub.go.id/peraturan/detail?data=IihlZKTj4JN1ZbqiMkffHU8Qg5CFEhCr748WbBHMo9LB8m4Nd3lSlQu4aCijCB6Vxl4KD6vrvJ8dA4aCi5wv1Osu4Z8yi6YHxED8VyYYAGbHr7G3rBOWPgTvaEX37hi1HFGo9hajD9whzUTGkTldwoy57X (fetched 2026-12-01T06:53:32Z; saved as `sources/kp667-2022/jdih_detail.html`)
- Mobility Database catalogue of feeds (CSV). https://files.mobilitydatabase.org/feeds_v2.csv (fetched 2026-12-01T06:50:57Z; saved as `sources/mobilitydatabase-catalog/feeds_v2.csv`)
- ModaHub attribution page (drawn by script; no text in the saved copy). https://modahub.petakpeta.com/atribusi (fetched 2026-12-01T06:51:36Z; saved as `sources/modahub/atribusi.html`)
- ModaHub home page. https://modahub.petakpeta.com/ (fetched 2026-12-01T06:51:32Z; saved as `sources/modahub/home.html`)
- ModaHub's page script, saved as text for its interface wording. https://modahub.petakpeta.com/assets/index-BceOc71i.js (fetched 2026-12-01T06:52:14Z; saved as `sources/modahub/index-BceOc71i.js.txt`)
- ModaHub: Bogor angkot 01. https://modahub.petakpeta.com/rute/angkot_bogor_2025/BGR25_01/cipinang-gading-perumahan-yasmin (fetched 2026-12-01T06:52:22Z; saved as `sources/modahub/route_angkot_bogor_01.html`)
- ModaHub: BisKita Trans Depok K1. https://modahub.petakpeta.com/rute/bus_perkotaan_bodetabek/depok_spam_K1/terminal-depok-lrt-harjamukti (fetched 2026-12-01T06:52:22Z; saved as `sources/modahub/route_depok_k1.html`)
- ModaHub: Si Benteng AP.1B. https://modahub.petakpeta.com/rute/si_benteng_tangerang/TNGSB_AP.1B/simpang-gajah-tunggal-kampung-ledug (fetched 2026-12-01T06:52:22Z; saved as `sources/modahub/route_sibenteng_ap1b.html`)
- ModaHub: BRT Trans Tangerang K1. https://modahub.petakpeta.com/rute/bus_perkotaan_bodetabek/tangerang_spam_K1/poris-plawad-jatake (fetched 2026-12-01T06:52:22Z; saved as `sources/modahub/route_tangerang_k1.html`)
- ModaHub: BisKita Trans Pakuan K1. https://modahub.petakpeta.com/rute/biskita_trans_pakuan/TPK_1/terminal-bubulak-cidangiang-botani-square (fetched 2026-12-01T06:52:22Z; saved as `sources/modahub/route_tpk1.html`)
- ModaHub: routes in Jabodetabek. https://modahub.petakpeta.com/rute/wilayah/jabodetabek (fetched 2026-12-01T06:51:37Z; saved as `sources/modahub/rute_jabodetabek.html`)
- Katadata, 27 Jul 2026: drivers' association on the 8% rule; inDrive names KP-PHB 532/2026. https://katadata.co.id/digital/startup/6a674c5bc49fb/aturan-komisi-ojol-8-masih-punya-celah-garda-soroti-tarif-dan-biaya-langganan (fetched 2026-12-01T06:55:09Z; saved as `sources/ojek-2026-news/katadata_komisi8_celah.html`)
- Kontan, 8 Jul 2026: the 8% platform cut in force since 1 Jul 2026. https://nasional.kontan.co.id/news/menhub-sebut-aturan-komisi-8-bagi-ojol-sudah-terbit-berlaku-sejak-1-juli-2026 (fetched 2026-12-01T06:55:09Z; saved as `sources/ojek-2026-news/kontan_komisi8_terbit.html`)
- Databoks (Katadata): Litbang Kompas survey of March 2025. https://databoks.katadata.co.id/en/transportation-logistics/statistics/69129f85bb6f0/majority-of-jabodetabek-public-transport-users-also-use-online-motorcycles-or-taxis-in-2025 (fetched 2026-12-01T06:59:27Z; saved as `sources/ojek-access-studies/databoks_litbang_kompas_2025.html`)
- Gojek blog, 2 Apr 2025: GoRide and public transport. https://gojek.com/blog/gojek/integrasi-transportasi-umum (fetched 2026-12-01T06:59:05Z; saved as `sources/ojek-access-studies/gojek_blog_integrasi_transportasi_umum.html`)
- IIETA landing page of the same paper. https://www.iieta.org/node/20629 (fetched 2026-12-01T06:58:37Z; saved as `sources/ojek-access-studies/iieta_node_20629.html`)
- Sari et al., IJTDI 9(2), June 2025: first and last mile on the Jakarta-Bogor line (CC BY 4.0). https://www.iieta.org/download/file/fid/182217 (fetched 2026-12-01T06:58:38Z; saved as `sources/ojek-access-studies/ijtdi_09.02_05.pdf`)
- OpenStreetMap wiki: Bus routes in Jakarta. https://wiki.openstreetmap.org/wiki/Bus_routes_in_Jakarta (fetched 2026-12-01T07:05:41Z; saved as `sources/osm-wiki/bus_routes_in_jakarta.html`)
- OpenStreetMap wiki: Tag:route=share_taxi. https://wiki.openstreetmap.org/wiki/Tag:route%3Dshare_taxi (fetched 2026-12-01T07:05:39Z; saved as `sources/osm-wiki/tag_route_share_taxi.html`)
- Permenhub PM 1/2017: route plan for Jabodetabek (scan; BPK legal database). https://peraturan.bpk.go.id/Download/260359/PM_1_Tahun_2017.pdf (fetched 2026-12-01T07:00:01Z; saved as `sources/pm1-2017/PM_1_Tahun_2017.pdf`)
- TransJakarta GTFS, files dated 20 Nov 2026 (no licence stated; never republished). https://gtfs.transjakarta.co.id/files/file_gtfs.zip (fetched 2026-12-01T07:02:29Z; saved as `sources/transjakarta-gtfs/file_gtfs_2026-11-20.zip`)
- OpenStreetMap through the Overpass API (https://overpass-api.de/api/interpreter), ODbL: 14 answers in `overpass/`, each beside its query (`q*.overpassql`); fetch times and checksums in `manifest.json`.
