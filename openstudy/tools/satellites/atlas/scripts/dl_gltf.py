# usage: dl_gltf.py dest_root out.json name=url ...
import json, sys, os, hashlib, urllib.request, urllib.parse, time
dest, outj = sys.argv[1], sys.argv[2]
res = {}
def get(url):
    for a in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'curl/8.7.1'}), timeout=180) as r:
                return r.read()
        except Exception as e:
            err = e; time.sleep(2)
    raise err
for arg in sys.argv[3:]:
    name, url = arg.split('=', 1)
    d = os.path.join(dest, name); os.makedirs(d, exist_ok=True)
    files = []
    try:
        b = get(url)
        fn = os.path.basename(urllib.parse.urlparse(url).path)
        open(os.path.join(d, fn), 'wb').write(b)
        files.append((fn, len(b), hashlib.sha256(b).hexdigest()))
        js = json.loads(b.decode('utf-8'))
        uris = [x.get('uri') for x in js.get('buffers', []) + js.get('images', []) if x.get('uri') and not x['uri'].startswith('data:')]
        for u in uris:
            if '://' in u or u.startswith('/') or '..' in u:
                files.append((u, None, 'SKIPPED-nonrelative')); continue
            uu = urllib.parse.urljoin(url, urllib.parse.quote(u))
            try:
                bb = get(uu)
            except Exception as e:
                files.append((u, None, 'MISSING ' + repr(e))); continue
            p = os.path.join(d, u); os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'wb').write(bb)
            files.append((u, len(bb), hashlib.sha256(bb).hexdigest()))
        res[name] = {'url': url, 'files': files, 'total_bytes': sum(f[1] or 0 for f in files)}
    except Exception as e:
        res[name] = {'url': url, 'error': repr(e)}
    print(name, res[name].get('total_bytes'), res[name].get('error', ''), [f for f in files if f[1] is None])
json.dump(res, open(outj, 'w'), indent=1)
