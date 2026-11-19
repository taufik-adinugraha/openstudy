"""Freeze: fingerprint the checks, the code and the inputs before a result is computed.

Writes data/freeze.json. validate.py copies its hash into every published verdict, so
anyone can see whether the thresholds, the code or the data changed between the freeze
and the result. Run it once before the first check is evaluated, and again (as a new,
dated record, never overwriting) whenever the inputs legitimately change.
"""

from __future__ import annotations

import hashlib
import json
import time

from config import DATA, ROOT


def sha256(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# The analysis code, listed by name (revision 2026-09-26, after review). Until then the
# fingerprint hashed README.md and every pipeline/*.py, so adding a page exporter changed it and
# made validate.py refuse results nothing had touched. Now only the files that fetch, build or
# judge are hashed. A new pipeline file must be added to one of the two lists, or the
# fingerprint refuses to compute: nothing can join the analysis unhashed.
ANALYSIS_CODE = (
    "config.py", "definitions.py", "freeze.py", "validate.py",
    "ingest_existing.py", "ingest_public.py", "ingest_oni_bases.py",
    "chirps_pentad.py", "chirps_prelim.py", "paddy.py", "regions.py", "onset.py", "irrigation.py",
    "zom_check.py", "mechanism.py", "calendar_shift.py", "harvest.py", "rainfed.py", "outlook.py",
    "onset_outlook.py", "prices.py", "farmers.py", "national.py",
    # the October 2026 revamp (spec/revamp-2026-10.md), listed 2026-11-19: they fetch, build or compute E-3 and E-4
    "revamp_fetch.py", "revamp_bpspub.py", "revamp_rebuild_onset.py", "revamp_e3.py", "revamp_e4.py",
)
PAGE_EXPORTERS = ("export_web.py",           # read records, write view models; judge nothing
                  "revamp_series.py", "revamp_context.py", "revamp_export.py")
REVISIONS = (
    {"date": "2026-09-26", "kind": "infrastructure",
     "change": "the fingerprint covers the analysis code listed in ANALYSIS_CODE, not README.md and every "
               "pipeline file; page exporters are excluded"},
    {"date": "2026-11-19", "kind": "infrastructure",
     "change": "the October 2026 revamp's pipeline files are listed, so the re-freeze for the owner's \"add\" (CHIRPS "
               "v3's final October 2026 pentads) can be computed: revamp_fetch.py, revamp_bpspub.py, "
               "revamp_rebuild_onset.py, revamp_e3.py and revamp_e4.py fetch, build or compute E-3 and E-4 and join "
               "ANALYSIS_CODE; revamp_series.py, revamp_context.py and revamp_export.py read saved records and write "
               "the page's series and view models, judge nothing, and join PAGE_EXPORTERS"},
)


def fingerprint() -> tuple[str, dict]:
    """The digest of the analysis code and inputs as they are now (what a freeze would record)."""
    present = {p.name for p in (ROOT / "pipeline").glob("*.py")}
    unlisted = sorted(present - set(ANALYSIS_CODE) - set(PAGE_EXPORTERS))
    if unlisted:
        raise SystemExit(f"pipeline files in neither ANALYSIS_CODE nor PAGE_EXPORTERS: {unlisted}")
    files = [ROOT / "pipeline" / name for name in ANALYSIS_CODE]
    inputs = json.loads((DATA / "inputs.json").read_text())["inputs"]
    extra = {}
    for name in ("paddy.json", "public.json"):                 # downloaded after the inputs snapshot
        if (DATA / name).exists():
            extra[name] = sha256(DATA / name)
    for pattern in ("raw/pihps/*.json", "raw/satudata/*.xlsx", "raw/bmkg/*", "raw/nesea/*.zip",
                    "raw/hpg/*.csv", "raw/bps/*.json",
                    "raw/public/*", "chirps_pentad/*.npz"):
        for f in sorted(DATA.glob(pattern)):
            extra[str(f.relative_to(DATA))] = sha256(f)
    body = {
        "code": {str(p.relative_to(ROOT)): sha256(p) for p in files if p.exists()},
        "inputs": {k: v.get("sha256") or v.get("listing_sha256") for k, v in inputs.items()},
        "downloads": extra,
    }
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest(), body


def main() -> None:
    import sys

    digest, body = fingerprint()
    rec = {"frozen": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "digest": digest,
           "note": " ".join(sys.argv[1:]) or None, "revisions": list(REVISIONS), **body}
    log = DATA / "freeze.json"
    history = json.loads(log.read_text()) if log.exists() else []
    history.append(rec)
    log.write_text(json.dumps(history, indent=1))
    print(f"  frozen {digest[:16]}  ({len(body['code'])} code files, {len(body['inputs'])} inputs)")


if __name__ == "__main__":
    main()
