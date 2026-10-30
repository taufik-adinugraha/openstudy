"""The World Bank's Poverty and Inequality Platform (PIP), pinned to version 20260922_2021_01_02_PROD.

    python3 -I pipeline/revamp_pip.py aux        # versions, framework, cpi, ppp, poverty_lines (saved as received)

Every other call is made by the scoring code through headcount() and popshare_line(), which cache each response under
data/revamp/raw/pip/ with its SHA-256 and access time. Spec rules kept here: the version is pinned in every call,
reporting_level=national, fill_gaps=false (survey years only), and PIP's fractions are multiplied by 100 by the caller
before they meet a BPS percent (rules.pip_pct).
"""
from __future__ import annotations

import csv
import io
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402

RAWPIP = rc.RAW / "pip"
PAUSE_S = 1.0
_LAST = [0.0]


def _get(params: dict, endpoint: str, dest: Path, what: str) -> bytes:
    if dest.exists():
        return dest.read_bytes()
    q = urllib.parse.urlencode(params)
    url = f"{rc.PIP_API}{endpoint}?{q}"
    for attempt in range(5):
        wait = PAUSE_S - (time.time() - _LAST[0])
        if wait > 0:
            time.sleep(wait)
        _LAST[0] = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": rc.UA})
            with urllib.request.urlopen(req, timeout=180) as r:
                body = r.read()
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(body)
            rc.add_to_manifest(dest.parent, dest.name, url, rc.utc_now(), what=what)
            return body
        except urllib.error.HTTPError as e:
            rc.log(f"  PIP HTTP {e.code}: {url}")
            if e.code in (400, 404, 422):
                body = e.read() or b""
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(body)
                rc.add_to_manifest(dest.parent, dest.name, url, rc.utc_now(), what=what, http_status=e.code)
                return body
            time.sleep(10 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError) as e:
            rc.log(f"  PIP retry {attempt + 1} ({type(e).__name__}): {url}")
            time.sleep(10 * (attempt + 1))
    raise SystemExit(f"PIP unreachable: {url}")


def aux(table: str) -> list[dict]:
    body = _get({"table": table, "version": rc.PIP_VERSION, "format": "csv"}, "aux",
                RAWPIP / f"aux_{table}_{rc.PIP_VERSION}.csv", f"PIP aux table {table}, pinned version")
    return list(csv.DictReader(io.StringIO(body.decode("utf-8-sig"))))


def versions() -> list:
    body = _get({}, "versions", RAWPIP / "versions.json", "PIP versions list")
    return json.loads(body)


def _fmt(x: float) -> str:
    return repr(float(x))


def headcount(year, line: float, tag: str = "") -> list[dict]:
    """PIP rows for Indonesia at one line (USD 2021 PPP a person a day); year an int or 'all'."""
    params = {"country": "IDN", "year": str(year), "povline": _fmt(line), "fill_gaps": "false",
              "reporting_level": rc.PIP_REPORTING_LEVEL, "version": rc.PIP_VERSION, "format": "json"}
    name = f"pip_IDN_{year}_povline_{_fmt(line).replace('.', 'p')}.json"
    body = _get(params, "pip", RAWPIP / "pip" / name, f"PIP headcount, IDN {year}, line {_fmt(line)} {tag}".strip())
    try:
        rows = json.loads(body)
    except ValueError:
        return []
    return rows if isinstance(rows, list) else []


def popshare_line(year: int, share: float, tag: str = "") -> list[dict]:
    """PIP rows for Indonesia giving the line at which the headcount equals `share` (a fraction)."""
    params = {"country": "IDN", "year": str(year), "popshare": _fmt(share), "fill_gaps": "false",
              "reporting_level": rc.PIP_REPORTING_LEVEL, "version": rc.PIP_VERSION, "format": "json"}
    name = f"pip_IDN_{year}_popshare_{_fmt(share).replace('.', 'p')}.json"
    body = _get(params, "pip", RAWPIP / "popshare" / name,
                f"PIP popshare, IDN {year}, share {_fmt(share)} {tag}".strip())
    try:
        rows = json.loads(body)
    except ValueError:
        return []
    return rows if isinstance(rows, list) else []


def citation() -> dict:
    body = _get({"version": rc.PIP_VERSION}, "citation", RAWPIP / f"citation_{rc.PIP_VERSION}.json", "PIP citation")
    try:
        return json.loads(body)
    except ValueError:
        return {}


def framework_idn() -> dict[int, dict]:
    return {int(r["year"]): r for r in aux("framework") if r.get("country_code") == "IDN"}


def cpi_idn() -> dict[int, float]:
    out = {}
    for r in aux("cpi"):
        if r.get("country_code") == "IDN" and r.get("data_level") == "national" and r.get("value") not in ("", None):
            out[int(r["year"])] = float(r["value"])
    return out


def ppp_idn() -> float | None:
    for r in aux("ppp"):
        if r.get("country_code") == "IDN" and r.get("data_level") == "national" and r.get("value") not in ("", None):
            return float(r["value"])
    return None


def main() -> None:
    v = versions()
    pinned = any(rc.PIP_VERSION in json.dumps(x) for x in (v if isinstance(v, list) else [v]))
    for t in ("framework", "cpi", "ppp", "poverty_lines"):
        rows = aux(t)
        rc.log(f"  aux {t}: {len(rows)} rows")
    citation()
    cpi_file = RAWPIP / f"aux_cpi_{rc.PIP_VERSION}.csv"
    same = rc.sha256_file(cpi_file).startswith(rc.PIP_CPI_SPEC_READ_SHA_PREFIX)
    rc.write_json(RAWPIP / "pinned_check.json", {
        "checked_utc": rc.utc_now(), "version": rc.PIP_VERSION, "version_listed": pinned,
        "cpi_table_sha256": rc.sha256_file(cpi_file), "spec_read_cpi_sha256_prefix": rc.PIP_CPI_SPEC_READ_SHA_PREFIX,
        "cpi_table_same_as_spec_read": same})
    rc.log(f"  pinned version listed: {pinned}; cpi table same as the spec's read: {same}")


if __name__ == "__main__":
    main()
