"""The navigation assistant's HTTP surface. All the thinking is in brain.py.

Deliberately thin: one endpoint, no session, no history, no database. A visitor asking
where the rice case is does not need a conversation, and every stateful thing added here
would be a thing to secure, back up and reason about for no gain to the reader.

    POST /assistant/api/ask   {"q": "where is the rice study?"}
                           -> {"kind": "...", "answer": "...", "links": [...]}
    GET  /assistant/api/health

Served on 127.0.0.1 and reached through nginx at /assistant/api/, the same arrangement
the knowledge API already uses on 4330 — so the browser never sees the model key and the
page stays a static file.

RATE LIMITING IS NOT OPTIONAL HERE. This endpoint spends money on someone else's behalf:
each question sends a ~38 KB site map to Gemini. An open proxy to a paid model on a
public site is a bill waiting to happen, so there is a per-IP allowance and a daily cap,
both in memory, both deliberately crude. Crude and present beats sophisticated and
planned.
"""

from __future__ import annotations

import collections
import json
import os
import secrets
import sys
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brain  # noqa: E402
import qlog
import spend  # noqa: E402
import traffic  # noqa: E402

# Twenty questions per visitor, on a ROLLING 24 hours rather than a calendar day: a
# calendar reset means someone arriving at 23:50 gets twenty questions and then twenty
# more ten minutes later, and someone arriving at 00:05 waits almost a full day. Rolling
# is what the meter can honestly describe as "resets in about N hours".
# WHAT THE ALLOWANCE IS FOR, AFTER BEING REDEFINED. Five ANSWERS FROM CLAUDE per visitor
# per rolling day. Not five questions: definitions come from the glossary and lookups from
# the router, both free and both unmetered, so a reader can use the assistant all day and
# only spend the allowance when they ask something that needs an article read to them.
#
# Five rather than twenty because the unit changed. Twenty questions of which most were
# free is roughly five paid ones, so this is the same money with an honest label — and the
# label is what the reader sees, so it had better describe what is actually scarce.
#
# THE DEFAULT IS THE READER'S CEILING; THE ENV VAR IS THE MACHINE'S. There is no separate
# author allowance — ASSISTANT_DEV_PER_DAY looks like one and is read by nothing — so
# raising this raises it for whoever asks, author included. The server runs 20 while plain
# mode is being evaluated on low traffic (2026-09-05); the paid tier is still off for the
# public, so 20 currently describes the author's own experimenting.
CLAUDE_PER_DAY = int(os.environ.get("ASSISTANT_CLAUDE_PER_DAY", "5") or 5)
WINDOW = 24 * 3600

# The free path is unmetered but not unbounded: the router parses, scores and ranks on
# every call. This is an abuse ceiling, deliberately far above any real reading session,
# and it is not the meter the reader is shown.
FREE_PER_DAY = int(os.environ.get("ASSISTANT_FREE_PER_DAY", "200") or 200)

# A backstop on the whole service, not something a visitor should ever meet. It exists
# because this endpoint spends money on someone else's behalf.
PER_DAY_TOTAL = 1500

# Said by the rate limiter, not the model, so the wording cannot drift and cannot be
# talked around. Apologetic because the reader has done nothing wrong: they used a thing
# that was offered to them.
# Said by the rate limiter, not the model, so the wording cannot drift and cannot be
# talked around. Apologetic because the reader has done nothing wrong: they used a thing
# that was offered to them.
#
# IN BOTH LANGUAGES, because the English-only version was found by asking the live
# assistant "apakah ini sudah peer review?" after the cap had been reached — an Indonesian
# question answered with an English apology, which is the exact fault that had just been
# fixed everywhere the MODEL writes. It was still here because this string never goes near
# the model, so no prompt rule and no suite case could reach it.
# REWRITTEN WHEN THE ALLOWANCE CHANGED MEANING. It used to say "that is my twenty
# questions for today", which was true when every question was metered. Now only the
# explaining is: lookups and definitions still work when this fires, and a message that
# says otherwise sends the reader away from an assistant that could still have helped
# them. The old wording would have been the most expensive kind of stale string \u2014 correct
# grammar, wrong facts, and no test could tell.
# WHEN THE MONTH'S MONEY IS GONE. Said only to a reader who actually lost something — a
# question that would have had a long answer — because apologising for a reduced service to
# someone who asked "where is the rice study?" and got a perfect answer is noise. Same shape
# as the daily message below: what is gone, when it comes back, and what still works.
# THE DAILY CAP HAD NO SENTENCE, only a bar. The monthly ceiling has had an apology in the
# answer itself since the day it was written; the per-visitor daily cap had a meter and
# nothing else, so the twentieth question and the twenty-first came back looking the same,
# one written by a model and one by a router, with no line saying which. A reader — the
# author included — reasonably read the second as the assistant getting worse.
#
# NOT A POPUP, DELIBERATELY. A modal interrupts to deliver news the reader cannot act on,
# and it lands after the answer they asked for, stealing the moment they were about to
# read it. The sentence goes where the answer goes.
# WHEN THE MODE IS THE PRODUCT, THE FALLBACK IS NOT A SERVICE. The field stays open at
# zero in ladder mode, and that was right: running out of long answers there still left a
# working router, a glossary and a site map, and disabling the box hid a service that was
# still there. In plain mode there is no second service. Every answer comes from the model
# and the ladder exists only as a safety net for a failed call, so the twenty-first
# question would be answered in a different voice, at a different length, by a different
# system — and calling that "the assistant" is the thing that reads as a fault. So plain
# mode stops, apologises, and says when it is back. (Decision: 2026-09-05.)
EXHAUSTED_MSG = {
    "en": ("I am out of answers for today \U0001F614 — they reset {when}. Email always "
           "works, and every page is still here to read."),
    "id": ("Jawaban saya sudah habis untuk hari ini \U0001F614 — kembali {when}. Email "
           "selalu bisa, dan semua halaman tetap ada untuk dibaca."),
}

