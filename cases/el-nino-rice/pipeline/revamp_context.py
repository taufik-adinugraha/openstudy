"""Facts from outside the study for the El Niño and rice main page ("El Niño is back. Will Indonesia's rice harvest
shrink, or just arrive late?"), set beside the case's own results: NOAA's two El Niño indices, the Indian Ocean Dipole,
BMKG's season outlook and its reports of the rains so far, the published mechanism, the harvest's history, prices and
policy steps, reserves, imports, self-sufficiency in both readings, pumps, farmers and the satellite literature.
Adapted from the GDP case's pipeline/revamp_context.py.

Every fact lives in pipeline/revamp_context_facts.json and nowhere else. A fact names a saved source, quotes it word for
word and lists any figure the page shows. The sources are the copies the research of 26 October 2026 saved under
data/research-2026-10-26/; they are read in place and never fetched again or copied. Pages of antaranews.com and
data.chc.ucsb.edu are never fetched.

BMKG's figures enter only this way: as BMKG's own words, quoted with the date of the page or release they come from.
Nothing here reads BMKG as a data feed.

The check confirms each quote is in its saved text word for word (whitespace collapsed; curly and straight quote marks
alike; hyphen and dashes alike; spaces before closing punctuation ignored, because a page's markup can leave one there)
and that every figure in a fact's values appears in its quotes, or, for a BPS table, equals the table's own cell. A fact
fails, and is held back, when:
  - its source was not saved, or the saved copy is an error or a robot check rather than the page;
  - its source reached us through a reconstruction or a republisher (an abstract rebuilt from OpenAlex's word index is
    not the publisher's text; a Crossref record is, because the publisher deposits it);
  - a quote or a figure is not found.
Held-back facts are not written for the page; they are listed in web/src/data/revamp/context_check.json with the reason.

    python3 pipeline/revamp_context.py --check     # confirm quotes and figures, print what is held back
    python3 pipeline/revamp_context.py             # write web/src/data/revamp/context.json (verified only)
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
FACTS = CASE / "pipeline" / "revamp_context_facts.json"
SAVED = CASE / "data" / "research-2026-10-26"
OUT = CASE / "web" / "src" / "data" / "revamp" / "context.json"
STATUS = CASE / "web" / "src" / "data" / "revamp" / "context_check.json"
NEVER = ("antaranews.com", "data.chc.ucsb.edu")
# the fields of a fact the page may read; notes and check results stay here
PAGE_FIELDS = ("id", "chapter", "side", "claim", "quotes", "lang", "gloss", "values", "as_of", "source", "url")
# a saved copy that is one of these is not the page it claims to be
NOT_A_PAGE = re.compile(r"<title>\s*(Just a moment|Access Denied|Attention Required|Halaman tidak ditemukan|Page not found)",
                        re.I)
INLINE = r"a|abbr|b|bdi|cite|code|em|i|mark|q|s|small|span|strong|sub|sup|time|u"


def flat(s: str) -> str:
    """Whitespace collapsed; print forms read as their letters (ligatures, soft hyphens, a word broken across a line);
    curly and straight quote marks alike; hyphen, en dash, em dash and minus alike; no space before closing
    punctuation or after opening brackets."""
    s = unicodedata.normalize("NFKC", s)
    s = s.replace(" ", " ").replace(" ", " ").replace(" ", " ").replace("­", "")
    s = s.translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "′": "'",
                                   "–": "-", "—": "-", "−": "-", "‐": "-", "‑": "-"}))
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([)\]},.;:!?%])", r"\1", s)
    s = re.sub(r"([(\[{])\s+", r"\1", s)
    return re.sub(r"(?<=[a-z])- (?=[a-z])", "", s)


def html_text(raw: bytes) -> str:
    t = raw.decode("utf-8", errors="replace")
    t = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", t)
    t = re.sub(rf"(?is)</?(?:{INLINE})\b[^>]*>", "", t)        # inline markup joins its words
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    return flat(html.unescape(t))


def pdf_text(path: Path) -> str:
    """The whole document as text, by poppler's pdftotext (already on the machine)."""
    r = subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"pdftotext failed on {path.name}")
    return flat(r.stdout.decode("utf-8", errors="replace"))


def strings_of(o) -> list[str]:
    if isinstance(o, dict):
        return [s for v in o.values() for s in strings_of(v)]
    if isinstance(o, list):
        return [s for v in o for s in strings_of(v)]
    return [o] if isinstance(o, str) else []


def json_text(raw: bytes) -> str:
    """A JSON record (a BPS web-API reply, a Crossref record): every string in it, markup removed, as a reader sees it."""
    body = " ".join(strings_of(json.loads(raw)))
    body = re.sub(rf"(?is)</?(?:{INLINE}|jats:[\w-]+)\b[^>]*>", "", body)
    return flat(html.unescape(re.sub(r"(?s)<[^>]+>", " ", body)))


