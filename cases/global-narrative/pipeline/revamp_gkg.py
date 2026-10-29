"""GDELT's GKG 2.1 for the revamp: the master lists, the pull's filter and one 15-minute file (spec "GDELT's GKG",
"What the pull keeps", "Topic classes (questions 3 to 5)", "Question 9: ... topics", B-5). Shared by revamp_timing.py
and revamp_pull.py; nothing here reads a result.

A file is downloaded into memory, checked against the master list's MD5, read line by line and dropped: no raw file
touches the disk. Each file's records go to one staging table (every WEB record with the fields the totals and
country counts need; the article fields only for kept records), which revamp_pull.py turns into the day's tables.
"""
from __future__ import annotations

import gzip
import hashlib
import io
import re
import time
import zipfile
from collections import Counter
from functools import lru_cache
from pathlib import Path

import revamp_common as rc
import revamp_outlets as ro

GDELT_DIR = rc.OUT / "gdelt"
GKG_DIR = rc.OUT / "gkg"
STAGE = GKG_DIR / "stage"                        # <day>/<feed>-<ts>.parquet, deleted once the day is written
FILES = GKG_DIR / "files"                        # <day>.jsonl, the file record (spec "What the pull keeps")
MASTER = {"en": "https://data.gdeltproject.org/gdeltv2/masterfilelist.txt",
          "tr": "https://data.gdeltproject.org/gdeltv2/masterfilelist-translation.txt"}
NAME_RE = re.compile(r"/(\d{14})\.(translation\.)?(gkg\.csv|export\.CSV)\.zip$")
STAMPS = tuple(f"{h:02d}{m:02d}00" for h in range(24) for m in (0, 15, 30, 45))
assert len(STAMPS) == 96
N_COLS = 27
MAX_TRIES = 3                                    # "a failed file is tried twice more after a pause"
PAUSES = (60, 300)
BALI_ADM1 = "ID02"                               # B-5: Bali's FIPS 10-4 ADM1 code, confirmed by the timing run
KEEP_COUNTRIES = frozenset((rc.INDONESIA,) + rc.PANEL)

# 0-based columns (the spec counts from 1)
C_RID, C_DATE, C_COLL, C_URL = 0, 1, 2, 4
C_V1THEMES, C_V2THEMES, C_V1LOC, C_V1ORGS, C_TONE, C_ALLNAMES, C_TRANS, C_EXTRAS = 7, 8, 9, 13, 15, 23, 25, 26


# ── master lists ────────────────────────────────────────────────────────────────────────────────────────────────
def master_lists() -> "pd.DataFrame":
    """Both feeds' master lists, fetched once (raw copies kept gzipped with their SHA-256), as a table of the GKG
    and export files stamped inside the window: feed, kind, ts, day, size, md5, url."""
    import pandas as pd
    import requests
    out = GDELT_DIR / "masterlists.parquet"
    if out.exists():
        return pd.read_parquet(out)
    GDELT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for feed, url in MASTER.items():
        raw = GDELT_DIR / f"masterfilelist-{feed}.txt.gz"
        if not raw.exists():
            rc.log(f"  master list {feed}: downloading")
            r = requests.get(url, timeout=600, headers={"User-Agent": rc.UA})
            r.raise_for_status()
            body = r.content
            raw.write_bytes(gzip.compress(body, compresslevel=6))
            rc.add_to_manifest(GDELT_DIR, raw.name, url, rc.utc_now(), sha256_uncompressed=hashlib.sha256(
                body).hexdigest(), bytes_uncompressed=len(body))
        text = gzip.decompress(raw.read_bytes()).decode("utf-8", "replace")
        lo, hi = rc.WINDOW_START.strftime("%Y%m%d"), rc.WINDOW_END.strftime("%Y%m%d")
        for line in text.splitlines():
            p = line.split()
            if len(p) != 3:
                continue
            m = NAME_RE.search(p[2])
            if not m or (feed == "tr") != bool(m.group(2)):
                continue
            ts = m.group(1)
            if not (lo <= ts[:8] <= hi):
                continue
            rows.append((feed, "gkg" if m.group(3) == "gkg.csv" else "export", ts,
                         f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}", int(p[0]) if p[0].isdigit() else -1, p[1].lower(),
                         p[2].replace("http://", "https://", 1)))
    df = pd.DataFrame(rows, columns=["feed", "kind", "ts", "day", "size", "md5", "url"])
    dup = int(df.duplicated(["feed", "kind", "ts"]).sum())
    df = df.drop_duplicates(["feed", "kind", "ts"], keep="first").reset_index(drop=True)
    df.to_parquet(out, index=False)
    rc.write_json(GDELT_DIR / "masterlists.json", {"built_utc": rc.utc_now(), "rows": len(df),
                                                   "duplicate_stamps_dropped": dup})
    return df


