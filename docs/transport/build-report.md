# Transport case: W-1, W-2 and the page, build report (29 October 2026)

Not published and not committed: the lead reviews and publishes. Everything below is read from the records; the
values quoted here are copies for the reader of this report, not inputs.

## 0. Second round, 29 October 2026: the owner's approved recommendations

Done: the opening picture (option b), the trips-a-day sentence (T2), the card tile and the social card. Not committed.

**The opening picture, "the commute across city lines"** (`web/src/components/CommuteHero.astro`, geometry and dot
schedule in `web/src/lib/commute-hero.js`). Measured data only: BPS, Statistik Komuter Jabodetabek 2023, Table 2 (who
crosses from which city to which, 150 non-zero lines among the thirteen units; T-1 checks it), Table 19 (hours of leaving
home, by home city), Table 27 (main mode) and Table 70 (into Jakarta, used as a cross-check of Table 2: both give
1,508,200). A line per stream, as wide and as bright as its people; a circle per city growing with the people who come
in; play runs Table 19's six hours, one dot per 2,500 people (a drawing choice, in the export as `dot`). Side panel: the
hour, its count, the running total, the modes. Columns of the six hours sit over the scrubber. Still for reduced motion
or no script (the whole day, the "before 7" columns lit); a text summary (aria-label) and two tables (each home city;
the twelve largest streams). Checked at 1400 and 520 px, dark and light.
- Why not colour by mode: Table 27 gives the mode by home city only, and Table 28 shows it changes with distance, so a
  line coloured by its home city's mix would mislead (Bogor city's 36% public transport would paint its line into
  South Jakarta, which the KRL carries, the same as its line to Bogor regency). Modes are shown once, region-wide.
