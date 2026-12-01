# Fairness and quotes desk: trade page panel, 1 December 2026

Pages read: `pages/story.txt` (every claim card, the folded lists, the claim tool, the history and the statements beside
records) and `pages/article.txt`. Records used: `claims_vs_records.json` and its README, `claims.md`, the saved copies
under `data/research-2026-11-30/claims/`, `Claims.astro`, `ExploreDashboard.astro`, `revamp_export.py`, the spec.

## 1. Verdict

The quotes are sound as text: all 312 quoted pieces are in their saved copies word for word, and no company is named
with an allegation. The page is not yet fair enough to publish. Its rule is applied alike to every side, but the result
is not alike: six of the seven figures shown as "neither within 5%" equal a BPS total in the study's own records, five
of the seven are the government's, and a critic and the IMF get the tick for the same series because they named a code.
One figure is printed as the President's words when it is the reporter's, the claim tool turns two "more than" figures
into point figures, one statement rests on Antara copy, and the folded lists promise records and translations they do
not show. All of these can be fixed without reopening the rule.

**Counts: 9 MUST, 11 SHOULD, 6 NOTE.**

## 2. What was checked

- **Quotes, all of them:** every piece between « » in `claims_vs_records.json` (312 pieces, 123 claims) was searched in
  its saved copy after stripping tags and normalising spaces and quote marks. 312 found, 0 missing. The 39 fragments the
  cards print as headings are also in the saved copies.
- **Quotes, by hand, with date, role and who is speaking (30 claims):** G-02, G-03, G-04, G-05, G-08, G-09, G-11, G-14,
  G-16, G-18, G-19, G-21, G-22, G-23, G-33, G-39, G-43, K-04, K-05, K-06, K-09, K-11, A-01, A-02, A-14, A-20, A-22, P-01,
  P-05, P-06. Dates and roles agree with the copies except where a finding below says so.
- **Antara:** every saved copy under `claims/` and `history/` was searched for an Antara text credit. None carries one
  (only photo credits). Two live pages were opened to check a byline. antaranews.com was not opened.
- **Decision 7:** every company name on both pages was listed. Outside the claims chapter only the VOC, IMIP and IWIP
  appear, each from its own or an official source.
- **Not verified:** the Kontan report behind "Minister Bahlil, 3 February 2025" and the industry.co.id copy are archived
  off the laptop; the industry.co.id page was read live (own byline, 14 August 2023, no agency credit).

## 3. Findings

### MUST

**M1. Six of the seven figures shown as "neither within 5%" equal a BPS total the study holds. The page does not show
it, and the tick falls unevenly by side.**
- Page and section: Story, "The claims, beside the records", the scored cards; the claim tool; the chapter's lead.
- As published (Joko Widodo, 21 December 2022, US$20.9 billion for 2021): "BPS's 2021 exports were US$18.7 bn for the
  nickel chain and US$22.2 bn for the nickel chain plus all of chapter 72, neither within 5% of the figure."
- Evidence, from the study's own readers (`tr_claims.bps_exports`; the first three are also in the claims README's
  consistency list):

  | Claim | Figure | BPS total it equals | Value | Gap |
  |---|---|---|---|---|
  | G-04 Jokowi, as reported by Republika | US$20.9 bn, 2021 | all of chapter 72 | US$20.926 bn | 0.1% |
  | G-02 CNBC's text | US$20.8 bn, 2021 | all of chapter 72 | US$20.926 bn | 0.6% |
  | G-21 Bahlil | US$3.3 bn, 2017 | all of chapter 72 | US$3.336 bn | 1.1% |
  | G-19 Airlangga | US$9.73 bn, 2025 | all of chapter 75 (nickel) | US$9.732 bn | 0.0% |
  | A-22 SOAS | US$5.8 bn, 2020 | ferronickel (7202.60) plus chapter 75 | US$5.547 bn | 4.6% |
  | A-22 SOAS | US$22 bn, 2023 | ferronickel (7202.60) plus chapter 75 | US$22.106 bn | 0.5% |

  Only G-16 (US$14.53 bn, 2022) has no such total (ferronickel alone is US$13.62 bn).
