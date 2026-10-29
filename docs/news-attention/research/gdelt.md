# Research track "gdelt": the news archive (questions 1, 2, 3 and 9)

29 October 2026. For the spec of "Does the world only notice Indonesia when disaster strikes?". Blind: nothing
below computes Indonesia's share, tone, topic mix or any trend. The only GDELT API calls were shape probes on
an unrelated word ("chess") over short windows; all are listed in section 5. Quotes tagged [V] were copied from a
saved copy in the track's scratch folder (`…/scratchpad/news-research/gdelt/sources/<folder>/`) and confirmed by
`scripts/check_quotes.py`; [F] comes from a fetch summary, [S] from a search snippet, [T] from a headline only.

## The short answer

- GDELT's DOC 2.0 API can measure questions 1, 2, 3 and 9 as **shares of all monitored articles**, day by day,
  from 1 January 2017. One mode returns the raw count and the denominator together, so every share can be
  rebuilt and audited.
- The API is in poor health now. GDELT said in April 2026 that it must “shed requests under peak load”
  [V blog-spanner] and in June 2026 asked researchers to stop using the search APIs until a move to Spanner is
  finished. On 29 October only the first of fourteen probe calls from this laptop was answered, and that answer
  looked thin (two time steps for three days); every later call got HTTP 429, even 25 seconds apart and after
  a 31-minute rest. A spec that depends on the API needs a pull protocol that survives refusals,
  checks that catch partial answers and index changes, and a fallback (BigQuery GKG or the old archived event
  files) chosen in advance.
