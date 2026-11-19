# Ask me: review of 20 November 2026

The owner's words: "make sure Ask Me can correctly answer all questions. i still find the UI/UX of
ask me is too crowded, i want to make it cleaner so user can be more comfortable. we can also
provide button instead of links to guide user to the correct page".

In short: the baseline was 44 passes, 10 partial and 9 failures out of 63 reader questions. Most
failures had one cause: the model was never given the page the reader was on. The fixes are in
`brain.py` (what the model reads, routing, the prompt, the advice gate, buttons), `main.py` (one
security fix) and `claude_api.py` (output ceiling). The widget is rewritten as a calmer panel
with buttons. A local check of the changed code passed 18 of the 19 questions that had not
passed; the last one needs the index-builder patch included here. Nothing is deployed yet.

## 1. Baseline

**Questions.** `platform/assistant/eval/questions-2026-11-20.json` has 63 questions:

- the four listed studies (fire 10, night lights 6, El Niño 7, electric car 7);
- the site (9);
- Learn (5);
- Indonesian (7);
- decline or redirect (8);
- two unlisted pages;
- two follow-ups with history.

58 of them carry a realistic `view`. Five views were captured in Chrome from the live finders,
globe and calculator: Riau in the fire finder, Sleman in the dark-sky finder, Indramayu in the
regency finder, the cost calculator, and Sentinel-2B on the orbits globe. The others are the
page text at that place. Each question lists the facts the answer must give and the pages it
may send the reader to. Every fact was read from the staging pages on 20 November.

**How it was run.** The questions went through the visitor path of `/assistant/api/stream`:
`brain.claude_stream` with `author=False`, the API key and `claude-sonnet-5-5`. The run used
staging's own index and corpus, copied read-only from the server. Before running, I confirmed
that the prompts built locally were byte-identical to the server's.

Six questions also went through the live widget on staging (el-3, id-1, el-1, site-6, learn-4,
no-2), and they behaved the same. The endpoint allows 10 model answers per visitor per rolling
day (`ASSISTANT_CLAUDE_PER_DAY=10`), so all 63 could not go through it from one address. The
existing personas tool skips the endpoint for the same reason.

**Score** (`results-2026-11-20-before.json`): **44 pass, 10 partial, 9 fail of 63** (70%; 78% if
a partial counts as half).

Failures and partials, grouped by cause:

