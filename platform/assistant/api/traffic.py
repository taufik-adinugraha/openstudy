"""Who visited, when, and what they read — reconstructed from the request log alone.

WHY THERE IS NO TRACKING SCRIPT. Nothing is added to any page: no beacon, no cookie, no
localStorage, no third-party service, nothing that runs in a reader's browser. Every figure
here comes from the log nginx already writes, so the site learns what any web server
unavoidably knows and not one thing more. The cost is stated on the page rather than hidden:
page-to-page movement is visible, in-page behaviour is not. Which chart tab someone opened,
how far they scrolled, whether they used the assistant — none of that is measurable this
way, and measuring it would mean putting code in the browser.

WHAT IDENTIFIES A VISITOR HERE. The IP address is hashed with a salt held in
ops/state/traffic-salt, which is generated once, kept at mode 0600, never committed and
never published. The hash is stored so that requests can be grouped into a session and a
returning reader recognised; the address itself is resolved, counted and dropped, and is
written nowhere. So the store answers "this visitor read the poverty case, then its
technical article, for nine minutes, and had been here twice before" without holding
anything that says who they are. Delete the salt and every stored hash becomes permanently
unlinkable to any address, including by whoever holds the file.

Two things follow that are worth being plain about. A salted hash of an IP is still a
pseudonymous identifier, not anonymity — it is stable, so it links a visitor's sessions to
each other. And the network name comes from a reverse-DNS lookup, which frequently names an
employer: a ministry, a university, a company. That is the point — it answers "who" at the
level of the organisation, which is the useful level for this site — but it is also the most
revealing thing kept, so it is kept coarse (the registered domain, never the host).

WHY THE HEADLINE NUMBERS ARE SMALL. Half of all traffic to this host is vulnerability
scanning — .env, wp-login.php, phpunit, /.aws/credentials — and most of the remainder is
redirects that never reach a page. Those are counted and reported in their own right rather
than folded into a total. A site that publishes its own failed gates does not inflate its
own traffic.
"""

from __future__ import annotations

import collections
import gzip
import hashlib
import json
import os
import pathlib
import re
import secrets
import socket
import subprocess
import time
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parents[3]
STATE = ROOT / "ops" / "state"
LOG_DIR = pathlib.Path(os.environ.get("TRAFFIC_LOG_DIR", "/var/log/nginx"))

SALT_FILE = STATE / "traffic-salt"          # 0600, gitignored, never published
SESSIONS = STATE / "traffic-sessions.jsonl"  # derived; holds hashes, never addresses
IDENTITY = STATE / "traffic-identity.json"   # hash -> network, country, days seen
OUT = STATE / "traffic.json"                 # the aggregate the page reads

SESSION_GAP = 30 * 60          # idle gap that ends a session, the usual convention
KEEP_DAYS = 90                 # sessions are pruned past this, and a visitor's record with
                               # the last of its sessions; the logs only hold 14
JAKARTA = timezone(timedelta(hours=7))   # the audience's clock, not the server's

LINE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<path>\S+)[^"]*" '
    r'(?P<status>\d{3}) (?P<bytes>\S+) "(?P<ref>[^"]*)" "(?P<ua>[^"]*)"'
    r'(?: host=(?P<host>\S+))?'
)

# WHICH SITE THIS PAGE IS ABOUT. Two hosts share this machine, and for a long time they
# shared one log with no field to tell them apart — so /traffic/ counted
# provenance.openstudy.id's home page as openstudy.id's and every case page read as
# unvisited. Splitting the files fixed it, but only by convention: the next vhost added
# without an access_log line lands back in this file and pollutes it again, silently.
#
# So the log now carries the host and this checks it. A line with no host field is from
# before the change and is not counted — there is nothing to lose, since the site was
# not being logged at all until then.
SITE_HOSTS = {"openstudy.id", "www.openstudy.id"}