- What is wrong: Faisal Basri's US$27.8 bn for 2022 gets "matches the records" against chapter 72 because he named the
  code. The President's figure for 2021 is the same BPS series one year earlier and gets no tick. The IMF's set is
  ore, ferronickel, matte and oxide and gets two ticks; SOAS's figures match the same set less ore and get none. Of the
  11 government figures scored, 5 are left without a tick; 4 of those 5 equal a BPS chapter total to about 1%. A ministry
  could fairly call this unfair, and a reader takes "neither within 5%" as "off the records".
- Fix, inside the rule (no verdict word is added, the two counts stay): show the matching BPS total as a third record
  line and say why it is there. For G-04:
  > US$20.93 billion all of chapter 72 (iron and steel), 2021
  >
  > The claim does not say which products it counts. Neither of this study's two counts is within 5% of the figure.
  > BPS's 2021 exports of all iron and steel (chapter 72) were US$20.9 billion.

  Same pattern for G-02, G-21 (chapter 72, 2017: US$3.34 billion), G-19 (chapter 75, nickel and nickel products, 2025:
  US$9.73 billion) and A-22 (ferronickel plus chapter 75: US$5.55 billion in 2020, US$22.11 billion in 2023).
  Replace the lead's second sentence with:
  > The other 7 do not say which products they count. They are shown with the record's figures beside them and no
  > verdict word; for 6 of them a narrower BPS total is within 5% and is shown too.
- For the owner: whether such a figure should carry the tick is a question about the rule, not raised here.

**M2. A reporter's sentence is printed as the President's quoted figure.**
- Page and section: Story, claims chapter, first card and the first "not scored" card; the claim tool's last option.
- As published: "Joko Widodo, President · 30 November 2022 «melejit di tahun 2021 mencapai US$ 20,8 miliar» The figure:
  US$20.8 billion for 2021."; "Joko Widodo, President · 30 November 2022 «Dari tahun 2017 - 2018 yang nilai ekspornya
  hanya US$ 1,1 miliar»"; tool: "Joko Widodo, 30 November 2022: US$20.8 billion for 2021".
- Evidence: `gov/cnbc_20221130_jokowi_banding.html`. The sentence is CNBC Indonesia's own, outside quotation marks,
  opened by "Sebagai gambaran, …" (as an illustration). The President's quoted words that follow are «18 kali lipat
  kita hitung nilai tambahnya». `claims.md` itself lists the figure as "CNBC's text (G-02)", and the page's own
  translation says "[CNBC's own words:]", but only inside the folded full quote.
- What is wrong: decision 8 says officials are quoted exactly. The card and the tool give the President a figure the
  copy does not show him saying, then set a record beside it that does not match.
- Fix: head both cards and the tool option "CNBC Indonesia, in its report of the President's speech · 30 November
  2022", or take both figures out of the scored and unscored lists and keep the President's own quoted words.
- Same kind, lighter (the outlet paraphrases the speaker, and the card does not say so, though G-04 does with "as
  reported by Republika"):
  - G-03 «melejit hingga US$ 30 miliar» / «dari yang sebelumnya hanya US$ 1,1 miliar»: CNBC's "Ia bilang, …". Add
    "(as reported by CNBC Indonesia)".
  - G-14, three scored cards (US$3.8 bn, US$2.1 bn, US$34.3 bn): detikFinance's words on a written statement. Add
    "(written statement, as reported by detikFinance)".
  - G-39 «nilai ekspor nikel menjadi US$ 30 miliar» and the 2017–2018 figure: Kontan's "Dia mencontohkan …". Add "(as
    reported by Kontan)".
  - G-23, three figures: the ESDM release's own lead, not his quoted words. Add "(ESDM release)".

**M3. The claim tool prints two "more than" figures as exact figures.**
- Page and section: Story, "Explore the data", "A claim and its record", the Claim list.
- As published: "Joko Widodo, 21 December 2022: US$30.0 billion for 2022" and "Bahlil Lahadalia, 14 October 2026:
  US$40.0 billion for 2025".
