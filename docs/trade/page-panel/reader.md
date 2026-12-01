# First-time reader: trade page panel, 1 December 2026

Read as a curious adult with no background, on a phone: the story page from top to bottom, then a skim of the article.
Every finding below was then checked against the records named in it.

## 1. Verdict

The nickel chapter (Part three) is clear, fair and worth reading, and the opening made me want to go on. But I would
not finish the page: I would stop inside Part nine, at the wall of Indonesian quotes, and so never reach "The answer"
or the hopeful fact, which sit after it. What I took away was "hilirisasi paid off: yes, in earnings and jobs". That is
more than the study found: its checks measured exports and survey jobs, left profits untested and did not count taxes,
pollution or health. Eight things must be fixed before this is public; most are in the claims chapter.

**Where I would stop, in order of risk**

1. Part nine, second or third claim card: long Indonesian quotes, the same quote printed two or three times, and 125
   folded entries with no English.
2. Part two, "Two sets of records": "107 of 115 comparisons", "67% set beforehand for calling it concentrated". It
   answers a question I did not have.
3. Part eight: typewriter ribbons, uranium ores and trout, with no sentence on what they mean.
4. Part seven: "This study cannot say", twice, then a clothing chart nobody explains.

**What I take away.** Indonesia sells fuel, palm oil and steel and buys fuel and machines; China is the biggest partner
both ways; nickel processing earned two to four times the raw ore and brought factory jobs; nobody knows where the
profits went. The first three match the records. "It paid off" does not (finding 1).

**Did I find the hopeful fact?** Not as one. The palm oil sentence under the answer tiles is unlabelled and reads as a
repeat of Part four (finding 9).

## 2. Findings

### MUST

**1. The headline answer says more than the study found.**
Story: opening, Part three lead, "The answer". Article: first paragraph.
Published: "Did hilirisasi pay off? In export earnings and in jobs, yes, on these records; by the industry ministry's
own smallest multiple, not in 2025; and whether the profits stayed in Indonesia could not be tested."
- The plan's table "Claims the page may make" (`spec/revamp-2026-10.md`, lines 220–234) allows no "yes, it paid off".
  TR-4b's outcome is the "otherwise" branch ("Above the ore's value, but not 3.3 times in every year",
  `data/checks/TR-4b.json`). TR-7b counts all manufacturing jobs in three provinces; the page itself says "not every
  one of these jobs is in a nickel plant".
- The page's own limits say it "does not count profits sent abroad, taxes forgone, pollution or the health of people
  near the smelters". "Paid off" is a net word; a reader hears a verdict on the policy, on a campaign issue.
- The middle clause ("by the industry ministry's own smallest multiple, not in 2025") cannot be understood on first
  read: no multiple has been named yet.
- In the article the paragraph starts "In export earnings and in jobs, yes" with no question before it.

Replace, in all four places: "Did hilirisasi pay off? The records answer part of it. Nickel exports grew mostly because
more nickel was shipped. After paying for imported inputs, they earned 2.3 to 3.9 times what the same ore would have
fetched raw in 2023–2025; the industry ministry's own figure is 3.3 times, and 2025 fell short of it. Manufacturing
jobs in the three nickel provinces rose from 130 thousand in 2014 to 426 thousand in 2025. Whether the profits stayed
in Indonesia could not be tested, and taxes, pollution and health are not counted here."

**2. "Mostly" is false in the first sentence.**
Story: opening, repeated in "The answer"; "The short answers" and Part two lead have the same fault without the word.
Published: "Indonesia sells mostly mineral fuels (coal, oil and gas) (16%), palm oil and other fats and oils (12%) and
iron and steel (10%), and buys mostly mineral fuels (coal, oil and gas) (15%), machinery (15%) and electrical goods and
electronics (13%)".
- The three groups add to 38% of exports and 43% of imports, so most of what Indonesia sells and buys is something
  else. The short answer ("It sells mineral fuels … palm oil … and iron and steel") reads as the whole list.
- The double brackets "(coal, oil and gas) (16%)", twice in one sentence, are hard to read on a phone.