def month_order(y: int, m: int) -> list[str]:
    """The month's days ordered by key (draw gkg-day): the regular sample at rate k is the first k complete ones."""
    return rc.ordered("gkg-day", [d.isoformat() for d in rc.month_days(y, m)])


def jobs_for(ml, day: str) -> list[dict]:
    """Both feeds' 96 stamped files of a day, as jobs."""
    out = []
    for feed in ("en", "tr"):
        for r in day_files(ml, day, feed).itertuples(index=False):
            out.append({"day": day, "feed": feed, "ts": r.ts, "url": r.url, "size": int(r.size), "md5": r.md5})
    return out


def day_files(ml, day: str, feed: str) -> "pd.DataFrame":
    """The day's GKG files of one feed: the 96 stamped 000000 to 234500 (spec 'A day is the 96 files')."""
    d = ml[(ml["kind"] == "gkg") & (ml["feed"] == feed) & (ml["day"] == day)]
    return d[d["ts"].str[8:].isin(STAMPS)]


# ── the filter ──────────────────────────────────────────────────────────────────────────────────────────────────
RID_RE = re.compile(r"^(\d{14})-(T?)(\d+)$")
SRCLC_RE = re.compile(r"srclc:\s*([A-Za-z]{3})")
TITLE_RE = re.compile(r"<PAGE_TITLE>(.*?)</PAGE_TITLE>", re.S)
AUTHORS_RE = re.compile(r"<PAGE_AUTHORS>(.*?)</PAGE_AUTHORS>", re.S)


def _words(items) -> re.Pattern:
    alts = sorted({re.escape(x).replace(r"\ ", r"\s+") for x in items}, key=len, reverse=True)
    return re.compile(r"(?<!\w)(?:" + "|".join(alts) + r")(?!\w)", re.I)


SPORT_NAMES = ("FIFA", "UEFA", "AFC", "AFF", "PSSI", "BWF", "FIBA", "Olympic", "Olympics", "Paralympic", "Paralympics",
               "Asian Games", "SEA Games", "ASEAN Para Games", "Commonwealth Games", "World Cup", "Asian Cup",
               "Thomas Cup", "Uber Cup", "Sudirman Cup", "Indonesia Open", "Indonesia Masters", "MotoGP", "Moto2",
               "Moto3", "Formula One", "Formula 1", "Grand Prix", "Premier League", "Champions League",
               "Europa League", "La Liga", "Serie A", "Bundesliga", "Liga 1", "NBA", "Wimbledon", "Australian Open",
               "French Open", "US Open", "Davis Cup", "Tour de France", "Persija", "Persib", "Arema", "Timnas")
SPORT_WORDS = ("football", "soccer", "futsal", "badminton", "volleyball", "basketball", "boxing", "tennis", "golf",
               "MotoGP", "Olympic", "Olympics", "Paralympic", "sepak bola", "sepakbola", "pesepak bola",
               "bulu tangkis", "bulutangkis", "pebulu tangkis", "voli", "tinju", "olahraga", "atlet", "Piala Dunia",
               "Piala Asia", "Piala AFF", "Liga 1", "Timnas", "SEA Games", "Asian Games", "Formula 1", "F1")
SPORT_NAMES_RE = _words(SPORT_NAMES)
SPORT_WORDS_RE = _words(SPORT_WORDS)
_CANON_N = {re.sub(r"\s+", " ", x.lower()): x for x in SPORT_NAMES}
_CANON_W = {re.sub(r"\s+", " ", x.lower()): x for x in SPORT_WORDS}
BRICS_RE = re.compile(r"(?<!\w)brics(?!\w)", re.I)
CAPITAL_RE = re.compile(r"(?<!\w)(?:nusantara|ikn)(?!\w)", re.I)
NICKEL = "WB_2935_NICKEL"
# Q3-e: automated quake bulletins (applied when scoring, to the kept title and URL)
QUAKE_RE = re.compile(r"(?i)\b(m|mag(nitude)?)\s?[1-9][.,]\d\b")

