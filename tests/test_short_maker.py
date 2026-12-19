"""short_maker.py: the writer's JSON becomes a real_short story, the hook is tested, and the Short is built."""
import json
import subprocess

import numpy as np
import pytest

import short_maker

STORY = {
    "title": "WHAT IF YOU NEVER SLEPT?",
    "scenes": [
        {"say": "What happens if you stay awake for twenty-four hours?", "cap": "What happens if you stay awake for 24 HOURS?",
         "clips": ["man yawning at desk", "clock at night"]},
        {"say": "After seventeen hours, your reactions slow down.", "cap": "After 17 hours, your reactions SLOW DOWN.", "clips": ["tired driver"]},
        {"say": "Your brain starts taking tiny micro-sleeps.", "cap": "Your brain takes MICRO-SLEEPS.", "clips": ["brain scan"]},
        {"say": "One good night of sleep fixes most of it.", "cap": "One NIGHT of sleep fixes most of it.", "clips": ["person sleeping"]},
        {"say": "So, what happens if you stay awake for twenty-four hours?", "cap": "So, what happens?", "clips": ["sunrise city"]},
    ],
    "upload": {"title": "What Happens If You Stay Awake 24 Hours?", "description": "Your body after a night awake.", "tags": ["sleep", "#shorts"]},
    "sources": ["CDC: drowsy driving", "Sleep Foundation"],
}


class Writer:
    def __init__(self, *replies):
        self.replies, self.prompts = list(replies), []

    def _call_model(self, prompt, max_tokens=0):
        self.prompts.append(prompt)
        return self.replies.pop(0) if self.replies else "[]"


def test_clean_story_shapes_and_sources():
    s = short_maker.clean_story(STORY, "What If Lab")
    assert s["slug"].startswith("what-if-lab-what-happens-if-you-stay-awake")
    assert len(s["scenes"]) == 5 and s["title"] == "WHAT IF YOU NEVER SLEPT?"
    assert "Sources:" in s["upload"]["description"] and "CDC" in s["upload"]["description"]
    assert s["upload"]["tags"] == ["sleep", "shorts"]


def test_clean_story_rejects_too_short():
    with pytest.raises(short_maker.ShortError):
        short_maker.clean_story({"scenes": [{"say": "one"}]}, "What If Lab")


def test_write_story_uses_playbook_and_keeps_better_hook():
    better = "Seventeen hours awake and your brain acts drunk. Here's why."
    w = Writer(json.dumps(STORY), json.dumps(["Hi there friends", better]))
    s = short_maker.write_story(w, "staying awake 24 hours", "What If Lab")
    assert "CHANNEL PLAYBOOK" in w.prompts[0] and "What If Lab" in w.prompts[0]
    from hooks import score_hook
    first = s["scenes"][0]["say"]
    assert score_hook(first) >= score_hook(STORY["scenes"][0]["say"])


def test_make_short_builds_a_real_video(tmp_path, monkeypatch):
    clips = tmp_path / "clips"
    clips.mkdir()
    for i in range(3):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30", "-t", "4",
                        "-pix_fmt", "yuv420p", str(clips / f"c{i}.mp4")], check=True)
    import photo_short
    import real_short

    monkeypatch.setattr(photo_short, "voice_lines", lambda texts, v, r: [np.sin(np.arange(24000) / 20).astype(np.float32) * 0.3
                                                                        for _ in texts])
    monkeypatch.setattr(real_short, "APP", tmp_path)
    monkeypatch.setattr(short_maker, "APP_DIR", tmp_path)
    monkeypatch.setattr(short_maker, "STORIES_DIR", tmp_path / "stories")
    (tmp_path / "fonts").symlink_to(real_short.Path(__file__).resolve().parents[1] / "fonts")
    msgs = []
    res = short_maker.make_short("staying awake", "What If Lab", Writer(json.dumps(STORY), "[]"),
                                 progress=msgs.append, offline_clips=clips)
    assert "video_error" not in res
    out = tmp_path / "content" / res["slug"]
    import video_assembler as va
    assert va.get_video_dimensions(out / "final_edited.mp4") == (1080, 1920)
    meta = json.loads((out / "metadata.json").read_text())["youtube"]
    assert meta["title"] == STORY["upload"]["title"]
    assert (out / "notes.txt").read_text().startswith("What If Lab - ")
    assert (out / "sources.txt").exists() and any("Cutting" in m for m in msgs)