Replace: "The three largest groups Indonesia sells are fuels such as coal, oil and gas (16% of exports in 2025), palm
oil and other fats and oils (12%) and iron and steel (10%). The three largest it buys are fuels (15% of imports),
machinery (15%) and electrical goods and electronics (13%). Together they are 38% of what it sells and 43% of what it
buys, by BPS's 2025 records."

**3. The palm oil sentence is false as written.**
Story: Part four lead. Article: part 5.
Published: "refined oil rose from 38.6% to 62.7% of Indonesia's palm oil exports, 33.1 points more than Malaysia's
share, which went from 78.0% to 69.0%."
- Indonesia's 62.7% is 6.3 points below Malaysia's 69.0%. The 33.1 is the difference between the two changes
  (`TR-3a.json`: delta_idn 24.12, delta_mys −8.98, D 33.10). The wording follows the plan's template, but a reader
  subtracts the shares and finds it wrong.
- "Yes, and beyond Malaysia" is not plain either.

Replace: "Yes, and Malaysia did not move the same way. After the 2011 duty change, refined oil rose from 38.6% to 62.7%
of Indonesia's palm oil exports, a rise of 24.1 points. Malaysia's share fell from 78.0% to 69.0%, a fall of 9.0
points. The gap between the two changes is 33.1 points."

**4. Eight entries promise a record beside them and show none.**
Story: Part nine, "Claims this study did not test".
Published, eight times: "No check in this study tests this claim; the record beside it shows what BPS or the study
holds."
- Nothing is beside them (`story.html`: the block holds only that sentence and the source link). The entries: Dian
  Patria (KPK), 23 June 2023; USGS, January 2024; Airlangga Hartarto, 18 January 2024; Arifin Tasrif, 2 August 2024;
  USGS, January 2025 and 2026; CSIS, 30 September 2025; Tri Winarno, February 2026; CREA, 16 April 2026.
- The records exist in `claims_vs_records.json`, field `beside`. Examples: CSIS said "China imported 82% of
  Indonesia's total nickel exports" in 2024, and the record is 73.5% of nickel-chain exports (66.6% with all iron and
  steel). Airlangga's release gave a surplus with China of US$2.06 billion in 2023, and BPS's tables give exports
  US$65.0 billion, imports US$63.4 billion, balance US$1.65 billion. CREA said 17% goes to batteries, and the record
  is the battery side at 23.6% of export value in 2025.

Fix: print the record lines, in the form the scored cards use, for example "BPS's record: China took 73.5% of
nickel-chain exports in 2024, and 66.6% with all iron and steel." If they stay off the page, the sentence must become
"No check in this study tests this claim."

**5. "A target for 2040" under a quote that names 2026.**
Story: Part nine, last entries of the folded list (Bahlil Lahadalia, 14 October 2026).
Published quote: «Pemerintah menargetkan nilai ekspor nikel Indonesia sedikitnya mencapai USD45 miliar pada 2026 …»
with the reason "The figure is a target for 2040, and no check in this study tests it."
- The reason belongs to another figure in the same release, "target kita mencapai 618 miliar USD" (record G-23,
  figure 4, part "master plan to 2040"). The page prints the claim's first quote with the fourth figure's reason.

Fix: show the quote that holds the figure, «target kita mencapai 618 miliar USD», with "The figure is a target for
2040, and no check in this study tests it."

**6. The claim tool turns "more than" into an exact figure.**
Story: "Explore the data", "A claim and its record".
Published options: "Joko Widodo, 21 December 2022: US$30.0 billion for 2022" and "Bahlil Lahadalia, 14 October 2026:
US$40.0 billion for 2025".
- The quotes are «lebih dari 30 miliar dolar AS» and «lebih dari USD40 miliar pada 2025». The claims chapter itself
  says "The claim gives a floor or a range, not one figure", and lists both as not scored. The tool then draws each as
  a bar of exactly 30.0 or 40.0 beside the records, which misstates what an official said (decision 8). I am not
  reopening how floors are scored, only how the tool words them.

