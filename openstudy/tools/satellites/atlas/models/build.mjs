// Builds one web-ready GLB per output in config.json.
//
//   node build.mjs <models.json> <config.json> <originals dir> <stage dir> <out dir> [only-output ...]
//
// For each model: check the original's sha256 against models.json (STL models come from
// <stage>, written by stl_to_glb.py), then
//   1. drop broken external texture links (the material renders untextured), animations,
//      cameras and lights, the PNG/JPEG fallbacks that sit beside WebP textures, and any part
//      config.json names in drop_meshes (with its reason);
//   2. remove duplicate textures, then duplicate meshes, accessors and materials (names kept,
//      so per-instrument materials such as Aqua (C)'s survive);
//   3. weld identical vertices, remove zero-area triangles, fix the two material faults below
//      (fixMaterials), centre the model's box at the origin and scale its longest side to
//      config.target.longest_side (glTF's +Y stays up);
//   4. textures to WebP, at most config.target.max_texture_px on a side (EXT_texture_webp);
//   5. geometry compressed as config.target.geometry says: "draco" (KHR_draco_mesh_compression,
//      read by three.js's DRACOLoader) or "meshopt" (EXT_meshopt_compression, read by
//      GLTFLoader.setMeshoptDecoder). Draco is used: this server does not gzip .glb, and without
//      gzip the meshopt files came out 1.7 times larger (18.3 MB against 10.6 MB for all 36);
//   6. write <out>/<output>.glb with the credit line in asset.copyright, and a record of what was
//      done in <out>/build.json.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import sharp from 'sharp';
import { getBounds, PropertyType, Logger } from '@gltf-transform/core';
import { KHRLightsPunctual, KHRDracoMeshCompression } from '@gltf-transform/extensions';
import { dedup, prune, weld, textureCompress, meshopt, draco, listTextureInfoByMaterial } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import { makeIO, readSource } from './lib.mjs';

const [modelsPath, configPath, originals, stage, out, ...only] = process.argv.slice(2);
const models = JSON.parse(fs.readFileSync(modelsPath, 'utf8'));
const config = JSON.parse(fs.readFileSync(configPath, 'utf8'));
const T = config.target;
fs.mkdirSync(out, { recursive: true });

const sha256 = (buf) => crypto.createHash('sha256').update(buf).digest('hex');

// A triangle with two corners at the same point has no area. Some originals carry
// thousands (Landsat 8 has a primitive of 6,632 triangles on 5 vertices, which Draco refuses).
// Remove them, and any primitive left empty. Returns the number of triangles removed.
function dropDegenerate(doc) {
  let removed = 0;
  for (const mesh of doc.getRoot().listMeshes()) {
    for (const prim of mesh.listPrimitives()) {
      const idx = prim.getIndices();
      if (prim.getMode() !== 4 || !idx) continue;
      const a = idx.getArray();
      const pos = prim.getAttribute('POSITION');
      const p = [0, 0, 0], q = [0, 0, 0];
      const same = (i, j) => {
        if (i === j) return true;
        pos.getElement(i, p);
        pos.getElement(j, q);
        return p[0] === q[0] && p[1] === q[1] && p[2] === q[2];
      };
      const keep = [];
      for (let i = 0; i + 2 < a.length; i += 3) {
        if (!same(a[i], a[i + 1]) && !same(a[i + 1], a[i + 2]) && !same(a[i], a[i + 2])) keep.push(a[i], a[i + 1], a[i + 2]);
      }
      if (keep.length === a.length) continue;
      removed += (a.length - keep.length) / 3;
      if (keep.length === 0) {
        prim.dispose();
        continue;
      }
      const out = doc.createAccessor().setType('SCALAR').setBuffer(idx.getBuffer())
        .setArray(new a.constructor(keep));
      prim.setIndices(out);
    }
    if (mesh.listPrimitives().length === 0) mesh.dispose();
  }
  return removed;
}

