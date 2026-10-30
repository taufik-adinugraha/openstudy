"""BPS WebAPI and BPS PDFs for the poverty revamp, read-only, one request at a time (spec: "Operations: data, once").

    python3 -I pipeline/revamp_bps.py national|province|households|children|inflation|rice|regency2024|
                                      noisefloor|static1494|releases|brs|all

- national:    vars 182, 183, 184, 198, 199 (line, number poor, P0, P1, P2 by area), every year the API lists
- province:    vars 185, 192, 195 (number poor, P0, line by province and area), 2015-2026
- households:  var 207 (characteristics of poor and non-poor households), 2013-2025
- children:    var 1539 (P0 under 18 and 18 and over), 2015-2025
- inflation:   var 1 (month-on-month national inflation) and the food groups' monthly inflation, 2015-2026
- rice:        var 295 (national wholesale rice price), 2015-2026
- regency2024: var 621 for 2024 only (Q5-5's March 2024 P0)
- noisefloor:  var 621 for 2015-2025 (M3-3's noise floor, frozen before any 2026 value is read)
- static1494:  static table 1494 (1970-2017)
- regency_outcomes: vars 2205 (HDI) and 2832 (households using electricity) by regency, 2025 (M5-2, M5-3)
- releases:    the press-release lists that name the "Profil Kemiskinan" BRS of every round
- brs:         the BRS PDFs of every round from March 2011 to March 2026 that BPS still serves

The key comes from the repo's .env and is never printed or written: kept URLs carry <BPS_API_KEY>. The API's opaque
PDF download links are kept only inside the raw press-release JSON (git-ignored), never in a manifest or a record.
Nothing here prints a value; logs give request counts and shapes. held_out_guard() refuses any request for the March
2026 regency values (vars 619, 621-624, th 126) before it is sent.
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402

RAWAPI = rc.RAW / "bps_api"
RAWBRS = rc.RAW / "brs"
_KEY: str | None = None
_LAST_CALL = [0.0]


def _key() -> str:
    global _KEY
    if _KEY is None:
        _KEY = rc.bps_key()
    return _KEY


def _pause() -> None:
    wait = rc.BPS_PAUSE_S - (time.time() - _LAST_CALL[0])
    if wait > 0:
        time.sleep(wait)
    _LAST_CALL[0] = time.time()


def _open(url: str, timeout: int = 180) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": rc.UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def get(path: str, dest: Path, refresh: bool = False, what: str = "") -> dict | None:
    """GET one WebAPI path into dest (cached, raw bytes as received); returns the parsed JSON or None on HTTP 400."""
    if dest.exists() and not refresh:
        return json.loads(dest.read_text())
    m = re.search(r"/var/(\d+)/th/([^/]+)", path)
    if m:
        rc.held_out_guard(int(m.group(1)), m.group(2))
    elif "/model/data/" in path:
        v = re.search(r"/var/(\d+)", path)
        rc.held_out_guard(int(v.group(1)) if v else None, None)
    url = f"{rc.BPS_API}{path.strip('/')}/key/{_key()}/"
    shown = f"{rc.BPS_API}{path.strip('/')}/key/<BPS_API_KEY>/"
    for attempt in range(5):
        _pause()
        try:
            body = _open(url)
            j = json.loads(body)
            dest.parent.mkdir(parents=True, exist_ok=True)
            tmp = dest.with_suffix(".tmp")
            tmp.write_bytes(body)
            tmp.replace(dest)
            rc.add_to_manifest(dest.parent, dest.name, shown, rc.utc_now(), what=what or path)
            return j
        except urllib.error.HTTPError as e:
            rc.log(f"  HTTP {e.code} on {shown}")
            if e.code in (400, 404):
                return None
            time.sleep(20 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError, ValueError) as e:
            rc.log(f"  retry {attempt + 1}: {shown} ({type(e).__name__})")
            time.sleep(15 * (attempt + 1))
    raise SystemExit(f"BPS WebAPI unreachable: {shown}")


# ── data calls ───────────────────────────────────────────────────────────────────────────────────────────────────
def data(var: int, year: int, refresh: bool = False) -> dict | None:
    """One var, one year (th = year - 1900), saved to raw/bps_api/var<var>/th<th>.json."""
    th = year - 1900
    rc.held_out_guard(var, th)
    return get(f"list/model/data/lang/ind/domain/0000/var/{var}/th/{th}", RAWAPI / f"var{var}" / f"th{th}.json",
               refresh, what=f"var {var}, {year}")


def years_listed(var: int) -> list[int]:
    """The years the API lists for a var (list/model/th, every page). Not used for the held-out vars."""
    if var in rc.HELD_OUT_VARS:
        raise PermissionError("the year list of a held-out var is not read")
    out, page = [], 1
    while True:
        j = get(f"list/model/th/lang/ind/domain/0000/var/{var}/page/{page}", RAWAPI / f"var{var}" /
                f"years_p{page}.json", what=f"year list of var {var}, page {page}")
        d = (j or {}).get("data")
        if not isinstance(d, list) or len(d) < 2:
            break
        out += [int(r["th"]) for r in d[1] if str(r.get("th", "")).isdigit()]
        if page >= int(d[0].get("pages", 1)):
            break
        page += 1
    return sorted({int(t) + 1900 if int(t) < 1900 else int(t) for t in out})


def cells(j: dict) -> dict:
    """datacontent keyed {vervar}{var}{turvar}{th}{turtahun} -> value, with the label lists to decode it."""
    return j.get("datacontent") or {} if isinstance(j, dict) else {}


def decode(j: dict) -> list[dict]:
    """Every filled cell as {vervar, vervar_label, turvar, turvar_label, year, turtahun, turtahun_label, value}."""
    if not isinstance(j, dict) or not j.get("var"):
        return []
    var = str(j["var"][0]["val"])
    vv = {str(r["val"]): r["label"] for r in j.get("vervar", [])}
    tv = {str(r["val"]): r["label"] for r in j.get("turvar", [])}
    th = {str(r["val"]): r["label"] for r in j.get("tahun", [])}
    tt = {str(r["val"]): r["label"] for r in j.get("turtahun", [])}
    out = []
    for k, v in (j.get("datacontent") or {}).items():
        hit = None
        for a in vv:
            if not k.startswith(a + var):
                continue
            rest = k[len(a + var):]
            for b in tv:
                if not rest.startswith(b):
                    continue
                rest2 = rest[len(b):]
                for c in th:
                    if not rest2.startswith(c):
                        continue
                    d = rest2[len(c):]
                    if d in tt:
                        hit = (a, b, c, d)
                        break
                if hit:
                    break
            if hit:
                break
        if not hit:
            continue
        a, b, c, d = hit
        out.append({"vervar": a, "vervar_label": vv[a], "turvar": b, "turvar_label": tv[b],
                    "th": int(c), "year": int(th[c]) if str(th[c]).isdigit() else th[c], "turtahun": int(d),
                    "turtahun_label": tt[d], "value": v})
    return out


def meta(j: dict) -> dict:
    """The response's own description, kept with every tidy table (title, unit, decimals, notes, last update)."""
    v = (j or {}).get("var") or [{}]
    return {"var": v[0].get("val"), "title": v[0].get("label"), "unit": v[0].get("unit"),
            "decimal": v[0].get("decimal"), "note": v[0].get("note"), "last_update": (j or {}).get("last_update")}


