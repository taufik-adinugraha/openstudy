"""Laptop step 3, the coders (spec "Coders"): pages, batches, answers and the owner's 100.

    python3 -I pipeline/revamp_coders.py pages <sample>             fetch the pages its items need (Antara: never)
    python3 -I pipeline/revamp_coders.py batches <sample>           the batches of 50 for coder A and coder B
    python3 -I pipeline/revamp_coders.py answers <sample> <A|B>     check every saved answer file of a coder
    python3 -I pipeline/revamp_coders.py owner                      the owner's 100, plainly, without any answer

Samples are data/revamp/samples/<sample>.parquet (revamp_samples.py): the frame in the sample's key order, longer
than the sample so that a dropped item is replaced by the next in the same order. The codebook and both prompts are
read from the frozen spec itself, so they are given verbatim; each batch is saved with its prompt and the prompt's
SHA-256. The coders are Claude Code subagents run by hand on the subscription (coder A on Claude Opus, coder B on
Claude Sonnet), never through the paid API; this module writes their prompts and reads back their answers:
data/revamp/coders/<sample>/<A|B>_<nnn>.prompt.txt and <A|B>_<nnn>.answers.jsonl. A malformed answer is asked again
once, in a new run, for those items only (<A|B>_r<nnn>); an item still without a valid label is "unlabelled".

Pages are fetched once, by this script: one request at a time, at least 10 seconds between requests to the same
host, the User-Agent "openstudy.id research (non-commercial)", robots.txt respected, no cookies kept and no login,
a 30-second timeout; the main text by trafilatura (version recorded). A page that fails (an HTTP error, a timeout,
or fewer than 50 words) is requested once from the Internet Archive (the snapshot closest to the article's date);
if that fails too, the item is dropped. No page of a site whose name begins with "antara" is ever requested,
directly or from the archive.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402

SAMPLES = rc.OUT / "samples"
CODERS = rc.OUT / "coders"
PAGES = rc.OUT / "pages"
BATCH = 50
MAX_WORDS, MIN_WORDS, T4_WORDS = 1200, 50, 150
HOST_GAP, TIMEOUT = 10.0, 30
ANTARA_TEXT = "not fetched: label from the title and URL"
SIZES = {"q3a-foreign": 600, "q3a-domestic": 300, "q9v-nickel": 100, "q9v-brics": 100, "q9v-capital": 100,
         "q2c": 300, "sm1-en": 300, "sm1-id": 300, "w7": 100, "w8": 500}
TASK_OF = {"q3a-foreign": "T1", "q3a-domestic": "T1", "q9v-nickel": "T2", "q9v-brics": "T2", "q9v-capital": "T2",
           "q2c": "T1", "sm1-en": "T3", "sm1-id": "T3", "w7": "T4", "w8": "T5", "audit": "T6"}
LABELS = {"T1": {"DIS", "CRI", "POL", "ECO", "TCS", "OTH"}, "T2": {"YES", "NO"}, "T3": {"POS", "NEG", "NEU"},
          "T4": {"YES", "NO"}, "T5": {"BALI-NAMED", "BALI-UNNAMED", "OTHER", "UNCLEAR"}}
# samples drawn per day or per year take their size per draw: 10 per peak day (Q2-c), 50 a year (W-8)
QUOTA_PER_DRAW = {"q2c": 10, "w8": 50}
# the owner's 100, in proportion to each sample's size (spec "The owner's 100 (H-1)")
OWNER = {"q3a": 33, "q9v": 11, "q2c": 11, "sm1": 22, "w7": 4, "w8": 19}


# ── the codebook and the prompts, from the frozen spec ──────────────────────────────────────────────────────────
def _quote_after(text: str, marker: str) -> str:
    lines = text.splitlines()
    i = next(n for n, ln in enumerate(lines) if ln.startswith(marker))
    out, started = [], False
    for ln in lines[i + 1:]:
        if ln.startswith(">"):
            started = True
            out.append(ln[2:] if ln.startswith("> ") else "")
        elif started:
            break
    return "\n".join(out).strip("\n")


def codebook() -> str:
    return _quote_after(rc.SPEC.read_text(encoding="utf-8"), "**The codebook,**")


def prompt_template(coder: str) -> str:
    return _quote_after(rc.SPEC.read_text(encoding="utf-8"), f"**Prompt {coder},**")


def prompt(coder: str, batch_text: str) -> str:
    t = prompt_template(coder)
    if "[the codebook above, verbatim]" not in t or "[the batch]" not in t:
        raise SystemExit("the spec's prompt has no place for the codebook or the batch")
    return t.replace("[the codebook above, verbatim]", codebook()).replace("[the batch]", batch_text)


# ── items (spec "The item format") ──────────────────────────────────────────────────────────────────────────────
def present(v) -> bool:
    """A value is there: not None, not NaN (a missing value read back from a table), not empty text."""
    return not (v is None or (isinstance(v, float) and v != v) or (isinstance(v, str) and not v.strip()))


def _e(s) -> str:
    return html.escape(str(s) if present(s) else "", quote=False)


def cut_words(text: str, n: int) -> str:
    words = (text or "").split()
    return " ".join(words[:n])


def item_id(sample: str, key_item: str) -> str:
    """A neutral id: it says nothing about the sample, the day or the outlet."""
    return hashlib.sha256(f"{sample}|{key_item}".encode("utf-8")).hexdigest()[:12]


def render(task: str, it: dict) -> str:
    """One item in the spec's format. it: id, and the task's fields."""
    iid = html.escape(it["id"], quote=True)
    if task in ("T1", "T2", "T5"):
        lines = [f'<item id="{iid}" task="{task}">']
        if task == "T2":
            lines.append(f"<topic>{_e(it['topic'])}</topic>")
        title = it.get("title") if present(it.get("title")) else "none"
        lines += [f"<title>{_e(title)}</title>", f"<outlet>{_e(it['host'])}</outlet>",
                  f"<date>{_e(it['date'])} (UTC)</date>", f"<url>{_e(it['url'])}</url>",
                  f"<text>{_e(it['text'])}</text>", "</item>"]
        return "\n".join(lines)
    if task == "T3":
        return f'<item id="{iid}" task="T3"><headline>{_e(it["headline"])}</headline></item>'
    if task == "T4":
        return (f'<item id="{iid}" task="T4"><qid>{_e(it["qid"])}</qid><label>{_e(it["label"])}</label>'
                f'<description>{_e(it["description"])}</description><classes>{_e(it["classes"])}</classes>'
                f'<text>{_e(it["text"])}</text></item>')
    if task == "T6":
        return f'<item id="{iid}" task="T6"><outlet>{_e(it["host"])}</outlet><pages>{_e(it["pages"])}</pages></item>'
    raise ValueError(task)


def batches(items: list[dict], task: str, coder: str) -> list[dict]:
    """Batches of 50: coder A in the sample's key order, coder B in the order of key (draw coderB)."""
    order = items if coder == "A" else sorted(items, key=lambda it: rc.key("coderB", it["key_item"]))
    out = []
    for i in range(0, len(order), BATCH):
        chunk = order[i:i + BATCH]
        text = "\n".join(render(task, it) for it in chunk)
        p = prompt(coder, text)
        out.append({"ids": [it["id"] for it in chunk], "prompt": p,
                    "prompt_sha256": hashlib.sha256(p.encode("utf-8")).hexdigest()})
    return out


