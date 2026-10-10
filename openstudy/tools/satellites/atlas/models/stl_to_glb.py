"""Turn the atlas's 3D-printing STL files into plain GLB files that build.mjs then compresses.

    python -I stl_to_glb.py <models.json> <config.json> <originals dir> <stage dir>

For every model in config.json that has an "stl" block (and no "exclude"): check each source file's sha256 against
models.json, read the STL (binary or ASCII; data only), merge duplicate vertices, split normals at
sharp edges (30 degrees) so flat faces stay flat and curved ones stay smooth, apply the part's
"transform" if config gives one (a 4x4 matrix, row-major, millimetres: how a kit's part is placed
in the assembled model), turn the print's
Z-up into glTF's +Y up, give each part its material, and write <stage>/<key>.glb. The print's
own size (millimetres) and, where the source states a print scale, the real size in metres are
written beside it as <stage>/<key>.json.

Run with python -I: the originals are untrusted data and must not shadow any module.
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial

# Plain materials. "neutral" is the default for shape-only print files; the others are used only
# where a part's own file name gives its colour (Sentinel-1: Gold, Silver, White).
MATERIALS = {
    "neutral": dict(baseColorFactor=[184, 184, 180, 255], metallicFactor=0.0, roughnessFactor=0.65),
    "gold": dict(baseColorFactor=[201, 154, 62, 255], metallicFactor=0.55, roughnessFactor=0.45),
    "silver": dict(baseColorFactor=[196, 198, 202, 255], metallicFactor=0.6, roughnessFactor=0.4),
    "white": dict(baseColorFactor=[232, 232, 228, 255], metallicFactor=0.0, roughnessFactor=0.7),
    "dark": dict(baseColorFactor=[62, 64, 70, 255], metallicFactor=0.2, roughnessFactor=0.5),
}

# Print files are modelled with +Z up (the print bed is the XY plane); glTF is +Y up.
Z_UP_TO_Y_UP = np.array(
    [[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], dtype=float
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_part(path: Path, transform) -> trimesh.Trimesh:
    with path.open("rb") as f:
        mesh = trimesh.load(f, file_type="stl", force="mesh", process=True)
    mesh.merge_vertices()
    mesh.remove_unreferenced_vertices()
    if transform is not None:
        mesh.apply_transform(np.asarray(transform, dtype=float).reshape(4, 4))
    return mesh


def main() -> int:
    models_json, config_json, originals, stage = (Path(a) for a in sys.argv[1:5])
    models = json.loads(models_json.read_text())
    config = json.loads(config_json.read_text())
    stage.mkdir(parents=True, exist_ok=True)

    # model_key -> the record models.json gives for it (files, hashes, local folder)
    by_key = {}
    for sat in models["satellites"]:
        m = sat.get("model") or {}
        if sat.get("status") == "usable" and m.get("model_key"):
            by_key.setdefault(m["model_key"], m)

    for key, spec in config["models"].items():
        if spec.get("exclude"):
            continue
        for out_name, job in spec.get("outputs", {}).items():
            stl = job.get("stl")
            if not stl:
                continue
            rec = by_key[key]
            folder = originals / Path(rec["local_copy"]).relative_to(models["downloads_dir"]).parts[0]
            hashes = {f["name"]: f["sha256"] for f in rec["files"]}
            scene = trimesh.Scene()
            for part in stl["parts"]:
                src = folder / part["file"]
                want = hashes.get(part["file"])
                got = sha256(src)
                if want != got:
                    print(f"  {key}: {part['file']} sha256 {got[:12]} does not match models.json {str(want)[:12]}")
                    return 1
                mesh = load_part(src, part.get("transform"))
                mat = MATERIALS[part.get("material", "neutral")]
                mesh = trimesh.graph.smooth_shade(mesh, angle=np.radians(30))
                mesh.visual = trimesh.visual.TextureVisuals(
                    material=PBRMaterial(name=part.get("material", "neutral"), **mat)
                )
                scene.add_geometry(mesh, node_name=part.get("name", Path(part["file"]).stem),
                                   geom_name=part.get("name", Path(part["file"]).stem))
            # The print's extent before any rotation (millimetres, as the STL is drawn).
            lo, hi = scene.bounds
            print_mm = (hi - lo).tolist()
            scene.apply_transform(Z_UP_TO_Y_UP)
            lo, hi = scene.bounds
            extent_mm = (hi - lo).tolist()  # in glTF axes (x, y, z) after +Y up
            scale = stl.get("print_scale")
            info = {
                "model_key": key,
                "output": out_name,
                "print_extent_mm": [round(x, 2) for x in print_mm],
                "extent_mm_gltf_axes": [round(x, 2) for x in extent_mm],
                "print_scale": scale,
                "real_size_m": [round(x * scale / 1000, 2) for x in extent_mm] if scale else None,
                "triangles": int(sum(len(g.faces) for g in scene.geometry.values())),
            }
            glb = scene.export(file_type="glb", include_normals=True)
            (stage / f"{out_name}.glb").write_bytes(glb)
            (stage / f"{out_name}.json").write_text(json.dumps(info, indent=1) + "\n")
            print(f"  {out_name}: {info['triangles']} triangles, print {info['print_extent_mm']} mm"
                  + (f", real {info['real_size_m']} m" if scale else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
