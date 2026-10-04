# Funder review: ASEAN Fire and Haze Early Warning

## 1. Verdict

**Major revision.** The forecasting core is fundable; the project around it lacks committed partners, a plan that fits, and an owner.

- Relevance to the call: **4**. Fits Category 2 ("AI for Space, Earth, Ocean and Climate Intelligence") and "resilient"; silent on "competitive".
- Novelty: **3**. Standard algorithm, close to ECMWF's Probability of Fire; the open, regionally scored service is new.
- Soundness: **3**. Pre-set targets, published failures; but every fire target is already met, and the headline is a hindcast.
- Feasibility in 24 months: **2**. Three products, two regions; the Mekong build overlaps its own trial.
- Impact for ASEAN: **3**. Real gap; no committed agency, no host after 2029.
- Clarity for non-specialists: **4**. Plain and candid; "riskiest 5%" means two things.

Call criteria (Call Announcement, Section 9, page 5): relevance 3 (category and APASTI unnamed); regional problem 4; collaboration 2; cross-sectoral and cross-Sub-Committee 1; technical soundness 3; partner contributions 1; deliverables 2; sustainability 1. Team, budget and letters are absent by design; I scored the text.

## 2. Strengths

1. Targets fixed before testing; failures published (5.7; Section 6 shows two).
2. Gap evidenced: BMKG's review "does not check them against the fires that followed" (Section 1).
3. Tested prototype: 87 against the index's 78; 83 against 76 among quiet places (Section 6).
4. Reuses free detection ("Nothing: these alerts feed our forecasts", Section 2), openly licensed (5.8).
5. "It must not be used to accuse a company, a province or a person" (Section 11) makes regional adoption possible.

## 3. Major concerns

**1. No owner after March 2029.** "the aim is for a partner agency to run the daily system" (Section 9); "It is cheap to run" (Section 7), uncosted. Sustainability is scored, and the Call pays R&D salaries only for "newly hired R&D personnel", capped at 30% (Section 6, page 3). *Fix:* name the host: ASMC, which Annex 2 of the ACC THPC agreement mandates to "strengthen the region's early warning and monitoring system, through research and development" (quoted in docs/karhutla-asean-impact.md). Co-build with its staff, cost yearly running, and make "host runs it unaided for a month" a deliverable.

**2. Partners are invited, not committed.** Agencies "will be invited to test and review the results" (Section 9). The Mekong forecast covers "burning areas in Laos, Cambodia, Thailand and Myanmar" (5.1), yet no agency there has a role; four of nine user rows in Section 8 are Indonesian; no COSTI Sub-Committee or sectoral body is named. Criteria (iii), (iv) and (vi) score this. *Fix:* make Viet Nam a co-lead with its own work packages (encouraged, Call Section 4, page 2); add Thailand (GISTDA) or Malaysia, whose weather service produces the regional danger rating; name the COSTI meteorology and space sub-committees; approach ECMWF via Copernicus as an EU Dialogue Partner collaboration, firming the Probability of Fire comparison.

**3. Viet Nam's part is thin.** Section 2 cites satellites finding "about 5,600 tonnes" of farm-burning particles where a rice-field count found "about 76,000 tonnes", yet the forecast is trained and scored on satellite detections. It answers stations being "too localised" for mountains with "Forecasts for every area" on a 28 km grid. U Minh Thượng's 2002 fire ("about 3,000 hectares") was about 4% of one square; the peat map's resolution is unstated; "The exact area will be set in the first months" (5.1). Viet Nam is what makes the project eligible. *Fix:* define now the Mekong area, Viet Nam's deliverables and the U Minh resolution; also score against provincial fire records or ASMC's "ASEAN-wide burned area mapping product" (ASMC H2A 2026 page).

**4. The plan does not fit 24 months.** Figure 3 runs "Build: peat, smoke, Mekong: Jul 2027–Jun 2028" across "Mekong region, trial season: Jan–May 2028". The southern trial starts in month three, after switching to real-time weather (5.4) and "fifteen years" of records (Section 10). Peat and smoke "send out warnings only after they pass" their "first season in 2028" (Section 9), Southern ASEAN's only live season, so neither warns anyone there within the grant. Mekong live use ends "before the Mekong region's April and May peak". The June 2028 checkpoint ignores the Call's 1 April 2028 mid-term review (Section 7, page 4); nothing covers a "stop". *Fix:* drop RQ6 (nearest check: "the test as set could not be passed"); feed expected fires into ASMC's existing "smoke haze dispersion modelling capabilities" (same page), not a tracker that failed its check; go/no-go per region, the southern one at mid-term; tabulate live months by product and region; cost the stop branch.