QUOTA_MSG = {
    "en": ("That is my last long answer for today \U0001F614 — this one is the short "
           "version, from the site index rather than a read of the page. Long answers "
           "come back {when}. Looking things up and explaining terms still work now."),
    "id": ("Jawaban panjang saya sudah habis untuk hari ini \U0001F614 — yang ini versi "
           "ringkas, dari indeks situs, bukan dari membaca halamannya. Jawaban panjang "
           "kembali {when}. Mencari halaman dan menjelaskan istilah tetap bisa sekarang."),
}


def _when(sec: int | float | None, lang: str) -> str:
    """The reset, in the reader's language. The server knows the clock; the browser does not."""
    s = int(sec or 0)
    if s <= 0:
        return "shortly" if lang != "id" else "sebentar lagi"
    h = round(s / 3600)
    if h < 1:
        m = max(1, round(s / 60))
        return (f"in about {m} minutes" if lang != "id" else f"sekitar {m} menit lagi")
    if h == 1:
        return "in about an hour" if lang != "id" else "sekitar satu jam lagi"
    return (f"in about {h} hours" if lang != "id" else f"sekitar {h} jam lagi")


BUDGET_MSG = {
    "en": ("I am sorry \u2014 the site's budget for long answers is used up for this month "
           "\U0001F614, and it starts again on the first. I can still find you a page or "
           "tell you what a term means, and email always works."),
    "id": ("Maaf \u2014 anggaran situs ini untuk jawaban panjang sudah habis bulan ini "
           "\U0001F614, dan mulai lagi tanggal satu. Saya masih bisa mencarikan halaman "
           "atau menjelaskan arti istilah, dan email selalu bisa."),
}


LIMIT_MSG = {
    "en": ("I am sorry \u2014 that is the five long answers I can give today "
           "\U0001F614, and they come back {reset}. I can still find you a page or tell "
           "you what a term means, and email always works."),
    "id": ("Maaf \u2014 lima jawaban panjang saya untuk hari ini sudah habis "
           "\U0001F614, dan kuotanya kembali {reset}. Saya masih bisa mencarikan "
           "halaman atau menjelaskan arti istilah, dan email selalu bisa."),
}

# Said only when even the free path is exhausted, which a real reader should never see.
FLOOD_MSG = {
    "en": ("That is a great many questions in one day. Give it a few hours \u2014 every "
           "page is still where it was."),
    "id": ("Itu sangat banyak pertanyaan dalam satu hari. Coba beberapa jam lagi "
           "\u2014 semua halaman tetap di tempatnya."),
}


def _human(seconds: int, lang: str = "en") -> str:
    if lang == "id":
        if seconds <= 90:
            return "sebentar lagi"
        mins = round(seconds / 60)
        if mins < 60:
            return f"sekitar {mins} menit lagi"
        hours = round(seconds / 3600)
        return "sekitar satu jam lagi" if hours <= 1 else f"sekitar {hours} jam lagi"
    if seconds <= 90:
        return "in a moment"
    mins = round(seconds / 60)
    if mins < 60:
        return f"in about {mins} minutes"
    hours = round(seconds / 3600)
    if hours <= 1:
        return "in about an hour"
    return f"in about {hours} hours"

# Two counters, two meanings: _hits is the abuse ceiling on everything, and
# _claude_hits is the allowance the reader is actually shown.
_hits: dict[str, collections.deque] = collections.defaultdict(collections.deque)
_claude_hits: dict[str, collections.deque] = collections.defaultdict(collections.deque)
_day = {"stamp": time.strftime("%Y-%m-%d"), "n": 0}

app = FastAPI(title="openstudy-assistant", docs_url=None, redoc_url=None)

class Turn(BaseModel):
    role: str = Field(default="user", max_length=8)
    # 4000, NOT 600, AND THE 600 WAS A SILENT KILL SWITCH ON EVERY CONVERSATION.
    #
    # The widget keeps the thread in the browser and sends the last few turns back with
    # each question — including its own previous answers, in full. A reader-mode answer
    # runs to one or two thousand characters, so the moment one arrived, EVERY subsequent
    # question was rejected 422 by validation before reaching a single line of routing.
    # The widget renders `d.answer || "No answer came back."`, and a 422 body is valid
    # JSON with no answer field, so the reader saw that flat sentence and no reason for it.
    #
    # The cap was never meant as a rejection. brain.py already truncates each turn to 600
    # characters when it builds the prompt — that is the real limit, applied where it
    # belongs. This is only a ceiling against an absurd payload, and it is above anything
    # the widget can produce.
    text: str = Field(default="", max_length=4000)


