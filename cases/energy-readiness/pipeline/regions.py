"""BPS's regencies and provinces as of each wave, and the matching of printed names to their codes.

Definition D1: the units are BPS's 514 regencies and cities on BPS's 4-digit codes; provinces are 34 in the
2021 wave and 38 in the 2024 wave. The 2022 split of Papua created four provinces (BPS codes 92 Papua Barat
Daya, 95 Papua Selatan, 96 Papua Tengah, 97 Papua Pegunungan) and gave the 26 regencies that moved into them
new codes (9107 Sorong became 9202, 9401 Merauke became 9501, ...). Every other code is the same in both
waves. Provinces 91 and 94 keep their codes but cover less land from the split on.

Where the lists come from:
- membership and codes: BPS's code bridge (sig.bps.go.id, `rest-bridging/getwilayah`), whose periods are
  dated: BPS 2020 semester 1 for the 2021 wave (no regency was created or renumbered between 2020 and the
  2022 split) and BPS 2024 semester 1 for the 2024 wave. One call per province, kept as served in
  data/raw/bps_bridge/<period>/;
- names: the bridge's own (upper case, title-cased here); cities carry "Kota", regencies their bare name, as
  in BPS's tables;
- cross-check: BPS's web API domain lists (`domain/type/prov` and `domain/type/kab`), which still follow the
  34-province office structure. They must list exactly the 2021 wave's 34 provinces and 514 regencies.

The same bridge, at its 2025 period, pairs BPS regency codes with Kemendagri's (`kemendagri_codes`), which
the village loader needs.

Name matching (definition D3): `norm()` drops the words 'Kabupaten', 'Kab.' and 'Kota' (and 'Adm.', which
only Jakarta's units carry), reads 'Kep.' as 'Kepulauan', removes punctuation and spaces, and ignores case.
A few regencies were renamed, or are spelled differently by different publishers (BPS included); those
equivalences are listed in ALIASES, each one by name, and applied to both sides. Nothing else is guessed. A
printed name is matched within its province; the province is folded to its pre-split extent first, so a
regency printed under 'Papua' or under 'Papua Selatan' is found either way. When a regency and a city share
a name (Bandung, Kota Bandung) a name that does not say 'Kota' is the regency.

    from regions import Gazetteer, load
    g = Gazetteer(load())
    g.province("Prov. Nusa Tenggara Timur")             -> '53'
    g.regency("KAB. SUMBA TIMUR", "53", wave=2024)       -> '5302'
"""

from __future__ import annotations

import json
import re
import time

import pandas as pd
import requests

import config
import util

BRIDGE = "https://sig.bps.go.id/rest-bridging/getwilayah"
PERIODS = {2021: "2020_1.2020", 2024: "2024_1.2025"}   # BPS semester and Kemendagri year of each wave's list
VILLAGE_PERIOD = "2025_2.2025"                          # Kemendagri 2025 codes, as Indeks Desa 2025 uses them
BPS_DOMAIN = "https://webapi.bps.go.id/v1/api/domain/type/{kind}/key/{key}/"
NEW_PROVINCES = {"92": "91", "95": "94", "96": "94", "97": "94"}   # created in 2022, and the province they left
SPLIT_FIRST_YEAR = 2022        # rows for years before this are coded as in the 2021 wave, from it on as in 2024
N_REGENCIES = 514
N_PROVINCES = {2021: 34, 2024: 38}

