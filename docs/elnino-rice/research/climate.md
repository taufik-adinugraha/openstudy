# Climate research for the El Niño and rice revamp (Q1, Q2, Q9)

Prepared on 26 October 2026 for the revamp of "El Niño is back. Will Indonesia's rice harvest shrink, or just arrive late?". This is research only: nothing here has been published or committed as a check.

It answers three of the owner's climate questions:

- Q1: how strong this El Niño is;
- Q2: how El Niño reaches the rice fields;
- Q9: whether Java's rains are arriving later over the decades.

**How the evidence is written.** Each figure is one line with:

- an ID;
- the number, unit and period;
- the source, with publisher, title and date;
- the URL;
- an exact quote, always last on the line, in straight double quotes.

Matching rules for a checking script:

- A quote matches its source once runs of white space are collapsed to one space. Non-breaking spaces count as white space, and so do the line breaks inside table rows.
- Text is compared after Unicode NFKC normalisation, because some PDFs write ñ as n plus a combining tilde.
- Words split by a hyphen at a PDF line end are rejoined.
- A row from a data file is quoted as the row itself.

Two kinds of item have no checkable quote:

- **Paper abstracts** were read through OpenAlex, which rebuilds each abstract from a word index. Check those quotes against the publisher's page.
- **Our own measurements** say so and give the file and field instead of a quote.

Anything I could not check is marked **unverified**. The downloaded copies are in the session scratchpad (`/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/rice-research/climate/`), which is temporary.

## 1. Summary

1. **2026 is a strong El Niño, but not yet a record on NOAA's official index.** Since 1 February 2026 that index is the Relative Oceanic Niño Index (RONI). For July–September 2026 it is +1.69 °C, behind 1997 (+1.84) and ahead of 2015 (+1.54) and 2023 (+0.79) at the same point in the season.
2. **"Record +3.3 °C" is true only on the traditional weekly index.** CPC's weekly Niño 3.4 read +3.3 °C on 7 and 14 October 2026, above 2015's +3.0. That index includes the warming of the whole tropical ocean, which is why NOAA switched to RONI. NOAA gives an 83% chance that October–December reaches +2.5 °C on RONI. That would beat every event since 1950; the current record is +2.40 in Dec–Feb 1982/83.
3. **The Indian Ocean Dipole differed in each year.** It was extreme in 1997, weak in 2015 and strong in 2023 (+1.79 °C weekly, the second highest since 2001). For 2026, the Bureau of Meteorology (BoM) called it neutral on 22 October, with weekly values above the threshold for six weeks. BMKG already counts it as a cause of the late rains.
4. **Every one of these years delayed the rains:**
   - 1997: planting was delayed by up to two months.
   - 2015: FAO said the rains could be four to eight weeks late.
   - 2023: only 73 of 178 expected zones had rain by late October, and the season began at the end of November.
   - 2026: BMKG expects a late start in 529 of 699 season zones (61% of the land) and a shorter season in 482.
5. **Fires (provisional for 2026):**
   - 1997/98: 9.7 to 11.7 million ha burned.
   - 2015: 2.6 million ha, costing US$16.1 billion.
   - 2023: 1.16 million ha (SiPongi data, via a secondary source).
   - 2026: 107,465 ha officially for January–June. Our own satellite count for August to mid-October is second only to 2015.
6. **How El Niño reaches Indonesia.** The Walker circulation (the loop of air rising over Indonesia) weakens and the seas around Indonesia cool. The effect is strongest from June to November and fades once the wet season sets in. So El Niño mainly delays the start of the rains and dries the dry season; it does little to the rain at the peak of the wet season.
7. **A positive IOD adds dryness in September–November over southern Sumatra and Java.** In the case's own 45 seasons, Java's rains came very late in 1994, 2006 and 2019, which were positive-IOD years with a weak El Niño or none.
8. **Where it bites.** The effect is strong across the south (south Sumatra to Timor, southern Kalimantan and Sulawesi, part of Papua) and in Maluku and north Sulawesi. It is weak from north Sumatra to north-west Kalimantan. The rains begin around late August in north Sumatra and around mid-December in Timor.
9. **How much delay per degree:**
   - Papers: El Niño can delay the rains by up to two months (Naylor et al. 2007). A 30-day delay happened in 9–18% of years between 1983 and 2004.
   - The case's own fit is about 25 days later per 1 °C of July–September Niño 3.4 (Java, 1981–2025).
10. **Whether the rains are drifting later:**
    - No peer-reviewed observational study of Java's onset over 40+ years was found. Local station studies are mixed.
    - Model projections point to later, shorter rainy seasons.
    - With 45 seasons, a drift smaller than about ±4 days a decade cannot be told from zero once El Niño is allowed for.

## 2. Terms used once

| Term | Meaning |
|---|---|
| **Niño 3.4** | the sea-surface temperature (SST) anomaly in the central equatorial Pacific (5°N–5°S, 120°–170°W), the usual El Niño gauge |
| **ONI** (Oceanic Niño Index) | the three-month running mean of Niño 3.4; NOAA's traditional measure |
| **RONI** (Relative ONI) | Niño 3.4 minus the anomaly of the whole tropics (20°N–20°S), rescaled to the same spread; NOAA's official measure since 1 February 2026 |
| **Weekly Niño 3.4** | CPC's weekly satellite-and-buoy value (OISST), a traditional anomaly against 1991–2020 |
| **IOD** (Indian Ocean Dipole) and **DMI** (Dipole Mode Index) | the west-minus-east SST difference across the tropical Indian Ocean; positive means cool water off Sumatra and Java |
| **Walker circulation** | the east–west loop of air along the equator, rising over Indonesia and the warm western Pacific and sinking over the cool eastern Pacific |
| **Onset** | the start of the rainy season; BMKG's rule is the first dasarian (10-day period) with at least 50 mm, followed by two more such dasarian |
| **ZOM** (*zona musim*) | BMKG's season zone; Indonesia has 699 |
| **Season codes** | three months by initial: JAS = July–September, NDJ = November–January, and so on |

## 3. Q1. How strong is this El Niño, and how does it compare with 1997, 2015 and 2023?

### The answer in brief

**The index you pick decides whether 2026 is a record.**

- **Official RONI.** At the same point of the season (July–September), 2026 (+1.69 °C) is second only to 1997 (+1.84) since 1950. The ranking is my own reading of the RONI file. Its peak is still ahead.
- **Traditional measures.** 2026 is already above 1997, 2015 and 2023: weekly Niño 3.4 of +3.3 °C, and a legacy ONI of +2.16 for July–September.
- **Why they differ.** The traditional measures carry the general warming of the tropical oceans. NOAA's own reason for switching is that a relative index is "less sensitive to the chosen base climatology period".

**What NOAA expects.** El Niño keeps strengthening to the end of 2026, with an 83% chance that October–December RONI reaches +2.5 °C or more, which would beat every event since 1950. BoM expects a peak in November–December "as a very strong event".

**What is still provisional for 2026:**

- the latest RONI values (NOAA calls them an estimate);
- the weekly values;
- the IOD, which is not yet an event on BoM's definition;
- every 2026 rainfall, drought and fire figure.

| | 1997/98 | 2015/16 | 2023/24 | 2026/27 (provisional) |
|---|---|---|---|---|
| Peak RONI (official) | +2.28 (NDJ) | +2.25 (NDJ) | +1.42 (OND) | +1.69 so far (JAS, latest) |
| RONI at the same point (JAS) | +1.84 | +1.54 | +0.79 | +1.69 |
| Peak legacy ONI | +2.37 (NDJ) | +2.59 (NDJ) | +1.99 (NDJ) | +2.16 so far (JAS) |
| Peak weekly Niño 3.4 (traditional) | +2.3 (17 Dec 1997) | +3.0 (18 Nov 2015) | +2.1 (22 Nov 2023) | +3.3 (7 and 14 Oct 2026) so far |
| Peak monthly relative Niño 3.4 | +2.29 (Nov 1997) | +2.27 (Nov 2015) | +1.55 (Nov 2023) | +2.08 (Sep 2026) so far |
| Indian Ocean Dipole | extreme positive; DMI +1.28 (Nov) | weak positive; DMI peak +0.57 (Aug) | strong positive; BoM weekly +1.79 °C (week to 22 Oct); DMI +0.95 (Sep) | neutral on 22 Oct per BoM, weekly above threshold six weeks; BMKG +0.376 (Aug) |
| Rains | planting delayed up to two months; rains perhaps not before January | rains could be 4–8 weeks late; planting delays in East and Central Java | 73 of 178 expected zones had rain in late Oct; season began end of Nov | onset later than normal in 529 ZOM (61% of land); shorter season in 482 ZOM; 556 ZOM still dry on 22 Sep |
| Area burned | 9.7 → 11.7 million ha (revised) | 2.6 million ha (Jun–Oct) | 1.16 million ha (SiPongi, via a secondary source) | 107,465 ha Jan–Jun (official); Aug–mid-Oct satellite detections second only to 2015 (our own count) |

Reading the table:

- The 2023/24 event was only **moderate** on RONI (+1.42) but **strong** on the legacy ONI (+1.99). The page should say which index it uses whenever it calls an event strong.
- BMKG's 2026 figures are on a different basis from NOAA's official RONI: Niño 3.4 of +2.83 at the end of August, and a July–September index of +2.63 announced on 22 September, before September had ended. BMKG's index definition is **unverified**. Don't put BMKG and RONI values on one axis.
- The dashboard plan compares 2026's weekly Niño 3.4 with 1997, 2015 and 2023. If the weekly traditional series is kept, label it "traditional, includes ocean warming" and show RONI beside it. CPC still updates the legacy files.

### Evidence: the ocean indices