class Ask(BaseModel):
    q: str = Field(default="", max_length=500)
    # The thread lives in the browser and arrives with each question, so this stays
    # stateless. Capped here as well as there: a client is not to be trusted about size.
    history: list[Turn] = Field(default_factory=list, max_length=16)
    # WHICH PAGE THE QUESTION WAS ASKED FROM. Reader mode has existed in brain.py for some
    # time and had never once run, because this field did not exist and the endpoint called
    # brain.answer(q, history) with no path: case_of(None) returned None on every request,
    # so the branch that reads the technical article was unreachable in production while
    # passing its tests locally. A feature is not deployed until something sends it input.
    path: str = Field(default="", max_length=200)
    # WHAT THE READER CAN SEE: the page's own account of its screen, and the words in the
    # window. Page text, not the reader's; brain.view_block() trims it to 3,000 characters.
    view: str = Field(default="", max_length=6000)


# ── the author's own key ─────────────────────────────────────────────────────────────
# WHY THIS GATE EXISTS. A Claude subscription is licensed for interactive use by the person
# holding it, not as a backend serving a website's anonymous visitors. The author wants
# Opus-quality answers on their own site while they evaluate it; that is fine, and it stays
# fine only while the visitors are still being served by the free path. So the better model
# is bound to a key rather than to the endpoint.
#
# It is a cookie and not a header because the point is to use the site normally — open a
# case page, ask the widget a question, judge the answer in place. Set once, then invisible.
DEV_COOKIE = "os_author"


# ── who may spend, and on whose money ────────────────────────────────────────────────
#
# WHY THIS IS A SWITCH AND NOT A CODE CHANGE. Opening long answers to readers is the
# decision that turns this site from free to metered, and it is reversible in one line
# only if the decision lives in one line. Off by default: a key appearing in .env is not
# consent to spend it on strangers.
#
# It CANNOT reach the author's Claude subscription, whatever this is set to — a
# subscription is licensed for interactive use by its holder, not as a backend for
# anonymous visitors, and brain.claude_route(author=False) refuses claude_cli by
# construction. A reader served by this switch is served by the API, billed to
# ANTHROPIC_API_KEY, or not at all. With no key configured the route returns None and
# every reader stays on the free tier, which is why this can be switched on before the
# key arrives without anything changing.
#
# THREE THINGS STAND BETWEEN THIS AND A SURPRISE INVOICE, and none of them is this switch:
#   * ASSISTANT_CLAUDE_PER_DAY — long answers per visitor per rolling day (5, server 20)
#   * PER_DAY_TOTAL            — the whole-service backstop
#   * spend.py                 — the Rp 500,000/month ceiling, on disk, with an apology
# At roughly Rp 80-100 a cached answer, that ceiling is about 5,000 answers a month, so
# it binds long before the daily caps do.
def _public_claude() -> bool:
    return (os.environ.get("ASSISTANT_PUBLIC_CLAUDE") or "").strip().lower() in (
        "1", "on", "yes", "true")


def _may_spend(author: bool) -> bool:
    """Is this requester allowed a paid answer at all? Identity, not budget."""
    return author or _public_claude()


def _book(author: bool, out: dict) -> None:
    """Write a delivered answer's cost to the monthly ledger, if it cost money.

    ONLY THE API ROUTE SPENDS. The CLI reports what the same answer would have cost through
    the API, but it ran on the author's subscription, and booking it let the author's own
    testing close the readers' box for money nobody spent. BOTH ENDPOINTS CALL THIS: the
    widget asks through /stream, which used to book nothing, so the ceiling never saw a
    widget answer — harmless while readers were on the subscription, and an uncapped bill
    from the day they moved to the key.
    """
    if brain.route_name(author) == "claude_api":
        spend.add(out.get("cost_usd"))


def _is_author(request: Request) -> bool:
    """Does this request carry the author's key? CONSUMES NOTHING.

    Deliberately free of side effects. An earlier version of the gate spent a unit of
    the daily budget the moment it recognised the cookie, which meant the meter could not
    call it without charging for a page view, and the two endpoints ended up reporting
    different numbers for the same person. Recognition and billing are separate now:
    this identifies, and the counter is appended to only when Claude has answered.
    """
    want = (os.environ.get("ASSISTANT_DEV_KEY") or "").strip()
    if len(want) < 16:
        # An empty or trivially short key would make every visitor the author. Refusing to
        # honour one is safer than trusting that .env was filled in.
        return False
    got = (request.cookies.get(DEV_COOKIE) or "").strip()
    return bool(got) and secrets.compare_digest(got, want)


def _roll(dq, now: float) -> None:
    """Drop timestamps older than the rolling window."""
    while dq and now - dq[0] > WINDOW:
        dq.popleft()


def _claude_used(ip: str) -> tuple[int, int]:
    """Claude answers this caller has had, and seconds until the oldest expires.

    CONSUMES NOTHING, which is why it can be called from the meter as well as from the
    request path. The counter it reads is appended to only after a Claude answer is
    actually delivered.
    """
    now = time.time()
    q = _claude_hits[ip]
    _roll(q, now)
    reset_in = int(WINDOW - (now - q[0])) if q else 0
    return len(q), reset_in