# ── steps ────────────────────────────────────────────────────────────────────────────────────────────────────────
NATIONAL_VARS = (182, 183, 184, 198, 199)
PROVINCE_VARS = (185, 192, 195)


def national() -> None:
    n = 0
    for var in NATIONAL_VARS:
        ys = years_listed(var)
        for y in ys:
            n += data(var, y) is not None
        rc.log(f"  var {var}: {len(ys)} years listed ({ys[0]}-{ys[-1]}), saved")
    rc.log(f"  national: {n} responses")


def province() -> None:
    for var in PROVINCE_VARS:
        for y in range(2015, 2027):
            data(var, y)
        rc.log(f"  var {var}: 2015-2026 saved")


def households() -> None:
    ys = years_listed(207)
    for y in ys:
        data(207, y)
    rc.log(f"  var 207: {len(ys)} years listed ({ys[0]}-{ys[-1]})")


def children() -> None:
    ys = years_listed(1539)
    for y in ys:
        data(1539, y)
    rc.log(f"  var 1539: {len(ys)} years listed ({ys[0]}-{ys[-1]})")


def inflation() -> None:
    for y in range(2015, 2027):
        data(1, y)
    rc.log("  var 1: 2015-2026 saved")


def rice() -> None:
    for y in range(2015, 2027):
        data(295, y)
    rc.log("  var 295: 2015-2026 saved")


