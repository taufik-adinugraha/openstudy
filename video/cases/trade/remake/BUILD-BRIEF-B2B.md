# Trade video: the builder's brief, stage B2b, chapters 8 to 11 (2 December 2026)

## Where the video stands

- **Stage B2 and its fix round are done.** The main session looked at every frame of `qa/sheets/b2fix-01.jpg` to
  `b2fix-18.jpg` and accepts them, except for the leftovers below.
- **Accepted as they are:** gain.6's wide rest, ore.3's furnace glow, the inputs carried off in an arc, and the 24 read
  as two full rows plus four.
- **The tools, the limits and the owner's picture rules** are those of `remake/BUILD-BRIEF-B1.md` ("Tools",
  "Throughout" and "Limits"). Keep `BUILD-NOTES.md` going under a new heading, "Stage B2b".

## First: leftovers in chapters 5 to 7

1. **net.2 (025, 026): a crane leg crosses the balance.** A bright pillar runs through the right pan in 026 and fills
   the middle of 025. Nothing may stand in front of the beam or the pans: use the crane's arm alone, or place the
   camera so the legs are out of frame.
2. **gain.4 (056–061): the hats still read as rivets.**
   - Open on a close-up of the first few hats, each about 110 px wide or more, with a dome, a brim and a ridge, so a
     first-time viewer sees hard hats. Then pull back along the row.
   - In 060–061 the ship's bridge fills the frame and the rack is small at the left edge. Give the rack the larger
     part of that picture.
3. **gain.4 (059): two overlaps.**
   - The label "workers in company dormitories may be missed" sits on the source credit.
   - The quay light in the middle is a large flare.
4. **gain.5 (062–066): lamp 4 is a large cyan disc cut by the top of the frame,** while the line says "This study
   cannot say". Show lamps 4 and 5 whole and smaller, with lamp 5 as the subject.
5. **gain.5 and gain.6: the wrong source credit.** "BPS · labour force survey (Sakernas), August rounds" stays up
   through gain.5 and gain.6.
   - End it with gain.4.
   - gain.5 credits its own records, as the study's records name them.
   - gain.6 names both of the sources it rests on.
6. **gain.1 (051–053): the label covers the count.** "7% → 24% of nickel products exported" sits on the lit
   containers. Move it off the deck.
7. **ore.5 (012–014): the USGS plaque** is cut by the left edge and crossed by the barrier's post. Bring it whole into
   the frame.
8. **net.3 (031–033): the yellow sulphur heap** shows at the bottom left, under the subtitle. Move it out of the
   picture.

## Stage B2b: chapters 8, 9, 10 and 11, then STOP

Follow `DIRECTION.md` section 3, chapters 8 to 11, line by line, and section 1's mast rules. The lines in the timeline
are:
- **chapter 8:** palm.1 to palm.5 (palm.6 is cut);
- **chapter 9:** bought.1, bought.2, bought.4, bought.5s (bought.3 and bought.6 are cut, so no pump, no pipe and no
  blend tiles; the rest of bought.5s holds the two tankers and the rice bars only);
- **chapter 10:** said.1 to said.5 and said.7 (said.6 is cut: the clips turn in the last seconds of said.5);
- **chapter 11:** close.1 to close.7.

Where a cut takes a line away, the direction's note for that cut holds.

### Chapter by chapter

- **8, palm oil.**
  - The toll gate's two stacks of coins must show the difference at a glance.
  - The real Earth in true colour, with Indonesia and Malaysia outlined and named: countries only, and the tanks off
    the land (B1's item 8).
  - 39 → 63 and 78 → 69 of a hundred tanks must be countable as blocks without the label.
  - The teal "yes" comes only in palm.2, for the question it answers.
  - No arrow runs from the gate to the tanks: "after the change; not shown to be caused by it".
- **9, fuel and rice.**
  - The seventeen year tiles: 14 price tags and 3 tankers, countable.
  - The two tankers are drawn to length, 35 and 55 million tonnes, side by side in one frame.
  - The rice bars are lit 3D bars, with the 2024 rise and the fall after it in one picture.
  - The bill is coins, not a chart line. No lamp lights in this chapter.
- **10, the numbers in the debate. Neutrality is the point.**
  - Five groups under plaques of one size. The tags are one shape and one colour and carry only a date. The camera
    passes the groups at one speed.
  - Nothing ever marks who is on which tag. No group gets the light, the centre or the last word.
  - 27 tags come forward, 18 with teal clips and 9 with white, countable. "record beside, no verdict" is as readable
    as the clips' names.
  - The gates differ in width by what passes through them. US$9.7, 34.6 and 38.3 billion are lit 3D bars to one
    scale.
- **11, the answer.**
  - The lamps show exactly as they were left. No lamp is added for "Did hilirisasi pay off?", and nothing cheers.
  - close.4's four grey outlines are named as they are said, all the same weight.
  - close.5 is the hopeful fact: 39 → 84 of a hundred tanks, countable, the light warming. No triumph.
  - close.7's end card is held 6 s.
    - Its as-of line is `D.asof`, which now reads "data 1962 to September 2026"; the direction's "1995" is out of date.
    - It carries "Layanan ini menggunakan API Badan Pusat Statistik (BPS)".
    - It carries the history's sources by name and the map and relief credits the video used.

### Throughout

- **What B1 and B2 needed fixing for, so it isn't repeated:**
  - no flare larger than a small soft glow, and nothing behind the brand mark;
  - no crane, post or mast leg in front of the subject;
  - the subject fills the frame, never small on an empty apron;
  - every count reads without its label, and no label covers its count;
  - every plaque the same size, about 480 px wide with type of about 29 px, whole in the frame;
  - a thing reads as what it is;
  - no bare number without its name;
  - the credit on screen is the source of what is being said.
- **"In short" rests:** palm.5, bought.5s and said.7 each have their own resting picture, with about one second of
  rest before the picture changes.
- **State left by chapter 7** (your own note): crane R is parked, and the balance, the inputs and the barge are gone.
  close.3 needs the balance and the rack of hats behind the mast, so bring them back while the camera is away.
- **Numbers:** every one comes from `figures.json`, through `make_figures.py` and the records, never typed.
- **Sound cues:** add those for chapters 8 to 11 to `cues.py`.

## Checks for B2b

- `video/tools/vkx.sh build trade`, with no page errors, and `node --check video/cases/trade/film/scenes.js`.
- `python3 video/cases/rules_check.py trade`, with 0 errors. Say what each warning is about.
- **No stacked sets.** Every cued word is found in the narration.
- **Stills** through `video/tools/one-browser.sh`, with more than 5 GB of disk free before each job:
  - the middle and the end of every line in chapters 8 to 11;
  - the leftovers' moments;
  - every counted picture at its full count;
  - the end card.
- **Contact sheets** as `qa/sheets/b2b-*.jpg`, in story order. Look at every one yourself, then delete `qa/stills`.
  Keep the older sheets.
- **Browser:** `pgrep -fl -- --headless` shows none of yours.

Then **STOP** and report for the main session's style check. Do not run `vk score`, `vk sound`, `vk audit`, `vk scan`
or `vk render`.

## When you stop

Reply with:
- the files made or changed;
- the checks' real output;
- the contact sheets' paths;
- every departure from DIRECTION.md section 3, and why;
- anything in the lines that the pictures cannot show honestly. Report it; don't edit the line.
