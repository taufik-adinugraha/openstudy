"""Confirm each track's processing chain from the LiCSAR frame listings (config PROCESSING rule, decision B2).

Reads only listings, frame polygons and epoch stubs (which files exist); no interferogram is read.
Writes data/chains.json.
"""

from __future__ import annotations

import datetime as dt
import re
from concurrent.futures import ThreadPoolExecutor

import requests
from shapely.geometry import Polygon, box

import config
from common import utcnow, write_json

JASMIN = "https://gws-access.jasmin.ac.uk/public/nceo_geohazards/LiCSAR_products"
OUT = config.DATA / "chains.json"
S = requests.Session()
S.headers["User-Agent"] = "openstudy-sinking-cities/0.1"


def get(url: str, tries: int = 4) -> str:
    for i in range(tries):
        try:
            r = S.get(url, timeout=60)
            if r.status_code == 404:
                return ""
            r.raise_for_status()
            return r.text
        except requests.RequestException:
            if i == tries - 1:
                raise
    return ""


def frame_url(frame: str) -> str:
    return f"{JASMIN}/{int(frame[:3])}/{frame}"


def d8(s: str) -> dt.date:
    return dt.date(int(s[:4]), int(s[4:6]), int(s[6:]))


def list_pairs(frame: str) -> list[str]:
    html = get(frame_url(frame) + "/interferograms/")
    return sorted(set(re.findall(r'href="(\d{8}_\d{8})/?"', html)))


def list_epochs(frame: str) -> list[str]:
    html = get(frame_url(frame) + "/epochs/")
    return sorted(set(re.findall(r'href="(\d{8})/?"', html)))


def poly(frame: str) -> Polygon:
    txt = get(frame_url(frame) + f"/metadata/{frame}-poly.txt")
    pts = [tuple(map(float, ln.split()[:2])) for ln in txt.strip().splitlines() if ln.strip()]
    return Polygon(pts)


def has_gacos(frame: str, epoch: str) -> bool:
    return f"{epoch}.sltd.geo.tif" in get(frame_url(frame) + f"/epochs/{epoch}")


def in_history(d: dt.date) -> bool:
    return d8(config.HISTORY[0].replace("-", "")) <= d <= d8(config.HISTORY[1].replace("-", ""))


def stack_pairs(pairs: list[str], start: str, end: str, min_days: int = 12) -> list[str]:
    a, b = d8(start.replace("-", "")), d8(end.replace("-", ""))
    out = []
    for p in pairs:
        d1, d2 = d8(p[:8]), d8(p[9:])
        if a <= d1 and d2 <= b and (d2 - d1).days >= min_days:
            out.append(p)
    return out


def frame_record(frame: str) -> dict:
    pairs = list_pairs(frame)
    epochs = list_epochs(frame)
    hist = stack_pairs(pairs, *config.HISTORY)
    st_ep = sorted({p[:8] for p in hist} | {p[9:] for p in hist})
    hist_ep_all = [e for e in epochs if in_history(d8(e))]
    need = sorted(set(st_ep) | set(hist_ep_all))
    with ThreadPoolExecutor(8) as ex:
        g = dict(zip(need, ex.map(lambda e: has_gacos(frame, e), need)))
    last = max((p[9:] for p in pairs), default=None)
    per_year: dict = {}
    for e in st_ep:
        per_year[e[:4]] = per_year.get(e[:4], 0) + 1
    return {
        "frame": frame, "n_pairs_all": len(pairs), "n_pairs_history_ge12d": len(hist),
        "first_pair": pairs[0] if pairs else None, "last_interferogram": last,
        "stack_epochs": len(st_ep), "stack_epochs_per_year": per_year,
        "gacos_share_stack_epochs": round(sum(g[e] for e in st_ep) / len(st_ep), 4) if st_ep else 0.0,
        "gacos_share_all_history_epochs": round(sum(g[e] for e in hist_ep_all) / len(hist_ep_all), 4) if hist_ep_all else 0.0,
        "epochs_without_gacos": [e for e in st_ep if not g[e]],
        "poly": list(poly(frame).exterior.coords),
    }


def main() -> None:
    out = {"written": utcnow(), "rule": "config PROCESSING chain rule, read by decisions.B2", "sites": {}}
    frames_done: dict = {}
    for key, site in config.SITES.items():
        rec = {}
        bb = box(*site["bbox"])
        for trk, fr in site["licsar"].items():
            frames = [] if fr is None else ([fr] if isinstance(fr, str) else list(fr))
            fr_recs = []
            for f in frames:
                if f not in frames_done:
                    print(f"[chains] {key} {trk} {f}", flush=True)
                    frames_done[f] = frame_record(f)
                r = dict(frames_done[f])
                r["covers_bbox"] = bool(Polygon(r["poly"]).contains(bb))
                r.pop("poly")
                fr_recs.append(r)
            ok = [r for r in fr_recs if r["covers_bbox"] and (r["last_interferogram"] or "0") >= "20251231"
                  and r["gacos_share_stack_epochs"] >= 0.90]
            chain = "licsar" if ok else "hyp3"
            reasons = []
            if not frames:
                reasons.append("no LiCSAR frame")
            for r in fr_recs:
                why = []
                if not r["covers_bbox"]:
                    why.append("does not cover the bbox")
                if (r["last_interferogram"] or "0") < "20251231":
                    why.append(f"last interferogram {r['last_interferogram']} < 20251231")
                if r["gacos_share_stack_epochs"] < 0.90:
                    why.append(f"GACOS {r['gacos_share_stack_epochs']:.1%} < 90%")
                reasons.append(f"{r['frame']}: " + ("; ".join(why) if why else "meets (1)-(3)"))
            expected = site["chain"].get(trk)
            rec[trk] = {"chain": chain, "frame_used": ok[0]["frame"] if ok else None, "reasons": reasons,
                        "expected_in_config": expected,
                        "differs_from_config": not str(expected or "").startswith(chain),
                        "frames": fr_recs}
            print(f"   {key} {trk}: {chain}  {reasons}", flush=True)
        out["sites"][key] = rec
        write_json(OUT, out)


if __name__ == "__main__":
    main()