# ── the six classes (spec "Topic classes"); "followed by" means the exact rest of the name ──────────────────────
NAT_EXCEPT = frozenset((
    "ICE", "ICEY", "ICY", "CHILL", "FRIGID", "WINTRY", "WINTRY_BLAST", "COLD_SNAP", "COLDSNAP", "COLD_SPELL",
    "BITTER_COLD", "EXTREME_COLD", "SEVERE_COLD", "DEEP_FREEZE", "DEEPFREEZE", "FREEZE_DEEPENS",
    "FREEZING_TEMPERATURES", "FROSTBITE", "HYPOTHERMIA", "BITTER_WEATHER", "SMOG", "WATER_LEVEL", "HIGH_WATER",
    "HIGH_WATERS", "EROSION", "DESERTIFICATION", "LOCUST", "LOCUSTS"))
MAN_EXCEPT_PARTS = ("SUSPICIOUS", "SUBSTANCE", "POWER", "ELECTRICITY", "BROWNOUT", "SERVICE_DISRUPTION", "FIRE_TRUCK")
DIS_EXACT = frozenset(("NATURAL_DISASTER", "MANMADE_DISASTER", "DISASTER_FIRE", "EMERG_INDUSTRIALACCIDENT",
                       "EMERG_MASSCASUALTY", "SOC_TRAFFICACCIDENT"))
DIS_PREFIX = ("AVIATION_INCIDENT", "MARITIME_INCIDENT", "ROAD_INCIDENT", "RAIL_INCIDENT", "PIPELINE_INCIDENT")
CRI_ECON = frozenset(("ECON_MONEYLAUNDERING", "ECON_IDENTITYTHEFT", "ECON_COUNTERFEITMONEY",
                      "ECON_SUSPICIOUSACTIVITYREPORT"))
CRI_EXACT = frozenset((
    "TERROR", "SUICIDE_ATTACK", "JIHAD", "EXTREMISM", "ARMEDCONFLICT", "INSURGENCY", "REBELLION", "REBELS",
    "SEPARATISTS", "SEIGE", "LANDMINE", "ASSASSINATION", "KIDNAP", "RELEASE_HOSTAGE", "ARREST", "DEATH_PENALTY", "RAPE",
    "GENDER_VIOLENCE", "TORTURE", "HUMAN_RIGHTS_ABUSES", "SELF_IDENTIFIED_ATROCITY", "ORGANIZED_CRIME", "DRUG_TRADE",
    "SMUGGLING", "HUMAN_TRAFFICKING", "BLACK_MARKET", "MARITIME_PIRACY", "CYBER_ATTACK", "CORRUPTION", "CRM_ARSON",
    "CRM_BOMBTHREAT", "UNGP_CRIME_VIOLENCE", "SOC_GENERALCRIME")) | CRI_ECON
CRI_PREFIX = ("HUMAN_RIGHTS_ABUSES_", "CRIME_", "TAX_TERROR_GROUP_", "TAX_CARTELS_")
CRI_ROLES = frozenset(("CRIMINAL", "CRIMINALS", "THIEF", "THIEVES", "ROBBER", "ROBBERS", "SMUGGLER", "HACKER",
                       "HACKERS", "PIRATE", "PIRATES", "INSURGENT", "INSURGENTS", "SEPARATIST", "SEPARATISTS"))
POL_EXACT = frozenset((
    "PROTEST", "VIOLENT_UNREST", "STRIKE", "GRIEVANCES", "MOVEMENT_SOCIAL", "MOVEMENT_WOMENS", "MOVEMENT_ENVIRONMENTAL",
    "ELECTION", "ELECTION_FRAUD", "DEMOCRACY", "LEGISLATION", "LEG_CONSTITUTIONALAMENDMENT", "CONSTITUTIONAL",
    "IMPEACHMENT", "POLITICAL_TURMOIL", "POLITICAL_PRISONER", "TAKE_OFFICE", "RESIGNATION", "VETO", "RATIFY",
    "FREESPEECH", "MEDIA_CENSORSHIP", "INTERNET_CENSORSHIP", "ALLIANCE", "NEGOTIATIONS", "SOVEREIGNTY", "SANCTIONS",
    "POL_HOSTVISIT", "MILITARY_COOPERATION", "SOC_DIPLOMCOOP", "SOC_DIPLOMRECOG", "UNGP_POLITICAL_FREEDOMS",
    "SLFID_CIVIL_LIBERTIES", "SLFID_DICTATORSHIP", "SLFID_RULE_OF_LAW"))
