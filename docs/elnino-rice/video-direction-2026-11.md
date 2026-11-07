# Direction for the El Niño and rice video, rebuilt in the new style (November 2026)

For the builder (Opus) of `video/cases/elnino`. Written 7 November 2026 after the review in `docs/elnino-rice/review-2026-11.md`. The owner decided that this document gives direction only; the build, the port to the kit and every `vk` command are the builder's.

**Standing rules.** The narration is approved by the owner before anything is recorded (`vk voice --plan` first, report the character count). No ElevenLabs music. "Video", never "film". Every number on screen or in the voice comes from `figures.json` with its source. No render on the laptop without the owner's yes. The case's word rules hold in every line: name the El Niño index wherever a value is said; "record" or "the highest" only of the traditional weekly index; never "shortage", "crisis" or "failure" about national supply; BMKG's figures only in BMKG's words with their dates; no retail prices; no collaborator named; the 2027 checks as what will be checked and when, never a result.

**The reference build** is `video/cases/fire-haze` as restyled on 7 November 2026 (`scenes.js.head` with `kinPart`, `counter1`, `roll`, `STAMP`, `CRED1`, `place`/`spot`/`lab`; `scenes.body1-3.js`; `film.css`; `cues.py`; `clips.json`; `video.json` with `subtitles {"on": true, "max_chars": 64, "split": "clause"}`). Its grammar: no chapter cards, headline strips or tag strips; each chapter opens on its own picture with a quiet whoosh; the chapter's question set big with `kinPart` as it is said; counts with `counter1`/`roll` instead of number cards; caveats as `.note` (quiet text, no box); kickers as `.qkick`; labels pinned to the thing (`place()`, `spot()`, `label3d`); one moving world per chapter, the camera never still; 2D pictures drift; subtitles one short row; the brand mark in every frame (the kit's default `brand.bug`); credits above the subtitle band (`CRED1`); each section's "In short" line on one quiet note over the picture, with a second of rest before the next picture.

---

## 1. What the current video is, and what breaks the rules

`video/cases/elnino`: the 27 October 2026 build on the older engine (`video/cases/film/`), 66 lines in 12 chapters, 13:39 with the opening, rendered (`out/elnino-opening.mp4`), not uploaded. Its words were approved on 27 October (33 wording changes) and are mostly sound; its pictures are the old grammar.

| | What the current build does | The rule it breaks |
|---|---|---|
| V-1 | `V.openers` chapter cards, a chapter label, a headline strip with one coloured word on most scenes, hero number cards, three-line subtitles | "looks like presentation slides" (owner, 7 November); the fire restyle is the standard |
| V-2 | strength.3: "+3.3 … 14 October 2026: the highest since … 1981" | stale: NOAA's table now reads +3.4 for the weeks centred on 21 and 28 October (7 October revised to 3.2) |
| V-3 | rains.3: "By 20 October 2026, only 58 zones" | superseded by BMKG's dasarian III report of 3 November: 59 zones by 31 October |
| V-4 | harvest.4 "about three-quarters"; prices.3 "a little over half" | percent, never a fraction (owner, 6 November) |
| V-5 | No chapter ends on an "In short" line | section conclusions and rests (owner, 5 November) |
| V-6 | harvest.2 (14.75%, 1.55%), rains.4 (52 days), prices.2 (10.5%), buffers.2 (4.5 million tonnes) are said without what they mean | numbers need meaning (owner, 5 November) |
| V-7 | harvest.2 opens on data and the answer comes at harvest.4; buffers.1 is answered only at buffers.5 | yes or no first |
| V-8 | El Niño drawn as a Pacific cross-section and an outlined box; the harvest as 2D bars; the globe grey-blue in places | the measured anomaly on the real Earth; one 3D chart style; real Earth |
| V-9 | No real footage or data layer under the graphics | the restyle's real layer (satellite pictures, measured fields, relief) |
| V-10 | End card "Made October 2026 · data to October 2026" | will read "Made November 2026 · data 1981 to October 2026" from `video.json` `asof` (data_from 1981, data_to "October 2026": the data window did not move; the November BPS release reports September) |

