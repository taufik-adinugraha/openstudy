# Stray dashboard sources found only on the server

Three case dashboards existed at paths no build uses — `cases/<case>/src/pages/` for two
and a case root for the third — dated 2026-08-30/31. Each case's app lives at
`cases/<case>/web/`, so these were leftovers from an earlier restructure: removed
locally, but rsync never deletes on the far side, so the server kept them.

They were inert (no build root points at them) but they polluted `ops/stack`, which
walks `cases/**` — roughly 3,800 phantom Astro lines, enough to make `ops/stack check`
disagree between laptop and server for a reason unrelated to the site.

Archived rather than discarded because they were untracked, so the server copy was the
only copy. The live equivalent is larger in all three cases, so these are the older
versions:

  forest-watch     97,883 stray  vs  110,448 live
  rice-security   108,990 stray  vs  124,921 live
  transit-equity   87,941 stray  vs   91,304 live