POL_PREFIX = ("UNREST_", "GOV_", "TAX_POLITICAL_PARTY_")
POL_ROLES = frozenset(("POLITICIAN", "POLITICIANS", "LAWMAKER", "LAWMAKERS", "CANDIDATE", "CANDIDATES", "ACTIVIST",
                       "ACTIVISTS", "DEMONSTRATOR", "DEMONSTRATORS", "DIPLOMAT", "DIPLOMATS", "AMBASSADOR",
                       "AMBASSADORS"))
ECO_EXACT = frozenset((
    "EPU_ECONOMY", "EPU_ECONOMY_HISTORIC", "TAX_ECON_PRICE", "ENV_MINING", "ENV_METALS", "ENV_COAL", "ENV_OIL",
    "ENV_NATURALGAS", "ENV_BIOFUEL", "ENV_SOLAR", "ENV_WINDPOWER", "ENV_HYDRO", "ENV_GEOTHERMAL", "ENV_NUCLEARPOWER",
    "FUELPRICES", "UNEMPLOYMENT", "PRIVATIZATION", "AUSTERITY", "NEW_CONSTRUCTION", "AGRICULTURE", "FOOD_STAPLE",
    "UNGP_JOB_OPPORTUNITIES_EMPLOYMENT", "UNGP_JOB_OPPORTUNITIES_WORKING_CONDITIONS", "SLFID_ECONOMIC_DEVELOPMENT",
    "SLFID_ECONOMIC_POWER", "SLFID_MINERAL_RESOURCES", "SLFID_NATURAL_RESOURCES", "WB_698_TRADE", "WB_2935_NICKEL",
    "WB_1079_COMMODITIES_AND_RESOURCES", "WB_1698_COAL_MINING", "WB_2575_TRADE_POLICY_AND_INVESTMENT_AGREEMENTS",
    "WB_2581_PREFERENTIAL_TRADE_AND_INVESTMENT_AGREEMENTS", "WB_769_INVESTMENT_POLICY", "WB_2552_INVESTMENT_PROMOTION"))
ECO_EPU_POLICY = frozenset((
    "BUDGET", "BUDGET_OUTFLOW", "BUDGET_OUTFLOWS", "CENTRAL_BANK", "CREDIT_CRUNCH", "DEFICIT", "FEDERAL_RESERVE",
    "FISCAL_POLICY", "INTEREST_RATE", "INTEREST_RATES", "MINISTRY_OF_FINANCE", "MONETARY_POLICY", "NATIONAL_SPENDING",
    "PUBLIC_INVESTMENT", "SPENDING", "TAX", "WORLD_TRADE_ORGANIZATION", "BANK_OF_JAPAN", "BANK_OF_KOREA",
    "PEOPLES_BANK_OF_CHINA", "PEOPLE_BANK_OF_CHINA"))
TCS_EXACT = frozenset(("TOURISM", "WB_825_TOURISM", "WB_589_ECOTOURISM",
                       "WB_1765_CULTURE_HERITAGE_AND_SUSTAINABLE_TOURISM", "WB_3009_CULTURAL_SERVICES"))
TCS_ROLES = frozenset((
    "TOURIST", "TOURISTS", "HOTELIER", "HOTELIERS", "HOTEL_MANAGER", "HOTEL_MANAGERS", "TRAVEL_AGENT", "ARTIST",
    "ARTISTS", "MUSICIAN", "SINGER", "SINGERS", "ACTOR", "ACTRESS", "ACTRESSES", "ENTERTAINER", "ENTERTAINERS",
    "FILM_DIRECTOR", "FILM_STAR", "DANCER", "BALLET_DANCER", "PAINTER", "PAINTERS", "SCULPTOR", "POET", "NOVELIST",
    "COMPOSER", "CHEF", "CHEFS", "EXECUTIVE_CHEF", "FOOD_CRITIC", "ATHLETE", "PROFESSIONAL_ATHLETE", "SPORTSMAN",
    "FOOTBALLER", "FOOTBALL_COACH", "TENNIS_PLAYER", "BOXER", "BOXERS", "SWIMMER", "WRESTLER", "JOCKEY", "REFEREE",
    "SPORTSCASTER", "ATHLETIC_TRAINER", "ATHLETICS_DIRECTOR"))
CLASSES = ("DIS", "CRI", "POL", "ECO", "TCS", "OTH")