- **C1-01** NOAA CPC switched its official ENSO index to RONI on 1 Feb 2026. Source: NWS, Public Information Statement 26-05, "Implementing a Relative Oceanic Niño Index effective February 1, 2026", 13 Jan 2026. URL: https://www.weather.gov/media/notification/pdf_2026/pns26-05_Relative_ONI.pdf Quote: "The National Centers for Environmental Prediction (NCEP) Climate Prediction Center (CPC) informs the public of the shift to a Relative Oceanic Niño Index for the official monitoring and prediction of the El Niño-Southern Oscillation (ENSO) phenomenon, effective February 1, 2026."
- **C1-02** How RONI is made: Niño 3.4 minus the tropical-mean anomaly (20°N–20°S). Source: as C1-01. URL: https://www.weather.gov/media/notification/pdf_2026/pns26-05_Relative_ONI.pdf Quote: "This anomaly is computed by subtracting the average SST anomaly of the global tropics (20 degrees N to 20 degrees S) from the Niño 3.4 regional anomaly."
- **C1-03** Why: less dependent on the base period. Source: as C1-01. URL: https://www.weather.gov/media/notification/pdf_2026/pns26-05_Relative_ONI.pdf Quote: "the relative sea surface temperature index better identifies current and past El Niño and La Niña events because it is less sensitive to the chosen base climatology period."
- **C1-04** Legacy ONI and Niño 3.4 files continue. Source: as C1-01. URL: https://www.weather.gov/media/notification/pdf_2026/pns26-05_Relative_ONI.pdf Quote: "Importantly, the legacy Niño 3.4 and Oceanic Niño Index files will continue to be updated for users that require that continuity."
- **C1-05** The latest RONI values are provisional. Source: NOAA CPC, "Relative Oceanic Niño Index (RONI)" page, read 26 Oct 2026. URL: https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/ Quote: "Therefore, the most recent RONI values should be considered an estimate."
- **C1-06** RONI record: +2.40 °C, Dec 1982–Feb 1983. Source: NOAA CPC, RONI.ascii.txt (ERSSTv6, 1991–2020 base), read 26 Oct 2026. URL: https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt Quote: "DJF 1983 2.40"
- **C1-07** RONI peak 1997/98: +2.28 °C (NDJ 1997). Source: as C1-06. URL: https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt Quote: "NDJ 1997 2.28"
- **C1-08** RONI peak 2015/16: +2.25 °C (NDJ 2015). Source: as C1-06. URL: https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt Quote: "NDJ 2015 2.25"
- **C1-09** RONI peak 2023/24: +1.42 °C (OND 2023). Source: as C1-06. URL: https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt Quote: "OND 2023 1.42"
- **C1-10** RONI JAS 2026: +1.69 °C (latest value; provisional). Source: as C1-06. URL: https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt Quote: "JAS 2026 1.69"
- **C1-11** RONI JAS 1997: +1.84 °C. Source: as C1-06. URL: https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt Quote: "JAS 1997 1.84"
- **C1-12** RONI JAS 2015: +1.54 °C. Source: as C1-06. URL: https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt Quote: "JAS 2015 1.54"
- **C1-13** RONI JAS 2023: +0.79 °C. Source: as C1-06. URL: https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt Quote: "JAS 2023 0.79"
- **C1-14** Legacy ONI peak 1997/98: +2.37 °C (NDJ). Source: NOAA CPC, oni.ascii.txt (legacy ONI), read 26 Oct 2026. URL: https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt Quote: "NDJ 1997 28.96 2.37"
- **C1-15** Legacy ONI peak 2015/16: +2.59 °C (NDJ). Source: as C1-14. URL: https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt Quote: "NDJ 2015 29.15 2.59"
- **C1-16** Legacy ONI peak 2023/24: +1.99 °C (NDJ). Source: as C1-14. URL: https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt Quote: "NDJ 2023 28.55 1.99"
- **C1-17** Legacy ONI JAS 2026: +2.16 °C (latest). Source: as C1-14. URL: https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt Quote: "JAS 2026 29.12 2.16"
- **C1-18** Legacy ONI JAS 1997, 2015 and 2023: +1.79, +1.73 and +1.25 °C. Source: as C1-14. URL: https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt Quote: "JAS 1997 28.70 1.79"
- **C1-19** (The JAS 2015 and JAS 2023 rows of the same file.) Source: as C1-14. URL: https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt Quote: "JAS 2015 28.69 1.73"
- **C1-20** (Same file.) Source: as C1-14. URL: https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt Quote: "JAS 2023 28.21 1.25"
- **C1-21** CPC's ONI table on ERSSTv6 rounds to the same values: 1997 NDJ 2.4, 2015 NDJ 2.6, 2023 NDJ 2.0, 2026 JAS 2.2. It is an HTML table, so there is no single-line quote; **check by parsing the table**. Source: NOAA CPC, "Oceanic Niño Index (ONI)" (ERSSTv6), read 26 Oct 2026. URL: https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/oni/v6/ Quote: "Cold & Warm Episodes by Season(ERSSTv6)"
- **C1-22** The weekly series starts in September 1981. Source: NOAA CPC, wksst9120.for (weekly OISST v2.1, 1991–2020 base), read 26 Oct 2026. In each row the Niño 3.4 anomaly is the 6th number. URL: https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for Quote: "Weekly SST data starts week centered on 2Sept1981"
- **C1-23** Weekly Niño 3.4 peak 1997: +2.3 °C (week centred 17 Dec 1997). Source: as C1-22. URL: https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for Quote: "17DEC1997 26.6 3.7 28.4 3.2 28.9 2.3 28.9 0.5"
- **C1-24** Weekly Niño 3.4 peak 2015: +3.0 °C (18 Nov 2015), the highest before 2026 in this series. Source: as C1-22. URL: https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for Quote: "18NOV2015 23.8 2.0 28.0 2.9 29.8 3.0 30.3 1.7"
- **C1-25** Weekly Niño 3.4 peak 2023: +2.1 °C (22 Nov 2023). Source: as C1-22. URL: https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for Quote: "22NOV2023 24.0 2.0 27.4 2.3 28.9 2.1 30.1 1.5"
- **C1-26** Weekly Niño 3.4, 2026: +3.3 °C for 7 Oct. Preliminary. Source: as C1-22. URL: https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for Quote: "07OCT2026 26.1 5.2 29.0 4.1 30.0 3.3 29.9 1.3"
- **C1-27** Weekly Niño 3.4, 2026: +3.3 °C for 14 Oct, the latest row on 26 Oct. Preliminary. Source: as C1-22. URL: https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for Quote: "14OCT2026 26.2 5.2 29.2 4.2 30.0 3.3 29.7 1.1"
- **C1-28** Monthly relative Niño 3.4, September 2026: +2.08 °C. This is the "+2.1°C" in NOAA's October discussion, so the discussion now quotes relative values. Source: NOAA CPC, Rnino34.ascii.txt, read 26 Oct 2026. URL: https://www.cpc.ncep.noaa.gov/data/indices/Rnino34.ascii.txt Quote: "2026 9 2.08"
- **C1-29** Monthly relative Niño 3.4 record: +2.50 °C (January 1983). Source: as C1-28. URL: https://www.cpc.ncep.noaa.gov/data/indices/Rnino34.ascii.txt Quote: "1983 1 2.50"
- **C1-30** Monthly relative Niño 3.4, November 1997: +2.29 °C. Source: as C1-28. URL: https://www.cpc.ncep.noaa.gov/data/indices/Rnino34.ascii.txt Quote: "1997 11 2.29"
- **C1-31** Monthly relative Niño 3.4, November 2015: +2.27 °C. Source: as C1-28. URL: https://www.cpc.ncep.noaa.gov/data/indices/Rnino34.ascii.txt Quote: "2015 11 2.27"
- **C1-32** Monthly relative Niño 3.4, November 2023: +1.55 °C. Source: as C1-28. URL: https://www.cpc.ncep.noaa.gov/data/indices/Rnino34.ascii.txt Quote: "2023 11 1.55"
- **C1-33** NOAA status, 8 Oct 2026: strong to very strong through Jan–Mar 2027 (>83%). Source: NOAA CPC, "ENSO Diagnostic Discussion", 8 Oct 2026. URL: https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml Quote: "El Niño continues to strengthen, with a strong-to-very strong El Niño likely through January-March 2027 (remaining greater than an 83% chance)."
- **C1-34** Monthly values in that discussion: Niño-3.4 +2.1 °C (September). Source: as C1-33. URL: https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml Quote: "Most Niño indices increased in the past month, reaching +2.1°C in Niño-3.4, +3.0°C in Niño-3, and +3.9°C in Niño-1+2 [Fig. 2]."
- **C1-35** Chance of a record ("historic") event, defined as a 3-month RONI of +2.5 °C or more: 54% (SON), 83% (OND), 70% (NDJ). Source: as C1-33. URL: https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml Quote: "Chances remain high for a historic event that would exceed the strength of previous El Niño events dating back to 1950 (+2.5°C or more for a 3-month RONI value): the chance is 54% for September-November, 83% for October-December, and 70% for November-January."
- **C1-36** How CPC grades strength: RONI, in 0.5 °C steps. Source: NOAA CPC, "Official ENSO strength outlook", issued October 2026. URL: https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/strengths/ Quote: "Probabilities are verified using the Relative Oceanic Niño Index (RONI), using incremental -/+ 0.5 degree Celsius thresholds in sea surface temperature departures averaged in the Niño-3.4 region of the east-central equatorial Pacific Ocean (170–120W, 5S–5N)."
- **C1-37** BoM also uses relative Niño indices. Source: Bureau of Meteorology, "Southern Hemisphere outlooks" page, read 26 Oct 2026. URL: https://www.bom.gov.au/climate/ocean/outlooks/ Quote: "For the analysis of ENSO status, Relative Niño indices are used in conjunction with other data, e.g., sub-surface ocean temperatures, cloudiness, winds, and the Southern Oscillation Index (SOI)."
- **C1-38** BoM forecasts a very strong peak in Nov–Dec 2026. Source: Bureau of Meteorology, "Australian climate outlooks", issued 22 Oct 2026. URL: https://www.bom.gov.au/climate/ahead/outlooks/ Quote: "All climate models, including the bureau's, forecast further warming of the tropical Pacific through the southern hemisphere spring, with El Niño likely to peak around November to December as a very strong event."
- **C1-39** BMKG: Niño 3.4 +2.83 at the end of August 2026. The basis is **unverified**. Source: InfoPublik (government news portal), "Musim Hujan 2026/2027 di 61,08 Persen Wilayah Indonesia Datang Lebih Lambat", from the BMKG press conference of 22 Sep 2026. URL: https://infopublik.id/kategori/nasional-sosial-budaya/990337/musim-hujan-20262027-di-6108-persen-wilayah-indonesia-datang-lebih-lambat Quote: "Kepala BMKG Teuku Faisal Fathani mengatakan, pemantauan anomali suhu muka laut di wilayah Nino3.4 Samudra Pasifik pada akhir Agustus 2026 mencapai +2,83."
- **C1-40** BMKG: JAS ENSO index +2.63, "very strong". It was announced on 22 Sep, before JAS had ended; the basis is **unverified**. Source: as C1-39. URL: https://infopublik.id/kategori/nasional-sosial-budaya/990337/musim-hujan-20262027-di-6108-persen-wilayah-indonesia-datang-lebih-lambat Quote: "Sementara itu, indeks ENSO periode Juli-Agustus-September (JAS) tercatat +2,63 yang mengindikasikan El Nino sangat kuat."
- **C1-41** WMO forecast, 31 Jul 2026: Aug–Oct 2026 Niño anomaly about 2.9 °C, peaking in November. Source: WMO, "Global Seasonal Climate Update for August-September-October 2026", 31 Jul 2026. URL: https://wmo.int/resources/publication-series/global-seasonal-climate-update/gscu-aso2026 Quote: "The seasonal average SST anomaly is forecast to reach approximately 2.9°C during ASO 2026, with the intensification trajectory peaking in November."

