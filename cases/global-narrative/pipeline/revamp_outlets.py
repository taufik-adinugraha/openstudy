"""Outlet country (spec "Outlet country"): the starting outlet rule now, the audited rule once the audit exists.

An outlet is a host (lower case, without a leading "www."), except where the list names a host with a path prefix
(bbc.com/indonesia), which then covers the URLs under it. Its country (FIPS 10-4) comes from the first of:
  1. the list: a path-prefix entry, else a host entry, else a site entry (a site covers every host under it, as the
     old case's 98 sites did);
  2. GDELT's May 2018 lookup: the host, else the site;
  3. the country-code domain, through the ISO 3166-1 to FIPS 10-4 crosswalk, except the codes sold for other uses;
  4. none: the outlet is neither foreign nor domestic.
The site is the registrable domain under the Public Suffix List (ICANN and private sections; version recorded).

The starting list is frozen here: ID_SITES and FOREIGN_IN_ID_LANG as committed in da418c2 (read from attribution.py
and checked against the fingerprint below, so a later edit there stops the run) and the language pairs' named outlets.
"""
from __future__ import annotations

import ast
import csv
import hashlib
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

import revamp_common as rc

ATTRIBUTION = rc.PIPELINE / "attribution.py"
# SHA-256 of the sorted, newline-joined ID_SITES (98 sites) as committed in da418c2
ID_SITES_SHA256 = "6671fa43a176cd6283b4b225c39f60432b00a66bfed9aa58dd57e8ffc899dd55"
SOLD_TLDS = frozenset(("ac", "ai", "am", "cc", "co", "fm", "gg", "gl", "im", "io", "la", "ly", "me", "ms", "nu", "sh",
                       "tk", "to", "tv", "ws"))
LOOKUP_FROM = object()                          # a starting entry that is foreign with its country from step 2

# FOREIGN_IN_ID_LANG's countries (spec: bbc.com United Kingdom, dw.com Germany, voaindonesia.com, benarnews.org,
# rfa.org and mongabay.co.id United States, ucanews.com foreign with its country from step 2 or the audit)
FOREIGN_SITES = {"bbc.com": "UK", "dw.com": "GM", "voaindonesia.com": "US", "benarnews.org": "US", "rfa.org": "US",
                 "mongabay.co.id": "US", "ucanews.com": LOOKUP_FROM}
# the language pairs' named outlets (spec "The language pairs: named outlets")
PAIR_HOSTS_ID = ("thejakartapost.com", "jakartaglobe.id", "en.tempo.co", "en.antaranews.com", "english.kontan.co.id",
                 "indonesiabusinesspost.com", "voinews.id")
PAIR_PREFIX_FOREIGN = {("bbc.com", "/indonesia"): "UK", ("dw.com", "/id"): "GM", ("benarnews.org", "/indonesian"): "US"}
PAIR_HOSTS_FOREIGN = {"voaindonesia.com": "US", "mongabay.co.id": "US"}
STATE_EN = ("en.antaranews.com", "voinews.id")          # the English pair's domestic state outlets
STATE_ID_SITES = ("antaranews.com", "rri.co.id")         # the Indonesian pair's, with their hosts


def old_lists() -> tuple[set[str], set[str]]:
    """ID_SITES and FOREIGN_IN_ID_LANG from the old attribution.py, read without importing it."""
    tree = ast.parse(ATTRIBUTION.read_text(encoding="utf-8"))
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) \
                and node.targets[0].id in ("ID_SITES", "FOREIGN_IN_ID_LANG"):
            found[node.targets[0].id] = {e.value for e in node.value.elts}
    sites, foreign = found["ID_SITES"], found["FOREIGN_IN_ID_LANG"]
    digest = hashlib.sha256("\n".join(sorted(sites)).encode()).hexdigest()
    if len(sites) != 98 or digest != ID_SITES_SHA256:
        raise SystemExit(f"attribution.py's ID_SITES is not the list committed in da418c2 "
                         f"({len(sites)} sites, sha256 {digest[:12]}); the starting list may not change")
    if foreign != set(FOREIGN_SITES):
        raise SystemExit("attribution.py's FOREIGN_IN_ID_LANG is not the list committed in da418c2")
    return sites, foreign


