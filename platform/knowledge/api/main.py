"""Knowledge assistant API. Auto-indexes the bundled corpus on first start."""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import secrets
import re
import sqlite3
import tempfile
import time
from pathlib import Path

import numpy as np
from fastapi import FastAPI, Form, UploadFile, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

import budget
import engine
import extract
import store
import tables

CORPUS = Path(__file__).resolve().parents[1] / "corpus"

# Upload limits. A demo anyone can point a browser at now pays per embedded token, and
# the cost of a document scales with its length: a single large PDF can cost more than
# every question asked about it. Each limit catches a different way of spending too
# much — one enormous file, one file that explodes into thousands of passages, or many
# modest files in a row — and the last is the one a per-file cap alone misses.
UPLOAD_MAX_MB = float(os.environ.get("UPLOAD_MAX_MB", "8"))
UPLOAD_MAX_CHUNKS = int(os.environ.get("UPLOAD_MAX_CHUNKS", "1200"))
UPLOAD_WINDOW_MB = float(os.environ.get("UPLOAD_WINDOW_MB", "40"))
UPLOAD_WINDOW_FILES = int(os.environ.get("UPLOAD_WINDOW_FILES", "25"))
UPLOAD_WINDOW_HOURS = float(os.environ.get("UPLOAD_WINDOW_HOURS", "24"))


class UploadTooLarge(Exception):
    """Refused on size, before anything was embedded or stored."""



def _caller(request: Request) -> str:
    """The visitor this request belongs to, for an allowance that is theirs.

    X-Forwarded-For first because nginx is in front: without it every visitor shares
    the proxy's address and a per-visitor allowance becomes a global one wearing a
    different name.
    """
    fwd = (request.headers.get("x-forwarded-for") or "").split(",")[0].strip()
    return fwd or (request.client.host if request.client else "?")


def upload_usage(ip: str = "") -> dict:
    """What has been uploaded in the window — by one visitor, or by everyone.

    TWO CEILINGS DOING TWO JOBS. Files and megabytes belong to a visitor: they exist so
    that one person cannot consume the demo, and a single shared 25-a-day meant the
    first arrival could spend the whole allowance and everyone after found the box
    closed. Money stays global, because the bill is: see budget.upload_room().
    """
    since = (datetime.datetime.now(datetime.UTC)
             - datetime.timedelta(hours=UPLOAD_WINDOW_HOURS)).isoformat()
    where = "at >= ?" + (" AND ip = ?" if ip else "")
    args: tuple = (since, ip) if ip else (since,)
    con = store.connect()
    try:
        r = con.execute(
            "SELECT count(*) AS files, coalesce(sum(bytes), 0) AS bytes, "
            f"coalesce(sum(chunks), 0) AS chunks FROM uploads WHERE {where}",
            args).fetchone()
        recent = con.execute(
            "SELECT at, filename, kind, bytes, chunks FROM uploads "
            f"WHERE {where} ORDER BY id DESC LIMIT 10", args).fetchall()
    finally:
        con.close()
    mb = r["bytes"] / 1048576
    return {
        "files": r["files"], "files_cap": UPLOAD_WINDOW_FILES,
        "mb": round(mb, 2), "mb_cap": UPLOAD_WINDOW_MB,
        "chunks": r["chunks"],
        "max_file_mb": UPLOAD_MAX_MB, "max_chunks": UPLOAD_MAX_CHUNKS,
        "window_hours": UPLOAD_WINDOW_HOURS,
        "share": min(1.0, max(mb / UPLOAD_WINDOW_MB if UPLOAD_WINDOW_MB else 1.0,
                              r["files"] / UPLOAD_WINDOW_FILES if UPLOAD_WINDOW_FILES else 1.0)),
        "recent": [dict(x) for x in recent],
    }


def check_upload(size_bytes: int, filename: str, ip: str = "") -> None:
    """Refuse before reading further. Raises UploadTooLarge with what would be needed."""
    mb = size_bytes / 1048576
    # THE BILL IS SHARED EVEN THOUGH THE ALLOWANCE IS NOT. Files and megabytes are not
    # money — an 8 MB PDF of dense text is thousands of chunks — so the dollar ceiling
    # is checked first and applies to everyone together.
    room = budget.upload_room()
    if room["over"]:
        raise UploadTooLarge(
            f"This demo's uploads have used their ${room['cap_usd']:.2f} allowance for "
            f"the day (embedding is billed by length). Browsing and asking are "
            f"unaffected; the allowance returns as earlier uploads age out.")
    if mb > UPLOAD_MAX_MB:
        raise UploadTooLarge(
            f"{filename} is {mb:.1f} MB and the limit for one file is "
            f"{UPLOAD_MAX_MB:.0f} MB. Every page has to be embedded, which is billed by "
            f"length, so a large document costs more than the questions asked about it. "
            f"Split it, or upload the chapter that matters.")
    u = upload_usage(ip)
    if u["files"] >= UPLOAD_WINDOW_FILES:
        raise UploadTooLarge(
            f"You have used {u['files']} of {UPLOAD_WINDOW_FILES} uploads for the "
            f"last {UPLOAD_WINDOW_HOURS:.0f} hours. The allowance is per visitor and "
            f"returns as your earlier uploads age out of the window.")
    if u["mb"] + mb > UPLOAD_WINDOW_MB:
        raise UploadTooLarge(
            f"That would bring your uploads to {u['mb'] + mb:.1f} MB against a "
            f"{UPLOAD_WINDOW_MB:.0f} MB allowance per visitor per "
            f"{UPLOAD_WINDOW_HOURS:.0f} hours ({u['mb']:.1f} MB used). A smaller file "
            f"will go through.")


def record_upload(filename: str, kind: str, size_bytes: int, chunks: int,
                  ip: str = "") -> None:
    con = store.connect()
    try:
        con.execute("INSERT INTO uploads (at, filename, kind, bytes, chunks, ip) "
                    "VALUES (?,?,?,?,?,?)",
                    (datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"),
                     filename, kind, size_bytes, chunks, ip))
        con.commit()
    finally:
        con.close()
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

TABLE_META = {
    "klaim-perjalanan-2026.csv": "Klaim Perjalanan 2026 (travel claims)",
}

app = FastAPI(title="knowledge-demo")


