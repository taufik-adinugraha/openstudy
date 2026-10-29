"""Synthetic-data tests for the revamp's code: the draws, the pull's filter, the class rule, the Kitagawa split, the
loud-day rule, the day's de-duplication and tables, the outlet rule and the coders' batch format. No real data is read
(the codebook and prompts come from the frozen spec, which is text, not data).

    python3 -I pipeline/revamp_tests.py            (needs pandas, pyarrow, numpy, requests)
"""
from __future__ import annotations

import hashlib
import json
import random
import shutil
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402
import revamp_gkg as g  # noqa: E402
import revamp_outlets as ro  # noqa: E402
import revamp_stats as rs  # noqa: E402

PSL_TEXT = "com\nnet\norg\nid\nco.id\ngo.id\nuk\nco.uk\nmy\ncom.my\nau\ncom.au\nco\ncc\n*.ck\n!www.ck\n"


def resolver() -> ro.Resolver:
    sites = {"kompas.com": "ID", "bbc.com": "UK", "dw.com": "GM", "ucanews.com": ro.LOOKUP_FROM}
    hosts = {"en.tempo.co": "ID", "voaindonesia.com": "US"}
    prefixes = {("bbc.com", "/indonesia"): "UK", ("dw.com", "/id"): "GM"}
    lookup = {"foo.com": "ID", "bar.co.uk": "UK", "ucanews.com": "ID", "news.zed.com": "MY", "zed.com": "TH"}
    tld = {"id": "ID", "uk": "UK", "my": "MY", "au": "AS", "co": "CO", "cc": "CK", "fr": "FR"}
    return ro.Resolver(sites, hosts, prefixes, lookup, tld, ro.PSL(PSL_TEXT))


def line(rid="20200101000000-1", coll="1", url="https://www.example.com/a", v1="", v2="", locs="", orgs="",
         tone="-2.5,1.0,3.5,4.5,20.0,1.0,200", names="", trans="", extras="") -> list[str]:
    f = [""] * 27
    f[0], f[1], f[2], f[3], f[4] = rid, "20200101000000", coll, "example.com", url
    f[7], f[8], f[9], f[13], f[15], f[23], f[25], f[26] = v1, v2, locs, orgs, tone, names, trans, extras
    return f


LOC_ID = "1#Indonesia#ID#ID#-5#120#ID"
LOC_JKT = "4#Jakarta, Jakarta Raya, Indonesia#ID#ID04#-6.2#106.8#-2679652"
LOC_BR = "1#Brazil#BR#BR#-10#-55#BR"
LOC_FR = "1#France#FR#FR#46#2#FR"


class Draws(unittest.TestCase):
    def test_key_is_the_spec_digest(self):
        self.assertEqual(rc.key("gkg-day", "2017-01-01"),
                         hashlib.sha256(b"20261029|gkg-day|2017-01-01").hexdigest())

    def test_smaller_draw_is_start_of_larger(self):
        items = [f"https://example.org/{i}" for i in range(500)]
        random.Random(1).shuffle(items)
        for n in (1, 5, 50, 499):
            self.assertEqual(rc.first("q3a-foreign", items, n), rc.first("q3a-foreign", items, 500)[:n])
        self.assertEqual(rc.ordered("x", items), sorted(items, key=lambda it: rc.key("x", it)))
        self.assertNotEqual(rc.ordered("x", items), rc.ordered("y", items))

    def test_month_order_and_baselines(self):
        o = g.month_order(2017, 1)
        self.assertEqual(sorted(o), [d.isoformat() for d in rc.month_days(2017, 1)])
        self.assertEqual(o, rc.ordered("gkg-day", [d.isoformat() for d in rc.month_days(2017, 1)]))
        b = rc.baseline_days("N5", date(2020, 1, 1))
        self.assertEqual(len(b), 7)
        self.assertTrue(all("2019-11-27" <= d <= "2019-12-24" for d in b))
        days = rc.milestone_pull_days()
        self.assertEqual(sum(len(v) for v in days.values()), 51)

    def test_non_ascii_items(self):
        k1 = rc.key("w8-2020", "https://例え.jp/ニュース")
        self.assertEqual(k1, rc.key("w8-2020", "https://例え.jp/ニュース"))
        self.assertTrue(rc.ascii_item("https://例え.jp/a b").isascii())

    def test_streaming_top_n(self):
        import revamp_samples as smp
        items = [f"u{i}" for i in range(1000)]
        top = smp.first_by_key([(it, {}) for it in items], "w7", 37)
        self.assertEqual([t[1] for t in top], rc.first("w7", items, 37))


class Filter(unittest.TestCase):
    def setUp(self):
        self.r = resolver()

    def test_countries_and_keep(self):
        rec = g.parse_record(line(locs=";".join([LOC_ID, LOC_JKT, LOC_FR])), self.r)
        self.assertEqual(rec["r1"], ["FR", "ID"])
        self.assertEqual(rec["r3"], ["FR", "ID"])
        self.assertTrue(rec["kept"])
        rec = g.parse_record(line(locs=LOC_JKT), self.r)
        self.assertEqual((rec["r1"], rec["r3"], rec["kept"]), ([], ["ID"], True))
        self.assertTrue(g.parse_record(line(locs=LOC_BR), self.r)["kept"])           # a panel country
        self.assertFalse(g.parse_record(line(locs=LOC_FR), self.r)["kept"])          # neither
        self.assertIsNone(g.parse_record(line(locs=LOC_FR), self.r).get("record_id"))

    def test_hosts_that_may_be_indonesian(self):
        for url, kept in (("https://nasional.kompas.com/x", True), ("https://berita.abc.id/x", True),
                          ("https://foo.com/x", True), ("https://www.bbc.com/indonesia/x", False),
                          ("https://en.tempo.co/read/1", True), ("https://example.org/x", False)):
            self.assertEqual(g.parse_record(line(url=url), self.r)["kept"], kept, url)

    def test_unused_records(self):
        self.assertIsNone(g.parse_record(line(coll="2"), self.r))
        self.assertIsNone(g.parse_record(line(rid="2020-1"), self.r))

    def test_language_tone_and_ids(self):
        rec = g.parse_record(line(rid="20200101000000-T7", trans="srclc:ind;eng:GT-IND 1.0"), self.r)
        self.assertEqual((rec["lang"], rec["rid_t"], rec["rid_n"]), ("ind", True, 7))
        self.assertEqual(g.parse_record(line(trans="srclc:may; eng:x"), self.r)["lang"], "may")
        self.assertEqual(g.parse_record(line(), self.r)["lang"], "eng")
        rec = g.parse_record(line(tone="x,y"), self.r)
        self.assertIsNone(rec["tone"])
        rec = g.parse_record(line(tone="-2.5,1,3.5,4.5,20,1,0"), self.r)
        self.assertEqual((rec["tone"], rec["wc"]), (-2.5, 0))
        self.assertEqual(rec["host"], "example.com")

    def test_bali(self):
        ok = ("5#Bali, Indonesia#ID#ID02#-8.3#115#ID02", "4#Kuta, Bali, Indonesia#ID#ID02#-8.7#115.1#-1",
              "4#Bali, Nusa Tenggara Timur, Indonesia#ID#ID18#-8#122#-9")
        no = ("4#Bali, Cameroon#CM#CM07#6#10#-3", "4#Bali District, Taiwan#TW#TW03#25#121#-4",
              "4#Balikpapan, Kalimantan Timur, Indonesia#ID#ID14#-1#116#-5")
        for loc in ok:
            self.assertTrue(g.parse_record(line(locs=loc), self.r)["bali"], loc)
        for loc in no:
            rec = g.parse_record(line(locs=loc + ";" + LOC_BR), self.r)
            self.assertFalse(rec["bali"], loc)

    def test_title_authors_topics(self):
        ex = ("<PAGE_LINKS>x</PAGE_LINKS><PAGE_AUTHORS>Jane Doe, Reuters</PAGE_AUTHORS>"
              "<PAGE_TITLE>Nickel - Site</PAGE_TITLE>")
        rec = g.parse_record(line(locs=LOC_ID, v2="WB_2935_NICKEL,10", names="BRICS Summit,4;BRICSX,9",
                                  orgs="new capital authority", extras=ex), self.r)
        self.assertEqual(rec["title"], "Nickel - Site")
        self.assertEqual(rec["authors"], "Jane Doe, Reuters")
        self.assertTrue(rec["nickel"])
        self.assertEqual(rec["brics_names"], ["BRICS Summit"])
        self.assertFalse(rec["capital"])
        self.assertIsNotNone(rec["v1locations"])
        rec = g.parse_record(line(locs=LOC_ID + ";4#Nusantara, Kalimantan Timur, Indonesia#ID#ID14#0#117#-6",
                                  names="Nusantaraku,1;Otorita IKN,5", orgs="brics"), self.r)
        self.assertEqual(rec["capital_names"], ["Nusantara, Kalimantan Timur, Indonesia", "Otorita IKN"])
        self.assertTrue(rec["brics"])
        rec = g.parse_record(line(locs=LOC_BR, v1="WB_2935_NICKEL"), self.r)
        self.assertTrue(rec["nickel"])
        self.assertIsNone(rec["v1themes"])                                            # no place in Indonesia

    def test_titles_and_wire(self):
        self.assertEqual(g.strip_tail("Quake hits Java - The Example Times"), "Quake hits Java")
        self.assertEqual(g.strip_tail("A | " + "x" * 41), "A | " + "x" * 41)
        self.assertEqual(g.normalise_title("Ｑuake HITS Java! | Example"), "quake hits java")
        self.assertTrue(g.wire_byline("By AP staff"))
        self.assertFalse(g.wire_byline("Apsari Wulan"))
        self.assertTrue(g.QUAKE_RE.search("M5.2 earthquake strikes"))
        self.assertFalse(g.QUAKE_RE.search("Magnificent views"))


