"""Facts from outside the study for the air-quality main page ("Your air app says the air is fine. Who measured it?"),
set beside the case's own records: the standards, the health estimates as their authors published them, who runs which
monitors, what the apps say about their own methods and terms, the two scales, what makes a bad day, the source studies
and the officials' statements of August 2023, the dated timeline of the 2023 measures, the forecasts on offer, satellites
and the network rules. Adapted from the El Niño case's pipeline/revamp_context.py.

Every fact lives in pipeline/revamp_context_facts.json and nowhere else. A fact names a saved source, quotes it word for
word and lists any figure the page shows. The sources are the copies the research of 27 October 2026 saved under
data/research-2026-10-27/ (the reports in docs/air-quality/research/ name them by their first, temporary paths); they are
read in place and never fetched again. Pages of antaranews.com are never fetched, and no page of BMKG is read as a
source: BMKG's words reach the page only as a news report quoted them, with the date.

The check confirms each quote is in its saved copy word for word (whitespace collapsed; curly and straight quote marks
alike; hyphen and dashes alike; a word broken across a line joined) and that every figure in a fact's values appears in
its quotes. A fact may also list `items` (names that must each appear in its quotes) and give their number as a value
named in `count`. A fact fails, and is held back, when:
  - its source was not saved, or the saved copy is an error page or a robot check rather than the page;
  - its source reached us through a reconstruction rather than the publisher's text;
  - a quote, an item or a figure is not found.
Held-back facts are not written for the page; they are listed in web/src/data/revamp/context_check.json with the reason.

The two scales of chapter 3 are written separately, to web/src/data/revamp/scales.json. The US index's breakpoints are
checked word for word against 40 CFR 58 Appendix G. Indonesia's ISPU table (PermenLHK P.14/2020, Lampiran I and II) is
printed as an image in the official gazette, so no text can be matched: its breakpoints were read by eye from pages 10
and 14 of the saved PDF and say so. The check confirms the PDF and the page images are there, and that the regulation's
text layer names the five categories.

    python3 pipeline/revamp_context.py --check     # confirm quotes and figures, print what is held back
    python3 pipeline/revamp_context.py             # write web/src/data/revamp/context.json and scales.json
"""
from __future__ import annotations

import csv
import hashlib
import html
import io
import json
import re
import subprocess
import sys
import unicodedata
import zipfile
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
FACTS = CASE / "pipeline" / "revamp_context_facts.json"
SAVED = CASE / "data" / "research-2026-10-27"
OUT = CASE / "web" / "src" / "data" / "revamp" / "context.json"
SCALES = CASE / "web" / "src" / "data" / "revamp" / "scales.json"
STATUS = CASE / "web" / "src" / "data" / "revamp" / "context_check.json"
NEVER = ("antaranews.com", "bmkg.go.id")
# the fields of a fact the page may read; notes and check results stay here
PAGE_FIELDS = ("id", "chapter", "claim", "quotes", "lang", "gloss", "values", "items", "as_of", "when", "who", "kind")
NOT_A_PAGE = re.compile(r"<title>\s*(Just a moment|Access Denied|Attention Required|403 Forbidden|404 Not Found|"
                        r"Halaman tidak ditemukan|Page not found)", re.I)
INLINE = r"a|abbr|b|bdi|cite|code|em|i|mark|q|s|small|span|strong|sub|sup|time|u"


def flat(s: str) -> str:
    """Whitespace collapsed; print forms read as their letters; curly and straight quote marks alike; hyphen, en dash, em
    dash, minus and the private-use dash of WHO's PDF alike; no space before closing punctuation or after an opening
    bracket; a word broken across a line joined."""
    s = unicodedata.normalize("NFKC", s)
    s = s.replace(" ", " ").replace(" ", " ").replace(" ", " ").replace("­", "")
    s = s.translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "′": "'",
                                   "–": "-", "—": "-", "−": "-", "‐": "-", "‑": "-",
                                   "": "-", "µ": "μ"}))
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


