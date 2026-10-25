"""M-3 (middle class), M-7 (wealth), M-8 (firms): outside figures with their sources (measures, no pass mark).

Every figure meant for the page keeps its URL, a saved copy (data/revamp/raw/who/sources/), the copy's SHA-256 and an
exact verbatim quote found in that copy. A figure whose primary source could not be read is marked "unconfirmed",
with the republisher it came through; it is not for the page until matched (spec D-G10).

Private and advocacy reports are cited as theirs: UBS, Forbes, CELIOS, Oxfam/INFID, LPEM FEB UI. The ministry's
small-business shares carry "method not published".
"""

from __future__ import annotations

import hashlib
import html
import io
import json
import logging
import re
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import requests

import revamp_who_common as C

logging.disable(logging.CRITICAL)
warnings.filterwarnings("ignore")

SRC = C.RAW / "sources"
RESEARCH = Path("/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/"
                "scratchpad/gdp-research/distribution/docs")
CURL_UA = {"User-Agent": "curl/8.7.1", "Accept": "*/*"}
API_PR = "https://webapi.bps.go.id/v1/api/view/model/pressrelease/lang/ind/domain/0000/id/{id}/key/{{KEY}}/"


def fetch(sid: str, url: str, ext: str, ua=None, reuse: str | None = None) -> Path | None:
    """Saved copy of a source: fetched once; a research copy is reused only when it is the same URL's primary page."""
    dest = SRC / f"{sid}.{ext}"
    if dest.exists():
        return dest
    SRC.mkdir(parents=True, exist_ok=True)
    if reuse and (RESEARCH / reuse).exists():
        dest.write_bytes((RESEARCH / reuse).read_bytes())
        return dest
    for headers in ([ua] if ua else [CURL_UA, C.UA]):
        try:
            r = requests.get(url, headers=headers, timeout=180, allow_redirects=True)
            if r.status_code == 200 and len(r.content) > 500:
                dest.write_bytes(r.content)
                return dest
        except requests.RequestException:
            pass
    return None


def text_of(path: Path) -> str:
    b = path.read_bytes()
    if b[:4] == b"%PDF":
        import pypdf
        t = " ".join((p.extract_text() or "") for p in pypdf.PdfReader(io.BytesIO(b)).pages)
    else:
        t = b.decode("utf-8", "replace")
        t = re.sub(r"(?is)<(script|style).*?</\1>", " ", t)
        t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t)


def sentence(t: str, pattern: str) -> str | None:
    if pattern.startswith("="):                       # the match itself is the quote
        m = re.search(pattern[1:], t, re.I)
        return m.group(0).strip() if m else None
    m = re.search(pattern, t, re.I)
    if not m:
        return None
    a = max(t.rfind(". ", 0, m.start()), t.rfind("? ", 0, m.start()), t.rfind("! ", 0, m.start()))
    b = t.find(". ", m.end())
    return re.sub(r"^[\ue000-\uf8ff\s]+", "", t[a + 2 if a >= 0 else 0: (b + 1) if b >= 0 else len(t)]).strip()


def source(sid, url, ext, patterns, publisher, title, date, primary=True, ua=None, reuse=None, via=None, licence=None):
    p = fetch(sid, url, ext, ua=ua, reuse=reuse)
    rec = {"id": sid, "publisher": publisher, "title": title, "date": date, "url": url, "primary": primary,
           "licence": licence or "quoted with attribution; not republished"}
    if via:
        rec["via"] = via
    if p is None:
        rec.update({"status": "unconfirmed", "reason": "source not reachable", "quotes": []})
        return rec, ""
    t = text_of(p)
    quotes = [{"pattern": pat, "quote": sentence(t, pat)} for pat in patterns]
    rec.update({"saved": str(p.relative_to(C.CASE)), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                "quotes": quotes,
                "status": ("confirmed" if primary and all(q["quote"] for q in quotes) else
                           "republished" if not primary else "partly confirmed")})
    return rec, t