| Cause | Questions | What happened |
|---|---|---|
| The page the reader is on was never read | fire-3, fire-4, fire-10, el-6, car-3, car-4, site-5, site-7, id-7 | Plain mode sent only the technical article's sections. Since 19 November the short answers, finders, limits, checks, sources and the "Cite this page" box are on the "Story and data" page. The model said "I wasn't given that text" about the page in front of the reader, or missed a fact printed there (PLN's 7,700 VA, nickel going to stainless steel, the forecast skill of −0.40). |
| The site page that answers was not brought in | site-5, site-7, site-9 | The name tables missed "cite", "use these charts", "wrong", "report it" and "what do you record". `\bcontribut\b` never matched "contribute". So `/rights/` (citation, and what the assistant keeps) and `/errata/` never reached the model. |
| A study asked about from another page was not brought in | car-5 (el-1 survived on the home page's summary) | The alias table still pointed "rice", "harvest", "air" and "jakarta" at hidden studies. The router then stopped with an empty list instead of searching the listed pages, and "El Niño" could not be matched at all because of the tilde. |
| An unsectioned article was cut short | car-3, car-8 | The electric-car article uses `<h2 id>`, not `<section id>`, so its record had no sections. Only its first 9,000–26,000 characters were sent, and its checks table was never reached. On car-8, two unrelated studies matched "checks failed" and took the rest of the budget. |
| Wrong sections of a short page | site-4 | Word overlap picked two of the four sections of `/standards/`, and the model declined to explain the page the reader was on. |
| The judgement gate | id-1, id-6, no-3 (and the wording of no-1, no-2, no-4) | Indonesian yes/no questions use "apakah … bisa/boleh", so "Apakah kebakaran hutan bisa dihentikan?" and "boleh saya pakai untuk skripsi?" were refused. The refusal came after the model had answered, so the reader watched a correct answer stream in and then be replaced. A parent asking what medicine to give a child was told to "Ask the author directly". |
| Pages missing from the index and corpus | learn-1, learn-4 | `/learn/satellites/`, `/learn/cnn/` and the lessons' `/technical/` pages are not in `ops/assistant`'s `SITE_PAGES`. |
| Internal codes in answers | el-5, fu-2 | "fingerprint 244e1420" and "variable 2345", both printed in the El Niño technical article. |

Writing rules across all 63 answers:

- 23 talked about their own material ("I wasn't given…", "in front of me").
- 51 wrote raw paths into the prose (132 paths in total).
- 29 showed two links with one label: every section link carried its page's title.
- The median answer was 215 words; the longest was 388.
- None said "film" or "fire & haze".
- The grounding monitor flagged no figure. The contested figures I checked (the 4% NOx, 32 km to Bekasi, "AUC flatters any forecast", the spatial network's six failed checks) are all in the corpus.

## 2. What I changed, and why

All of it is in `platform/assistant/api/` and `openstudy/public/assistant.js`. No page, record or
other tool was touched.

**What the model reads** (`brain.py`: `doc_sections`, `_cut`, `_pick`, `plain_prompt`):

- A study is now two documents, its Story and data page and its technical article. Each is cut
  where its own headings fall (taken from the site map) and addressed by the heading's anchor.
- The opening of the Story and data page always goes in, because it holds the short answers.
- A site page under 16,000 characters goes in whole.
- The page text budget is 30,000 characters (was 26,000).
- An unsectioned article (the electric car's) is cut at its headings instead of being truncated.

**Routing** (`brain.py`):

- Listed studies can be found by the names readers use: "El Niño", "electric car", "mobil
  listrik", "kebakaran" (`CASE_NAMES`).
- An alias that points at a hidden study no longer ends the routing (`_has_pages`); the scorer
  then searches the listed pages.
- Accents are folded (`_fold`), so "nino" and "Niño" match.
- The site-page name patterns are fixed and widened: citing and reuse, what is recorded,
  reporting a mistake, peer review, open source, lessons. `@about` no longer fires on "about
  this" or "why does this".
- On a study page, another study is brought in only when the question names it.
- `/haze/` is no longer mapped onto the fire study; it is its own study now.

**The prompt** (`PLAIN`, rewritten):

- Answer in the first sentence.
- Usually 40 to 150 words.
- Never talk about the material.
- Say "study", "Story and data" page, "technical article" and "video" (never "film"); say "the
  fire study" (never "fire and haze").
- No file names, check codes or fingerprints.
- Do not claim a video, map or tool the material does not show.
- No policy opinion, and no medical, legal or financial advice.
- No person or company named as responsible unless the material does so.
- Paths only on the LINKS line, which now carries a short label per destination.

**The advice gate** (`ADVICE`, `advice_decline`, `RECOMMENDS`). In plain mode the question-based
refusal is replaced by a narrow gate, decided before anything is spent, for three kinds of
question:

- a view on policy or blame: "the site takes no side…";
- a personal buying, selling or investing decision: "that decision is yours…";
- medicine: "see a doctor or a puskesmas…".

Each message has an English and an Indonesian version, plus a button to what the study cannot
show. These declines cost no model call and are not counted against the reader's allowance.
Every other question goes to the model, and its answer is checked for advice in the site's own
voice (`RECOMMENDS`). The ladder mode keeps its old gates unchanged.

**Buttons** (`actions_for`, `label_for`, `split_plain`):

- Each answer carries `actions`: one to three `{url, label}`.
- Every address is vetted against the site map.
- The label is the model's when it gave one, otherwise the page's own heading.
- The page the reader is already on is never offered, though a section of it can be.
- If the model gives no destination, the page that answered is offered.
- `links` carries the same list, so the old widget shows the better labels too.
- `inline_labels` names any path that still appears in the prose.

**Two small fixes:**

- `claude_api.py`: `max_tokens` 2048 → 4096. Sonnet 5.5's thinking counts against the ceiling,
  and one baseline answer used 1,712 tokens.
- `main.py`: `_client_ip` counts the daily allowance against the last `X-Forwarded-For` entry.
  The site's nginx config uses `$proxy_add_x_forwarded_for`, which appends the real address to
  whatever the client sent, and the code read the first entry. Anyone could reset their
  allowance by sending a header. I found this by reading the config; nothing was sent to test
  it.

**For the index builder** (`platform/assistant/ops-assistant-2026-11-20.patch`, not applied,
because `ops/` is outside my scope):

- add `/learn/satellites/`, `/learn/cnn/` and the four lesson technical pages to `SITE_PAGES`;
- record each page's in-page links as `jumps`, so `/fire/#find`, `/nightlights/#find`,
  `/electric-car/#sums` and `/fire/#answer` become valid button targets with the page's own
  labels;
- cut an article with no `<section id>` at its headings.

`brain.py` already reads all three when they are present. Run against the fetched pages, the
patch's functions found 14–23 jump targets per study page and 45 sections in the electric-car
article.

## 3. The panel, before and after

**Before** (looked at on staging):

- A header row with only × and Clear.
- A meter row ("9 of 10 long answers left today" and a bar) above every conversation.
- A two-sentence greeting with an emoji that stayed at the top of the log.
- Answers in 12 px with bold in the link colour, so emphasis looked clickable.
- Raw paths shown as link text ("/elnino/article/#rains").
- One or two underlined links under each answer, often with the same truncated title
  ("El Niño is back. Will Indonesia's rice harvest shrink, or just arrive →" twice).
- A "you" label before each question, and a rule between exchanges.
- A two-line disclosure in 9.5 px under the input.
- Every answer stayed open, so the panel grew into a long scroll.

**After** (checked on staging with the new file injected and the endpoint mocked, desktop and a
386 px frame):

- One header row: "Ask me", Clear (only when there is a thread), ×.
- An empty panel shows one sentence and up to three suggested questions for the kind of page.
- Questions appear as a right-aligned bubble. Answers are in 13.5 px with ink-coloured bold.
- One to three pill buttons sit under each answer, the first filled, each labelled with what it
  opens ("Find your province →", "Read the technical article →").
- Earlier exchanges fold to their question, one click to reopen.
- The allowance shows only when two answers or fewer are left. The closed notice stays pinned
  above the input.
- A single rounded input with a send button.
- One short privacy line: "Questions are kept, never who asked. Details".

Kept:

- Keyboard use: focus moves to the field on open; Enter sends; Escape closes and returns focus
  to the launcher; the folded questions are native `<details>`.
- Labels for screen readers.
- Reduced motion: the dots stop, and there is no opening animation.
- The 390 px phone layout, with the scrim and 40 px touch targets.
- On touch screens, focus goes to the panel's name instead of the field, so the keyboard does
  not cover the answer.
- The site's tokens and fonts, the launcher robot and its sleeping state.
- Streaming with its fallback, the retry, and the thread across pages.

Two further widget changes:

- The `view` now includes the reader's choice in a page's own finder ("Chosen on the page:
  Province: Riau"), which the text walk could not see.
- The current question is no longer sent twice, once in `history` and once as `q`.

The file went from 68 KB to 51 KB.

## 4. Local check of the changes (before any deploy)

`results-2026-11-20-local-check.json`, same harness and corpus:

- **18 of the 19 baseline non-passes now pass.** learn-1 is partial until the builder patch
  indexes the two missing lessons; on a simulated patched index it can link them.
- The 16 baseline passes re-run as a regression check all passed.
- Answers talking about their own material: 0 (was 23).
- Raw paths in the prose: 0 (was 51).
- Median answer: 136 words (was 215).
- Every button opened a real page.
- Remaining blemishes:
  - car-8 still wrote check codes; it ran before that rule was tightened.
  - site-5's "Cite this page" button opens "If you want the detail", just above the box, until
    the patch gives the box its anchor.
  - fire-4 miscounted the province list as 24; it was 23 on the patched index.

The routing suite (`ops/assistant test`, free) gives 22 of 30 both before and after. Its 8
failures are rows that still expect hidden studies (`/rice/`, `/jakarta/`) and need updating.

**Cost per answer** rises from about US$0.024 to about US$0.035, because each study is now two
documents. The advice declines now cost nothing. At the Rp 1,000,000 monthly ceiling that is
roughly 1,700 answers a month. `PLAIN_CONTEXT` is the lever if it should be cheaper.

## 5. What to deploy

1. **Apply the builder patch:** `git apply platform/assistant/ops-assistant-2026-11-20.patch`
   (it changes `ops/assistant` only), then delete the `.patch` file.
2. **Commit only these paths.** Other sessions have uncommitted changes in the tree
   (`brand/logo`, `cases/forest-watch`, `openstudy/tools/reap`). Add no Co-Authored-By line.
   - `ops/assistant`
   - `platform/assistant/api/brain.py`, `main.py`, `claude_api.py`
   - `openstudy/public/assistant.js`
   - `platform/assistant/eval/questions-2026-11-20.json`, `results-2026-11-20-before.json`,
     `results-2026-11-20-local-check.json`
   - `docs/assistant-review-2026-11-20.md`
3. **Send it to the server:** `git push server main:incoming`, then on the server
   `git merge --ff-only incoming`. The commit does not touch `site_index.json` or
   `articles.json`, the server's only local changes.
4. **Publish the root app:** `ops/serve-static build openstudy && ops/serve-static publish
   openstudy`. This publishes `assistant.js` and rebuilds the index and corpus with the
   patched builder. Check that the publish says the index now has 29 pages (was 23).
5. **Restart the backend:** `sudo systemctl restart demo-assistant`. This picks up `brain.py`,
   `main.py` and `claude_api.py`, and resets everyone's in-memory daily count.
6. **Check:**
   - `/assistant/api/health` on staging shows 29 pages.
   - `curl -I` on `/assistant.js` shows the new size, about 51 KB.
   - Open `/fire/` and the panel shows "Ask me" and three suggested questions.

Either order of steps 4 and 5 is safe: the new widget reads `actions` or `links`, and the old
widget reads `links`.

## 6. Re-test plan

**Budget.** So far: 103 model calls (97 local, 6 through the live widget), about US$2.73. That
leaves about 47 calls under the 150 cap.

1. **Re-run 45 questions on the deployed corpus.** Copy the server's rebuilt `site_index.json`
   and `articles.json` (read-only), then run through the same harness (`brain.claude_stream`,
   visitor path):
   - the 19 baseline non-passes;
   - 22 passes across every category;
   - the four advice declines, which cost nothing.

   That is about 41 calls, roughly US$1.45. If the owner allows about 20 more calls, run all 63.
2. **Check the live path.** Ask 4 to 6 questions through the widget on staging. The restart
   resets the per-visitor count. Use a study page with a finder (`/fire/#find`, Riau), an
   Indonesian question, a Learn page (`/learn/cnn/`) and one decline. Confirm buttons, labels,
   folding and the closed or low states.
3. **Pass marks:**
   - no fail, and at most 3 partial;
   - no answer about its own material;
   - no raw paths in the prose;
   - buttons on at least 90% of explanatory answers, all valid;
   - median at or below 160 words;
   - learn-1 links all six lessons, and learn-4 answers from the CNN lesson itself.
4. **Watch the service log** for `an answer gave advice in the site's voice` and `reached the
   output limit`.

## 7. Found, not fixed (needs a page, records or a decision)

**On the pages:**

- The electric-car technical article carries amendment history with UTC times ("Amendment 1.
  The Leaf gate named the wrong record. 4 November 2026, 09:53 UTC"). That is the kind of
  internal note the site's rules keep off pages.
- That same text gives E-7b as "1.3% above the Brio", while the checks table says 1.6%.
- The El Niño technical article prints "fingerprint 244e1420" and BPS "variable 2345". The
  assistant now avoids codes, but the page still shows them.
- The fire page sends readers to `/haze` for the smoke tracing, and `/haze` is unlisted.

**In the index and corpus:**

- The companion power-plant study (`/electric-car/power-plants/`) is not indexed.

**Ready already, no change needed:**

- No study page embeds a video yet. The assistant now says so plainly, and it will see videos
  once `shared/videos.json` is filled and the pages are republished.

**Decisions for later:**

- Sonnet 5.5 thinks before answering at its default effort, about 600 thinking tokens per
  answer. Setting `output_config.effort` lower could cut cost and latency, but it needs a
  measured comparison first.
- A safety refusal from the API (`stop_reason: "refusal"`, empty text) is treated as an outage
  and closes the assistant for everyone for three minutes (`answerer_down`). It should become a
  one-question decline instead.
- The per-visitor cap of 10 a day means a full re-test cannot go through the endpoint from one
  address. Raising it briefly during a re-test is the owner's call.

## 8. After deploy (round 2)

The main session deployed commit 2974b01a: the builder patch, the root publish (the index went from 23 to 29 pages) and the restart.

### The re-test

The re-test used the same harness, run on staging's rebuilt index and corpus (copied read-only). The prompts were byte-identical to the server's. Results are in `platform/assistant/eval/results-2026-11-20-after.json`.

- **Questions:** 43 in all. That is the 19 that had not passed, 21 that had, and three added after the deploy:
  - "Do you think the night-lights data is reliable?"
  - "Do you think the fires will be worse next year?"
  - "Apakah menurut kamu datanya bisa dipercaya?"
- **Deployed code: 40 pass, 3 fail.**
  - All 19 of the baseline's non-passes now pass.
  - The three failures are the new questions. The policy pattern declined each one before any model call with "this site takes no side on what should be done". That message is wrong for a question about data.
- **With the round-2 code (below): 43 of 43.** The three new questions were run again. They now answer from the checks and the limits, and give no verdict on whether to rely on the result.
- **Writing:**
  - no answer talks about its own material;
  - no raw paths, check codes, or "film";
  - one answer still says "plain-language page";
  - median 139 words, longest 262;
  - buttons on all 39 explanatory answers, every one opening a real page.

### The live widget

I asked five questions through the deployed widget on staging:

| Page | Width | Question | Result |
|---|---|---|---|
| `/fire/#find`, Riau chosen | desktop | How does this province's 2026 season compare with 2015? | Now names Riau, because the widget sends the finder's choice. Buttons: "Your province", "What this does not show". |
| `/electric-car/` | desktop | Can my house charge an electric car? | Right figures. One button, "Read the house section". |
| `/about/` | desktop | Can I use the charts in my thesis, and how do I cite them? | CC BY 4.0 and the citation pattern. Buttons: "How to cite a page", "Rights and licences". |
| `/elnino/` | 386 px frame | Kapan musim hujan mulai di Jawa tahun ini? | Answered in Indonesian, with three Indonesian buttons, each 40 px tall. |
| `/learn/cnn/` | 386 px frame | How was this network trained? | Answered from the lesson, now that it is indexed: MNIST, 5,994 weights, 98.9%. Buttons go into the technical page's training section. |

How the panel looks on the live site:

- one quiet header;
- the question in a tinted bubble on the right;
- readable answers, with bullets where they help;
- the first button filled and the rest outlined, all in the page's own accent (pink on fire, violet on the electric car, blue on El Niño, teal on site pages);
- a single field, and the one-line privacy note.

At 386 px the panel spans the width with 8 px margins and the page dimmed behind it.

### Round-2 code changes (not deployed yet)

1. **The policy pattern is narrowed** (`brain.py`, `ADVICE["policy"]`).
   - Asking for a view ("do you think", "would you agree", "what is your view", "menurut kamu", "pendapat anda") counts as a policy question only when a policy or blame word follows it: should, ban, blame, government, policy, law, tax, subsidy, party and their Indonesian equivalents.
   - "Who is responsible" is left to the model. The page's own answer is that satellites cannot say who lit a fire.
   - "Would you recommend buying…" is now a buying question, not a policy one.
   - I tested it free on 40 questions, and all 40 behaved as intended. 15 policy, 6 buying and 2 medical questions are declined; 17 factual ones reach the model.
2. **A safety refusal no longer closes the assistant** (`claude_api.py`, plus `refusal_doc` in `brain.py`).
   - `stop_reason: "refusal"` now comes back as a refusal, not as empty text. Any partial text is dropped, and the tokens are still priced.
   - Both the streaming path and `/ask` turn it into a one-question decline in English or Indonesian, with a button to every study.
   - It is booked and counted like any answer, and the route is never marked down.
   - I simulated it in-process, with no model call. On the deployed code, the same refusal closed the assistant for another reader for 179 seconds. On the round-2 code it stays open.
3. **Button labels keep a closing bracket**, so "Bisakah dihentikan? (artikel teknis)" no longer loses its ")".

### What to deploy for round 2

1. Commit only these paths:
   - `platform/assistant/api/brain.py`
   - `platform/assistant/api/claude_api.py`
   - `platform/assistant/eval/questions-2026-11-20.json` (three questions added)
   - `platform/assistant/eval/results-2026-11-20-after.json`
   - this report
2. Run `git push server main:incoming`, then `git merge --ff-only incoming` on the server.
3. Run `sudo systemctl restart demo-assistant`.

No publish is needed: the widget and the index builder did not change. To check it, ask "Do you think the night-lights data is reliable?" on `/nightlights/`. It should answer from the checks, not decline.

### Still not perfect

- **Bracketed exact figures.** Some answers carry the precise number beside its rounding ("about 5.2 kWh (5.18)"). This comes from `where_line`'s rule to keep a plain rounding traceable to the page's figure. The rule is deliberate, but the result is busy. Whether to keep it is the owner's call.
- **"Our" and "kami".** A few answers speak in the site's own voice ("perkiraan kami", "Lihat cara kami memeriksa") because the pages say "our".
- **The panel's own words stay English** on English pages ("Ask me", "Ask a question"), even when the reader writes in Indonesian.
- **The "Cite this page" button lands just above the box.** It opens "If you want the detail", because the box has no anchor of its own.
- **One indirect opening.** el-1 starts with "the study cannot tell" before giving the page's answer, "partly later, partly less". That is correct, but less direct.

### Money

| Round | Model calls | Cost |
|---|---|---|
| 2: harness | 39 | US$1.22 |
| 2: live widget | 5 | Rp 2,477 (about US$0.15), in the server's ledger |
| 2: advice declines | 7 | nothing |
| **Both rounds** | **147** | **about US$4.10** |

The server's ledger shows Rp 6,070 of Rp 1,000,000 used this month.
