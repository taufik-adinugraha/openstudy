import re, html, sys, json, urllib.request, time
slugs = sys.argv[2:]
out = {}
for slug in slugs:
    url = f"https://science.nasa.gov/3d-resources/{slug}/"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8.7.1"}), timeout=60) as r:
            s = r.read().decode("utf-8", "replace")
    except Exception as e:
        out[slug] = {"error": str(e)}; continue
    links = sorted(set(re.findall(r'href="(https://assets\.science\.nasa\.gov/[^"]+)"', s)))
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S)
    t = re.sub(r'<[^>]+>', '\n', t); t = html.unescape(t)
    lines = [l.strip() for l in t.split('\n') if l.strip()]
    # find main block: from h1 title onwards
    try:
        i = next(k for k, l in enumerate(lines) if l.lower().startswith('3d resources') or l == '3D Resources')
    except StopIteration:
        i = 0
    block = []
    for k, l in enumerate(lines):
        if any(x in l for x in ['Credit', 'Contributor', 'Source', 'Download', 'Polygon', 'File', 'Format', 'Created', 'Published', 'NASA/', 'Description']):
            block.append(l)
    # crude: take text around 'Download'
    j = next((k for k, l in enumerate(lines) if 'Download' in l), None)
    ctx = lines[max(0, (j or 0) - 40):(j or 0) + 15]
    out[slug] = {"links": links, "ctx": ctx}
    time.sleep(0.5)
json.dump(out, open(sys.argv[1], 'w'), indent=1)
