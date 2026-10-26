"""Facts from outside the study for the GDP main page ("Is Indonesia's 5% growth real?"), set beside the case's own
results: the UN rulebook, the IMF's rating, BPS's own statements of method, the 2025-26 debate in each side's words, the
middle class, poverty lines, deposits, Forbes and the small-business claims. Adapted from the fire-haze case's
pipeline/context.py (spec revamp-2026-10.md, D-G10).

Every fact lives in pipeline/revamp_context_facts.json and nowhere else. A fact names a saved source, quotes it word for
word and lists any figure the page shows. Sources are saved once under data/revamp/raw/context/ (git-ignored), each with
a text copy and its SHA-256:
  - a copy the research of 25 October 2026 already saved is copied, not fetched again;
  - a copy another track of this case saved (data/revamp/raw/who/...) is copied;
  - a BPS release or news item is read from BPS's web API (the key stays in .env and is never written);
  - anything else is fetched once. Pages of antaranews.com are never fetched: its terms forbid it.

`--check` confirms each quote is in its saved text word for word (whitespace collapsed; curly and straight quote marks
alike; hyphen and dashes alike) and that every figure in a fact's values appears in its quotes, or, for a BPS table,
equals the table's own cell. A fact that fails, or whose source could not be saved, is held back: it is not written for
the page and is listed in data/revamp/context_check.json.

A fact that reached us through a republisher is not used until its primary source is matched (D-G10). CELIOS's own
report figures are held in an empty slot (`celios_report`) until they are checked against CELIOS's reports.

    .venv/bin/python pipeline/revamp_context.py --fetch     # save the sources and their texts
    .venv/bin/python pipeline/revamp_context.py --check     # confirm quotes and figures against the saved texts
    .venv/bin/python pipeline/revamp_context.py             # write web/src/data/revamp/context.json (verified only)
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
FACTS = CASE / "pipeline" / "revamp_context_facts.json"
STORE = CASE / "data" / "revamp" / "raw" / "context"
MANIFEST = STORE / "manifest.json"
STATUS = CASE / "data" / "revamp" / "context_check.json"
OUT = CASE / "web" / "src" / "data" / "revamp" / "context.json"
RESEARCH = Path("/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/"
                "scratchpad/gdp-research")
BROWSER_UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) "
              "Version/17.0 Safari/605.1.15")
NEVER = ("antaranews.com",)
EXT = {"pdf": "pdf", "html": "html", "bpsjson": "json", "bpstable": "json"}
# the fields of a fact the page may read; notes, copies and check results stay here
PAGE_FIELDS = ("id", "chapter", "side", "industry", "claim", "quotes", "lang", "values", "as_of", "source", "url")


def flat(s: str) -> str:
    """Whitespace collapsed; print forms read as their letters (ligatures, soft hyphens, a word broken across a line);
    curly and straight quote marks alike; hyphen, en dash, em dash and minus alike."""
    s = unicodedata.normalize("NFKC", s)
    s = s.replace(" ", " ").replace(" ", " ").replace(" ", " ").replace("­", "")
    s = s.translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"',
                                   "–": "-", "—": "-", "−": "-", "‐": "-", "‑": "-"}))
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"(?<=[a-z])- (?=[a-z])", "", s)


def html_text(raw: bytes) -> str:
    t = raw.decode("utf-8", errors="replace")
    t = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", t)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    return flat(html.unescape(t))


def pdf_text(path: Path) -> str:
    """The whole document as text, by poppler's pdftotext (already on the machine)."""
    r = subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"pdftotext failed on {path.name}")
    return flat(r.stdout.decode("utf-8", errors="replace"))


def bps_json_text(raw: bytes) -> str:
    """A BPS web-API record: its title and its text (abstract or news body), as a reader sees them."""
    d = (json.loads(raw) or {}).get("data") or {}
    body = " ".join(str(d.get(k) or "") for k in ("title", "abstract", "news"))
    return flat(html.unescape(re.sub(r"(?s)<[^>]+>", " ", body)))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _bps():
    sys.path.insert(0, str(CASE / "pipeline"))
    import revamp_who_common as C  # noqa: E402  (reads BPS_API_KEY from .env; never prints or writes it)
    return C


