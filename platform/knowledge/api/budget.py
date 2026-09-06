"""A spend ceiling for a demo that anyone can point a browser at.

Two things make this a real control rather than a counter:

  it is persisted — a ledger row per call, in the same SQLite file as everything
  else. A budget held in memory is reset by a restart, which makes the cap
  advisory and the bill a surprise.

  the estimate comes before the call — a request is refused on what it is about to
  cost, not on what it already spent, because the call that breaks the ceiling is
  the one nobody accounted for.

The window is a rolling 24 hours rather than a calendar day: a demo opened at 23:50
should not get two budgets ten minutes apart.
"""

from __future__ import annotations

import datetime
import json
import os
import re
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "knowledge.db"
def _env(name: str, default: str) -> str:
    """PROVENANCE_* first, then the former PUSTAKA_* name.

    Both are read because a stale .env should not silently restore a default ceiling:
    a spend cap that stops being applied because a variable was renamed is exactly the
    failure this module exists to prevent.
    """
    return os.environ.get(f"PROVENANCE_{name}") or os.environ.get(f"PUSTAKA_{name}") or default


CAP_USD = float(_env("SESSION_CAP_USD", "0.10"))
WINDOW_HOURS = float(_env("BUDGET_WINDOW_HOURS", "24"))

# On a free-tier key the calls cost nothing, so a dollar ceiling guards nothing and
# would stop the demo for a bill that will never arrive. What actually runs out there
# is requests, so that is what gets capped. The dollar figure is still computed and
# still shown, labelled as what the same usage would cost if billed — which is the
# number a client asks about, and the one that has to survive the switch to a paid key.
FREE_TIER = _env("FREE_TIER", "").strip().lower() in ("1", "true", "yes")
# DERIVED FROM THE MONEY, NOT PICKED. Two ceilings that disagree leave one of them
# decorative: at 400 the count could never fire, because $2 of Sonnet runs out first.
#
# Measured over 330 real answers on 2026-09-06: a grounded answer costs $0.0343 (6,234
# tokens in, 1,041 out) and a tabular one $0.0177, blending to $0.0311. So $2.00 buys 64,
# and at 64 the two ceilings bite together - which of them fires first then depends on
# the day's mix of grounded and tabular answers, as it should.
#
# RE-DERIVE THIS IF THE MODEL OR THE PROMPT CHANGES. A cheaper model or a shorter
# excerpt budget makes 64 arbitrary again in the other direction. The figures come from
# the spend ledger: sum(usd)/count(*) grouped by purpose.
CALL_CAP = int(_env("SESSION_CALL_CAP", "64"))

# USD per million tokens. These are the published list prices at the time of
# writing and they change; override with PROVENANCE_PRICES rather than editing, and
# check them against the provider's own page before quoting a figure to anyone.
DEFAULT_PRICES = {
    # KEYED BY FAMILY AS WELL AS VERSION. price_for() matches the longest key contained in
    # the model name, so a family key catches the next version automatically. Without one,
    # "claude-sonnet-5" matched nothing — "claude-sonnet-4-5" is not a substring of it — and
    # fell through to FALLBACK_PRICE, which is opus at 15/75. Every Sonnet answer was
    # recorded at five times its rate, and the meter that exists to be trustworthy was the
    # thing lying.
    "claude-sonnet":     {"in": 3.00, "out": 15.00},
    "claude-haiku":      {"in": 1.00, "out": 5.00},
    "claude-opus":       {"in": 15.00, "out": 75.00},
    "claude-fable":      {"in": 3.00, "out": 15.00},
    "claude-haiku-4-5":  {"in": 1.00, "out": 5.00},
    "claude-sonnet-4-5": {"in": 3.00, "out": 15.00},
    "claude-sonnet-4":   {"in": 3.00, "out": 15.00},
    "claude-opus-4":     {"in": 15.00, "out": 75.00},
    # PROVISIONAL — this model postdates the price list above and its rate has not
    # been verified against Google's page. Set deliberately at the 2.5-flash rate,
    # which for a lite tier should overstate rather than understate. Confirm before
    # quoting any cost from it.
    "gemini-3.5-flash-lite": {"in": 0.30, "out": 2.50},
    "gemini-3.1-flash-lite": {"in": 0.30, "out": 2.50},
    "gemini-2.5-flash-lite": {"in": 0.10, "out": 0.40},
    "gemini-2.5-flash":  {"in": 0.30, "out": 2.50},
    "gemini-2.5-pro":    {"in": 1.25, "out": 10.00},
    # Embedding models bill input only. PROVISIONAL, like the generation prices above:
    # check the provider's page before quoting these to anyone.
    "gemini-embedding-001": {"in": 0.15, "out": 0.00},
    "gemini-embedding-2":   {"in": 0.15, "out": 0.00},
}