// Two faults some originals carry that the glTF validator reports as errors:
// - a textured material on a part with no texture coordinates (QuikSCAT 5 parts, Jason-1 and
//   OSTM/Jason-2 one each): that part gets its own copy of the material without the textures,
//   its colour multiplied by the colour texture's average, so it keeps the texture's overall
//   colour instead of whatever single texel a browser would sample;
// - colour factors a rounding step above 1 (GOES-R: 1.0000001): clamped to [0, 1].
// Returns the number of parts given an untextured material.
const CORE_SLOTS = ['BaseColor', 'Emissive', 'Normal', 'Occlusion', 'MetallicRoughness'];
async function fixMaterials(doc) {
  const clamp = (v) => Math.min(1, Math.max(0, v));
  for (const m of doc.getRoot().listMaterials()) {
    m.setBaseColorFactor(m.getBaseColorFactor().map(clamp));
    m.setEmissiveFactor(m.getEmissiveFactor().map(clamp));
    m.setMetallicFactor(clamp(m.getMetallicFactor()));
    m.setRoughnessFactor(clamp(m.getRoughnessFactor()));
  }
  let fixed = 0;
  for (const mesh of doc.getRoot().listMeshes()) {
    for (const prim of mesh.listPrimitives()) {
      const m = prim.getMaterial();
      if (!m) continue;
      const lacks = (info) => !prim.getAttribute(`TEXCOORD_${info.getTexCoord()}`);
      if (!listTextureInfoByMaterial(m).some(lacks)) continue;
      const copy = m.clone();
      const base = copy.getBaseColorTexture();
      if (base && lacks(copy.getBaseColorTextureInfo())) {
        const { channels } = await sharp(Buffer.from(base.getImage())).stats();
        const lin = (c) => ((c /= 255) <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));
        const f = copy.getBaseColorFactor();
        copy.setBaseColorFactor([0, 1, 2].map((i) => f[i] * lin(channels[i].mean)).concat(f[3]));
      }
      for (const slot of CORE_SLOTS) {
        if (copy[`get${slot}Texture`]() && lacks(copy[`get${slot}TextureInfo`]())) copy[`set${slot}Texture`](null);
      }
      if (listTextureInfoByMaterial(copy).some(lacks)) throw new Error(`material ${m.getName()}: an extension texture needs coordinates the part lacks`);
      prim.setMaterial(copy);
      fixed++;
    }
  }
  return fixed;
}

const byKey = new Map();
for (const s of models.satellites) {
  const m = s.model || {};
  if (s.status === 'usable' && m.model_key && !byKey.has(m.model_key)) byKey.set(m.model_key, m);
}

const io = await makeIO();
const records = {};
const prevPath = path.join(out, 'build.json');
if (only.length && fs.existsSync(prevPath)) Object.assign(records, JSON.parse(fs.readFileSync(prevPath, 'utf8')).outputs);