def save(sid: str, s: dict) -> tuple[Path | None, str]:
    """The raw copy of one source in STORE, and how it was obtained."""
    ext = EXT[s["kind"]]
    dest = STORE / f"{sid}.{ext}"
    if dest.exists():
        return dest, "kept"
    url = s.get("url") or ""
    if any(n in url for n in NEVER):
        return None, "never fetched (terms forbid it)"
    if s.get("case"):
        src = CASE / s["case"]
        if src.exists():
            shutil.copyfile(src, dest)
            return dest, "copied from this case's saved sources"
        return None, "the case's saved copy is missing"
    if s.get("research"):
        src = RESEARCH / s["research"]
        if src.exists():
            shutil.copyfile(src, dest)
            return dest, "copied from the research's saved copy"
    if s.get("bps_view"):
        model, ident, lang = s["bps_view"]
        j = _bps().bps_view(model, ident, lang=lang)
        if j and (j.get("data") or {}):
            dest.write_text(json.dumps(j, ensure_ascii=False))
            return dest, "read from BPS's web API"
        return None, "BPS's web API returned nothing"
    if s.get("bps_table"):
        var, y0, y1 = s["bps_table"]
        C = _bps()
        C.bps_table(var, (y0, y1), per_call=y1 - y0 + 1)
        src = C.RAW / "bps" / "0000" / f"var{var}_th{y0}-{y1}.json"
        if src.exists():
            shutil.copyfile(src, dest)
            return dest, "read from BPS's web API"
        return None, "BPS's web API returned nothing"
    if s.get("fetch"):
        cmd = ["curl", "-sS", "-L", "--max-time", "120", "-o", str(dest), "-w", "%{http_code}"]
        if s["fetch"] == "browser":
            cmd += ["-A", BROWSER_UA]
        r = subprocess.run(cmd + [url], capture_output=True, text=True)
        code = r.stdout.strip()
        if code == "200" and dest.exists() and dest.stat().st_size > 2000:
            return dest, "fetched"
        dest.unlink(missing_ok=True)
        return None, f"fetch failed (HTTP {code or r.stderr.strip()[:60]})"
    return None, "no way to obtain it"


def fetch(sources: dict) -> None:
    STORE.mkdir(parents=True, exist_ok=True)
    man = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    for sid, s in sources.items():
        raw, how = save(sid, s)
        if raw is not None and s["kind"] == "pdf" and not raw.read_bytes()[:5].startswith(b"%PDF"):
            raw.unlink()                                       # a login or error page saved under a PDF's name
            raw, how = None, "the saved copy is not a PDF"
        if raw is None:
            man[sid] = {"url": s.get("url"), "saved": False, "why": how}
            print(f"  {sid}: not saved: {how}")
            continue
        text = {"pdf": lambda: pdf_text(raw), "html": lambda: html_text(raw.read_bytes()),
                "bpsjson": lambda: bps_json_text(raw.read_bytes()),
                "bpstable": lambda: flat(raw.read_text())}[s["kind"]]()
        (STORE / f"{sid}.txt").write_text(text)
        prev = man.get(sid) or {}
        man[sid] = {"url": s.get("url"), "saved": True, "file": raw.name, "sha256": sha256(raw),
                    "how": prev.get("how") if how == "kept" and prev.get("how") else how, "text_chars": len(text)}
        print(f"  {sid}: {man[sid]['how']}, {len(text):,} characters of text")
    MANIFEST.write_text(json.dumps(man, indent=1, ensure_ascii=False))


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
    d = json.loads(raw.read_text())
    tahun = {str(x["label"]): x["val"] for x in d.get("tahun") or []}
    key = f"{t['vervar']}{t['var']}{t['turvar']}{tahun.get(str(t['year']), '?')}{t['turtahun']}"
    return (d.get("datacontent") or {}).get(key)


def check(facts: list[dict], sources: dict) -> dict:
    man = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    res = {}
    for f in facts:
        why = []
        s = sources.get(f["copy"])
        m = man.get(f["copy"]) or {}
        txt = STORE / f"{f['copy']}.txt"
        if s is None:
            why.append("names no known source")
        elif not m.get("saved") or not txt.exists():
            why.append(f"no saved copy of the source ({m.get('why', 'not fetched')})")
        elif sha256(STORE / m["file"]) != m["sha256"]:
            why.append("the saved copy changed after it was recorded")
        elif s.get("republisher"):
            why.append("came through a republisher; the primary source is not matched (D-G10)")
        else:
            body = flat(txt.read_text())
            for q in f.get("quotes") or []:
                if flat(q) not in body:
                    why.append(f"quote not found word for word: {q[:70]}")
            hay = flat(" ".join(f.get("quotes") or []))
            for name, v in (f.get("values") or {}).items():
                if f.get("table"):
                    cell = table_cell(STORE / m["file"], f["table"])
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
    if "--fetch" in sys.argv[1:]:
        fetch(sources)
        return
    res = check(facts, sources)
    STATUS.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    ok = [i for i, r in res.items() if r["ok"]]
    if "--check" in sys.argv[1:]:
        print(f"context: {len(ok)} of {len(facts)} facts verified")
        for i, r in res.items():
            if not r["ok"]:
                print(f"  held back {i}: {'; '.join(r['why'])}")
        return
    page = []
    for f in facts:
        if not res[f["id"]]["ok"]:
            continue
        s = sources[f["copy"]]
        rec = {k: f.get(k) for k in PAGE_FIELDS if k in f or k in ("source", "url")}
        rec["source"], rec["url"], rec["short"] = s["label"], s["url"], s.get("short") or s["label"].split(",")[0]
        page.append({k: v for k, v in rec.items() if v is not None})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # celios_report stays an empty slot until CELIOS's own reports are checked; the page renders what is in it
    OUT.write_text(json.dumps({"facts": page, "celios_report": doc.get("celios_report") or []}, indent=1,
                              ensure_ascii=False) + "\n")
    print(f"context.json: {len(page)} verified facts written, {len(facts) - len(page)} held back")
    for i, r in res.items():
        if not r["ok"]:
            print(f"  held back {i}: {'; '.join(r['why'])}")


if __name__ == "__main__":
    main()