def _allow_free(ip: str, lang: str = "en") -> tuple[bool, str]:
    """The abuse ceiling on the unmetered path. Consumes one unit."""
    now = time.time()
    q = _hits[ip]
    _roll(q, now)
    if len(q) >= FREE_PER_DAY:
        return False, FLOOD_MSG.get(lang, FLOOD_MSG["en"])
    q.append(now)
    return True, ""


def _claude_allowed(ip: str, lang: str = "en") -> tuple[bool, str]:
    """May this caller have another Claude answer? Consumes nothing.

    Replaces _allow(), which counted requests and read a _quota() that no longer exists.
    The daily service-wide backstop stays: it is not there to ration a reader, it is there
    because a loop somewhere should not be able to spend a whole day's usage overnight.
    """
    today = time.strftime("%Y-%m-%d")
    if _day["stamp"] != today:
        _day.update(stamp=today, n=0)
    msg = LIMIT_MSG.get(lang, LIMIT_MSG["en"])
    if _day["n"] >= PER_DAY_TOTAL:
        tomorrow = "besok" if lang == "id" else "tomorrow"
        return False, msg.format(reset=tomorrow)
    used, reset_in = _claude_used(ip)
    if used >= CLAUDE_PER_DAY:
        return False, msg.format(reset=_human(reset_in, lang))
    return True, ""


def _client_ip(request: Request) -> str:
    """The address the daily allowance is counted against: the LAST X-Forwarded-For entry.

    nginx forwards with `proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for`, which
    APPENDS the address it actually saw to whatever header the client sent. The first entry is
    therefore whatever the client chose to write, and reading it let anyone reset their
    allowance by sending a different header with each question: the per-visitor cap held only
    for visitors who did not try. The last entry is the one nginx added. (Found 20 November 2026
    by reading the site's nginx config; nothing was sent to test it.) With no proxy in front,
    as on a laptop, the socket's own address is used.
    """
    fwd = request.headers.get("x-forwarded-for", "")
    last = fwd.split(",")[-1].strip() if fwd else ""
    return last or (request.client.host if request.client else "?")


@app.get("/assistant/api/health")
def health() -> dict:
    idx = brain.index()
    # "model" is the model that answers visitors (the API route). It used to print brain.MODEL, the
    # Gemini model of a tier that has been off since November, which read as if Gemini answered.
    return {"ok": True, "pages": len(idx["pages"]), "glossary": len(idx["glossary"]),
            "model": brain.claude_api.model_id(), "answered_today": _day["n"], "budget": spend.state()}