SCANNER = re.compile(
    r"\.env|\.git|/\.aws|/\.ssh|wp-|wordpress|phpunit|eval-stdin|/vendor/|cgi-bin"
    r"|\.php|\.asp|\.jsp|/admin|/manager/|/solr|/hudson|/jenkins|/config\.|\.sql"
    r"|/backup|/shell|/\.svn|/\.hg|autodiscover|/owa/|/boaform|/luci|/dana-na|/\.well-known/pki",
    re.I,
)
BOT = re.compile(r"bot\b|crawler|spider|slurp|scan|monitor|curl/|wget|python-requests"
                 r"|go-http|okhttp|headless|preview|fetcher|validator|uptime|pingdom", re.I)
FURNITURE = re.compile(r"^/(favicon\.ico|robots\.txt|sitemap\.xml|manifest\.webmanifest)$"
                       r"|^/_astro/|^/\.well-known/|\.(js|css|map|png|jpe?g|svg|webp|woff2?"
                       r"|ico|json|txt|xml|csv|pdf|gz|geojson|topojson|webm|mp4|zip)$", re.I)

SITE_PAGES = {
    "/": "Home", "/work/": "Every question", "/about/": "About", "/cv/": "CV",
    "/stack/": "Stack", "/standards/": "Standards",
    "/contribute/": "Contribute",
    "/people/": "People", "/rights/": "Rights and licences", "/errata/": "Errata",
    "/traffic/": "This page",
}
CASES = {
    "haze": "Fire and haze", "rice": "Rice and food security", "poverty": "Poverty mapping",
    "trade": "Trade complexity", "jakarta": "Jakarta is sinking", "forest": "Forest watch",
    "transit": "Transit equity", "airquality": "Air quality", "narrative": "Global narrative",
    "nightlights": "Nightlights",
}
for _s, _n in CASES.items():
    SITE_PAGES[f"/{_s}/"] = _n
    SITE_PAGES[f"/{_s}/plain/"] = f"{_n} — for anyone"
    SITE_PAGES[f"/{_s}/article/"] = f"{_n} — technical"