def regency2024() -> None:
    data(621, 2024)
    rc.log("  var 621: 2024 saved")


def noisefloor() -> None:
    for y in range(2015, 2026):
        data(621, y)
    rc.log("  var 621: 2015-2025 saved (no 2026)")


def regency_outcomes() -> None:
    """M5-2 and M5-3: the human development index (var 2205) and households using electricity (var 2832), 2025."""
    for var in (2205, 2832):
        data(var, 2025)
    rc.log("  vars 2205 and 2832: 2025 saved")


def static1494() -> None:
    get("view/model/statictable/lang/ind/domain/0000/id/1494", RAWAPI / "statictable" / "st1494.json",
        what="static table 1494, Jumlah Penduduk Miskin, Persentase Penduduk Miskin dan Garis Kemiskinan, 1970-2017")
    rc.log("  static table 1494 saved")


def var_search(keyword: str, tag: str) -> list[dict]:
    out, page = [], 1
    while True:
        kw = urllib.parse.quote(keyword)
        j = get(f"list/model/var/lang/ind/domain/0000/keyword/{kw}/page/{page}",
                RAWAPI / "varsearch" / f"{tag}_p{page}.json", what=f"variable search '{keyword}', page {page}")
        d = (j or {}).get("data")
        if not isinstance(d, list) or len(d) < 2:
            break
        out += d[1]
        if page >= int(d[0].get("pages", 1)):
            break
        page += 1
    return out


def releases(keywords=("kemiskinan", "penduduk miskin", "profil kemiskinan")) -> list[dict]:
    """Every press-release record whose list the keywords reach (each page saved as received)."""
    seen = {}
    for kw in keywords:
        page = 1
        tag = re.sub(r"\W+", "_", kw)
        while True:
            q = urllib.parse.quote(kw)
            j = get(f"list/model/pressrelease/lang/ind/domain/0000/keyword/{q}/page/{page}",
                    RAWAPI / "pressrelease" / f"{tag}_p{page:02d}.json", what=f"press releases '{kw}', page {page}")
            d = (j or {}).get("data")
            if not isinstance(d, list) or len(d) < 2:
                break
            for r in d[1]:
                seen[r["brs_id"]] = r
            if page >= int(d[0].get("pages", 1)):
                break
            page += 1
    rc.log(f"  press releases: {len(seen)} distinct records")
    return list(seen.values())


MONTHS_ID = {"januari": 1, "februari": 2, "maret": 3, "april": 4, "mei": 5, "juni": 6, "juli": 7, "agustus": 8,
             "september": 9, "oktober": 10, "november": 11, "desember": 12}


def round_of_release(r: dict) -> tuple[int, int] | None:
    """(year, 3 or 9) for a poverty-profile release, read from its title; None for any other release."""
    t = " ".join(str(r.get("title", "")).split()).lower()
    if not re.search(r"(profil kemiskinan|penduduk miskin|tingkat kemiskinan|kemiskinan di indonesia)", t):
        return None
    if re.search(r"(gini|ketimpangan|provinsi |kabupaten|kota |ipm|pembangunan manusia|pengeluaran)", t) and \
            "profil kemiskinan" not in t:
        return None
    m = re.search(r"(maret|september)\s+(20\d\d)", t)
    if not m:
        return None
    return int(m.group(2)), (3 if m.group(1) == "maret" else 9)


