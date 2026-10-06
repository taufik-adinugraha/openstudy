"""Write the explainer page for the AI ecosystem (published as an Artifact) from the shared diagram."""
import html, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ecosystem_svg import ecosystem_svg, release_svg

HERE = os.path.dirname(os.path.abspath(__file__))

CARDS = [  # key, kind label, kind class, name, does, never, tested
    ("steward", "AI agent", "agent", "1 · Data steward",
     "Checks every dataset as it arrives: late or missing files, gaps, values stuck at a fault, air stations "
     "in the wrong place, gas flares and volcanoes counted as fires. It clears the data, or holds it back and "
     "flags the person on duty.",
     "Changes data without leaving a record.",
     "Faults planted in past data. Proposed target: it catches at least 9 in 10."),
    ("models", "Machine learning", "model", "2 · Forecast models",
     "Give the chance of fire in each area about 28 km across, one to three days ahead; how dry each peat area "
     "is; and which cities smoke is likely to reach. On past seasons, about 1 in 5 of the areas the fire model "
     "rated riskiest each day had fire the next day, against 1 in 25 for a random pick.",
     "Change without being tested again on the same held-out years.",
     "Years and areas they did not learn from, against simple baselines such as last week's fires."),
    ("analyst", "AI agent", "agent", "3 · Analyst",
     "Drafts each province's daily briefing: where the chance of fire rose, which warning signs drove it, how "
     "sure the forecast is, and how it compares with the official danger rating. It pulls every number from "
     "the shared record.",
     "Writes a number it did not pull from the record.",
     "An automatic check of every figure against the record, and staff ratings of usefulness."),
    ("auditors", "Four AI agents", "agent", "4 · Auditor panel",
     "Challenges every briefing, alert, report and published score before release, each member from its own angle: a "
     "statistician (numbers and baselines), a fire scientist (does it make sense on the ground), a data auditor "
     "(sources and gaps) and a wording checker (overclaiming and blame). It also scores every forecast against "
     "the fires seen the next day and reports the skill each week.",
     "Lets anything with an open flag go out.",
     "Errors planted in past briefings. Proposed target: the panel catches more than its best single member, "
     "and at least 9 in 10 overall."),
    ("alert", "AI agent", "agent", "5 · Alert agent",
     "Sends each staff member the warnings for their own area and duty, at the time their agency sets, by the "
     "channel they use, with the reason and the track record. It logs whether each alert was read and what was "
     "done.",
     "Issues a public warning, or messages anyone who has not signed up.",
     "Delivery time, alerts per person per day, and staff ratings in the trial seasons."),
    ("qa", "AI agent", "agent", "6 · Q&A assistant",
     "Answers questions such as \"Why is this area on the list?\" or \"How often were warnings like this right?\" "
     "in English, only from the shared record, and cites it. It says so when the record has no answer. "
     "English is the only language it supports for now.",
     "Answers from anything outside the record.",
     "Question sets written with agency staff. Proposed target: 9 in 10 answered correctly, with sources."),
    ("reporter", "AI agent", "agent", "7 · Report writer",
     "Each week, month and season, writes reports for agency managers and ASEAN bodies: where the risk of fire "
     "rose and fell, how the warnings scored against the fires that followed in each country, how the alerts were "
     "used, and what the agents caught. Every figure comes from the shared record, and the scores are published.",
     "Releases a report without the auditor panel's check and a person's sign-off.",
     "Errors planted in past reports, and managers' ratings. Proposed target: every figure matches the record, "
     "and reports arrive on the agreed day."),
    ("duty", "Human gateway", "people", "Person on duty",
     "Reviews the auditor panel's findings and every flag, then signs off, changes or stops each release: the "
     "day's briefings and alerts, and every report. Signs with their own name and is accountable for what goes out.",
     "Is replaced by an agent, or signs without reading the flags.",
     "How long flags wait, how many prove real, and how many errors get past."),
    ("staff", "Human", "people", "Agency staff",
     "Fire, disaster, weather and peat agency staff who decide and act: where crews wait, which peat to "
     "patrol, which schools and clinics to prepare. Only the agencies with that duty warn the public.",
     "Hand a decision to an agent.",
     "How quickly alerts are read, and what staff did with them."),
    ("managers", "Human", "people", "Managers and ASEAN bodies",
     "Agency managers and regional bodies, such as ASEAN's weather centre and its haze coordination centre, read "
     "the reports, plan crews and budgets, and decide what to change.",
     "Hand a decision to an agent.",
     "Whether reports arrive on time, and whether they are used."),
]

