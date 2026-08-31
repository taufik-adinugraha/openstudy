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
CAP_USD = float(os.environ.get("PUSTAKA_SESSION_CAP_USD", "1.00"))
WINDOW_HOURS = float(os.environ.get("PUSTAKA_BUDGET_WINDOW_HOURS", "24"))

# USD per million tokens. These are the published list prices at the time of
# writing and they change; override with PUSTAKA_PRICES rather than editing, and
# check them against the provider's own page before quoting a figure to anyone.
DEFAULT_PRICES = {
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
}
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
    usd REAL, estimated INTEGER DEFAULT 0
);
CREATE INDEX IF NOT EXISTS spend_at ON spend(at);
"""


class BudgetExceeded(Exception):
    """The call was not made, because making it would have gone over the ceiling."""


def _con() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def prices() -> dict:
    raw = os.environ.get("PUSTAKA_PRICES", "").strip()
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
        row = con.execute(
            "SELECT coalesce(sum(usd), 0) AS usd, count(*) AS calls, "
            "coalesce(sum(tokens_in), 0) AS tin, coalesce(sum(tokens_out), 0) AS tout "
            "FROM spend WHERE at >= ?", (window_start(),)).fetchone()
        by_model = con.execute(
            "SELECT model, count(*) AS calls, sum(usd) AS usd FROM spend "
            "WHERE at >= ? GROUP BY model ORDER BY usd DESC", (window_start(),)).fetchall()
        recent = con.execute(
            "SELECT at, model, purpose, tokens_in, tokens_out, usd FROM spend "
            "WHERE at >= ? ORDER BY id DESC LIMIT 12", (window_start(),)).fetchall()
    finally:
        con.close()
    used = round(row["usd"], 6)
    return {"used_usd": used, "cap_usd": CAP_USD,
            "remaining_usd": round(max(0.0, CAP_USD - used), 6),
            "share": min(1.0, used / CAP_USD) if CAP_USD else 1.0,
            "calls": row["calls"], "tokens_in": row["tin"], "tokens_out": row["tout"],
            "window_hours": WINDOW_HOURS,
            "by_model": [dict(r) for r in by_model],
            "recent": [dict(r) for r in recent]}


def check(model: str, prompt: str, max_out_tokens: int = 1200, purpose: str = "") -> dict:
    """Refuse before spending. Returns the estimate if the call is affordable."""
    tin = estimate_tokens(prompt)
    est = cost_usd(model, tin, max_out_tokens)
    s = spent()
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
    return {"tokens_in_est": tin, "usd_est": round(est, 6)}


def record(model: str, tokens_in: int, tokens_out: int, purpose: str = "",
           estimated: bool = False) -> dict:
    usd = cost_usd(model, tokens_in, tokens_out)
    con = _con()
    try:
        con.execute("INSERT INTO spend (at, model, purpose, tokens_in, tokens_out, usd, "
                    "estimated) VALUES (?,?,?,?,?,?,?)",
                    (datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"),
                     model, purpose, tokens_in, tokens_out, usd, int(estimated)))
        con.commit()
    finally:
        con.close()
    return {"usd": round(usd, 6), "tokens_in": tokens_in, "tokens_out": tokens_out}
