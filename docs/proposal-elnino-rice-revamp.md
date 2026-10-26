# El Niño is back. Will Indonesia's rice harvest shrink, or just arrive late? A revamp proposal

*Draft 1, 26 October 2026.*
- **Status:** nothing new has been computed for this plan.
- **Research:** the four reports in `docs/elnino-rice/research/`:
  - `climate.md`: 139 quotes checked;
  - `harvest.md`: 87;
  - `prices.md`: tagged by how far each was checked;
  - `satellites.md`: 101.
- **Numbers are as the sources report them.** "Our arithmetic" marks a calculation.
- **The revamp merges three studies:**
  - El Niño and rice (live);
  - Rice Season Watch (ASEAN harvests; its daily Java check paused);
  - Rice by radar.

## In short

**The owner's nine questions:**
1. How strong is this El Niño, against 1997, 2015 and 2023?
2. How does it reach the rice fields?
3. Less rice, or later rice?
4. When will the rains reach my regency this season?
5. Will rice cost more, and how much of that comes from abroad?
6. Do pumps, Bulog's reserves and imports soften the blow?
7. Who loses?
8. Can satellites watch the crop?
9. Are Java's rains arriving later over the decades?

**What the research found:**
- **Strong, but "record" depends on the index.**
  - On NOAA's official index, which since February 2026 removes the general warming of the tropics, July–September 2026 was +1.69 °C. That is behind 1997 (+1.84) and ahead of 2015 (+1.54) and 2023 (+0.79).
  - NOAA gives an 83% chance that October–December passes +2.5, which would beat every event since 1950.
  - The "+3.3 °C record" is true only on the traditional weekly index, which still includes that warming.
- **Every strong El Niño delayed the rains.** BMKG expects a late start in 529 of 699 season zones (61% of the land) and a shorter season in 482. By 20 October only 58 zones had started; on Java, only a small part of Bogor. Our own outlook of 25 September puts Java's regencies a median 52 days late.
- **Mostly later, partly less.**
  - In 2024, January–April output fell 14.75%, but the year fell only 1.55%.
  - Counted from October to September, the fall was 4.9%, all of it in area: yields held.
  - The harvest peak moved from March to April only in 2020 and 2024.
- **Prices are set at home.** World rice, converted to rupiah, costs about half of Indonesia's wholesale price, and our own model found a pass-through of about 4% (G-K5 failed as a forecast). India's 2023 export ban moved world prices, not Indonesia's much.
  - World prices are up 29% on a year ago (September 2026).
  - Mill-gate prices on Java sit above the retail ceiling.
- **The buffers are bigger than in 2023.**
  - Government rice reserves: 5.4 Mt (July 2026), against 1.7 Mt in September 2023.
  - No imports are planned for 2026.
  - Self-sufficiency was declared on 7 January 2026; critics point to the imports still recorded.
  - About 27,500 pumps were reported, with no independent evaluation and no list of where they went.
- **The exposed:** 41% of rice land is rain-fed. In 2024 Java fell 4.5% while the rest of Indonesia rose 2.2%.
- **Satellites.**
  - Rain from space is good month by month and weak day by day.
  - Radar can map rice, but ours found only 25–35% of BPS's area. Its cells were too coarse, one satellite had failed, and it had no ground examples.
- **No peer-reviewed study covers Java's onset over 40 years.** With 45 seasons, only a drift faster than about ±4 days a decade could be told from El Niño.

**What the existing case already settled** (pre-registered checks):
- G-K1 passed: El Niño delays Java's rains.
- G-K2 (calendar), G-K3a (amount), G-K4 (forecast), G-K5 (prices) and G-K6 (farmers) failed.
- G-K3b was disclosed without a verdict.
- G-K0 and G-K7–G-K10 are pending.

**The revamp:**
- tells this as one story;
- adds new checks that can be scored only after they are written, on the 2026/27 season itself;
- keeps a daily watch on the rains;
- folds the two sister studies in.

## 1. The questions and what answers them

| Question | Evidence | Check |
|---|---|---|
| 1. How strong | NOAA's relative and traditional indices, BMKG, BoM (the Indian Ocean Dipole) | descriptive |
| 2. How it reaches the fields | the mechanism literature; our 45 seasons of onset; regional pattern | G-K1 (passed); E-2 new |
| 3. Less or later | BPS monthly figures since 2018; 2020 and 2024 | E-1a and E-1b new, scored in 2027 |
| 4. My regency's rains | our onset outlook; the daily watch; BMKG's outlook | G-K0 (needs BMKG data); G-R10 |
| 5. Prices | World Bank, FAO, USDA; BPS wholesale; ceiling and floor prices | the R-K1 display, no model |
| 6. Buffers | Bulog and Bapanas reserves, imports, pumps, self-sufficiency | G-K8, G-K9 (pending) |
| 7. Who loses | rain-fed share, farmers' terms of trade (NTP), net buyers | E-3 new |
| 8. Satellites | rain from space; the radar lesson | descriptive |
| 9. Decades | 45 seasons of onset, with El Niño and the Dipole controlled | E-4 new |

## 2. Candidate checks (final marks fixed in the spec)