def bps_pr(brs: int, patterns: list[str]):
    d = (C.bps_view("pressrelease", brs) or {}).get("data") or {}
    ab = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", d.get("abstract") or "")))
    return {"id": f"bps_brs_{brs}", "publisher": "BPS", "title": d.get("title"), "date": d.get("rl_date"),
            "url": API_PR.format(id=brs), "primary": True, "licence": C.BPS_LICENCE,
            "quotes": [{"pattern": p, "quote": sentence(ab, p)} for p in patterns],
            "status": "confirmed" if all(sentence(ab, p) for p in patterns) else "partly confirmed"}, ab


LPS_CANDIDATES = [("https://lps.go.id/konten/unggahan/2026/09/Ringkasan-Eksekutif-Agustus-2026.pdf", "pdf")]
BPS_MIDDLE_CLASS: list[tuple[str, str]] = []        # (url, ext) of a BPS primary for the middle-class counts, if found


def first_reachable(sid, cands, patterns, publisher, title, date):
    for url, ext in cands:
        rec, t = source(sid, url, ext, patterns, publisher, title, date)
        if rec["status"] != "unconfirmed":
            return rec, t
    return None, ""


def main() -> None:
    out = {}
    # ---------------- M-3 middle class
    lpem, _ = source("lpem_ieo_2024q3", "https://lpem.org/wp-content/uploads/2024/08/IEO-Q3-2024-EN.pdf", "pdf",
                     [r"As of 2023, Indonesia.s middle class includes approximately 52 million",
                      r"Between 2014 and 2018, the middle class expanded by over 21 million",
                      r"the middle class has contracted by more than 8\.5 million",
                      r"The definition by the World Bank \(2019\) is based on economic vulnerability"],
                     "LPEM FEB UI", "Indonesia Economic Outlook Q3-2024 ('Squeezed in the Middle')", "2024-08",
                     reuse="lpem_ieo_q3_2024.pdf", licence="LPEM FEB UI copyright; quoted with attribution")
    bps_mc_pats = [r"jumlah kelas menengah di Indonesia mencapai 47,85 juta", r"turun sebesar 9,48 juta jiwa",
                   r"3,5-17 kali garis kemiskinan"]
    bps_mc, _ = first_reachable("bps_middle_class", BPS_MIDDLE_CLASS, bps_mc_pats, "BPS",
                                "Middle-class counts 2019 and 2024", "2024-08-30")
    if bps_mc is None:
        bps_mc, _ = source("bps_middle_class_via_detik",
                           "https://finance.detik.com/berita-ekonomi-bisnis/d-7517424/siapa-saja-kelas-menengah-di-indonesia-ini-datanya",
                           "html", bps_mc_pats, "BPS (as reported by detik.com)", "Siapa Saja Kelas Menengah di Indonesia? "
                           "Ini Datanya", "2024-08-30", primary=False, reuse="detik_kelasmenengah.html",
                           via="detik.com; no BPS primary document found")
    j622 = (C.bps_view("news", 622) or {}).get("data") or {}
    t622 = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", j622.get("news") or "")))
    pats622 = [r"pada tahun 2024 sebanyak 66,35 persen dari total penduduk", r"mencakup 81,49 persen dari total konsumsi"]
    bps622 = {"id": "bps_news_622", "publisher": "BPS", "title": j622.get("title"), "date": j622.get("rl_date"),
              "url": "https://webapi.bps.go.id/v1/api/view/model/news/lang/ind/domain/0000/id/622/key/{KEY}/",
              "primary": True, "licence": C.BPS_LICENCE,
              "quotes": [{"pattern": q, "quote": sentence(t622, q)} for q in pats622]}
    bps622["status"] = "confirmed" if all(q["quote"] for q in bps622["quotes"]) else "partly confirmed"
    bps622["note"] = ("BPS's own text gives the middle class and aspiring middle class together (66.35% of the population, "
                      "81.49% of consumption, 2024); it does not print the 47.85 million and 57.33 million counts.")
    out["M-3"] = [lpem, bps622, bps_mc]

    # ---------------- M-7 wealth
    lps, _ = first_reachable("lps_dsbu", LPS_CANDIDATES,
                             [r"tier simpanan N > Rp5 miliar yang mencakup 57,80%", r"N ≤ Rp100 juta yang mencakup 98, ?93%",
                              r"706,93 juta rekening"], "LPS (Lembaga Penjamin Simpanan)",
                             "Ringkasan Eksekutif Distribusi Simpanan Bank Umum, Agustus 2026", "2026-09-30")
    if lps is None:
        lps, _ = source("lps_dsbu_via_kontan",
                        "https://keuangan.kontan.co.id/news/deposito-paling-besar-simpanan-bank-umum-capai-rp-10368-triliun-per-agustus-2026",
                        "html", [r"Porsi simpanan pada tier tersebut mencapai 57,80%", r"Porsinya mencapai 98,93%"],
                        "LPS (as reported by Kontan)", "Deposito Paling Besar, Simpanan Bank Umum Capai Rp 10.368 Triliun "
                        "per Agustus 2026", "2026-10-03", primary=False, reuse="kontan_lps.html",
                        via="Kontan; LPS's own release not reachable")
    forbes_pr, _ = source("forbes_pr_2025", "https://www.forbes.com/sites/forbespr/2025/12/10/"
                          "wealth-of-indonesias-50-richest-on-forbes-list-rises-by-16-to-over-us300-billion/", "html",
                          [r"=In what was a volatile year, Indone\W{0,2}sia.s benchmark stock index shot up 17%[^.]*\."],
                          "Forbes (press release)", "Wealth Of Indonesia's 50 Richest On Forbes List "
                          "Rises By 16% To Over US$300 Billion", "2025-12-10")
    forbes_st, _ = source("forbes_story_2025", "https://www.forbes.com/sites/janeho/2025/12/10/indonesias-50-richest-"
                          "2025-wealth-crosses-300-billion-amid-stock-market-frenzy-data-center-billionaires-climb-into-the-"
                          "top-10/", "html", [r"collective wealth to a record \$306 billion"], "Forbes Asia",
                          "Indonesia's 50 Richest 2025", "2025-12-10")
    if forbes_pr["status"] == "unconfirmed" and forbes_st["status"] == "unconfirmed":
        forbes_es, _ = source("forbes_via_forbes_es", "https://forbes.es/forbes-ricos/844095/indonesia-2025-la-riqueza-de-"
                              "sus-50-mayores-fortunas-rebasa-los-300-000-millones-y-los-magnates-de-centros-de-datos-"
                              "irrumpen-en-el-top-10/", "html", [r"306\.000 millones de d.lares"], "Forbes (via Forbes España)",
                              "Indonesia 2025", "2025-12", primary=False, reuse="forbes_es.html", via="Forbes España")
    else:
        forbes_es = None
    ubs, ubs_text = source("ubs_gwr_2026", "https://www.ubs.com/content/dam/assets/wm/static/gwr/global-wealth-report-en-"
                           "2026.pdf", "pdf", [r"Hungary – India – Indonesia – Mexico"], "UBS", "Global Wealth Report 2026",
                           "2026-06-30", licence="UBS copyright; figures quoted with attribution")
    ubs["status"] = "unconfirmed" if ubs["status"] != "unconfirmed" else ubs["status"]
    ubs["note"] = ("Reached (46 pages). Indonesia is in the report's sample of 56 markets, but the text prints no "
                   "Indonesia-specific wealth figure, so UBS's numbers for Indonesia stay unconfirmed. The end-2022 figures "
                   "the research read via Wikipedia (median USD 4,819 per adult, wealth Gini 78.0) are not on the page: "
                   "UBS's own 2023 report (Credit Suisse imprint, advisors.ubs.com copy) prints a 2022 median of 5,377 for "
                   "Indonesia in its Table 2 on a basis its text layer does not state, which does not match.")
    celios26, _ = source("celios_2026_id", "https://celios.co.id/wp-content/uploads/2026/04/Ketimpangan-Ekonomi-Indonesia-"
                         "2026-Republik-Oligarki_CELIOS._V2cdr-1_compressed-1.pdf", "pdf",
                         [r"setara dengan kekayaan 55 juta", r"2\.508", r"4\.651"], "CELIOS",
                         "Ketimpangan Ekonomi Indonesia 2026: Republik Oligarki", "2026-04")
    celios24, _ = source("celios_2024", "https://celios.co.id/indonesia-inequality-report-2024-private-jets-for-the-rich-"
                         "bicycles-for-the-poor/", "html", [r"setara dengan kekayaan 50 juta"], "CELIOS",
                         "Laporan Ketimpangan Ekonomi Indonesia 2024: Pesawat Jet untuk si Kaya, Sepeda untuk si Miskin",
                         "2024-10")
    celios_via = []
    if celios26["status"] == "unconfirmed":
        celios26["note"] = "celios.co.id returned HTTP 404 to automated requests on 2026-10-26 (every URL tried)."
        r26, _ = source("celios_2026_via_nu", "https://nu.or.id/nasional/celios-50-orang-terkaya-kuasai-kekayaan-setara-55-"
                        "juta-rakyat-indonesia-menuju-republik-oligarki-a6tOG", "html",
                        [r"setara dengan kekayaan 55 juta masyarakat", r"dari sekitar Rp2\.508 triliun menjadi Rp4\.651 triliun"],
                        "CELIOS (as reported by NU Online)", "Ketimpangan Ekonomi Indonesia 2026: Republik Oligarki", "2026-04",
                        primary=False, reuse="nu_celios2026.html", via="NU Online")
        celios_via.append(r26)
    if celios24["status"] == "unconfirmed":
        celios24["note"] = "celios.co.id returned HTTP 404 to automated requests on 2026-10-26."
        r24, _ = source("celios_2024_via_kompas", "https://lestari.kompas.com/read/2024/10/04/130000786/studi-ketimpangan-"
                        "celios--harta-50-orang-terkaya-ri-setara-50-juta-penduduk", "html",
                        [r"setara dengan kekayaan 50 juta masyarakat Indonesia"], "CELIOS (as reported by Kompas.com)",
                        "Laporan Ketimpangan Ekonomi Indonesia 2024", "2024-10-04", primary=False,
                        reuse="kompas_celios2024.html", via="Kompas.com")
        celios_via.append(r24)
    oxfam, _ = source("oxfam_infid_2017", "https://www.oxfam.org/en/research/towards-more-equal-indonesia", "html",
                      [r"four richest men in Indonesia now have more wealth than the poorest 100 million people"],
                      "Oxfam and INFID", "Towards a More Equal Indonesia", "2017-02-23", reuse="oxfam.html")
    gdp_pr, gdp_ab = bps_pr(169697, [r"PDB per kapita mencapai Rp83,7 juta atau USD 5\.083,4",
                                     r"Ekonomi Indonesia tahun 2025 tumbuh sebesar 5,11 persen"])
    rows65, _ = C.bps_table(65, (2025, 2025))
    gdp_cur = [r["value"] for r in rows65 if "PRODUK DOMESTIK BRUTO" in str(r["item_label"]).upper()
               and r["cat_label"] == "Harga Berlaku" and r["period_label"] == "Tahunan"][0]
    rp_per_usd = 83.7e6 / 5083.4
    ratio = 306e9 * rp_per_usd / (gdp_cur * 1e9)
    out["M-7"] = [x for x in (lps, forbes_pr, forbes_st, forbes_es, ubs, celios26, celios24, *celios_via, oxfam, gdp_pr) if x]

    # ---------------- M-8 firms
    se, _ = bps_pr(30744, [r"26,71 ?juta ?usaha", r"98,33 persen"])
    ek1, _ = source("ekon_2969", "https://ekon.go.id/publikasi/detail/2969/umkm-menjadi-pilar-penting-%20dalam-"
                    "perekonomian-indonesia", "html", [r"jumlah UMKM saat ini mencapai 64,2 juta",
                                                        r"menyerap 97% dari total tenaga kerja"],
                    "Kementerian Koordinator Bidang Perekonomian", "UMKM Menjadi Pilar Penting dalam Perekonomian Indonesia",
                    None, reuse="ekon_2969.html")
    ek2, _ = source("ekon_4136", "https://www.ekon.go.id/publikasi/detail/4136/pengembangan-umkm-menjadi-necessary-"
                    "condition-untuk-mendorong-pertumbuhan-ekonomi", "html",
                    [r"Kontribusi UMKM tercatat mencapai kisaran 61 persen"], "Kementerian Koordinator Bidang Perekonomian",
                    "Pengembangan UMKM Menjadi Necessary Condition untuk Mendorong Pertumbuhan Ekonomi", None,
                    reuse="ekon_4136.html")
    out["M-8"] = [se, ek1, ek2]

    def status(srcs):
        st = [s["status"] for s in srcs]
        return "pass" if all(x == "confirmed" for x in st) else "inconclusive"

    common = {"value": None, "ci": None, "pass_mark": "none (measure)", "outcome": "measured"}
    C.write_result("measures", "M-3", {"id": "M-3", **common, "status": status(out["M-3"]), "sources": out["M-3"],
        "notes": ["Two definitions, both 3.5-17 times the poverty line (World Bank 2019): BPS used one national line, "
                  "LPEM city/regency lines; they differ in years (2019-2024 against 2018-2023) and level.",
                  "BPS's counts (47.85 million in 2024, 57.33 million in 2019) were presented at a press conference on 30 "
                  "August 2024 and are read here through detik.com; BPS's own news item from that conference (id 622) "
                  "confirms the middle and aspiring middle class together, not the counts, so the counts stay unconfirmed."
                  if not bps_mc["primary"] else ""]})
    C.write_result("measures", "M-7", {"id": "M-7", **common, "status": status([lps, forbes_pr, ubs, celios26, celios24,
                                                                              oxfam]),
        "forbes_top50_to_gdp": {"value_pct": round(ratio * 100, 1), "forbes_usd_bn": 306,
                                "gdp_2025_current_rp_bn": gdp_cur, "rp_per_usd": round(rp_per_usd, 1),
                                "how": "Forbes top-50 wealth (US$306 bn, Dec 2025) x BPS's own 2025 rupiah-dollar "
                                       "conversion (GDP per person Rp83.7 m = US$5,083.4, BRS 169697) / BPS 2025 GDP at "
                                       "current prices (var 65). A stock against a yearly flow: a scale comparison only."},
        "sources": out["M-7"],
        "notes": ["LPS counts accounts, not people; the above-Rp5bn tier includes companies and state entities.",
                  "UBS models wealth for countries without household balance-sheet surveys, Indonesia included, and "
                  "imputes the top from rich lists: wide error margins.",
                  "Forbes values listed holdings at market prices; low free float can lift them.",
                  "CELIOS (advocacy research) and Oxfam/INFID are cited as theirs; their 'equal to N million people' "
                  "comparisons depend on their own estimates of ordinary households' wealth."]})
    C.write_result("measures", "M-8", {"id": "M-8", **common, "status": status(out["M-8"]), "sources": out["M-8"],
        "notes": ["The ministry's MSME counts and shares: method not published. They come from the cooperatives and SME "
                  "ministry via the economic coordinating ministry; no document sets out how value added is split by firm "
                  "size to reach the GDP share.",
                  "BPS's 2016 Economic Census counted non-farm businesses only; the ministry's 64 million is not a census "
                  "count."]})
    for k, v in out.items():
        print(k, [(s["id"], s["status"]) for s in v])
    print("Forbes/GDP %.1f%%" % (ratio * 100))


if __name__ == "__main__":
    main()