DAY = [
    ("Overnight", "The latest satellite passes, weather records and air-station readings arrive."),
    ("04:30", "The data steward checks each input. Anything doubtful is held back and flagged."),
    ("05:00", "The forecast models run for every area, one to three days ahead."),
    ("05:30", "The analyst drafts each province's briefing."),
    ("06:00", "The auditor panel challenges every briefing and alert, and flags its doubts."),
    ("06:30", "The person on duty, the human gateway, reviews the findings and signs off the day's release, "
              "changes it, or stops it."),
    ("07:00", "The alert agent sends each person the warnings for their area, at the time their agency set."),
    ("All day", "The Q&A assistant answers staff questions from the shared record."),
    ("Next day", "Satellites show where fire burned. Every forecast is scored, and the panel reports skill each "
                 "week. The models are retrained each year and tested again before use."),
    ("Each week", "The report writer drafts the weekly report from the record. The auditor panel checks it and the "
                  "person on duty signs it off. Monthly and season reports follow the same path."),
]

RULES = [
    "No agent issues a public warning. Only the agencies with that duty do.",
    "No message names a company, a person or a province as the cause of a fire, and smoke messages never name a source.",
    "Each agency sets which alerts its staff receive, and how many, so that warnings keep their force.",
    "Every input, check, message and answer is logged and can be replayed.",
    "The language model behind any agent can be replaced, and each replacement is tested again on the same planted errors and questions before use.",
]

SAFEGUARDS = [
    ("The AI does not make the forecast.", "The tested machine-learning model does. Language models only explain, check and deliver it, because they are unreliable with numbers."),
    ("Agents write only from the record.", "Every number comes from a database query, and briefings, alerts and reports follow fixed formats whose figures are filled in by the queries."),
    ("Software checks every figure.", "A program, not an AI, checks that every number, date and place matches the record, and removes any sentence without a source."),
    ("The auditor panel challenges the draft.", "Four agents with different roles look for errors, overclaiming and blame. Their doubts become flags."),
    ("The human gateway signs it off.", "A person reads the flags, then signs the release, changes it or stops it."),
    ("The assistant says when it does not know.", "It answers only from the record, cites its sources, and is tested on questions the record cannot answer."),
    ("Errors are measured, not assumed away.", "How often each agent states something its sources do not support is measured before use, after every change of model and each week in live use, and published."),
]


def card(key, kind_label, kind, name, does, never, tested):
    return (f'<article class="card card-{kind}" id="card-{key}" data-key="{key}" tabindex="-1">'
            f'<header><h3>{html.escape(name)}</h3><span class="chip chip-{kind}">{html.escape(kind_label)}</span></header>'
            f'<p>{html.escape(does)}</p>'
            f'<dl><dt>Never</dt><dd>{html.escape(never)}</dd><dt>Tested by</dt><dd>{html.escape(tested)}</dd></dl>'
            f'</article>')


