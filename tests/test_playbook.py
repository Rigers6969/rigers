"""playbook.py: guide text, pacing, scoring, learning loop, reference summaries, and the wiring into scripts."""
import json
from datetime import datetime

import playbook


def _isolate(monkeypatch, tmp_path):
    monkeypatch.setattr(playbook, "LEARNED_DIR", tmp_path / "learned")


def test_every_playbook_is_complete():
    names = playbook.all_channels()
    assert {"How They Profit", "What If Lab", "The Forgotten Lab"} <= set(names)
    for name in names:
        pb = playbook.load(name)
        assert len(pb["references"]) == 5
        for ref in pb["references"]:
            assert all(ref.get(k) for k in ("name", "hook", "script", "voice", "editing", "take"))
        assert pb["script"]["structure"] and pb["hook"]["rules"] and pb["voice"]["edge_tts"]


def test_guide_includes_rules_and_lessons(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    assert playbook.guide("No Such Channel") == ""
    playbook.save_learned("What If Lab", {"lessons": [{"text": "Put the number in the title"}], "measured": {}})
    g = playbook.guide("What If Lab")
    assert "What happens if" in g and "Put the number in the title" in g
    hook = playbook.guide("What If Lab", "hook")
    assert "Put the number in the title" in hook and "Structure:" not in hook


def test_editing_pace_prefers_measured(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    assert playbook.editing_pace("How They Profit") == 4.0  # "3-5" in the playbook
    playbook.save_learned("How They Profit", {"measured": {"sec_per_cut": 3.2}})
    assert playbook.editing_pace("How They Profit") == 3.2


def test_score_videos_ranks_by_views_per_day():
    today = datetime(2026, 12, 18)
    vids = [{"id": "a", "view_count": 1000, "upload_date": "20261208"},   # 100/day
            {"id": "b", "view_count": 1000, "upload_date": "20261118"},   # ~33/day
            {"id": "c", "view_count": 5000, "upload_date": "20261208"}]   # 500/day
    ranked = playbook.score_videos(vids, today)
    assert [v["id"] for v in ranked] == ["c", "a", "b"] and ranked[1]["score"] == 1.0


class FakeWriter:
    def __init__(self):
        self.prompts = []

    def _call_model(self, prompt, max_tokens=0):
        self.prompts.append(prompt)
        return json.dumps(["Open with the company name and a number", "Keep it under 9 minutes"])


def test_learn_adds_lessons_and_waits_for_enough_videos(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    vids = [{"id": f"v{i}", "slug": f"s{i}", "title": f"Video {i}", "opening": "x", "words": 100} for i in range(5)]
    monkeypatch.setattr(playbook, "own_videos", lambda ch: vids[:2])
    assert playbook.learn("How They Profit", writer=FakeWriter())["lessons"] == []

    monkeypatch.setattr(playbook, "own_videos", lambda ch: [dict(v) for v in vids])
    stats = lambda vid: {"view_count": 100 * (int(vid[1]) + 1), "upload_date": "20261201", "duration": 500}
    w = FakeWriter()
    out = playbook.learn("How They Profit", writer=w, stats_fn=stats)
    assert out["lessons"] == ["Open with the company name and a number", "Keep it under 9 minutes"]
    assert out["best"] == "Video 4" and "Video 4" in w.prompts[0]
    learned = playbook.load_learned("How They Profit")
    assert len(learned["lessons"]) == 2 and not playbook.learning_due("How They Profit")
    assert "Keep it under 9 minutes" in playbook.guide("How They Profit")


def test_summarize_studies():
    studies = [{"meta": {"title": "A"}, "stats": {"words_per_sec": 3.0, "sec_per_cut": 1.5, "hook_is_question": True, "duration": 35},
                "formula": {"hook_type": "Question to viewer", "retention_tricks": ["open loop"]}},
               {"meta": {"title": "B"}, "stats": {"words_per_sec": 2.0, "sec_per_cut": 2.5, "hook_is_question": False, "duration": 40},
                "formula": {"hook_type": "question to viewer", "retention_tricks": ["open loop", "twist"]}}]
    m = playbook.summarize_studies(studies)
    assert m["words_per_sec"] == 2.5 and m["sec_per_cut"] == 2.0 and m["hook_question_share"] == 0.5
    assert m["hook_types"] == ["question to viewer"] and m["tricks"][0] == "open loop"


def test_script_writer_uses_the_guide():
    from studio import BaseScriptWriter

    class W(BaseScriptWriter):
        def __init__(self):
            self.prompts = []

        def _call_model(self, prompt, max_tokens):
            self.prompts.append(prompt)
            return "1. Part one" if "outline" in prompt.lower() else "word " * 120

    w = W()
    w.generate_script("Costco", target_words=100, guide="CHANNEL PLAYBOOK for X")
    assert all(p.startswith("CHANNEL PLAYBOOK for X") for p in w.prompts)
    assert not any("psychology educator" in p for p in w.prompts)


def test_topic_queue_comes_before_research(monkeypatch, tmp_path):
    import autopilot
    import researcher

    q = playbook.queued_topics("What If Lab")
    assert len(q) >= 14 and all(t["title"] and t["angle"] for t in q)
    called = []
    monkeypatch.setattr(researcher, "research_channel", lambda *a, **k: called.append(1) or {"topics": [{"title": "News", "angle": "a"}], "failed": []})
    monkeypatch.setattr(researcher, "load_channels", lambda: [{"name": "What If Lab"}])
    st = {"channels": {}}
    assert autopilot.pick_topic({"name": "What If Lab"}, st, lambda m: None)["title"] == q[0]["title"]
    st = {"channels": {"What If Lab": {"used": [autopilot._norm(t["title"]) for t in q]}}}
    assert autopilot.pick_topic({"name": "What If Lab"}, st, lambda m: None)["title"] == "News" and called


def test_ai_refills_topics_when_the_plan_runs_out(monkeypatch, tmp_path):
    import autopilot
    import researcher

    _isolate(monkeypatch, tmp_path)
    q = playbook.queued_topics("The Forgotten Lab")
    prompts = []

    class W:
        def _call_model(self, prompt, max_tokens):
            prompts.append(prompt)
            return json.dumps([{"title": q[0]["title"], "angle": "dupe of a planned one"},
                               {"title": "The Doctor Who Discovered Insulin's Cousin", "angle": "x"},
                               {"title": "The Woman Who Mapped the Ocean Floor", "angle": "y"}])

    monkeypatch.setattr(researcher, "research_channel",
                        lambda *a, **k: {"topics": [{"title": "Scientists discover new frog", "angle": "a"}], "failed": []})
    used = [autopilot._norm(t["title"]) for t in q]
    st = {"channels": {"The Forgotten Lab": {"used": used}}}
    t = autopilot.pick_topic({"name": "The Forgotten Lab"}, st, lambda m: None, writer=W())
    assert t["title"] == "The Doctor Who Discovered Insulin's Cousin"  # the AI's on-format topic, not the news
    assert "Scientists discover new frog" in prompts[0] and "Forgotten Lab" in prompts[0]
    queue = playbook.queued_topics("The Forgotten Lab")
    assert len(queue) == len(q) + 2  # the duplicate was dropped, the 2 new ones kept for later nights
    assert (tmp_path / "learned" / "the_forgotten_lab.topics.json").exists()
    # next night: the second new topic, without asking the AI again
    st["channels"]["The Forgotten Lab"]["used"].append(autopilot._norm(t["title"]))
    assert autopilot.pick_topic({"name": "The Forgotten Lab"}, st, lambda m: None, writer=W())["title"] == \
        "The Woman Who Mapped the Ocean Floor"
    assert len(prompts) == 1


def test_refill_failure_falls_back_to_news(monkeypatch, tmp_path):
    import autopilot
    import researcher

    _isolate(monkeypatch, tmp_path)
    q = playbook.queued_topics("How They Profit")

    class Broken:
        def _call_model(self, prompt, max_tokens):
            raise RuntimeError("no credit")

    monkeypatch.setattr(researcher, "load_channels", lambda: [])  # never added on the Research page
    monkeypatch.setattr(researcher, "research_channel", lambda ch, *a, **k: {"topics": [{"title": f"{ch['name']} news", "angle": "a"}], "failed": []})
    st = {"channels": {"How They Profit": {"used": [autopilot._norm(t["title"]) for t in q]}}}
    msgs = []
    t = autopilot.pick_topic({"name": "How They Profit"}, st, msgs.append, writer=Broken())
    assert t["title"] == "How They Profit news"  # built-in research settings used
    assert any("couldn't write new topics" in m for m in msgs)
