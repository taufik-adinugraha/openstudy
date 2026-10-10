import json, sys, os, hashlib, urllib.request, urllib.parse, re, time
rows = json.load(open(sys.argv[1])); dest = sys.argv[2]; outj = sys.argv[3]
res = []
for folder, fname, size in rows:
    if not fname.endswith(('.glb', '.stl')): continue
    printable = folder.startswith('PRINT:')
    f = folder[6:] if printable else folder
    top = '3D Printing' if printable else '3D Models'
    slug = 'nasa3d_' + re.sub(r'[^a-z0-9]+', '-', (f + ('-print' if printable else '')).lower()).strip('-')
    d = os.path.join(dest, slug); os.makedirs(d, exist_ok=True)
    url = 'https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/' + urllib.parse.quote(f'{top}/{f}/{fname}')
    p = os.path.join(d, fname)
    if not (os.path.exists(p) and os.path.getsize(p) == size):
        for a in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'curl/8.7.1'}), timeout=180) as r, open(p, 'wb') as o:
                    o.write(r.read())
                break
            except Exception as e:
                print('retry', fname, e); time.sleep(3)
    b = open(p, 'rb').read()
    res.append({'folder': d, 'file': fname, 'url': url, 'bytes': len(b), 'expected': size, 'sha256': hashlib.sha256(b).hexdigest()})
    print(len(b) == size, len(b), fname)
json.dump(res, open(outj, 'w'), indent=1)
