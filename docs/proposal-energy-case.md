# Sun, wind, rivers, volcanoes. Why does Indonesia still run on coal? A new case proposal

*Draft 1, 5 November 2026.*
- **Decided, 5 November 2026:** the owner chose every default in section 6 ("defaults"). The research VM waits ("not now"). The checks are frozen in `cases/energy/spec/energy-2026-11.md`.
- **Status:** nothing new has been computed for this plan. While researching, some totals were worked out from published tables; they are marked "our arithmetic" in the notes and listed under "Seen before the checks".
- **Research:** the five reports in `docs/energy/research/`:
  - `where-we-stand.md`: Q1, Q2, Q5;
  - `potential.md`: Q3, Q4;
  - `why-so-little.md`: Q6, Q7, Q10;
  - `villages.md`: Q8;
  - `regions.md`: Q9.
- **Quotes:** 706 quotes were found word for word in saved copies of their sources (150, 150, 150, 150 and 106). Each researcher checked by script, and I re-ran all five checks with the same result. The copies are in `cases/energy/data/research-2026-11/` (git-ignored).
- **Numbers are as the sources report them.** "Our arithmetic" marks a calculation.
- **No electric cars.** The owner asked for this case to stand on its own. The nickel-and-coal story and the Vietnam line move here from the electric-car video (`video/cases/electric-car/moved-to-energy-case.txt`).

## In short

**The owner's ten questions** (approved 5 November 2026):
1. Where does Indonesia's energy come from?
2. Do we depend on other countries, and will our own run out?
3. Are we really that rich in clean energy?
4. Why is nature so generous here, and what can each source actually do?
5. Did we hit our own targets?
6. So why so little?
7. Where did the new power go instead?
8. Can a village run its own small plant?
9. What's the best source for each region?
10. What's already working, and will the current plan get us there?

**Decided on 5 November:** regency level for resources, province level for demand; the case takes the `/energy/` address.

**What the research found:**
- **We sell what we dig and buy what people burn.** Energy exports are four times imports, and 92% of them are coal. In 2025, 8 of every 10 cooking-gas cylinders and about 6 of every 10 litres of petrol came from abroad; 2 of every 3 tonnes of coal left. At 2025 output, proven oil lasts 10.5 years, proven gas 14, coal reserves 41.
- **The official coal figure was low.** Until the 2024 row, ESDM's generation table left out the power factories make for themselves. Counted, 2025 is 494.4 TWh with coal-fired steam plants at 67.6%, and sun and wind at 4 of every 1,000 kWh.
- **The target was missed, and the rise is mostly burned fuel.** 15.71% against 23% for 2025. 94% of the rise since 2015 came from biofuel and biomass. Sun and wind added 0.40 points.
- **The "3,687 GW" headline is soft.** 89% of it is one solar figure, first stated in a 2021 talk, with no published method we could find. The parts are different kinds of number: hydro's 75 GW dates from 1983; geothermal's 23 GW includes speculative resources, and only 3,433 MW is proven, so what's built is already about 80% of that. But solar's size holds up independently (IRENA 2,898 GW). IESR's screen leaves 333 GW that pass a financial test, three times today's whole fleet.
- **Distance matters more than scarcity.** Java and Bali buy 69.5% of PLN's electricity and hold 19.6% of the official potential, and 0.6% of the hydro.
- **Waves and tides: nothing commercial runs here, and almost nothing anywhere.** ESDM records 0 GW. Marine power worldwide is 490 MW, nearly all tidal barrages in Korea and France.
- **Nobody we found weighs the reasons against each other.** Some can be sized from public records: the US$70 coal cap, worth about 2 to 3 US cents off each kWh from PLN's coal plants; subsidy and compensation of Rp 177 trillion to PLN in 2024; a 42% reserve margin on Java-Bali, but 3% on Bali alone. Others stay case by case (land and local opposition) or remain claims (how long permits take, what take-or-pay really costs).
- **The new power went outside PLN.** 22.1 GW of coal against 3.6 GW of clean power from 2019 to 2024, half of the coal built by companies for their own use. Electricity used outside PLN rose fivefold since 2015, to 137 TWh.
- **A village can run its own plant, but most have not lasted.** The best evaluation followed 23 grants four years on: 6 dead, 13 below par, 4 working. No national count exists. Money ends plants more than technology does: one island needs Rp 200 million for batteries, nine years of everything its 62 houses pay. When PLN arrives, the plant usually loses its customers.
- **Nobody has named a best source per regency.** All the data needed is open, with three licence traps (section 3).
- **Hopeful, from the same records:** 2025 was the best of the ministry's six-year table, with 1.3 GW of clean capacity added. Indonesia is first or second in the world for geothermal, depending on the count, and added the most in 2025. Cirata floating solar sells at about 5.8 US cents. Villages with no electricity at all fell from 2,519 (2014) to 70 (2024), though these are different counts.

