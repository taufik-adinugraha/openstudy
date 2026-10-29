# Does the world only notice Indonesia when disaster strikes? A revamp proposal

*Draft 1, 29 October 2026; the owner took every default the same day (section 7).*
- **Status:** written blind. Nothing about Indonesia's attention, tone, topics, readers or visitors was computed for it. The only arithmetic, on file sizes and days, is marked "our arithmetic".
- **Research:** four reports in `docs/news-attention/research/`:
  - `gdelt.md`: the news archive (Q1–Q3, Q9);
  - `sentiment.md`: tone (Q4–Q6);
  - `reading-visiting.md`: readers and visitors (Q6–Q8);
  - `context.md`: prior findings and the event list.
- **Quotes:** 630 were found word for word in saved copies (128, 185, 94 and 223). Each was checked by script twice, by the researcher and again by me. The copies are in `cases/global-narrative/data/research-2026-10-29/` (git-ignored).
- **It replaces the current case** (/narrative/, "Who in the world is actually paying attention to Indonesia?"). That question becomes part of question 6.

## In short

**The plan.** It answers the nine questions from three open records:
- GDELT's raw news files, on a seeded sample of days, because its search API is all but closed;
- Wikipedia's readers by country;
- BPS's visitors by passport.

About 70 checks are fixed in a spec before any result. The heavy part takes about a day on the research VM, at no cost beyond the VM. The result is one main page at /narrative/, story first.

**The owner's nine questions** (approved with the working title, before the research):
1. Is the world paying more attention than ten years ago, and does it notice a country our size?
2. What makes the world look? (the loudest days)
3. Does the world only report our disasters?
4. Does the world see Indonesia in a bad light, or just its bad days?
5. Is the foreign press harsher than our own, like for like?
6. Who pays attention, and who writes most warmly? (who writes, reads and visits, by country)
7. Is Bali more famous than Indonesia?
8. What does the world know about us?
9. Have nickel, BRICS and the new capital changed who talks about us, and how?

**What the research found** (none of it measures Indonesia):
- **GDELT's search API is failing.** GDELT said in April 2026 it must "shed requests under peak load". In June it asked researchers to stop using its search APIs until its move to Spanner is done. On 29 October it refused nearly every test call from the laptop (HTTP 429).
- **Its raw files work.** The GKG 2.1 files give each article's outlet, language, places, themes and tone, its authors from April 2016, and its title from 22 September 2019.
  - They hold no text and no outlet country.
  - The decade is about 7.1 TB, and a day is now about 1.1 GB (our arithmetic).
- **The archive drifted.** Monitored articles fell about 4.4 times from 2017 to 2026, and its crawlers, outlets and translation engine (January 2022) changed. Only foreign-only shares, counted several ways that agree, can carry a claim.
- **Coverage follows power and ties more than size.** A study of US political discourse names Indonesia among populous countries that get "little attention ... relative to their sizes" (Jones 2012). No long-run study of Indonesia's foreign attention was found.
- **GDELT's tone counts words** from an unpublished list, after a machine translation that tends to flatten sentiment.
  - On English news it agreed with a neural model at 0.79 for daily averages, and at 0.50 per article.
  - The old case's 0.82 benchmark belongs to another list (Lexicoder).
  - The old press comparison set mostly translated Indonesian text against mostly native English, and its gate G-D4 never ran.
- **Readers.** Wikipedia gives views per article (CC0), and views by reader country in privacy-protected files (about 44 GB, three counting rules).
  - Sixteen countries are never published, among them China, Vietnam and Russia.
  - About 37% of the Wikipedia reading done in Indonesia is in English (January 2021), so language is not country.
- **Visitors.** BPS gives monthly visits by passport, January 2017 to August 2026. Border crossings are estimated from phones.
- **Bali is two Wikidata items,** the province and the island, split differently by language.
- **The event list was compiled before any GDELT data was looked at** (the spec fixes it): 118 events (38 in tier A), 28 milestones for nickel, BRICS and the capital, and 11 near misses. Its windows cover 18.4% of days, the chance level for "loud days are explained".
- **Outside yardsticks** (Lowy, ISEAS, the Nation Brands Index, Brand Finance) measure opinion. They are context only.

