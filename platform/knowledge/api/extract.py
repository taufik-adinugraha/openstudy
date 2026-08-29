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


def _coalesce(chunks: list[dict], target: int = 700, min_len: int = 40) -> list[dict]:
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


def extract(path: Path) -> list[dict]:
    if path.suffix.lower() == ".pdf":
        return _coalesce(extract_pdf(path))
    if path.suffix.lower() in (".md", ".txt"):
        return _coalesce(extract_md(path))
    raise ValueError(f"unsupported file type: {path.suffix}")