# ── Public Suffix List ──────────────────────────────────────────────────────────────────────────────────────────
class PSL:
    """The registrable domain of a host under the Public Suffix List (the list's own algorithm: the longest
    matching rule, wildcards, exceptions, and '*' when nothing matches)."""

    def __init__(self, text: str):
        self.rules, self.wild, self.exc = set(), set(), set()
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("//"):
                continue
            rule = line.split()[0].lower()
            try:
                rule = ".".join(lab.encode("idna").decode("ascii") if not lab.isascii() and lab != "*" else lab
                                for lab in rule.split("."))
            except UnicodeError:
                pass
            if rule.startswith("!"):
                self.exc.add(rule[1:])
            elif rule.startswith("*."):
                self.wild.add(rule[2:])
            else:
                self.rules.add(rule)
        self.site = lru_cache(maxsize=500_000)(self._site)

    def _suffix_labels(self, labels: list[str]) -> int:
        n = len(labels)
        for i in range(n):                          # longest first
            cand = ".".join(labels[i:])
            if cand in self.exc:                    # an exception: the rule minus its leftmost label
                return n - i - 1
            if cand in self.rules:
                return n - i
            if i + 1 <= n - 1 and ".".join(labels[i + 1:]) in self.wild:
                return n - i
        return 1                                    # the default rule "*"

    def _site(self, host: str) -> str:
        host = host.strip(".").lower()
        if not host or host.replace(".", "").isdigit():
            return host
        labels = host.split(".")
        k = self._suffix_labels(labels)
        return host if len(labels) <= k else ".".join(labels[-(k + 1):])


# ── hosts and URLs ──────────────────────────────────────────────────────────────────────────────────────────────
def host_of(url: str) -> str:
    """The URL's host name in lower case, without a leading 'www.' (spec 'Host and site')."""
    try:
        h = urlsplit(url.strip()).hostname or ""
    except ValueError:
        return ""
    return norm_host(h)


def norm_host(h: str) -> str:
    h = (h or "").strip().lower().rstrip(".")
    if "@" in h:
        h = h.rsplit("@", 1)[1]
    if ":" in h and not h.startswith("["):
        h = h.split(":", 1)[0]
    return h[4:] if h.startswith("www.") else h


def path_of(url: str) -> str:
    try:
        return urlsplit(url.strip()).path or "/"
    except ValueError:
        return "/"


def is_antara(host: str, psl: "PSL") -> bool:
    """Antara's sites: every site whose name begins with 'antara' (spec 'Coders': never fetched)."""
    return psl.site(norm_host(host)).startswith("antara")


# ── the rule ────────────────────────────────────────────────────────────────────────────────────────────────────
class Resolver:
    """Outlet country under a list (the starting list, or the audited list later)."""

    def __init__(self, sites: dict, hosts: dict, prefixes: dict, lookup: dict, tld_fips: dict, psl: PSL):
        self.sites, self.hosts, self.prefixes = sites, hosts, prefixes
        self.prefix_hosts = {h for h, _ in prefixes}
        self.lookup, self.tld_fips, self.psl = lookup, tld_fips, psl
        self.country = lru_cache(maxsize=500_000)(self._country)

    def outlet(self, host: str, path: str = "/") -> str:
        host = norm_host(host)
        if host in self.prefix_hosts:
            for (h, p) in self.prefixes:
                if h == host and (path == p or path.startswith(p + "/")):
                    return h + p
        return host

    def outlet_country(self, host: str, path: str = "/") -> tuple[str | None, str]:
        """(FIPS code or None, the step that gave it) for an article's host and URL path."""
        host = norm_host(host)
        if host in self.prefix_hosts:
            for (h, p), c in self.prefixes.items():
                if h == host and (path == p or path.startswith(p + "/")):
                    return c, "list (path)"
        return self.country(host)

    def _country(self, host: str) -> tuple[str | None, str]:
        if host in self.hosts:
            c = self.hosts[host]
            return (c, "list (host)") if c is not LOOKUP_FROM else self._from_lookup(host, foreign=True)
        site = self.psl.site(host) if host else ""
        if site in self.sites:
            c = self.sites[site]
            return (c, "list (site)") if c is not LOOKUP_FROM else self._from_lookup(host, foreign=True)
        c = self.lookup.get(host) or (self.lookup.get(site) if host not in self.lookup else None)
        if c:
            return c, "gdelt lookup"
        tld = host.rsplit(".", 1)[-1] if "." in host else ""
        if tld and tld not in SOLD_TLDS and tld in self.tld_fips:
            return self.tld_fips[tld], "country domain"
        return None, "none"

    def _from_lookup(self, host: str, foreign: bool) -> tuple[str | None, str]:
        """A starting entry that is foreign without a country: step 2's country; none if step 2 gives none or
        gives Indonesia, which the list says it is not."""
        site = self.psl.site(host)
        c = self.lookup.get(host) or (self.lookup.get(site) if host not in self.lookup else None)
        if c and not (foreign and c == rc.INDONESIA):
            return c, "list (foreign) + gdelt lookup"
        return None, "list (foreign), no country"

    def may_be_indonesian(self, host: str) -> bool:
        """Spec 'What the pull keeps': Indonesian on the starting outlet list, ending in '.id', or filed as Indonesia
        in GDELT's 2018 lookup."""
        host = norm_host(host)
        if host.endswith(".id"):
            return True
        if self.hosts.get(host) == rc.INDONESIA:
            return True
        site = self.psl.site(host) if host else ""
        if self.sites.get(site) == rc.INDONESIA:
            return True
        c = self.lookup.get(host) or (self.lookup.get(site) if host not in self.lookup else None)
        return c == rc.INDONESIA