**What came before.**
- The current case used GDELT's API and raw events, January 2017 to August 2026, under decisions D20 (no BigQuery), D21 and D22.
- Two of its four gates never ran. Its anchors were rewritten after the data were seen (README, decisions 5 and 11).
- It planned a nightly refresh. Its data (450 MB) are in the backup bucket, and its pages are unlisted.

**New:**
- foreign-only attention against a panel fixed by rule;
- validated topic classes;
- tone split into topic mix and wording, compared within one language, with a second instrument;
- readers and visitors;
- placebo tests for Q9;
- the frozen event list;
- a fixed window.

## 1. The questions and what answers them

| Question | Evidence | Checks |
|---|---|---|
| 1. Attention; our size | Foreign shares in the GKG sample, against the panel | Q1-a to Q1-c |
| 2. Loudest days | The old daily event record (foreign outlets), extended to October 2026; GKG peak days; the event list | Q2-a to Q2-d, C2-a, C2-b |
| 3. Only disasters? | Validated classes, against our press and four ASEAN peers | Q3-a to Q3-e |
| 4. Bad light or bad days | Tone split into topic mix and wording | C4-1 to C4-6 |
| 5. Harsher? | English against English; Indonesian against Indonesian | C5-1 to C5-6 |
| 6. Who writes, reads, visits | GKG by outlet country; Wikipedia's country files; BPS | C6-1 to C6-3, R-1 to R-3, V-1 |
| 7. Bali | Wikipedia (headline); BPS and the press (beside) | B-1, B-2, B-7; B-4, B-5 |
| 8. What the world knows | A Wikidata universe, ranked two ways | W-7, K-1 to K-3 |
| 9. Nickel, BRICS, capital | Topic rules; milestone windows; placebo dates | C9-a, Q9-a to Q9-c |

## 2. Candidate checks (final marks fixed in the spec)

**Seen before the checks** (named in the spec):
- **The old case's records:**
  - the daily all-press share to 30 August 2026;
  - the equal-weight foreign median by year;
  - the league of countries whose press names Indonesia;
  - the 30 loudest days and the denominator's part in them;
  - foreign-only ratios at 9 anchors;
  - the monthly foreign event series;
  - keyword-theme shares, nickel and the capital among them;
  - the top foreign actor countries;
  - yearly tone and tone by outlet origin;
  - the within/between-outlet tone split (the old result a web search surfaced);
  - Jakarta against Bali in geocoded events.
- **In passing:** two lines of BPS's 2025 visitor book (Europe's share, the first two nationalities), and published figures the research quotes.

**Partly blind** because of these: Q1-a, Q2-b, C2-b, Q3-b, C4-4, C5-4, C9-a, Q9-a, Q9-b, R-2, R-3 and V-1. The rest are blind.

**Counting rules** (not checks R-1 to R-4): rule R1 (primary) counts an article for a country when the GKG finds the country itself. Rule R3 (a sensitivity) counts it when the GKG finds any place in that country.

### 2.1 Instrument checks (first; a failure blocks or qualifies what rests on it)

| Id | What | Pass mark (proposed) |
|---|---|---|
| I-2 | Complete days | totals on ≥ 98% of days; a day under half its 28-day median is an outage |
| I-6 | Archive make-up by year | reported |
| I-7 | Breaks at GDELT 3.0 (16 Nov 2020) and the new translation (13 Jan 2022) | translated articles' median word count moves < 20%, else split there; the GKG lacks the text for the research's weekday test |
| I-8 (new) | Outlet country: GDELT's 2018 lookup, country-code domains, the audited list (C5-2) | a country for ≥ 90% of volume each year; else the gap is shown |
| I-9 (new) | The event record's foreign share, and the old API's all-press share, against the GKG on sampled days | Spearman ρ ≥ 0.6 each (old gate G-D3); else "instrument-dependent" |
| C-I1–5 | Tone within one language; split at January 2022 if the translation gap moves ≥ 0.4; selection; turnover; busy days | as in `sentiment.md` 3.6 |
| W-1–6, W-9 | Spikes, bots, redirects, language-to-country, files against the API, unpublished readers, visitor totals | as in `reading-visiting.md` 3.2 |

