"""Fetch each document (or use a local PDF), extract its text and confirm the quoted fragments. Usage: python3 docs.py <json>"""
import hashlib, html, json, os, re, subprocess, sys, unicodedata
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
os.makedirs("pages", exist_ok=True)
def norm(s):
    s = unicodedata.normalize("NFKC", html.unescape(s))
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("–", "-"), ("—", "-"), ("‐", "-"), ("‑", "-"), ("−", "-"), ("\xad", "")):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip().lower()
def text_of(src):
    if src.startswith("http"):
        f = "pages/" + hashlib.md5(src.encode()).hexdigest()
        if not os.path.exists(f) or os.path.getsize(f) < 1500:
            for ua in (None, UA):
                cmd = ["curl", "-sL", "--max-time", "60", "--compressed", src, "-o", f]
                if ua: cmd[1:1] = ["-A", ua]
                subprocess.run(cmd)
                if os.path.exists(f) and os.path.getsize(f) > 3000 and b"Just a moment" not in open(f, "rb").read(3000):
                    break
    else:
        f = src
    if not os.path.exists(f):
        return "", "missing"
    head = open(f, "rb").read(5)
    if head.startswith(b"%PDF"):
        out = subprocess.run(["pdftotext", "-layout", f, "-"], capture_output=True).stdout.decode("utf-8", "replace")
        return norm(out), "pdf"
    raw = open(f, "rb").read().decode("utf-8", "replace")
    if "Just a moment" in raw[:3000]:
        return "", "bot-check"
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    return norm(re.sub(r"(?s)<[^>]+>", " ", raw)), "html"
items = json.load(open(sys.argv[1], encoding="utf-8"))
for label, (src, frags) in items.items():
    t, kind = text_of(src)
    # tolerate line breaks inside words from pdftotext -layout: compare with spaces removed as a fallback
    t2 = t.replace(" ", "")
    res = [(fr, norm(fr) in t or norm(fr).replace(" ", "") in t2) for fr in frags]
    ok = sum(r for _, r in res)
    print(f"{label}: {ok}/{len(res)} [{kind}, {len(t)} chars]")
    for fr, r in res:
        if not r: print("    NOT FOUND:", fr[:110])
