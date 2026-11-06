"""Which of the 514 units are cities (kota) and which are regencies (kabupaten). Pure stdlib, so every step can import it.

BPS's four-digit code says which: its last two digits are 71 or above for a city and below 71 for a regency, so the third
digit of a city's code is 7 (crosswalk.py matches the boundary file to BPS on the same rule).

A name does not say it. Kota Baru (6302), Kotawaringin Barat (6201) and Kotawaringin Timur (6202) are regencies whose
names begin with "Kota". Until 6 November 2026 the city-and-rural fits (article.py, replicate.py) and the count of cities
(plain_extract.py) marked a city by that prefix, and so counted those three with the cities: 101 where Indonesia has 98.
`named_kota` is that first marker. It is kept only so the same run can report the first fits beside the corrected ones,
and the size of the correction can be read from the record.
"""

from __future__ import annotations

FIRST_MARKER = "a name beginning with 'Kota'"
MARKER = "BPS's regency code: the last two digits are 71 or above"


def is_city(bps_code) -> bool:
    """True for a city (kota), from its four-digit BPS code."""
    code = str(bps_code).strip().zfill(4)
    if len(code) != 4 or not code.isdigit():
        raise ValueError(f"not a four-digit BPS regency code: {bps_code!r}")
    return int(code[2:]) >= 71


def named_kota(name) -> bool:
    """The first run's marker: the name begins with 'Kota'. Wrong for three regencies; see above."""
    return str(name).startswith("Kota")
