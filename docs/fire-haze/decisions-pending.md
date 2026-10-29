# Fire and haze: decisions pending for the owner

29 October 2026. The page (`/haze/`) and its technical article (`/haze/article/`) are built locally and are **not
published**: your rule holds them until BPGMN replies about PRIMS. Nothing below is committed.

Each item gives the exact text before and after, and a recommendation. Texts are copied from the built pages.

**29 October 2026, after the owner's reply "approve all":** A1 to A8 are applied (A4 in its corrected form), the
chapter order is kept (A9), B1 to B16 stand as applied, and C goes to the lead to apply site-wide. Each item says so.
The page stays unpublished until BPGMN replies.

- **A: Drafted, not applied.** These are rewordings of result sentences fixed on 22 October, before any check ran, in
  `cases/fire-haze/web/src/lib/claims.js`. A rewording may make a sentence plainer, but it may not claim more than the
  result allows. Each needs your yes.
- **B: Applied, needs your approval.** This is wording added after the results came in. The claim table in
  `cases/fire-haze/spec/revamp-2026-10.md` does not cover it.
- **C: Proposed only.** The shared glossary is site-wide, so I did not edit it.
- **D to F:** Records corrected today, a consistency check against the forest case's results, and what is still open.

Where a figure appears in an "after" text, it is read from a record on the page. None is typed.

---

## A. Result sentences: plainer wordings, drafted and not applied

### A1. Seen months ahead (AN-1, with AN-2). Recommend: yes, first.

- **Now:** "Forecasts issued months ahead could not reliably tell a bad season from an ordinary one."
- **Draft (28 October):** "Forecasts issued on 1 July put the 15 seasons in nearly the right order (a rank correlation
  of 0.90, where 1 is the exact order), but they ranked 2012 sixth, though by the number of squares with fire each day
  it was the third-worst season. And the warning level set in advance was never reached, not even in 2015, so a fixed
  rule would have warned of none of the five worst seasons."
- **Why:** The sentence now in place undersells ρ 0.90. AN-1 failed on one season only: 2012, the third-worst, ranked
  sixth.
  - Right after it comes the sentence added on 28 October (B6): "Yet each step held up on its own: issued in June, the
    forecasts told the drier seasons from the wetter ones…". Read together, the two seem to contradict each other.
  - The cold reader I asked to check the flow (section B, intro) flagged exactly this pair, without knowing about the
    draft.
- **Records it needs:**
  - AN-1: `value.spearman_rho`, and the rows of `per_season` with `rank_outcome` ≤ 3 against their `rank_predictor`.
  - AN-2: `value.bad_seasons_warned`, the count of bad seasons in `per_season`, and `false_alarms`.

  Wiring these into `claims.js` is a small change once you approve.

**Approved by the owner on 29 October 2026; applied.**

### A2. Where fires start (PP-3). Recommend: yes.

- **Now:** "Fires that burned peat were not clearly drawn to canals and roads."
- **Draft (28 October):** "Most burned peat, 84 to 87%, burned in fires that started within a kilometre of a canal or
  road. But 71% of all peat lies that close to one, so fires started near canals and roads only about 1.2 times as
  often as the land alone would suggest, short of the clear pull the study looked for."
- **Why:**
  - The sentence now in place reads as "fires do not start near canals", which is wrong: most do, and so does most
    peat.
  - On the page it sits a few lines from a cited study, "drained peatland had up to 13 times the yearly fire-hotspot
    density". The cold reader stumbled on that pair.
- **Records it needs:** PP-3's `headline_share_S_1km` (gfa, viirs), `peat_land.A["1km"]`, and `value.E_1km_gfa` and
  `value.E_1km_viirs`.

**Approved by the owner on 29 October 2026; applied.**

### A3. Two methods (PP-4b). Recommend: yes.

- **Now:** "Two independent methods often disagree on where a fire started."
- **Draft (28 October):** "Where two independent methods both found a fire (a global atlas of burned areas and the
  first satellite detection), they usually placed its start close together but not within a kilometre: about 1.2 km
  apart on a typical fire, and within 2 km for 77%."
- **Why:** "Often disagree" overstates it. The median gap is 1.23 km against a mark of 1.0 km.
- **Records it needs:** PP-4b's `value.median_km` and `value.share_within_2km`.

**Approved by the owner on 29 October 2026; applied.**

### A4. Signals within a season (AN-3). Optional; recommend yes, with today's correction.