class ClassRule(unittest.TestCase):
    def test_theme_classes(self):
        cases = {"NATURAL_DISASTER": 1, "NATURAL_DISASTER_FLOODS": 1, "NATURAL_DISASTER_ICE": 0,
                 "NATURAL_DISASTER_ICE_STORM": 1, "NATURAL_DISASTER_LOCUSTS": 0, "MANMADE_DISASTER": 1,
                 "MANMADE_DISASTER_IMPLIED": 0, "MANMADE_DISASTER_POWER_OUTAGE": 0, "MANMADE_DISASTER_FIRE": 1,
                 "AVIATION_INCIDENT": 1, "MARITIME_INCIDENT_SINKING": 1, "SOC_TRAFFICACCIDENT": 1,
                 "TERROR": 2, "CRIME_ILLEGAL_DRUGS": 2, "ECON_MONEYLAUNDERING": 2, "TAX_FNCACT_THIEVES": 2,
                 "TAX_TERROR_GROUP_ISIS": 2, "MARITIME_PIRACY": 2, "PROTEST": 3, "UNREST_CLOSINGBORDER": 3,
                 "GOV_REFORM": 3, "TAX_FNCACT_AMBASSADOR": 3, "TAX_POLITICAL_PARTY_GOLKAR": 3,
                 "ECON_STOCKMARKET": 4, "ECON_DEVELOPMENTORGS_WORLD_BANK": 0, "ECON_WORLDCURRENCIES_RUPIAH": 0,
                 "EPU_POLICY": 0, "EPU_POLICY_TAX": 4, "EPU_POLICY_GOVERNMENT": 0, "EPU_CATS_TAXES": 4,
                 "EPU_CATS_HEALTHCARE": 0, "EPU_CATS_MIGRATION_FEAR_MIGRATION": 0, "WB_2935_NICKEL": 4,
                 "TAX_ECON_PRICE": 4, "TAX_ECON_FREETRADEAGREEMENTS_ASEAN": 4, "ENV_COAL": 4, "TOURISM": 5,
                 "TAX_FNCACT_ATHLETE": 5, "TAX_FNCACT_STRIKER": 0, "TAX_FNCACT_COACH": 0, "GEN_HOLIDAY": 0,
                 "MED_MEDICALTOURISM": 0, "KILL": 0, "CRISISLEX_T03_DEAD": 0, "LEADER": 0, "TRIAL": 0,
                 "MILITARY": 0, "TAX_DISEASE_COVID-19": 0}
        for t, c in cases.items():
            self.assertEqual(g.theme_class(t), c, t)

    def test_mentions_and_ties(self):
        s, c, _, _ = g.classify("", "NATURAL_DISASTER_FLOODS,10;NATURAL_DISASTER_FLOODS,50;PROTEST,70", [], None)
        self.assertEqual((s[0], s[2], c), (2, 1, 1))
        s, c, _, _ = g.classify("PROTEST;ELECTION;TERROR", "", [], None)                # V1 when V2 is empty
        self.assertEqual((s[1], s[2], c), (1, 2, 3))
        _, c, _, _ = g.classify("PROTEST", "TERROR,1;PROTEST,2", [], None)               # V2 decides when present
        self.assertEqual(c, 2)                                                            # tie: the earlier class
        _, c, _, _ = g.classify("", "KILL,1;LEADER,5", [], None)
        self.assertEqual(c, 6)

    def test_sport(self):
        s, c, names, words = g.classify("", "PROTEST,1", ["Asian Games", "Joko Widodo", "Premier League Club"],
                                        "Badminton star wins; badminton again")
        self.assertEqual((s[4], c, names, words), (3, 5, ["Asian Games", "Premier League"], ["badminton"]))
        s, _, names, _ = g.classify("", "", ["Formula 1 team", "F1 car", "Serie Abc"], None)
        self.assertEqual((s[4], names), (1, ["Formula 1"]))
        s, _, _, words = g.classify("", "", [], "Piala   Dunia dimulai")
        self.assertEqual((s[4], words), (1, ["Piala Dunia"]))


class Kitagawa(unittest.TestCase):
    def cells(self, rng, langs, classes):
        return {(L, k): (rng.randint(5, 400), rng.uniform(-900, 300)) for L in langs for k in classes
                if rng.random() > 0.1}

    def test_adds_up(self):
        rng = random.Random(7)
        for _ in range(200):
            a = self.cells(rng, ["eng", "ind", "oth"], range(1, 7))
            b = self.cells(rng, ["eng", "ind", "oth"], range(1, 7))
            r = rs.kitagawa(a, b)
            self.assertLess(abs(r["residual"]), 1e-9)
            self.assertAlmostEqual(r["gap"], r["language"] + r["topic"] + r["wording"], places=9)

    def test_one_language(self):
        rng = random.Random(3)
        r = rs.kitagawa(self.cells(rng, ["eng"], range(1, 7)), self.cells(rng, ["eng"], range(1, 7)))
        self.assertAlmostEqual(r["language"], 0.0, places=12)
        self.assertLess(abs(r["residual"]), 1e-9)

    def test_cells_on_one_side(self):
        a = {("eng", 1): (100, -300.0), ("eng", 2): (50, 25.0), ("zho", 1): (40, -20.0)}
        b = {("eng", 1): (80, -100.0)}
        r = rs.kitagawa(a, b)
        self.assertLess(abs(r["residual"]), 1e-12)
        self.assertEqual(r["by_language"]["zho"]["topic"], 0.0)
        self.assertIn(("zho", None), r["cells_filled_from_the_other_side"])

    def test_bootstrap_runs(self):
        rng = random.Random(5)
        blocks_a = [self.cells(rng, ["eng"], range(1, 4)) for _ in range(30)]
        blocks_b = [self.cells(rng, ["eng"], range(1, 4)) for _ in range(30)]
        out = rs.block_bootstrap(blocks_a, blocks_b, lambda a, b: rs.kitagawa(a, b)["wording"], n=200)
        self.assertLessEqual(out["interval"][0], out["interval"][1])


