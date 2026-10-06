"""Fetch each source and confirm the quoted fragments appear in its text. Usage: python3 check.py <file.json>
The json maps a label to [url, [fragments...]]. Pages are cached in ./pages/."""
import hashlib, html, json, os, re, subprocess, sys, unicodedata

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
os.makedirs("pages", exist_ok=True)

def norm(s):
    s = unicodedata.normalize("NFC", html.unescape(s))
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-").replace("\xa0", " ")
    return re.sub(r"\s+", " ", s).strip().lower()

def text_of(url):
    f = "pages/" + hashlib.md5(url.encode()).hexdigest()
    if not os.path.exists(f) or os.path.getsize(f) < 500:
        for ua in (None, UA):
            cmd = ["curl", "-sL", "--max-time", "40", "--compressed", url, "-o", f]
            if ua: cmd[1:1] = ["-A", ua]
            subprocess.run(cmd)
            if os.path.exists(f) and os.path.getsize(f) > 2000:
                break
    raw = open(f, "rb").read().decode("utf-8", "replace") if os.path.exists(f) else ""
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    return norm(re.sub(r"(?s)<[^>]+>", " ", raw)), len(raw)

items = json.load(open(sys.argv[1], encoding="utf-8"))
for label, (url, frags) in items.items():
    t, n = text_of(url)
    res = [(fr, norm(fr) in t) for fr in frags]
    ok = sum(1 for _, r in res if r)
    print(f"{label}: {ok}/{len(res)} found  ({n} chars)  {url[:90]}")
    for fr, r in res:
        if not r:
            print(f"    MISSING: {fr[:110]}")