# WHOSE MACHINE THE REQUEST CAME FROM, decided once and handed to engine.py, which uses it
# for one thing: refusing to answer a stranger on the author's Claude subscription.
#
# request.client.host IS ALWAYS 127.0.0.1 HERE, and that is the trap. nginx proxies from
# localhost, so every proxied request looks local no matter who sent it — the peer address
# is nginx's. What identifies the caller is X-Forwarded-For, which nginx sets and which the
# app must therefore read rather than the socket. Today nginx's own allow/deny means only a
# loopback caller gets this far; this makes the rule survive that block being loosened,
# which is a config edit away.
_LOOPBACK = {"127.0.0.1", "::1", "localhost"}

# THE AUTHOR GATE THIS SERVICE NEVER HAD. Every endpoint here deletes sources, runs SQL,
# uploads documents or spends embedding credit, and none of them asked who was calling: the
# only protection was an nginx allow/deny pinned to 127.0.0.1. That worked and it made the
# demo unusable — a browser on provenance.openstudy.id gets 403 for /api/library and the
# page reports "API OFFLINE", which is the site telling the truth about its own lockdown.
#
# So the app authenticates now and nginx can let the world knock. Same shape as the site
# assistant: a key in .env, a cookie whose value IS the key, one comparison in constant
# time. KNOWLEDGE_DEV_KEY if set, otherwise the site's ASSISTANT_DEV_KEY, so unlocking twice
# is not required for one person.
DEV_COOKIE = "os_author"

# WHAT A VISITOR MAY DO, and the line is side effects rather than sensitivity. The documents
# in here are synthetic — an employee handbook, two HR memos, a travel policy, a couple of
# regulations — and a provenance demo that nobody can look inside is a demo of nothing. So
# reading the shelf is open: what is on it, what tables exist, what the budget has spent.
#
# Everything that WRITES or SPENDS stays with the author. Upload, retitle, delete, connect a
# database, run SQL, embed, and ask — ask because a question costs an embedding call and a
# model call, and an open answer endpoint is an open wallet. That is the same reason the site
# assistant meters its own.
OPEN_PATHS = {"/api/unlock", "/api/lock",
              "/api/library", "/api/tables", "/api/sources", "/api/quota", "/api/budget",
              # TRYING IT ON YOUR OWN DOCUMENT is the most convincing thing this demo
              # can offer, so uploading is open — behind a per-visitor file and
              # megabyte allowance and a global dollar ceiling, because embedding is
              # billed by length and neither files nor megabytes are money. Deleting
              # stays the author's: adding is the demonstration, removing is curation.
              "/api/upload", "/api/describe"}
# Reading a document is browsing, which is the half of this demo that is open to
# everyone. Prefixed rather than listed because the id is in the path.
OPEN_PREFIXES = ("/api/doc/", "/api/table/")


def _dev_key() -> str:
    return (os.environ.get("KNOWLEDGE_DEV_KEY")
            or os.environ.get("ASSISTANT_DEV_KEY") or "").strip()


def is_author(request: Request) -> bool:
    """True when this request carries the author cookie, or came from this machine.

    LOCAL STILL COUNTS, because that is how the work is done: over an SSH tunnel, from a
    script on the box, from curl in a terminal. What changes is that being local is no
    longer the ONLY way in.
    """
    fwd = (request.headers.get("x-forwarded-for") or "").split(",")[0].strip()
    peer = (request.client.host if request.client else "") or ""
    if (fwd or peer) in _LOOPBACK:
        return True
    want = _dev_key()
    got = request.cookies.get(DEV_COOKIE, "")
    return bool(want) and bool(got) and secrets.compare_digest(got, want)


@app.middleware("http")
async def _gate(request: Request, call_next):
    author = is_author(request)
    # engine uses this for one thing: refusing to answer a stranger on the author's Claude
    # subscription, which is licensed to its holder and not to a website's visitors.
    engine.set_local_request(author)
    path = request.url.path
    if (path.startswith("/api/") and path not in OPEN_PATHS
            and not path.startswith(OPEN_PREFIXES) and not author):
        return JSONResponse(
            {"error": "not unlocked",
             "detail": "You can browse this library — what is on the shelf, the tables and "
                       "the budget are open. Asking a question, uploading, deleting and "
                       "running SQL are the author's, because each one spends money or "
                       "changes what is here. Visit /api/unlock?k=<key> once in this "
                       "browser if that is you."},
            status_code=403)
    return await call_next(request)


@app.get("/api/unlock")
def unlock(request: Request, k: str = "") -> JSONResponse:
    """Set the author cookie for this browser. The cookie's value is the key."""
    want = _dev_key()
    if not want or not k or not secrets.compare_digest(k, want):
        # Identical whether the key is wrong or unset: a probe learns nothing either way.
        return JSONResponse({"ok": False}, status_code=403)
    r = JSONResponse({"ok": True, "answer_provider": os.environ.get("ANSWER_PROVIDER", ""),
                      "cli": engine.cli_available()})
    r.set_cookie(DEV_COOKIE, want, max_age=60 * 60 * 24 * 180, httponly=True,
                 samesite="lax", secure=True, path="/")
    return r


@app.get("/api/lock")
def lock() -> JSONResponse:
    r = JSONResponse({"ok": True})
    r.delete_cookie(DEV_COOKIE, path="/")
    return r
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
index = store.Index()


def ingest_file(con, path: Path, title: str, kind: str, note: str) -> int:
    chunks = extract.extract(path)
    vecs = engine.embed_passages([c["text"] for c in chunks])
    # INSERT OR REPLACE gives the row a new id, so re-uploading a filename orphans the
    # chunks of the previous version. They survive in the embedding matrix, get
    # retrieved, and then fail to join back to any document.
    con.execute("DELETE FROM chunks WHERE doc_id IN (SELECT id FROM docs WHERE filename = ?)",
                (path.name,))
    # Detected from the document's own text, not from its filename or title: a
    # regulation named in English can be written entirely in Indonesian.
    lang = engine.language_of(" ".join(c["text"] for c in chunks[:12]))
    cur = con.execute(
        "INSERT OR REPLACE INTO docs (title, filename, kind, note, added_at, lang) "
        "VALUES (?,?,?,?,?,?)",
        (title, path.name, kind, note, datetime.date.today().isoformat(), lang))
    doc_id = cur.lastrowid
    for c, v in zip(chunks, vecs):
        con.execute("INSERT INTO chunks (doc_id, page, pasal, heading, text, embedding) "
                    "VALUES (?,?,?,?,?,?)",
                    (doc_id, c["page"], c["pasal"], c["heading"], c["text"], v.tobytes()))
    con.commit()
    return len(chunks)