@app.post("/assistant/api/ask")
async def ask(body: Ask, request: Request) -> JSONResponse:
    # Behind nginx, so the real client is in X-Forwarded-For. Used for the rolling
    # allowance and for nothing else: it is never logged, never stored beyond the
    # in-memory deque of timestamps, and never leaves this function.
    ip = _client_ip(request)
    lang = "id" if brain.is_bahasa(body.q) else "en"

    # THE ALLOWANCE COUNTS WHAT COSTS SOMETHING, AND NOTHING ELSE.
    #
    # It used to count requests. Every one of them: _dev() incremented the author's budget
    # the moment the cookie was recognised, before anything had been decided, so asking
    # "what is peat?" — answered by the glossary, in the site's own words, at zero cost —
    # spent a unit of the same budget as a 17,000-token article question. A meter that
    # charges for free answers is not measuring the thing it is there to protect.
    #
    # So the counter is consulted BEFORE the question is planned (to decide whether the
    # expensive tier may be offered at all) and incremented AFTER it is answered (only if
    # the expensive tier actually answered it). Lookups and definitions are unmetered.
    author = _is_author(request)
    used, reset_in = _claude_used(ip)
    remaining = max(0, CLAUDE_PER_DAY - used)
    # ...AND THERE HAS TO BE SOMETHING TO SPEND IT ON. Entitlement and tier config are
    # not enough: with ASSISTANT_PUBLIC_CLAUDE=on and ANTHROPIC_API_KEY empty, both are
    # true and claude_route() still returns None, so every answer comes from the free
    # ladder while the widget shows a reader "5 long answers today". The comment on
    # /quota below already says a meter only makes sense to someone who can spend it;
    # this makes that true of capability as well as permission.
    metered = (_may_spend(author) and "claude" in brain.tiers()
               and brain.claude_route(author) is not None)
    meter = ({"metered": True, "remaining": remaining, "limit": CLAUDE_PER_DAY,
              "reset_in": reset_in} if metered else {"metered": False})

    # A LOOSE CAP ON THE FREE PATH TOO, which is not the meter the reader sees. Unmetered
    # does not mean unlimited: the router still parses, scores and ranks on every call, and
    # an endpoint with no ceiling at all is a compute proxy for whoever finds it.
    ok, why = _allow_free(ip, lang)
    if not ok:
        labels = ({"work": "Setiap pertanyaan, dan hasilnya",
                   "about": "Cara menghubungi penulis"} if lang == "id"
                  else {"work": "Every question, and what came back",
                        "about": "How to reach the author"})
        blocked = {"kind": "refer", "answer": why, "limited": True, **meter,
                   "links": [{"url": "/work/", "label": labels["work"]},
                             {"url": "/about/", "label": labels["about"]}]}
        # logged too: a visitor hitting the cap is a fact about the cap, not about them
        # (qlog.py explains what is kept and what is deliberately not — never the IP above)
        qlog.write(body.q, blocked, 0, True, lang, page=body.path)
        return JSONResponse(blocked, status_code=429)
    # PLAIN MODE, NOTHING LEFT TO SPEND: refuse rather than degrade. Only when plain mode
    # would otherwise have answered — a caller who was never going to get a model answer
    # (no entitlement, no route) is on the ladder by design and keeps it.
    if (brain.answer_mode() == "plain" and _may_spend(author)
            and brain.claude_route(author) is not None
            and (remaining <= 0 or spend.over())):
        which = EXHAUSTED_MSG if not spend.over() else BUDGET_MSG
        msg = (which.get(lang, which["en"]).format(when=_when(reset_in, lang))
               if not spend.over() else which.get(lang, which["en"]))
        done = {"kind": "refer", "answer": msg, "exhausted": True, "limited": True,
                "closed": True, "tier": "none", "mode": "plain",
                "message": (EXHAUSTED_MSG["en"].format(when=_when(reset_in, "en"))
                            if not spend.over() else BUDGET_MSG["en"]),
                "message_id": (EXHAUSTED_MSG["id"].format(when=_when(reset_in, "id"))
                               if not spend.over() else BUDGET_MSG["id"]),
                # NOT labels[...]: that dict is built inside the abuse-ceiling branch
                # above, which returns, so it is not in scope here. This path would have
                # raised NameError the first time a reader actually hit the cap.
                "links": [{"url": brain.CONTACT,
                           "label": "Kirim email" if lang == "id" else "Email"}], **meter}
        qlog.write(body.q, done, 0, True, lang, page=body.path)
        return JSONResponse(done, status_code=429)

    t0 = time.monotonic()
    # OFF THE EVENT LOOP. brain.answer is synchronous: it makes a blocking HTTP call to
    # Gemini and, for the author, waits on a `claude -p` subprocess that took 30 seconds on
    # a 17,000-token article prompt. Awaiting it directly in an async endpoint blocks the
    # single event loop, which would have frozen /assistant/api/quota, the traffic snapshot
    # and every other visitor's question for the whole of that half-minute.
    #
    # allow_claude is the author's key AND budget together. When the budget is gone the
    # ladder degrades rather than stopping: plan() sees no accurate tier available, and
    # lookups and definitions carry on working while explanations do not. That is a better
    # end to the day than a widget that refuses everything.
    # AUTHOR HAS TO TRAVEL WITH THE REQUEST, not just gate it. This call passed four
    # positional arguments and let author default to False inside brain.answer, so the
    # author's own questions on /ask were routed to claude_route(False) — the API, on a
    # key with no credit — while the CLI he was entitled to sat unused. /stream had always
    # passed it; /ask never did, and the difference was invisible while the ladder was
    # answering everything anyway.
    out = await run_in_threadpool(
        brain.answer, body.q, [t.model_dump() for t in body.history],
        body.path or None, _may_spend(author) and remaining > 0 and not spend.over(),
        author, body.view or None)

    # AND SAY SO, WHEN THE BUDGET IS WHAT COST THEM THE ANSWER. plan() is asked a second
    # time as though the money were there: if it would have chosen Claude, this reader lost
    # a long answer to the ceiling and is owed the explanation. If it would not have, they
    # lost nothing and are told nothing. The re-plan is free — it reads the index and calls
    # no model — and it is the only way to tell the two cases apart from out here.
    # THE DAILY CAP, SAID OUT LOUD. Same rule as the monthly one below — only tell them if
    # the cap is actually what cost them the answer. In plain mode that test is trivial,
    # because plain mode wants the model for every question; in ladder mode plan() has to
    # be asked whether it would have chosen Claude.
    if remaining <= 0 and out.get("tier") != "claude" and _may_spend(author):
        wanted = brain.answer_mode() == "plain"
        if not wanted:
            try:
                wanted = brain.plan(body.q, body.path or None, True,
                                    [t.model_dump() for t in body.history],
                                    author=author)[0] == "claude"
            except Exception:
                wanted = False
        if wanted:
            note = QUOTA_MSG.get(lang, QUOTA_MSG["en"]).format(
                when=_when(reset_in, lang))
            out["answer"] = f"{note}\n\n{out.get('answer') or ''}".strip()
            out["quota_spent"] = True

    if spend.over() and out.get("tier") != "claude" and author:
        try:
            wanted, _ = brain.plan(body.q, body.path or None, True,
                                   [t.model_dump() for t in body.history],
                                   author=author)
        except Exception:
            wanted = ""
        if wanted == "claude":
            note = BUDGET_MSG.get(lang, BUDGET_MSG["en"])
            out["answer"] = f"{note}\n\n{out.get('answer') or ''}".strip()
            out["budget_spent"] = True

    # CHARGED ON DELIVERY. brain.answer stamps the tier it actually used, so a question
    # that was planned for Claude and then fell through — CLI not logged in, queue full,
    # a malformed reply — costs the reader nothing. Only a real Claude answer is billed.
    if out.get("tier") == "claude":
        _claude_hits[ip].append(time.time())
        _day["n"] += 1
        # The ledger is written here, beside the counter it belongs with, and only for an
        # answer a model actually produced — the same "charged on delivery" rule.
        _book(author, out)
        used, reset_in = _claude_used(ip)
        meter = {"metered": True, "remaining": max(0, CLAUDE_PER_DAY - used),
                 "limit": CLAUDE_PER_DAY, "reset_in": reset_in}

    qlog.write(body.q, out, round((time.monotonic() - t0) * 1000), False, lang, page=body.path)
    out.update(meter)
    return JSONResponse(out)