I-1, I-3, I-4, I-5 and C4-3 guard the API's answers. They return only if decision 3 changes.

### 2.2 Attention and loud days (Q1, Q2)

Q1 compares 2017–2019 with January 2024 to October 2026.

| Id | What | Pass mark (proposed) |
|---|---|---|
| Q1-a | Foreign attention rose | foreign share ratio ≥ 1.15, and the English-outlet share up ≥ 15%; ≤ 0.87 with the same agreement: fell; else "no clear change" |
| Q1-b | Less than size predicts | leave-one-out gap from a panel fit on population and GDP in the bottom fifth, under R1 and R3; top half fails |
| Q1-c | Less than population peers | below the size peers' median under R1 and R3; above under both fails |
| Q2-a | Loud-day rule | daily foreign share ÷ that weekday's yearly median; outages out; days within 3 days merged; top 30 |
| Q2-b | A real rise | peak-day count ≥ 1.5 × its 28-day median |
| Q2-c | Labels | 10 random foreign articles per peak day (GKG); coders' Cohen's κ ≥ 0.70 (1 perfect, 0 chance), else Q2-d undecidable |
| C2-a | Explained by listed events | ≥ 80% of passing episodes in a listed window (chance 18.4%); unmatched ones reported, never added |
| C2-b | Tier-A events lift attention | ≥ 75% of the 38 reach 1.5 × their median 35–8 days before |
| Q2-d | Disasters make the world look | ≥ 50% of passing episodes disasters, and ≥ 2 × their ordinary-day share; ≤ 33% fails; between: "partly" |

Reported: Q2-e (episodes mostly not about Indonesia), Q2-f (breadth beside volume), C2-c (crowding out), C3-a (Q2-d from the event list).

### 2.3 Topics (Q3, Q9)

**Classes** serve Q3–Q5. They are exclusive, in this order: disasters and accidents; crime, terror and conflict; protest and politics; economy and business; tourism, culture and sport; everything else. Each is a GKG theme list. Sport adds names and title words, because GDELT has no sport theme.

| Id | What | Pass mark (proposed) |
|---|---|---|
| Q3-a | Classes validated (600 foreign, 300 domestic random articles) | precision ≥ 0.80, recall ≥ 0.70, κ ≥ 0.70; shares corrected; a failing class merges into "everything else"; failing disasters make Q3-b–d undecidable |
| Q3-b | Mostly disasters | corrected foreign disaster share ≥ 50%; ≤ 25% fails; between: "a large part, not most" |
| Q3-c | More than our own press | ≥ 5 points more, 95% interval above zero |
| Q3-d | More than our neighbours | ≥ 1.25 × the median of the Philippines, Vietnam, Thailand and Malaysia; ≤ 1.0 fails |
| Q3-e | Robust | holds without automated quake bulletins and under R3; else "fragile" |

**Q9's topics** are defined for the GKG, which has no proximity search:
- nickel: the theme `WB_2935_NICKEL`;
- BRICS: the name "BRICS";
- the capital: "Nusantara" or "IKN", never "new capital".

Each needs a place in Indonesia and 100 validated articles at precision ≥ 0.80.

| Id | What | Pass mark (proposed) |
|---|---|---|
| C9-a | Milestones registered | ≥ 3 × the median 35–8 days before, for ≥ 4 of N5, N7, B3, C4, C6 |
| Q9-a | Topic grew | its 12-month after-minus-before change beats 19 of 20 seeded placebo dates; under 30 articles: undecidable |
| Q9-b | Changed who talks | a named group's share (BRICS members as of the date; China and the EU for nickel) beats 19 of 20 placebos |
| Q9-c | New countries | countries covering it in ≥ 6 months a year up ≥ 50%, 2017–2019 to the last three years |

Q9-d (topic mix and tone, before and after) is reported.

### 2.4 Tone (Q4–Q6)

0.4 tone points (a tenth of the spread between articles) is the difference that counts. Each side needs ≥ 1,500 articles. The gap splits exactly into topic mix ("bad days") and wording ("bad light"), the Kitagawa split.

