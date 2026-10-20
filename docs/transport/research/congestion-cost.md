# Jabodetabek transport, Q7 (how bad are the jams, incl. toll roads) and Q8 (what they cost)

**Notes.** I accessed every URL on 2026-10-20 unless a row says otherwise. "Our arithmetic" marks numbers I computed from cited figures; "UNVERIFIED" marks items I could not confirm. The shared web-search budget ran out partway, so after that point I used only direct fetches of known official URLs and no archive services. I wrote no files, and the temporary downloads in the scratchpad are deleted. I made no accounts. TomTom's page embeds an API key; I did not use it and it is not reproduced here. I quoted nothing from antaranews.com; one Okezone item that carries Antara wire copy is paraphrased only.

## Summary

1. Jakarta is among the world's most congested cities, but not the worst. TomTom's 2025 index, published 20 Jan 2026, ranks Jakarta's city centre 24th of 492 cities. Trips there took 59.8% longer than on empty roads, and 10 km took 26 min 19 s on average (22.8 km/h). In the evening peak, 10 km took about 39 minutes.
2. Toll roads do not escape the rush. At 18:00, TomTom's top road class (largely the toll network) in central Jakarta averaged 24 km/h against 68 km/h on empty roads. For 2025, Jasa Marga reports average volume-to-capacity ratios of 0.94–0.96 on Jakarta–Tangerang and 0.79–0.89 on the inner-city toll.
3. The picture since 2016 is bad and roughly flat. Congestion ran at 53–61% before COVID, fell in 2020–21, and was back at the same level or higher by 2024–25. TomTom changed its method several times, so only years within one edition can be compared. The widely reported jump "from 90th to 24th" comes from a change in the ranking metric: by congestion level, Jakarta was 25th in 2024 and 24th in 2025.
4. The clearest measured policy effect is a natural experiment. When Jakarta suddenly scrapped its 3-in-1 carpool rule in April 2016, peak delay on Jl. Sudirman rose from 2.1 to 3.1 min/km in the morning and from 2.8 to 5.3 min/km in the evening. The study's data are public under CC0, and our own rerun gave 2.14→3.06 and 2.83→5.16.
5. No official cost figure has a published method. The two best-documented estimates are the World Bank's (2019) and JICA's JUTPI-2 (2019).
   - The World Bank gives a deliberate floor: just under US$3 billion a year for Jabodetabek (about Rp 41 trillion), counting only extra time and fuel beyond a 25% congestion threshold.
   - JUTPI-2 gives Rp 100 trillion for 2018: Rp 40 trillion in vehicle costs plus Rp 60 trillion in lost time, about Rp 3 million per resident.
6. The famous "Rp 65 trillion a year, Bappenas" has no traceable method. The only Bappenas-branded Rp 65 trillion we found is in the 2004 JICA–Bappenas master-plan study, where it is the total discounted loss up to 2020, not a yearly figure.
7. Commuters feel it. BPS's 2019 survey of 3.26 million cross-district commuters found that 48% take an hour or more to reach work or school and 55% an hour or more to get home. Severe congestion was the worst travel experience for 69.5%.
8. We can measure part of this ourselves.
   - **Open to us:** Jakarta's transport agency publishes monthly peak speeds for 25 restricted roads and 41 corridors (sampled from Google Maps/Waze). The 3-in-1 data are public under CC0. TomTom allows non-commercial reuse of its published index with credit.
   - **Not open to us:** Waze, INRIX, and Google or TomTom raw data.

---

## 1. Severity over time

### 1.1 TomTom Traffic Index, Jakarta, every edition found