## 1. The questions and what answers them

| Q | Answered by | New computing? |
|---|---|---|
| 1 Where it comes from | ESDM's handbook (HEESI 2025), Ember, PLN and RUPTL tables | No: charts from published tables |
| 2 Dependence, running out | HEESI, BPS trade, budget figures | No |
| 3 How rich | ESDM, RUEN 2017, IRENA, IESR, and our own sums from open solar and wind maps | **Yes** (EN-3) |
| 4 What each source can do | Physical sources; capacity factors from ESDM's 2025 records; costs from Perpres 112/2022, IRENA, the Danish-Indonesian cost report | Arithmetic only |
| 5 Targets | PP 79/2014, PP 40/2025, HEESI, Ember for neighbours | EN-5 if the old plan's table can be found |
| 6 Why so little | A table of reasons, each marked measured, case by case, or claim | **Yes** (EN-6) |
| 7 Where the power went | Our own earlier study, updated with HEESI 2025, GEM and Ember | Mostly already done |
| 8 Villages | MCC, RWI, ESDM, Kemendesa, Podes; plant list with coordinates | **Yes** (EN-8) |
| 9 Best source per region | Open maps plus one cost list | **Yes** (EN-9): the case's main new work |
| 10 Working, and the plan | RUPTL 2025-34, EBTKE, IRENA | Arithmetic only |

## 2. Candidate checks (final marks fixed in the spec)