class LoudDays(unittest.TestCase):
    def test_rule(self):
        import revamp_archive as ra
        fev = {}
        d0 = date(2017, 1, 1)
        for i in range(730):
            d = d0 + timedelta(i)
            fev[d] = 2.0 if d.weekday() == 6 else 1.0                 # Sundays run higher
        fev[date(2017, 3, 10)] = 5.0                                    # L 5
        fev[date(2017, 3, 12)] = 2.0 * 4.0                              # a Sunday, L 4, within 3 days: no episode
        fev[date(2017, 6, 4)] = 2.0 * 3.0                               # a Sunday at 6.0: L 3
        fev[date(2017, 6, 5)] = 3.5                                     # a Monday: L 3.5, within 3 days of 4 June
        fev[date(2018, 2, 1)] = 3.0                                     # L 3, ties with 2018-05-01
        fev[date(2018, 5, 1)] = 3.0
        out_day = date(2017, 8, 1)
        fev[out_day] = 50.0                                             # an outage day: never ranked
        peaks = ra.loud_days(fev, {out_day}, n=4, gap=3)
        self.assertEqual([p["day"] for p in peaks],
                         [date(2017, 3, 10), date(2017, 6, 5), date(2018, 2, 1), date(2018, 5, 1)])
        self.assertAlmostEqual(peaks[0]["L"], 5.0)

    def test_outages(self):
        import revamp_archive as ra
        tot = {d: {"total": 1000, "has_totals": True} for d in rc.WINDOW_DAYS}
        tot[date(2018, 3, 3)]["total"] = 499
        tot[date(2018, 3, 4)]["has_totals"] = False
        tot[date(2018, 3, 4)]["total"] = 0
        out = ra.outages(tot)
        self.assertTrue(out[date(2018, 3, 3)])
        self.assertFalse(out[date(2018, 3, 4)])
        self.assertFalse(out[date(2018, 3, 5)])
        self.assertFalse(out[rc.WINDOW_START])


class DayTables(unittest.TestCase):
    def setUp(self):
        import revamp_pull as rp
        self.tmp = Path(tempfile.mkdtemp())
        self.saved = (g.STAGE, g.GKG_DIR, rp.DAYS, rp.URLS)
        g.GKG_DIR = self.tmp / "gkg"
        g.STAGE = g.GKG_DIR / "stage"
        rp.DAYS, rp.URLS = g.GKG_DIR / "days", g.GKG_DIR / "urls"
        rp.DAYS.mkdir(parents=True)
        rp.URLS.mkdir(parents=True)
        self.rp = rp

    def tearDown(self):
        g.STAGE, g.GKG_DIR, self.rp.DAYS, self.rp.URLS = self.saved
        shutil.rmtree(self.tmp)

    def stage(self, day: str, feed: str, ts: str, lines: list[list[str]]):
        import pyarrow as pa
        import pyarrow.parquet as pq
        cols = {c: [] for c in g.ALL_COLS + g.KEPT_COLS}
        for f in lines:
            r = g.parse_record(f, resolver())
            for c in g.ALL_COLS:
                cols[c].append(r[c])
            for c in g.KEPT_COLS:
                cols[c].append(r.get(c))
        p = g.STAGE / day / f"{feed}-{ts}.parquet"
        p.parent.mkdir(parents=True, exist_ok=True)
        pq.write_table(pa.Table.from_pydict(cols, schema=g.schema()), p)

    def test_dedup_and_tables(self):
        import pandas as pd
        d1, d2 = "2020-01-01", "2020-01-05"
        self.stage(d1, "en", "20200101000000", [
            line(rid="20200101000000-2", url="https://a.com/1", locs=LOC_ID),
            line(rid="20200101000000-1", url="https://a.com/1", locs=LOC_BR, tone="1,1,0,1,1,1,100"),
            line(rid="20200101000000-3", url="https://b.com/2", locs=LOC_FR, tone="2,1,0,1,1,1,0")])
        self.stage(d1, "tr", "20200101001500", [
            line(rid="20200101001500-T1", url="https://c.id/3", trans="srclc:ind;eng:x", locs=LOC_JKT)])
        self.stage(d2, "en", "20200105000000", [
            line(rid="20200105000000-1", url="https://a.com/1", locs=LOC_ID),
            line(rid="20200105000000-2", url="https://d.com/4", locs=LOC_ID + ";" + LOC_FR)])
        seen: list = []
        self.rp.write_day(d1, ["regular rank 1"], seen, {"complete": True})
        self.rp.write_day(d2, ["peak"], seen, {"complete": True})
        r1 = json.loads((self.rp.DAYS / f"{d1}.json").read_text())
        r2 = json.loads((self.rp.DAYS / f"{d2}.json").read_text())
        self.assertEqual((r1["records_staged"], r1["within_day_duplicates"], r1["articles"]), (4, 1, 3))
        self.assertEqual((r2["earlier_day_duplicates"], r2["articles"]), (1, 1))
        art1 = pd.read_parquet(g.GKG_DIR / "articles" / f"{d1}.parquet")
        a1 = art1[art1["url"] == "https://a.com/1"].iloc[0]
        self.assertEqual(list(a1["r3"]), ["BR"])                        # the first record by record id counts
        self.assertEqual(set(art1["url"]), {"https://a.com/1", "https://c.id/3"})   # b.com is not kept
        tot = pd.read_parquet(g.GKG_DIR / "totals" / f"{d1}.parquet")
        self.assertEqual(int(tot["articles"].sum()), 3)
        b = tot[tot["host"] == "b.com"].iloc[0]
        self.assertEqual((int(b["n_tone"]), float(b["tone_sum"])), (0, 0.0))     # word count 0: no tone
        cnt = pd.read_parquet(g.GKG_DIR / "counts" / f"{d1}.parquet")
        c = cnt.set_index(["host", "country"])
        self.assertEqual(int(c.loc[("c.id", "ID"), "r3_articles"]), 1)
        self.assertEqual(int(c.loc[("c.id", "ID"), "r1_articles"]), 0)
        self.assertFalse((g.STAGE / d1).exists())
        self.rp.close_month("2020-01")
        import numpy as np
        self.assertEqual(len(np.load(self.rp.URLS / "month_2020-01.npy")), 4)


