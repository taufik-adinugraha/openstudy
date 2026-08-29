"""Knowledge assistant API. Auto-indexes the bundled corpus on first start."""

from __future__ import annotations

import datetime
import tempfile
import time
from pathlib import Path

import numpy as np
from fastapi import FastAPI, UploadFile
from fastapi.middleware.cors import CORSMiddleware

import engine
import extract
import store

CORPUS = Path(__file__).resolve().parents[1] / "corpus"
DOC_META = {
    "uu-27-2022-pdp.pdf": ("UU No. 27/2022 — Pelindungan Data Pribadi", "regulation",
                           "Undang-Undang · berlaku"),
    "pp-71-2019-psse.pdf": ("PP No. 71/2019 — Sistem & Transaksi Elektronik", "regulation",
                            "Peraturan Pemerintah · berlaku"),
    "employee-handbook.md": ("Employee Handbook (HBK-01 Rev.4)", "company", "Berlaku · 2026-02-01"),
    "sop-it-007-data-access.md": ("SOP-IT-007 — Data Access", "company", "Berlaku · Rev.2"),
    "memo-hrd-2025-11-cuti.md": ("Memo HRD 041/2025 — Cuti Tahunan", "company",
                                 "Sebagian direvisi oleh Memo 009/2026"),
    "memo-hrd-2026-03-revisi-cuti.md": ("Memo HRD 009/2026 — Revisi Carry-Over", "company",
                                        "Berlaku · merevisi Memo 041/2025"),
    "sk-direksi-12-2024-wfh.md": ("SK Direksi 12/2024 — WFH", "company",
                                  "DICABUT oleh SK 03/2026"),
    "sk-direksi-03-2026-hybrid.md": ("SK Direksi 03/2026 — Pola Hybrid", "company",
                                     "Berlaku · mencabut SK 12/2024"),
    "fin-trv-01-travel-policy.md": ("FIN-TRV-01 — Travel & Reimbursement", "company",
                                    "Berlaku · Rev.3"),
}

app = FastAPI(title="knowledge-demo")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
index = store.Index()


def ingest_file(con, path: Path, title: str, kind: str, note: str) -> int:
    chunks = extract.extract(path)
    vecs = engine.embed_passages([c["text"] for c in chunks])
    cur = con.execute(
        "INSERT OR REPLACE INTO docs (title, filename, kind, note, added_at) VALUES (?,?,?,?,?)",
        (title, path.name, kind, note, datetime.date.today().isoformat()))
    doc_id = cur.lastrowid
    for c, v in zip(chunks, vecs):
        con.execute("INSERT INTO chunks (doc_id, page, pasal, heading, text, embedding) "
                    "VALUES (?,?,?,?,?,?)",
                    (doc_id, c["page"], c["pasal"], c["heading"], c["text"], v.tobytes()))
    con.commit()
    return len(chunks)


@app.on_event("startup")
def startup() -> None:
    con = store.connect()
    if con.execute("SELECT count(*) FROM docs").fetchone()[0] == 0:
        print("[api] first start — indexing bundled corpus …")
        for sub in ("regulations", "company"):
            for path in sorted((CORPUS / sub).glob("*")):
                if path.name in DOC_META:
                    title, kind, note = DOC_META[path.name]
                    n = ingest_file(con, path, title, kind, note)
                    print(f"[api]   {path.name}: {n} chunks")
    index.load(con)
    con.close()
    print(f"[api] index ready: {len(index.ids)} chunks")


@app.get("/api/library")
def library():
    con = store.connect()
    rows = con.execute("""
        SELECT d.id, d.title, d.kind, d.note, d.added_at, count(c.id) AS chunks
        FROM docs d LEFT JOIN chunks c ON c.doc_id = d.id
        GROUP BY d.id ORDER BY d.kind, d.title""").fetchall()
    con.close()
    return [dict(r) for r in rows]


@app.post("/api/upload")
async def upload(file: UploadFile):
    suffix = Path(file.filename).suffix.lower()
    if suffix not in (".pdf", ".md", ".txt"):
        return {"error": "PDF, Markdown, or plain text only"}
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = Path(tmp.name)
    con = store.connect()
    n = ingest_file(con, tmp_path.rename(tmp_path.with_name(file.filename)),
                    Path(file.filename).stem, "uploaded", "Uploaded in this session")
    index.load(con)
    con.close()
    return {"ok": True, "chunks": n, "title": Path(file.filename).stem}


@app.post("/api/embed")
def embed(body: dict):
    """Embedding service for other lab apps (e.g. trade product search).
    kind: 'query' | 'passage' — E5 needs the matching prefix."""
    texts = [str(t)[:512] for t in body.get("texts", [])][:2000]
    if not texts:
        return {"vectors": []}
    kind = body.get("kind", "query")
    vecs = (engine.embed_passages(texts) if kind == "passage"
            else np.stack([engine.embed_query(t) for t in texts]))
    return {"model": engine.EMBED_MODEL, "dims": int(vecs.shape[1]),
            "vectors": vecs.round(5).tolist()}


@app.post("/api/ask")
def ask(body: dict):
    t0 = time.time()
    question = body.get("question", "").strip()
    con = store.connect()
    hits = []
    for chunk_id, score in index.search(engine.embed_query(question), k=8):
        r = con.execute("""
            SELECT c.id, c.page, c.pasal, c.heading, c.text, d.title, d.note, d.kind
            FROM chunks c JOIN docs d ON d.id = c.doc_id WHERE c.id = ?""",
            (chunk_id,)).fetchone()
        hits.append({"chunk_id": r["id"], "doc_title": r["title"], "doc_note": r["note"],
                     "kind": r["kind"], "page": r["page"], "pasal": r["pasal"],
                     "heading": r["heading"], "text": r["text"], "score": round(score, 3)})
    con.close()
    result = engine.answer(question, hits)
    sources = {h["chunk_id"]: h for h in hits}
    for c in result["citations"]:
        c["source"] = sources.get(c["chunk_id"])
    result["latency_s"] = round(time.time() - t0, 2)
    return result