- **Now:** "Within a season, no signal gave a reliable warning before a province's fires took off."
- **Draft of 28 October:** "Within a season, no signal both rose ahead of a province's fires and dated their start
  better than the calendar alone."
- **Corrected draft (29 October):** "Within a season, no signal both rose reliably ahead of a province's fires and
  dated their start at least a week better than the calendar alone."
- **Why the correction:** The risk-forecast signal did date the start better than the calendar, by 1.5 days, but the
  mark was 7 days. So the 28 October draft would be false.
  - On everything else, that signal passed: it rose first before 81% of onsets, with a 16-day median lead and 14% false
    alarms.
  - The dryness signal and the rain signal failed on more than dating.

**Approved by the owner on 29 October 2026; applied.**

### A5. Peat-care villages (PR-5). New, from the cold read. Recommend: yes.

- **Now:** "Peat-care villages did not clearly have fewer fires after they joined than similar villages."
- **Draft:** "Villages did not clearly have fewer fires after they joined the peat-care programme than similar villages."
- **Why:** "After they joined": joined what?

**Approved by the owner on 29 October 2026; applied.**

### A6. Same dryness since 2016 (PR-1). New, from the cold read. Optional.

- **Now:** "There are too few seasons on record to tell whether, at the same dryness, peat burns less than it did
  before 2016."
- **Draft:** "Whether peat has burned less at the same dryness across the seasons since 2016 cannot be told yet: the
  four seasons before 2016 were too few to say what to expect."
- **Why:**
  - It sits directly under PR-2's "clearly fewer" for 2026. A reader sees "clearly fewer" and then "too few seasons to
    tell", and wonders which is true.
  - The draft says what the inconclusive result is about: the 2012–2015 fit did not hold up on its own years. It keeps
    the claim table's "too few seasons to tell".
- **Note:** Do not use PR-1's point estimate (0.338) anywhere. Its record marks the check inconclusive.

**Approved by the owner on 29 October 2026; applied.**

### A7. Fires take off later (PR-4). New. Recommend: yes.

- **Now:** "Fires now take longer to take off after the ground dries out than they did in 2015."
- **Draft:** "In southern Sumatra and in Kalimantan, fires took at least two weeks longer than in 2015 to take off
  after the ground dried out, in two of the three later drought seasons; in northern Sumatra the peat never dried that
  far."
- **Why:**
  - "Now" says more than the check found. PR-4 passed in two of three province groups, each in two of the three later
    seasons:
    - southern Sumatra: 14 days longer in 2023 and 31 in 2026;
    - Kalimantan: 16 days longer in 2019 and 27 in 2026.
  - Group A never reached the dryness onset.
- **Note:** PR-4 is not named in any row of the claim table. Its sentence rests on the check's own outcome label, as it
  did when it was written on 22 October.

**Approved by the owner on 29 October 2026; applied.** The page names the group as its record does, "northern and
central Sumatra" (Aceh, North Sumatra, West Sumatra, Riau and the Riau Islands), where the draft said "northern
Sumatra".

### A8. (c) Rewetting works (PR-3): the proposed addition. Recommend: yes.

- **Now:** "Places near the dams and wells did not clearly burn less in 2019 than similar drained peat without them."
- **Proposed (28 October):** "Places near the dams and wells did not clearly burn less in 2019 than similar drained
  peat without them; they had more fire, for reasons this comparison cannot separate."
- **Why:**
  - The record went the other way: treated over control was 2.07 in 2019 (95% interval 1.31 to 2.47) and 1.99 in
    2026.
  - "Did not clearly burn less" is true, but it understates that.
  - The matching balanced 2015 fire density (ratio 1.007), so "the works went to land that burns more" is not shown
    either.
- **What the clause does:** It reports the direction without a cause. That keeps it inside "not shown in our data",
  and it never reads as "rewetting causes fire".
- **Cited beside it on the page:** Salmayenti et al. 2026 found 22% fewer hotspots near the works in 2019. The two
  results now sit side by side without comment; the cold reader noticed the tension. With the clause, the page states
  our direction plainly and leaves theirs as theirs.
- **If you approve:** I would also add one line to the technical article's limits: "the comparison of places with and
  without the works rests on matching, which cannot rule out differences it did not measure". A general form of that
  line is already there.

**Approved by the owner on 29 October 2026; applied.** The limits line sits in the article right after the general
line, which already says the same of both comparisons; merging the two is yours to decide.

---

## B. Wording added after the results: applied, for your approval

The cold reader was a separate agent, given only the rendered text of the story and asked for every handoff, pointer and
skim gap. Its findings were applied where they stayed inside the claim table: handoffs, pointers, order, headings and
skim gaps. Where they would change a result sentence, they are in A.

