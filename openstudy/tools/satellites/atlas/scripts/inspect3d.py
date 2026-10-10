import json, struct, sys, os, hashlib
def glb_info(path):
    b = open(path, 'rb').read()
    magic, ver, length = struct.unpack_from('<4sII', b, 0)
    if magic != b'glTF': return {'error': 'not glb'}
    off = 12; js = None; binlen = 0
    while off < len(b):
        clen, ctype = struct.unpack_from('<I4s', b, off); off += 8
        if ctype == b'JSON': js = json.loads(b[off:off+clen].decode('utf-8'))
        elif ctype == b'BIN\x00': binlen = clen
        off += clen
    return summarize(js, {'glb_version': ver, 'bin_bytes': binlen})
def gltf_info(path):
    js = json.load(open(path, encoding='utf-8'))
    return summarize(js, {})
def summarize(js, extra):
    acc = js.get('accessors', [])
    tris = 0; verts = 0; prims = 0; mins = [1e30]*3; maxs = [-1e30]*3
    for m in js.get('meshes', []):
        for p in m.get('primitives', []):
            prims += 1
            mode = p.get('mode', 4)
            pos = p.get('attributes', {}).get('POSITION')
            if pos is not None:
                a = acc[pos]; verts += a.get('count', 0)
                if a.get('min') and a.get('max'):
                    for i in range(3): mins[i] = min(mins[i], a['min'][i]); maxs[i] = max(maxs[i], a['max'][i])
            if 'indices' in p and p['indices'] is not None:
                n = acc[p['indices']].get('count', 0)
            else:
                n = acc[pos].get('count', 0) if pos is not None else 0
            if mode == 4: tris += n // 3
            elif mode in (5, 6): tris += max(0, n - 2)
    imgs = []
    bvs = js.get('bufferViews', [])
    for im in js.get('images', []):
        size = bvs[im['bufferView']].get('byteLength') if 'bufferView' in im else None
        imgs.append({'mime': im.get('mimeType'), 'uri': (im.get('uri') or '')[:80] or None, 'bytes': size})
    nodes = [n.get('name') for n in js.get('nodes', []) if n.get('name')]
    info = {'generator': js.get('asset', {}).get('generator'), 'copyright': js.get('asset', {}).get('copyright'),
            'extras': js.get('asset', {}).get('extras'),
            'extensionsUsed': js.get('extensionsUsed', []), 'meshes': len(js.get('meshes', [])), 'primitives': prims,
            'triangles': tris, 'vertices': verts, 'materials': len(js.get('materials', [])), 'textures': len(js.get('textures', [])),
            'images': imgs, 'nodes': len(js.get('nodes', [])), 'animations': len(js.get('animations', [])),
            'node_names_sample': nodes[:25], 'buffers': [ (bf.get('uri') or '<glb>')[:80] for bf in js.get('buffers', [])],
            'bbox_extent': [round(maxs[i]-mins[i], 4) for i in range(3)] if maxs[0] > -1e30 else None}
    info.update(extra); return info
def stl_info(path):
    b = open(path, 'rb').read()
    if b[:5].lower() == b'solid' and b'facet' in b[:1000]:
        return {'stl': 'ascii', 'triangles': b.count(b'facet normal')}
    n = struct.unpack_from('<I', b, 80)[0]
    return {'stl': 'binary', 'triangles': n, 'consistent': 84 + 50*n == len(b)}
out = {}
for p in sys.argv[2:]:
    try:
        if p.endswith('.glb'): i = glb_info(p)
        elif p.endswith('.gltf'): i = gltf_info(p)
        elif p.endswith('.stl'): i = stl_info(p)
        else: i = {}
    except Exception as e:
        i = {'error': repr(e)}
    i['bytes'] = os.path.getsize(p); i['sha256'] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    out[p] = i
json.dump(out, open(sys.argv[1], 'w'), indent=1)
for p, i in out.items():
    print(os.path.basename(p), '|', i.get('bytes'), '| tris', i.get('triangles'), '| tex', i.get('textures'), [ (x['mime'], x['bytes']) for x in i.get('images', [])][:6], '| ext', i.get('extensionsUsed'), '| gen', i.get('generator'), '| ©', i.get('copyright'), '| bbox', i.get('bbox_extent'))