def text_of(path: Path, kind: str) -> str:
    raw = path.read_bytes()
    if kind == "pdf":
        if not raw[:5].startswith(b"%PDF"):
            raise RuntimeError("the saved copy is not a PDF")
        return pdf_text(path)
    if kind == "html":
        if NOT_A_PAGE.search(raw[:20000].decode("utf-8", errors="replace")):
            raise RuntimeError("the saved copy is an error page or a robot check, not the page")
        return html_text(raw)
    if kind in ("json", "bpstable"):
        return json_text(raw)
    return flat(raw.decode("utf-8", errors="replace"))           # plain text and data files


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def forms(v) -> set[str]:
    """The ways a figure may be printed: 1,234 / 1.234 / 1234; 14.4 / 14,4; 57.80 / 57,80."""
    out: set[str] = set()
    if isinstance(v, bool) or v is None:
        return out
    if isinstance(v, (int, float)):
        if v < 0:
            out |= forms(-v)
        x = float(v)
        if x == int(x):
            n = int(abs(x))
            out |= {str(n), f"{n:,}", f"{n:,}".replace(",", ".")}
        else:
            s = f"{abs(x)}"
            out |= {s, s.replace(".", ",")}
            for d in (1, 2, 3):
                t = f"{abs(x):,.{d}f}"
                out |= {t, t.replace(",", "§").replace(".", ",").replace("§", ".")}
    return out


def found(form: str, hay: str) -> bool:
    """A figure as a whole number in the text: not inside a longer number."""
    return re.search(rf"(?<![\d]){re.escape(form)}(?![\d]|[.,]\d)", hay) is not None


def table_cell(raw: Path, t: dict):
    """One cell of a BPS web-API table, by its data key (region code, var, sub-variable, year code, period)."""
    d = json.loads(raw.read_text())
    return (d.get("datacontent") or {}).get(str(t["key"]))


def check(facts: list[dict], sources: dict) -> dict:
    texts: dict[str, str | Exception] = {}
    for sid, s in sources.items():
        p = SAVED / s["file"]
        if any(n in (s.get("url") or "") for n in NEVER):
            texts[sid] = RuntimeError("never fetched (its terms forbid it)")
        elif not p.exists():
            texts[sid] = RuntimeError("no saved copy of the source")
        else:
            try:
                texts[sid] = text_of(p, s["kind"])
            except Exception as e:                                # noqa: BLE001 (recorded, not raised)
                texts[sid] = e
    res = {}
    for f in facts:
        why = []
        s = sources.get(f["copy"])
        t = texts.get(f["copy"])
        if s is None:
            why.append("names no known source")
        elif isinstance(t, Exception):
            why.append(str(t))
        elif s.get("reconstructed"):
            why.append("the saved text is a reconstruction, not the publisher's words")
        elif s.get("republisher"):
            why.append("came through a republisher; the primary source is not matched")
        else:
            body = flat(t)
            for q in f.get("quotes") or []:
                if flat(q) not in body:
                    why.append(f"quote not found word for word: {q[:70]}")
            hay = flat(" ".join(f.get("quotes") or []))
            for name, v in (f.get("values") or {}).items():
                if f.get("table"):
                    cell = table_cell(SAVED / s["file"], f["table"][name] if name in f["table"] else f["table"])
                    if cell is None or abs(float(cell) - float(v)) > 1e-9:
                        why.append(f"figure {name}={v} is not the table's cell ({cell})")
                elif isinstance(v, (int, float)) and not isinstance(v, bool) and not any(found(x, hay) for x in forms(v)):
                    why.append(f"figure {name}={v} not in the quotes")
            if not f.get("quotes") and not f.get("table"):
                why.append("no quote and no table cell to check against")
        res[f["id"]] = {"ok": not why, "why": why}
    return res


def main() -> None:
    doc = json.loads(FACTS.read_text())
    sources, facts = doc["sources"], doc["facts"]
    ids = [f["id"] for f in facts]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise SystemExit(f"duplicate fact ids: {sorted(dup)}")
    res = check(facts, sources)
    ok = [i for i, r in res.items() if r["ok"]]
    held = {i: r["why"] for i, r in res.items() if not r["ok"]}
    if "--check" in sys.argv[1:]:
        print(f"context: {len(ok)} of {len(facts)} facts verified")
        for i, why in held.items():
            print(f"  held back {i}: {'; '.join(why)}")
        return
    page = []
    for f in facts:
        if not res[f["id"]]["ok"]:
            continue
        s = sources[f["copy"]]
        rec = {k: f.get(k) for k in PAGE_FIELDS}
        rec["source"], rec["url"], rec["short"] = s["label"], s["url"], s.get("short") or s["label"].split(",")[0]
        rec["source_date"] = s.get("date")
        page.append({k: v for k, v in rec.items() if v is not None})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"facts": page}, indent=1, ensure_ascii=False) + "\n")
    saved = {sid: {"label": s["label"], "url": s["url"], "sha256": sha256(SAVED / s["file"])}
             for sid, s in sources.items() if (SAVED / s["file"]).exists()}
    STATUS.write_text(json.dumps({"verified": ok, "held_back": [{"id": i, "claim": next(f["claim"] for f in facts if f["id"] == i),
                                                                  "why": w} for i, w in held.items()],
                                  "sources": saved}, indent=1, ensure_ascii=False) + "\n")
    print(f"context.json: {len(page)} verified facts written, {len(facts) - len(page)} held back")
    for i, why in held.items():
        print(f"  held back {i}: {'; '.join(why)}")


if __name__ == "__main__":
    main()