### Evidence: the Indian Ocean Dipole

- **C1-42** DMI 1997: rose from July to a peak of +1.28 °C in November. Source: NOAA PSL, "DMI HadISST1.1" monthly series (Jan–Dec columns), file created 25 Jul 2026. URL: https://psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data Quote: "1997 -0.110 0.079 0.043 0.054 0.026 0.081 0.447 0.633 0.771 0.874 1.279 0.863"
- **C1-43** DMI 2015: weak; peak +0.57 °C in August. Whether BoM counted it as an event is **unverified**. Source: as C1-42. URL: https://psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data Quote: "2015 -0.100 -0.345 -0.241 -0.008 0.240 0.296 0.225 0.568 0.294 0.482 0.347 0.272"
- **C1-44** DMI 2023: peak +0.95 °C in September. Source: as C1-42. URL: https://psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data Quote: "2023 0.110 0.157 0.414 0.560 0.443 0.665 0.498 0.826 0.946 0.804 0.920 0.852"
- **C1-45** DMI 2026: the file ends in May (+0.15 °C) and is marked preliminary, so it can't show this season. Source: as C1-42. URL: https://psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data Quote: "2026 0.123 0.529 0.285 0.279 0.146 -9999.000"
- **C1-46** 2023: BoM weekly IOD +1.79 °C (week ending 22 Oct 2023). Source: Bureau of Meteorology, "Climate Driver Update" archive, 24 Oct 2023. URL: https://www.bom.gov.au/climate/enso/wrap-up/archive/20231024.archive.shtml Quote: "The IOD index is +1.79 °C for the week ending 22 October."
- **C1-47** 2023 was BoM's second-highest weekly IOD since 2001, after 2019. Source: as C1-46. URL: https://www.bom.gov.au/climate/enso/wrap-up/archive/20231024.archive.shtml Quote: "The weekly IOD index values for this positive IOD event are the second-highest since records for the Bureau SST dataset began in 2001, with the highest values on record having occurred during the strong positive IOD event of 2019."
- **C1-48** 1994 and 1997 were extreme positive-IOD years, and 2019 the most extreme in 40 years. Source: NOAA Climate.gov, "Meet ENSO's neighbor, the Indian Ocean Dipole", 27 Feb 2020. URL: https://www.climate.gov/news-features/blogs/enso/meet-enso%E2%80%99s-neighbor-indian-ocean-dipole Quote: "The monthly Dipole Mode Index time series reveals other extreme positive phase IOD events, like in 1994 and 1997, but 2019 brought the most extreme event over past 40 years, at least according to this particular index."
- **C1-49** 2026: BoM says the IOD is neutral, though weekly values have been above the positive threshold for 6 weeks. Source: Bureau of Meteorology, "Australian climate outlooks", issued 22 Oct 2026. URL: https://www.bom.gov.au/climate/ahead/outlooks/ Quote: "The Indian Ocean Dipole (IOD) is currently neutral although weekly index values have been above the positive IOD threshold for 6 consecutive weeks."
- **C1-50** 2026: BoM expects a positive IOD in spring, uncertain in strength. Source: as C1-49. URL: https://www.bom.gov.au/climate/ahead/outlooks/ Quote: "Models suggest a positive IOD is likely to develop during the southern hemisphere spring and persist into early summer, although there remains uncertainty in the strength and duration of the event."
- **C1-51** 2026: BMKG puts the August IOD at +0.376, heading positive. The index basis is **unverified**. Source: as C1-39. URL: https://infopublik.id/kategori/nasional-sosial-budaya/990337/musim-hujan-20262027-di-6108-persen-wilayah-indonesia-datang-lebih-lambat Quote: "Di Samudra Hindia, indeks IOD pada Agustus tercatat +0,376 dan berpeluang menuju fase positif hingga akhir 2026."
- **C1-52** 2026: WMO forecast an Aug–Oct mean IOD of +0.6 °C. Source: as C1-41. URL: https://wmo.int/resources/publication-series/global-seasonal-climate-update/gscu-aso2026 Quote: "In the Indian Ocean, a positive IOD phase is also expected to develop, reaching an ASO 2026 seasonal mean value of 0.6°C."
- **Conflict:** India's IMD said in its October 2026 outlook that the IOD is neutral and likely to stay so. I saw this only in a search summary (https://en.vikaspedia.in/viewcontent/climate-resilience/agro-meteorology/monthly-outlook-for-rainfall-and-temperature-during-october-2026?lgn=en), so it is **unverified**. Sources agree that the 2026 IOD is weak so far. They differ on whether to call it positive.

### Evidence: rains, drought and fires, year by year

**1997/98**

- **C1-53** "Most serious drought in decades". Source: FAO GIEWS, country update "INDONESIA (17 November)", Nov 1997. URL: https://www.fao.org/4/w7447e/pays/ins9712e.htm Quote: "The country is in the midst of its most serious drought in decades"
- **C1-54** Rains perhaps not before January 1998. Source: as C1-53. URL: https://www.fao.org/4/w7447e/pays/ins9712e.htm Quote: "According to some forecasts rains may not come before January next year, with drought conditions possibly persisting up to March."
- **C1-55** Planting delayed by up to two months. Source: FAO/WFP, "Crop and Food Supply Assessment Mission to Indonesia", special report, 17 Apr 1998. URL: https://www.fao.org/4/w8458e/w8458e00.htm Quote: "crop season was delayed by up to two months, followed by irregular and below-normal rains in many parts of the country"
- **C1-56** Over 90% of the fall in paddy came from less area planted after the late rains. Source: as C1-55. URL: https://www.fao.org/4/w8458e/w8458e00.htm Quote: "Over 90 percent of the decrease in paddy production is due to the reduction in planted area as a result of the delayed onset of rains."
- **C1-57** Area burned 1997/98: 9.7 million ha, revised to 11.7 million ha. Source: L. Tacconi, "Fires in Indonesia: causes, costs and policy implications", CIFOR Occasional Paper 38, 2003. URL: https://www.cifor-icraf.org/publications/pdf_files/OccPapers/OP-038.pdf Quote: "the original estimate of area affected by fires is revised from 9.7 million hectares to 11.7 million hectares"
- **C1-58** Rice imports in 1997/98: 5.8 million tonnes, 20% of world trade. Source: Naylor et al., "Assessing risks of climate variability and climate change for Indonesian rice agriculture", PNAS 104(19), 2007. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC1876519/ Quote: "such as in 1997/1998 when Indonesia imported 5.8 mmt of rice: 20% of the total world rice trade that year"
- **C1-59** 3 million tonnes of rice lost in Java alone in 1997–98. Source: D'Arrigo and Wilson, "El Niño and Indian Ocean influences on Indonesian drought: implications for forecasting rainfall and crop productivity", Int. J. Climatology, 2008 (abstract via OpenAlex). URL: https://doi.org/10.1002/joc.1654 Quote: "(e.g. a loss of 3 million tons of rice in Java alone)"

**2015/16**