Sound: the teasers pay off (hook.6 → strength.5; hook.7 → harvest.4; hook.8 → who.4–7); the hopeful fact lands in close.2; dasarian, season zone, regency, Niño 3.4, crop year and GKG are glossed at first use; dated wording throughout; no "film"; the BPS sentence belongs in the end credits (it was there before).

---

## 2. The narration, chapter by chapter

Lines not listed stay word for word as recorded on 27 October (their takes in `voice/` are reusable; `vk voice --only` records only the changed ids). Every changed or new line is marked **CHANGE** or **NEW** with its source. The builder re-checks each figure against `figures.json` (built from the case's records by `pack.py`, which must be re-run after the records' refresh of 7 November: `web/src/data/revamp/series.json` and `context.json` changed).

### hook (the question; 9 lines, unchanged)
Open as now: the questions as kinetic type, one at a time, the key phrase lit; the premise (hook.5); three teasers (hook.6–8); the promise (hook.9). **On screen:** the real Earth (space world) turning to the Pacific with the measured sea-temperature anomaly draped on it (section 3), not a drawn cross-section; the questions set over it; a glimpse of each teaser's picture (the ruler of 1997/2015/2026; the March-to-April slide; the terms-of-trade line). The top right stays clear (brand bug).

### strength (how strong; 7 lines)
- strength.1, strength.2: unchanged.
- **strength.3 CHANGE:** "On the traditional weekly index, the patch read 3.4 degrees above normal in the weeks centred on 21 and 28 October 2026: the highest since that weekly record began, in 1981. The previous high was 3.0, in November 2015." Source: NOAA CPC `wksst9120.for` read 7 November 2026 (fact `weekly_oct`; series `enso_weekly.latest` 2026-10-28 3.4, `previous_max` 2015-11-18 3.0, `first` 1981-09-02).
- strength.4: unchanged (JAS 2026 1.69; 1997 1.84; 2015 and 2023 lower). Optional **NEW strength.4b** if the owner wants the latest season said: "By August to October it stood at 1.97: still behind 1997's 2.07." Source: fact `roni_aso` (RONI ASO 2026 1.97, 1997 2.07).
- strength.5, strength.6, strength.7: unchanged.
- **NEW strength.8 (In short):** "In short: on the traditional index this El Niño is the strongest on record; on NOAA's official index it is the second since 1950, and NOAA expects it to pass every one by December." Sources: as strength.3, strength.4 and strength.6 (`noaa_historic`, 83% for October–December).

### reach (how it reaches the fields; 6 lines)
- reach.1–reach.6: unchanged.
- **NEW reach.7 (In short):** "In short: the warmer the Pacific in July to September, the later Java's rains, in nearly every one of its 96 rice regencies: about 25 days for each degree." Sources: `mechanism.slope` 24.54; G-K1 `regency_share` 0.979 of 96.

