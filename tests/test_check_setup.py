import check_setup


def test_checks_run_and_never_print_keys(monkeypatch):
    import autopilot
    real = autopilot.load_settings()
    fake = dict(real, engine="claude", anthropic_key="sk-ant-SECRET-123")
    monkeypatch.setattr(autopilot, "load_settings", lambda: fake)
    monkeypatch.setenv("PEXELS_API_KEY", "PEXELS-SECRET-456")
    res = check_setup.checks()
    names = {r["name"]: r for r in res}
    assert names["Claude API key saved"]["ok"]
    assert names["Script writer set to Claude"]["ok"]
    assert names["Pexels or Pixabay key (stock footage)"]["ok"]
    text = check_setup.report(res)
    assert "SECRET" not in text
    assert "SETUP CHECK" in text


def test_missing_key_is_flagged(monkeypatch):
    import autopilot
    fake = dict(autopilot.load_settings(), engine="claude", anthropic_key="")
    monkeypatch.setattr(autopilot, "load_settings", lambda: fake)
    res = check_setup.checks()
    miss = [r for r in res if r["name"] == "Claude API key saved"][0]
    assert not miss["ok"] and miss["need"] and miss["fix"]
    assert "NOT READY" in check_setup.report(res)


def test_setup_check_api_never_sends_keys(monkeypatch):
    from flask import Flask

    import autopilot
    import autopilot_api

    fake = dict(autopilot.load_settings(), engine="claude", anthropic_key="sk-ant-SECRET-789")
    monkeypatch.setattr(autopilot, "load_settings", lambda: fake)
    app = Flask(__name__)
    app.register_blueprint(autopilot_api.bp)
    r = app.test_client().get("/api/setup-check")
    assert r.status_code == 200 and "SECRET" not in r.get_data(as_text=True)
    d = r.get_json()
    assert isinstance(d["ready"], bool) and any(c["name"] == "Claude API key saved" and c["ok"] for c in d["checks"])