@app.post("/assistant/api/stream")
async def stream(body: Ask, request: Request):
    """The same answer as /ask, sent as it is written.

    SERVER-SENT EVENTS OVER POST, not EventSource, because EventSource is GET-only and the
    question, the thread and the path travel in a body. The widget reads it with fetch and
    a ReadableStream, which is the same amount of code and puts no 500-character question
    in a URL that nginx would log.

    THE GATES ARE THE SAME AS /ask AND RUN BEFORE THE FIRST BYTE. plan() decides the tier
    on the question alone, so a judgement refusal or an off-topic answer never reaches the
    streaming path at all — it comes back as one `done` event with the finished text, and
    the widget draws it exactly as it draws a streamed one. One client path, two servers.
    """
    ip = _client_ip(request)
    lang = "id" if brain.is_bahasa(body.q) else "en"
    author = _is_author(request)
    used, reset_in = _claude_used(ip)
    remaining = max(0, CLAUDE_PER_DAY - used)
    # ...AND THERE HAS TO BE SOMETHING TO SPEND IT ON. Entitlement and tier config are
    # not enough: with ASSISTANT_PUBLIC_CLAUDE=on and ANTHROPIC_API_KEY empty, both are
    # true and claude_route() still returns None, so every answer comes from the free
    # ladder while the widget shows a reader "5 long answers today". The comment on
    # /quota below already says a meter only makes sense to someone who can spend it;
    # this makes that true of capability as well as permission.
    metered = (_may_spend(author) and "claude" in brain.tiers()
               and brain.claude_route(author) is not None)
    meter = ({"metered": True, "remaining": remaining, "limit": CLAUDE_PER_DAY,
              "reset_in": reset_in} if metered else {"metered": False})

    ok, why = _allow_free(ip, lang)
    if not ok:
        return JSONResponse({"kind": "refer", "answer": why, "limited": True, **meter,
                             "links": [{"url": "/work/", "label": "Every question"}]},
                            status_code=429)

    path = body.path or None
    history = [t.model_dump() for t in body.history]
    if (brain.answer_mode() == "plain" and _may_spend(author)
            and brain.claude_route(author) is not None
            and (remaining <= 0 or spend.over())):
        over = spend.over()
        msg = (BUDGET_MSG.get(lang, BUDGET_MSG["en"]) if over
               else EXHAUSTED_MSG.get(lang, EXHAUSTED_MSG["en"]).format(
                   when=_when(reset_in, lang)))
        done = {"kind": "refer", "answer": msg, "exhausted": True, "limited": True,
                "closed": True, "tier": "none", "mode": "plain",
                "message": (BUDGET_MSG["en"] if over
                            else EXHAUSTED_MSG["en"].format(when=_when(reset_in, "en"))),
                "message_id": (BUDGET_MSG["id"] if over
                               else EXHAUSTED_MSG["id"].format(when=_when(reset_in, "id"))),
                "links": [{"url": brain.CONTACT, "label": "Email"}], **meter}
        qlog.write(body.q, done, 0, True, lang, page=body.path)
        return JSONResponse(done, status_code=429)
    tier, _why = brain.plan(body.q, path, _may_spend(author) and remaining > 0, history,
                            author=author)
    # PLAIN MODE DOES NOT ASK plan() WHETHER TO SPEND. That was the whole defect: the mode
    # was switched on and nothing changed, because a question the ladder could answer made
    # plan() return "none" and the model was never reached. In plain mode the only
    # questions are entitlement, quota and budget — the same three that protect the
    # invoice — and if all three say yes the model answers, whatever the ladder thinks.
    if (brain.answer_mode() == "plain" and _may_spend(author) and remaining > 0
            and not spend.over() and brain.claude_route(author) is not None):
        tier = "claude"

    def sse(event: str, data: dict) -> str:
        return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"

    def body_iter():
        t0 = time.monotonic()
        if tier != "claude":
            # Not a streaming question. One event, the same shape, no special case client
            # side — and no threadpool hop for an answer that took a millisecond.
            out = brain.answer(body.q, history, path, False, author=author, view=body.view or None)
            out.update(meter)
            qlog.write(body.q, out, round((time.monotonic() - t0) * 1000), False, lang, page=body.path)
            yield sse("done", out)
            return

        final = None
        for kind, payload in brain.claude_stream(body.q, history, path,
                                                 author=author, view=body.view or None):
            if kind == "delta":
                yield sse("delta", {"text": payload})
            elif kind == "error":
                # Mid-stream failure. The reader may already have seen text, so what
                # comes back replaces it rather than being appended to it.
                # AND THE SAME WALL AS /ask. This called brain.answer with allow_claude
                # False, which is the ladder — so a streaming reader met the silent
                # degradation that the non-streaming path had just stopped doing, and
                # the two endpoints disagreed about whether the service was up.
                brain.answerer_down(str(payload), brain.route_name(author))
                st = brain.answerer_state(brain.route_name(author))
                if not st["ok"]:
                    note = brain.answerer_notice(lang, brain.route_name(author))
                    out = {"kind": "refer", "source": "answerer", "tier": "none",
                           "mode": "plain", "closed": True, "limited": True,
                           "unavailable": True,
                           "links": [{"url": brain.CONTACT,
                                      "label": "Kirim email" if lang == "id" else "Email"}],
                           **note}
                else:
                    out = brain.answer(body.q, history, path, False, author=author, view=body.view or None)
                out.update(meter, replaces=True)
                qlog.write(body.q, out, round((time.monotonic() - t0) * 1000), False, lang, page=body.path)
                yield sse("done", out)
                return
            else:
                final = payload

        if final is None:
            final = {"kind": "refer", "answer": "Nothing came back — try again.",
                     "links": []}
        if final.get("tier") == "claude":
            # it streamed, so whatever this route's wall was, it is gone
            brain.answerer_ok_again(brain.route_name(author))
            _claude_hits[ip].append(time.time())
            _day["n"] += 1
            _book(author, final)
            u, r = _claude_used(ip)
            meter.update({"metered": True, "remaining": max(0, CLAUDE_PER_DAY - u),
                          "limit": CLAUDE_PER_DAY, "reset_in": r})
        final.update(meter)
        qlog.write(body.q, final, round((time.monotonic() - t0) * 1000), False, lang, page=body.path)
        yield sse("done", final)

    return StreamingResponse(body_iter(), media_type="text/event-stream", headers={
        "Cache-Control": "no-cache",
        # nginx buffers a proxied response by default, which would hold every event until
        # the generator finished and turn this back into the thing it replaces. The site
        # config switches buffering off for this location; this header says so again for
        # any proxy in front that honours it.
        "X-Accel-Buffering": "no",
    })