- **C1-60** Rains could be 4–8 weeks late in most of the country. Source: FAO GIEWS, Country Brief Indonesia, reference date 13 Nov 2015 (in the brief archive). URL: https://www.fao.org/giews/countrybrief/country/IDN/pdf_archive/IDN_Archive.pdf Quote: "Seasonal rains could be delayed by four to eight weeks in most parts of the country."
- **C1-61** Planting delayed after a dry October. Source: as C1-60. URL: https://www.fao.org/giews/countrybrief/country/IDN/pdf_archive/IDN_Archive.pdf Quote: "However, following below-average rainfall during October this year over large parts of the country, plantings have been delayed."
- **C1-62** Planting delays in East and Central Java. Source: WFP, "Indonesia Food Security Monitoring Bulletin, Special Focus: Impact of El Niño", Volume 2, Jan 2016. URL: https://documents.wfp.org/stellent/groups/public/documents/ena/wfp281158.pdf Quote: "The delay in the rainy season has slowed progress in planting of the main rice crop for 2016, with significant delays in East and Central Java – key rice producing provinces."
- **C1-63** The east was still in drought in January 2016. Source: as C1-62. URL: https://documents.wfp.org/stellent/groups/public/documents/ena/wfp281158.pdf Quote: "However parts of eastern Indonesia continue to face severe drought."
- **C1-64** Attribution: El Niño raised the odds of the 2015 rain deficit, and climate change the odds of the heat. Source: King, van Oldenborgh and Karoly, "Climate Change and El Niño Increase Likelihood of Indonesian Heat and Drought", BAMS 97(12), 2016 (abstract via OpenAlex). URL: https://doi.org/10.1175/BAMS-D-16-0164.1 Quote: "El Nino and human-induced climate change have substantially increased the likelihood of rainfall deficits and high temperatures, respectively, in Indonesia such as those experienced in the drought conditions of July-October 2015."
- **C1-65** Area burned: 2.6 million ha, Jun–Oct 2015 (government figure). Source: World Bank, "The Cost of Fire: An Economic Analysis of Indonesia's 2015 Fire Crisis", Indonesia Sustainable Landscapes Knowledge Note 1, Feb 2016. URL: https://documents1.worldbank.org/curated/en/776101467990969768/pdf/103668-BRI-Cost-of-Fires-Knowledge-Note-PUBLIC-ADD-NEW-SERIES-Indonesia-Sustainable-Landscapes-Knowledge-Note.pdf Quote: "2.6 million hectares of Indonesian land burned between June and October 2015"
- **C1-66** Cost: US$16.1 billion in 2015. Source: as C1-65. URL: https://documents1.worldbank.org/curated/en/776101467990969768/pdf/103668-BRI-Cost-of-Fires-Knowledge-Note-PUBLIC-ADD-NEW-SERIES-Indonesia-Sustainable-Landscapes-Knowledge-Note.pdf Quote: "In 2015, fires cost Indonesia an estimated USD 16.1 billion (IDR 221 trillion)."
- **C1-67** Haze in 2015 was second only to 1997 in the airport-visibility record. Source: Field et al., "Indonesian fire activity and smoke pollution in 2015 show persistent nonlinear sensitivity to El Niño-induced drought", PNAS 113(33), 2016 (abstract via OpenAlex). URL: https://doi.org/10.1073/pnas.1524888113 Quote: "Longer-term records of airport visibility in Sumatra and Kalimantan show that 2015 ranked after 1997 and alongside 1991 and 1994 as among the worst episodes on record."

**2023/24**

- **C1-68** Late October 2023: only 73 of the 178 zones due to start their rains had done so. Source: WFP and partners, "Indonesia Seasonal Monitoring Bulletin, July–September (Q3) 2023", Dec 2023. URL: https://docs.wfp.org/api/documents/WFP-0000155048/download Quote: "Delayed rainy season: Meteorological, Climatological, and Geophysics Agency (BMKG) data indicates that only 73 of the expected 178 seasonal zones experienced rainy season in the second half of October 2023."
- **C1-69** In October 2023, 513 of the 699 zones (73%) were still in the dry season. Source: as C1-68. URL: https://docs.wfp.org/api/documents/WFP-0000155048/download Quote: "A report from the Meteorological, Climatological, and Geophysical Agency (BMKG) highlighted 513 (73%) out of the total 699 seasonal zones were still in the dry season by October 2023."
- **C1-70** The rainy season began at the end of November 2023 and stayed erratic to late December. Source: FAO GIEWS, Country Brief Indonesia, reference date 8 Jul 2024. URL: https://www.fao.org/giews/countrybrief/country/IDN/pdf_archive/IDN_Archive.pdf Quote: "The October to April rainy season began at the end of November 2023 and rains remained erratic until late December due to the influence of the El Niño event."
- **C1-71** Area burned in 2023: 1,161,192.9 ha. This is SiPongi data reported by a data-journalism site, not checked on SiPongi itself. Source: GoodStats, "Provinsi dengan Luas Kebakaran Hutan dan Lahan Terbesar 2024", Oct 2024. URL: https://goodstats.id/article/provinsi-dengan-luas-kebakaran-hutan-terbesar-2024-jliXO Quote: "di mana kebakaran hutan dan lahan melanda 1.161.192,9 hektar lahan di Indonesia"

**2026/27 (all provisional)**

- **C1-72** On 22 Sep 2026, 556 ZOM (61.91% of land) were still in the dry season. Source: as C1-39. URL: https://infopublik.id/kategori/nasional-sosial-budaya/990337/musim-hujan-20262027-di-6108-persen-wilayah-indonesia-datang-lebih-lambat Quote: "Berdasarkan monitoring perkembangan musim, sebanyak 556 ZOM yang mencakup 61,91 persen luas daratan Indonesia saat ini masih mengalami musim kemarau."
- **C1-73** Over 60 days without rain at stations in 25 provinces. Source: as C1-39. URL: https://infopublik.id/kategori/nasional-sosial-budaya/990337/musim-hujan-20262027-di-6108-persen-wilayah-indonesia-datang-lebih-lambat Quote: "Sejumlah titik pengamatan juga melaporkan hari tanpa hujan (HTH) lebih dari 60 hari yang tersebar di 25 provinsi."
- **C1-74** The longest run without rain was 131 days, at Bantul. Source: as C1-39. URL: https://infopublik.id/kategori/nasional-sosial-budaya/990337/musim-hujan-20262027-di-6108-persen-wilayah-indonesia-datang-lebih-lambat Quote: "HTH terpanjang saat ini tercatat di Bantul, yakni mencapai 131 hari atau lebih dari empat bulan."
- **C1-75** Even some zones that are normally wet all year had a dry spell. Source: as C1-39. URL: https://infopublik.id/kategori/nasional-sosial-budaya/990337/musim-hujan-20262027-di-6108-persen-wilayah-indonesia-datang-lebih-lambat Quote: "Bahkan El Nino 2026 menyebabkan terjadinya periode kemarau pada beberapa ZOM dengan tipe hujan sepanjang tahun"
- **C1-76** Area burned, January–June 2026: 107,465.47 ha (Ministry of Forestry). Source: RCTI+ (from Sindonews), "Kemenhut: 107.465 Hektare Hutan dan Lahan Ludes Terbakar Sepanjang 2026", 19 Jul 2026. URL: https://www.rctiplus.com/news/detail/berita-utama/5431984/kemenhut--107-465-hektare-hutan-dan-lahan-ludes-terbakar-sepanjang-2026 Quote: "Kementerian Kehutanan (Kemenhut) mencatat luas kebakaran hutan dan lahan (karhutla) secara nasional selama periode Januari-Juni 2026 mencapai 107.465,47 hektare."
- **C1-77** Our own measurement, not published: VIIRS (S-NPP) fire detections, 1 Aug–16 Oct 2026, 95–119°E.
  - Figures: 321,559 detections, second only to 2015 (449,347); 2019 had 238,604 and 2023 had 102,273.
  - Source: openstudy.id fire-haze season scan, 17–18 Oct 2026; work files in `cases/fire-haze/data/season-2026-scan/`.
  - URL: none.
  - Quote: n/a (our own measurement).
- **C1-78** Our own measurement, not published: CHIRPS rainfall for May–July 2026 on the fire belt's peat cells was 92% of the 1991–2020 normal, against 76% in 2015. So 2026's dry spell came after July. Source: as C1-77. URL: none. Quote: n/a (our own measurement).
- 2026 burned-area totals after June are only partial or from opinion pieces. The search found BNPB figures to 11 October and a 202,004 ha January–July figure in an opinion article, but I could not verify either. Use SiPongi's own table when it is published.

## 4. Q2. How does El Niño reach the rice fields?

### The mechanism in plain words

1. **The air loop over Indonesia weakens.** Indonesia sits under the rising, rainy branch of the Walker circulation. In El Niño the warm water and the rising air shift east into the central Pacific, and the loop over Indonesia weakens (C2-01 to C2-03). NOAA's October 2026 discussion says rainfall is still suppressed over Indonesia (C2-05).
2. **The seas around Indonesia cool.** During the dry season, El Niño's easterly winds cool the seas around and east of Indonesia. That feeds back to make the drought worse and more widespread (C2-04).
3. **The timing is what matters for rice.** The ENSO signal is strong and spatially coherent from June to November, through the dry season and the transition. It fades once the wet season is under way: rain at the peak of the wet season is barely related to the ocean (C2-06 to C2-08).
   - So El Niño mainly **delays the start** of the rains, **shortens** the rainy season and **dries the dry season**. It does little to the rain in December–February.
   - A late start also means less rain in September–December, the planting window. Naylor et al. found the two correlate at −0.94 to −0.95 in Java (C2-15).
4. **The Indian Ocean adds a second push.**
   - In a positive IOD, cool water lies off Sumatra and Java and Indonesia tends to be drier. The IOD peaks in September–November, just when the rains should start (C2-09, C2-10).
   - El Niño's winds can themselves trigger a positive IOD, as in 1997 (C2-11).
   - Over south-east Sumatra and Java in September–November, the IOD is linked to rainfall more strongly than ENSO (C2-12).
   - A Java drought model using both oceans explains 64.5% of the variance, against 37.9% with the Pacific alone (C2-13).
   - The case's own seasons show the same thing (C2-37): 1994, 2006 and 2019 were positive-IOD years with a weak or no El Niño, yet Java's rains came 27–44 days late.
5. **What it means on the farm.** Rain-fed and run-of-the-river irrigated fields wait for the rains, so planting and the January–April harvest slip. Area lost in the main season is not fully made up later (C2-30). FAO said over 90% of 1998's paddy fall came from area not planted (C1-56).

### Onset, length of the rainy season, and dry-season rain

- **Onset:**
  - Rains start later in El Niño years at most stations, especially in south-eastern Java (Hamada et al. 2002), and in West Java (van Oldenborgh 2002).
  - Naylor et al. put the delay at up to two months.
  - Onset can be predicted from July sea temperatures, with a hindcast correlation of about 0.8 (Moron et al. 2009).
- **Length:**
  - For 2026/27, BMKG forecasts a shorter rainy season in 482 ZOM (51.90% of land) and a later onset in 529 ZOM (61.08%).
  - It also expects rain *amounts* to be normal in most zones (510 ZOM, 69.76%). That fits the idea that El Niño shifts the timing more than the total.
  - It warns that the start and the peak (December–February) will come close together.