CSS = r"""
/* Layout: one reading column; the diagram is the centrepiece, the cards repeat it part by part. */
:root{
  --ground:#0A0E0D; --panel:#121918; --ink:#E8EFEC; --muted:#9BAAA5; --faint:#73847F;
  --accent:#4FD8C0; --locus:#FFC857; --rule:#1E2926; --grid:#2C3A36; --fig-edge:#73847F;
  --serif:"Newsreader",Georgia,"Times New Roman",serif; --sans:"IBM Plex Sans","Helvetica Neue",Arial,sans-serif;
  color-scheme:dark;
}
@media (prefers-color-scheme: light){:root:not([data-theme="dark"]){
  --ground:#F4F7F6; --panel:#FFFFFF; --ink:#13201C; --muted:#4B5B56; --faint:#6A7B75;
  --accent:#0A7E6C; --locus:#946200; --rule:#DCE4E1; --grid:#BFCBC7; --fig-edge:#6A7B75; color-scheme:light;}}
:root[data-theme="light"]{
  --ground:#F4F7F6; --panel:#FFFFFF; --ink:#13201C; --muted:#4B5B56; --faint:#6A7B75;
  --accent:#0A7E6C; --locus:#946200; --rule:#DCE4E1; --grid:#BFCBC7; --fig-edge:#6A7B75; color-scheme:light;}
*{box-sizing:border-box}
body{background:var(--ground);color:var(--ink);font-family:var(--serif);font-size:17px;line-height:1.6;
  -webkit-font-smoothing:antialiased}
.wrap{max-width:62rem;margin:0 auto;padding-inline:clamp(16px,4vw,32px);padding-block:2rem 4rem}
.eyebrow{font-family:var(--sans);font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:0 0 .8rem}
h1{font-family:var(--sans);font-weight:600;font-size:clamp(1.6rem,3.6vw,2.3rem);line-height:1.2;margin:0 0 .9rem;
  text-wrap:balance;max-width:40ch}
.lead{max-width:62ch;color:var(--ink);margin:0 0 1.6rem}
h2{font-family:var(--sans);font-weight:600;font-size:1.25rem;margin:3rem 0 .4rem;text-wrap:balance}
.sub{font-family:var(--sans);font-size:.92rem;color:var(--muted);margin:0 0 1.2rem;max-width:62ch}
a{color:var(--accent)}
a:focus-visible,.card:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
figure{margin:0;padding:1rem;background:var(--panel);border:1px solid var(--rule);border-radius:10px}
.diagram-scroll{overflow-x:auto}
.diagram-scroll svg{display:block;width:100%;height:auto;min-width:640px}
figcaption{font-family:var(--sans);font-size:.85rem;color:var(--muted);margin-top:.6rem}
.node{cursor:pointer;outline:none}
.node .node-box{transition:stroke-width .15s}
.node:hover .node-box,.node:focus-visible .node-box,.node.is-active .node-box{stroke-width:3.5}
@media (prefers-reduced-motion:reduce){.node .node-box{transition:none}}
.cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
@media (max-width:720px){.cards{grid-template-columns:1fr}}
.card{min-width:0;background:var(--panel);border:1px solid var(--rule);border-radius:10px;padding:1rem 1.1rem 1.1rem;
  font-size:.98rem;transition:border-color .15s}
.card header{display:flex;justify-content:space-between;align-items:baseline;gap:.75rem;flex-wrap:wrap}
.card h3{font-family:var(--sans);font-weight:600;font-size:1.02rem;margin:0}
.card p{margin:.55rem 0 .7rem}
.card.is-active{border-color:var(--accent)}
.card-people.is-active{border-color:var(--locus)}
.chip{font-family:var(--sans);font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;padding:.12rem .5rem;
  border-radius:999px;border:1px solid currentColor;white-space:nowrap}
.chip-agent{color:var(--accent)} .chip-model{color:var(--muted)} .chip-people{color:var(--locus)}
dl{display:grid;grid-template-columns:max-content 1fr;gap:.25rem .8rem;margin:0;font-family:var(--sans);font-size:.85rem}
dt{color:var(--faint);text-transform:uppercase;letter-spacing:.06em;font-size:.72rem;padding-top:.15rem}
dd{margin:0;color:var(--muted)}
ol.day{list-style:none;margin:0;padding:0;border-left:2px solid var(--rule)}
ol.day li{display:grid;grid-template-columns:6.5rem 1fr;gap:1rem;padding:.55rem 0 .55rem 1rem;position:relative}
ol.day li::before{content:"";position:absolute;left:-6px;top:1.05rem;width:10px;height:10px;border-radius:50%;
  background:var(--ground);border:2px solid var(--accent)}
ol.day time{font-family:var(--sans);font-size:.85rem;font-weight:600;color:var(--muted);font-variant-numeric:tabular-nums;padding-top:.15rem}
ol.day span{max-width:58ch}
@media (max-width:520px){ol.day li{grid-template-columns:1fr;gap:.1rem}}
ul.rules{margin:0;padding-left:1.2rem;max-width:64ch}
ul.rules li{margin:.4rem 0}
ul.rules li::marker{color:var(--accent)}
.pilot{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
@media (max-width:720px){.pilot{grid-template-columns:1fr}}
.pilot div{min-width:0;border-top:2px solid var(--accent);padding-top:.7rem}
.pilot h3{font-family:var(--sans);font-weight:600;font-size:1rem;margin:0 0 .35rem}
.pilot p{margin:0}
.gateway{margin-top:3rem;background:var(--panel);border:1px solid var(--locus);border-radius:12px;padding:1.2rem 1.3rem 1.3rem}
.gateway h2{margin-top:.2rem}
.gateway p{max-width:64ch}
.tag{display:inline-block;font-family:var(--sans);font-size:.72rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;
  color:var(--locus);border:1px solid var(--locus);border-radius:999px;padding:.12rem .55rem;margin:0}
.acct{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem;margin:1rem 0}
@media (max-width:720px){.acct{grid-template-columns:1fr}}
.acct div{min-width:0;border-top:2px solid var(--locus);padding-top:.6rem}
.acct h3{font-family:var(--sans);font-weight:600;font-size:.98rem;margin:0 0 .3rem}
.acct p{margin:0;font-size:.96rem}
.fine{font-family:var(--sans);font-size:.85rem;color:var(--muted);margin:0}
ol.safeguards{margin:1.2rem 0 0;padding-left:1.4rem;max-width:66ch}
ol.safeguards li{margin:.45rem 0}
ol.safeguards li::marker{color:var(--accent);font-family:var(--sans);font-weight:600}
.note{font-family:var(--sans);font-size:.82rem;color:var(--muted);margin-top:3rem;padding-top:1rem;border-top:1px solid var(--rule);max-width:70ch}
"""