# ── answers ─────────────────────────────────────────────────────────────────────────────────────────────────────
def check_answers(text: str, ids: list[str], task: str, coder: str) -> tuple[dict, list[str]]:
    """({id: answer} for valid answers, [ids malformed or missing]). The prompts ask for one JSON object per line, in
    the items' order. A line that is not a JSON object answers no item; an item whose answer is missing, given twice,
    or placed before the answer of an item that comes earlier, or whose fields break the task's rules, is malformed."""
    good, bad = {}, []
    objs = []
    for ln in (text or "").splitlines():
        try:
            o = json.loads(ln)
        except json.JSONDecodeError:
            continue                                  # a line that is not an answer object belongs to no item
        if isinstance(o, dict):
            objs.append(o)
    seq = [o.get("id") for o in objs]
    last = -1
    for iid in ids:
        at = [n for n, x in enumerate(seq) if x == iid]
        if len(at) != 1 or at[0] < last:              # missing, given twice, or out of the items' order
            bad.append(iid)
            continue
        last = at[0]
        p = objs[at[0]]
        lab, ab = p.get("label"), p.get("about_indonesia")
        flag = p.get("sure") if coder == "A" else p.get("uncertain")
        ok = isinstance(flag, bool)
        if task == "T6":
            ok = ok and isinstance(lab, str) and bool(lab.strip()) and isinstance(p.get("owner"), str) \
                and isinstance(p.get("evidence"), str)
        else:
            ok = ok and lab in LABELS[task]
        ok = ok and (ab in ("yes", "no") if task == "T1" else ab == "n/a")
        if coder == "B":
            ok = ok and isinstance(p.get("gist"), str)
        if ok:
            good[iid] = p
        else:
            bad.append(iid)
    return good, bad