- The hours, too, are by home city; the page says so ("all of a city's lines keep its hours").
- Map: OCHA's COD-AB cities and regencies via geoBoundaries gbHumanitarian (CC BY 3.0 IGO), copied into
  `data/raw/boundary/` from the air-quality case's identical download; each line starts at its city's population-weighted
  centre on GHS-POP 2025 at 1 km (CC BY 4.0), copied into `data/raw/ghspop/` from the access study's archive. Every
  centre is asserted inside its own unit. `pipeline/hero_map.py` writes `data/records/commute_map.json`;
  `pipeline/revamp_export.py` (new `flows()`) writes `web/src/data/revamp/flows.json` (52 KB) and asserts Table 2's row
  sums equal Tables 1, 19 and 27 for every city. Every other export file is byte-identical to before (meta's time aside).
- The page grew from 493 KB to 575 KB (one still SVG with both name layouts; the canvas reads its outlines from it).

**"The morning race"** is now `web/src/components/Race.astro`, a wide figure in chapter 5 right before T-5's "Failed"
paragraph, its warning kept above the picture, its title unchanged (W-4's "not competitive on time" allows it). It
replaces the static bands bar of the time ratio (same numbers; every band is in its table). Its deck no longer repeats
the door-to-door times stated in the paragraph above it. `RaceHero.astro` is removed.

**Trips a day (T2).** Main page, chapter 3, after the upper bound: "We planned to use the count of trips a day in BPTJ's
2023 study, but that count could not be traced to a published source, so this page uses JICA's count for 2018."
Article, the same paragraph: "The plan's preferred count of trips a day, from BPTJ's 2023 study, could not be traced to
a published source, so the bound uses JICA's count for 2018." The article no longer prints BPTJ's figure (it did, from
the record); neither page contains it. Names and years come from the record and the JICA fact.

**Card tile:** `openstudy/public/tiles/transport.svg` (50.8 KB) from `pipeline/tile.py`, drawn from flows.json: the
same streams cropped to 5:3, dashes of light running home to work on the 60 biggest, the whole flow swelling and ebbing
through a 7.2 s cycle whose six steps are Table 19's shares (6 to 7 am brightest), circles by people coming in; CSS
keyframes only, still under reduced motion. Checked inside an `<img>` beside energy's tile.
**Social card:** `openstudy/public/shots/transport.jpg`, 720x404 JPEG (65 KB), the page top shot at 1440x808, as
energy.jpg.

**Rebuild** (from `cases/transport`, with `env -u CONDA_PREFIX -u CONDA_DEFAULT_ENV -u CONDA_EXE -u CONDA_PYTHON_EXE`
before each command):
```
python3 pipeline/hero_map.py                                                     # map record
uv run --no-project --python 3.12 python pipeline/revamp_export.py               # exports, flows.json included
uv run --no-project --python 3.12 --with pymupdf python pipeline/context.py --check   # 96 of 147; all cited ones verified
python3 pipeline/tile.py                                                         # the card tile
cd web && npx astro build                                                        # temporary node_modules link
```

**Gates (29 October, after the last build):** notes 0, typed 0 (transport 0), theme 0, shape 0, glossary 0, labels 0.

**Wording added after the results (for the owner's approval):**
- Hero title: "Every day 4.41 million people cross a city or regency line to get to work or school, 1.51 million of them
  into Jakarta from the cities and regencies around it." (Tables 1 and 2/70.)
- Hero deck: "… The biggest runs from Depok to South Jakarta, with 206,930 people." (Table 2.)
- Hero panel, still: "By 7 am, 2,290,606 have left home: 51.9% of them." (Table 19.) The modes: "Own motorbike or car
  79.0%", "Public transport 19.5%, ojek and taxis included", "Walking, cycling or other 1.5%" (Table 27).
- Hero note: "BPS reports the hours people leave home for each home city, not for each destination, so all of a city's
  lines keep its hours, and a dot's speed on screen is not the trip's. The 78,703 people who travel to places outside
  Greater Jakarta are counted but not drawn."

**Screenshots** (scratchpad `page-build/transport/r2/final/`): hero-1400.png and hero-520.png (mid-morning, from a
scratch copy whose script holds the clock at 6 to 7 am; the shot tool runs a page for only 5 s), hero-still-1400.png and
hero-still-520.png (reduced motion), race-1400.png and race-520.png (a scratch copy hiding everything above chapter 5);
in `r2/shots/`: hero-light-1400.png (light theme), end-1400.png (the canvas when the day is over), A-tiles.png (the tile in
an `<img>`), social-1440.png.

**Open items:** the hero and chapter 1 both give 4.41 million and 1.51 million (the picture, then the detail); chapter
1's chart title "Just over half leave home before seven" is no longer echoed by the hero. The tile's motion was checked
as a still frame only.

## 1. W-1 and W-2, first

**W-1, riders: 1.3426 → "more riders than before the pandemic" (complete).**
Boardings 2025 against 2019, six systems (D-T2):

| System | 2019 | 2025 | Where from |
|---|---|---|---|
| KRL | 336,045,000 | 348,897,000 | BPS variable 72 (2019 = sum of 12 months), both years |
| TransJakarta | 264,653,712 | 414,346,167 | 2019: BPS Jakarta, Statistik Transportasi DKI Jakarta 2019, Tabel 2.1 (newly read); 2025: BPS Jakarta monthly table (riders_dki.json) |
| MRT | 23,653,365 (Apr–Dec) | 45,479,391 | 2019: Statistik Transportasi Provinsi DKI Jakarta 2020, Tabel 2.11 (newly read); 2025: riders_dki.json |
| LRT Jakarta | 145,897 (Dec) | 1,278,661 | 2019: same 2020 edition, Tabel 2.12; 2025: riders_dki.json |
| LRT Jabodebek | 0 (not running; opened 28 Aug 2023) | 28,816,787 | operator statements: LRT Jabodebek's page (opening); KAI via RRI, 23 Jan 2026 (Radhitya Mardika, 22 Jan) |
| Airport train | 2,000,000 (operator's round "dua juta") | 2,347,314 | Railink via Republika, 31 Jan 2020 (Mukti Jauhari); KAI Commuter via Investortrust, 26 Jan 2026 |
| **Total** | **626,497,974** | **841,165,320** | |

- Every yearbook table's rows were summed against its printed total (all add up); KRL 2019 in the yearbook
  (336,048,369) agrees with variable 72.
- Sensitivity: without the two operator-statement systems 1.2970; with the yearbook's 2025 counts for TransJakarta,
  MRT and LRT Jakarta (414,377,074; 45,897,541; 1,313,520) 1.3434. The wording would change only if 2019's total
  exceeded 801,109,829.
- Caveat for the owner: the airport train's 2019 count is a round figure said aloud, and the same article's "78% rise
  on 2018" does not square with Railink's ~0.8 million for 2018. It moves the ratio by under 0.5%.

**W-2, share of trips: 23.63% (2025) against 44.676% on the path → "behind the path to 60%" (wording complete; the
upper bound beside it incomplete).**
- Jakarta's own series (Dishub, performance report LKIP 2025, text): 2020 8.2, 2021 14.76, 2022 18.45, 2023 18.86,
  2024 22.19, 2025 23.63 (= 4,984,774 of 21,094,774 trips a day, 12 modes).
- 2019: 21.69, printed only on Dishub's chart (Busworld Southeast Asia 2026, slide 2). **Transcribed by eye** into
  `pipeline/dki_share_chart.json`; used only because the chart's 2020–2024 labels equal the report's text (5 of 5).
  The facts checker cannot verify an image label: **owner's acceptance needed**. The wording does not depend on it:
  for any 2019 value from 0 to 60 the path at 2025 is at least 36%.
- Target: 60% by the end of 2029, verified in BPTJ's terms of reference (p. 6).
- What it counts: trains and TransJakarta 51.9% of Jakarta's public trips; online ojek, ride-hailing cars, taxis and
  bajaj 41.9%; Jakarta only, while the target is region-wide mass transit.
- Upper bound: 2,304,563 boardings a day ÷ JICA's 88.2 million (2018, second-hand) = 2.613%.
- **Missing:** BPTJ's 75.18 million trips a day (2023), the spec's main figure. No published source found; BPTJ's
  verified statement says only "more than 75 million", no period. Would be filled by BPTJ's 2023 study of the RITJ
  indicators (Studi Capaian IKU RITJ 2023), now with Kemenhub's Ditjen Integrasi Transportasi dan Multimoda.

New fetches, all official sources D-T2/D-T3 name (laptop-light): three BPS Jakarta yearbooks through the BPS web API's
publication list; Dishub's LKIP 2025 (and 2024, unused) and its Busworld slides; Satu Data Jakarta's share datasets
(cross-check only); three operator statements (above). Failed: Tempo and presidenri.go.id (403), setkab (empty),
dephub (404).

## 2. What was built

- `pipeline/riders_books.py` → `data/records/riders_books.json` (yearbook counts with sum checks).
- `pipeline/w12.py` → W-1, W-2 into `data/measurements/W.json` (W-3..W-5 untouched, asserted; two keys added to
  headline_parts).
- `pipeline/dki_share_chart.json` (the transcription); 8 new verified facts in `pipeline/context_facts.json` (96 of
  147 verified now); one existing claim reworded (BPTJ named in full).
- `pipeline/revamp_export.py` → `web/src/data/revamp/*.json`, `web/src/data/summary.json`.
- `web/` (new app, `transport-web`, astro ^5.1.0 + d3 ^7.9.0, port 4344, base /transport): index.astro, plain.astro
  (forward), article.astro, RaceHero.astro, lib/claims.js, lib/transport-charts.js, styles/case.css, glossary_main.js;
  operational.json generated by ops/readiness's own payload from the register entry.
- `cases/transit-equity/web/src/pages/index.astro` and `plain.astro`: forwards to /transport/#access.
- `openstudy/src/data/cases.js`: one CASES entry (not in SHOWN).
- `docs/transport/story.md`.

Rebuild:
```
cd cases/transport
env -u CONDA_PREFIX -u CONDA_DEFAULT_ENV -u CONDA_EXE -u CONDA_PYTHON_EXE uv run --no-project --python 3.12 --with pymupdf python pipeline/riders_books.py
env -u CONDA_PREFIX -u CONDA_DEFAULT_ENV -u CONDA_EXE -u CONDA_PYTHON_EXE uv run --no-project --python 3.12 --with pymupdf python pipeline/context.py --check
env -u CONDA_PREFIX -u CONDA_DEFAULT_ENV -u CONDA_EXE -u CONDA_PYTHON_EXE uv run --no-project --python 3.12 --with pymupdf python pipeline/context.py
env -u CONDA_PREFIX -u CONDA_DEFAULT_ENV -u CONDA_EXE -u CONDA_PYTHON_EXE uv run --no-project --python 3.12 python pipeline/w12.py
env -u CONDA_PREFIX -u CONDA_DEFAULT_ENV -u CONDA_EXE -u CONDA_PYTHON_EXE uv run --no-project --python 3.12 python pipeline/revamp_export.py
cd web && npx astro build      # with the temporary node_modules link the shared rules describe
```
(w12.py adds to W.json; rerun it on the access run's W.json, not on its own output, or it simply rewrites W-1/W-2.)

## 3. Result sentences on the page, with their record

The spec has no claim table; each check is stated from its outcome and the spec's "why this mark".
- Standfirst: the headline assembled from W-1..W-5 (template in §4).
- "More riders than before the pandemic. … 841.2 million … 1.34 times the 626.5 million of 2019." — W-1.
- "Behind the path to 60%. … 23.63% … path 44.7% … 21.0 points higher." — W-2.
- "Few people, in Jakarta and in Bodetabek. 24.49% … 1.2% …" — W-3 (M-A); the 25.97% check map stated plainly.
- "Not competitive on time. The time model behind this failed its check … 3.05% … 60.9% no route" — W-4 + T-5.
- "Competitive on cost for some trips. The cost model behind this failed its check … 29.9%" — W-5 + T-6.
- Each check, in lib/claims.js (`sentence()`): T-1 pass, T-2 pass, T-3 pass (91.5%), T-4 fail (10.5%; Jakarta 27.5,
  Bodetabek 1.8), T-5 fail (<30 min 18.53 vs 25.81), T-6 fail (<Rp 10k 4.05 vs 22.88), T-7 fail (67.4%), T-8 retired,
  T-9 pass (Rp 3.5 million), T-10 fail (0.64; control 0.77), T-11 pass (0.74, 26% lower), T-12 pass (PM2.5 4% vs NO2
  27%), T-13 fail (NO2 0.60; PM2.5 0.80, 0.51–1.27).
- Outside facts quoted from verified facts only (krl_on_time_2025, Jasa Marga V/C, CREA Sunday, DLH inventory, ITB
  2026, fares and subsidies, the jam-cost figures in circulation, BPTJ/Kemenhub/JICA shares).

## 4. Wording added after the results (for the owner's approval)

- Headline joins: "Public transport has {W-1}, but its share of trips is {W-2}. {W-3} live within a 500 m walk of a
  frequent bus or train stop, in Jakarta and in Bodetabek alike. Door to door, our models found it {W-4} and {W-5},
  but both models failed the checks set to test them against the commuter survey."
- Chapter answers beyond W/T: "Mostly in their own vehicles." (BPS T27); "In central Jakarta, a trip takes 59.8%
  longer than on empty roads." (TomTom); "About Rp 3.5 million a year for each commuter who rides or drives across a
  city line." (T-9); "Traffic drives nitrogen dioxide (NO2) …; fine dust barely follows." (T-11, T-12).
- In check sentences: T-3 "so the operator's claim stands on its own stop list"; T-4 "ours came out well below";
  T-10 "So the drop cannot be put on traffic."; T-11 "so this test could have failed"; T-13 "so the replication fails
  on PM2.5".
- "The verdict does not depend on the 2019 figure … even starting from zero, the straight line would be at least 36%."
- Hero title: "Set the same commuter trips off by motorbike and by bus or train: three in a hundred arrive by bus or
  train within 1.5 times the motorbike's time, and 61 have no bus or train route within a 1.5 km walk."
- Chart titles stating results: "Just over half leave home before seven"; "The longer the trip, the more often it is
  by public transport"; "Above all by motorbike"; "TransJakarta added the most riders"; "Trains and TransJakarta are
  just over half of what Jakarta counts as public transport"; "Best served: Central Jakarta and South Jakarta …"; "The
  model has too few short commutes …"; "The model has too few cheap commutes"; "A day's commute: the bus or train costs
  least, where it has a route; the car costs most"; "The worst hour is Wednesdays at 6 pm"; "… evening peak was slower
  than the morning in most months of 2019"; "NO2 falls when traffic thins; fine dust much less"; "The figures in
  circulation run up to Rp 100 trillion a year …".
- "Across the range of motorbike speeds we set in advance, the share within 1.5 times runs from 1.31% to 7.19%."
- "… so the same fare is now paid from a wage 7 times as large."

## 5. The hopeful fact

"One thing already works: the KRL trains. In 2025 they left on time 99.3% of the time, KAI Commuter says, and they
carried more riders than in 2019." — fact `krl_on_time_2025` (operator's measure, "on time" undefined) and W-1's KRL
ratio 1.038. Set up in chapter 2, landed in the close.

## 6. Gates, screenshots, licences, open items

- Gates: notes 0, typed 0 (transport), theme 0, glossary 0, labels 0; shape: transport passes, but the transit-equity
  forwards now trip the plain-page glossary rule exactly as air-asean's forwards already do. Proposed: let
  `case_shape()` skip a case whose index and plain pages both forward. `ops/readiness verify`: transport in step;
  airquality and gdp drift (not from this build).
- Screenshots (scratchpad page-build/transport/): transport-main-1400.png, transport-main-520.png,
  transport-article-1400.png, final-1400.png (whole page, dark), light-1400.png (light), phone-520.png,
  still-hero.png (no script / reduced motion).
- Licences: BPS notice shown; TransJakarta GTFS and Satu Data computed from and credited, aggregates only; TomTom
  credited (non-commercial reuse); OSM ODbL; WorldPop, GHSL, ERA5 CC BY 4.0; OCHA boundaries CC BY 3.0 IGO;
  geoBoundaries ODbL; Hanna et al. CC0; US Embassy data public domain. finder.json not exported.
- Proposed register changes: `SHOWN` add "transport"; `MERGED` add "transport"; answer from the page's records:
  `import TRW from "../../../cases/transport/web/src/data/revamp/w.json"` and
  `answer: \`${capWord(TRW.headline_parts.riders)}, but ${TRW.headline_parts.share}: ${TRW["W-2"].latest_pct}% of trips
  in Jakarta in ${TRW["W-2"].latest_year}. ${capWord(TRW.headline_parts.reach_jakarta)} live near a frequent bus or train.\``.
- Records differ from the brief's orientation: M-E's region floor is Rp 12.2 trillion and M-B's medians 46/56/85 min
  (the second run); 21.3 trillion and 60/68/95 were the first run's. The page uses the records.
- Not done in the first round: the card tile and the social image (both done in the second round, section 0); the
  video; committing. Dishub's LKIP 2025 gives 2024 as 22.87% in one sentence and 22.19% in its table and series (page uses
  22.19). The hero rests on the time model that failed T-5 (stated on the hero); the BPS commuter flow map is the
  alternative if the owner prefers a hero not built on a failed model.