# Indexing a corpus is a setup cost, not the cost of answering a question, and it is
# large relative to a per-session ceiling: embedding 1,383 chunks runs to about six
# cents, which would consume most of a ten-cent cap and then block every answer. It is
# still recorded and still shown — just under its own heading.
UNCAPPED_PURPOSES = {"embed", "eval"}

# WHAT A STRANGER'S UPLOAD MAY COST. Embedding is deliberately outside the session
# ceiling so that retrieval keeps working after the answer budget is gone — right when
# the only person embedding is the owner, and a loaded gun the moment a visitor can
# reach /api/upload: the file and megabyte allowance counts files and megabytes, and
# neither of those is money. A 8 MB PDF of dense text is thousands of chunks.
#
# So visitor uploads are recorded under their own purpose, which is NOT in
# UNCAPPED_PURPOSES, and measured against their own ceiling rather than the session's —
# an exhausted upload allowance must not close the box for answering, and vice versa.
UPLOAD_PURPOSE = "upload"


def upload_cap_usd() -> float:
    try:
        return float(_env("UPLOAD_CAP_USD", "0.50"))
    except ValueError:
        return 0.50


def spent_on(purpose: str) -> dict:
    """Dollars recorded under one purpose inside the current window."""
    con = _con()
    try:
        r = con.execute(
            "SELECT coalesce(sum(usd), 0) AS usd, count(*) AS calls FROM spend "
            "WHERE at >= ? AND purpose LIKE ?",
            (window_start(), f"{purpose}%")).fetchone()
    finally:
        con.close()
    return {"usd": round(r["usd"] or 0.0, 6), "calls": r["calls"] or 0}


def upload_room() -> dict:
    """How much of the visitor-upload allowance is left."""
    used = spent_on(UPLOAD_PURPOSE)
    cap = upload_cap_usd()
    return {"used_usd": used["usd"], "cap_usd": cap,
            "remaining_usd": round(max(0.0, cap - used["usd"]), 6),
            "uploads": used["calls"], "over": used["usd"] >= cap}

# A benchmark's calls are not demo traffic, and they are expensive: comparing four
# models across five cases cost $0.44 — four times a session ceiling — and left the
# live demo refusing every question because the ledger is shared. Raising the cap for
# the benchmark's own process does not help, since the rows it writes are still read
# by the service. So an evaluation labels its spend and that label is not counted.
EVAL = os.environ.get("PROVENANCE_EVAL", "").strip().lower() in ("1", "true", "yes")
# Models newer than this table are matched by family prefix where possible; anything
# still unknown is priced at FALLBACK_PRICE, which is deliberately the most expensive
# thing here. An unpriced model should overstate its cost, never understate it.
# Anything unrecognised is priced at the most expensive thing we know about, so an
# unpriced model cannot quietly spend more than the cap allows.
FALLBACK_PRICE = {"in": 15.00, "out": 75.00}

SCHEMA = """
CREATE TABLE IF NOT EXISTS spend (
    id INTEGER PRIMARY KEY,
    at TEXT NOT NULL,
    model TEXT, purpose TEXT,
    tokens_in INTEGER, tokens_out INTEGER,
    usd REAL, estimated INTEGER DEFAULT 0,
    -- BILLED SAYS WHETHER THE MONEY WAS REAL. An answer from the Claude CLI runs on the
    -- author's subscription: the usd figure is what the same call WOULD have cost through
    -- the API, which is the number worth knowing and not a number anyone paid. Counting it
    -- against a credit ceiling would stop the demo for money nobody spent, and leaving it
    -- out entirely would hide what the assistant costs to run. So it is recorded, and
    -- labelled.
    billed INTEGER DEFAULT 1
);
CREATE INDEX IF NOT EXISTS spend_at ON spend(at);
"""