# ── pages ───────────────────────────────────────────────────────────────────────────────────────────────────────
class Fetcher:
    """One request at a time, 10 seconds between requests to one host, robots.txt respected, no cookies."""

    def __init__(self):
        import http.cookiejar
        import requests
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": rc.UA})
        self.s.cookies.set_policy(http.cookiejar.DefaultCookiePolicy(allowed_domains=[]))
        self.last: dict[str, float] = {}
        self.robots: dict[str, object] = {}

    def _wait(self, host: str) -> None:
        gap = HOST_GAP - (time.time() - self.last.get(host, 0.0))
        if gap > 0:
            time.sleep(gap)
        self.last[host] = time.time()

    def _allowed(self, url: str) -> bool:
        from urllib.parse import urlsplit
        from urllib.robotparser import RobotFileParser
        u = urlsplit(url)
        base = f"{u.scheme}://{u.netloc}"
        rp = self.robots.get(base)
        if rp is None:
            rp = RobotFileParser()
            try:
                self._wait(u.hostname or "")
                r = self.s.get(base + "/robots.txt", timeout=TIMEOUT)
                rp.parse(r.text.splitlines() if r.status_code == 200 else [])
            except Exception:  # noqa: BLE001 — an unreadable robots.txt is read as allowing, as robotparser does
                rp.parse([])
            self.robots[base] = rp
        return rp.can_fetch(rc.UA, url)

    def get(self, url: str, psl=None) -> tuple[int, str, str]:
        """(status, final URL, body); status 0 for a network error or a timeout, -1 for robots.txt, -2 for a
        redirect towards an Antara site (followed by hand, hop by hop, so that no Antara page is ever requested,
        directly or as an Internet Archive copy)."""
        from urllib.parse import urljoin, urlsplit
        import revamp_outlets as ro
        for _ in range(6):
            target = re.sub(r"^https?://web\.archive\.org/web/\d+(?:id_)?/", "", url)
            if psl is not None and ro.is_antara(ro.host_of(target), psl):
                return -2, url, ""
            if not self._allowed(url):
                return -1, url, ""
            self._wait(urlsplit(url).hostname or "")
            try:
                r = self.s.get(url, timeout=TIMEOUT, allow_redirects=False)
            except Exception:  # noqa: BLE001 — an error or a timeout is a failed page
                return 0, url, ""
            if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("Location"):
                url = urljoin(url, r.headers["Location"])
                continue
            return r.status_code, url, r.text if r.status_code == 200 else ""
        return 0, url, ""


def extract(body: str, url: str) -> str:
    import trafilatura
    return trafilatura.extract(body, url=url, include_comments=False, include_tables=False) or ""


def fetch_article(f: Fetcher, url: str, day: str, psl) -> dict:
    """The page's main text, or the Internet Archive's copy closest to the day, or a drop."""
    import revamp_outlets as ro
    host = ro.host_of(url)
    if ro.is_antara(host, psl):
        return {"url": url, "status": "antara", "source": None, "words": 0, "text": ""}
    st, final, body = f.get(url, psl)
    text = extract(body, final) if st == 200 else ""
    if st == 200 and len(text.split()) >= MIN_WORDS:
        return {"url": url, "status": "ok", "source": "live", "http": st, "words": len(text.split()), "text": text}
    wb = f"https://web.archive.org/web/{day.replace('-', '')}id_/{url}"
    st2, final2, body2 = f.get(wb, psl)
    landed = re.sub(r"^https?://web\.archive\.org/web/\d+(id_)?/", "", final2)
    if st2 == 200:
        text2 = extract(body2, landed)
        if len(text2.split()) >= MIN_WORDS:
            return {"url": url, "status": "ok", "source": "wayback", "http": st, "wayback": final2,
                    "words": len(text2.split()), "text": text2}
    return {"url": url, "status": "dropped", "source": None, "http": st, "wayback_http": st2, "words": 0,
            "text": ""}