def load_lookup(path: Path = rc.INPUTS / "MASTER-GDELTDOMAINSBYCOUNTRY-MAY2018.TXT") -> dict[str, str]:
    out = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        f = line.rstrip("\r").split("\t")
        if len(f) >= 2 and f[0] and len(f[1]) == 2:
            out.setdefault(norm_host(f[0]), f[1].upper())
    return out


def load_tld_fips(path: Path = rc.INPUTS / "fips_iso.csv") -> dict[str, str]:
    out = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["tld"] and r["fips"]:
                out.setdefault(r["tld"], r["fips"])
    return out


def load_psl(path: Path = rc.INPUTS / "public_suffix_list.dat") -> PSL:
    return PSL(path.read_text(encoding="utf-8"))


def starting_entries() -> tuple[dict, dict, dict]:
    """The starting outlet list: (site entries, host entries, path-prefix entries), each to a FIPS code."""
    id_sites, _ = old_lists()
    sites = {s: rc.INDONESIA for s in id_sites}
    sites.update(FOREIGN_SITES)
    hosts = {h: rc.INDONESIA for h in PAIR_HOSTS_ID}
    hosts.update(PAIR_HOSTS_FOREIGN)
    return sites, hosts, dict(PAIR_PREFIX_FOREIGN)


def starting_resolver() -> Resolver:
    sites, hosts, prefixes = starting_entries()
    return Resolver(sites, hosts, prefixes, load_lookup(), load_tld_fips(), load_psl())


def input_fingerprints() -> dict:
    """The inputs the rule reads, by SHA-256, for the run's records."""
    man = rc.read_json(rc.INPUTS / "manifest.json", {"files": {}})["files"]
    out = {k: {"sha256": v["sha256"], "fetched_utc": v["fetched_utc"], **({"version": v["version"]}
                                                                            if v.get("version") else {})}
           for k, v in man.items()}
    p = rc.INPUTS / "fips_iso.csv"
    if p.exists():
        out["fips_iso.csv"] = {"sha256": rc.sha256_file(p)}
    return out


def check_inputs() -> None:
    """Every input file is on disk and matches its manifest (the VM gets them by copy from the laptop)."""
    man = rc.read_json(rc.INPUTS / "manifest.json", {"files": {}})["files"]
    need = ("countryInfo.txt", "LOOKUP-COUNTRIES.TXT", "MASTER-GDELTDOMAINSBYCOUNTRY-MAY2018.TXT",
            "public_suffix_list.dat")
    for n in need:
        p = rc.INPUTS / n
        if n not in man or not p.exists() or rc.sha256_file(p) != man[n]["sha256"]:
            raise SystemExit(f"input {n} is missing or differs from its manifest: copy data/revamp/inputs/ from "
                             f"the laptop (rsync) before the run")
    if not (rc.INPUTS / "fips_iso.csv").exists():
        raise SystemExit("data/revamp/inputs/fips_iso.csv is missing: copy it from the laptop")
