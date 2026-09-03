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

PER_IP_PER_HOUR = 20
PER_DAY_TOTAL = 1500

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


def _allow(ip: str) -> tuple[bool, str]:
    today = time.strftime("%Y-%m-%d")
    if _day["stamp"] != today:
        _day.update(stamp=today, n=0)
    if _day["n"] >= PER_DAY_TOTAL:
        return False, ("The assistant has answered as much as it is budgeted for today. "
                       "The site map is on the work page, and email always works.")
    now = time.time()
    q = _hits[ip]
    while q and now - q[0] > 3600:
        q.popleft()
    if len(q) >= PER_IP_PER_HOUR:
        return False, ("That is a lot of questions in one hour. Take a look around the "
                       "site, or email — the address is on the about page.")
    q.append(now)
    _day["n"] += 1
    return True, ""


@app.get("/assistant/api/health")
def health() -> dict:
    idx = brain.index()
    return {"ok": True, "pages": len(idx["pages"]), "glossary": len(idx["glossary"]),
            "model": brain.MODEL, "answered_today": _day["n"]}


@app.post("/assistant/api/ask")
async def ask(body: Ask, request: Request) -> JSONResponse:
    # behind nginx, so the real client is in X-Forwarded-For
    fwd = request.headers.get("x-forwarded-for", "")
    ip = (fwd.split(",")[0].strip() or (request.client.host if request.client else "?"))
    ok, why = _allow(ip)
    if not ok:
        return JSONResponse(
            {"kind": "refer", "answer": why,
             "links": [{"url": "/work/", "label": "Every question, and what came back"},
                       {"url": "/about/", "label": "How to reach the author"}]},
            status_code=429)
    return JSONResponse(brain.answer(
        body.q, [t.model_dump() for t in body.history]))
