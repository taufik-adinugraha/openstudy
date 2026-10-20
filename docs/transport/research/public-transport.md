# How well does public transport work in Jabodetabek? Research notes for question (2)

All URLs accessed 2026-10-20. "Snippet" means I saw the figure in a search result but could not open the page (mostly Bisnis.com, which refused the fetcher). Partway through, the web-search allowance for this session ran out, so a few items are still open (see Gaps). I did not register anywhere and used no keys or emails. Antara is cited and paraphrased only. Anything labelled "our arithmetic" is my own calculation.

## Summary

1. **More people ride than before the pandemic.** In 2025 the KRL Commuter Line carried about 349 million passengers, up from 336 million in 2019, and TransJakarta carried 413 million, up from about 265 million. Both are records.
2. **The scale is still small next to all travel.** Trains plus TransJakarta gave about 2.3 million rides a day in 2025. The region makes about 75 million trips a day (BPTJ, 2023). The 2.3 million is our arithmetic.
3. **The official share is far below target.** It is about 19–23%, against a target of 60% by 2029. BPTJ put it at 19.43% for 2023; Jakarta's own figures are 22.19% (2024) and 23.63% (2025).
4. **Those official shares count more than trains and TransJakarta.** BPS's definition of public transport includes ojek motorbike taxis, ordinary taxis and angkot minibuses. The share of all trips that ride scheduled trains or TransJakarta is at most about 3% (our arithmetic).
5. **Most people who don't use public transport don't want to switch.** In BPS's 2023 commuter survey, 96% of non-users said no. Their main reasons: it is impractical (34%), too slow (23%), or the stop is too far (13%).
6. **Access depends on whose measure you use.** TransJakarta says 92% of Jakarta residents live within 500 m of one of its stops. BPS found only 21% of commuter households live within 500 m of a mass-transit stop, and 55% live more than 1 km away.
7. **Buses and trains are slow, and nobody publishes a door-to-door comparison with motorbikes.** BPTJ measured public transport at 23.6 km/h in 2023, against a 30 km/h target. We can measure the motorbike comparison ourselves.
8. **Trains report punctuality; TransJakarta does not.** KRL left on time 99.3% of the time in 2025. TransJakarta publishes no on-time figure, and its open timetable gives all 98 Mikrotrans routes the same flat 6-minute headway.
9. **Subsidies are large, and fares are about to change.** TransJakarta costs Jakarta about Rp 9,800 in subsidy per ride. KRL gets about Rp 1.7 trillion a year from the central government. Jakarta cut its 2026 transport subsidy, and the TransJakarta fare, Rp 3,500 since 2005, changes on 1 January 2027.
10. **Integration and open data are incomplete.** The Rp 10,000 / 3-hour fare cap covers TransJakarta, MRT and LRT Jakarta, but not KRL or LRT Jabodebek. Only TransJakarta publishes an official GTFS timetable feed, and it states no licence.

## Premise checks (things that changed or were wrong)

- **BPTJ seems to have been replaced.** In October 2024 the Transport Minister proposed replacing BPTJ with a new Directorate General for Transport Integration and Multimodal (Ditjen Intram). By September 2025 Risal Wasal was speaking as its Director General, and in June 2026 Dedy Cahyadi spoke as its Secretary (Investortrust, Gebrak). I did not see the regulation that formally abolished BPTJ, so the date is unverified.
- **The TransJakarta GTFS has not changed since July.** The server's last-modified date is 27 Jul 2026 (files dated 24 Jul). It still has 240 routes, still has no `feed_info.txt`, and still states no licence.
- **There is still no official rail GTFS, but community-built ones now exist:** KRL (created 2026-09-16), MRT, LRT Jakarta and LRT Jabodebek. Section 5 has details and licences.
- **LRT Jakarta now runs to Manggarai.** The operator's site headlines it as connected on 18 Sep 2026, with about 90,000 passengers in its first 8 days. The hand-encoded LRT Jakarta in our earlier case (2026-08) is out of date.
- **"Angkot are missing" is half right.** The 98 Mikrotrans (JakLingko angkot) routes are in TransJakarta's GTFS, but every one has a flat 6-minute headway from 05:00 to 22:00. That is a placeholder, not a timetable. Angkot in Bodetabek are absent; the only feed is a 2019 community Bogor angkot feed (CC0, inactive).
- **"Rp 10,000 cap for 3 hours" is correct, but KRL and LRT Jabodebek are still outside it** (Kemenhub, June 2026).

## 1. Ridership, 2015–2026

### 1a. Annual passengers (millions; these are boardings, not linked trips)

