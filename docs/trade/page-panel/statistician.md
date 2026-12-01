# Statistician's report: trade page panel, 1 December 2026

## 1. Verdict

The arithmetic is sound. Every figure I recomputed matches its record: 16 claim counts from BPS's books and WebAPI lines, TR-2b, TR-4a, TR-4b, TR-4c, TR-7b, the oil and gas balance, the 2025 chapter shares, the hero shares, and the hopeful fact. All charts start at zero.

The page is not ready to publish, because of what several numbers are made to mean:

- **The 2025 nickel multiple (2.3 times)** rests on a ministry ore figure that jumps 78% in one year. The page says that figure is "on one basis from 2023"; the ministry's own 2025 report does not support that.
- **The claims chapter** shows four officials' and analysts' figures as matching no record, when each equals another BPS count the study already holds, to within about 1%.
- **The lead answers "did hilirisasi pay off?" with "yes".** No check's allowed wording says that.

There are also smaller false statements: a wrong quarter count, a chart title, "mostly", and records promised beside claims but not shown.

Counts: **13 MUST, 8 SHOULD, 4 NOTE.**

Not verified:
- ESDM's 2024 report (176.08 Mt). Its saved copy is not on this laptop.
- Which World Bank series give the 1998 and 2022 history figures.
- Whether BPS publishes sampling errors for the Sakernas province tables.

## 2. Findings

### MUST

**M1. TR-4b: the 2025 ratio rests on an ore count that is not shown to be on one basis.**
Story, "After paying for imported inputs, did processing beat selling the ore?"; article, TR-4b and part 11.

Published:
- "The check covers 2023–2025 only: the energy ministry's count of ore processed at home is on one basis from 2023, and its earlier reports count only some smelters."
- "The ore processed at home, by the energy ministry's reports, went from 175.6 million tonnes in 2023 to 313.7 million in 2025, while exports rose from US$30.8 billion to US$34.6 billion."

Evidence:
- `data/revamp/inputs/lakin/nickel_ore_processed.csv`: 175.62 (2023), 176.08 (2024), 313.67 (2025). That is +0.3%, then +78%.
- `usgs/nickel_mine_output.csv`: nickel mined 2.03, 2.31, 2.60 Mt. That is +13.8%, then +12.6%. The implied nickel per tonne of ore is 1.16%, 1.31%, then 0.83%.
- Nickel-chain exports rose 12.3% in 2025.
- The 2025 report (`raw/small/lakin/lakin_2025.pdf`, Tabel 3.13) gives "313,67 Juta Ton/313,67 Juta Ton", processed equal to mined. Its footnote: «Data angka produksi material yang diolah dalam negeri berasal dari Smelter yang terintegrasi IUP/IUPK».
- The 2023 report also sets processed equal to mined (175,62 / 175,60). It says ESDM lacks ore-input data for smelters not integrated with a mine, «hampir 80% smelter nikel tidak terintegrasi».
- The inputs manifest itself warns: "the lead should confirm every year is on the same basis before the run".
- The study's own claims record (G-24, Arifin Tasrif, 2 August 2024) holds «tahun lalu kebutuhan smelter itu 220 juta ton» for 2023, against the report's 175.62.