MONTHS = {m: i for i, m in enumerate(
    "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}

# THE BROWSER TEST, and the most useful signal in the whole log.
#
# The first run of this reported 29 visitors, mean depth 1.2 pages, median visit 0
# seconds, and a "who" list containing onyphe.net (a scanning service by trade),
# colocationamerica.com, scw.cloud, hosted-by-itldc.com and a forged example.com. Those
# are not readers. They declare an ordinary browser user-agent and ask for exactly one
# page, and no user-agent rule will ever catch them, because the string is a claim the
# client makes about itself and costs nothing to fake.
#
# What cannot be faked as cheaply is the SHAPE of a real page load. A browser rendering a
# page goes back for its stylesheet, its scripts and its icon; an automated client asking
# whether a host exists fetches the HTML and stops. So a visitor who never once requested
# an asset never once rendered a page.
#
# The limitation, stated because it is real: a returning reader with a warm cache may
# re-request nothing, and would be misread as automated. It costs a small undercount of
# the most loyal readers, which is the right direction to be wrong in — the alternative
# was a headline number made almost entirely of scanners.
BROWSER_ASSET = re.compile(r"^/_astro/|^/assistant\.js$|^/favicon\.svg$"
                           r"|\.(css|js|woff2?|svg|png|jpe?g|webp)$", re.I)

# Networks that are infrastructure rather than a reader, kept out of the "who" list.
CLOUD = re.compile(r"amazonaws|googleusercontent|azure|digitalocean|linode|vultr|hetzner"
                   r"|ovh\.|contabo|oracle|cloudflare|fastly|akamai|censys|shodan"
                   r"|internet-measurement|bitsight|driftnet|palo-?alto|leakix"
                   r"|onyphe|binaryedge|netsystemsresearch|securitytrails|stretchoid"
                   r"|colocationamerica|itldc|scw\.cloud|ptr\.network|example\.com", re.I)


# ── the visitor key ────────────────────────────────────────────────────────────────────
def salt() -> bytes:
    """Read the salt, creating it once. Losing this file unlinks every stored hash."""
    try:
        return SALT_FILE.read_bytes()
    except OSError:
        STATE.mkdir(parents=True, exist_ok=True)
        s = secrets.token_bytes(32)
        SALT_FILE.write_bytes(s)
        try:
            SALT_FILE.chmod(0o600)
        except OSError:
            pass
        return s


def vhash(ip: str, s: bytes) -> str:
    return hashlib.blake2b(s + ip.encode(), digest_size=6).hexdigest()


# ── who, at the level of an organisation ───────────────────────────────────────────────
def registered(host: str) -> str:
    """Cut a PTR name back to something coarse: mail.dephub.go.id -> dephub.go.id.

    Deliberately not the full hostname. The host often identifies one machine, and one
    machine at a small organisation is close to identifying a person; the registered
    domain answers "which organisation" and stops there.
    """
    host = host.lower().rstrip(".")
    parts = host.split(".")
    if len(parts) <= 2:
        return host
    # co.id, go.id, ac.id, com.au, co.uk … keep three labels
    if len(parts[-2]) <= 3 and len(parts[-1]) <= 3:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def resolve(ip: str) -> tuple[str, str]:
    """(network, country) for one address. Called once per new visitor, then cached."""
    net = ""
    try:
        socket.setdefaulttimeout(1.5)
        net = registered(socket.gethostbyaddr(ip)[0])
    except Exception:
        net = ""
    country = ""
    try:
        out = subprocess.run(["geoiplookup", ip], capture_output=True, text=True,
                             timeout=3).stdout
        m = re.search(r":\s*([A-Z]{2}),", out)
        if m:
            country = m.group(1)
    except Exception:
        pass
    return net, country


def _identity() -> dict:
    try:
        return json.loads(IDENTITY.read_text())
    except (OSError, json.JSONDecodeError):
        return {}


# ── log reading ────────────────────────────────────────────────────────────────────────
def _logs() -> list[pathlib.Path]:
    if not LOG_DIR.is_dir():
        return []
    return sorted((f for f in LOG_DIR.iterdir() if f.name.startswith("access.log")),
                  key=lambda f: f.name)


def _open(f: pathlib.Path):
    return gzip.open(f, "rt", errors="replace") if f.suffix == ".gz" \
        else f.open("rt", errors="replace")


def _epoch(ts: str) -> int:
    """03/Sep/2026:13:10:19 +0000 -> epoch seconds."""
    try:
        head, off = ts.split(" ", 1)
        d, mon, rest = head.split("/", 2)
        year, hh, mm, ss = rest.split(":", 1)[0], *rest.split(":")[1:4]
        dt = datetime(int(year), MONTHS[mon], int(d), int(hh), int(mm), int(ss),
                      tzinfo=timezone.utc)
        sign = 1 if off[0] == "+" else -1
        dt -= sign * timedelta(hours=int(off[1:3]), minutes=int(off[3:5]))
        return int(dt.timestamp())
    except Exception:
        return 0


def _canon(path: str) -> str | None:
    path = path.split("?", 1)[0].split("#", 1)[0]
    if path[:4] == "http":
        cut = path.find("/", path.find("//") + 2)
        path = path[cut:] if cut != -1 else "/"
    if not path.startswith("/"):
        return None
    if not path.endswith("/") and "." not in path.rsplit("/", 1)[-1]:
        path += "/"
    return path if path in SITE_PAGES else None


def _family(ua: str) -> str:
    for n, name in (("Edg/", "Edge"), ("OPR/", "Opera"), ("Firefox/", "Firefox"),
                    ("Chrome/", "Chrome"), ("Safari/", "Safari")):
        if n in ua:
            return name
    return "Other"


def _platform(ua: str) -> str:
    for n, name in (("iPhone", "iPhone"), ("iPad", "iPad"), ("Android", "Android"),
                    ("Mac OS X", "macOS"), ("Windows", "Windows"), ("Linux", "Linux"),
                    ("CrOS", "ChromeOS")):
        if n in ua:
            return name
    return "Other"


# ── the build ──────────────────────────────────────────────────────────────────────────
def build(resolve_new: bool = True) -> dict:
    s = salt()
    ident = _identity()

    hits: list[dict] = []          # one per human page request
    rendered: set[str] = set()      # visitors who ever fetched an asset: see BROWSER_ASSET
    counts = collections.Counter()  # the excluded categories
    status: collections.Counter = collections.Counter()
    probes: collections.Counter = collections.Counter()
    bot_agents: collections.Counter = collections.Counter()
    requests_by_day: collections.Counter = collections.Counter()
    total = unparsed = 0

    for f in _logs():
        try:
            fh = _open(f)
        except OSError:
            continue
        with fh:
            for line in fh:
                m = LINE.match(line)
                if not m:
                    unparsed += 1
                    continue
                g = m.groupdict()
                # Another host's request is not this site's traffic, and counting it
                # here is how the dashboard came to report provenance's home page as
                # openstudy.id's most-read page.
                if g.get("host") not in SITE_HOSTS:
                    continue
                total += 1
                when = _epoch(g["ts"])
                day = time.strftime("%Y-%m-%d", time.gmtime(when)) if when else "?"
                requests_by_day[day] += 1
                code = int(g["status"])
                status[code] += 1
                path, ua = g["path"], g["ua"]

                if SCANNER.search(path):
                    counts["scanner_probes"] += 1
                    probes[path.split("?")[0][:58]] += 1
                    continue
                if 300 <= code < 400:
                    counts["redirects"] += 1
                    continue
                if BOT.search(ua) or ua in ("-", ""):
                    counts["declared_bots"] += 1
                    bot_agents[(ua[:38] or "none declared")] += 1
                    continue
                if code >= 400:
                    counts["client_errors"] += 1
                    continue
                if FURNITURE.search(path.split("?")[0]):
                    counts["assets_and_furniture"] += 1
                    if BROWSER_ASSET.search(path.split("?")[0]):
                        rendered.add(vhash(g["ip"], s))
                    continue
                route = _canon(path)
                if route is None:
                    counts["off_site_paths"] += 1
                    continue
                hits.append({"v": vhash(g["ip"], s), "ip": g["ip"], "t": when,
                             "p": route, "ref": g["ref"], "ua": ua})

    # A page request from a visitor who never fetched an asset was not a page being read.
    # Counted and reported rather than silently dropped: it is most of what looks like
    # traffic, and pretending otherwise is the failure this whole page exists to avoid.
    before = len(hits)
    hits = [h for h in hits if h["v"] in rendered]
    counts["never_rendered_a_page"] = before - len(hits)

    # resolve only the visitors we have never seen, then forget the address
    if resolve_new:
        for h in hits:
            if h["v"] not in ident:
                net, country = resolve(h["ip"])
                ident[h["v"]] = {"net": net, "country": country,
                                 "first": time.strftime("%Y-%m-%d", time.gmtime(h["t"])),
                                 "days": []}
    for h in hits:
        h.pop("ip", None)          # the address does not travel any further than this

    # ── group into sessions ────────────────────────────────────────────────────────
    hits.sort(key=lambda h: (h["v"], h["t"]))
    fresh: list[dict] = []
    for v, group in _by_visitor(hits):
        cur: list[dict] = []
        for h in group:
            if cur and h["t"] - cur[-1]["t"] > SESSION_GAP:
                fresh.append(_session(v, cur, ident))
                cur = []
            cur.append(h)
        if cur:
            fresh.append(_session(v, cur, ident))

    # merge with what is already stored (the logs only reach back 14 days)
    stored = {}
    try:
        for line in SESSIONS.read_text().splitlines():
            try:
                r = json.loads(line)
                stored[(r["v"], r["start"])] = r
            except json.JSONDecodeError:
                continue
    except OSError:
        pass
    for r in fresh:
        stored[(r["v"], r["start"])] = r

    cutoff = time.time() - KEEP_DAYS * 86400
    sessions = [r for r in stored.values() if r["start"] >= cutoff]
    sessions.sort(key=lambda r: r["start"])

    # New versus returning, counted in SESSIONS rather than days. The first version used
    # distinct days, which reported a visitor who came back three hours later — a separate
    # session by any definition — as new. Days are still recorded, because "came back on
    # another day" is the stronger signal and the page shows both.
    days_of: dict[str, set] = collections.defaultdict(set)
    visits_of: collections.Counter = collections.Counter()
    for r in sessions:
        days_of[r["v"]].add(r["day"])
        visits_of[r["v"]] += 1
    for v, ds in days_of.items():
        if v in ident:
            ident[v]["days"] = sorted(ds)
            ident[v]["first"] = min(ds)
            ident[v]["sessions"] = visits_of[v]
    # A RECORD GOES WITH THE LAST OF ITS VISITS. This file also spares a second lookup of an
    # address, so it was never pruned, and it kept a code, an organisation and a country for
    # months after the ninety days that /rights/#visits gives a visit. Everybody in the logs
    # has a session above, so nobody who is still being read is dropped here.
    ident = {v: i for v, i in ident.items() if v in days_of}
    for i, r in enumerate(sessions):
        earlier = sum(1 for x in sessions[:i] if x["v"] == r["v"])
        r["visit_no"] = earlier + 1
        r["returning"] = earlier > 0
        r["days_seen"] = len(days_of.get(r["v"], ()))

    STATE.mkdir(parents=True, exist_ok=True)
    SESSIONS.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in sessions))
    IDENTITY.write_text(json.dumps(ident, ensure_ascii=False, indent=1))

    doc = _aggregate(sessions, ident, counts, status, probes, bot_agents,
                     requests_by_day, total, unparsed)
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    return doc