@lru_cache(maxsize=300_000)
def theme_class(t: str) -> int:
    """1 to 5 for a theme in a class, 0 for a theme in no class."""
    if t.startswith("TAX_FNCACT_"):
        role = t[11:]
        return 2 if role in CRI_ROLES else 3 if role in POL_ROLES else 5 if role in TCS_ROLES else 0
    if t in DIS_EXACT:
        return 1
    if t.startswith("NATURAL_DISASTER_"):
        return 0 if t[17:] in NAT_EXCEPT else 1
    if t.startswith("MANMADE_DISASTER_"):
        return 0 if t == "MANMADE_DISASTER_IMPLIED" or any(p in t for p in MAN_EXCEPT_PARTS) else 1
    if t.startswith(DIS_PREFIX):
        return 1
    if t in CRI_EXACT or t.startswith(CRI_PREFIX):
        return 2
    if t in POL_EXACT or t.startswith(POL_PREFIX):
        return 3
    if t in ECO_EXACT:
        return 4
    if t.startswith("ECON_"):
        return 0 if t.startswith(("ECON_DEVELOPMENTORGS", "ECON_WORLDCURRENCIES")) or t in CRI_ECON else 4
    if t.startswith("EPU_CATS_"):
        return 0 if t in ("EPU_CATS_NATIONAL_SECURITY", "EPU_CATS_HEALTHCARE") or \
            t.startswith("EPU_CATS_MIGRATION") else 4
    if t.startswith("EPU_POLICY_"):
        return 4 if t[11:] in ECO_EPU_POLICY else 0
    if t.startswith("TAX_ECON_FREETRADEAGREEMENTS"):
        return 4
    if t in TCS_EXACT:
        return 5
    return 0


def theme_mentions(v1: str, v2: str) -> Counter:
    """Mentions per theme: V2ENHANCEDTHEMES lists every mention ('THEME,offset'); where it is empty, V1THEMES gives
    one mention per theme."""
    if v2:
        return Counter(tok.rsplit(",", 1)[0] for tok in v2.split(";") if tok)
    return Counter({t: 1 for t in v1.split(";") if t})


def classify(v1: str, v2: str, allnames: list[str], title: str | None) -> tuple[list[int], int, list[str], list[str]]:
    """(scores of classes 1-5, the class 1-6, sport names found (one per matching name entry), sport title words
    found). The highest score wins; a tie goes to the earlier class; all zero is class 6."""
    scores = [0, 0, 0, 0, 0]
    for th, n in theme_mentions(v1, v2).items():
        c = theme_class(th)
        if c:
            scores[c - 1] += n
    names = []
    for entry in allnames:
        m = SPORT_NAMES_RE.search(entry)
        if m:
            names.append(_CANON_N.get(re.sub(r"\s+", " ", m.group(0).lower()), m.group(0)))
    scores[4] += len(names)
    words = []
    if title:
        words = sorted({_CANON_W.get(re.sub(r"\s+", " ", w.lower()), w) for w in SPORT_WORDS_RE.findall(title)})
        if words:
            scores[4] += 1
    best = max(scores)
    return scores, (scores.index(best) + 1 if best > 0 else 6), names, words


def locations(field: str) -> list[tuple[str, str, str, str]]:
    """V1LOCATIONS: (type, full name, FIPS country, ADM1) per block."""
    out = []
    for blk in field.split(";"):
        if blk:
            p = blk.split("#")
            if len(p) >= 4:
                out.append((p[0], p[1], p[2], p[3]))
    return out


def finds_bali(locs) -> bool:
    """B-5: a location with country ID whose full name begins with the part 'Bali', or whose ADM1 code is Bali's."""
    return any(cc == rc.INDONESIA and (name.split(",", 1)[0].strip().lower() == "bali" or adm1 == BALI_ADM1)
               for _, name, cc, adm1 in locs)


def lang_of(trans: str) -> str:
    """'eng' for no translation information (the English feed), else srclc's code; 'und' if it has none."""
    if not trans:
        return "eng"
    m = SRCLC_RE.search(trans)
    return m.group(1).lower() if m else "und"


def url_hash(url: str) -> int:
    return int.from_bytes(hashlib.blake2b(url.encode("utf-8", "surrogatepass"), digest_size=8).digest(), "little",
                          signed=True)


# columns of a staging table: every WEB record, then the article fields of kept records (null otherwise)
ALL_COLS = ("rid_ts", "rid_t", "rid_n", "url_hash", "host", "lang", "tone", "wc", "r1", "r3", "kept")
KEPT_COLS = ("record_id", "url", "srclc_raw", "title", "authors", "tone_block", "bali", "s_dis", "s_cri", "s_pol",
             "s_eco", "s_tcs", "cls", "sport_names", "sport_words", "nickel", "brics", "brics_names", "capital",
             "capital_names", "v1themes", "v1locations")


