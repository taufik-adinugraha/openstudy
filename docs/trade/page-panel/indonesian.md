# Indonesian reader: trade page review (1 December 2026)

Read: `pages/story.txt` in full (all 123 claims), `pages/article.txt` in full, the spec's decisions, allowed claims,
honest explanations and amendments, `claims_vs_records.json` and the page's `claims.json`, `Claims.astro`,
`ExploreDashboard.astro`, `TR-7b.json`, `history.md`, `page-facts.json`, `claims.md` and one saved copy (detik 6877154).
No browser, no build. Nothing in the repository was changed except this file.

## 1. Verdict

The trade and history chapters read fairly to an Indonesian: names, laws and dates are mostly right, and no side is
labelled. The claims chapter is not ready. It shows only the first piece of each quote, so reasons and translations
refer to words the reader cannot see; it promises records that are not shown; and it puts some reporters' sentences
under an official's name. The headline answer ("in export earnings and in jobs, yes") says more than the checks found
and will be read, just after an election, as agreeing with the government. The three nickel provinces get job counts
and little else: the page does not say which park is where, or what the people there would ask first.

Counts: 8 MUST, 11 SHOULD, 6 NOTE.

## 2. Findings

### MUST

**M1. Story, "The claims, beside the records": only the first piece of each quote is shown, so reasons and
translations refer to words that are not on the page.**
- Published (Bahlil Lahadalia, 14 October 2026): «Pemerintah menargetkan nilai ekspor nikel Indonesia sedikitnya
  mencapai USD45 miliar pada 2026. …» then "The figure is a target for 2040, and no check in this study tests it."
- Published (Joko Widodo, 21 December 2022): «Ada lompatan nilai tambah. …» then "The figure is a projection of state
  revenue from bauxite". No figure is in the quote shown.
- Published (Dian Patria, KPK): «dari Januari 2020 sampai Juni 2022. Sumber website Bea Cukai China,"». This fragment
  says nothing; the claim (a gap of Rp 14.5 trillion between BPS and China Customs) is in the hidden second piece.
- Published (Seto, 12 August 2023, jobs card): the Indonesian shown is one detik sentence on headcounts; the English
  adds "[His words:] At IWIP and IMIP, local workers average 85–90% … Rp7 million a month", which is not shown in
  Indonesian. The same happens on Febri's two cards, IMIP's 2 September card and the Airlangga 10 October 2023 cards
  (three entries show the identical first paragraph with three different reasons).
- Evidence: `Claims.astro` renders `c.quotes.slice(0, 1)` for the "check covers" and "not tested" lists. In
  `web/src/data/revamp/claims.json`, 49 of the 104 "not tested" entries and 5 of the 10 "check covers" entries hold two
  or three pieces. G-23's second piece is «…pada tahun 2040 target kita mencapai 618 miliar USD»; G-03's is «…pendapatan
  negara akan meningkat dari Rp 21 triliun menjadi sekitar kurang lebih Rp 62 triliun.»
- Why it matters: a bilingual reader compares the two and finds English "translating" Indonesian that is not there. It
  breaks "quoted exactly" (decision 8).
- Fix: show every piece of the quote (`c.quotes`, not the first), or show the one piece the entry is about and cut the
  English to that piece. For entries split by figure (G-16, G-18, G-19, G-23, G-03), show the sentence that holds that
  figure.

**M2. Story, "Claims this study did not test": eight entries promise a record that is not shown.**
- Published: "No check in this study tests this claim; the record beside it shows what BPS or the study holds."
  (Airlangga Hartarto 18 January 2024; Dian Patria; USGS 2024; USGS 2025–2026; Arifin Tasrif 2 August 2024; CREA
  16 April 2026; CSIS 30 September 2025; Tri Winarno February 2026.)
- Evidence: the entries' `beside` fields hold the records (G-17: exports to China US$65.04 bn, imports US$63.39 bn,
  balance US$1.65 bn in 2023, beside the claimed surplus of US$2.06 bn; G-20: 15.8 Mt of nickel ore imported in 2025,
  96.8% from the Philippines). `Claims.astro` never renders `beside` in this list.
