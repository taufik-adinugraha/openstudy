"""The 34 provinces every table is put on, and the names each source uses for them.

BPS's web API lists 34 provinces (checked 2026-10-09: no separate domain yet for the four Papua
provinces created in 2022). ESDM's 2024 tables list 38; their four new provinces are added back into
the province they came from, so every source is on the same 34 units and trends stay comparable.
"""

from __future__ import annotations

import re

# BPS code -> (name as BPS writes it, English name used on the pages)
PROVINCES: dict[str, tuple[str, str]] = {
    "11": ("Aceh", "Aceh"),
    "12": ("Sumatera Utara", "North Sumatra"),
    "13": ("Sumatera Barat", "West Sumatra"),
    "14": ("Riau", "Riau"),
    "15": ("Jambi", "Jambi"),
    "16": ("Sumatera Selatan", "South Sumatra"),
    "17": ("Bengkulu", "Bengkulu"),
    "18": ("Lampung", "Lampung"),
    "19": ("Kepulauan Bangka Belitung", "Bangka Belitung Islands"),
    "21": ("Kepulauan Riau", "Riau Islands"),
    "31": ("DKI Jakarta", "Jakarta"),
    "32": ("Jawa Barat", "West Java"),
    "33": ("Jawa Tengah", "Central Java"),
    "34": ("DI Yogyakarta", "Yogyakarta"),
    "35": ("Jawa Timur", "East Java"),
    "36": ("Banten", "Banten"),
    "51": ("Bali", "Bali"),
    "52": ("Nusa Tenggara Barat", "West Nusa Tenggara"),
    "53": ("Nusa Tenggara Timur", "East Nusa Tenggara"),
    "61": ("Kalimantan Barat", "West Kalimantan"),
    "62": ("Kalimantan Tengah", "Central Kalimantan"),
    "63": ("Kalimantan Selatan", "South Kalimantan"),
    "64": ("Kalimantan Timur", "East Kalimantan"),
    "65": ("Kalimantan Utara", "North Kalimantan"),
    "71": ("Sulawesi Utara", "North Sulawesi"),
    "72": ("Sulawesi Tengah", "Central Sulawesi"),
    "73": ("Sulawesi Selatan", "South Sulawesi"),
    "74": ("Sulawesi Tenggara", "Southeast Sulawesi"),
    "75": ("Gorontalo", "Gorontalo"),
    "76": ("Sulawesi Barat", "West Sulawesi"),
    "81": ("Maluku", "Maluku"),
    "82": ("Maluku Utara", "North Maluku"),
    "91": ("Papua Barat", "West Papua"),
    "94": ("Papua", "Papua"),
}

# Provinces created in 2022, folded back into the province they were carved from.
FOLDED = {"Papua Barat Daya": "91", "Papua Selatan": "94", "Papua Tengah": "94", "Papua Pegunungan": "94"}

# Spellings seen in ESDM, HEESI, CELIOS, GEM, Climate TRACE and geoBoundaries, beyond the BPS name and
# the English name. Matching is on a normalised key (see key()), so case, dots and "Prov." do not matter.
ALIASES = {
    "11": ["NAD", "Nanggroe Aceh Darussalam"],
    "12": ["North Sumatera"],
    "13": ["West Sumatera"],
    "16": ["South Sumatera"],
    "19": ["Bangka Belitung", "Kep Bangka Belitung", "Babel", "Bangka-Belitung Islands"],
    "21": ["Kep Riau", "Kepri"],
    "31": ["DKI", "Jakarta Raya", "Special Capital Region of Jakarta", "Jakarta Special Capital Region",
           "Daerah Khusus Ibukota Jakarta", "Daerah Khusus Jakarta", "DK Jakarta"],
    "34": ["Yogyakarta", "DIY", "D I Yogyakarta", "Daerah Istimewa Yogyakarta", "Special Region of Yogyakarta"],
    "51": [],
    "91": ["Irian Jaya Barat", "West Papua", "Papua Barat"],
    "94": ["Irian Jaya"],
}


def key(name: str) -> str:
    """A matching key: upper case, letters only, without province prefixes."""
    s = re.sub(r"[^A-Za-z ]+", " ", str(name)).upper()
    s = re.sub(r"\b(PROVINSI|PROV|PROVINCE|OF)\b", " ", s)
    return re.sub(r"\s+", "", s)


_LOOKUP: dict[str, str] = {}
for _code, (_bps, _en) in PROVINCES.items():
    for _n in (_bps, _en, *ALIASES.get(_code, [])):
        _LOOKUP[key(_n)] = _code
for _n, _code in FOLDED.items():
    _LOOKUP[key(_n)] = _code
_LOOKUP[key("Southwest Papua")] = "91"
for _n in ("South Papua", "Central Papua", "Highland Papua", "Papua Highlands", "Papua Mountains"):
    _LOOKUP[key(_n)] = "94"


def code(name: str) -> str | None:
    """The BPS code for any spelling of a province, or None (never a guess)."""
    return _LOOKUP.get(key(name))


def name(code_: str) -> str:
    return PROVINCES[code_][1]


CODES = tuple(PROVINCES)