def schema():
    import pyarrow as pa
    s = pa.list_(pa.string())
    return pa.schema([
        ("rid_ts", pa.int64()), ("rid_t", pa.bool_()), ("rid_n", pa.int32()), ("url_hash", pa.int64()),
        ("host", pa.string()), ("lang", pa.string()), ("tone", pa.float64()), ("wc", pa.int32()),
        ("r1", s), ("r3", s), ("kept", pa.bool_()),
        ("record_id", pa.string()), ("url", pa.string()), ("srclc_raw", pa.string()), ("title", pa.string()),
        ("authors", pa.string()), ("tone_block", pa.list_(pa.float64())), ("bali", pa.bool_()),
        ("s_dis", pa.int32()), ("s_cri", pa.int32()), ("s_pol", pa.int32()), ("s_eco", pa.int32()),
        ("s_tcs", pa.int32()), ("cls", pa.int8()), ("sport_names", s), ("sport_words", s), ("nickel", pa.bool_()),
        ("brics", pa.bool_()), ("brics_names", s), ("capital", pa.bool_()), ("capital_names", s),
        ("v1themes", pa.string()), ("v1locations", pa.string())])


def parse_record(f: list[str], resolver: "ro.Resolver") -> dict | None:
    """One WEB record of 27 fields: the totals' and country counts' fields, and the article fields if kept. None for
    a record the spec does not use (not WEB) or cannot read (bad record id)."""
    if f[C_COLL] != "1":                          # only 1 (WEB) is used
        return None
    m = RID_RE.match(f[C_RID])
    if not m:
        return None
    url = f[C_URL]
    host = ro.host_of(url)
    tone = wc = None
    tb = f[C_TONE].split(",")
    if len(tb) >= 7:
        try:
            tone, wc = float(tb[0]), int(float(tb[6]))
        except ValueError:
            tone = wc = None
    locs = locations(f[C_V1LOC])
    r1 = sorted({cc for t, _, cc, _ in locs if t == "1" and cc})
    r3 = sorted({cc for _, _, cc, _ in locs if cc})
    kept = bool(KEEP_COUNTRIES.intersection(r3)) or resolver.may_be_indonesian(host)
    rec = {"rid_ts": int(m.group(1)), "rid_t": m.group(2) == "T", "rid_n": int(m.group(3)), "url_hash": url_hash(url),
           "host": host, "lang": lang_of(f[C_TRANS]), "tone": tone, "wc": wc, "r1": r1, "r3": r3, "kept": kept}
    if not kept:
        return rec
    ex = f[C_EXTRAS]
    t = TITLE_RE.search(ex)
    a = AUTHORS_RE.search(ex)
    title = t.group(1) if t else None
    allnames = [tok.rsplit(",", 1)[0] for tok in f[C_ALLNAMES].split(";") if tok]
    orgs = [o for o in f[C_V1ORGS].split(";") if o]
    scores, cls, snames, swords = classify(f[C_V1THEMES], f[C_V2THEMES], allnames, title)
    v1set = {x for x in f[C_V1THEMES].split(";") if x}
    v2set = {tok.rsplit(",", 1)[0] for tok in f[C_V2THEMES].split(";") if tok}
    brics = sorted({x for x in allnames + orgs if BRICS_RE.search(x)})
    capital = sorted({x for x in allnames + orgs + [n for _, n, _, _ in locs] if CAPITAL_RE.search(x)})
    r3_id = rc.INDONESIA in r3
    rec.update({
        "record_id": f[C_RID], "url": url, "srclc_raw": f[C_TRANS] or None, "title": title,
        "authors": a.group(1) if a else None,
        "tone_block": [float(x) for x in tb[:7]] if tone is not None else None, "bali": finds_bali(locs),
        "s_dis": scores[0], "s_cri": scores[1], "s_pol": scores[2], "s_eco": scores[3], "s_tcs": scores[4],
        "cls": cls, "sport_names": snames, "sport_words": swords,
        "nickel": NICKEL in v1set or NICKEL in v2set, "brics": bool(brics), "brics_names": brics,
        "capital": bool(capital), "capital_names": capital,
        "v1themes": f[C_V1THEMES] if r3_id else None, "v1locations": f[C_V1LOC] if r3_id else None})
    return rec


