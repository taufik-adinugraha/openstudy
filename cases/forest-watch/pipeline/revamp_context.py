"""Facts from outside the study for the forest main page ("Is Indonesia's forest still disappearing?") and its article:
what the other records count, the official statements quoted with their dates, the published studies of causes, fire,
the oil palm program, the food estates, the promises and the alerts. Adapted from the air-quality case's
pipeline/revamp_context.py.

Every fact lives in pipeline/revamp_context_facts.json and nowhere else. A fact names a saved source, quotes it word for
word and lists any figure the page shows. The sources are the copies the research of 28 October 2026 saved under
data/research-2026-10-28/ (docs/forest/research/*.md name them by their first, temporary paths); they are read in place
and never fetched again.

The check confirms each quote is in its saved copy word for word (whitespace collapsed; curly and straight quote marks
alike; hyphen and dashes alike; a word broken across a line joined) and that every figure in a fact's values appears in
its quotes. A fact fails, and is held back, when:
  - its source was not saved, or the saved copy is an error page or a robot check rather than the page;
  - a quote or a figure is not found.
Held-back facts are not written for the page; they are listed in web/src/data/revamp/context_check.json with the reason.

    python3 pipeline/revamp_context.py --check     # confirm quotes and figures, print what is held back
    python3 pipeline/revamp_context.py             # write web/src/data/revamp/context.json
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
SAVED = CASE / "data" / "research-2026-10-28"
OUT = CASE / "web" / "src" / "data" / "revamp" / "context.json"
STATUS = CASE / "web" / "src" / "data" / "revamp" / "context_check.json"
NEVER = ("antaranews.com",)
# the fields of a fact the page may read; notes and check results stay here
PAGE_FIELDS = ("id", "chapter", "claim", "quotes", "lang", "gloss", "values", "as_of", "who", "kind", "role")
NOT_A_PAGE = re.compile(r"<title>\s*(Just a moment|Access Denied|Attention Required|403 Forbidden|404 Not Found|"
                        r"Halaman tidak ditemukan|Page not found)", re.I)
INLINE = r"a|abbr|b|bdi|cite|code|em|i|mark|q|s|small|span|strong|sub|sup|time|u"


def flat(s: str) -> str:
    """Whitespace collapsed; print forms read as their letters; curly and straight quote marks alike; hyphen, en dash,
    em dash and minus alike; no space before closing punctuation or after an opening bracket; a word broken across a
    line joined."""
    s = unicodedata.normalize("NFKC", s)
    s = s.replace(" ", " ").replace(" ", " ").replace(" ", " ").replace("­", "")
    s = s.translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "′": "'",
                                   "–": "-", "—": "-", "−": "-", "‐": "-", "‑": "-",
                                   "µ": "μ", "∼": "~"}))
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


def xml_text(raw: bytes) -> str:
    """An article's XML (Europe PMC's JATS, the EU's XHTML): tags removed, inline ones joining their words."""
    t = raw.decode("utf-8", errors="replace")
    t = re.sub(rf"(?is)</?(?:{INLINE}|italic|bold|sc|xref|ext-link|inline-formula|mml:[\w-]+)\b[^>]*>", "", t)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    return flat(html.unescape(t))


def pdf_text(path: Path) -> str:
    """The whole document as text, by poppler's pdftotext, in three reading orders joined: plain, -layout and -raw.
    A quote is found if it is in any of them."""
    parts = []
    for mode in ("", "-layout", "-raw"):
        args = ["pdftotext", "-enc", "UTF-8"] + ([mode] if mode else []) + [str(path), "-"]
        r = subprocess.run(args, capture_output=True)
        if r.returncode != 0:
            raise RuntimeError(f"pdftotext failed on {path.name}")
        parts.append(flat(r.stdout.decode("utf-8", errors="replace")))
    return " ‖ ".join(parts)


def strings_of(o) -> list[str]:
    if isinstance(o, dict):
        return [s for v in o.values() for s in strings_of(v)]
    if isinstance(o, list):
        return [s for v in o for s in strings_of(v)]
    return [o] if isinstance(o, str) else []


