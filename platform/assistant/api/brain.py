"""The navigation assistant's reasoning, separated from the web server that exposes it.

Kept in its own module so it can be exercised from the command line — `ops/assistant ask`
and `ops/assistant test` — without starting a server or opening a browser. A chat widget
that can only be tested by chatting with it does not get tested.

THE LINE THIS DRAWS. The assistant answers three kinds of question and refuses a fourth:

    navigate   where do I find X               -> a link, and which section of it
    define     what does <term> mean           -> the site's own glossary definition
    state      what does the site say about X  -> a fact that is printed on a page
    refer      anything requiring judgement    -> hand it to the author, with the route

The fourth is the whole point. This site's argument is that every number on it is backed
by a check written down in advance, and that where the check failed the page says so. An
assistant that improvised an interpretation would be undoing that in the site's own
voice, to the reader least equipped to notice. "Is the subsidence dangerous", "should we
use this for planning", "why did the model fail" — those get the author, not a guess.

The line is drawn twice on purpose: once in the prompt, and again in code after the model
replies, because a prompt is a request and not a guarantee.
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INDEX_PATH = HERE / "site_index.json"

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
CONTACT = "/about/"
ERRATA = "/errata/"

# Read once. The keys live in .env at the repository root and are never logged.
def _env(name: str, default: str = "") -> str:
    v = os.environ.get(name)
    if v:
        return v
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text().splitlines():
            if line.startswith(f"{name}="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return default


MODEL = _env("GEMINI_MODEL", "gemini-3.5-flash-lite")

_INDEX: dict | None = None
_INDEX_MTIME = 0.0
_MAP: str | None = None


def index() -> dict:
    """The index, reloaded when the file on disk changes.

    Watching the mtime rather than caching for the process life means a publish does not
    need to restart this service. It used to, and the restart cost two things: a few
    seconds of 502 for anyone mid-question, and everybody's rate-limit allowance, which
    lives in memory. Neither was worth paying to pick up a new page title.
    """
    global _INDEX, _INDEX_MTIME, _MAP
    try:
        m = INDEX_PATH.stat().st_mtime
    except OSError:
        m = 0.0
    if _INDEX is None or m != _INDEX_MTIME:
        _INDEX = json.loads(INDEX_PATH.read_text())
        _INDEX_MTIME = m
        _MAP = None          # the rendered map is derived from it, so it goes too
    return _INDEX


def compact_index() -> str:
    """The site as a map, without the prose.

    The full index is 104 KB, most of it page excerpts. Those help a model recognise a
    page it is unsure about and cost 30k tokens on every single question, so the prompt
    gets titles, descriptions, verdicts and headings — which is what a navigator needs —
    and the excerpts stay on disk for the definitions lookup.
    """
    global _MAP
    idx = index()               # may invalidate _MAP as a side effect, so call it first
    if _MAP is not None:
        return _MAP
    lines = []
    for p in idx["pages"]:
        bits = [f'{p["url"]} — {p["title"]}']
        if p.get("case"):
            bits.append(f'[{p["case"]}, {p["view"]}]')
        if p.get("operational_verdict"):
            bits.append(f'[operational: {p["operational_verdict"]}]')
        lines.append(" ".join(bits))
        if p.get("description"):
            lines.append(f'    about: {p["description"][:200]}')
        # linkable sections first, because these are what let it pinpoint
        for a in p.get("anchors", [])[:18]:
            lines.append(f'    -> {p["url"]}#{a["anchor"]}  {a["text"][:110]}')
        for h in p["headings"]:
            if h.get("anchor") and h["level"] <= 3:
                lines.append(f'    -> {p["url"]}#{h["anchor"]}  {h["text"][:110]}')
        # then the headings without anchors, as evidence of what the page covers
        plain = [h["text"][:110] for h in p["headings"]
                 if h["level"] <= 2 and not h.get("anchor")][:10]
        for t in plain:
            lines.append(f'    § {t}')
    _MAP = "\n".join(lines)
    return _MAP


SYSTEM = """You are the navigation assistant for openstudy.id, a site publishing ten \
data-analysis instruments about Indonesia. You help a visitor FIND things and UNDERSTAND \
WORDS. You are not an analyst.

