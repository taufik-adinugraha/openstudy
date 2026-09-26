"""Save the GNSS series GNSS_RATE_RULE names, with their download dates. No rate is fitted here.

NGL IGS20 tenv3 series for every 'ngl' station of the active sites, NGL's steps file (saved whole and split
per station). Susilo et al. 2023 *_clean_Noff1site.rneu files are copied from cases/jakarta-sinking/data/raw/gnss
(put on the VM beforehand). Writes data/gnss/manifest.json.
"""

from __future__ import annotations

import hashlib
import shutil

import requests

import config
from common import utcnow, write_json

OUT = config.DATA / "gnss"
TENV3 = "https://geodesy.unr.edu/gps_timeseries/IGS20/tenv3/IGS20/{}.tenv3"
STEPS = "https://geodesy.unr.edu/NGLStationPages/steps.txt"
SUSILO_SRC = config.REPO / "cases" / "jakarta-sinking" / "data" / "raw" / "gnss"
SKIP_ROLES = ("outside",)     # records that end before 2017 are not fetched


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> None:
    import json
    import sys
    only = sys.argv[1:]                      # site keys; default every site
    (OUT / "ngl").mkdir(parents=True, exist_ok=True)
    (OUT / "susilo").mkdir(parents=True, exist_ok=True)
    mf = OUT / "manifest.json"
    man = json.loads(mf.read_text()) if mf.exists() else {"steps": {}, "stations": {}}
    man.pop("stopped_sites_not_fetched", None)
    man["written"] = utcnow()
    man["skipped_roles"] = list(SKIP_ROLES)
    r = requests.get(STEPS, timeout=120)
    r.raise_for_status()
    (OUT / "ngl" / "steps.txt").write_bytes(r.content)
    man.setdefault("steps_history", [])
    if man.get("steps"):
        man["steps_history"].append(man["steps"])
    man["steps"] = {"url": STEPS, "downloaded": utcnow(), "bytes": len(r.content), "sha256": sha(r.content)}
    steps_lines = r.text.splitlines()
    for key, site in config.SITES.items():
        if only and key not in only:
            continue
        for st, g in site["gnss"].items():
            rec = {"site": key, "src": g["src"], "role": g["role"]}
            if g["role"] in SKIP_ROLES:
                rec["skipped"] = f"role {g['role']}: record ends before 2017"
                man["stations"][st] = rec
                print(st, rec["skipped"], flush=True)
                continue
            if g["src"] == "ngl":
                u = TENV3.format(st)
                resp = requests.get(u, timeout=120)
                rec.update({"url": u, "downloaded": utcnow(), "http": resp.status_code})
                if resp.status_code == 200:
                    (OUT / "ngl" / f"{st}.tenv3").write_bytes(resp.content)
                    rows = [ln.split() for ln in resp.text.splitlines()[1:] if ln.strip()]
                    mine = [ln for ln in steps_lines if ln.split()[:1] == [st]]
                    (OUT / "ngl" / f"{st}.steps.txt").write_text("\n".join(mine) + ("\n" if mine else ""))
                    rec.update({"bytes": len(resp.content), "sha256": sha(resp.content), "solutions": len(rows),
                                "first": rows[0][2] if rows else None, "last": rows[-1][2] if rows else None,
                                "steps": len(mine)})
            else:
                src = SUSILO_SRC / f"{st}_clean_Noff1site.rneu"
                if src.exists():
                    dst = OUT / "susilo" / src.name
                    shutil.copy2(src, dst)
                    b = dst.read_bytes()
                    rows = [ln for ln in b.decode(errors="replace").splitlines() if ln.strip() and not ln.startswith("#")]
                    rec.update({"file": src.name, "copied": utcnow(), "bytes": len(b), "sha256": sha(b),
                                "solutions": len(rows), "source": "Susilo et al. 2023, Zenodo 7775016 (CC BY 4.0), "
                                "via cases/jakarta-sinking/data/raw/gnss"})
                else:
                    rec["missing"] = str(src)
            man["stations"][st] = rec
            print(st, {k: rec.get(k) for k in ("src", "http", "solutions", "first", "last", "steps", "missing")}, flush=True)
    write_json(OUT / "manifest.json", man)


if __name__ == "__main__":
    main()
