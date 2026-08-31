"""Document extraction with locators.

PDFs (regulations): per-page text via PyMuPDF, tracking the current `Pasal N`
so every chunk carries a legal anchor — citations land on pasal + page, not
just a file. Markdown (company docs): split on headings; the heading is the
locator. Chunks ~900 chars with sentence-boundary breaks and 150-char overlap.
"""

from __future__ import annotations

import re
from pathlib import Path

CHUNK = 900
OVERLAP = 150
MIN_CHUNK = 40
PASAL_RE = re.compile(r"^\s*Pasal\s+(\d+[A-Z]?)\s*$", re.MULTILINE)


def _split(text: str) -> list[str]:
    text = re.sub(r"[ \t]+", " ", text).strip()
    if len(text) <= CHUNK:
        return [text] if text else []
    parts, start = [], 0
    while start < len(text):
        end = min(start + CHUNK, len(text))
        if end < len(text):
            dot = text.rfind(". ", start + CHUNK // 2, end)
            if dot != -1:
                end = dot + 1
        parts.append(text[start:end].strip())
        start = max(end - OVERLAP, start + 1)
    return [p for p in parts if p]


def extract_pdf(path: Path) -> list[dict]:
    import fitz

    chunks = []
    pasal = None
    with fitz.open(path) as doc:
        for pno, page in enumerate(doc, 1):
            text = page.get_text("text")
            # advance the pasal cursor through this page, chunking between anchors
            pos = 0
            for m in PASAL_RE.finditer(text):
                seg = text[pos:m.start()]
                for c in _split(seg):
                    chunks.append({"page": pno, "pasal": pasal, "heading": None, "text": c})
                pasal = f"Pasal {m.group(1)}"
                pos = m.start()
            for c in _split(text[pos:]):
                chunks.append({"page": pno, "pasal": pasal, "heading": None, "text": c})
    return chunks


def extract_md(path: Path) -> list[dict]:
    text = path.read_text()
    sections = re.split(r"(?m)^(#{1,3} .*)$", text)
    chunks = []
    heading = None
    for part in sections:
        if re.match(r"^#{1,3} ", part or ""):
            heading = part.lstrip("# ").strip()
            continue
        for c in _split(part or ""):
            chunks.append({"page": None, "pasal": None, "heading": heading, "text": c})
    return chunks


def _coalesce(chunks: list[dict], target: int = 700, min_len: int = MIN_CHUNK) -> list[dict]:
    """Merge adjacent fragments sharing a locator until they reach a useful
    size — BPK PDFs shred into per-line fragments otherwise — and drop
    header/page-number confetti."""
    out: list[dict] = []
    for c in chunks:
        prev = out[-1] if out else None
        if (prev and prev["page"] == c["page"] and prev["pasal"] == c["pasal"]
                and prev["heading"] == c["heading"] and len(prev["text"]) < target):
            prev["text"] += " " + c["text"]
        else:
            out.append(dict(c))
    return [c for c in out if len(c["text"]) >= min_len]


def extract_docx(path: Path) -> list[dict]:
    """Word documents: headings are the locator, the same as Markdown.

    Tables inside a document are flattened to pipe-separated lines. That is enough to
    retrieve and quote from, but it is not a queryable table — a spreadsheet of numbers
    belongs on the table path, not in here, and the caller is told so.
    """
    import docx

    doc = docx.Document(str(path))
    blocks: list[tuple[str, str]] = []          # (heading, text)
    heading = None
    buf: list[str] = []

    def flush():
        if buf:
            blocks.append((heading, "\n".join(buf)))
            buf.clear()

    for para in doc.paragraphs:
        text = (para.text or "").strip()
        style = (para.style.name if para.style is not None else "") or ""
        if style.lower().startswith("heading") and text:
            flush()
            heading = text
        elif text:
            buf.append(text)
    flush()

    for ti, table in enumerate(doc.tables, 1):
        rows = [" | ".join((c.text or "").strip() for c in r.cells) for r in table.rows]
        rows = [r for r in rows if r.strip(" |")]
        if rows:
            blocks.append((heading or f"Table {ti}", "\n".join(rows)))

    out = []
    for head, text in blocks:
        for part in _split(text):
            out.append({"page": None, "pasal": None, "heading": head, "text": part})
    return out


def extract(path: Path) -> list[dict]:
    if path.suffix.lower() == ".pdf":
        return _coalesce(extract_pdf(path))
    if path.suffix.lower() == ".docx":
        return _coalesce(extract_docx(path))
    if path.suffix.lower() in (".md", ".txt"):
        return _coalesce(extract_md(path))
    if path.suffix.lower() == ".doc":
        raise ValueError("the old binary .doc format cannot be read — save it as .docx")
    raise ValueError(f"unsupported file type: {path.suffix}")


# ── titles ──────────────────────────────────────────────────────────────────────
#
# The filename becomes the title, and the title is how a source is recognised,
# cited and later deleted. "Document1.docx" or "scan_0043.pdf" cannot do any of
# that, so an uninformative name is treated the same way an uninformative column
# name is: kept, flagged, and a better one asked for — with a suggestion drawn from
# the document's own first heading, because the answer is usually already inside it.

OPAQUE_FILENAME = re.compile(
    r"^(?:untitled|unnamed|document|dokumen|doc|docx|new\s+(?:microsoft\s+word\s+)?document|"
    r"copy\s+of\b.*|final|draft|revisi|scan|scanned|image|img|photo|foto|screenshot|"
    r"whatsapp[\s_-].*|file|berkas|tanpa\s+judul|book\d*|sheet\d*|temp|tmp|test|asdf)"
    r"[\s_\-()]*\d*$", re.I)

TITLE_ISH = re.compile(r"^(?:uu|undang|peraturan|pp|permen|perpres|keppres|sk|se|memo|nota|"
                        r"sop|instruksi|kebijakan|policy|laporan|report|panduan|manual|"
                        r"pedoman|handbook|kontrak|perjanjian|mou)\b", re.I)


def opaque_filename(stem: str) -> bool:
    """Does this name identify the document, or only the camera that made it?"""
    t = (stem or "").strip()
    if len(t) <= 3:
        return True
    if OPAQUE_FILENAME.match(t):
        return True
    if re.fullmatch(r"[0-9\s_\-.]+", t):                  # 20260115_113244
        return True
    if re.fullmatch(r"[0-9a-f]{8,}", t, re.I):             # a hash or an export id
        return True
    if re.fullmatch(r"(?:img|dsc|scan|doc|file|pdf)[\s_-]?\d+", t, re.I):
        return True
    return False


def suggest_title(chunks: list[dict], fallback: str) -> str:
    """A better title, taken from the document rather than invented.

    Prefers a heading that reads like a document title (a regulation number, an SOP
    code, a memo), then any first heading, then the opening line of the text.
    """
    heads = [c["heading"] for c in chunks if (c.get("heading") or "").strip()]
    for h in heads:
        if TITLE_ISH.match(h.strip()):
            return h.strip()[:120]
    if heads:
        return heads[0].strip()[:120]
    for c in chunks:
        line = (c.get("text") or "").strip().splitlines()[0] if c.get("text") else ""
        line = line.strip(" #*-·")
        if 6 <= len(line) <= 120:
            return line
    return fallback


def raw_head(path: Path, limit: int = 4000) -> list[dict]:
    """The opening of a file, for naming it when nothing was indexable.

    A document too short or too image-only to chunk still usually has its own title on
    the first line, and that is exactly the case where the filename is least helpful.
    """
    try:
        if path.suffix.lower() == ".docx":
            import docx
            d = docx.Document(str(path))
            for para in d.paragraphs:
                t = (para.text or "").strip()
                if t:
                    style = (para.style.name if para.style is not None else "") or ""
                    return [{"heading": t if style.lower().startswith("heading") else None,
                             "text": t}]
            return []
        if path.suffix.lower() == ".pdf":
            import fitz
            with fitz.open(path) as doc:
                text = doc[0].get_text("text")[:limit] if len(doc) else ""
        else:
            text = path.read_text(encoding="utf8", errors="replace")[:limit]
    except Exception:                                     # noqa: BLE001 — naming is best-effort
        return []
    heads = [ln.strip(" #*-·") for ln in text.splitlines() if ln.strip().startswith("#")]
    first = next((ln.strip(" #*-·") for ln in text.splitlines() if ln.strip()), "")
    return [{"heading": heads[0] if heads else None, "text": first}]
