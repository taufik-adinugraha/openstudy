# Trade video: the builder's brief, stage B3, last picture fixes, sound and checks (2 December 2026)

## Where the video stands

- **The pictures of all eleven chapters are built.** The main session looked at every frame of `b2bfix-01.jpg` to
  `b2bfix-21.jpg` and the two regression sheets, and accepts them, except for the fixes below. The shed is right.
- **The tools, the limits and the picture rules** are those of `remake/BUILD-BRIEF-B1.md`. Keep `BUILD-NOTES.md` going
  under "Stage B3".
- **The old sheets stay.** The permission check refused deleting `b1-*` and `b2-*`. Do not retry or work around it.

## Part 1: last picture fixes

1. **said.5's end (056–060): use said.4's own two tags.** The three text blocks are text in boxes, nobody can read them
   while listening, and their counts are for other years. My item 5 caused this.
   - `tags_duo` already names the two matching figures for 2025. Read from `tags_27`, their counts are "chapter 75"
     and "the nickel chain with nickel ore", and those are exactly the counts behind the first two gates
     (`ch75_2025`, `chain_2025`). Check this in the code before building on it. If it does not hold, stop and report.
   - Remove the three blocks and their tags. The same two tags stand one at each of those gates, their clips turned,
     with a short name at 28 px or more: "matches: nickel and nickel articles" and "matches: the nickel chain, with
     ore". No date, nothing that says who.
   - The third gate has no tag.
   - The 34.6 bar's label also says what the record says: "the whole nickel chain, with ore".
2. **close.6 (075–078): off the land.** The deck covers India and the monthly bars cover Indochina and the Philippines,
   so they read as being about those countries. Turn the Earth to the right of the frame, and put the deck, the bars
   and the tag in the dark space on the left, over no land. The bars start at zero: check it in the code and say so.
   Name the series as its record does: nickel products without ore.
3. **close.3 (069–070):** the sign's second line can be read before it is said. Leave it dark until close.4 says it.
   Move the camera or the arriving ship so that the bridge hides neither the balance nor the rack.
4. **said.1 (018–030): the bundles read as shirts on hangers.** Make each a bundle of cargo tags: rectangular tags
   on one ring or string, fanned a little, hanging straight down, not flared at the bottom. Still not countable.
5. **hook.9:** the tags hang with the eyelet at the bottom, in another paper colour, and the floodlight washes out
   "1.1" and "20.8". Use the shed's manila tag, eyelet at the top. All 21 figures must be readable.

Stills of these moments on sheets `qa/sheets/b3-*.jpg`. Look at each one.

## Part 2: sound and checks

In this order, one job at a time, each through `video/tools/vkx.sh`, and every browser job through
`video/tools/one-browser.sh` with more than 5 GB of disk free:

1. **`vk build`, `node --check`, `rules_check.py`:** 0 errors. No stacked sets, comparing the times as numbers this
   time, not as text.
2. **`vk score`, then `vk sound`,** with the kit's own effects only. No ElevenLabs call of any kind, music or effects.
   If an effect is not in the kit, pick the nearest one and say so.
3. **`vk sync`:** it must print "in sync". If ore.6 drifts, do not record anything. Measure how far each word's time
   is from the voice (the loudness in the take), and report the numbers with two options: shift the word times, or
   record the line again. The owner decides on recording.
4. **`vk audit`:** 0 issues. Then look at every line's frame in `qa/audit/` yourself, not a sample.
5. **`vk scan`:** 0 flags.

A fix in Part 2 means rebuilding and running the checks after it again. The subtitles: read every page of the lines
that use "B P S", "H S", "M H P" and "page rank".

## Then STOP

No `vk render`, not even a draft; no commits; no `vk clean`. Report:
- each item of Part 1 as done, partly done or not done;
- each check's real output, and what was run after the last edit;
- anything a frame cannot show honestly;
- every open point for the review panel, in one list.
