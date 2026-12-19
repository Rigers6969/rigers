"""ClaudeScriptWriter: room for thinking, effort, fallbacks, and graceful downgrades for older SDKs."""
from types import SimpleNamespace as NS

import pytest

import studio


def _resp(text="Hello script", stop="end_turn", blocks=None):
    content = blocks if blocks is not None else [NS(type="thinking", thinking=""), NS(type="text", text=text)]
    return NS(content=content, stop_reason=stop, stop_details=None)


class FakeAPI:
    def __init__(self, behaviour):
        self.calls, self.behaviour = [], behaviour

    def create(self, **req):
        self.calls.append(req)
        out = self.behaviour(req)
        if isinstance(out, Exception):
            raise out
        return out


def _writer(model, std, beta=None):
    w = studio.ClaudeScriptWriter.__new__(studio.ClaudeScriptWriter)
    w.model = model if str(model or "").startswith("claude-") else studio.DEFAULT_CLAUDE_MODEL
    w.client = NS(messages=std, beta=NS(messages=beta or std))
    return w


def test_default_model_is_current_sonnet_with_thinking_room_and_fallbacks():
    beta = FakeAPI(lambda r: _resp())
    w = _writer("", FakeAPI(lambda r: _resp()), beta)
    assert w.model == "claude-sonnet-5-5"
    assert w._call_model("write", 900) == "Hello script"  # thinking block skipped
    req = beta.calls[0]
    assert req["max_tokens"] == 900 + studio.THINKING_ROOM and req["output_config"] == {"effort": "medium"}
    assert req["fallbacks"] == "default" and req["betas"] == ["server-side-fallback-2026-07-01"]


def test_ollama_model_name_left_in_the_box_means_default():
    assert _writer("llama3", FakeAPI(lambda r: _resp())).model == studio.DEFAULT_CLAUDE_MODEL


def test_older_sdk_without_new_fields_still_works():
    def std(req):
        return TypeError("unexpected keyword 'output_config'") if "output_config" in req else _resp("ok")
    beta = FakeAPI(lambda r: TypeError("unexpected keyword 'fallbacks'"))
    api = FakeAPI(std)
    assert _writer("claude-sonnet-5-5", api, beta)._call_model("p", 100) == "ok"
    assert "output_config" not in api.calls[-1]


def test_older_model_gets_plain_request():
    api = FakeAPI(lambda r: _resp("plain"))
    assert _writer("claude-haiku-4-5", api)._call_model("p", 500) == "plain"
    assert api.calls == [{"model": "claude-haiku-4-5", "max_tokens": 500, "messages": [{"role": "user", "content": "p"}]}]


def test_refusal_and_empty_answers_are_clear_errors():
    with pytest.raises(RuntimeError, match="declined"):
        _writer("claude-sonnet-5", FakeAPI(lambda r: _resp(stop="refusal", blocks=[])))._call_model("p", 100)
    with pytest.raises(RuntimeError, match="no text"):
        _writer("claude-sonnet-5", FakeAPI(lambda r: _resp(stop="max_tokens", blocks=[NS(type="thinking", thinking="")])))._call_model("p", 100)
