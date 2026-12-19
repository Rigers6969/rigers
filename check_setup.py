"""Checks that this PC has everything the 3 channels need, in plain English.

    python check_setup.py        (or double-click check_setup.bat)

It only says whether a key is set - it never prints a key.
"""
from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_DIR))


def _has_module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def checks() -> list[dict]:
    """Each check: name, ok (True/False), need (True = nothing works without it), fix."""
    out = []

    def add(name, ok, fix, need=True):
        out.append({"name": name, "ok": bool(ok), "need": need, "fix": "" if ok else fix})

    add("Python 3.10 or newer", sys.version_info >= (3, 10),
        "Install Python 3.11 from python.org (tick 'Add to PATH').")
    add("ffmpeg (puts the video together)", shutil.which("ffmpeg") and shutil.which("ffprobe"),
        "Install ffmpeg: open PowerShell and run  winget install ffmpeg  then restart the PC.")
    for mod, what, fix in [
        ("edge_tts", "edge-tts (the free voice)", "Run update.bat, or: pip install edge-tts"),
        ("yt_dlp", "yt-dlp (studies the reference channels)", "Run: pip install -U yt-dlp"),
        ("faster_whisper", "faster-whisper (captions and synced cuts)", "Run: pip install faster-whisper"),
        ("anthropic", "anthropic (Claude writes the scripts)", "Run: pip install anthropic"),
        ("flask", "flask (the app window)", "Run update.bat"),
    ]:
        add(what, _has_module(mod), fix)

    try:
        import env_config  # noqa: F401  (loads .env)
    except Exception:
        pass
    try:
        import autopilot
        s = autopilot.load_settings()
        add("Script writer set to Claude", s.get("engine") == "claude",
            "Autopilot page, 'Script writer' box: choose Claude (API key).")
        add("Claude API key saved", bool(str(s.get("anthropic_key", "")).strip()),
            "Autopilot page, 'Script writer' box: paste your key from console.anthropic.com.")
        keys = autopilot.media_keys()
        add("Pexels or Pixabay key (stock footage)", any(keys.values()),
            "Get a free key at pexels.com/api and paste it in the Autopilot page's 'Stock video & photos' box.")
        add("Google key file (client_secret.json) for uploads", autopilot.find_client_secret(),
            "Only for automatic upload: put client_secret.json from Google Cloud in this folder. "
            "Until then upload the finished file in YouTube Studio yourself.", need=False)
        on = [c["name"] for c in s.get("channels", []) if c.get("enabled")]
        add("At least one channel turned on", on,
            "Autopilot page, 'Channels' box: switch on How They Profit, What If Lab and The Forgotten Lab.", need=False)
        for c in s.get("channels", []):
            if c.get("enabled"):
                add(f"{c['name']} connected to YouTube", autopilot.connected(c["name"]),
                    f"Autopilot page, 'Channels' box: 'Connect YouTube' next to {c['name']}.", need=False)
    except Exception as e:  # the app itself is broken - say so plainly
        add("Autopilot settings readable", False, f"Run update.bat ({type(e).__name__}: {e})")

    try:
        import playbook
        chans = playbook.all_channels()
        add("Channel playbooks (3)", len(chans) >= 3, "Run update.bat to get the playbooks folder.")
        for name in chans:
            left = len(playbook.queued_topics(name))
            add(f"{name}: topics waiting", left > 0,
                "Queue is empty - it will research its own topics (fine).", need=False)
    except Exception as e:
        add("Channel playbooks", False, f"Run update.bat ({type(e).__name__})")
    return out


def report(results: list[dict]) -> str:
    lines = ["", "  SETUP CHECK", "  " + "-" * 40]
    for r in results:
        mark = "OK  " if r["ok"] else ("MISSING" if r["need"] else "LATER")
        lines.append(f"  [{mark:^7}] {r['name']}")
        if not r["ok"]:
            lines.append(f"            -> {r['fix']}")
    must = [r for r in results if not r["ok"] and r["need"]]
    lines.append("  " + "-" * 40)
    lines.append("  READY: you can make videos." if not must
                 else f"  NOT READY: fix the {len(must)} MISSING item(s) above.")
    lines.append("  (LATER = needed for uploading or optional, not for making videos.)")
    return "\n".join(lines)


if __name__ == "__main__":
    res = checks()
    print(report(res))
    sys.exit(0 if all(r["ok"] or not r["need"] for r in res) else 1)