def page_path(url: str) -> Path:
    return PAGES / f"{hashlib.sha1(url.encode('utf-8')).hexdigest()}.json"


ABOUT_RE = re.compile(r"about|tentang|contact|kontak|hubungi|imprint|impressum|redaksi|who-we-are|siapa|"
                      r"susunan|our-team|editorial|kami", re.I)


def fetch_outlet(f: Fetcher, host: str, psl) -> dict:
    """T6: the text of the outlet's own home page and of up to three about, contact or imprint pages it links to on
    the same host. Antara's sites are never fetched (their entries stay Indonesian; spec 'Outlet country')."""
    import revamp_outlets as ro
    from urllib.parse import urljoin, urlsplit
    if ro.is_antara(host, psl):
        return {"host": host, "status": "antara", "pages": []}
    got = []
    st, final, body = f.get(f"https://{host}/", psl)
    if st != 200:
        st, final, body = f.get(f"https://www.{host}/", psl)
    if st != 200:
        return {"host": host, "status": "dropped", "http": st, "pages": []}
    got.append({"url": final, "text": cut_words(extract(body, final), MAX_WORDS)})
    links = []
    for href, label in re.findall(r'<a\s[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', body, flags=re.S | re.I):
        u = urljoin(final, href)
        if ro.host_of(u) == ro.host_of(final) and (ABOUT_RE.search(urlsplit(u).path) or ABOUT_RE.search(label)):
            if u not in links and u.rstrip("/") != final.rstrip("/"):
                links.append(u)
    for u in links[:3]:
        st2, final2, body2 = f.get(u, psl)
        if st2 == 200:
            got.append({"url": final2, "text": cut_words(extract(body2, final2), MAX_WORDS)})
    return {"host": host, "status": "ok", "pages": got}


def fetch_t4(qid: str, most_read_site: str | None) -> dict:
    """T4: the item's label, description and classes (English), and the first 150 words of its Wikipedia article
    (English, else Indonesian, else its most-read edition), read through the Wikidata and MediaWiki APIs."""
    import revamp_prep as rp
    e = rp.wd_entities([qid], "labels|descriptions|claims|sitelinks", {"languages": "en"}, workers=1).get(qid, {})
    classes = sorted(rp.truthy_values(e.get("claims") or {}, "P31"))
    cl = rp.wd_entities(classes, "labels", {"languages": "en"}, workers=1) if classes else {}
    names = [((cl.get(c) or {}).get("labels") or {}).get("en", {}).get("value") or c for c in classes]
    sl = e.get("sitelinks") or {}
    site = "enwiki" if "enwiki" in sl else "idwiki" if "idwiki" in sl else most_read_site
    text = ""
    if site and site in sl:
        wps = rp.wikipedias()
        r = rp.get(wps[site] + "/w/api.php", params={"action": "query", "format": "json", "formatversion": 2,
                                                     "prop": "extracts", "explaintext": 1,
                                                     "titles": sl[site]["title"]}, timeout=60)
        pg = (r.json().get("query", {}).get("pages") or [{}])[0]
        text = cut_words(pg.get("extract") or "", T4_WORDS)
    return {"qid": qid, "status": "ok" if text else "dropped", "site": site,
            "label": ((e.get("labels") or {}).get("en") or {}).get("value", ""),
            "description": ((e.get("descriptions") or {}).get("en") or {}).get("value", ""),
            "classes": "; ".join(names), "text": text}


def _key_item(r: dict) -> str:
    return r.get("url") or r.get("qid") or r.get("host")


