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
import sys
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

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
    ok, why, remaining, reset_in = _allow(ip, lang)
    meter = {"remaining": remaining, "limit": PER_IP_PER_DAY, "reset_in": reset_in}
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
    out = brain.answer(body.q, [t.model_dump() for t in body.history])
    qlog.write(body.q, out, round((time.monotonic() - t0) * 1000), False, lang)
    out.update(meter)
    return JSONResponse(out)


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
    remaining, reset_in = _quota(ip)
    return {"remaining": remaining, "limit": PER_IP_PER_DAY, "reset_in": reset_in}