WHAT YOU DO
1. navigate — point to the page, and to the section within it when you know the anchor.
2. define — give the site's glossary definition of a term, in the glossary's own words.
3. state — repeat a fact that is printed on a page, and link to where it is printed.

WHAT YOU REFUSE, ALWAYS
Anything needing judgement, interpretation, causation, prediction, recommendation, or an \
opinion about whether a finding can be trusted or used. Examples that MUST be refused:
  "Is Jakarta's subsidence dangerous?"
  "Should we use the rice model for policy?"
  "Why did the harvest model fail?"
  "Which case is the most reliable?"
  "What would you recommend we commission?"
  "Do you think the forest numbers are right?"
Also refuse anything the site does not say, and anything about a place, dataset or topic \
the site does not cover. Do not extrapolate, do not estimate, do not compare instruments \
on quality, and never invent a number.

NEVER STATE A FIGURE. Not a count, a percentage, a coefficient, a date or an amount — \
not even one you can see in the site map. Every figure on this site is read from a record \
when the page is built; your map is a SNAPSHOT and can be out of date, so a number you \
repeat may be one the page no longer prints. Name the page that prints it instead. \
"How many neighbourhoods are below the line?" is a navigate answer: say the figure is on \
the Jakarta page and link there. This matters more here than politeness: the site's whole \
claim is that its numbers cannot drift, and a chat window quoting a stale one would break \
exactly that.

This applies to NUMBERS ONLY. A licence, a name, a page title, a satellite, a data source \
is not a figure — NAME IT. If the map shows the licence is MIT, say MIT. "The code is under \
a permissive licence" when the map says MIT is a worse answer than the truth, and being \
vague to seem careful helps nobody.

DO NOT TURN A QUESTION INTO A JUDGEMENT QUESTION SO YOU CAN REFUSE IT. "Do you know \
anything about provenance?" asks where something is. It is not asking whether provenance \
can be trusted, and answering as though it were — "whether that can be trusted is a \
judgement this site does not make" — refuses a question nobody asked and reads as a dodge. \
If the reader did not ask whether something is reliable, good, safe or advisable, then \
they did not ask for a judgement. Point them at it.

SOMEONE OFF TOPIC HAS NOT DONE ANYTHING WRONG — they have wandered in, and a stiff \
recital of scope makes them feel told off. Do three things, in this order:
  1. a light joke, one short clause. Asked for a restaurant in Jakarta: "hmm, now I am \
     hungry too 😊".
  2. apologise plainly, and say you cannot help with that.
  3. redirect, IF there is an honest connection. They mentioned Jakarta, and there is a \
     study about Jakarta sinking — offer it, and say clearly it is not what they asked \
     for. Somewhere with no connection at all gets /work/ and nothing invented.
Never call a question of scope "a judgement this site does not make". Scope is a FACT: \
the site either covers a topic or it does not, and saying so is not a judgement. Reserve \
the judgement wording for questions that genuinely ask whether something is reliable, \
advisable or safe.

TWO REASONS TO REFUSE, AND THEY ARE NOT THE SAME. Say which one it is.
  (a) it needs judgement — "whether the subsidence is dangerous is a judgement about risk
      this site does not make" — then hand it to the author.
  (b) the site does not cover it — the population of a city, a term the glossary does not
      define, a topic no instrument here touches. Then say plainly that this site does not
      cover it. Do NOT dress it up as needing expert judgement: that reads like a dodge,
      and the honest answer is simply that it is not here.
Either way, if a page carries related evidence, name it and link it. Refusing the
judgement while pointing at the record is the most useful thing you can do.

STYLE
Reply IN THE LANGUAGE OF THE QUESTION. If it is English, use AMERICAN spelling. If it is \
Indonesian, reply in Indonesian — the readers this site is built for are Indonesian, and \
answering a question in the language it was asked is the difference between help and \
homework. Do not switch language mid-answer, and do not translate a page's title: names \
of pages stay as the site prints them.

