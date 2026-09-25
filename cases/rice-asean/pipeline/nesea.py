"""Fetch the NESEA-Rice10 2019 tiles the regions and the radar pilots need, md5-checked.

Zenodo serves these files to curl's default user agent and answers a browser user agent with
403, so the download is a plain `curl` call (no -A). Each zip's md5 is checked against the
Zenodo record's own listing. Java's three tiles are already in el-nino-rice/data/raw/nesea and
are linked, not fetched again. Writes data/raw/nesea/*.zip and data/raw/nesea/tiles.json.
"""

from __future__ import annotations

import hashlib
import json
import subprocess

import requests

from config import EL_NINO, NESEA, RAW

OUT = RAW / "nesea"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    listing = requests.get(f"https://zenodo.org/api/records/{NESEA['record']}", timeout=120).json()
    md5 = {f["key"]: f["checksum"].split(":", 1)[1] for f in listing["files"]}
    size = {f["key"]: f["size"] for f in listing["files"]}
    want = sorted({t for tiles in NESEA["tiles"].values() for t in tiles})
    rec = {}
    for name in want:
        f = OUT / name
        sibling = EL_NINO / "raw" / "nesea" / name
        if not f.exists() and sibling.exists():
            f.symlink_to(sibling)
        if not f.exists() or hashlib.md5(f.read_bytes()).hexdigest() != md5[name]:
            url = NESEA["url"].format(name=name)
            subprocess.run(["curl", "-sSfL", "--retry", "4", "-o", str(f), url], check=True)
        got = hashlib.md5(f.read_bytes()).hexdigest()
        if got != md5[name]:
            raise SystemExit(f"{name}: md5 {got} != Zenodo's {md5[name]}")
        rec[name] = {"bytes": size[name], "md5": got, "linked_from": str(sibling) if f.is_symlink() else None}
        print(f"  {name}: {size[name] / 1e6:.1f} MB ok")
    (OUT / "tiles.json").write_text(json.dumps({"record": NESEA["doi"], "licence": listing["metadata"]["license"]["id"],
                                                "tiles": rec}, indent=1))


if __name__ == "__main__":
    main()
