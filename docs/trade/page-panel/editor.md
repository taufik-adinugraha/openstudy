# News editor's report: trade page panel, 1 December 2026

Pages read: `docs/trade/page-panel/pages/story.txt` and `article.txt` (with the `.html` for structure), as staging
served them on 1 December 2026.

## 1. Verdict

The page answers its question at the top and its short answers follow from the checks, but it is not ready to publish.
The claims chapter, as presented, is unfair to the government side: three official figures shown without the "matches"
tick equal single BPS chapter totals that the study's own files hold, and one figure is attributed to the President
though the research note says it is the news outlet's text. The headline finding "not in 2025" rests on one ESDM
figure that rose 78% in a year, with no caveat. At about 48,000 pixels an ordinary reader will not finish it; folding
the claims cards and the history periods would remove about a third without losing anything the rules require.

Counts: 8 MUST, 12 SHOULD, 4 NOTE.

## 2. Findings

### MUST

**M1. Three government figures shown as not matching equal BPS chapter totals held in the study.**
- Page and section: story, "The claims, beside the records" (cards), and its opening sentence.
- As published:
  - Joko Widodo, 21 December 2022, US$20.9 billion for 2021 (and the 30 November 2022 card, US$20.8 billion): "BPS's
    2021 exports were US$18.7 bn for the nickel chain and US$22.2 bn for the nickel chain plus all of chapter 72,
    neither within 5% of the figure."
  - Bahlil Lahadalia, 12 February 2026, US$3.3 billion for 2017: "BPS's 2017 exports were US$3.01 bn for the nickel
    chain and US$3.98 bn for the nickel chain plus all of chapter 72, neither within 5% of the figure."
  - Airlangga Hartarto, 7 May 2026, US$9.7 billion for 2025: "BPS's 2025 exports were US$34.6 bn for the nickel chain
    and US$38.3 bn for the nickel chain plus all of chapter 72, neither within 5% of the figure."
