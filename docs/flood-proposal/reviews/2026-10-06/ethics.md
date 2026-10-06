# Ethics, data-governance and AI-safety review: ASEAN Flood Early Warning and Prevention

Reviewer role: ethics, data governance and AI safety. Draft reviewed: docs/flood-proposal/proposal.md, 6 October 2026.

**Verdict: major revision.** The safeguards mean well and some are real. But the three that carry the safety case (the human gateway, the controls on the language models, and the data rules) are written as promises, not designed. In places the design works against them.

**My three most important points**

1. **The human gateway cannot do what the proposal says, and if it fails, it fails silently.** One project-team member must read every flag and sign every release. During a flood this repeats "as often as new data arrive", across two basins whose trial seasons overlap in November and December 2027. If that person is busy or asleep, or faces a false auditor flag, nothing goes out, and staff may take silence to mean safety. Accountability is pinned on that one person, not on the institutions that build and run the system (issues 1 to 4).
2. **The language-model layer has holes exactly where floods are worst.** The data steward holds back "river gauges that jump", which is what a record flood looks like. The assistant bypasses the gateway, can read unreleased material and answers only in English. Its target (one unsupported claim in twenty) cannot be checked with a test set of realistic size. The "may never" rules are instructions to the model, not enforced controls. The evidence offered for the agents (Section 5.6) is not in the source cited, and it describes a different task (issues 7 to 14).
3. **Data governance and the politics of the river and forest watch are asserted, not designed.** The proposal does not say where agency data and staff personal data are processed when agents call commercial models abroad, although Indonesian and Vietnamese rules restrict this. The staff trials have no ethics approval, no consent and no protection from blame. The rules on publication contradict each other. And "changes, not culprits" does not stop a ranked map of buildings on riverbanks, forest loss or sand-mining barges from naming culprits by location. The region has real precedents of evictions and violence (issues 19 to 26).

How I rate severity: critical means fix before submission, because the safety case depends on it. Major means fix before submission, or the panel will raise it. Minor means fix if space allows. Every critical item can be fixed by changing the design and the wording, with no new research.

---

## A. Accountability and the human gateway

### 1. One person cannot meaningfully review every release in a fast flood. Critical.