- Evidence: the quotes are «lebih dari Rp 468 triliun atau lebih dari 30 miliar dolar AS» (an estimate made before the
  year ended, in Republika's words) and «menjadi lebih dari USD40 miliar pada 2025». Both are `undecided` ("bound") in
  `claims_vs_records.json`. `ExploreDashboard.astro` line 23 keeps every figure with a dollar value, a year and a count,
  so the two floors pass, and line 137 prints the value without the qualifier.
- What is wrong: neither official is quoted exactly, and the bars compare a floor as if it were a figure, which the
  rule did not do. Bahlil's bar stands above both counts (US$34.6 bn and US$38.3 bn).
- Fix: leave unscored figures out of the tool (filter on the two scored outcomes), or print the qualifier: "Bahlil
  Lahadalia, 14 October 2026: more than US$40 billion for 2025 (not scored)".

**M4. One statement rests on Antara copy.**
- Page and section: Story, Part six, "No consumption rice imported in 2025"; Article, TR-2c.
- As published: "The statement: «Indonesia sama sekali tidak melakukan impor beras konsumsi sepanjang tahun 2025»
  (Bapanas, as reported by Republika on 6 January 2026)."
- Evidence: the Republika page
  (ekonomi.republika.co.id/berita/t8fbn3451/indonesia-raih-swasembada-beras-2025-stok-awal-2026-tertinggi-sepanjang-sejarah,
  read 1 December 2026) has "Red: Erdy Nasrul", no reporter line, and ends "sumber : Antara". The source trail is
  `docs/elnino-rice/research/harvest.md` 3.5.
- What is wrong: the owner's rule bars Antara wire copy republished elsewhere. The sentence is also the outlet's
  reported speech, not a direct quote, and the speaker is not named (the article names I Gusti Ketut Astawa, Bapanas's
  deputy for food availability and stabilisation).
- Fix: find the statement in Bapanas's own release or another outlet's own reporting, save it, and name the speaker and
  role. Until then take the quotation marks and the Republika credit off the page. The check's wording is in the spec
  (TR-2c), so the spec line needs the same change.

**M5. Nine folded entries promise a record "beside" them and show none.**
- Page and section: Story, "Claims this study did not test".
- As published (eight entries): "No check in this study tests this claim; the record beside it shows what BPS or the
  study holds." And for the IMF's estimate: "the volume-and-price check beside it uses other years …".
- Evidence: `Claims.astro` prints only `reason` for these entries; `beside` is never rendered. The records exist in
  `claims_vs_records.json`: G-17 (Airlangga, surplus with China US$2.06 bn in 2023: BPS balance US$1.65 bn), A-19 (CSIS,
  China took 82% in 2024: 73.5% of the nickel chain, 66.6% with chapter 72), A-08 (CREA, 17% to batteries: 23.6% by
  value in 2025), G-20, G-24, I-17, I-18, G-33, I-01.
- What is wrong: a promise the page breaks, and Amendment 3 says such claims are shown "with the record beside them
  where one exists".
- Fix: render `beside` under each of the nine, as the scored cards render counts. Before showing G-33's, check its
  units: the record reads 117, 43 and 29 "US$" for nickel ore exports in 2020 to 2022.

**M6. The folded and "check covers" entries show only the first of several quotes, so the reason, the translation and
the quote do not agree.**
- Page and section: Story, "Claims that a check covers" and "Claims this study did not test".
- Evidence: `Claims.astro` uses `c.quotes.slice(0, 1)`. 49 of the 104 folded entries have further quotes.
- As published, examples:
  - Bahlil Lahadalia, 14 October 2026: the quote shown is the 2026 export target; the reason says "The figure is a
    target for 2040". The 2040 figure is in the hidden quote.
  - Joko Widodo, 21 December 2022: «Ada lompatan nilai tambah …» with "The figure is a projection of state revenue
    from bauxite". No figure is shown.
  - The Coordinating Ministry's 10 October 2023 release appears twice with the same quote and two different reasons
    ("does not say which products its balance counts"; "a projection for the roadmap").
  - Airlangga, 6 October 2026: «hilirisasi tidak sama dengan industrialisasi» with "The figures are roadmap
    projections and an investment share".
  - Dian Patria (KPK): the whole entry is «dari Januari 2020 sampai Juni 2022. Sumber website Bea Cukai China,"». The
    claim (a Rp14.5 trillion difference between two records) is in the hidden quote.
  - Caveats cut: the IMF's 2024 entry shows the sentence that the strategy "has helped increase exports" and hides the
    one on "potentially high fiscal costs"; the World Bank paper shows the 5.6% gain and hides "aggregate efficiency
    losses downstream".
  - In 5 of the 10 "check covers" cards (G-08, G-09, G-11, G-16, P-01) the English translates quotes the Indonesian
    block does not show. For G-16 the multiples that the record line answers (14 to 19 times, 470 to 780 times) appear
    only in the English.
- Fix: print every quote of an entry, as the scored cards' "The full quote" does, or split each entry by figure so
  that the quote shown holds the figure the reason names.

**M7. A candidate's quote is printed in one of two versions that say opposite things.**
- Page and section: Story, folded list, "Muhaimin Iskandar, vice-presidential candidate (ticket 1) · 21 January 2024".
- As published: «Tambang yang ilegal saja tidak membawa kesejahteraan, proses bisnis tambang kita hilirisasi
  ugal-ugalan,»
- Evidence: Katadata's copy has "ilegal". Hukumonline's copy of the same debate answer, saved under the same claim
  (K-04), has «Tambang yang legal saja tidak membawa kesejahteraan. …». The Katadata piece also calls Mahfud MD
  "nomor urut 2".
- What is wrong: the two saved copies disagree on the word that carries the meaning, and the page prints one as exact.
- Fix: check the KPU recording and print what he said; until then print the second quote with it and say "Katadata's
  report has 'ilegal', Hukumonline's 'legal'."

**M8. INDEF's jobs figure is answered with a check that does not measure it.**
- Page and section: Story, "Claims that a check covers", Esther Sri Astuti (INDEF), 22 June 2026.
- As published: "The study's check on jobs, which covers the change in jobs, not the wage or social-security figures,
  found that the survey shows the parks' jobs: the labour survey counted 129,738 manufacturing workers in the three
  nickel provinces in August 2014 and 426,157 in August 2025."
- Evidence: the claim is «INDEF mencatat jumlah lapangan kerja di daerah hilirisasi turun sekitar 0,9%»: all jobs, in
  areas and years the article does not give (`claims.md`, A-14: "the study's areas, years and method are not given").
  TR-7b counts manufacturing workers only, in three provinces, 2014 against 2025.
- What is wrong: the line says the check "covers the change in jobs" and reads as a rebuttal of a critic. The two
  figures can both be true.
- Fix:
  > No check in this study tests this figure. INDEF's figure is the change in all jobs in downstreaming areas, and
  > the article does not give its areas or years. This study's check counts manufacturing workers only: 129,738 in the
  > three nickel provinces in August 2014 and 426,157 in August 2025.

**M9. A company is named where neither it nor an official body is the source.**
- Page and section: Story, folded list, Thomas Trikasih Lembong, 6 December 2023; Article, section 12.
- As published: «Saat ini 100% mobil listrik baru Tesla di Tiongkok menggunakan baterai LFP yang tidak pakai nikel sama
  sekali,»; article: "A company is named only where the company itself or an official body is the source."
- What is wrong: the speaker is a campaign team's deputy captain. There is no allegation, so the harm is small, but the
  page states the rule and then breaks its letter. Every other company named (Vale, Freeport-McMoRan, MIND ID, IMIP,
  IWIP, Harita, Eramet) is its own source or an official's.
- Fix: print only the first quote of that entry («Hal itu menyebabkan harga nikel tinggi, …») and the part of the
  second up to "maka industri cari solusi lain."

### SHOULD

**S1. The only campaign card open on the page is the winning ticket's, with a tick, and the card does not say the
document predates the year it reports.**
- Section: claims chapter, "Prabowo Subianto and Gibran Rakabuming Raka (ticket 2) … · October 2023", "✓ matches the
  records", US$34.2 billion (2023).
- Evidence: `claims.md` K-09: "The PDF was made on 24 October 2023, before full-year 2023 trade figures existed." All
  16 claims of tickets 1 and 3 are in the folded list.
- The reading of "a year not yet complete" is with the owner. Whatever is decided, add to the card:
  > The document is dated October 2023, before the year ended; BPS's count for the whole of 2023 came later.

**S2. 71 Indonesian quotes in the folded list have no English, though the translations exist.**
- Evidence: 71 of the 104 entries have `english` in the record (36 government, 22 campaign, 10 critics, 3 company);
  `Claims.astro` does not print it there. The IMF, WTO, EU, USGS and most think-tank entries are in English already.
- Effect: an English reader can read the international bodies and critics and not the government or the three
  tickets. Print "In English (our translation): …" as the cards above do.

**S3. The cards give a date but no context.**
- The spec's standing rule: "Officials are quoted exactly, with date and context." The record has it (`when_where`:
  "the KPU's second debate", "press statement, Istana Merdeka", "doorstop at Dukuh Atas LRT station"); the export drops
  it. Add it after the date: "Gibran Rakabuming Raka, vice-presidential candidate (ticket 2) · 22 December 2023, the
  KPU's second debate".