**Seen before the checks** (no check can claim to be blind to these):
- every published table quoted in the five notes, including the official potential by province and region, the neighbours' shares, reserve margins by system, and the coal benchmark against the cap;
- PVOUT for ten cities; IRENA's and IESR's totals; a first try on ESDM's wind layer, which gave about 228 GW against the published 60 GW;
- the earlier energy case's results (checks 1, 2, 3, 4, 7 passed; 5, 6, 8 failed) and the readiness case's (R-3 and R-5 failed; R-5 failed Indeks Desa's electricity item 166).

| Id | What | Pass mark (proposed) | Blind? |
|---|---|---|---|
| EN-3a | Solar: is there room for the official 3,294 GWp? (Changed before computing; see the spec's Amendments) | The area it needs is at most 10% of strict land | Mostly |
| EN-3b | Solar by province: do our sums rank provinces like RUEN Table 44? | Rank correlation at least 0.6 | Yes |
| EN-3c | Wind: same two tests against RUEN Table 46 and 60.6 GW | Inside the range; 0.6 | Partly; one first try seen |
| EN-3d | Java's share of solar: ESDM says about 20%, IRENA's mapping about 2%. Which do our sums support? | Reported as a measurement | Yes |
| EN-3e | How much official geothermal lies under forest today (2011 figures: 42% and 70%)? Badan Geologi's 369 points against WorldCover tree cover | Reported as a measurement | Yes |
| EN-3f | How much solar has really been built? Solar farms detected by satellite (TZ-SAM, CC BY-NC, already held, to Q4 2024 unless a later release exists) against official solar capacity at the same date. It sees large farms, not rooftops; its capacities are estimated from panel area, and it has no published accuracy for Indonesia | National: the satellite total within 30% of the official total less rooftop. Provinces: rank correlation at least 0.6. On failure the page shows both numbers, without calling either wrong | Partly; the points were on the old dashboard, the comparison has not been computed |
| EN-5 | Did the last plan deliver? Clean capacity built in 2021-2025 against RUPTL 2021-2030's path | At least 70% delivered. Dropped, visibly, if that plan's table can't be found | Yes |
| EN-6a | Cheap coal: at the benchmark price instead of the cap, does PLN's coal cost per kWh pass solar's price ceiling? | In most years 2019-2025 | Partly |
| EN-6b | Too much power: do PLN systems with larger reserve margins add less clean capacity? | Rank correlation at or below -0.3, at least 15 systems | Yes |
| EN-6c | Follow the money: do provinces with the costliest fossil power add more clean capacity? | Rank correlation at least 0.3 | Yes |
| EN-8a | Can villages' own hours be trusted? Under-6-hour reports (Kemendesa) against Podes non-users, by regency | Rank correlation at least 0.5. If it fails, EN-8b isn't reported | Yes |
| EN-8b | Do villages with a listed government plant (2011-2016, 675 points) report 12 hours or more more often than others in the same regency? | At least 10 points more | Yes |
| EN-9a | Do our resource figures agree with official tables? Rank against RUEN by province; atlas against ESDM's regency layers | 0.6 by province, 0.7 by regency. On failure the page shows both numbers for that source | Yes |
| EN-9b | Are real plants where we say the source exists? | 90% of geothermal, 80% of hydro and bioenergy, all wind farms in regencies that pass | Yes |
| EN-9c | Does the answer hold under other costs and land rules (low and high costs, 8% and 12% cost of money, strict and lenient land)? | The cheapest-kWh label holds in 70% of regencies. On failure the page shows the two cheapest and "too close to call" | Yes |

## 3. Data, once (no schedule)

No daily or monthly pull. Everything is fetched once and dated.

- **Held:** HEESI 2025, RUPTL 2025-34, ESDM and PLN statistics, Ember's yearly data, GEM's tables; Podes tables, Indeks Desa; night lights for 514 regencies; solar farms detected by satellite (TZ-SAM).
- **New, open, no account:** Global Solar Atlas world file (the Indonesia pack is from 2019, so use the world file, once), Global Wind Atlas, ESA WorldCover, Copernicus elevation, PEATGRIDS, HydroATLAS rivers, gridfinder, Harvard's palm mill list (CC0), ESMAP's small hydro database, and ESDM's One Map layers: solar, wind, hydro, geothermal, off-grid plants.
- **Size and time:** about 13 GB, about one working day on the research VM, peak disk 25 to 30 GB. Nothing here belongs on the laptop.
- **Three licence traps:**
  - **WDPA** (protected areas) bars sub-licensing even in derived work.
  - **Forestry Ministry** forest-estate maps: images only for the public, GIS files for government and universities, use to be reported within six months.
  - **OpenStreetMap** is share-alike, which may catch a distance-to-grid table.
- **One Map layers state no licence.** Earlier cases used ESDM data with attribution; the same applies here.
- **Needs an account or form, so not used by default:** CDS and EWDS (ERA5 has a public copy), Copernicus Marine, TPXO, ANU's spreadsheets, GEM's newest form.

## 4. What the page shows

One main page, story first, with the built date and data window, in the magazine voice of the electric-car page. Each question gets a yes or no first, numbers say what they mean, and each section ends on a plain conclusion. Then "Explore the data", then the technical article.

- **The picture of what leaves and arrives:** coal out, fuel and gas in, "of every ten".
- **The headline taken apart:** 3,687 GW by source and by kind of number, against what's in use.
- **Each source's card:** why it's here, day and night, cost, how ready it is. Waves and tides get a plain "not yet".
- **Target against delivered, and neighbours.**
- **The reasons table:** measured, case by case, or claim, with sizes in rupiah where they exist and no invented ranking.
- **Where the power went:** the nickel-and-coal chapter, with the satellite map.
- **Villages:** what a plant gives a house, what it costs, why most stop, what lasted.
- **Find your region:** a map of 514 regencies, each with its cheapest clean source, its cheapest clean source that also runs at night, how much of the province's demand it could meet, and what it would replace.
- **The ending:** what's working, and the plan's own pace.

The older energy tools and the article "Is Indonesia's electricity getting cleaner?" move here. Then a video, after the page.

## 5. Limits

- **"Best" is a first screen, not a project plan.** It can't say whether land can be had, whether the local grid can take the power, who pays, or how supply matches demand hour by hour.
- **Solar will probably win "cheapest" nearly everywhere.** That's why each regency gets a second answer: the cheapest that also runs at night.
- **Costs are national.** One cost list, dated 2021 to 2024; local costs differ. Generation cost by system (BPP) is old: the last full table we could read is for 2017.
- **Demand stops at the province.** No public table of electricity sold by regency exists, and our earlier check failed night lights as a stand-in.
- **Reasons are sized, not ranked.** Sizing money isn't proving cause, and correlations across systems (EN-6b, EN-6c) can't settle it.
- **Nobody has counted working village plants.** "Most have not lasted" rests on one strong evaluation, small studies and officials' words.
- **Some sources refused us:** IEA, IEEFA, IISD, Energy Institute and others. Budget figures come through news because the finance ministry's site timed out. The notes mark each case.

## 6. Decisions for the owner (defaults in brackets)

**Decided, 5 November 2026: the owner chose every default.**

1. **Title:** [Sun, wind, rivers, volcanoes. Why does Indonesia still run on coal?]
2. **The checks:** [the fifteen in section 2], frozen in a spec and committed before any is computed. I set the marks, as agreed for all cases; you can review them.
3. **What "best" means:** [lowest estimated cost per kWh among sources our data show exist in that regency, no weighted score, two answers per regency, "too close to call" where costs overlap]. Ocean never competes; geothermal with only speculative values shows as "needs exploring".
4. **Land rules:** [tree cover, peat, cropland, steep land and water from WorldCover, PEATGRIDS and elevation]. Protected land outside forests is then not excluded, and the page says so. WDPA, Forestry Ministry files and OpenStreetMap [not used]; gridfinder for distance to the grid.
5. **Accounts:** [none registered]. The public ERA5 copy for wave power, GEM's held copy. The BPS key already in `.env` [read-only, for crop tables].
6. **Where it runs:** [the research VM, one working day, 13 GB], when you start it. The sinking-coast study also needs the VM by about 11 November, before its products expire from 12 November, so I suggest doing both in the same session. Its disk should be checked first.
7. **Politically sensitive parts:** [where evidence agrees or not, no blame]. Companies and officials named only where they are the source, on the record. Local opposition told with both sides' stated positions, and no claim about how many support or oppose, because no survey exists.
8. **Officials' claims** (for example 2030 geothermal leadership, "no diesel imports", "17-20% for 2025"): [quoted exactly with dates and set beside the records].
9. **The electric-car page:** [keeps its nickel section until this page is live, then replaces it with a short link].
10. **One legal reading:** my researcher reads renewable prices as set by price ceilings times a location factor since 2022, no longer by regional generation cost (BPP). [The page says "our reading of Perpres 112/2022"], unless you want a lawyer to check it first.
11. **The hopeful fact:** [picked after the checks, from the case's own records]. Candidates: 1.3 GW added in 2025; geothermal's rank; Cirata's price; the fall in villages with nothing.
12. **The video:** [after the page].