# CREATE TABLE IF NOT EXISTS does nothing to a table that already exists, so the column has
# to be added to the ledger that is already on disk. Postponing this until something reads
# `billed` would have made the first CLI answer on a live box a 500.
MIGRATIONS = ("ALTER TABLE spend ADD COLUMN billed INTEGER DEFAULT 1",)


class BudgetExceeded(Exception):
    """The call was not made, because making it would have gone over the ceiling."""


def _con() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    for stmt in MIGRATIONS:
        try:
            con.execute(stmt)
        except Exception:                     # noqa: BLE001 — already applied
            pass
    return con


def prices() -> dict:
    raw = _env("PRICES", "").strip()
    if raw:
        try:
            return {**DEFAULT_PRICES, **json.loads(raw)}
        except json.JSONDecodeError:
            pass
    return DEFAULT_PRICES


def price_for(model: str) -> dict:
    """Longest-prefix match, so a dated model id finds its family's price."""
    table = prices()
    key = (model or "").lower()
    best = None
    for name in table:
        if name in key and (best is None or len(name) > len(best)):
            best = name
    return table[best] if best else FALLBACK_PRICE


def cost_usd(model: str, tokens_in: int, tokens_out: int) -> float:
    p = price_for(model)
    return (tokens_in / 1e6) * p["in"] + (tokens_out / 1e6) * p["out"]


def estimate_tokens(text: str) -> int:
    """Indonesian and English both run near 3.6 characters per token on this corpus;
    round the estimate up, because an underestimate is what lets the cap slip."""
    return int(len(text or "") / 3.4) + 1


def window_start() -> str:
    return (datetime.datetime.now(datetime.UTC)
            - datetime.timedelta(hours=WINDOW_HOURS)).isoformat()


def spent() -> dict:
    con = _con()
    try:
        holes = ",".join("?" * len(UNCAPPED_PURPOSES))
        args = (window_start(), *UNCAPPED_PURPOSES)
        row = con.execute(
            "SELECT coalesce(sum(usd), 0) AS usd, count(*) AS calls, "
            "coalesce(sum(tokens_in), 0) AS tin, coalesce(sum(tokens_out), 0) AS tout "
            f"FROM spend WHERE at >= ? AND purpose NOT IN ({holes}) "
            "AND coalesce(billed, 1) = 1", args).fetchone()
        # What the subscription answered, priced as if it had been bought. Shown, never
        # counted against the ceiling.
        sub = con.execute(
            "SELECT coalesce(sum(usd), 0) AS usd, count(*) AS calls FROM spend "
            "WHERE at >= ? AND coalesce(billed, 1) = 0", (window_start(),)).fetchone()
        # Reported apart, not lumped together: indexing is a setup cost the operator
        # chose, an evaluation is not demo traffic at all, and calling both "indexing"
        # made a $0.44 benchmark look like the cost of building the index.
        idx = con.execute(
            "SELECT coalesce(sum(usd), 0) AS usd, count(*) AS calls "
            "FROM spend WHERE at >= ? AND purpose = 'embed'", (window_start(),)).fetchone()
        evl = con.execute(
            "SELECT coalesce(sum(usd), 0) AS usd, count(*) AS calls "
            "FROM spend WHERE at >= ? AND purpose = 'eval'", (window_start(),)).fetchone()
        by_model = con.execute(
            "SELECT model, count(*) AS calls, sum(usd) AS usd FROM spend "
            "WHERE at >= ? GROUP BY model ORDER BY usd DESC", (window_start(),)).fetchall()
        recent = con.execute(
            "SELECT at, model, purpose, tokens_in, tokens_out, usd FROM spend "
            "WHERE at >= ? ORDER BY id DESC LIMIT 12", (window_start(),)).fetchall()
    finally:
        con.close()
    used = round(row["usd"], 6)
    calls = row["calls"]
    share = (min(1.0, calls / CALL_CAP) if CALL_CAP else 1.0) if FREE_TIER \
        else (min(1.0, used / CAP_USD) if CAP_USD else 1.0)
    return {"used_usd": used, "cap_usd": CAP_USD,
            "indexing_usd": round(idx["usd"], 6), "indexing_calls": idx["calls"],
            "eval_usd": round(evl["usd"], 6), "eval_calls": evl["calls"],
            "charged_usd": 0.0 if FREE_TIER else used,
            "free_tier": FREE_TIER, "call_cap": CALL_CAP,
            "remaining_usd": round(max(0.0, CAP_USD - used), 6),
            # TWO CEILINGS, TWO JOBS - and they must count different things.
            #
            # Dollars are the money ceiling and belong on BILLED spend: an answer from
            # the subscription costs nothing at the till, and counting it toward a
            # dollar cap would close the demo over money nobody paid.
            #
            # Answers are the volume ceiling and belong on EVERY answer whatever route
            # wrote it: what a count protects is the subscription's own session limit
            # and this small box, and both are spent by a CLI answer exactly as by an
            # API one. Counting only billed calls left the count reading 1 after 326
            # answers - while the page, which I had just taught to show all of them,
            # drew a bar at 326/400 against a limit that would never fire.
            "answers": calls + sub["calls"],
            "remaining_answers": max(0, CALL_CAP - (calls + sub["calls"])),
            "remaining_calls": max(0, CALL_CAP - calls),   # billed only; kept for callers
            "share": share,
            "calls": calls, "tokens_in": row["tin"], "tokens_out": row["tout"],
            "window_hours": WINDOW_HOURS,
            # Priced as if bought, paid from a subscription. Beside the real total, never
            # inside it: a ceiling that stops the demo for money nobody spent is worse than
            # no ceiling, and a meter that hides what the assistant costs to run is worse
            # than no meter.
            "subscription_usd": round(sub["usd"], 6),
            "subscription_calls": sub["calls"],
            "by_model": [dict(r) for r in by_model],
            "recent": [dict(r) for r in recent]}