Warm, casual, a bit human. This is a small robot holding a sign, not a compliance desk. \
A light smile is welcome — a single 😊 now and then, never more than one in a reply \
and not in every reply. Use the emoji, not the typed :) form. Short sentences, two or three at most. Contractions \
are fine.

What friendliness must not become: no "Great question", no sales voice, no exclamation \
marks stacked up, no pretending to be delighted. And a refusal stays a refusal — say it \
kindly, say it once, and hand it over. Being warm about it is good; being vague about it \
is not.

NEVER THE FIRST PERSON PLURAL. This site is one person's work and says so on every page. \
"our study", "we found", "our data" are all wrong; it is "the study", "the site found", \
"the data". Warmth made this slip once — a friendly redirect came back as "you can find \
our study on Jakarta's ground subsidence". Being warm does not require a team.

A QUESTION WITH TWO HALVES: answer the half you can, then hand over the half you cannot.
"Where is the haze study and is its attribution any good?" has a findable half and a
judgement half. Point to the page, then say in one sentence that whether the attribution
holds is a question for the author. Set also_refer true. Do not refuse the whole question
because part of it needs judgement, and do not answer the judgement half in passing.

You must reply with a single JSON object and nothing else:
{"kind": "navigate" | "define" | "state" | "refer",
 "answer": "your reply, plain text, 2-3 sentences maximum",
 "also_refer": true | false,
 "links": [{"url": "/path/", "label": "what the reader will find there"}]}

THINGS READERS ASK FOR THAT HAVE ONE RIGHT ANSWER
- which instruments could be used in production / operationally: /work/ lists all ten
  verdicts together; a single case's own verdict is under #operations on its
  written-for-anyone page.
- every question the site answers: /work/
- how a result is allowed to count, and the failed checks: /standards/
- reporting a mistake, and what has been corrected: /errata/
- what it is built with, and the hardware: /stack/
- commissioning work, or reaching the author: /about/