### B1. The opening

**Hero lead (28 October, unchanged):**

> Not so far: 2026 had the most fire detections since 2015. Yet at the same dryness, peat had about half as many fire
> detections as in 2015.

**Standfirst, before (28 October):**

> From 1 August to 16 October 2026, satellites made 304,013 fire detections over western Indonesia, the most since
> 2015. Yet at the same dryness, peat had about 52 fire detections for every 100 in 2015, and fires took longer to take
> off once the ground dried out. This study could not show that the dams and wells built to keep peat wet, or the
> peat-care villages, were the reason.

**Standfirst, after (29 October):**

> From 1 August to 16 October 2026, satellites made 304,013 fire detections over western Indonesia, the most since
> 2015. In 2026, peat as dry as in 2015 had about 52 fire detections for every 100 then, and fires took longer to take
> off once the ground dried out. This study could not show that the dams and wells built to keep peat wet, or the
> peat-care villages set up to watch for fire, were the reason for the drop.

**What changed:**

- The second "Yet" is gone. There were two within three lines.
- "Peat-care villages" is glossed where it is first used.
- "For the drop" says what "the reason" is for.

**Recommend:** approve.

**Approved by the owner on 29 October 2026; applied.**

### B2. "The short answers" (new: the glance box)

Each answer is the chapter's claim sentence. The only new words are the leads in bold below; question 1 and the "About
half" item are records.

1. "**How bad was 2026?** The worst season since 2015: 304,013 fire detections from 1 August to 16 October 2026, against
   428,952 over the same days of 2015."
2. "**How much of the fire burns on peat?** About half. Peat covers 12 to 16% of the land in this study, yet it held 46
   to 49% of all fire detections from 2012 to 2026, on three different peat maps."
   - "About half" is said only while every map's pooled share lies within five points of a half. They are 46 to 49%.
   - I first wrote "Where does most of the fire burn? On peat." That is false for 2012–2026 pooled, so it went.
3. "**Can a bad season be seen coming?** Forecasts issued months ahead could not reliably tell a bad season from an
   ordinary one. Within a season, no signal gave a reliable warning before a province's fires took off."
4. "**Can fires be pinpointed?** Partly. 88% of the land that burned in 2019 lay within a kilometre of a satellite fire
   detection. But two independent methods often disagree on where a fire started."
5. "**What kind of land burns?** Of the kinds of land on the forestry and oil-palm maps, fire fell hardest on state
   production forest: it covers 30% of the land in this study but held 40% of the fire detections from 2012 to 2026.
   Land that looks like oil palm had less fire than its share of the land. Satellites show where land burned, not who
   lit the fire."
6. "**Can it be stopped?** Not so far. In 2026, peat as dry as in 2015 had about half as many fire detections, but this
   study could not show that the dams and wells or the peat-care villages were the reason for the drop."
7. "**Does burned land recover before it burns again?** This study cannot say: its maps did not come close enough to a
   published count of how often peat burns, so it draws no conclusions of its own about recovery. Fire keeps returning
   to the same places: in 2026, 59% of the fire detections fell in the 143 squares that burned most in 2015 and 2019."

**Recommend:** approve.

- "Partly" in item 4 is a verdict word over one pass, two fails and two checks still to run. If you prefer no verdict
  word, drop it.

**Approved by the owner on 29 October 2026; applied.**

### B3. The peat line (TN-2, a measurement)

- **Before (28 October):** "This study's own count, from 2012 to 2026, on three different peat maps: peat covers 12 to
  16% of the land, yet it held 46 to 49% of all fire detections."
- **After:** "Peat covers 12 to 16% of the land in this study, yet it held 46 to 49% of all fire detections from 2012
  to 2026, on three different peat maps."
- **Why:** It now leads with the answer and is highlighted as the peat chapter's answer.

**Recommend:** approve.

**Approved by the owner on 29 October 2026; applied.**

### B4. The land-type block (TN-1, measurements; 28 October)

The first sentence was reworded today. The other three are unchanged:

1. **Before:** "Fire fell hardest on state production forest: it covers 30% of the land in this study but held 40% of
   the fire detections from 2012 to 2026."
   **After:** "Of the kinds of land on the forestry and oil-palm maps, fire fell hardest on state production forest: it
   covers 30% of the land in this study but held 40% of the fire detections from 2012 to 2026."
   - **Why:** Peat, on a different map, holds 46–49% of the fire. The cold reader could not square the two "hardest"
     claims.