def json_text(raw: bytes) -> str:
    """A JSON record (an abstract from a publisher's deposit, an API reply): the raw text and every string in it,
    markup removed."""
    body = " ".join(strings_of(json.loads(raw)))
    body = re.sub(rf"(?is)</?(?:{INLINE}|jats:[\w-]+)\b[^>]*>", "", body)
    return flat(raw.decode("utf-8", errors="replace")) + " ‖ " + flat(html.unescape(re.sub(r"(?s)<[^>]+>", " ", body)))


def siblings(path: Path) -> list[Path]:
    """The text extractions the research saved beside a copy, against which it checked its own quotes: <file>.txt,
    <stem>.txt, <stem>.raw.txt and <file>.raw.txt; in a fire folder, text.txt, flow.txt and raw.txt."""
    names = [path.name + ".txt", path.stem + ".txt", path.stem + ".raw.txt", path.name + ".raw.txt"]
    if path.stem == "raw":
        names += ["text.txt", "flow.txt", "raw.txt"]
    return [path.with_name(n) for n in dict.fromkeys(names) if path.with_name(n).exists() and path.with_name(n) != path]


def text_of(path: Path, kind: str) -> str:
    raw = path.read_bytes()
    if kind == "pdf":
        if not raw[:5].startswith(b"%PDF"):
            raise RuntimeError("the saved copy is not a PDF")
        main = pdf_text(path)
    elif kind == "html":
        if NOT_A_PAGE.search(raw[:20000].decode("utf-8", errors="replace")):
            raise RuntimeError("the saved copy is an error page or a robot check, not the page")
        main = html_text(raw)
    elif kind == "xml":
        main = xml_text(raw)
    elif kind == "json":
        main = json_text(raw)
    else:
        main = flat(raw.decode("utf-8", errors="replace"))
    extra = [flat(p.read_text(encoding="utf-8", errors="replace")) for p in siblings(path)]
    return " ‖ ".join([main, *extra])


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
            out |= {str(n), f"{n:,}", f"{n:,}".replace(",", "."), f"{n:,}".replace(",", " ")}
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


def load_texts(sources: dict) -> dict:
    texts: dict[str, str | Exception] = {}
    for sid, s in sources.items():
        p = SAVED / s["file"]
        if any(n in (s.get("url") or "") for n in NEVER):
            texts[sid] = RuntimeError("never read as a source (the owner's rule forbids it)")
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
        else:
            for q in f.get("quotes") or []:
                if flat(q) not in t:
                    why.append(f"quote not found word for word: {q[:90]}")
            hay = flat(" ".join(f.get("quotes") or []))
            for name, v in (f.get("values") or {}).items():
                if not isinstance(v, (int, float)) or isinstance(v, bool):
                    continue
                if not any(found(x, hay) for x in forms(v)):
                    why.append(f"figure {name}={v} not in the quotes")
            if not f.get("quotes"):
                why.append("no quote to check against")
        res[f["id"]] = {"ok": not why, "why": why}
    return res


def main() -> None:
    doc = json.loads(FACTS.read_text())
    sources, facts = doc["sources"], doc["facts"]
    ids = [f["id"] for f in facts]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise SystemExit(f"duplicate fact ids: {sorted(dup)}")
    texts = load_texts(sources)
    res = check(facts, sources, texts)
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
        rec["licence"] = s.get("licence")
        page.append({k: v for k, v in rec.items() if v is not None})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"facts": page}, indent=1, ensure_ascii=False) + "\n")
    saved = {sid: {"label": s["label"], "url": s["url"], "file": s["file"], "sha256": sha256(SAVED / s["file"])}
             for sid, s in sources.items() if (SAVED / s["file"]).exists()}
    STATUS.write_text(json.dumps({"verified": ok, "held_back": [{"id": i, "claim": next(f["claim"] for f in facts if f["id"] == i),
                                                                  "why": w} for i, w in held.items()],
                                  "sources": saved}, indent=1, ensure_ascii=False) + "\n")
    print(f"context.json: {len(page)} verified facts written, {len(facts) - len(page)} held back")
    for i, why in held.items():
        print(f"  held back {i}: {'; '.join(why)}")


if __name__ == "__main__":
    main()