- The archive shrank about 4.4 times from 2017 to 2026 (the old case's own measure) and its make-up changed:
  GDELT changed crawlers (2018), moved to GDELT 3.0 with “a wealth of new outlets” [V blog-gdelt3-coming]
  (2020), rerouted around GDPR geofencing (2021) and launched a new translation system (2022) to which it began
  moving its datasets. Shares remove the change in size, not the change in make-up. The old case already found
  that Indonesia's own press grew as a part of the archive, so an all-press share partly measures the archive.
- The fix is to measure **foreign** attention (exclude the country's own press), to weight countries equally
  (Kwak and An's approach), and to require the same direction under several normalisations before calling a
  trend. For "a country our size", compare a panel fixed by rule (the next seven countries by population, the
  GDP neighbours, four ASEAN peers), count every country by its name alone with one place-inclusive variant,
  and drop or guard names that are also ordinary words (Turkey, New Mexico).
- Topic classes (question 3) can be built from GDELT's GKG themes through the API's `theme:` operator, but
  themes are keyword lists, they mark co-occurrence and not aboutness, the crisis lexicon was built for
  Twitter, and there is **no sport theme and almost nothing for culture**. Every class needs a hand-coded
  precision check before its share means anything.
- Much of questions 1 and 2 is **already seen**: the old case published Indonesia's all-press share by year, an
  equal-weight foreign median, its top 30 loudest days and keyword "theme" shares including nickel and the new
  capital (section 1.3). The new spec must list these and put its checks on what is new: foreign-only shares,
  comparison countries, validated topic classes, and before/after tests for nickel, BRICS and the capital.

## 1. What is known

### 1.1 What GDELT says about its own instrument

**Normalisation.** The basic timeline is a share, not a count: “the API does not return a raw count of matched
articles, but instead divides the number of matching articles by the total number of all articles monitored by
GDELT in each time step. Thus, the timeline reports volume as a percentage of all global coverage monitored by
GDELT.” [V doc2-api] The raw mode returns both parts: “it returns the actual number of distinct articles that
matched your query. In CSV and JSON output modes, an additional "norm" field is returned that records the total
number of all articles GDELT monitored during that time interval – NOTE that this norm field is NOT smoothed
when smoothing is enabled.” [V doc2-api] GDELT has long told users to normalise; of its event normalisation
files it says “This is important for normalization tasks, to compensate the exponential increase in the
availability of global news material over time.” [V gdelt-data-page] For GDELT 2.0 it publishes none: “you can
easily construct your own normalization files by performing a basic summation over the 15 minute update files.”
[V gdelt-data-page] The event codebook says the same of its count fields: “The total universe of source
documents and the density of events within them vary over time, so it is recommended that this field be
normalized by the average or other measure of the universe of events during the time period of interest.”
[V event-codebook-v2]

**What is searched.** Keyword search runs on English text and on machine translations: “GDELT monitors news
coverage from across the world, machine translates all of the coverage it sees in 65 of those languages into
English and then allows you to search those machine translations.” [V doc2-api] The 65 languages are “98.4% of
GDELT's daily non-English monitoring volume” [V doc2-api]. Native-language search was removed in January 2018:
“This latest update also removes the formerly depreciated native language search” [V blog-doc-geo-full-year].
Languages outside the 65 are invisible to every mode: “the GDELT APIs currently only search the 65 machine
translated languages supported by GDELT, so stories trending in unsupported languages will not be displayed in
this graph” [V doc2-api]. The saved language list has Indonesian and Malay but no Tagalog, Burmese, Khmer or
Lao (my reading of `lookup-languages/LOOKUP-LANGUAGES.TXT`).

**Translation quality varies with load.** GDELT built its translator to “dynamically modulate the quality of
translations to use less computational time during periods of high intake volume” [V blog-translingual], and
warns “As with all machine translation systems, you are bound to find numerous errors in its results”
[V blog-translingual]. In 2015 its best models covered only a few languages: “at present GDELT has access to
Moses models for Czech, Estonian, French, German, Russian, and Spanish.” [V blog-translingual] Indonesian was
not among them. A new system, Translingual 2.0, went live in January 2022, and GDELT said “we will be moving
each GDELT dataset over to this new infrastructure module by module” [V blog-p15129], without dates per
dataset. Loud news days are the days with the highest intake, so keyword recall in translated text may be
lowest exactly when question 2 looks.

**How a source gets its country.** GDELT does not place outlets by headquarters. It chose “an affinity-first
approach in which we assign outlets first to their TLD-specified country (excluding cases like ".co"), then to
their GKG-suggested primary country of focus, then finally to the country where they are incorporated or the
entity that controls their domain is registered” [V blog-mapping-the-media]. It admits “The resulting dataset
isn't perfect and you will still spot outliers” [V blog-mapping-the-media] and that “news outlets can change
domains over time, with their old domains being purchased and reused for other purposes.”
[V blog-mapping-the-media] The rule rests on home bias: “news outlets cover events physically proximate to them
far more often than they do events on the other side of the world.” [V blog-mapping-the-media] Consequence: an
outlet without a country domain that mostly writes about Indonesia is filed as Indonesian wherever it is run,
so "foreign" attention is undercounted by construction. The operator itself: “Searches for articles published
in outlets located in a particular country.” [V doc2-api] and “You can also use their 2-character FIPS country
code” [V doc2-api]. A 2024 study that used GDELT's source-country table says it works “using the primary
geographic focus of the outlet over the monitored time frame.” [V scirep-2024-news-spreading] and that it
“provides only an approximation of the geographic country of origin of news outlets.”
[V scirep-2024-news-spreading]

**Small media systems are thin.** “GDELT attempts to monitor as much media as possible in each country, but
smaller countries with less developed media systems will necessarily be less represented than larger countries
with massive local press output.” [V doc2-api]

**Changes to the archive, by date** (none of these posts gives the size of the effect):

| Date | What GDELT said | Saved copy |
|---|---|---|
| 16 Jul 2018 | New crawlers: “You may notice a slight decrease in the total number of daily articles processed by GDELT due to the GEN 3 extraction infrastructure's vastly enhanced capabilities for reasoning about the content of a page and thus its ability to discard contentless pages but also an increase in content from certain parts of the world” [V blog-gen3-crawlers] | blog-gen3-crawlers |
| 16 Sep 2018 | New default relevance sort for ArtList: “This is the default new relevance sorting mode for all searches of content published after 12:01AM September 16, 2018.” [V doc2-api] | doc2-api |
| 16 Nov 2020 | GDELT 3.0: “Your existing GDELT 2.0 workflows will see absolutely no difference other than a wealth of new outlets being monitored, minimal latency between article publication and monitoring and new supported languages.” [V blog-gdelt3-coming] | blog-gdelt3-coming |
| Mar–Apr 2021 | Crawlers rerouted after “a rise in non-transient errors like the HTTP 451 geofencing of EU member countries by a growing number of smaller US news outlets” [V blog-geo-routing]; “To date 575 domains have been given geographic routing assignments by the infrastructure” [V blog-http451] | blog-geo-routing, blog-http451 |
| 13 Jan 2022 | Translingual 2.0 online; datasets to move “module by module” [V blog-p15129] | blog-p15129 |
| 18 Apr 2026 | “we have reached the practical limits of our legacy Elasticsearch-based architecture.” [V blog-spanner] “The result has been an increasing need to shed requests under peak load, degrading both programmatic access and interactive user experience.” [V blog-spanner] The move to Spanner covers “the Online News Explorer, and ultimately our entire API stack” [V blog-spanner] | blog-spanner |
| 30 Jun 2026 | “our existing legacy search infrastructure is struggling to handle the ever-growing volume of searches.” [V blog-web-ngrams] “Researchers should try to switch their searches to use these ngram files instead of the search APIs for the time being until we have completed our migration to Spanner in order to preserve the limited capacity of our current legacy search infrastructure.” [V blog-web-ngrams] | blog-web-ngrams |

I found no GDELT statement that explains or sizes the fall in monitored articles from 2017 to 2026. The blog's
front page, RSS feed and first two archive pages on 29 October 2026 list only television, museum and
media-trend posts (saved in `blog-front`, `blog-feed`); none announces that the online-news API has moved to
Spanner yet.

GDELT's own wording on trends that might be the archive rather than the world, from its 40-year protest study:
“whether it reflects continued growth in digital journalism and/or a global journalistic shift as the media
devotes more attention to civic unrest for a period of time (such as how a plane crash leads to an elevated
period of reporting on all things aviation) is unclear.” [V blog-protest-trends]

**Themes, in GDELT's words.** “GKG Themes offer a more powerful way of searching for complex topics, since they
can include hundreds or even thousands of different phrases or names under a single heading.” [V doc2-api] So a
theme is a phrase list. The GKG 1.0 codebook adds two warnings that matter for question 3: “It is also important
to keep in mind that a Theme merely indicates discussion around a topic, not necessarily action on that topic.”
[V gkg-codebook-v10] and that co-occurrence carries no relation: “a nameset indicates ONLY that a given set of
counts, themes, locations, persons, and organizations appeared together with each other in a given set of
articles. No relatedness is implied or suggested by those names appearing together” [V gkg-codebook-v10]. On the
crisis lexicon GDELT itself says: “Both of these lexicons were built specifically for use with social media
(Twitter in particular) and thus do not map perfectly onto the language used in traditional mainstream media.”
[V blog-crisislex] The World Bank set is large: “we have incorporated the entire World Bank Group Topical
Taxonomy, consisting of over 2,198 entries, into the GDELT Global Knowledge Graph 2.0!” [V blog-wb-taxonomy]
GDELT invites users “to suggest new themes or terms.” [V blog-100-themes] A 2026 reconstruction study notes
that for the GKG “the software that produces the records is not public” [V gkg-reconstruction-2026], so the
phrase lists behind each theme cannot be read. GDELT's locations are extracted aggressively: “The algorithm is
run in a more aggressive stance here than ordinary in order to extract every possible locative referent, so may
have a slightly elevated level of false positives.” [V gkg-codebook-v21]

**Licence.** “all datasets released by the GDELT Project are available for unlimited and unrestricted use for
any academic, commercial, or governmental use of any kind without fee.” [V gdelt-about] “You may redistribute,
rehost, republish, and mirror any of the GDELT datasets in any form. However, any use or redistribution of the
data must include a citation to the GDELT Project and a link to this website (https://www.gdeltproject.org/).”
[V gdelt-about]

### 1.2 Published audits and studies

**Kwak and An (2014), global news coverage of disasters (SocInfo; long version arXiv:1410.3710).** 195,513
GDELT-coded disasters, April 2013 to July 2014. Findings that bear on questions 1–3:
- Coverage is regional, and Indonesia is noticed mainly by its own region: “Indonesia is well-recognized in
  NEast Asia” [V kwak-an-2014-socinfo]; “we find strong regionalism in news geography” [V kwak-an-2014-socinfo].
- Most disaster news never leaves the country: “The median … is 1 (mean: 1.78), indicating that a large
  fraction of disaster news is consumed within a single country.” [V kwak-an-2014-socinfo]
- Wire agencies decide what travels: “INAs covered alone explains 18% of the variance in global news coverage.”
  [V kwak-an-2014-socinfo] (INAs = AFP, AP, Reuters.)
- Instability draws coverage: “disasters happening in politically unstable countries receive more global
  attention.” [V kwak-an-2014-socinfo]
- Frequent disasters in Indonesia were their own example of low newsworthiness: “For example, flooding in
  Malaysia or Indonesia is not as newsworthy as that in Saudi Arabia.” [V kwak-an-2014-arxiv]
- Their fix for the US-heavy source mix, directly usable here: “A lot of US media are tracked by GDELT, as the
  strongest player in the media industry. Thus, the number of news articles about a disaster is readily
  influenced by US news media. To neutralize this possible bias, we define global attention to a disaster as the
  number of countries covering the disaster.” [V kwak-an-2014-socinfo]
- Recall check: “Among the disasters listed in Wikipedia from January to May 2014, all the worst 30 disasters
  appear correctly in the GDELT dataset.” [V kwak-an-2014-arxiv]

**Kwak and An (2016), GDELT against Event Registry (arXiv:1603.01979, ICWSM).** Counts are dominated by a few
prolific sources: “News articles from the top 10% of sources account for 77.5% of the whole set of collected
articles in ER and 79.2% of those in GDELT.” [V kwak-an-2016-two-tales] Article counts therefore “could be biased
by the behaviors of the dominant news media sources.” [V kwak-an-2016-two-tales] and output is not reach: “This
finding suggests that the number of articles published by a source should not be used as a proxy for its
important or reach to an audience.” [V kwak-an-2016-two-tales] The good news for country-level questions: the
two archives agree on which countries are in the news, “We find a significantly high correlation between the
news geographies of ER and GDELT (ρ=0.867, p=1.896e-74).” [V kwak-an-2016-two-tales] Nearly everything is web
news: “However, we find that 99.9% of the documents are collected from the web” [V kwak-an-2016-two-tales].

**Hammond and Weidmann (2014), GDELT against hand-coded conflict data (Research & Politics).** National time
series agree moderately, local ones poorly: “When looking at the data as a time series (ignoring spatial variation),
GDELT correlates with ACLED at 0.64, and with GED at 0.33.” [V hammond-weidmann-2014] “At the cell-month level,
GDELT correlates with ACLED at 0.26, and with GED at 0.20.” [V hammond-weidmann-2014] Places are pulled toward
the capital: “it places a disproportionately high number of events closer to a country’s capital, undercounting
events in more remote areas.” [V hammond-weidmann-2014] because “a simple lookup of place names is used for each
event to extract location information from media reports” [V hammond-weidmann-2014]. For this case: country-level
daily or monthly series are the defensible grain; place-level counts (Jakarta, Bali) are not.

**Wang, Kennedy, Lazer and Ramakrishnan (2016), Science.** The archive's source list moved without notice: “GDELT
has expanded the number and variety of its sources. Although expansions are positive—incorporating, for example,
more non-Western news sources—there is difficulty interpreting what a spike in GDELT data at a particular time
means; the project has not been entirely transparent on how these expansions have taken place.”
[V wang-2016-science] Coding is dictionary-based: “GDELT still relies on dictionary-based pattern matching that
leads to overly simplified or misclassified coding instances.” [V wang-2016-science] Event categories are often
wrong: after filtering and de-duplication “only 21% of GDELT’s valid URLs indicate a true protest event.”
[V wang-2016-science] Agreement with hand-coded data is weak, “The average correlation between GDELT and the GSR
across Latin America is 0.222” [V wang-2016-science], and English-language sourcing favours countries the Western
press covers: “Reliance on English-language news coverage results in stronger correlations for states more often
in the Western press (e.g., Brazil)” [V wang-2016-science]. (These audits are of the event layer; the DOC API
counts articles, which avoids event coding but not the source-list problem.)

**Hong, Fu, Zhang and Pan (2025), Data 10(10):158.** Event fields are right about half the time: “the accuracy
rate of its key fields is only approximately 55%, with a data redundancy as high as 20%.” [V hong-2025-data], “the
accuracy rate of the English articles is about 56% and the accuracy rate of the non-English articles is about 53%
(Table 4).” [V hong-2025-data] The archive leans to the United States and the West: “the top 10 country-regions in
terms of the amount of event data are the United States, the United Kingdom, Russia, India, China, Israel,
Nigeria, France, Canada, and Australia, with a total share of 51.7%” [V hong-2025-data]; “the Western-centric and
English-language bias inherent in GDELT, as identified in our coverage analysis, has profound implications.”
[V hong-2025-data] Limit: “The accuracy audit was conducted on a sample from a single year (2021)”
[V hong-2025-data].

**Grasland (2020), 320,000 international news stories in 31 dailies, 2015 (arXiv:1810.04912).** Not GDELT, but
the clearest published answer to "does the world notice a country our size": “The salience of countries in media
remains strongly determined by size effects (area, population), with prominent coverage of rich countries
(GDP/capita) with elite status” [V grasland-2020]; “Contradicting the flat world hypothesis, global journalism
remains an exception, and provincialism is the rule.” [V grasland-2020] Exceptional events break the pattern
for a while: “the rules governing foreign news can also be temporarily modified by exceptional events that
eliminate the usual effects of salience and relatedness” [V grasland-2020]. Indonesia's line in Table 3 (raw
count, %, rank, then weighted): “IDN Indonesia 2731 1,12 26 2739 1,12 26” [V grasland-2020], i.e. 1.12% of
international news, rank 26, in a sample the author calls Western: “weighted or not, the sample of news is not
representative of world news and is clearly focused on Western media.” [V grasland-2020]

**Alipour et al. (2024), Scientific Reports, 140 million GDELT articles from 2022.** “we find that countries’ GDP
is one of the main drivers to shape the worldwide news agenda.” [V scirep-2024-news-spreading]

**Saz-Carranza, Maturana and Quer, GLOBE review of GDELT in research (EU H2020).** The source list only grows:
“over time some sources may become obsolete since listed domains may change purpose or be reassigned, yet no
source is delisted.” [V globe-review] and “there is a tendency from the database to collect news from
Western sources.” [V globe-review]

**On Indonesia specifically.** A Pulse Lab Jakarta / UGM paper on GDELT 1.0 found: “The graph shows top news on
Indonesia are on natural disaster such as earthquake, volcano eruption and flood, and news on terrorism.”
[V pulselab-ugm-2018] It warns “GDELT data set suffers from temporal bias and captures only events with
news-value.” [V pulselab-ugm-2018] and of GDELT's count categories: “This is a broad categorization and focused on
crisis and violent events.” [V pulselab-ugm-2018] Aritenang (2022, Cogent Arts & Humanities,
doi:10.1080/23311983.2022.2108200) compared foreign and domestic coverage of the 2018 Palu earthquake and found
"the dynamic of news broadcasts on disaster varied between countries and that the coverage fluctuated in all
countries" [S]; the full text could not be fetched (publisher returns 403). The old case's review article states
that it found no published longitudinal GDELT study of Indonesia's media profile
(`cases/global-narrative/web/src/data/benchmark.json`, `_note`); I found none either.

**What this means for the four questions.**
- Q1: expect size and wealth to predict attention (Grasland; Alipour), and regional press to carry most of
  Indonesia's (Kwak and An 2014). A fair "country our size" test must therefore compare against a fixed panel
  and must stop the US-heavy, prolific-source mix from deciding the answer (Kwak and An 2014, 2016).
- Q2: wire pick-up and instability drive what travels (Kwak and An 2014); exceptional events can lift a country
  briefly (Grasland). Loud days must be checked for real rises, not shrinking denominators.
- Q3: GDELT's categories are dictionary-based and often wrong at the article level (Wang; Hong), and themes mark
  discussion, not subject (GKG codebook). Topic shares need hand validation; national aggregates are the
  defensible grain (Hammond and Weidmann).
- Q9: country-of-source is an affinity guess, so "who talks about us" inherits GDELT's assignment errors.

### 1.3 What the old case holds, and what it has already shown

**Committed records** (in git, so the owner has seen them): `web/src/data/` holds `article.json`,
`attribution.json`, `benchmark.json`, `plain.json`, `summary.json`, `operational.json`, `glossary.js`;
`web/public/data/` holds `pulse.json` (daily Indonesia share, raw count, norm and tone, 2017-01-01 to
2026-08-30), `sources.json` (monthly per-source-country and per-language series for "Indonesia", 170 countries,
8 languages, top outlets), `plain-countries.json`, `themes.json` (11 keyword themes, monthly, with top days),
`events.json` (event-layer monthly counts by CAMEO class, top foreign actors by year), `map.json` (0.25° grid of
places inside Indonesia), `tone.json`, `stats.json`, `status.json`.

**Archived on GCS** (`gs://raw-data-open-study/cases/global-narrative/data/`, 307 files, 450 MB, checksum-checked
on 2026-10-12 per `data/ARCHIVED.txt`; not restored). By the README's layout and the records:
- `raw/docapi/*.json`: the DOC API cache, one JSON per (query, mode, window); `status.json` counts 161 timelines.
  Queries: "Indonesia" (TimelineVol, TimelineVolRaw, TimelineTone, TimelineSourceCountry, TimelineLang), 20
  keyword themes such as `Indonesia nickel` and `Indonesia (Nusantara OR IKN) capital` (TimelineVol, some
  TimelineTone), `Indonesia sourcecountry:ID` and `Indonesia -sourcecountry:ID`, and ArtList samples (100
  articles) for 9 anchor windows (`pipeline/config.py`, `pipeline/doc_api.py`). Only 11 of the 20 themes landed.
  The two foreign/domestic series came back empty on every day (gate G-D4, `plain.json`).
- `docapi_curves.parquet`: all cached timelines in one long table.
- `events/events_YYYYMM.parquet`: 116 months (2017-01 to 2026-08) of GDELT 2.0 event rows that involve Indonesia
  (ActionGeo FIPS `ID` or an actor `IDN`), 8,051,627 rows kept from 707,272,763 scanned in 658,416 files
  (49.58 GB, both the English and the translation feed; 174 files missing upstream). Source URL reduced to its
  domain. No GKG, so no themes.
- `events/daily_stats.csv`: rows and files per day and feed (the event layer's own denominators).
- `narrative_daily.parquet`: the daily ledger joining both. Also `stats.json`, masterfile caches.

**Results already seen, which the new spec must list as "seen before":**
- Q1: all-press share of monitored articles naming Indonesia by year, 0.86% (2017) to 1.10% (2026), peak 1.40%
  (2023); raw count −71%, monitored articles −77% (627,594 to 142,709 a day, drift 4.4×); raw and share rank
  together at ρ 0.08 (`plain.json` `levels_say`); about 60% of the share's rise "attributable" to the shrinking
  crawl (`article.json` `crawl.elasticity`). Equal-weight measure: the median foreign country's share of its own
  news naming Indonesia, 0.230% (2017) and 0.226% (2026), ρ 0.04 with archive size; country ranking early vs
  late ρ 0.86 (`plain.json` `robust`). Per-country league (Singapore 4.80%, Malaysia 4.51% … United States
  0.48%, United Kingdom 0.34%; Indonesia's own press 33.9%). Event layer: share of Indonesia event rows from
  Indonesian publishers 63.3% (2017) to 76.0% (2026); foreign-publisher series by year (`attribution.json`
  `origin_by_year`, `foreign_pulse`). Translated feed 65.9% of Indonesia event rows.
- Q2: the full daily curve (`pulse.json`); the top 30 days (loudest 2018-12-23 at 4.00%, then 2022-11-14..16);
  24 of the top 30 fall on Saturday–Monday against 12.9 expected; a median 34% of a spike's lift comes from the
  denominator falling (`article.json` `spikes`); anchor ratios for 9 dated events, overall and foreign-only in the
  event layer (`plain.json` `events`, `attribution.json` `anchor_foreign`).
- Q3: keyword-theme shares of Indonesia coverage by era and overall (COVID 9.2%, election 6.8%, earthquakes and
  volcanoes 3.6%, protest 3.1%, Papua 2.8%, floods 2.6%, terrorism 2.5%, palm oil 0.95%, nickel 0.77%, new
  capital 0.08%; `article.json` `themes`), and the theme behind each darkest day (`plain.json` `darkest`).
- Q9: the nickel and new-capital keyword curves and their top days (`themes.json`); nickel in the 2022–23 era's
  top six at 1.23%; top foreign actor countries in Indonesia events by year (`events.json` `actors`).
- Other questions (for the spec's full list): yearly API tone −0.44 (2017) to +0.67 (2024) and +0.31 (2026);
  event-layer tone by publisher origin (foreign darker every year, gap up to 1.48); darkest and brightest days;
  the within/between-publisher tone decomposition; Jakarta 2.04 million vs Bali 0.24 million geocoded event
  mentions, with Bali misplaced in East Java (`plain.json` `map_say`).

Not yet seen, so open for blind checks: foreign-press-only shares from the DOC API; any comparison with other
countries; validated topic classes; topic mix of the domestic press and of neighbours' foreign coverage;
before/after tests for nickel, BRICS and the capital; who covers those topics.

## 2. The data

### 2.1 GDELT DOC 2.0 API (`https://api.gdeltproject.org/api/v2/doc/doc`)

Keyless, free, JSON/CSV/HTML/RSS output. Licence as in 1.1 (use and republish with citation and link).
Article titles and URLs returned by ArtList belong to their publishers: link them and quote titles sparingly.

**Modes** (all from the saved documentation, `doc2-api`):

| Mode | Returns | Use here |
|---|---|---|
| TimelineVol | matches ÷ all monitored articles per step, in % | quick shares; never alone |
| TimelineVolRaw | matched count per step plus `norm`, the total monitored | the base series: keep both parts |
| TimelineVolInfo | TimelineVol plus, “for each time step it displays the top 10 most relevant articles that were published during that time interval.” [V doc2-api] | label loud days |
| TimelineTone | “the average "tone" of all matching coverage, from extremely negative to extremely positive.” [V doc2-api] | sentiment track |
| TimelineLang | volume split by source language (the old client strips a " Volume Intensity" suffix from series names, `pipeline/validate.py`) | language mix |
| TimelineSourceCountry | volume split by the outlet's country, one series per country name (in the old pull one of 170 series had an empty name, `pipeline/plain_extract.py`) | who pays attention; equal-country weights |
| ToneChart | histogram of tone, “binned by tone, from -100 (extremely negative) to +100 (extremely positive). (Though typically the actual range will be from -20 to 20 or less).” [V doc2-api] | sentiment track |
| ArtList / ArtGallery | up to 250 articles: URL, title, domain, language, source country, date | samples for labels and validation |
| ImageCollage, ImageCollageInfo, ImageGallery, ImageCollageShare, WordCloudImageTags, WordCloudImageWebTags | image search modes | not needed |

**Operators** (inside `query`): exact phrase in quotes; `(a OR b)` lists, but “Boolean OR blocks cannot be nested
at this time.” [V doc2-api]; `-` to exclude any term or operator; `domain:` and `domainis:` (exact domain);
`near<n>:"w1 w2"` (proximity; “The distance measure is not precise and can count punctuation and other tokens as
"words" as well. It is also important to remember that proximity in a document does not necessarily imply two
words are connected semantically each other.” [V doc2-api]); `repeat<n>:"word"` (“By limiting results to articles
that mention a word multiple times, you can filter to just those articles more likely to actually be about your
keyword, rather than merely casually mentioning it.” [V doc2-api]); `sourcecountry:` (name without spaces or FIPS
code); `sourcelang:` (“Searches for articles originally published in the given language.” [V doc2-api]);
`theme:` (GKG theme); `tone<`, `tone>`, `toneabs`; image operators (`imagetag`, `imagewebtag`, `imageocrmeta`,
`imagenumfaces`, `imagefacetone`, `imagewebcount`).

**Dates and resolution.**
- Archive start: the API “will now search from January 1, 2017 to present” [V blog-doc-1-5-year]. The main
  documentation still says of STARTDATETIME “It must be within the last 3 months.” [V doc2-api], which is out of
  date for timelines; the old case pulled 2017→2026 at daily resolution (README, "Data facts").
- Non-timeline modes see only the last three months of a window: “other than the timeline modes, we've now
  limited the other output modes to just consider the last 3 months of the specified search window.”
  [V blog-doc-1-5-year] A one-day ArtList window in 2018 therefore works; a one-year ArtList does not.
- Step size: “For time spans of less than 72 hours, the timeline uses a time step of 15 minutes to provide maximum
  temporal resolution, while for time spans from 72 hours to one week it uses an hourly resolution and for time
  spans of greater than a week it uses a daily resolution.” [V doc2-api] (The one successful probe, a 3-day span,
  came back in 15-minute steps, so "less than 72 hours" includes exactly 72 hours in practice.)
- ArtList size: “the API only returns up 75 results by default, but this can be increased up to 250 results if
  desired by using this URL parameter.” [V doc2-api] Default order is relevance; since 16 September 2018 the
  default mixes in outlet popularity: “It uses a combination of the textual relevance of the article and other
  signals, including the "popularity" of the outlet” [V doc2-api]. Use `sort=DateDesc` or `DateAsc` for samples
  that must mean the same thing in 2017 and 2025.
- Smoothing “performs moving window smoothing over the specified number of time steps, up to a maximum of 30.”
  [V doc2-api]; it shifts peaks (“peaks will be shifted to the right” [V doc2-api]). Never smooth series used
  for loud days; smooth only for display.
- Dates are in UTC (probe p01 returned `20261026T071500Z`). Indonesia is UTC+7 to +9, so an evening event in
  Jakarta can land on the next UTC day; all day labels must say UTC.

**Rate limits and refusals.**
- The refusal text (HTTP 429, probes p02–p06 and later): “Please limit requests to one every 5 seconds”
  [V probes] and “All high-traffic users should switch to our ngrams dataset” [V probes]. On 29 October the
  refusals continued at 25-second gaps and after rests of up to 31 minutes, for date-window and timespan
  queries alike, so the official 5-second rule does not describe current behaviour. Each refusal itself took
  11 to 17 seconds to arrive. A 30-minute pause did not clear the refusals, so the protocol's pause must be
  longer, or the pull must run from another address.
- The old case (README, verified 2026-08-30 from two IPs): only the plain "Indonesia" query survived a
  2017→2026 request; multi-keyword or negation queries ran over 100 seconds server-side, had the connection reset
  and put the caller in "a several-minute penalty box". It fetched those as ten per-year windows with a circuit
  breaker. A second request overlapping an in-flight one also gets the connection reset.
- Invalid queries return a plain-text verdict instead of JSON (the old client caches these as `_error`); the
  exact messages for too-short words, nested ORs and pre-2017 dates are still to be probed (section 5).

**What "share of world news" means here.** The denominator is every article GDELT monitored in the step:
English plus the 65 translated languages (articles in other languages are not searchable, so presumably not
counted; unconfirmed). It is not a fixed panel of outlets, it is not weighted by audience, and it includes
Indonesia's own press. Three ways to state attention, from coarse to fair:
1. **All-press share** = count(query) ÷ norm. What the old case published. Moves with the archive's make-up.
2. **Foreign-press share** = [count(query) − count(query `sourcecountry:ID`)] ÷ [norm − count(`sourcecountry:ID`)].
   Needs the domestic count and the domestic denominator; subtraction avoids the negation query the API refuses.
   Whether an operator-only query such as `sourcecountry:ID` is accepted is unprobed (p07 pending).
3. **Equal-country share** = the median (or mean) over source countries other than Indonesia of each country's
   share of its own articles that name Indonesia (Kwak and An's "equalize the contribution of news media in each
   country"). TimelineSourceCountry appears to deliver exactly this per country: the old records show Indonesia's
   own press at 33.9% and Singapore at 4.8% (`plain.json`), values that only make sense if each country is
   divided by its own volume. GDELT's documentation does not say so; probe p04/p05 would confirm it.

**Counting a country fairly.** Keyword search matches words in the English text or translation. Three rules:
- R1, name only: `Indonesia`; `Philippines`; `Vietnam`… Symmetric and simple, but misses stories that only say
  "Jakarta", "Bali" or "Indonesian" (whether the API stems "Indonesian" to "Indonesia" is unprobed).
- R2, name or demonym: adds "Indonesian", "Filipino", "Thai"… Demonyms are much more ambiguous for some
  countries (Thai food, Turkish delight, Brazilian wax, Mexican food), so R2 is not symmetric.
- R3, name or capital or places by a fixed outside rule (for example the capital plus every city over 5 million
  in the UN's list). Bali is a brand larger than most capitals, which makes "fair" a choice, not a fact; question
  7 needs Bali separately anyway.
Recommendation: R1 as the primary rule for every country, R3 as a pre-declared sensitivity variant; a conclusion
that flips between them is reported as rule-dependent.

Known false hits for the words in play: "Jakarta EE" is a software platform (“Jakarta EE, formerly Java
Platform, Enterprise Edition” [V wiki-Jakarta_EE]); "Papua" also matches Papua New Guinea; "Nusantara" is an
ordinary word for the archipelago (“Nusantara is the Indonesian name of Maritime Southeast Asia.”
[V wiki-Nusantara_term]); "new capital" also names Egypt's capital project (“The New Capital is a new urban
community and the de facto capital of Egypt” [V wiki-New_Administrative_Capital]) and is common business
language ("raise new capital"); "nickel" is also a US coin; "Mexico" sits inside "New Mexico"; "Turkey" is a
bird and a holiday dish every November; "China" sits inside "South China Sea"; "Georgia", "Jordan", "Chad" are
names. These argue for proximity (`near`) or `repeat` filters in topic queries and against some comparison
countries.

### 2.2 GKG themes for topic classes (question 3)

The API's `theme:` operator filters on GKG themes. The theme list GDELT publishes for the API
(`LOOKUP-GKGTHEMES.TXT`, last modified 25 November 2021, so its counts cover roughly 2019–2021) has 59,315
entries: 55,995 `TAX_` (functional actors, ethnic groups, languages, diseases, animals…), 1,872 `WB_` (World
Bank), 512 `ECON_`, 187 `NATURAL_`, 120 `MANMADE_`, 21 `CRISISLEX_`, 58 `EPU_` (economic policy uncertainty),
16 `UNGP_` and a few hundred GDELT originals (`lookup-gkgthemes`). The sub-theme names carry the matched
phrase, which shows the keyword basis: `NATURAL_DISASTER_FLOOD`, `_FLOODING`, `_FLOODS`, `_FLOODED` are
separate themes.

Candidate theme sets, with counts from the lookup (articles over its two-year window):

| Class | Themes that fit | Problems |
|---|---|---|
| Disasters and accidents | `NATURAL_DISASTER` (72,002,253), its sub-themes (earthquake, flood, tsunami, volcano, landslide…), `MANMADE_DISASTER` (15,334,942), `DISASTER_FIRE`, `AVIATION_INCIDENT`, `MARITIME_INCIDENT`, `ROAD_INCIDENT`, `RAIL_INCIDENT` | noise sub-themes: “NATURAL_DISASTER_ICE 11025516” [V lookup-gkgthemes] is the second-largest natural-disaster theme; `MANMADE_DISASTER_IMPLIED` is huge (“MANMADE_DISASTER_IMPLIED 221229073” [V lookup-gkgthemes]) and should be excluded; `CRISISLEX_CRISISLEXREC` is the fourth most frequent theme of all (“CRISISLEX_CRISISLEXREC 373229208” [V lookup-gkgthemes]) |
| Economy and trade | `ECON_*` (stock market, currencies, inflation, central bank, trade dispute, foreign investment…), `EPU_ECONOMY`, `WB_698_TRADE`, `TAX_ECON_PRICE` | very broad; commodity price lists name Indonesia in passing |
| Politics and security | `ELECTION`, `PROTEST`, `TERROR`, `ARMEDCONFLICT`, `MILITARY`, `SECURITY_SERVICES`, `CORRUPTION`, `LEGISLATION`, `REBELLION`, `UNREST_*`, `CYBER_ATTACK` | `LEADER` and `GENERAL_GOVERNMENT` are the 7th and 12th most frequent of all 59,315 themes and would swamp the class |
| Tourism and culture | `TOURISM` (“TOURISM 34655781” [V lookup-gkgthemes]), `WB_825_TOURISM`, `TAX_FNCACT_TOURIST(S)`, `WB_1765_CULTURE_HERITAGE_AND_SUSTAINABLE_TOURISM`, `TAX_FNCACT_MUSICIAN`, `TAX_FNCACT_ENTERTAINER(S)`, `TAX_FNCACT_FILM_DIRECTOR`, `WB_3009_CULTURAL_SERVICES` | no general culture, arts, film or music theme; only roles and two small World Bank entries |
| Sport | only person roles: `TAX_FNCACT_ATHLETE` (“TAX_FNCACT_ATHLETE 1710056” [V lookup-gkgthemes]), `TAX_FNCACT_FOOTBALLER`, `TAX_FNCACT_SPORTSMAN`, `TAX_FNCACT_COACHES` | **no sport theme**; needs a keyword list (badminton, football, MotoGP, SEA Games…) |
| Other | none of the above | residual |

So the DOC API's theme filter can do disasters, economy, politics and tourism, cannot do sport, and does
culture badly. Themes are multi-label: one article can be in several classes, so shares do not sum to 100%
unless a priority order is fixed in the spec. Because a theme only marks co-occurrence (1.1), "Indonesia +
NATURAL_DISASTER" includes stories about a disaster elsewhere that mention Indonesia. Long OR-lists of themes
are the kind of query the API refused at full range in August; plan per-year or per-month windows.

### 2.3 Source country and language

- Country codes are FIPS 10-4, not ISO. Easy mistakes, all from the saved lookup: “SN Singapore”
  [V lookup-countries] but “SG Senegal” [V lookup-countries]; “BG Bangladesh” [V lookup-countries] but
  “BD Bermuda” [V lookup-countries]; “NI Nigeria” [V lookup-countries] but “NG Niger” [V lookup-countries];
  “RP Philippines” [V lookup-countries]; “VM Vietnam, Democratic Republic of” [V lookup-countries]; “BM Myanmar”
  [V lookup-countries]; “CH China” [V lookup-countries]; “AS Australia” [V lookup-countries]. Indonesia is
  “ID Indonesia” [V lookup-countries], East Timor “TT East Timor” [V lookup-countries]. The lookup dates from
  April 2017.
- Language is not country. An Indonesian-language service of a foreign broadcaster takes the country of its
  domain (or, without a country domain, of its focus); English-language Indonesian outlets count as Indonesian
  (the old case's top English-language sources for Indonesia were en.antaranews.com, thejakartapost.com and
  en.tempo.co, `sources.json`). Malaysian, Bruneian and Singaporean Malay is close to
  Indonesian; how often GDELT's language detector confuses them is unknown, and the old case's high "Malay"
  attention (5.9% of Malay-language articles naming Indonesia, seen) may partly be Indonesian text. Test before
  using `sourcelang:malay` as a foreign signal (sample domains with ArtList).
- Countries whose main press languages are outside the 65 (Burmese, Khmer, Lao, Amharic are not on the list)
  are under-measured. The Philippines is measurable only through its English-language press (no Tagalog).

### 2.4 Other routes to the same archive

| Route | What it gives | Limits | Licence |
|---|---|---|---|
| Old archived event parquets (GCS) | Indonesia-related CAMEO events 2017-01 to 2026-08 with source domain, feed, tone, place | events, not articles; no themes; CAMEO has no disaster category; restoring is an owner decision | GDELT terms |
| GDELT 2.0 raw files (events, mentions, GKG 2.1; 15-minute zips) | full article-level themes, locations, source domains | the old spec estimated the GKG for the decade at 7.1 TB; the events alone were 49.6 GB | GDELT terms |
| BigQuery copy of the GKG (`gdelt-bq:gdeltv2.gkg`, the table GDELT's own example queries use) | the same GKG with SQL | paid per TB scanned; the old case's decision D20 ruled BigQuery out | GDELT terms; Google billing |
| Web NGrams (weblegacy) | per-minute quadgram histograms with URL and title (`blog-web-ngrams`); one file checked (section 5): the table of contents has `ID`, `date`, `img`, `lang` (ISO 639-1), `title`, `url`, and the quadgrams are in the original language, not translated | announced 30 June 2026; GDELT is “temporarily releasing a new non-consumptive ngrams dataset” [V blog-web-ngrams]; no history before it; no source country or themes; native-language keywords needed | GDELT terms |
| GEO 2.0 API | places mentioned in matching coverage | “the GEO 2.0 API can now search up to the previous full week of coverage” [V blog-doc-geo-full-year] | GDELT terms |

### 2.5 Comparison countries for question 1

World Bank 2024 values (`wb-pop-gdp-2024`, ranks computed by `scripts/wb_ranks.py`, file
`derived/wb_ranks_2024.tsv`; licence CC BY 4.0: “licenses datasets under the Creative Commons Attribution 4.0
International license (CC-BY 4.0).” [V wb-licence]): Indonesia ranks 4th of 217 by population (283.5 million)
and 16th of 200 by GDP (US$1.40 trillion). Proposed fixed panel, by rule:

| Group | Rule | Countries (FIPS) | Notes |
|---|---|---|---|
| Size peers | the seven next most populous after Indonesia | Pakistan (PK), Nigeria (NI), Brazil (BR), Bangladesh (BG), Russia (RS), Ethiopia (ET), Mexico (MX) | Ethiopia's Amharic press not translated; Mexico needs "New Mexico" removed; one running story can dominate a country's attention, which is why the checks use medians |
| Economy peers | GDP ranks 13–19 except Indonesia | Mexico, Australia (AS), Spain (SP), Türkiye (TU), Saudi Arabia (SA), Netherlands (NL) | "Turkey" is a bird: drop Türkiye or pre-declare a November check |
| Regional peers | the other large ASEAN members with press in GDELT's languages | Philippines (RP), Vietnam (VM), Thailand (TH), Malaysia (MY) | Tagalog not translated: English-language press only |
| Reference | the three giants, shown, not compared | United States (US), China (CH), India (IN) | names are too ambiguous for R1 ("US", "America", "Chinese"…) |

Source-mix bias to state on the page: the archive over-represents the United States and the West (Hong et al.;
Kwak and An 2014), a few prolific sites write most articles (Kwak and An 2016), outlets are filed by focus
(GDELT), and each country's own press dominates its own coverage (home bias). Hence the foreign-press and
equal-country measures, and a stable-outlet variant: the same query restricted to a fixed list of outlets present
in every year (`domainis:` OR-list), which removes the archive's churn at the cost of breadth.

### 2.6 Licences, in one place

| Dataset | Licence | Compute | Quote | Republish |
|---|---|---|---|---|
| GDELT (API output, lookups, raw files, BigQuery copy) | unlimited use, citation and link required (1.1) | yes | yes | yes, with citation and link |
| Article titles and URLs inside GDELT output | publishers' copyright | yes | short titles | links, not text |
| World Bank population and GDP | CC BY 4.0 | yes | yes | yes, with attribution |
| Wikipedia summaries (used only as evidence of word senses) | CC BY-SA 4.0 | — | short quotes with attribution | — |
| Papers: Hong et al. and Alipour et al. (CC BY 4.0), Hammond and Weidmann (CC BY-NC-ND 3.0); the others state no open licence in the saved copy (Kwak and An, Grasland, Wang et al., the GLOBE and Pulse Lab reports) | as stated | — | short quotes | open-licence ones with attribution; others no |

## 3. Proposed measures and candidate checks

### 3.0 Pull protocol and instrument checks (run before any result)

Protocol: one client, on the research VM (not the laptop or the web server); one call at a time; at least 25
seconds after each response ends; stop after two refusals in a row and resume no sooner than an hour later
(a 31-minute rest did not clear the refusals on 29 October); switch to the fallback fixed in the spec if
refusals last a full day; cache every response with its request and fetch time; per-year windows for anything
beyond a single keyword; a fixed battery written into the spec before the first call; cut-off date fixed in the
spec (for example 2026-09-30).

| ID | Check | Pass mark and reason | Fails or undecidable when |
|---|---|---|---|
| I-1 | Index stability: re-pull a calibration query ("Indonesia", TimelineVolRaw, January 2018 and January 2025) at the start, middle and end of the battery | every daily count and norm equal within 1%. GDELT announced in 2026 a move of “our entire API stack” [V blog-spanner]; 1% is far below any effect tested here | values move: the index changed mid-pull; discard the battery and re-pull |
| I-2 | Denominator completeness | norm present and > 0 on ≥ 98% of days; days with norm < 50% of the trailing 28-day median are outage days, excluded from loud-day ranking. Outages create fake share spikes (the old case traced part of its spikes to the denominator) | more than 2% of days missing: undecidable for Q2 |
| I-3 | Sparse steps and partial answers: confirm whether TimelineVolRaw omits zero-count steps (p01 returned 2 points for 3 days); the dense "Indonesia" query must return every step of every window, and a sparse query's norms must equal the dense query's on shared steps; zeros are then filled from the dense norm | every step present for the dense query; norms agree within 0.1% | missing steps in the dense query or disagreeing norms: the answer was partial or the denominator is not one series; re-pull, and stop if it repeats |
| I-4 | TimelineSourceCountry is per-country normalised: on one short window, its value for one country equals 100 × count(query `sourcecountry:X`) ÷ count(`sourcecountry:X`) | within 2% | if not, build the equal-country measure from counts |
| I-5 | Domestic split works: count("Indonesia `sourcecountry:ID`") non-empty on ≥ 99% of days and never above the all-press count | as stated; the old case's split came back empty | fails: foreign-only measures are undecidable (not replaced silently by something else) |
| I-6 | Archive make-up, reported not judged: share of the norm from Indonesian sources, from the panel's countries and in English, by year | descriptive; needed to read every all-press number | — |
| I-7 | Breaks at GDELT's documented changes: the share of non-English articles naming a weekday ("Monday" … "Sunday", words with no news value) in the six months before and after 16 Nov 2020 (GDELT 3.0) and 13 Jan 2022 (Translingual 2.0) | change under 20% at each date. Those dates are documented changes to crawling and translation; weekday names measure the pipeline, not the news | a larger jump: translated-text series are split at that date and compared only within each side |

### 3.1 Question 1: more attention than ten years ago, and does the world notice a country our size?

Measures: foreign-press share F(y) (2.1, measure 2); equal-country median E(y) (measure 3); English-outlet
variant (`sourcelang:english`, if accepted); stable-outlet variant. Periods: 2017–2019 against 2024 to cut-off
(three years each, to keep single-year swings out). "Ten years ago" can only mean 2017: the API starts on
1 January 2017. GDELT's event files reach back further (GDELT 2.0 from February 2015, 1.0 from 1979), but
through other pipelines and source lists, so joining them to the API series would measure the join. For each
panel country X, A(X) is the same foreign-press share with X's own name and FIPS code in place of Indonesia's.
Calls: about 20 countries × 2 queries × 10 yearly windows, plus 20 denominators × 10, roughly 600 calls, or
about seven hours at the protocol's pace (some 40 seconds a call) if the API answers.

| ID | Claim | Pass | Fail | Reason for the marks |
|---|---|---|---|---|
| Q1-a | Foreign attention to Indonesia rose | F(late) ÷ F(early) ≥ 1.15 **and** E and the English variant move the same way by ≥ 15% | ratio ≤ 0.87 with the same agreement (fell); otherwise "no clear change" | 15%: the old all-press curve moved 21% between 2023 and 2024 alone, so smaller decade changes cannot be told from noise; agreement across three normalisations is the main defence against the archive's change of make-up |
| Q1-b | The world notices Indonesia less than its size predicts | Across the panel, fit log A = a + b·log(population) + c·log(GDP) on late-period foreign-press shares (A per country, rule R1); Indonesia's leave-one-out residual is in the bottom fifth of the panel's residuals under R1 and R3 | residual in the top half | rank-based, so it does not depend on the unknown scatter; size and GDP are the published drivers (Grasland; Alipour) |
| Q1-c | Indonesia gets less attention than its population peers | Indonesia's late-period A below the median of the seven size peers under R1 and R3 | above the median under both | simple, no model; the median resists a peer whose attention is dominated by one running story |
| Q1-d | Its neighbours notice it more than the world does | regional share of foreign attention (Singapore, Malaysia, Brunei, Philippines, Thailand, Vietnam, Australia, Timor-Leste) larger than their share of the foreign denominator, in ≥ 8 of 10 years | ≤ 5 of 10 years | Kwak and An's regionalism finding, tested as a ratio so the region's share of the archive does not decide it. Largely seen already (the old per-country league has Singapore and Malaysia on top), so it confirms rather than tests |

Note: the yearly equal-country medians for Indonesia are already public (`plain.json` `robust.median_by_year`,
2017–2026), so Q1-a's E requirement is not blind. The spec must say so, and may prefer to judge Q1-a on F and
the English variant alone, keeping E as a reported, seen series. E for the other panel countries is unseen.

### 3.2 Question 2: what makes the world look?

| ID | Rule or claim | Pass mark and reason | Fails or undecidable when |
|---|---|---|---|
| Q2-a | Loud days are ranked on the daily **foreign-press** share, divided by that weekday's median share in the same year, outage days removed (I-2); days within 3 days of each other form one episode; the top 30 episodes are taken | fixed rule. Weekday division because 24 of the old top 30 fell on Saturday–Monday (seen) | — |
| Q2-b | An episode counts only if the foreign raw count on its peak day is ≥ 1.5× its trailing 28-day median count | 1.5× is the old case's anchor threshold; a share lift made by a shrinking denominator cannot qualify (seen: a median 34% of old spikes' lift came from the denominator) | fewer than 20 episodes pass: report the number, still label them |
| Q2-c | Labels: for each episode, ArtList `sort=DateDesc` of foreign articles on the peak day (≤ 250); two coders label the class (six classes) and whether Indonesia is the subject | Cohen's κ ≥ 0.70 on class (conventional "substantial agreement") | κ < 0.70: labels reported as uncertain, Q2-d undecidable |
| Q2-d | "Disasters make the world look" | ≥ 50% of passing episodes labelled disasters and accidents, **and** that class's share among loud episodes ≥ 2× its share on ordinary days (from Q3). 50% = "mostly"; 2× = a lift over the base rate | ≤ 33% of episodes: fails; between: "partly" |
| Q2-e | "Mentioned, not about" | report how many episodes have fewer than half their sampled articles about Indonesia. If over a third, the page must say the curve partly counts Indonesia's name in other countries' stories (a second crash of the same plane type, a summit elsewhere listing members) | — |
| Q2-f | Breadth, Kwak and An's measure: the number of source countries whose press names Indonesia on a day, as a share of countries with any monitored press that day | report the top 30 episodes by breadth beside the top 30 by volume and their overlap; "the world looked" is said only of episodes in both lists | overlap under 10 episodes: the page must say volume and breadth disagree |

### 3.3 Question 3: does the world only report our disasters?

Groups: foreign press on Indonesia (R1); Indonesian press; foreign press on each regional peer (Philippines,
Vietnam, Thailand, Malaysia). Decision for the owner: the Indonesian-press baseline as (a) all Indonesian-press
articles (what our press covers) or (b) Indonesian-press articles that name Indonesia (like for like with the
foreign query, but a biased subset: domestic stories rarely name their own country, while institutional names
such as "Bank Indonesia" or "Timnas Indonesia" always do).

| ID | Rule or claim | Pass mark and reason | Fails or undecidable when |
|---|---|---|---|
| Q3-a | Class rules are validated before use: a random sample (fixed seed) of 600 foreign and 300 domestic articles, drawn from random 15-minute windows across 2017–2026 with ArtList `sort=DateAsc`, read by two coders who label class and "about Indonesia" | a class is usable if precision ≥ 0.80 and recall ≥ 0.70 against the coders, κ ≥ 0.70 between coders. The true share is the measured share × precision ÷ recall, a factor between 0.80 and 1.43 under these bounds; shares are corrected by the estimated factor, with bootstrap intervals | a class misses the marks: merged into "other" and named as merged; if the disaster class fails, Q3-b to Q3-d are undecidable |
| Q3-b | "The world mostly reports our disasters" | corrected disaster-and-accident share of foreign coverage ≥ 50%, pooled 2017 to cut-off (the title's "only", read as "mostly") | ≤ 25%: fails ("at most one story in four"); between: "a large part, not most" |
| Q3-c | "More than we do" | foreign minus Indonesian-press disaster share ≥ 5 points, 95% block-bootstrap interval (by week) above zero. With about 100 coded articles per class the correction factor is uncertain by roughly ±10–15%, about ±3 points on a share near 25%, so smaller gaps cannot be told apart | interval includes zero: fails |
| Q3-d | "More than our neighbours" | Indonesia's foreign-press disaster share ≥ 1.25 × the median of the four neighbours' | ≤ 1.0: fails |
| Q3-e | Robustness | Q3-b to Q3-d keep their verdict (i) without automated quake bulletins (titles with a magnitude pattern, or domains posting over 100 such items a month) and (ii) under rule R3 | a verdict flips: reported as fragile |

Implementation note: disasters, economy, politics and tourism via `theme:` lists; sport by keywords (no theme);
culture by keywords plus the few TAX roles; each list fixed in the spec. If the API refuses the theme queries at
the needed windows, the alternative is the GKG in BigQuery (owner decision, cost). Sampling note for Q3-a: draw
random 15-minute windows, not random days. A one-day ArtList sorted by date returns only the first (or last)
250 articles of the UTC day, which is Asian afternoon (or American evening) news, and relevance sorting favours
popular outlets. About 450 ArtList calls are needed for the samples.

### 3.4 Question 9: nickel, BRICS and the new capital

Topic definitions with proximity to cut passing mentions, each validated like Q3-a on 100 hand-coded articles
(precision ≥ 0.80 to use): nickel = `near15:"indonesia nickel"` (plus the R3 variant); BRICS =
`near15:"indonesia brics"`; capital = `(Nusantara OR IKN)` with `near15:"nusantara capital"`, never the bare phrase
"new capital". Event dates come from the context track and are fixed in the spec, as is the list of BRICS
members on the event date (from an official source; membership changed during the window).

| ID | Claim | Pass mark and reason | Fails when |
|---|---|---|---|
| Q9-a | The topic grew in foreign coverage of Indonesia | the change in the topic's share of foreign Indonesia articles, 12 months after the event date minus 12 months before, is larger than the same change at 19 of 20 placebo dates (same 12/12 split; placebo dates drawn with a fixed seed from all dates with 12 months of data on each side, excluding the 24 months around the real date). Placebos absorb the archive's ordinary churn without anyone choosing a number | not above 19 of 20 placebos; undecidable if the topic has fewer than 30 foreign articles in either window |
| Q9-b | It changed who talks about us | the combined share of foreign Indonesia articles from a named country group (BRICS members for BRICS; China and the EU member states for nickel) rises after the date by more than 19 of 20 placebo changes | as above |
| Q9-c | It brought new countries in | the number of source countries whose topic coverage is non-zero in ≥ 6 months of a year rises from 2017–2019 to the last three years by ≥ 50%, counting only countries with monitored press in every year. A count of countries is coarse, so only a large rise means anything | otherwise |
| Q9-d | "How": topic mix and tone of those countries' coverage before and after | descriptive here; tone checks belong to the sentiment track | — |

### 3.5 What the owner must decide

1. Data route: the DOC API from the research VM (free, fragile in 2026), BigQuery GKG (exact topics and source
   domains, paid, reverses D20), or both with the API primary. Also whether to restore the old archive (no new
   question needs it except a stable-outlet panel built from its domain lists).
2. The comparison panel and the name rule (R1 primary, R3 sensitivity; drop or keep Türkiye).
3. The Indonesian-press baseline for question 3, (a) or (b).
4. The class lists, a priority order if one article may count once, and who codes the validation samples (two
   coders, about 1,000 articles for Q3 and 300 for Q9).
5. Which old results the spec lists as seen (section 1.3) and that new checks avoid re-deciding them.

## 4. Risks and traps

- **The API may fail the project.** Load shedding and a planned move of the whole API stack (2026). Mitigation:
  I-1, caching, the stop-and-resume protocol, and a fallback chosen in the spec.
- **Archive drift.** The monitored total fell about 4.4× (seen) for reasons GDELT has not published; crawler,
  geofencing and translation changes altered the mix (1.1). Shares fix level, not mix. The old case found
  Indonesia's own press growing within the archive, which inflates all-press shares; use foreign and
  equal-country measures and demand agreement (Q1-a).
- **Language is not country.** Source country is assigned by focus first (an Indonesia-focused foreign site is
  "Indonesian"); language-based splits confuse Malay and Indonesian, and miss foreign outlets writing in
  Indonesian. Do not call `sourcelang:indonesian` "domestic".
- **Translation.** Search runs on machine translations whose quality drops under load, i.e. on big news days;
  Indonesian never had GDELT's best translation models; the system changed in 2022. Keyword recall in
  non-English press may jump at that date: compare 2021 with 2022 for every series.
- **Mentioned is not about.** A keyword or theme match is co-occurrence. Foreign stories about a crash elsewhere,
  a summit elsewhere or a commodity table name Indonesia in passing. Use `near`/`repeat` for topics, Q2-e for
  loud days.
- **Prolific sources, syndication and duplicates.** The top 10% of sources write about 79% of articles (Kwak and
  An 2016); event redundancy about 20% (Hong et al.). Syndicators are among the largest sources: “the top 10
  media outlets in terms of data volume are MSN, … Reuters, Love Radio, Daily Mail, Yahoo, Times of India”
  [V hong-2025-data], so one wire story can be counted several times. Counts are output, not readership.
  Equal-country and stable-outlet variants limit one site's weight.
- **Bots and templates.** Automated quake bulletins and market tables inflate disaster and economy counts for a
  quake-prone, commodity-exporting country (Q3-e).
- **Themes.** Keyword lists, unpublished; noise themes (`NATURAL_DISASTER_ICE`); no sport theme; crisis lexicon
  built for Twitter; theme list snapshot from 2021.
- **Codes and names.** FIPS, not ISO (SN Singapore vs SG Senegal); country names that are also words (Turkey,
  Chad, Jordan, Georgia), inside other names (New Mexico, Papua New Guinea, South China Sea) or brand names
  (Jakarta EE).
- **Places.** GDELT's geocoder misplaces places and pulls events to capitals (Hammond and Weidmann; seen: Bali
  placed in East Java). Use keyword counts, not geocodes, for places.
- **Weekends, outages and time zones.** Smaller weekend denominators lift Sunday shares; outages lift any share;
  UTC days split Indonesian evenings.
- **Relevance sorting changed** on 16 September 2018; samples must use date sorting to mean the same before and
  after.
- **Small media systems.** Thin or blank countries (East Timor blank in 112 of 116 months, seen) make
  equal-country medians noisy; restrict to countries with monitored press in every year.
- **Seen results.** Many Q1 and Q2 numbers are public on the old pages. Checks that merely re-measure them are
  not blind.

## 5. Seen

Probes of the DOC API, all with the word "chess" (unrelated to every question), from this laptop, with User-Agent
"openstudy.id research (non-commercial)". Raw responses in `…/gdelt/probes/`, log in `probes/log.jsonl`.

| # | Time (UTC) | Request | Result |
|---|---|---|---|
| p01 | 06:27:24 | `chess`, TimelineVolRaw, timespan 3d | HTTP 200 after 14.4 s. JSON keys `query_details` (`title`, `date_resolution: "15m"`) and `timeline` (one series, "Article Count"). Only **2 data points** for 3 days: 2026-10-26 07:15 (value 6, norm 2,529) and 2026-10-27 05:15 (value 4, norm 2,218). Each point carries `date`, `value`, `norm`. Ten matches in three days is low for a common word in 65 languages: either steps without matches are omitted, or the API returned a partial answer under load with HTTP 200. I-1 and I-3 must tell which; a silent partial answer is the worst failure for this case |
| p02 | 06:27:36 | `chess`, TimelineVolRaw, 2017-01-01 to 2017-01-10 | HTTP 429 after 11.4 s, plain text (444 bytes) beginning “Please limit requests to one every 5 seconds or contact” [V probes], then links to the ngrams dataset and GDELT's newsletter |
| p03 | 06:27:51 | `chess`, TimelineVol, 2016-12-01 to 2016-12-15 (pre-archive) | HTTP 429 (same text); the pre-2017 refusal message remains unknown |
| p04 | 06:28:05 | `chess`, TimelineSourceCountry, 2026-10-01 to 10-10 | HTTP 429 |
| p05 | 06:28:22 | `chess sourcecountry:US`, TimelineVolRaw, same window | HTTP 429 |
| p06 | 06:28:36 | `chess`, TimelineVolRaw, same window | HTTP 429 |
| p06 | 06:35:03 | repeat after 6.5 min, 25 s gaps from here on | HTTP 429 after 12.3 s |
| p05 | 06:35:39 | repeat | HTTP 429; run stopped after two refusals |
| p06 | 06:39:59 | single retry after 4 min | HTTP 429 after 10.9 s |
| p06 | 06:51:07 | single retry after 11 min | HTTP 429 after 15.6 s |
| p18 | 06:51:59 | `chess`, TimelineVolRaw, timespan 1w (a relative window, like p01) | HTTP 429 after 12.1 s |
| p19 | 07:00:13 | exactly the p01 request again | HTTP 429 after 13.6 s: the refusal is not about the query's shape |
| p19 | 07:31:18 | the p01 request after a 31-minute rest | HTTP 429 after 17.2 s |
| p07 | 07:32:00 | `sourcecountry:IC` alone (operator-only query), TimelineVolRaw, 2026-10-01 to 10-10 | HTTP 429 after 16.4 s; run stopped after two refusals |

Not yet answered because of the refusals: operator-only queries (p07, refused), ArtList fields (p08), tone and tone
chart shapes (p09, p10), TimelineLang series names (p11), a theme-only query (p12), error texts for a lone
parenthesised word and a two-letter word (p13, p14), TimelineVolInfo (p15), `sourcelang:` (p16), country by
name (p17). These are I-3/I-4 material and should be the first calls of the pull, not of the analysis.

Other calls: one Web NGrams minute (`20261029000100`, table of contents 242 KB with 1,774 articles and the
7 MB quadgram file), read only for its fields and to see that a German article's quadgrams are in German; the
World Bank API (population and GDP 2024 for all countries, three calls) to rank comparison countries; GDELT
documentation pages, lookups and codebooks; papers. None returns anything about Indonesia's news coverage.

Old-case records read (section 1.3): README, spec, `pipeline/*.py`, and every committed JSON listed there.
Nothing was restored from GCS.

## Sources (saved copies under `…/scratchpad/news-research/gdelt/sources/`)

| Folder | Source |
|---|---|
| doc2-api | GDELT, "GDELT DOC 2.0 API Debuts!", 20 Jun 2017, https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/ |
| blog-doc-geo-full-year | GDELT, "DOC & GEO 2.0 API Updates: Full Year Searching And More!", 8 Jan 2018, https://blog.gdeltproject.org/doc-geo-2-0-api-updates-full-year-searching-and-more/ |
| blog-doc-1-5-year | GDELT, "DOC 2.0 Updates: 1.5 Year Searching…", 18 May 2018, https://blog.gdeltproject.org/doc-2-0-updates-1-5-year-searching-and-updated-mobile-interface/ |
| blog-translingual | GDELT, "GDELT Translingual: Translating the Planet", 19 Feb 2015, https://blog.gdeltproject.org/gdelt-translingual-translating-the-planet/ |
| blog-p15129 | GDELT, "Translingual 2.0 Now Online", 13 Jan 2022, https://blog.gdeltproject.org/?p=15129 |
| blog-mapping-the-media | GDELT, "Mapping The Media: A Geographic Lookup Of GDELT's Sources", 14 May 2018, https://blog.gdeltproject.org/mapping-the-media-a-geographic-lookup-of-gdelts-sources/ |
| blog-gen3-crawlers | GDELT, "GDELT 3.0: GEN 3 Crawlers…", 16 Jul 2018, https://blog.gdeltproject.org/?p=5039 |
| blog-gdelt3-coming | GDELT, "GDELT 3.0 Coming Soon", 16 Nov 2020, https://blog.gdeltproject.org/gdelt-3-0-coming-soon/ |
| blog-geo-routing | GDELT, crawler routing post, 28 Mar 2021, https://blog.gdeltproject.org/?p=13406 |
| blog-http451 | GDELT, "GDELT 3.0: HTTP 451 Errors Completely Disappear", 5 Apr 2021, https://blog.gdeltproject.org/gdelt-3-0-http-451-errors-completely-disappear/ |
| blog-spanner | GDELT, "Scaling GDELT For A New Era: Migrating To Spanner…", 18 Apr 2026, https://blog.gdeltproject.org/scaling-gdelt-for-a-new-era-migrating-to-spanner-with-agentic-interactive-gemini/ |
| blog-web-ngrams | GDELT, "Using The New Web NGrams Dataset To Find Relevant Coverage", 30 Jun 2026, https://blog.gdeltproject.org/using-the-new-web-ngrams-dataset-to-find-relevant-coverage/ |
| blog-protest-trends | GDELT, "Mapping Global Protest Trends 1979-2019…", https://blog.gdeltproject.org/mapping-global-protest-trends-1979-2019-through-one-billion-news-articles/ |
| blog-crisislex | GDELT, "CrisisLex Taxonomies Now Available in GKG", 7 Jul 2015, https://blog.gdeltproject.org/crisislex-taxonomies-now-available-in-gkg/ |
| blog-wb-taxonomy | GDELT, "World Bank Group Topical Taxonomy Now in GKG", 2 Mar 2015, https://blog.gdeltproject.org/world-bank-group-topical-taxonomy-now-in-gkg/ |
| blog-100-themes | GDELT, "Over 100 New GKG Themes Added", 19 Dec 2014, https://blog.gdeltproject.org/over-100-new-gkg-themes-added/ |
| blog-front, blog-feed | GDELT blog front page and RSS feed, fetched 29 Oct 2026 |
| gdelt-about, gdelt-data-page | https://www.gdeltproject.org/about.html, https://www.gdeltproject.org/data.html |
| gkg-codebook-v10, gkg-codebook-v21, event-codebook-v2 | GDELT codebooks (GKG 1.0, GKG 2.1, Event 2.0), https://data.gdeltproject.org/documentation/ |
| lookup-gkgthemes, lookup-countries, lookup-languages | https://data.gdeltproject.org/api/v2/guides/LOOKUP-GKGTHEMES.TXT, LOOKUP-COUNTRIES.TXT, LOOKUP-LANGUAGES.TXT |
| kwak-an-2014-socinfo | Kwak, H. and An, J. (2014). A First Look at Global News Coverage of Disasters by Using the GDELT Dataset. SocInfo, LNCS 8851, 300–308. https://soda-labo.github.io/downloads/kwak2014first.pdf |
| kwak-an-2014-arxiv | Kwak and An, Understanding News Geography and Major Determinants of Global News Coverage of Disasters, https://arxiv.org/pdf/1410.3710 |
| kwak-an-2016-two-tales | Kwak and An (2016), Two Tales of the World, https://arxiv.org/pdf/1603.01979 |
| hammond-weidmann-2014 | Hammond, J. and Weidmann, N.B. (2014). Research & Politics 1(2), doi:10.1177/2053168014539924, KOPS copy https://kops.uni-konstanz.de/bitstreams/0ea769ec-17ff-4ef7-86cb-fc3e1961884f/download |
| wang-2016-science | Wang, Kennedy, Lazer, Ramakrishnan (2016). Science 353(6307), 1502–1503, doi:10.1126/science.aaf6758, https://people.cs.vt.edu/~naren/papers/1502.full.pdf |
| hong-2025-data | Hong, Fu, Zhang, Pan (2025). Data 10(10), 158, doi:10.3390/data10100158, https://mdpi-res.com/d_attachment/data/data-10-00158/article_deploy/data-10-00158.pdf |
| grasland-2020 | Grasland, C. (2020). International news flows theory revisited… https://arxiv.org/pdf/1810.04912 |
| scirep-2024-news-spreading | Alipour et al. (2024). The drivers of global news spreading patterns. Sci Rep, doi:10.1038/s41598-024-52076-6 |
| globe-review | Saz-Carranza, Maturana, Quer, The Empirical Use of GDELT Big Data in Academic Research (GLOBE), https://www.globe-project.eu/the-empirical-use-of-gdelt-big-data-in-academic-research_13809.pdf |
| pulselab-ugm-2018 | Aritenang, Herwanto, Suhermi, Amin, Frederika, Shaping Regional Development Policy Through News Coverage, https://datascience.mipa.ugm.ac.id/wp-content/uploads/sites/1218/2018/11/pulselab-jakarta-technical.pdf |
| gkg-reconstruction-2026 | Klimin et al., Agreement Between Reconstructed and Native GDELT GKG Records, https://arxiv.org/abs/2610.35358 |
| wb-pop-gdp-2024, wb-licence | World Bank API SP.POP.TOTL and NY.GDP.MKTP.CD (2024); https://datacatalog.worldbank.org/public-licenses |
| wiki-Jakarta_EE, wiki-Nusantara_term, wiki-New_Administrative_Capital | Wikipedia REST summaries (CC BY-SA 4.0) |
| probes | this track's API probe responses |