@app.get("/assistant/api/unlock")
def unlock(request: Request, k: str = "") -> JSONResponse:
    """Set the author's cookie, so this browser gets the better model from now on.

    Visited once by hand: /assistant/api/unlock?k=<the key in .env>. The key is compared
    with compare_digest rather than == so a wrong guess takes the same time as any other,
    and the response never echoes what was sent.
    """
    want = (os.environ.get("ASSISTANT_DEV_KEY") or "").strip()
    if len(want) < 16 or not k or not secrets.compare_digest(k.strip(), want):
        # Deliberately identical whether the key is wrong or not configured at all: the
        # difference is information about the server, and the person entitled to it
        # already has the .env file.
        return JSONResponse({"ok": False}, status_code=403)
    # WHICH ROUTE IS LIVE, because "cli: true" alone stopped being the whole answer once
    # the API route existed: the two spend different money — a subscription against a key —
    # and the author unlocking the assistant should be able to see which one a question
    # will bill without reading .env over ssh.
    route = brain.claude_route()
    r = JSONResponse({"ok": True, "model": brain.claude_api.model_id(),
                      "cli_model": os.environ.get("CLAUDE_CLI_MODEL") or os.environ.get("CLAUDE_MODEL", "sonnet"),
                      "cli": brain.claude_cli.available(),
                      "api_key": brain.claude_api.available(),
                      "route": "api" if route is brain.claude_api else "cli",
                      "per_day": CLAUDE_PER_DAY})
    # 400 days is the ceiling: Chrome clamps any longer max-age to 400, so asking for more
    # is silently truncated. It was 180 for no reason at all, and the expiry is not doing
    # security work in any case — the cookie's value IS the key, so anyone holding the
    # cookie can re-unlock indefinitely. Rotating ASSISTANT_DEV_KEY in .env is the only
    # revocation, and it invalidates every browser at once.
    r.set_cookie(DEV_COOKIE, want, max_age=400 * 24 * 3600, httponly=True,
                 secure=True, samesite="lax", path="/")
    return r


@app.get("/assistant/api/lock")
def lock() -> JSONResponse:
    """Give the cookie back. The counterpart to unlock, so testing can be ended from the
    browser rather than by clearing site data."""
    r = JSONResponse({"ok": True})
    r.delete_cookie(DEV_COOKIE, path="/")
    return r


@app.get("/assistant/api/traffic")
def traffic_snapshot() -> JSONResponse:
    """The last aggregate ops/traffic wrote. Reads one file and never touches the logs.

    Deliberately not computed here. Parsing the logs takes reverse-DNS lookups, and an
    endpoint that did that on demand would be a way for anyone to make the box do work —
    and to make it do that work repeatedly. demo-traffic.timer writes the snapshot every
    ten minutes; this hands over whatever it last wrote.
    """
    d = traffic.snapshot()
    return JSONResponse(d, status_code=200 if not d.get("error") else 503,
                        headers={"cache-control": "public, max-age=120"})


@app.get("/assistant/api/host")
def host_snapshot() -> JSONResponse:
    """The last sample ops/host wrote. Reads one file and shells out to nothing.

    Same rule as /traffic: an endpoint that measured on demand would be a way to make
    the box do work on request, repeatedly. demo-host.timer samples every five minutes
    and this hands over whatever it last wrote.
    """
    f = brain.ROOT / "ops" / "state" / "host.json"
    try:
        d = json.loads(f.read_text())
    except (OSError, ValueError, json.JSONDecodeError) as e:
        return JSONResponse({"error": f"no host snapshot: {e}"}, status_code=503)
    d.pop("counters", None)          # bookkeeping for the next sample, not for a reader
    return JSONResponse(d, headers={"cache-control": "public, max-age=60"})


