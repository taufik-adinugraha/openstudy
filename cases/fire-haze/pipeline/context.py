"""Facts from outside the study for the fire-and-haze main page: warnings, policies, fines, recovery and land-use studies,
set beside the case's own measurements. Each fact is quoted from its source, with the link, in pipeline/context_facts.json and nowhere else.
None of these facts is a check of the study, and none is in its spec's freeze.

Every fact carries its source's URL (and, for a PDF, the page) and either a verbatim quote or a table reference.
`--fetch` saves a text copy of each source in data/raw/sources/ (git-ignored): a web page as text, a PDF's cited page
(with its neighbours) as text. A source the research of 18 October 2026 already saved (data/research-2026-10-18/, a
URL.txt or source.url beside the copy), or the haze-health case's research saved (its sources folder, a meta.txt beside
the text), is read from that copy, not fetched again. Pages of antaranews.com are never fetched: its terms forbid it.
`--check` confirms that each quote is in its saved text word for word (whitespace collapsed, case kept, non-breaking
spaces read as spaces), and that every figure typed in a fact's values appears in its quote or, for a table
reference, on its cited page. A fact that fails, or whose source could not be fetched, is marked unverified and is
not written for the page.

    python3 pipeline/context.py --fetch     # save the sources' texts
    python3 pipeline/context.py --check     # confirm quotes and figures against the saved texts
    python3 pipeline/context.py             # write web/src/data/context.json (verified facts only)
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
FACTS = CASE / "pipeline" / "context_facts.json"
TEXTS = CASE / "data" / "raw" / "sources"
OUT = CASE / "web" / "src" / "data" / "context.json"
RESEARCH = CASE / "data" / "research-2026-10-18"
SIBLING = CASE.parent / "haze-health" / "data" / "research-2026-10-29" / "protection" / "sources"   # that case's saved pages
STATUS = CASE / "data" / "checks" / "context_check.json"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"
NEVER = ("antaranews.com",)
SAVED: dict = {}


def key(url: str, page) -> str:
    h = hashlib.sha1(url.encode()).hexdigest()[:12]
    return f"{h}_p{page}" if page else h


def flat(s: str) -> str:
    """Whitespace collapsed, and print forms read as their letters: the ligatures PDFs use ("ﬁ" as "fi") and a word broken
    across a line ("Indo- nesia") rejoined, on the quote and the source alike."""
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("\u00a0", " ").replace("\u2009", " ").replace("\u202f", " ").replace("\u00ad", "")
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"(?<=[a-z])- (?=[a-z])", "", s)


def html_text(raw: bytes) -> str:
    t = raw.decode("utf-8", errors="replace")
    t = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", t)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    return flat(html.unescape(t))


def pdf_text(path: Path, page: int) -> str:
    import pymupdf
    doc = pymupdf.open(path)
    pages = [p for p in (page - 1, page, page + 1) if 1 <= p <= doc.page_count]
    # a report may print page numbers that differ from the PDF's; keep the cited page and its neighbours
    return flat(" ".join(doc[p - 1].get_text() for p in pages))


def first_page(page) -> int | None:
    """The first page number in a reference such as 12, "pp. 6-7", "Table 2-1, p. 6" or "slide 13"."""
    if page is None:
        return None
    if isinstance(page, int):
        return page
    m = re.search(r"(?:p{1,2}\.?|page|slide|hal\.?)\s*(\d+)", str(page), re.I) or re.search(r"(\d+)", str(page))
    return int(m.group(1)) if m else None


def pages_of(f: dict) -> list:
    """The PDF pages a fact needs: its pdf_page (the file's own numbering, an int or a list) when given, else the
    first page number in its printed page reference, else None (the whole document or web page)."""
    pp = f.get("pdf_page")
    if isinstance(pp, list) and pp:
        return [int(x) for x in pp]
    if isinstance(pp, int):
        return [pp]
    return [first_page(f.get("page"))]


def saved_copies() -> dict[str, Path]:
    """The research's own copies, by address: the PDF if there is one, else the page, else its extracted text."""
    out = {}
    for marker in list(RESEARCH.rglob("URL.txt")) + list(RESEARCH.rglob("*.url")):
        lines = marker.read_text(errors="replace").splitlines()
        url = lines[0].strip() if lines else ""
        if not url.startswith("http"):
            continue
        d, stem = marker.parent, marker.stem
        if marker.name == "URL.txt":                           # one copy per folder: raw.pdf, raw.html, text.txt
            cands = [*d.glob("raw.pdf"), *d.glob("raw.html"), *d.glob("text.txt"), *d.glob("*.json")]   # a catalogue record last
        else:                                                  # <stem>.url sits beside <stem>.pdf, .html, .xml, .txt
            cands = [x for ext in ("pdf", "html", "xml", "txt") for x in d.glob(f"{stem}.{ext}")]
        if cands:
            out.setdefault(url, cands[0])
    for meta in SIBLING.glob("*/meta.txt"):                    # "url: <address>" on its first line, the page's text beside it
        first = meta.read_text(errors="replace").splitlines()[:1]
        url = first[0].removeprefix("url:").strip() if first else ""
        if url.startswith("http") and (meta.parent / "text.txt").exists():
            out.setdefault(url, meta.parent / "text.txt")
    return out


def fetch(facts: list[dict]) -> None:
    """One source at a time: download it, save the text of every page its facts cite, delete the download."""
    TEXTS.mkdir(parents=True, exist_ok=True)
    global SAVED
    SAVED = saved_copies()
    by_url: dict[str, set] = {}
    fetch_from: dict[str, str] = {}
    for f in facts:
        url = f.get("url")
        if url and not any(n in url for n in NEVER):
            by_url.setdefault(url, set()).update(pages_of(f))
            if f.get("text_url"):                              # the same document from a readable copy (an archive,
                fetch_from[url] = f["text_url"]                # a full-text service); the fact still cites url
    ok = failed = 0
    for url, pages in by_url.items():
        todo = [pg for pg in pages if not (TEXTS / f"{key(url, pg)}.txt").exists()]
        if not todo:
            ok += 1
            continue
        src = fetch_from.get(url, url)
        raw = TEXTS / f"{hashlib.sha1(url.encode()).hexdigest()[:12]}.raw"
        have = SAVED.get(url) or SAVED.get(src)                # the copy may be filed under the readable address
        if have is not None and not raw.exists():
            if have.name == "text.txt":                        # already text: it stands for every cited page
                for pg in todo:
                    (TEXTS / f"{key(url, pg)}.txt").write_text(flat(have.read_text(errors="replace")))
                ok += 1
                continue
            raw.write_bytes(have.read_bytes())
        code = "200" if raw.exists() else None
        for attempt in range(4 if "web.archive.org" in src else 1):
            if raw.exists():
                break
            if "web.archive.org" in src:
                time.sleep(8 + 30 * attempt)                   # the archive answers 429 to quick requests
            r = subprocess.run(["curl", "-sS", "-L", "--max-time", "180", "-A", UA, "-o", str(raw), "-w", "%{http_code}",
                                src], capture_output=True, text=True)
            code = r.stdout.strip() or r.stderr.strip()[:60]
            if code != "200":
                raw.unlink(missing_ok=True)
        if not raw.exists():
            failed += 1
            print(f"  fetch failed HTTP {code}: {src}")
            continue
        if raw.read_bytes()[:5].startswith(b"%PDF"):
            import pymupdf
            for pg in todo:
                if pg:
                    (TEXTS / f"{key(url, pg)}.txt").write_text(pdf_text(raw, pg))
                else:                                          # no page cited: the whole document, up to 80 pages
                    doc = pymupdf.open(raw)
                    (TEXTS / f"{key(url, None)}.txt").write_text(
                        flat(" ".join(doc[i].get_text() for i in range(min(80, doc.page_count)))))
        else:
            text = html_text(raw.read_bytes())
            for pg in todo:
                (TEXTS / f"{key(url, pg)}.txt").write_text(text)
        raw.unlink()                                           # only the texts are kept
        ok += 1
    print(f"sources: {ok} saved, {failed} failed")


def forms(v) -> set[str]:
    """The ways a figure may be printed: 1,234 / 1.234 / 1234; 14.4 / 14,4."""
    out = set()
    if isinstance(v, bool) or v is None:
        return out
    if isinstance(v, (int, float)):
        if v < 0:
            out |= forms(-v)                                    # "fell 33%" for a change of -33
        x = float(v)
        if x == int(x):
            n = int(x)
            out |= {str(n), f"{n:,}", f"{n:,}".replace(",", ".")}
            if isinstance(v, float):                            # stored as 166.0: printed "166,0" or "166.0"
                out |= {f"{x:.1f}", f"{x:.1f}".replace(".", ",")}
        else:
            s = f"{x}"
            out |= {s, s.replace(".", ",")}
            for d in (1, 2, 3):
                t = f"{x:,.{d}f}"
                out |= {t, t.replace(",", "§").replace(".", ",").replace("§", ".")}
    else:
        out.add(str(v))
    return out


def saved(f: dict) -> str | None:
    url = f.get("url")
    if not url:
        return None
    parts = []
    for pg in pages_of(f):
        for k in (key(url, pg), key(url, None)):
            p = TEXTS / f"{k}.txt"
            if p.exists():
                parts.append(p.read_text())
                break
    return " ".join(parts) if parts else None


def found(form: str, hay: str) -> bool:
    """A figure as a whole number in the text: not inside a longer number ("300" is not found in "1300" or "300,5")."""
    return re.search(rf"(?<![\d]){re.escape(form)}(?![\d]|[.,]\d)", hay) is not None


def check(facts: list[dict]) -> dict:
    res = {}
    for f in facts:
        why = []
        if any(n in (f.get("url") or "") for n in NEVER):
            why.append("source never fetched (terms forbid it): cite only")
        text = saved(f)
        if text is None:
            why.append("no saved copy of the source")
        else:
            body = flat(text)
            quotes = f.get("quotes") or ([f["quote"]] if f.get("quote") else [])
            verbatim = f.get("quote_kind") == "verbatim" and quotes
            for q in (quotes if verbatim else []):
                if flat(q) not in body:
                    why.append(f"quote not found word for word: {q[:60]}")
            hay = flat(" ".join(quotes)) if verbatim else body
            for name, v in (f.get("values") or {}).items():
                if isinstance(v, (int, float)) and not isinstance(v, bool) and not any(found(fm, hay) for fm in forms(v)):
                    why.append(f"figure {name}={v} not in the {'quotes' if verbatim else 'page'}")
        res[f["id"]] = {"ok": not why, "why": why}
    return res


def main() -> None:
    facts = json.loads(FACTS.read_text())
    ids = [f["id"] for f in facts]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise SystemExit(f"duplicate fact ids: {sorted(dup)}")
    if "--fetch" in sys.argv[1:]:
        fetch(facts)
        return
    res = check(facts)
    STATUS.parent.mkdir(parents=True, exist_ok=True)
    STATUS.write_text(json.dumps(res, indent=1))
    ok = [i for i, r in res.items() if r["ok"]]
    if "--check" in sys.argv[1:]:
        print(f"context: {len(ok)} of {len(facts)} facts verified")
        for i, r in res.items():
            if not r["ok"]:
                print(f"  {i}: {'; '.join(r['why'])}")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"facts": [f for f in facts if res[f["id"]]["ok"]],
                               "unverified": [f["id"] for f in facts if not res[f["id"]]["ok"]]}, indent=1,
                              ensure_ascii=False))
    print(f"context.json: {len(ok)} verified facts written, {len(facts) - len(ok)} held back")


if __name__ == "__main__":
    main()
