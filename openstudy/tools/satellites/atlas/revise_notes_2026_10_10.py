"""Two per-satellite notes in instruments.json rewritten after the atlas reviews (2026-10-10).

  * FY-4C's AGRI note gave the launch as 27 December 2025, NSMC's date in Beijing time; the page
    gives every launch in UTC (26 December 2025, as the inventory does). The note drops the date
    and the source it rested on; the profile already states the launch.
  * Sentinel-2A, 2B and 2C's MSI notes read "Band centres run from 442.7 nm (B1) to 2202.4 nm (B12)"
    under a spectrum of "443 nm ... 2190 nm", which looks like two ranges for one thing. The notes
    now say what they are: this satellite's own band centres, against the series' rounded range.
    The numbers and sources are unchanged.

Text only; every number still sits in its quote, so check_instruments.py stays at 0 flags. It sets
values, so a second run changes nothing. Then run export_atlas.py.

    python3 revise_notes_2026_10_10.py && python3 check_instruments.py && python3 export_atlas.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "instruments.json"

MSI = "On this satellite the bands are centred from {a} nm to {b} nm; the range above is the series' rounded one."
NOTES = {
    # (instrument, satellites): (new note, new src or None to keep)
    ("agri", ("fy-4c",)): ("19 channels, including a full-colour channel (0.4 to 0.9 µm) at 250 m; "
                           "full disk every 10 minutes.", [0, 3]),
    ("msi-s2", ("sentinel-2a",)): (MSI.format(a="442.7", b="2202.4"), None),
    ("msi-s2", ("sentinel-2b",)): (MSI.format(a="442.3", b="2185.7"), None),
    ("msi-s2", ("sentinel-2c",)): (MSI.format(a="444.2", b="2191.3"), None),
}


def main() -> int:
    raw = SRC.read_text()
    d = json.loads(raw)
    ins = {i["id"]: i for i in d["instruments"]}
    for (iid, sats), (note, src) in NOTES.items():
        hits = [n for n in ins[iid]["per_satellite"] if tuple(n["satellites"]) == sats]
        if len(hits) != 1:
            sys.exit(f"{iid} {sats}: {len(hits)} notes match")
        hits[0]["note"] = note
        if src is not None:
            hits[0]["src"] = src
    text = json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else "")
    if text != raw:
        SRC.write_text(text)
        print(f"  wrote {SRC.name}")
    else:
        print(f"  {SRC.name} unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
