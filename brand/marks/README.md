# The openstudy.id mark — every version drawn, and why c4 won

Thirty-three candidates from one sitting. `index.html` renders all of them at 16, 20, 32,
48 and 96 px against five tab-strip backgrounds, which is the only way to judge a favicon:
none of these decisions can be made at the size you draw at.

**In use: `c4.svg`**, installed at `openstudy/public/favicon.svg`.

## How it got there

| set | idea | why it was set aside |
|---|---|---|
| `a`–`d` | O and S side by side | two glyphs in 16px leaves ~7px each; both go illegible |
| `b1`–`b3` | S inside the O | works, but two concentric shapes muddy at 16px |
| `e1`–`e4` | infinity, various | a horizontal lemniscate is wide and short and wastes a square frame |
| `f1`–`f5` | infinity inside the O | right from 32px up; the lobe holes drop below 1.5px at 16px |
| `g1`–`g5` | sharp edges, glowing | the direction that stuck: straight segments, mitre joins, a lit stroke |
| `h1`–`h5` | **open** lemniscate | the fix that mattered — see below |
| `t1`–`t3` | transparent ground | `t2` is theme-aware and the only shippable one |
| `c1`–`c4` | dark **disc** ground | `c4` in use; `c2` makes the disc edge double as the O |

## Four things learned that constrain any future version

**A closed loop is a symbol; an open one is a letter.** The early lemniscates closed with
a `Z` and read as a maths sign, not as an S. Removing that one segment gives the figure two
free terminals, which is what an S has and a lemniscate does not. It is the whole design.

**"Sharp" has to mean straight segments.** A curve at 16px rounds itself off in the
rasteriser, so mitre joins on straight runs are the only way the word means anything.
`stroke-linecap="butt"` too, or the terminals read as tubes.

**The glow must be a blurred duplicate under a crisp stroke, never a filter on the only
copy.** Favicon contexts sometimes ignore SVG filters. Done this way the halo is lost and
the mark still reads; the other way round the mark disappears.

**Teal needs a dark ground.** `#4FD8C0` is 11.02:1 on `#0A0E0D` and **1.76:1 on white** —
unusable as a mark on light chrome. That is why a plain transparent icon fails, why `t2`
switches to `#147A8C` under `prefers-color-scheme: light`, and why the shipped version
carries its own dark plate.

## One trap, recorded because it shipped

An XML comment may not contain a double hyphen anywhere. The first attempt at documenting
the favicon in-file wrote `-` `-accent` and produced invalid XML — and it went live,
because Astro copies `public/` byte for byte without parsing it. Nothing in the build
looks at that file. Write token names without their leading dashes, and parse the file
before and after deploying.

## Known limit of what is shipped

At 16px the figure is about 2px across at its narrowest and goes soft. It is correct from
32px up, which covers retina tabs, bookmarks and app icons. `g5-small.svg` is a simplified
16px companion if that ever matters; wiring it needs a second `<link rel="icon" sizes="16x16">`.

## Palette

Accent `#4FD8C0` · ink `#E8EFEC` · ground `#0A0E0D` · light-mode accent `#147A8C`.
Nothing here introduces a colour the site does not already have.