def pages(sample: str) -> None:
    """Fetch, in the sample's key order, until the sample has its size of usable items (a text; for T1, T2 and T5
    also an Antara item with a title), so that each drop is replaced by the next in the same order. T3 needs no page."""
    import pandas as pd
    import trafilatura
    import revamp_outlets as ro
    task = TASK_OF[sample]
    if task == "T3":
        rc.log(f"  {sample}: headlines only, nothing to fetch")
        return
    psl = ro.load_psl()
    fr = pd.read_parquet(SAMPLES / f"{sample}.parquet").sort_values("order")
    need = SIZES.get(sample, len(fr))
    f = Fetcher()
    PAGES.mkdir(parents=True, exist_ok=True)
    usable = 0
    per_draw: dict[str, int] = {}
    quota = QUOTA_PER_DRAW.get(sample)
    counts = {"ok": 0, "dropped": 0, "antara_titled": 0, "antara_dropped": 0}
    for r in fr.to_dict("records"):
        if usable >= need:
            break
        if quota and per_draw.get(r["draw"], 0) >= quota:
            continue
        p = page_path(_key_item(r))
        rec = rc.read_json(p)
        if rec is None:
            if task == "T4":
                rec = fetch_t4(r["qid"], r.get("most_read_site"))
            elif task == "T6":
                rec = fetch_outlet(f, r["host"], psl)
            else:
                rec = fetch_article(f, r["url"], str(r["day"])[:10], psl)
            rec.update(fetched_utc=rc.utc_now(), trafilatura=trafilatura.__version__)
            rc.write_json(p, rec)
        ok = rec["status"] == "ok" or (rec["status"] == "antara" and task in ("T1", "T2", "T5")
                                       and present(r.get("title")))
        if ok:
            usable += 1
            if quota:
                per_draw[r["draw"]] = per_draw.get(r["draw"], 0) + 1
        key = ("ok" if rec["status"] == "ok" else "antara_titled" if ok else
               "antara_dropped" if rec["status"] == "antara" else "dropped")
        counts[key] += 1
    rc.write_json(CODERS / sample / "pages.json", {"sample": sample, "size": need, "usable": usable, **counts,
                                                   "finished_utc": rc.utc_now()})
    rc.log(f"  {sample}: {usable} of {need} usable; {counts}")


def sample_items(sample: str) -> list[dict]:
    """The sample's items in key order, drops replaced by the next in the same order, ready to render."""
    import pandas as pd
    fr = pd.read_parquet(SAMPLES / f"{sample}.parquet").sort_values("order")
    task = TASK_OF[sample]
    need = SIZES.get(sample, len(fr))
    out = []
    per_draw: dict[str, int] = {}
    quota = QUOTA_PER_DRAW.get(sample)
    for r in fr.to_dict("records"):
        if len(out) >= need:
            break
        if quota and per_draw.get(r["draw"], 0) >= quota:
            continue
        key_item = _key_item(r)
        it = {**r, "id": item_id(sample, key_item), "key_item": key_item}      # the frame's own id (a title id) stays
        if "id" in r:                                                           # as title_id, for joining the model
            it["title_id"] = r["id"]
        rec = rc.read_json(page_path(key_item)) or {} if task != "T3" else {}
        if task in ("T1", "T2", "T5"):
            if rec.get("status") == "ok":
                it["text"] = cut_words(rec["text"], MAX_WORDS)
            elif rec.get("status") == "antara" and present(r.get("title")):
                it["text"] = ANTARA_TEXT
            else:
                continue
            it["date"] = str(r["day"])[:10]
        elif task == "T4":
            if rec.get("status") != "ok":
                continue
            it.update({k: rec[k] for k in ("label", "description", "classes", "text")})
        elif task == "T6":
            if rec.get("status") == "antara":
                continue                              # never fetched and never audited: Antara stays Indonesian
            if rec.get("status") != "ok":
                continue
            it["pages"] = "\n\n".join(f"[{pg['url']}]\n{pg['text']}" for pg in rec["pages"])
        out.append(it)
        if quota:
            per_draw[r["draw"]] = per_draw.get(r["draw"], 0) + 1
    return out


def write_batches(sample: str) -> None:
    task = TASK_OF[sample]
    items = sample_items(sample)
    folder = CODERS / sample
    folder.mkdir(parents=True, exist_ok=True)
    rc.write_json(folder / "items.json", {"sample": sample, "task": task, "ids": [it["id"] for it in items],
                                          "key_items": [it["key_item"] for it in items]})
    for coder in ("A", "B"):
        for n, b in enumerate(batches(items, task, coder), start=1):
            (folder / f"{coder}_{n:03d}.prompt.txt").write_text(b["prompt"], encoding="utf-8")
            rc.write_json(folder / f"{coder}_{n:03d}.json", {"ids": b["ids"], "prompt_sha256": b["prompt_sha256"],
                                                             "task": task, "coder": coder})
    rc.log(f"  {sample}: {len(items)} items in {-(-len(items) // BATCH)} batches per coder")


