"""What Claude costs, counted from every request (the token counts Anthropic sends back with each answer).

Kept per month in claude_usage.json on this PC only. The prices are Anthropic's list prices per
million tokens; the bill on console.anthropic.com is the exact figure, this is a close estimate
to see where the money goes without logging in.
"""
from __future__ import annotations

import json
import threading
from datetime import datetime, timedelta
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
USAGE_FILE = APP_DIR / "claude_usage.json"

# $ per million tokens: (input, output). The longest matching start of the model name wins.
PRICES = {
    "claude-fable-5-2": (8.0, 40.0), "claude-fable-5-1": (10.0, 50.0), "claude-fable-5": (10.0, 50.0),
    "claude-opus-5-5": (4.0, 20.0), "claude-opus-5": (5.0, 25.0), "claude-opus-4": (5.0, 25.0),
    "claude-sonnet-5-5": (2.0, 10.0), "claude-sonnet-5": (2.0, 10.0), "claude-sonnet-4": (3.0, 15.0),
    "claude-haiku-5-5": (0.10, 0.50), "claude-haiku-4": (1.0, 5.0),
}
DEFAULT_PRICE = (2.0, 10.0)
_lock = threading.Lock()


def price(model: str) -> tuple[float, float]:
    best = max((k for k in PRICES if (model or "").startswith(k)), key=len, default=None)
    return PRICES[best] if best else DEFAULT_PRICE


def cost(model: str, usage) -> float:
    """Dollars for one answer. usage: the SDK's usage object (or a dict) with token counts."""
    get = (lambda k: usage.get(k)) if isinstance(usage, dict) else (lambda k: getattr(usage, k, None))
    pin, pout = price(model)
    tokens_in = (get("input_tokens") or 0) + 1.25 * (get("cache_creation_input_tokens") or 0) \
        + 0.1 * (get("cache_read_input_tokens") or 0)
    return (tokens_in * pin + (get("output_tokens") or 0) * pout) / 1_000_000


def record(model: str, usage, when: datetime | None = None) -> None:
    """Adds one answer to this month's total. Never raises: counting must not stop a video."""
    if not usage:
        return
    try:
        get = (lambda k: usage.get(k)) if isinstance(usage, dict) else (lambda k: getattr(usage, k, None))
        month = (when or datetime.now()).strftime("%Y-%m")
        with _lock:
            data = json.loads(USAGE_FILE.read_text(encoding="utf-8")) if USAGE_FILE.exists() else {}
            m = data.setdefault(month, {"requests": 0, "input_tokens": 0, "output_tokens": 0, "dollars": 0.0})
            m["requests"] += 1
            m["input_tokens"] += int(get("input_tokens") or 0)
            m["output_tokens"] += int(get("output_tokens") or 0)
            m["dollars"] = round(m["dollars"] + cost(model, usage), 4)
            USAGE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass


def this_month(now: datetime | None = None) -> dict:
    """{"month", "requests", "dollars", "last_month_dollars"} for the Autopilot page."""
    now = now or datetime.now()
    try:
        data = json.loads(USAGE_FILE.read_text(encoding="utf-8")) if USAGE_FILE.exists() else {}
    except (OSError, json.JSONDecodeError):
        data = {}
    key = now.strftime("%Y-%m")
    prev = (now.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
    m = data.get(key) or {}
    return {"month": key, "requests": int(m.get("requests", 0)), "dollars": round(float(m.get("dollars", 0.0)), 2),
            "last_month_dollars": round(float((data.get(prev) or {}).get("dollars", 0.0)), 2)}