# The sample database that ships with the corpus. Connections are held in memory for
# the life of the process — right for a real credential a visitor typed, wrong for the
# demo fixture, which would vanish on every restart and take the "1 DATABASE" card with
# it. Reconnected at startup so the shelf looks the same after a deploy as before one.
SAMPLE_DB = Path(__file__).resolve().parents[1] / "corpus" / "samples" / "hr-demo.sqlite"


def _connect_sample_db() -> None:
    if not SAMPLE_DB.is_file():
        return
    try:
        if any(c.get("alias") == "hr_demo" for c in tables.list_connections()):
            return
        info = tables.connect_database("sqlite", "hr_demo",
                                       {"database": str(SAMPLE_DB)})
        print(f"[startup] sample database attached: {info.get('n_tables')} table(s)")
    except Exception as exc:                            # noqa: BLE001
        # A missing or unreadable fixture is not a reason to refuse to start.
        print(f"[startup] sample database not attached: {exc}")


@app.on_event("startup")
def startup() -> None:
    _connect_sample_db()
    con0 = store.connect()
    dropped = con0.execute(
        "DELETE FROM chunks WHERE doc_id NOT IN (SELECT id FROM docs)").rowcount
    if dropped:
        con0.commit()
        print(f"[startup] removed {dropped} orphaned chunk(s) with no document")
    con0.close()
    con = store.connect()
    try:                                 # a store written before content hashes existed
        con.execute("ALTER TABLE docs ADD COLUMN sha TEXT")
    except sqlite3.OperationalError:
        pass

    # Indexing used to run only when the docs table was entirely empty, so a bundled
    # file that was replaced on disk — or removed from the index — was never picked up
    # again. That is how a mislabelled regulation survived: the corpus changed and the
    # index did not. Each bundled file is now checked by content hash on every start.
    # Bundled tables go down the query path, not the index — a spreadsheet in a vector
    # store answers arithmetic by guessing. Loading one by default means the SQL side of
    # the demo has something to be asked about before anyone uploads a file.
    for path in sorted((CORPUS / "tables").glob("*")):
        if path.suffix.lower() not in TABLE_SUFFIXES:
            continue
        try:
            info = tables.ingest_table(path, TABLE_META.get(path.name, path.stem))
            print(f"[api]   table {path.name}: {info['rows']} rows, "
                  f"{len(info['columns'])} columns")
        except Exception as e:                       # noqa: BLE001 — a bad bundle must not
            print(f"[api]   table {path.name} skipped: {e}")   # stop the service starting

    for sub in ("regulations", "company"):
        for path in sorted((CORPUS / sub).glob("*")):
            if path.name not in DOC_META:
                continue
            sha = hashlib.sha256(path.read_bytes()).hexdigest()
            row = con.execute("SELECT sha FROM docs WHERE filename = ?", (path.name,)).fetchone()
            if row and row["sha"] == sha:
                continue
            title, kind, note = DOC_META[path.name]
            n = ingest_file(con, path, title, kind, note)
            con.execute("UPDATE docs SET sha = ? WHERE filename = ?", (sha, path.name))
            con.commit()
            print(f"[api]   {'re-' if row else ''}indexed {path.name}: {n} chunks")
    reembed_if_needed(con)
    index.load(con, engine.embed_dim())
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


@app.get("/api/doc/{doc_id}")
def api_doc(doc_id: int, offset: int = 0, limit: int = 40):
    """One document, readable end to end.

    THE PAGE PROMISED THIS AND NOTHING SERVED IT. The visitor notice said "you can
    browse this library, open any document and read every citation" — and there was no
    endpoint behind the middle clause, so the only way to see a document's text was to
    ask a question that happened to cite it. A library you cannot open is a list.

    Paged, because UU 27/2022 is 446 chunks and PP 71/2019 is 913: sending a whole
    regulation to render at once is a slow page and a large response for a reader who
    wanted the first screen.
    """
    con = store.connect()
    doc = con.execute("SELECT id, title, kind, note, added_at, filename, lang "
                      "FROM docs WHERE id = ?", (doc_id,)).fetchone()
    if not doc:
        con.close()
        return JSONResponse({"error": "no such document"}, status_code=404)
    total = con.execute("SELECT count(*) AS n FROM chunks WHERE doc_id = ?",
                        (doc_id,)).fetchone()["n"]
    rows = con.execute(
        "SELECT id, page, pasal, heading, text FROM chunks WHERE doc_id = ? "
        "ORDER BY id LIMIT ? OFFSET ?",
        (doc_id, max(1, min(limit, 200)), max(0, offset))).fetchall()
    con.close()
    note = (doc["note"] or "")
    return {**dict(doc), "status": engine.doc_status(note),
            "chunks": [dict(r) for r in rows],
            "total_chunks": total, "offset": max(0, offset),
            "returned": len(rows)}


@app.get("/api/table/{name}")
def api_table(name: str, limit: int = 25):
    """The first rows of one table, so a spreadsheet can be looked at.

    THE READER OPENED DOCUMENTS AND NOT SPREADSHEETS. /api/doc reads the docs table,
    and a CSV or an Excel file is not in it — it lives in DuckDB — so the library's
    CSV and XLSX cards were the only ones that did nothing when clicked. A shelf where
    two of five source types cannot be opened is not a library.

    The name is checked against the registered tables rather than interpolated on
    trust, and the query goes through run_sql like every other one, so the read-only
    refusal applies here too.
    """
    known = {t["table"]: t for t in tables.list_tables() + tables.connected_tables()}
    t = known.get(name)
    if not t:
        return JSONResponse({"error": f"no table named {name!r}"}, status_code=404)
    try:
        # A live table's name is alias-qualified — hr_demo.karyawan — and quoting the
        # whole thing as one identifier looks for a table literally called that. Quote
        # each part instead. The name was matched against the registered tables above,
        # so nothing unvetted reaches here.
        ref = ".".join(f'"{part}"' for part in name.split("."))
        got = tables.run_sql(f"SELECT * FROM {ref} LIMIT {max(1, min(limit, 200))}")
    except tables.SqlRefused as e:
        return JSONResponse({"error": str(e)}, status_code=400)
    # NOT **got: run_sql returns its own "columns" as bare names, which overwrote the
    # typed column list this endpoint exists to send. Two different meanings, one key.
    return {"table": name, "title": t.get("title"), "rows_total": t.get("rows"),
            # list_tables() carries the schema; what the columns MEAN is kept
            # separately, and reading it off the wrong object returned {} in silence.
            "columns": t.get("columns"),
            "described": tables.glossary(name).get(name, {}),
            "source": t.get("source"), "added_at": t.get("added_at"),
            "examples": t.get("examples") or [],
            "rows": got.get("rows") or [], "truncated": got.get("truncated")}