**S4. The lead's count is described wrongly.**
- As published: "Of 18 figures for nickel exports that name a year, 11 match the records."
- Evidence: 24 of the 39 figures name one year; six of those are in the "not scored" list (three for 2014, two floors,
  one 2026 target).
- Fix: "Of the 39 figures for nickel exports, 18 could be scored by the rule, and 11 of those match the records."

**S5. "These 10" includes one the check did not cover.**
- As published: "These 10 are about jobs or about the value left after imported inputs, two subjects on which this
  study has a check. The check's own outcome is the judgement".
- Evidence: Faisal Basri's entry (A-01) is tied to the profits check, which was not run; its own line says "so the
  claim is not tested".
- Fix: move it to "Claims this study did not test" and write "These 9".

**S6. Notes to ourselves and page code are printed in the name lines.**
- As published: "LPEM FEB UI (same report as A-10)"; "Lowy Institute (same paper as A-20)"; "CSIS (same blog as
  A-18)"; "(the page prints "Dr. Ruth Ruth Elisabeth")"; IWIP's quote «data-to-value="20000000000"» «data-to-value="91000"».
- Fix: "(the same report as above)"; drop the note on the misprint; for IWIP print what the visitor sees: "Nilai
  investasi yang telah direalisasi: USD 20.000.000.000. Penyerapan tenaga kerja: 91.000+ (the site's counters, read 30
  November 2026)".