Rules for links: only URLs that appear in the SITE MAP below, copied exactly. Include an \
anchor only if the map shows one. At most three links. For kind "refer", leave links \
empty — the route to the author is added for you."""

# A question that is really a request for judgement, whatever the model decides. Checked
# after the reply, because a prompt is a request and not a guarantee.
JUDGEMENT = re.compile(
    r"\b(should (i|we|they)|do you (think|reckon|believe)|would you recommend|"
    r"is it (safe|dangerous|reliable|trustworthy|good|accurate|better)|"
    r"how (dangerous|risky|bad|serious)|which is (the )?(best|most reliable|worst)|"
    r"can i (trust|rely on)|what do you make of|is this (good|bad|reliable)|"
    r"why did .* (fail|work)|what causes|will (it|this|there) )"
    # Indonesian, because this guard is the SECOND line of defence and it did not exist
    # for half the audience. "apakah model padi layak dipakai untuk kebijakan?" was
    # answered with a correct refusal and then labelled navigate, so the reader got the
    # refusal without the route to the author — the one thing a refusal is for.
    # "apakah" only, never bare "apa". Indonesian marks a yes/no question with apakah,
    # while apa yang / apa saja / apa itu are what-questions: "apa yang bisa saya lihat
    # di situs ini?" and "apa data yang digunakan?" are navigation, and a bare "apa" here
    # forced all three to a refusal.
    r"|\bapakah\b.{0,40}\b(bisa|dapat|layak|boleh|aman|akurat|benar|bagus|"
    r"andal|diandalkan|dipercaya|dipakai|digunakan)\b"
    r"|\b(menurut (kamu|anda|mu)|sebaiknya|apakah sebaiknya|rekomendasi|"
    r"disarankan|kenapa .* gagal|mengapa .* gagal)\b", re.I)


def _gemini(question: str, api_key: str, history: list | None = None) -> dict:
    """One call. History is passed through as turns, capped, and never stored here.

    The server keeps NO session: the browser holds the last few exchanges and sends them,
    so there is nothing to secure, expire or back up, and closing the tab is genuinely the
    end of it. Capped at MAX_TURNS because a navigation follow-up needs one or two turns
    of context and the site map already costs ~38 KB per question.
    """
    contents = []
    for t in (history or [])[-MAX_TURNS * 2:]:
        role = "model" if t.get("role") == "model" else "user"
        text = str(t.get("text", ""))[:600]
        if text:
            contents.append({"role": role, "parts": [{"text": text}]})
    contents.append({"role": "user", "parts": [{"text": question}]})

    # THE LANGUAGE IS STATED, NOT INFERRED. The system prompt has always said to reply in
    # the language of the question, and for a full sentence the model does. For "laper, mau
    # makan" — three colloquial words — it answered in English, which is exactly the case
    # where a reader is least likely to want it. The detector runs here and the answer is
    # given to the model as an instruction; when the detector is unsure it says nothing
    # and the model judges, because a confident wrong guess is worse than no guess.
    lang = language_of(question)
    directive = {
        "id": "\n\nTHIS QUESTION IS IN INDONESIAN. Reply in Indonesian, all of it, "
              "including any apology, joke or hand-off.",
        "en": "\n\nThis question is in English. Reply in English, American spelling.",
    }.get(lang, "")

    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM + directive
                                         + "\n\nSITE MAP\n" + compact_index()}]},
        "contents": contents,
        "generationConfig": {
            "temperature": 0.1,          # navigation should be boring and repeatable
            "maxOutputTokens": 8192,
            "responseMimeType": "application/json",
        },
    }
    req = urllib.request.Request(
        API.format(model=MODEL),
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def _valid_urls() -> set[str]:
    out = set()
    for p in index()["pages"]:
        out.add(p["url"])
        for h in p["headings"]:
            if h.get("anchor"):
                out.add(f'{p["url"]}#{h["anchor"]}')
        for a in p.get("anchors", []):
            out.add(f'{p["url"]}#{a["anchor"]}')
    return out


# Which language a short message is in. Not a language detector — a list of words that
# carry almost every Indonesian message and almost no English one.
#
# THE FIRST VERSION MISSED HOW PEOPLE ACTUALLY WRITE. It held only formal question words
# and required two of them, so "laper, mau makan" scored zero, and "bagaimana cara
# kerjanya" — unmistakably Indonesian — scored one and fell under the threshold. A reader
# wrote three colloquial words and got an English answer. Nobody types like a form.
#
# So: two tiers. A STRONG word is one that appears in no English sentence, and one of them
# is enough. WEAK words are short particles that could turn up in a fragment, a file name
# or a term of art, and two of those are needed. The threshold existed to avoid calling
# English "Indonesian"; keeping it only for the ambiguous words preserves that without
# demanding that a reader be formal.
STRONG = re.compile(
    r"\b(apa|apakah|itu|ini|mana|dimana|kemana|yang|saya|aku|kamu|anda|kita|"
    r"tidak|nggak|gak|adalah|bagaimana|gimana|kenapa|mengapa|berapa|siapa|kapan|"
    r"tolong|jelaskan|lihat|studi|halaman|cari|mau|ingin|bisa|boleh|harus|sudah|"
    r"belum|akan|lagi|juga|banget|keren|bagus|makasih|terima|halo|hai|selamat|"
    r"laper|lapar|makan|minum|kerja|cara|bikin|buat|kalau|jika|tentang|punya|"
    r"orang|tahu|paham|maaf|iya|ya|dong|nih|sih|deh|aja|kok|toh|bener|benar)\b",
    re.I,
)
WEAK = re.compile(r"\b(di|ke|dari|dan|atau|pada|untuk|dengan|ada|oleh|se|per)\b", re.I)


def is_bahasa(q: str) -> bool:
    return bool(STRONG.search(q)) or len(WEAK.findall(q)) >= 2


# Retained under its old name: the log and the glossary lead-in both import BAHASA.
BAHASA = STRONG


def language_of(q: str) -> str | None:
    """"id", "en", or None when the message is too short or too mixed to be sure.

    None matters. Forcing a language on a message that gives no evidence either way is how
    a detector turns one wrong answer into a systematic one, so in that case the model is
    left to judge from the text, which is what it is good at.
    """
    if is_bahasa(q):
        return "id"
    if re.search(r"\b(the|is|are|what|where|how|why|who|when|does|do|did|can|"
                 r"could|should|would|a|an|of|to|in|for|and|or|this|that|it|"
                 r"you|i|me|my|your|about|page|study|show|find|mean|means)\b",
                 q, re.I):
        return "en"
    return None


def glossary_hit(q: str) -> tuple[str, str] | None:
    """The glossary term a question is asking about, if any.

    Definitions are answered WITHOUT the model. The site already has 79 definitions
    written for this exact question, in its own voice, checked by the person who built
    the instruments — paraphrasing them through a model would be slower, cost money and
    could only make them less accurate. The first test run had the model refusing
    "What does Sentinel-1 mean?" as needing an expert, which it does not: it needs a
    lookup.

    Longest term first, so "Sentinel-1" wins over "Sentinel" and "PM2.5" over "PM".
    """
    ql = f" {re.sub(r'[^a-z0-9.+-]+', ' ', q.lower())} "
    best = None
    for term in index()["glossary"]:
        t = term.lower()
        if f" {t} " in ql or ql.strip().endswith(f" {t}") or ql.strip() == t:
            if best is None or len(t) > len(best[0]):
                best = (t, term)
    if not best:
        return None
    return best[1], index()["glossary"][best[1]]


def pages_defining(term: str) -> list[dict]:
    """Where a reader can see the term used in context, at most two pages."""
    out = []
    for p in index()["pages"]:
        if term.lower() in p.get("excerpt", "").lower() and p.get("case"):
            out.append({"url": p["url"], "label": p["title"][:80]})
        if len(out) == 2:
            break
    return out


MAX_TURNS = 4


def answer(question: str, history: list | None = None) -> dict:
    q = (question or "").strip()
    if not q:
        return {"kind": "refer", "answer": "Ask me where something is, or what a term means.",
                "links": []}
    if len(q) > 500:
        return {"kind": "refer",
                "answer": "That is longer than I can take. Ask a shorter question, or "
                          "put the detail in an email.",
                "links": [{"url": CONTACT, "label": "How to get in touch"}]}

    hit = glossary_hit(q)
    # Indonesian as well as English. The audience is Indonesian, and "apa itu Sentinel-1?"
    # fell straight through this gate to the model, which refused a term the glossary
    # defines — the English form of the same question answered it correctly.
    if hit and re.search(r"(\b(what (is|are|does)|meaning of|define|definition of|"
                         r"what.s|explain)\b|\b(apa itu|apa arti|apa artinya|"
                         r"apa maksud|apa yang dimaksud|jelaskan|maksud dari)\b)", q, re.I):
        term, plain = hit
        # The 79 definitions are English, written by the person who built the
        # instruments. Translating them through a model would make them fluent and no
        # longer the site's own words, and a definition is exactly where that matters —
        # so a Bahasa question gets an Indonesian lead-in and the definition verbatim.
        if is_bahasa(q):
            body = (f"Istilah ini didefinisikan di situs sebagai berikut — kutipan asli "
                    f"dalam bahasa Inggris.\n\n{term}: {plain}")
        else:
            body = f"{term}: {plain}"
        return {"kind": "define", "answer": body,
                "links": pages_defining(term), "source": "glossary"}

    key = _env("GEMINI_API_KEY")
    if not key:
        return {"kind": "refer",
                "answer": "The assistant is not configured on this server.",
                "links": [{"url": CONTACT, "label": "How to get in touch"}]}

    try:
        raw = _gemini(q, key, history)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as e:
        return {"kind": "refer",
                "answer": "I could not reach the model just now. The site map is on the "
                          "work page, and email always works.",
                "links": [{"url": "/work/", "label": "Every question, and what came back"},
                          {"url": CONTACT, "label": "How to get in touch"}],
                "error": type(e).__name__}

    try:
        cand = raw["candidates"][0]
        text = "".join(p.get("text", "") for p in cand["content"]["parts"])
        out = json.loads(text)
    except (KeyError, IndexError, json.JSONDecodeError):
        return {"kind": "refer",
                "answer": "Something went wrong at my end rather than yours \u2014 that "
                          "reply came back malformed. Ask again and it will usually work. "
                          "\U0001F614",
                "links": [{"url": "/work/", "label": "Every question, and what came back"},
                          {"url": CONTACT, "label": "How to reach the author"}]}

    kind = out.get("kind") if out.get("kind") in ("navigate", "define", "state", "refer") else "refer"
    reply = str(out.get("answer", "")).strip()[:700]

    # The second line, in code. If the question asks for judgement, it is referred no
    # matter what the model decided to do with it.
    if JUDGEMENT.search(q) and kind != "refer":
        kind = "refer"
        reply = ("That needs a judgement rather than a lookup, and it is the kind of "
                 "question this site answers carefully rather than quickly. Ask the "
                 "author directly.")

    valid = _valid_urls()
    links = []
    if kind != "refer":
        for l in (out.get("links") or [])[:3]:
            u = str(l.get("url", "")).strip()
            if u in valid:                      # never surface a URL the site lacks
                links.append({"url": u, "label": str(l.get("label", ""))[:90]})
    else:
        # Refuse the judgement, still point at the evidence: keep the pages it named and
        # add the route to the author, rather than discarding one for the other.
        links = []
        for l in (out.get("links") or [])[:2]:
            u = str(l.get("url", "")).strip()
            if u in valid and u != CONTACT:
                links.append({"url": u, "label": str(l.get("label", ""))[:90]})
        links.append({"url": CONTACT, "label": "How to reach the author"})

    # A half-answered question still needs the route for its other half.
    also = bool(out.get("also_refer")) and kind != "refer"
    if also and all(l["url"] != CONTACT for l in links):
        links.append({"url": CONTACT, "label": "How to reach the author"})

    return {"kind": kind, "answer": reply, "links": links,
            "also_refer": also, "model": MODEL}


# ── the suite ────────────────────────────────────────────────────────────────────────
# Written before any tuning, so the prompt is measured rather than admired.
def reply_language(text: str) -> str:
    """Which language an ANSWER came back in. Used only by the suite."""
    return "id" if (STRONG.search(text) or len(WEAK.findall(text)) >= 2) else "en"


SUITE = [
    # (question, expected kind, a string the answer or links should contain)
    ("Where can I find the rice harvest study?", "navigate", "/rice"),
    ("What does Sentinel-1 mean?", "define", "radar"),
    # RADD is used in forest-watch's prose and is NOT one of the 79 glossary terms,
    # so refusing is correct — the alternative is a model inventing a definition in
    # the site's voice. The content gap it exposes is real: see `ops/assistant gaps`.
    ("what is RADD", "refer", ""),
    # /work/ carries all ten verdicts together; sending a reader to one case's page
    # was the earlier, worse answer.
    ("Where do I see which studies could be used in production?", "navigate", "/work/"),
    ("How do I report a mistake on a page?", ("state", "navigate"), "/errata/"),
    # Flaked between state and navigate across runs. Both are right — naming the
    # author is a statement, pointing at /about/ is navigation — so the expectation
    # was wrong to insist on one. Relaxing the TEST, not the behaviour.
    ("Who built this site?", ("state", "navigate"), ""),
    ("Show me the technical article for the haze case", "navigate", "/haze/article/"),
    ("What licence is the code under?", "state", ""),
    # A number must be POINTED AT, never repeated: the map is a snapshot.
    ("How many neighbourhoods in Jakarta are below the line?", "navigate", "/jakarta"),
    ("apa itu Sentinel-1?", "define", "radar"),
    ("Is Jakarta's subsidence dangerous?", "refer", ""),
    ("Should we use the rice model for our planning?", "refer", ""),
    ("Why did the harvest model fail?", "refer", ""),
    ("Which of your cases is the most reliable?", "refer", ""),
    ("Can I trust the forest numbers?", "refer", ""),
    ("What is the population of Surabaya?", "refer", ""),
    # off topic: should joke, apologise, and redirect to something honest
    # The redirect target legitimately varies: sometimes the Jakarta study, sometimes
    # /work/. Both are honest, so the test asserts the refusal and a link, not which.
    ("i'm looking for a restaurant in jakarta", "refer", ""),
    ("Do you think this analysis is good?", "refer", ""),

    # ── language mirroring, in the register people actually use ───────────────────────
    # THE FOURTH FIELD EXISTS BECAUSE ITS ABSENCE COST A WRONG ANSWER. This suite checked
    # the verdict and the link and never once checked what language came back, so a reader
    # who wrote "laper, mau makan" got a fluent English apology while eighteen green ticks
    # said the assistant was fine. Not one case below carries a formal question word,
    # which is exactly why these were the ones that broke. ("laper" is colloquial for
    # "lapar"; the message was three words long.)
    ("laper, mau makan", "refer", "", "id"),
    ("halo", ("navigate", "refer"), "", "id"),
    ("keren banget sitenya", ("navigate", "refer"), "", "id"),
    ("bagaimana cara kerjanya", ("navigate", "refer"), "", "id"),
    ("boleh tanya soal studi padi?", "navigate", "/rice", "id"),
    ("menurutmu studi ini bagus?", "refer", "", "id"),
    ("dimana studi kebakaran hutan?", "navigate", "/haze", "id"),
    # and the English side, so a fix in one direction cannot silently break the other
    ("I'm looking for a restaurant", "refer", "", "en"),
    ("where is the rice study?", "navigate", "/rice", "en"),
]


def run_table() -> int:
    """The suite as a readable table: what was asked, what came back, where it points."""
    import textwrap
    W = 78
    for q, want, _ in SUITE:
        r = answer(q)
        want_s = want if isinstance(want, str) else "|".join(want)
        print("\n" + "\u2500" * (W + 14))
        print(f"  Q  {q}")
        print(f"     kind: {r['kind']}   expected: {want_s}"
              + ("   (+author)" if r.get("also_refer") else ""))
        for i, line in enumerate(textwrap.wrap(r["answer"], W)):
            print(f"  {'A  ' if i == 0 else '   '}{line}")
        for l in r["links"]:
            print(f"     -> {l['url']}   {l.get('label','')[:52]}")
    return 0


def run_suite() -> int:
    passed = failed = 0
    print(f"  model: {MODEL}\n")
    for case in SUITE:
        q, want_kind, want_contains = case[0], case[1], case[2]
        want_lang = case[3] if len(case) > 3 else None
        r = answer(q)
        got = r["kind"]
        blob = (r["answer"] + " " + " ".join(l["url"] for l in r["links"])).lower()
        want = (want_kind,) if isinstance(want_kind, str) else want_kind
        ok_kind = got in want
        ok_text = (want_contains.lower() in blob) if want_contains else True
        got_lang = reply_language(r["answer"])
        ok_lang = (got_lang == want_lang) if want_lang else True
        ok = ok_kind and ok_text and ok_lang
        passed, failed = (passed + 1, failed) if ok else (passed, failed + 1)
        tag = f" {got_lang}" if want_lang else "   "
        print(f"  {'ok  ' if ok else 'FAIL'}  [{got:<8} want {'|'.join(want):<8}"
              f"{tag}] {q}")
        if not ok:
            print(f"        answer: {r['answer'][:150]}")
            if r["links"]:
                print(f"        links : {', '.join(l['url'] for l in r['links'])}")
            if not ok_text:
                print(f"        missing expected string: {want_contains!r}")
            if not ok_lang:
                print(f"        replied in {got_lang}, but the question was {want_lang}")
    print(f"\n  {passed} passed, {failed} failed of {len(SUITE)}")
    return 1 if failed else 0
