# Trade video: the builder's brief, stage B1, the shared pieces and chapters 1 to 4 (2 December 2026)

## Where the video stands

The owner said "start trade pictures now" on 2 December 2026.

- **Stage A is done.** Its builder's record is `video/cases/trade/BUILD-NOTES.md`. Read it whole first: it holds the
  files, the settings, the figures, the takes and the length.
- **The voice is recorded and checked.** CUT 7, 8 and 9 are applied: 70 lines in the timeline, 14:55 of voice, 15:03
  with the 8 s opening. The owner allowed the video past the 15:00 cap ("Allow past the cap"), with whatever pauses
  the pictures add. Never squeeze a pause to save time.
- **Not yet written:** `scenes.js`, `cues.py` and `film.css` are still the kit's template placeholders.

Fable directs and Opus builds (the owner's division of labour). You are the builder, on the owner's laptop.

## What to follow

- **`remake/DIRECTION.md`:**
  - section 1: the story and the object (the quay, the signal mast, the network);
  - section 3: the picture for every line, starting with "The grammar";
  - the two notes at its end: "The director's revision" and "The main session's review" (gain.4's label, today.4).
- **`remake/APPROVED-2026-12-01.md`:** the words. They never change. If a picture seems to need a different word,
  report it and leave the line alone.
- **The builds to copy from:**
  - transport, the newest and the closest: `video/cases/transport/` (`BUILD-NOTES.md`, `scenes.js.head` with the
    `scenes.body*.js` files, `film.css`, `cues.py`, `visuals.py`);
  - the GDP pilot, whose style the owner approved: `video/cases/gdp/remake/BUILD-NOTES.md`.
- **The rules:** `video/cases/FILM-PROCESS.md`, `video/cases/SCRIPT-GUIDE.md` and `video/cases/rules_check.py`.
- **The kit's notes** in `~/.claude/plugins/cache/taufik-tools/explainer-video-kit/0.1.11/skills/explainer-video/references/`,
  especially `scenes-api.md`, `3d.md`, `visuals.md`, `qa-and-render.md` and `gotchas.md`.
- **What the main session looks for at the style check:** transport's B1 fixes,
  `video/cases/transport/direction/BUILD-BRIEF-B2.md` section 1.
  - Things read as what they are: lamps as lamps, vehicles big enough to recognise.
  - No colour appears before its answer.
  - A "Yes" line acts out the yes.
  - Modest, real detail.
  - Highlights are translucent, never an opaque wash.

## Tools

- **The kit:** run vk through `video/tools/vkx.sh <command> <args>`; it unsets every `CONDA_*` variable.
- **Browser jobs, one at a time:** every job that starts Chrome goes through `video/tools/one-browser.sh`. That
  means `vk stills` and any headless Chrome. The script waits for its lock and for 20% free memory.
- **After every browser job,** `pgrep -fl -- --headless` must show none of yours. A headless Chrome with
  `--remote-debugging-port=9333` (pid 59529) belongs to another session: leave it alone.
- **Never run `vk clean`:** it stops every kit browser, other sessions' too. Delete your own stills by path.
- **Never prune or clean uv's cache.**
- **The laptop is shared, and slow today.** It has 8 GB of memory, and the owner is working on it. Run one heavy
  process at a time and leave no `vk serve` running. Make only the stills this stage asks for.

## Stage B1: the shared pieces and chapters 1 to 4, then STOP

Build in the approved GDP pilot style, story first and animation led.

### The shared pieces

- **The quay at dusk.**
  - A dark studio floor with still water along one edge.
  - The leaving berth on the left and the arriving berth on the right.
  - Two ships: the one that leaves has warm white lights, the one that arrives has blue lights.
  - Each deck holds ten rows of ten containers. One container is 1% of a year's exports or imports.
  - Cranes and trucks that work with nobody at the controls.
  - The yard: the ore heap and its loader, the smelter with its furnace and stack, the tank farm and the warehouse.
- **The signal mast with its five lamps,** between the berths. The lamps must read as lamps from the first frame:
  - a glass lens in a housing with a soft rim;
  - a faint warm-grey glow while unlit;
  - teal for yes, lit only at its answer.

  The frosted "ore count uncertain" ring comes later, but build it now.
- **The search box,** for hook.1 to hook.4.
- **The real Earth** in true colour (Blue Marble), for the sea lanes in today.5. The camera rises from the quay to
  the Earth and dives back, with no cut to a slide.

### Chapter 4, the network

Follow DIRECTION.md section 3, chapter 4, line by line. The owner asked for this chapter by name: "show graph
visualization in engaging manner". Make it the most striking chapter of the video, and easy to read.

- **The layout.** The sixty economies come from the seeded 3D layout the page also draws:
  `cases/trade-complexity/data/revamp/derived/network/viz.json`. `make_figures.py` reads what the pictures need from
  it and from the TR-N records; nothing is typed.
- **How it moves.** Points of light in dark space and threads of light. The camera orbits slowly, with depth and
  glow, and light flows along the threads.
- **Labels.** Name the economies the lines name, and few others. A label says that the layout is not a map.
- **Sizes and colours.**
  - A point's size is its PageRank in the counter's year.
  - Its colour is its trading group: violet, rose, pale sky or sand.
  - Indonesia is warm white, with its rank plate beside its point.
  - No teal and no amber in this chapter: its results have no pass mark.
- **On screen:**
  - the year counter running from 1995 to 2024;
  - the credit "CEPII, BACI · 1995–2024" through the whole chapter;
  - "not a bloc, an agreement or a policy · found by the Louvain method" when the groups take their colours;
  - a hundred pulses of nickel leaving Indonesia, 72 of them reaching China;
  - China's lithium-ion cells leaving as hollow rings.
- **`rules_check.py`:** tell it the way the kit allows that the chapter is not a map (stage A's note).

### Throughout

- **Numbers:** every number and label comes from `figures.json`, through `make_figures.py` and the records. In
  today.3, the 44 containers split 16, 15 and 13 (stage A's note).
- **The owner's picture rules:**
  - lit 3D bars in the one shared style, never flat 2D charts;
  - no slides, no bullet lists and no text in boxes;
  - no drawn people;
  - 3D from changing angles; the pictures act out every line;
  - the brand mark top right on every frame;
  - uncommon terms shown as well as said: hilirisasi, HS chapter, PageRank, trading group, BPS;
  - every "In short" gets a resting picture, with about 1 second of rest before the picture changes;
  - never red or green;
  - percent, not fractions;
  - "video", never "film".

### Gotchas reported by other sessions

Check each before relying on it.

- **A HyperFrames render can drop a 3D scene** that stills and the audit show fine. It happens with two zero-length
  `tl.set()` calls on the same property at the same moment, for example show:0 then show:1 at 0:00. Put the state at
  0:00 in the object's initial values, and never stack two sets on one property at one moment.
- **The kit's spoken-to-shown subtitle swap ignores word boundaries.** Stage A wrapped it, as transport did for NO2.
  Keep it that way, and read the subtitles of the lines that use "B P S", "H S", "M H P" and "page rank".

### Checks for B1

- `vk build trade`, with no page errors.
- `python3 video/cases/rules_check.py trade`, with 0 errors.
- **Stills** of the middle and the end of every line in chapters 1 to 4, through `one-browser.sh`.
- **Contact sheets** as `video/cases/trade/qa/sheets/b1-*.jpg`, four or nine frames to a sheet in story order. Look
  at every one yourself. Then delete `qa/stills`.
- `pgrep -fl -- --headless`: none of yours left.

Then **STOP** and report for the main session's style check. Do not go on to chapters 5 to 11. Do not run
`vk score`, `vk sound`, `vk audit`, `vk scan` or `vk render`.

## Limits

- Work only in `video/cases/trade/` and `video/tools/`. Leave other videos alone.
- No commits; the main session commits.
- No render of any kind.
- No ElevenLabs in this stage, no voice and no music. The takes are final; ore.6 waits for stage B3.
- Never print a key. Never open antaranews.com.
- **Disk:** the laptop has about 8 GB free. Keep qa compact, and stop and report if free space falls below 5 GB.
- Keep `video/cases/trade/BUILD-NOTES.md` going under a new heading, "Stage B1", so another builder could take over.

## When you stop

Reply with:
- the files made;
- B1's checks, with their real output;
- the contact sheets' paths;
- every departure from DIRECTION.md section 3, and why;
- anything in the lines that the pictures cannot show honestly. Report it; don't edit the line.