**S7. Rules without a date or a legal basis.**
- The spec: "Every tariff, duty, levy or rule carries its date and legal basis."
- As published, Story, Part one:
  - "Indonesia banned the export of logs in the early 1980s … The sources date the ban differently: from 1980, in
    1983, or in full by 1985." No legal text.
  - "A 1987 study dates the ban on exporting raw rattan to 1979" and "In 2011 Indonesia banned exports of raw and
    semi-processed rattan again." No legal text for either; no date in 2011.
  - Part four: "B20 (20% biodiesel) nationwide in 2018; B30 on 1 January 2020; B35 from February 2023". No legal basis,
    though B40 and B50 have their decrees.
- Fix: add each instrument from the BPK or ministry legal database, or say "the legal text was not found in a source
  that could be saved".
- The period heading "Tariffs and new agreements" (2025–2026) has no tariff under it. Rename it "New agreements", or
  add the tariff with its date and legal basis.

**S8. The two statements set beside records carry no link, alone among the page's claims.**
- As published: "«mulai tahun ini, 1 Juli 2026 kita tidak lagi mengimpor solar dari luar negeri» (President Prabowo,
  state address, 14 August 2026)."
- The State Secretariat's text of that address is already linked in the claims chapter (setneg.go.id). Link it here
  too. For the rice statement see M4.

**S9. The nickel chapter should say what the ministry's 3.3 is.**
- As published: "The yardstick is the government's own. In August 2023 the industry ministry said a tonne of nickel ore
  worth US$30 becomes worth 3.3 times as much as nickel pig iron …"
