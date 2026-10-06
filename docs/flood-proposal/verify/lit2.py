import json, re, html, subprocess, unicodedata
def get(u):
    r = subprocess.run(["curl", "-s", "--max-time", "40", u], capture_output=True, text=True)
    try: return json.loads(r.stdout)
    except Exception: return {}
def norm(s):
    s = unicodedata.normalize("NFKC", html.unescape(s or ""))
    for a, b in (("’", "'"), ("‐", "-"), ("‑", "-"), ("–", "-"), ("−", "-")): s = s.replace(a, b)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip().lower()
P = [("WILSON16", "10.1371/journal.pbio.1002415", ["southeast asia as the cloudiest regions of the world"]),
     ("THA22", "10.3390/w14131981", ["the root mean square error (rmse) of sentinel-2 was 6.00 m"]),
     ("LI24", "10.1002/esp.5918", ["extracting sandbar contours from sentinel-2 images"]),
     ("GRUEL21", "10.3390/w13172331", ["detects sand mining by barges almost in real-time"]),
     ("LANGHORST23", "10.1029/2022JF006774", ["riverbank erosion for rivers wider than 150 m"])]
import sys
if len(sys.argv) > 1:
    P.append(("FENG22", sys.argv[1], ["cannot reliably measure changing widths on rivers narrower than 90 m", "37% of global river segments show significant temporal trends in width"]))
for key, doi, frags in P:
    m = get("https://api.crossref.org/works/" + doi).get("message", {})
    ab = norm(m.get("abstract", ""))
    yr = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
    t = norm(" ".join(m.get("title") or []))
    miss = [f for f in frags if f not in ab]
    print(f"{key}: {yr} | {t[:90]} | {m.get('container-title', [''])[0][:40]} | first {((m.get('author') or [{}])[0]).get('family')} | quotes {len(frags)-len(miss)}/{len(frags)}")
    for f in miss: print("    not in Crossref abstract:", f)
