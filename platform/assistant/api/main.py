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
import os
import secrets
import sys
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brain  # noqa: E402
import qlog  # noqa: E402
import traffic  # noqa: E402

# Twenty questions per visitor, on a ROLLING 24 hours rather than a calendar day: a
# calendar reset means someone arriving at 23:50 gets twenty questions and then twenty
# more ten minutes later, and someone arriving at 00:05 waits almost a full day. Rolling
# is what the meter can honestly describe as "resets in about N hours".
PER_IP_PER_DAY = 20
WINDOW = 24 * 3600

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
LIMIT_MSG = {
    "en": ("I am sorry \u2014 that is my twenty questions for today \U0001F614. My "
           "allowance comes back {reset}. In the meantime every page is still where it "
           "was, and email always works."),
    "id": ("Maaf \u2014 dua puluh pertanyaan saya untuk hari ini sudah habis "
           "\U0001F614. Kuota saya kembali {reset}. Sementara itu semua halaman tetap "
           "di tempatnya, dan email selalu bisa."),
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

_hits: dict[str, collections.deque] = collections.defaultdict(collections.deque)
_day = {"stamp": time.strftime("%Y-%m-%d"), "n": 0}

app = FastAPI(title="openstudy-assistant", docs_url=None, redoc_url=None)

class Turn(BaseModel):
    role: str = Field(default="user", max_length=8)
    text: str = Field(default="", max_length=600)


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
DEV_PER_DAY = int(os.environ.get("ASSISTANT_DEV_PER_DAY", "60") or 60)
_dev_day = {"stamp": time.strftime("%Y-%m-%d"), "n": 0}


def _is_author(request: Request) -> bool:
    """Does this request carry the author's key? CONSUMES NOTHING.

    Split out from _dev() because _dev() spends a unit of the daily budget, and the meter
    needs to know who is asking without charging them for loading a page. The widget's
    "N of N questions left today" read 20 for the author while /ask reported 60 — the two
    endpoints disagreeing about the same person — and the naive fix, calling _dev() from
    the meter, would have billed a question per page view.
    """
    want = (os.environ.get("ASSISTANT_DEV_KEY") or "").strip()
    if len(want) < 16:
        # An empty or trivially short key would make every visitor the author. Refusing to
        # honour one is safer than trusting that .env was filled in.
        return False
    got = (request.cookies.get(DEV_COOKIE) or "").strip()
    return bool(got) and secrets.compare_digest(got, want)


def _dev_left() -> int:
    today = time.strftime("%Y-%m-%d")
    if _dev_day["stamp"] != today:
        _dev_day.update(stamp=today, n=0)
    return max(0, DEV_PER_DAY - _dev_day["n"])


def _dev(request: Request) -> bool:
    """Is this the author, with budget left today? Consumes one unit of that budget."""
    if not _is_author(request):
        return False
    today = time.strftime("%Y-%m-%d")
    if _dev_day["stamp"] != today:
        _dev_day.update(stamp=today, n=0)
    # A CAP ON THE AUTHOR TOO. Not to ration them, but because a stuck retry loop in the
    # widget would otherwise spend a subscription's whole daily allowance overnight with
    # nobody watching.
    if _dev_day["n"] >= DEV_PER_DAY:
        return False
    _dev_day["n"] += 1
    return True


def _quota(ip: str) -> tuple[int, int]:
    """Questions left for this caller, and seconds until one comes back. Consumes nothing."""
    now = time.time()
    q = _hits[ip]
    while q and now - q[0] > WINDOW:
        q.popleft()
    remaining = max(0, PER_IP_PER_DAY - len(q))
    reset_in = int(WINDOW - (now - q[0])) if q else 0
    return remaining, reset_in


def _allow(ip: str, lang: str = "en") -> tuple[bool, str, int, int]:
    today = time.strftime("%Y-%m-%d")
    if _day["stamp"] != today:
        _day.update(stamp=today, n=0)
    remaining, reset_in = _quota(ip)
    msg = LIMIT_MSG.get(lang, LIMIT_MSG["en"])
    if _day["n"] >= PER_DAY_TOTAL:
        tomorrow = "besok" if lang == "id" else "tomorrow"
        return False, msg.format(reset=tomorrow), remaining, reset_in
    if remaining <= 0:
        return False, msg.format(reset=_human(reset_in, lang)), 0, reset_in
    _hits[ip].append(time.time())
    _day["n"] += 1
    return True, "", remaining - 1, (reset_in or WINDOW)


@app.get("/assistant/api/health")
def health() -> dict:
    idx = brain.index()
    return {"ok": True, "pages": len(idx["pages"]), "glossary": len(idx["glossary"]),
            "model": brain.MODEL, "answered_today": _day["n"]}


@app.post("/assistant/api/ask")
async def ask(body: Ask, request: Request) -> JSONResponse:
    # Behind nginx, so the real client is in X-Forwarded-For. Used for the rolling
    # allowance and for nothing else: it is never logged, never stored beyond the
    # in-memory deque of timestamps, and never leaves this function.
    fwd = request.headers.get("x-forwarded-for", "")
    ip = (fwd.split(",")[0].strip() or (request.client.host if request.client else "?"))
    lang = "id" if brain.is_bahasa(body.q) else "en"

    # THE AUTHOR IS NOT A VISITOR, and asked once per request rather than twice: _dev()
    # consumes a unit of the daily dev budget, so calling it again below would bill every
    # question twice and halve the allowance.
    #
    # The rolling twenty is a spending limit on a shared endpoint. Applying it to the
    # person testing the endpoint made live evaluation impossible after twenty questions —
    # and pointlessly, since ASSISTANT_DEV_PER_DAY already bounds this path at 60. Two
    # caps were in force and the tighter one was the one that did not need to be.
    author = _dev(request)
    if author:
        ok, why = True, ""
        remaining, reset_in = max(0, DEV_PER_DAY - _dev_day["n"]), 0
        limit = DEV_PER_DAY
    else:
        ok, why, remaining, reset_in = _allow(ip, lang)
        limit = PER_IP_PER_DAY
    meter = {"remaining": remaining, "limit": limit, "reset_in": reset_in}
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
        qlog.write(body.q, blocked, 0, True, lang)
        return JSONResponse(blocked, status_code=429)
    t0 = time.monotonic()
    # OFF THE EVENT LOOP. brain.answer is synchronous: it makes a blocking HTTP call to
    # Gemini and, for the author, waits on a `claude -p` subprocess that took 30 seconds on
    # a 17,000-token article prompt. Awaiting it directly in an async endpoint blocks the
    # single event loop, which would have frozen /assistant/api/quota, the traffic snapshot
    # and every other visitor's question for the whole of that half-minute.
    out = await run_in_threadpool(
        brain.answer, body.q, [t.model_dump() for t in body.history],
        body.path or None, author)
    qlog.write(body.q, out, round((time.monotonic() - t0) * 1000), False, lang)
    out.update(meter)
    return JSONResponse(out)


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
    r = JSONResponse({"ok": True, "model": os.environ.get("CLAUDE_MODEL", "sonnet"),
                      "cli": brain.claude_cli.available(), "per_day": DEV_PER_DAY})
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


@app.get("/assistant/api/quota")
def quota(request: Request) -> dict:
    """What the meter shows before a visitor has asked anything. Consumes no allowance."""
    fwd = request.headers.get("x-forwarded-for", "")
    ip = (fwd.split(",")[0].strip() or (request.client.host if request.client else "?"))
    if _is_author(request):
        # The author's meter counts the dev budget, not the visitor allowance, and does
        # not consume either by being read.
        return {"remaining": _dev_left(), "limit": DEV_PER_DAY, "reset_in": 0,
                "author": True}
    remaining, reset_in = _quota(ip)
    out = {"remaining": remaining, "limit": PER_IP_PER_DAY, "reset_in": reset_in}
    # WHY THE MESSAGE COMES FROM HERE. The widget needs to explain, on the launcher and
    # before any question is asked, why it cannot help — and the reason includes a time
    # ("comes back in about four hours") that only the server knows. Writing that sentence
    # in JavaScript would put the rate limiter's wording in two places, which is how the
    # English-only apology survived for months after every model-written string had been
    # fixed: it never went near the model, so no prompt rule reached it. One wording, both
    # languages, served.
    if remaining <= 0:
        out["message"] = LIMIT_MSG["en"].format(reset=_human(reset_in, "en"))
        out["message_id"] = LIMIT_MSG["id"].format(reset=_human(reset_in, "id"))
    return out