# Names that differ between sources, as norm() keys, brought to one form on both sides of a match: renamed
# regencies, and spellings that differ between BPS's own lists or the documents read. Each was needed by a
# source (9 October 2026); nothing is matched by similarity.
ALIASES = {
    "TOBASAMOSIR": "TOBA",                       # renamed Toba in 2020; BPS's 2020 list and PMK 120/2020
    "MALUKUTENGGARABARAT": "KEPULAUANTANIMBAR",  # renamed Kepulauan Tanimbar in 2019; CELIOS, ESDM
    "PADANGSIDIMPUAN": "PADANGSIDEMPUAN",        # BPS's 2020 and 2024 lists spell it differently
    "MAHAKAMULU": "MAHAKAMHULU",                 # likewise
    "SIAUTAGULANDANGBIARO": "KEPULAUANSIAUTAGULANDANGBIARO",
}
# Province spellings beyond BPS's own names, as province keys (see _pkey).
PROVINCE_ALIASES = {
    "NAD": "ACEH", "NANGGROEACEHDARUSSALAM": "ACEH", "PEMERINTAHACEH": "ACEH",
    "SUMUT": "SUMATERAUTARA", "NORTHSUMATRA": "SUMATERAUTARA", "SUMATRAUTARA": "SUMATERAUTARA",
    "SUMBAR": "SUMATERABARAT", "SUMATRABARAT": "SUMATERABARAT",
    "SUMSEL": "SUMATERASELATAN", "SUMATRASELATAN": "SUMATERASELATAN",
    "RIAUDARATAN": "RIAU",
    "BANGKABELITUNG": "KEPULAUANBANGKABELITUNG", "BABEL": "KEPULAUANBANGKABELITUNG",
    "KEPRI": "KEPULAUANRIAU",
    "DKI": "DKIJAKARTA", "JAKARTA": "DKIJAKARTA", "DAERAHKHUSUSIBUKOTAJAKARTA": "DKIJAKARTA",
    "DAERAHKHUSUSJAKARTA": "DKIJAKARTA", "DKJAKARTA": "DKIJAKARTA", "JAKARTARAYA": "DKIJAKARTA",
    "DIY": "DIYOGYAKARTA", "YOGYAKARTA": "DIYOGYAKARTA", "DAERAHISTIMEWAYOGYAKARTA": "DIYOGYAKARTA",
    "JABAR": "JAWABARAT", "JATENG": "JAWATENGAH", "JATIM": "JAWATIMUR",
    "NTB": "NUSATENGGARABARAT", "NTT": "NUSATENGGARATIMUR",
    "KALBAR": "KALIMANTANBARAT", "KALTENG": "KALIMANTANTENGAH", "KALSEL": "KALIMANTANSELATAN",
    "KALTIM": "KALIMANTANTIMUR", "KALTARA": "KALIMANTANUTARA",
    "SULUT": "SULAWESIUTARA", "SULTENG": "SULAWESITENGAH", "SULSEL": "SULAWESISELATAN",
    "SULTRA": "SULAWESITENGGARA", "SULBAR": "SULAWESIBARAT",
    "MALUT": "MALUKUUTARA", "IRIANJAYABARAT": "PAPUABARAT", "IRIANJAYA": "PAPUA",
    "PAPUAPEGUNGAN": "PAPUAPEGUNUNGAN",          # CELIOS 2026, regency appendix
}

_SMALL = {"DAN": "dan", "DI": "DI", "DKI": "DKI"}


def _bridge_codes(period: str) -> tuple[list[dict], dict[str, list[dict]]]:
    """Provinces and their regencies from BPS's code bridge, for one period (cached as served)."""
    base = config.RAW / "bps_bridge" / period
    provs = util.get_json(BRIDGE, base / "provinsi_0.json",
                          params={"level": "provinsi", "parent": "0", "periode_merge": period})
    if not provs:
        raise SystemExit(f"BPS bridge: no provinces for period {period}")
    kabs = {}
    for p in provs:
        kabs[p["kode_bps"]] = util.get_json(BRIDGE, base / f"kabupaten_{p['kode_bps']}.json",
                                            params={"level": "kabupaten", "parent": p["kode_bps"],
                                                    "periode_merge": period})
    return provs, kabs


def _bps_domain(kind: str) -> list[dict]:
    """BPS web API domain list ('prov' or 'kab'), cached as served; the key never leaves this function."""
    import bps
    dest = config.RAW / "bps" / "domain" / f"{kind}.json"
    if not dest.exists():
        try:                       # an error message would carry the URL, and with it the key: say only what failed
            r = requests.get(BPS_DOMAIN.format(kind=kind, key=bps.key()), headers=util.UA, timeout=120)
            r.raise_for_status()
            j = r.json()
        except (requests.RequestException, ValueError) as e:
            raise SystemExit(f"BPS domain list {kind}: {type(e).__name__}") from None
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(j))
        util.record(dest, BPS_DOMAIN.format(kind=kind, key="<BPS_API_KEY>"))
        time.sleep(1.0)
    j = json.loads(dest.read_text())
    if j.get("data-availability") != "available":
        raise SystemExit(f"BPS domain list {kind}: {j.get('data-availability')}")
    meta, rows = j["data"]
    if meta.get("pages", 1) != 1:
        raise SystemExit(f"BPS domain list {kind} has {meta['pages']} pages; page through it")
    return rows


def _title(s: str) -> str:
    words = []
    for w in s.replace("KEP.", "KEPULAUAN").split():
        words.append(_SMALL.get(w, w.capitalize()))
    return " ".join(words)


