# Review: ASEAN Fire and Haze Early Warning (agency duty officer)

Pages opened: references [21], [22] and [29].

## 1. Verdict

**Major revision.** A credible, honest forecast, not yet a service: it does not show what it adds to my hotspot map, when it arrives, at what scale, through which system, or who answers for it.

- Relevance to the call: **5**. AI for a cross-border hazard, two member states.
- Novelty: **3**. Open per-country scoring is new here; machine-learning fire chances are not (ECMWF's Probability of Fire).
- Soundness: **3**. Held-out years, baselines and bootstrap ranges are right; targets, event and comparator are not operational.
- Feasibility in 24 months: **3**. The fire forecast exists; peat and smoke cannot go live in Southern ASEAN in time.
- Impact for ASEAN: **3**. Its list catches 28% of next-day fires, last week's fires 24%; no operator is named.
- Clarity for non-specialists: **4**. Plain and candid; "one day ahead", "place" and "warning" are undefined.

## 2. Strengths

1. It shows its failures and limits: two failed checks (Section 6), "Many warnings will not be followed by fire" and "It does not say who is to blame" (Section 11).
2. Calibrated chances ("Where it said about 2%, fire followed 2% of the time", Section 6) can be weighed against a deployment's cost; "high" cannot.
3. Separate lists for continuing fires and quiet places (5.3, step 7) match suppression and prevention work.
4. A silent trial season, targets set in advance, and "live use there does not start" if missed (Section 9).

## 3. Major concerns

**1. Lead time is undefined, and mostly not new.** *Where:* Section 8, "one to three days of warning"; 5.3, "Each morning"; Section 6, "59 in 100" next-day fires were where fire already burned that week. *Why:* With no issue time, data cut-off or local-time target, "one day ahead" may mean this afternoon's satellite pass. The 5% list "caught 28%" of next-day fires against 24% for last week's fires, which I already have, and "2% of isolated new fires". *Fix:* state issue time, cut-off and target window, rescore on them, and headline the gain over last week's fires; count warning time for first fires only.

**2. The go/stop targets ignore false alarms.** *Where:* 5.7 sets targets only on ranking and Brier score; "Hits and false alarms" get none, though Section 2 warns "standard scores can hide how many false alarms a system gives". *Why:* The first version already clears every fire target on point scores (Section 6), so the checkpoint tests little beyond the real-time switch. "Fire" seems to be any detection surviving cleaning (5.3): one small burn makes a hit, and Indonesia counted 20,928 or 1,278 hotspots on one day, depending on the rule [20]. *Fix:* targets on hits and false alarms at each agency's list length, for events it defines, with false alarms costed in crew-days and flight hours.

**3. It is not tested against the rating we use.** *Where:* Section 6, "78 for the index (Copernicus's version)"; the watch-list row leaves the index out. *Why:* SPARTAN's page describes that index, FWI, as "besarnya intensitas api jika terjadi kebakaran hutan" (how intense a fire would be). SPARTAN also lists FFMC, which the South Sumatra review describes as ease of ignition, and DC; Section 2 reports that on peat the Drought Code "ranked fire days better than the standard index". *Fix:* compare with SPARTAN and MetMalaysia classes, FFMC and DC included, at their thresholds and equal list lengths, using partners' archives.

**4. A 28 km square is not a crew assignment.** *Where:* 5.1, "about 28 km across, roughly the size of Singapore"; Section 8, crews "Patrol the riskiest places". *Why:* The 5% list is about 100 Singapores a day; it must say where inside each square to go and whose land it is. In Viet Nam's mountains a 28 km grid blurs the "climatic variations" stations miss (Section 7). *Fix:* give each listed square's district, sub-district, villages and land status, with the 375 m detections, peat and clearing inside it; test a finer grid for fire history and fuel.

**5. No line of authority.** *Where:* Abstract, "issues warnings"; Section 8, BMKG will "Compare its fire-danger rating with our forecast every day"; 5.8, forecasts "published under an open licence". *Why:* Nothing says what my officer does when your chance is high and SPARTAN is low, or who answers for a miss. The Fire Alert Tool's notices are "aligned with the Fire Danger Rating System (FDRS) information" (its about page), so feeding it (5.3) shows the public two numbers for one place. After a big fire, anyone can show the square was rated high and no crew went. Smoke reach names foreign cities (5.6): ASMC's call, not yours. *Fix:* no public warnings; guidance to the mandated issuers under a written protocol covering display, disagreements, advisory status, misses and what is published when.

**6. The agencies that act are not in the plan.** *Where:* Section 9 invites ASMC, the haze centre, BMKG, the peat agency and Viet Nam's provincial offices; the trial is "not sent out as warnings"; "training for agency staff" (Section 8) is absent from Figure 3. *Why:* BNPB, provincial disaster offices and the forestry ministry that runs Manggala Agni and SiPongi+ are Section 8 users, not invitees; nor is any Malaysian, Bruneian or Mekong-neighbour agency, though their land is forecast. The plan has nobody use it daily before live use. *Fix:* invite the operating agencies from month one; shadow-run the trial in their operations rooms, logging decisions and feedback; train staff to read chances, the two lists and the blind spots, in Bahasa Indonesia and Vietnamese.

## 4. Minor points

1. Section 1's "monthly review by Indonesia's weather agency" [22] is one provincial station's page. I opened it: July 2025 shares per class, no hotspots. Its FFMC was "Ekstrem" 61.3% of July, too often to steer crews. Cite it.
2. "Retrain the model each year" (5.3): the live model is not the one that passed. Retest before swapping; version bulletins.
3. "two short lists" (5.3) have no stated length. With isolated places at "1.0% on average" (Section 6), the quiet-places list suits prevention patrols, not crews; say so.
4. Re-wetting by "Block drainage canals" (Section 8) is not a 1-to-3-day decision; offer a monthly ranking.
5. No delivery time or fallback for late "Free operational forecasts" (5.2). The Fire Alert Tool pushes "once a day at approximately 1900hrs (GMT+8)"; say which push you meet.
6. Before the trial, replay 2026 with duty officers: where would the list have put the "about 43 helicopters" (Section 8)?

## 5. Questions for the applicants

1. At what local time is each forecast issued, using data up to when, and for which hours? *Not answered* (5.3, 5.4). *Must contain:* local times, the data cut-off, and scores rescored on that window.
2. How many squares per province per day on each list, and how many stay quiet? *Partly* (Sections 6, 11). *Must contain:* per-province hits, false alarms and crew-days spent on empty squares.
3. When your chance is high and SPARTAN is low, which does my officer follow? *Not answered.* *Must contain:* a named issuer and a written rule agreed with BMKG.
4. Who answers when a large fire starts in a square you rated low? *Not answered* (Section 11 lists only limits). *Must contain:* advisory status, the agency's authority, miss reviews, terms of use.
5. How does it reach a crew base: SiPongi+, BMKG's pages, the Fire Alert app? *Partly* (5.3: "maps, two short lists and a data link"). *Must contain:* channel, format, language, time, and the channel owner's agreement.
6. What if 2027 is wet and few fires burn? *Not answered.* *Must contain:* a minimum event count for a valid checkpoint, and a fallback.
7. Which agency runs it from April 2029, with what staff and money? *Partly* (Section 9: "the aim is for a partner agency"). *Must contain:* the agency's name and written commitment.

## 6. Overstated or inconsistent

- "It did even better in the worst years" (Section 7), when "Even more of the fire was continuing" (Section 6): the easy cases.
- "danger ratings tend to warn too often" (Section 7): no rating's false alarms are shown; "about half" your top 1% had no fire (Section 11).
- Section 1 faults the index because "four fires in five" fell outside its top 10%; your top 5% misses 72% (Section 6).
- Daily "peat dryness and smoke reach for two regions" (Section 8), but Section 9 sends peat and smoke warnings "only after they pass" a 2028 season, the grant's last in Southern ASEAN.
- Schools "Prepare closures" (Section 8), yet "It does not forecast pollution levels itself" (5.6).
- Figure 3: the Mekong build ("Jul 2027–Jun 2028") overlaps its "trial season: Jan–May 2028".