def brs(refresh_frozen: bool = True) -> None:
    """Download the BRS PDF of every round March 2011 - March 2026 the release lists reach. The March 2026 PDF is
    re-downloaded and compared with the frozen copy (spec: Vintages); the frozen copy is the one scored."""
    recs = releases()
    by_round: dict[tuple[int, int], list[dict]] = {}
    for r in recs:
        rd = round_of_release(r)
        if rd and (2011, 3) <= rd <= (2026, 3):
            by_round.setdefault(rd, []).append(r)
    RAWBRS.mkdir(parents=True, exist_ok=True)
    listing = []
    for rd in sorted(by_round):
        cands = sorted(by_round[rd], key=lambda r: str(r.get("rl_date")))
        for r in cands:
            listing.append({"round": f"{rd[0]}-{rd[1]:02d}", "brs_id": r["brs_id"], "title": r.get("title"),
                            "rl_date": r.get("rl_date"), "updt_date": r.get("updt_date"),
                            "has_pdf": bool(r.get("pdf"))})
            rc.held_out_guard(text=str(r.get("title", "")))
            dest = RAWBRS / f"brs_{r['brs_id']}.pdf"
            if dest.exists():
                continue
            if not r.get("pdf"):
                continue
            _pause()
            try:
                body = _open(r["pdf"], timeout=300)
            except (urllib.error.URLError, TimeoutError) as e:
                rc.log(f"  BRS {r['brs_id']} ({rd}): download failed ({type(e).__name__})")
                continue
            if not body.startswith(b"%PDF"):
                rc.log(f"  BRS {r['brs_id']} ({rd}): not a PDF ({len(body)} bytes)")
                continue
            dest.write_bytes(body)
            rc.add_to_manifest(RAWBRS, dest.name,
                               f"BPS WebAPI press-release record {r['brs_id']} (opaque download link not kept)",
                               rc.utc_now(), round=f"{rd[0]}-{rd[1]:02d}", title=r.get("title"),
                               rl_date=r.get("rl_date"), updt_date=r.get("updt_date"))
    rc.write_json(RAWBRS / "rounds.json", {"listed_utc": rc.utc_now(), "releases": listing})
    have = sorted({x["round"] for x in listing if (RAWBRS / f"brs_{x['brs_id']}.pdf").exists()})
    rc.log(f"  BRS rounds with a PDF: {len(have)}")
    # the frozen March 2026 copy: compare, never replace
    new = RAWBRS / f"brs_{rc.BRS_MAR2026_ID}.pdf"
    if new.exists():
        same = rc.sha256_file(new) == rc.BRS_MAR2026_SHA256
        rc.write_json(RAWBRS / "mar2026_redownload.json",
                      {"checked_utc": rc.utc_now(), "frozen": rc.rel(rc.BRS_MAR2026_FROZEN),
                       "frozen_sha256": rc.BRS_MAR2026_SHA256, "redownloaded_sha256": rc.sha256_file(new),
                       "identical": same})
        rc.log(f"  March 2026 BRS re-downloaded: identical to the frozen copy = {same}")


STEPS = {"national": national, "province": province, "households": households, "children": children,
         "inflation": inflation, "rice": rice, "regency2024": regency2024, "noisefloor": noisefloor,
         "static1494": static1494, "releases": releases, "brs": brs, "regency_outcomes": regency_outcomes}

if __name__ == "__main__":
    steps = sys.argv[1:] or ["all"]
    if steps == ["all"]:
        steps = ["national", "province", "households", "children", "inflation", "rice", "regency2024",
                 "noisefloor", "static1494", "brs"]
    for s in steps:
        rc.log(f"bps {s}")
        STEPS[s]()
