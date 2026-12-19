"""claude_usage.py: every Claude answer's tokens become this month's dollars on the Autopilot page."""
from datetime import datetime
from types import SimpleNamespace as NS

import claude_usage


def test_prices_follow_the_model_that_answered():
    assert claude_usage.price("claude-sonnet-5-5") == (2.0, 10.0)
    assert claude_usage.price("claude-opus-5-5") == (4.0, 20.0)
    assert claude_usage.price("claude-opus-5") == (5.0, 25.0)        # not confused with opus-5-5
    assert claude_usage.price("claude-haiku-5-5") == (0.10, 0.50)
    assert claude_usage.price("something-new") == claude_usage.DEFAULT_PRICE
    # 10k in + 3k out on Sonnet = 0.02 + 0.03
    assert abs(claude_usage.cost("claude-sonnet-5-5", {"input_tokens": 10_000, "output_tokens": 3_000}) - 0.05) < 1e-9


def test_month_totals(tmp_path, monkeypatch):
    monkeypatch.setattr(claude_usage, "USAGE_FILE", tmp_path / "u.json")
    nov, dec = datetime(2026, 11, 20), datetime(2026, 12, 19)
    claude_usage.record("claude-sonnet-5-5", NS(input_tokens=100_000, output_tokens=20_000,
                                                 cache_creation_input_tokens=None, cache_read_input_tokens=None), nov)
    for _ in range(3):
        claude_usage.record("claude-sonnet-5-5", {"input_tokens": 10_000, "output_tokens": 3_000}, dec)
    claude_usage.record("claude-sonnet-5-5", None, dec)  # no counts: not counted
    m = claude_usage.this_month(dec)
    assert m == {"month": "2026-12", "requests": 3, "dollars": 0.15, "last_month_dollars": 0.4}


def test_writer_counts_each_answer(tmp_path, monkeypatch):
    import studio

    monkeypatch.setattr(claude_usage, "USAGE_FILE", tmp_path / "u.json")

    class API:
        def create(self, **req):
            return NS(content=[NS(type="text", text="ok")], stop_reason="end_turn", stop_details=None,
                      model="claude-sonnet-5-5", usage=NS(input_tokens=1000, output_tokens=500))
    w = studio.ClaudeScriptWriter.__new__(studio.ClaudeScriptWriter)
    w.model, w.client = "claude-sonnet-5-5", NS(messages=API(), beta=NS(messages=API()))
    assert w._call_model("p", 100) == "ok"
    assert claude_usage.this_month()["requests"] == 1
