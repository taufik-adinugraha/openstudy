# Q6, Q7, Q8 · Who reads and who visits: Wikipedia readers, foreign visitors, Bali, and the Indonesian topics read abroad

Research note for the news-attention revamp ("Does the world only notice Indonesia when disaster strikes?"). Scope: the reading and visiting halves of question 6 (who pays attention, by country), question 7 (is Bali more famous than Indonesia?) and question 8 (which Indonesian topics the world reads most). Who *writes* and how warmly belongs to the news tracks. Researched 29 October 2026. Nothing here answers a question: no Bali-against-Indonesia figure, no ranking of reader or visitor countries, no topic ranking and no trend was computed (see section 5, "Seen").

Tags: [V] quote copied from a saved copy and confirmed by `scripts/check_quotes.py`; [F] from a fetch summary; [S] from a search snippet; [T] headline only; [probe] something this research observed through an API call (listed in section 5); [inferred] my reading, not stated by the source. Saved copies are in the track's scratch folder, `…/scratchpad/news-research/reading-visiting/` (`src/<key>/`, `probes/<key>/`). The key after `V:` is that folder; the sources table at the end gives each key's URL.

## Summary

1. **Readers by language are easy; readers by country are possible but heavy.** The Wikimedia Analytics API gives daily views per article, per language edition, from 1 July 2015, split into human ("user"), self-declared crawlers ("spider") and heuristically detected bots ("automated"), under CC0. Country of the reader exists only in Wikimedia's differentially private (DP) daily files: every country × project × page above a threshold, 1 July 2015 to yesterday, about 44 GB in 4,133 daily files [probe]. That has to run on the research VM, not the laptop.
2. **The country files are three different instruments.** Release thresholds and counting rules change on 9 Feb 2017 and 6 Feb 2023 (all views above 3,500, then above 450, then the first 10 unique views per device per day above 90), with smaller breaks on 25 May 2023 and 15 Feb 2024. Country shares are comparable within a regime, never across one. The cleanest window is the current regime after 19 Sep 2023 (before that the United States is missing).
3. **Some readers can never be seen.** Wikimedia publishes nothing about readers in 16 countries, among them China, Hong Kong, Macao, Vietnam, Myanmar, Russia and Saudi Arabia. Countries rated medium or higher risk (in 2026 these include Cambodia, Laos, Bangladesh, Pakistan, Türkiye, Egypt and the UAE) are published only from 15 Feb 2024, behind thresholds of 550 or 1,000. Any "who reads" ranking is a ranking of the rest of the world and must say so.
4. **Language is not country, and Indonesia is a big reader of English.** Wikimedia's own figures (January 2021 data, shown on Meta) say about 92% of Indonesian Wikipedia's views come from Indonesia, about 37% of Indonesia's Wikipedia views go to English Wikipedia, and only about 3% of Malay Wikipedia's views come from Indonesia. English views of Indonesian topics are therefore partly Indonesian. "Abroad" should be measured by the reader's country (DP files); "outside Indonesia's languages" is a useful cross-check, not the same thing.
5. **Bots and data losses cut fixed holes.** WMF recommends dropping June 2021 to January 2022 (US views under-reported by up to 21%). November 2025 carries an uncorrected bot surge geolocated to Vietnam, the United States, the Philippines and India. Bot rules changed in April 2020, March 2025 and April 2026. Human views are also falling (in 2025 about 8% below the same months of 2024, by WMF's account), so every measure must be a share, never a raw count.
6. **Bali is two Wikidata items, split differently in each language.** The items are Bali province (Q3125978) and Bali island (Q4648). The article titled "Bali" is the island in French, Spanish, Russian, Italian and Portuguese, and the province in English, German and Indonesian. Several languages (English, Japanese, Chinese, Korean, Dutch, Polish, Malay, Arabic) have separate articles for both, and some have only one [probe]. The fair comparison sums both items and all their redirects, language by language, against Indonesia (Q252) and its redirects. Redirect views are not small: on one day in 2016 the redirect "Barack_obama" drew more views than "Barack_Obama".
7. **Who visits: BPS has monthly visits by passport, January 2017 to August 2026** (WebAPI variable 1470, 248 categories) [probe]. That covers the old case's whole GDELT window. Earlier nationality tables (variables 351, 798, 1821) are listed in the WebAPI but returned no data on 29 Oct 2026 [probe]. BPS Bali publishes "foreign visitors to Bali and Indonesia, 1969–2025" and "direct arrivals to Bali by nationality, 2019–2024" as static tables. Since October 2016 the counts include mobile-phone (MPD) estimates at border regencies. Same-day excursionists are counted; nationality is not residence. UN Tourism's free bulk file has regions only, and its terms forbid redistribution.
8. **Q8 can be chosen by rule.** Wikidata (CC0) links items to Indonesia through country (P17, 559,862 items [probe]), citizenship (P27), country of origin (P495), indigenous to (P2341), endemic to (P183) and country for sport (P1532). Joining that set to Wikipedia sitelinks timed out at 60 s on the public query service [probe]. Build it instead from the QIDs that actually appear in the DP files, with batched entity lookups. Rank three ways: readers outside Indonesia (DP), views outside the editions in Indonesia's own languages (API; 16 proposed, with Malay and Tetun reported apart), and breadth across countries, as in Pantheon's "effective number of languages".
9. **Published work points in two directions.** Readers favour their own region (self-focus), so neighbours will dominate raw counts. Reading also follows travel: mobile views of a place track same-day hotel stays, and Ukrainian-language views of Polish cities rose after refugees crossed the border. Visitors therefore inflate "readers" of Bali, and visitors in Bali count as readers *in Indonesia*. A DFAT-commissioned Newspoll survey, reported in September 2013, found nearly 30% of Australians did not know Bali is part of Indonesia.

## 1. What is known

### 1.1 Language editions are audiences, not countries

- Wikimedia, announcing the country files: projects “roughly map to languages in the Wikimedia ecosystem, and countries and languages are very different.” [V: src/diff-2023-dp] Its example: in Nigeria the election winner was the 5th most-viewed article on English Wikipedia, while “Across all of English Wikipedia, Tinubu ranked 850th.” [V: src/diff-2023-dp] One language edition can hide a country's attention entirely inside a global total.
- Johnson & Lescak (WMF, 2022): “The Wikipedia projects are divided up by language and not geography.” [V: src/arxiv-2204.02483] English, French and Arabic sit at one end: “On one end are languages like English, French, or Arabic that have been associated with colonialism or large diasporas and thus are home to editors from many different countries and social contexts.” [V: src/arxiv-2204.02483]
- Lemmerich et al. (WSDM 2019), surveying readers in 14 languages, split their analysis by country “Since a single Wikipedia language can be viewed in multiple countries” [V: src/arxiv-1812.00474].
- Indonesia specifically. Meta's page on the Wikimedia movement in Indonesia shows, for the largest project read from Indonesia: “Roughly 92% of Indonesian ⧼wikibase-otherprojects-4⧽ pageviews come from readers located in the country” [V: src/meta-wm-indonesia]. For English: “Roughly 37% of pageviews from the country are of English ⧼wikibase-otherprojects-4⧽” [V: src/meta-wm-indonesia]. For Malay: “Roughly 3% of Malay ⧼wikibase-otherprojects-4⧽ pageviews come from readers located in the country” [V: src/meta-wm-indonesia]. The ⧼…⧽ label is an unrendered project name on the page. The 123M-a-month and 77M-a-month rows are Indonesian and English Wikipedia by size [inferred].
  - The infobox reads the most recent Commons table, by the code “findMostRecentMonthWithData( 'Pageviews-by-country-monthly-$1.tab' )” [V: src/meta-module-infobox-country]. Only two such tables exist, January 2020 and January 2021 [probe], so the figures are January 2021 data [inferred]. That table's source line says “Imported from the top-by-country Wikimedia API” [V: src/commons-pv-by-country-2021-01].
  - The same page lists 18 Wikipedias in languages of Indonesia (id, jv, map-bms, su, bug, bjn, ace, min, gor, ban, mad, nia, btm, bbc, bew, kge, ms, tet). It notes that Indonesian “is spoken in neighboring countries such as Malaysia, Brunei, Timor Leste, Singapore, Papua New Guinea, etc. as well.” [V: src/meta-wm-indonesia]

### 1.2 Readers look at their own region first

- Hecht & Gergle (2009) named the bias on the writing side: “We define self-focus bias as occurring when contributors to a knowledge repository encode information that is important and correct to them and a large proportion of contributors to the same repository, but not important and correct to contributors of similar repositories.” [V: src/hecht-gergle-2009]
- Green (Wiki Workshop 2026) used the DP country files for October 2025: “Our primary finding to date is that readers demonstrate substantial self-focus in the geographic regions associated with the articles they view.” [V: src/wikiworkshop2026-47] He describes the files: “To protect reader privacy, the WMF adds noise and removes information about some articles and countries.” [V: src/wikiworkshop2026-47]
- Meier (WebSci 2024) used the same files for 3,965 climate-change items across 213 countries, 2017–2022: “We take advantage of Wikimedia Foundation's differentially-private daily pageview dataset, which makes it possible to study Wikipedia viewing behavior in a language edition agnostic way and on a per-country basis.” [V: src/aau-climate-dp] He found “countries from the global north displaying greater traffic compared to the global south” [V: src/aau-climate-dp]. Raw counts mostly measure internet size, so each country's reading must be divided by that country's total reading.

Consequence for Q6: the countries that read most about Indonesia, in raw views, will be big internet countries and neighbours whatever the truth about interest. The measure has to be intensity: the share of each country's Wikipedia reading that is about Indonesia.

### 1.3 Measuring fame across languages

Pantheon (Yu et al., *Scientific Data* 2016) ranks globally known people by how many language editions cover them (L). Its index also counts “the number of non-English Wikipedia pageviews ( v NE ) to further reduce any English bias” [V: src/pantheon-sdata2015]. It uses “an L* measure that adjusts L by accounting for the concentration of pageviews among different languages (to discount characters with pageviews mostly in a few languages, see equation (1))” [V: src/pantheon-sdata2015]. L* is the exponential of the entropy of views across languages. Q8 can borrow the idea twice: count views outside a home set, and measure breadth across countries as an "effective number of reader countries".

### 1.4 Reading follows travel

- Eustache & Favier (AIM 2026; arXiv 2606.29991), summarised by PSL: “mobile pageviews are more likely to reflect situated, on-site information needs than desktop views.” [V: src/psl-wiki-tourism] Across 704 French cities, “mobile pageviews are positively associated with same-day hotel demand and dominate desktop traffic when both enter jointly.” [V: src/psl-wiki-tourism]
- Ukrainian refugees (arXiv 2512.01692): views of Ukrainian-language articles were “used as a proxy for information-seeking by Ukrainians” [V: src/arxiv-2512.01692-abs]. “Refugee border crossings occurred before increases in Ukrainian-language views of Polish city articles, indicating that information-seeking surged after displacement.” [V: src/arxiv-2512.01692-abs] A language edition can stand for a nation when the language is national, and reading can follow presence rather than precede it.
- Tourism forecasting. Alis, Letchford, Moat & Preis (WebSci 2015) used page views to estimate UK tourism statistics [S]. A 2019 study of the Valencian Community found Google Trends more useful than Wikipedia page views for forecasting arrivals [S]. No published study was found that matches language editions to visitors' origin countries.

For Bali this cuts both ways. Part of the reading of "Bali" is trip planning or reading on the island, so readers and visitors are entangled. A tourist reading in Bali is geolocated to Indonesia and counts as an Indonesian reader in the DP files.

### 1.5 Bali and Indonesia

- Devpolicy Blog, 10 September 2013, on a DFAT-commissioned Newspoll survey: “Nearly 30 percent of Australians don’t know that Bali is part of Indonesia.” [V: src/devpolicy-2013-dfat] It is the only survey figure found. It covers one country and is old.
- The Wikidata structure itself is part of the answer's mechanics. Searching "Bali" returns Q3125978 "province of Indonesia" and Q4648 "island in Bali Province, Indonesia", plus namesakes such as Bali District (New Taipei, Taiwan, Q570079), a Bali in Ituri (DR Congo), a subdistrict in Dompu (NTB), a family name and a record label [probe].
- No published measurement of "Bali more famous than Indonesia" was found. The phrase lives in travel blogs [S].

### 1.6 What is not known

No study found ranks the countries that read about Indonesia, or the Indonesian topics read abroad. English Wikipedia's "WikiProject Indonesia/Popular pages" is a bot-made monthly list of the most-viewed articles tagged by that project. It is an English-only answer to part of Q8, so it was **not opened**. The spec can use it after the freeze as an independent check on the topic universe (check W-7).

## 2. The data

| Source | Coverage | Access | Main limits | Licence | Serves |
|---|---|---|---|---|---|
| Analytics API, per-article | Each article in each wiki, daily or monthly, from 1 Jul 2015 | REST, no key; User-Agent required; 200 requests/min | By URL title (redirects separate); zeros omitted; "user" still holds undetected bots | CC0 | Q7 by language, Q8 by language |
| Analytics API, top-by-country | Each wiki's views split by reader country, monthly, from May 2015 [probe] | REST | Bucketed views plus a rounded ceiling; countries above 100 views; protected countries removed, leaving rank gaps | CC0 | Language-to-country calibration |
| Analytics API, top-per-country | Top 1,000 pages per country per day across all wikis, from 1 Jan 2021 [probe] | REST | Pages above 1,000 views only; some days missing | CC0 | Not suitable (too coarse) |
| DP country × project × page | Daily, 1 Jul 2015 → yesterday; three regimes | Static TSV files, ~44 GB; no header | Thresholds 3,500 / 450 / 90–1,000; noise; 16 countries never published | Not stated on the dataset; WMF says Analytics datasets are CC0 unless otherwise specified | Q6 readers by country, Q7 by country, Q8 abroad |
| Pageview complete dumps | Per article, per wiki, monthly or daily, Dec 2007 → | bz2 files, about 6.3 GB per month for "user" | Volume; title-keyed | CC0 | Bulk alternative to the API for Q8 |
| Clickstream | Referrer → article pairs, monthly, 40 wikis incl. id and ms [probe] | TSV, ~0.5–480 MB per wiki-month | Pairs below a threshold dropped (not checked here) | CC0 | Optional for Q7: how readers reach "Bali" |
| Wikidata + query service | Items, properties, sitelinks | SPARQL (60 s limit), entity API, dumps | Timeouts on large joins; incomplete statements | CC0 | Q8 universe; Q7 item titles |
| BPS WebAPI | Visits by passport, monthly 2017–Aug 2026; by entry point, monthly 2008–2026; Bali by entry point and region | REST with a registered key (repository `.env`) | No nationality series before 2017 through the API; MPD and excursionists included | Free, non-commercial; attribution line required | Q6 visitors, Q7 visitors |
| BPS static tables and publications | Bali vs Indonesia 1969–2025; Bali by nationality 2019–2024; yearly books 2008–2025 | Static tables via WebAPI; PDFs | Tables in HTML or PDF; revisions | BPS terms | Q7 visitors; methods |
| UN Tourism bulk | Inbound by region of residence, 1995–2022 for Indonesia | Free zip, 8.9 MB | Regions only, no origin countries | Personal, non-commercial; no redistribution or derivatives | Not usable on the site |
| GDELT DOC 2.0 API | News since 1 Jan 2017, 65 languages translated | Keyless; one call per 12 s | Negation queries slow; per-year windows needed | Free with attribution (news tracks) | Q7 news side |

### 2.1 Wikimedia Analytics API

- **Coverage.** “These endpoints serve data starting on July 1, 2015.” [V: src/wm-analytics-api] A request starting 30 June 2015 returned 1 July onward [probe]. Before that, only project totals exist ("legacy pagecounts", January 2008 to July 2016, bots included), plus per-article dumps from December 2007 (see 2.3).
- **Agent types.** “Page views associated with user agents that self-identify as bots receive the spider category.” [V: src/wm-analytics-api] “Other automated traffic, identified as such based on a set of heuristics, receives the automated category instead.” [V: src/wm-analytics-api]
  - The automated class dates from 29 April 2020: “Add the automated agent type for page views identified as bots based on a set of heuristics, as opposed to the spider agent type that identifies bots based on user agent.” [V: src/wm-analytics-api] Before then, "user" presumably contains traffic that would later be called automated [inferred].
  - On an ordinary day, the probe article (English "Albert Einstein", 1 Oct 2026) had 9,698 user, 1,256 spider and 1,562 automated views; together they equal the 12,516 all-agents views [probe].
  - The detector is now private: “we consider the details of KAPOW to be private, including its code, detailed documentation and output data.” [V: src/wt-botdetection]
- **Redirects.** “Redirects, particularly redirects based on alternate spellings of a page title, aren't counted as views of the actual page.” [V: src/wm-analytics-api] Wikitech's example for 1 Jan 2016: "Barack_Obama" “returns 26166 pageviews, whereas its redirect page” “returns 30415 pageviews for the same period.” [V: src/wt-redirects] Redirects “do not alter global counts, or counts per project, but they alter per article analyses.” [V: src/wt-redirects] The MediaWiki API lists an article's redirects in one call: 25 for English "Albert Einstein" [probe].
- **Zeros and gaps.** “404 not found responses from the API can mean that there are 0 page views for the given project, time span and filters specified in the query.” [V: src/wm-analytics-api] “zero values are omitted from API responses.” [V: src/wm-analytics-api] A monthly request whose end falls inside a month returned that month as a partial month: October 2026 came back with one day's views [probe]. Request complete months only.
- **Country split per wiki (top-by-country).** “The API only returns page view data for countries with more than 100 page views in the requested time period.” [V: src/wm-analytics-api] “Page view values are given in a bucketed format” [V: src/wm-analytics-api].
  - Each row also carries a "views_ceil" value that looks rounded up to the nearest 1,000 [probe, inferred].
  - For Dutch Wikipedia in September 2026, 178 countries came back, with ranks running to 214. Russia, China, Vietnam, Iran, Saudi Arabia, Türkiye, the UAE, Pakistan and Egypt were absent while their ranks were kept as gaps [probe].
  - The row count fell from 203 (2015) to 178 (2026) [probe]. The set of countries shown changes over time.
- **Top pages per country.** The endpoint “Lists the 1000 most-viewed pages for a given country, across all Wikimedia projects, excluding page views from bots and web crawlers.” [V: src/wm-pageviews-spec] It “omits countries and pages with 1000 or fewer views.” [V: src/wm-pageviews-spec] The data start on 1 January 2021, and some days are missing (1 Oct 2026 returned 404) [probe]. One probe day showed rank 1 in the Netherlands as "Яндекс" on Russian Wikipedia (ceiling 96,100), which reads like undetected automated traffic [probe]. This endpoint is too coarse for Indonesian topics and is not proposed.
- **Rules of access.** “The API requires an HTTP User-Agent header for all requests.” [V: src/wm-analytics-api] “To stay within a safe request rate, wait for each request to finish before sending another request.” [V: src/wm-analytics-api] The 2026 limits are 200 requests a minute for “Unauthenticated bot requests with a compliant User-Agent header” [V: src/mw-ratelimits]. Clients should “limit the number of concurrent requests to 3 or fewer.” [V: src/mw-ratelimits] Those limits “are new in 2026 and are subject to experimentation and change.” [V: src/mw-ratelimits]
- **Licence.** “Data provided by the API is available under the CC0 1.0 license” [V: src/wm-analytics-api]. Free to compute from, quote and republish.

### 2.2 The differentially private country files (DP)

The three releases, from their READMEs (sizes from the directory listings, 29 Oct 2026 [probe]):

| Release | Dates | Rule | Released rows | Files |
|---|---|---|---|---|
| Pre-2017 | 1 Jul 2015 – 8 Feb 2017 | All pageviews on pages above 150 global views; Laplace noise, scale 300 | above 3,500 | 589 files, 0.2 GB, no page ids, no QIDs |
| Historical | 9 Feb 2017 – 5 Feb 2023 | Same; Laplace noise, scale 30 | above 450 | 2,183 files, 13.2 GB; five days missing (2017-06-26, 2017-07-24, 2020-07-19, 2020-07-20, 2022-10-19) |
| Current | 6 Feb 2023 → (last file 2026-10-28) | First 10 unique views per device per day; Gaussian noise; stricter human filter from 25 May 2023 | above 90 / 550 / 1,000 by country risk | 1,361 files, 30.4 GB, median 22 MB a day |

- Quotes for the rules:
  - Pre-2017: “Threshold the data so that only rows with >3500 pageviews are released.” [V: src/dp-cpph-pre2017-readme]
  - Historical: “Threshold the data so that only rows with >450 pageviews are released.” [V: src/dp-cpph-readme]
  - Current: “Threshold the data so that only rows with >90 pageviews (for lower risk countries — >550 pageviews and >1000 pageviews for medium and higher risk countries, respectively) are released.” [V: src/dp-cpp-readme] It counts “whether a given pageview was one of the first 10 unique pageviews for a given device in a given day.” [V: src/dp-cpp-readme]
- **Why the releases break.** Before February 2017, “WMF's internal systems did not drop edit previews from the pageview_hourly table, and did not log page_ids.” [V: src/dp-cpph-pre2017-readme] From 25 May 2023, “a more aggressive filter was used to only retrieve human-contributed views, not bot/web indexer views.” [V: src/dp-cpp-readme]
- **Holes.**
  - “data from the United States was not published from 6 Feb 2023 to 19 Sep 2023.” [V: src/dp-cpp-readme] Seven further days of 2023 were rebuilt with the older method.
  - Medium- and higher-risk countries joined only from 15 Feb 2024.
- **Accuracy (current).** “Median relative error: ≤6% for lower risk, ≤7% for medium risk, ≤8% for higher risk.” [V: src/dp-cpp-readme] Values near the threshold are the likeliest to be spurious.
- **Columns** [probe]: country name, ISO-2 code, project, page_id, page_title, Wikidata QID, count. There is no header row. Pre-2017 rows have an empty page_id and no QID.
  - “item_id (If existing, the cross-project Wikidata QID for the page. If not existing, an empty string.)” [V: src/dp-cpp-readme]
  - “There are more page titles than page_ids (because of title changes, redirects, etc.).” [V: src/dp-cpp-readme] Rows are keyed by page id, so redirect traffic probably lands on the target's id, unlike the per-article API [inferred; to verify on the VM with a control page].
  - A current daily file holds about 279,000 rows, a 2020 file about 98,000, a 2016 file about 5,000 [probe].
- **Unpublished countries.** “In 2026, the country and territory protection list is as follows:” [V: src/country-territory-protection-list]
  - Not published: “too risky to publish data about: Afghanistan, Belarus, China, Cuba, Eritrea, Hong Kong, Iran, Macao, Myanmar, North Korea, Russia, Saudi Arabia, Syria, Turkmenistan, Vietnam, and Venezuela.” [V: src/country-territory-protection-list]
  - Medium risk includes “Bangladesh, Bhutan, Cambodia, Ethiopia, Honduras, Iraq, Kazakhstan, Laos, and Rwanda.” [V: src/country-territory-protection-list]
  - The list is revised every year, so the set of visible countries moves.
- **Access.** One day is one file of 17–34 MB. The server ignored a byte-range request and sent the whole file [probe], so even a peek costs a full day's file. Two ways to use it:
  - Stream every day once on the research VM, keep only rows whose QID is in the frozen universe (plus each country's daily total for the denominator), then delete the file.
  - Or sample days (for example every 7th day) if the VM budget is tight.
- **Licence.** None of the three READMEs states one. WMF's dumps site says “All Analytics datasets are available under the Creative Commons Zero (CC0) public domain dedication” [V: src/dumps-legal], unless otherwise specified, and the Analytics API itself is CC0. Treat the files as CC0 for computing and showing derived numbers; the owner may want a one-line confirmation from WMF before republishing rows.
- **Purpose fits Q6.** The release paper (Adeleye et al., arXiv 2308.16298) says WMF “started publishing these statistics with finer granularity, including the country of origin in the daily counts of page views.” [V: src/arxiv-2308.16298]

### 2.3 Dumps (bulk alternative and clickstream)

- Pageview complete: “Data spans from December 2007 to the present with a uniform format and compression.” [V: src/dumps-pageview-complete-readme] “From 2020 on, it includes numbers on agents detected through our bot detection filters” [V: src/dumps-pageview-complete-readme]. The monthly "user" file for September 2026 is 6.33 GB (bz2) and the "automated" file 8.80 GB [probe]. The "user" files alone cost about 75 GB a year, so the API is cheaper for a capped list of articles, and the dumps only pay off if Q8 needs tens of thousands of articles in every language.
- Clickstream “shows how people get to a Wikipedia article and what links they click on, in aggregate.” [V: src/dumps-clickstream-readme] The readme still says five languages, but September 2026 has files for 40 wikis, including id and ms [probe]. Optional for Q7: what share of arrivals at "Bali" come from the "Indonesia" article, and the reverse.

### 2.4 Wikidata

- **Licence.** Structured data “is released into the public domain under Creative Commons Zero” [V: src/wikidata-licensing].
- **Limits.**
  - “There is a hard query deadline configured which is set to 60 seconds” [V: src/wdqs-user-manual], and “One client (user agent + IP) is allowed 60 seconds of processing time each 60 seconds” [V: src/wdqs-user-manual].
  - Scholarly articles live in a separate graph since then: “The split happened on 9 May 2025” [V: src/wdqs-graph-split]. That does not matter for this universe.
- **Properties for the Q8 universe** (labels and descriptions from the entity API [probe]):
  - P17 country: “sovereign state that this subject item is in (not to be used for human beings)” [V: probes/wd]
  - P27 country of citizenship
  - P495 country of origin: “country of origin of this item (creative work, food, phrase, product, etc.)” [V: probes/wd]
  - P2341 indigenous to: “place or ethnic group where a language, art genre, cultural tradition or expression, cooking style or food, or biological species or variety is found (or was originally found)” [V: probes/wd]
  - P183 endemic to; P1532 country for sport; P131 located in the administrative territorial entity
- **Sizes** [probe]: 559,862 items with P17 = Indonesia (counted in 6.2 s), 113,915 with P27 = Indonesia, 30,366 with P495 = Indonesia. Joining P17 items to their Wikipedia sitelinks hit the 60 s limit (HTTP 504). Many P17 items are probably villages and other small places without articles [inferred, not checked]. Build the universe the other way round:
  1. Take every QID that appears in the DP files or the top views of the chosen window.
  2. Fetch their claims through `wbgetentities` in batches of 50.
  3. Keep the items that meet the frozen rule.
- **Bali's items in 20 languages** [probe]:

| | en | de | fr | ja | zh | ru | ko | nl | es | it | pt | id | jv | su | ms | ar | hi | th | vi | pl |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Province Q3125978 | Bali | Bali | Bali (province) | バリ州 | 巴厘省 | Бали (провинция) | 발리주 | Bali (provincie) | Provincia de Bali | – | – | Bali | Bali | Bali | Bali (provinsi) | بالي | बाली | จังหวัดบาหลี | Bali | Bali (prowincja) |
| Island Q4648 | Bali (island) | – | Bali | バリ島 | 峇厘岛 | Бали | 발리섬 | Bali (eiland) | Bali | Bali | Bali | Pulau Bali | Pulo Bali | – | Bali (pulau) | بالي (جزيرة) | – | – | – | Bali (wyspa) |

  Indonesia (Q252) is one item in every language. The same word "Bali" is the province in some languages and the island in others, and some languages have only one of the two. Counting the article titled "Bali" would compare different things in different languages; summing both items is the fair rule.

### 2.5 BPS: foreign visitors

WebAPI tables found [probe]:

| Table | What | Years | Notes |
|---|---|---|---|
| 1470 | Monthly visits by passport held, 248 categories (countries, "Indonesia", "Stateless", "Lain-lain", regional subtotals) | 2017 – Aug 2026 | Note: “Sumber: Kementerian Imigrasi dan Permasyarakatan (Direktorat Jendral Imigrasi) dan Mobile Positioning Data, diolah.” [V: probes/bps]; updated 15 Oct 2026 |
| 1150 | Monthly visits by entry point, 35 rows (16 air incl. Ngurah Rai; 7 sea incl. Tanjung Benoa; 6 land; totals) | 2008 – 2026 | “Mulai tahun 2020 data pintu masuk Tanjung Mas digabung dengan Pintu masuk laut lainnya.” [V: probes/bps]; Adi Sucipto includes YIA |
| 1821, 351, 798 | Visits by nationality, yearly | 2006–2024, 2000–2014, 2002–2014 (listed) | Data endpoint returned empty for every year tried |
| 5100: 106 | Monthly visits to Bali by entry (Ngurah Rai airport, sea ports) | 2009 – 2026 | BPS Bali |
| 5100: 129 | Yearly visits to Bali by region (ASEAN, Asia excl. ASEAN, Americas, Europe, Oceania, Africa, Crew) | 2008 – 2024 | Region only |
| Static 5100/28 | "Banyaknya Wisatawan Mancanegara ke Bali dan Indonesia, 1969-2025" | 1969 – 2025 | Updated 6 May 2026; not opened (answers Q7's visitor side) |
| Static 5100/193 | "Banyaknya Wisatawan Mancanegara yang Datang Langsung ke Bali Menurut Kebangsaan 2019-2024" | 2019 – 2024 | Updated 2 Mar 2026; not opened |
| Static 0000/1387 | Visits by entry point | 1997 – 2017 | Older series |

How BPS counts (*Statistik Kunjungan Wisatawan Mancanegara 2025*, technical notes):
- **Two sources.** “The data sources used to calculate the number of international visitors are two: administrative data from the Directorate General of Immigration, Ministry of Immigration and Corrections (Kemenimipas), and Mobile Positioning Data (MPD) from the Ministry of Tourism.” [V: src/bps-skwm-2025]
- **MPD at the borders.** “BPS also uses Mobile Positioning Data (MPD) for border areas, both land and sea borders, where data is not available yet from the Directorate General of Immigration.” [V: src/bps-skwm-2025] MPD is a count of SIM cards: the formula's MPD term is the “Number of SIM cards detected by Telkomsel in the border area” [V: src/bps-skwm-2025]. Since “BPS pertama kali merilis data jumlah kunjungan wisman dengan pelengkap data MPD sejak Oktober 2016.” [V: src/bps-skwm-2025] (BPS first released visitor counts with MPD from October 2016.) Visits by passport therefore start after the MPD change, and the series has one method throughout. Nationality for MPD visitors presumably comes from the roaming network's home country [inferred].
- **Immigration records are classified by visa type.** They are processed “using approach type of visa.” [V: src/bps-skwm-2025]
- **Nationality is not residence.** “The concept of resident of a visitor is different from the concept of his nationality or citizenship.” [V: src/bps-skwm-2025] BPS tables are by passport, so the "Indonesia" row in table 1470 is Indonesian passport holders counted as foreign visitors (presumably Indonesians living abroad) [inferred].
- **Who counts.** Same-day visitors count: an excursionist is “any visitor according to the definition above, not staying overnight in place visited (including cruise passenger” [V: src/bps-skwm-2025]. Crews do not: “Crews on public mode of transport, either regular or irregular, should be considered as within their usual environment and thus excluded from visitors.” [V: src/bps-skwm-2025] Day trips from Singapore and Malaysia to Batam and Bintan, and border crossers counted by MPD, inflate the neighbours' share.
- **The pandemic gap.** BPS 2020: “several countries, including Indonesia, issued some policies to restrict foreigners to enter Indonesia.” [V: src/bps-skwm-2020]
  - The ban took effect on 2 April 2020: “Peraturan ini berlaku mulai pada 2 April 2020 sampai waktu yang tak ditentukan.” (CNN Indonesia, 1 Apr 2020) [F]
  - Visa on arrival returned for tourists from 23 countries “arriving in Bali as of March 7” 2022 (Viet Nam News, 8 Mar 2022) [F].
  - Arrivals from April 2020 to February 2022 measure border rules, not interest.
- **Terms** (WebAPI "Ketentuan Penggunaan", as served 29 Oct 2026):
  - Free: “BPS menyediakan akses WebAPI BPS secara gratis untuk penggunaan yang sesuai dengan ketentuan layanan.” [V: src/bps-webapi-developer]
  - Attribution line required: “Layanan ini menggunakan API Badan Pusat Statistik (BPS).” [V: src/bps-webapi-developer]
  - Commercial use needs approval: “Penggunaan WebAPI BPS untuk tujuan komersial hanya diperbolehkan apabila telah memperoleh persetujuan atau diatur dalam perjanjian kerja sama atau ketentuan lain yang ditetapkan BPS.” [V: src/bps-webapi-developer]
  - Results may not be presented as official: “Pengguna tidak boleh menyatakan bahwa hasil pengolahan atau analisis tersebut merupakan produk resmi BPS kecuali telah memperoleh persetujuan dari BPS.” [V: src/bps-webapi-developer]
  - The key must never be published: “Pengguna dilarang menempatkan Token API pada sumber kode yang bersifat publik, repository publik, dokumentasi publik, atau media lain yang memungkinkan pihak yang tidak berwenang memperoleh Token API.” [V: src/bps-webapi-developer]
  - These terms point to separate BPS data terms that were not found (the old `S&K.pdf` path now returns 404).
  - Use on openstudy.id (non-commercial) is allowed with the attribution line and a "not an official BPS product" note.
- **Before 2017.** Nationality before 2017 is only in the yearly books (PDFs for 2008–2025 are downloadable through the WebAPI), not in an API table.

### 2.6 UN Tourism (not usable on the site)

- **Coverage.** The free bulk file (May 2026) has 8 partner areas in total, "World" plus 7 UN Tourism regions, so no origin countries. Indonesia's inbound series run 1995–2022 [probe].
- **Getting origin countries.** Researchers must ask in writing: “to be able to obtain data from the UN Tourism database free of charge you should send a formal request in writing” [V: src/untourism-statsdb].
- **Terms.** Use is “for the User's personal, non-commercial use, without any right to resell or redistribute them or to compile or create derivative works there from” [V: src/untourism-copyright].
- **Use.** At most a private cross-check, never shown on the site.

### 2.7 GDELT for the news side of Q7

The DOC API does what the measure needs:
- **Negation.** “You can place a minus sign in front of any operator, word or phrase to exclude it.” [V: src/gdelt-doc-api]
- **Focus.** The repeat operator lets you “filter to just those articles more likely to actually be about your keyword, rather than merely casually mentioning it.” [V: src/gdelt-doc-api]
- **Languages.** “GDELT monitors news coverage from across the world, machine translates all of the coverage it sees in 65 of those languages into English and then allows you to search those machine translations.” [V: src/gdelt-doc-api]
- **Window.** It reaches back to 1 January 2017.
- **Cost.** The old case's README records that negation queries over the full range get the connection reset and the caller penalised. This one must run as per-year windows inside the news tracks' API budget. No GDELT call was made here.

## 3. Proposed measures and candidate checks

### 3.1 Choices the spec must fix first

- **D-1 Window.**
  - Readers and visitors share one 12-month window, the 12 complete months before the freeze, minus any month on WMF's data-issues list (proposed: Sep 2025 to Aug 2026 without November 2025, so 11 months). BPS table 1470 currently ends in August 2026.
  - WMF's April 2026 bot rules were back-applied to 1 December 2025 only, so September and October 2025 sit under the older rules. Shares soften this, and W-5 looks for a jump. The alternative is December 2025 to August 2026 (9 months, one rule, but no full tourist year).
  - A long view (2016–2025, yearly) only for language-level shares, never for DP country shares across regimes.
- **D-2 Home languages.** Proposed home set H is the 16 editions in languages of Indonesia other than Malay and Tetun (id, jv, map-bms, su, bug, bjn, ace, min, gor, ban, mad, nia, btm, bbc, bew, kge). Malay (ms) and Tetun (tet) are "neighbour languages", reported apart. Check W-4 can move an edition.
- **D-3 Universe rule for "Indonesian topics" (Q8).** An item belongs if any of these holds:
  - P17 = Q252, or P27 = Q252, or P495 = Q252, or P1532 = Q252;
  - or P2341 / P183 equals Q252 or an Indonesian province, island or region.

  It must also have at least one Wikipedia article. Freeze the item list (with its query date) before any views are joined. Open choices: whether people born in Indonesia without P27 count (P19 chain), and whether historical states (Majapahit, Dutch East Indies) count.
- **D-4 Bali.** Bali = Q3125978 + Q4648 and every redirect to either, per language. Indonesia = Q252 and its redirects. Disambiguation pages are excluded. Redirect lists are frozen at the freeze date.
- **D-5 Bots and incidents.**
  - Use agent = user only.
  - Exclude June 2021 – January 2022 and November 2025, plus any new pageview incident logged before the freeze.
  - Name the 2020, 2025 and 2026 rule changes on every chart that crosses them.
- **D-6 Who is "abroad".** By country: every published country except Indonesia. By language: every edition outside H. Views of foreign-language articles *from* Indonesia (tourists, expats) form a third, separate bucket.
- **D-7 Visitors.**
  - Exclude the "Indonesia" passport row from "who visits".
  - Exclude April 2020 – February 2022.
  - Report with and without the land and sea border entries if the nationality × border table from the yearly book is used (the API has no such split).

### 3.2 Instrument checks (run first; a failed one blocks or qualifies the answer)

| ID | Check | Pass mark and reason | Fails / undecidable when |
|---|---|---|---|
| W-1 | **Spike audit.** For every article-language used, list the 10 largest daily "user" values in the window. | Each must match a dated event (news, disaster, holiday) or be removed. Reason: an undetected bot shows up as a one-language spike with no event, as in the 2025 and 2026 incidents. | Fails if more than 3 of an article's top 10 days are unexplained: that article-language is then reported as "bot-suspect". |
| W-2 | **Automated share.** Automated ÷ all-agents per article-month. | A month above 3× the article's own median share is dropped. Reason: the probe article sat near 12% automated; a tripling marks a bot burst the user filter may also have missed. | Undecidable before May 2020, when the class did not exist; long-view charts then say so. |
| W-3 | **Redirect share.** Redirect views ÷ (title + redirect views), per article-language. | Always summed. A language where redirects exceed 20% is flagged "redirect-sensitive". Reason: Wikitech's Obama example shows redirects can outdraw the title. | Fails if the frozen redirect list cannot be rebuilt at the freeze date. |
| W-4 | **Language-to-country calibration** (DP, all pages of each edition, window). | Each edition in H keeps its place only if ≥ 80% of its views come from Indonesia (Meta's January 2021 figure for id is about 92%). ms counts as "neighbour" if Indonesia's share is below 50% (about 3% in 2021). Also report Indonesia's share of English views of the Q8 universe. If that share is ≥ 20%, no "abroad" claim may rest on English views alone. Reason: 37% of Indonesia's reading goes to English Wikipedia. | Undecidable for small editions with fewer than 30 days above the DP threshold. |
| W-5 | **DP vs API stability.** For a frozen control set of 50 non-Indonesian, globally read items, compute the monthly ratio of DP sum (all countries) to API user views. | Coefficient of variation ≤ 0.15 inside the window. Reason: the ratio should be steady if the DP counting rule is; jumps mark a pipeline change. | Fails if a jump falls inside the window: the window is cut at the jump. Any comparison across 9 Feb 2017, 6 Feb 2023, 25 May 2023 or 15 Feb 2024 is reported as a method break, never as change. |
| W-6 | **Unpublished readers.** State the share of the world's internet users living in the 16 unpublished countries (World Bank internet-user indicator; its licence to be confirmed). | Always shown next to any "who reads" chart. Reason: China, Vietnam, Russia and Saudi Arabia are large or close audiences that cannot be seen. | Any sentence implying an unpublished country "reads little" is wrong by construction. |
| W-7 | **Universe audit (Q8).** (a) Coverage: of English articles tagged by WikiProject Indonesia (PetScan, frozen), the share whose items are in the rule's universe. (b) Precision: a random 100 of the universe's top 1,000 by foreign views, judged by a written rule. | (a) ≥ 80% and (b) ≥ 95%. Reason: two independent definitions (community tags, Wikidata statements) must mostly agree; 5% noise is the most that leaves a top-20 list intact. | (a) below 80% means the rule misses whole kinds of topics: the rule is widened *before* results are read. (b) below 95% means stray statements: such items are removed by rule, not by hand. |
| W-8 | **Bali homonym audit (news side).** For each year, 50 random articles from the "Bali without Indonesia" query. | ≥ 90% about the Indonesian island or province. Reason: namesakes (Bali District in New Taipei, Bali in Cameroon and DR Congo, Odisha's Bali Jatra festival, the Mahabali of Onam, brand names) would otherwise pass for "Bali alone". | Between 70% and 90%: correct the share by the audited rate. Below 70%: undecidable. |
| W-9 | **Visitor table integrity.** Countries in table 1470 must add up to its "GRAND TOTAL", and the yearly totals must match table 1150's totals. | Within 0.5%. Reason: subtotal rows (A S E A N, TOTAL …) mixed with countries are the likeliest double-count. | A gap above 0.5% is reported. Nationality shares are then computed only from country rows. |

### 3.3 Q6: who reads and who visits

Measures, per country C (published in DP, at least 1 million DP views a month in total, to keep noise small):
- **Reading intensity** I_C = DP views from C of items in the Q8 universe ÷ all DP views from C, over the window. A narrow version uses the "Indonesia" article (Q252) alone.
- **Visiting intensity** V_C = BPS visits by C's passport holders ÷ C's population (World Bank population; licence to be confirmed), over the same months.
- **Writing intensity** W_C comes from the news tracks (the share of C's press that is about Indonesia).

Report the top 20 by volume and by intensity for each lens, side by side.

| ID | Claim tested | Pass mark and reason | Fails / undecidable when |
|---|---|---|---|
| R-1 | "The neighbours read most." | At least 6 of the top 10 countries by I_C are neighbours. Neighbours are the 13 countries of Southeast Asia and nearby Oceania: Brunei, Cambodia, Laos, Malaysia, Myanmar, the Philippines, Singapore, Thailand, Vietnam, Timor-Leste, Australia, New Zealand and Papua New Guinea. Reason: regional self-focus is the published default (Green 2026); six of ten is a clear majority. | Fails at 3 or fewer (attention is not regional). Mixed at 4–5. Undecidable if fewer than 6 of the 13 are published and pass the size floor, since a pass is then impossible (Vietnam and Myanmar are never published; Cambodia and Laos sit behind a 550 threshold). |
| R-2 | "Those who read are those who visit." | Spearman ρ(I_C, V_C) ≥ 0.5 over countries with ≥ 10,000 visits in the window. Reason: 0.5 is Cohen's conventional "large" correlation; published work ties reading to travel (section 1.4). | ρ ≤ 0.2: reading and visiting diverge. Between: weak. Undecidable with fewer than 15 countries. |
| R-3 | "Those who read are those who write." | ρ(I_C, W_C) ≥ 0.5, same rule. | As R-2. |
| R-4 | **Outlier screen.** Countries far above the line in R-2 (reading without visiting) or below it. | Report only. Each outlier gets one plausible cause in plain words. Reason: VPN exits (Singapore, the United States), diasporas and on-site tourists can all bend reading away from interest [inferred]. | – |
| V-1 | "Neighbours dominate visits because of the borders." | The top 5 nationalities by visits change when border entries are excluded. Reason: MPD estimates and day trips are counted as visits. | Undecidable if the nationality × border table is not taken from the yearly book (D-7). |

### 3.4 Q7: is Bali more famous than Indonesia?

| ID | Lens | Measure | Pass mark and reason | Fails / undecidable when |
|---|---|---|---|---|
| B-1 | Readers, by language | P = Σ over editions outside H of views of Bali (both items + redirects) ÷ Σ of views of Indonesia (+ redirects); user agent, window. Also per edition for the 20 largest editions. | "Bali more read" if P ≥ 1.10; "about the same" for 0.91–1.09; "Indonesia more read" if P ≤ 0.90; and the verdict must hold in at least 9 of the window's months. Reason: at these volumes noise is negligible, but Bali's tourist season moves the ratio; a 10% band and a month rule avoid calling a seasonal tie a win. | "Season-dependent" if the verdict holds in fewer than 9 months. |
| B-2 | Readers, by country (DP) | For each published country C ≠ Indonesia: Q_C = DP views of the Bali items (all projects) ÷ DP views of Q252 (all projects). Report the share of foreign DP reading in countries where Q_C ≥ 1.10. | "Bali better known among foreign readers" if that view-weighted share > 50%. Reason: a majority of foreign reading. | Countries where either side falls under the DP threshold in more than 3 months are listed as "too small", not counted. |
| B-3 | Readers in Indonesia, foreign languages | Views from Indonesia of the Bali and Indonesia articles in editions outside H and ms (DP). | Report only. It sizes the on-site tourist reading that B-1 counts as "abroad" and B-2 counts as "home". | – |
| B-4 | Visitors | (a) Share of foreign visits entering at Ngurah Rai + Benoa (table 1150), yearly 2008–2025. (b) BPS Bali's 1969–2025 series. (c) Per nationality, direct arrivals to Bali (static 193) ÷ that nationality's national visits (1470), 2019 and 2023–2024. | "Most foreign visitors come through Bali" if (a) ≥ 50% in the latest complete year. Per nationality, "a Bali market" if ≥ 50%. Reason: majority rule. | Visitors who reach Bali through Jakarta are counted at Soekarno-Hatta, so (a) understates Bali; say so. 2020–2022 are excluded. |
| B-5 | News (for the news tracks) | Foreign press only (−sourcecountry:indonesia). N1 = articles matching `repeat2:"bali"`; N2 = the same minus `indonesia` and `indonesian`. Share S = N2 ÷ N1 per year 2017–2026, by source country where volumes allow. | "The foreign press usually shows Bali without Indonesia" if S ≥ 50% after the W-8 correction. Reason: majority. | Undecidable if the per-year negation queries are refused, or W-8 falls below 70%. Machine translation can add or drop "Indonesia" (for example 印尼巴厘岛 → "Indonesia's Bali"); W-8's sample checks this too. |
| B-6 | How readers arrive (optional, clickstream) | For 10 large editions: share of arrivals at the Bali article coming from the Indonesia article, against the share from search engines. | Report only. | – |
| B-7 | The headline answer | Fame is a readers' question, so the headline comes from B-1 and B-2 together. Visitors (B-4) and news (B-5) are shown as context: Bali as a destination, and Bali presented on its own. | "Yes" if B-1 and B-2 both say Bali; "no" if both say Indonesia. Reason: two independent reader instruments must agree before a headline. | If B-1 and B-2 disagree, the answer is "it depends how you count", with both shown. |

### 3.5 Q8: what the world reads about us

| ID | Measure | Pass mark and reason | Fails / undecidable when |
|---|---|---|---|
| K-1 | **Two rankings.** (a) Top 50 universe items by DP views from all published countries except Indonesia, summed over projects. (b) Top 50 by user views in editions outside H (API, with redirects). | "Robust list" if the two top-20s share at least 10 items. Reason: (a) drops thinly spread foreign reading below the DP thresholds; (b) counts Indonesians reading English. Agreement shows the list survives both biases. | Fewer than 6 shared: the list depends on the instrument. Show both and say why they differ. |
| K-2 | **What kind of things.** The top 100 by (a) classed by a frozen P31 → category map: places and nature; people; culture, food and language; history and politics; disasters and accidents (subclasses of disaster Q3839081, natural disaster Q8065, earthquake Q7944, tsunami Q8070, volcanic eruption Q7692360, aviation accident Q744913, terrorist attack Q2223653); companies and organisations; sport. | "The world mostly reads about our disasters" if disasters take ≥ 50% of the top 100's foreign views. Reason: majority; this ties Q8 to Q3. | Items matching no class go to "other". If "other" holds more than 15% of views, the map is extended before reading results. |
| K-3 | **Concentration.** Share of the universe's foreign views going to its top 10 items. | "The world knows a handful of things" if ≥ 50%. Reason: majority. | – |
| K-4 | **Breadth.** Effective number of reader countries per item, exp(entropy of its views across countries ≠ Indonesia), after Pantheon's L*. | Report only: which items are read widely rather than heavily in one place. | – |

Cheap addition for Q1 (outside this track): views of the country articles of Indonesia and peers of similar population (Pakistan, Nigeria, Brazil, Bangladesh) in editions outside each country's own languages. This is a readers' version of "does the world notice a country our size?", built from about 1,500 API calls.

## 4. Risks and traps

1. **Language is not country.**
   - English Wikipedia is read heavily in Indonesia (37% of Indonesia's views, January 2021).
   - Malay Wikipedia is mostly read outside Indonesia, and Indonesian is read in Malaysia, Timor-Leste and Singapore.
   - Use reader country for "abroad", and languages only as a cross-check (W-4).
2. **Readers who are visitors.** Tourists in Bali reading on their phones are geolocated to Indonesia. Expats too. Mobile reading tracks same-day hotel stays. B-3 sizes this; the country measure treats them as home readers, the language measure as foreign.
3. **Invisible countries.** There is no data for China, Hong Kong, Macao, Vietnam, Myanmar, Russia, Saudi Arabia and 9 others. Countries rated medium or higher risk (in 2026 including Cambodia, Laos, Bangladesh, Pakistan, Türkiye, the UAE and Egypt) are published only since 15 Feb 2024, behind high thresholds. The list is revised yearly, and top-by-country hides countries while keeping their ranks.
4. **Method breaks in the DP files** (9 Feb 2017, 6 Feb 2023, 25 May 2023, 15 Feb 2024). There is no US data from 6 Feb to 19 Sep 2023, and five daily files are missing in 2017–2022. Thresholds favour reading that is concentrated in one country over reading spread thinly across many.
5. **Bots.**
   - Classes: "automated" exists only from 29 April 2020, and the detector is private.
   - Incidents: the March–August 2025 Brazil bots were corrected from 20 March 2025. The November 2025 bots (Vietnam, US, Philippines, India; up to ~10% of global views) were not corrected: “we were not able to make corrections to the November 2025 data.” [V: src/wt-issue-2026-06] Wikidata had a separate bot spike in July 2026.
   - Interpretation: WMF warns that “our bot detection systems apply different rules at different points in time.” [V: src/diff-2025-user-trends]
   - Undetected bots: the top-per-country probe found a Russian search-engine article at rank 1 in the Netherlands.
6. **Data losses.** “For the US in particular, we estimate this resulted in underreporting of US pageviews by 5-9% between 4 June and 3 November, and 15-21% between 4 November and 27 January.” [V: src/wt-issue-2021-06] WMF recommends “excluding affected traffic from the time period of the loss (June 2021 through January 2022) from analysis and reports.” [V: src/wt-issue-2021-06]
7. **Falling human readership.** Human views fell “roughly 8% as compared to the same months in 2024” [V: src/diff-2025-user-trends]. WMF attributes the fall to AI answers and social video. Raw counts fall for everyone, so all measures are shares within the same month and source.
8. **Redirects and renames.** The per-article API counts the URL title, while the DP files count the page id (so probably include redirects [inferred]). The two instruments differ on the same article unless redirects are summed. A page move splits an article's history across titles.
9. **Bali's two items and its namesakes.** Bali is a province in some languages, an island in others, and both in some. Namesakes (Bali District in New Taipei, Bali in Cameroon and Ituri, Bali Jatra, Mahabali/Onam, brand and personal names) contaminate the news side, and less so Wikipedia searches. Disambiguation pages must not be counted.
10. **Seasons and events.** Bali's peak months, eruptions (Agung 2017), bombing anniversaries and G20 week swing the ratios. Use whole windows and the month rule in B-1.
11. **BPS definitions.**
    - Passport, not residence, decides nationality.
    - MPD estimates at border regencies count since October 2016, with nationality presumably from the SIM's network [inferred].
    - Day-trippers count; crews do not.
    - Odd legacy labels sit among the 248 categories (Volta Atas, Siberia, Yugoslavia, Scotlandia), mixed with subtotals.
    - The yearly nationality tables are empty through the API.
    - BPS may revise figures (terms §8), so snapshot with dates.
12. **The pandemic.** Entry was banned from 2 April 2020, and visa on arrival returned in Bali on 7 March 2022. Those months are excluded from "who visits".
13. **Licences.**
    - Wikimedia and Wikidata: CC0 (DP files by WMF's general statement).
    - BPS: free, non-commercial, attribution line, not an official BPS product, key never published.
    - UN Tourism: no redistribution or derivatives, so not on the site.
14. **Scale and where to run.**
    - The DP files (~44 GB) and the pageview dumps (~6 GB a month) are research-VM work, not laptop work. The VM is on only while computing.
    - Querying the full P17 set joined to sitelinks times out on the public query service.
    - The API allows 200 requests a minute, at most 3 at once.
15. **Missing days look like zeros.** The API omits zeros and returns 404 for both "zero" and "not loaded". A monthly request that ends inside a month returns that month as a partial month.

## 5. Seen

Every probe, 29 Oct 2026, and what it showed. Nothing about Bali's or Indonesia's readership, about reader or visitor rankings, or about topic rankings was requested.

1. **Wikimedia REST spec** (`rest_v1/?spec`) now describes only the Math API. The pageview spec moved to `rest_v1/metrics/pageviews/api-spec.json` (fetched: endpoints, enums, licence).
2. **DP directory listings** (names and sizes only): pre-2017 589 files, 0.2 GB; historical 2,183 files, 13.2 GB, 5 days missing; current 1,361 files, 30.4 GB, last file 2026-10-28.
3. **DP daily files.** Three files were fetched with a byte-range request, which the server ignored: 2026-10-27 (18.1 MB, 279,435 rows), 2020-01-15 (6.8 MB, 97,941 rows), 2016-01-15 (0.28 MB, 5,016 rows). Only the first 6 lines of each were printed: Algeria/Argentina/Armenia, Albania/Argentina/Australia and Burundi/Germany rows about unrelated pages (football, Michael Jackson, Diazepam). The files were then deleted.
4. **Commons tabular data.** Only `Pageviews-by-country-monthly-2020-01.tab` and `-2021-01.tab` exist. For 2021-01, only metadata was kept (CC0-1.0, "Imported from the top-by-country Wikimedia API", 36,505 rows); the rows were deleted unread.
5. **Wikidata search "Bali"**: 20 items with descriptions (province, island, namesakes). Entity lookup of Q3125978, Q4648 and Q252: P31 classes and titles in 20 languages (table in 2.4). No sitelink counts were taken.
6. **Analytics API per-article**, English "Albert_Einstein", 1–3 Oct 2026:
   - 1 Oct by agent: all-agents 12,516, user 9,698, spider 1,256, automated 1,562.
   - Monthly granularity for Sep–Oct 2026: September 292,007, plus October as a partial month (one day).
   - Redirect title "Albert_einstein": 28, 37 and 24 views a day.
   - A request starting 2015-06-30 returned data from 2015-07-01.
7. **top-by-country**, Dutch Wikipedia:
   - Sep 2026: 178 rows, ranks up to 214, 36 rank gaps. RU, CN, VN, IR, SA, TR, AE, PK and EG were absent; "--" (unknown) sat at rank 106. In passing, Indonesia ("ID") appeared at rank 20 among countries reading Dutch Wikipedia.
   - 2015-05, 2015-07, 2016-01 and 2019-01 each returned 202–203 rows. Buckets ran from "100-999" to "10000000-99999999".
8. **top-per-country**, Netherlands: 404 for 2020-06-01, 2020-12-31 and 2026-10-01; 200 for 2021-01-01, 2021-01-15, 2024-06-01, 2025-10-01, 2026-01-15, 2026-06-01, 2026-09-01 and 2026-10-20. For 2025-10-01: 91 rows, minimum ceiling 1,200; rank 1 "Яндекс" (ru.wikipedia, 96,100), rank 2 "Special:Search" (en).
9. **MediaWiki API redirects**, English "Albert Einstein": page id 736, 25 redirects.
10. **Wikidata query service**:
    - Property labels for P17, P131, P27, P495, P183, P2341, P276, P1001, P205, P706, P361, P1532 and P31.
    - Counts: P17 = Q252, 559,862 (6.2 s); P17 joined to any Wikipedia sitelink, HTTP 504 after 65 s; P27 = Q252, 113,915; P495 = Q252, 30,366.
    - A 3-row sample of P17 items with sitelink counts (Q5678: 27, Q5719: 24, Q5722: 26; not looked up).
11. **BPS WebAPI** (key from the repository `.env`, never printed):
    - Subject lists (national and Bali), tourism variable lists, year lists for tables 1470, 1821, 351, 798, 1150, 1017, 74 and Bali 106 and 129.
    - Table metadata (labels, years, months, notes, number of filled cells, never values) for 1470 (2017, 2024, 2026: 3,224, 3,224 and 1,984 cells, so January–August 2026 is loaded), 1150 (2024), Bali 129 (2024) and Bali 106 (2025).
    - Empty responses for 1821 (2016, 2019, 2023, 2024; also in English and without a language; HTTP 400 without a year), 351 (2014) and 798 (2014).
    - Static-table and publication title lists. Saved responses were stripped of their data cells after the probe.
12. **BPS yearly books** (2025, 2020 and 2016 editions, PDFs downloaded through the WebAPI). Only the technical notes and definitions were read. Two results were seen in passing:
    - A grep line of the 2025 book's summary: "dan Eropa (15,97 persen). Berdasarkan kebangsaan, wisatawan asal Malaysia, Australia," (Europe's 2025 share and the first two nationalities of a ranking).
    - The 2020 book's text on 2019's total (16.11 million visits) and the February and March 2020 totals (872.77 thousand and 486.16 thousand).
    - None is used here. The spec's checks should not lean on them.
13. **UN Tourism bulk zip** (8.9 MB): file list; for inbound-by-region, column names, indicator codes, partner labels and years for Indonesia. No values were printed; the zip was deleted.
14. **HEAD and listings, sizes only**: the UN Tourism zip; pageview-complete monthly files for September 2026 (user 6,326,820,535 bytes; automated 8,803,066,102); the clickstream list for September 2026 (40 wikis).
15. **GDELT**: no call. Documentation only.

Quote check: `scripts/check_quotes.py` (in the track's scratch folder) run on this file on 29 Oct 2026 found 94 [V] quotes and confirmed all 94 in their saved copies, matching up to whitespace and typographic apostrophes and dashes. A self-test with a made-up quote failed as it should.

## Sources

| Key | URL | Saved copy |
|---|---|---|
| wm-analytics-api | https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/ (reference/page-views, concepts/page-views, concepts/country-data, documentation/access-policy, documentation/troubleshooting, changelog) | src/wm-analytics-api/ |
| wm-pageviews-spec | https://wikimedia.org/api/rest_v1/metrics/pageviews/api-spec.json | src/wm-pageviews-spec/ |
| wt-redirects | https://wikitech.wikimedia.org/wiki/Analytics/Data_Lake/Traffic/Pageviews/Redirects | src/wt-redirects/ |
| wt-botdetection | https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Traffic/BotDetection (redirects to KAPOW) | src/wt-botdetection/ |
| wt-issue-2021-06 | https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Data_Issues/2021-06-04_Traffic_Data_Loss | src/wt-issue-2021-06/ |
| wt-issue-2025-06 | https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Data_Issues/2025-06-03_May_2025_spike_in_bot_traffic | src/wt-issue-2025-06/ |
| wt-issue-2026-06 | https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Data_Issues/2026-06-10_Nov_2025_spike_in_bot_traffic | src/wt-issue-2026-06/ |
| wt-data-issues | https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Data_Issues | src/wt-data-issues/ |
| diff-2025-user-trends | https://diff.wikimedia.org/2025/10/17/new-user-trends-on-wikipedia/ | src/diff-2025-user-trends/ |
| mw-ratelimits | https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits | src/mw-ratelimits/ |
| wmf-ua-policy | https://foundation.wikimedia.org/wiki/Policy:User-Agent_policy | src/wmf-ua-policy/ |
| dp-cpp-readme | https://analytics.wikimedia.org/published/datasets/country_project_page/00_README.html | src/dp-cpp-readme/ |
| dp-cpph-readme | https://analytics.wikimedia.org/published/datasets/country_project_page_historical/00_README.html | src/dp-cpph-readme/ |
| dp-cpph-pre2017-readme | https://analytics.wikimedia.org/published/datasets/country_project_page_historical_pre_2017/00_README.html | src/dp-cpph-pre2017-readme/ |
| dp listings | the three dataset folders above | src/dp-cpp-listing/, src/dp-cpph-listing/, src/dp-cpph-pre2017-listing/ |
| meta-dp | https://meta.wikimedia.org/wiki/Differential_privacy | src/meta-dp/ |
| diff-2023-dp | https://diff.wikimedia.org/2023/06/21/new-dataset-uncovers-wikipedia-browsing-habits-while-protecting-users/ | src/diff-2023-dp/ |
| arxiv-2308.16298 | https://arxiv.org/html/2308.16298v3 | src/arxiv-2308.16298/ |
| country-territory-protection-list | https://foundation.wikimedia.org/wiki/Legal:Country_and_Territory_Protection_List | src/country-territory-protection-list/ |
| dumps-legal | https://dumps.wikimedia.org/legal.html | src/dumps-legal/ |
| dumps-pageview-complete-readme | https://dumps.wikimedia.org/other/pageview_complete/readme.html | src/dumps-pageview-complete-readme/ |
| dumps-clickstream-readme | https://dumps.wikimedia.org/other/clickstream/readme.html | src/dumps-clickstream-readme/ |
| meta-wm-indonesia | https://meta.wikimedia.org/wiki/Wikimedia_movement_in_Indonesia | src/meta-wm-indonesia/ |
| meta-module-infobox-country | https://meta.wikimedia.org/wiki/Module:Infobox_country | src/meta-module-infobox-country/ |
| commons-pv-by-country-2021-01 | https://commons.wikimedia.org/wiki/Data:Pageviews-by-country-monthly-2021-01.tab (metadata kept) | src/commons-pv-by-country-2021-01/ |
| arxiv-2204.02483 | https://arxiv.org/abs/2204.02483 (Johnson & Lescak 2022) | src/arxiv-2204.02483/ |
| arxiv-1812.00474 | https://arxiv.org/abs/1812.00474 (Lemmerich et al. 2019) | src/arxiv-1812.00474/ |
| hecht-gergle-2009 | https://collablab.northwestern.edu/pubs/CT2009-HechtAndGergle-SelfFocusBias.pdf | src/hecht-gergle-2009/ |
| wikiworkshop2026-47 | https://wikiworkshop.org/2026/paper/wikiworkshop_2026_47_preliminary_results_of_wikipedia_readership_research_geographic_regional_selffocus_and_relatively_stable_viewing_of_broad_topic_areas_across_regions | src/wikiworkshop2026-47/ |
| aau-climate-dp | https://vbn.aau.dk/da/publications/f99e36e3-ed7a-4980-8152-6d25adb51271 (Meier 2024) | src/aau-climate-dp/ |
| pantheon-sdata2015 | https://www.nature.com/articles/sdata201575 | src/pantheon-sdata2015/ |
| psl-wiki-tourism | https://acss-dig.psl.eu/blog/behind-the-content-wikipedia-mobile-views-and-tourism-activity | src/psl-wiki-tourism/ |
| arxiv-2512.01692-abs | https://arxiv.org/abs/2512.01692 | src/arxiv-2512.01692-abs/ |
| devpolicy-2013-dfat | https://devpolicy.org/dfat-study-shows-australian-attitudes-on-indonesia-aid-and-poverty-20130910/ | src/devpolicy-2013-dfat/ |
| wikidata-licensing | https://www.wikidata.org/wiki/Wikidata:Licensing | src/wikidata-licensing/ |
| wdqs-user-manual | https://www.mediawiki.org/wiki/Wikidata_Query_Service/User_Manual | src/wdqs-user-manual/ |
| wdqs-graph-split | https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service/WDQS_graph_split | src/wdqs-graph-split/ |
| probes/wd | https://www.wikidata.org/w/api.php (wbgetentities, property labels) | probes/wd/ |
| probes/bps | https://webapi.bps.go.id/v1/api/list/model/data/… (metadata, data cells removed) | probes/bps/ |
| bps-skwm-2025 | *Statistik Kunjungan Wisatawan Mancanegara 2025* (BPS, 30 Apr 2026), via the WebAPI publication list | src/bps-skwm-2025/ |
| bps-skwm-2020 | *Statistik Kunjungan Wisatawan Mancanegara 2020* (BPS, 30 Jun 2021) | src/bps-skwm-2020/ |
| bps-skwm-2016 | *Statistik Kunjungan Wisatawan Mancanegara 2016* (BPS, 12 Sep 2017) | src/bps-skwm-2016/ |
| bps-webapi-developer | https://webapi.bps.go.id/developer/ (Ketentuan Penggunaan) | src/bps-webapi-developer/ |
| untourism-statsdb | https://www.untourism.int/tourism-statistics/tourism-statistics-database | src/untourism-statsdb/ |
| untourism-copyright | https://www.untourism.int/copyright | src/untourism-copyright/ |
| gdelt-doc-api | https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/ | src/gdelt-doc-api/ |
| [F] CNN Indonesia | https://www.cnnindonesia.com/nasional/20200331210804-20-488901/larangan-wna-masuk-indonesia-berlaku-2-april | not saved (fetch summary) |
| [F] Viet Nam News | https://vietnamnews.vn/life-style/1162576/indonesia-issues-visa-on-arrival-for-tourists-from-viet-nam-and-22-other-countries.html | not saved (fetch summary) |
| [S] Alis et al. 2015 | https://wrap.warwick.ac.uk/79613 | search result only |
| [S] Valencian Community 2019 | https://coms.events/ntts2019/data/x_abstracts/x_abstract_103.pdf (403 to direct fetch) | search result only |
| [S] "more famous" blogs | https://coconuts.co/bali/news/do-you-know-bali-why-is-the-island-more-well-known-than-indonesia | search result only |
