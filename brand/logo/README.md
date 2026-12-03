# The openstudy.id logo

The `c4` mark from `../marks` set with the wordmark exactly as the homepage header sets it:
`openstudy` in ink, `.id` in accent teal with a glow, IBM Plex Sans 600, `letter-spacing:
0.02em`. Open `index.html` to see all four against three grounds.

The dark lockups (`logo-dark`, `logo-stacked`, `logo-mono-dark`) draw the mark without c4's
disc, so it stands on whatever dark ground it is put on, as it does in the films and the
site's header. `logo-light` and `logo-mark` keep the disc: they go on white, where teal
measures 1.76:1 and the mark would vanish without its own dark ground.

| file | use |
|---|---|
| `logo-dark.svg` | the site's own ground, and any dark surface |
| `logo-light.svg` | white and light backgrounds |
| `logo-mono-dark.svg` | one colour — stamps, embroidery, a fax of a fax |
| `logo-stacked.svg` | square-ish spaces |

## Why there are two colour versions and not one

Accent teal `#4FD8C0` measures **11.02:1** on the site ground and **1.76:1 on white**. On a
slide, a letterhead or a partner's report the bright teal is a ghost, so `logo-light.svg`
switches `.id` to `#147A8C` (5.01:1 on white) and drops the glow — a halo on paper reads as
a printing fault rather than as emitted light.

There is no single file that works on both. Anyone asking for "the logo" needs to be asked
which background.

## The one real limitation

**The wordmark is live text, not outlined paths.** It is set in a stack beginning
`IBM Plex Sans`, so it renders exactly right on the site and on any machine with Plex
installed, and falls back to a system humanist sans elsewhere — close, but not identical.

For anything going to print, or to a designer, or into a PDF that must be pixel-stable,
the text should be converted to paths. That was not possible here: `fontTools` is not
installed and the only Plex files on this machine are Regular and Bold woff2 from an
unrelated package, with **no SemiBold**, which is the weight the site actually uses. Doing
it properly needs the real IBM Plex Sans 600 and a text-to-path pass.

Two other routes if it comes up: embed the woff2 in the SVG as a base64 `@font-face`
(IBM Plex is OFL, so this is permitted; costs about 75 KB per file), or hand a designer
this SVG plus the weight and letter-spacing above and let them set it.

## Clear space and minimum size

Keep clear space of at least the mark's radius on every side. Below about 96px wide the
wordmark's `.id` starts to close up — use the mark alone (`../marks/c4.svg`) instead of
shrinking the lockup further.
