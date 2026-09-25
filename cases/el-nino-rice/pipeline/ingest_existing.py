"""Bring the inputs other cases already fetched into this case, with a record of each.

Small files are COPIED into data/inputs/, so this case has its own snapshot to hash and a
sibling case re-running its pipeline cannot change what this one analysed. Large
directories are LINKED and fingerprinted by their listing. data/inputs.json records, for
every input, where it came from, its size, its SHA-256 and what it is.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import time

from config import DATA, INPUTS, LINKED, SIBLINGS


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def listing_hash(root) -> tuple[str, int]:
    h, total = hashlib.sha256(), 0
    for p in sorted(root.rglob("*")):
        if p.is_file():
            size = p.stat().st_size
            total += size
            h.update(f"{p.relative_to(root)}\t{size}\n".encode())
    return h.hexdigest(), total


def main() -> None:
    dest = DATA / "inputs"
    dest.mkdir(parents=True, exist_ok=True)
    record = {"made": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "inputs": {}}
    for name, (sib, rel, what) in INPUTS.items():
        src = SIBLINGS[sib] / rel
        if not src.exists():
            raise SystemExit(f"missing input {name}: {src}")
        out = dest / src.name
        shutil.copy2(src, out)
        record["inputs"][name] = {"from": f"cases/{SIBLINGS[sib].parent.name}/data/{rel}", "file": f"inputs/{out.name}",
                                  "bytes": out.stat().st_size, "sha256": sha256(out), "what": what}
        print(f"  copied {name:20s} {out.stat().st_size / 1e6:8.2f} MB")
    for name, (sib, rel, what) in LINKED.items():
        src = SIBLINGS[sib] / rel
        if not src.exists():
            print(f"  (skipped {name}: {src} not present here)")
            continue
        link = dest / rel
        if link.is_symlink() or link.exists():
            link.unlink()
        link.symlink_to(src)
        digest, total = listing_hash(src)
        record["inputs"][name] = {"from": f"cases/{SIBLINGS[sib].parent.name}/data/{rel}", "file": f"inputs/{rel}",
                                  "bytes": total, "listing_sha256": digest, "what": what, "linked": True}
        print(f"  linked {name:20s} {total / 1e6:8.2f} MB")
    (DATA / "inputs.json").write_text(json.dumps(record, indent=1))
    print(f"  wrote data/inputs.json ({len(record['inputs'])} inputs)")


if __name__ == "__main__":
    main()