- **Dry-season rain:**
  - The dry season (June–September) is when ENSO's grip is strongest (Hendon 2003; Aldrian and Susanto 2003).
  - That is why El Niño years bring drought and fires, and the dry-season crop is at risk, as in 2026's crop failures in South Sulawesi noted in the proposal.

### Which regions are affected

| Region | El Niño effect | Basis |
|---|---|---|
| Java, Bali, Nusa Tenggara (incl. NTT/Timor), south Sumatra, southern Kalimantan, Sulawesi (south), part of Papua | strong, especially June–November; onset late | "Region A" of Aldrian and Susanto 2003 (C2-24, C2-27). Timor's rains start last, around mid-December (C2-28) |
| Maluku and north Sulawesi | strongest ENSO influence of the three regions | "Region C" (C2-26, C2-27) |
| North Sumatra to north-west Kalimantan | weak; the ENSO signal is suppressed | "Region B" (C2-25, C2-27) |
| Kalimantan peatlands (Central, West, South) | the dry season drives fires; their sensitivity to dryness has grown | Field et al. 2016 (C2-29) |
| Papua | partly in Region A. No study on Papua's onset was found (**gap**) | 2026: South Papua burned 6,281.81 ha in January–June (C2-31). In our own count, South Papua's detections from August to mid-October were 1.5 times 2015's (work files in `cases/fire-haze/data/season-2026-scan/`) |

How Java's rains spread: they move east across Java to Bali at about 21 km a day, so they reach Bali about 57 days after western Java. El Niño delays the onset without changing that speed (C2-32, C2-33).

BMKG's season zones (ZOM) are the right unit for the page: there are 699 of them, each grouping places with a similar climate (C2-22). BMKG's onset rule is a dasarian of at least 50 mm, followed by two more (C2-23). The case uses this rule as primary.

### How long is the delay, per strength of El Niño?

| Estimate | Value | Where |
|---|---|---|
| Delay in strong events | "as much as 2 months" | Naylor et al. 2007 (C2-14) |
| 1997/98 | planting delayed "up to two months" | FAO/WFP 1998 (C1-55) |
| 2015 | rains "four to eight weeks" late | FAO GIEWS, 13 Nov 2015 (C1-60) |
| How often a 30-day delay happened, 1983–2004 | 18.2% of years (West/Central Java), 9.1% (East Java/Bali) | Naylor et al. 2007 (C2-16) |
| Harvest cost of a 30-day delay | January–April production −6.5% (West/Central Java), −11% (East Java/Bali) | Naylor et al. 2007 (C2-17) |
| Paddy per °C of August SST anomaly | 1.4 million tonnes per 1 °C (Indonesia, 1971–1998) | Naylor et al. 2002 (C2-18) |
| **The case's own fit (G-K1)** | **24.5 days later per 1 °C of July–September Niño 3.4** (Java, paddy-weighted, detrended, BMKG rule, 1981–2025); 25.3 days per °C on RONI | `web/src/data/mechanism.json` (C2-34, C2-35) |

I found no other published "days per degree" figure for Indonesia. Moron et al. (2009) and the Java–Bali study (2026) give skill and direction, not a slope. Neither BMKG's nor IRI's statements were found with a number per degree (**gap**). The case's 24.5 days per °C is therefore the clearest number, and it agrees with the published ranges:

- For 1997, the line predicts about 42 days (PSL basis, July–September +1.90 °C) or 43 days (RONI basis, +1.84 °C). The case measured 45.8 days.
- For 2026, the choice of index alone moves the expectation by about 20 days:
  - The RONI line (25.29 days per °C, intercept −3.12) at +1.69 °C gives about 40 days.
  - The traditional PSL line gives 60.9 days at this season's estimate (`summary.json` → `outlook.beyond.java_line_vs_quadratic_days.line`). That implies a PSL July–September value of about +2.67 °C, which I inferred and did not read.
  - The case's outlook median is 51.8 days (`summary.json` → `outlook.median_days_later`).

Caution: the relation may not be a straight line at the top end. `summary.json` stores a quadratic fit for the same season, which gives 39.9 days against the line's 60.9.

### Evidence: mechanism

- **C2-01** Indonesia sits under the rising, rainy branch of the Walker circulation. Source: Naylor et al. 2007, PNAS. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC1876519/ Quote: "Indonesia sits under an ascending, and hence rainy, branch of the tropical Walker circulation."
- **C2-02** The Walker loop: rising air in the west, sinking in the east. Source: NOAA Climate.gov, "The Walker Circulation: ENSO's atmospheric buddy", 1 Aug 2014. URL: https://www.climate.gov/news-features/blogs/enso/walker-circulation-ensos-atmospheric-buddy Quote: "Rising air in the west and sinking air in the east connect the flow in one big, continuous loop."
- **C2-03** In El Niño the seas around Indonesia are cool and the Walker circulation is weak, which brings drought. Source: Hendon, "Indonesian Rainfall Variability: Impacts of ENSO and Local Air–Sea Interaction", J. Climate 16, 2003, using 1951–97 data (abstract via OpenAlex). URL: https://doi.org/10.1175/1520-0442(2003)016<1775:IRVIOE>2.0.CO;2 Quote: "Drought conditions typically occur during El Niño, when SSTs surrounding Indonesia are cool and the Walker circulation is weakened, resulting in anomalous surface easterlies across Indonesia."
- **C2-04** The local feedback: the winds cool the ocean around Indonesia. Source: as C2-03. URL: https://doi.org/10.1175/1520-0442(2003)016<1775:IRVIOE>2.0.CO;2 Quote: "During the dry season anomalous surface easterlies, remotely driven by warm SSTs in the central Pacific during El Niño, act to increase local wind speed, cooling the ocean surrounding and to the east of Indonesia and thereby increasing the anomalous SST gradient across the Pacific."
- **C2-05** October 2026: rainfall suppressed over Indonesia. Source: as C1-33. URL: https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml Quote: "Enhanced convection and rainfall persisted from the central to the eastern Pacific, while anomalies remained suppressed over Indonesia [Fig. 5]."
- **C2-06** Dry-season rainfall is tightly coupled to ENSO. Source: as C2-03. URL: https://doi.org/10.1175/1520-0442(2003)016<1775:IRVIOE>2.0.CO;2 Quote: "Dry season rainfall anomalies are spatially coherent, strongly correlated with SST, and tightly coupled to El Niño–Southern Oscillation (ENSO) variations in the Pacific basin."
- **C2-07** Rain at the peak of the wet season is not. Source: as C2-03. URL: https://doi.org/10.1175/1520-0442(2003)016<1775:IRVIOE>2.0.CO;2 Quote: "Rainfall in the heart of the wet season tends to be uncorrelated with SST and spatially incoherent."
- **C2-08** The transition season (Sep–Nov) is coherent and ENSO-linked; the wet season is "inherently unpredictable". Source: Haylock and McBride, "Spatial Coherence and Predictability of Indonesian Wet Season Rainfall", J. Climate 14, 2001, using 63 stations, 1950–98 (abstract via OpenAlex). URL: https://doi.org/10.1175/1520-0442(2001)014<3882:SCAPOI>2.0.CO;2 Quote: "In contrast, a similar analysis for the transition season (Sep–Nov) rainfall shows coherence across almost the entire region and a similarly large area of high correlation with the SOI."
- **C2-09** A positive IOD peaks in September–November, with cool water west of Indonesia. Source: as C1-48. URL: https://www.climate.gov/news-features/blogs/enso/meet-enso%E2%80%99s-neighbor-indian-ocean-dipole Quote: "During the positive phase of the Indian Ocean Dipole, which typically peaks in September–November, cooler-than-normal sea surface conditions west of Indonesia and warmer-than-normal conditions in the western Indian Ocean alter the atmospheric circulation in the Indian Ocean region."
- **C2-10** In a positive IOD, Indonesia tends to be drier. Source: as C1-48. URL: https://www.climate.gov/news-features/blogs/enso/meet-enso%E2%80%99s-neighbor-indian-ocean-dipole Quote: "Indonesia and Australia tend to be drier than normal, which increases the chances of bushfires, while eastern Africa tends to be wetter than normal, increasing the likelihood of floods."
- **C2-11** El Niño's winds can start a positive IOD, as in 1997. Source: as C1-48. URL: https://www.climate.gov/news-features/blogs/enso/meet-enso%E2%80%99s-neighbor-indian-ocean-dipole Quote: "During El Niño, the anomalous (departure from average) surface winds near Indonesia blow from southeast to northwest, helping to bring cold water to the surface near Java and Sumatra and initiating a positive IOD event, like what we saw with the extreme IOD event of 1997."
- **C2-12** In September–November the IOD is linked to rainfall more strongly than ENSO over south-east Sumatra and Java (TRMM, 13 years). Source: As-syakur et al., "Observation of spatial patterns on the rainfall response to ENSO and IOD over Indonesia using TRMM Multisatellite Precipitation Analysis (TMPA)", Int. J. Climatology 34, 2014 (abstract via OpenAlex). URL: https://doi.org/10.1002/joc.3939 Quote: "During the SON season, IOD has a higher relationship level than ENSO in this part."
- **C2-13** Adding the Indian Ocean raises the variance explained in September–December drought over Java from 37.9% to 64.5%. Source: as C1-59. URL: https://doi.org/10.1002/joc.1654 Quote: "provides a significantly more accurate model of Sept‐Dec drought (PDSI) over Java, Indonesia, than Niño‐3.4 SSTs alone (ar2 64.5% vs 37.9%)"
- **C2-14** El Niño can delay the onset by as much as 2 months. Source: as C2-01. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC1876519/ Quote: "El Niño events cause a delay in monsoon onset by as much as 2 months, postponing the main rice harvest and often driving up prices in domestic and international markets, with a disproportionate impact on poor net consumers of rice"
- **C2-15** A late onset means less rain in September–December: r = −0.94 (West/Central Java) and −0.95 (East Java/Bali). Source: as C2-01. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC1876519/ Quote: "Statistical analysis of the observational record shows a correlation between onset delay and total rainfall in September–December (when the main rice crop is planted) of −0.94 for West/Central Java and −0.95 for East Java/Bali"
- **C2-16** How often a 30-day delay happened, 1983–2004: 18.2% (West/Central Java) and 9.1% (East Java/Bali). Naylor's onset is 20 cm of rain accumulated after 1 August, which is not BMKG's rule. Source: as C2-01. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC1876519/ Quote: "the probability of a 30-day delay in monsoon onset was 18.2% for West/Central Java and 9.1% for East Java/Bali"
- **C2-17** A 30-day delay cut January–April production by 11% (East Java/Bali) and 6.5% (West/Central Java). Source: as C2-01. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC1876519/ Quote: "A 30-day delay caused rice production to fall by 11%, on average, in East Java/Bali during the main rice harvest season between January and April, as compared with 6.5% in West/Central Java."
- **C2-18** Paddy changes by 1.4 Mt per 1 °C of the August SST anomaly (1971–1998). Source: Naylor, Falcon, Wada and Rochberg, "Using El Niño-Southern Oscillation climate data to improve food policy planning in Indonesia", Bulletin of Indonesian Economic Studies 38(1), 2002 (abstract via OpenAlex). URL: https://doi.org/10.1080/000749102753620293 Quote: "Indonesia's paddy production varies on average by 1.4 million tons for every 1°C change in August SSTAs."
- **C2-19** The August SST anomaly explains about half of main-season paddy variance. Source: as C2-18. URL: https://doi.org/10.1080/000749102753620293 Quote: "Year-to-year August SSTA fluctuations explain about half the interannual variance in paddy production during the main (wet) season."
- **C2-20** Rains start later in El Niño years at most stations, especially in south-eastern Java (1961–90 data). Source: Hamada et al., "Spatial and Temporal Variations of the Rainy Season over Indonesia and their Link to ENSO", J. Meteor. Soc. Japan 80(2), 2002. URL: https://www.jstage.jst.go.jp/article/jmsj/80/2/80_2_285/_pdf Quote: "Rainy season onset comes later (earlier) in El Niño (La Niña) years than the average at most stations (particularly in the south-eastern part of Jawa)."
- **C2-21** West Java: the October–November onset is delayed by El Niño, most of all in the Priangan highlands. Source: G. J. van Oldenborgh, "The influence of El Niño – Southern Oscillation on West Java", KNMI, 7 Aug 2002. URL: https://cdn.knmi.nl/system/data_center_publications/files/000/065/950/original/westjava.pdf Quote: "The onset of the rains in October–November is generally delayed by El Niño, this effect is strongest in the Preanger."
- **C2-22** BMKG: 699 ZOM, each grouping places with a similar climate. Source: InfoPublik, "Awal dan Puncak Musim Hujan 2026/2027 Berdekatan, BMKG Tekankan Kesiapsiagaan", from the BMKG briefing of 2 Oct 2026. URL: https://infopublik.id/kategori/nasional-sosial-budaya/991951/awal-dan-puncak-musim-hujan-20262027-berdekatan-bmkg-tekankan-kesiapsiagaan Quote: "Di Indonesia terdapat 699 ZOM."
- **C2-23** The onset rule: the first dasarian with at least 50 mm, followed by two more. Source: IPB University repository, "Model prediksi awal musim hujan di Pulau Jawa dengan menggunakan informasi suhu muka laut di kawasan Pasifik dan India" (thesis record; author and year not checked). The same record notes that June–August SST patterns (ENSO, IOD, local seas) explain Java's onset. URL: https://repository.ipb.ac.id/handle/123456789/51756?show=full Quote: "The onset wet season is define as the first 10-day that receive at least 50 mm followed by 2 consecutive 10-days."