- Evidence: detikFinance, 15 August 2023: «Febri menyampaikan misal nilai nikel ore mentah dihargai US$ 30/ton ketika
  menjadi Nikel Pig Iron (NPI) naik 3,3 kali mencapai US$ 90/ton». "Misal" marks an example, and the ratio is a price
  per tonne before any input is paid for. The claims chapter says so ("which nets out the inputs that these ratios do
  not"); the nickel chapter and the short answer do not.
- Add after "as its pass mark": "The ministry's figure is an example of prices per tonne, before paying for any input;
  the check asks more of it by taking the imported inputs off first."
- The same statement is cited twice with two dates: industry.co.id, 14 August 2023 here, and detikFinance, 15 August
  2023 in the claims chapter. Use one.

**S10. Role lines are not alike.**
- "Septian Hario Seto, Coordinating Ministry for Maritime Affairs and Investment" on five entries, with no title; his
  title ("Deputy for Investment and Mining Coordination") is on two others. Give the title each time.
- "Ganjar Pranowo, presidential candidate (ticket 3) · 8 November 2023" and "Prabowo Subianto, presidential candidate
  (Koalisi Indonesia Maju) · 8 November 2023": the KPU drew ballot numbers on 14 November 2023 (from general knowledge, not checked against a
  saved source), so neither had one on that day. Use the same form for both.

**S11. The US agreement is described from one party's fact sheet, in our voice.**
- As published: "The Agreement on Reciprocal Trade with the United States, signed on 19 February 2026, commits Indonesia
  to facilitate up to US$33 billion of purchases …" and "The same agreement commits Indonesia to "remove restrictions
  on exports …"". The source for both is the White House fact sheet.
- Fix: "By the White House's fact sheet of 19 February 2026, the agreement commits Indonesia to …", or cite the
  agreement's text or the Indonesian government's own statement beside it.

### NOTE

**N1.** "Joko Widodo, President, answering Faisal Basri · 10 August 2023": the record says "about 10 August 2023"
(CNBC's article of 15 August says "dikutip Jumat (11/8/2023)"). Print "about 10 August 2023".

**N2.** IWIP's site is "read October 2026" in the jobs section and "site read 30 November 2026" in the claims chapter.
Use one date.

**N3.** The ticket 2 table is printed in the order the PDF extract interleaves it: «Nilai Ekspor ... US$ 34,2 miliar
(2023) ... Produk Turunan ... tertinggi sepanjang sejarah, naik 11,7x dari angka 2014 ... Nikel ... di US$ 2,9
miliar». The table reads: row "Nilai Ekspor Produk Turunan Nikel", cell "US$ 34,2 miliar (2023) tertinggi sepanjang
sejarah, naik 11,7x dari angka 2014 di US$ 2,9 miliar". Print it that way, as two pieces.

**N4.** Faisal Basri's «memang benar adanya bahwa lonjakan ekspor dari hasil hilirisasi, yaitu 414 kali lipat sungguh
sangat fantastis.» is cut from a sentence that opens "Terlepas dari perbedaan data antara yang disampaikan Presiden dan
hitung-hitungan saya," and is followed by "Namun, apakah uang hasil ekspor mengalir ke Indonesia?". Add the opening
clause, or a line that his next sentence asks whether the money reached Indonesia.

**N5.** Mohammad Faisal (CORE), 5 January 2024, is cited from a Republika page with an editor's line only ("Red: Nora
Azizah") and no reporter. The live page has no Antara text credit, and the same text runs on Kompas.com, VOI and
Infobank, so it is probably a release. The origin could not be confirmed; cite an outlet with its own byline if one
can be saved.

**N6.** Translations: the English given on the scored and "check covers" cards was read against the Indonesian for
G-02, G-04, G-08, G-09, G-11, G-14, G-16, G-18, G-19, G-21, G-22, A-01, A-02, A-14, K-09, P-01, P-02, P-05 and P-06.
No unfaithful rendering was found. Two small additions are not in the quotes shown: "US$" for IWIP's investment (the
site prints "USD") and "more than" for Harita's 3,100,000 tonnes (the site prints ">", which the quote leaves out).