| Data year (published) | Congestion level | Time per 10 km / speed | Rush-hour time lost per year | World rank | Source (page) | Note |
|---|---|---|---|---|---|---|
| 2016 (Feb–Mar 2017) | 58% | – | – | 3rd of 390 | gpstracklog summary of the TomTom release (8 Mar 2017); World Bank *Time to ACT* p. 9 + note 17 ("third-most congested of 18 megacities", 58%) | old method |
| 2017 (shown in 2018 edition) | 61% (restated) | – | – | – | TomTom 2018-edition page, archived 2019-08-01 ("8% decrease since 2017"); detikOto 2019 | |
| 2018 (Jun 2019) | 53%; morning peak 63%, evening peak 88% | – | +19 min (AM) / +26 min (PM) per 30-min trip | 7th of 403 | TomTom page, archived 2019-08-01; BPTJ slide, JTTRI seminar 14 Feb 2020 (rank 7) | |
| 2019 (Jan 2020) | 53%; AM 62%, PM 87% | – | 174 h | 10th of 416 | TomTom page, archived 2020-02-01; detikOto Jan 2020 | |
| 2020 (early 2021) | 36%; AM 41%, PM 64% | – | 126 h | 31st (UNVERIFIED) | TomTom page, archived 2021-02-11 | COVID year |
| 2021 (early 2022) | 34% | – | 123 h | 46th | TomTom page, archived 2022-10-10; Satu Data Jakarta infographic | |
| 2022 (early 2023) | – | 22 min 40 s (city centre) | 106 h from congestion (214 h total driving), page defaults | 29th (ranked by travel time) | TomTom page, archived 2023-03-15 | new ranking metric |
| 2023 (Jan 2024) | – | 23 min 20 s | 117 h (225 h total driving) | 30th | TomTom page, archived 2024-01-10 | |
| 2024 (Jan 2025) | 43% | 25 min 31 s; 23.5 km/h | 108 h | **90th by travel time; 25th by congestion level** | TomTom page, archived 2025-01-17 | new city/metro definitions |
| 2025 (20 Jan 2026) | **59.8%** (city centre); 48.3% (metro) | **26 min 19 s; 22.8 km/h** (city); 21 min 26 s; 28.0 km/h (metro, our arithmetic) | **125 h** (city; 10 km each way, 230 working days); ≈84 h (metro, our arithmetic using TomTom's formula) | **24th of 492** (city, by congestion level); 41st of 492 (metro) | live city and ranking pages, data embedded in the page | method changed again |

In the 2025 edition, TomTom restates 2024 as 58.7%, 23.8 km/h (25 min 13 s) and about 123 h. The 2024 edition itself had said 43%, 25 min 31 s and 108 h. Compare years only within one edition.

### 1.2 TomTom 2025 detail, including toll roads

Field names in the page data are c = congestion %, v = speed, fv = free-flow speed. "Highways" is TomTom's top road class (FRC0, motorways/freeways). In Jakarta that is largely the toll network; that reading is ours.

| Measure (2025) | City centre | Metro |
|---|---|---|
| All roads, all hours | 59.8%; 22.8 km/h (free flow 36.5) | 48.3%; 28.0 (free flow 41.6) |
| Rush hours, AM+PM combined | 94.7%; 17.8 km/h (≈33 min 42 s per 10 km, our arithmetic) | 73.5%; 23.3 |
| Morning peak hour | 08:00: 66.9%; 21.0 km/h (≈28 min 34 s per 10 km) | 08:00: 58.7%; 25.6 |
| Evening peak hour | 18:00: 120.5%; 15.5 km/h (≈38 min 43 s per 10 km) | 17:00: 86.2%; 21.7 |
| Worst hour of the week | Wednesday 18:00: 128.5%; 15.0 km/h | Friday 18:00: 92.9%; 20.8 |
| Worst day | 28 May 2025 (110.2%) | 19 Dec 2025 (76.9%) |
| Monthly range | Apr 47.3% (Lebaran month) to Dec 67.8% | Apr 40.1% to Feb 53.7% |
| **Highways, all day** | 61.9%; 41.8 km/h (free flow 67.7) | 39.2%; 50.4 (free flow 70.2) |
| **Highways, AM peak** | 08:00: 78.0%; 37.7 km/h | 07:00: 63.8%; 43.1 |
| **Highways, PM peak** | **18:00: 178.5%; 24.1 km/h** | 18:00: 79.9%; 39.1 |
| Non-highways, all day | 59.5%; 20.4 km/h | 51.0%; 22.0 |
| Share of trip distance on highways | 20.7% | 38.0% |

**Trap in the ranking data.** The ranking table field labelled tLostRush (98 for the city, 66 for the metro) is **seconds lost per km**, not hours. TomTom's own page code multiplies it by 20 km × 230 days to get 125 h for the city, and the same formula gives ≈84 h for the metro (our decoding of the page's JavaScript).

### 1.3 What TomTom allows us to show

