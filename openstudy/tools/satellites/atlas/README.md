# Instrument table for /learn/satellites/ (the satellite atlas)

The atlas profile of each satellite lists its instruments: what kind of instrument, what it measures,
its wavelengths or frequencies, the detail on the ground, the swath, how often it sees a place, and
what can be inferred from its data. These three files are that table and the tools that check it
(the folder's other files, the 3D-model survey and the demo scenes, are described in `models.md` and
`scenes.md`).

| file | what it is |
|---|---|
| `instruments.json` | the table: one record per instrument, a list of instruments per satellite, and the open questions |
| `check_instruments.py` | the checker; 0 flags is the bar for using the table |
| `page_text.py` | reads a web page or PDF as plain text, to copy a quote verbatim or to confirm one is still there |

As of 10 October 2026: 211 instruments from 1,495 quoted sources; every one of the 195 inventory
satellites has at least one instrument, most important first. The satellites are those of
`../source/inventory.json` (operating, upcoming, and no longer sending
data); its README sets the rules every fact follows, and this table follows the same rules.

## The rules

- **A primary source and a quote for every number.** Each record has `sources`: url, publisher,
  kind, the verbatim `quote` and the date it was `read`. Each fact field cites the sources it rests on
  by index (`src`), and every number in the field must appear in those quotes. Units are kept as the
  source writes them; nothing is converted. A number may be rounded only when written straight after
  "about" (or roughly, nearly, some, around, approximately), the same single rule as
  `../source/check_reader.py`.
- **Which sources count.** The agency's own pages and documents (NASA, NOAA, USGS, ESA and
  SentiWiki, EUMETSAT, JAXA, JMA, KMA, KIOST, CNES, ISRO, INPE, CMA/NSMC, NSOAS, DLR, ASI, CSA and the
  university teams that run a mission for its agency): `kind` "agency". The CEOS EO Handbook: "ceos".
  A peer-reviewed paper by the instrument team, where the agency gives no number: "paper". The
  builder's page, only beside another source: "builder". WMO OSCAR and eoPortal are "pointer": they may
  stand beside a primary source, never alone. Wikipedia and other tertiary sites are not sources.
- **Disagreements are kept.** Where two acceptable sources differ, `disagreements` records both values
  with their sources, the one the page should show (`show`) and why; the field itself carries `show`.
- **Gaps are named.** A fact field that could not be verified is `null` and listed in the record's
  `unverified` (and in the top-level `unverified`); one that does not apply (a swath for a
  geostationary imager, a pixel for a magnetometer) is `null` with a reason in `not_applicable`.
- **Plain words on the page.** `type`, `measures`, `infer` and every `text` are written for the
  page: no notes to ourselves (where we looked, file names, "verified"), no hype; `infer` is two or
  three short sentences that claim nothing the sources would not support.
- **The inventory is not edited here.** Where a primary source contradicts `../source/inventory.json`,
  the contradiction is listed in `inventory_contradictions` with its quote, for the next inventory
  revision.

## instruments.json

    instruments[]            one record per instrument; an instrument flown on several satellites is one
                             record listing all of them, with `per_satellite` notes for the differences
      id, acronym, name, satellites[]      (inventory ids)
      type                   plain words: "multispectral imager", "imaging radar, C-band", ...
      measures               one plain sentence
      spectrum               kind, bands, range + unit (nm, µm, GHz), radar_band + centre_frequency,
                             wavelength (lidar), text, src
      ground_detail          best, typical, unit (m or km), text, src
      swath                  km, text, src
      revisit                text, scope (one satellite | constellation | fixed view | on request |
                             not imaging), src
      per_satellite[]        satellites, note, src
      infer                  what can be inferred from its data, two or three sentences
      sources[]              url, publisher, kind, quote, read (YYYY-MM-DD); link (the readable page,
                             when url is a machine-readable copy of it, as for EUMETSAT's user guides)
      disagreements[]        field, values[{text, src}], show, why
      unverified[]           field, why
      not_applicable{}       field: reason
      pointers[]             OSCAR or eoPortal pages used only to find things
    by_satellite{}           satellite id -> its instrument ids, most important first
    also_carries{}           satellite id -> other payloads that have no record
    unverified[], disagreements[], inventory_contradictions[]   the open questions, gathered
    research_notes{}         what each research batch noted beyond the records (status changes,
                             payloads missing from the inventory, weaker sources); not page text
    counts                   the totals

## Checking

    python3 check_instruments.py              # offline: numbers against quotes, sources, wording, coverage
    python3 check_instruments.py --fetch      # also confirms every quote on its live page (network)

`--fetch` keeps the pages in `$ATLAS_PAGE_CACHE` (default: a folder in the system temp directory), never
in this folder. A quote it cannot confirm (a page that needs JavaScript, or one that has changed) is
listed for a person to look at; it does not count as a flag.

To look for or confirm a quote by hand:

    python3 -I page_text.py "URL" --grep "swath|km"
    python3 -I page_text.py "URL" --find "the exact quote"
