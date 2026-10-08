# Reviewer panel

Seven reviewer agents read the draft of 4 October 2026, each from one angle, and all seven said **major revision**. They agree the fire forecast is honestly tested, but the project around it is not yet a service: no one is named to run it, the plan does not fit 24 months, and the Mekong half is untested. These are AI reviews, not peer review. Each error listed below was checked against the case records or its source before the text changed.

## Verdicts

Scores from 1 to 5.

| Reviewer | Relevance | Novelty | Soundness | Feasibility | Impact | Clarity | Their main point |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Funder (ASTIF panel) | 4 | 3 | 3 | 2 | 3 | 4 | No one is named to run it after March 2029, and partners are invited, not committed |
| Fire and peat scientist | 5 | 3 | 2 | 3 | 4 | 4 | It mostly forecasts fires that continue; the peat and smoke methods are not yet specified |
| Statistician | 5 | 3 | 3 | 3 | 4 | 4 | The headline beats the weakest rival; on the daily list, the gain over last week's fires is small |
| Agency duty officer | 5 | 3 | 3 | 3 | 3 | 4 | Not yet a service: no issue time, list sizes, delivery channel or line of responsibility |
| Viet Nam partner | 4 | 3 | 3 | 2 | 3 | 4 | The Mekong half is a promise: no result, no fixed area, and a trial inside its build |
| Plain reader | 4 | 3 | 3 | 2 | 3 | 3 | "87 in 100" will be repeated as "87% accurate" |
| Ethics and governance | 5 | 3 | 3 | 3 | 4 | 4 | It never says who may warn the public, and its outputs could be used to assign blame |

