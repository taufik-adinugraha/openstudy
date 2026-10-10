import json, sys, time, urllib.request, urllib.parse
# usage: sf_search.py inventory.json out.json
inv = json.load(open(sys.argv[1]))
out = {}
seen_q = {}
def q(term):
    if term in seen_q: return seen_q[term]
    url = "https://api.sketchfab.com/v3/search?" + urllib.parse.urlencode({"type": "models", "q": term, "count": 24})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8.7.1"}), timeout=60) as r:
                d = json.load(r)
            break
        except Exception as e:
            time.sleep(3); d = {"results": [], "error": str(e)}
    res = []
    for m in d.get("results", []):
        lic = m.get("license")
        if isinstance(lic, dict): lic = lic.get("slug") or lic.get("label")
        res.append({"name": m.get("name"), "user": m["user"]["username"], "display": m["user"].get("displayName"),
                    "license": lic, "downloadable": m.get("isDownloadable"), "url": m.get("viewerUrl"),
                    "uid": m.get("uid"), "faces": m.get("faceCount"), "vertices": m.get("vertexCount")})
    seen_q[term] = res
    time.sleep(0.6)
    return res
for s in inv["satellites"]:
    terms = [s["name"].split(" (")[0]] + [a for a in (s.get("aka") or []) if len(a) > 3]
    hits = {}
    for t in terms[:3]:
        for r in q(t + " satellite") + q(t):
            hits[r["uid"]] = r
    out[s["id"]] = list(hits.values())
json.dump(out, open(sys.argv[2], "w"), indent=1)
print("done", len(out))