def read_answers(sample: str, coder: str) -> None:
    folder = CODERS / sample
    good, bad = {}, []
    for meta_p in sorted(folder.glob(f"{coder}_[0-9][0-9][0-9].json")):
        meta = rc.read_json(meta_p)
        ans = meta_p.with_suffix(".answers.jsonl")
        if not ans.exists():
            continue
        g, b = check_answers(ans.read_text(encoding="utf-8"), meta["ids"], meta["task"], coder)
        good.update(g)
        bad += b
    # the one retry, in a new run, for the malformed items only
    retry = folder / f"{coder}_r001.json"
    if bad and not retry.exists():
        items = {it["id"]: it for it in sample_items(sample)}
        task = rc.read_json(folder / "items.json")["task"]
        text = "\n".join(render(task, items[i]) for i in bad if i in items)
        p = prompt(coder, text)
        (folder / f"{coder}_r001.prompt.txt").write_text(p, encoding="utf-8")
        rc.write_json(retry, {"ids": [i for i in bad if i in items], "task": task, "coder": coder,
                              "prompt_sha256": hashlib.sha256(p.encode("utf-8")).hexdigest(), "retry_of": bad})
        rc.log(f"  {sample} {coder}: {len(bad)} malformed; the retry batch is {retry.name}")
    elif retry.exists() and retry.with_suffix(".answers.jsonl").exists():
        meta = rc.read_json(retry)
        g, b = check_answers(retry.with_suffix(".answers.jsonl").read_text(encoding="utf-8"), meta["ids"],
                             meta["task"], coder)
        good.update(g)
        bad = [i for i in bad if i not in g]
    rc.write_json(folder / f"{coder}_labels.json", {"labels": good, "unlabelled": sorted(set(bad)),
                                                    "read_utc": rc.utc_now()})
    rc.log(f"  {sample} {coder}: {len(good)} labelled, {len(set(bad))} not (yet)")


def owner() -> None:
    """Spec 'The owner's 100': by key (draw owner) from the 2,700, in proportion to each sample; shown as coder A
    sees them, in a plain form, with no coder's answer."""
    groups = {"q3a": ("q3a-foreign", "q3a-domestic"), "q9v": ("q9v-nickel", "q9v-brics", "q9v-capital"),
              "q2c": ("q2c",), "sm1": ("sm1-en", "sm1-id"), "w7": ("w7",), "w8": ("w8",)}
    rows = []
    for gname, samples in groups.items():
        pool = []
        for s in samples:
            meta = rc.read_json(CODERS / s / "items.json")
            if not meta:
                raise SystemExit(f"write the batches of {s} first")
            items = {it["id"]: it for it in sample_items(s)}
            pool += [(s, k, items[i]) for i, k in zip(meta["ids"], meta["key_items"])]
        pool.sort(key=lambda x: rc.key("owner", x[1]))
        rows += [(gname, s, it) for s, _, it in pool[:OWNER[gname]]]
    folder = CODERS / "owner"
    folder.mkdir(parents=True, exist_ok=True)
    md = ["# The owner's 100", "", "Label each item by the codebook below; write your labels in owner_labels.csv.",
          "", codebook(), ""]
    for n, (gname, s, it) in enumerate(rows, start=1):
        md += [f"## {n}. Item {it['id']} ({TASK_OF[s]})", "", render(TASK_OF[s], it), ""]
    (folder / "owner_100.md").write_text("\n".join(md), encoding="utf-8")
    with open(folder / "owner_labels.csv", "w", encoding="utf-8") as fh:
        fh.write("n,id,task,label,about_indonesia\n")
        for n, (gname, s, it) in enumerate(rows, start=1):
            fh.write(f"{n},{it['id']},{TASK_OF[s]},,\n")
    rc.write_json(folder / "owner_100.json", {"items": [{"n": n, "group": gname, "sample": s, "id": it["id"]}
                                                        for n, (gname, s, it) in enumerate(rows, start=1)],
                                              "written_utc": rc.utc_now()})
    rc.log(f"  the owner's {len(rows)} items written to data/revamp/coders/owner/")


def main() -> int:
    rc.setup_log("coders", where="laptop")
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    if a[0] == "pages":
        pages(a[1])
    elif a[0] == "batches":
        write_batches(a[1])
    elif a[0] == "answers":
        read_answers(a[1], a[2])
    elif a[0] == "owner":
        owner()
    else:
        raise SystemExit(__doc__)
    return rc.OK


if __name__ == "__main__":
    rc.main_guard(main)