Sensitivity (my arithmetic on the check's values):
- 2023 at 220 Mt: 3.92 × 175.62 / 220 = **3.13**, below 3.3.
- 2025 with ore growing as USGS's nickel did (176.08 × 1.1255 = 198.2 Mt): 2.26 × 313.67 / 198.2 = **3.58**, above 3.3.

So "below 3.3 in 2025, and only in 2025" is not robust in either direction. The outcome stands by the rule as written, but the page must not present the fall from 3.7 to 2.3 as a fact about the trade.

Replacement, story, in place of the first sentence of "What to hold against this result":
> "The ore count is the weakest part of this sum. The energy ministry's reports give the same tonnage for ore mined and ore processed, and its 2025 report says its figure comes from smelters tied to a mine. That figure rose from 176.1 million tonnes in 2024 to 313.7 million in 2025, 78% in one year, while the nickel mined rose 13%, by the US Geological Survey's estimate, and nickel-chain exports rose 12%. So the fall from 3.7 to 2.3 times may be partly a change in what the ministry counted. The check covers 2023–2025 only, because the ministry's 2022 report counts only some smelters; whether the three years are on one basis could not be confirmed."

Article, part 11: replace "is on one basis only from 2023" with "counts every smelter from 2023, by the 2023 report; the 2025 report's footnote limits its figure to smelters integrated with a mining licence".

Wherever the lead and short answers say "not in 2025", add "on the ministry's ore count".

**M2. Four figures shown as matching no record equal another BPS count the study holds.**
Story, "The claims, beside the records", four cards.

Published, for example: "BPS's 2021 exports were US$18.7 bn for the nickel chain and US$22.2 bn for the nickel chain plus all of chapter 72, neither within 5% of the figure."

Evidence. My recomputation from `bps_books/x_hs.csv` and `bps_api_codes` agrees with the README's consistency table:

| Claim | Figure | BPS count that equals it | Value | Gap |
|---|---|---|---|---|
| Joko Widodo, 30 Nov and 21 Dec 2022, for 2021 | US$20.8 bn and 20.9 bn | all of chapter 72, 2021 | US$20,925,554,861 | 0.6% and 0.1% |
| Bahlil Lahadalia, 12 Feb 2026, for 2017 | US$3.3 bn | all of chapter 72, 2017 | US$3,336,106,709 | 1.1% |
| Airlangga Hartarto, 7 May 2026, for 2025 | US$9.73 bn | all of chapter 75, 2025 | US$9,732,144,542 | 0.0% |
| SOAS, April 2026, for 2023 | US$22 bn | the IMF's product set, 2023 | US$22.06 bn (recomputed) | 0.2% |

The cards are true to Amendment 3's two counts. But they leave the reader believing these figures match nothing in BPS, while the page holds the matching record and shows chapter 72 alone on Faisal Basri's card. The spec's "Always" list says records that disagree are shown side by side "with what each counts". By the same test, 15 of the 18 figures match a BPS count, not 11.

Replacement: keep the rule and add no verdict word, but add a third line to each of the four cards and one sentence. For the 2021 cards:
> "US$20.93 billion — all iron and steel (chapter 72), 2021. The figure equals BPS's exports of all iron and steel, which include steel made without nickel."

For the 7 May 2026 card:
> "US$9.73 billion — nickel and articles of nickel (chapter 75), 2025. The figure equals this count, which leaves out ferronickel and stainless steel."

Under the chapter's lead add:
> "Four of the other seven equal a different count of the same records, shown on their cards."

The owner decides whether Amendment 3 needs an amendment.

**M3. The lead says hilirisasi paid off; no check's allowed wording does.**
Story lead, Part three's result and "The answer"; article lead.

Published: "Did hilirisasi pay off? In export earnings and in jobs, yes, on these records; by the industry ministry's own smallest multiple, not in 2025; and whether the profits stayed in Indonesia could not be tested."

Evidence:
- TR-4b's outcome is the middle one, "Above the ore's value, but not 3.3 times in every year". Its allowed sentence is "Above what the ore would have fetched, but less than 3.3 times in [years]".
- The sum subtracts imported inputs only. The page itself lists what is left out: Indonesian coal, profits to owners abroad, and (under Limits) taxes forgone. The cost of building the smelters is in no check.
- TR-7b counts all manufacturing jobs in three provinces, and the page says "not every one of these jobs is in a nickel plant".
- Under Limits the page says "This page does not say whether hilirisasi is good policy". "Yes" to "pay off" says more than that.

Replacement:
> "Did hilirisasi pay off? The records answer parts of it. After paying for imported inputs, nickel exports were worth 2.3 to 3.9 times what the same ore would have fetched raw in 2023–2025; in 2025 that was below the industry ministry's own smallest multiple, 3.3. BPS's labour survey counts 426 thousand people working in manufacturing in the three nickel provinces in 2025, against 130 thousand in 2014. Costs paid inside Indonesia, taxes forgone and profits paid abroad are not in these sums, so the records cannot say whether it paid off overall."

**M4. The "7 quarters" count comes from the mislabelled SEKI file.**
Story, "Did the profits stay?" and the "Profits abroad" card; article, TR-7a.

Published: "it needed 40 complete quarters of matching records and had 7"; "7 quarters of matching records, where the check needed 40"; "which leaves 7".

Evidence:
- `inputs/seki/equity_income_paid.csv` has 66 consecutive rows starting at 2010 Q1, so it ends at 2026 Q2. Its year labels are wrong from 2020 (already known).
- `TR-7a.json` gives `n_quarters: 7` and `sample: 2024Q1-2026Q4`, a quarter that does not exist in the data.
- With correct labels the complete quarters are 2024 Q1 to 2026 Q2: **10**, as Amendment 1 itself expected ("about 10").

The outcome (not run) does not change, but the printed number is wrong, and this is a page figure that does use the mislabelled file.

Replacement: "and had 10" in all three places, after the file is re-read. Until then: "and had about 10".

**M5. "Mostly prices" is true year to year, and misleading as the answer to "what moves the import bill".**
Story, short answers, Part five heading and result, "The fuel bill" card.

Published: "Is the fuel import bill about prices or volumes? Mostly prices."

Evidence, from `bps_tables/migas_value.csv` and `migas_weight.csv`:
- I reproduce 14 of 17 years.
- The weight of crude oil and oil products imported rose from 35.5 million tonnes (2008) to 55.3 million (2025), 56% more.
- Split once over 2008 to 2025 with the check's own formula: volumes added US$17.4 billion to the bill and prices took US$9.7 billion off.
- The 17 yearly parts sum to +13.9 for volumes and −16.0 for prices.

Prices decide the swings; volumes drove the growth.

Replacement:
> "Year to year, mostly prices. In 14 of 17 years, prices moved the oil-and-gas import bill more than volumes did. Over the whole period the amount bought grew: 35.5 million tonnes of crude oil and oil products in 2008, 55.3 million in 2025."

**M6. "Mostly" in the first sentence is false by the page's own shares.**
Story lead, "The answer".

Published: "Indonesia sells mostly mineral fuels (coal, oil and gas) (16%), palm oil and other fats and oils (12%) and iron and steel (10%), and buys mostly ..."

Evidence: `explorer.json`, 2025. The three export chapters are 15.87 + 12.16 + 9.90 = 38% of exports. The three import chapters are 15.23 + 15.18 + 13.21 = 44% of imports.

Replacement:
> "Indonesia's three largest exports are mineral fuels (coal, oil and gas) (16%), palm oil and other fats and oils (12%) and iron and steel (10%), together 38% of what it sells. Its three largest imports are mineral fuels (15%), machinery (15%) and electrical goods and electronics (13%), together 44%, by BPS's 2025 records."

The short answer "It sells ...; it buys ..." needs "most of all" or the same shares.

**M7. A chart title is contradicted by the table behind it.**
Story, Part five.

Published: "Oil and gas: a surplus until 2011, a deficit since".

Evidence: `migas_value.csv`, 2008: exports 29,126.2, imports 30,552.9, a deficit of US$1.4 billion. 2009 to 2011 were surpluses of 0.04, 0.63 and 0.78.

Replacement: "Oil and gas: a deficit in every year since 2012". The text beside it is already right.

**M8. Eight "not tested" entries promise a record beside them and show none.**
Story, "Claims this study did not test".

Published, eight times: "No check in this study tests this claim; the record beside it shows what BPS or the study holds."

Evidence:
- `web/src/data/revamp/claims.json` holds `beside` records for G-17, G-20, G-24, G-33, I-17, I-18, A-08 and A-19.
- `components/Claims.astro`, the REST block, prints only the reason and the source link.
- Amendment 3 requires "the record beside them where one exists".

Examples of what is missing:
- G-17 (a US$2.06 billion surplus with China in 2023): BPS's tables give exports 65.04, imports 63.39, balance +1.65.
- G-20: 15.84 million tonnes of ore imported in 2025, 96.8% from the Philippines.

Replacement: print each `beside` row under the reason, as the scored cards print counts, for example "US$1.65 billion — balance with China, 2023 (BPS: exports FOB less imports CIF)". Or remove the promise.

**M9. Some "not tested" reasons describe a figure the quote shown does not contain.**
Story, same section.

Published:
- Under Bahlil Lahadalia's quote about US$45 billion in 2026: "The figure is a target for 2040, and no check in this study tests it."
- Under Joko Widodo's «Ada lompatan nilai tambah...»: "The figure is a projection of state revenue from bauxite".

Evidence:
- The component shows `c.quotes.slice(0, 1)`, the claim's first quote, for every figure of a claim.
- G-23's 2040 figure is in its second quote («pada tahun 2040 target kita mencapai 618 miliar USD»).
- The same fault shows on G-03, on G-16 (twice, with the same quote), on G-18 and on G-19.

Replacement: show the quote that holds the figure (`fig.text`, or the matching quote), or name the figure in the reason: "The US$618 billion target for 2040 ...".

**M10. "These 10" claims: one is not covered by a run check, and one is judged against a different quantity.**
Story, "Claims that a check covers".

Published: "These 10 are about jobs or about the value left after imported inputs, two subjects on which this study has a check. The check's own outcome is the judgement".

Evidence:
- `claims.json`: 9 entries have TR-7b or TR-4b. The tenth, A-01 (Faisal Basri), points to TR-7a, which was not run, and is about profits and revenue.
- INDEF's «jumlah lapangan kerja di daerah hilirisasi turun sekitar 0,9%» is a change in jobs of all kinds, over a period the quote does not give. It is set under "the survey shows the parks' jobs", which is manufacturing jobs in three provinces, 2014 against 2025. These are not the same quantity. It is the same kind of fault as I-18.

Replacement, intro:
> "Nine of these are about jobs or about the value left after imported inputs, two subjects on which this study has a check. One is about profits, where the check was not run."

Replacement, INDEF's card:
> "The study's check counts manufacturing jobs in the three nickel provinces in 2014 and 2025 (129,738 and 426,157). INDEF's figure is a change in all jobs in the areas it studied, over a period the report does not give here, so the two are not the same measure and neither tests the other."

**M11. "18 figures that name a year" is not what the 18 are, and the Explore tool turns floors into point figures.**
Story, claims lead; "A claim and its record".

Published:
- "Of 18 figures for nickel exports that name a year, 11 match the records."
- In the tool: "Joko Widodo, 21 December 2022: US$30.0 billion for 2022" and "Bahlil Lahadalia, 14 October 2026: US$40.0 billion for 2025".

Evidence:
- 13 of the 21 unscored figures also name a year or years: 2014, the 2017–2018 spans, 2022, 2025, 2026.
- The two tool entries are «lebih dari 30 miliar dolar AS» and «lebih dari USD40 miliar». They are floors that the chapter itself marks "not scored", yet the tool draws them as bars of exactly 30.0 and 40.0 beside the counts.

Replacement, lead:
> "Of the 18 figures for nickel exports that the rule could score, 11 match the records."

In the tool, drop the two floors, or label them "more than US$30 billion" with no bar for the claim.

**M12. The 2019 world share is also an estimate, and uses a different 2019 tonnage from the one the page uses elsewhere.**
Story, history, "Third try" and the three-tries table.

Published: "Indonesia mined 29.6% of the world's nickel in 2019 and 66.7% in 2025, the second an estimate".

Evidence:
- `docs/trade/research/history.md` line 355: "29.6% (2019, estimate) ... 66.7% (2025, estimate)", from the 2020 summary's 800,000 of 2,700,000 tonnes.
- TR-4a's record uses 853,000 tonnes for 2019, the later final figure.

Replacement:
> "Indonesia mined about 30% of the world's nickel in 2019 and 66.7% in 2025, both estimates when published, by the US Geological Survey's summaries of 2020 and 2026."

**M13. Palm oil: the sentence reads as if Indonesia's share passed Malaysia's, and the heading claims a cause.**
Story, short answers, Part four, "Palm oil" card.

Published: "Yes, and beyond Malaysia. After the 2011 duty change, refined oil rose from 38.6% to 62.7% of Indonesia's palm oil exports, 33.1 points more than Malaysia's share, which went from 78.0% to 69.0%."

Evidence (`TR-3a.json`):
- 33.1 is the difference between the two changes (+24.1 and −9.0).
- Indonesia's share after the change (62.7%) was still 6.3 points below Malaysia's (69.0%).
- The heading asks "did a tax push exports toward refined oil?" and answers "Yes". The check is a before-and-after difference between two countries. The allowed wording is temporal ("after the 2011 duty change"), and the page lists three other causes.

Replacement:
> "Yes, the mix turned toward refined oil after the tax, while Malaysia's did not. Refined oil rose from 38.6% to 62.7% of Indonesia's palm oil exports, 24.1 points, while Malaysia's share fell 9.0 points, from 78.0% to 69.0%: a gap of 33.1 points between the two changes. Indonesia's share was still below Malaysia's."

Heading: "Palm oil: did exports turn toward refined oil after the 2011 tax?"

### SHOULD

**S1. TR-4b: put a number on "low-grade ore flatters processing".**
Story, same section.

Published: "the 2017–2019 exports were low-grade ore, which flatters processing".

Evidence, from the check's own records:
- The ore price used is 32.94 constant dollars, which is US$38.2 a tonne in 2025 dollars (× 1.161).
- Imported ore landed at US$746.6 million for 15.84 million tonnes in 2025: US$47.1 a tonne (CIF).
- At that price the 2025 ratio is 27.12 / (313.67 × 47.14) = 1.8.

Add:
> "Ore bought from abroad in 2025 cost US$47 a tonne on arrival, against the US$38 used here; at that price the 2025 multiple would be 1.8."

**S2. Rice: say what the 5% base is.**
Story, Part six.

Published: "BPS recorded 75 thousand tonnes on these lines in January to December 2025, 2.2% of the same months in 2023–2024. That is within the 5% ..."

Evidence:
- The base is the yearly average of the two largest import years in the study's records (3.06 and 4.52 million tonnes of all rice). On this line the base is 3,344,072 tonnes, so 5% of it is 167 thousand tonnes.
- Monthly lines start in 2023, so no normal year can serve as the base.
- The count is one line (10063099), not "lines".

Add:
> "The base, 2023 and 2024, were years of unusually large imports, so the 5% mark was 167 thousand tonnes. '2.2% of the same months in 2023–2024' means 2.2% of their yearly average."

The same clarification ("of the average for the same months") is needed for diesel's 52.1%.

**S3. TR-4a: the 1.4 and the 21% are not connected for the reader, and "shipping" is "mining".**
Story, "More nickel, or higher prices?"

Published: "So each tonne of nickel earned about 1.4 times as much as before, and the world nickel price accounts for 21% of the rise in value".

Evidence:
- Value per tonne rose 5.54 / 3.83 = 1.45 times.
- The Pink Sheet nickel price averaged US$12,479 in 2017–2019 and US$17,832 in 2023–2025: 1.43 times.
- So almost all of the rise per tonne is the world price (0.209 of the 0.216 left after volume).
- The quantity is nickel mined, not shipped. The caveat says so two sentences later.

Replacement:
> "So each tonne of nickel mined earned about 1.4 times as much as before. The world nickel price also rose 1.4 times, from US$12,479 to US$17,832 a tonne (World Bank), which accounts for 21% of the rise in value and nearly all of the rise per tonne."

**S4. The story never says its dollars are current dollars.**
Story, hero, Part seven and elsewhere.

Published: "Clothing sold: US$8.2 billion a year, then US$8.7 billion".

Evidence:
- The article says "Values are in current US dollars"; the story does not.
- The World Bank's price index (`muv.csv`) averaged 99.6 in 2017–2019 and 115.6 in 2022–2024. A 5% rise in dollars is a fall of about 9% in constant dollars.

Add to the clothing deck: "In current dollars, not adjusted for price rises." Add one line under the hero: "All dollar amounts are current dollars unless the text says constant."

**S5. China's import share "in 2006, 2007 and 2009".**
Story, "With whom: the shift to China"; article, TR-M1.

Published: "supplied 12.3% of its imports in 2006, 2007 and 2009".

The figure is right: it is the mean of 10.9, 11.5 and 14.5 (`TR-M1.json`). But it reads as an error.

Replacement:
> "and supplied about 12% of its imports in the three earliest years BPS's books give (2006, 2007 and 2009) and 32.0% in 2023–2025".

**S6. Biodiesel: 2019 is called a year "when the blend rose", and 2025's fall follows 2024's jump.**
Story, "Did biodiesel replace imported diesel?"

Published: "Only in 2 of the 5 years when the blend rose (2019 and 2025)".

Evidence:
- The page's own list of blend steps has 2018, 2020, 2023, 2025 and 2026; 2019 has no step.
- `heesi/gasoil_imports.csv`: imports rose from 5.15 to 8.02 million kL in 2024, then fell to 5.00 in 2025.
- The spec's honest explanation named the 2024 refinery fall; the page dropped it.

Replacement:
> "Only in 2 of the 5 years the check set (2019, the first full year of B20, and 2025)". Add: "The 2025 fall followed a rise of 2.9 million kilolitres in 2024."

**S7. The hopeful fact is true, but its base is the lowest point of the series.**
Story, after the answer cards.

Published: "refined oil was 38.6% of palm oil exports by weight in 2008–2010 and 84.1% in 2022–2024".

Evidence (`TR-3a.json`, yearly):
- 84.1 is confirmed (84.9, 83.8, 83.4).
- 2008–2010 is the trough of 30 years. The share was 71.6% in 1999 and 45% to 55% in 2000–2007.
- The spec's own candidate wording was "from about half ... to about nine-tenths".

It is the fairest of the three candidates: it is lasting, and it is backed by a scored check, where the rice fall is one year after El Niño. But it should be said without the flattering base.

Replacement:
> "Indonesia now sells most of its palm oil refined, not crude: about half of palm oil exports by weight in the early 2000s, 38.6% at the low point in 2008–2010, and 84.1% in 2022–2024, by CEPII's records; 86.2% in 2023 by BPS's own split."

**S8. Two history sentences cite a link that cannot show their numbers, and one mixes two records.**
Story, "The Asian financial crisis" and "A record surplus, then controls".

Published:
- "In 1998 imports fell 31.2% and exports 10.5%, by the World Bank's series."
- "The 2022 surplus in goods, US$54.3 billion in BPS's revised figures, is the largest in the World Bank's series".

Evidence:
- Both link to `api.worldbank.org/.../TX.VAL.FUEL.ZS.UN`, the fuel share of exports.
- `history.md` line 369 gives the World Bank's own 2022 figure as US$54.5 billion.
- I could not confirm which series the 1998 changes come from.

Replacement: link each sentence to the series used, and
> "The 2022 surplus in goods, US$54.5 billion in the World Bank's series (US$54.3 billion in BPS's revised figures), is the largest in that series, which starts in 1960."

### NOTE

**N1. The jobs figures are survey estimates with no margin given.** Story, "Do the jobs show up in the official survey?" North Maluku's 2014 figure is 12,728 people, a small cell for a household survey. Add: "These are survey estimates; BPS's tables give no margin of error for them." I did not check whether BPS publishes one.

**N2. The battery side counts goods that need not hold Indonesian nickel.** Story, "Has the battery side grown?" Lithium-ion cells were US$1.0 billion in 2025, and nickel metal (US$1.35 billion) also goes to steel and alloys. The definition is the spec's. Add to the caveat: "Cells are counted whatever they are made of, and nickel metal is also used outside batteries."

**N3. Two totals for 2025 imports.** The KPI uses BPS's table (US$241.9 billion). The chapter shares use the WebAPI total (US$241.36 billion, `explorer.json`). No rounded share changes. The IMF card prints "US$19.55 billion" and "(US$19.5 bn)" for 19.546.

**N4. Product labels in the list of 50.** Story, Part eight. 0708 and 0713 both read "Vegetables, leguminous: peas and similar". 0302 reads "Fish: trout and similar", though the heading is fresh fish. 6505 reads "Hair-nets", though the heading is hats and headgear. 6307 reads "Cloths: floor cloths", though the heading is other made-up textile articles. Use the heading's own title.