### Evidence: regions and timing

- **C2-24** Region A, the main ENSO-sensitive belt. Source: Aldrian and Susanto, "Identification of three dominant rainfall regions within Indonesia and their relationship to sea surface temperature", Int. J. Climatology 23, 2003 (abstract via OpenAlex). URL: https://doi.org/10.1002/joc.950 Quote: "Region A is located in southern Indonesia from south Sumatera to Timor island, southern Kalimantan, Sulawesi and part of Irian Jaya."
- **C2-25** Region B, where the ENSO signal is suppressed. Source: as C2-24. URL: https://doi.org/10.1002/joc.950 Quote: "Region B is located in northwest Indonesia from northern Sumatra to northwestern Kalimantan."
- **C2-26** Region C: Maluku and northern Sulawesi. Source: as C2-24. URL: https://doi.org/10.1002/joc.950 Quote: "Region C encompasses Maluku and northern Sulawesi."
- **C2-27** The ranking of ENSO influence: C, then A; in B it is suppressed. Source: as C2-24. URL: https://doi.org/10.1002/joc.950 Quote: "Region C shows the strongest El Niño–southern oscillation (ENSO) influence, followed by Region A."
- **C2-27a** In Region B the ENSO signal is suppressed. Source: as C2-24. URL: https://doi.org/10.1002/joc.950 Quote: "In Region B, the ENSO‐related signal is suppressed."
- **C2-28** Onset moves from northern Sumatra (late August) to Timor (mid-December). Source: Moron, Robertson and Boer, "Spatial Coherence and Seasonal Predictability of Monsoon Onset over Indonesia", J. Climate 22, 2009, using 1979–2005 data (abstract via OpenAlex). URL: https://doi.org/10.1175/2008JCLI2435.1 Quote: "The onset date, defined using a local agronomic definition, exhibits a seasonal northwest-to-southeast progression from northern and central Sumatra (late August) to Timor (mid-December)."
- **C2-29** Kalimantan: fires respond sharply when rain stays below 4 mm a day, and that sensitivity has grown. Source: as C1-67. URL: https://doi.org/10.1073/pnas.1524888113 Quote: "the Indonesian fire environment continues to have nonlinear sensitivity to dry conditions during prolonged periods with less than 4 mm/d of precipitation, and this sensitivity appears to have increased over Kalimantan."
- **C2-30** Area planted late in the main season is not made up later. Source: as C2-01. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC1876519/ Quote: "delayed planting of the main wet-season crop may not be compensated by increased planting later in the crop year"
- **C2-31** 2026 fires by province, January–June: West Kalimantan, Riau, NTT, Maluku, South Papua. Source: as C1-76. URL: https://www.rctiplus.com/news/detail/berita-utama/5431984/kemenhut--107-465-hektare-hutan-dan-lahan-ludes-terbakar-sepanjang-2026 Quote: "Kalimantan Barat menjadi provinsi dengan luas karhutla terbesar, yakni 28.680,47 hektare, disusul Riau 15.477,95 hektare, Nusa Tenggara Timur (NTT) 10.538,30 hektare, Maluku 7.091,07 hektare, dan Papua Selatan 6.281,81 hektare."
- **C2-32** Java–Bali: the onset reaches Bali about 57 days after western Java (satellite data, 1998–2024). Source: "How ENSO controls the propagation speed of seasonal onsets in Java–Bali: satellite rainfall evidence over two decades", J. Southern Hemisphere Earth Systems Science, 2026 (authors not checked; abstract via OpenAlex). URL: https://doi.org/10.1071/ES25071 Quote: "with an onset difference of ~57 (64) days between western Java and Bali"
- **C2-32a** On average, the onset moves east along Java at about 21 km a day. Source: as C2-32. URL: https://doi.org/10.1071/ES25071 Quote: "Climatologically, WSO (DSO) propagates eastward (westward) at ~21 km day"
- **C2-33** El Niño delays the onset but does not change how fast it spreads. Source: as C2-32. URL: https://doi.org/10.1071/ES25071 Quote: "For WSO, El Niño delays the onset timing with propagation speed comparable with climatology, whereas La Niña advances onset with slower progression."
- **C2-34** Our own figure: G-K1's slope is 24.54 days per °C of July–September Niño 3.4 (PSL basis). The median regency correlation is 0.556 (96 Java regencies). In leave-one-year-out tests the mean absolute error is 16.66 days, against 22.32 for climatology. Source: openstudy.id, `cases/el-nino-rice/web/src/data/mechanism.json` (`fit.slope_days_per_degree`, `regency_rho_median`) and `checks.json` (`gates[1].detail.loyo`). URL: none. Quote: n/a (our own measurement).
- **C2-35** Our own figure, computed for this note from the same 45 seasons: 25.3 days per °C on RONI. After removing ENSO, the remaining year-to-year spread is 18.9 days (standard deviation). Source: `mechanism.json` → `seasons[].a`, `seasons[].nino_roni`. URL: none. Quote: n/a (our own measurement).
- **C2-36** BMKG says El Niño and the IOD together delay and shorten the 2026/27 rainy season. Source: as C1-39. URL: https://infopublik.id/kategori/nasional-sosial-budaya/990337/musim-hujan-20262027-di-6108-persen-wilayah-indonesia-datang-lebih-lambat Quote: "Kombinasi fenomena El Nino dan IOD yang terjadi bersamaan ini memperparah dan memperpanjang periode kekeringan di sebagian besar wilayah Indonesia sehingga musim hujan datang terlambat dan terjadi lebih singkat"
- **C2-37** Our own figure: the IOD fingerprint in Java's onset.
  - Java's rains came late in 1994 (+37.2 days, JAS RONI +0.60), 2006 (+44.4, +0.36) and 2019 (+27.3, −0.12). All three were positive-IOD years with a weak El Niño or none.
  - The DMI rows: 1994 peaked at +0.81 in August, 2006 at +0.58 in October and 2019 at +0.96 in October.
  - For comparison, 2015 was +28.8 days with RONI +1.54.
  - Source: `mechanism.json` (`seasons`); the DMI rows in C2-38 to C2-40. URL: none. Quote: n/a (our own measurement).
- **C2-38** DMI 1994 (data row). Source: as C1-42. URL: https://psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data Quote: "1994 0.025 -0.146 0.202 0.351 0.544 0.433 0.557 0.811 0.529 0.707 0.287 0.263"
- **C2-39** DMI 2006 (data row). Source: as C1-42. URL: https://psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data Quote: "2006 -0.135 -0.306 -0.226 -0.015 -0.208 -0.059 0.040 0.229 0.428 0.577 0.501 0.172"
- **C2-40** DMI 2019 (data row). Source: as C1-42. URL: https://psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data Quote: "2019 0.387 0.416 0.225 0.258 0.540 0.605 0.597 0.436 0.892 0.964 0.835 0.243"