TABLE_SUFFIXES = (".csv", ".xlsx", ".xlsm")
PROSE_SUFFIXES = (".pdf", ".docx", ".md", ".txt")


@app.post("/api/upload")
async def upload(request: Request, file: UploadFile,
                 descriptions: str = Form(default="")):
    who = _caller(request)
    suffix = Path(file.filename).suffix.lower()
    if suffix not in PROSE_SUFFIXES + TABLE_SUFFIXES:
        return {"ok": False, "error": "Accepted: PDF, Word (.docx), Markdown, text, CSV, Excel (.xlsx). The old binary .doc is not readable — save it as .docx."}
    body = await file.read()
    try:
        check_upload(len(body), file.filename, who)
    except UploadTooLarge as e:
        # Nothing was written and nothing was embedded, so nothing has to be undone.
        return {"ok": False, "error": str(e), "quota": upload_usage(who)}
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(body)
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
        record_upload(file.filename, "table", len(body), 0, who)
        return {"ok": True, "as": "table", "title": title, "table": info["table"],
                "rows": info["rows"], "columns": info["columns"],
                "issues": info.get("issues", []), "quota": upload_usage(who)}

    # The passage count is the real cost driver, and it is only known after
    # extraction — so it is checked there, before a single vector is bought.
    n_would = len(extract.extract(path))
    if n_would > UPLOAD_MAX_CHUNKS:
        return {"ok": False, "quota": upload_usage(who), "error":
                f"{file.filename} splits into {n_would:,} passages and the limit is "
                f"{UPLOAD_MAX_CHUNKS:,}. Each one is embedded and billed, so a document "
                f"this long is charged like a small library. Upload the relevant part."}
    # A stranger's upload is billed against the upload allowance, not against the
    # uncapped indexing purpose that exists for the owner's own corpus.
    engine.set_embed_purpose(budget.UPLOAD_PURPOSE if not is_author(request) else "embed")
    con = store.connect()
    n = ingest_file(con, path, title, "uploaded", "Uploaded in this session")
    index.load(con, engine.embed_dim())
    record_upload(file.filename, "document", len(body), n, who)
    issues = []
    if n == 0:
        # Accepted, indexed nothing, and would silently never be retrieved. Better to
        # say so than to let it sit in the library looking searchable.
        issues.append({
            "level": "needs_context", "code": "nothing_indexed",
            "message": f"Nothing searchable was found in {file.filename!r}. Every passage was "
                       f"shorter than the {extract.MIN_CHUNK}-character minimum, or the file "
                       f"carries no extractable text at all — a scanned PDF with no text layer "
                       f"does this. It is in the library but no answer will ever cite it."})
    if extract.opaque_filename(title):
        chunks = con.execute(
            "SELECT c.heading, c.text FROM chunks c JOIN docs d ON d.id = c.doc_id "
            "WHERE d.filename = ? ORDER BY c.id LIMIT 12", (file.filename,)).fetchall()
        rows = [dict(r) for r in chunks]
        if not rows:                     # nothing was indexed, so read the file itself
            rows = extract.raw_head(path)
        suggestion = extract.suggest_title(rows, title)
        issues.append({
            "level": "needs_context", "code": "opaque_filename",
            "fields": [{"name": "title", "label": "document title",
                        "value": suggestion if suggestion != title else ""}],
            "message": f"{file.filename!r} does not say what this document is, and the name is "
                       f"how it will be cited and found later."
                       + (f" Its own first heading reads {suggestion!r} — use that, or write "
                          f"something better." if suggestion != title else
                          " Give it a title that will still make sense in six months.")})
    con.close()
    return {"ok": True, "as": "document", "chunks": n, "title": title,
            "filename": file.filename, "issues": issues}


@app.post("/api/retitle")
def api_retitle(body: dict):
    """Rename a source. The title is the handle for citing and deleting it, so a
    document called 'Document1' is a management problem, not a cosmetic one."""
    name, title = (body.get("name") or "").strip(), (body.get("title") or "").strip()
    if not name or not title:
        return {"ok": False, "error": "both the current name and a new title are required"}
    con = store.connect()
    row = con.execute("SELECT id FROM docs WHERE filename = ? OR title = ?",
                      (name, name)).fetchone()
    if row:
        con.execute("UPDATE docs SET title = ? WHERE id = ?", (title[:160], row["id"]))
        con.commit(); con.close()
        return {"ok": True, "kind": "document", "title": title[:160]}
    con.close()
    if tables.retitle(name, title):
        return {"ok": True, "kind": "table", "title": title[:160]}
    return {"ok": False, "error": f"nothing named {name!r}"}


@app.get("/api/tables")
def api_tables():
    out = tables.list_tables()
    gloss = tables.glossary()
    for t in out:
        t["examples"] = tables.examples(t)
        t["described"] = gloss.get(t["table"], {})
        t["needs_description"] = tables.undescribed(t)
    return out


@app.post("/api/source/delete")
def api_delete(body: dict):
    """Remove one source completely. A stale document that cannot be deleted is a
    liability, not a feature — a revoked policy answering questions is worse than
    having never indexed it."""
    kind, name = body.get("kind", ""), (body.get("name") or "").strip()
    if not name:
        return {"ok": False, "error": "nothing named to delete"}
    if kind == "table":
        return {"ok": tables.drop_table(name), "kind": kind, "name": name}
    if kind == "database":
        return {"ok": tables.disconnect_database(name), "kind": kind, "name": name}
    con = store.connect()
    row = con.execute("SELECT id, title FROM docs WHERE filename = ? OR title = ?",
                      (name, name)).fetchone()
    if not row:
        con.close()
        return {"ok": False, "error": f"no document named {name!r}"}
    con.execute("DELETE FROM chunks WHERE doc_id = ?", (row["id"],))
    con.execute("DELETE FROM docs WHERE id = ?", (row["id"],))
    con.commit()
    index.load(con, engine.embed_dim())                      # the embedding matrix must forget it too
    con.close()
    return {"ok": True, "kind": "document", "name": row["title"]}