def test_autopilot_picks_short_engine_only_with_keys(monkeypatch):
    import autopilot

    chan = {"name": "What If Lab", "length": "short"}
    monkeypatch.delenv("PEXELS_API_KEY", raising=False)
    monkeypatch.delenv("PIXABAY_API_KEY", raising=False)
    assert not autopilot.uses_short_engine(chan)
    monkeypatch.setenv("PEXELS_API_KEY", "x")
    assert autopilot.uses_short_engine(chan)
    assert not autopilot.uses_short_engine({"name": "How They Profit", "length": "short"})  # long-format playbook
    assert not autopilot.uses_short_engine({"name": "What If Lab", "length": "long"})


def test_a_whole_autopilot_night_for_what_if_lab(tmp_path, monkeypatch):
    """Settings -> planned topic -> Short built with real clips -> waiting in the Review list with its checks."""
    import functools

    import autopilot
    import photo_short
    import playbook
    import producer
    import real_short
    import studio_api

    clips = tmp_path / "clips"
    clips.mkdir()
    for i in range(3):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30", "-t", "4",
                        "-pix_fmt", "yuv420p", str(clips / f"c{i}.mp4")], check=True)
    for name, fname in (("SETTINGS_FILE", "s.json"), ("STATE_FILE", "st.json")):
        monkeypatch.setattr(autopilot, name, tmp_path / fname)
    monkeypatch.setattr(autopilot, "TOKENS_DIR", tmp_path / "tokens")
    monkeypatch.setattr(playbook, "LEARNED_DIR", tmp_path / "learned")
    monkeypatch.setattr(producer, "CONTENT_ROOT", tmp_path / "content")
    monkeypatch.setattr(real_short, "APP", tmp_path)
    monkeypatch.setattr(short_maker, "APP_DIR", tmp_path)
    monkeypatch.setattr(short_maker, "STORIES_DIR", tmp_path / "stories")
    monkeypatch.setattr(short_maker, "make_short", functools.partial(short_maker.make_short, offline_clips=clips))
    (tmp_path / "fonts").symlink_to(real_short.Path(__file__).resolve().parents[1] / "fonts")
    monkeypatch.setattr(photo_short, "voice_lines", lambda texts, v, r: [np.sin(np.arange(24000) / 20).astype(np.float32) * 0.3
                                                                        for _ in texts])
    facts = json.dumps([{"claim": "After 17 hours reactions slow down", "check": "CDC drowsy driving page", "risk": "high"}])
    writer = Writer(json.dumps(STORY), "[]", facts)
    monkeypatch.setattr(studio_api, "make_writer", lambda engine, data: writer)
    monkeypatch.setenv("PEXELS_API_KEY", "x")  # the Short engine is used once a stock-video key is saved

    settings = autopilot.load_settings()
    chan = next(c for c in settings["channels"] if c["name"] == "What If Lab")
    assert chan["enabled"] and chan["publish"] == "review"
    st = autopilot.load_state()
    res = autopilot.make_one(chan, settings, st, lambda m: None)
    assert "video_error" not in res

    first_planned = playbook.queued_topics("What If Lab")[0]["title"]
    assert first_planned in writer.prompts[0]  # the night's topic came from the plan
    review = autopilot.review_list()
    assert len(review) == 1
    item = review[0]
    assert item["channel"] == "What If Lab" and item["title"] == STORY["upload"]["title"] and item["exists"]
    assert item["thumbs"] == [1] and "Sources:" in item["description"]
    assert item["facts"] and item["originality"].get("ok") is True
    assert autopilot._norm(first_planned) in autopilot.load_state()["channels"]["What If Lab"]["used"]