Against the eight criteria in the [call announcement](https://astnet.asean.org/wp-content/uploads/2026/09/ASTIF_Call_2026_Announcement_Final_.pdf), the funder scored collaboration 2, partner contributions 1, deliverables 2 and sustainability 1: mostly the parts this draft leaves out on purpose.

## What they agree on

1. **The plan does not fit 24 months** (6 of 7). The Mekong trial sat inside its build; peat and smoke cannot go live in Southern ASEAN within the grant; the Mekong live season ends before its April–May peak. *Done:* Figure 3 now builds the Mekong fire forecast in July–December 2027, and Section 9 and the Q&A say only the fire forecast can go live in Southern ASEAN. *Your call:* trial peat and smoke in 2027, run the Mekong live season to May 2029, and tie the June 2028 checkpoint to the call's mid-term review on 1 April 2028.
2. **The daily list barely beats last week's fires** (5 of 7): 28% against 24%, and the first version already meets every fire target. *Done:* Section 7 and the Q&A give both baselines. *Your call:* add targets on the daily list itself (fires caught and false alarms, at agreed list sizes), with a margin over last week's fires and past fire patterns.
3. **The Mekong half is untested and its area undefined** (5 of 7). *Your call:* run the existing pipeline on past Mekong seasons before submission and report it like Section 6; use ASEAN's Mekong sub-region; score Viet Nam by fire region and season.
4. **An area 28 km across is coarse** for crews, mountains and U Minh (5 of 7). *Done:* the Q&A says what a listed area is for. *Your call:* test a finer grid for fire history and fuel in pilot provinces.
5. **No one is named to run it after March 2029, and partners are invited rather than committed** (4 of 7). *Your call:* name a host and partners. The funder suggests ASEAN's regional weather centre, which the haze centre's agreement asks to strengthen regional early warning, and a work package led by Viet Nam.
6. **Who issues warnings** (4 of 7). *Done, please confirm:* the abstract and the Q&A now say forecasts go to the agencies with the duty to warn, and the project issues no public warnings itself.
7. **Peat and smoke lack a stated method** (4 of 7), and the smoke check failed. *Your call:* name the peat method (the fire scientist suggests a peat hydrology model such as PEAT-CLSM, required to beat the Drought Code) and the smoke model (for example HYSPLIT, compared with Copernicus's smoke forecasts).
8. **Governance and the people who use fire** (2 of 7): no advisory board, ethics approval, publication rule or consultation with smallholders and indigenous communities. *Your call:* add a short governance section.

## Errors they found, and what changed

| What was wrong | Found by | Checked in | Now |
| --- | --- | --- | --- |
| The 61%, 12% and 2% came from a list pooled over three years, not a daily list | Funder, fire scientist, statistician, plain reader | split\_results.json | Daily figures 41%, 10% and 6% (Sections 6, 11) |
| Section 7 compared the daily list with past fire patterns (19%) but not last week's fires (24%) | Statistician, plain reader | split\_results.json | Both given |
| "Strongest where fires are already burning or spreading" | Funder, statistician | split\_results.json | "Most of the fires it catches are in places already burning" |
| "Did even better in the worst years", when more of their fire was continuing | Funder, agency | split\_results.json | Reworded (Sections 6, 7) |
| With the actual weather, "little change at one to three days"; three days rose from 85 to 87 | Statistician | risk\_meta.json | Corrected (Section 6) |
| Seven days ahead, its percentages run high: given 28%, 18% burned | Fire scientist, statistician | risk\_meta.json | Caveat added (Section 6) |
| "Learned from only seven years"; each test model learned from three seasons | Fire scientist, plain reader | risk.py | Corrected (Section 10) |
| One satellite (Suomi NPP) only; low-confidence detections counted as false alarms | Fire scientist, statistician | fires\_audit.json, config.py | Stated (Sections 5.2, 5.3, 10) |
| Brunei's fire records were never downloaded | Fire scientist | config.py | Stated (Section 5.1) |
| The Indian Ocean Dipole index arrives about three months late | Fire scientist | indices\_meta.json | Stated (Section 5.2, Q&A) |
| Land cover is a 2021 map, which may show the scars of earlier test years | Statistician | config.py | Added to limitations (Section 11) |
| "ASEAN's own factsheet", and the quote dropped "large-scale" and "medium" | Ethics | Factsheet \[6\] | Corrected (Section 1) |
| \[22\] is one provincial station's review, not the national agency's | Agency | Reference \[22\] | Corrected (Section 1) |
| ERA5's delay was five days in one place and six in others | Statistician, plain reader | ERA5 page \[57\]; our check | Both given (Section 5.2) |
| Figure 3's Mekong trial began before its build ended | Funder, agency, Viet Nam partner, plain reader | Figure 3 | Build split (Figure 3, Section 9) |
| "36,000 early deaths a year" with no period | Plain reader | Marlier et al. 2019 \[12\] | "over the coming decades" |
| One to three days of warning cannot direct canal blocking | Agency, fire scientist, plain reader | Section 8 | Peat agency row reworded |
| Smaller points: "to replace lost sensors", the haze centre's role, "two kinds of fire", hotspots at all confidence levels, the riskiest group's range | Several | Sections 1, 2, 5.7, 6, 8 | Reworded |

**Checked and left as they were:** calibration is fitted on a separate season, not the test year (risk.py); the same-day 83, unseen-area 87 and riskiest-1% figures are in the case's review record; 2015 and 2019 are the two worst seasons since 2012 by satellite fire count in the study area, with 2014 close behind.

## Still open

- Name the partners, the host after March 2029 and Viet Nam's work packages (left out of this draft on purpose).
- Name the call category, "Category 2: AI for Space, Earth, Ocean and Climate Intelligence", and link the project to APASTI 2026–2035, as the call asks.
- Reference \[64\] is a palm-oil association's news item; an official source would be stronger.
- Remove "This is a draft for discussion" before submission.

## The reviewers

Each is a reusable agent in `.claude/agents/proposal-reviewer-*.md`: funder, fire-scientist, statistician, agency-user, mekong-partner, plain-reader and ethics. They read `docs/karhutla-proposal/proposal.md`, which the page build writes. Their full reports are in `docs/karhutla-proposal/reviews/2026-10-04/`.