@app.get("/assistant/api/orbits")
def orbits_snapshot() -> JSONResponse:
    """The element sets ops/orbits last fetched, for the globe on /learn/orbits/.

    Public on purpose, unlike /host and /traffic: it is published orbital data and the
    page any visitor opens reads it. Same rule as those two all the same -- it hands over
    a file and never fetches, so a request cannot make the box call CelesTrak.
    demo-orbits.timer refreshes it daily; the page falls back to a copy built into it.
    """
    f = brain.ROOT / "ops" / "state" / "orbits.json"
    try:
        d = json.loads(f.read_text())
    except (OSError, ValueError, json.JSONDecodeError) as e:
        return JSONResponse({"error": f"no orbit snapshot: {e}"}, status_code=503)
    return JSONResponse(d, headers={"cache-control": "public, max-age=3600"})


@app.get("/assistant/api/quota")
def quota(request: Request) -> dict:
    """What the meter shows before anything has been asked. Consumes no allowance.

    ONE MEANING FOR EVERYONE. It used to branch: the author saw a dev budget, visitors saw
    the per-IP request count, and the two numbers were different units — which is how the
    widget came to show "20 of 20" while /ask reported a limit of 60 to the same request.
    Now there is a single scarce thing, Claude answers, and this reports it.
    """
    ip = _client_ip(request)

    # A METER ONLY MAKES SENSE TO SOMEONE WHO CAN SPEND IT. Reporting CLAUDE_PER_DAY to
    # every caller told a visitor "5 of 5 long answers left today" when a visitor cannot
    # have one at all — the free path is all they get, by design, and it is unmetered. The
    # number was a promise the server had no intention of keeping, and it read as a fault
    # when the long answer never came.
    #
    # Unmetered is reported as unmetered. The widget hides the bar, and the launcher does
    # not fall asleep: nothing is exhausted, there is simply nothing to count.
    _a = _is_author(request)
    # UNMETERED AND DOWN ARE DIFFERENT FACTS AND USED TO SHARE AN ANSWER. claude_route()
    # returns None both for a reader who was never entitled to a model answer and for one
    # whose route is dead — and this reported "metered: False" for both, which the widget
    # draws as its normal open, nothing-to-count state. A service that had run out of
    # credit therefore looked exactly like a service that was never on offer.
    _entitled = _may_spend(_a) and "claude" in brain.tiers()
    _st0 = brain.answerer_state(brain.route_name(_a))
    if _entitled and brain.answer_mode() == "plain" and not _st0["ok"]:
        note = brain.answerer_notice("en", brain.route_name(_a))
        return {"metered": True, "remaining": 0, "limit": CLAUDE_PER_DAY,
                "reset_in": 0, "author": _a, "mode": "plain", "closed": True,
                "blocked": note["blocked"], "message": note["message"],
                "message_id": note["message_id"], "short": note["short"],
                "short_id": note["short_id"], "retry_in_s": note["retry_in_s"]}
    if not (_entitled and brain.claude_route(_a) is not None):
        return {"metered": False}

    used, reset_in = _claude_used(ip)
    remaining = max(0, CLAUDE_PER_DAY - used)
    mode = brain.answer_mode()
    out = {"metered": True, "remaining": remaining, "limit": CLAUDE_PER_DAY,
           # Was hardcoded True, so every metered visitor was reported as the author.
           # Nothing in the widget reads it, which is why it survived; a field that
           # states the opposite of the truth is worth a word either way.
           "reset_in": reset_in, "author": _a, "mode": mode,
           # THE WIDGET CANNOT WORK THIS OUT ITSELF. Whether zero means "shorter answers
           # from here" or "closed until tomorrow" is a server-side policy, so the server
           # says which, rather than the browser inferring it from a mode name it would
           # then have to keep in step.
           "closed": bool(mode == "plain" and (remaining <= 0 or spend.over()))}
    if remaining <= 0 or out["closed"]:
        if out["closed"]:
            out["message"] = EXHAUSTED_MSG["en"].format(when=_when(reset_in, "en"))
            out["message_id"] = EXHAUSTED_MSG["id"].format(when=_when(reset_in, "id"))
        else:
            out["message"] = LIMIT_MSG["en"].format(reset=_human(reset_in, "en"))
            out["message_id"] = LIMIT_MSG["id"].format(reset=_human(reset_in, "id"))

    # A SERVICE THAT CANNOT ANSWER OUTRANKS AN ALLOWANCE THAT HAS NOT RUN OUT. This is
    # asked when the panel opens, so a reader learns the box is shut before typing into
    # it rather than after waiting for an answer that was never coming. It reports the
    # cause the provider actually gave — an empty balance, a rate limit, an unreachable
    # endpoint — because "try again later" is wrong advice for two of the three.
    st = brain.answerer_state(brain.route_name(_a))
    if mode == "plain" and not st["ok"]:
        note = brain.answerer_notice("en", brain.route_name(_a))
        out.update(closed=True, blocked=note["blocked"],
                   message=note["message"], message_id=note["message_id"],
                   short=note["short"], short_id=note["short_id"],
                   retry_in_s=note["retry_in_s"])
    return out