def is_city_code(code: str) -> bool:
    return len(code) == 4 and code[2:] >= "71"


def build() -> pd.DataFrame:
    """Both waves' provinces and regencies, checked; written to data/official/regions.parquet."""
    rows, checks = [], {}
    for wave, period in PERIODS.items():
        provs, kabs = _bridge_codes(period)
        if len(provs) != N_PROVINCES[wave]:
            raise SystemExit(f"regions {wave}: {len(provs)} provinces, expected {N_PROVINCES[wave]}")
        n = 0
        for p in provs:
            pc = p["kode_bps"]
            rows.append({"code": pc, "level": "province", "name": _title(p["nama_bps"]), "province_code": pc,
                         "wave": wave})
            for k in kabs[pc]:
                c = k["kode_bps"]
                if not (len(c) == 4 and c[:2] == pc):
                    raise SystemExit(f"regions {wave}: regency code {c} under province {pc}")
                nm = re.sub(r"^(KAB\.?|KABUPATEN|KOTA)\s+(ADM\.\s*|ADMINISTRASI\s+)?", "", k["nama_bps"].strip())
                rows.append({"code": c, "level": "regency",
                             "name": ("Kota " if is_city_code(c) else "") + _title(nm),
                             "province_code": pc, "wave": wave})
                n += 1
        if n != N_REGENCIES:
            raise SystemExit(f"regions {wave}: {n} regencies, expected {N_REGENCIES}")
        checks[wave] = {"period": period, "provinces": len(provs), "regencies": n}
    df = pd.DataFrame(rows)
    dup = df[df.duplicated(["wave", "code"], keep=False)]
    if len(dup):
        raise SystemExit(f"regions: duplicate codes {dup[['wave', 'code']].values.tolist()}")

    # the 2021 list against BPS's web API domain lists (the 34-province office structure)
    dprov = {r["domain_id"][:2] for r in _bps_domain("prov")}
    dkab = {r["domain_id"] for r in _bps_domain("kab")}
    w21 = df[df["wave"] == 2021]
    if dprov != set(w21.loc[w21.level == "province", "code"]) or dkab != set(w21.loc[w21.level == "regency", "code"]):
        raise SystemExit("regions: the 2021 bridge list differs from BPS's web API domain lists: "
                         f"{sorted(dkab ^ set(w21.loc[w21.level == 'regency', 'code']))}")
    checks["web_api_domain_list"] = f"{len(dprov)} provinces and {len(dkab)} regencies, the same codes as 2021"

    # the split: exactly the provinces and codes it should have touched
    a = set(df[(df.wave == 2021) & (df.level == "regency")]["code"])
    b = set(df[(df.wave == 2024) & (df.level == "regency")]["code"])
    gone, new = sorted(a - b), sorted(b - a)
    if {c[:2] for c in gone} - {"91", "94"} or {c[:2] for c in new} - set(NEW_PROVINCES):
        raise SystemExit(f"regions: codes changed outside the Papua split: {gone} / {new}")
    xw = crosswalk(df)
    checks["papua_split"] = {"codes_changed": len(gone),
                             "moved": {r.code_2021: r.code_2024 for r in xw.itertuples() if r.code_2021 != r.code_2024}}
    out = config.DATA / "official"
    out.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out / "regions.parquet", index=False)
    (out / "regions_checks.json").write_text(json.dumps(checks, indent=1, default=str))
    print(f"  [regions] 2021: {checks[2021]['provinces']} provinces, {checks[2021]['regencies']} regencies "
          f"(bridge {PERIODS[2021]}); 2024: {checks[2024]['provinces']} provinces, {checks[2024]['regencies']} "
          f"regencies (bridge {PERIODS[2024]}); {len(gone)} codes changed by the Papua split; "
          f"web API domain lists agree with 2021")
    return df


def load() -> pd.DataFrame:
    p = config.DATA / "official" / "regions.parquet"
    if not p.exists():
        raise SystemExit("data/official/regions.parquet is missing: run `ingest_official.py regions` first")
    return pd.read_parquet(p)


# ── names ────────────────────────────────────────────────────────────────────────────────────────
_ADMIN = {"kabupaten": False, "kab": False, "kota": True, "kotamadya": True, "kodya": True,
          "adm": None, "administrasi": None}