| Mode | Values | Source | Page / table | Note |
|---|---|---|---|---|
| KRL Jabodetabek | 2015 257.5 · 2016 280.6 · 2017 315.9 · 2018 336.8 · 2019 336.0 · 2020 154.6 · 2021 126.7 · 2022 218.0 · 2023 290.9 · 2024 328.2 · 2025 348.9 | BPS, "Jumlah Penumpang Kereta Api (Ribu Orang)", variable 72, row "Jabodetabek"; last updated 2026-10-01 | Monthly 2006 to Aug 2026 | BPS leaves the annual cell blank before 2020, so 2015–19 are sums of the 12 months (our arithmetic). Source line: PT KAI, KAI Commuter, Dishub DKI |
| KRL Jabodetabek (operator) | 2025: 349,311,251 | KAI Commuter president director M. Purnomosidi, 26 Jan 2026 (Investortrust) | — | Within 0.12% of BPS. Bogor line 153.5m, Cikarang line 85.9m. All KCI areas: 401.0m (2025), 374.5m (2024) |
| TransJakarta | 2017 144.7 · 2018 189.8 · 2019 264.6 · 2020 ≥131.5 (to 28 Dec) | Operator, reported in press (Otomotifnet, Kontan); DKI's JaKita magazine for 2019 | snippets | 2015, 2016 and 2021 not found in this pass |
| TransJakarta | 2022 191.42 · 2023 284.92 | BPS DKI, *Statistik Transportasi DKI Jakarta 2023* (source: PT Transjakarta) | Corridor table | Official table |
| TransJakarta | 2024 372.73 | BPS DKI, *Statistik Transportasi DKI Jakarta 2024* | Table 2.5, p.18 | 62.7% of riders were on non-corridor routes. Conflicts with other 2024 totals (see contradictions) |
| TransJakarta | 2024 371.6 (audited) · 2025 413,340,699 · Q1 2026 100,367,027 (+7.59%) | Dishub DKI, Busworld SEA 2026 slides | Slides 13–14 | 2025 by service: BRT 155.4m, Mikrotrans 181.7m, integrated routes 52.4m, Transjabodetabek 21.6m |
| TransJakarta record day | 2015 320,000 → 2019 998,658 → 2023 1,174,098 → 2025 1,402,928 | Same slides | Slide 13 | — |
| MRT Jakarta | 2022 19.74 · 2023 33.50 · 2024 39.91 | BPS DKI 2023 and 2024 editions (source: Dishub) | 2024 edition Table 2.8, p.25 | The 2023 edition gave 33.45 for 2023 (later revised) |
| MRT Jakarta | 2025 45.48 (BPS) vs 46,449,629 (operator) | BPS variable 72, row "MRT"; MRT president director Tuhiyat (Investortrust, 28 Jan 2026) | — | 2.1% gap. Operator's total since March 2019: 182,060,090 |
| LRT Jakarta | 2023 1.04 · 2024 1.21 | BPS DKI 2024 edition | Section 2.8, p.26 | 2025 not compiled; monthly figures are in BPS DKI releases (e.g. Jun 2025 102,777; Mar 2026 114,674) |
| LRT Jabodebek | 2023 >4 (from 28 Aug) · 2024 21,055,870 · 2025 28,816,787 (+36.86%; 78,950 a day) | Operator (press conference 24 Feb 2025; Bisnis 23 Jan 2026) | snippets; several outlets agree | — |
| Soekarno-Hatta airport train | 2025: 2,347,314 | KAI Commuter ("Commuter Line Basoetta"), 26 Jan 2026 | — | BPS's "Kereta Bandara" row (7.98m in 2024, 9.33m in 2025) is not Jakarta-only; probably all airport rail links nationally (my inference) |

### 1b. 2026 so far

Figures are thousands of passengers (BPS variable 72) unless marked.

| | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Jan–Aug vs Jan–Aug 2025 (our arithmetic) |
|---|---|---|---|---|---|---|---|---|---|
| KRL Jabodetabek | 30,226 | 27,795 | 29,959 | 30,587 | 28,967 | 30,468 | 32,467 | 30,135 | 240.6m, +6.3% |
| MRT | 4,097 | 3,610 | 3,486 | 3,879 | 3,858 | 4,349 | 4,644 | 4,061 | 32.0m, +10.1% |
| "LRT" (all LRT lines) | 3,208 | 2,928 | 3,036 | 3,388 | 3,038 | 3,333 | 3,584 | 3,225 | +16.5% |

- TransJakarta, March 2026: 32,130,810 (BPS DKI release of 4 May 2026). The BPS DKI first-quarter total matches Dishub's 100,367,027 exactly.
- BPS's "LRT" row is larger than LRT Jabodebek plus LRT Jakarta. It almost certainly also includes LRT Sumatera Selatan in Palembang (my inference), so don't show it as a Jakarta number.

### 1c. Punctuality and crowding

| Number | Year | Source | Note |
|---|---|---|---|
| KRL on-time departures 99.3%, arrivals 98.8% | 2025 | KCI, 26 Jan 2026 (Investortrust) | Safe to show |
| KRL on time Jan–Oct: departures 97.95%, arrivals 94.68% | 2024 | KAI release | snippet |
| LRT Jabodebek on time 97.23% | 2024 | iNews headline | snippet |
| MRT on time 99.94% | 2022 | Operator via press | snippet |
| TransJakarta: no on-time figure published. Riders per bus-km: 1.36 overall, BRT 2.48, Mikrotrans 1.04 | 2025 | Dishub slide 14 | — |
| KRL average occupancy 62.75%, "overloaded at peak hours" | 2023 | Government audit agency BPKP, via Bisnis 9 Apr 2023 | snippet. No official peak load factor found for KRL, MRT or TransJakarta |
| KRL capacity 2.05 million passengers a day after the 2025 timetable | 2025 | KCI via Bisnis | snippet |
| One 12-car KRL ≈ 3,600 passengers; 1,072 cars, 102 trainsets in daily service | Nov 2025 | Minister Dudy Purwagandhi and KAI's Bobby Rasyid (CNBC Indonesia) | Opened |
| KRL trips a day: 1,005 (2022), 1,090 (2023), 1,060 (2024); Bogor line 424 → 402 → 379 | 2022–24 | BPS DKI 2024, Table 2.7, p.23 | KCI says 1,065 a day in 2025 |