let failed = 0;
for (const [key, spec] of Object.entries(config.models)) {
  const rec = byKey.get(key);
  if (!rec) throw new Error(`config names ${key}, which is not a usable model in models.json`);
  for (const [name, job] of Object.entries(spec.outputs)) {
    if (only.length && !only.includes(name)) continue;
    if (spec.exclude) {
      records[name] = { model_key: key, excluded: spec.exclude };
      console.log(`  ${name}: excluded (${spec.exclude})`);
      continue;
    }
    const t0 = Date.now();
    try {
      let file;
      if (job.stl) {
        file = path.join(stage, `${name}.glb`);
      } else {
        const folder = path.relative(models.downloads_dir, rec.local_copy).split(path.sep)[0];
        const f = rec.files.find((x) => x.name.toLowerCase().endsWith('.glb'));
        file = path.join(originals, folder, f.name);
        const got = sha256(fs.readFileSync(file));
        if (got !== f.sha256) throw new Error(`${f.name}: sha256 ${got.slice(0, 12)} is not models.json's ${f.sha256.slice(0, 12)}`);
      }
      const { doc, missing } = await readSource(io, file);
      doc.setLogger(new Logger(Logger.Verbosity.WARN));
      const root = doc.getRoot();
      const before = { bytes: fs.statSync(file).size, textures: root.listTextures().length };

      // 1. what the page will not use
      root.listAnimations().forEach((a) => a.dispose());
      root.listCameras().forEach((c) => c.dispose());
      // Draco is decoded on reading; the output uses meshopt instead, so the extension goes too.
      const drop = [KHRLightsPunctual.EXTENSION_NAME, KHRDracoMeshCompression.EXTENSION_NAME];
      for (const ext of root.listExtensionsUsed()) if (drop.includes(ext.extensionName)) ext.dispose();
      // parts that are not the spacecraft (config.models[key].drop_meshes, each with its reason)
      const dropNames = spec.drop_meshes ? spec.drop_meshes.names : [];
      let dropped = 0;
      for (const n of root.listNodes()) {
        if (n.getMesh() && (dropNames.includes(n.getName()) || dropNames.includes(n.getMesh().getName()))) {
          n.dispose();
          dropped++;
        }
      }
      if (dropped !== dropNames.length) throw new Error(`drop_meshes matched ${dropped} of ${dropNames.length} parts`);
      const scene = root.getDefaultScene() || root.listScenes()[0];
      root.listScenes().filter((s) => s !== scene).forEach((s) => s.dispose());
      root.setDefaultScene(scene);
      await doc.transform(prune());

      // 2. duplicates
      await doc.transform(
        dedup({ propertyTypes: [PropertyType.TEXTURE], keepUniqueNames: false }),
        dedup({ propertyTypes: [PropertyType.ACCESSOR, PropertyType.MESH, PropertyType.MATERIAL], keepUniqueNames: true }),
        prune(),
        weld(),
      );
      const degenerate = dropDegenerate(doc);
      const untextured = await fixMaterials(doc);
      await doc.transform(dedup({ propertyTypes: [PropertyType.MATERIAL], keepUniqueNames: true }), prune());

      // 3. centre and scale under one new root node
      const wrapper = doc.createNode(name);
      for (const child of scene.listChildren()) {
        scene.removeChild(child);
        wrapper.addChild(child);
      }
      scene.addChild(wrapper);
      const b = getBounds(scene);
      const extent = b.max.map((v, i) => v - b.min[i]);
      const centre = b.max.map((v, i) => (v + b.min[i]) / 2);
      const s = T.longest_side / Math.max(...extent);
      wrapper.setScale([s, s, s]).setTranslation(centre.map((c) => -c * s));

      // 4. textures
      const texBefore = root.listTextures().map((t) => `${t.getMimeType().replace('image/', '')} ${(t.getSize() || ['?']).join('x')}`);
      if (root.listTextures().length) {
        await doc.transform(
          textureCompress({ encoder: sharp, targetFormat: T.texture_format, resize: [T.max_texture_px, T.max_texture_px] }),
        );
      }
      const texAfter = root.listTextures().map((t) => `${t.getMimeType().replace('image/', '')} ${(t.getSize() || ['?']).join('x')}`);

      // 5. geometry
      if (T.geometry === 'draco') await doc.transform(draco({ method: 'edgebreaker' }));
      else if (T.geometry === 'meshopt') await doc.transform(meshopt({ encoder: MeshoptEncoder, level: 'high' }));
      else throw new Error(`unknown target.geometry ${T.geometry}`);

      // 6. write
      root.getAsset().copyright = rec.credit;
      const glb = Buffer.from(await io.writeBinary(doc));
      fs.writeFileSync(path.join(out, `${name}.glb`), glb);
      records[name] = {
        model_key: key,
        source: path.relative(originals, file).startsWith('..') ? `stage:${path.basename(file)}` : path.relative(originals, file),
        source_bytes: before.bytes,
        source_extent: extent.map((v) => +v.toPrecision(5)),
        scale_to_output: +s.toPrecision(6),
        broken_texture_links_removed: missing,
        parts_dropped: dropNames,
        degenerate_triangles_removed: degenerate,
        parts_without_texture_coordinates_untextured: untextured,
        textures_in: before.textures,
        textures_before_resize: texBefore,
        textures_out: texAfter,
        bytes: glb.length,
        sha256: sha256(glb),
        seconds: +((Date.now() - t0) / 1000).toFixed(1),
      };
      console.log(`  ${name}.glb  ${(glb.length / 1048576).toFixed(2)} MB  (from ${(before.bytes / 1048576).toFixed(2)} MB; textures ${texBefore.length} -> ${texAfter.length}${missing.length ? `; ${missing.length} broken texture links removed` : ''}${dropped ? `; ${dropped} stray parts dropped` : ''}${degenerate ? `; ${degenerate} zero-area triangles removed` : ''}${untextured ? `; ${untextured} parts without texture coordinates untextured` : ''})`);
    } catch (e) {
      failed++;
      records[name] = { model_key: key, error: String(e && e.message ? e.message : e) };
      console.log(`  ${name}: FAILED: ${records[name].error}`);
    }
  }
}
fs.writeFileSync(prevPath, JSON.stringify({ target: T, outputs: records }, null, 1) + '\n');
process.exit(failed ? 1 : 0);