Replace the two labels: "Joko Widodo, 21 December 2022: more than US$30 billion for 2022 (an estimate made that year)"
and "Bahlil Lahadalia, 14 October 2026: more than US$40 billion for 2025". Draw the claim as a line marked "more than",
not a bar; or leave both out of the tool.

**7. INDEF's jobs figure is "judged" by a record that does not measure the same thing.**
Story: Part nine, "Claims that a check covers" (Esther Sri Astuti, INDEF, 22 June 2026).
Published: "These 10 are about jobs … The check's own outcome is the judgement", then under «INDEF mencatat jumlah
lapangan kerja di daerah hilirisasi turun sekitar 0,9%»: "The study's check on jobs, which covers the change in jobs
… found that the survey shows the parks' jobs: … 129,738 … in August 2014 and 426,157 in August 2025."
- The study's own record says of this claim: "the study's areas, years and method are not given in the article"
  (`claims_vs_records.json`, A-14, `check_line`). INDEF's 0.9% may be all jobs, other districts or one year. The page
  drops that caveat and tells the reader the check is "the judgement", so it reads as "INDEF is wrong".

Add to this card: "INDEF's areas, years and kind of job are not given in the report of its study, so its figure and the
survey's may not count the same thing." Change the section's lead to: "For these 10 the study has a check on the same
subject. The check's result is shown beside each; it is not a verdict on the claim."

**8. A company's "quote" is web-page code, and the English adds what the code does not say.**
Story: Part nine, "Claims that a check covers" (PT IWIP, home page counters).
Published: «Nilai investasi yang telah direalisasi» «data-to-value="20000000000"» «Penyerapan tenaga kerja»
«data-to-value="91000"», with "In English (our translation): … Investment realised: US$20,000,000,000. Jobs: 91,000+."
- `data-to-value=` is the site's code, not words anyone reads on it. The "US$" and the "+" are in the English only.
  The owner's rule is no code on a page, and a quote must be what the source shows.

Replace the quote with the labels and the numbers as a visitor sees them, described in our words: "IWIP's home page
shows two counters: 'Nilai investasi yang telah direalisasi', 20,000,000,000, and 'Penyerapan tenaga kerja', 91,000
(read 30 November 2026)." Give the currency and the plus sign only if the saved copy shows them.

### SHOULD

**9. The answer and the hopeful fact come after the longest chapter, and the answer repeats itself.**
Story: "The answer".
- It follows about 12,000 pixels of claims. A reader who stops there never sees it.
- Its paragraph says the same thing twice in a row: "… could not be tested. In export earnings and in jobs, yes, on
  these records: after paying …". The second half is Part three's lead pasted after the opening.
- The hopeful fact, "Indonesia now sells most of its palm oil refined, not crude …", has no label.