- Fix: render `beside` under each of the eight, as on the scored cards, for example "The record: BPS's tables give
  exports to China of US$65.0 billion and imports of US$63.4 billion in 2023, a balance of US$1.65 billion." Or change
  the reason to "No check in this study tests this claim." Showing the record is better: these are the entries an
  Indonesian reader most wants answered.

**M3. Story, the scored and "not scored" cards: a reporter's sentence is shown under the official's name as his
quote.**
- Published: "Joko Widodo, President · 30 November 2022 «melejit di tahun 2021 mencapai US$ 20,8 miliar»". The page's
  own translation marks that sentence "[CNBC's own words:]".
- Published: "Joko Widodo, President · 21 December 2022 «melejit hingga US$ 30 miliar»" and "«dari yang sebelumnya
  hanya US$ 1,1 miliar»". `claims.json` G-03 marks them "[CNBC's own words:]".
- Published: "Septian Hario Seto … «nilai ekspor nickel matte dan MHP adalah US$ 3,8 miliar»", «dan US$ 2,1 miliar» and
  «jika angka ekspor semuanya di total…». The translation marks all three "[detik's words:]".
- The Republika card is done properly: "Joko Widodo, President (as reported by Republika)".
- Fix: wherever the figure sits in the outlet's sentence, write the name line as the Republika card does: "Joko Widodo,
  President (as reported by CNBC Indonesia) · 30 November 2022"; "Septian Hario Seto, … (as reported by detik) ·
  12 August 2023".

**M4. Story, Explore, "A claim and its record": two floors are listed as exact figures.**
- Published in the picker: "Joko Widodo, 21 December 2022: US$30.0 billion for 2022" and "Bahlil Lahadalia, 14 October
  2026: US$40.0 billion for 2025".
- Evidence: the quotes are «lebih dari Rp 468 triliun atau lebih dari 30 miliar dolar AS» (an estimate for the year
  then running, in Republika's reported speech) and «menjadi lebih dari USD40 miliar pada 2025». The cards say "Not
  scored: the claim gives a floor". The picker (`ExploreDashboard.astro`, the `CLAIMS` filter) takes every entry with a
  dollar value, a year and a count, drops "lebih dari" and draws the bar at 30.0 and 40.0 beside the record.
- This is about presentation only; how the floors are scored stays with the owner.
- Fix: leave entries with a `qualifier` or without an outcome out of the picker, or label them "more than US$30
  billion for 2022 (an estimate made in December 2022)" and "more than US$40 billion for 2025" and draw no single bar.

**M5. Story, "Claims that a check covers": INDEF's figure is judged by a check that does not measure it, and one card
has no check outcome at all.**
- Published (Esther Sri Astuti, INDEF): "The study's check on jobs, which covers the change in jobs, not the wage or
  social-security figures, found that the survey shows the parks' jobs: … 129,738 … in August 2014 and 426,157 in
  August 2025."
- Published above the list: "The check's own outcome is the judgement".
- Evidence: INDEF's «jumlah lapangan kerja di daerah hilirisasi turun sekitar 0,9%» is about all jobs in
  "downstreaming areas"; `claims.md` A-14 notes "the study's areas, years and method are not given in the article".
  TR-7b counts manufacturing jobs only, in three whole provinces, 2014 against 2025. The two can both be true. The page
  makes a critic's figure look answered.
- Also: the Faisal Basri card in this list ends "so the claim is not tested". It belongs in the next list.
- Fix (INDEF): "The study's check on jobs counts manufacturing jobs in three provinces, 2014 against 2025. INDEF's
  figure is for all jobs in the areas and years of its own study, which the report does not give, so the two are not
  the same count. The check's figures: 129,738 in August 2014 and 426,157 in August 2025."
- Fix (heading): "These 9 are about jobs or about the value left after imported inputs. The check's result is shown
  beside each, with what it does and does not cover; no verdict word is added." Move the Faisal Basri card to "Claims
  this study did not test".

**M6. Story, history, "2025–2026 Tariffs and new agreements": a quotation is credited to a document that words it
differently, and the open question is left out.**
- Published: "The same agreement commits Indonesia to "remove restrictions on exports to the United States of
  industrial commodities, including critical minerals". … The White House, fact sheet of 19 February 2026".
- Evidence: `history.md` section 14. The quoted words are the agreement's text (saved copy
  `recent/ustr_us_idn_art_2026-02-19_p1_41_43-44.txt`): «Indonesia shall remove restrictions on exports to the United
  States of industrial commodities, including critical minerals.» The White House fact sheet says «for all industrial
  commodities». The same note says: "Whether this covers nickel ore, and whether any rule has changed, is open."
- Every Indonesian reader will ask the same thing here: is the ore ban lifted for America? The page quotes one
  government's summary and stops.
- Fix: "The agreement's text says Indonesia "shall remove restrictions on exports to the United States of industrial
  commodities, including critical minerals". [Agreement on Reciprocal Trade, text published by the US Trade
  Representative, 19 February 2026] No source found says whether this covers nickel ore, or that any export rule has
  changed."