### 1d. Where the numbers are machine-readable

- **BPS variable 72 (national rail table).** The page offers CSV/XLSX download with no login. KRL monthly runs from 2006; MRT, LRT, airport and Whoosh rows start in 2024.
  - The page embeds the current year's data as JSON. Other years load through the page's own request, with no key; I used that to pull 2015–2026.
  - BPS Terms of Use, clause 13, allow commercial and non-commercial reuse with attribution (content title, access date, author, direct link).
- **BPS DKI monthly release, "Perkembangan Transportasi DKI Jakarta":** TransJakarta, MRT and LRT Jakarta by month, as PDF.
- **BPS DKI annual "Statistik Transportasi" PDFs:** TransJakarta by corridor, MRT by month, KRL trips a day.
- **katalog.data.go.id:** a 2017 TransJakarta CSV by month and route; its licence field is blank (snippet).
- Operator annual reports were not retrieved.

## 2. Public transport's share of trips vs the RITJ target (Perpres 55/2018: 60% by 2029)

| Number | Year | Source | Page | Note |
|---|---|---|---|---|
| **19.43%** (target 60%) | 2023 | BPTJ/Kemenhub, terms of reference for revising Perpres 55/2018 (FY2024) | p.7 | Covers Jabodetabek; method not stated. Quote: "Modal share angkutan umum pada Tahun 2023 baru mencapai 19,43% (target 60%)" |
| DKI series: 21.69 (2019), 8.2 (2020), 14.76 (2021), 18.45 (2022), 18.86 (2023), **22.19 (2024)** | 2019–24 | Dishub DKI slides | Slide 2 chart | Jakarta's regional law Perda 5/2014 sets 60% of trips by public transport and a 35 km/h average road speed (no year given) |
| **23.63%** (4.98m of 21.09m trips a day; 76.37% private) | 2025 | Jakarta's 2025 government performance report (LPPD), via Katadata 7 Oct 2026 | — | Cite as LPPD 2025 |
| 11.6% public, ~78% private | 2024 | "Dishub DKI data", cited by Kontan 18 Apr 2026 | — | Conflicts with 22.19% for the same year |
| Commuters going to work or school: **19.5%** public, 79.0% private | 2023 | BPS, *Statistik Komuter Jabodetabek 2023* | p.viii; Table 27, p.44 | Only people who cross a city or regency border (4.41m) |
| Commuters: motorbike 63.3%, public 26.9% | 2019 | BPS, *Statistik Komuter Jabodetabek 2019* | p.vii; Table 27, p.29 | BPS's "kendaraan umum" includes ojek, omprengan shared cars and taxis |
| Main mode: public bus 52.3% → 23.4%; motorbike 21.5% → 50.8%; TransJakarta 4.3% (2010) | 2002 → 2010 | Gaduh, Gračner & Rothenberg, working paper Dec 2019 (surveys of 2002 and 2010) | pp.9–10 | Peer-reviewed version said to be in J. Urban Economics 2022; citation not re-checked |

**RITJ indicators: end-2029 target vs 2023 value** (BPTJ terms of reference, pp.6–7)

| Indicator | Target | 2023 |
|---|---|---|
| Share of trips by urban mass public transport | 60% | 19.43% |
| Public transport speed at peak | ≥30 km/h | 23.61 km/h |
| Route network coverage | 80% of road length | 54.30% |
| Feeder service at main hubs | 100% | 94% |
| Door-to-door trip ≤1h30, ≤3 transfers, transfer ≤500 m, walk to stop ≤500 m | — | Counted as met (the document says only 4 of 8 were unmet) |

- From the same document: only 31.02% of RITJ activities (294 of 948) were carried out in 2018–2023, and a revision of Perpres 55/2018 was being drafted in 2024.
- I found no numeric interim targets (e.g. for 2024); this is a gap.

**Our arithmetic (flag it): scale check.** In 2025, KRL 348.9m + TransJakarta 413.3m + MRT 45.5m + LRT Jabodebek 28.8m + LRT Jakarta ~1.3m + airport train 2.3m ≈ 840m boardings, about 2.3m a day.
- Against about 75.18m person-trips a day (BPTJ, 2023, estimated from land use), that is at most about 3% of trips.
- It is lower still once transfers are removed, because one trip can mean several boardings.
- Jakarta's own LPPD counts 4.98m public transport trips a day in Jakarta alone, more than twice all scheduled boardings in the whole region. So the official shares must include ojek, taxis, angkot and other buses. Label this clearly on screen.

## 3. Coverage and integration