| Id | What | Pass mark (proposed) |
|---|---|---|
| C4-1 | The split adds up | residual < 0.001 |
| C4-2 (adapted) | Classes find their days | on labelled peak days, the class ≥ 3 × its median on the year's sampled days |
| C4-4 | Bad light or bad days | gap ≥ −0.4: "no darker"; wording > −0.4: "mostly its bad days"; wording ≤ −0.4, interval below zero: "a bad light"; else "mixed" |
| C4-5 | Two yardsticks | same verdict against the panel and against our English-language press; else "depends on the yardstick" |
| C4-6 | Second instrument | the model gives the wording part the same sign |
| C5-1 | Domestic English text | ≥ 1,500 articles a period, ≥ 3 outlets |
| C5-2 | Outlet country audited | GDELT agrees with the audited list on ≥ 95% of volume |
| C5-3 | Wire copy | removed; above 20% of a side, shown both ways |
| C5-4 | Harsher (English pair) | wording gap ≤ −0.4, interval below zero: "harsher"; within ±0.4: "about the same"; else "cannot tell" |
| C5-5, C5-6 | Model; state outlets | same sign; holds without Antara English and RRI English |
| C6-1 | Ranked for warmth | ≥ 1,500 articles on Indonesia and on the panel |
| C6-2 | Warmth stable | rank correlation between halves of the decade ≥ 0.5 |
| C6-3 | "Warmest" | interval clears the second's; else a top group |

- **The Indonesian pair** (foreign outlets writing in Indonesian, such as BBC, VOA and Mongabay, against domestic outlets) runs the same checks.
- **C-I3:** if under half of a domestic English outlet's articles pass R1, Q5 uses R3.
- **Warmth** is a country's tone on Indonesia minus its tone on the panel.
- **Reported:** M4.2 (tone with days weighted equally) and C6-4 (Lowy and ISEAS beside our results).

**The second measure** (decision 7) uses the sentiment track's C2-1 to C2-6. The spec renames them away from the context track's C2-a to C2-c.

| Id | What | Pass mark (proposed) |
|---|---|---|
| C2-1 | Reads our headlines | Krippendorff's α ≥ 0.5 on 300 English and 300 Indonesian labelled headlines; coders' α < 0.7: undecidable |
| C2-2 | Model choice | the highest α among licence-clean candidates, fixed before C2-3 |
| C2-3 | Agrees with GDELT monthly | Spearman ρ ≥ 0.5 on levels and ≥ 0.3 on changes; fewer than 60 months: undecidable |
| C2-4 | Known groups | AUC ≥ 0.70 (1 perfect, 0.5 chance) between tone < −5 and > +5 |
| C2-5 | Same direction | every tone finding has the same sign |
| C2-6 | Compute | ≤ 8 hours projected on one thread |

### 2.5 Readers, visitors and Bali (Q6–Q8)

The window is September 2025 to August 2026, without November 2025. "Neighbours" means R-1's 13 countries of Southeast Asia and nearby Oceania, everywhere in the case.

| Id | What | Pass mark (proposed) |
|---|---|---|
| R-1 | Neighbours read most | ≥ 6 of the top 10 by reading intensity; ≤ 3 fails; undecidable if under 6 neighbours are published |
| R-2 | Readers visit | Spearman ρ ≥ 0.5 over countries with ≥ 10,000 visits; ≤ 0.2: they diverge |
| R-3 | Readers write | the same, against writing intensity |
| V-1 | Borders explain neighbours' visits | top 5 nationalities change without land and sea entries; undecidable without the yearly book's border table |
| B-1 | Bali or Indonesia, by language | both Bali items ÷ Indonesia, outside Indonesia's editions: ≥ 1.10 Bali, ≤ 0.90 Indonesia, in ≥ 9 months; else "about the same" or "season-dependent" |
| B-2 | By reader country | over half of foreign reading where Bali ÷ Indonesia ≥ 1.10 |
| B-7 | Headline | "yes" if B-1 and B-2 say Bali; "no" if both say Indonesia; else "it depends how you count" |
| B-4 | Visitors (beside) | ≥ 50% of foreign visits through Ngurah Rai and Benoa in the latest full year |
| B-5, W-8 | Press (beside) | "Bali without Indonesia" ≥ 50%, after W-8: 50 pages a year, ≥ 90% right on namesakes and on whether Indonesia is named; 70–90% corrected; < 70% undecidable |
| W-7 | Q8's universe | ≥ 80% of WikiProject Indonesia's articles inside (else the rule is widened by a property, before any views are read); ≥ 95% of 100 top items belong |
| K-1 | Robust list | the two top 20s share ≥ 10 items |
| K-2 | Mostly our disasters | disasters ≥ 50% of the top 100's foreign views |
| K-3 | A handful of things | the top 10 ≥ 50% of foreign views |