def read_lines(content: bytes):
    """The text lines of a GKG zip held in memory."""
    with zipfile.ZipFile(io.BytesIO(content)) as z:
        names = z.namelist()
        if not names:
            raise zipfile.BadZipFile("empty archive")
        with z.open(names[0]) as fh:
            for raw in fh:
                line = raw.decode("utf-8", "replace").rstrip("\r\n")
                if line.strip():
                    yield line


# ── one 15-minute file (runs in a worker process) ───────────────────────────────────────────────────────────────
_W: dict = {}


def worker_init() -> None:
    import requests
    _W["s"] = requests.Session()
    _W["s"].headers.update({"User-Agent": rc.UA})
    _W["r"] = ro.starting_resolver()


def download(url: str, md5: str) -> tuple[bytes | None, str, int]:
    """(content, reason, attempts): three tries in all, with a pause between; a wrong MD5 is a failed try."""
    import requests
    reason = ""
    for attempt in range(MAX_TRIES):
        if attempt:
            time.sleep(PAUSES[attempt - 1])
        try:
            r = _W["s"].get(url, timeout=(30, 600))
        except requests.RequestException as e:
            reason = f"network: {type(e).__name__}"
            continue
        if r.status_code != 200:
            reason = f"http {r.status_code}"
            continue
        if hashlib.md5(r.content).hexdigest() != md5:
            reason = "md5 mismatch"
            continue
        return r.content, "", attempt + 1
    return None, reason, MAX_TRIES


def process(job: dict) -> dict:
    """Download, check, filter and stage one file; return its record. job: day, feed, ts, url, size, md5."""
    if "s" not in _W:
        worker_init()
    t0 = time.time()
    content, reason, attempts = download(job["url"], job["md5"])
    return stage(job, content, reason, attempts, t0)