class PullLoop(unittest.TestCase):
    """revamp_pull.main() on two synthetic months, k = 2, with an outage day, a day with too few files listed and a
    day whose files fail, then the 40-hour stop. No network: the master list and the zips are made here."""

    def setUp(self):
        import io
        import zipfile
        import pandas as pd
        import revamp_pull as rp
        self.rp, self.tmp = rp, Path(tempfile.mkdtemp())
        self.saved = {"OUT": rc.OUT, "MONTHS": rc.MONTHS, "HEAVY_LOCK": rc.HEAVY_LOCK, "VM_LOGS": rc.VM_LOGS,
                      "nb": rc.not_before_run_start, "ci": ro.check_inputs, "ml": g.master_lists,
                      "pf": g.pull_files, "dirs": (g.GKG_DIR, g.STAGE, g.FILES, rp.STATE, rp.DAYS, rp.URLS),
                      "max": rp.MAX_HOURS}
        rc.OUT = self.tmp
        rc.MONTHS = [(2017, 1), (2017, 2)]
        rc.HEAVY_LOCK, rc.VM_LOGS = self.tmp / "heavy.lock", self.tmp / "logs"
        rc.not_before_run_start = lambda: True
        ro.check_inputs = lambda: None
        g.GKG_DIR = self.tmp / "gkg"
        g.STAGE, g.FILES = g.GKG_DIR / "stage", g.GKG_DIR / "files"
        rp.STATE, rp.DAYS, rp.URLS = g.GKG_DIR / "pull_state.json", g.GKG_DIR / "days", g.GKG_DIR / "urls"
        g._W["r"] = resolver()
        jan = g.month_order(2017, 1)
        self.jan = jan
        self.outage_day, self.short_day, self.failing_day = jan[0], jan[1], jan[2]
        rows = []
        for d in [x.isoformat() for x in rc.days(date(2017, 1, 1), date(2017, 2, 28))]:
            for feed in ("en", "tr"):
                for st in g.STAMPS:
                    if d == self.short_day and feed == "tr" and st >= "223000":
                        continue                                       # 90 listed: too few
                    ts = d.replace("-", "") + st
                    rows.append((feed, "gkg", ts, d, 10, "x", f"https://example.test/{feed}/{ts}.zip"))
        ml = pd.DataFrame(rows, columns=["feed", "kind", "ts", "day", "size", "md5", "url"])
        g.master_lists = lambda: ml
        self.peak = "2017-02-14"
        rc.write_json(self.tmp / "timing.json", {"k": 2})
        rc.write_json(self.tmp / "pull_list.json", {"peak_days": [self.peak], "milestones": {}})
        (self.tmp / "events").mkdir()
        pd.DataFrame({"day": [d for d in rc.days(date(2017, 1, 1), date(2017, 2, 28))],
                      "outage": [d.isoformat() == self.outage_day
                                 for d in rc.days(date(2017, 1, 1), date(2017, 2, 28))]}).to_parquet(
            self.tmp / "events" / "daily_totals.parquet")
        failing = self.failing_day

        def fake_pull(jobs, workers=4, pause_below_gb=3.0, deadline=None, log_every=200):
            n = 0
            for j in g.pending(jobs):
                lines = ["\t".join(line(rid=f"{j['ts']}-{'T' if j['feed'] == 'tr' else ''}1",
                                        url=f"https://ex.com/{j['ts']}", locs=LOC_ID)),
                         "\t".join(line(rid=f"{j['ts']}-{'T' if j['feed'] == 'tr' else ''}2",
                                        url="https://shared.com/x", locs=LOC_ID))]
                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w") as z:
                    z.writestr("f.csv", "\n".join(lines) + "\n")
                bad = j["day"] == failing and j["feed"] == "en" and j["ts"][8:] < "011500"   # 5 files fail
                rec = g.stage(j, None if bad else buf.getvalue(), "http 500" if bad else "", 3 if bad else 1, 0.0)
                g.append_record(rec)
                n += 1
            return {"done": n, "bytes": 0, "seconds": 0.0, "stopped": False}

        g.pull_files = fake_pull

    def tearDown(self):
        s = self.saved
        rc.OUT, rc.MONTHS, rc.HEAVY_LOCK, rc.VM_LOGS = s["OUT"], s["MONTHS"], s["HEAVY_LOCK"], s["VM_LOGS"]
        rc.not_before_run_start, ro.check_inputs, g.master_lists, g.pull_files = s["nb"], s["ci"], s["ml"], s["pf"]
        g.GKG_DIR, g.STAGE, g.FILES, self.rp.STATE, self.rp.DAYS, self.rp.URLS = s["dirs"]
        self.rp.MAX_HOURS = s["max"]
        g._W.pop("r", None)
        rc._LOG_FILE = None
        shutil.rmtree(self.tmp)

    def test_months(self):
        self.assertEqual(self.rp.main(), rc.OK)
        st = json.loads(self.rp.STATE.read_text())
        jan = st["months"]["2017-01"]
        self.assertEqual(jan["regular"], self.jan[3:5])
        self.assertEqual([x["day"] for x in jan["incomplete"]], self.jan[:3])
        self.assertEqual(st["months"]["2017-02"]["regular"], g.month_order(2017, 2)[:2])
        written = sorted(p.stem for p in self.rp.DAYS.glob("*.json"))
        self.assertIn(self.failing_day, written)                 # pulled, incomplete, written
        self.assertNotIn(self.outage_day, written)                # never downloaded
        self.assertIn(self.peak, written)
        recs = {d: json.loads((self.rp.DAYS / f"{d}.json").read_text()) for d in written}
        self.assertFalse(recs[self.failing_day]["complete"])
        self.assertEqual(recs[self.failing_day]["files_ok"]["en"], 91)
        first = min(written)
        self.assertEqual(recs[first]["earlier_day_duplicates"], 0)
        self.assertTrue(all(recs[d]["earlier_day_duplicates"] == 1 for d in written if d != first))
        self.assertFalse(self.rp.URLS.exists())              # deleted once every month is written
        out_recs = g.records(self.outage_day)
        self.assertEqual(len(out_recs), 192)
        self.assertEqual({r["status"] for r in out_recs.values()}, {"not pulled"})
        self.assertEqual(len(g.records(self.short_day)), 186)
        self.assertEqual(list(g.STAGE.glob("*")), [])

    def test_forty_hours(self):
        self.rp.MAX_HOURS = 0.0
        self.assertEqual(self.rp.main(), rc.STOP)
        un = json.loads((g.GKG_DIR / "unpulled_days.json").read_text())
        self.assertEqual(un["months_not_finished"], ["2017-01", "2017-02"])


def zip_of(lines: list[str]) -> bytes:
    import io
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("f.csv", "\n".join(lines) + "\n")
    return buf.getvalue()


class TimingRun(unittest.TestCase):
    """revamp_timing.main() with a synthetic master list and synthetic files: k, and the stop when a field differs."""

    def setUp(self):
        import pandas as pd
        import revamp_timing as rt
        self.rt, self.tmp = rt, Path(tempfile.mkdtemp())
        self.saved = {"OUT": rc.OUT, "HEAVY_LOCK": rc.HEAVY_LOCK, "VM_LOGS": rc.VM_LOGS,
                      "nb": rc.not_before_run_start, "ci": ro.check_inputs, "ml": g.master_lists,
                      "pf": g.pull_files, "dl": g.download, "cron": rt.crontab, "rec": rt.RECORD,
                      "dirs": (g.GKG_DIR, g.STAGE, g.FILES)}
        rc.OUT, rc.HEAVY_LOCK, rc.VM_LOGS = self.tmp, self.tmp / "heavy.lock", self.tmp / "logs"
        rc.not_before_run_start = lambda: True
        ro.check_inputs = lambda: None
        rt.crontab = lambda: {"outcome": "no scheduled narrative job"}
        rt.RECORD = self.tmp / "timing.json"
        g.GKG_DIR = self.tmp / "gkg"
        g.STAGE, g.FILES = g.GKG_DIR / "stage", g.GKG_DIR / "files"
        g._W["r"] = resolver()
        days = {g.month_order(y, 10)[0] for y in range(2017, 2027)} | {g.month_order(2017, m)[0] for m in (1, 2, 3)}
        rows = [(feed, "gkg", d.replace("-", "") + st, d, 1_000_000, "x", f"https://e.test/{feed}{d}{st}.zip")
                for d in sorted(days) for feed in ("en", "tr") for st in g.STAMPS]
        ml = pd.DataFrame(rows, columns=["feed", "kind", "ts", "day", "size", "md5", "url"])
        g.master_lists = lambda: ml
        self.broken = None

        def fake_download(url, md5):
            tr = "/tr" in url
            day = url.split("/")[-1][2:12]
            ex = "<PAGE_TITLE>Some title</PAGE_TITLE>" if day >= "2019-09-22" else "<PAGE_AUTHORS>X</PAGE_AUTHORS>"
            f = line(rid=f"{day.replace('-', '')}120000-{'T' if tr else ''}1",
                     locs="5#Bali, Indonesia#ID#ID02#-8.3#115#ID02", v2="TAX_X,1", names="A B,4",
                     trans="srclc:ind;eng:GT-IND 1.0" if tr else "", extras=ex)
            lines = ["\t".join(f)]
            if self.broken and day == self.broken:
                lines.append("\t".join(f[:26]))
            return zip_of(lines), "", 1

        g.download = fake_download
        g.pull_files = lambda jobs, **kw: {"done": len(jobs), "bytes": 10_000_000_000, "seconds": 1000.0,
                                           "stopped": False}

    def tearDown(self):
        s = self.saved
        rc.OUT, rc.HEAVY_LOCK, rc.VM_LOGS = s["OUT"], s["HEAVY_LOCK"], s["VM_LOGS"]
        rc.not_before_run_start, ro.check_inputs, g.master_lists = s["nb"], s["ci"], s["ml"]
        g.pull_files, g.download, self.rt.crontab, self.rt.RECORD = s["pf"], s["dl"], s["cron"], s["rec"]
        g.GKG_DIR, g.STAGE, g.FILES = s["dirs"]
        g._W.pop("r", None)
        rc._LOG_FILE = None
        shutil.rmtree(self.tmp)

    def test_k_and_records(self):
        self.assertEqual(self.rt.main(), rc.OK)
        rec = json.loads(self.rt.RECORD.read_text())
        self.assertEqual(rec["structure"]["fields_differ"], {})
        self.assertEqual(rec["structure"]["srclc_codes"], ["ind"])
        self.assertTrue(rec["structure"]["bali_adm1_confirmed"])
        self.assertEqual(rec["k"], 3)                       # 10 MB/s; only the listed days carry bytes here
        self.assertEqual(len(list(g.FILES.glob("*.jsonl"))), 10)   # the structure files are staged for the pull

    def test_stop_when_fields_differ(self):
        self.broken = g.month_order(2021, 10)[0]
        self.assertEqual(self.rt.main(), rc.STOP)
        rec = json.loads(self.rt.RECORD.read_text())
        self.assertIn("stop", rec["outcome"])
        self.assertEqual(list(rec["structure"]["fields_differ"].values())[0], {"columns": 1})