def pdf_text(path: Path, mode: str) -> str:
    """The whole document as text, by poppler's pdftotext: plain reading order, -layout or -raw."""
    args = ["pdftotext", "-enc", "UTF-8"] + ([f"-{mode}"] if mode else []) + [str(path), "-"]
    r = subprocess.run(args, capture_output=True)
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
    """A JSON record (an abstract from the publisher's deposit, an API reply): every string in it, markup removed."""
    body = " ".join(strings_of(json.loads(raw)))
    body = re.sub(rf"(?is)</?(?:{INLINE}|jats:[\w-]+)\b[^>]*>", "", body)
    return flat(html.unescape(re.sub(r"(?s)<[^>]+>", " ", body)))


def xlsx_text(path: Path) -> str:
    """A spreadsheet's cells as text: its shared strings and every inline value, in file order."""
    out = []
    with zipfile.ZipFile(path) as z:
        for name in sorted(n for n in z.namelist() if n.startswith("xl/") and n.endswith(".xml")
                           and ("sharedStrings" in n or "/worksheets/" in n)):
            xml = z.read(name).decode("utf-8", errors="replace")
            out += [html.unescape(m) for m in re.findall(r"<(?:t|v)(?:\s[^>]*)?>([^<]*)</(?:t|v)>", xml)]
    return flat("\n".join(out))


def text_of(path: Path, kind: str) -> str:
    raw = path.read_bytes()
    if kind.startswith("pdf"):
        if not raw[:5].startswith(b"%PDF"):
            raise RuntimeError("the saved copy is not a PDF")
        return pdf_text(path, kind.split("-", 1)[1] if "-" in kind else "")
    if kind == "html":
        if NOT_A_PAGE.search(raw[:20000].decode("utf-8", errors="replace")):
            raise RuntimeError("the saved copy is an error page or a robot check, not the page")
        return html_text(raw)
    if kind == "json":
        return json_text(raw)
    if kind == "xlsx":
        return xlsx_text(path)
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
            if isinstance(v, float):                              # 9.0 printed with its decimal
                out |= {f"{n}.0", f"{n},0"}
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


def csv_fields(quotes: list[str]) -> list[str]:
    """A spreadsheet row quoted as the comma-separated line it is stored as: its fields, for an exact match."""
    out = []
    for q in quotes:
        for row in csv.reader(io.StringIO(flat(q))):
            out += [x.strip() for x in row]
    return out


def in_fields(v, fields: list[str]) -> bool:
    for x in fields:
        try:
            if abs(float(x) - float(v)) < 1e-9:
                return True
        except ValueError:
            continue
    return False


def load_texts(sources: dict) -> dict:
    texts: dict[str, str | Exception] = {}
    for sid, s in sources.items():
        p = SAVED / s["file"]
        if any(n in (s.get("url") or "") for n in NEVER):
            texts[sid] = RuntimeError("never read as a source (its terms or the owner's rule forbid it)")
        elif not p.exists():
            texts[sid] = RuntimeError("no saved copy of the source")
        else:
            try:
                texts[sid] = text_of(p, s["kind"])
            except Exception as e:                                # noqa: BLE001 (recorded, not raised)
                texts[sid] = e
    return texts


def check(facts: list[dict], sources: dict, texts: dict) -> dict:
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
        else:
            body = flat(t)
            for q in f.get("quotes") or []:
                if flat(q) not in body:
                    why.append(f"quote not found word for word: {q[:80]}")
            hay = flat(" ".join(f.get("quotes") or []))
            for it in f.get("items") or []:
                if flat(it) not in hay:
                    why.append(f"item not in the quotes: {it}")
            for name, v in (f.get("values") or {}).items():
                if name == f.get("count"):
                    if v != len(f.get("items") or []):
                        why.append(f"figure {name}={v} is not the number of items listed ({len(f.get('items') or [])})")
                elif not isinstance(v, (int, float)) or isinstance(v, bool):
                    continue
                elif s.get("kind") == "xlsx":                        # a row stored as one comma-separated line
                    if not in_fields(v, csv_fields(f.get("quotes") or [])):
                        why.append(f"figure {name}={v} is not a field of the quoted row")
                elif not any(found(x, hay) for x in forms(v)):
                    why.append(f"figure {name}={v} not in the quotes")
            if not f.get("quotes"):
                why.append("no quote to check against")
        res[f["id"]] = {"ok": not why, "why": why}
    return res


