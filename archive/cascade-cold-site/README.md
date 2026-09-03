# cascade-cold — the site pages, withdrawn from openstudy.id

Removed from the site on 2026-09-03: it is a methods playground, not a question about
anyone's life, and the site's direction is questions a person or a government actually
asks. The pipeline under `cases/cascade-cold/` is untouched.

Kept here rather than deleted because these files were **never tracked in git** — the
local copies were the only ones, and they were recovered from the server after being
removed. Restoring means copying them back:

    openstudy/src/pages/notes/{cascade-explorer,cascade-refrigeration,index}.astro
    openstudy/src/data/cascade-{circuits,cold,findings}.json

and re-adding the links that were taken out of index.astro (#collaborate callout),
work.astro (the #more section) and stack.astro (the closed-form sentence).

`cascade-explorer.astro` is the substantial one: it recomputes 62,370 operating points
in the browser from a closed-form factorisation, verified against the Python model to
5.75e-13 by `cases/cascade-cold/pipeline/verify.py`.
