"""Write atlas-models.json: one entry per satellite that has a converted model.

    python -I mapping.py <models.json> <config.json> <build.json> <check.jsonl> <stage dir>

Fit, credit and licence come from models.json unchanged; file, size, triangles and sha256 from
the check (three.js's own loader read the file); labels from config.json; the real size only
where the source states a print scale (stl_to_glb.py records it), else null. Writes to stdout.
"""

import json
import sys
from pathlib import Path


def main() -> int:
    models_json, config_json, build_json, check_jsonl, stage = (Path(a) for a in sys.argv[1:6])
    models = json.loads(models_json.read_text())
    config = json.loads(config_json.read_text())
    build = json.loads(build_json.read_text())["outputs"]
    checks = {}
    for line in check_jsonl.read_text().splitlines():
        if line.strip():
            rec = json.loads(line)
            checks[rec["file"]] = rec

    # satellite id -> output name; satellites whose model config.json excludes are reported, not mapped
    output_of = {}
    excluded = {}
    for key, spec in config["models"].items():
        if spec.get("exclude"):
            for sat in models["satellites"]:
                if sat.get("status") == "usable" and (sat.get("model") or {}).get("model_key") == key:
                    excluded[sat["id"]] = key
            continue
        outputs = spec["outputs"]
        for name, job in outputs.items():
            for sat in job.get("satellites", []):
                output_of[sat] = name
        if len(outputs) == 1:
            (name,) = outputs
            for sat in models["satellites"]:
                m = sat.get("model") or {}
                if sat.get("status") == "usable" and m.get("model_key") == key:
                    output_of.setdefault(sat["id"], name)

    labels = config.get("labels", {})
    entries = {}
    problems = []
    for sat in models["satellites"]:
        if sat.get("status") != "usable":
            continue
        sid = sat["id"]
        if sid in excluded:
            continue
        name = output_of.get(sid)
        if name is None:
            problems.append(f"{sid}: no output in config.json")
            continue
        file = f"{name}.glb"
        chk = checks.get(file)
        if not chk or not chk.get("ok") or build.get(name, {}).get("error"):
            problems.append(f"{sid}: {file} did not pass the check")
            continue
        m = sat["model"]
        lic = models["licences"][m["licence"]]
        lab = labels.get(sid, {})
        if sat["fit"] != "exact" and not lab.get("label"):
            problems.append(f"{sid}: a stand-in ({sat['fit']}) needs a label in config.json")
        real = None
        info = stage / f"{name}.json"
        if info.exists():
            size = json.loads(info.read_text()).get("real_size_m")
            if size:
                real = dict(zip("xyz", size))  # print size x stated scale, to the centimetre
        entries[sid] = {
            "name": sat["name"],
            "file": file,
            "bytes": chk["bytes"],
            "triangles": chk["triangles"],
            "sha256": chk["sha256"],
            "fit": sat["fit"],
            "label": lab.get("label"),
            "note": lab.get("note"),
            "credit": m["credit"],
            "licence": lic["name"],
            "licence_url": lic["url"],
            "model_page": m.get("model_page"),
            "real_size_m": real,
        }
    if excluded:
        print(f"  not converted (excluded in config.json): {', '.join(sorted(excluded))}", file=sys.stderr)
    if problems:
        for p in problems:
            print(f"  {p}", file=sys.stderr)
        return 1

    target = config["target"]
    doc = {
        "about": (
            "3D models for the satellite atlas, one entry per satellite. Satellites that share a model "
            "share one file. A stand-in (any fit other than exact) must show its label beside the model; "
            "the credit line and licence link go under every model."
        ),
        "models_from": f"models.json built {models['built']}",
        "path": "/learn/atlas/models/",
        "format": (
            {
                "draco": "GLB with Draco-compressed geometry (KHR_draco_mesh_compression; three.js: GLTFLoader.setDRACOLoader)",
                "meshopt": "GLB with meshopt-compressed geometry (EXT_meshopt_compression; three.js: GLTFLoader.setMeshoptDecoder)",
            }[target["geometry"]]
            + f" and WebP textures of at most {target['max_texture_px']} px (EXT_texture_webp)"
        ),
        "frame": (
            f"Each model is centred at the origin with its longest side {target['longest_side']} units and +Y up; "
            "real_size_m gives the real size along x, y and z where the source states a scale, else null"
        ),
        "fit_values": models["fit_values"],
        "files": len({e["file"] for e in entries.values()}),
        # satellites with a licensed model that is not shown yet (a print kit not yet assembled):
        # the page says a model exists rather than that none is available
        "not_yet_shown": sorted(excluded),
        "satellites": entries,
    }
    sys.stdout.write(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