**5. On the daily list the AI barely beats simple rules, and no target tests it.** The daily top 5% "caught 28% ... last week's fires 24%" (Section 6). In docs/karhutla-new-fires/split_results.json ("daily_top5") the model catches 41% of continuing fires against 40% for last week's fires, and 10% of spreading and 6% of new fires against 12% and 10% for past fire patterns. Every fire target in 5.7 is already met (87 against 78 and 74; Brier skill 0.12; 83 against 76). In an AI call the model must earn its place. *Fix:* add a "last week's fires, then past fire patterns" baseline with a pre-set daily-list margin; lead with the quiet-places list, where the gain is real (riskiest tenth: 47% of next fires against 36%, same file; 39% against 36% at three days); score SPARTAN and Malaysian ratings, archived from June 2027.

**6. Deliverables and use are unmeasurable.** "training for agency staff" and "how many agencies received the daily forecasts ... and what they did with them" (Section 8) lack numbers, dates or method; criterion (vii) scores this. *Fix:* a dated deliverables table; use targets (agencies fed per country, staff trained, decisions logged, and how).

## 4. Minor points

1. Proposals "must fall under one" category (Call Section 1, page 1): name Category 2, map to APASTI 2026–2035, and address "competitive".
2. Cite the Second Haze-Free Roadmap and ASEAN Peatland Management Strategy (both in your file).
3. Your file says ACC THPC's agreement takes effect "only after six ratifications"; is it in force? Section 8 relies on "the job its founding agreement gives it".
4. Reference [64] is GAPKI, the palm-oil producers' association; cite an official source.
5. Add the Mekong's Level 3 alert of 27 March 2026 (in your file).
6. "Malaysia's official readings could not be used openly" (5.2): how will Malaysian smoke warnings be checked?
7. Training must sit within eligible activities (Call FAQ iv, page 6); ASMC's annual H2A workshop is a channel. Delete "This is a draft for discussion".

## 5. Questions for the applicants

1. Who runs it from 1 April 2029, at what yearly cost? *Not answered* (Section 9: "the aim"). Needs a named host, person-months, a handover test.
2. What does the Viet Nam partner lead? *Partly* (5.1, Section 8). Needs a Viet Nam-led work package, named provincial offices, data agreements, dated outputs.
3. How will you score Vietnamese fires satellites miss? *Not answered.* Needs an independent record, its detection rate, a target.
4. What does the model add over "last week's fires, then past fire patterns"? *Not answered.* Needs that rule's daily-list catch on the same held-out years and a pre-set margin.
5. Which products warn live before 31 March 2029, and where? *Partly* (Section 9). Needs a product-by-region table matching Figure 3.
6. What if June 2028 says stop? *Not answered.* Needs a costed fallback tied to the mid-term review.
7. Will ECMWF supply Probability of Fire? *Partly* ("Where ECMWF's forecasts can be obtained", Section 2). Needs an agreement on data, period, joint publication.
8. Who operates the ASEAN Fire Alert Tool now? *Not answered.* Search listings date MAHFSA, its programme, April 2019–June 2025 (IFAD and CIFOR-ICRAF pages would not open). Needs the operator's written agreement.

## 6. Overstated or inconsistent

- Abstract: "how dry the peatlands are, and which cities the smoke is likely to reach"; Section 8: "Daily forecasts of fire chance, peat dryness and smoke reach for two regions". Under Section 9 neither warns in Southern ASEAN within the grant.
- Abstract: "strongest where fires are already burning or spreading"; daily list: 10% of spreading fires against 12% for past fire patterns (split_results.json).
- Section 6's "riskiest 5% of places caught 61% ... 12% ... and 2%" (and Section 11's 2%) is the pooled list in split_results.json; the next row's 28% is the daily list, where these are 41%, 10% and 6%.
- "It did even better in the worst years" (Section 7), with no baselines, though "81% in 2015, 76% in 2019" of fire was continuing.
- The abstract's 87 omits that its weather records "arrive about six days late" (5.4).
- "invited to test and review" (Section 9), "deliver into their own systems" (Section 10), "partner agencies" (5.7): three levels of commitment.

*Opened:* the ASTIF portal, the Call Announcement PDF, ASMC's H2A 2026 page; files as named.
