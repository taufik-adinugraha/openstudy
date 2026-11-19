# Web loops cut from the videos' own 3D scenes

Silent, text-free loops for the website, made with the explainer-video kit from the videos' own scenes. They replace two flat
illustrations, and the electric car's home card. Prepared on 19 November 2026; rendered overnight the same day (23:00), and the WebMs re-encoded at 23:09 (see "Encode fix" below).
`render-all.sh` renders them overnight (`video/overnight.sh` runs it after the three video re-renders when `READY` exists).

Why: the owner's rule of 19 November 2026 says illustrative animation on the website must be as beautiful as the videos (data
charts are exempt). The owner approved reusing the videos' scenes ("yes reuse the videos scenes are fine"). For the home card the
owner said "change animation in electric car as car".

| Clip (in `out/`) | For | Frame | Length | From the render |
| --- | --- | --- | --- | --- |
| `ev-cable.webm`, `.mp4`, `-poster.webp` | electric-car page, opening picture (`ChargeHero.astro`) | 1280 × 720 | 10 s | `ev-cable`, frames 0–299 |
| `ev-cable-card.*`, copied to `openstudy/public/tiles/electric-car.webm`, `.mp4`, `electric-car-poster.webp` | the home page's case card | 800 × 480 (5:3) | 8 s | `ev-cable`, frames 300–539, the crop 1560 × 936 from (230, 144) |
| `elnino-normal.*` | El Niño page, explainer (`ElNinoExplainer.astro`), "Normal year" | 1280 × 720 | 10 s | `elnino-states`, frames 0–299 |
| `elnino-nino.*` | the same explainer, "El Niño year" | 1280 × 720 | 10 s | `elnino-states`, frames 300–599 |

Each clip is muted (no audio track), with no words, numbers, subtitles or brand mark. It loops without a seam (see below). Its
poster is its own first frame. The pages keep their numbers as HTML text, read from their records.

## Which scenes, and what changed

Times are in each video's own timeline. The published files have the 8 s brand opening in front, so add 8 s for those.

### ev-cable (electric car): the other end of the cable

The video's cable chapter draws the page's bands in 2D (an SVG and a photo of the car), so the 3D version of this picture comes
from two other scenes of the same video (`video/cases/electric-car/scenes.js`):

- **Hook, line hook.6, 25.6–39.2 s** (33.6–47.2 s with the opening): "no exhaust pipe; but the grid ... the camera runs along the
  cable". It has a hundred cubes, one for each percent of the electricity on Indonesia's public grid, a cable from them to the
  car, and units of power (glowing beads) running along it into the car.
- **Cable chapter, line cable.3, from 106.4 s** (114.4 s with the opening): the car, the white `drive` model, with the battery
  sign over its roof filling.

What changed for the web, and nothing else:

- No words or numbers. The hook scene's labels ("66% coal", "34% everything else"), its credit line and the kinetic text are all
  left out.
- The layout is mirrored, so it reads like the page: the sources on the left, the car on the right, the battery filling left to
  right. The cable leaves from the car's rear, as in the hook scene.
- The cubes are painted in the page's three groups, filled column by column from the cable's end: coal, then gas and oil, then
  clean sources. The shares come from **the page's own record** (`visuals.py` reads
  `cases/energy-transition/web/src/data/summary.json`, d2 step `on_grid`: the energy ministry's handbook, 2024, coal 66.4%, clean
  11.5%). They match the video's figures.json exactly, and the cubes follow the record at every build.