### Evidence: BMKG's 2026/27 season outlook (provisional)

- **C2-41** Onset later than normal in 529 ZOM (61.08% of land). Source: as C1-39. URL: https://infopublik.id/kategori/nasional-sosial-budaya/990337/musim-hujan-20262027-di-6108-persen-wilayah-indonesia-datang-lebih-lambat Quote: "Jika dibandingkan dengan rerata klimatologisnya, sebanyak 529 ZOM atau 61,08 persen luas daratan Indonesia mengalami kemunduran awal musim hujan."
- **C2-42** Earlier in 11 ZOM (1.12%), on time in 26 ZOM (2.15%). These counts sum to 566 of 699 ZOM and 64% of land. The rest are probably zones where the rains had already begun, or areas outside the ZOM; that reading is **unverified**. Source: as C1-39. URL: https://infopublik.id/kategori/nasional-sosial-budaya/990337/musim-hujan-20262027-di-6108-persen-wilayah-indonesia-datang-lebih-lambat Quote: "Sebanyak 11 ZOM atau 1,12 persen luas daratan Indonesia mengalami awal musim hujan lebih cepat, sedangkan 26 ZOM atau 2,15 persen memasuki musim hujan sesuai normal."
- **C2-43** Onset in November 2026 for 185 ZOM (24.66%) and in December for 266 ZOM (17.31%). Source: as C1-39. URL: https://infopublik.id/kategori/nasional-sosial-budaya/990337/musim-hujan-20262027-di-6108-persen-wilayah-indonesia-datang-lebih-lambat Quote: "Sebagian besar wilayah diprediksi mulai memasuki musim hujan pada November 2026 sebanyak 185 ZOM atau 24,66 persen wilayah dan Desember 2026 sebanyak 266 ZOM atau 17,31 persen wilayah."
- **C2-44** A shorter rainy season in 482 ZOM (51.90% of land). Source: as C1-39. URL: https://infopublik.id/kategori/nasional-sosial-budaya/990337/musim-hujan-20262027-di-6108-persen-wilayah-indonesia-datang-lebih-lambat Quote: "durasi musim hujan 2026/2027 di wilayah Indonesia diprediksi lebih pendek dari normalnya pada 482 ZOM yang mencakup 51,90 persen luas daratan Indonesia"
- **C2-45** Rain amounts mostly normal (510 ZOM, 69.76% of land). Source: as C1-39. URL: https://infopublik.id/kategori/nasional-sosial-budaya/990337/musim-hujan-20262027-di-6108-persen-wilayah-indonesia-datang-lebih-lambat Quote: "Meski awal musim hujan diprediksi lebih lambat, sifat hujan pada musim 2026/2027 umumnya berada pada kategori normal."

## 5. Q9. Are Java's rains arriving later over the decades, or is it only El Niño?

### The answer in brief

There is **no good published answer for Java.** I found no peer-reviewed study of Java's onset dates over 40+ years that separates a long-term drift from El Niño.

What does exist:

- **Local station studies point different ways.**
  - In East Java's Brantas basin (40 stations, 1955–2005), rainfall fell, the monsoon weakened and dry spells grew longer (C9-01 to C9-03).
  - At Rongkop in Gunungkidul (1986–2021, 27 years of records), there was no significant trend in total rainfall. Onset varied between late August and late December; the study reports no onset trend that I could find (C9-04 to C9-06).
  - A Jakarta study (1991–2020) reportedly found shifts in onset and season length in every Jakarta ZOM. It is **unverified**: the PDF would not download (https://journal.uhamka.ac.id/index.php/jgel/article/download/12882/4527/49517).
- **The broad assessment is about another monsoon.** IPCC AR6 finds that the South and Southeast Asian monsoon weakened in the second half of the 20th century, mainly because of aerosol pollution. Near-term changes will be dominated by natural variability. These statements are about the boreal-summer (June–September) monsoon. Over Java that is the *dry* season, so they don't settle whether Java's October–December onset has moved (C9-07 to C9-09).
- **Projections point to later, shorter and drier.**
  - Naylor et al. (2007) projected the chance of a 30-day delay rising from 9–18% to 30–40% at the upper tail by 2050, with a drier July–September (C9-10).
  - A 2026 high-resolution model study finds later onsets and shorter rainy seasons across most of Southeast Asia, and June–August rainfall down by up to 48% in parts of Indonesia (C9-13, C9-14).
  - Both are model results, not observations, and Naylor's models mostly lacked realistic ENSO (C9-11).
- **Attribution.** For 2015, El Niño raised the odds of the rain deficit and climate change the odds of the heat (C1-64). No attribution study of the 2023 or 2026 onset delays was found.

**What the case can say from its own 45 seasons**, computed for this note from `mechanism.json`:

- After allowing for El Niño (RONI), Java's onset still varies by about 19 days from year to year (one standard deviation).
- A straight-line trend over 45 seasons then has a standard error of about 2.2 days per decade. A drift smaller than about **±4 days a decade (about ±19 days over 45 years)** cannot be told from zero at the usual 95% level.
- Residuals look like white noise (lag-1 autocorrelation 0.05).
- So "no detectable trend" is a likely and honest result, and the page should say what size of trend the data could have detected.

### Cautions in separating a trend from El Niño

1. **Late seasons come in clusters near the end of the record.** 2015, 2019 (an IOD year) and 2023 all came after 2014, and 2026 is next. A straight line through raw onset dates will read some of this as a trend. Fit the trend and the climate drivers together: onset = trend + RONI + IOD. Report the trend both with and without the drivers.
2. **The El Niño index has its own trend.** Over the case's 45 seasons, the July–September RONI falls by about −0.14 to −0.16 °C a decade. It averaged +0.12 in 1981–2002 and −0.17 in 2003–2025. The PSL Niño 3.4 the case uses barely moves (−0.05 °C a decade). This is our own computation (C9-17). So the choice of index changes how much of any onset drift gets put down to ENSO. NOAA switched to RONI partly because traditional indices depend on the base period (C1-03). Use RONI as the main control and the traditional index as a sensitivity, as the case already does for G-K1.
3. **The IOD has to be in the model.** Some of Java's latest seasons were IOD years without a strong El Niño: 1994, 2006 and 2019 (C2-37). Leaving the IOD out pushes its effect into the trend or the noise.
4. **Decades of natural swings.** The Pacific's slow decade-to-decade variability changes how often El Niño and La Niña occur. Forty-five years covers only one or two of those swings. AR6 expects internal variability to dominate near-term Asian monsoon changes (C9-09). Treat any trend as possibly decadal, and test it from different start years (1981 versus 1991).
5. **CHIRPS has its own caveats.**
   - The number of rain gauges blended into CHIRPS changes from month to month, and CHC publishes those counts per country (C9-19). A change in Indonesian gauge numbers could create or hide a trend. Check the Indonesia counts by year before reporting one.
   - CHIRPS v2 stops after December 2026, and v3 is now available (C9-21). The two versions blend gauges differently, so don't join them into one series without checking the overlap.
6. **The onset rule matters.** BMKG's 50 mm rule, the case's 40 mm sensitivity and Naylor's 20 cm accumulation can trend differently. A seasonal total can also trend while the onset date doesn't (Rongkop). Report the trend under each rule.
7. **The detrending in G-K1 hides the trend.** `mechanism.py` removes a straight-line trend from each regency's onset before the El Niño check, fitted on the dates alone (`anomalies()`). For G-K1 this was deliberate. For Q9, refit on the raw dates with the climate drivers inside the same model; otherwise an El Niño cluster late in the record becomes part of the "trend".
8. **Many regencies are not many independent tests.** Neighbouring regencies share weather. Test a regional trend with spatial permutation or field-significance methods, as G-K2 already does, and not by counting significant regencies.

### Evidence

- **C9-01** Brantas, East Java: 40 stations, 1955–2005. Source: Aldrian and Djamil, "Spatio-temporal climatic change of rainfall in East Java Indonesia", Int. J. Climatology 28, 2008 (online 2007; abstract via OpenAlex). URL: https://doi.org/10.1002/joc.1543 Quote: "Spatial and temporal rainfall analysis of the Brantas Catchment Area (DAS Brantas), East Java, from 1955 to 2005 based on 40 rainfall stations"
- **C9-02** A negative trend in rainfall and in the strength of the monsoon. Source: as C9-01. URL: https://doi.org/10.1002/joc.1543 Quote: "We found a common and significant negative trend of accumulated rainfall and a negative trend of the monsoonal strength and dominance."
- **C9-03** Dry periods increased, mainly in the lowlands. Source: as C9-01. URL: https://doi.org/10.1002/joc.1543 Quote: "we discovered that the dry periods have increased, mainly in the low altitude area"
- **C9-04** Rongkop (Gunungkidul) station data, 1986–2021. Source: Fajriani, Nayono, Nayono and Purwantoro, "Long-Term Rainfall Variability and Seasonal Shifts in Relation to Pranatamangsa in the Rongkop Karst Region, Indonesia", INERSIA 22(1), May 2026. URL: https://journal.uny.ac.id/index.php/inersia/article/download/95431/25922/288868 Quote: "The daily rainfall data records covering the 1986–2021 period, with observations available for 27 years."
- **C9-05** No significant trend in total rainfall. Source: as C9-04. URL: https://journal.uny.ac.id/index.php/inersia/article/download/95431/25922/288868 Quote: "The results indicate that Rongkop has moderate annual rainfall, with an average of 2012 mm, and no significant trend in total rainfall."
- **C9-06** Onset varies from late August to late December. Source: as C9-04. URL: https://journal.uny.ac.id/index.php/inersia/article/download/95431/25922/288868 Quote: "Seasonal analysis shows variability in the onset of the rainy season between late August and late December"
- **C9-07** IPCC AR6: the South and Southeast Asian monsoon weakened in the late 20th century (high confidence). This is the boreal-summer monsoon. Source: IPCC AR6 WGI, "Regional fact sheet – Asia", 2021. URL: https://www.ipcc.ch/report/ar6/wg1/downloads/factsheets/IPCC_AR6_WGI_Regional_Fact_Sheet_Asia.pdf Quote: "The South and Southeast Asian monsoon has weakened in the second half of the 20th century (high confidence)."
- **C9-08** The main cause was aerosol pollution. Source: as C9-07. URL: https://www.ipcc.ch/report/ar6/wg1/downloads/factsheets/IPCC_AR6_WGI_Regional_Fact_Sheet_Asia.pdf Quote: "The dominant cause of the observed decrease of South and South East Asian monsoon precipitation since mid-20th century is anthropogenic aerosol forcing."
- **C9-09** Near-term changes will be dominated by natural variability. Source: as C9-07. URL: https://www.ipcc.ch/report/ar6/wg1/downloads/factsheets/IPCC_AR6_WGI_Regional_Fact_Sheet_Asia.pdf Quote: "In the near-term, South and South East Asian monsoon and East Asian summer monsoon precipitation changes will be dominated by the effects of internal variability (medium confidence)."
- **C9-10** Projection: the chance of a 30-day delay rises from 9–18% today to 30–40% at the upper tail by 2050. Source: as C2-01. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC1876519/ Quote: "Our results reveal a marked increase in the probability of a 30-day delay in monsoon onset in 2050, as a result of changes in the mean climate, from 9–18% today (depending on the region) to 30–40% at the upper tail of the distribution."
- **C9-11** Only one of the AR4 models had a realistic ENSO, so natural variability was taken as unchanging. Source: as C2-01. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC1876519/ Quote: "Unfortunately, only one of the AR4 models used to project future climate has realistic ENSO variability."
- **C9-12** ENSO accounts for nearly half the variance of Indonesian rainfall. Source: as C2-01. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC1876519/ Quote: "Because ENSO is responsible for nearly half the variance in the precipitation in Indonesia"
- **C9-13** Model study: June–August rainfall falls by up to 48% in parts of Indonesia. The period studied is **not checked**. Source: "Unravelling the impact of changing rainy seasons on rice production in Southeast Asia: a climate change high-resolution perspective", Climatic Change, 2026, using HighResMIP and WOFOST (authors not checked; abstract via OpenAlex). URL: https://doi.org/10.1007/s10584-026-04136-1 Quote: "In Indonesia, a decrease in rainfall during the June-July-August period was observed across the majority of the region, with some areas experiencing a decrease of up to 48%."
- **C9-14** Model study: later onsets and shorter rainy seasons across most of the region. Source: as C9-13. URL: https://doi.org/10.1007/s10584-026-04136-1 Quote: "This trend is also accompanied by delays in the onset of the rainy season and a reduction in its duration across most of the region."
- **C9-17** Our own computation from `mechanism.json` (45 seasons, 1981–2025):
  - JAS RONI trend: −0.137 °C a decade (OLS) and −0.156 (Theil–Sen); mean +0.12 in 1981–2002 and −0.17 in 2003–2025.
  - JAS PSL Niño 3.4: −0.046 °C a decade (OLS) and −0.053 (Theil–Sen).
  - JAS ERSSTv6 ONI: −0.036 °C a decade (OLS) and −0.044 (Theil–Sen).
  - Detectable onset trend after removing RONI: about ±4.2 days a decade (white-noise assumption).
  - Source: `cases/el-nino-rice/web/src/data/mechanism.json`. URL: none. Quote: n/a (our own measurement).
- **C9-18** Our own code: G-K1's anomalies remove a straight-line trend per regency, about the centre of the normal period. Source: `cases/el-nino-rice/pipeline/mechanism.py`, function `anomalies()`. URL: none. Quote: n/a (our own code).
- **C9-19** CHIRPS publishes the number of gauges it used each month for each country. Source: Funk et al., "The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes", Scientific Data 2, 150066, 2015. URL: https://www.nature.com/articles/sdata201566 Quote: "the number of stations used per month for each country"
- **C9-20** CHIRPS was built to support trend analysis (shown for Ethiopia). Source: as C9-19. URL: https://www.nature.com/articles/sdata201566 Quote: "we show that CHIRPS can support effective hydrologic forecasts and trend analyses in southeastern Ethiopia."
- **C9-21** CHIRPS v2 ends after December 2026; v3 is available. Source: UCSB Climate Hazards Center, "CHIRPS" data page, read 26 Oct 2026. URL: https://www.chc.ucsb.edu/data/chirps Quote: "Production of CHIRPS v2 will end after December 2026."

## 6. Data we could use

| Dataset | Publisher | Coverage | Access | Licence |
|---|---|---|---|---|
| RONI and monthly relative Niño 3.4 | NOAA CPC | monthly, 1950–present (latest values provisional) | plain text: `data/indices/RONI.ascii.txt`, `Rnino34.ascii.txt` | US federal data, no copyright (general rule, **not checked** on the page) |
| Legacy ONI (text) and ONI v6 (table) | NOAA CPC | three-month means, 1950–present | `data/indices/oni.ascii.txt`; HTML table at `enso/oni/v6/` | as above |
| Weekly Niño indices (OISST v2.1, 1991–2020 base) | NOAA CPC | weekly, Sep 1981–present | `data/indices/wksst9120.for` | as above. **Gap:** no weekly *relative* index was found |
| DMI (HadISST1.1) | NOAA PSL, from Met Office HadISST | monthly, 1870 to May 2026 (preliminary, lags months) | `psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data` | HadISST terms **not checked** |
| Weekly IOD and relative Niño values | Bureau of Meteorology | weekly; BoM's SST series from 2001 | web charts; BoM blocks scripts with the default user agent (403), and pages loaded only with a browser user agent | BoM copyright terms **not checked** |
| Season outlooks, ZOM map (699 zones), onset normals, dasarian rainfall | BMKG | outlook issued each August/September; normals 1991–2020 | bmkg.go.id, press releases; station data needs a registered account (we must not register) | **not checked** |
| CHIRPS v2 (and v3) | UCSB Climate Hazards Center | 0.05°, daily/pentad/dekad/monthly, 1981–present; v2 ends after Dec 2026 | chc.ucsb.edu; Google Earth Engine | Public domain: "CHIRPS data is in the public domain as registered with Creative Commons." (D-01) |
| ERA5 reanalysis (incl. soil moisture) | ECMWF / Copernicus C3S | hourly, 1940–present | Climate Data Store (account held by the case); already linked in `config.py` | Copernicus licence (wording **not checked**) |
| GPM IMERG | NASA | half-hourly, 2000–present | NASA GES DISC (Earthdata account held) | NASA open data (**not checked** here) |
| VIIRS / MODIS active fires (FIRMS) | NASA | daily; MODIS 2000–, VIIRS 2012– | FIRMS API; already used by the fire-haze case | NASA open data (**not checked** here) |
| Burned area by province (SiPongi) | Ministry of Forestry (formerly KLHK) | annual and provincial, about 2015–present | sipongi.kemenhut.go.id dashboard | **not checked** |
| GIEWS country briefs (archive) | FAO | 2010–present (34 briefs in the archive PDF) | `fao.org/giews/countrybrief/country/IDN/pdf_archive/IDN_Archive.pdf` | FAO terms **not checked** |

- **D-01** CHIRPS licence. Source: UCSB CHC, "CHIRPS" page, read 26 Oct 2026. URL: https://www.chc.ucsb.edu/data/chirps Quote: "CHIRPS data is in the public domain as registered with Creative Commons."
- **D-02** CHIRPS v3 released. Source: as D-01. URL: https://www.chc.ucsb.edu/data/chirps Quote: "CHIRPS v3 is now available!"

## 7. Open questions

1. **Which index does the page use for "how strong"?** RONI is official, and on it 2026 is not yet a record. The weekly traditional value is a record. The page should name its index, and the dashboard's weekly comparison needs a relative counterpart or a label. Could not find: a weekly relative Niño 3.4 file at CPC.
2. **The 2026 IOD.** It was neutral on 22 October (BoM), with weekly values above the threshold for six weeks. BMKG already calls it a driver, the WMO forecast it positive, and IMD (unverified) called it neutral. BoM's next updates will settle it. The case's 2026 outlook may need an IOD term (see C2-37).
3. **BMKG's index basis.** What is BMKG's Niño 3.4 (+2.83) and its "JAS +2.63", announced before JAS ended? Is it OISST-based, traditional, and partly forecast?
4. **Was 2015 a positive IOD on BoM's definition?** The PSL DMI peaked at only +0.57.
5. **Official burned area for 2023 and 2026.** 2023's 1.16 million ha comes via a secondary source. 2026 is official only to June (107,465 ha); later figures are partial or from opinion pieces.
6. **A published "days per degree" estimate.** None was found besides the case's own (about 25 days per °C). Ask BMKG or IRI/IPB onset researchers whether one exists.
7. **Java onset trend.** Not studied in the literature found. The analysis plan:
   - raw onsets, with RONI and the DMI in the same model;
   - Theil–Sen slopes and block bootstrap;
   - spatial permutation;
   - start years 1981 and 1991;
   - the 40 mm and 50 mm rules;
   - CHIRPS gauge counts for Indonesia by year;
   - CHIRPS v2 against v3 on the overlap.
8. **Attribution of the 2023 or 2026 delays.** No study was found; World Weather Attribution and BAMS "Explaining Extreme Events" are worth re-checking in 2027.
9. **The Naylor 2001 wording.** The proposal says ENSO SSTs explain "about two-thirds" of Java's main-season planting and "about 40%" of production. Naylor 2007 says ENSO accounts for "almost two-thirds of the total variation" in Indonesian rice output. The 2001 paper is paywalled; check the exact claim before reusing it.
10. **The AR6 chapters.** The fact sheet's monsoon statements refer to the boreal-summer monsoon. Chapter 8 (section 8.3.2.4) and the Atlas were not read for the Maritime Continent or the austral-summer monsoon onset.