def _by_visitor(hits):
    cur_v, group = None, []
    for h in hits:
        if h["v"] != cur_v:
            if group:
                yield cur_v, group
            cur_v, group = h["v"], []
        group.append(h)
    if group:
        yield cur_v, group


def _session(v: str, hits: list[dict], ident: dict) -> dict:
    ref = next((h["ref"] for h in hits if h["ref"] and h["ref"] != "-"), "")
    host = re.sub(r"^https?://", "", ref).split("/")[0].lower() if ref else ""
    if "openstudy.id" in host or "18.141.229.57" in host:
        host = ""
    info = ident.get(v, {})
    return {
        "v": v,
        "start": hits[0]["t"],
        "end": hits[-1]["t"],
        "day": time.strftime("%Y-%m-%d", time.gmtime(hits[0]["t"])),
        "seconds": hits[-1]["t"] - hits[0]["t"],
        "pages": [h["p"] for h in hits],
        "entry": hits[0]["p"],
        "exit": hits[-1]["p"],
        "from": host,
        "net": info.get("net", ""),
        "country": info.get("country", ""),
        "browser": _family(hits[-1]["ua"]),
        "platform": _platform(hits[-1]["ua"]),
    }


def _aggregate(sessions, ident, counts, status, probes, bot_agents,
               requests_by_day, total, unparsed) -> dict:
    views = sum(len(r["pages"]) for r in sessions)
    pages: collections.Counter = collections.Counter()
    entries: collections.Counter = collections.Counter()
    hours: collections.Counter = collections.Counter()
    weekdays: collections.Counter = collections.Counter()
    by_day: dict[str, dict] = collections.defaultdict(
        lambda: {"views": 0, "sessions": 0, "visitors": set()})
    nets: collections.Counter = collections.Counter()
    countries: collections.Counter = collections.Counter()
    froms: collections.Counter = collections.Counter()
    browsers: collections.Counter = collections.Counter()
    platforms: collections.Counter = collections.Counter()

    for r in sessions:
        for p in r["pages"]:
            pages[p] += 1
        entries[r["entry"]] += 1
        local = datetime.fromtimestamp(r["start"], JAKARTA)
        hours[local.hour] += 1
        weekdays[local.strftime("%a")] += 1
        d = by_day[r["day"]]
        d["views"] += len(r["pages"])
        d["sessions"] += 1
        d["visitors"].add(r["v"])
        if r["net"] and not CLOUD.search(r["net"]):
            nets[r["net"]] += 1
        if r["country"]:
            countries[r["country"]] += 1
        if r["from"]:
            froms[r["from"]] += 1
        browsers[r["browser"]] += 1
        platforms[r["platform"]] += 1

    visitors = {r["v"] for r in sessions}
    per_visitor = collections.Counter(r["v"] for r in sessions)
    returning = sum(1 for v in visitors if per_visitor[v] > 1)
    multi_day = sum(1 for v in visitors
                    if len(ident.get(v, {}).get("days", [])) > 1)
    days = sorted(by_day)
    depths = [len(r["pages"]) for r in sessions] or [0]
    durs = sorted(r["seconds"] for r in sessions) or [0]
    reading = [d for d in durs if d > 0]

    return {
        "generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "views": views,
        "sessions": len(sessions),
        "visitors": len(visitors),
        "returning_visitors": returning,
        "multi_day_visitors": multi_day,
        "requests_total": total,
        "unparseable_lines": unparsed,
        "excluded": dict(counts),
        "window": {"from": days[0] if days else None, "to": days[-1] if days else None,
                   "session_days": len(days), "log_days": len(requests_by_day)},
        "depth": {"mean": round(sum(depths) / len(depths), 1), "max": max(depths),
                  "one_page": sum(1 for d in depths if d == 1)},
        "duration": {"median": durs[len(durs) // 2],
                     "median_engaged": (reading[len(reading) // 2] if reading else 0),
                     "longest": durs[-1]},
        "by_day": [{"day": d, "views": by_day[d]["views"],
                    "sessions": by_day[d]["sessions"],
                    "visitors": len(by_day[d]["visitors"]),
                    "requests": requests_by_day.get(d, 0)} for d in days],
        "by_hour": [{"hour": h, "sessions": hours.get(h, 0)} for h in range(24)],
        "by_weekday": [{"day": d, "sessions": weekdays.get(d, 0)}
                       for d in ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")],
        "top_pages": [{"path": p, "name": SITE_PAGES.get(p, p), "views": n}
                      for p, n in pages.most_common(30)],
        "entry_pages": [{"path": p, "name": SITE_PAGES.get(p, p), "sessions": n}
                        for p, n in entries.most_common(12)],
        "networks": [{"net": k, "sessions": v} for k, v in nets.most_common(20)],
        "countries": [{"code": k, "sessions": v} for k, v in countries.most_common(20)],
        "referrers": [{"host": k, "sessions": v} for k, v in froms.most_common(15)],
        "browsers": [{"name": k, "sessions": v} for k, v in browsers.most_common()],
        "platforms": [{"name": k, "sessions": v} for k, v in platforms.most_common()],
        "status": [{"code": k, "n": v} for k, v in sorted(status.items())],
        "top_probes": [{"path": k, "n": v} for k, v in probes.most_common(12)],
        "bot_agents": [{"agent": k, "n": v} for k, v in bot_agents.most_common(8)],
        # newest first, and only the shape of the visit — never an address
        "recent": [{"v": r["v"], "start": r["start"], "seconds": r["seconds"],
                    "pages": r["pages"], "from": r["from"], "net": r["net"],
                    "country": r["country"], "browser": r["browser"],
                    "platform": r["platform"], "returning": r.get("returning", False),
                    "visit_no": r.get("visit_no", 1), "days_seen": r.get("days_seen", 1)}
                   for r in sessions[::-1][:60]],
        "retention": {"logs_days": 14, "sessions_days": KEEP_DAYS},
        "timezone": "Asia/Jakarta (UTC+7)",
    }


def snapshot() -> dict:
    """What the endpoint serves: the last aggregate written, without touching the logs."""
    try:
        return json.loads(OUT.read_text())
    except (OSError, json.JSONDecodeError):
        return {"error": "no snapshot yet", "generated": None}


def readable() -> bool:
    files = _logs()
    return bool(files) and os.access(files[0], os.R_OK)