**M7. Story, standfirst, short answers and "After paying for imported inputs…": the 3.3 times is presented as
something the ministry claimed and missed.**
- Published: "by the industry ministry's own smallest multiple, not in 2025"; "Yes, but not by the ministry's 3.3 times
  in every year"; "In August 2023 the industry ministry said a tonne of nickel ore worth US$30 becomes worth 3.3 times
  as much as nickel pig iron".
- Evidence: the saved detik copy (`gov/detik_6877154_kemenperin_hilirisasi.html`) reads «Febri menyampaikan misal nilai
  nikel ore mentah dihargai US$ 30/ton ketika menjadi Nikel Pig Iron (NPI) naik 3,3 kali mencapai US$ 90/ton». It is an
  example ("misal"), in the reporter's words, of the price of one product against ore, before any cost. The check is a
  different sum: the whole chain's exports less imported inputs, against ore at its 2017–2019 price. The page's own
  card says the check "nets out the inputs that these ratios do not".
- The spec's allowed wording for this outcome is "Above what the ore would have fetched, but less than 3.3 times in
  [years]". It does not say "not by the ministry's".
- The pass mark is decided and is not reopened here. The wording is the fault: Kemenperin can fairly say it never
  claimed 3.3 times after imported inputs.
- Fix (short answer): "Yes, but less than 3.3 times in 2025. After paying for imported coal, coke, sulphur, ore and
  other inputs, nickel exports were above what the same ore would have fetched raw in every year 2023–2025: 3.9 times
  in 2023, 3.7 times in 2024 and 2.3 times in 2025."
- Fix (body): "The pass mark comes from a government example. In August 2023 the industry ministry's spokesman gave
  one: if a tonne of nickel ore is priced at US$30, as nickel pig iron it is worth 3.3 times as much, as ferronickel
  6.76 times, as matte 43.9 times and as the battery material MHP about 120.94 times. Those compare prices, before any
  cost. The check took the smallest, 3.3, as its pass mark and asked a harder question: what is left after paying for
  imported inputs."
- The story cites industry.co.id, 14 August 2023; the card cites detik, 15 August 2023. I could not find a saved copy
  of the industry.co.id page in the repository. Cite the one that is saved.

**M8. Story and article, standfirst, Part three and "The answer": "In export earnings and in jobs, yes" says more than
the checks found.**
- Published: "Did hilirisasi pay off? In export earnings and in jobs, yes, on these records; by the industry ministry's
  own smallest multiple, not in 2025; and whether the profits stayed in Indonesia could not be tested."