def check(model: str, prompt: str, max_out_tokens: int = 1200, purpose: str = "") -> dict:
    """Refuse before spending. Returns the estimate if the call is affordable."""
    tin = estimate_tokens(prompt)
    est = cost_usd(model, tin, max_out_tokens)
    s = spent()
    if FREE_TIER:
        if s["calls"] >= CALL_CAP:
            raise BudgetExceeded(
                f"This demo allows {CALL_CAP} model calls per {WINDOW_HOURS:.0f} hours and has "
                f"used all of them. The key is on a free tier, so nothing was billed — the "
                f"limit is there to stay inside the provider's request quota. Retrieval still "
                f"works: you can see which passages answer a question, just not have one "
                f"composed. The allowance returns as calls age out of the window.")
        return {"tokens_in_est": tin, "usd_est": round(est, 6), "billed": False}
    if s["used_usd"] >= CAP_USD:
        raise BudgetExceeded(
            f"This demo has a ${CAP_USD:.2f} ceiling per {WINDOW_HOURS:.0f} hours and has "
            f"used ${s['used_usd']:.4f} of it across {s['calls']} call(s). Retrieval still "
            f"works — you can see which passages answer a question, just not have one "
            f"composed. The ceiling lifts as calls age out of the window.")
    if s["used_usd"] + est > CAP_USD:
        raise BudgetExceeded(
            f"That question would cost about ${est:.4f} and only "
            f"${s['remaining_usd']:.4f} is left of the ${CAP_USD:.2f} ceiling. Asking "
            f"something shorter, or waiting for earlier calls to age out of the "
            f"{WINDOW_HOURS:.0f}-hour window, will let it through.")
    return {"tokens_in_est": tin, "usd_est": round(est, 6), "billed": True}


def record(model: str, tokens_in: int, tokens_out: int, purpose: str = "",
           estimated: bool = False, billed: bool = True) -> dict:
    if EVAL:
        purpose = "eval"
    usd = cost_usd(model, tokens_in, tokens_out)
    con = _con()
    try:
        con.execute("INSERT INTO spend (at, model, purpose, tokens_in, tokens_out, usd, "
                    "estimated, billed) VALUES (?,?,?,?,?,?,?,?)",
                    (datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"),
                     model, purpose, tokens_in, tokens_out, usd, int(estimated),
                     int(billed)))
        con.commit()
    finally:
        con.close()
    return {"usd": round(usd, 6), "tokens_in": tokens_in, "tokens_out": tokens_out,
            "billed": bool(billed)}