def stage(job: dict, content: bytes | None, reason: str, attempts: int, t0: float) -> dict:
    """Filter a downloaded file into its staging table; return the file's record."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    if "r" not in _W:
        worker_init()
    rec = {k: job[k] for k in ("day", "feed", "ts", "url", "size", "md5")}
    rec.update(attempts=attempts, bytes=len(content) if content else 0)
    if content is None:
        rec.update(status="missing", reason=reason, seconds=round(time.time() - t0, 2))
        return rec
    cols = {c: [] for c in ALL_COLS + KEPT_COLS}
    n_lines = n_bad = n_nonweb = n_badrid = n_badtone = n_wc0 = n_feedmix = 0
    langs: Counter = Counter()
    try:
        for line in read_lines(content):
            n_lines += 1
            f = line.split("\t")
            if len(f) != N_COLS:
                n_bad += 1
                continue
            r = parse_record(f, _W["r"])
            if r is None:
                if f[C_COLL] != "1":
                    n_nonweb += 1
                else:
                    n_badrid += 1
                continue
            n_badtone += r["tone"] is None
            n_wc0 += r["wc"] == 0
            n_feedmix += r["rid_t"] != (job["feed"] == "tr")
            langs[r["lang"]] += 1
            for c in ALL_COLS:
                cols[c].append(r[c])
            for c in KEPT_COLS:
                cols[c].append(r.get(c))
    except (zipfile.BadZipFile, OSError, EOFError) as e:
        rec.update(status="missing", reason=f"unreadable zip: {type(e).__name__}", seconds=round(time.time() - t0, 2))
        return rec
    out = STAGE / job["day"] / f"{job['feed']}-{job['ts']}.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    pq.write_table(pa.Table.from_pydict(cols, schema=schema()), tmp, compression="zstd")
    tmp.replace(out)
    rec.update(status="ok", reason="", lines=n_lines, malformed=n_bad, non_web=n_nonweb, bad_record_id=n_badrid,
               web=len(cols["rid_ts"]), kept=int(sum(cols["kept"])), bad_tone=n_badtone, word_count_0=n_wc0,
               feed_mismatch=n_feedmix, langs=dict(langs), stage=str(out.relative_to(rc.OUT)),
               seconds=round(time.time() - t0, 2))
    return rec


# ── many files: at most four downloads at once, each file once ──────────────────────────────────────────────────
def records(day: str) -> dict[tuple[str, str], dict]:
    """The file record of a day so far, by (feed, ts); a file recorded 'ok' whose staging table is gone counts as
    written only if the day is already finished (its stage folder deleted after the day's tables were written)."""
    p = FILES / f"{day}.jsonl"
    out = {}
    if p.exists():
        import json
        for line in p.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                out[(r["feed"], r["ts"])] = r
    return out


def append_record(rec: dict) -> None:
    import json
    FILES.mkdir(parents=True, exist_ok=True)
    with open(FILES / f"{rec['day']}.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def pending(jobs: list[dict]) -> list[dict]:
    """The jobs not yet done: no record, or an 'ok' record whose staging table is missing while the day is not
    finished (a stop between writing the table and the record)."""
    by_day: dict[str, dict] = {}
    out = []
    for j in jobs:
        recs = by_day.setdefault(j["day"], records(j["day"]))
        r = recs.get((j["feed"], j["ts"]))
        if r is None:
            out.append(j)
        elif r["status"] == "ok" and not (rc.OUT / r["stage"]).exists() and not day_finished(j["day"]):
            out.append(j)
    return out


def day_finished(day: str) -> bool:
    return (GKG_DIR / "days" / f"{day}.json").exists()


def pull_files(jobs: list[dict], workers: int = 4, pause_below_gb: float = 3.0, deadline: float | None = None,
               log_every: int = 200) -> dict:
    """Download, check, filter and stage the jobs not yet done, with at most `workers` downloads at once. Free disk
    under `pause_below_gb` pauses new downloads until space returns; past `deadline` (epoch seconds) no new file
    starts. Returns {'done': n, 'bytes': b, 'seconds': s, 'stopped': bool}."""
    from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
    todo = pending(jobs)
    t0 = time.time()
    done = nbytes = 0
    stopped = False
    if not todo:
        return {"done": 0, "bytes": 0, "seconds": 0.0, "stopped": False}
    with ProcessPoolExecutor(max_workers=workers, initializer=worker_init) as ex:
        running = set()
        it = iter(todo)
        while True:
            while len(running) < workers and not stopped:
                if deadline is not None and time.time() > deadline:
                    stopped = True
                    break
                while rc.free_gb(rc.DATA) < pause_below_gb:
                    rc.log(f"  free disk {rc.free_gb(rc.DATA):.1f} GB is under {pause_below_gb} GB: pulling paused")
                    time.sleep(300)
                j = next(it, None)
                if j is None:
                    break
                running.add(ex.submit(process, j))
            if not running:
                break
            fin, running = wait(running, return_when=FIRST_COMPLETED)
            for fu in fin:
                rec = fu.result()
                append_record(rec)
                done += 1
                nbytes += rec.get("bytes", 0)
                if rec["status"] != "ok":
                    rc.log(f"  missing {rec['feed']} {rec['ts']}: {rec['reason']}")
                if done % log_every == 0:
                    el = time.time() - t0
                    rc.log(f"  {done:,}/{len(todo):,} files, {nbytes / 1e9:.2f} GB, "
                           f"{nbytes / max(el, 1e-9) / 1e6:.1f} MB/s")
    return {"done": done, "bytes": nbytes, "seconds": time.time() - t0, "stopped": stopped}


# ── title helpers (wire copy C5-3, the model's input) ───────────────────────────────────────────────────────────
TAIL_RE = re.compile(r"^(.*)(?: - | \| )(.{0,40})$", re.S)


def strip_tail(title: str) -> str:
    """The title without a last segment after ' - ' or ' | ' that has 40 characters or fewer."""
    m = TAIL_RE.match(title)
    return m.group(1) if m and len(m.group(2)) <= 40 else title


def normalise_title(title: str) -> str:
    """C5-3: NFKC, lower case, the short last segment stripped, every run of characters other than letters and
    digits made one space, trimmed."""
    import unicodedata
    t = strip_tail(unicodedata.normalize("NFKC", title).lower())
    return re.sub(r"[\W_]+", " ", t).strip()


WIRE_AGENCIES = ("Reuters", "AFP", "Agence France-Presse", "AP", "Associated Press", "Bloomberg", "Xinhua", "Kyodo",
                 "Yonhap", "dpa", "Bernama", "Antara", "EFE", "ANSA", "TASS", "RIA Novosti", "Anadolu", "PTI", "IANS",
                 "ANI", "Jiji")
WIRE_RE = _words(WIRE_AGENCIES)


def wire_byline(authors: str | None) -> bool:
    """C5-3's first rule: <PAGE_AUTHORS> names one of the agencies, as whole words in any case."""
    return bool(authors) and bool(WIRE_RE.search(authors))