- Evidence: the spec answers question 7 with TR-7a and TR-7b only. TR-7a was not run. TR-7b's allowed sentence is
  "BPS's labour survey shows manufacturing jobs in the three nickel provinces rising from X (2014) to Y (2025)"; the
  page's own caveat says "not every one of these jobs is in a nickel plant". TR-4b ended on its second outcome, not
  its pass. Only nickel was tested, yet the sentence says "hilirisasi". "What this does not show" then says the page
  "does not count profits sent abroad, taxes forgone, pollution or the health of people near the smelters".
- Politics: "pay off" means gains above costs. A "yes" with the costs uncounted is the sentence one campaign used
  ("hilirisasi terbukti…"). It will be quoted without its second half.
- Fix: "Did hilirisasi pay off? For nickel, the records show two gains and leave the main cost question open.
  Processed nickel earned 2.3 to 3.9 times what the same ore would have fetched raw, after imported inputs, in
  2023–2025. Manufacturing jobs in the three nickel provinces rose from 130 thousand in 2014 to 426 thousand in 2025.
  Whether the profits stayed in Indonesia could not be tested, and taxes, pollution and health are not counted here."

### SHOULD

**S1. Story, "Claims this study did not test", "No more diesel imports" and the rice statement: Indonesian with no
English.**
- The 104 entries show Indonesian only. `claims.json` holds English for 71 of them; the component does not print it.
  A reader without Indonesian cannot read Muhaimin's «hilirisasi ugal-ugalan» or Ganjar's «neokolonialisme by
  regulation», and «Beliau juga menyampaikan permintaan maaf…» has no visible "Beliau".
- Published: "The statement: «mulai tahun ini, 1 Juli 2026 kita tidak lagi mengimpor solar dari luar negeri»" and
  "«Indonesia sama sekali tidak melakukan impor beras konsumsi sepanjang tahun 2025»".
- Fix: print "In English (our translation)" under every Indonesian quote. For the two statements add: ("from this
  year, 1 July 2026, we no longer import diesel from abroad"; in Indonesia "solar" is the everyday name for diesel
  fuel) and ("Indonesia imported no rice for consumption at all during 2025").

**S2. Story, claims chapter and history: notes and codes written to ourselves.**
- Published: "LPEM FEB UI (same report as A-10)"; "Lowy Institute (same paper as A-20)"; "CSIS (same blog as A-18)".
  Fix: "(the same report as the entry above)", or drop the bracket.
- Published (IWIP card): «data-to-value="20000000000"» … «data-to-value="91000"». This is page markup, not IWIP's
  words; the translation adds "US$" and "+", which the quote shown does not have. Fix: "IWIP's home page counters
  show: «Nilai investasi yang telah direalisasi» 20,000,000,000 and «Penyerapan tenaga kerja» 91,000 (site read
  30 November 2026)."
- Published: "No figures for rattan furniture exports before and after were found for this study. this study's search
  of published sources". Fix: "This study found no published figures for rattan furniture exports before and after the
  ban."
- Published: "BPS, as compiled in this study's research". Fix: "BPS, imports by HS code and country of origin, 2025".
- Published in a quote: «sumber daya aiam» (RPJMN). Check against the saved copy; if it is the source's own slip, keep
  it, otherwise correct to "alam".

**S3. Story, "Do the jobs show up in the official survey?": the regions are a total, with no map in words.**
- Published: "in Central Sulawesi, Southeast Sulawesi and North Maluku together"; "IMIP, the Morowali industrial park,
  reports 98,266 workers …, 92% of them from Sulawesi"; "IWIP, the Weda Bay industrial park".
- What is missing:
  - which province each park is in (Morowali is in Central Sulawesi, Weda Bay in North Maluku), and that no park is
    named for Southeast Sulawesi;
  - each province's count. `TR-7b.json`: Central Sulawesi 63,587 to 137,865; Southeast Sulawesi 53,423 to 120,604;
    North Maluku 12,728 to 167,688. The text gives the total only;
  - that Central Sulawesi's whole rise (74,278) is below IMIP's own count (98,266). "The parks' own counts are of the
    same order" holds for the total and not for that province. The dormitory caveat explains it; say so there;
  - why South Sulawesi is not counted. Indonesians know nickel has been processed there for decades. The spec names
    three provinces and gives no reason (line 145); the page should say the three were fixed in the plan;
  - a second local share. "92% from Sulawesi" is the company's figure for a whole island of six provinces. Harita's
    own figure, in the page's card, is «45.5% berasal dari Maluku Utara». The story uses the high one only.
