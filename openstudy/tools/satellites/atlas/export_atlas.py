#!/usr/bin/env python3
"""Write the slim instrument table the atlas page reads: openstudy/src/data/atlas-instruments.json.

    python3 export_atlas.py            write it (only if it changed)
    python3 export_atlas.py --check    exit 1 if the written file is not what instruments.json gives

instruments.json is the research table: every number with its quote, the disagreements, the gaps
and the research notes. The page needs only what it shows, so this keeps, per instrument: the
names, the type, what it measures, the wavelengths or frequencies, the detail on the ground, the
swath, how often it sees a place, what can be inferred from it, the notes that apply to one
satellite, and the source links (the readable page, once each). Every value is copied as written;
nothing is reworded or converted. Where a disagreement was settled, the field already carries the
value to show.

Two kinds of empty field stay distinguishable: one that does not apply keeps its reason (`na`,
written for the page: "it sees the whole disk ... from geostationary orbit"); one that no source
confirmed is simply null. The reasons a field went unconfirmed are research notes and are not
exported.

Idempotent: the same instruments.json gives byte-identical output (keys in a fixed order, the
instruments in the table's own order).
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "instruments.json"
DEST = HERE.parents[2] / "src" / "data" / "atlas-instruments.json"

FIELDS = ("spectrum", "ground_detail", "swath", "revisit")


def text_of(field) -> str | None:
    return field.get("text") if isinstance(field, dict) and field.get("text") else None


def slim(rec: dict) -> dict:
    out = {
        "acronym": rec["acronym"],
        "name": rec["name"],
        "type": rec["type"],
        "measures": rec["measures"],
        "spectrum": text_of(rec.get("spectrum")),
        "kind": (rec.get("spectrum") or {}).get("kind"),
        "ground": text_of(rec.get("ground_detail")),
        "swath": text_of(rec.get("swath")),
        "revisit": text_of(rec.get("revisit")),
        "scope": (rec.get("revisit") or {}).get("scope"),
        "infer": rec["infer"],
    }
    na = rec.get("not_applicable") or {}
    # the page's names for the four fields, so a reason lines up with the row it explains
    rename = {"spectrum": "spectrum", "ground_detail": "ground", "swath": "swath", "revisit": "revisit"}
    out["na"] = {rename[k]: v for k, v in na.items() if k in rename and v}
    out["notes"] = [{"satellites": n["satellites"], "note": n["note"]}
                    for n in rec.get("per_satellite") or [] if n.get("note")]
    seen, links = set(), []
    for s in rec.get("sources") or []:
        url = s.get("link") or s.get("url")
        if not url or url in seen:
            continue
        seen.add(url)
        links.append({"publisher": s.get("publisher") or "", "url": url})
    out["sources"] = links
    return out


def build() -> dict:
    d = json.loads(SRC.read_text())
    instruments = {rec["id"]: slim(rec) for rec in d["instruments"]}
    by_sat = {k: [i for i in v if i in instruments] for k, v in d["by_satellite"].items()}
    unique = {s["url"] for rec in instruments.values() for s in rec["sources"]}
    return {
        "about": "What each satellite carries: one entry per instrument, with what it measures, its "
                 "wavelengths or frequencies, its detail on the ground, its swath, how often it sees a "
                 "place, what can be learned from its data, and the agency pages and papers each "
                 "figure was taken from.",
        "as_of": d.get("as_of"),
        "counts": {"instruments": len(instruments), "sources": len(unique),
                   "satellites": len(by_sat)},
        "instruments": instruments,
        "by_satellite": by_sat,
        "also_carries": d.get("also_carries") or {},
    }


def render(doc: dict) -> str:
    return json.dumps(doc, ensure_ascii=False, indent=None, separators=(",", ":")) + "\n"


def main() -> int:
    text = render(build())
    current = DEST.read_text() if DEST.exists() else None
    if "--check" in sys.argv[1:]:
        if current != text:
            print(f"  {DEST.name} is out of date: run export_atlas.py")
            return 1
        print(f"  {DEST.name} is current")
        return 0
    if current == text:
        print(f"  {DEST.name} unchanged ({len(text.encode()):,} bytes)")
        return 0
    DEST.write_text(text)
    print(f"  wrote {DEST} ({len(text.encode()):,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