- **Allowed:** its press page permits use of the index contents "for non-commercial purposes with clear reference to TomTom International BV as its main source" (https://www.tomtom.com/traffic-index/press/).
  - The restriction on modifying or compiling is tied to commercial use.
  - So openstudy, being non-commercial with an unmonetised channel, can show the published figures and charts if each is credited "TomTom Traffic Index, TomTom International BV".
  - A multi-year series must label the method breaks.
- **Not open:**
  - The raw floating-car data.
  - Area Analytics and the APIs, which need an account and key.
  - The key embedded in the page, which must not be reused.

### 1.4 INRIX Global Traffic Scorecard (cite-only; inrix.com returns 403 to scripts)

| Year | Rank | Hours lost per driver | Source |
|---|---|---|---|
| 2016 | 22nd | – | Jakarta Post 26 Feb 2018 |
| 2017 | 12th of 1,360 cities in 38 countries; most congested of 10 Indonesian cities | – | Jakarta Post 26 Feb 2018 |
| 2022 | 16th | – | detikOto 27 Jun 2024 |
| 2023 | 10th | 65 h (+33% on 2022) | detikOto 27 Jun 2024 |
| 2024 | 7th | 89 h (+37%); central-Jakarta speed ≈20 km/h (13 mph) | detikOto 7 Jan 2025 |
| 2025 | Scorecard released 1 Dec 2025; **no Jakarta figure found** | – | INRIX blog 15 Dec 2025 |

### 1.5 Academic and independent measurements

- **World Bank, *Time to ACT* (2019).** CC BY 3.0 IGO, so safe to show with credit. Based on Google Traffic API data.
  - DKI Jakarta's congestion intensity is 59% in the evening peak hour (17–18h), against a 27% average across 28 metro areas.
  - Large metros, Jakarta included, average 24–27 km/h at the peak hour; central Jakarta's core is 18 km/h.
  - Pages 263–264, Figs 7.2–7.3. The year of the data pull is not stated in the pages I read.
- **Akbar, Couture, Duranton & Storeygard**, NBER w31642 (Aug 2023): 1,200+ cities, built from simulated Google Maps trips (12.8 million trips in 29 Indonesian cities).
  - Jakarta's own index does not appear in the paper text, and no city-level release was found. **Not reusable.**
  - The India-only companion paper (AER 2023) has public replication files (openICPSR 182681).
- **Castrol Magnatec Stop-Start Index (2015, TomTom data):** Jakarta worst, at 33,240 stop-starts per driver per year. Cited in the Hanna et al. NBER paper, footnote 4. Cite-only and old.

### 1.6 Official Indonesian speed measurements (Dishub DKI, Satu Data Jakarta)

The method, as published: "Pengambilan sampel kecepatan rata-rata menggunakan aplikasi Google Maps/Waze". Morning peak is 06:00–10:00 and evening peak 16:00–21:00. **This series is therefore not independent of Google.** All means below are our arithmetic: unweighted averages across roads.

| Dataset | Year | Mean peak speed | Rows | Note |
|---|---|---|---|---|
| 41 corridors | 2019 | 25.8 km/h (AM 27.7, PM 23.9); Dishub's own targets averaged 21.3 | 984, monthly by direction | |
| 41 corridors | 2020 | AM 26.6, PM 24.3 | 41 | lists bottleneck points |
| 41 corridors | 2022 | 25.0 (months 24.4–27.0) | 492 | |
| "41 corridors" | 2023 | 32.3 | 576 (48 roads × 12 months) | different road set, so a break in the series |
| 25 restricted (odd-even) roads, daily | 2023 | 29.2 | 9,125 | |
| Same 25 roads, monthly | 2024 | 25.7 | 300 | Jan 19.4 rising every month to Dec 27.6: possible running average |
| Same | 2025 | 26.7 (27.7 excluding 11 zero entries) | 300 | |
| Same | Jan–Aug 2026 | ≈29.1 excluding zeros | 200 | 19 zeros in 2025–26 are missing values |

- **Official article** (Satu Data Jakarta, 19 Feb 2026): October 2025 averaged 26.75 km/h, 1.91 slower than September and 0.59 slower than October 2024; July 2025 was the fastest month at 31.27. Our recomputation matches all of these.
- **Jabodetabek transport master plan (RITJ, Perpres 55/2018) targets**, as stated by BPTJ (2020 slide) and the Cabinet Secretariat (4 Feb 2019): average peak speed of 30 km/h, 60% public-transport share, trips of at most 1.5 h.
- **BPTJ head, Dec 2017:** road volume-to-capacity ratio "close to 1" (Okezone, Antara wire, paraphrased).

### Section 1 at a glance

- **(a) Safe to show:** the TomTom tables (credited), World Bank figures, Dishub open data (with the method note), and INRIX ranks credited to the scorecard via press.
- **(b) Can measure or recompute:**
  - Dishub series via the Satu Data API (POST `https://satudata.jakarta.go.id/backend/api/v2/satudata/detail` with `{"kategori":"dataset","page_url":<slug>}`).
  - Licence: none stated in the metadata; contact pusdatin.dishub.
  - TomTom's published hour-of-week and monthly values can be charted non-commercially.
- **(c) Cite-only:** INRIX, Castrol, Akbar et al.
- **(d) Contradictions:**
  - the "90th → 24th" metric switch;
  - TomTom's restated 2024 values;
  - tLostRush means seconds per km, not hours;
  - breaks in the Dishub series.
- **(e) Gaps:**
  - no official all-network speed series;
  - the BPTJ site (bptj.dephub.go.id) timed out;
  - TomTom's 2020 rank is unverified;
  - INRIX 2025 has no Jakarta value.

---

## 2. Toll roads

### 2.1 Jasa Marga annual transaction volumes (million vehicle transactions per year)

| Section | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2025 per day (our arithmetic) |
|---|---|---|---|---|---|---|---|---|---|
| Cawang–Tomang–Pluit (inner ring, west/south half) | 212.4 | 210.8 | 152.6 | 163.0 | 190.2 | 199.1 | 200.2 | 199.2 | ≈546k |
| Jakarta–Cikampek | 181.0 | 158.3 | 138.4 | 150.0 | 163.7 | 166.0 | 164.3 | 163.2 | ≈447k |
| Jagorawi | 148.5 | 151.9 | 123.1 | 131.4 | 145.9 | 151.5 | 154.8 | 155.5 | ≈426k |
| Jakarta–Tangerang | 138.0 | 137.8 | 112.2 | 121.3 | 136.8 | 142.9 | 144.7 | 146.1 | ≈400k |
| Sedyatmo (airport) | 84.2 | 82.1 | 48.3 | 51.3 | 71.5 | 79.3 | 80.3 | 80.2 | ≈220k |
| JORR non-S* | 89.2 | 80.7 | 65.4 | 70.1 | 81.6 | 86.9 | 54.8 | 54.3 | ≈149k |
| Pondok Aren–Ulujami* | 34.9 | 3.0 | 2.1 | 2.2 | 2.8 | 3.2 | 34.0 | 34.2 | |
| Ulujami–Kebon Jeruk (joint venture) | 29.6 | 22.3 | not collected | not collected | not collected | +7.6% | 21.6 | 22.1 | |
| Cengkareng–Batuceper–Kunciran / Kunciran–Serpong / Serpong–Cinere | – | –/0.6/– | | | 18.0/10.6/3.5 | 21.6/13.6/4.3 | 24.5/15.3/7.9 | 25.8/16.6/8.8 | |

Sources: Jasa Marga annual reports. AR2019 PDF pp. 205–206; AR2021 pp. 292–294; AR2023 pp. 309–311; AR2025 pp. 323–325.

- The table rows are toll **transactions**, not distinct vehicles; their meaning depends on open or closed toll systems.
- \*Series break: the JORR tariff integration in 2019 cut Pondok Aren transactions by 91%, and AR2025 re-allocates volumes between JORR non-S and Pondok Aren.
- Jakarta–Cikampek is reported as 83 km in 2019/2021 and 72.5 km in 2023/2025, another definition change.
- The MBZ elevated road (36.4 km, opened 2019) is integrated with Jakarta–Cikampek and has no separate transaction count.
- Jasa Marga-group toll roads in Jabodetabek carried ≈925 million transactions in 2025, about 2.5 million a day and ≈71% of the group's 1,306 million (our arithmetic).

### 2.2 Average volume-to-capacity (V/C) ratios, Jasa Marga

Each cell shows direction A / direction B; the reports do not define A/B or the time period.

| Section | AR2019 | AR2021 | AR2023 | AR2025 |
|---|---|---|---|---|
| Jagorawi | 0.57/0.58 | 0.4/0.4 | 0.54/0.54 | 0.57/0.58 |
| Cawang–Tomang–Pluit + Sedyatmo | 0.77/0.74 (incl. Jakarta–Tangerang) | 0.5/0.5 (incl. Jakarta–Tangerang) | 0.76/0.82 | **0.79/0.89** |
| Jakarta–Tangerang | (included above) | (included above) | 0.88/0.90 | **0.94/0.96** |
| JORR E1–E3 | 0.50/0.55 (whole non-S) | 0.5/0.5 | 0.59/0.52 | 0.66/0.61 |
| Jakarta–Cikampek (at grade) | 0.75/0.73 | 0.6/0.6 | 0.54/0.53 | 0.60/0.59 |
| MBZ elevated | – | 0.51/0.51 | 0.64/0.68 | 0.56/0.58 |

Pages: AR2025 PDF pp. 311, 318, 321; AR2023 pp. 297, 304, 307; AR2021 pp. 281, 284; AR2019 pp. 196–199. Jasa Marga's own operating aim is a V/C ratio "close to 0.8" (AR2023 p. 293).

### Section 2 at a glance

- **(a) Safe to show:** volumes and V/C ratios with page citations, and the TomTom highway speeds from §1.2.
- **(b) Can measure or recompute:**
  - a 2018–2025 series compiled from the annual-report PDFs (copyrighted documents; the facts are citable);
  - older reports going back to 2007 are on investor.jasamarga.com/ar.html.
- **(c) Cite-only:** none of the above.
- **(d) Contradictions:**
  - Jasa Marga reports 100% compliance with minimum service standards, while V/C is near 1 on Jakarta–Tangerang (different metrics);
  - the section breaks noted under the tables.
- **(e) Gaps:**
  - **No open toll-traffic data found.** BPJT (bpjt.pu.go.id) has no traffic dataset, only a public-information (PPID) request form, and Satu Data Jakarta has none.
  - Other operators are not covered: CMNP (inner-ring north/east, site unreachable), JORR S, JORR W1, Becakayu, and the new inner-city elevated tolls.

---

## 3. Policies and their measured effects

### 3.1 3-in-1 carpool rule and the 2016 natural experiment (Hanna, Kreindler & Olken, *Science* 357:89–93, 7 Jul 2017)

**History** (supplementary materials):
- Introduced March 1992, mornings 06–10.
- December 2003: evening added; hours became 07–10 and 16–19.
- September 2004: evening changed to 16:30–19.
- Lifting announced 29 Mar 2016, effective 7 days later; permanently scrapped 10 May 2016.
- Wikipedia/Okezone say 16 May 2016, and Wikipedia says the rule started 23 Dec 2003.

| Result | Value | Source |
|---|---|---|
| Delay on former 3-in-1 roads, morning peak | 2.1 → 3.1 min/km (≈28.6 → 19.4 km/h, our arithmetic) | *Science* abstract (PubMed 28684524) |
| Delay, evening peak | 2.8 → 5.3 min/km (≈21.4 → 11.3 km/h) | same |
| Range across counterfactuals | +39–45% morning; +69–85% evening | NBER w23295 |
| 19:00–20:00, never restricted | +50–53% | NBER w23295 |
| Parallel alternate routes, evening | about +13% | NBER w23295 |
| **Our rerun** (Sudirman, weekdays, distance-weighted; 31 Mar–4 Apr vs 6 Apr–8 May 2016) | 2.14→3.06 min/km (AM); 2.83→5.16 (PM); Rasuna Said PM 4.35→4.83 | Harvard Dataverse doi:10.7910/DVN/48U7GP |

- **Data:** CC0 1.0, unrestricted. Google Maps Distance Matrix queries every 10–20 minutes on 3 routes (31 Mar–8 May 2016) and 12 routes (28 Apr–16 Aug 2016), plus code.
- **Residual risk:** the travel times came from Google Maps; the authors' CC0 deposit is what governs our reuse.

### 3.2 Odd-even plate rule (ganjil-genap)

- **Timeline:**
  - trial on Sudirman 27 Jul 2016 (Wikipedia, citing Kompas);
  - Pergub 164/2016, updated by Pergub 155/2018;
  - toll-gate enforcement from 12 Mar 2018 and 30 Apr 2018 (Cabinet Secretariat, 4 Feb 2019);
  - currently 25 roads (the Dishub dataset list).
- **Measured effects found:** Polda Metro Jaya's 22 Sep 2016 survey showed speed +2% and travel time −2%, while congestion on alternative roads rose 13% (Jakarta Post, 7 Oct 2016, quoting AKBP Budiyanto).
- **Not found (UNVERIFIED):** Dishub/BPTJ evaluations of the 2018 toll-gate scheme, the 2018 Asian Games expansion, and the September 2019 expansion.
- **(b) Measure ourselves:** Dishub's 2019 monthly corridor data allow a before/after check around the 2019 expansion, but there is no control group, so the result would be weak.

### 3.3 Electronic road pricing (ERP)

- **2016 Dishub plan:** 49 gantry locations on 2 first corridors, Blok M–Kota and Rasuna Said (Satu Data Jakarta dataset).
- **2018:** ERP said to be planned for 2019, Phase 1 Senayan–Bundaran HI (Jakarta Post via Wikipedia, UNVERIFIED directly).
- **Aug 2020:** Dishub head Syafrin Liputo said ERP and high parking fees could come "within 1–2 years" (detikFinance, 6 Aug 2020).
- **Now:** the Dishub dataset, current to Aug 2026, still names "ERP dan Ganjil-Genap" as the restriction policies on the same 25 odd-even roads. Our inference is that ERP is not operating. Its 2023–2026 status is UNVERIFIED.

### Section 3 at a glance

- **(a) Safe to show:** the Hanna et al. figures and our rerun, and the Polda 2016 percentages, credited to police data as reported.
- **(b) Can measure or recompute:** the CC0 3-in-1 data; the Dishub 2019 corridor data for a weak odd-even check.
- **(c) Cite-only:** ERP plans and dates.
- **(d) Contradictions:** the 3-in-1 start and end dates.
- **(e) Gaps:** official odd-even evaluations; ERP status.

---

## 4. Cost of congestion

### 4.1 Every estimate found

| Estimate | Year covered | Area | Who (where reported) | Method / components |
|---|---|---|---|---|
| Rp 5.5T/yr (vehicle costs 3.0 + time 2.5) | ≈2002 | Jabodetabek | SITRAMP, JICA–Bappenas, Mar 2004, summary §2.2 | vehicle operating cost + time |
| **Rp 65T, cumulative present value to 2020** (vehicle costs 28.1 + time 36.9) | 2004–2020 | Jabodetabek | SITRAMP §3.4 | "do nothing" vs master plan; 12% discount rate; Jan 2003 prices (US$1 = Rp 8,900) |
| Rp 12.8T/yr | ~2010 | Jakarta | UKP4, the presidential delivery unit (Jakarta Post, 11 Oct 2010) | none given |
| Rp 43T/yr | ~2010 | Jakarta | "World Bank" (Jakarta Post, 11 Oct 2010) | none given |
| Rp 46T (2010), Rp 35T (2009) | 2009–10 | Jakarta | Dishub head Udar Pristono (Jakarta Post, 16 Mar 2011) | fuel, lost work hours, maintenance; no method |
| ≥Rp 28.1T/yr (fuel 10.7, productivity 9.7, health 5.8, public-transport operators 1.9) | ~2010 | Jakarta | Transport Ministry official (Jakarta Post, 16 Mar 2011) | matches Firdaus Ali's (UI) figures |
| Rp 67.5T ≈ US$4.7–5bn | 2017 | DKI Jakarta | Bappenas (minister Bambang Brodjonegoro, Oct 2017; Jakarta Post 26 Feb 2018) | no method published |
| Rp 100T | 2017 | Jabodetabek | BPTJ head, citing Bappenas (3 Dec 2017) | none |
| **≈US$2.94bn ≈ Rp 41T** (DKI US$2.60bn); all 28 metros just over US$4bn (0.5% of GDP) | ≈2018 Google data | Jabodetabek | **World Bank, *Time to ACT*, pp. 9, 30 (note 18), 264–266** | extra time beyond 1.25× free-flow time (free flow = fastest typical time, ~2–3 a.m.) + extra fuel; US$1 = Rp 14,000; "lower-bound estimates" |
| Rp 42.4T/yr (time + fuel only) | – | Jabodetabek | BPTJ slide (Feb 2020), citing the World Bank | ≈ the World Bank figure |
| **Rp 100T** (vehicle costs 40 + time 60) ≈ Rp 3M per person ≈ 4% of regional GDP | 2018 | Jabodetabek | **JUTPI-2 team head Junkichi Kano** (Tempo, 24 Oct 2019) | JUTPI-2 2018 survey; value-of-time assumptions unpublished |
| Rp 65T/yr | – | Jabodetabek | President Jokowi citing Bappenas (Cabinet Secretariat, 19 Mar 2019; 4 Feb 2019 lists health, environment, operating, fuel and productivity as components) | none published |
| Rp 65T/yr "World Bank 2019" | – | Jakarta | Transport minister Budi Karya (detik, 6 Aug 2020) | does not match the World Bank report |
| Rp 71.4T **and** Rp 7.4T in the same article | – | six metro areas, fuel | BPTJ head Polana Pramesti (Bisnis, 28 Apr 2021) | 2.2 million litres a day wasted |
| Rp 71.4T/yr | pre-2020 | Jabodetabek | Djoko Setijowarno, his own estimate (detik, 12 Feb 2023) | fuel + time |
| Rp 65T/yr | – | Jabodetabek | Transport Ministry's Tonny Agus Setiono (KabarBursa, 11 Mar 2024) | parts, fuel, waiting time; no formula |
| Rp 100T/yr | 2019 study | Jabodetabek | Deputy Governor Rano Karno (detik, 30 Aug 2025), "Bappenas & JUTPI II 2019" | |

### 4.2 Premise check: "Rp 65 trillion a year (Bappenas)"

- No Bappenas document with an annual Rp 65 trillion and a method was found.
- The same number, split the same way (28.1 + 36.9), is in the JICA–Bappenas SITRAMP study of 2004. There it is the total discounted loss to 2020: "akumulasi kerugian ekonomi akan mencapai Rp. 65 triliun".
- So the yearly reading is very likely a misquote. An alternative is that it is a rounding of Bappenas's 2017 Rp 67.5 trillion for DKI Jakarta.
- The "Rp 100 trillion" figure traces cleanly only to JUTPI-2's 2018 estimate. That estimate's value-of-time and free-flow assumptions are unpublished; Kano called it identical to a Bappenas survey we could not find.

### 4.3 Why the estimates differ

- **Threshold:** the World Bank counts only delay beyond 25% above free flow. Its note 18 says counting all delay would make the cost about four times larger: ≈US$11.8bn, or ≈Rp 165T, for Jabodetabek (our arithmetic). JUTPI's Rp 100T sits between Rp 41T and Rp 165T.
- **Scope:** DKI only vs Jabodetabek; time and fuel only vs health, environment and crashes.
- **Year and prices:** the Rp 100T is 2018 money.
- **The Rp 71.4T figure:** the article attributes it to fuel waste of 2.2 million litres a day. That is 2.2M × 365 × about Rp 10,000 ≈ Rp 8T (our arithmetic), which matches Rp 7.4T. Rp 71.4T cannot be fuel alone.

### 4.4 Time lost per person

| Number | Year | Source | Page / table | Note |
|---|---|---|---|---|
| 3,259,894 cross-district commuters (11% of residents aged 5+) | Apr 2019 | BPS *Statistik Komuter Jabodetabek 2019* (released 4 Dec 2019) | exec. summary p. vii | |
| Trip to work/school: <30 min 17.6%; 30–59 min 34.6%; 60–89 min 25.1%; 90–119 min 13.2%; 120+ min 9.4% → **47.8% take ≥1 h** | 2019 | same | Table 19 (p. 21) | trip time includes waiting for public transport |
| Trip home: **54.7% take ≥1 h**; 14.1% take ≥2 h | 2019 | same | Table 20 | |
| Exceeding the master plan's 1.5 h limit: 22.6% one way (going), 28.5% coming home | 2019 | our arithmetic from Tables 19–20 | | links to the 1.5 h target |
| ≈2 h 13 min per day round trip | 2019 | our rough arithmetic (class midpoints, 135 min assumed for "120+") | | |
| "Severe congestion" as worst travel experience: 69.5%; motorcycle 63.3%, public transport 26.9% | 2019 | BPS | exec. summary p. viii | |
| 125 h/yr lost ≈ 33 min per working day | 2025 | TomTom (city centre, 10 km each way) | | |
| 89 h/yr per driver | 2024 | INRIX | | cite-only |
| Rp 3 million per person per year | 2018 | JUTPI-2 | | |

BPS publications may be reused non-commercially; commercial use needs written permission.

### Section 4 at a glance

- **(a) Safe to show:**
  - the World Bank floor (CC BY);
  - JUTPI-2's Rp 100T with its split, labelled as a JICA-team estimate;
  - SITRAMP's numbers, correctly framed;
  - BPS travel times.
- **(c) Cite-only, flagged:** the Rp 65T and Rp 67.5T figures.
- **(e) Gaps:**
  - no Bappenas method document;
  - the JUTPI-2 report is not online;
  - the World Bank's value of time is not stated in the pages read;
  - no BPS commuter survey after 2019 was checked.

---

## What we can measure ourselves

| Source | What | Coverage | Access / licence | Verdict |
|---|---|---|---|---|
| Satu Data Jakarta: Dishub restricted-road speeds | monthly peak speed for 25 roads (daily in 2023) | 2023 – Aug 2026 | open portal, JSON API; licence not stated | **Usable** with caveats (Google/Waze-sampled; zeros; 2024 smoothing) |
| Satu Data Jakarta: 41 corridors | morning/evening speeds, targets, bottlenecks | 2019, 2020, 2022, 2023 | same | usable; breaks in series |
| Hanna et al. replication data | Google travel times every 10–20 min on 15 routes | 31 Mar – 16 Aug 2016 | **CC0** | **Tested: reproduces the published results** |
| TomTom index pages | annual, monthly and hour-of-week congestion and speed; city vs metro; highways vs other roads | 2024–2025 now; older as published | non-commercial reuse with credit | show as published |
| Jasa Marga annual reports | transactions and V/C per section | 2007–2025 PDFs | facts citable | compile with page refs |
| BPS Komuter 2019 | travel-time distribution, modes | Apr 2019 | non-commercial reuse OK | usable |
| World Bank *Time to ACT* | congestion intensity, costs | ≈2018 | CC BY 3.0 IGO | usable |
| OpenStreetMap + a routing engine | free-flow travel times only | current | ODbL | gives only half of a congestion ratio |
| Sentinel-5P TROPOMI NO₂ | midday (~13:30) NO₂ | 2018– | Copernicus free and open | proxy for traffic emissions, not congestion; no night-time product |
| Google COVID-19 Community Mobility Reports | mobility by place type | Feb 2020 – Oct 2022 | public CSV; terms to check | mobility, not congestion |

**Not open to us:**
- **Waze for Cities:** a partnership "between waze and municipal governments or transit agencies".
- **TomTom, HERE and Google APIs:** need an account and key; terms forbid storing results.
- **INRIX.**
- **Uber Movement:** movement.uber.com now redirects to a decommissioning page. Jakarta coverage is UNVERIFIED and unlikely.
- **Akbar et al. city indices:** never released.
- **Mobile-network data:** commercial.
- **Operator gate-level counts:** only through a public-information (PPID) request.
- **Google Environmental Insights Explorer:** not checked.

## Cross-checks to pre-register

1. **3-in-1 rerun.** Tolerance ±0.2 min/km against *Science* (2.1→3.1; 2.8→5.3). **Passed:** 2.14→3.06 and 2.83→5.16.
2. **Evening worse than morning.** Expect PM < AM in at least 75% of Dishub 2019 corridor-months. TomTom, the World Bank and Hanna et al. all agree on the direction.
3. **TomTom vs Dishub 2025.** Predict TomTom's city rush-hour speed (17.8 km/h) is below Dishub's 25-road peak mean (26.7–27.7 km/h), because Dishub samples main arterials only.
4. **Toll saturation.** Jasa Marga V/C ≥0.8 on the inner-city toll and Jakarta–Tangerang should coincide with TomTom metro highway rush-hour congestion ≥60%. 2025: 72.1%, consistent.
5. **Cost bracket.** Our own bottom-up estimate (delay × trips × value of time + fuel) must fall within Rp 41–165T in 2018 prices; otherwise we report the gap.
   - One illustration: 125 h × about Rp 31,000 an hour (Jakarta's 2025 minimum wage of Rp 5,396,761 a month ÷ 173 h; the wage is from memory and needs verifying) ≈ Rp 3.9M per commuter per year, close to JUTPI's Rp 3M per person.
6. **Hours lost.** Our estimate for a 10 km-each-way commute should fall within 60–130 h a year (TomTom 2025: 125 h city / ≈84 h metro; INRIX 2024: 89 h).

## Unverified or contradicted

1. **"Rp 65T a year":** attributed variously to Bappenas, the World Bank and the Transport Ministry; no method anywhere. It matches SITRAMP's cumulative 2004–2020 present value. The World Bank's own Jabodetabek figure is ≈Rp 41T.
2. **World Bank project document (PID P169548, 1 Apr 2020),** seen via a third-party mirror (ewsdata.rightsindevelopment.org): >US$4bn for Greater Jakarta and ≥US$5.6bn nationally. The 2019 report says just under US$3bn and just over US$4bn.
3. **Rp 71.4T vs Rp 7.4T:** in the same BPTJ article.
4. **TomTom:** the "90th→24th" metric switch; 2024 restated (43% vs 58.7%; 25:31 vs 25:13; 108 h vs ≈123 h); tLostRush is seconds per km.
5. **Dishub:** the 2023 "41-corridor" set (48 roads, about 32 km/h) is not comparable; the 2024 monthly values rise every month; zeros mean missing.
6. **3-in-1 dates:** 1992 vs 2003 start; 10 vs 16 May 2016 end.
7. **UNVERIFIED:**
   - TomTom 2020 rank 31;
   - INRIX 2021 "222nd, 28 h" (seen only in a search summary; implausible);
   - INRIX 2025 for Jakarta;
   - Jakarta Globe "US$7.4bn (Bappenas)", known only via Wikipedia;
   - 2018–2019 odd-even evaluations and the expansion dates;
   - ERP status 2023–2026 (draft bylaw, tariffs);
   - whether the master plan's 30 km/h target covers all traffic or public transport only (check the Perpres 55/2018 text);
   - the minimum service standard for toll-road speed (Permen PU 16/2014, from memory);
   - the year of the World Bank's data pull;
   - Uber Movement and Google EIE coverage of Jakarta.

## Sources (accessed 2026-10-20)

- TomTom Jakarta page: https://www.tomtom.com/traffic-index/jakarta-traffic/ (redirects to /traffic-index/city/jakarta/)
- TomTom ranking: https://www.tomtom.com/traffic-index/ranking/
- TomTom methodology: https://www.tomtom.com/traffic-index/about/
- TomTom press and reuse terms: https://www.tomtom.com/traffic-index/press/
- TomTom newsroom, 20 Jan 2026: https://www.tomtom.com/newsroom/explainers-and-insights/tomtom-traffic-index-2026-headline-numbers/
- Archived TomTom pages (fetched before the search cap):
  - http://web.archive.org/web/20190801045824/https://www.tomtom.com/en_gb/traffic-index/jakarta-traffic/
  - …/web/20200201130300/https://www.tomtom.com/en_gb/traffic-index/jakarta-traffic/
  - …/web/20210211100926/https://www.tomtom.com/en_gb/traffic-index/jakarta-traffic/
  - …/web/20221010112515/https://www.tomtom.com/traffic-index/jakarta-traffic/
  - …/web/20230315073819/https://www.tomtom.com/traffic-index/jakarta-traffic/
  - …/web/20240110235006/https://www.tomtom.com/traffic-index/jakarta-traffic/
  - …/web/20250117042432/https://www.tomtom.com/traffic-index/jakarta-traffic/
- TomTom 2016 release summary: https://gpstracklog.com/2017/03/tomtom-study-reveals-global-traffic-congestion-at-all-time-high.html
- detikOto 22 Jan 2026: https://oto.detik.com/berita/d-8318769/5-kota-termacet-di-indonesia-nomor-1-bukan-jakarta
- detikOto (rank 10, 2019; seen in search results only): https://oto.detik.com/berita/d-4879161/jakarta-peringkat-10-kota-termacet-di-dunia-2019
- Satu Data Jakarta infographic (rank 46, 2021): https://satudata.jakarta.go.id/statistik-sektoral/infografis-dki-jakarta-meraih-peringkat-ke-46-pad-indeks-kemcaetan-dunia-tahun-2021
- INRIX 2016–17 and Bappenas Rp 67.5T: https://www.thejakartapost.com/news/2018/02/26/jakartas-traffic-worse-in-2017-survey.html
- INRIX 2023: https://oto.detik.com/berita/d-7410842/jakarta-peringkat-10-kota-paling-macet-di-dunia
- INRIX 2024: https://oto.detik.com/berita/d-7720803/jakarta-kota-termacet-ketujuh-di-dunia
- INRIX 2025 blog: https://inrix.com/blog/congestion-up-fatalities-down-what-the-2025-inrix-global-traffic-scorecard-reveals/
- World Bank *Time to ACT* (2019), doi:10.1596/978-1-4648-1389-4, CC BY 3.0 IGO: https://openknowledge.worldbank.org/server/api/core/bitstreams/8384db3b-0237-5f8c-8ca6-7f8e61296ac9/content
- World Bank publication page: https://www.worldbank.org/en/country/indonesia/publication/augment-connect-target-realizing-indonesias-urban-potential
- World Bank PID P169548 (mirror): https://ewsdata.rightsindevelopment.org/files/documents/48/WB-P169548_iKwlh0u.pdf
- Hanna, Kreindler & Olken:
  - *Science* abstract: https://pubmed.ncbi.nlm.nih.gov/28684524/
  - NBER working paper: https://www.nber.org/papers/w23295
  - supplementary materials: https://economics.mit.edu/sites/default/files/publications/aan2747_Hanna_SM.pdf
  - data: https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/48U7GP
- Akbar et al.: https://www.nber.org/papers/w31642; India replication: https://www.openicpsr.org/openicpsr/project/182681/version/V1/view
- Jasa Marga annual reports:
  - https://investor.jasamarga.com/misc/AR/AR2025.pdf
  - …/AR2023.pdf
  - …/AR-2021.pdf
  - …/AR-2019.pdf
  - list of reports: https://investor.jasamarga.com/ar.html
- BPJT: https://bpjt.pu.go.id/ and https://bpjt.pu.go.id/form-permohonan-informasi-publik/
- Satu Data Jakarta datasets:
  - https://satudata.jakarta.go.id/open-data/kecepatan-rata-rata-di-ruas-jalan-yang-dikenakan-kebijakan-pembatasan-lalu-lintas-pada-jam-sibuk
  - …/kecepatan-rata-rata-di-ruas-jalan-yang-dikenakan-kebijakan-pembatasan-lalu-lintas-pada-jam-sibuk-tahun-2023
  - …/kecepatan-rata-rata-di-41-koridor-jalan-utama-pada-jam-sibuk-tahun-2019
  - …/kecepatan-rata-rata-di-41-koridor-jalan-utama-pada-jam-sibuk-tahun-2020
  - …/kecepatan-rata-rata-di-41-koridor-jalan-utama-pada-jam-sibuk-tahun-2022
  - …/kecepatan-rata-rata-di-41-empat-puluh-satu-koridor-jalan-utama-pada-jam-sibuk
  - …/rencana-lokasi-penempatan-gantry-sistem-electronic-roas-pricing-erp
  - article: https://satudata.jakarta.go.id/statistik-sektoral/potret-kecepatan-rata-rata-tahun-2024-dan-2025
- BPS Komuter 2019: https://www.bps.go.id/id/publication/2019/12/04/eab87d14d99459f4016bb057/statistik-komuter-jabodetabek-2019.html
- SITRAMP (JICA–Bappenas, 2004): https://openjicareport.jica.go.jp/pdf/11763893_02.pdf (cover: …/11763893_01.pdf)
- JUTPI-2 (Tempo English, 24 Oct 2019; read via Wayback snapshot 2019-10-25 before the cap): https://en.tempo.co/read/1264081/traffic-jam-in-greater-jakarta-costs-rp100tn-jutpi
- Cabinet Secretariat: https://setkab.go.id/?p=155971 and https://setkab.go.id/pengelolaan-transportasi-jabodetabek/
- Jakarta Post 6 Oct 2017: https://www.thejakartapost.com/news/2017/10/06/jakarta-foots-us5b-annual-bill-for-traffic-jams-minister.html
- Okezone (Antara wire), 3 Dec 2017: https://economy.okezone.com/read/2017/12/03/320/1824396/macet-jabodetabek-bikin-rugi-rp100-triliun?page=all
- BPTJ slides, JTTRI seminar 14 Feb 2020: https://www.jttri.or.jp/seminar200214-44.pdf
- detikFinance 6 Aug 2020: https://finance.detik.com/berita-ekonomi-bisnis/d-5122066/waduh-macet-di-dki-jakarta-bikin-rugi-rp-65-t
- Bisnis 28 Apr 2021 (Wayback snapshot of 28 Apr 2021, read before the cap): https://ekonomi.bisnis.com/read/20210428/98/1387717/duh-kemacetan-lalu-lintas-bikin-negara-rugi-rp74-triliun
- detikFinance 12 Feb 2023: https://finance.detik.com/berita-ekonomi-bisnis/d-6564529/jakarta-makin-macet-negara-bisa-rugi-rp-71-100-t
- KabarBursa: https://www.kabarbursa.com/market-hari-ini/pemerintah-2023-duit-terbuang-capai-rp65-t-di-jalan-macet
- detikOto 30 Aug 2025: https://oto.detik.com/berita/d-8087291/macet-jabodetabek-bikin-rugi-rp-100-triliun-setara-6-kali-bangun-mrt
- Jakarta Post 2011: https://www.thejakartapost.com/news/2011/03/16/congestion-costs-jakarta-rp-46-trillion.html
- Jakarta Post 2010: https://www.thejakartapost.com/news/2010/10/11/time-money-health-lost-jakarta-gridlocks.html
- Jakarta Post / Asia News Network, 10 Nov 2025: https://asianews.network/?p=237664
- Odd-even 2016: https://www.thejakartapost.com/news/2016/10/07/odd-even-policy-working-decreasing-traffic-jams.html
- Wikipedia (secondary): https://en.wikipedia.org/wiki/Road_space_rationing and https://en.wikipedia.org/wiki/Transport_in_Jakarta
- Waze: https://www.waze.com/wazeforcities/ and https://support.google.com/waze/partners/answer/10618035
- Uber Movement (redirect checked): https://movement.uber.com/