- Fix: "By province: Central Sulawesi from 63,587 to 137,865, Southeast Sulawesi from 53,423 to 120,604 and North
  Maluku from 12,728 to 167,688. The three provinces were named in the plan before the count; other provinces with
  nickel plants are not in it. IMIP, in Morowali, Central Sulawesi, reports 98,266 workers at the end of August 2026,
  92% of them from the island of Sulawesi. That is more than the survey's whole rise for Central Sulawesi; the survey
  may miss workers who live in dormitories. Harita Nickel, in North Maluku, reports 26,529 workers, 45.5% of them from
  North Maluku."

**S4. Story, history, "1979–2012 Second try: rattan into furniture" and the three-tries table: the years read as if
the ban ended in 2012.**
- Evidence: `history.md` line 280 and its table: the WTO's 2020 review still lists «Certain wood products, including
  raw and semi-processed rattan» as prohibited exports ("Still prohibited in 2020").
- The 2011 ban also has no legal basis on the page, against the spec's rule that every rule carries one. From memory,
  not from a saved copy, it is trade ministry regulation 35/M-DAG/PER/11/2011; check before printing.
- Fix: years "1979 to today"; add "The WTO Secretariat still listed raw and semi-processed rattan among Indonesia's
  prohibited exports in 2020. [WTO Secretariat, Trade Policy Review: Indonesia (2020)]"

**S5. Story, history, "1950–1966 Independence and the closed years".**
- An Indonesian reads this as dating independence to 1950. Independence was proclaimed on 17 August 1945. "Closed
  years" is also our description; no source on the page uses it.
- Fix: "1950–1966 The first years after independence".

**S6. Story, history, "2025–2026 Tariffs and new agreements": the heading promises tariffs and no sentence gives
one.**
- Evidence: `history.md` section 14 holds a saved quote: «The United States will reduce to 19 percent the reciprocal
  tariffs … on originating goods of Indonesia» (joint statement, 22 July 2025).
- Fix: add "Under the joint statement of 22 July 2025, the United States would "reduce to 19 percent the reciprocal
  tariffs" on goods from Indonesia. [The White House, joint statement of 22 July 2025]". Or rename the period "New
  agreements". Name the EU agreement as Indonesians know it: "the Indonesia–EU CEPA (IEU-CEPA)".

**S7. Story, "What could Indonesia make next?": the product names take the first word of the customs heading and
mislead.**
- Published: "Fruit, edible: dates and similar" (0804), "Fish: trout and similar" (0302), "Hair-nets: of any
  material" (6505), "Vegetable roots and tubers (manioc)" (0714), "Spices (ginger)" (0910), and "Vegetables,
  leguminous: peas and similar" twice (0708 and 0713).
- In the customs list 0804 is dates, figs, pineapples, avocados, guavas, mangoes and mangosteens; 0302 is fresh or
  chilled fish; 6505 is knitted hats and caps with hair-nets; 0714 is cassava and sweet potatoes; 0708 is fresh and
  0713 dried peas and beans. An Indonesian reader stops at "dates" and "trout": neither is Indonesian.
- Fix: "Pineapples, mangoes, mangosteens and similar fruit (the customs group that also holds dates)"; "Fresh fish";
  "Knitted hats and caps"; "Cassava and sweet potatoes"; "Ginger, turmeric and other spices"; "Peas and beans, fresh"
  and "Peas and beans, dried".

**S8. Story, throughout: names an Indonesian knows are not said, or are said three ways.**
- "Bapanas" is never explained. Fix: "Bapanas, the National Food Agency".
- "(Minister Bahlil, 3 February 2025 (Kontan))". Fix: "(Bahlil Lahadalia, energy minister, 3 February 2025, as
  reported by Kontan)".