def ask_state() -> dict:
    """Whether a question can be answered at all, and if not, why — in one place.

    TWO WALLS, ONE ANSWER. A question needs an embedding to retrieve with and a model to
    answer with, so it fails for two unrelated reasons: the session budget is spent, or the
    embedder has no credit. The interface should not have to know that; it should ask one
    question — can I ask? — and be told what to say when the answer is no.

    Open to everyone on purpose. A visitor who cannot ask should still see WHY the box is
    grey rather than a box that swallows their question and returns nothing.
    """
    spend = budget.spent()
    emb = engine.embedder_state()
    ans = engine.answerer_state()
    if not ans.get("ok"):
        return {
            "ask_ok": False, "blocked": "answerer",
            "reason": "The model that writes answers is not reachable right now. Retrieval "
                      "and the library are unaffected — this is the answering step only.",
            "detail": ans.get("detail") or ans.get("reason") or "",
            "retry_in_s": ans.get("retry_in_s", 0),
            "budget": spend, "embedder": emb, "answerer": ans,
        }
    if not emb.get("ok"):
        return {
            "ask_ok": False, "blocked": "embedder",
            "reason": "The embedder has no credit, so questions cannot be retrieved for. "
                      "Browsing the library still works.",
            "detail": emb.get("detail") or emb.get("reason") or "",
            "retry_in_s": emb.get("retry_in_s", 0),
            "budget": spend, "embedder": emb, "answerer": ans,
        }
    # Enforced on the count of ALL answers, not of billed ones: a subscription answer
    # spends the session limit and this machine's afternoon just as an API answer does.
    if spend.get("remaining_usd", 0) <= 0 or spend.get("remaining_answers", 0) <= 0:
        out_of = ("money" if spend.get("remaining_usd", 0) <= 0 else "answers")
        return {
            "ask_ok": False, "blocked": "budget",
            "reason": ("This demo has spent its budget for the day. Browsing the library "
                       "still works, and the meter below says what went where."
                       if out_of == "money" else
                       "This demo has answered as many questions as it allows in a day. "
                       "Browsing the library still works."),
            "detail": (f"${spend.get('used_usd', 0):.4f} of ${spend.get('cap_usd', 0):.2f}"
                       if out_of == "money" else
                       f"{spend.get('answers', 0)} of {spend.get('call_cap', 0)} answers"),
            "retry_in_s": 0,
            "budget": spend, "embedder": emb, "answerer": ans,
        }
    return {"ask_ok": True, "blocked": None, "reason": "", "detail": "",
            "retry_in_s": 0, "budget": spend, "embedder": emb, "answerer": ans}


@app.get("/api/quota")
def api_quota(request: Request):
    # `authorized` is what the page needs to stop offering a visitor things they cannot
    # do. The server has always refused them — every path outside OPEN_PATHS requires
    # this cookie — but the page rendered upload, connect, rename, delete and a live ask
    # box to everyone, so the refusal arrived only after the click. Telling the page up
    # front is the difference between a demo that explains itself and one that looks
    # broken to every visitor who is not its author.
    return {**upload_usage(), **ask_state(), "authorized": is_author(request)}


