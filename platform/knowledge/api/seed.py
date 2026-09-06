#!/usr/bin/env python3
"""Build knowledge.db from the corpus that ships with this repository.

WHY THIS EXISTS. The eleven files under platform/knowledge/corpus/ are tracked; the database
built from them is not, and nothing turned one into the other. The library on the server was
assembled by hand through /api/upload, which means a fresh machine had a working service and
an empty shelf — and the page says so, in the reader's face: "API OFFLINE". Migrating to a
new box is what made that visible.

WHAT IT COSTS, BECAUSE IT IS NOT FREE. Every chunk is embedded, and embeddings are a hosted
call against GEMINI_API_KEY. The whole corpus is about 1,400 chunks. The plan is printed
first and nothing is bought without --yes.

    uv run python seed.py            what would be ingested, and the estimated cost
    uv run python seed.py --yes      do it
    uv run python seed.py --force    re-ingest documents that are already present
    uv run python seed.py --only cuti --yes      just the files whose name matches

KNOWLEDGE_DB=/tmp/scratch.db builds a separate library, which is how this script was tested
without touching the real one.

IDEMPOTENT BY TITLE. A document already in docs is skipped, so running this twice does not
double the shelf or the bill. --force deletes and re-ingests, which is the right thing after
changing a file in the corpus and the wrong thing by accident, so it is a separate flag.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parent / "corpus"

# THE KEYS LIVE IN .env AND systemd LOADS THEM; A HAND RUN DOES NOT. First attempt at this
# script died on "EMBED_PROVIDER=gemini but no GEMINI_API_KEY is set" — true of the shell and
# false of the service, which is a confusing way to be told that a seed script needs the same
# credentials as the thing it is seeding.
# The suffixes extract.extract() knows. Kept here rather than imported so that a corpus
# holding a README, a script or a licence does not stop a seed.
SEEDABLE = {".pdf", ".docx", ".md", ".txt", ".csv", ".xlsx", ".xlsm"}

# WHAT EACH COLUMN HOLDS, BECAUSE A HEADER IS NOT A MEANING. ingest_table refuses a
# table whose columns nobody has explained — the gate is not "the file must be perfect"
# but "someone must have said what these are" — and the third argument is that
# explanation, keyed by column name.
#
# It was being passed the string "Seeded from the repository corpus", so every seeded
# table died on 'str' object has no attribute 'items'. The travel-claims table in the
# live library got there by upload instead, which is why the fault survived: the only
# path anyone exercised was the other one.
TABLE_COLUMNS = {
    "saldo-cuti-2026.xlsx": {
        "nip": "employee number, the key shared with the HR database",
        "nama": "employee name",
        "jabatan": "grade — Staf, Manajer, GM or Direktur",
        "unit": "department",
        "hak_cuti": "annual leave entitlement in working days for 2026",
        "cuti_terpakai": "leave days already taken in 2026",
        "cuti_sisa": "leave days remaining in 2026",
        "carry_over_disetujui": "days approved to carry into 2027, capped by "
                                "Memo HRD 009/2026",
    },
    "klaim-perjalanan-2026.csv": {
        "tanggal": "date the trip started",
        "nama": "traveller's name",
        "jabatan": "grade, which sets the per-diem ceiling in FIN-TRV-01",
        "tujuan": "destination city",
        "kategori_kota": "city tier — besar or lainnya — which also sets the ceiling",
        "hari": "number of days claimed",
        "per_diem_per_hari": "per-diem rate claimed per day, in rupiah",
        "total_klaim": "total amount claimed, in rupiah",
        "status": "approval state of the claim",
    },
}

def _load_env() -> None:
    env = HERE.parents[2] / ".env"
    if not env.is_file():
        return
    import os
    for line in env.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())


_load_env()

sys.path.insert(0, str(HERE))
import main as api          # noqa: E402  — reuses ingest_file and DOC_META
import store                # noqa: E402
import tables               # noqa: E402
import extract              # noqa: E402
import budget               # noqa: E402
import engine               # noqa: E402


def plan(only: str = "") -> tuple[list, list]:
    """(prose files, table files) that are not in the database yet."""
    con = store.connect()
    have = {r[0] for r in con.execute("SELECT title FROM docs").fetchall()}
    con.close()
    prose, tabular = [], []
    for path in sorted(CORPUS.rglob("*")):
        if not path.is_file() or path.name.startswith("."):
            continue
        if path.name.upper().startswith("SOURCES"):
            continue                       # provenance notes for humans, not a document
        # WHAT THE INGEST CAN ACTUALLY READ, and nothing else. The walk took every file
        # under corpus/, so adding a generator script to build the sample documents made
        # seeding die on "unsupported file type: .py" — a corpus directory holds more
        # than a corpus. samples/ is the same case: hr-demo.sqlite is a live database to
        # connect to, not a document to index.
        if path.suffix.lower() not in SEEDABLE:
            continue
        if "samples" in path.parts:
            continue
        if only and only.lower() not in path.name.lower():
            continue
        title, kind, note = api.DOC_META.get(
            path.name, (path.stem, "company", "Seeded from the repository corpus"))
        row = (path, title, kind, note, title in have)
        (tabular if path.suffix.lower() in (".csv", ".xlsx") else prose).append(row)
    return prose, tabular


def main() -> int:
    force = "--force" in sys.argv
    go = "--yes" in sys.argv
    only = ""
    if "--only" in sys.argv:
        i = sys.argv.index("--only")
        only = sys.argv[i + 1] if len(sys.argv) > i + 1 else ""
    if not CORPUS.is_dir():
        print(f"no corpus at {CORPUS}", file=sys.stderr)
        return 1

    prose, tabular = plan(only)
    todo = [r for r in prose if force or not r[4]]
    chunks = 0
    print(f"  corpus   : {CORPUS}")
    print(f"  database : {store.DB_PATH if hasattr(store, 'DB_PATH') else 'knowledge.db'}")
    print(f"  embedder : {engine.EMBED_PROVIDER} · {engine.HOSTED_EMBED_MODEL}")
    print()
    for path, title, kind, note, present in prose:
        n = len(extract.extract(path)) if (force or not present) else 0
        chunks += n
        state = "already in" if present and not force else f"{n:4} chunks"
        print(f"  {'skip' if present and not force else 'load'}  {kind:11} {state:>12}  {title[:52]}")
    for path, title, kind, note, present in tabular:
        print(f"  table {kind:11} {'':>12}  {title[:52]}")
    print()
    # TABLES ARE WORK TOO. This counted only prose, so a corpus whose documents were all
    # present but whose spreadsheets had never loaded reported "nothing to do" and
    # returned — which is how the travel-claims table stayed missing from every seeded
    # library while the plan printed it, twice, one line above the claim that there was
    # nothing to do.
    if not todo and not tabular and not force:
        print("  nothing to do — every document in the corpus is already in the library.")
        return 0

    est_in = chunks * 220          # a chunk runs near 220 tokens on this corpus
    print(f"  {len(todo)} document(s), about {chunks:,} chunks, roughly {est_in:,} "
          f"embedding tokens")
    print(f"  estimated cost: ${budget.cost_usd(engine.HOSTED_EMBED_MODEL, est_in, 0):.4f}")
    if not go:
        print("\n  nothing bought. Re-run with --yes to ingest.")
        return 0

    con = store.connect()
    total = 0
    for path, title, kind, note, present in prose:
        if present and not force:
            continue
        if present and force:
            con.execute("DELETE FROM chunks WHERE doc_id IN "
                        "(SELECT id FROM docs WHERE title = ?)", (title,))
            con.execute("DELETE FROM docs WHERE title = ?", (title,))
            con.commit()
        n = api.ingest_file(con, path, title, kind, note)
        total += n
        print(f"  ingested {n:4} chunks  {title[:56]}")
    con.close()

    for path, title, kind, note, present in tabular:
        try:
            cols = TABLE_COLUMNS.get(path.name)
            info = tables.ingest_table(path, title, cols)
            # SATISFYING THE GATE IS NOT THE SAME AS RECORDING THE ANSWER. ingest_table
            # takes the descriptions to decide whether the table may be loaded at all,
            # and then discards them — persisting is describe_columns' job. So a seeded
            # table passed the "someone must have said what these mean" check and then
            # sat in the library with no stated meanings at all, which is what the
            # reader and the SQL writer both go looking for.
            if cols:
                tables.describe_columns(info.get("table") or title, cols)
            print(f"  table    {info.get('rows', '?')} rows  {title[:56]}"
                  f"{f' · {len(cols)} columns described' if cols else ''}")
        except Exception as exc:                       # noqa: BLE001
            print(f"  table FAILED {title}: {exc}")

    print(f"\n  done — {total} chunks embedded. Restart demo-knowledge-api to load the index.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
