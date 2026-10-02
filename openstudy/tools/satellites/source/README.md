# Satellite inventory: where the satellite data on /learn/orbits/ comes from

- `inventory.json`: every Earth-observing satellite with free public data, operating, retired with a
  public archive, or launched but not yet public. It was researched in five domains, checked independently, and every
  correction is recorded on its entry (`verification`), with the source and a quote. Logins that some
  data pages print are redacted.
- `reader.json`: the plain text shown to readers, written from the checked inventory only. Its
  `from` field names where each line's dates and numbers come from.
- `merge.py`, `apply_verify.py`, `check_reader.py`, `norad_check.py`: the steps that built and checked
  them. They ran on 2026-10-02, against research files that were not kept; `inventory.json` holds
  their result.

Regenerate the site data after editing either file:

    python3 openstudy/tools/satellites/build.py --inventory openstudy/tools/satellites/source/inventory.json

`check_reader.py` must report 0 flags before reader.json is used.
