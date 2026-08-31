"""Knowledge assistant API. Auto-indexes the bundled corpus on first start."""

from __future__ import annotations

import datetime
import json
import tempfile
import time
from pathlib import Path

import numpy as np
from fastapi import FastAPI, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware

import engine
import extract
import store
import tables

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


TABLE_SUFFIXES = (".csv", ".xlsx", ".xlsm")
PROSE_SUFFIXES = (".pdf", ".md", ".txt")


@app.post("/api/upload")
async def upload(file: UploadFile, descriptions: str = Form(default="")):
    suffix = Path(file.filename).suffix.lower()
    if suffix not in PROSE_SUFFIXES + TABLE_SUFFIXES:
        return {"error": "PDF, Markdown, text, CSV or Excel only"}
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = Path(tmp.name)
    path = tmp_path.rename(tmp_path.with_name(file.filename))
    title = Path(file.filename).stem

    # A spreadsheet is loaded as a table and answered with SQL; prose is chunked and
    # embedded. Which of the two it is decides how it can be asked about later.
    if suffix in TABLE_SUFFIXES:
        try:
            desc = json.loads(descriptions) if descriptions.strip() else {}
        except json.JSONDecodeError:
            desc = {}
        try:
            info = tables.ingest_table(path, title, desc)
        except tables.TableRefused as e:
            # Refused, and nothing was kept. Say what is wrong, what was seen while
            # trying, and which columns a description would unblock.
            return {"ok": False, "refused": True,
                    "error": "This file was not accepted, so nothing was stored.",
                    "issues": e.issues, "saw": {"columns": e.columns, "rows": e.n_rows},
                    "table": tables._ident(file.filename)}
        except Exception as e:                       # noqa: BLE001 — surfaced to the user
            return {"ok": False, "error": f"could not read that spreadsheet: {e}"}
        return {"ok": True, "as": "table", "title": title, "table": info["table"],
                "rows": info["rows"], "columns": info["columns"],
                "issues": info.get("issues", [])}

    con = store.connect()
    n = ingest_file(con, path, title, "uploaded", "Uploaded in this session")
    index.load(con)
    con.close()
    return {"ok": True, "as": "document", "chunks": n, "title": title}


@app.get("/api/tables")
def api_tables():
    out = tables.list_tables()
    gloss = tables.glossary()
    for t in out:
        t["examples"] = tables.examples(t)
        t["described"] = gloss.get(t["table"], {})
        t["needs_description"] = tables.undescribed(t)
    return out


@app.get("/api/sources")
def api_sources():
    """Counts first. The list of files is a click away, not the default view."""
    con = store.connect()
    docs = con.execute("""
        SELECT d.id, d.title, d.filename, d.kind, d.note, d.added_at,
               count(c.id) AS chunks
        FROM docs d LEFT JOIN chunks c ON c.doc_id = d.id
        GROUP BY d.id ORDER BY d.added_at DESC, d.title""").fetchall()
    con.close()
    by_type: dict[str, list] = {}
    for r in docs:
        ext = Path(r["filename"] or "").suffix.lower().lstrip(".") or "txt"
        by_type.setdefault(ext, []).append(
            {"title": r["title"], "filename": r["filename"], "kind": r["kind"],
             "note": r["note"], "added_at": r["added_at"], "chunks": r["chunks"]})
    tabs = tables.list_tables()
    for t in tabs:
        ext = Path(t["source"]).suffix.lower().lstrip(".") or "csv"
        by_type.setdefault(ext, []).append(
            {"title": t["title"], "filename": t["source"], "kind": "table",
             "note": f"{t['rows']:,} rows · {len(t['columns'])} columns",
             "added_at": t["added_at"], "issues": len(t.get("issues", []))})
    return {"documents": {"count": len(docs),
                          "chunks": sum(r["chunks"] for r in docs)},
            "tables": {"count": len(tabs), "rows": sum(t["rows"] or 0 for t in tabs)},
            "databases": {"count": len(tables.list_connections()),
                          "tables": sum(c["n_tables"] for c in tables.list_connections()),
                          "connections": tables.list_connections()},
            "by_type": {k: {"count": len(v), "items": v} for k, v in sorted(by_type.items())}}


@app.post("/api/connect")
def api_connect(body: dict):
    """Attach a live database read-only. Credentials stay in memory for this process."""
    try:
        return {"ok": True, **tables.connect_database(
            body.get("engine", ""), body.get("alias", ""), body)}
    except tables.ConnectionRefused as e:
        return {"ok": False, "error": str(e)}


@app.post("/api/disconnect")
def api_disconnect(body: dict):
    return {"ok": tables.disconnect_database(body.get("alias", ""))}


@app.post("/api/describe")
def api_describe(body: dict):
    """Record what the owner says each column holds. A header that exists is not the
    same as a header that means something."""
    try:
        return {"ok": True, **tables.describe_columns(body.get("table", ""),
                                                      body.get("descriptions", {}) or {})}
    except tables.SqlRefused as e:
        return {"ok": False, "error": str(e)}


@app.post("/api/sql")
def api_sql(body: dict):
    """Run one read-only query. Exposed so a reader can re-run any answer's SQL."""
    try:
        return {"ok": True, **tables.run_sql(body.get("sql", ""))}
    except tables.SqlRefused as e:
        return {"ok": False, "error": str(e)}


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


def _answer_from_tables(question: str, t0: float) -> dict | None:
    """Try the query path. Returns None if it is not the right path for this question."""
    tbls = tables.list_tables()
    if not tbls:
        return None
    written = engine.write_sql(question, tables.schema_text())
    if not written["provider"]:
        # No model key. Rather than pretend, hand back the schema and a set of real
        # queries the reader can run — the feature stays demonstrable and honest.
        if not engine.looks_tabular(question):
            return None
        return {"mode": "table · demo mode", "answer":
                "**Demo mode** — no `ANTHROPIC_API_KEY` or `GEMINI_API_KEY` is set, so I "
                "cannot write the SQL for your question. The tables are loaded and "
                "queryable; the examples below are real queries you can run.",
                "citations": [], "tables": tbls,
                "examples": [e for t in tbls for e in tables.examples(t)],
                "latency_s": round(time.time() - t0, 2)}
    if not written["sql"]:
        return None                          # the model says these tables cannot answer it
    try:
        result = tables.run_sql(written["sql"])
    except tables.SqlRefused as e:
        return {"mode": f"table · {written['provider']}",
                "answer": f"I wrote a query for that but it was refused: {e}",
                "sql": written["sql"], "citations": [],
                "latency_s": round(time.time() - t0, 2)}
    return {"mode": f"table · {written['provider']}",
            "answer": written["reading"], "citations": [],
            "table": result, "source_tables": [t["table"] for t in tbls],
            "latency_s": round(time.time() - t0, 2)}


@app.post("/api/ask")
def ask(body: dict):
    t0 = time.time()
    question = body.get("question", "").strip()
    # Arithmetic over rows is not a retrieval problem, so tabular questions go to SQL
    # first. Prose retrieval stays the default and the fallback.
    if body.get("prefer") != "documents":
        via_table = _answer_from_tables(question, t0)
        if via_table:
            return via_table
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