def _words(name: str) -> tuple[list[str], bool | None]:
    """The name's words without 'Kabupaten', 'Kab.', 'Kota' (and 'Adm.'), and whether those said city or
    regency ('Kep.' is read as 'Kepulauan')."""
    s = str(name).replace("\u00a0", " ")
    s = re.sub(r"\b(Kab|Kota|Adm|Kep)\.(?=\S)", r"\1. ", s, flags=re.I)
    s = re.sub(r"\bKep\.\s*", "Kepulauan ", s, flags=re.I)
    kept, says = [], set()
    for w in s.split():
        k = w.lower().rstrip(".")
        if k in _ADMIN:
            if _ADMIN[k] is not None:
                says.add(_ADMIN[k])
            continue
        kept.append(w)
    return kept, (says.pop() if len(says) == 1 else None)


def norm(name: str) -> str:
    """The matching key of a regency name (definition D3): without the words 'Kabupaten', 'Kab.' and 'Kota'
    (nor 'Adm.'), without punctuation or spaces, upper case; 'Kep.' counts as 'Kepulauan'."""
    return re.sub(r"[^A-Z0-9]", "", " ".join(_words(name)[0]).upper())


def city_flag(name: str) -> bool | None:
    """True if the printed name says Kota, False if it says Kabupaten or Kab., None if neither (or both)."""
    return _words(name)[1]


def canon(key: str) -> str:
    """A norm() key with publishers' variant spellings (ALIASES) brought to one form. Applied to both sides of
    a match, since BPS's own lists spell a few names differently between periods."""
    return ALIASES.get(key, key)


def _keys(name: str) -> list[str]:
    """norm(), then the same keeping 'Kota' (for 'Kota Baru', 'Kota Waringin Barat' printed as two words)."""
    s = re.sub(r"\b(kabupaten|kab\b\.?)\s*", " ", str(name), flags=re.I)
    s = re.sub(r"\bKep\.\s*", "Kepulauan ", s, flags=re.I)
    full = re.sub(r"[^A-Z0-9]", "", s.upper())
    return list(dict.fromkeys(canon(x) for x in (norm(name), full) if x))


def _pkey(name: str) -> str:
    s = re.sub(r"\bKep\.\s*", "Kepulauan ", str(name), flags=re.I).upper()
    s = re.sub(r"\b(PROVINSI|PROVINCE|PROV)\b\.?", " ", s)
    s = re.sub(r"[^A-Z]", "", s)
    return PROVINCE_ALIASES.get(s, s)


def one_edit(a: str, b: str) -> bool:
    """True if a and b differ by at most one inserted, deleted or changed letter."""
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    s, t = (a, b) if len(a) < len(b) else (b, a)
    return any(s == t[:i] + t[i + 1:] for i in range(len(t)))


def fold(province_code: str) -> str:
    """A province's pre-split extent: the four provinces created in 2022 fold into 91 and 94."""
    return NEW_PROVINCES.get(province_code, province_code)


