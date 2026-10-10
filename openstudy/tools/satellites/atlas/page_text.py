"""Read a web page or PDF as plain text, to copy a quote from it verbatim or to confirm one.

    python3 -I page_text.py URL                      print the page text (first 4,000 characters)
    python3 -I page_text.py URL --grep REGEX         print every match, with the text around it
    python3 -I page_text.py URL --find "a quote"     say whether the quote is on the page
    python3 -I page_text.py URL --all                print the whole page text

Options: --cache DIR (where pages are kept; default $TMPDIR/atlas-page-cache), --refresh (fetch
again), --context N (characters shown around a --grep match; default 300).

Pages are fetched with curl (a browser User-Agent first, curl's own if that is refused) and PDFs
are read with pdftotext. A quote is "on the page" when, after normalising case, spaces, dashes,
quote marks and the micro sign, every part of it (parts are split at "...", "…" or "[...]")
is found in the page text. check_instruments.py --fetch uses the same test.
"""
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/128.0 Safari/537.36")
BLOCK = {"p", "div", "br", "li", "ul", "ol", "tr", "table", "h1", "h2", "h3", "h4", "h5", "h6",
         "section", "article", "header", "footer", "dt", "dd", "blockquote", "pre", "figcaption",
         "caption", "hr", "main", "aside", "nav", "form"}
SKIP = {"script", "style", "noscript", "svg", "template", "head"}


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
        elif tag in BLOCK:
            self.out.append("\n")
        elif tag in ("td", "th"):
            self.out.append(" | ")

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag in BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def html_to_text(raw: bytes, ctype: str) -> str:
    m = re.search(r"charset=([\w-]+)", ctype or "", re.I) or \
        re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", raw[:4000], re.I)
    enc = m.group(1) if m else "utf-8"
    if isinstance(enc, bytes):
        enc = enc.decode("ascii", "ignore")
    try:
        s = raw.decode(enc, errors="replace")
    except LookupError:
        s = raw.decode("utf-8", errors="replace")
    p = _Text()
    p.feed(s)
    text = html.unescape("".join(p.out))
    lines = [re.sub(r"[ \t\r\f\v ]+", " ", ln).strip() for ln in text.split("\n")]
    return "\n".join(ln for ln in lines if ln)


def cache_dir(arg=None):
    d = arg or os.environ.get("ATLAS_PAGE_CACHE") or os.path.join(tempfile.gettempdir(), "atlas-page-cache")
    os.makedirs(d, exist_ok=True)
    return d


def _curl(url, raw_path, ua):
    cmd = ["curl", "-sSL", "--compressed", "--max-time", "90", "-o", raw_path,
           "-w", "%{http_code}\t%{content_type}\t%{url_effective}"]
    if ua:
        cmd += ["-A", ua]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True)
    parts = (r.stdout or "").split("\t")
    code = int(parts[0]) if parts and parts[0].isdigit() else 0
    return code, (parts[1] if len(parts) > 1 else ""), (parts[2] if len(parts) > 2 else url)


def page_text(url, cache=None, refresh=False):
    """(text, meta) for a URL; meta has http code, content type, final url, error."""
    d = cache_dir(cache)
    key = hashlib.sha1(url.encode()).hexdigest()
    txt_p, meta_p, raw_p = (os.path.join(d, key + ext) for ext in (".txt", ".json", ".raw"))
    if not refresh and os.path.exists(txt_p) and os.path.exists(meta_p):
        return open(txt_p, encoding="utf-8").read(), json.load(open(meta_p))
    tmp = raw_p + f".{os.getpid()}"
    code, ctype, final = _curl(url, tmp, UA)
    if code in (0, 401, 403, 406, 429) or not os.path.exists(tmp) or os.path.getsize(tmp) == 0:
        code, ctype, final = _curl(url, tmp, None)
    meta = {"url": url, "code": code, "content_type": ctype, "final_url": final, "error": None}
    text = ""
    if not os.path.exists(tmp) or code >= 400 or code == 0:
        meta["error"] = f"http {code}"
    else:
        raw = open(tmp, "rb").read()
        if raw[:5] == b"%PDF-" or "pdf" in (ctype or "").lower():
            r = subprocess.run(["pdftotext", "-enc", "UTF-8", tmp, "-"], capture_output=True)
            text = r.stdout.decode("utf-8", errors="replace")
            meta["content_type"] = "application/pdf"
        else:
            text = html_to_text(raw, ctype)
        if len(text.strip()) < 200:
            meta["error"] = "little or no text (page may need JavaScript)"
    if os.path.exists(tmp):
        os.replace(tmp, raw_p)
    with open(txt_p + ".part", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(txt_p + ".part", txt_p)
    with open(meta_p + ".part", "w") as f:
        json.dump(meta, f)
    os.replace(meta_p + ".part", meta_p)
    return text, meta


_TRANS = str.maketrans({"‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-",
                        "−": "-", "‘": "'", "’": "'", "“": '"', "”": '"',
                        "µ": "μ", " ": " ", " ": " ", " ": " ",
                        " ": " ", " ": " ", "­": "", "​": "", "ﬁ": "fi",
                        "ﬂ": "fl", "×": "x", "′": "'", "″": '"'})


def norm(s: str) -> str:
    s = s.translate(_TRANS).lower()
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s*-\s*", "-", s)          # "0.4 - 0.7" and "0.4-0.7" are the same
    return s.strip()


def squash(s: str) -> str:
    return re.sub(r"[\s\-|]+", "", norm(s))


SPLIT = re.compile(r"\s*(?:\.\.\.|…|\[\s*\.\.\.\s*\]|\[…\])\s*")


def quote_parts(quote: str):
    return [p.strip(" '\"") for p in SPLIT.split(quote) if len(p.strip(" '\"")) >= 4]


def find_quote(quote: str, text: str):
    """Parts of the quote that are NOT on the page (empty list: the whole quote is there)."""
    nt, st = norm(text), squash(text)
    missing = []
    for part in quote_parts(quote):
        if norm(part) in nt or squash(part) in st:
            continue
        missing.append(part)
    return missing


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    url, args = argv[0], argv[1:]
    opt = {}
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--grep", "--find", "--cache", "--context"):
            opt[a] = args[i + 1]
            i += 2
        else:
            opt[a] = True
            i += 1
    text, meta = page_text(url, opt.get("--cache"), bool(opt.get("--refresh")))
    print(f"# {meta['url']}  http {meta['code']}  {meta['content_type']}  {len(text)} characters"
          + (f"  ERROR: {meta['error']}" if meta.get("error") else ""))
    if "--grep" in opt:
        ctx = int(opt.get("--context", 300))
        flat = re.sub(r"\s+", " ", text)
        n = 0
        for m in re.finditer(opt["--grep"], flat, re.I):
            n += 1
            a, b = max(0, m.start() - ctx), min(len(flat), m.end() + ctx)
            print(f"--- match {n} ---\n{flat[a:b]}\n")
            if n >= 40:
                print("(stopped at 40 matches)")
                break
        if not n:
            print("no match")
    elif "--find" in opt:
        missing = find_quote(opt["--find"], text)
        print("FOUND" if not missing else "NOT FOUND: " + " || ".join(missing))
    elif opt.get("--all"):
        print(text)
    else:
        print(text[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