def check_scales(sc: dict, sources: dict, texts: dict) -> tuple[dict, list[str]]:
    """The two scales. Each scale lists its breakpoints and the quotes or page images they rest on."""
    out, why = {}, []
    for key, s in sc.items():
        if key == "about":
            continue
        src = sources.get(s["copy"])
        t = texts.get(s["copy"])
        if src is None or isinstance(t, Exception):
            why.append(f"{key}: {t if isinstance(t, Exception) else 'names no known source'}")
            continue
        body = flat(t)
        bad = [q for q in s.get("quotes") or [] if flat(q) not in body]
        for q in bad:
            why.append(f"{key}: quote not found word for word: {q[:80]}")
        if s.get("by_eye"):
            for img in s["by_eye"].get("images", []):
                if not (SAVED / img).exists():
                    why.append(f"{key}: the page image read by eye is not saved ({img})")
        else:
            hay = flat(" ".join(s.get("quotes") or []))
            for row in s["bands"]:
                for x in (row["lo"], row["hi"]):
                    if x is not None and not any(found(fm, hay) for fm in forms(x)):
                        why.append(f"{key}: breakpoint {x} not in the quotes")
        if not any(w.startswith(f"{key}:") for w in why):
            rec = {k: v for k, v in s.items() if k not in ("copy", "quotes", "by_eye")}
            rec.update({"source": src["label"], "url": src["url"], "short": src.get("short") or src["label"],
                        "source_date": src.get("date"),
                        "checked": "read by eye" if s.get("by_eye") else "word for word",
                        "pages": (s.get("by_eye") or {}).get("pages")})
            out[key] = {k: v for k, v in rec.items() if v is not None}
    return out, why


def main() -> None:
    doc = json.loads(FACTS.read_text())
    sources, facts = doc["sources"], doc["facts"]
    ids = [f["id"] for f in facts]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise SystemExit(f"duplicate fact ids: {sorted(dup)}")
    texts = load_texts(sources)
    res = check(facts, sources, texts)
    scales, sc_why = check_scales(doc.get("scales") or {}, sources, texts)
    ok = [i for i, r in res.items() if r["ok"]]
    held = {i: r["why"] for i, r in res.items() if not r["ok"]}
    if "--check" in sys.argv[1:]:
        print(f"context: {len(ok)} of {len(facts)} facts verified; scales: {', '.join(scales) or 'none'}")
        for i, why in held.items():
            print(f"  held back {i}: {'; '.join(why)}")
        for w in sc_why:
            print(f"  scale held back: {w}")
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
    SCALES.write_text(json.dumps(scales, indent=1, ensure_ascii=False) + "\n")
    saved = {sid: {"label": s["label"], "url": s["url"], "file": s["file"], "sha256": sha256(SAVED / s["file"])}
             for sid, s in sources.items() if (SAVED / s["file"]).exists()}
    STATUS.write_text(json.dumps({"verified": ok, "held_back": [{"id": i, "claim": next(f["claim"] for f in facts if f["id"] == i),
                                                                  "why": w} for i, w in held.items()],
                                  "scales": {"written": sorted(scales), "held_back": sc_why},
                                  "sources": saved}, indent=1, ensure_ascii=False) + "\n")
    print(f"context.json: {len(page)} verified facts written, {len(facts) - len(page)} held back; scales: {', '.join(scales) or 'none'}")
    for i, why in held.items():
        print(f"  held back {i}: {'; '.join(why)}")
    for w in sc_why:
        print(f"  scale held back: {w}")


if __name__ == "__main__":
    main()
