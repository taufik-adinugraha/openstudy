"""The monthly ceiling on what the assistant may spend, and the ledger behind it.

WHY A CEILING AND NOT A COUNT. The endpoint already caps answers: five per visitor per day
and fifteen hundred site-wide. Neither of those is money. Measured over 134 real answers,
one costs Rp 925 on sonnet and Rp 3,573 on opus, and a long article prompt reaches
Rp 5,406 — so the same fifteen hundred answers is anywhere between Rp 630K and Rp 5M
depending on which model answered and how long the article was. A count cap bounds
requests; only a money cap bounds the bill.

THE CEILING IS Rp 500,000 A MONTH, set by the author on 2026-09-05. At the measured sonnet
median that is about 540 long answers, or eighteen a day — so this is not a remote backstop
that never fires. At two hundred visitors a day with the free ladder answering most
questions it would be reached inside a week, and the month would finish on lookups,
definitions and the router. That is a deliberate choice about how much the site is worth
spending on, not an accident of configuration, and the reader is told when it happens.

WHY IT IS ON DISK. The per-IP counter lives in memory and resets when the service restarts,
which is fine for a rolling daily allowance and useless for a monthly budget: this service
was restarted ten times in one afternoon of development. A ledger that forgets is not a
ledger. One small JSON file, written after every charged answer, keyed by calendar month so
the reset needs no cron and no clock arithmetic.

NEVER RAISES, for the same reason qlog never raises: a failure to record a cost must not
turn into a failure to answer. If the file cannot be read the month reads as zero spent,
which fails towards answering rather than towards silence — the opposite choice would let a
disk error take the assistant off the air.
"""

from __future__ import annotations

import json
import os
import pathlib
import time

ROOT = pathlib.Path(__file__).resolve().parents[3]
PATH = ROOT / "ops" / "state" / "assistant-spend.json"

# Rupiah, because that is the currency the decision was made in. The rate is only used to
# turn a US-dollar cost into the budget's own units; it does not need to be exact, and it
# is an environment variable so a moved rate is not a code change.
CEILING_IDR = float(os.environ.get("ASSISTANT_MONTHLY_IDR", "500000") or 500000)
IDR_PER_USD = float(os.environ.get("ASSISTANT_IDR_PER_USD", "16300") or 16300)


def month_key(when: float | None = None) -> str:
    return time.strftime("%Y-%m", time.gmtime(when if when is not None else time.time()))


def _read() -> dict:
    try:
        d = json.loads(PATH.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def spent_usd(when: float | None = None) -> float:
    """What this calendar month has cost so far, in US dollars."""
    return float(_read().get(month_key(when), {}).get("usd", 0.0) or 0.0)


def spent_idr(when: float | None = None) -> float:
    return spent_usd(when) * IDR_PER_USD


def remaining_idr(when: float | None = None) -> float:
    return max(0.0, CEILING_IDR - spent_idr(when))


def over(when: float | None = None) -> bool:
    """True once the month's budget is gone. Checked before spending, not after."""
    return CEILING_IDR > 0 and spent_idr(when) >= CEILING_IDR


def add(usd: float | None, when: float | None = None) -> None:
    """Record what an answer cost. Called only for answers that actually reached a model."""
    try:
        if not usd:
            return
        key = month_key(when)
        d = _read()
        row = d.get(key) or {"usd": 0.0, "answers": 0}
        row["usd"] = float(row.get("usd", 0.0)) + float(usd)
        row["answers"] = int(row.get("answers", 0)) + 1
        row["updated"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        d[key] = row
        # Keep a year and drop the rest: this is a budget, not an accounting record.
        for old in sorted(d)[:-12]:
            d.pop(old, None)
        PATH.parent.mkdir(parents=True, exist_ok=True)
        PATH.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
    except Exception:
        pass


def state() -> dict:
    """For the health endpoint and for the operator, in the units of the decision."""
    return {"month": month_key(), "spent_idr": round(spent_idr()),
            "ceiling_idr": round(CEILING_IDR), "remaining_idr": round(remaining_idr()),
            "answers": int(_read().get(month_key(), {}).get("answers", 0)),
            "over": over()}