- What is wrong: each figure equals one BPS chapter in the study's own records.
  `cases/trade-complexity/data/revamp/claims/claims_vs_records.json`, `about.consistency`:
  - chapter 72 (iron and steel), 2021: 20,925,554,861 (the claim: "20,9 miliar dolar AS pada 2021");
  - chapter 72, 2017: 3,336,106,709 (the claim: "USD3,3 miliar");
  - chapter 75 (nickel and articles), 2025: 9,732,144,542 (the claim: "USD9,73 miliar di 2025").
  The research already says the official count is iron and steel: `docs/trade/research/metals.md` 3.2 ("The Rp510
  trillion figure for 2022 includes all of HS 72, as the deputy minister's own breakdown shows ... The page should say
  which codes each counts"). Faisal Basri's US$27.8 billion gets the tick because he named chapter 72; the President's
  figure from the same chapter and source does not. A ministry can fairly call that unequal treatment. The rule
  (Amendment 3) is not reopened here: it allows showing a record beside a claim with no verdict word.
- Replacement (adds a record, no verdict word; the owner decides whether the rule itself needs an amendment):
  - 2021 cards, add: "BPS's 2021 exports of all iron and steel (chapter 72) were US$20.93 billion."
  - 2017 card, add: "BPS's 2017 exports of all iron and steel (chapter 72) were US$3.34 billion."
  - 2025 card, add: "BPS's 2025 exports of nickel and nickel articles (chapter 75) were US$9.73 billion."
  - Opening sentence, add after "no verdict word": "Three of those 7 equal one BPS product group that the rule does
    not count for a claim that names no products: all iron and steel in 2021 and in 2017, and chapter 75 in 2025."
- Not verified: the SOAS figure for 2020 (US$5.8 billion) is within 4.5% of ferronickel plus chapter 75 (US$5.55
  billion, my sum from `inputs/bps_books/x_hs.csv`); I did not find a match for its 2023 figure or for the US$14.53
  billion of 2022.

**M2. A figure is attributed to the President that the research note says is the outlet's own text.**
- Page and section: story, "The claims, beside the records", first card.
- As published: "Joko Widodo, President · 30 November 2022 «melejit di tahun 2021 mencapai US$ 20,8 miliar» The
  figure: US$20.8 billion for 2021."
- What is wrong: `docs/trade/research/claims.md`, G-02: "the figures are CNBC's text, given as background to the
  speech" and "CNBC Indonesia's own report. The codes behind US$20.8 bn are not stated". The card's own translation
  marks it "[CNBC's own words:]", but only inside the folded quote. Decision 8 requires officials quoted exactly. The
  same card is repeated in the not-scored list («Dari tahun 2017 - 2018 ...») and in the Explore tool ("Joko Widodo,
  30 November 2022: US$20.8 billion for 2021").
- Replacement: head both entries "CNBC Indonesia, reporting President Joko Widodo's speech · 30 November 2022" and
  write "The figure, in CNBC Indonesia's words: US$20.8 billion for 2021." The same test applies to the three Seto
  cards, whose figures the translation marks "[detik's words:]": head them "Septian Hario Seto, Coordinating Ministry
  for Maritime Affairs and Investment (written statement, as reported by detikFinance)".

**M3. The finding "not in 2025" rests on one ESDM figure that rose 78% in a year, and the page gives no caveat.**
- Page and section: story, standfirst, "The short answers", "After paying for imported inputs ...", "The answer";
  article, standfirst and TR-4b.
- As published: "by the industry ministry's own smallest multiple, not in 2025"; "The ore processed at home, by the
  energy ministry's reports, went from 175.6 million tonnes in 2023 to 313.7 million in 2025, while exports rose from
  US$30.8 billion to US$34.6 billion."
- What is wrong: `data/checks/TR-4b.json`, `value.O_mt`: 176.08 (2024), 313.67 (2025), a rise of 78%. The same page's
  nickel-mined figures rose 13% (USGS, 2,310,000 to 2,600,000 tonnes, spec TR-4a) and nickel-chain exports rose 12%
  (`X_usd`). Had the ore count risen with the nickel mined (198 million tonnes), the 2025 ratio would be about 3.6,
  above the 3.3 mark: the outcome word turns on this one input. ESDM's 2025 report prints the 313.67 million tonnes
  against a target of 52,139,014 tonnes ("persentase capaian mencapai 601%", `data/revamp/raw/small/lakin/lakin_2025.pdf`),
  and the input's manifest says "the lead should confirm every year is on the same basis before the run"
  (`data/revamp/inputs/lakin/manifest.json`). I could not confirm that 2025 is on the same basis as 2023 and 2024.
  The energy or industry ministry could fairly call the 2025 result unsupported as stated.
- Replacement, added to "What to hold against this result" and repeated in one clause wherever 2.3 is given:
  "The 2025 ratio rests on one figure. ESDM's report puts the ore processed at home at 313.7 million tonnes in 2025,
  78% more than in 2024, while the nickel mined rose 13% by the US Geological Survey's estimate and nickel-chain
  exports rose 12%. Had the ore count risen in step with the nickel mined, the 2025 ratio would be about 3.6."
  Standfirst: "In 2025 the ratio fell to 2.3, below the 3.3 this study took from the industry ministry's figures, on
  an ore count 78% higher than the year before."

**M4. The Explore tool shows two "more than" claims as exact figures.**
- Page and section: story, "Explore the data", "A claim and its record".
- As published: "Joko Widodo, 21 December 2022: US$30.0 billion for 2022"; "Bahlil Lahadalia, 14 October 2026: US$40.0
  billion for 2025".
- What is wrong: the quotes are «lebih dari 30 miliar dolar AS» and «lebih dari USD40 miliar pada 2025». The claims
  chapter lists both as "Not scored: The claim gives a floor or a range, not one figure". The tool draws them as a
  bar of 30.0 and 40.0 beside the records (US$34.57 and US$38.31 billion for 2025), which reads as a miss the chapter
  says was not judged, and misstates the quote.
- Replacement: leave both out of the tool until the owner decides them, or label them "more than US$30 billion for
  2022 (a floor, not scored)" and "more than US$40 billion for 2025 (a floor, not scored)" with no bar for the claim.

**M5. A critic's figure and four companies' headcounts are "judged" by a check that measures something else.**
- Page and section: story, "Claims that a check covers".
- As published: "These 10 are about jobs or about the value left after imported inputs ... The check's own outcome is
  the judgement"; on the INDEF card: "The study's check on jobs, which covers the change in jobs, not the wage or
  social-security figures, found that the survey shows the parks' jobs: the labour survey counted 129,738
  manufacturing workers in the three nickel provinces in August 2014 and 426,157 in August 2025."
- What is wrong: INDEF's figure is «jumlah lapangan kerja di daerah hilirisasi turun sekitar 0,9%», all jobs in
  areas and years the article does not give (`claims.md`, A-14: "the study's areas, years and method are not given").
  The check counts manufacturing jobs only, in three provinces, 2014 against 2025. Setting one against the other as
  "the judgement" is not a like-for-like test, and INDEF could fairly say so. The same sentence, "the survey shows
  the parks' jobs", stands as the judgement on IMIP's 97,427 and 98,266, IWIP's 91,000 and Harita's 26,529, though the
  page says elsewhere "The survey does not say which factory a person works in". The spec's allowed sentence is
  "BPS's labour survey shows manufacturing jobs in the three nickel provinces rising from X (2014) to Y (2025)".
- Replacement:
  - Section opening: "These 10 are about jobs or about the value left after imported inputs. The study has a check
    on each subject. The check's result is set beside the claim; it does not test the claim's own figure."
  - Jobs cards: "The study's check on jobs: BPS's labour survey shows manufacturing jobs in the three nickel provinces
    rising from 129,738 (August 2014) to 426,157 (August 2025). The survey does not count one park or one company."
  - INDEF card, add: "INDEF's figure is for all jobs, in areas and years the report does not give, so the two
    numbers do not measure the same thing."

**M6. "Mostly" in the first sentence describes 38% and 43%.**
- Page and section: story, standfirst and "The answer".
- As published: "Indonesia sells mostly mineral fuels (coal, oil and gas) (16%), palm oil and other fats and oils
  (12%) and iron and steel (10%), and buys mostly mineral fuels (coal, oil and gas) (15%), machinery (15%) and
  electrical goods and electronics (13%), by BPS's 2025 records."
- What is wrong: by the sentence's own figures the three groups are 38% of exports and 43% of imports. Most of what
  Indonesia sells and buys is something else. The doubled brackets also make the sentence hard to read.
- Replacement: "Indonesia's three largest exports in 2025 were mineral fuels, which are coal, oil and gas (16%), palm
  oil and other fats and oils (12%) and iron and steel (10%). Its three largest imports were mineral fuels (15%),
  machinery (15%) and electrical goods and electronics (13%). These are BPS's records."

**M7. "Did hilirisasi pay off? ... in jobs, yes" claims more than the jobs check found.**
- Page and section: story, standfirst, "Did hilirisasi pay off in nickel?", "The answer"; article, standfirst.
- As published: "Did hilirisasi pay off? In export earnings and in jobs, yes, on these records".
- What is wrong: TR-7b counts manufacturing jobs in three provinces in two years. It does not attribute the rise to
  hilirisasi, and the page says "not every one of these jobs is in a nickel plant". "What this does not show" says
  "This page does not say whether hilirisasi is good policy", yet "pay off ... yes" reads as that verdict while
  taxes forgone, domestic coal and profits are uncounted. Critics quoted on the page could fairly call the "yes"
  unsupported. The article's standfirst also drops the question, so "In export earnings and in jobs, yes" follows a
  sentence about 22 checks.
- Replacement (story and article): "Did hilirisasi pay off? On the two things these records can test, the answer is
  yes. Processed nickel earned more than the ore would have: 2.3 to 3.9 times as much in 2023–2025, after paying for
  imported inputs. BPS's labour survey counts 426 thousand manufacturing workers in the three nickel provinces in
  2025, against 130 thousand in 2014. Whether the profits stayed in Indonesia could not be tested, and the records do
  not count taxes forgone or pollution."

**M8. Three history sentences link to a source that does not hold them.**
- Page and section: story, "How did Indonesia's trade get here?", periods 1997–1998, 2000–2016 and 2021–2025.
- As published:
  - "China has been the largest buyer of Indonesia's exports since 2016." Link: `bps.go.id/id/statistics-table/1/MTAwNCMx/`.
  - "In 1998 imports fell 31.2% and exports 10.5%, by the World Bank's series." Link:
    `api.worldbank.org/v2/country/IDN/indicator/TX.VAL.FUEL.ZS.UN`.
  - "The 2022 surplus in goods, US$54.3 billion in BPS's revised figures, is the largest in the World Bank's series,
    which starts in 1960." Same link.
- What is wrong: `MTAwNCMx` is BPS's oil-and-gas table (table 1004); the spec gives exports by destination as
  `MTAxMCMx`. The World Bank link is the raw data feed for fuel as a share of exports, which holds neither the 1998
  changes nor a trade balance. The China sentence is true on the page's data (`flows.json`: China 16,791, United
  States 16,141, Japan 16,099 in 2016), counting single countries; ASEAN as a group was larger (33,778). The third
  sentence compares a BPS figure with a World Bank series; I could not verify it.
- Replacement: link the China sentence to `https://www.bps.go.id/id/statistics-table/1/MTAxMCMx/` and write "China
  has been the largest single-country buyer of Indonesia's exports since 2016." Link the two World Bank sentences to
  the indicator pages that hold them (merchandise exports and imports in current US$), and write the third as "The
  2022 surplus in goods was US$54.3 billion in BPS's revised figures. The World Bank's series, which starts in 1960,
  shows none larger."

### SHOULD

**S1. Length: fold the claims cards (about 10,000 of the chapter's 12,000 pixels).**
- Page and section: story, "The claims, beside the records".
- What is wrong: 18 cards and 10 check-covered cards stand open, each with a quote, a figure, two records and a
  sentence that repeats the records. Seto's full quote appears three times, the IMF's, SOAS's and Airlangga's twice.
- What to do: keep the opening paragraph and the chart. Replace the 18 open cards with one table of 18 rows: who and
  date; the figure and its year; BPS's count or counts; "matches the records" or blank. A row opens its card. Fold the
  10 check-covered cards behind "Show the 10 claims a check covers", as the 21 and the 104 already are. Nothing is
  removed: every quote, record and reason stays one click away, and the rule sentence stays in view.

**S2. Length: fold the history periods (about 4,000 of 6,700 pixels).**
- Page and section: story, "How did Indonesia's trade get here?".
- What to do: show each of the 11 turning-point periods as one line (years, title, sold, bought) that opens for its
  sentences; keep the three tries open, as now. Cut the table "Three tries at processing at home, side by side": it
  repeats sentences printed just above, word for word. Move the imports chart ("What came in was mostly manufactured
  goods") to "Explore the data". The owner's history chapter and every sourced sentence remain.

**S3. Length: move method passages to the article.**
- Page and section: story, "Two sets of records"; "Are the factories selling more?"; "Food: what comes in?".
- What to do: "Two sets of records" (two paragraphs on BACI against BPS) is already in "What this does not show" in
  one line and in the article in full; cut it from Part two. In Parts six and seven, keep the measurement and one
  sentence for each check not run; the reasons are in "How sure we are". In Part eight, name five examples from the
  list, not twelve; all 50 are in the fold.

**S4. "The answer" prints the same sentences twice.**
- Page and section: story, "The answer".
- As published: "... Did hilirisasi pay off? In export earnings and in jobs, yes, on these records; by the industry
  ministry's own smallest multiple, not in 2025; and whether the profits stayed in Indonesia could not be tested. In
  export earnings and in jobs, yes, on these records: after paying for imported inputs ..."
- Replacement: print the standfirst once (as reworded in M6 and M7), then the tiles, then the hopeful fact.

**S5. The hopeful fact is not marked and is easy to miss.**
- Page and section: story, "The answer", last paragraph.
- As published: "Indonesia now sells most of its palm oil refined, not crude: refined oil was 38.6% of palm oil
  exports by weight in 2008–2010 and 84.1% in 2022–2024, by CEPII's records, and 86.2% in 2023 by BPS's own split."
- What is wrong: it has no label or highlight, comes after ten tiles, and is not in the opening. The owner's rule asks
  that a skimming reader find it. The figures check (`palm.json`, yearly shares 84.9, 83.8, 83.4).
- Replacement: give it the highlighted style and a lead-in: "One thing that worked: Indonesia now sells most of its
  palm oil refined, not crude. Refined oil was 38.6% of palm oil exports by weight in 2008–2010 and 84.1% in
  2022–2024." Add a tile or one line in "The short answers".

**S6. The clause about the ministry's multiple cannot be understood on first reading.**
- Page and section: story, standfirst, "The answer".
- As published: "by the industry ministry's own smallest multiple, not in 2025".
- What is wrong: a reader has not yet met the multiple, and "the ministry's own" suggests the ministry's statement
  was tested. The ministry's 3.3 is the price of pig iron against ore; the study chose it as a pass mark for a
  different sum.
- Replacement: see M3 ("below the 3.3 this study took from the industry ministry's figures"). In Part three write
  "The pass mark is borrowed from the government" in place of "The yardstick is the government's own."

**S7. The short answer never says Indonesia sells coal and buys oil.**
- Page and section: story, "The short answers" and Part two.
- As published: "It sells mineral fuels (coal, oil and gas), palm oil and other fats and oils and iron and steel; it
  buys mineral fuels (coal, oil and gas), machinery and electrical goods and electronics."
- What is wrong: the reader sees the same group on both sides and no reason. The page's own figures explain it: oil
  and gas were US$12.8 billion of the fuel sold and US$32.7 billion of the fuel bought in 2025.
- Replacement: "Its largest export group is mineral fuels, mostly coal: oil and gas were US$12.8 billion of it in
  2025. Its largest import group is also mineral fuels, mostly oil: US$32.7 billion of oil and gas." The coal share
  should be imported from BPS's chapter 27 record; I did not compute it.

**S8. Notes written to ourselves on both pages.**
- Story: "BPS, as compiled in this study's research" (Part three); "No figures for rattan furniture exports before
  and after were found for this study. this study's search of published sources"; "Bought not found in a source for
  these years"; "These are measurements; no pass mark was set for them, because the figures were visible before one
  could be written"; the IWIP quote «data-to-value="20000000000"» and «data-to-value="91000"», which is page code.
- Article, "Sources and licences": "as the spec fixes it (TR-4a)"; "one per year as fuel-food.md 3.3 lists them";
  "TR-2c tariff lines"; "by the old case's definitions"; "the spec reads it in million tonnes"; "stored here as
  positive ... (kept in provisional_marks)"; "BPS partner -> ISO3"; "(WebAPI dataexim, jenishs 2, periode 1)".
- Replacement: cite the Philippines sentence as "BPS, imports by HS code and country of origin, 2025". Cut the rattan
  sentence or write "The sources read for this chapter give no figures for rattan furniture exports." Leave "Bought"
  out where there is none. Quote IWIP as "Penyerapan tenaga kerja: 91.000" as the site shows it, and check the
  currency of the investment counter before printing "US$". In the article, rewrite each source line as a reader's
  sentence, for example "US Geological Survey, Mineral Commodity Summaries: nickel content of Indonesia's mine
  output. Public domain."

**S9. The China sentence in Part two uses unexplained years.**
- Page and section: story, "With whom: the shift to China".
- As published: "China bought 5.1% of Indonesia's exports in 2002 and 24.1% in 2023–2025, and supplied 12.3% of its
  imports in 2006, 2007 and 2009 and 32.0% in 2023–2025."
- Replacement: "China bought 5.1% of what Indonesia sold in 2002 and 24.1% in 2023–2025. It supplied 12.3% of what
  Indonesia bought in the three earliest years BPS's books give (2006, 2007 and 2009) and 32.0% in 2023–2025."

**S10. "Chapter 72" on the cards, where the text above says iron and steel.**
- Page and section: story, claims cards.
- As published: "the nickel chain plus all of chapter 72, 2021".
- Replacement: "the nickel chain with all iron and steel, 2021", as the chart's legend already says.

**S11. A heading in quotation marks that is not the speaker's words.**
- Page and section: story, Part five and Part six.
- As published: "No more diesel imports" and "No consumption rice imported in 2025."
- What is wrong: both are the page's English summaries, set in quotation marks above the Indonesian quote.
- Replacement: "The statement on diesel imports" and "The statement on consumption rice", without quotation marks.

**S12. Part six does not answer its heading, and Part eight's three products have no size.**
- As published: "Food: what comes in?" then "Rice imports rose to 4.52 million tonnes in 2024 and fell back to 0.45
  million tonnes in 2025." Part eight: "Tar (distilled from coal); Motorcycles (including mopeds) and cycles (fitted
  with an auxiliary motor); and Ribbons (for typewriters and the like)."
- Replacement, Part six: "Mostly soybeans and sugar; rice only in bad years. Imports were [X]% of the soybean supply
  and [Y]% of the sugar supply in 2022, by the agriculture ministry's figures. Rice imports rose to 4.52 million
  tonnes in 2024 and fell to 0.45 million in 2025." X and Y from the Kementan table the chart already draws. Part
  eight: give each product's share of exports in 2022–2024 from BACI, so a reader can see how small they are.

### NOTE

**N1.** Story, "More nickel, or higher prices?": "78% of the export rise ... came from shipping more nickel" and "the
world nickel price accounts for 21%". A reader adds these to 99% and asks what processing added. One sentence should
say what the remaining 1% is, or that the two parts are not meant to be added.

**N2.** The top line says "data 1995 to September 2026", but the page's charts start in 1962 (World Bank) and 2002
(BPS). The owner's rule asks for the overall range in the top line and each window where it is used.

**N3.** IWIP's site is "read October 2026" in Part three and "site read 30 November 2026" on its claim card. The
biodiesel savings figure ("Minister Bahlil, 3 February 2025 (Kontan)") and the blend dates ("Energy ministry (ESDM)
decrees and releases, and the US Department of Agriculture's attaché reports") have no link.

**N4.** Article: the word list holds "rainy-season onset", "least squares" and "median", which the article does not
need (the first is not used at all). Article part 12 says a rupiah figure "is converted at Bank Indonesia's average
rate ... and the rate is shown"; the claims README says no rate is saved and none was needed, so the sentence
describes something the page never does.

## 3. What I checked and what I did not

- Checked against records: the three chapter totals in M1; the attribution in M2; the ore, export and nickel-mined
  figures in M3 and the 2025 report's text; the 11-of-18 count (it holds); China's rank in 2016; the palm shares; the
  count of history statements (49 in 14 periods, as the article says).
- Not checked: the saved copies of quotes word for word, Antara, and legal bases (the fairness desk's job); the
  charts' code; most numbers outside the nickel and claims chapters (the statistician's job).