### harvest (less or later; 7 lines)
- harvest.1: unchanged.
- **harvest.2 CHANGE (the answer first, then the meaning):** "Mostly later, partly less. BPS, Indonesia's statistics agency, counts the harvest every month. In 2024, after the late rains of 2023, January to April fell by 14.75 percent: about 3.3 million tonnes of grain. But the whole year fell by only 1.55 percent: about 0.84 million tonnes, about 19 percent of one average month's harvest that year." Sources: `national.falls.2024` (−0.147497, −0.01553); `national.years` 2024 jan_apr_t 19,220,854 against 2023's 22,546,386 (3,325,532 t); the year's loss from BPS's national totals 53,980,993 − 53,142,727 = 838,266 t (facts `bps_java_2023`, `bps_java_2024`); an average month of 2024 = 53,142,727 ÷ 12 = 4,428,561 t; 838,266 ÷ 4,428,561 = 19%.
- harvest.3: unchanged.
- **harvest.4 CHANGE (one word):** "… By December 2024, about 75 percent of the January to April fall was made up." Source: `national.falls.2024.recovered_share` 0.7479.
- harvest.5: unchanged.
- Optional **NEW harvest.5b (this season's first dry month):** "This season's first dry month came in short: September 2026's harvest was 4.88 million tonnes, 18 percent below September 2025." Source: BPS release of 2 November 2026 (fact `bps_sep_2026_release`: 4.88 Mt, −18.29%, September 2025 5.97). Dated, so it ages well. Mark it as the builder's proposal in the approval request; it adds about 9 seconds.
- harvest.6, harvest.7: unchanged.
- **NEW harvest.8 (In short):** "In short: after the last two late seasons the rice came mostly later, partly less, and two tests set before this season will say what 2027 does." Sources: as harvest.2–harvest.7 (E-1a expected June 2027, E-1b November 2027).

### rains (when will they reach my regency; 5 lines)
- rains.1, rains.2: unchanged.
- **rains.3 CHANGE:** "On 2 October 2026, it expected most of the country to get its rains in November or December. By 31 October 2026, only 59 zones had entered the rainy season. On Java, only a small part of Bogor." Source: BMKG, "Analisis Dinamika Atmosfer Dasarian III Oktober 2026" (3 November 2026), fact `bmkg_begun` (59 ZOM, 8.4%; "sebagian kecil Bogor"); `bmkg_when` (2 October).
- **rains.4 CHANGE (the meaning added):** "The study's own outlook for Java's 96 rice regencies, issued on 25 September 2026, puts the typical one's rains about 52 days late: about seven weeks, so rains usually due around 10 November would come around 1 January." Sources: `regencies.outlook.median_days_later` 51.8; the typical regency's usual start is the median of the 96 regencies' normal dates in `regencies.json` (10 November) plus 52 days (1 January); the main page prints the same sentence (its `DELAY_MEANS`).
- rains.5: unchanged.
- **NEW rains.6 (In short):** "In short: late across most of the country, and on Java about seven weeks late if the outlook holds. It is a test, not a forecast." Sources: as rains.2–rains.5.

### prices (will rice cost more; 4 lines)
- prices.1: unchanged.
- **prices.2 CHANGE (the meaning added):** "At the mill, it already did: in September 2026, premium rice cost 10.5 percent more than a year earlier, and medium rice 4.7 percent more. That means a 10-kilogram bag of premium rice cost about 14,500 rupiah more than a year before." Sources: fact `mill_prices` (premium Rp15,185, +10.52%; medium Rp14,018, +4.72%); 15,185 − 15,185 ÷ 1.1052 = Rp1,445 a kilogram, times 10, rounded to hundreds.
- **prices.3 CHANGE (percent):** "Rice got dearer abroad too: world rice cost 29 percent more in dollars than a year earlier. Yet before shipping and duty, it cost only about 57 percent of Indonesia's wholesale price." Sources: `prices.world_yoy.change` 0.2888; `prices.latest_both` 8,552 ÷ 14,992 = 0.57 (September 2026).
- prices.4: unchanged.
- **NEW prices.5 (In short):** "In short: rice already costs more at the mill, and how much of that comes from abroad cannot be told." Sources: as prices.2 and prices.4 (G-K5 failed: within ±10% in 2 of 24 test months).

### buffers (can the government soften the blow; 5 lines)
- **buffers.1 CHANGE (the answer first):** "Can the government soften the blow? Nobody can say yet. But it went into this season with far more rice." Sources: G-K9 pending (`earlier.G-K9`); the reserve facts below.
- **buffers.2 CHANGE (drop the first clause now said in buffers.1; add the meaning):** "In late September 2023, Bulog, the state food company, held 1.7 million tonnes. In early October 2026, it held about 4.5 million: more than two and a half times as much. In June 2026 the agriculture minister said the rice in stock would last until May 2027." Sources: facts `bulog_2023` (1.7 Mt, 27 September 2023, Investortrust), `bulog_oct7` (4.5 Mt, 7 October 2026, Fortune Indonesia), 4.5 ÷ 1.7 = 2.65; `stock_to_may` (Metro TV, 24 June 2026).
- buffers.3, buffers.4, buffers.5: unchanged.
- **NEW buffers.6 (In short):** "In short: far more rice in store than last time; whether it softens prices is checked once the season is over, and whether the pumps helped may never be." Sources: as buffers.2–buffers.5.

### who (who loses; 7 lines)
- who.1–who.7: unchanged (who.6 already says 65 and 90 percent).
- **NEW who.8 (In short):** "In short: last time the loss fell on Java, and for the many farm families who buy more rice than they sell, dearer rice is a cost, not a gain." Sources: `bps_java_2023/2024` (Java −4.5%, the rest +2.2%); `net_buyers`.

### space (can satellites watch; 5 lines)
- space.1–space.5: unchanged.
- **NEW space.6 (In short):** "In short: satellites watch the rain well, month by month; this radar did not yet watch the crop." Sources: `imerg_skill` (monthly correlations 0.62–0.79); `radar` (25–35% of BPS's area, 0 of 5 checks).

### decades (are the rains drifting later; 3 lines)
- decades.1: unchanged.
- **decades.2 CHANGE (the answer first):** "No. With the swings from El Niño and the Indian Ocean taken out, they have come slightly earlier, not later: about 4 days a decade over 45 seasons. The 95 percent range, where the true trend most likely lies, runs from almost zero to about 7.5 days." Source: `new.E-4` (−3.81 days a decade, interval −7.48 to −0.14, 45 seasons).
- decades.3: unchanged (it is this chapter's In short: "So nothing shows the rains drifting later.").

### you (what it means for you; 4 lines) and close (4 lines)
- Unchanged. close.4 says "openstudy dot i d slash elnino".

### Length
The 27 October voice ran about 13:31 (13:39 with the opening). The changes above add about 9 In-short lines (about 40 s) and about 30 s of meaning clauses, so the voice lands near 14:40, under the 15:00 cap with the opening only just. If `vk story` reports over the cap, cut in this order, each with the owner's yes: (1) you.2 ("If you buy rice: last time …", 6 s, said again in harvest.8); (2) who.5's clause "when only about 2.4 million tonnes were harvested" (4 s); (3) strength.6's first sentence "On the official index, then, not yet." (2 s); (4) fold decades.3's first sentence into decades.2 (4 s). Never squeeze the pauses (gap 0.5 s, tail 1.2 s, a second of rest before a new picture).

### Credits to the owner before recording
Lines to record anew: strength.3, strength.8, reach.7, harvest.2, harvest.4, harvest.8, rains.3, rains.4, rains.6, prices.2, prices.3, prices.5, buffers.1, buffers.2, buffers.6, who.8, space.6, decades.2 (18 lines; plus strength.4b and harvest.5b if the owner takes them). Run `vk voice elnino --plan --only <ids>` and give the count in the approval request. The other 48 lines keep their takes.

---

## 3. The pictures, chapter by chapter (one moving world each)

Settings: `video.json` from the fire video's (`vk new --like video/cases/fire-haze/video.json`): theme midnight, brand openstudy, subtitles on (64, clause), `three_d.region` indonesia, `asof` data_from 1981 and data_to "October 2026", `end.credits` carrying "Layanan ini menggunakan API Badan Pusat Statistik (BPS)". Music: the case's theme from the old `score.py` (El Niño: the intro's family, major key) rewritten for `vk score`; quiet, cheerful-futuristic. Effects from `cues.py`: the case's rain (`assets/rain.m4a`), wind, a chime on each In short.

| Chapter | World and what moves | Real layer or data | Pinned labels, counts, notes |
|---|---|---|---|
| hook | The space world: the real Earth (Blue Marble, clouds, atmosphere rim) turning from Indonesia to the central Pacific; the measured sea-surface anomaly for the week of 28 October 2026 draped on the ocean (`drape`), red over the Niño 3.4 box; the box outlined (`regions`). The questions as kinetic type over it. A glimpse per teaser: three rulers rising (1997, 2015, 2026); a March column shrinking as an April column grows; a line peaking in February 2024. | NOAA OISST v2.1 daily anomaly (public domain; the case's `pipeline/presentation/hero.py` already reads the daily files for 1997, 2015 and 2026; make a whole-globe equirectangular RGBA for the week of 28 October 2026, land and ice clear, as the fire video did for 7 October; credit "NOAA OISST v2.1"). | Credit line above the subtitles: "Earth: NASA Blue Marble · sea temperature against normal: NOAA OISST v2.1, week of 28 October 2026". |
| strength | The same globe, closer. Three weeks side by side as the drape crossfades: 17 December 1997, 18 November 2015, 28 October 2026 (the peaks of each). Then the studio: four laser columns for July–September on the official index (1997 1.84, 2015 1.54, 2023 0.79, 2026 1.69) with the camera settling low, then two columns for the weekly index (2015 3.0, 2026 3.4) with "the record" pinned. The 83% as a counter rolling up. The Dipole: the globe tilts to the Indian Ocean, a cool patch off Sumatra and Java (OISST anomaly, the same week). | OISST anomaly textures for the three peak weeks (`hero.py`'s inputs). RONI and ONI from `figures.json`. | `place()` on the box: "Niño 3.4". Columns labelled with `label3d`. A `.note`: "NOAA treats the latest values as estimates." In short over the globe. |
| reach | The globe: a bright storm cluster over Indonesia (`storm`) drifts east along the equator as reach.2 says it (El Niño pushing the rain east); the camera descends to the relief world over Java (true colour on real heights). On reach.4 the BMKG rule drawn on the ribbon: three ten-day blocks, each filling to 50 mm. On reach.5 and reach.6 Java's 96 rice regencies light in the order of their usual start (map shapes from `cases/el-nino-rice/web/src/data/map.json`, `litOrder`), then a 2026-style late season replays with the shapes lighting weeks later; the 45 seasons as a studio scatter (Niño 3.4 against days late) with the fitted line rising about 25 days a degree. | CHIRPS v3 rain (CC BY 4.0) behind the onset dates; the case's regency onsets (`revamp/regencies.json`, `map.json`); NESEA-Rice10 for the rice land (CC BY 4.0). | Counts on the map: "96 regencies · 45 seasons". `spot()` on one regency as the rule is explained. In short over the map. |
| harvest | The studio: twelve months as 3D columns (rkAmber), one year at a time: 2023, then 2024 (January–April shrinking as the counter rolls −14.75%; May–December growing; the March column handing its peak to April). The 2020 year the same, faster. The "75 percent made up" as a column filling. The 1997/98 line over an old photograph? No: no licensed picture is at hand; keep the columns and pin "1997/98: over 90% of the fall from fields left unplanted (FAO/WFP)". The 2027 scenarios: three columns, 24.4 against 20.8 and 20.5, labelled "if 2027 falls as 2024 did / as 2020 did", with a `.note` "arithmetic, not a forecast". The two tests as two pinned dates on a timeline (June 2027, November 2027). | BPS monthly production (`harvest_monthly`), WebAPI var 2345; the 2 November release for September 2026 if harvest.5b is taken (its column drops to 4.88 beside September 2025's 5.97). | Counters: "−14.75% January–April 2024", "−1.55% the year", "about 75% made up by December". Credit: "BPS, production by month, tonnes of dry unhusked grain". In short over the columns. |
| rains | The relief world over Indonesia from above: BMKG's 699 zones as a 100-block waffle in the Java Sea (as the fire video's relief columns: 100 blocks, 8 lit for "8.4% in the rainy season by 31 October", pinned "59 of 699 zones · BMKG, 3 November 2026"); the camera comes down to Java; a date ribbon August to March along the bottom; each regency's usual start lights on the ribbon's cursor (blue), then the outlook's expected date (amber, dashed) as the cursor runs on past 20 October, "our rain record ends" marked. The typical regency's two dates pinned: "usually about 10 November · expected about 1 January". | The case's outlook (`regencies.json`); BMKG's words only as quoted text. | `.note`: "A research test, not BMKG's forecast; checked against the real rains by 30 April 2027." In short over the map. |
| prices | A 2D timeline that drifts (`V.drift`), January 2021 to September 2026: the world price in rupiah and the wholesale price as two lines with depth blocks at their ends (8,552 against 14,992, pinned "57%"); the policy steps as small dated marks (India's ban 20 July 2023, lifted 28 September 2024). The 10-kilogram bag: a studio `plaque` or counter "about Rp14,500 more", no drawn people. | World Bank Pink Sheet (CC BY 4.0), ECB rates, BPS wholesale and mill-gate prices (`prices_monthly`). | Counters for 10.5% and 4.7%. `.note`: "The split into a part from abroad and a part from home did not hold, so it is not shown." In short over the lines. |
| buffers | The studio: sacks as a waffle, 17 (2023) against 45 (October 2026), dropping in as the counter rolls to "2.6 times", pinned with their dates and sources (Investortrust; Fortune Indonesia); then ships for the imports (3.06, 4.52, 0.45 million tonnes, 2023–2025) and none in 2026; the pumps as a count "27,548 pumps · 275,480 hectares" with a `.note` "where they went has not been made public". | BPS imports by origin (`imports_annual`), the ministry's report, KSP's finding (Kontan). | In short over the sacks. |
| who | The relief world: Java's six provinces heat (`heat`) with −4.5% beside the rest's +2.2%; the rain-fed share as "41%" of a 100-block field; the farmers' terms-of-trade line (February 2024 120.30 to May 104.63) as a 2D line drifting; the 65 and 90 percent as two 100-block waffles filling. | BPS production by province (`bps_java_2023/2024`), the ministry's rain-fed count, BPS terms of trade (`ntp_food_monthly`), Dartanto 2010 (2003 census). | `.note` on the census year. In short over the waffles. |
| space | The sat world: a Sentinel-1 craft (recognisable body and panels, a glow) passing over Java by night with its strip painting radar brightness; the cloud count as twelve studio columns (7% of pictures usable in December–March against 53% in June–September); the radar's find as two columns per year (BPS against ours: 25%, 30%, 35%); the lost satellite drawn leaving its orbit (23 December 2021). If `cases/rice-asean/web/src/data/hero_radar.json` holds the Karawang time-lapse frames, make `media/radar-karawang.mp4` and lay it under the pass with `V.footage` (credit "Contains modified Copernicus Sentinel data, via Microsoft Planetary Computer"). | Sentinel-1 RTC (CC BY 4.0), Sentinel-2 scene counts (Earth Search), the radar study's record (`radar`). | Counters: "25 to 35% of BPS's area", "0 of 5 checks". In short over the pass. |
| decades | The studio scatter: 45 seasons as points, the fitted line sloping slightly down, the 95% band drawn as a translucent slab from −0.14 to −7.48 days a decade with "almost zero" pinned at its upper edge; the band widening to cross zero as decades.3 says "worked out slightly differently". | `new.E-4`, `onset_java`. | `.note`: "With 45 seasons, only a drift faster than about 4 days a decade could be seen." decades.3 is the In short. |
| you, close | Back on the relief map over Java at dusk, the regencies' expected dates glowing; the questions from the hook return as kinetic type with their answers under them; the end card: the big mark with its laser, "openstudy.id/elnino", "Made November 2026 · data 1981 to October 2026", credits with the BPS sentence. Keep the top right clear for five seconds before the end card. | | |

Rules the builder checks before the audit: no text in boxes; nothing still for five seconds (the fire restyle measured 34% still over the whole video; aim at or below it); 3D bars in the electric car's lit style; real Earth; satellites as craft; every uncommon term shown on screen at first use (dasarian, season zone, regency, Niño 3.4, crop year, GKG); every date with its year; the brand bug on every frame; credits above the subtitle band; subtitles one row of at most 64 characters, cut at clauses.

---

## 4. Every number the video says, and where it comes from

| Number | Source (record or saved copy) |
|---|---|
| 14.75% January–April 2024; 1.55% the year; 75% made up by December; 15.9% and flat in 2020 | `web/src/data/revamp/series.json` `national.falls` |
| 3.3 million tonnes January–April 2024; 0.84 million the year; 19% of an average month | `national.years` 2023/2024; facts `bps_java_2023`, `bps_java_2024` (BPS WebAPI var 1498) |
| April 55% and 57% over March (2020, 2024); "more than one and a half times" | `harvest_monthly` |
| 20.8 / 20.5 / 24.4 million tonnes | `national.scenarios` |
| Skill −0.40, three-year average | `revamp/checks.json` `earlier.G-K4` |
| 1.69 (JAS 2026), 1.84 (1997), 1.54 (2015), 0.79 (2023); 1.97 and 2.07 (ASO) | NOAA CPC RONI, facts `roni_jas`, `roni_aso` |
| 3.4 (21 and 28 October 2026), 3.3 (14 October), 3.0 (18 November 2015), record since 1981 | NOAA CPC `wksst9120.for`, fact `weekly_oct`; `enso_weekly` |
| 83% for October–December, 8 October 2026 | fact `noaa_historic` (ENSO discussion) |
| Six weeks above the threshold; BoM 22 October 2026 | facts `iod_bom`, `iod_bom_expect` |
| Two months' delay; 50 mm; 699 zones; 529 zones late; 185 November, 266 December; 59 zones and part of Bogor by 31 October | facts `naylor_delay`, `bmkg_onset_rule`, `bmkg_699`, `bmkg_late`, `bmkg_when`, `bmkg_begun` (BMKG, 3 November 2026) |
| 25 days a degree; 45 seasons; 96 regencies; nearly every one (98%) | `mechanism.slope`; `earlier.G-K1` |
| 52 days; 25 September 2026; 10 November → 1 January; later than any season since 1981; by 30 April 2027 | `regencies.outlook`, `summary.outlook.beyond`, `earlier.G-K10` |
| Rp15,185 (+10.52%), Rp14,018 (+4.72%); Rp14,500 on 10 kg | fact `mill_prices` (BPS, 1 October 2026); arithmetic in section 2 |
| 29% in dollars; 57% of the wholesale price (8,552 against 14,992) | `prices.world_yoy`, `prices.latest_both` |
| 1.7 million tonnes (27 September 2023); 4.5 (7 October 2026); 2.6 times; until May 2027 | facts `bulog_2023`, `bulog_oct7`, `stock_to_may` |
| 3.06 and 4.52 million tonnes imported (2023, 2024); none planned in 2026 | facts `imports_2024`, `no_imports_2026` |
| 27,548 pumps, 275,480 ha; Temanggung | facts `pumps_ministry`, `pumps_ksp` |
| 41% rain-fed | fact `rainfed_area` (3,055,487 of 7,463,948 ha) |
| Java −4.5%, the rest +2.2%; no clear sign across provinces (ρ +0.22, 34 provinces) | facts `bps_java_2023/2024`; `new.E-3_2024` |
| 120.30 (February 2024), 104.63 (May 2024); about 2.4 million tonnes harvested in February 2024 | fact `ntp_2024`; `harvest_monthly` 2024-02 |
| 65% and 90% net buyers, 2003 census | fact `net_buyers` |
| 7% of pictures usable December–March; 85–95% elsewhere; 25–35% found; 100-metre cells; 23 December 2021 | `radar.cloud`; facts `riice`, `s1b_lost`; `radar.years` |
| About 4 days a decade earlier; almost zero to 7.5; 45 seasons; no trend without the Dipole | `new.E-4` (−3.81; −0.14 to −7.48; `without_dipole` +0.89) |
| June 2027; November 2027 | `new.E-1a.expected`, `new.E-1b.expected` |
| 4.88 million tonnes September 2026, 18% below 5.97 (optional line) | fact `bps_sep_2026_release` (BPS, 2 November 2026) |

`pack.py` writes these into `material.json`; `figures.json` for the kit comes from it (the fire video's `make_figures.py` is the pattern). `vk story` must report no typed number.

---

## 5. Build order

1. Re-run `pack.py` on the refreshed records; write `figures.json`; `script.py` with the lines of section 2; `vk story`. Put the proposal (changed lines, their sources, the `--plan` count) to the owner. Stop until the yes.
2. `video.json` as above; the OISST drape textures and the Java map shapes in `assets-3d/` and `visuals.py` (fix for the fire video's province-shape bug: never reuse the shapes' variable name).
3. `scenes.js` in the fire grammar, chapter by chapter; `cues.py`; `clips.json` if the radar clip exists.
4. `vk voice --only` for the approved lines; `vk score`, `vk sound`, `vk sync` (must print "in sync").
5. `vk build`, `vk audit` (0 issues inside y 80–880 with subtitles on), every line's frame by eye, `vk scan` for the 3D; the motion map against the fire restyle's 34% still.
6. The adversarial panel on the frames (designer, statistician, news editor, first-time viewer, Indonesian reader); fix; rebuild.
7. Render only with the owner's yes, one video at a time on the laptop or on the VM when it is on for research; `vk opening`, `vk attach`, `vk captions`; stills from the mp4, the length (under 15:00 with the opening), 0 flashes, loudness.

## 6. Decisions for the owner (video)
1. Approve the 18 changed and new lines of section 2 (and whether to take strength.4b and harvest.5b).
2. The cut order in "Length", if `vk story` lands over the cap.
3. Whether the Karawang radar time-lapse may be shown as footage (Copernicus data, attribution required; the channel is not monetised).
