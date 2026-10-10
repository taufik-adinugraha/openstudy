// Shared helpers for build.mjs and check.mjs: the configured glTF-Transform IO and a reader for the
// downloaded originals that never follows a path out of the model's own folder.
//
// The originals are untrusted data. Nothing here executes anything from them: a GLB is parsed as
// bytes and JSON, and an external file it names is read only if it is a plain file name that exists
// in the same folder. Anything else (Terra's "..\Terra.fbm\*.tga", say) is treated as missing.
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO, GLB_BUFFER } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import draco3d from 'draco3dgltf';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';

export async function makeIO() {
  await MeshoptDecoder.ready;
  await MeshoptEncoder.ready;
  return new NodeIO()
    .registerExtensions(ALL_EXTENSIONS)
    .registerDependencies({
      'draco3d.decoder': await draco3d.createDecoderModule(),
      'draco3d.encoder': await draco3d.createEncoderModule(),
      'meshopt.decoder': MeshoptDecoder,
      'meshopt.encoder': MeshoptEncoder,
    });
}

// A 1x1 transparent PNG stands in for a missing image while reading; the texture is then removed.
const PLACEHOLDER =
  'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==';
const MISSING = '__missing_image__';

export function parseGLB(buf) {
  if (buf.length < 20 || buf.readUInt32LE(0) !== 0x46546c67) throw new Error('not a GLB file');
  if (buf.readUInt32LE(4) !== 2) throw new Error('GLB version is not 2');
  const end = Math.min(buf.readUInt32LE(8), buf.length);
  let off = 12;
  let json = null;
  let bin = null;
  while (off + 8 <= end) {
    const len = buf.readUInt32LE(off);
    const type = buf.readUInt32LE(off + 4);
    const data = buf.subarray(off + 8, off + 8 + len);
    if (type === 0x4e4f534a) json = JSON.parse(new TextDecoder().decode(data));
    else if (type === 0x004e4942 && bin === null) bin = new Uint8Array(data);
    off += 8 + len;
  }
  if (!json) throw new Error('GLB has no JSON chunk');
  return { json, bin };
}

function localFile(dir, uri) {
  let name;
  try {
    name = decodeURIComponent(uri);
  } catch {
    return null;
  }
  if (!name || name.includes('/') || name.includes('\\') || name.startsWith('.')) return null;
  const p = path.join(dir, name);
  return fs.existsSync(p) && fs.statSync(p).isFile() ? p : null;
}

// Reads a .glb or .gltf original. Returns { doc, missing: [uri...] }. A missing image leaves the
// materials that used it untextured instead of failing the whole model.
export async function readSource(io, file) {
  const dir = path.dirname(file);
  const buf = fs.readFileSync(file);
  const resources = {};
  let json;
  if (file.toLowerCase().endsWith('.glb')) {
    const g = parseGLB(buf);
    json = g.json;
    if (g.bin) resources[GLB_BUFFER] = g.bin;
  } else {
    json = JSON.parse(buf.toString('utf8'));
  }
  for (const b of json.buffers || []) {
    if (!b.uri || b.uri.startsWith('data:')) continue;
    const p = localFile(dir, b.uri);
    if (!p) throw new Error(`geometry buffer "${b.uri}" is missing`);
    resources[b.uri] = new Uint8Array(fs.readFileSync(p));
  }
  const missing = [];
  for (const im of json.images || []) {
    if (!im.uri || im.uri.startsWith('data:')) continue;
    const p = localFile(dir, im.uri);
    if (p) {
      resources[im.uri] = new Uint8Array(fs.readFileSync(p));
    } else {
      missing.push(im.uri);
      im.uri = PLACEHOLDER;
      im.name = MISSING;
      delete im.mimeType;
    }
  }
  const doc = await io.readJSON({ json, resources });
  for (const tex of doc.getRoot().listTextures()) {
    if (tex.getName() === MISSING) tex.dispose(); // detaches it from every material slot
  }
  return { doc, missing };
}