2. "Land that looks like oil palm, whether large plantations or small farms, had less fire than its share of the land,
   and so did conservation and protection forest."
3. "Before counting, the study expected oil palm to hold more than its share, as studies of concessions had found.
   These maps show where palm is planted, which is not the same as a concession's area."
4. "The public maps cannot separate state forest under forest-use permits from state forest without them, so this
   shows where fire fell, not on whose land."

**Recommend:** approve all four.

**Approved by the owner on 29 October 2026; applied.**

### B5. The El Niño paragraph (28 October; two small changes today)

**First sentence:**

- **Before:** "El Niño is measured by how much warmer than normal one stretch of the Pacific is."
- **After:** "Behind the dry season was El Niño, measured by how much warmer than normal one stretch of the Pacific
  is."
- **Why:** It ties El Niño to the chapter.

**Mid-paragraph:**

- **Before:** "…NOAA notice On it, 2026 is a strong El Niño but behind 1997 so far…"
- **After:** "…NOAA notice On that index, 2026 is a strong El Niño but behind 1997 so far…"
- **Why:** "It" landed on the link text.

**Unchanged, and kept as you required:** "On the traditional weekly index, Niño 3.4, the Pacific stood +3.3 °C warmer
than normal in the week centred on 7 October 2026, past that index's previous high of +3.0 °C (the week centred on 18
November 2015). NOAA's official index is now a relative one (RONI), which takes the warming of the whole tropical ocean
out of the reading. … On that index, 2026 is a strong El Niño but behind 1997 so far: +1.69 °C for July to September,
against +1.84 °C in 1997."

**Recommend:** approve.

**Before publishing:** the lead re-fetches the two NOAA texts. RONI updates by the 5th of each month; the forecast
discussion of 12 November.

**Approved by the owner on 29 October 2026; applied.**

### B6. The both-links sentence (AN-4a and AN-4b both passed; 28 October)

> Yet each step held up on its own: issued in June, the forecasts told the drier seasons from the wetter ones, and how
> dry the ground got matched how much burned, season by season.

- **Why it exists:** The claim table says to name the link that failed. Neither failed, so the page says both held.
- **Recommend:** approve together with A1. Without A1 the pair reads as a contradiction.

**Approved by the owner on 29 October 2026; applied.**

### B7. 2026 against 2015 at the same dryness, by island (PR-2's reported units; new chart)

- **Title:** "At the same dryness, the drop was larger on Sumatra's peat than on Kalimantan's". Said only while the two
  islands' 95% intervals do not overlap:
  - Sumatra 0.31 (0.19 to 0.46);
  - Kalimantan 0.64 (0.50 to 0.81).
- **Deck:** "Fire detections on peat in 2026, for every 100 on peat as dry in 2015, from 1 August to 16 October. Hover
  a bar for its 95% range. West Kalimantan's peat showed no clear drop."
  - The West Kalimantan line appears only while its interval contains 1: 1.17 (0.71 to 1.88).
- **Bars:**
  - all the study's peat, 52;
  - Sumatra, 31;
  - Kalimantan, 64;
  - West Kalimantan, 117;
  - a line at 100 marked "2015".
- **Why add it:** So that the hopeful fact cannot be over-read. The drop at the same dryness was not everywhere.
- **Recommend:** approve.

**Approved by the owner on 29 October 2026; applied.**

### B8. After the fire (RE-G2 failed)

**Before:** the pre-written `recovery()` text, unchanged in `claims.js`:

> Before measuring recovery, the study checked whether its maps reproduce a published count of how often peat burns.
> They did not match closely enough: on Kalimantan's peat they put about 38 years between fires, against the published
> 28 (on Sumatra's, 53 against 45). So this page draws no conclusions of its own about recovery; what it says about
> recovery is other researchers' work.

**After:** the chapter's highlighted answer, then its numbers:

> Whether burned land recovers before it burns again, this study cannot say: its maps did not come close enough to a
> published count of how often peat burns, so it draws no conclusions of its own about recovery.
> - On Kalimantan's peat the maps put about 38 years between fires, against the published 28; on Sumatra's, 53 against
>   45.

Then:

> From space, burned land soon looks green again. Other researchers have measured what that green is, how long forest
> takes to come back, and how soon the same land burns again:

**Recommend:** approve. It claims nothing, as the table requires after a failed gate.

**Approved by the owner on 29 October 2026; applied.**

### B9. The close and the hope (task 1: the hope section checked)

**Before:** a section "What gives hope":

> In 2026, the same dryness brought fewer fire detections than in 2015: peat as dry as then had about 52 for every 100,
> and fires took longer to take off once the ground dried out. And drought can be seen coming months ahead: forecasts
> issued in June told the drier seasons from the wetter ones, over 46 seasons since 1981.

**The check:**

- **First half:** True, from records, and inside the claim table: PR-2 passed, "for 2026 alone". It also carried PR-4,
  which no row of the table names; that is a second fact, and the rule is one.
- **Second half:** "Drought can be seen coming months ahead" uses the table's reserved words. "Months ahead" needs AN-1
  and AN-2, and both failed. A reader takes it as "the fire season can be seen coming", which softens a failed
  result. So it went.

**After:** a close, "Can the haze be stopped?" (no "So": the cold reader saw it tie the close to the chapter before
alone):

> **Not so far.** 2026 had the most fire detections since 2015. Forecasts issued months ahead could not reliably tell a
> bad season from an ordinary one. Places near the dams and wells did not clearly burn less in 2019 than similar
> drained peat without them. Peat-care villages did not clearly have fewer fires after they joined than similar
> villages.

> **One hopeful fact: in 2026, peat as dry as in 2015 had about half as many fire detections.** That is about 52 for
> every 100 in 2015. What made the difference is still open: this study could not show that the dams and wells or the
> peat-care villages were the reason.

- **The close's body:** Pre-written sentences only (season record, AN-1, PR-3, PR-5).
- **The hope:** One fact, PR-2 (0.522, 95% interval 0.42 to 0.65, pass mark ≤ 0.70 with upper bound < 0.90).
  - Set up in the hero lead and the standfirst, landed in the close.
  - It gives no cause, and it says the cause is open.

**Recommend:** approve.

**Approved by the owner on 29 October 2026; applied.**

### B10. Story bridges (connective text, no result)

- **2026 to peat:** "Much of the fire in this record burns on peat." It was "Much of that fire…", which the cold reader
  read as "the hidden fires" in the line before.
- **Into "Can a bad season be seen coming?":** "Peat dries out in dry years, and dry years can be forecast."
  - Later in the same chapter: "The study tested forecasts as they were issued, in June, July and August, to see whether
    they could tell a bad season from an ordinary one, and how early within a season a province's fires could be seen
    coming. Warnings themselves came early in every bad year:" (the timeline follows).
- **Into "Can fires be pinpointed?":** "Even a good season forecast would not say where each fire will start, so the
  study also asked how precisely fires can be placed."
  - The "still to come" sentence now sits beside the two satellites it concerns.
- **Into "What kind of land burns?":** "Knowing where a fire started still does not say who started it. People often
  ask who is burning, but satellites show where land burned, not who lit the fire; the study asks what it can answer
  instead: on what kind of land the fires fall."
  - Later: "The study counts the fire detections…". It was "It counts", whose "it" was three bullets back.
- **Into the rewetting chapter:** "Since peat holds so much of the fire, Indonesia set out after 2015 to keep it wet."
  - Later: "…the records of Indonesia's peat restoration agency hold 30,084 works…". It was "the peat agency's records",
    which named no agency.
  - Before the cited list: "Beside those tests: other researchers' findings, the rules, and what became of the agency."
    The old "Other researchers have measured the same works:" introduced a list that is mostly laws and agency news.
- **Into "Does burned land recover…":** "The fire that does come keeps returning to the same places. In 2026, 59% of the
  fire detections fell in the 143 squares that burned most in 2015 and 2019."
- **Moved:** "In 2026, of the provinces that burned most, West Kalimantan had more fire detections than in 2015" now
  sits beside the province chart. It had been in the paragraph about how satellites see heat.

**Recommend:** approve.

**Approved by the owner on 29 October 2026; applied.**

### B11. Headings

The h1 and two h2s all asked "can it be stopped?". The chapter headings are now the questions they answer:

| Before | After |
|---|---|
| Seen months ahead? | Can a bad season be seen coming? |
| Where fires start | Can fires be pinpointed? |
| What kind of land burns | What kind of land burns? |
| Can it be stopped? | Has the fire on peat come down, and did the rewetting do it? |
| After the fire | Does burned land recover before it burns again? |
| What gives hope | Can the haze be stopped? (the close) |

The section chips follow the headings.

**Recommend:** approve.

**Approved by the owner on 29 October 2026; applied.**

### B12. Explore: the province finder, and the two tools ported from the August 2026 dashboard (task 3; all new)

**Lede:**

> Three ways into the record: your own province's fire seasons, a next-day fire-risk map of past seasons, and where the
> smoke over seven cities came from. The map and the tracing were built in August 2026, before the study above; each is
> shown with what checked it.

#### Next-day fire-risk map

**Intro:**

> This forecast, built in August 2026, gives each square of land the chance that satellites will detect a fire there a
> few days later. It works from what is known on the day: how dry the ground and the air are, the fuel, the peat, the
> state of the oceans and the fires of the days before. Pick a day and how far ahead to look; the dots are the fires
> detected on the day the forecast was for.

**Status lines, from `public/data/stats.json`, `data/article.json` and `days.json`:**

- **Passed, "How good is the forecast?":** "Scored on three seasons it had not seen (2016, 2017 and 2018), the forecast
  one day ahead reached an AUC of 0.875 on a 0–1 scale, where 1 is perfect and 0.5 is chance; the pass mark was 0.80.
  It also beat the usual chance of fire for that place and time of year, and the Fire Weather Index, at 1, 3 and 7 days
  ahead."
- **Failed, "Does it rank the worst seasons blind?":** "2015 and 2019 were never used to fit it. 2015 ranked first of
  the seven seasons the forecast covers, but 2019 ranked second, below the top tenth the check required."
- **Not tested, "The maps of other seasons.":** "The days from 2012, 2016, 2018 and 2026 come from seasons the forecast
  was fitted or calibrated on, so they show the forecast and test nothing."
  - **Why:** The map's days come from the final model. It was fitted on 2012 and 2016–2018 and calibrated on 2026, so
    only its 2015 and 2019 days are a blind replay.
  - Each day is labelled under the map:
    - "2015: a season the forecast never saw. This day is a blind replay."
    - "2012: a season the forecast was fitted on. Shown, not tested."
    - "2026: the season used to calibrate the forecast. Shown, not tested."

**Note:**

> Next-day fire-risk map for 258 days from 13 June 2012 to 25 August 2026. It opens on 14 October 2015, the day with the
> most fire detections on the map (16,059). 141 of the days are from 2015 and 2019. The forecast covers the area it was
> built for, 1,955 squares of land, 416 of them in Malaysia and Brunei, and it was not rebuilt for the study above. A
> map gives a chance of fire, not a warning.

**Details:** AUC by lead, the forecast and the Fire Weather Index on the same days.

**G-J5:**

- The brief and the spec group G-J5 with the smoke tracing.
- Its record (`stats.json`, `scored_on`: "the model's own seasonal mean risk") tests the forecast, so it is shown with
  the map.
- The record also says a 90th-percentile mark over seven seasons can admit only one of the two years. The page does not
  say so, because that would read as an excuse for a failed check. The article does not say it either.

#### Smoke tracing

**Intro:**

> On a smoky day, where had the air come from? Pick a city and one of its worst days: parcels of air are traced 72 hours
> back along the winds, and the fires burning beneath them light up. Switch direction to follow the smoke forward from
> that day's strongest fires. The tracing shows where the air passed, not who lit any fire.

**Status lines:**

- **Failed:** "Traced forward from the fires and backward from the cities, the smoke's direction agreed within 30° on
  61% of the bad-air days; the pass mark was 70%."
- **Passed:** "In Singapore the traced smoke rose and fell with the fine dust measured on the ground: a rank correlation
  (Spearman's ρ) of 0.53 over 795 days, against a pass mark of 0.5. The other cities are compared too, but they were
  not part of the pass mark."
- **Not tested:** "Which provinces the air came from. No check tested these shares."
  - The side panel repeats "Shown, not tested".
  - A day with no fire beneath reads: "in the 72 hours before, the air passed over no fire the satellites detected."

**Note:**

> Smoke tracing for seven cities on 77 smoky days, from 15 February 2014 to 29 August 2026. The tracing follows the
> winds alone: it is not a model of smoke chemistry, and each line is one parcel of air, not a plume. By 72 hours the
> parcels have spread about 177 km from their centre, so a province is near the edge of what it can tell. How high the
> smoke rose came from the Copernicus fire service's satellite-based estimate for only 4% of the parcels; for the rest
> a simpler rule was used.

**Details:** each city's ρ, what it was compared with, and whether it was in the pass mark.

**Wording rules kept:**

- The old dashboard's "Backward · blame" button is now "Where the air came from".
- No "blame" anywhere.
- Province shares only. Nothing below province level.

**Recommend:** approve.

**Approved by the owner on 29 October 2026; applied.**

### B13. Limits: one item added

> The fire-risk map and the smoke tracing were built in August 2026 for an area that includes Malaysia and Brunei, and
> were not rebuilt for this study; the map's days from seasons it was fitted on are shown, not tested.

**Approved by the owner on 29 October 2026; applied.**

### B14. Check names

**Three relabelled on 28 October, so that "Failed" beside them reads true:**

| Check | Before | After |
|---|---|---|
| AN-4b | How dry it gets explains how much burns | How dry it gets matches how much burns |
| PP-3 | Fires on peat start near canals and roads | Fires on peat start near canals and roads more often than the land would suggest |
| PP-4b | Two methods agree where fires started | Two methods agree where fires started, to within a kilometre |

**Five new names, for the August 2026 checks in the checks list:**

- G-J1: "The fire record keeps out volcanoes and gas flares"
- G-J2: "The next-day fire-risk forecast beats simple rules and the Fire Weather Index"
- G-J3: "Smoke traced forward and backward agrees on its direction"
- G-J4: "The traced smoke matches Singapore's measured haze"
- G-J5: "Replayed blind, 2015 and 2019 rank among the worst seasons"

**Recommend:** approve all eight.

**Approved by the owner on 29 October 2026; applied.**

### B15. The opening picture: words under it (new)

> The picture replays the season day by day, from 1 August to 16 October: each spark is a square of land with fire
> detections that day. In 2026 there were 304,013 detections over those days; in 2015, 428,952.

- A week-by-week table (2026 beside 2015) follows in a fold.
- The picture gained a Play/Pause button and a day slider: arrow keys move a day, and under reduced motion the whole
  season shows.

**Approved by the owner on 29 October 2026; applied.**

### B16. The technical article (task 2; entirely new)

**What it is:** Retold in the questions' order, modelled on the air-quality and night-lights articles.

**Sections:**

1. data and licences;
2. method and the rules, with the one amendment (written without its code);
3. this season;
4. seen coming;
5. pinpointed;
6. what land burns;
7. can it be stopped;
8. after the fire;
9. the record;
10. the August 2026 tools, with their five checks and the neural network of September 2026 (six checks, all failed);
11. how sure we are: every check with its pass mark, outcome and computing date;
12. limits;
13. the answer, with the hope.

**How it is built:**

- Its result sentences are the main page's.
- Its "Result" lines say each record's values: estimate, 95% interval and the units reported beside it.
- Pass marks are printed as the check records state them. For PP-1 and PP-2, which have no record yet, they come from
  the spec's checks table.
- RE-P1 to RE-P9 show "Set aside", never their values.
- The tally counts them as set aside, not as passed or failed: "seven passed, nine failed and one was inconclusive;
  nine recovery checks are set aside behind a failed gate (six of them had run); two have not run yet".

**Interpretive sentences in it, for your eye:**

- "So the checks that rank the big seasons cannot claim to be blind to their order." (from the spec's "Seen before")
- "Fire is rare, on 3.8% of square-days, so AUC flatters any forecast: the same predictions have an average precision
  of 0.292 at one day, 7.8 times the base rate." (`article.json` rescore)
- The limit "The comparisons of places with and without the works, and of villages in and out of the programme, rest on
  matching, which cannot rule out differences it did not measure."
- AN-2: "None of the five bad seasons was warned, with no false alarms: the forecast September dryness stayed below the
  warning level every year, its highest a Drought Code of 314 for 2015."
- PR-1: "…outside the range the pass mark allows, so the check is inconclusive and its estimate for the later seasons is
  not used."

**Recommend:** approve.

**Approved by the owner on 29 October 2026; applied.**

---

## C. (d) The shared glossary (site-wide: proposed only, not edited)

The case's copy must stay identical to `shared/glossary.js`, or the glossary gate fails. So the change belongs in
`shared/` and then `ops/glossary sync`, which is the lead's call.

### Niño 3.4

- **Before:** "The standard gauge of El Niño: how much warmer or cooler than normal the sea surface is over one box of
  the central Pacific, in degrees. The bigger the positive number, the stronger the El Niño."
- **Proposed:** "The traditional gauge of El Niño: how much warmer or cooler than normal the sea surface is over one box
  of the central Pacific, in degrees; the bigger the positive number, the stronger the El Niño. Since February 2026
  NOAA's official index has been the relative one (RONI), which takes out the warming of the whole tropical ocean, so a
  traditional reading can look stronger than the official one."

### ONI (also stale)

- **Before:** "NOAA's Oceanic Niño Index: the Niño 3.4 reading averaged over three months, the figure agencies use to
  declare an El Niño or La Niña."
- **Proposed:** "NOAA's Oceanic Niño Index: the Niño 3.4 reading averaged over three months, which agencies used to
  declare an El Niño or La Niña until NOAA replaced it with the relative index (RONI) in February 2026."

The RONI entry already says it is "NOAA's official El Niño index, in place of the classic ONI".

**Recommend:** yes to both. The /elnino/ pages use the same glossary, so check them at the next sync.

**Approved by the owner on 29 October 2026; the lead applies it site-wide.**

---

## D. Records corrected today: no page claim changed

### `pipeline/context_facts.json`

After the edits, `context.py --check` reads 48 of 48 verified.

- **BPGMN:**
  - **Before:** "On 15 October 2026 President Prabowo swore in Satyawan Pudyatmoko as head of a new national peat and
    mangrove agency, BPGMN, who blamed canals for drying peat."
  - **After:** "On 15 October 2026 President Prabowo swore in Satyawan Pudyatmoko as head of BPGMN, a new national peat
    and mangrove agency; he said the many canals are what dries out peat."
  - **Why:** "Who" attached to the agency. The new wording follows the quote: "sumber kekeringan di lahan gambut adalah
    kanal yang jumlahnya sudah sangat banyak".
- **Inpres 11/2026:**
  - **Before:** "…and bars it on peat and within 500 metres."
  - **After:** "…and bars it in peat ecosystems and in 500-metre buffer zones."
  - **Why:** "Within 500 metres" of what? The quote says "ekosistem gambut dan zona penyangga dengan radius 500
    meter".
- **Vetrita and Cochrane 2020, notes field only (not shown on the page):**
  - The window of the 64% and 41% is now explicit: peat forest standing in 2007 that burned afterwards. The paper's
    section 4.1 is quoted.
  - The note is dated 29 October 2026.
  - The research report was already corrected on 28 October.

### `pipeline/revamp_results.py`

`results.json` now carries:

- each check's pass mark and computing date, from its record;
- the spec's pass mark for checks not yet run;
- each measurement's "expected beforehand" lines.

The checks it carried are unchanged; I checked them against the 28 October file. The measurements gained only their
"expected" lines.

---

## E. (task 5) Consistency with the forest case's results (unpublished: not named on any page)

- **KF-4:** 10.1% (95% interval 8.8 to 11.7%) of the natural land burned in 2019 was palm, pulpwood or farmland by
  2025, against BNPB's 80%.
- **KF-1:** Fire's share of forest loss was 43% in 2016 and 4–5% a year since 2021.

**Checked:**

- the main page;
- the article;
- the 48 quoted facts;
- `claims.js`;
- `docs/fire-haze/story.md`.

**No sentence on either page conflicts.** Neither page says what burned land becomes, nor fire's share of forest loss.
The recovery facts concern regrowth and re-burning, not conversion.

**Two places to watch (neither is on a page):**

1. **The facts record's Vetrita note:** 64% and 41% of peat forest standing in 2007 that burned afterwards had become
   agriculture by 2015 (D above).
   - Different window, region and definition from KF-4. It must never be put on a page as "most burned land becomes
     plantation".
2. **The research report's short answer,** `data/research-2026-10-18/recovery/REPORT.md` line 12: "Much burned land ends
   up as farms or plantations."
   - It rests on that same Vetrita figure, and sits uneasily beside KF-4.
   - If the page ever takes a recovery line from that report, use the paper's own words and window, not this headline.

---

## F. Still open

- **Publication:** held by your rule until BPGMN replies.
- **The "Built" date:** still reads 28 October 2026. It moves when these changes are committed, because it reads the
  case's last commit.
- **Before publishing:** the lead re-fetches the two saved NOAA texts.
- **Chapter order:** `story.md`'s choice 2 is still open: "Can it be stopped?" right after "Why peat burns", instead of
  near the end. The page keeps the story's order.
  - A9: **Approved by the owner on 29 October 2026; kept.**
- **The hero lead and the standfirst:** both give the answer, one after the other. The hero's "Yet" is now the only
  one. If you want the standfirst to carry only figures, say so.
- **Not run:**
  - PP-1, the finer map;
  - PP-2, the ten-minute satellite;
  - RE-P7 to RE-P9;
  - TN-1p, the permit files.
- **Ministry:** report our use of SIGAP by 22 April 2027 (Permenhut 2/2026 Art. 31). Add `khg_ar_250k` to it.
