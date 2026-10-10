"""Join the six demos' entries (out/meta/<slug>.json) into one manifest for the page.

Run after the demo builds:  .venv/bin/python make_manifest.py
Writes out/atlas-demos.json; it goes to openstudy/src/data/atlas-demos.json, and each out/<slug>/ folder
to openstudy/public/learn/atlas/<slug>/.
"""
from __future__ import annotations

import json

import common as C

ORDER = ["grid", "levels", "mosaic", "radar", "swath", "geostationary"]


def main():
    demos = {}
    for slug in ORDER:
        p = C.META / f"{slug}.json"
        if not p.exists():
            C.log(f"missing {slug}: not built")
            continue
        m = json.loads(p.read_text())
        # the folder must still hold exactly what the entry lists, at the listed sizes
        for f in m["files"]:
            q = C.OUT / slug / f["file"]
            assert q.exists() and q.stat().st_size == f["bytes"], f"{slug}/{f['file']} changed since its build"
        demos[slug] = m
    manifest = {
        "about": "Data for the six raw-data demos on /learn/satellites/: one real scene each from an open archive, cut and "
                 "converted into small files under /learn/atlas/. Every figure in numbers was computed from the data "
                 "when the files were made.",
        "as_of": C.AS_OF,
        "base": "/learn/atlas/",
        "order": [s for s in ORDER if s in demos],
        "total_bytes": sum(m["total_bytes"] for m in demos.values()),
        "demos": demos,
    }
    out = C.write_json(C.OUT / "atlas-demos.json", manifest)
    C.log(f"manifest: {len(demos)} demos, {manifest['total_bytes'] / 1e3:.0f} KB of files; {out}")
    for s, m in demos.items():
        C.log(f"  {s:14s} {m['total_bytes'] / 1e3:6.0f} KB  {len(m['files'])} files")


if __name__ == "__main__":
    main()
