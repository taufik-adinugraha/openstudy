"""SQLite store: documents, chunks, embeddings (BLOB). Embeddings are cached
in memory as one matrix for cosine search — the corpus is demo-scale."""

from __future__ import annotations

import sqlite3
import os
from pathlib import Path

import numpy as np

# KNOWLEDGE_DB points this at another library — a scratch copy to test the seed against, a
# second corpus, a restore being checked before it replaces the real one. Default unchanged.
DB_PATH = Path(os.environ.get("KNOWLEDGE_DB")
               or (Path(__file__).resolve().parent / "knowledge.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS docs (
    id INTEGER PRIMARY KEY,
    title TEXT, filename TEXT UNIQUE, kind TEXT, note TEXT, added_at TEXT,
    -- The language the document is written in, detected at ingest. A library holding
    -- Indonesian regulation and English handbooks has no single language, and a query
    -- has to be able to reach both: one global guess would silently make half the
    -- library unsearchable for half the questions.
    lang TEXT
);
-- Which embedder produced the vectors currently stored. Switching models changes
-- both the dimension and the meaning of a score, so the answer has to be written down:
-- 384 floats from one model and 3072 from another cannot share a matrix, and a
-- threshold calibrated for one is meaningless for the other.
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
-- What visitors have uploaded, so a limit can be applied to the total and not only to
-- each file. Embedding is billed per token now, so a hundred small files cost the same
-- as one large one and only a cumulative figure catches that.
CREATE TABLE IF NOT EXISTS uploads (
    id INTEGER PRIMARY KEY,
    at TEXT NOT NULL, filename TEXT, kind TEXT,
    bytes INTEGER, chunks INTEGER
);
CREATE INDEX IF NOT EXISTS uploads_at ON uploads(at);

-- WHO UPLOADED, so an allowance can belong to a person rather than to the whole demo.
-- Added after the fact: the table shipped without it, and a shared 25-files-a-day meant
-- the first visitor to arrive could spend the entire allowance and everyone after them
-- found the box closed.
CREATE TABLE IF NOT EXISTS chunks (
    id INTEGER PRIMARY KEY,
    doc_id INTEGER REFERENCES docs(id),
    page INTEGER, pasal TEXT, heading TEXT,
    text TEXT, embedding BLOB
);
"""


# Columns added after a library already existed. CREATE TABLE IF NOT EXISTS will not
# add them, so each one is attempted once and its "duplicate column" complaint ignored.
MIGRATIONS = ("ALTER TABLE uploads ADD COLUMN ip TEXT",)


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    for stmt in MIGRATIONS:
        try:
            con.execute(stmt)
        except sqlite3.OperationalError:
            pass                      # already applied
    return con


def get_meta(con: sqlite3.Connection, key: str, default: str = "") -> str:
    row = con.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else default


def set_meta(con: sqlite3.Connection, key: str, value: str) -> None:
    con.execute("INSERT OR REPLACE INTO meta (key, value) VALUES (?, ?)", (key, value))
    con.commit()


class Index:
    """In-memory embedding matrix over all chunks."""

    def __init__(self) -> None:
        self.ids: list[int] = []
        self.mat: np.ndarray | None = None

    def load(self, con: sqlite3.Connection, dim: int | None = None) -> None:
        """Rows whose vector is the expected width. A mixed-width matrix cannot be
        stacked, so a leftover vector from a previous embedder is skipped rather than
        allowed to abort the load — and the count of skipped rows is worth seeing."""
        rows = con.execute(
            "SELECT id, embedding FROM chunks WHERE embedding IS NOT NULL").fetchall()
        pairs = []
        skipped = 0
        for r in rows:
            v = np.frombuffer(r["embedding"], dtype=np.float32)
            if dim is not None and v.shape[0] != dim:
                skipped += 1
                continue
            pairs.append((r["id"], v))
        self.ids = [i for i, _ in pairs]
        self.mat = np.stack([v for _, v in pairs]) if pairs else None
        self.skipped = skipped

    def search(self, qvec: np.ndarray, k: int = 8) -> list[tuple[int, float]]:
        if self.mat is None:
            return []
        sims = self.mat @ qvec  # embeddings are L2-normalized
        top = np.argsort(-sims)[:k]
        return [(self.ids[i], float(sims[i])) for i in top]
