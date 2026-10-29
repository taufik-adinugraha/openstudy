# Tone and sentiment: research for questions 4, 5 and 6

News-attention revamp of openstudy.id ("Does the world only notice Indonesia when disaster strikes?").
Research track "sentiment", 29 October 2026. Blind: nothing here measures Indonesia's tone, its share,
its disaster share or any trend. The probes listed under "Seen" only learned the shape of the data.

Quote tags: [V] copied from a saved copy and confirmed by script, [F] from a fetch summary, [S] from a
search snippet, [T] a title only. Saved copies, the quote list (`quotes.json`) and the three check scripts
are in the research scratch folder `news-research/sentiment/`. A script pulled every [V]-tagged quote out
of this report and found each one in a saved copy (count below, under "Seen"); a second script confirmed
the 15 numbers taken from the old case's records.

## The short answer

- GDELT's tone counts words. For each article it takes the percentage of words found in a positive list
  minus the percentage found in a negative list. Articles in 65 other languages are machine-translated
  into English first and then counted with the same English lists. GDELT publishes the formula but not
  the word list.
- Question 4 (bad light, or bad days?) can be answered by splitting the tone gap between foreign coverage
  of Indonesia and a yardstick into two parts: the part due to *what* is covered (more disaster stories)
  and the part due to *how* it is covered (more negative wording within the same kind of story). This is
  the Kitagawa decomposition, the same family as the outlet decomposition the old case already used. Both
  parts can be built from DOC API counts and tones without the negation queries the API refused.
- Question 5 (is the foreign press harsher, like for like?) was never answered like for like. The old
  case compared mostly machine-translated Indonesian-language articles with mostly native English ones,
  using event-level tone taken from the first report only. Translation tends to pull sentiment toward
  neutral. A fair test compares English with English (The Jakarta Post, Jakarta Globe, Tempo English,
  Antara English, Kontan English and others against foreign English-language outlets) and, second,
  Indonesian with Indonesian (BBC, VOA, DW, Mongabay, BenarNews in Indonesian against the domestic press).
  Gate G-D4 never ran because the API never returned the foreign and domestic series.
- Question 6 (who writes most warmly?) needs each country's own baseline: a press that is negative about
  everything is not cold toward Indonesia. Outside yardsticks are thin. Of the six we checked, only the
  Lowy Institute's Australian thermometer is a public, country-specific, long series (Indonesia 55° in
  2026). The Nation Brands Index and Brand Finance give world ranks (44th of 60 in 2023; 45th of 193 in
  2025 and 2026). ISEAS asks Southeast Asian opinion-makers which member states contribute most to
  regional peace and development (Indonesia named by 41.0% in 2025, second to Singapore). Pew's 2015 Asia
  survey and the BBC/GlobeScan poll do not rate Indonesia.
- A second, independent measure is feasible: an open multilingual sentiment model can score about 100,000
  headlines on the research VM in a few hours. Published accuracies come from tweets, reviews and
  synthetic text, not news, so a small hand-labelled set of headlines must set its pass mark first.

## 1. What is known

### 1.1 How GDELT computes tone