@app.get("/api/budget")
def api_budget():
    return budget.spent()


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
            {"id": r["id"],          # so the page can open the document itself
             "title": r["title"], "filename": r["filename"], "kind": r["kind"],
             "note": r["note"], "added_at": r["added_at"], "chunks": r["chunks"]})
    tabs = tables.list_tables()
    for t in tabs:
        ext = Path(t["source"]).suffix.lower().lstrip(".") or "csv"
        by_type.setdefault(ext, []).append(
            {"table": t["table"],    # the name /api/table/{name} is keyed on
             "title": t["title"], "filename": t["source"], "kind": "table",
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



def uploaded_by(caller: str, source: str) -> bool:
    """Did THIS visitor upload the file behind this table?

    Descriptions are not decoration: the SQL writer reads them, so a wrong one produces
    a wrong query with a confident answer on top of it. Opening /api/describe to
    everyone would therefore let any visitor change what the shipped travel-claims
    columns mean, and change them for every other reader at once.

    So a visitor may describe a table they uploaded and no other. The uploads table
    records who, which is why the ip column went in with the per-visitor allowance.
    """
    if not caller or not source:
        return False
    con = store.connect()
    try:
        row = con.execute(
            "SELECT 1 FROM uploads WHERE filename = ? AND ip = ? LIMIT 1",
            (source, caller)).fetchone()
    finally:
        con.close()
    return bool(row)


@app.post("/api/describe")
def api_describe(request: Request, body: dict):
    """Record what the owner says each column holds. A header that exists is not the
    same as a header that means something.

    OPEN TO A VISITOR FOR THEIR OWN UPLOAD, because the alternative was a dead end:
    uploading a spreadsheet exported from Excel — headers 'Unnamed: 2', 'A', 'B' — puts
    it straight into needs_context, where it cannot be asked about until someone says
    what the columns hold, and that endpoint was the author's. A visitor could add a
    table and then be refused every question about it, with no way forward.
    """
    table = body.get("table", "")
    if not is_author(request):
        src = next((t.get("source") for t in tables.list_tables()
                    if t.get("table") == table), None)
        if not uploaded_by(_caller(request), src or ""):
            return JSONResponse(
                {"ok": False, "error": "not yours to describe",
                 "detail": "You can describe the columns of a table you uploaded "
                           "yourself. This one came with the demo or belongs to another "
                           "visitor, and what a column means decides the SQL every "
                           "reader gets."},
                status_code=403)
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


def _search_merged(question: str, k: int) -> dict[int, float]:
    """Chunk scores for the question.

    Translating the query into the corpus language used to happen here, and had to:
    with multilingual-e5 an English question against Indonesian documents scored so
    badly that answerable and unanswerable questions inverted, and no threshold could
    separate them. The hosted embedder does not have that problem — English scores run
    about 0.07 lower than Indonesian but keep the same ordering — so the extra call is
    gone. Language still matters, but to the floor and the answer language, not here.
    """
    scores: dict[int, float] = {}
    for cid, sc in index.search(engine.embed_query(question), k=k):
        scores[cid] = max(scores.get(cid, 0.0), sc)
    return scores


def reembed_if_needed(con) -> None:
    """Rebuild every stored vector when the embedder has changed.

    Switching embedder changes the dimension, so the old vectors are not merely stale —
    they cannot be compared with a new query at all. Doing this at startup means one
    slow boot after a switch rather than a service answering from an index it cannot
    search. Progress is logged, because this takes minutes and a silent pause looks
    like a hang. A failure part-way leaves the signature alone, so the next boot
    resumes instead of declaring success.
    """
    current = engine.HOSTED_EMBED_MODEL if engine.EMBED_PROVIDER == "gemini" \
        else engine.EMBED_MODEL
    want = f"{engine.EMBED_PROVIDER}:{current}:{engine.embed_dim()}"
    have = store.get_meta(con, "embed_signature")
    rows = con.execute("SELECT id, text FROM chunks ORDER BY id").fetchall()
    if not rows:
        return
    if have == want:
        return
    if not have:
        # First run against a database written before signatures existed. Only accept
        # the vectors if they are the right width; otherwise they must be rebuilt.
        width = len(rows and con.execute(
            "SELECT embedding FROM chunks WHERE embedding IS NOT NULL LIMIT 1"
        ).fetchone()["embedding"]) // 4
        if width == engine.embed_dim():
            store.set_meta(con, "embed_signature", want)
            return
    print(f"[api] embedder changed: {have or 'unrecorded'} -> {want}", flush=True)
    print(f"[api] re-embedding {len(rows):,} chunk(s)", flush=True)
    step = 100
    for i in range(0, len(rows), step):
        part = rows[i:i + step]
        try:
            vecs = engine.embed_passages([r["text"] for r in part])
        except Exception as exc:  # noqa: BLE001
            print(f"[api] re-embedding stopped at {i}: {type(exc).__name__}: {exc}",
                  flush=True)
            return
        if len(vecs) != len(part):
            print(f"[api] embedder returned {len(vecs)} vectors for {len(part)} chunks — "
                  f"stopping rather than storing a partial index", flush=True)
            return
        for r, v in zip(part, vecs):
            con.execute("UPDATE chunks SET embedding = ? WHERE id = ?",
                        (v.astype("float32").tobytes(), r["id"]))
        con.commit()
        print(f"[api]   {min(i + step, len(rows)):,}/{len(rows):,}", flush=True)
    store.set_meta(con, "embed_signature", want)
    print(f"[api] re-embedded with {want}", flush=True)


def _retrieve(question: str, k: int = 8) -> list[dict]:
    """Passages for a question, ranked. One embedding, plus one short translation call
    when the question is not in the corpus's language."""
    con = store.connect()
    hits = []
    for chunk_id, score in sorted(_search_merged(question, k).items(),
                                  key=lambda kv: -kv[1])[:k]:
        r = con.execute("""
            SELECT c.id, c.page, c.pasal, c.heading, c.text, d.title, d.note, d.kind
            FROM chunks c JOIN docs d ON d.id = c.doc_id WHERE c.id = ?""",
            (chunk_id,)).fetchone()
        if r is None:
            continue                 # an orphan: indexed, but its document is gone
        hits.append({"chunk_id": r["id"], "doc_title": r["title"], "doc_note": r["note"],
                     "kind": r["kind"], "page": r["page"], "pasal": r["pasal"],
                     "heading": r["heading"], "text": r["text"], "score": round(score, 3),
                     "status": engine.doc_status(r["note"])})
    con.close()
    return engine.rank_hits(hits)


def _rules_for(question: str) -> tuple[str, list[dict]]:
    """Policy passages to hand the query writer, and the hits behind them.

    Only passages that clear the retrieval floor and actually state a number are worth
    sending: a clause with no figure in it cannot supply a threshold, and padding the
    prompt with near-misses is how a limit from an unrelated policy gets applied.
    """
    hits = [h for h in _retrieve(question, k=5)
            if h["score"] >= engine.floor_for(question)]
    hits = [h for h in hits if re.search(r"\d[\d.,]{2,}", h["text"])][:3]
    if not hits:
        return "", []
    block = "\n\n".join(
        f"[{i + 1}] {h['doc_title']}"
        + (f" · {h['pasal']}" if h["pasal"] else "")
        + (f" · p.{h['page']}" if h["page"] else "")
        + f"\n{h['text'][:900]}"
        for i, h in enumerate(hits))
    return block, hits


def _rules_behind(sql: str, hits: list[dict]) -> list[dict]:
    """Which retrieved passages the query demonstrably drew on.

    The evidence is a figure: a literal in the query that appears in the passage and
    not in the table is a number the document supplied. Written forms differ —
    450.000 in a policy, 450000 in SQL — so both are compared stripped of separators.
    """
    lits = {m.replace(".", "").replace(",", "").lstrip("0")
            for m in re.findall(r"\d[\d.,]*", sql or "")}
    lits = {v for v in lits if len(v) >= 4}      # a year or a small integer proves nothing
    out = []
    for h in hits:
        nums = {m.replace(".", "").replace(",", "").lstrip("0")
                for m in re.findall(r"\d[\d.,]*", h["text"])}
        shared = lits & nums
        if shared:
            out.append({**h, "shared": sorted(shared)})
    return out


def _clause_for(text: str, shared: list[str]) -> str:
    """The one sentence in a passage that carries the figure the query used.

    A CITATION WITH NO QUOTE IS NOT A CITATION. This path used to attach the source
    title and nothing else, so a per-diem answer showed "SOURCES: 1 Employee Handbook"
    with no clause and no tick beside it — indistinguishable, to a reader, from a
    document the model had merely named. The figure that links the passage to the query
    is known here, so the sentence containing it is the quote, lifted verbatim.
    """
    for raw in re.split(r"(?<=[.!?])\s+|\n+", text or ""):
        digits = {m.replace(".", "").replace(",", "").lstrip("0")
                  for m in re.findall(r"\d[\d.,]*", raw)}
        if digits & set(shared):
            return " ".join(raw.split())[:400]
    return " ".join((text or "").split())[:400]



def _headline(result: dict, tbls: list[dict]) -> str:
    """The figure the question asked for, stated in words.

    WHY THE ANSWER DID NOT CONTAIN THE ANSWER. The model writes the SQL and its
    description in one call, BEFORE the query runs — so it cannot know the value, and
    "berapa total klaim perjalanan tahun 2026?" came back as "This returns the sum of
    all travel claim amounts recorded in klaim_perjalanan_2026" and no number. The table
    was rendered underneath, but the sentence a reader reads never held the answer.

    Only for a single row, which is what a "berapa" question produces. The unit comes
    from the column's recorded meaning rather than from a guess about its name: the
    description for total_klaim says "in rupiah", and that is evidence. A column nobody
    described gets its bare number.
    """
    rows = result.get("rows") or []
    cols = result.get("columns") or []
    if len(rows) != 1 or not cols:
        return ""
    gloss: dict[str, str] = {}
    for t in tbls:
        for col, txt in tables.glossary(t["table"]).get(t["table"], {}).items():
            gloss.setdefault(col, txt)
    out = []
    for name, val in zip(cols, rows[0]):
        if val is None:
            continue
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            out.append(f"{name}: {val}")
            continue
        whole = float(val) == int(val)
        # Indonesian separators, because the library and the questions are Indonesian.
        txt = (f"{int(val):,}".replace(",", ".") if whole
               else f"{val:,.2f}".replace(",", "~").replace(".", ",").replace("~", "."))
        # SQL RENAMES THINGS. The model writes SUM(total_klaim) AS total_klaim_2026, so
        # the alias is not the described column and the unit evidence was missed. A
        # described column whose name appears inside the alias is the same quantity.
        # Deliberately not the reverse, and not a guess from the word "klaim": a unit
        # this asserts has to come from something someone wrote down.
        unit_from = next((c for c, txt2 in gloss.items()
                          if "rupiah" in (txt2 or "").lower()
                          and (c == name or c in name)), None)
        if unit_from:
            txt = "Rp " + txt
        out.append(f"{name}: {txt}")
    return " · ".join(out)


def _answer_from_tables(question: str, t0: float) -> dict | None:
    """Try the query path. Returns None if it is not the right path for this question."""
    # A CONNECTED DATABASE IS A SOURCE, NOT AN ORNAMENT. list_tables() is the catalogue
    # of ingested files; the tables inside an attached database are elsewhere, so this
    # path had never heard of them and could not write SQL against a database the owner
    # had deliberately connected.
    tbls = tables.list_tables() + tables.connected_tables()
    if not tbls:
        return None

    # A table whose columns have no stated meaning is not answered from. Guessing that
    # "B" means revenue and summing it is exactly the confident-wrong-number this path
    # exists to avoid, so ask instead.
    # what a question would have to mention for a table to be the right target
    vocab = [t["table"] for t in tbls] + [t["title"] for t in tbls] + \
            [c["name"] for t in tbls for c in t["columns"]] + \
            [w for t in tbls for v in tables.glossary(t["table"]).get(t["table"], {}).values()
             for w in re.findall(r"[a-zA-Z]{4,}", v)]

    pending = [t for t in tbls if not t.get("live") and tables.needs_context(t)]
    if pending and len(pending) == len(tbls) and engine.looks_tabular(question, vocab):
        return {"mode": "table · needs context",
                "answer": "I can query these tables, but not yet answer this: some columns "
                          "have no stated meaning, and a total computed from a column I had "
                          "to guess about would look exactly like a correct one. Tell me what "
                          "they hold and ask again.",
                "citations": [], "tables": pending,
                "latency_s": round(time.time() - t0, 2)}
    tbls = [t for t in tbls if tables.askable(t)] or tbls

    # Asking the model to write SQL for a question that is plainly about a policy
    # document costs a call, returns null, and then the question goes to the documents
    # anyway. Every prose question was paying that toll: two provider calls where one
    # was needed, which on a tier allowing fifteen requests a minute halves how many
    # questions can be asked. The cheap router decides whether the call is worth making.
    if not engine.looks_tabular(question, vocab):
        return None

    rules, rule_hits = _rules_for(question)
    try:
        written = engine.write_sql(
            question, tables.schema_text(only=[t["table"] for t in tbls]), rules)
    except engine.ProviderBusy as e:
        return {"mode": "declined · provider rate limit", "answer": str(e),
                "citations": [], "tables": tbls,
                "retry_after": getattr(e, "retry_after", 0),
                "examples": [ex for t in tbls for ex in tables.examples(t)],
                "latency_s": round(time.time() - t0, 2)}
    except budget.BudgetExceeded as e:
        return {"mode": "declined · session budget reached", "answer": str(e),
                "citations": [], "tables": tbls, "budget": budget.spent(),
                "examples": [ex for t in tbls for ex in tables.examples(t)],
                "latency_s": round(time.time() - t0, 2)}
    if not written["provider"]:
        # No model key. Rather than pretend, hand back the schema and a set of real
        # queries the reader can run — the feature stays demonstrable and honest.
        if not engine.looks_tabular(question, vocab):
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
        return {"mode": "table", "engine": written["provider"],
                "answer": f"I wrote a query for that but it was refused: {e}",
                "sql": written["sql"], "citations": [],
                "latency_s": round(time.time() - t0, 2)}
    # A query built on a documented threshold is only checkable if the clause travels
    # with it, so the passages that shaped the SQL are cited like any other source.
    # Which passages those are is decided by looking at the query, not by asking the
    # model: it applied the tiered ceiling correctly here and still left rule_used
    # empty, and a citation that depends on a model remembering to declare something
    # is missing exactly when the answer most needs it.
    # Verified by construction, and honestly so: the clause is lifted out of the passage
    # rather than written by the model, so there is nothing for the model to have got
    # wrong. `kind` lets the page say what this is — the rule the query applied, not a
    # passage the answer was read out of.
    cites = [{"n": i + 1, "chunk_id": h["chunk_id"], "kind": "rule",
              "quote": _clause_for(h.get("text", ""), h.get("shared", [])),
              "verified": True, "source": h}
             for i, h in enumerate(_rules_behind(written["sql"], rule_hits))]
    head = _headline(result, tbls)
    reading = written["reading"]
    return {"mode": "table", "engine": written["provider"],
            "answer": (f"**{head}**\n\n{reading}" if head else reading),
            "headline": head, "citations": cites,
            "rule_used": written.get("rule_used", ""),
            "table": result, "source_tables": [t["table"] for t in tbls],
            "latency_s": round(time.time() - t0, 2)}


@app.post("/api/ask")
def ask(body: dict):
    t0 = time.time()
    question = body.get("question", "").strip()
    # AN EMPTY QUESTION USED TO REACH THE EMBEDDER, which rejected it 400, which was
    # filed as "the provider refused" and shut the service for five minutes with a
    # notice telling readers the embedder had no credit. Every response on this path
    # carries mode and latency_s because the page renders both unconditionally, and a
    # reply missing them rendered as " · undefineds".
    if not question:
        return {"mode": "declined · empty question",
                "answer": "There is no question here to answer. Type one and ask again.",
                "citations": [], "latency_s": round(time.time() - t0, 2)}
    # Arithmetic over rows is not a retrieval problem, so tabular questions go to SQL
    # first. Prose retrieval stays the default and the fallback.
    if body.get("prefer") != "documents":
        # The SQL path retrieves too — it looks for the policy clause behind a threshold
        # — so it can hit the same two embedding failures as prose retrieval below.
        try:
            via_table = _answer_from_tables(question, t0)
        except engine.EmbedRequestInvalid as e:
            return {"mode": "declined · could not read that question",
                    "answer": f"That question could not be prepared for search: {e}",
                    "citations": [], "latency_s": round(time.time() - t0, 2)}
        except engine.EmbedderUnavailable as e:
            return {"mode": "declined · embedder unavailable", "answer": str(e),
                    "citations": [], "latency_s": round(time.time() - t0, 2)}
        if via_table:
            return via_table
    # RETRIEVAL EMBEDS, AND EMBEDDING CAN FAIL. Both walls were caught around the
    # answering call further down and nowhere around this one, so an embedder that was
    # refusing turned into an uncaught exception and a 500 — which the page rendered as
    # " · undefineds", since it prints mode and latency for every reply it receives.
    try:
        hits = _retrieve(question)
    except engine.EmbedRequestInvalid as e:
        return {"mode": "declined · could not read that question",
                "answer": f"That question could not be prepared for search: {e}",
                "citations": [], "latency_s": round(time.time() - t0, 2)}
    except engine.EmbedderUnavailable as e:
        return {"mode": "declined · embedder unavailable", "answer": str(e),
                "citations": [], "latency_s": round(time.time() - t0, 2)}

    # Nothing retrieved well enough to answer from. Most invention happens here — a
    # model given thin context fills the gap rather than declining.
    best = max((h["score"] for h in hits), default=0.0)
    floor = engine.floor_for(question)
    if best < floor:
        return {"mode": "declined · below retrieval floor",
                "answer": "Nothing in these documents is close enough to that question for me "
                          "to answer from. The nearest passage scored "
                          f"{best:.2f} against a floor of {floor:.2f}. "
                          "Rather than answer from weak context, here is what came closest — "
                          "judge for yourself whether it is relevant.",
                "citations": [], "nearest": [
                    {"doc_title": h["doc_title"], "score": h["score"],
                     "pasal": h["pasal"], "page": h["page"],
                     "text": h["text"][:240]} for h in hits[:3]],
                "best_score": round(best, 3), "floor": round(floor, 3),
                "latency_s": round(time.time() - t0, 2)}

    try:
        result = engine.answer(question, hits)
    except engine.EmbedRequestInvalid as e:
        # One bad request, not a wall: nothing is disabled and the next caller is fine.
        return {"mode": "declined · could not read that question",
                "answer": f"That question could not be prepared for search: {e}",
                "citations": [], "latency_s": round(time.time() - t0, 2)}
    except engine.AnswererUnavailable as e:
        # Retrieval worked and cost nothing, so the passages are still worth showing.
        return {"mode": "declined · answerer unavailable", "answer": str(e),
                "citations": [{"n": i + 1, "chunk_id": h["chunk_id"], "quote": "",
                               "verified": False, "source": h}
                              for i, h in enumerate(hits[:4])],
                "ask_state": ask_state(), "best_score": round(best, 3),
                "latency_s": round(time.time() - t0, 2)}
    except engine.EmbedderUnavailable as e:
        # Nothing was retrieved and nothing can be: the question never reached a model.
        return {"mode": "declined · embedder unavailable", "answer": str(e),
                "citations": [], "ask_state": ask_state(),
                "latency_s": round(time.time() - t0, 2)}
    except engine.ProviderBusy as e:
        # Retrieval already succeeded and cost nothing, so show where the answer lives.
        return {"mode": "declined · provider rate limit", "answer": str(e),
                "citations": [{"n": i + 1, "chunk_id": h["chunk_id"], "quote": "",
                               "verified": False, "source": h}
                              for i, h in enumerate(hits[:4])],
                "retry_after": getattr(e, "retry_after", 0),
                "best_score": round(best, 3),
                "latency_s": round(time.time() - t0, 2)}
    except budget.BudgetExceeded as e:
        # The ceiling is reached, but retrieval cost nothing and still has value:
        # show where the answer lives rather than returning an error page.
        return {"mode": "declined · session budget reached", "answer": str(e),
                "citations": [{"n": i + 1, "chunk_id": h["chunk_id"], "quote": "",
                               "verified": False, "source": h}
                              for i, h in enumerate(hits[:4])],
                "budget": budget.spent(), "best_score": round(best, 3),
                "latency_s": round(time.time() - t0, 2)}
    # The reading, not the score, is the decision. A question about a policy this
    # library does not hold can still retrieve confidently — "what is the penalty for
    # breaching the procurement policy?" scored 0.723 against a corpus that contains no
    # procurement document at all — and no threshold can catch that, because those
    # passages really are about sanctions, just not the ones asked about.
    # A REPLY WE COULD NOT READ IS NOT A STATEMENT ABOUT THE LIBRARY. The engine returns
    # relevant=False both when the model judged these documents irrelevant and when its
    # output could not be parsed at all — and this branch told the reader the second was
    # the first. "Is remote work allowed?" came back "not answerable from these
    # documents" from a library whose SK Direksi 03/2026 answers it plainly, and the raw
    # text that would have explained why was dropped on the way out.
    if str(result.get("mode", "")).startswith("declined · unverifiable"):
        return {**result, "citations": [],
                "nearest": [{"doc_title": h["doc_title"], "score": h["score"],
                             "pasal": h["pasal"], "page": h["page"],
                             "text": h["text"][:240]} for h in hits[:3]],
                "best_score": round(best, 3),
                "latency_s": round(time.time() - t0, 2)}
    if not result.get("relevant", True):
        return {"mode": "declined · not answerable from these documents",
                "answer": result.get("answer") or
                          "These documents do not cover what you asked about.",
                "citations": [], "assessed_by": "model",
                "nearest": [{"doc_title": h["doc_title"], "score": h["score"],
                             "pasal": h["pasal"], "page": h["page"],
                             "text": h["text"][:240]} for h in hits[:3]],
                "best_score": round(best, 3), "floor": round(floor, 3),
                "latency_s": round(time.time() - t0, 2)}

    sources = {h["chunk_id"]: h for h in hits}
    for c in result["citations"]:
        c["source"] = sources.get(c["chunk_id"])

    # Numbers are where an unsourced claim costs most, so they are checked against the
    # passages rather than trusted.
    unsupported = engine.unsupported_numbers(result.get("answer", ""), hits)
    if unsupported:
        result["unsupported_numbers"] = unsupported

    # A revoked document answering as though current is a correctness failure even when
    # every quote is real, and it is the failure a large library makes inevitable.
    cited_status = [(c["source"]["doc_title"], c["source"]["status"])
                    for c in result["citations"]
                    if c.get("source") and c["source"]["status"] != "current"]
    if cited_status:
        result["stale_sources"] = [{"doc_title": t, "status": st} for t, st in
                                   dict.fromkeys(cited_status)]
    result["best_score"] = round(best, 3)
    result["budget"] = budget.spent()
    result["latency_s"] = round(time.time() - t0, 2)
    return result