- "the industry ministry", "Ministry of Industry (Kemenperin)" and "Kemenperin" are all used; so are "energy ministry"
  and "ESDM". Fix: add Kemenperin, BKPM, Bapanas, IMIP and IWIP to the word list and use one form in our own text.
- "the nickel chain plus all of chapter 72" on the cards, "the nickel chain with all iron and steel" in the text. Fix:
  use the second everywhere.
- "ticket 1/2/3": add once, "ticket 2 (candidate pair number 2, paslon nomor urut 2)".
- Roles are uneven. Only Ganjar carries a party ("PDI-P's presidential candidate"); Prabowo carries a coalition
  ("Koalisi Indonesia Maju") on one card and "ticket 2" on another; Eddy Soeparno carries "secretary-general of PAN".
  Fix: "presidential candidate (ticket N)" or "then not yet registered" for all three, and no party names in role
  lines. Septian Hario Seto is "Deputy for Investment and Mining Coordination" on one card, "Deputy for Investment and
  Mining" on another and has no post on the rest.
- "President Prabowo, state address, 14 August 2026" here; "Prabowo Subianto, President · 14 August 2026" in the list.

**S9. Story: sentences a second-language reader has to read twice.**
- "Indonesia sells mostly mineral fuels (coal, oil and gas) (16%), palm oil and other fats and oils (12%) and iron and
  steel (10%), and buys mostly …". The three add to 38% and 43%, so "mostly" is not right, and the double brackets
  trip the eye. Fix: "Indonesia's three largest exports are coal, oil and gas (16%), palm oil and other fats and oils
  (12%) and iron and steel (10%). Its three largest imports are oil, gas and coal (15%), machinery (15%) and
  electrical goods and electronics (13%)."
- "These are measurements; no pass mark was set for them, because the figures were visible before one could be
  written." Fix: "These are measurements, with no pass mark: the figures were already public when the plan was
  written."
- "supplied 12.3% of its imports in 2006, 2007 and 2009". Fix: say "on average in 2006, 2007 and 2009, the earliest
  years in BPS's books".
- "The record shows 777 thousand tonnes on these lines in July to September 2026, 52.1% of the same months in
  2023–2024." Fix: "BPS recorded 777 thousand tonnes of diesel imports in July to September 2026. That is 52.1% of the
  average for the same months of 2023 and 2024." Then name the two customs lines.
- "What to hold against this result." Fix: "What could make this result mislead."
- "which flatters the ore" / "which flatters processing". Fix: "which makes the ore look better" / "which makes
  processing look better".
- "set on 28 August 2019", "set on 15 August 2011", "set on 27 December 1958". Fix: "issued on" for regulations and
  "enacted on" for laws.

**S10. Story, "Food: what comes in?": 75 thousand tonnes is called consistent with "sama sekali tidak".**
- Published: "BPS recorded 75 thousand tonnes on these lines in January to December 2025 … That is within the 5% set
  beforehand for calling the record consistent with the statement."
- The outcome follows the rule. A reader who has just read "no … at all" will not follow it without the reason, which
  is in the article only: "Small special-purpose or in-transit lots exist in most years, which is why the mark is not
  zero."
- Fix: add that sentence after "consistent with the statement".

**S11. Story: what an Indonesian reader would look for and not find.** Each needs one sentence, or a line under "What
this does not show".
- **Only nickel and the 2011 palm duty are tested.** The bauxite ban of June 2023 appears only inside quotes; copper
  and tin not at all. Say: "Of the hilirisasi rules, this study tests the nickel ore ban and the 2011 palm oil duty.
  It does not test bauxite, copper or tin."
- **Households near the smelters.** Decision 9 lists the GDP study for this; the page links energy and forest only.
  Add the link after "Did the profits stay?".
- **Foreign workers.** The page says the survey leaves them out and gives no count from anyone. It was the sharpest
  jobs argument of the campaign (Anies Baswedan is quoted on it in the list). Say that no count was collected.