class ArchiveRank(unittest.TestCase):
    """revamp_archive's extension and ranking on a short synthetic window, events.process_file replaced."""

    def setUp(self):
        import pandas as pd
        import pyarrow as pa
        import pyarrow.parquet as pq
        import events
        import revamp_archive as ra
        self.ra, self.events, self.tmp = ra, events, Path(tempfile.mkdtemp())
        self.saved = {"OUT": rc.OUT, "OLD": rc.OLD_ARCHIVE, "WD": rc.WINDOW_DAYS, "WE": rc.WINDOW_END,
                      "dirs": (ra.EV, ra.EXT, ra.EXT_STATS, ra.PULL_LIST), "pf": events.process_file,
                      "mpd": rc.milestone_pull_days, "UNREAD": rc.UNREAD}
        rc.OUT, rc.OLD_ARCHIVE = self.tmp / "out", self.tmp / "old"
        rc.UNREAD = rc.OUT / "unread"
        rc.WINDOW_END = date(2026, 10, 31)
        rc.WINDOW_DAYS = rc.days(date(2026, 6, 1), rc.WINDOW_END)
        rc.milestone_pull_days = lambda: {}
        ra.EV = rc.OUT / "events"
        ra.EXT, ra.EXT_STATS, ra.PULL_LIST = ra.EV / "ext", ra.EV / "ext_daily_stats.csv", rc.OUT / "pull_list.json"
        (rc.OLD_ARCHIVE / "events").mkdir(parents=True)
        ra.EV.mkdir(parents=True)
        self.peak = date(2026, 9, 15)
        listed = 4
        rows = [(feed, "export", d.strftime("%Y%m%d") + f"{h:02d}0000", d.isoformat(), 1, "x",
                 f"https://e.test/{feed}/{d.strftime('%Y%m%d')}{h:02d}0000.export.CSV.zip")
                for d in rc.WINDOW_DAYS for feed in ("en", "tr") for h in range(listed)]
        self.ml = pd.DataFrame(rows, columns=["feed", "kind", "ts", "day", "size", "md5", "url"])
        stats, recs = [], {}
        for d in rc.days(date(2026, 6, 1), date(2026, 8, 31)):
            for feed in ("en", "trans"):
                files = listed if d < date(2026, 8, 31) else 2          # the last day is partial
                stats.append({"day": d.strftime("%Y%m%d"), "feed": feed, "files": files, "ok": files, "missing": 0,
                              "failed": 0, "rows": 1000 * files, "kept": 10 * files, "bytes": 1})
            recs.setdefault(f"{d:%Y%m}", []).extend(self.rows(d, 40))
        with open(rc.OLD_ARCHIVE / "events" / "daily_stats.csv", "w", newline="") as fh:
            import csv as _csv
            w = _csv.DictWriter(fh, fieldnames=ra.STATS_COLS)
            w.writeheader()
            w.writerows(stats)
        for ym, rs_ in recs.items():
            cols = list(zip(*rs_))
            t = pa.table({n: pa.array(list(c), type=events.SCHEMA.field(n).type)
                          for n, c in zip(events.SCHEMA.names, cols)}, schema=events.SCHEMA)
            pq.write_table(t, rc.OLD_ARCHIVE / "events" / f"events_{ym}.parquet")

        def fake_process(ts, url, feed):
            d = date(int(ts[:4]), int(ts[4:6]), int(ts[6:8]))
            n = 40 if d != self.peak else 400
            return 1000, self.rows(d, n // listed), 1, "ok"

        events.process_file = fake_process

    def rows(self, d: date, n: int) -> list[tuple]:
        hosts = ["bbc.com", "kompas.com", "unknown-host.example", "dw.com"]
        return [(i, d, d, "", "", "IDN", "", "", "", "", "", 1, "010", "01", 1, 0.0, 1, 1, 1, 0.0, "ID", "",
                 0.0, 0.0, "", hosts[i % 4], "en") for i in range(n)]

    def tearDown(self):
        s = self.saved
        rc.OUT, rc.OLD_ARCHIVE, rc.WINDOW_DAYS, rc.WINDOW_END = s["OUT"], s["OLD"], s["WD"], s["WE"]
        rc.UNREAD = s["UNREAD"]
        self.ra.EV, self.ra.EXT, self.ra.EXT_STATS, self.ra.PULL_LIST = s["dirs"]
        self.events.process_file = s["pf"]
        rc.milestone_pull_days = s["mpd"]
        shutil.rmtree(self.tmp)

    def test_extend_and_rank(self):
        import pandas as pd
        self.assertEqual(self.ra.extend(self.ml), rc.OK)
        ext = json.loads((self.ra.EV / "extension.json").read_text())
        self.assertEqual(ext["archive_last_complete_day"], "2026-08-30")
        self.assertEqual(len(list(self.ra.EXT.glob("*.parquet"))), (rc.WINDOW_END - date(2026, 8, 31)).days + 1)
        self.assertEqual(self.ra.rank(self.ml), rc.OK)
        fev = pd.read_parquet(rc.UNREAD / "fev_daily.parquet")
        row = fev[fev["day"] == self.peak].iloc[0]
        self.assertEqual(int(row["indonesia_rows"]), 800)                # 100 rows in 8 files (4 a feed)
        self.assertEqual(int(row["foreign_count"]), 400)                 # bbc.com and dw.com, not kompas.com
        self.assertTrue(row["has_totals"])
        ep = json.loads((rc.OUT / "unread" / "q2a_episodes.json").read_text())["episodes"]
        self.assertEqual(ep[0]["day"], self.peak.isoformat())
        pull = json.loads(self.ra.PULL_LIST.read_text())
        self.assertIn(self.peak.isoformat(), pull["peak_days"])
        self.assertEqual(pull["peak_days"], sorted(pull["peak_days"]))
        self.assertEqual(json.loads((self.ra.EV / "i2a.json").read_text())["outcome"], "complete")


class WikiFiles(unittest.TestCase):
    def test_day(self):
        import pandas as pd
        import revamp_wikifiles as rw
        tmp = Path(tempfile.mkdtemp())
        saved = rw.DIR
        rw.DIR = tmp
        lines = [b"Indonesia\tID\tid.wikipedia\t1\tBali\tQ3125978\t500",
                 b"Japan\tJP\ten.wikipedia\t2\tBali\tQ3125978\t120",
                 b"Japan\tJP\ten.wikivoyage\t3\tBali\tQ3125978\t99",
                 b"Japan\tJP\tja.wikipedia\t4\tX\t\t30", b"broken line"]

        class R:
            status_code = 200

            def iter_lines(self):
                return iter(lines)

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        class S:
            def get(self, url, **kw):
                return R()

        try:
            r = rw.fetch_day(S(), "2025-09-01")
            self.assertEqual((r["status"], r["wikipedia_rows"], r["malformed"]), ("ok", 3, 1))
            rows = pd.read_parquet(tmp / "rows" / "2025-09-01.parquet")
            self.assertNotIn("en.wikivoyage", set(rows["project"]))
            tot = pd.read_parquet(tmp / "totals" / "2025-09-01.parquet").set_index("cc")
            self.assertEqual(float(tot.loc["JP", "wikipedia_views"]), 150.0)
        finally:
            rw.DIR = saved
            shutil.rmtree(tmp)


class Samples(unittest.TestCase):
    """The title sample's strata and the coders' frames, on synthetic article tables."""

    def setUp(self):
        import pandas as pd
        import revamp_samples as smp
        self.smp, self.tmp = smp, Path(tempfile.mkdtemp())
        self.saved = {"OUT": rc.OUT, "g": g.GKG_DIR, "dirs": (smp.SAMPLES, smp.TITLES, smp.AUDIT, smp.AUDITED)}
        rc.OUT = self.tmp
        g.GKG_DIR = self.tmp / "gkg"
        smp.SAMPLES, smp.TITLES, smp.AUDIT = self.tmp / "samples", self.tmp / "titles", self.tmp / "audit"
        smp.AUDITED = smp.AUDIT / "audited_list.csv"
        (g.GKG_DIR / "days").mkdir(parents=True)
        (g.GKG_DIR / "articles").mkdir(parents=True)
        smp.AUDIT.mkdir()
        smp.AUDITED.write_text("outlet,kind,fips,owner,newsroom_country,evidence_url,read_on,decided\n"
                               "mongabay.co.id,host,US,Mongabay,US,https://x,2026-11-03,coders\n")
        self.days = ["2019-10-03", "2019-10-17"]
        for i, d in enumerate(self.days):
            rc.write_json(g.GKG_DIR / "days" / f"{d}.json", {"day": d, "complete": True,
                                                             "roles": [f"regular rank {i + 1}"]})
        rc.write_json(self.tmp / "pull_list.json", {"peak_days": ["2019-10-17"], "milestones": {}})
        arts = []
        spec = [  # url host lang r1 r3 bali nickel
            ("https://www.bbc.com/news/1", "bbc.com", "eng", ["ID"], ["ID"], False, True),        # S1, r1
            ("https://www.bbc.com/news/2", "bbc.com", "eng", [], ["ID"], True, False),            # S1, not r1
            ("https://www.bbc.com/news/3", "bbc.com", "eng", ["BR"], ["BR", "UK"], False, False),  # S2
            ("https://www.bbc.com/news/4", "bbc.com", "eng", ["UK"], ["UK"], False, False),        # none: own country
            ("https://nasional.kompas.com/5", "kompas.com", "eng", ["ID"], ["ID"], False, False),  # S3
            ("https://nasional.kompas.com/6", "kompas.com", "ind", [], ["ID"], False, False),      # S4 domestic
            ("https://www.mongabay.co.id/7", "mongabay.co.id", "ind", ["ID"], ["ID"], False, False),  # S4 foreign + S1
        ]
        for d in self.days:
            for u, h, lang, r1, r3, bali, nickel in spec:
                arts.append({"day": date.fromisoformat(d), "url": u + d, "host": h, "lang": lang, "title": "T - X",
                             "r1": r1, "r3": r3, "bali": bali, "nickel": nickel, "brics": False, "capital": False,
                             "tone": -1.0, "wc": 100})
        df = pd.DataFrame(arts)
        for d in self.days:
            df[df["day"] == date.fromisoformat(d)].to_parquet(g.GKG_DIR / "articles" / f"{d}.parquet")

    def tearDown(self):
        rc.OUT, g.GKG_DIR = self.saved["OUT"], self.saved["g"]
        self.smp.SAMPLES, self.smp.TITLES, self.smp.AUDIT, self.smp.AUDITED = self.saved["dirs"]
        rc._LOG_FILE = None
        shutil.rmtree(self.tmp)

    def test_titles_and_frames(self):
        import pandas as pd
        self.smp.titles()
        full = pd.read_parquet(self.smp.TITLES / "title_sample_full.parquet")
        by = full.groupby("stratum").size().to_dict()
        self.assertEqual(by, {"S1": 6, "S2": 2, "S3": 2, "S4-domestic": 2, "S4-foreign": 2})
        s1 = full[full["stratum"] == "S1"].set_index("url")["r1_pass"].to_dict()
        self.assertTrue(s1["https://www.bbc.com/news/12019-10-03"])
        self.assertFalse(s1["https://www.bbc.com/news/22019-10-03"])
        vm = pd.read_parquet(self.smp.TITLES / "title_sample.parquet")
        self.assertEqual(list(vm.columns), ["id", "headline"])
        self.assertTrue(vm["id"].is_unique)
        self.assertEqual(set(vm["headline"]), {"T"})
        self.smp.coders()
        q3a = pd.read_parquet(self.smp.SAMPLES / "q3a-foreign.parquet")
        self.assertEqual(len(q3a), 4)                       # bbc 1 and mongabay, on both days (R1)
        self.assertEqual(list(q3a["order"]), [1, 2, 3, 4])
        self.assertTrue(all(q3a["key"].iloc[i] < q3a["key"].iloc[i + 1] for i in range(3)))
        q2c = pd.read_parquet(self.smp.SAMPLES / "q2c.parquet")
        self.assertEqual(set(q2c["draw"]), {"q2c-2019-10-17"})
        self.assertEqual(len(pd.read_parquet(self.smp.SAMPLES / "w8.parquet")), 2)
        self.assertEqual(len(pd.read_parquet(self.smp.SAMPLES / "q9v-nickel.parquet")), 2)
        import revamp_instruments as ri
        saved = rc.CHECKS
        rc.CHECKS = self.tmp / "checks"
        try:
            c = ri.ci3()["comparisons"]
            self.assertEqual(c["English pair and Q4's yardstick 2"]["outcome"], "R1 kept")
            self.assertEqual(c["Indonesian pair"]["outcome"], "R3 used")
            rec = ri.c52()
            self.assertEqual(rec["articles"], 2)                 # mongabay.co.id on the Indonesian foreign side
            self.assertEqual({r["audited"] for r in rec["outlets"]}, {"US"})
        finally:
            rc.CHECKS = saved


class UniverseWidening(unittest.TestCase):
    """W-7 (a) on fakes: coverage under 80%, one property added at a time (the one adding most), at most three; a
    tie stops for an amendment. No Wikidata call."""

    def setUp(self):
        import revamp_prep as rp
        self.rp, self.tmp = rp, Path(tempfile.mkdtemp())
        self.saved = {"UD": rp.UNIVERSE_DIR, "SL": rp.SITELINKS, "CHECKS": rc.CHECKS, "c": rp._candidates,
                      "s": rp._sitelinks, "p": rp._petscan_items, "w": rp.wd_entities, "wp": rp.wikipedias,
                      "ws": rp._write_sitelinks}
        rp.UNIVERSE_DIR, rp.SITELINKS, rc.CHECKS = self.tmp / "u", self.tmp / "u" / "sl", self.tmp / "checks"
        rp.UNIVERSE_DIR.mkdir(parents=True)
        base = {c: set() for c in rp.BASE_RULE}
        base["P17"] = {f"Q{i}" for i in range(1, 61)} | {"Q900"}           # Q900 is an Indonesian place
        base["P27"] = {"Q61"}
        self.wide = {"P131=Q252": {"Q70", "Q71"}, "P131=ID-item": {"Q72", "Q73", "Q74", "Q500"},
                     "P361=Q252": {"Q75"}, "P361=ID-item": set()}
        rp._candidates = lambda clauses: base if "P17" in clauses else {k: self.wide.get(k, set()) for k in clauses}
        rp._sitelinks = lambda ids, wps: {q: (0 if q == "Q900" else 1) for q in ids}
        arts = [{"title": f"A{i}", "qid": f"Q{i}", "missing": False, "redirect": False, "disambiguation": False}
                for i in list(range(1, 62)) + list(range(70, 100))]
        arts.append({"title": "R", "qid": None, "missing": False, "redirect": True, "disambiguation": False})
        rp._petscan_items = lambda: (arts, "2026-10-29T00:00:00Z")
        claims = {f"Q{i}": {"P131": [{"rank": "normal", "mainsnak": {"datavalue": {
            "type": "wikibase-entityid", "value": {"id": "Q900"}}}}]} for i in (70, 71, 72, 73, 74)}
        claims["Q75"] = {"P361": [{"rank": "normal", "mainsnak": {"datavalue": {
            "type": "wikibase-entityid", "value": {"id": "Q252"}}}}]}
        claims["Q76"] = {"P131": [{"rank": "deprecated", "mainsnak": {"datavalue": {
            "type": "wikibase-entityid", "value": {"id": "Q252"}}}}]}
        rp.wd_entities = lambda ids, props, extra=None, workers=3: {q: {"claims": claims.get(q, {})} for q in ids}
        rp.wikipedias = lambda: {"enwiki": "https://en.wikipedia.org"}
        def fake_write(members):
            import pandas as pd
            pd.DataFrame({"qid": sorted(members)}).to_parquet(rp.UNIVERSE_DIR / "universe_sitelinks.parquet")
            return len(members)

        rp._write_sitelinks = fake_write

    def tearDown(self):
        s = self.saved
        self.rp.UNIVERSE_DIR, self.rp.SITELINKS, rc.CHECKS = s["UD"], s["SL"], s["CHECKS"]
        self.rp._candidates, self.rp._sitelinks, self.rp._petscan_items = s["c"], s["s"], s["p"]
        self.rp.wd_entities, self.rp.wikipedias, self.rp._write_sitelinks = s["w"], s["wp"], s["ws"]
        shutil.rmtree(self.tmp)

    def test_widening(self):
        import pandas as pd
        self.rp.universe()
        rec = json.loads((self.rp.UNIVERSE_DIR / "universe.json").read_text())
        a = rec["w7a"]
        self.assertEqual(a["articles"], 91)                                   # the redirect is left out
        self.assertEqual([s["covered"] for s in a["steps"] if "covered" in s], [61, 66, 67])
        self.assertEqual(a["added_properties"], ["P131", "P361"])
        self.assertEqual(a["outcome"], "the universe misses some Indonesian topics (K-1 to K-3 say so)")
        uni = pd.read_parquet(self.rp.UNIVERSE_DIR / "universe.parquet").set_index("qid")
        self.assertIn("Q500", uni.index)                                      # widening adds the whole property
        self.assertNotIn("Q900", uni.index)                                   # no Wikipedia article
        self.assertEqual(uni.loc["Q72", "clauses"], "P131=ID-item")
        self.assertTrue((rc.CHECKS / "W-7.json").exists())

    def test_tie_stops(self):
        self.wide = {"P131=Q252": {"Q70"}, "P131=ID-item": set(), "P361=Q252": {"Q75"}, "P361=ID-item": set()}
        claims_tie = {"Q70": {"P131": [{"rank": "normal", "mainsnak": {"datavalue": {
            "type": "wikibase-entityid", "value": {"id": "Q252"}}}}]},
            "Q75": {"P361": [{"rank": "normal", "mainsnak": {"datavalue": {
                "type": "wikibase-entityid", "value": {"id": "Q252"}}}}]}}
        self.rp.wd_entities = lambda ids, props, extra=None, workers=3: {q: {"claims": claims_tie.get(q, {})}
                                                                         for q in ids}
        with self.assertRaises(SystemExit):
            self.rp.universe()
        self.assertFalse((self.rp.UNIVERSE_DIR / "universe.json").exists())   # nothing frozen
        rec = json.loads((self.rp.UNIVERSE_DIR / "w7a_stopped.json").read_text())
        self.assertTrue(rec["reason"].startswith("a tie between ['P131', 'P361']"))


class Outlets(unittest.TestCase):
    def test_rule(self):
        r = resolver()
        cases = [("bbc.com", "/indonesia/dunia-1", ("UK", "list (path)")),
                 ("bbc.com", "/news/world", ("UK", "list (site)")),
                 ("nasional.kompas.com", "/a", ("ID", "list (site)")),
                 ("en.tempo.co", "/a", ("ID", "list (host)")),
                 ("news.zed.com", "/a", ("MY", "gdelt lookup")),          # the host before the site
                 ("other.zed.com", "/a", ("TH", "gdelt lookup")),         # else the site
                 ("thestar.com.my", "/a", ("MY", "country domain")),
                 ("example.co", "/a", (None, "none")),                    # a code sold for other uses
                 ("example.com", "/a", (None, "none")),
                 ("ucanews.com", "/a", (None, "list (foreign), no country"))]
        for host, path, want in cases:
            self.assertEqual(r.outlet_country(host, path), want, host)
        self.assertEqual(r.outlet("bbc.com", "/indonesia/x"), "bbc.com/indonesia")
        self.assertEqual(r.outlet("bbc.com", "/indonesiax"), "bbc.com")
        self.assertEqual(ro.PSL(PSL_TEXT).site("a.b.example.co.uk"), "example.co.uk")
        self.assertEqual(ro.PSL(PSL_TEXT).site("x.y.ck"), "x.y.ck")
        self.assertEqual(ro.PSL(PSL_TEXT).site("www.ck"), "www.ck")
        self.assertEqual(ro.host_of("HTTPS://WWW.Example.COM:8080/x"), "example.com")
        self.assertTrue(ro.is_antara("en.antaranews.com", ro.PSL(PSL_TEXT)))
        self.assertTrue(ro.is_antara("antarajateng.com", ro.PSL(PSL_TEXT)))
        self.assertFalse(ro.is_antara("kompas.com", ro.PSL(PSL_TEXT)))

    def test_old_list_fingerprint(self):
        sites, foreign = ro.old_lists()
        self.assertEqual(len(sites), 98)
        self.assertEqual(len(foreign), 7)


class CoderBatches(unittest.TestCase):
    def test_spec_text(self):
        import revamp_coders as cd
        cb = cd.codebook()
        self.assertTrue(cb.startswith("**Codebook, 29 October 2026.**"))
        self.assertIn("**T6 · Outlet country.**", cb)
        self.assertNotIn("\n> ", cb)
        pa, pb = cd.prompt("A", "<item/>"), cd.prompt("B", "<item/>")
        self.assertTrue(pa.startswith("You are coder A in a study by openstudy.id"))
        self.assertTrue(pb.startswith("This is a labelling task for openstudy.id"))
        for p in (pa, pb):
            self.assertIn(cb, p)
            self.assertTrue(p.endswith("Items\n<item/>"))
            self.assertNotIn("[the batch]", p)

    def test_items_and_batches(self):
        import revamp_coders as cd
        it = {"id": "abc123", "key_item": "https://x.com/1", "title": None, "host": "x.com", "date": "2018-02-03",
              "url": "https://x.com/1?a=1&b=<2>", "text": "Floods & <landslides>", "topic": "NICKEL"}
        t1 = cd.render("T1", it)
        self.assertEqual(t1.splitlines()[0], '<item id="abc123" task="T1">')
        self.assertIn("<title>none</title>", t1)
        self.assertIn("<date>2018-02-03 (UTC)</date>", t1)
        self.assertIn("<text>Floods &amp; &lt;landslides&gt;</text>", t1)
        self.assertTrue(t1.endswith("</item>"))
        self.assertNotIn("<topic>", t1)
        self.assertIn("<topic>NICKEL</topic>", cd.render("T2", it))
        self.assertEqual(cd.render("T3", {"id": "z", "headline": "Quake hits"}),
                         '<item id="z" task="T3"><headline>Quake hits</headline></item>')
        items = [{"id": f"i{n:03d}", "key_item": f"https://x.com/{n}", "headline": f"H {n}"} for n in range(120)]
        ba, bb = cd.batches(items, "T3", "A"), cd.batches(items, "T3", "B")
        self.assertEqual([len(b["ids"]) for b in ba], [50, 50, 20])
        self.assertEqual(ba[0]["ids"], [f"i{n:03d}" for n in range(50)])
        self.assertEqual(sorted(sum((b["ids"] for b in bb), [])), sorted(sum((b["ids"] for b in ba), [])))
        self.assertNotEqual(bb[0]["ids"], ba[0]["ids"])
        self.assertEqual(ba[0]["prompt_sha256"], hashlib.sha256(ba[0]["prompt"].encode()).hexdigest())
        self.assertEqual(ba[0]["prompt"].count("<item id="), 50)
        self.assertNotEqual(cd.item_id("q2c", "https://x.com/1"), cd.item_id("q3a-foreign", "https://x.com/1"))

    def test_no_antara_page_is_requested(self):
        import revamp_coders as cd
        asked = []

        class Resp:
            def __init__(self, code, loc=None):
                self.status_code, self.headers, self.text = code, ({"Location": loc} if loc else {}), "x " * 60

        class S:
            def get(self, url, **kw):
                asked.append(url)
                if "short.example" in url:
                    return Resp(301, "https://www.antaranews.com/berita/1")
                if "web.archive.org" in url:
                    return Resp(302, "https://web.archive.org/web/20200101000000id_/https://en.antaranews.com/x")
                return Resp(200)

        f = cd.Fetcher.__new__(cd.Fetcher)
        f.s, f.last, f.robots = S(), {}, {}
        f._allowed = lambda url: True
        cd.HOST_GAP = 0.0
        psl = ro.PSL(PSL_TEXT)
        self.assertEqual(f.get("https://short.example/a", psl)[0], -2)
        self.assertEqual(f.get("https://web.archive.org/web/20200101id_/https://short.example/a", psl)[0], -2)
        self.assertEqual(f.get("https://www.antaranews.com/berita/2", psl)[0], -2)
        self.assertFalse(any("antara" in u for u in asked))
        rec = cd.fetch_article(f, "https://www.antaranews.com/berita/3", "2020-01-01", psl)
        self.assertEqual(rec["status"], "antara")

    def test_batch_files_and_retry(self):
        import pandas as pd
        import revamp_coders as cd
        tmp = Path(tempfile.mkdtemp())
        saved = (cd.SAMPLES, cd.CODERS, cd.PAGES, cd.SIZES.get("q3a-domestic"))
        cd.SAMPLES, cd.CODERS, cd.PAGES = tmp / "samples", tmp / "coders", tmp / "pages"
        cd.SIZES["q3a-domestic"] = 3
        try:
            cd.SAMPLES.mkdir()
            urls = [f"https://kompas.com/{i}" for i in range(6)]
            pd.DataFrame({"order": range(1, 7), "url": urls, "host": "kompas.com", "title": [None, "T"] * 3,
                          "day": [date(2018, 1, 2)] * 6}).to_parquet(cd.SAMPLES / "q3a-domestic.parquet")
            for i, u in enumerate(urls):                       # the second page failed: it is replaced by the 4th
                rc.write_json(cd.page_path(u), {"url": u, "status": "dropped" if i == 1 else "ok",
                                                "text": "word " * 1500})
            cd.write_batches("q3a-domestic")
            meta = json.loads((cd.CODERS / "q3a-domestic" / "items.json").read_text())
            self.assertEqual(meta["key_items"], [urls[0], urls[2], urls[3]])
            prompt = (cd.CODERS / "q3a-domestic" / "A_001.prompt.txt").read_text()
            self.assertIn("<title>none</title>", prompt)
            self.assertIn(" ".join(["word"] * 1200) + "</text>", prompt)
            ids = meta["ids"]
            ans = [{"id": ids[0], "label": "DIS", "about_indonesia": "yes", "sure": True},
                   {"id": ids[1], "label": "Disaster", "about_indonesia": "yes", "sure": True},
                   {"id": ids[2], "label": "ECO", "about_indonesia": "no", "sure": False}]
            (cd.CODERS / "q3a-domestic" / "A_001.answers.jsonl").write_text("\n".join(json.dumps(a) for a in ans))
            cd.read_answers("q3a-domestic", "A")
            retry = json.loads((cd.CODERS / "q3a-domestic" / "A_r001.json").read_text())
            self.assertEqual(retry["ids"], [ids[1]])
            fixed = {"id": ids[1], "label": "OTH", "about_indonesia": "yes", "sure": True}
            (cd.CODERS / "q3a-domestic" / "A_r001.answers.jsonl").write_text(json.dumps(fixed))
            cd.read_answers("q3a-domestic", "A")
            lab = json.loads((cd.CODERS / "q3a-domestic" / "A_labels.json").read_text())
            self.assertEqual((sorted(lab["labels"]), lab["unlabelled"]), (sorted(ids), []))
        finally:
            cd.SAMPLES, cd.CODERS, cd.PAGES = saved[:3]
            cd.SIZES["q3a-domestic"] = saved[3]
            shutil.rmtree(tmp)

    def test_answers(self):
        import revamp_coders as cd
        ids = ["a1", "a2", "a3"]
        good = "\n".join(json.dumps(x) for x in (
            {"id": "a1", "label": "DIS", "about_indonesia": "yes", "sure": True},
            {"id": "a2", "label": "OTH", "about_indonesia": "no", "sure": False},
            {"id": "a3", "label": "CRI", "about_indonesia": "yes", "sure": True}))
        self.assertEqual(cd.check_answers("Here you go:\n" + good, ids, "T1", "A")[1], [])
        bad = good.replace('"OTH"', '"Other"')
        self.assertEqual(cd.check_answers(bad, ids, "T1", "A")[1], ["a2"])
        swapped = "\n".join(good.splitlines()[::-1])
        self.assertEqual(sorted(cd.check_answers(swapped, ids, "T1", "A")[1]), ["a2", "a3"])   # after a1's
        self.assertEqual(cd.check_answers(good, ids, "T1", "B")[1], ids)                # B needs a gist
        t3 = json.dumps({"id": "a1", "gist": "a quake", "label": "NEG", "about_indonesia": "n/a",
                         "uncertain": False})
        self.assertEqual(cd.check_answers(t3, ["a1"], "T3", "B"), ({"a1": json.loads(t3)}, []))
        t6 = json.dumps({"id": "a1", "label": "Indonesia", "about_indonesia": "n/a", "sure": True, "owner": "PT X"})
        self.assertEqual(cd.check_answers(t6, ["a1"], "T6", "A")[1], ["a1"])            # evidence missing


if __name__ == "__main__":
    unittest.main(verbosity=1)