The Global Knowledge Graph (GKG) codebook defines the tone block (V1.5TONE, "V2Tone" in BigQuery) as
seven numbers per article ([GKG codebook V2.1](http://data.gdeltproject.org/documentation/GDELT-Global_Knowledge_Graph_Codebook-V2.1.pdf)):

1. Tone: "This is calculated as Positive Score minus Negative Score." [V] "The score ranges from -100
   (extremely negative) to +100 (extremely positive). Common values range between -10 and +10, with 0
   indicating neutral." [V]
2. Positive score: "This is the percentage of all words in the article that were found to have a positive
   emotional connotation. Ranges from 0 to +100." [V]
3. Negative score: the same, for negative words. The codebook itself carries a copy error here:
   "Negative Score. (floating point number) This is the percentage of all words in the article that were
   found to have a positive emotional connotation." [V]
4. Polarity: "This is the percentage of words that had matches in the tonal dictionary as an indicator of
   how emotionally polarized or charged the text is." [V]
5. Activity reference density: "This is the percentage of words that were active words offering a very
   basic proxy of the overall 'activeness' of the text compared with a clinically descriptive text." [V]
6. Self/group reference density: "This is the percentage of all words in the article that are pronouns,
   capturing a combination of self-references and group-based discourse." [V]
7. Word count: "Word Count. (integer) This is the total number of words in the document." [V]

So tone mixes two things: how many emotional words an article has (polarity) and their balance. Two
articles with tone 0 can be a flat factual report or a highly charged one whose positive and negative
words cancel; polarity tells them apart.

**The word list is not published.** GDELT's founding paper says "The 'tone' of each article is measured
using the tonal algorithm from" [V] … "Shook et al. [2012]." [V] ([Leetaru & Schrodt 2013](http://data.gdeltproject.org/documentation/ISA.2013.GDELT.pdf)).
The earlier Culturomics 2.0 paper says "Both the sentiment mining and full–text geocoder algorithms used
in this paper were adapted from the Carbon Capture Report (http://www.carboncapturereport.org/) project." [V]
([Leetaru 2011, First Monday](https://firstmonday.org/ojs/index.php/fm/article/download/3663/3040?inline=1)).
An independent reconstruction published on 26 October 2026 states that "Its codebook defines the record
format, but the software that produces the records is not public" [V]; its own tone "used a General
Inquirer-based vocabulary [23]." [V] tuned against GDELT's scores, and its authors add that "Some
resources differ from the native procedures, which are unknown: dictionary editions, our authored theme
rules, text preprocessing, and the approximate French imagery list." [V] ([Klimin 2026, arXiv 2610.35358](https://arxiv.org/pdf/2610.35358)).
We therefore cannot audit which words count, whether negation is handled, or whether the list changed
over time.

**Tone in the event and mentions tables.** The event table's AvgTone "is the average 'tone' of all
documents containing one or more mentions of this event during the 15 minute update in which it was first
seen." [V] and "NOTE: this field refers only to the first news report to mention an event and is not
updated if the event is found in a different context in other news reports." [V] The mentions table has
per-article tone: "MentionDocTone. (integer) The same contents as the AvgTone field in the Events table,
but computed for this particular article." [V] ([Event codebook V2.0](http://data.gdeltproject.org/documentation/GDELT-Event_Codebook-V2.0.pdf)).

**What the DOC 2.0 API returns** ([DOC 2.0 API documentation](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/)):

- TimelineTone: "TimelineTone. Similar to the main TimelineVol mode, but instead of coverage volume it
  displays the average 'tone' of all matching coverage, from extremely negative to extremely positive." [V]
  It is a mean over articles, so it can be combined with TimelineVolRaw counts, which come with a "norm":
  "In CSV and JSON output modes, an additional 'norm' field is returned that records the total number of
  all articles GDELT monitored during that time interval" [V].
- ToneChart: "All coverage matching your query over the search time period is tallied up and binned by
  tone, from -100 (extremely negative) to +100 (extremely positive)." [V] "Articles in the -1 to +1 bin
  tend to be more neutral or factually-focused, while those on either extreme tend to be emotionally-laden
  diatribes." [V] Each bin carries the most relevant articles: "In HTML mode you can mouse over each bar
  to see a popup with the top 10 most relevant articles in that tone range" [V].
- Tone filters and sorting: "To find fairly positive articles, search for 'tone>5' or to search for
  fairly negative articles, search for 'tone<-5'." [V] "ToneAsc. Sorts results by tone, displays the most
  negative articles first." [V]
- ArtList gives headlines: "the article title, its source country, language and publication date all
  shown." [V], up to 250 per call: "the API only returns up 75 results by default, but this can be
  increased up to 250 results if desired by using this URL parameter." [V] Our probe (see "Seen") found
  that the JSON carries no tone, and that titles come back in the original language while the keyword
  matched the English translation.
- Filters that matter here: "SourceCountry. Searches for articles published in outlets located in a
  particular country." [V] "SourceLang. Searches for articles originally published in the given
  language." [V] "DomainIs. This is identical to the main 'Domain' operator above, but requires an exact
  match" [V] "Theme. Searches for any of the GDELT Global Knowledge Graph (GKG) Themes." [V] and "Boolean OR
  blocks cannot be nested at this time." [V]

### 1.2 Machine translation inside GDELT

- Everything non-English is scored after translation: "all global news that GDELT monitors in 65
  languages, representing 98.4% of its daily non-English monitoring volume, is translated in realtime
  into English for processing through the entire GDELT Event and GKG/GCAM pipelines." [V] (GKG codebook).
  The DOC API searches the translations: "GDELT monitors news coverage from across the world, machine
  translates all of the coverage it sees in 65 of those languages into English and then allows you to
  search those machine translations." [V]
- The source language is recorded per article: "This field is used to record provenance information for
  machine translated documents indicating the original source language and the citation of the
  translation system used to translate the document for processing." [V] and "Records originating from a
  document that was translated by GDELT Translingual will have a capital 'T' appearing immediately after
  the dash to allow filtering of English/non-English material simply by its record identifier." [V]
- In GDELT's first translation system, quality fell when the news was busiest. The Translingual 1.0
  design note says "during
  periods with relatively little content, maximal translation accuracy can be achieved, with accuracy
  linearly degraded as needed to cope with increases in volume in order to ensure that translation always
  finishes within the 15 minute window." [V] High-quality models existed only for a few languages: "at
  present GDELT has access to Moses models for Czech, Estonian, French, German, Russian, and Spanish." [V]
  Indonesian is not among them; the faster pass yields text that "captures the overall gist of the
  article and allows for topical analysis and basic reasoning, as well as the application of bag-of-words
  engines such as translational tonal analysis." [V] ([Translingual 1.0](https://blog.gdeltproject.org/gdelt-translingual-translating-the-planet/)).
  This could matter for question 4, since disaster days are heavy news days; whether today's system
  still trades quality for speed is not published.
- The translation system changed inside our window: "The full Translingual 2.0 infrastructure is now
  online as of today and running in production." [V], dated "January 13, 2022" [V], with datasets moved
  "module by module" [V] ([Translingual 2.0](https://blog.gdeltproject.org/translingual-2-0-now-online/)).
  The date on which the tone of translated articles switched engines is not published.
- A native-language instrument exists for Indonesian, but only one. GCAM runs some dictionaries on the
  original text before translation: "Since these dictionaries operate on the original document, rather
  than its English translation, a version of the GCAM engine tailored for non-English processing is run on
  the document after segmentation and morphological analysis" [V], covering "multilingual dimensions
  natively assessing the emotions of 15 languages (Arabic, Basque, Catalan, Chinese, French, Galician,
  German, Hindi, Indonesian, Korean, Pashto, Portuguese, Russian, Spanish, and Urdu)" [V]. The GCAM master
  codebook lists exactly two Indonesian entries, both from the Hedonometer word list (count and scored
  value): "c24.5 24 5 WORDCOUNT ind Hedonometer (Non-English) Happiness" [V]
  ([GCAM master codebook](http://data.gdeltproject.org/documentation/GCAM-MASTER-CODEBOOK.TXT)). The
  reconstruction paper warns: "Original-language GCAM relies on different dictionaries for each language,
  so it should not be compared across languages." [V]

### 1.3 Published tests of GDELT's tone

- **GDELT's own comparison with a neural model (3 November 2019).** GDELT compared its tone with Google's
  Cloud Natural Language API on English articles only: "we released a dataset of neurally-derived
  document-level sentiment scores for 103 million worldwide English-language news articles published
  2016-2019 as computed by Google's Cloud Natural Language API." [V] The test window: "this comparison is
  limited to the timeframe September 1, 2017 through the October 4, 2019 end of the dataset, which yields
  69,443,572 total articles (67% of the total)." [V] Results: "The document-level correlations across the
  69 million articles ranged from 0.5 at the highest to 0.27 at the lowest." [V] "For GDELT's basic tone
  measure, just over 90% of the 69 million articles for which the Natural Language API assigned a tone score
  matched in terms of polarity between GDELT's classical tone and the GEG's neural tone" [V] "Comparing the
  aggregate daily tone scores, the seven dictionaries range from a correlation of 0.82 to 0.24 (r=762)." [V]
  ([GDELT blog](https://blog.gdeltproject.org/geg-comparing-classical-bag-of-word-and-neural-sentiment-algorithms/)).
  The bar chart in the post gives the figure per dictionary. Read from the saved chart by OCR: Lexicoder
  "0.818118186" [V] for daily averages; GDELT's own tone "0.791762249" [V] for daily averages and
  "502128955" [V] (that is 0.502) per article ([chart image](https://blog.gdeltproject.org/wp-content/uploads/2019-geg-sentimentcomparison-chart-1064x567.png)).
  **Correction to the old case:** its `benchmark.json` records `"tone_daily_hi": 0.82` [V] as the
  benchmark for GDELT's tone; 0.82 is Lexicoder's. GDELT's own tone reached 0.79 for daily averages and
  0.50 per article. The post adds that the dictionaries differ mostly in strength, not direction: "much of the
  difference between the dictionaries lies not in their positive/negative categorization (polarity) but
  rather the intensity of emotion each assigns." [V] The test covers English only, and all news, not one
  country.
- **Culturomics 2.0 (2011):** on a monthly series of Egypt coverage, "DAL tone is correlated at r=0.66
  (n=387) with the Carbon Capture Report's tone engine, while ANEW is correlated at r=0.46 (n=387)." [V]
- **Hong Kong and the Belt and Road (2023):** article-level agreement with another word list: "The
  Spearman correlation coefficient computed for the data is 0.427, indicating a moderate positive
  correlation" [V] ([Khoo & Datta, arXiv 2312.17013](https://arxiv.org/pdf/2312.17013)).
- **Reconstruction (2026):** "English tone, the percentage of positive minus negative words, has a mean
  absolute error (MAE) of 1.79 points and a concordance correlation coefficient of 0.75." [V] "Tone
  computed on English translations of non-English articles is less accurate (MAE 2.10–2.64) than for
  English articles." [V] Its advice: "Tone is therefore most suitable for analyses that aggregate many
  articles, and less suitable for comparing individual articles or detecting small differences near the
  neutral band." [V] and "Even for aggregates, a systematic bias does not average out, so users should
  check it within their own groups and time periods." [V] It also gives a scale for tone: native English
  "tone had sample standard deviation snative of 3.891" [V].
- **Word lists in general.** On Dutch economic headlines coded by people, "None of the used dictionaries
  come close to acceptable levels of validity" [V]; "Most overall performance scores of the dictionaries
  approximate chance agreement for three categories (i.e. positive, negative and neutral)." [V] The best
  word list reached "Ultimately, Hu and Liu (2004) scores best on inter-coder reliability (α = 0.34)" [V],
  machine learning did better ("Reaching α = 0.50 for deep learning (CNN)" [V]), and people did best. The
  authors "stress the importance of always validating automatic text analysis methods before usage." [V]
  ([van Atteveldt, van der Velden & Boukes 2021](https://pure.uva.nl/ws/files/62350078/The_Validity_of_Sentiment_Analysis_Comparing_Manual_Annotation_Crowd_Coding_Dictionary_Approaches_and_Machine_Learning_Algorithms.pdf), licence "CC BY" [V]).
  A US study that built its own news lexicon found "The results highlight the gains from combining existing
  lexicons and from accounting for negation." [V] and "First, we show that daily news sentiment is
  predictive of movements of survey-based measures of consumer sentiment." [V]
  ([Shapiro, Sudhof & Wilson, SF Fed WP 2017-01](https://www.frbsf.org/wp-content/uploads/wp2017-01.pdf)).

What this means for us: GDELT tone is reasonably valid as an average over many articles in English, weak
for single articles, unaudited (unknown list), and less accurate after translation. Every finding should
rest on averages over many articles, compared within one language, with a second instrument agreeing.

### 1.4 Tone is wording, not attitude

"It is important to note that computer–based tone scores capture only the overall language used in a
news article, which is a combination of both factual events and their framing by the reporter." [V]
(Culturomics 2.0). A GDELT study of refugee coverage found "that while the tone of news is always negative,
this negativity reflects both empathy and sorrow for refugees as well as anti-migrant sentiment." [V]
([GDELT blog](https://blog.gdeltproject.org/an-analysis-of-global-news-coverage-of-refugees-using-a-big-data-approach/)).
A sympathetic report on an earthquake is full of *killed*, *destroyed* and *victims*. Low tone on disaster
days says the news was about disaster, not that the world dislikes Indonesia. This is the reason question 4
must separate topic from wording, and it limits what any tone result can claim: "how the coverage is
worded", never "what the world thinks of Indonesia".

### 1.5 Separating what is covered from how it is covered

The standard tool is the Kitagawa (1955) decomposition of a difference between two averages into a
composition part and a rate part, described in the US Census Bureau's manual: with two groups and two
factors "this problem can be easily resolved by using, for each factor, its average over the two
populations as the standard (Kitagawa, 1955)." [V] The manual quotes Kitagawa on why: "'changes in rates
and composition are seldom independent—rather, a change in one is likely to affect the other." [V]
([Das Gupta 1993, Census P23-186](https://www2.census.gov/library/publications/1993/demographics/p23-186.pdf)).
Applied to tone: group A (foreign coverage of Indonesia) and yardstick B, topic classes k, shares w and
mean tones t:

- gap = T_A − T_B
- composition part ("its bad days") = Σ_k (w_Ak − w_Bk) · (t_Ak + t_Bk)/2
- within-topic part ("a bad light") = Σ_k (t_Ak − t_Bk) · (w_Ak + w_Bk)/2
- the two parts add up to the gap exactly, with no leftover term.

The same idea read as reweighting: the within part is what the gap would be if both groups had the same
(average) topic mix; the composition part is what the topic mix alone contributes. Direct standardisation
(Indonesia's within-topic tones applied to the yardstick's mix) answers the same question, but its split
changes with the group chosen as the standard, or leaves an interaction term, depending on how it is
written; Kitagawa's average weights make the split symmetric with no interaction term.

The old case's `attribution.py` already used the same family (the Griliches–Regev split of a tone change
into within-outlet, between-outlet and turnover parts), so the code pattern exists.

On why the world covers some countries' disasters: a GDELT study of disaster coverage found "The political
stability is negatively correlated with global news coverage. In other words, disasters happening in
politically unstable countries receive more global attention." [V] ([Kwak & An 2014, arXiv 1410.3710](https://arxiv.org/pdf/1410.3710)).
We found no published study that splits a country's foreign-coverage tone into topic mix and within-topic
wording; question 4 would be new work.

### 1.6 Machine translation and word-list sentiment

- Translation tends to flatten sentiment: "translation (both manual and automatic) introduces marked
  changes in sentiment carried by the text; positive and negative texts can often be translated into texts
  that are neutral." [V] and "translated texts tend to lose some of the sentiment information and there is a
  relatively higher percentage of neutral instances in the translated text than in the original text." [V]
  Yet "we show that sentiment analysis of English translations of Arabic texts produces competitive
  results, w.r.t. Arabic sentiment analysis." [V] The authors warn: "The inferences drawn from these
  experiments do not necessarily apply to language pairs other than Arabic–English." [V]
  ([Mohammad, Salameh & Kiritchenko, JAIR 2016](https://www.saifmohammad.com/WebDocs/arabicSA-JAIR.pdf)).
- For word counts in general, translation works: "We conclude that Google Translate is a useful tool for
  comparative researchers when using bag-of-words text models." [V] But for sentiment words: "Some words may
  be translated in such a way that they lack emotional content, while other words may gain emotional
  content in translation." [V] and "Then again, we do not quite know whether these translation issues are
  random or not." [V] ([de Vries, Schoonvelde & Schumacher 2018](https://pure.uva.nl/ws/files/62677667/no_longer_lost_in_translation_evidence_that_google_translate_works_for_comparative_bag_of_words_text_applications.pdf)).
- LIWC on UN documents: "Overall, the LIWC indices proved relatively stable across machine and human
  translated sentences." [V] "We find that while there are statistically significant differences between the
  original and translated documents, the effect sizes are relatively small, especially when looking at
  psychological processes." [V] ([Windsor, Cupit & Windsor 2019](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0224425&type=printable)).
- Trained classifiers recover better than word lists: "Our extensive evaluation scenarios show that SMT
  systems are mature enough to be reliably employed to obtain training data for languages other than English
  and that sentiment analysis systems can obtain comparable performances to the one obtained for
  English." [V] ([Balahur & Turchi 2012](https://aclanthology.org/W12-3709.pdf)). On news sentences in eight
  European languages, "The latter shows that machine translations can successfully replace manual ones, and
  that performance for all included languages can match that of English by automatically translating test
  examples." [V] ([MAD-TSC, ACL 2023](https://aclanthology.org/2023.acl-long.461.pdf)).
- English word lists applied to machine-translated Dutch headlines did poorly: "the bottom half of Table 2
  shows the performance of Dutch dictionaries and English dictionaries applied to machine translated texts.
  These methods perform worse than the machine learning results and much worse than manual annotation." [V]
  (van Atteveldt et al. 2021).
- None of these studies covers Indonesian, and none covers GDELT's own translation engines. Our searches
  found no published test of translation effects on Indonesian news sentiment.

Consequence for question 5: comparing translated Indonesian-language articles with native English
articles mixes two differences: who wrote it, and whether it went through translation. Translation alone
could make the Indonesian side look calmer (closer to zero) than it is.

### 1.7 How the old case split foreign from Indonesian publishers, and why G-D4 never ran

**The split** (`cases/global-narrative/pipeline/attribution.py`, results in `web/src/data/attribution.json`):

- Unit: event rows from the raw event feed, each carrying its source domain and the event-level AvgTone
  (first report only, see 1.1). Sub-domains were collapsed to the site (`en.tempo.co` became `tempo.co`).
- Indonesian = a hand-curated list of 98 sites, or any domain ending in `.id`: "A site NOT on this list is
  Indonesian only if it ends in `.id`." [V] The list covered 68.4% of rows.
- Foreign outlets writing in Indonesian were kept foreign: "owned and edited abroad — kept OUT of the
  Indonesian set on purpose." [V] (voaindonesia.com, mongabay.co.id, benarnews.org, dw.com, bbc.com,
  rfa.org, ucanews.com).
- Everything else was foreign, including aggregators (msn.com is in the top 25 sites).
- The record shows how language is tangled in: tempo.co has `trans_share` 0.5461 and antaranews.com
  0.6525 (so about 45% and 35% of their rows came from the English feed: Tempo English and Antara
  English), while thejakartapost.com has 0.0. Overall, 65.86% of kept event rows came from the
  translation feed.
- The old plain page compared yearly mean tone by origin from this split. That comparison is not like for
  like (mostly translated versus mostly native English; event-level first-report tone; editions merged
  under one site), and the new case should not reuse it.

**Why G-D4 never ran:**

- The spec defined G-D4 as a disclosure, not a test: "Foreign-vs-domestic and translated-vs-English shares
  are surfaced" [V] (`docs/spec-global-narrative.html`).
- The code passed it only if the API's foreign share existed: `verdict = "PASS" if
  out.get("api_foreign_share_mean") is not None else "PENDING"` [V] (`pipeline/validate.py`), built from the
  queries `"indonesia_foreign":  ("Indonesia -sourcecountry:ID", ["TimelineVol", "TimelineTone"]),` [V]
  and its domestic twin (`pipeline/config.py`).
- The API refused them: "Any multi-keyword or negation query runs >100 s server-side, has its connection
  reset, and puts the calling IP in a several-minute penalty box" [V] (case README). The per-year retry
  never completed, so "`tone.json`'s `foreign_tone` and `domestic_tone`: 3,529 nulls each." [V]
  (`pipeline/plain_extract.py`). The plain page says: "The split between what Indonesia's own press writes
  and what the rest of the world's press writes was never computed, because GDELT's API never returned it,
  so this check reports and decides nothing." [V] and "The two daily series it needs are empty on all
  3,529 days" [V] (`web/src/data/plain.json`).
- Today the API is stricter still: our second call, 22 seconds after the first, was refused with HTTP 429
  (see "Seen").

### 1.8 Indonesian outlets that publish in English

Checked from each site's own front page (saved copies): The Jakarta Post ("<title>The Jakarta Post:
Indonesia &amp; World Breaking News | The Jakarta Post" [V], `lang="en"`), Jakarta Globe ("<title>Jakarta
Globe - breaking news today | Your City, Your World, Your Indonesia" [V]), Tempo English ("<title>Tempo.co
English - En.tempo.co" [V]), Kontan English ("<title>english - KONTAN" [V]), Indonesia Business Post
("<title>Indonesia Business Post" [V]) and RRI's English service at voinews.id ("<title>RRI Digital" [V],
`lang="en"`, with a channel button labelled "Voice of Indonesia" [V]). Antara's English service (en.antaranews.com) is the largest by the old records but was not
fetched (its terms forbid it); the old code marks Antara as the state wire: `STATE_SITES =
{"antaranews.com", "rri.co.id"}   # ANTARA (state wire) + RRI (state radio)` [V]. Indonesia Expat
(indonesiaexpat.id, `lang="en-GB"`) is an expatriate magazine ("<title>Indonesia Expat | Indonesia&#039;s
largest expatriate readership" [V]); en.republika.co.id declares `lang="id"`; katadata.co.id/en returned
404; voi.id/en blocked the request.

Are they in GDELT? Our API probe for English-language Indonesian outlets was refused (see "Seen"). The old
case's records give indirect evidence: its list of Indonesian sites was "Curated from the 400 busiest
domains in" [V] the 2017–2026 event archive and includes thejakartapost.com, `"radarsemarang.com",
"jakartaglobe.id", "voi.co.id",` [V] and `"inilahkoran.com", "nowjakarta.co.id",` [V]; Tempo and Antara
carried English-feed rows (1.7). So The Jakarta Post, Jakarta Globe, Tempo English and Antara English did
appear in GDELT's event feed. (voi.co.id is offline today; we could not confirm what it was.) Their DOC API
`sourcecountry` and `sourcelang` labels, and whether voinews.id appears at all, still need one check (C5-2).

A caution on what these outlets are: "Global news databases like NewsBank's Access World News emphasize
English–language 'international' editions of foreign media, intended for a foreign audience" [V]
(Culturomics 2.0). Indonesia's English-language press writes for foreigners, diplomats, investors and an
English-reading elite. A same-language comparison is fair on language, but its domestic side is a
particular slice of "our own press", and Antara English is a state wire.

### 1.9 Outside yardsticks of how other countries' people see Indonesia

| Source | What it measures | Indonesia | Years | Licence / use |
|---|---|---|---|---|
| Lowy Institute Poll, feelings thermometer | Australians' warmth toward countries, 0–100° | 55° (2026), 56° (2025), 57° (2023); +7° since 2006 | thermometer since 2006 (which years include Indonesia not checked) | © Lowy; personal non-commercial viewing; reproduction needs permission; cite figures with attribution |
| ISEAS State of Southeast Asia | ASEAN opinion-makers' choice of member states' contribution to regional peace and development | 41.0%, second after Singapore (2025) | yearly; 2025 was the seventh edition | "All rights reserved"; cite |
| Anholt–Ipsos Nation Brands Index | world image, 60 nations rated by 20 panel countries | 45th (2022), 44th (2023) of 60; 40th of 50 (2016, via the Cabinet Secretariat) | yearly since 2008 | proprietary; press decks only |
| Brand Finance Global Soft Power Index | 55-metric index, 193 nations | 45th, 42.0/100 (2026); 45th, 42.9 (2025) | 2025 and 2026 cited here | © Brand Finance; press images usable with attribution |
| Pew Research Center | other publics' views of countries | not rated (Indonesians are respondents only) | 2015 Asia-Pacific report, with 2014 comparisons | quote with attribution; survey data licensed as excerpts only |
| BBC World Service / GlobeScan | influence of countries, mainly positive or negative | not rated (Indonesia is a respondent country) | BBC poll since 2005; GlobeScan report 2026 (fieldwork 2025) | © GlobeScan |

Quotes:

- Lowy 2026: "In Southeast Asia, Australians expressed moderate levels of warmth towards the Philippines
  (58°) and Indonesia (55°)." [V] Scale: "the 'feelings thermometer' has measured Australians' warmth
  towards other countries and territories on a scale of 0° (coldest feelings) to 100° (warmest feelings),
  with each score being the mean of results produced by the polled sample." [V] Wording changed: "In 2006,
  this question asked respondents about their feelings towards 'countries and peoples'. From 2007 to 2018,
  this question asked respondents about their feelings towards 'countries'." [V] The page offers "Download
  CSV" [V] ([Lowy 2026 chart](https://poll.lowyinstitute.org/charts/feelings-towards-other-nations/2026/)).
  2025: "Feelings remain steady towards Indonesia (56°)" [V] ([Lowy 2025](https://www.lowyinstitute.org/publications/2025-lowy-institute-poll/feelings-thermometer)).
  2023: "Feelings towards Indonesia (57°) have warmed incrementally over time, edging up seven degrees since
  the thermometer began in 2006." [V] ([Lowy 2023](https://www.lowyinstitute.org/publications/2023-lowy-institute-poll/feelings-thermometer)).
  Terms: "You may download and view content or print a copy of material on this Site for personal,
  non-commercial use provided you do not modify the content in any way (including any copyright
  notice)." [V] and "If permission to reproduce any part of this Site is given, you must acknowledge the
  Lowy Institute as the source." [V] ([Lowy terms](https://www.lowyinstitute.org/terms-use)).
- ISEAS 2025: "For the second year in a row, Singapore (64.4%) and Indonesia (41.0%) continue to be
  acknowledged as the region's leading contributors to regional peace and development by ASEAN-10
  respondents." [V] The figure includes Indonesians rating themselves: "Indonesia is Indonesians' top choice
  (77.8%)" [V]. The sample is elite by design: "The objective of The State of Southeast Asia survey is to
  present a snapshot of the prevailing attitudes among those in a position to inform or influence policy on
  regional issues." [V]; "A total of 2,023 respondents from ten ASEAN member states and Timor-Leste took part
  in the survey." [V]; "The State of Southeast Asia survey, now in its seventh year" [V]; "All rights
  reserved." [V] Other country questions group the region as one option,
  for example "Q43 If I had a choice, I would like to live or work in this country:" [V] offers "An ASEAN
  member state" rather than Indonesia ([ISEAS 2025](https://www.iseas.edu.sg/wp-content/uploads/2025/03/The-State-of-SEA-2025-1.pdf)).
- Nation Brands Index 2023 deck: the rank table row reads "Mexico 45 44 Indonesia" [V] under the header
  "Rank Rank Nation Rank Rank Nation" [V] (2022 rank, 2023 rank, nation). Method: "Conducted annually with
  Ipsos beginning in Spring 2008" [V]; "NBI measures the global perception for each of 60 nations." [V] "In each panel country, any 10 of the 60 nations were randomly
  assigned to respondents, each of whom rated each nation." [V] The 20 panel countries include "Asia-Pacific
  Japan, China, India, South Korea, Australia" [V] (no Southeast Asian panel). Rights: "may not be disclosed
  or reproduced without the prior written" [V] consent of Ipsos ([NBI 2023 deck](https://www.ipsos.com/sites/default/files/ct/news/documents/2023-10/NBI_2023_Press_Release_Supplemental_Deck_WEB.pdf)).
  2016: "Temuan Anholt-GFK Roper Nation Brand Index 2016 menyebutkan, ranking Indonesia di posisi ke-40 dari
  50 negara" [V] ([Sekretariat Kabinet](https://setkab.go.id/riset-citra-bangsa-keberagaman-modal-kuat-indonesia-untuk-maju/)).
- Brand Finance: "Indonesia ranks 45th globally in the Global Soft Power Index (GSPI) 2026 with a score of
  42.0/100, retaining its position from 2025" [V]; "While its overall score is marginally down from
  42.9/100 in 2025, Indonesia maintained its 45th global rank" [V]; "Brand Finance publishes the Global Soft
  Power Index based on a survey of more than 150,000 respondents from over 100 countries to gather data on
  global perceptions of all 193 member states of the United Nations." [V]; "Each nation is scored across 55
  different metrics to arrive at an overall score out of 100 and ranked in order from 1st to 193rd." [V];
  "These images may be downloaded and used for publication. Please attribute to Brand Finance." [V];
  "Copyright © 2026 Brand Finance. All rights reserved." [V] ([Brand Finance](https://brandfinance.com/press-releases/brand-finance-global-soft-power-index-2026-indonesia-retains-45th-rank-as-international-visibility-rises)).
- Pew 2015 reports Indonesians as respondents ("About seven-in-ten Indonesians (71%) agree." [V], on Japan)
  and rates views of Japan, India and South Korea, plus confidence in the leaders of China, Japan and India
  ("Roughly half of those surveyed have a favorable view of India (median of 51% not including
  Indians)." [V]); the saved summary mentions Indonesia twice, both times as respondents, and reports no
  one's view of Indonesia
  ([Pew 2015](https://www.pewresearch.org/global/2015/09/02/how-asia-pacific-publics-see-each-other-and-their-national-leaders/)).
  Pew's survey datasets come under a separate licence: "any reproduction, display, distribution, broadcast,
  transmission, or publication of the Data is limited to excerpts and may not be reproduced, displayed,
  distributed, broadcast, transmitted, or published in full or substantially in full" [V]
  ([Pew terms](https://www.pewresearch.org/about/terms-and-conditions/)). We downloaded none.
- BBC/GlobeScan: the poll "asked a total of 28,619 people to rate the influence in the world of 16 major
  nations, plus the European Union." [V] (2011) and "has been tracking opinions about country influence in
  the world since 2005." [V] ([BBC 2011 release](https://globescan.com/wp-content/uploads/2011/03/bbc2011_countries_global_rls.pdf)).
  Its 2026 successor asks "Please indicate if you think each of the following countries is having a mainly
  positive or mainly negative influence in the world." [V] ("Average of 33 Countries, 2025" [V]); Indonesia
  appears only in the list of respondent countries kept for tracking ("For tracking purposes, only the
  following data are included: Australia, Brazil, Canada, China, France, Germany, India, Indonesia, Kenya,
  Mexico, Nigeria, Spain, Türkiye, United Kingdom, United States" [V]). The saved report has 17 country
  pages headed like "Impressions of Brazil's Influence" [V]; none is for Indonesia
  ([GlobeScan 2026](https://globescan.wpenginepowered.com/wp-content/uploads/2026/02/GlobeScan-Global-Influence-of-Countries-Feb-19.pdf)).

What they allow: only Australia (Lowy) gives a public, long, country-specific series to set beside one
country's press tone. ISEAS gives a per-country breakdown for Southeast Asian elites, on contribution, not
warmth. The two world indexes are composites of many attributes and are proprietary in detail. None of
them measures the press. They can be shown beside our results as context; none can serve as a pass mark.

## 2. The data

| Source | Coverage | Access and limits | Licence | Serves |
|---|---|---|---|---|
| GDELT DOC 2.0 API | articles from 2017-01-01; 65 translated languages | keyless; TimelineTone, TimelineVolRaw, ToneChart, ArtList (≤ 250 per call); refusals at 22 s spacing today; long negation queries refused in 2026-08 | GDELT terms (below) | Q4, Q5, Q6 group means; headlines |
| GDELT raw GKG files (15 min) | per article: tone block, GCAM (incl. the Indonesian Hedonometer), source language, themes, places, authors; titles from 22 Sep 2019 | bulk download; now 3.7 MB (English) and 8.2 MB (translated) per 15 minutes; the old spec: "7.1 TB decade — NOT bulk-downloaded." [V], so only a sample (one 15-minute slot a day per feed is roughly 50–100 GB over the decade, our estimate) | GDELT terms | article-level checks, Q4 topic classes, Q5 outlets |
| GDELT mentions files | per article: MentionDocTone, translation info, article URL | small files (79 KB and 53 KB now); only articles that yielded an event | GDELT terms | matched-event comparison (Q5 option) |
| GDELT GEG-GCNLAPI | Google neural sentiment for a random sample of English articles, July 2016 to Oct 2019, with gaps | 15-minute JSON files; one 2019 file found (850 KB), the two 2018 files we tried not found | GDELT terms | independent check for English, 2017–2019 only |
| Open sentiment models (Hugging Face) | see table 2.2 | model download on the VM only | per model | second measure |
| Outside yardsticks | see 1.9 | web pages and PDFs | copyrighted; cite only | Q6 context |

**GDELT's terms.** "all datasets released by the GDELT Project are available for unlimited and
unrestricted use for any academic, commercial, or governmental use of any kind without fee." [V] and "any
use or redistribution of the data must include a citation to the GDELT Project and a link to this website
(https://www.gdeltproject.org/)." [V] ([GDELT terms](https://www.gdeltproject.org/about.html)). We may
compute from GDELT, quote it and republish derived series. Headlines and article text belong to their
publishers: show a few headlines as examples, publish scores rather than the headline corpus.

**GKG titles and authors.** "As of today the GKG 2.0 now includes the page title for all articles
processed after noon EST today in the XMLExtras field in a new <PAGE_TITLE></PAGE_TITLE> block" [V], dated
"September 22, 2019" [V] ([GDELT blog](https://blog.gdeltproject.org/?p=7791)). Authors since
"April 22, 2016" [V]: "GDELT now attempts to determine the author of each news article, which it currently
is able to extract for 53% of articles." [V] ([GDELT blog](https://blog.gdeltproject.org/?p=3176)).
Authors help spot wire copy (Reuters, AFP, AP, Antara bylines).

**GEG-GCNLAPI.** "The GEG-GCNLAPI dataset has been created by processing a random sample of around 100,000
English language online news articles each day over the past three years from around the world through the
Cloud Natural Language API." [V] "Sentiment is also available for each article, offering three sentiment
values: polarity, magnitude and score." [V] "The dataset is structured as a set of UTF8 newline-delimited
JSON files at 15-minute resolution from July 17, 2016 through October 4, 2019" [V] and "Due to the
dataset's experimental nature, there are some gaps with no records for brief spans of time over the three
years." [V] ([GEG announcement](https://blog.gdeltproject.org/?p=7992)). Useful as a free neural second
opinion for English articles in the first 33 months of the window, joined to GKG tone by URL.

**How GDELT places an outlet in a country.** GDELT says that "historically, in creating its English and
Multilingual geographic news outlet directories, GDELT relied on the strong geographic bias inherent in
journalism" [V] ([GDELT blog 2018](https://blog.gdeltproject.org/?p=4818)), that is, it took "the top
country most mentioned by each news outlet as an estimate of its likely country of origin." [V], which
"sidesteps the complexities of 'news outlets in exile' that are an important independent source in some
countries and regional news outlets, assigning each to the country they prioritize the most." [V]
([GDELT blog 2021](https://blog.gdeltproject.org/?p=14261)). If the DOC API's `sourcecountry` follows the
same directories (the posts do not say), a foreign outlet that writes mostly about Indonesia (Mongabay's
Indonesian site, for example) would be filed as Indonesian. For questions 5 and 6 the
publisher's country must come from an audited list, with GDELT's label checked against it.

### 2.1 Headlines for a second measure

- ArtList returns the title, URL, domain, language, source country and time; no tone. Titles are in the
  original language. One call returns at most 250 articles, so a census needs windows small enough to
  hold fewer than 250 matches; the smallest window is 15 minutes.
- GDELT tone for the same articles comes three ways: (a) the tone filters (`tone<-5`, `tone>5`) give
  known groups of strongly negative and strongly positive articles; (b) TimelineTone over the same
  15-minute windows gives the mean tone of exactly the articles whose headlines were collected; (c) from
  22 September 2019 the GKG sample gives tone and title in the same record.
- API budget: one month needs about 20 windows for a ~1,000-headline sample (at 20–70 matches per
  window, our estimate from the old case's daily volumes), so about 2,300 calls for 2017–2026, plus about
  500 for the targeted English-language domestic sample. At one call a minute that is two days of polite
  calls on the VM; at today's refusal rate it may be more. The GKG route avoids the API from late 2019.

### 2.2 Open sentiment models for headlines

Licences, languages and accuracy from each model's card (saved copies); sizes from the Hugging Face API
where it gave one, and for the two Cardiff XLM-R models from the XLM-R base size in clapAI's card
("XLM-roberta-base | 278M" [V]). "Indonesian" means listed in the card's languages.

| Model | Licence | Indonesian? | Size | Trained on | Published accuracy |
|---|---|---|---|---|---|
| clapAI/modernBERT-base-multilingual-sentiment | "license: apache-2.0" [V] | yes | 150M | its own multilingual set | "ModernBERT-base \| 150M \| 80.16" [V] (F1 on its own test set) |
| lxyuan/distilbert-base-multilingual-cased-sentiments-student | "license: apache-2.0" [V] | yes (also Malay) | 135M | labels from a zero-shot teacher, "Teacher model: MoritzLaurer/mDeBERTa-v3-base-mnli-xnli" [V] | "Agreement of student and teacher predictions: 88.29%" [V] (agreement with its teacher, not with people) |
| cardiffnlp/twitter-xlm-roberta-base-sentiment | none stated on the card | not fine-tuned on it | 278M | tweets: "The sentiment fine-tuning was done on 8 languages (Ar, En, Fr, De, Hi, It, Sp, Pt) but it can be used for more languages (see paper for details)." [V] | — |
| cardiffnlp/twitter-xlm-roberta-base-sentiment-multilingual | none stated on the card | not listed | 278M | multilingual tweets | macro F1 "value: 0.692628774202147" [V] |
| MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7 (zero-shot) | "license: mit" [V] | yes | 279M | NLI in 26 languages: "This multilingual model can perform natural language inference (NLI) on 100 languages and is therefore also suitable for multilingual zero-shot classification." [V] | NLI accuracy only; one pass per label, so 2–3 times slower |
| w11wo/indonesian-roberta-base-sentiment-classifier | "license: mit" [V] | Indonesian only | 124M | SmSA (reviews and comments) | "On the benchmark test set, the model achieved an accuracy of 93.2% and F1-macro of 91.02%." [V] |
| cardiffnlp/twitter-roberta-base-sentiment-latest | "license: cc-by-4.0" [V] | English only | not given | tweets | — |
| tabularisai/multilingual-sentiment-analysis | "license: cc-by-nc-4.0" [V] | Malay listed | 135M | "Trained exclusively on synthetic multilingual data generated by advanced LLMs" [V] | train-set figure only |

None was trained or tested on news headlines. The non-commercial licence of the last one fits
openstudy.id, which is non-commercial, but restricts reuse of anything derived; the two Cardiff XLM-R
models state no licence, which rules them out for publication until one is found.

### 2.3 Can the research VM run one?

The research VM is an AWS t3.medium (2 vCPU, 3.8 GB). Two facts from AWS: "1 CPU credit = 1 vCPU * 100%
utilization * 1 minute." [V], and the t3.medium row reads "t3.medium 24 576 2 20%**" [V] (credits earned
per hour, maximum balance, vCPUs, baseline per vCPU). In standard mode, "If there are no accrued credits
remaining, then the instance gradually comes down to baseline CPU utilization and cannot burst above
baseline until it accrues more credits." [V]; in unlimited mode, "If the average CPU usage over a 24-hour
period exceeds the baseline, the instance is billed for the additional usage at a flat additional rate per
vCPU-hour." [V] ([AWS](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-credits-baseline-concepts.html)).
The two vCPUs are two threads of one core: AWS's table of default CPU options lists the t3.medium as
"t3.medium 2 1 2 1 1, 2" [V] (default vCPUs, default cores, default threads per core, valid cores, valid
threads per core) ([AWS CPU options](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/cpu-options-supported-instances-values.html)).
For transformer inference "using the logical cores shouldn't bring us any performance benefit because both
logical cores (hardware threads) compete for the core's execution resources." [V]
([Hugging Face](https://huggingface.co/blog/bert-cpu-scaling-part-1)).

Our estimate (arithmetic, not a source): a base-size encoder (about 85 million non-embedding weights) needs
roughly 5 GFLOP for a 32-token headline; one modern core sustains a few tens of GFLOP/s in plain PyTorch,
so roughly 5–15 headlines a second, or 2–5 hours for 100,000 headlines; an 8-bit ONNX copy runs about twice
as fast; the 135M distilled model about twice as fast again. Memory is small: 278M weights in 32-bit are
1.1 GB, well inside 3.8 GB. One thread at full speed spends 60 credits an hour and earns 24, so a full
balance of 576 lasts about 16 hours, enough for one run. Zero-shot mDeBERTa (one pass per label) would
take 2–3 times longer. A 1,000-headline timing run on the VM decides. Nothing is downloaded on the laptop.

## 3. Proposed measures and candidate checks

### 3.1 Choices the spec must fix first

1. **The yardstick for question 4.** Proposed: foreign coverage of a fixed set of comparison countries,
   the same set question 1 uses for "a country our size"; second yardstick: Indonesia's own English-language
   press about Indonesia. A yardstick chosen after seeing results is worthless.
2. **Topic classes.** Use question 3's classes, made mutually exclusive by a priority order (for example:
   natural disaster and accident; crime, terror and conflict; protest and politics; economy and business;
   tourism, culture and sport; everything else). The same classes must serve questions 3, 4 and 5, so
   the three answers fit together.
3. **Language cells.** Compare tone only within one language. Cells for question 4 are topic × language
   group (English; Indonesian; Malay; Chinese; other translated). The within part is then like for like on
   both topic and language.
4. **Publisher country.** An audited list (ownership and newsroom location) for every outlet that carries
   at least 1% of either side's articles; GDELT's `sourcecountry` is checked against it, not trusted.
5. **The effect size that counts.** Proposed: 0.4 tone points, a tenth of the article-to-article spread
   (native English tone has a standard deviation of 3.891, see 1.3). Smaller differences are reported as
   "about the same".
6. **Uncertainty.** Articles from one outlet on one day are not independent. Intervals by bootstrap over
   outlet × month blocks, 95%.
7. **Selection.** Articles are selected by the same rule on both sides of every comparison (mention of
   "Indonesia" for the API route; an Indonesian location for the GKG route), with a check (C-I3) on what the
   rule does to domestic articles.

### 3.2 Question 4: bad light, or bad days?

**M4.1 Topic-adjusted tone gap.** For foreign coverage of Indonesia (A) and the yardstick (B), per year
and for the whole window: gap, composition part and within part, computed over topic × language cells
(1.5). Built from DOC API counts (TimelineVolRaw) and mean tones (TimelineTone) per cell. No negation
queries are needed: a mutually exclusive class is the difference between two nested OR queries (class 1;
class 1 or 2; …), and since a mean tone is a sum over a count, the tone of a difference of nested sets
(S2 inside S1) is exact: T(S1 − S2) = (N1·T1 − N2·T2)/(N1 − N2). Foreign = all − domestic, built the same
way. OR queries still have to run in yearly or monthly windows, as the old case found.

**M4.2 Day-weighted tone.** Mean tone with every day weighted equally, beside the usual article-weighted
mean. If coverage is dark mainly because a few disaster days carry most articles, the day-weighted mean
is much less negative than the article-weighted one. Also report tone on ordinary days (no spike above
1.5 times the trailing 28-day median of volume, the old case's spike rule).

| Check | Rule | Reason for the mark | Fails or undecidable when |
|---|---|---|---|
| C4-1 Decomposition closes | gap − (composition + within) < 0.001 points | arithmetic guard on the code | any cell missing a count |
| C4-2 Classes find the anchors | each class's share rises at least 3 times its trailing 28-day median on its anchors (disaster: Palu 2018-09-28, Anak Krakatau 2018-12-22; protest: 2019-05-22, 2025-08-28; election: 2024-02-14) | the old case's whole-country attention test used `ATTENTION_RATIO = 1.5` [V]; a class built for the event should spike at least twice as hard | a class misses an anchor: rewrite the class, then re-run C4-2 before any tone is computed |
| C4-3 Subtraction is exact | where a direct query also succeeds (a short window), derived and direct counts agree within 1% and tones within 0.05 points | proves the nested-OR trick before it is used | the API refuses every direct query in the test windows (undecidable) |
| C4-4 Verdict | gap ≥ −0.4: "no darker than the yardstick". Gap < −0.4 and within part > −0.4: "mostly its bad days". Within part ≤ −0.4 with its 95% interval below zero: "a bad light, beyond its bad days". Otherwise "mixed" | 0.4 points is the agreed effect size (3.1.5) | fewer than 1,500 articles on either side in a year (that year undecidable) |
| C4-5 Two yardsticks | C4-4 must give the same verdict with both yardsticks to be stated plainly; otherwise the page says the answer depends on the yardstick | a verdict that flips with the yardstick is a property of the yardstick | — |
| C4-6 Second instrument | the headline model (3.5) agrees on the sign of the within part | protects against the unknown word list | model fails C2-1, then C4-6 is undecidable and the verdict carries that note |

Why 1,500: with a spread of 3.9 points, telling apart two means 0.4 points apart (5% two-sided, 80% power)
needs about 1,500 independent articles per side; clustering by outlet raises this, which is why intervals
use outlet × month blocks.

### 3.3 Question 5: is the foreign press harsher, like for like?

**M5.1 English pair (primary).** Indonesian outlets writing in English against foreign outlets writing in
English, both about Indonesia, both scored on the original English text. Within-topic part of the gap as
in M4.1 (topic cells only; one language). Domestic side from the audited list (1.8 and "Seen"); results
also shown without Antara English and RRI's English service, the two state outlets.

**M5.2 Indonesian pair (secondary).** Foreign outlets writing in Indonesian (BBC News Indonesia, VOA
Indonesia, DW Indonesia, Mongabay Indonesia, BenarNews and others on the audited list) against domestic
Indonesian-language outlets. Both sides pass through the same translation, so translation affects both
alike. The foreign side is small and specialised (environment, rights, international broadcasters), so
topic adjustment matters even more.

**M5.3 Same-event comparison (option).** From the mentions files: for events reported by both a foreign and
a domestic English-language outlet, compare MentionDocTone within the event. This fixes the story, not
just the topic. It needs the mentions files joined to the old case's Indonesia event rows (archived on
GCS) and costs a download pass on the VM.

**M5.4 Cross-language view (report only).** Any comparison across languages uses standardised differences
(the gap divided by the spread within that language), because a translation that flattens tone shrinks
both the gap and the spread.

| Check | Rule | Reason | Fails or undecidable when |
|---|---|---|---|
| C5-1 Enough English domestic text | each period has at least 1,500 domestic English articles from at least three outlets | 3.2 power reason; three outlets so one newsroom's style cannot decide | fewer: that period undecidable |
| C5-2 Publisher country audited | GDELT's `sourcecountry` agrees with the audited list for at least 95% of article volume on both sides; the audited list decides | GDELT files outlets by the country they mention most (2.0) | — |
| C5-3 Wire copy | headlines appearing on both sides (same text after normalising) and wire bylines (GKG authors, from 2016) are removed; if they were more than 20% of either side, results are shown with and without them | a Reuters story on a Jakarta site is not Indonesian writing | — |
| C5-4 Verdict | within-topic gap (foreign − domestic) ≤ −0.4 with 95% interval below zero: "harsher"; interval inside ±0.4: "about the same"; otherwise "cannot tell" | agreed effect size | C5-1 fails in most years |
| C5-5 Second instrument | the headline model gives the same sign for the English pair | the word list is unknown | model fails C2-1 |
| C5-6 State outlets | C5-4's verdict holds without Antara English and RRI English | the domestic English side may be mostly a state wire (state wire and state radio were 10.3% of all kept rows in the old event layer) | — |

### 3.4 Question 6: who writes most warmly?

**M6.1 Baseline-adjusted warmth.** For each source country c: mean tone of c's articles about Indonesia
minus mean tone of c's articles about the comparison countries, in the same language and years, divided by
the spread of c's articles (a standardised difference). Topic-adjusted version: the within part of M4.1
with c's Indonesia coverage as A and c's comparison-country coverage as B. This removes each press's house
style and, in standardised form, most of the translation effect.

| Check | Rule | Reason | Fails or undecidable when |
|---|---|---|---|
| C6-1 Who is ranked | only countries with at least 1,500 Indonesia articles and 1,500 comparison articles in the window | 3.2 power reason | — |
| C6-2 Stable ranking | rank correlation of warmth between 2017–2021 and 2022–2026 at least 0.5 | a ranking that reshuffles between halves of the decade is not a property of the country's press | fewer than 8 ranked countries (undecidable) |
| C6-3 "Warmest" | a country is named warmest only if its interval does not overlap the second country's; otherwise the page names a top group | many countries, many chances for noise | — |
| C6-4 Outside yardsticks (report only) | Australia's warmth series beside Lowy's thermometer; ASEAN countries beside ISEAS 2025 by respondent country | too few years and different concepts for a pass mark | — |

The old case's source-country curve (TimelineSourceCountry) measured volume only; warmth needs one
TimelineTone call per country and period, positive filters only (`sourcecountry:XX`), which the API
accepts more readily than negations.

### 3.5 The second measure: a headline model

**Plan.** Sample about 100,000 headlines (2.1), score them with one open model chosen before any result,
and compare with GDELT's tone month by month and on known groups.

| Check | Rule | Reason | Fails or undecidable when |
|---|---|---|---|
| C2-1 Model validity on our headlines | 300 English and 300 Indonesian headlines from the sample, labelled positive / neutral / negative by people before scoring; the model's Krippendorff's α against the labels at least 0.5 | 0.5 is what deep learning reached on Dutch news headlines; the best word list reached 0.34 (1.3); 300 per language follows that study's gold standard size ("but to be conservative we decided to use 300 headlines." [V]) | labels unreliable: two coders' α below 0.7 means the labels, not the model, are the problem (undecidable) |
| C2-2 Model choice | among licence-clean candidates (2.2), the one with the highest α in C2-1; fixed in writing before C2-3 | a pre-stated rule leaves no room to pick the model that agrees with GDELT | — |
| C2-3 Monthly agreement | Spearman ρ between monthly GDELT tone and monthly mean headline sentiment for all Indonesia coverage at least 0.5; for month-to-month changes at least 0.3 | GDELT's own tone agreed with a neural model at 0.79 on days, all English news; headlines only, several languages and ~1,000 a month should still reach moderate agreement; changes guard against both series merely sharing a trend | fewer than 60 months with 500 or more headlines |
| C2-4 Known groups | the model separates GDELT's `tone<-5` headlines from `tone>5` headlines with AUC at least 0.70 (1 perfect, 0.5 chance) | extreme groups should separate easily; GDELT's polarity agreed with the neural model for just over 90% of non-neutral articles | fewer than 200 headlines in either group |
| C2-5 Same direction on every finding | for each tone difference used in a finding (C4-6, C5-5, C6), the model's difference has the same sign | a finding one instrument cannot see is reported as instrument-dependent | — |
| C2-6 Compute | the 1,000-headline timing run projects the full sample within 8 hours on one thread | stays inside one credit balance on the t3.medium | otherwise use the distilled model |

### 3.6 Instrument checks that protect every tone result

| Check | Rule | Reason |
|---|---|---|
| C-I1 Language mix | every tone trend is computed within language; if the all-language trend differs in sign from every within-language trend, it is not shown | GDELT's English monitoring shrank (627,593 monitored articles a day in 2017, 142,709 in 2026 in the old records; today's 15-minute English GKG file is 3.7 MB against 8.2 MB translated), and translated tone sits closer to zero |
| C-I2 Translation engine break | the gap between translated and English tone for the same query moves by less than 0.4 points between the 12 months before and after 13 January 2022; otherwise analyses that cross the date are split there | Translingual 2.0 went live that day and GDELT moved datasets module by module |
| C-I3 Keyword selection | report the share of each domestic English outlet's articles that mention "Indonesia"; if below half, repeat question 5 on the GKG sample selected by Indonesian locations | domestic outlets name the country less often than foreign ones, so the keyword picks a different kind of domestic story |
| C-I4 Outlet turnover | report the Griliches–Regev split (within outlet, between outlets, entry, exit) for any tone trend | only 2,998 of the 11,444 sites seen in 2017 were still present in 2026 in the old event layer |
| C-I5 Busy-day translation | on the 1% loudest days, the gap between translated and English tone may not differ from ordinary days by more than 0.4 points; otherwise question 4's disaster-day comparisons use English only | Translingual degraded quality under load |

### 3.7 Decisions for the owner

1. **Yardstick.** Which comparison countries serve questions 4 and 6 (proposal: question 1's set), and
   whether Indonesia's own English-language press is the second yardstick for question 4.
2. **Data route.** The DOC API alone (small in bytes, slow and often refused), or also a GKG sample on the
   VM (one 15-minute slot a day per feed, roughly 50–100 GB through the pipe, article tone with titles from
   September 2019), and optionally the mentions files for a same-event comparison (needs the old event rows
   restored from GCS).
3. **Labels.** Who labels the 600 validation headlines (C2-1), and whether a second coder is available;
   without one, the labels' own reliability cannot be checked.
4. **Marks.** Keep 0.4 tone points and 1,500 articles a side, or set other values, before any result.
5. **Licences.** Use only Apache, MIT or CC BY models (proposal), leaving out the two Cardiff models with
   no stated licence and the CC BY-NC one.
6. **Outside yardsticks on the page.** Quoted and linked as context only; their charts and tables cannot be
   republished.
7. **The old tone-by-origin comparison.** Proposal: retire it, for the reasons in 1.7.

## 4. Risks and traps

- **Tone is wording, not opinion.** Disaster vocabulary is negative even in sympathetic reports (1.4). No
  page may say "the world dislikes" or "the world likes" from tone.
- **An unpublished, unaudited word list.** We cannot inspect it, see whether it changed, or know how it
  treats negation; the codebook even mislabels the negative score. Only agreement with a second instrument
  can support a finding.
- **Translation.** It flattens sentiment (Mohammad et al.), degraded under load (Translingual 1.0), used
  no high-quality model for Indonesian (2015 list), and changed engine in 2022. Nothing published tests
  Indonesian. Every comparison stays within one language.
- **Language is not country, and country is not ownership.** `sourcelang` is the article's language;
  `sourcecountry` is GDELT's estimate from what an outlet covers; ownership and audience are something else
  again (BBC Indonesia inside bbc.com, Mongabay's Indonesian site, an expatriate magazine). The old rule
  "any `.id` domain is Indonesian" misfiles foreign outlets on `.id` domains; the old code had to list
  them by hand: `FOREIGN_IN_ID_LANG = {"voaindonesia.com", "mongabay.co.id", "benarnews.org", "dw.com",` [V].
- **Editions hidden inside one site.** Collapsing `en.tempo.co` into `tempo.co` merged an English and an
  Indonesian newsroom; the new case keeps full host names.
- **Wire copy and aggregators.** Foreign sites republish Antara and Indonesian sites republish Reuters and
  AFP; msn.com was among the old top 25 sites. Without removal, "foreign" and "domestic" overlap.
- **State outlets.** Antara (state wire) and RRI (state radio) carried 10.3% of the old kept rows; on the
  English domestic side their weight may be far larger.
- **First-report tone.** The event table's AvgTone describes only the first article to report an event;
  outlet comparisons must use article tone (GKG, mentions, or the DOC API).
- **Source pool drift.** About a quarter of the 2017 sites were still present in 2026; any trend can be a
  change in who is monitored.
- **Shrinking English feed.** In late 2026 the English 15-minute files are much smaller than the translated
  ones; English-only analyses will have far fewer recent articles, and all-language trends shift toward
  translated text.
- **Keyword selection.** "Indonesia" selects different domestic and foreign stories (C-I3).
- **API access.** Refused at 22 seconds today; negation and long multi-term queries refused in August.
  Budget days of calls on the VM, cache everything, and prefer positive filters and subtraction.
- **Headlines are not articles.** A headline model and GDELT's body tone measure different text;
  agreement is expected on averages and direction, not on single articles.
- **Model domain shift and licences.** No candidate model was trained on news; two popular ones state no
  licence. Validate on our own headlines (C2-1) and pick by a written rule (C2-2).
- **Burstable VM.** The t3.medium's CPU credits limit long runs; a multi-threaded job on two vCPUs gains
  little and drains credits faster.
- **Outside yardsticks are not the same thing.** Lowy measures Australian adults' feelings; ISEAS asks
  policy elites, including Indonesians about themselves; NBI and Brand Finance are composite indexes with
  proprietary detail; Lowy's question wording changed in 2007 and again after 2018. None measures the
  press.
- **Copyright.** GDELT data may be republished with citation; headlines, poll charts and index tables may
  not be republished wholesale. Cite figures, link sources, show few headlines.

## 5. Seen

Every call made by this track to learn the shape of the data. No call measured anything about Indonesia's
tone, share or coverage.

**GDELT DOC 2.0 API** (api.gdeltproject.org; one client, spaced, stopped at the first refusal; log in
`probes/api/LOG.tsv`):

- 06:50:41 UTC, `query=chess mode=artlist maxrecords=10 sort=datedesc`, 2026-10-27 00:00–06:00 UTC: HTTP 200
  after 17.0 s, 1,650 bytes. Four articles: three Chinese, one Spanish (source countries China and
  Argentina), all seen at 05:15 UTC. Fields: `url`, `url_mobile`, `title`, `seendate`, `socialimage`,
  `domain`, `language`, `sourcecountry`. No tone field. Titles are in the original language; the Chinese
  titles do not contain the word "chess", so the keyword matched the machine translation. No English
  article matched in that window.
- 06:51:03 UTC, `query=chess mode=timelinetone`, one day (2026-10-26): HTTP 429 after 11.7 s, body "Please
  limit requests to one every 5 seconds or contact [address] for larger queries." Stopped.
- 06:57:04 UTC, `query=sourcecountry:indonesia sourcelang:english mode=artlist maxrecords=250`, one day
  (2026-10-27): HTTP 429 after 11.6 s, same body. Stopped for good.
- Not run, to avoid deepening the shared refusal: ToneChart on "chess" (output shape), TimelineTone on
  "chess", the same English-outlet list for 2017-03-01 (archive drift), and foreign outlets writing in
  Indonesian (`sourcelang:indonesian -sourcecountry:indonesia`). The spec's first API run should make
  these four calls before anything else.
- Across both tracks that called the API from this laptop on 29 October, 2 of 15 calls between 06:27 and
  07:00 UTC succeeded (our 3; the gdelt track's 12, read from its log). Refusals came even six minutes after
  the previous call.

**GDELT static files** (data.gdeltproject.org, HEAD or small GET):

- GEG-GCNLAPI files for 2018-01-15 12:00 and 12:15, 2021-01-15, 2024-01-15 and 2026-01-15: 404 (not
  found). 2019-09-15 00:00: 200, 850,329 bytes. So the neural sentiment files exist for late 2019 (with
  gaps or another naming earlier), and we found none after 2019.
- `lastupdate.txt` and `lastupdate-translation.txt` (2026-10-29 06:45 and 06:30 UTC batches): English export
  64,460 bytes, mentions 78,842, GKG 3,706,225; translated export 48,030, mentions 53,451, GKG 8,231,743.

**Hugging Face API** (huggingface.co/api/models, 11 metadata calls, and 11 model cards, no weights):
licences, languages, sizes and download counts as in table 2.2. Card metadata had no licence for both
Cardiff XLM-R models, mdhugol/indonesia-bert-sentiment-classification and siebert/sentiment-roberta-large-english.

**Outlet front pages** (13 GET requests, saved): `lang` and `<title>` as in 1.8. voi.co.id and
katadata.co.id/en returned 404; voi.id/en returned 403 (bot check).

**Other tracks' log (read only):** the gdelt track's calls on 2026-10-29 from 06:27 to 07:00 UTC, spaced
12 seconds to 11 minutes apart, were refused with HTTP 429 after the first, with the same message.

**Quote check** (29 October 2026, scripts in the scratch folder): `check_report_quotes.py` pulled 185
[V]-tagged quotes out of this report and found all 185 in saved copies (typography and line breaks
normalised); `check_quotes.py` found all 189 quotes of the quote list `quotes.json`, each in its named file;
`check_records.py` confirmed 15 of 15 values taken from the old case's records. No [F], [S] or [T] quote is
used.
