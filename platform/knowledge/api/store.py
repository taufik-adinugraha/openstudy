"""SQLite store: documents, chunks, embeddings (BLOB). Embeddings are cached
in memory as one matrix for cosine search — the corpus is demo-scale."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import numpy as np

DB_PATH = Path(__file__).resolve().parent / "knowledge.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS docs (
    id INTEGER PRIMARY KEY,
    title TEXT, filename TEXT UNIQUE, kind TEXT, note TEXT, added_at TEXT
);
CREATE TABLE IF NOT EXISTS chunks (
    id INTEGER PRIMARY KEY,
    doc_id INTEGER REFERENCES docs(id),
    page INTEGER, pasal TEXT, heading TEXT,
    text TEXT, embedding BLOB
);
"""


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


class Index:
    """In-memory embedding matrix over all chunks."""

    def __init__(self) -> None:
        self.ids: list[int] = []
        self.mat: np.ndarray | None = None

    def load(self, con: sqlite3.Connection) -> None:
        rows = con.execute("SELECT id, embedding FROM chunks WHERE embedding IS NOT NULL").fetchall()
        self.ids = [r["id"] for r in rows]
        self.mat = (np.stack([np.frombuffer(r["embedding"], dtype=np.float32) for r in rows])
                    if rows else None)

    def search(self, qvec: np.ndarray, k: int = 8) -> list[tuple[int, float]]:
        if self.mat is None:
            return []
        sims = self.mat @ qvec  # embeddings are L2-normalized
        top = np.argsort(-sims)[:k]
        return [(self.ids[i], float(sims[i])) for i in top]