SCRIPT = r"""
(() => {
  const set = (key, on) => document.querySelectorAll('[data-key="' + key + '"]').forEach(el => el.classList.toggle('is-active', on));
  const calm = () => window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('.node[data-key]').forEach(n => {
    const k = n.dataset.key;
    const go = () => {
      const c = document.getElementById('card-' + k);
      if (!c) return;
      c.scrollIntoView({behavior: calm() ? 'auto' : 'smooth', block: 'center'});
      try { c.focus({preventScroll: true}); } catch (e) {}
    };
    n.addEventListener('mouseenter', () => set(k, true));
    n.addEventListener('mouseleave', () => set(k, false));
    n.addEventListener('focus', () => set(k, true));
    n.addEventListener('blur', () => set(k, false));
    n.addEventListener('click', go);
    n.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
  });
  document.querySelectorAll('.card[data-key]').forEach(c => {
    const k = c.dataset.key;
    c.addEventListener('mouseenter', () => set(k, true));
    c.addEventListener('mouseleave', () => set(k, false));
  });
})();
"""

page = f"""<title>Fire and Haze AI Ecosystem</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>{CSS}</style>
<main class="wrap">
<header>
<p class="eyebrow">ASEAN Fire and Haze Early Warning · proposed design, first phase April 2027 to March 2028</p>
<h1>Machine learning forecasts. AI agents check, explain and deliver. People decide.</h1>
<p class="lead">The proposal puts a team of AI agents around the tested fire forecast. The forecast models make every prediction. The agents check the data that goes in, challenge what comes out, bring each warning to the person who can act on it, and answer questions about it. A person signs off every release at the human gateway and is accountable for it. People in the agencies with that duty make every decision, and no agent issues a public warning.</p>
</header>

<figure>
<div class="diagram-scroll">{ecosystem_svg(interactive=True)}</div>
<figcaption>The numbers give the daily order. Every part reads and writes one shared record, so each forecast, check, message and answer can be traced. Hover over or tab to a part to find its role below.</figcaption>
</figure>

<section aria-labelledby="roles">
<h2 id="roles">Who does what</h2>
<p class="sub">Seven AI parts and three human roles. Each agent has one job, a line it never crosses, and a test it must pass before agencies rely on it.</p>
<div class="cards">{''.join(card(*c) for c in CARDS)}</div>
</section>

<section aria-labelledby="gateway" class="gateway">
<p class="tag">Human gateway</p>
<h2 id="gateway">A person signs off every release, and is accountable for it</h2>
<p>Nothing the system releases reaches anyone until a person has signed it off. Each morning the person on duty reads the auditor panel's findings and every flag, then approves the day's briefings and alerts, changes them, or stops them. Weekly, monthly and season reports pass the same gate. The officials who act on a release stay accountable for their decisions, as they are today. An AI agent is never accountable.</p>
<div class="acct">
<div><h3>Who is responsible</h3><p>Every release carries the name of the person who signed it, and the log shows what each agent did to produce it.</p></div>
<div><h3>Who can overrule</h3><p>The person on duty can stop or change any agent's output, any agency can set aside any warning, and either can switch an agent off.</p></div>
<div><h3>What happens when it goes wrong</h3><p>Anyone affected can ask why a warning was or was not given, and the log answers. Errors are corrected openly and reported as incidents.</p></div>
</div>
<p class="fine">These three parts follow the UN's 2026 report on AI in early warning, and the human in the loop follows ASEAN's guide on AI governance and ethics. The one exception is the assistant: its answers go straight to the staff member who asked, marked as AI answers with their sources, and the auditors check every one afterwards.</p>
</section>

<section aria-labelledby="honest">
<h2 id="honest">Keeping the AI from making things up</h2>
<p class="sub">Language models can state plausible falsehoods, and answering from a system's own records reduces such errors but does not remove them. So no single safeguard is trusted on its own.</p>
<figure>
<div class="diagram-scroll">{release_svg(title=False)}</div>
<figcaption>Every release passes four safeguards; the last is a person who is accountable.</figcaption>
</figure>
<ol class="safeguards">{''.join(f'<li><strong>{html.escape(a)}</strong> {html.escape(b)}</li>' for a, b in SAFEGUARDS)}</ol>
</section>

<section aria-labelledby="day">
<h2 id="day">How a day runs</h2>
<p class="sub">An example day in the Southern ASEAN fire season. The times are illustrative; each agency sets its own.</p>
<ol class="day">{''.join(f'<li><time>{html.escape(t)}</time><span>{html.escape(s)}</span></li>' for t, s in DAY)}</ol>
</section>

<section aria-labelledby="rules">
<h2 id="rules">Other rules</h2>
<ul class="rules">{''.join(f'<li>{html.escape(r)}</li>' for r in RULES)}</ul>
</section>

<section aria-labelledby="pilot">
<h2 id="pilot">Already tried</h2>
<div class="pilot">
<div><h3>Review agents found real problems</h3><p>In a pilot, seven review agents with different roles checked the first version's reported results against its records and code. Between them they found more than ten problems that earlier checks had missed, each then confirmed by hand. Several were found by only one agent, and one suspicion turned out to be wrong. That is why the panel has several members, and why a person confirms what it finds.</p></div>
<div><h3>An assistant already answers from published records</h3><p>The site that publishes the first version runs an AI assistant on its pages, including the <a href="https://openstudy.id/haze/">fire case</a>. It answers visitors' questions from 57 published pages and records any figure in an answer that does not appear in its sources.</p></div>
</div>
</section>

<p class="note">A proposed design from the <a href="https://openstudy.id/fire-haze-proposal/">ASEAN Fire and Haze Early Warning</a> proposal to the ASTIF Call 2026. The forecast figures come from the first version's tests on the 2016 to 2018 fire seasons in Sumatra, Java, Borneo and Peninsular Malaysia, one day ahead. Targets marked as proposed are to be agreed with partner agencies before testing.</p>
</main>
<script>{SCRIPT}</script>
"""
open(os.path.join(HERE, "ai-ecosystem.html"), "w", encoding="utf-8").write(page)
# a wrapped copy for the local screenshot only (the Artifact tool adds its own skeleton when publishing)
open(os.path.join(HERE, "preview.html"), "w", encoding="utf-8").write(
    '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
    + page.replace("</style>", "</style>", 1) + "</html>")
print("written", len(page), "bytes")