R-4, B-3, B-6 and K-4 are reported.

Measured, not judged:
- Q1-d (neighbours notice more);
- C1-a, C1-b and C1-c (the context track's peer, all-country and Brand Finance comparisons);
- Indonesia's equal-country median;
- the league of writing countries;
- readers of peers' country articles.

### 2.6 Where the tracks disagree, and the pick

1. **Panel:** gdelt's panel by rule, not context's G20 plus the ten most populous. Like countries, and every name can be guarded.
2. **Trend:** gdelt's 15%, agreed across counts, not 25 points against peers. The bar is the old curve's own swing.
3. **Size fit:** the panel, not all countries. 190 countries' tags cannot be hand-checked.
4. **Loud episodes:** 30, not 20, so about 20 pass Q2-b.
5. **Episode topic:** coders (Q2-d), not the listed window (C3-a). Coders can also class unlisted episodes.
6. **Everyday disasters:** all days, not quiet days (C3-b, a sensitivity). The title asks about all coverage.
7. **Q9 change:** placebo dates, not fixed bars (C9-b). No number is chosen by hand.
8. **Q9 validation:** 100 at 0.80, not 45 of 50. The same rule for every class.
9. **Classes:** sentiment's, not gdelt's. Tone needs conflict apart from politics.
10. **Neighbours:** 13 by rule, not Q1-d's eight.
11. **Rule R3:** any place in the country, as sentiment proposed for the GKG.

Left open by the research and filled here:
- 10 articles per episode;
- R-3's writing measured in the readers' months;
- C4-2's dates taken from labelled peak days, because the five named dates are old anchors.

### 2.7 Coders and samples

| Sample | Items |
|---|---|
| Topic classes (Q3-a) | 900 |
| Q9 topics | 300 |
| Loud-day articles (Q2-c) | 300 |
| Headline sentiment (C2-1) | 600 |
| Universe items (W-7) | 100 |
| Bali pages (W-8) | 500 |
| **All** | **2,700** |

Coders see the title, outlet, date and page, and never GDELT's labels. Before 22 September 2019 there are no titles, so coders read the URL and page. Prompts are fixed in the spec.
- **Pages are read politely**, one at a time; a page that no longer loads is read from the Internet Archive or dropped, and the losses are counted per sample.
- **antaranews.com is never fetched** (its terms forbid it): Antara items are coded from the title and URL alone, or dropped and counted.

**H-1 (new):** each AI coder must reach κ ≥ 0.70 with the owner on the owner's 100 items, or every check resting on its labels is undecidable.

## 3. Data, once (no schedule)

- **GDELT's GKG 2.1** (free, cite and link):
  - two seeded days a month, January 2017 to October 2026 (236 days);
  - 30 peak days;
  - five milestone windows with 7 baseline days each.

  That is about 320 days and 650 GB (our arithmetic: 7.1 TB is about 2 GB a day), streamed and filtered on the VM.
- **What is kept** (a few GB):
  - rows with a place in Indonesia or a panel country;
  - every row from an Indonesian outlet (Q3's baseline);
  - daily totals by outlet and language;
  - titles and authors.
- **The old archive** (450 MB): the API curves to 30 August 2026 and the Indonesia event rows. September–October 2026 adds under 1 GB.
- **Outlet countries:** GDELT's 2018 lookup, then country-code domains, then an audited list that starts from the old case's 98 sites. Full host names are kept.
- **Readers:** the Wikimedia API (CC0); the country files for the window only (about 335 files, 7–8 GB; our arithmetic); Wikidata (CC0).
- **Visitors:** BPS tables 1470 and 1150, and BPS Bali's tables. The key is read-only, the attribution line is carried, and the results are never presented as official.
- **Context:** the frozen event list, and World Bank population and GDP (CC BY 4.0).
- **The model:** clapAI ModernBERT or lxyuan DistilBERT (Apache 2.0), or mDeBERTa zero-shot (MIT), downloaded on the VM.
- **Not used:**
  - the DOC API;
  - UN Tourism;
  - unlicensed or non-commercial models.

## 4. What the page shows

- **One main page, story first** (the energy and forest pattern):
  - /narrative/ keeps its address, and /narrative/plain/ forwards to it;
  - the article is retold, and the video follows;
  - the page says "Built <date> · data January 2017 to October 2026".
- **Hero, "the world looking at Indonesia":** a globe where, year by year, each country's press lights up by its share of news naming Indonesia. Loud days flare as they come, and it ends on question 1's answer.
- **KPI strip:**
  - foreign attention against 2017–2019;
  - loudest days that were disasters;
  - the topic mix's part in the tone gap;
  - Bali against Indonesia abroad.
- **Chapters:** one per question, each opening with its answer.
- **"Your country":** what its press writes and how warmly, what it reads, and how many of its people visit.
- **The close:** the answer, its limits, and the hopeful fact.

## 5. Limits and risks

- **Sampling.** Yearly figures carry sampling intervals. Small countries and rare topics are thin.
- **The GKG** has no text, no outlet country, and no titles before late 2019. I-8 and I-9 test the substitutes.
- **The event record counts coded events and has no disaster code.** Disaster days may look smaller. Labels come from articles.
- **Drift.** Only shares are compared, and tone only within one language.
- **Tone is wording, not opinion.** It is never "what the world thinks".
- **Language is not country.** GDELT files an Indonesia-focused foreign site as Indonesian.
- **Invisible readers.** Sixteen countries are unpublished, and tourists in Bali count as readers in Indonesia.
- **November 2025 is dropped** for bots. Cyclone Senyar (E091, tier A) goes with it, which K-2 must state.
- **Visitors** are counted by passport, with border phone estimates. April 2020 to February 2022 is excluded.
- **Same-day clashes:** N5 with the Jakarta floods, B3 with the free-meals launch, C4 with the Papua protests.
- **Days are UTC.** Early events in Indonesia fall on the previous day.
- **The old pages** are still indexed at an old address.
- **The VM** is burstable, with about 15 GB free.
- **Licences:**
  - GDELT: cite and link;
  - headlines: a few shown, no corpus published;
  - outside indices: figures cited, charts never republished.

## 6. Compute and timeline

**VM, one run of about a day:**
1. **Timing run:** check one GKG file a year for its fields, then time three 2017 days, rows unread. The rate is the most days a month (one to three) that finish within 20 hours. Two is expected at 10 MB/s.
2. **Old archive:** restore it, extend it, and rank the episodes.
3. **GKG pull:** about 18 hours.
4. **Country files:** about an hour.
5. **The model:** about 85,000 titles, 1,000 a month from October 2019, in 2–5 hours.

The kept tables go to the laptop and the backup bucket. The owner hears when the run starts, its length, and when the VM is idle.

**Laptop:** APIs, Wikidata, coders, scoring and the page.

**Order** (rough working days):
1. Spec frozen (1–2).
2. VM run, after or between the coast and trade runs (1–2).
3. Labels (1, plus 2–3 hours of the owner's time).
4. Checks scored (1–2).
5. Page and article (about 5). The video follows.

## 7. Decisions for the owner (defaults in brackets)

**Decided, 29 October 2026: the owner said "defaults" to all seventeen.**

1. **One page:** [/narrative/, story first; article retold; video after; the old question inside Q6].
   - Alternative: keep the old dashboard beside a story page, which leaves two pages to maintain. Neither costs extra.
2. **Window:** [January 2017 to the last full month before the run (October 2026); the event list to October 2026]. Alternatives:
   - **End August 2026:** saves 1 GB, but loses two tier-A events.
   - **Start 2016**, so "ten years ago" is literal: about 60 GB more (our arithmetic), and that year is unchecked.
3. **Data route:** [free GKG sample on the VM, plus the old archive for Q2; no money spent; no switch mid-run]. Alternatives:
   - **BigQuery's GKG:** exact, every day. It is paid per terabyte read, reverses D20, and needs the owner's Google Cloud billing and a cap set by dry runs.
   - **The DOC API if reopened:** free, and the checks run as written. It means nearly 4,000 slow calls, the refusal protocol, and I-1 to I-7.
4. **Panel:** [size peers Pakistan, Nigeria, Brazil, Bangladesh, Russia, Ethiopia, Mexico; economy peers Mexico, Australia, Spain, Saudi Arabia, the Netherlands (Türkiye dropped); ASEAN peers the Philippines, Vietnam, Thailand, Malaysia; the US, China and India shown only; R1 primary, R3 a sensitivity]. Alternatives:
   - **G20 plus ten most populous:** more names to audit.
   - **All countries:** needs hand-checked tags.
   - **Keep Türkiye:** needs a Thanksgiving guard.
5. **Q3's baseline:** [(a) all Indonesian-press articles; (b) those naming Indonesia beside them].
   - Alternative: (b) first. It is like for like, but biased toward names like "Bank Indonesia". Neither costs anything.
6. **Coders:** [two independent AI coders (separate runs and prompts, blind to each other); the owner labels a random 100; H-1 must pass; the page says the labels are AI-made and how well they agree with a person]. It costs 2–3 hours of the owner's time; the AI coders run inside this assistant, not through the paid API.
   - Alternative: two human coders, 2,700 items each. That is weeks of work. The brief's "about 1,900" omits the loud-day and Bali samples.
7. **Second measure:** [one open-licence multilingual model on titles, chosen by C2-2, run on the VM; C2-3 fixed in the spec; never shown per article]. It costs 2–5 VM hours. Alternatives:
   - **GDELT's tone alone:** rests on an unpublished list.
   - **An AI coder on 85,000 titles:** long, and hard to repeat.
8. **Q5:** [English against English, Indonesian against Indonesian; the old origin comparison retired; the 0.82 benchmark corrected in the new article].
   - Alternative: a same-event comparison from the mentions files (M5.3). It costs another VM download of unmeasured size.
9. **Wikipedia:** [API views; the country files streamed for the window only; September 2025 to August 2026 without November; Malay and Tetun as neighbours; the Wikidata rule as proposed (no birthplace chain, nothing by hand); the country files, which state no licence, computed from and credited, aggregates only]. It costs about an hour of VM time. Alternatives:
   - **December–August:** one bot rule, but no full tourist year.
   - **All 44 GB:** VM hours, and still no comparison across the breaks.
   - **Ask Wikimedia about the licence first:** a wait.
10. **Bali:** [readers are the headline (B-7); visitors and the press beside them]. Alternatives:
    - **The press:** the weakest measure.
    - **Visitors:** entry points undercount Bali.
11. **Event list:** [the context track's rules and tiers; announcement dates open two-date milestones; market and rating rows as their own category; frozen before any curve, and never added to].
    - Alternative: the old anchors, which validate nothing.
12. **Seen before:** [everything the research lists, named in the spec; new checks only on what is new].
    - No blind alternative exists.
13. **The VM:** [one run of a day, two at most, after or between the coast and trade runs].
    - Alternative: BigQuery. The laptop cannot take 650 GB.
14. **Old pages:** [unlisted until replaced; the nightly refresh retired].
    - Alternative: take them down now.
15. **Checks:** [section 2, with the picks in 2.6; 0.4 points and 1,500 articles; frozen before any is computed].
    - Alternative: other marks, set now.
16. **Wording:** [the outside yardsticks as linked context only; tone described as wording; officials quoted exactly with dates; no outlet judged in our voice].
    - Alternative: drop the yardsticks. It is simpler, but readers will ask what people abroad think.
17. **Hopeful fact:** picked after the checks, from the case's own records, and the same in the video. Places to look:
    - a loud good-news day;
    - a non-disaster topic read abroad;
    - the warmest-writing countries.