- **Quote.** 5.2: "When a flood is building, it repeats as often as new data arrive, and the person on duty signs each release." 5.3: "The person on duty reads the auditor panel's findings and every flag, then approves each release of briefings and alerts, changes it, or stops it", and "the person on duty is a trained member of the project team on a published roster, with a named backup".
- **Why it is a problem.** Table 1 gives satellite rain "Every 30 minutes to an hour" and river levels "Hourly to daily". A building flood could therefore produce a new release roughly every hour in each basin, each with four auditors' findings to read. The Viet Nam trial (September to December 2027) and the Indonesia trial (November 2027 to March 2028) overlap during central Viet Nam's flood peak (Section 9), so one roster covers two basins at once. One person and a backup cannot keep this up around the clock through a flood lasting several days, and the sign-off becomes a click. The signer is also a project-team member: not the agency's hydrologist, without local knowledge of the river, and with no authority over the agency. The review cannot be substantive.
- **Evidence.** ASEAN Guide on AI Governance and Ethics (2024), p. 26 (https://asean.org/wp-content/uploads/2024/02/ASEAN-Guide-on-AI-Governance-and-Ethics_beautified_201223_v2.pdf): "The human should take the time and effort to make such an assessment rather than simply accepting the AI system's response for efficiency's sake." On p. 25 the guide lists as a factor "whether it is operationally feasible or meaningful for a human to be involved in a decision-making process". ITU, UNDRR, WMO and IFRC (2026), *Leveraging AI to enhance MHEWS* [69], p. 119 (https://www.itu.int/en/ITU-D/Emergency-Telecommunications/Documents/2026/EW4All/AI-EW4All-Report_%20final.pdf): "Human oversight must therefore be substantive rather than symbolic. Decision-makers require both the authority and the capacity to interrogate model outputs, understand uncertainty ranges, and override automated recommendations when contextual knowledge warrants caution." And p. 130: "Maintain human oversight for life-safety decisions, with defined levels of review that can evolve as systems are validated."
- **Fix.** Replace "signs each release" with levels of review. Suggested wording: "A person must sign any alert that starts, raises, lowers or ends a warning level for an area, and any briefing whose forecast category changes. Updates that change no level go out under a standing approval, after the software checks, marked 'automatic update, not reviewed'. In the highest category, two people sign, one of them the agency's own forecaster." Add a staffing plan: shifts during floods, a limit on sign-offs per person per hour, and a target for the time between a threshold being crossed and a signed release. Measure and publish how long each review takes.

### 2. If nobody signs, nothing is sent: the gateway fails silently. Critical.

- **Quote.** 5.3: "Nothing the system releases reaches anyone until a person has signed it off." 5.1, among the things the auditor panel may never do: "Let anything with an open flag go out". 5.3: "either can switch an agent off".
- **Why it is a problem.** Everything passes through the gateway, so it is a single point of failure. A person on duty who cannot be reached, a queue that is too long, or a false flag from one of four language-model auditors on an urgent alert all lead to the same result: no alert. Staff who have come to rely on the system will read silence as "no threat". Switching an agent off has no defined fallback (what happens to incoming data when the data steward is off?). Section 10 has no row for the person on duty being unavailable or overloaded.
- **Evidence.** ASEAN Guide (2024), p. 13: "precautions should be put in place so that humans can intervene to prevent harm, or the system can safely disengage itself in the event an AI system makes unsafe decisions". The same page asks for a "Business continuity plan" and a "Disaster recovery plan".
- **Fix.** Design the gateway to fail visibly. If an alert that crosses an agency threshold is not signed within a set time, it goes to the backup and then to the agency's duty officer. Meanwhile, recipients get a fixed holding notice: "An unreviewed flood signal exists for [area]. Check official warnings now." Flags on alerts in the highest category must be resolved within a time limit; otherwise the alert goes out with the flag printed on it. For each agent, say what the system does when that agent is switched off. Add these failures to Section 10.

### 3. One named individual is accountable, instead of the institutions. Major.

- **Quote.** 5.3: "That person is accountable for what goes out" and "An AI agent is never accountable", and "Every release carries the name of the person who signed it". Section 12: "The person on duty who signed the release is accountable for what went out". Section 7: "No AI is ever accountable."
- **Why it is a problem.** The signer sees only what the agents show them. A reading the data steward held back, an error the auditors missed, or something left out never reaches the gateway. Holding that person accountable for the outcome makes them the part of the system that takes the blame for failures they could not see. The proposal assigns no accountability to the lead institution as builder and operator, to the model and cloud vendors, or to the data providers. It has no liability, indemnity or insurance arrangement. Printing names on every release and publishing the roster exposes junior staff personally after a deadly event. Scientists have been prosecuted over risk communication before, so this risk is real.
- **Evidence.** ITU et al. (2026), p. 118: "Responsibility may span data providers, model developers, deploying agencies, and operational decision-makers, with no single actor having full visibility into the system as a whole. Assigning liability across this chain, absent explicit contractual or regulatory frameworks, leaves accountability diffuse and contestable." Also on p. 118: "The presence of a human reviewer is insufficient if authority is ambiguous or if institutional incentives encourage automatic reliance on model recommendations." ASEAN Guide (2024), p. 15: "Deployers should be accountable for decisions made by AI systems". *Expanded ASEAN Guide on AI Governance and Ethics: Generative AI* (2025) [73], p. 19 (https://asean.org/wp-content/uploads/2025/01/Expanded-ASEAN-Guide-on-AI-Governance-and-Ethics-Generative-AI.pdf): "Developers, cloud service providers, deployers, and users have a shared responsibility". On L'Aquila, from search-result summaries (pages not opened) of Science (https://news.sciencemag.org/earth/2014/11/updated-appeals-court-overturns-manslaughter-convictions-six-earthquake-scientists) and Nature (https://www.nature.com/articles/515171a): six scientists and one official were convicted of manslaughter in 2012 over advice given before the 2009 earthquake. On appeal in 2014 the six scientists were acquitted, and the official's conviction was upheld.
- **Fix.** Suggested wording: "In the first phase the lead institution is accountable for the system and everything it releases; after handover, the agency that runs it is. The person on duty is responsible for each release decision under a written procedure, and is protected when they follow it." Add a table of who is responsible for what (data providers, model developers, the project, model and cloud vendors, agencies, the person on duty). Get legal advice in each country on liability for trial outputs. Arrange insurance or indemnity for the people on duty, and hold incident reviews without blame. Put a role code, not a name, on each release, and keep names in the internal log.

### 4. Redress is reduced to "the log answers". Major.

- **Quote.** 5.3: "Anyone affected can ask why a warning was or was not given, and the log answers."
- **Why it is a problem.** It promises too little. The report the proposal follows asks for remedy, not only explanation, and the log explains only the system's own steps, not an agency's decision to warn or not. It also promises too much. Opening the logs to "anyone affected" would release staff names, internal flags, trial material and agency data, which Section 10 says the agencies control. The proposal gives no process, no time limit and no rule for removing personal data.
- **Evidence.** ITU et al. (2026), p. 118: "Redress challenges emerge when affected communities seek explanation or remedy following harm. Vulnerable populations often lack the technical expertise, institutional access, or legal standing required to contest AI-informed decisions ... When commercial software providers are involved, contractual liability limitations may further complicate avenues for recourse." On p. 130 the report asks for frameworks that specify "what recourse exists if systems fail".
- **Fix.** Suggested wording: "People affected can ask the agency that issued a warning how it was made. Within [n] days, the project gives the agency the system's record for that event, with personal data removed. Where the system erred, the error is corrected and published, and the person is directed to the agency's own complaints process." Agree this process with each agency at set-up.

### 5. Trials "without acting" leave no rule for passing on a danger the official warnings miss. Major.

- **Quote.** 5.2: "In trial seasons, alerts go only to a small group of staff, marked as trials, who judge them without acting on them." RQ6 (Section 3): "measure how quickly staff act on alerts".
- **Why it is a problem.** Suppose the trial system forecasts a dangerous flood that the official warnings do not. Saying nothing is hard to defend, and acting outside an agency's mandate is worse. The proposal has no rule for this. Trial alerts can also be screenshotted and forwarded, and then they work as unofficial public warnings. RQ6 contradicts the trial design: if staff do not act, their actions cannot be timed.
- **Fix.** Agree a rule with each national forecasting service. Suggested wording: "If a trial forecast for an area exceeds [level] and the official warnings do not, the person on duty passes it to the duty forecaster at the national forecasting centre, marked as an unverified research forecast, and that forecaster decides what to do. Every such handover is logged and published after the season." Trial staff agree in writing not to forward trial outputs, and every trial output carries "TRIAL: NOT A WARNING". Reword RQ6 as "how quickly staff read each alert, and what they say they would have done".

### 6. The claimed fit with ASEAN's "human-in-the-loop" category goes too far. Major.

- **Quote.** 5.3: "This is the human-in-the-loop approach that ASEAN's guide on AI governance and ethics asks of systems whose errors could cause serious harm: the AI recommends and people decide [74]." Section 5: "The agencies with that duty make every decision".
- **Why it is a problem.** Several agent actions take effect without a person approving them. The data steward holds data back, auditor flags block releases, the river and forest watcher "removes false alarms" before anyone sees them, and the alert agent decides who receives what (all 5.1). The assistant's answers go straight to staff (5.3). In the guide's terms these are "human-over-the-loop" (people supervise) or "human-out-of-the-loop" (no human check). The guide also expects a written risk assessment, which the proposal does not mention.
- **Evidence.** ASEAN Guide (2024), p. 25: "Human-in-the-loop: AI system only provides recommendations that humans use as an input to make decisions. Humans have full control over decision-making and AI can only provide supporting information." On p. 24 the guide recommends "proper documentation of risk impact assessments (refer to Annex A for an example of a risk impact assessment template)".
- **Fix.** Before the trials, fill in the guide's Annex A risk impact assessment for each agent, place each of its actions in one of the guide's three categories (in, over or out of the loop), and publish the result. Reword 5.3: "Release decisions follow the guide's human-in-the-loop approach; some data-handling steps are supervised by people (human-over-the-loop), and are listed in Annex X with their safeguards."

## B. The language-model agents and errors they make up

### 7. The data steward can hold back the readings that signal a record flood. Critical.

- **Quote.** 5.1: "Checks every dataset as it arrives: late or missing files, rain gauges stuck at zero, river gauges that jump ... It combines fixed rules, statistical checks and its own reading ... It clears the data, or holds it back and flags the person on duty". 5.2: "Anything doubtful is held back and flagged."
- **Why it is a problem.** In a record flood, true readings look like faults. River gauges do jump, and the proposal's own example is 3,211 mm of rain in under four days on Bach Ma Peak (Section 1). A filter that by default holds back "doubtful" data, partly on a language model's "own reading", works against exactly the extremes that matter. It does so at the moment the person on duty is busiest. It also contradicts 5.4 ("The AI does not make the forecast"): an agent that decides which data reach the forecast model shapes the forecast.
- **Evidence.** ITU et al. (2026), p. 70: "AI systems may perform well on average conditions while underperforming during the events that matter most for protecting lives and livelihoods."
- **Fix.** Suggested wording: "No reading is withheld silently. Only fixed, tested rules may exclude data automatically; the agent may add a flag but never remove a reading. When a flagged reading is extreme, the forecast runs both with and without it, and both are shown." Test the data steward on past record floods in the pilot basins (for example October 2025 on the Thu Bon), with a published target that no true extreme is withheld.

### 8. The assistant bypasses the gateway and can read unreleased material. Critical.

- **Quote.** 5.3: "The assistant's answers are the one exception to the gateway. They go straight to the staff member who asked". 5.1: "only from the record". Figure 2 describes the record as "every input, forecast, check, message and answer, logged; flags wait for a person". Abstract: "A person signs off every release".
- **Why it is a problem.** During a flood, staff will ask the assistant whether a place will flood tonight. The answer reaches them unreviewed, perhaps in a language that is not theirs (issue 18), and is checked only afterwards. The "record" includes drafts, held-back data and releases the person on duty stopped, so the assistant can repeat the very forecast the gateway blocked. The Abstract and 5.3 say that every release is signed, so the exception has to be stated where those claims are made.
- **Evidence.** ITU et al. (2026), p. 98, the remedy it gives for AI errors: "Require human validation of AI-generated warning content, implement automated verification checks, and restrict AI autonomy in life-critical communication stages." On p. 85 it reports that an AI chatbot "falsely told users that Hawaii's tsunami warning had been cancelled", and warns that "AI hallucinations embedded can directly undermine the warning dissemination function by supplanting official alerts with plausible but false information."
- **Fix.** Let the assistant read only signed releases, published scores and documentation. Run the software figure check (5.4, step 3) on every answer before it is shown. Make the assistant decline operational questions such as "Will X flood?" or "Should we evacuate?", with a fixed reply that points to the latest signed briefing and the official warning. While an alert is active in the asker's area, send answers about that area through the gateway. Amend the Abstract: "A person signs off every briefing, alert and report; the assistant's answers, which draw only on signed material, are checked afterwards."

### 9. The assistant's error target is too loose for safety use, and cannot be checked with realistic test sets. Major.

- **Quote.** 6.8: "at most one test answer in twenty may contain a claim its sources do not support". 5.1: "Question sets written with agency staff".
- **Why it is a problem.** Five per cent is high for a channel outside the gateway. At that rate, a staff member who asks 20 questions on a flood day has a 64% chance of getting at least one unsupported claim. The target treats all claims alike, so a wrong river level counts the same as a wrong publication date. As written, the target also cannot be checked:
  - on a 20-question set, an assistant that is wrong 10% of the time passes 39% of the time;
  - one error in 20 is consistent with a true error rate as high as 21.6% (one-sided 95% bound);
  - showing a rate below 5% needs 59 questions with no errors at all.

  These figures are my binomial calculations. Question sets written in advance also miss what real users ask, and the project's own pilot shows this.
- **Evidence.** The pilot assistant's code, ~/Documents/MyWork/Demo/demo-lab/platform/assistant/api/qlog.py: "The assistant passed a fifty-question suite cleanly. Two questions from a real reader then found two genuine faults inside a minute ... Neither was in any suite anyone would have thought to write." And grounding.py in the same folder: "Every figure in the answers was verbatim correct ... and two answers were still wrong, in ways no numeric check could catch."
- **Fix.** Split the target by severity:
  - no wrong numbers, places, times or warning levels about current or forecast conditions, enforced by the software check before an answer is shown;
  - other unsupported claims below 5%, shown with a 95% upper bound below 5%, which needs a few hundred test questions;
  - a target for omissions, meaning an answer that is correct but fails to mention an active warning.

  Test with hostile questions, questions the record cannot answer, and real staff questions collected during a period before the trial when the system runs but sends nothing.

### 10. The "may never" rules are instructions to the model, not enforced controls. Major.

- **Quote.** 5.1, the column "What it may never do", for example: "Issue a public warning, or message anyone who has not signed up"; "Answer from outside the record"; "Change data without leaving a record". 6.8: "Each agent runs on a language model that can reach only the shared record and its own tools".
- **Why it is a problem.** A language model cannot guarantee it will not do something; only the software around it can. The proposal does not say how any rule is enforced, and it has no section on security. Agents read text from outside (bulletins, PDFs, staff questions). Such text can carry hidden instructions that make an agent send or hold back a message; this attack is called prompt injection. Alerts sent through ordinary messaging apps can be faked.
- **Evidence.** Expanded ASEAN Guide (2025), p. 11: "Measures should be taken to guard against 'prompt injection', 'data poisoning', and other kinds of Gen AI-specific attacks." ASEAN Guide (2024), p. 13: deployers should "make a minimum list of security testing (e.g. vulnerability assessment and penetration testing)".
- **Fix.** For each rule, name the technical control that enforces it, and test it. Examples:
  - "The sending service accepts only messages whose text matches a signed release, character for character, and only to recipients on a list the agency keeps."
  - "Agents can only read the database; the one thing they can write to is a log that cannot be edited."
  - "No agent can both draft and send."

  Add an assessment of how the system could be attacked, have testers try to break it before each trial, use authenticated delivery channels, and format alerts in the Common Alerting Protocol, the international standard format for alerts.

### 11. A language model sits in the alert path where a template would be safer, and its "reasons" are not real explanations. Major.

- **Quote.** 5.4: "briefings, alerts and reports follow fixed formats whose figures are filled in by the queries". 5.1, alert agent: "with the reason and the track record". Figure 2: "Analyst (AI agent: drafts each basin's briefing, with reasons)". 5.4, step 3: the program "removes any sentence without a source".
- **Why it is a problem.** If alerts are fixed formats filled in by database queries, a language model adds risk there and no value. A language model asked why the flow model forecast a flood cannot see inside that model. Any "reason" it writes is a plausible story, and it raises trust without grounds, which is the opposite of what the gateway needs. Deleting unsourced sentences automatically can remove a caveat and change the meaning of a safety message.
- **Evidence.** ITU et al. (2026), p. 85: "While less flexible than generative AI, template-based systems offer greater reliability, transparency, and lower computational resources".
- **Fix.** Have code fill alerts from templates, with no language model in that path. Limit the "reason" to observed conditions pulled by named queries, for example "rain upstream in the last 24 hours: 180 mm, wetter than 99% of past days" or "upstream gauge rising 0.4 m an hour". Label these "conditions behind this forecast", not "why the model predicted it". When a draft fails the figure check, stop it and redraft it instead of deleting sentences.

### 12. Language models calculate the track record, against the proposal's own rule. Major.

- **Quote.** 5.1, auditor panel: "It also scores every forecast against what happened and reports the skill each week." 5.4, step 1: "Language models only explain, check and deliver it, because they are unreliable with numbers [79]."
- **Why it is a problem.** The track record shown with each alert tells staff how far to trust it. If language-model agents calculate it, any error in it distorts trust in every alert.
- **Fix.** Suggested wording: "Skill scores are computed from the record by tested code; the panel reviews and reports them."

### 13. The evidence for the agents is not in the source cited, and describes a different task. Major.

- **Quote.** 5.6: "seven review agents with different roles checked the study's reported results against its records and code [82]. Between them they found more than ten problems that earlier checks had missed". 5.6: "It answers visitors' questions from 57 published pages and records any figure in an answer that does not appear in its sources." 5.1: "because reviewers with different roles catch different errors [72]".
- **Why it is a problem.** There are five separate problems:
  - **The source does not say it.** Reference 82 is the haze case page. Its source in the project repository, ~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/pages/ (index.astro and article.astro, last changed 26 September 2026), never mentions agents or this review. I checked the repository copy, not the live page. The fire proposal (docs/karhutla-proposal/proposal.md, Section 5.6) says the seven agents were "a funder, a fire scientist, a statistician, an agency duty officer, a Viet Nam partner, a lay reader and an ethics reviewer". That is a panel reviewing a document and its records offline, not auditors of operational briefings under time pressure.
  - **Misses are not counted.** The pilot counts the problems found, not the problems missed, so the panel's miss rate is unknown.
  - **The pilot assistant is built differently.** Its check only records figures and never blocks an answer. It is told to use general knowledge from outside its material. Its answers are deliberately not stored, so it has no measured error rate.
  - **Reference 72 tested something else.** It studies language models judging the quality of generated text, not catching errors.
  - **The auditors may share blind spots.** If all four run on "the cheapest model that passes its tests" (5.5), they may share one underlying model and the same blind spots.
- **Evidence.** ~/Documents/MyWork/Demo/demo-lab/platform/assistant/api/grounding.py: "So this is a MONITOR, not a gate ... it never blocks an answer", and "qlog deliberately keeps no answer text". The assistant's instructions in brain.py, in the same folder: "Use general knowledge freely for that kind of question ... and mark it in a few words as general knowledge rather than something this site states." The title of reference 72: "ChatEval: Towards better LLM-based evaluators through multi-agent debate".
- **Fix.**
  - Deposit a short report of the pilot with a DOI and cite it in place of the case page. The report should say what was reviewed, by which agents, what each problem was and how it was confirmed. Describe the pilot as "an offline review of a forecasting study's reported results".
  - Describe the pilot assistant accurately: "a monitor records unsupported figures; it does not block answers".
  - Set targets for how many planted errors the auditor panel catches, for each auditor and for the panel as a whole.
  - Run the auditors on at least two different families of model.
  - Plant errors copied from real past mistakes, not only invented ones.

### 14. The defence against rubber-stamping is too thin. Major.

- **Quote.** 5.3: "So the person on duty sees the auditors' doubts, not only their approvals, and how many errors get past the gateway is measured."
- **Why it is a problem.** Showing doubts does not break the habit of approving; it only lengthens the queue. If the auditors flag freely, the person learns to clear flags. If they rarely flag, the person learns to trust their silence. Measuring the errors that get past the gateway is right, but no target is set. Real errors are also too rare in a single season to measure this well.
- **Evidence.** Parasuraman and Manzey (2010) [75], *Human Factors* 52(3), abstract as shown in search results (Semantic Scholar page, https://www.semanticscholar.org/paper/b0e5a85803bb959ed2cbd47c51009cc48059c02c, not opened): automation bias "occurs in both naive and expert participants, cannot be prevented by training or instructions, and can affect decision making in individuals as well as in teams". ASEAN Guide (2024), p. 26, which 5.3 paraphrases correctly: the person "misses the occasional AI error due to 'muscle memory' where he/she becomes used to clicking on 'approve'."
- **Fix.**
  - Insert labelled test errors into the live sign-off queue at a known rate, so that the share caught at the gateway is measured every week. Publish a target for it.
  - Require a short typed reason for every sign-off in the highest category.
  - Limit flags per release, with the panel ranking its doubts.
  - Rotate the duty.
  - Show the forecast's own uncertainty first and the auditors' opinions second.

## C. Equity: who is and is not warned

### 15. The "last mile" is claimed but not reached. Major.

- **Quote.** Section 5: "The UN's Early Warnings for All initiative calls this last step the "last mile": making sure that warnings reach those at risk ... This project builds an ecosystem of AI agents around the forecasts to do that work". Section 8: "People living along the pilot rivers: earlier and better-targeted warnings".
- **Why it is a problem.** By design the system stops at agency staff ("no agent issues a public warning"), and in the first phase those staff do not act on it. The system does no last-mile work. Nothing measures whether the agencies' own warnings reach women, older people, people with disabilities, ethnic minorities, migrants, or people without phones.
- **Evidence.** Early Warnings for All Executive Action Plan [70], p. 30, as quoted in the project's notes (docs/karhutla-proposal/research-ai-2026-10-06/policy.md): "Outcome: Last-mile communication - All countries ensure the warnings reach those at risk by using multichannel dissemination and communication alerting".
- **Fix.** Reword it as "the step before the last mile: getting a checked forecast to the agency staff who decide and warn". Remove "earlier and better-targeted warnings" for residents from the first-phase impact. In the trials, record with each agency which communities its own warnings reach, by which channel and in which language, as a starting point for the second phase.

### 16. Population and building data undercount the poorest, and the ranking inherits that. Major.

- **Quote.** Table 1: "WorldPop and JRC population grids; open building footprints ... Used to say who lives in each forecast flood area". 6.7: "the rise in water level, together with the people living downstream, sets the rank".
- **Why it is a problem.** Population grids and open building outlines are weakest for informal settlements, crowded riverside housing and remote villages. Ranking channel changes partly by the number of people counted steers maintenance away from the places these datasets miss.
- **Evidence.** ITU et al. (2026), p. 48: "If informal settlements, displaced populations, or under-mapped rural areas are absent from training datasets or exposure layers, AI-derived outputs will systematically underestimate vulnerability." ASEAN Guide (2024), p. 25: "deployers are encouraged to give special consideration to impact on vulnerable and/or marginalised populations". And p. 12: "conduct regular testing of such systems to confirm if there is bias".
- **Fix.** In each basin, compare the grids with commune or village population figures and with agency lists, and publish how far each area is undercounted. Do not let a low count alone push a stretch of river down the ranking; flag such stretches for review. State that the ranking is one input to decisions, not a rule for allocating money or crews.

### 17. The floods left out are where many people die, and a calm river briefing can falsely reassure. Major.

- **Quote.** Section 11: "River floods, not every flood ... Flash floods in small, steep catchments and floods from overwhelmed city drains rise faster than daily forecasts allow".
- **Why it is a problem.** The proposal's own opening case, the Sumatra disaster of November 2025, was "floods and landslides" (Section 1, [7]). Upland communities on small, steep streams get nothing new from this system. Worse, a briefing that shows the main river within its limits can be read as "no danger" while a flash flood is coming down a tributary.
- **Fix.** Every briefing and alert should carry a fixed line saying what it does not cover. It should also repeat the current flash-flood guidance and official warnings for the same area, so that "no river alert" is never shown on its own. Name the hazards left out in Section 8, Impact.

### 18. The assistant is English-only, and the language of alerts and briefings is never stated. Major.

- **Quote.** 5.1: "in English, only from the record". Section 10: "In the first phase the assistant answers in English". Section 12: "the first phase has the time and the question sets to test one language well".
- **Why it is a problem.** I accept English-only as a deliberate limit of scope. It becomes a safety risk here because the assistant is the one channel outside the gateway (issue 8), and people under stress misread a second language more often. Staff will type in Vietnamese or Indonesian, and most models then answer in that language without any testing. The proposal never says what language alerts and briefings are written in. If they are in English, provincial and district staff are left out. If they are in national languages, the auditor that checks wording must work in those languages.
- **Evidence.** Expanded ASEAN Guide (2025), p. 28: "The development of open, regionally representative benchmarks reflective of ASEAN's languages, cultures, and values would support meaningful testing of Gen AI".
- **Fix.** State the language of every output. Code can fill alerts and briefings in Vietnamese and Indonesian from templates, with no language model needed. When the assistant receives a question that is not in English, it should reply with a fixed message in the same language pointing to the duty officer, without attempting an answer. Say who the English assistant is for (for example, national staff who work in English), and test whether the actual trial staff understand its answers.

## D. Data governance, sovereignty and dependence

### 19. The proposal does not say where agency data and staff personal data are processed, and commercial models abroad may break national rules. Major.

- **Quote.** 5.5: "Agents can run on commercial or open-weight models; each task uses the cheapest model that passes its tests, agency data stay where their owners' agreements say". Section 12: "Agencies keep their data, which stay where their owners' agreements say".
- **Why it is a problem.** Every agent call that reads the shared record sends agency data, and often staff names and messages, to whoever runs the model. The proposal does not say where the record is hosted, which vendors are used, whether they keep or train on what is sent to them, or what happens to the data when the project ends. Both countries restrict this.
- **Evidence.**
  - **Indonesia.** Government Regulation 71/2019, Article 20(2) (https://pasal.id/peraturan/pp/pp-no-71-tahun-2019/pasal-20): "Penyelenggara Sistem Elektronik Lingkup Publik wajib melakukan pengelolaan, pemrosesan, dan/atau penyimpanan Sistem Elektronik dan Data Elektronik di wilayah Indonesia". In English: operators of public-sector electronic systems must manage, process and/or store the systems and their data in Indonesia. Article 20(3) allows an exception only where "teknologi penyimpanan tidak tersedia di dalam negeri", that is, where the storage technology is not available in Indonesia. This applies once an agency runs the system.
  - **Viet Nam, Data Law of 2024.** As described by Vietnam Law Magazine (https://vietnamlawmagazine.vn/data-law-to-facilitate-cross-border-data-transfer-processing-73329.html), the law counts as cross-border "processing of data by Vietnamese agencies, organizations and individuals using processing platforms outside the Vietnamese territory". Summaries I found but did not read in full say that data classed as "core" or "important" need an impact assessment and approval, or advance notice, before transfer.
  - **Viet Nam, personal data.** The Law on Personal Data Protection (No. 91/2025/QH15) took effect on 1 January 2026 (search results from luatvietnam and DLA Piper; pages not opened).
  - **ASEAN.** Expanded ASEAN Guide (2025), p. 23: cross-border data flows should respect "the diversity of regulatory environments and data sovereignty rules among ASEAN member states".
  - **ITU report.** ITU et al. (2026), p. 49: "National data holders should retain ownership of raw data and ground-truth inputs, with defined arrangements for access, sharing and reuse. This helps prevent extractive practices".
- **Fix.** Add a data-management plan before set-up, covering:
  - the country where each basin's data are hosted;
  - a rule that agency data and staff personal data are processed only on infrastructure each agency approves (in the country, where the law requires it), using open-weight models wherever no compliant commercial service exists;
  - vendor terms under which nothing sent is retained or used for training;
  - deletion or return of the data when the project ends;
  - a data-protection impact assessment under each country's law;
  - the ASEAN Model Contractual Clauses for transfers between partners (approved by ASEAN digital ministers on 22 January 2021, per Singapore's data protection commission, https://www.pdpc.gov.sg/help-and-resources/2021/01/asean-data-management-framework-and-model-contractual-clauses-on-cross-border-data-flows; seen in search results).

### 20. The rules on publication contradict each other and let agencies veto findings about themselves. Major.

- **Quote.** Abstract: "all results are published, failures included". Section 7: "every result is published, misses included". Section 10: "They go to the agencies first, and the agencies decide what is made public". Section 12: "Results built from open data, and the methods and code, are published". 6.3: outlooks are tested "against climatology and the agencies' own outlooks".
- **Why it is a problem.** Forest-loss findings are built from open data, so one rule says they are published and another says the agencies decide. When an agency decides whether to publish a finding about its own channel maintenance, or a comparison showing its outlook no better than climatology (the long-term average), it has a conflict of interest. The data agreements may also forbid publishing scores, or trained model weights, derived from agency gauges.
- **Fix.** Publish one rule, agreed in the data agreements before the trials, in three tiers:
  - **Always published:** forecast and agent skill, error rates and incidents, in aggregate.
  - **Published after agency review, with a fixed embargo the agency can shorten but cannot extend without limit:** summaries of change for each basin, and comparisons with agency products.
  - **Never published by the project:** lists of individual buildings, mining sites or concessions, which only the agency holds.

  Also state whether trained model weights may be published.

### 21. Commercial models and foreign data services are single points of failure, and "cheapest" is the wrong rule. Major.

- **Quote.** 5.5: "each task uses the cheapest model that passes its tests". Section 7: "It is cheap to run and open." 6.5: "Where it does not beat the global forecasts at a gauge, the system uses theirs."
- **Why it is a problem.** Price changes, retired models, outages, account or payment failures and spending caps can all silence the agents in the middle of a flood. The project's own pilot assistant closes when its daily quota or monthly budget runs out. That is acceptable for a website and dangerous for a warning system. The fallback to Flood Hub depends on a pilot programme with no promise that it will stay available.
- **Evidence.** ~/Documents/MyWork/Demo/demo-lab/platform/assistant/api/spend.py: "THE CEILING IS Rp 500,000 A MONTH". When the quota or the ceiling is reached, main.py in the same folder returns HTTP 429 (too many requests) with "closed": True. Google's Flood Hub API FAQ (https://support.google.com/flood-hub/answer/16364606): "The pilot program offers truly first access to a handful of participants", and "the version provided is preliminary, so expect updates and changes that may break your usage code." ITU et al. (2026), p. 70: "reliance on externally developed AI systems could shape national forecasting autonomy in new ways. Operational implementation therefore requires clarity regarding licensing, data governance, model access, update cycles, and continuity arrangements."
- **Fix.**
  - Reword the rule: "Each task uses the most reliable model that passes its tests with a margin, within budget."
  - Fix the model version for a whole season.
  - Keep a tested open-weight fallback running on infrastructure the agency controls.
  - Make the path from forecast to alert work with no language model at all (issue 11).
  - Exempt active alerts from any spending cap.
  - Get Flood Hub API access in writing at set-up, and keep a tested fallback that uses GloFAS alone.
  - Add a table of dependencies: for each outside service, its licence, its owner, and how the system works if it stops.

### 22. "Free and open" overstates the licences. Minor.

- **Quote.** 6.2: "All data are free and open, except the agencies' own gauge records". Section 7: "All its data are free".
- **Why it is a problem.** FABDEM carries the licence CC BY-NC-SA 4.0 (confirmed in the project's own check, verify/methods_web.json), and the Global Flood Database carries CC BY-NC 4.0. Both are free but not open in the usual sense, because commercial use is excluded. FABDEM's share-alike term means flood maps made from it must be shared under the same licence if they are distributed. Any future use by an agency that recovers costs would need checking.
- **Fix.** Suggested wording: "All data are free of charge; two sources (FABDEM and the Global Flood Database) are for non-commercial use only, and flood maps made from FABDEM are shared under its licence."

## E. Blame and politics in the river and forest watch

### 23. "Changes, not culprits" does not stop the maps from naming culprits. Major.

- **Quote.** 5.5: "Reports describe changes, not culprits. No message names a person, company or community as the cause of a flood, a blocked channel or forest loss." 6.7: the watch maps "buildings on the banks and sand-mining barges". Figure 1: "Clear channels (dredge, remove blockages)". Section 8: "a ranked list of channel and forest changes to act on before the rains".
- **Why it is a problem.** A change with a location is an accusation without the word:
  - forest loss can be laid over public maps of company concessions;
  - "buildings on the banks", ranked by their effect on floods, becomes a clearance list for informal riverside housing;
  - a sand-mining barge on a map is evidence of a possible crime.

  An auditor agent that checks wording cannot police a map. In this region each of these has had real consequences.
- **Evidence.**
  - **Riverbank evictions justified by floods.** University of Melbourne, *Indonesia at Melbourne*, 28 August 2015 (https://indonesiaatmelbourne.unimelb.edu.au/kampung-pulo-ahok-bulldozes-through/), on the clearance of Kampung Pulo in Jakarta, gives the governor's reason: "the numerous 'illegal' settlements on the city's riverbanks interfere with the water catchment and prevent the absorption of overflowing water". The same piece says: "Forced evictions contradict the International Covenant on Economic, Social and Cultural Rights".
  - **Blame for forest loss after the floods the proposal cites.** Mongabay, 22 January 2026 (https://news.mongabay.com/2026/01/indonesia-revokes-forest-and-mine-permits-over-role-in-deadly-sumatra-landslides/): "The Indonesian government has revoked the permits of 28 companies over environmental violations that authorities say exacerbated the deadly floods and landslides". One company said it "has not yet received a formal written decision". Outputs of a forest watch in such a basin would become evidence in disputes that are still under way.
  - **Violence over sand mining.** Tempo English (https://en.tempo.co/read/707065/authorities-probe-police-involvement-in-salim-kancil-murder; search result, page not opened) reported that police officers were investigated over the 2015 killing of Salim Kancil, who opposed illegal sand mining on the coast at Lumajang, East Java.
- **Fix.**
  - In shared outputs, report buildings on the banks only as totals for each stretch of river. Keep the outlines of individual buildings with the agency.
  - Add a clause to each agency agreement limiting use: the outputs are not the sole basis for any eviction, permit or enforcement action, which must follow national law and consultation with the people affected.
  - Check the risks to people before each report is released. The ITU report (p. 48) calls for "conducting protection risk assessments before publication".
  - For sand mining, report only changes in the river bed and banks, and only to the river authority. Project staff do not visit active mining sites to verify them. Field teams follow a security protocol. Get legal advice on what the project must do if it detects an apparent crime.
  - Extend the rule to dam operators: findings about dam releases go only to the agency.

### 24. Catchments that cross borders are not addressed. Minor.

- **Quote.** The selection criteria in 6.1 (harm, records, size, visibility, use) say nothing about borders. Section 7: "a hazard that crosses borders".
- **Why it is a problem.** Several rivers in central Viet Nam rise in Lao PDR or flow on into Cambodia. If a pilot basin does, "forest loss upstream" and dam operations lie in another state's territory, and they would be reported to Vietnamese agencies without that state's agreement. Mekong data rules may also apply.
- **Fix.** Add a criterion: "The catchment lies within the partner country, or the upstream country agrees, through its national focal point, how its territory appears in outputs."

## F. Consent, research ethics and legal standing

### 25. Staff are research subjects with no ethics approval, consent or protection. Major.

- **Quote.** 6.9: "whether staff read each alert, how quickly, and what they would have done; staff ratings of each output; and how many errors the human gateway caught or let through". 5.1: the alert agent "logs whether each alert was read and what was done". 5.5: "Everything is logged. Every input, check, message and answer can be traced and replayed." 6.1: "an agency ready to name staff for the trial".
- **Why it is a problem.** This is research on people. Staff whose employer names them for a trial cannot freely refuse. Logs of who read what, when, and what they asked can be used against individuals after a disaster or in performance reviews. The pilot's own privacy design reached the opposite conclusion.
- **Evidence.** ~/Documents/MyWork/Demo/demo-lab/platform/assistant/api/qlog.py: "On a site read by ministry staff a question is revealing on its own ("is our province's figure wrong?" says who is worried about what), so the question is kept and the asker is not." ASEAN Guide (2024), p. 15: "Organisations should ensure that necessary consent is obtained from individuals before collecting, using, or disclosing personal data". The guide also recommends data protection impact assessments.
- **Fix.**
  - Get ethics approval in both countries before set-up.
  - Ask each person for informed consent, with the right to withdraw without consequences.
  - Analyse the data under codes instead of names, and report only totals.
  - Agree in writing with each agency that trial logs will not be used to appraise or discipline individuals.
  - Set a limit on how long logs are kept.
  - Check whether team members working in the other country need research permits.
  - Give the people on duty the same protection.

### 26. Licences and AI rules in Viet Nam are not mentioned. Major.

- **Quote.** Section 9: "Set-up, April and May 2027. Agreements with the agencies, the choice of pilot basins, and the targets". Nothing is said about licences or rules on AI.
- **Why it is a problem.** The project will produce forecasts and warnings of weather and river conditions in Viet Nam. Unless it works under the agency that holds the mandate, it may need a licence. Viet Nam's AI law requires AI systems to be classified by risk before they are used.
- **Evidence.**
  - **Forecasting licence.** Vietnam Law Magazine (https://vietnamlawmagazine.vn/law-on-hydro-meteorology-5423.html), summarising the 2015 Law on Hydro-meteorology, says the Minister "will be competent to grant, extend, invalidate and revoke hydro-meteorological forecast and warning activity licenses of organizations and individuals ... and of foreign organizations and individuals carrying out hydro-meteorological forecast and warning activities in Vietnam". I read this summary, not the law itself; the competent ministry may have changed when ministries merged in 2025.
  - **AI law.** The Law on Artificial Intelligence (No. 134/2025/QH15) was passed on 10 December 2025 and has applied since 1 March 2026. It regulates by level of risk and requires classification before use (Government news portal and law-firm summaries in search results; not opened).
- **Fix.** Get legal advice in each country at set-up. In Viet Nam, either run the forecasts as a research tool under the national forecasting centre's mandate, or obtain a licence. Classify each agent under Viet Nam's AI law. Check Indonesia's rules on who may publish weather information. Add all of these to Section 10.

## G. Independence, incidents and continuity

### 27. The project sets its own targets, tests its own agents and decides its own go-live. Major.

- **Quote.** 6.9: "Targets for every forecast and every agent are published before the trials." Section 9: "Checkpoint, March 2028. Each forecast and each agent must meet the targets set at the start."
- **Why it is a problem.** The targets, the planted errors, the auditors and the pass-or-fail decision all belong to the project. For a decision to start live use in which lives are at stake, that is not enough.
- **Evidence.** Expanded ASEAN Guide (2025), p. 28: "Using third-party organisations to assess models, in addition to internal assessment, can build user trust by ensuring impartiality and credibility through an independent robust process."
- **Fix.** Set up an independent safety and ethics board: agency representatives from both countries, a hydrologist and an AI evaluator from outside the team, and a member from a community or civil-society group. The board approves the targets, reviews incidents and makes the decision whether to go live. Register the targets in a public registry that records the date, before the trials begin. Have an outside group plant the test errors.

### 28. Incident reporting is cited as an ASEAN recommendation it is not, and has no process. Minor.

- **Quote.** 5.3: "Errors are corrected openly and reported as incidents, as ASEAN's guide on generative AI recommends [73]."
- **Why it is a problem.** The guide's section on incidents is addressed to ASEAN policymakers. It asks the region to develop a "common understanding" of incident reporting; it does not set duties for those who deploy AI. The proposal defines no classes of incident, no recipients and no time limits.
- **Evidence.** Expanded ASEAN Guide (2025), p. 19: "This section provides recommendations to regional policymakers at the ASEAN level." And p. 27: "organisations deploying AI systems would benefit from having a common understanding around what incident reporting and incident management consist of, especially for incidents affecting safety, human well-being, or service access."
- **Fix.** Suggested wording: "In line with the guide [73], errors are handled as incidents. Each is classed by severity. Those that affect safety are reported to the agency within 24 hours; all go to the funder each quarter, and to national authorities where the law requires it (for example a personal-data breach). All are published after the season."

### 29. Smaller gaps in the design. Minor.

- **Alert limits.** 5.5: "Each agency sets which alerts its staff receive, and how many". A limit can hold back the alert that matters. Limits should apply only to routine alerts, never to the highest category.
- **Scheduled delivery.** 5.1, alert agent: "at the time their agency sets". A fixed schedule must not delay an alert that is rising; alerts that escalate should go at once.
- **Replay.** 5.5: "can be traced and replayed". Language-model outputs cannot be reproduced exactly, and retired models cannot be run again. Store the prompts, the material retrieved, the model version and the output, and say "inspected" instead of "replayed".
- **After handover.** 5.3: "after handover, the agency that runs the system names its own". Nothing says who pays for monitoring, model updates and incident handling after March 2028. Add a rule: if nobody does, the agents are switched off and the system falls back to forecasts and template alerts.
- **Labelling.** Released items carry "sources and signer" (Figure 3) but are not marked as drafted by AI. Label text the AI drafted. The Expanded Guide (p. 9) asks that users be "aware that they are interacting with Gen AI".

## What a revised proposal needs: a one-page governance annex

1. A table of who is responsible for what, and the accountability wording in issue 3.
2. A gateway with levels of review that fails visibly (issues 1, 2 and 14).
3. Hard limits on the assistant and the data steward (issues 7, 8 and 9).
4. An enforced control for each "may never" rule, and an assessment of how the system could be attacked (issue 10).
5. A data-management plan covering hosting, vendors, retention and national rules (issue 19).
6. One rule on publication, and a clause limiting how outputs may be used (issues 20 and 23).
7. The rule for passing on dangers seen during trials (issue 5).
8. Ethics approvals, consent and protection for staff (issue 25).
9. A legal check in each country (issue 26).
10. An independent board for targets, incidents and the decision to go live (issue 27).

## Sources and how I checked them

- **ASEAN guides.** The ASEAN Guide (2024) and the Expanded Guide on Generative AI (2025) are on asean.org. Its firewall blocked my direct download today ("Sucuri WebSite Firewall - Access Denied"), and I did not try to get around it. I read the text of copies the project downloaded from the same addresses earlier today (their quotations are recorded in docs/karhutla-proposal/research-ai-2026-10-06/policy.md) and checked page numbers against the text. The proposal's paraphrase of the guide's warning about rubber-stamping (5.3) matches p. 26.
- **ITU report** (ITU, UNDRR, WMO and IFRC, 2026). I read the PDF from the address above, from a copy saved earlier today, and checked each page number on the printed page.
- **Viet Nam forecasting licence.** I read Vietnam Law Magazine's summary, not the law itself.
- **Pages I opened:** Mongabay, Indonesia at Melbourne, pasal.id, Google's Flood Hub API FAQ, and the two Vietnam Law Magazine pages. Wiley returned an error (403, access refused) for one study of evictions in Jakarta, so I used the Melbourne piece instead.
- **Items I saw only in search results**, and marked as such above: L'Aquila, Parasuraman and Manzey, Salim Kancil, the ASEAN contract clauses, and Viet Nam's personal-data and AI laws.
- **The figures in issue 9** are my own binomial calculations.
- **Project code and pages I read:**
  - ~/Documents/MyWork/Demo/demo-lab/platform/assistant/api/ (grounding.py, qlog.py, brain.py, main.py, spend.py);
  - ~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/pages/;
  - ~/Documents/MyWork/Demo/demo-lab/docs/karhutla-proposal/proposal.md.