- **Poverty and prices in the three provinces,** and **what the state received** (royalties, export duty, the tax
  holiday). The claims list holds figures on both (Seto's Rp 17.96 trillion; CELIOS's Rp 32 trillion) marked "not
  tested". A line in "Did the profits stay?" pointing to them would help.
- **Who owns the smelters.** Faisal Basri's «Hampir semua smelter nikel milik pengusaha China» and CSIS's "75 percent
  of refining capacity" are in the list untested, and the page has BPS's "99.9% of the MHP exported went to China".
  Say plainly that trade records do not show ownership.
- **Wheat.** The food chart has soybeans, sugar, corn and rice. Wheat is wholly imported and is in every Indonesian
  kitchen. If Kementan's tables do not carry it, say so.
- **Clothing.** Part seven mentions a comparison of China's records with Indonesia's and does not say why it was
  planned. An Indonesian reader thinks at once of factory closures and unrecorded imports. Say what the comparison
  would have shown, in the spec's words ("a gap between two records").

### NOTE

**N1. Faisal Basri died on 5 September 2024** (general knowledge, not from a saved copy; check before printing). The
cards quote him at length and he cannot answer. Consider "the late Faisal Basri, economist" on his cards.

**N2. History names.**
- "trade ministry decree 292/MPP/Kep/10/2001": in 2001 the ministry was Industry and Trade, and as I recall it this
  was a joint decree with the forestry minister. The saved quote gives only the number; check the title before
  printing "trade ministry".
- "Cultivation System": add "(tanam paksa)", the name every Indonesian learned at school.
- "self-sufficient in rice in 1985": Indonesians date swasembada beras to 1984. The page correctly credits the World
  Bank study's description; leave the year as sourced.

**N3. Two dates for the same thing.** IWIP's site is "read October 2026" in Part three and "site read 30 November
2026" on its card. The ministry's multiples are "14 August 2023" (industry.co.id) in Part three and "15 August 2023"
(detik) on the card.

**N4. Small translation points.**
- «Jadikan orang daerah sebagai tuan di negerinya sendiri» is given as "Make regional people masters in their own
  land". Better: "Make local people masters in their own land".
- Harita: the English says "more than 3,100,000 t CO2e"; the quote shown has no "more than".
- Jokowi, 30 November 2022, «kita sampaikan ke Menteri banding» is given as "I told the minister: appeal". The
  subject is "kita" (we); "we have told the minister to appeal" is closer.
- The other translations I read (about 40, all on the scored and "check covers" cards) are faithful.

**N5. Article, "15. Sources and licences" and the word list.** The sources list carries notes to ourselves: "as the
spec fixes it (TR-4a)", "as fuel-food.md 3.3 lists them", "TR-2c tariff lines", "by the old case's definitions", "kept
in provisional_marks", "BPS partner -> ISO3". The word list holds "rainy-season onset", which the trade article never
uses. The checks table says "corn: Not run: the minister's statement…" where the story says the statement "was not
found in a source that could be saved".

**N6. Story, "The answer".** The block prints the hilirisasi answer twice in a row ("In export earnings and in jobs,
yes, on these records; … could not be tested. In export earnings and in jobs, yes, on these records: …"). Keep one,
in the wording of M8.

## 3. What reads well to an Indonesian

- The ore-ban sequence is right and carries its legal basis: Law 4/2009; Government Regulation 1/2014 with ESDM
  regulation 1/2014; Government Regulation 1/2017 with ESDM regulation 5/2017; ESDM regulation 11/2019; the WTO panel
  of 30 November 2022 and the appeal of 8 December 2022.
- The palm oil dates (the ban of 28 April 2022, the rule of 23 May 2022, PMK 128/PMK.011/2011, B30, B35 and B40) match
  what was reported at the time.
- Names of people are spelled correctly throughout the 123 claims.
- The IMF's 1998 programme is told from Indonesia's own letter of intent, without adjectives.
- No company is named in our own words with an allegation, as far as I read.
- The BPS WebAPI line is on both pages.