- Colours: the studio has fixed materials, so the cubes use the nearest ones to the page's tokens. Coal is amber (the page's coal
  is amber, `#C17E35`). Clean sources are green (the page's clean is `#0AA87A`). **Gas and oil are slate grey**, because the
  studio has no olive (the page's gas is `#656E1B`). Near the loop, call that group grey, or give its label a neutral grey.
- Two parts in one render, each framed for its use:
  - **Hero, 0–10 s:** a camera in front of the car looking along the cable to the cubes (distance 18, elevation 20), swaying from
    20° to 32° and back.
  - **Card, 10–18 s:** close on the car (distance 9.8, elevation 13), swaying from 27° to 33° and back, with the cable and the
    amber cubes coming in from the left. In the 800 × 480 card the car and its sign fill about x 205–640 and y 88–409.

A page caption could say: "Each cube is one percent of the electricity on Indonesia's public grid in 2024." The numbers stay in
the page's text.

### elnino-normal and elnino-nino: the Pacific, a normal year and an El Niño year

- **Source:** the El Niño video's globe in chapter 3, "From the Pacific to the paddy" (`video/cases/elnino/scenes.body1.js`). The
  scene runs 206.5–227.1 s (214.5–235.1 s with the opening), on line reach.2 (from 214.1 s): "Normally, air rises and rains over
  the warm sea around Indonesia. In an El Niño year, the warm water and the rising air drift east, and Indonesia dries." The rain
  clouds drift east at 223.2 s.
- **Pieces:** the real Earth (NASA Blue Marble) with clouds at 0.45; the cluster of rain clouds; and NOAA's measured sea warmth,
  the video's texture `t-sst26r`. The rain-cloud cluster sits at 116°E, 2°S, 13° across, in the normal year. In the El Niño year
  it sits at 170°E, 16° across, where the video's drift ends.
- **The sea warmth:** NOAA OISST v2.1 (NCEI), 25 to 31 October 2026, preliminary. It is shown against that week's average over the
  tropical sea, 20°S to 20°N (the idea behind NOAA's relative index). `visuals.py` makes it at build time from the El Niño video's
  own file, `assets-src/oisst-2026-10-25-to-31/sst-rel.png`, so no copy is kept here.

What changed for the web, and nothing else:

- No words, numbers, colour key or credit; the page carries the credit.
- The two states are held still instead of the drift between them, so each one loops.
- **In the normal year the sea warmth is left off.** The video lays 2026's warmth faintly under its "Normally", which a normal
  year does not have.
- The sea warmth is kept to the tropics, the band its baseline is taken over. It is at full strength within 18° of the equator
  and fades out by 26°, so warm patches off Japan and Tasmania are not read as El Niño's.
- **The camera:** the video's own end point for this scene is camLon 166. The loops sit a little further out and south (3.8 Earth
  radii, 3°S) and sway from 162 to 170, with the globe centred. The rain over Indonesia (left), the rain out at 170°E (centre) and
  the warm tongue east of the date line (right) are then all in view. The strongest warmth, off South America, lies past the
  globe's edge from here. Indonesia and the whole tongue cannot both face the camera, and this is the video's own compromise.
- Both states use **the same camera at the same moments**, so the page can cross-fade from one to the other in place.

The credit the page must show beside the El Niño loops:
"Earth: NASA Blue Marble. Sea surface against the whole tropics' average that week: NOAA OISST v2.1 (NCEI), 25 to 31 October 2026,
preliminary. Rain clouds drawn to show where the rain goes."

## How words, subtitles and the brand mark are turned off

- **`video.json`:** `subtitles.on: false`, `brand.name: ""` with `brand.bug.on: false` (no mark in the corner), and `music.on: false`.
- **`film.css`:** `#chrome, #subs { display: none }`. The engine always draws a chapter marker ("1 / 1") and a progress line in
  `#chrome`, and subtitles in `#subs`.
- **`scenes.js`:** no labels, kinetic text, credits, keys, chapter openers, atmosphere or end card. Only the 3D world is drawn,
  fully on from the first frame.
- **`assets/story.json` is written by hand:** one empty line across the whole render, so nothing is narrated and no voice is
  needed (no ElevenLabs).
- **Sound:** `vk render` insists on `film/assets/sound.wav`, so `render-all.sh` writes a silent one. The encodes drop audio
  entirely (`-an`).

## Why they loop without a seam

Every motion repeats exactly within its part:

- **The camera** sways out and back on a cosine (two `sine.inOut` halves), so it ends where and how fast it began.
- **The units on the cable** run whole laps: 2 laps in the hero's 10 s, and 1.5 laps in the card's 8 s. With 8 identical units,
  1.5 laps is 12 whole gaps.
- **The battery sign** fills, stays full, steps away, comes back empty and fills on from where the clip began. The hero opens at
  40% full and the card at 51%.
- **The rain clouds** churn on a cosine.

A part's opening state is set 0.01 s before it starts, so frame 300 is always the second part's first state. Checked without a
browser: the scenes were run against GSAP in Node and every frame sampled. The numbers are the same in any seek order, each part's
last frame steps into its first like any other frame, and frame 300 is right even at t = 9.9999999 s. `render-all.sh` also
measures each encoded loop. It compares the last-to-first step with the clip's usual frame-to-frame step, and fails the clip if
it jumps.

## Render and encode

`render-all.sh` does everything, one job at a time. It waits while `pgrep -f "hyperframes render"` or `pgrep -f "t3-guide"` finds
another job (it gives up after 6 hours). It never kills a process and never runs `vk clean`. For each composition:

```
K=~/Documents/MyWork/explainer-video-kit      # with every CONDA_* variable unset
"$K/bin/vk" build <dir>                                       # fresh page; runs visuals.py
ffmpeg -f lavfi -i anullsrc=r=48000:cl=stereo -t <total> -c:a pcm_s16le <dir>/film/assets/sound.wav
"$K/bin/vk" render <dir>                                      # lint, 1920x1080 at 30 fps, one worker, nice 10, flash count; one retry
```

Then for each loop (`trim` by frame number, scale with lanczos; the card crops 1560 × 936 from (230, 144) first):

```
VF="trim=start_frame=A:end_frame=B,setpts=PTS-STARTPTS[,crop=1560:936:230:144],scale=W:H:flags=lanczos,format=yuv420p"
# WebM, VP9, two passes
ffmpeg -i in.mp4 -vf "$VF" -an -c:v libvpx-vp9 -crf 32 -b:v 0 -g 60 -row-mt 1 -deadline good -cpu-used 4 -pass 1 -f null /dev/null
ffmpeg -i in.mp4 -vf "$VF" -an -c:v libvpx-vp9 -crf 32 -b:v 0 -g 60 -row-mt 1 -deadline good -cpu-used 1 -auto-alt-ref 1 -lag-in-frames 25 -pass 2 out.webm
# MP4, H.264, two passes, moov atom first
ffmpeg -i in.mp4 -vf "$VF" -an -c:v libx264 -preset slow -profile:v high -b:v 1500k -maxrate 2250k -bufsize 3000k -g 60 -pass 1 -f null /dev/null
ffmpeg -i in.mp4 -vf "$VF" -an -c:v libx264 -preset slow -profile:v high -b:v 1500k -maxrate 2250k -bufsize 3000k -g 60 -pass 2 -movflags +faststart out.mp4
# poster: the loop's first frame
ffmpeg -i in.mp4 -vf "trim=start_frame=A:end_frame=A+1,setpts=PTS-STARTPTS[,crop...],scale=W:H:flags=lanczos" -frames:v 1 -c:v libwebp -quality 82 poster.webp
```

- **Quality and limits:** VP9 at constant quality, CRF 32 (`-b:v 0`); H.264 at 1500k for the 1280 × 720 loops and 360k for the
  card. At most 2,000,000 bytes per file for the 1280 × 720 loops and 400,000 for the card. While a file is over its limit, the
  CRF goes up by 4 and the H.264 rate down by a fifth, and the encode runs again (three tries). A WebM whose first frame is
  under 4 KB fails.
- **Checks on every clip:** frame count, size and length, the seam check, and the kit's flash count (`vk flash`, which must be 0).
  Only when everything passes does it move into `out/`. Encodes run at nice 15 and also wait while another render runs.
- **The home card** goes to `openstudy/public/tiles/` last, one file at a time under a temporary name, poster last.
  `tileFor()` in `openstudy/src/data/cases.js` uses the video only when all three files exist; `electric-car.svg` is left as it
  is. If the card fails any check, nothing is written there and the page keeps the SVG.
- **Logs:** `render.log` (appended by `overnight.sh`) and `out/summary.txt`.
- **Time:** about 6.5 s of work per second of video at high quality, so roughly 2 + 2.5 minutes of rendering plus the encodes:
  about 10–15 minutes in all.

To redo one part by hand, use the same commands, or run `render-all.sh` again (it rebuilds and re-renders both compositions).

## Embedding on the pages (a later step; the pages are not edited here)

Copy the hero clips into each case's public folder (say `cases/energy-transition/web/public/loops/` and
`cases/el-nino-rice/web/public/loops/`). Then use a muted, looping, inline video that loads only when it comes into view, and
show the still poster to readers who ask for less motion:

```html
<figure class="loop">
  <video class="loop-v" muted loop playsinline preload="none" width="1280" height="720"
         poster="/loops/ev-cable-poster.webp" aria-hidden="true"
         data-webm="/loops/ev-cable.webm" data-mp4="/loops/ev-cable.mp4"></video>
  <!-- the numbers and the explanation stay here as HTML text, read from the page's record -->
  <figcaption>…</figcaption>
</figure>
<script>
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  for (const v of document.querySelectorAll("video.loop-v")) {
    if (still) continue;                                    // the poster stays: a still picture, no download of the video
    const io = new IntersectionObserver(([e]) => {
      if (e.isIntersecting) {
        if (!v.dataset.on) {                                // first time on screen: attach the sources (WebM first, MP4 for Safari)
          v.dataset.on = "1";
          for (const [src, type] of [[v.dataset.webm, "video/webm"], [v.dataset.mp4, "video/mp4"]]) {
            const s = document.createElement("source"); s.src = src; s.type = type; v.append(s);
          }
          v.load();
        }
        v.play().catch(() => {});
      } else v.pause();                                     // off screen: stop, so it costs nothing
    }, { rootMargin: "200px" });
    io.observe(v);
  }
</script>
```

- **Decorative:** the loop is `aria-hidden`. The figure's text (and an `aria-label` on the figure, if it has no visible text)
  carries the meaning, as the current SVGs' `aria-label`s do. Reuse those sentences.
- **Size:** keep `width`/`height` (or `aspect-ratio: 16 / 9`) so the page does not jump while the video loads. The posters are
  1280 × 720 (card 800 × 480). `object-fit: cover` can crop the hero a little if the page wants a wider band: everything in
  ev-cable lies between y 290 and 840 of 1080.
- **The El Niño switch:** stack both videos in one box (same size, `position: absolute`), start both together, and keep them in
  step. Both are 10 s, so set `b.currentTime = a.currentTime` when switching. The switch cross-fades their opacity (about 0.6 s).
  The camera is identical, so the globe stays put and only the year changes. Under reduced motion, cross-fade the two posters
  instead. The page's text for each year stays as it is.
- **The home card** needs nothing more: the page code picks up `tiles/electric-car.*` when all three exist.

## Checks done on 19 November 2026 (light steps only; nothing rendered)

- **`vk build`** on both compositions: ok. **`hyperframes lint`:** 0 errors (the 2 warnings every kit video has).
- **Stills on the GPU path, one run at a time at nice 15, no browser left behind:**
  - ev-cable at 0 s (hero) and 10 s (card);
  - elnino-states at 0 s and 10 s, twice. The first framing put the warm tongue at the globe's edge and showed mid-latitude
    warmth, so it was moved and kept to the tropics.
  - All stills are in `*/qa/stills/`.
- **The Node timeline check** above.
- **Seen in the stills:**
  - the hero: cubes, cable, glowing units, the car with its sign 40% full;
  - the card: the car centred, its sign half full, the units coming in from the left;
  - the normal year: the rain over Borneo and Sulawesi, no sea warmth;
  - the El Niño year: the rain at 170°E over the central Pacific, the warm tongue to its east, the sea near Indonesia cooler than
    the tropics' average.
  - No text, numbers or marks in any frame.

## What could fail overnight

- **Chrome's start-up check in `vk render`** can fail once; it is retried once.
- **Another render or guide recording still running:** the script waits (5-minute steps) for up to 6 hours, then skips.
- **A file over its size limit after three tries, a wrong frame count or a seam jump:** that clip is not written. For the card,
  the home page then keeps the SVG.
- **The page's record changing before tonight** (summary.json `on_grid`): the cubes follow it at the build. If it changes later,
  re-run `render-all.sh`.
- **Moved files:** the El Niño loop reads the video's `assets-src/oisst-2026-10-25-to-31/` at build time, and ev-cable reads the
  page's `summary.json`. If either moves, the build fails loudly and that composition is skipped.
- **Disk:** HyperFrames keeps a copy of each rendered page in `~/.cache/hyperframes/history` (about 10 MB each here). The script
  does not clean it, because `vk clean` would also stop the other session's browsers.

## Files

- **`ev-cable/`:** `video.json`, `assets/story.json` (18 s), `scenes.js`, `film.css`, `visuals.py`. The built page goes in
  `film/`, the render in `out/ev-cable.mp4`.
- **`elnino-states/`:** `video.json`, `assets/story.json` (20 s), `scenes.js`, `film.css`, `visuals.py`, `assets-3d/textures.json`.
- **`render-all.sh`:** the overnight job. `READY` tells `overnight.sh` it may run it.
- **`out/`:** the clips and posters, plus `summary.txt`.

## Encode fix, 19 November 2026 (23:09)

The first overnight encode set VP9 to a target rate (1150k, `-minrate`/`-maxrate`). libvpx undershot to about 100 kbit/s and gave
every loop a first frame of about 1 KB, so each lap began as a blur for two to three seconds in Chrome and Firefox, which play
the WebM (the MP4s were fine). `render-all.sh` now encodes VP9 at constant quality and fails a WebM whose first frame is under
4 KB. `REUSE=1 render-all.sh` re-cuts and re-encodes from the renders already in `out/` without rendering again.

The card also showed a hard black band across its top 45 px: the close camera sees past the studio's backdrop above row ~140 of
the render. Its crop now starts at row 144 (1560 × 936 from x 230), which keeps the car and its sign (x 540–1480, y 198–900)
and makes the car larger in the card.

Results: ev-cable.webm 550,714 bytes, elnino-normal.webm 633,502, elnino-nino.webm 610,857, the card 184,127 (MP4s unchanged in
size); every clip passed its frame count, seam and flash checks (0).