| Id | What | Pass mark | Why |
|---|---|---|---|
| E-1a | The 2027 harvest peak moves to April (prospective) | In BPS's first monthly figures, April 2027's harvested area exceeds March's | The tell-tale of a late season (2020, 2024). Written before the season, scored in mid-2027 |
| E-1b | Later, not much less (prospective) | The fall in crop-year output (Oct 2026–Sep 2027) is under half the fall in January–April 2027 against January–April 2026 | The 2024 pattern (−14.75% against −1.55%), tested on a new season |
| E-2 (dropped 26 Oct, see section 6) | Where El Niño bites | The onset delay's correlation with the official relative index is ≥ 0.5 over Java, southern Sumatra and Nusa Tenggara, and ≤ 0.2 over northern Sumatra and north-west Kalimantan (CHIRPS 1981–2026) | Replicates the published regional pattern with our own data |
| E-3 | Rain-fed provinces lose more | Rank correlation between a province's rain-fed share and its January–April change: ≤ −0.3 in 2024 (replication) and in 2027 (prospective) | Q7, measured |
| E-4 | A trend beyond El Niño | Java's onset regressed on year, the relative index and the Dipole, 1981–2026. "Later over the decades" only if the 95% interval of the trend excludes zero; else "no trend detectable beyond ±4 days a decade" | Q9, with the limit stated |

The existing pre-registered checks keep their rules.
- **G-K8 (pumps)** may become not_run: no regency-level pump allocation was found.
- **G-K9 (reserves)** is scored in 2027.
- **G-K0** needs BMKG's observed onsets per zone.

## 3. Operations that cannot wait

- **BPS keeps only the latest version of its monthly harvest tables.** Scoring E-1a, E-1b and the 2027 outlook against first releases needs each release saved as it comes out, around the first of each month. The snapshot job (rice-asean `snapshot_bps.py`) runs on the VM, which is off.
- **The daily Java watch (G-R10)** needs CHIRPS preliminary rainfall, which blocks the VM's address since 22 October. The laptop is not blocked.
- **1–2 November is also the last window** for the fire-haze study's Suomi NPP fire data, and the two jobs pending since 22 October need the VM.

## 4. What the page shows

**One main page, story first** (the energy pattern):
- /riceasean/ and the radar dashboard forward to it;
- the technical article is kept.

**Hero, "waiting for the rain":** Java's regencies light up as their rains arrive, 2026 against a normal year. Today, still dark.

**Chapters (the nine questions):**
1. How strong: both indices, named; the Dipole.
2. How it reaches the fields.
3. Less or later: 2020 and 2024; the 2027 scenarios and the checks set for them.
4. When will the rains come: the regency outlook beside BMKG's, and the daily watch.
5. Prices: the world price in rupiah, the domestic price and dated policy steps, side by side.
6. Buffers: reserves, imports, pumps, and self-sufficiency in both readings.
7. Who loses: rain-fed against irrigated; farmers' terms of trade; net buyers.
8. Satellites: what works, and what our radar taught us.
9. Decades: the trend test with its limit.

Then a regency finder (onset outlook, rain-fed share, production), limits, checks, sources and glossary.

## 5. Limits

- **BMKG's data:** its terms forbid scraping, and showing its numbers in an app needs written permission. Without that, BMKG figures are quoted by hand, with dates.
- **PIHPS retail prices** cannot be republished, so prices come from BPS and the World Bank.
- **Before 2018, rice figures are "eye estimates"** and cannot be joined to BPS's current series.
- **Net-buyer shares** rest on 2003 data.
- **The reserve figures differ by definition:** USDA 4.5 Mt against the government's 12.4 Mt.
- **CHIRPS v2 ends in December 2026;** the case moves to v3.

## 6. Decisions for the owner (defaults in brackets)

**Decided 26 October 2026: the defaults.**
- The spec (`cases/el-nino-rice/spec/revamp-2026-10.md`) drops E-2 before computing: it would need a bulk CHIRPS download for all of Indonesia, which is what caused the block. Q2's regional answer comes from the published research.
- The letters are drafted in `docs/elnino-rice/letters/`.

**Later on 26 October 2026, the owner: no periodic data collection.** This overrides decisions 5, 6 and 10 below. See the spec's Amendment 1.
- The daily watch and the BPS snapshots ended. G-R10 is not run.
- E-1a and E-1b are read from BPS's monthly rice releases, which stay in BPS's archive.
- E-3 (2027) is read from BPS's annual rice book.
- The VM runs only for research.

1. **Title:** [default] keep it.
2. **Shape:** [default] one main page; Rice Season Watch and the radar dashboard fold in and forward to it.
3. **El Niño wording:** [default] always name the index. Show the official relative index beside the traditional one, and say "record" only of the index on which it holds.
4. **Letters:** [default] I draft both for you to send:
   - to CHC, asking to unblock the research VM;
   - to BMKG, asking for observed onsets per season zone, the zone boundaries, and permission to show them. This also unblocks G-K0.
5. **The daily watch now:** [default] run it from the laptop on CHIRPS's preliminary 10-day totals until CHC answers, with NASA's IMERG as a second, daily layer. Switching G-R10 to IMERG would be a dated amendment, and only if CHC says no.
6. **BPS snapshots:** [default] save each monthly release on its release day, from the laptop until the VM is back.
7. **New checks:** [default] E-1a, E-1b, E-2, E-3 and E-4 as above, frozen in a spec before the November release.
8. **Prices:** [default] the side-by-side display, no model.
9. **Radar:** [default] shown as "what did not work, and why", with no new radar study now.
10. **The VM:** [default] start it on 31 October or 1 November, for the fire-haze data pull, the BPS snapshot and the two pending jobs.
11. **The video:** [default] stays postponed.