Fix: move "The answer" above Part nine; keep one paragraph (finding 1's wording); head the last line "One hopeful fact
from these records:" and say what it means: "Refining is done in Indonesia, so more of each tonne's value is earned at
home."

**10. 125 folded claim entries are in Indonesian only.**
Story: Part nine, "Show the 21 figures …" and "Show the 104 entries".
- The cards above the fold carry "In English (our translation)". The folded ones carry none (0 of 21, 0 of 104 in
  `story.txt`), though 72 of the not-tested claims with Indonesian quotes have a translation on record (`english`).
  I could not read them, so I could not tell what was left untested.

Fix: print the recorded English under each folded quote, as the cards do.

**11. The counts do not add up for a reader, and the same quote is printed up to three times.**
Story: Part nine lead.
Published: "The study collected 123 claims" … "Of 18 figures" … "the 21 figures" … "These 10" … "The other 104
entries".
- 18 + 21 + 10 + 104 = 153; the record has 153 entries from 123 claims. The Coordinating Ministry's release of
  10 October 2023 appears as a scored figure, as a check-covered claim and again as not tested. The IMF, SOAS and
  Airlangga quotes are each printed twice in full and Seto's three times.
- In five check-covered cards the English is longer than the Indonesian shown (Seto, Febri twice, the Coordinating
  Ministry, IMIP of 2 September 2026), so the "translation" translates words that are not on the page.

Add: "A claim with several figures appears once for each figure, so the 123 claims make 153 entries: 39 figures for
nickel exports, 10 claims that a check covers and 104 others." Show a quote once per source and list its figures under
it; print every Indonesian passage the English translates.

**12. The KPK entry is a fragment with no subject.**
Story: Part nine, folded list (Dian Patria, KPK, 23 June 2023).
Published: «dari Januari 2020 sampai Juni 2022. Sumber website Bea Cukai China,"»
- "From January 2020 to June 2022. Source: China Customs' website" says nothing by itself. The record holds the
  sentence that carries the figure: «Selisih nilai ekspor itu mencapai Rp 14,5 triliun».

Fix: print both saved quotes and the English, and keep the plan's wording, a gap between two records.

**13. "12.3% of its imports in 2006, 2007 and 2009".**
Story: Part two, "With whom"; article, TR-M1.
- It reads as the same share in three odd years. It is their average (`TR-M1.json`: 10.9%, 11.5%, 14.5%; mean
  12.27%).

Replace: "and supplied 12.3% of its imports on average in 2006, 2007 and 2009, the earliest years BPS's books give,
and 32.0% in 2023–2025."

**14. "A small shift, not clear" does not say which way.**
Story: Part two, "Raw, processed or finished?"; the answer tile.
- The share fell 7.4 points (`TR-1a.json`, delta −7.40), and in tonnes from 31.4% to 20.9%. A reader of a hilirisasi
  page expects a rise and cannot tell from the bold words that it went down.

Replace the bold lead: "A small shift toward raw goods, short of the mark for calling it a move." Tile: "A small shift
toward raw goods, not clear."

**15. "Two sets of records" stops the story.**
Story: Part two.
- Two paragraphs on BACI against BPS ("107 of 115 comparisons", "58.1%", "67% set beforehand") serve the method, not
  the reader. The article already has both checks in full.

Replace both paragraphs with: "The shares by stage come from CEPII's records, which put Indonesia's exports about 17%
above BPS's. This page takes every dollar amount from BPS and uses CEPII's for shares only; the technical article shows
how closely the two agree."

**16. The 2025 sum cannot be followed, and the jump in ore is not explained.**
Story: Part three, "After paying for imported inputs".
Published: "In 2025 that is US$34.6 billion of exports less US$7.5 billion of inputs, against 313.7 million tonnes of
ore: a ratio of 2.26."
- From those three numbers I get US$86 a tonne, not 2.26. The ore price is missing; the article has it (32.94 constant
  2010 dollars; with the 2025 index of 116.1 that is about US$38 in 2025 dollars, `TR-4b.json`).
- Ore processed went from 176.1 to 313.7 million tonnes in one year while exports rose 12%. The whole "not in 2025"
  result rests on that jump, and the page does not say what the energy ministry counts or why it rose 78%.
- "3.3 times the 2014 number" for jobs, a few paragraphs on, is easy to confuse with the 3.3 pass mark.

Replace: "In 2025 that is US$34.6 billion of exports less US$7.5 billion of inputs: US$27.1 billion. The 313.7 million
tonnes of ore processed that year would have fetched about US$38 a tonne raw, US$12.0 billion. 27.1 divided by 12.0 is
2.26." Add one sourced sentence on why the ministry's ore count rose so much in 2025, or say that the report gives no
reason.

**17. "It … had 7" quarters.**
Story: Part three, "Did the profits stay?".
- The page says BPS's monthly records start in January 2023 and run to September 2026, which a reader counts as 15
  quarters. The 7 comes from also needing the quarter a year earlier and the central bank's table (article, TR-7a).

Replace: "The check needed 40 quarters in which both the central bank's payments and BPS's monthly exports are on
record. BPS's monthly records by product start in January 2023, so fewer than 16 quarters exist. The check was not
run."

**18. Parts seven and eight give lists without meaning.**
Story: "Are the factories selling more?" and "What could Indonesia make next?".
- Part seven: two checks "not run", then "Clothing sold: US$8.2 billion a year, then US$8.7 billion" with no sentence.
  "No written permission to republish them was given" reads as a note about our paperwork.
- Part eight: "Tar …; Motorcycles …; and Ribbons (for typewriters and the like)", then twelve "nearest" products, and
  fifty in the fold that include uranium ores, dates and trout. No value, no jobs, no reason given. Names are cut
  short ("Fish: trout and similar", "Hair-nets: of any material").

Fix: Part seven in three sentences: "This study cannot say. Clothing exports averaged US$8.2 billion a year in
2017–2019 and US$8.7 billion in 2022–2024, in dollars of each year. The two checks planned here were not run; the
technical article says why." Part eight: keep the three new products with each one's 2024 export value, move the list
of 50 to the article, and say first: "The method ranks products by likeness to what Indonesia already sells. It does
not say any of them would pay."

**19. The big numbers do not say what they mean for people.**
Story: number strip, "Why it matters to you", Part five.
- "US$282.5 billion", "−19.9 US$ billion" and "US$34.6 billion" stand alone. The owner's rule asks what a number means
  for people.

Add shown arithmetic, for example: "US$282.5 billion is about US$1,000 for each person in Indonesia" (use BPS's 2025
population and show the division), and for fuel: "Indonesia paid US$19.9 billion more for oil and gas than it earned
from them in 2025, 8% of everything it bought abroad" (19.9 ÷ 241.9).

**20. Some history links do not lead to the sentence.**
Story: Part one.
- "In 1998 imports fell 31.2% and exports 10.5%" and "The 2022 surplus … is the largest in the World Bank's series"
  both link to `api.worldbank.org/…/TX.VAL.FUEL.ZS.UN`, the fuel share of exports, as raw data (`page-facts.json`, key
  `wdi`).
- "China has been the largest buyer of Indonesia's exports since 2016" links to BPS table `MTAwNCMx`, which the
  article names as oil and gas by value.
- "this study's search of published sources" is printed as a source, and "Bought not found in a source for these
  years" is a note to ourselves.

Fix: link each sentence to the series that holds it (the World Bank's pages for goods exports and imports; BPS's
exports by destination, `MTAxMCMx`); drop the source line under the rattan sentence; leave "Bought" out where nothing
was found.

**21. Notes to ourselves on the pages.**
- Story, Part nine: "(same report as A-10)", "(same paper as A-20)", "(same blog as A-18)". Use the titles.
- Article: "No data collection is scheduled." (TR-3b); "to fit the computer's memory" (part 11); "the complexity
  definitions of this study's first version" (TR-8a). Cut the first two; write "this study's fixed definitions of
  product complexity".

**22. The "no imports" paragraphs.**
Story: Parts five and six.
- "52.1% of the same months in 2023–2024" and "2.2% of the same months": of their average (`TR-2c.json`, base
  1,491,961 t and 3,344,072 t). Say "of the average for the same months in 2023 and 2024".
- The diesel quote has no English, and «solar» looks like solar power. Add: "In English (our translation): 'from this
  year, 1 July 2026, we no longer import diesel from abroad.'"
- "Still to come" lists five blend steps and two decree numbers in one sentence. Keep B40 and B50 with their decrees;
  move the earlier steps to the word list.

### NOTE

**23.** Story, Part nine, first card (Joko Widodo, 30 November 2022): the English marks the figure's sentence as
"[CNBC's own words:]", but the header does not say "as reported by CNBC Indonesia", as the next card does for
Republika. Make the two alike.

**24.** Story, Part three: "came from shipping more nickel" is measured by nickel mined, as the page says two
paragraphs later. "Came from more nickel" would match what was counted.

**25.** Story, Part eight, the 3-D picture: "point at a dot for its name" cannot be done on a phone; say "tap a dot".
In Part five, the diesel chart's caption ("The whole bar is half the rise in biodiesel use, the fall the check asked
for") took three readings; try "Outline: the fall the check asked for. Blue: the fall that happened."

## 3. Not verified

- I did not open any saved source copy; quotes were compared with `claims_vs_records.json` and `claims.md` only.
- I did not recompute BPS totals; figures were compared with the check records as stored.
- Charts were read from their titles, captions and tables, not seen.