class Gazetteer:
    """Printed names to BPS codes, for both waves."""

    def __init__(self, regions: pd.DataFrame | None = None):
        df = load() if regions is None else regions
        self.df = df
        self._prov = {}
        for r in df[df.level == "province"].itertuples():
            self._prov.setdefault(_pkey(r.name), r.code)
        self._reg: dict[int, dict[tuple[str, str], list[str]]] = {}
        self._nat: dict[int, dict[str, list[str]]] = {}
        self._pc: dict[int, dict[str, str]] = {}
        for wave in PERIODS:
            reg = df[(df.wave == wave) & (df.level == "regency")]
            idx, nat = {}, {}
            for r in reg.itertuples():
                k = canon(norm(r.name))
                idx.setdefault((fold(r.province_code), k), []).append(r.code)
                nat.setdefault(k, []).append(r.code)
            self._reg[wave], self._nat[wave] = idx, nat
            self._pc[wave] = dict(zip(reg.code, reg.province_code))
        self._xw = crosswalk(df)

    def province(self, printed: str) -> str | None:
        """The province's code (the four 2022 provinces have their own), or None."""
        return self._prov.get(_pkey(printed))

    @staticmethod
    def _pick(cands: list[str], flag: bool | None) -> str | None:
        cands = list(dict.fromkeys(cands))
        if len(cands) == 1:
            return cands[0]
        if len(cands) > 1:
            want_city = bool(flag)          # a bare name is the regency when a city shares it
            pick = [c for c in cands if is_city_code(c) == want_city]
            return pick[0] if len(pick) == 1 else None
        return None

    def regency(self, printed: str, province_code: str, wave: int) -> str | None:
        """The regency's code in `wave`'s coding, matched within the (folded) province, or None."""
        if province_code is None:
            return None
        flag = city_flag(printed)
        group = fold(province_code)
        for k in _keys(printed):
            got = self._pick(self._reg[wave].get((group, k), []), flag)
            if got:
                return got
        return None

    def regency_national(self, printed: str, wave: int, near: str | None = None) -> str | None:
        """For lists printed without provinces: the regency's code if the name is unique in the country (or
        unique within the province `near`, the province of the row printed before it)."""
        flag = city_flag(printed)
        for k in _keys(printed):
            cands = self._nat[wave].get(k, [])
            got = self._pick(cands, flag)
            if got:
                return got
            if near and len(cands) > 1:
                got = self._pick([c for c in cands if fold(self._pc[wave][c]) == fold(near)], flag)
                if got:
                    return got
        return None

    def province_near(self, printed: str) -> list[str]:
        """Provinces whose name is one letter away from the printed one (for listing, never applied)."""
        k = _pkey(printed)
        return sorted({c for key, c in self._prov.items() if one_edit(k, key)})

    def regency_near(self, printed: str, provinces, wave: int, exclude=()) -> list[str]:
        """Regencies of the (folded) provinces whose key is one letter away from the printed name's, of the kind
        the name states (either kind if it states neither)."""
        flag, keys, groups = city_flag(printed), _keys(printed), {fold(p) for p in provinces if p}
        out = set()
        for (grp, k), codes in self._reg[wave].items():
            if grp in groups and any(one_edit(x, k) for x in keys):
                out |= {c for c in codes if (flag is None or is_city_code(c) == flag) and c not in exclude}
        return sorted(out)

    def province_of(self, code: str, wave: int) -> str:
        return self._pc[wave][code]

    def to_wave(self, code: str, wave: int) -> str:
        """A regency code in the other wave's coding (identical except for the 26 moved by the Papua split)."""
        col_from, col_to = ("code_2024", "code_2021") if wave == 2021 else ("code_2021", "code_2024")
        m = self._xw.set_index(col_from)[col_to]
        return m.get(code, code)


def crosswalk(df: pd.DataFrame) -> pd.DataFrame:
    """Every regency's 2021 and 2024 code (514 rows). Codes the split changed are paired by name within the
    folded province (definition D1)."""
    a = df[(df.wave == 2021) & (df.level == "regency")]
    b = df[(df.wave == 2024) & (df.level == "regency")]
    same = sorted(set(a.code) & set(b.code))
    rows = [{"code_2021": c, "code_2024": c} for c in same]
    olda = a[~a.code.isin(same)]
    newb = b[~b.code.isin(same)]
    used = set()
    for r in newb.itertuples():
        hit = [o.code for o in olda.itertuples()
               if fold(o.province_code) == fold(r.province_code) and canon(norm(o.name)) == canon(norm(r.name))
               and is_city_code(o.code) == is_city_code(r.code)]
        if len(hit) != 1 or hit[0] in used:
            raise SystemExit(f"regions: cannot pair {r.code} {r.name} with a 2021 code ({hit})")
        used.add(hit[0])
        rows.append({"code_2021": hit[0], "code_2024": r.code})
    if len(rows) != N_REGENCIES or len(used) != len(olda):
        raise SystemExit(f"regions: crosswalk has {len(rows)} rows; {len(olda) - len(used)} old codes unpaired")
    return pd.DataFrame(rows).sort_values("code_2024").reset_index(drop=True)


def kemendagri_codes(period: str = VILLAGE_PERIOD) -> dict[str, str]:
    """Kemendagri regency code ('PP.RR') -> BPS regency code, from BPS's bridge at regency level.
    The bridge prints Kemendagri codes as numbers, so a trailing zero is lost ('91.1' is 91.10); it is put
    back here."""
    _, kabs = _bridge_codes(period)
    out = {}
    for pc, ks in kabs.items():
        for k in ks:
            d = str(k["kode_dagri"]).strip()
            m = re.fullmatch(r"(\d{2})\.(\d{1,2})", d)
            if not m:
                raise SystemExit(f"bridge {period}: Kemendagri code {d!r} for {k['kode_bps']}")
            d = f"{m.group(1)}.{m.group(2).ljust(2, '0')}"
            if d in out and out[d] != k["kode_bps"]:
                raise SystemExit(f"bridge {period}: Kemendagri {d} maps to {out[d]} and {k['kode_bps']}")
            out[d] = k["kode_bps"]
    if len(out) != N_REGENCIES:
        raise SystemExit(f"bridge {period}: {len(out)} Kemendagri regency codes, expected {N_REGENCIES}")
    return out
