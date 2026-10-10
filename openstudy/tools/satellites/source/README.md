# Satellite inventory: where the satellite data on /learn/orbits/ comes from

- `inventory.json`: every Earth-observing satellite whose data anyone can get free, at least in part
  (the rule below): operating, no longer sending data but with a public archive, or launched but
  not yet public. It was researched in five domains, checked independently, and every correction
  is recorded on its entry (`verification`), with the source and a quote. Logins that some data
  pages print are redacted. `as_of` is the date its status, end and access lines describe.
- `reader.json`: the plain text shown to readers, written from the checked inventory only. Its
  `from` field names where each line's dates and numbers come from.
- `merge.py`, `apply_verify.py`, `check_reader.py`, `norad_check.py`: the steps that built and checked
  them. They ran on 2026-10-02, against research files that were not kept; `inventory.json` holds
  their result. `post_review.py` applied the corrections of the 2026-10-02 reviews;
  `revise_2026_10_10.py` (with `revise_2026_10_10_facts.py` and `revise_2026_10_10_lines.py`) applied
  the next revision, logged entry by entry in `revision_2026-10-10.md`; `revise_2026_10_10b.py` (with
  `revise_2026_10_10b_facts.py`) applied the inventory contradictions found by the instrument research
  (`../atlas/instruments.json`), logged in `revision_2026-10-10b.md`.

Regenerate the site data after editing either file:

    python3 openstudy/tools/satellites/build.py --inventory openstudy/tools/satellites/source/inventory.json

`check_reader.py` must report 0 flags before reader.json is used.

## Which satellites are listed: one rule

A satellite is listed when anyone, anywhere, can get at least part of its data free, from an
archive that its operator (or the agency it flies for) keeps open on an ongoing basis under terms
the public can read: a licence, a data policy or terms of use.

- *Ongoing* means the archive stays up and, for a working satellite, keeps receiving that
  satellite's new data. A one-off sample, a curated demonstration set, or images released only for
  single events do not count.
- *Free* means no fee for the data themselves. An account, credit, non-commercial use or a ban on
  passing the data on are conditions, not fees; they set the access badge, not the listing.
- *At least in part* means a product made by the operator or its agency from the satellite's own
  data (a lower-resolution product, a derived product, colour images) counts when it meets the two
  points above; a product made only by an unrelated third party does not.
- The same rule holds for government and commercial operators. A commercial operator's open
  programme counts only if it keeps adding that satellite's data under an open licence (CC BY or
  CC BY-NC; openstudy.id is non-commercial).
- Entries considered and left out are in `excluded`, each with its reason.

How the cases of 2026-10-10 fall under it is in `revision_2026-10-10.md`.

## The access badge

Four wordings, and no others, say how much is free (build.py's `ACCESS`):

| level | badge | meaning |
|---|---|---|
| `open` | Free, no account | download without signing in |
| `registration` | Free, with an account | an account, and nothing more than credit |
| `conditions` | Free, with conditions | an account plus limits: own research only, non-commercial, no passing on, approval |
| `partial` | Only some data free | only part of its data (a product, a period, images) meets the rule |

A satellite is filed by its most open route. The reader's access line never repeats the badge: it
gives the details (the conditions, what part is free, another route) and is left out when the
badge and the data link say it all.

## How the reader lines are written

One job per line, so no line repeats another:

- `status_label`: one of operating, extended mission, standby, commissioning, partly working,
  retired; none for a satellite whose data stopped with no end announced.
- `status_line`: what the label does not say (degraded instruments, its role, outages, how it
  ended), or nothing. Not the end date, not where it is, and not how fresh its data are: the page
  shows `as_of` once ("Status as of ..."). The one freshness wording, only where public data lag
  well behind: "The newest public data are from <date>."
- `end_line`: when it is expected to end. For a satellite that no longer sends data, the date its
  data stopped is a structured field (`stopped_date`, shown as "Data stopped <date>"), so the end
  line is left out unless it says something else.
- `orbit_line`: the orbit only. A crossing time is written "planned X local time, now about Y" when
  the current time, computed from the newest element set, differs from the planned one by 10
  minutes or more; smaller differences are within the method's few minutes and normal orbit
  control, so one time is given.
- `access_line`: see above.
- No line says where we looked (a database's name, "listed as"), guesses ("presumably"), or names
  a file or a step of our work. Our own case studies appear only in cases.json, never in these lines.

## Fields build.py exports for every entry

`type_line`, `for_line`, `uses`, `access_badge`, `tasked`, `daylight_only`, `look`, and for
entries that no longer send data `data_stopped`; plus `AS_OF` once. Their meanings are in the
header of the generated `openstudy/src/data/satellites.js`. The inventory fields behind them:
`look` (with `look_source`), `tasked` (with `tasked_source`), `daylight_only`, `stopped_date`,
`data.link` (the link a page shows, when the first link in the portal text is not the right one)
and `orbit.no_elements` (CelesTrak publishes no element set, so it is listed, not drawn).