| Number | Year | Source | Page | Note |
|---|---|---|---|---|
| 92.4% of Jakarta residents live within 500 m of a TransJakarta service | 2025 | Dishub slides | Slide 13 | Any stop, including Mikrotrans; method not given. Earlier: 89% (Jul 2024), director Welfizon Yuza, Investortrust |
| Commuter households: 20.6% within 500 m of the nearest mass-transit stop, 23.7% at 500 m–1 km, **54.7% beyond 1 km** | 2023 | BPS Komuter 2023 | p.viii | Jabodetabek; a household survey, independent of operators |
| Route network coverage 54.30% (target 80%) | 2023 | BPTJ terms of reference | p.7 | — |
| More than 65% of residents served in DKI vs about 5% outside DKI | Jan 2024 | BPTJ statement | snippet | Cite only |
| People Near Transit (within 1 km of rapid transit): Jakarta city 44%, Greater Jakarta 16% | 2016 | ITDP | snippet | Outdated. ITDP's 2024 Atlas has newer values, but it is an interactive app I could not read |
| TransJakarta GTFS: 240 routes = 98 Mikrotrans, 63 integrated, 31 BRT, 18 Transjabodetabek, 17 public-housing (Rusun), 10 Royaltrans, 3 tourist | Jul 2026 | TJ GTFS (our count) | routes.txt | — |
| 5,255 vehicles (1,840 large, 395 medium, 3,020 Mikrotrans); 23 operators; 233 routes | Sep 2025 | Dishub slide 13 | — | Target: 230 routes covering 92% of the area (slide 11) |
| Transjabodetabek: 18 routes by Q1 2026 (8 new); 21.6m riders in 2025 (5.2% of TransJakarta; our arithmetic); 17 active in Sep 2026 | 2025–26 | Dishub slides 14–15; Katadata | — | Per-route riders run from 32k to 3.7m |
| JakLingko integration points: 37 now, more than 65 targeted by 2029 | Oct 2026 | Dishub head Budi Awaluddin (Katadata) | — | — |
| Fare cap: Rp 2,500 + Rp 250/km, capped at Rp 10,000 within 180 minutes; TransJakarta (28 corridors at first), MRT, LRT Jakarta | from 11 Aug 2022 (governor's decree Kepgub 733/2022) | Tempo English, Kompas TV | snippet | The TJ GTFS fare record matches: Rp 3,500 with a 10,800-second transfer window |
| MRT moved to JakLingko card readers on 12 Oct 2026 (186 readers, 13 stations) | 2026 | Journalarta | — | Minor outlet; cite only |
| KRL and LRT Jabodebek in the fare cap: Kemenhub aimed for end-2025, missed it; still under discussion on 26 Jun 2026 | 2025–26 | Investortrust 4 Sep 2025; Gebrak 27 Jun 2026 | — | — |
| Feeder role: Mikrotrans carried 181.7m rides, 44% of TransJakarta (our share arithmetic) | 2025 | Dishub slide 14 | — | — |

Park-and-ride: no data found (gap).

## 4. Speed, travel time and waiting

| Number | Year | Source | Note |
|---|---|---|---|
| Public transport speed 23.61 km/h (target 30) | 2023 | BPTJ terms of reference, p.7 | Method not stated |
| Commuters' one-way trip: 25.8% under 30 min, 38.7% 30–59 min, **35.5% an hour or more** | 2023 | BPS Komuter 2023, p.viii | All modes; no split by mode |
| Non-users: of 3,502,720 commuters who use no public transport either way, 133,868 (3.8%) would switch | 2023 | BPS Komuter 2023, Table 31, pp.48–49 | Shares are our arithmetic |
| Main reason not to switch (3,368,852 people): impractical 33.8%, too slow 23.2%, stop too far 12.5%, too costly 10.8%, uncomfortable 7.8%, long wait 6.4%, unsafe 3.6% | 2023 | Table 33, pp.53–54 | Our shares; good on screen |
| TransJakarta corridors got slower and riders shifted to motorbikes | 2002–2010 | Gaduh et al. | Quote: "BRT reduced road capacity and increased travel times along service corridors" |
| KRL Bogor–Jakarta Kota 85 min (was 89); 15 extra trips | Feb 2025 | KCI via Bisnis | snippet |
| Congestion level (TomTom, as shown by Dishub): 53% (2019), 36%, 34%, 53%, 53%, 43% (2024; 90th of 500 cities) | 2019–24 | Dishub slide 2 | TomTom's own page would not load |
| "Public transport 2.2× slower than motorbike" | — | IESR, *Indonesia Sustainable Mobility Outlook 2025*, p.7 | This is **Bandung**, not Jakarta. For Jakarta, IESR gives public transport departure-time variability +47% and arrival +17% (2014–19) |
| Our computation from the TJ GTFS: best scheduled headway (median) — BRT 6 min (middle half 4–13), integrated routes 13, Transjabodetabek 16 (7–20), Royaltrans 15, Mikrotrans 6 for all 98 routes | Jul 2026 | frequencies.txt | Most BRT entries run all day (00:00–23:59), so peak and off-peak waits cannot be told apart |

- Governor Pramono Anung said longer TransJakarta waits came with the rise in riders after fares were made free for more groups, plus rainy-season traffic (Antara; paraphrase only).
- No published door-to-door study compares public transport with motorbikes in Jakarta. This is the main gap, and it is measurable.

## 5. GTFS and timetable feeds, and their licences

| Feed | Official? | Status | Licence | Note |
|---|---|---|---|---|
| TransJakarta `gtfs.transjakarta.co.id/files/file_gtfs.zip` | Yes | Last modified 27 Jul 2026. Mobility Database mdb-1909: active, "no errors", latest download 28 Jul 2026; reliability seal lost 3 Sep 2026. Transitland: f-transjakarta~id | **None stated.** No feed_info.txt; the portal is only a login page; licence fields are blank in Mobility Database and Transitland | Built on frequencies, not real timetables (see section 4) |
| KRL | No official feed | open-krl/pipeline (created 2026-09-16) builds GTFS from KCI's station API | Not stated (NOASSERTION) | Its README says KCI provides no GTFS. KCI's API terms are unknown; don't use as a source |
| MRT | No official feed | sbenua/gtfs-jakarta-mrt (valid from 1 Jan 2026; updated 1 Mar 2026); MuhammadNafishZaldinanda/gtfs-mrt-jakarta (May 2026) | Unclear ("CC0?!?"); MIT | Unofficial |
| LRT Jakarta | No official feed | MuhammadNafishZaldinanda/gtfs-lrt-jakarta (May 2026) | MIT | Predates the Manggarai extension |
| LRT Jabodebek | No official feed | MuhammadNafishZaldinanda/gtfs-lrt-jabodebek (data "updated 2026-04") | Repo says MIT; README badge says CC-BY-SA-4.0 | Licence signals conflict |
| Several modes | — | drestanto/gtfs-transum-jkt-unoff (Apr 2026) | None | — |
| Bogor angkot | Community | mdb-1229, 2019, inactive | CC0 | Outdated |

- The Mobility Database catalog lists only these three Indonesian feeds, plus a Ubud shuttle.

## 6. Subsidies and fares

| Number | Year | Source | Note |
|---|---|---|---|
| TransJakarta subsidy Rp 3.62T (2024, audited), Rp 4.2T (2025) | — | Dishub slide 13 | — |
| TransJakarta subsidy per ride: Rp 16,800 (2022), 11,400 (2023), 9,831 (2024) | — | TJ via Berita Jakarta, 6 Feb 2025 | — |
| TransJakarta subsidy per ride: Rp 9,759 (2024), **Rp 9,835 (2025)** | — | Dishub slides 13–14 | — |
| TransJakarta in Jakarta's budget: Rp 4.51T (2025) → Rp 3.75T (2026); all transport subsidy Rp 4.82T in 2026; LRT Jakarta Rp 325.28bn | 2026 budget | Bisnis 29–30 Dec 2025 | snippet. A Bisnis headline of 8 Jan 2026 says the budget will be raised to Rp 4.8T; unclear whether for TransJakarta alone |
| About Rp 6T a year for transport subsidy, about Rp 4.2T of it TransJakarta | 2025 | Nova Harivan Paloh, chair of DPRD Commission B (Republika 9 Oct 2025) | — |
| MRT subsidy Rp 536.70bn in 2026. Longest trip (Lebak Bulus–Bundaran HI): rider pays Rp 14,000, real cost Rp 35,000 | 2026 | Finance agency head Michael Rolandi; MRT's Tuhiyat (Investortrust 28 Jan 2026) | — |
| MRT subsidy Rp 944.32bn | 2025 | Bisnis 29 Jan 2026 | snippet; see contradictions |
| KRL: "mensubsidi sekitar 60% dari harga tiket KRL"; about Rp 1.7T a year | 2025 | Minister Dudy Purwagandhi, 3 Nov 2025 (CNBC Indonesia) | About Rp 4,900 per ride (our estimate, using 2025 riders) |
| KRL fare: Rp 3,000 for the first 25 km + Rp 1,000 per extra 10 km; unsubsidised cost of that Rp 3,000 trip is Rp 7,500 | — | Kemenhub | snippet; consistent with the 60% subsidy (our arithmetic) |
| Rail subsidy to KAI Rp 5,864.2bn (2026 budget). Covers economy trains, KRL Jabodetabek and Yogyakarta; LRT Jabodebek also funded | 2026 | 2026 budget notes via Bisnis | snippet. Not KRL alone |
| Rail subsidy paid to KAI: Rp 2.71T (2023), 4.01T (2024), 4.63T (2025) | — | KAI | snippet |
| TransJakarta fare Rp 3,500 (Rp 2,000 before 07:00) since 2005; Mikrotrans free | — | Republika; TJ GTFS | — |
| Fare change from 1 Jan 2027 (amount not yet announced); free-ride groups widen from 15 to 21 | Announced 29 Sep 2026 | Governor Pramono (Okezone/RCTI+) | — |
| Blok M–Soekarno-Hatta route (SH2) Rp 15,000 from 1 Sep 2026 | — | Governor's decree Kepgub 685/2026 | snippet |
| Free rides: 59.5m, or 5.1% of 1.166bn TransJakarta rides (2023 to Q1 2026); 34.5m by seniors | — | Dishub slide 9 | — |
| LRT Jabodebek Rp 20,000 cap continues in 2026 | — | Investortrust headline | snippet |

## 7. Plans with dates

| Plan | Date | Source |
|---|---|---|
| MRT Phase 2A, Bundaran HI to Monas (Thamrin and Monas stations) | 2027; Monas package 89.57% built (Oct 2025) | MRT construction director Weni Maulina, 8 Oct 2025; Tuhiyat, 20 Jan 2026 |
| MRT Phase 2A to Kota | 2029; Harmoni–Mangga Besar 58.37%, Mangga Besar–Kota 77.84% built | Same. Expected +20k riders a day after Monas, +200k after Kota |
| MRT East–West line | Not verified in this pass | — |
| LRT Jakarta Velodrome–Manggarai | Opened mid-Sep 2026 | LRT Jakarta homepage headlines, 18 and 24 Sep 2026 |
| KRL trains: 11 new CRRC trainsets by end-2025; 12 INKA trainsets by mid-2026; 30 more (Rp 5T approved by the President, target within a year) | 2025–27 | CNBC 4 Nov 2025; Kontan 20 Apr 2026 |
| TransJakarta electric buses: 100 (2023), 300 (2024), 470 (2025), 500 = 10.63% of fleet (May 2026); target 755 in 2026, 50% of fleet in 2027, 100% in 2030 (governor's decree Kepgub 1053/2022) | — | Dishub slides 12, 17–18 |
| Ridership targets for 2026: TransJakarta 425m; MRT 50m | 2026 | Dishub slide 11; MRT |
| Revision of the RITJ (Perpres 55/2018) | Drafting began 2024 | BPTJ terms of reference |

## What we can measure ourselves

1. **Ridership index.** Import (don't type) BPS variable 72, the BPS DKI monthly releases and operator annual totals. Show growth on 2019, year-on-year change and seasonality. BPS licence: reuse with attribution.
2. **Rides a day against trips a day.** Scheduled-system boardings (2.3m a day) against BPTJ's 75m trips; per resident, using BPS population.
3. **Frequent stops near home.** From the TJ GTFS, OSM rail stations and a population grid, count residents within 500 m / 1 km of a stop with a scheduled headway of 10 minutes or less, for DKI and Bodetabek. This tests TJ's 92.4%, BPTJ's 54.3% and ITDP's 44% / 16%. Exclude the Mikrotrans 6-minute placeholder or treat it as unknown.
4. **Bus or train vs motorbike, door to door.** Public transport time from our existing r5py model; motorbike time from OSM with stated speed assumptions, tested for sensitivity. Calibrate against BPS 2023's travel-time bands (25.8 / 38.7 / 35.5%).
5. **Scheduled BRT speeds** from the GTFS stop times, against BPTJ's 23.61 km/h.
6. **Subsidy per ride** = subsidy ÷ riders, checked against reported values. For example, Rp 4.2T ÷ 413.3m = Rp 10,161, against the reported Rp 9,835.
7. **Update the rail model** with LRT Jakarta to Manggarai and the 2025 KRL timetable. Community GTFS can serve as a check only; licences are unclear.

The TJ GTFS has no licence: compute from it and show results, but don't redistribute the raw feed, and consider asking TransJakarta.

## Indicators a plain reader would understand

1. **"How much longer by bus or train than by motorbike?"** The typical door-to-door time ratio, and the share of residents for whom public transport takes no more than 1.5 times as long.
2. **"Is there a bus or train every 10 minutes within a short walk?"** The share of residents, shown separately for Jakarta and for Bogor, Depok, Tangerang and Bekasi.
3. **"How many rides a day, and how close is the target?"** Rides a day on trains and TransJakarta (about 2.3m in 2025, against about 75m trips), shown next to the official share (about 19–23%) and the 60% target, with the definition gap labelled.

## Cross-checks to fix in advance

| Check | Expected result | Status |
|---|---|---|
| KRL 2025: BPS vs KCI | Within 0.5% | 0.12%. Not independent: BPS takes its data from KCI |
| TransJakarta Q1 2026: BPS DKI vs Dishub | Exact match | Matches (100,367,027) |
| MRT 2025: BPS vs operator | Within 3% | 2.1%; ask which counting each uses |
| Share of trips, 2023, three sources: BPTJ 19.43 / Dishub 18.86 / BPS commuters 19.5 | Within 1 point | They agree. Our "scheduled systems only" share (≤3%) should come out far lower |
| TJ's 92.4% within 500 m vs our GTFS × population | Within ±5 points for DKI | To run |
| BPTJ's 23.61 km/h vs scheduled speeds from GTFS | — | To run |

Independent second sources:
- the BPS commuter survey microdata (available by request through silastik; that may need an account, so don't);
- ITDP's Atlas (built from OSM and GTFS);
- TomTom (road speeds; cite only);
- Gaduh et al. for the history;
- JICA's JUTPI survey, 88m trips a day in 2018 (cite only).

## Unverified or contradicted

- **TransJakarta 2024 has three totals:** 371.6m (Dishub, audited), 372.73m (BPS DKI table) and 383.2m. The 383.2m comes from adding BPS DKI's monthly figures; the same publication's "31.93m a month" average implies it (our arithmetic). The BPS DKI 2024 text also says growth was 48.85%, which is copied from the 2023 edition; its own table gives 30.82%. It also gives MRT 2024 as "33.45 million"; the table says 39.91m.
- **KRL 2020:** the BPS DKI 2023 edition says 77.51m; the national BPS monthly figures sum to 154.59m. The DKI figure is probably an error.
- **MRT 2025:** 45.48m (BPS) vs 46.45m (operator).
- **MRT subsidy:** Rp 944.32bn in 2025 implies about Rp 20,300 a ride. A Dishub statement put the average at about Rp 6,000 for 2024 (snippet). Not reconciled.
- **Share of trips in 2024:** 22.19% (Dishub slide) vs 11.6% (Dishub data cited by Kontan).
- **Trips a day:** 88m (2018, JICA's SITRAMP/JUTPI surveys, via Dishub) vs 75.18m (2023, BPTJ land-use estimate).
- **A 2025 journal paper on BPS commuter data says average commute time fell to "~31 minutes" in 2023** (Hasanah & Chotib). BPS's own time bands imply an average of at least 32.9 minutes (our arithmetic).
- **BPTJ counts the 500 m walking target as met**, while BPS finds 54.7% of commuter households more than 1 km from a mass-transit stop. They define access differently.
- **TransJakarta 2015, 2016 and 2021 totals, and MRT 2019–2021, are not verified.** Derived: MRT March 2019 to 2021 ≈ 42.5m (operator's cumulative total minus 2022–25; our arithmetic, mixed sources).
- **BPTJ's formal abolition date is unverified.**

## Gaps

- No official peak load factors for any mode.
- No published headways for MRT, LRT or KRL, apart from snippets.
- No official breakdown of KRL's annual subsidy.
- No numeric interim RITJ targets found.
- ITDP Atlas values for Jakarta not retrieved.
- No park-and-ride data.
- TomTom 2025 figures not retrieved.
- MRT East–West line dates not verified.
- LRT Jakarta 2025 total not compiled.
- Current Satu Data Jakarta datasets and their licences not checked (the search allowance ran out).

## Sources (all accessed 2026-10-20)

- BPS, Jumlah Penumpang Kereta Api (variable 72): https://www.bps.go.id/id/statistics-table/2/NzIjMg==/jumlah-penumpang-kereta-api.html · Terms of Use: https://www.bps.go.id/id/term-of-use
- BPS DKI, Statistik Transportasi DKI Jakarta 2024: https://jakarta.bps.go.id/id/publication/2025/05/23/7454766f878f35a5fa126dc5/statistik-transportasi-provinsi-dki-jakarta-2024.html · 2023 edition: https://jakarta.bps.go.id/id/publication/2024/11/25/c379c24fabcc3a9616cf246e/statistik-transportasi-provinsi-dki-jakarta-2023.html · Monthly release, March 2026: https://jakarta.bps.go.id/id/pressrelease/2026/05/04/1280/perkembangan-transportasi-provinsi-dki-jakarta-maret-2026.html
- BPS, Statistik Komuter Jabodetabek 2023: https://www.bps.go.id/id/publication/2024/03/28/33b6bef825944e576e7ea3ba/statistik-komuter-jabodetabek-hasil-survei-komuter-jabodetabek-2023.html · 2019: https://www.bps.go.id/id/publication/2019/12/04/eab87d14d99459f4016bb057/statistik-komuter-jabodetabek-2019.html
- Dishub DKI (Emanuel Kristanto), Busworld SEA 2026 slides: https://www.busworldseasia.org/sites/soasia/files/2026-06/Session%208%20-%20Jakarta%20Transportation%20Agency%20-%20Emanuel%20Kristanto.pdf
- BPTJ/Kemenhub, terms of reference for revising Perpres 55/2018: https://ppid.kemenhub.go.id/fileupload/informasi-berkala/20241021175845.01._Paket_2_-_Kerangka_Acuan_Kerja.pdf
- Investortrust:
  - KCI 2025: https://investortrust.id/business/92596/kai-commuter-angkut-400-997-juta-penumpang-pada-2025
  - MRT 2025 and subsidy: https://investortrust.id/business/92763/ternyata-segini-tarif-mrt-jakarta-jika-tak-disubsidi-pemprov-jakarta
  - MRT Phase 2A: https://investortrust.id/business/81550/stasiun-mrt-bundaran-hi-tembus-monas-2027-penumpang-bisa-tumbuh-20000-per-hari
  - TJ coverage 2024: https://investortrust.id/business/33089/pengguna-tembus-1-29-jutahari-transjakarta-optimistis-layani-92-penduduk-dki-di-2024
  - Fare integration: https://investortrust.id/business/77935/integrasi-tarif-rp-10000-diperluas-ke-kai-commuter-dan-lrt-jabodebek
- CNBC Indonesia, KRL subsidy (4 Nov 2025): https://www.cnbcindonesia.com/news/20251104141657-4-682175/penumpang-krl-meledak-subsidi-tiket-tembus-rp-17-triliun
- Berita Jakarta, TJ 2024: https://www.beritajakarta.id/en/read/57836/significant-increase-as-transjakarta-customers-reach-371-million-in-2024
- Republika:
  - MRT targets: https://ekonomi.republika.co.id/berita/t95mns490/mrt-jakarta-targetkan-layani-50-juta-penumpang-sepanjang-2026
  - BPS DKI June 2025: https://ekonomi.republika.co.id/berita/t0clpn484/juni-2025-penumpang-mrt-dan-lrt-jakarta-serta-bus-transjakarta-turun
  - DPRD on subsidy: https://ekonomi.republika.co.id/berita/t3vabq370/apbd-jakarta-turun-dprd-soroti-subsidi-transjakarta-rp-6-triliun-tarif-bakal-naik
- Katadata (LPPD 2025, integration points): https://katadata.co.id/berita/nasional/6ac5c0b2aee3e/titik-integrasi-jaklingko-ditambah-dorong-penggunaan-kendaraan-umum
- Kontan:
  - 11.6% figure: https://nasional.kontan.co.id/news/tantangan-di-kota-besar-mendorong-warga-menggunakan-transportasi-publik
  - New KRL trainsets: https://industri.kontan.co.id/news/kci-pengadaan-30-rangkaian-krl-jabodetabek-sudah-di-tahap-mendekati-final
- Gebrak (KRL fare integration): https://www.gebrak.id/2026/06/kemenhub-pastikan-tarif-krl-tidak-naik-integrasi-dengan-mrt-transjakarta-disiapkan-agar-ongkos-lebih-murah.html
- Journalarta (MRT JakLingko readers): https://journalarta.com/news/2026/10/12/mrt-jakarta-integrasi-pembayaran-kue-12-oktober-2026/
- RCTI+/Okezone (2027 fare change): https://www.rctiplus.com/news/detail/okezone/5483491/mulai-1-januari-2027--tarif-transjakarta-dan-transjabodetabek-naik
- TransJakarta GTFS: https://gtfs.transjakarta.co.id/files/file_gtfs.zip · Mobility Database: https://mobilitydatabase.org/feeds/gtfs/mdb-1909 · Catalog: https://files.mobilitydatabase.org/feeds_v2.csv · Transitland: https://github.com/transitland/transitland-atlas/blob/main/feeds/transjakarta.co.id.dmfr.json
- Community GTFS on GitHub: https://github.com/open-krl/pipeline · https://github.com/sbenua/gtfs-jakarta-mrt · https://github.com/MuhammadNafishZaldinanda/gtfs-lrt-jabodebek · https://github.com/drestanto/gtfs-transum-jkt-unoff
- LRT Jakarta homepage: https://www.lrtjakarta.co.id/
- Gaduh, Gračner & Rothenberg (2019 working paper): https://gaduh.hosted.uark.edu/papers/GaduhEtAl%20-%202019%20-%20Life%20in%20the%20Slow%20Lane.pdf
- Hasanah & Chotib (2025), Jurnal Keselamatan Transportasi Jalan 12(2), DOI 10.46447/ktj.v12i2.722: https://ktj.pktj.ac.id/index.php/ktj/article/download/722/211
- IESR, Indonesia Sustainable Mobility Outlook 2025: https://iesr.or.id/wp-content/uploads/2025/07/Presentasi-Indonesia-Sustainable-Mobility-Outlook-2025-Ilham-Rizqian-Fahreza-Surya-Rahmi-Puspita-Sari-Faris-Adnan-Padhilah-IESR.pdf
- GoodStats (TJ 2024 = 383.2m): https://data.goodstats.id/statistic/transjakarta-angkut-383-juta-penumpang-sepanjang-2024-yoV5K
- Snippet only, not opened:
  - Bisnis, LRT Jabodebek 2025: https://ekonomi.bisnis.com/read/20260123/98/1946505/jumlah-pengguna-lrt-jabodebek-sentuh-288-juta-penumpang-sepanjang-2025
  - Bisnis, BPKP occupancy: https://ekonomi.bisnis.com/read/20230409/98/1645023/bpkp-sebut-okupansi-krl-baru-62-persen-begini-respons-mti
  - Bisnis, 2025 KRL timetable: https://ekonomi.bisnis.com/read/20250131/98/1835662/gapeka-2025-perjalanan-krl-ditambah-waktu-tunggu-makin-singkat
  - Bisnis, 2026 subsidy cuts: https://ekonomi.bisnis.com/read/20251229/98/1940220/tok-subsidi-transjakarta-mrt-lrt-jakarta-dipangkas-2026-tarif-bakal-naik
  - Bisnis, MRT subsidy: https://ekonomi.bisnis.com/read/20260129/98/1948466/mrt-jakarta-bidik-50-juta-penumpang-di-2026-meski-jatah-pso-susut
  - Bisnis, 2026 rail subsidy: https://ekonomi.bisnis.com/read/20250818/98/1903351/subsidi-pso-2026-capai-rp9-triliun-jatah-kereta-cs-paling-jumbo
  - Bisnis, BPTJ to Ditjen Intram: https://ekonomi.bisnis.com/read/20241029/98/1811641/kemenhub-usul-bptj-diganti-jadi-ditjen-integrasi-transportasi-dan-multimoda
  - iNews, LRT Jabodebek 2024: https://www.inews.id/finance/bisnis/lrt-jabodebek-angkut-21-juta-penumpang-di-2024-ketepatan-waktu-naik-jadi-9723-persen/all
  - Tempo English, fare cap: https://en.tempo.co/amp/1621928/transjakarta-mrt-and-lrt-integrated-tariff-takes-effect-thursday
  - ITDP Indonesia 2016: https://itdp-indonesia.org/2016/10/jakartans-lack-access-to-decent-public-transportation-report/
  - RCTI+, SH2 fare: https://www.rctiplus.com/news/detail/terkini/5440831/sah--tarif-transjakarta-blok-m-soetta-rp15-000--berlaku-1-september-2026
  - Otomotifnet, TJ 2018: https://otomotifnet.gridoto.com/read/231280919/tahun-2018-pengguna-transjakarta-melonjak-tajam-sampai-45-juta-orang
  - JaKita, TJ 2019: https://jakita.jakarta.go.id/file/magazine/eng/edisi_10_2021/files/basic-html/page6.html
  - Antara, paraphrase only: https://www.antaranews.com/berita/5397322/pramono-sebut-ramainya-penumpang-buat-lama-waktu-tunggu-transjakarta

Housekeeping: the disk filled up during the run. I deleted my own scratch downloads, which brought free space back to about 1.9 GB. The shared scratchpad still holds 4.6 GB that is not mine, and I left it alone.
