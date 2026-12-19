"""quality_checks.py: look-alike detection against the channel's recent videos, and the fact list."""
import json
import os
import time

import quality_checks as qc


def _video(root, slug, channel, script, title, age=0):
    d = root / slug
    d.mkdir(parents=True)
    (d / "notes.txt").write_text(f"{channel} - {title}\n")
    (d / "script.txt").write_text(script)
    (d / "metadata.json").write_text(json.dumps({"youtube": {"title": title}}))
    t = time.time() - age
    os.utime(d, (t, t))
    return d


def test_recent_videos_only_this_channel_newest_first(tmp_path):
    _video(tmp_path, "a", "What If Lab", "old one", "Old", age=100)
    _video(tmp_path, "b", "What If Lab", "new one", "New", age=1)
    _video(tmp_path, "c", "How They Profit", "other", "Other")
    vids = qc.recent_videos("What If Lab", tmp_path)
    assert [v["title"] for v in vids] == ["New", "Old"]
    assert qc.recent_videos("What If Lab", tmp_path, exclude="b")[0]["title"] == "Old"


BOILER = "Welcome to the lab where we answer the questions you always wondered about. Smash that like button now. "


def test_originality_flags_templates_and_same_openings():
    prev = [{"slug": f"v{i}", "title": "Why Chewing Gum Is So Bad" if i == 2 else f"Video number {i}", "script": BOILER + f"Today the subject is number {i} and it is unique {i}."}
            for i in range(4)]
    templ = qc.originality(BOILER + "Today the subject is gum and it is sticky.", prev, title="Why Chewing Gum Is Bad")
    assert not templ["ok"] and templ["opening_clash"] and templ["title_clash"].startswith("Why Chewing Gum")
    assert any("smash that like" in p for p in templ["repeated_phrases"])
    fresh = qc.originality("Costco sells a hot dog for a dollar fifty. The real money is the card in your wallet.", prev,
                           title="How Costco Really Makes Money")
    assert fresh["ok"] and fresh["compared"] == 4


def test_channel_title_templates_are_not_clashes():
    prev = [{"slug": "a", "title": "How Costco Really Makes Money", "script": "x y z"}]
    assert qc.originality("a b c", prev, title="How Google Really Makes Money")["title_clash"] is None
    assert qc.originality("a b c", prev, title="How Costco Really Makes Money Now")["title_clash"]


def test_what_if_openings_are_not_clashes_when_topics_differ():
    prev = [{"slug": "a", "title": "", "script": "What happens if you swallow chewing gum? It doesn't stay seven years."}]
    rep = qc.originality("What happens if you stay awake for twenty-four hours? Your reactions slow down.", prev)
    assert rep["opening_clash"] is None


class Writer:
    def _call_model(self, prompt, max_tokens=0):
        assert "fact-checker" in prompt
        return json.dumps([{"claim": "Costco has 76 million members", "check": "Costco 10-K", "risk": "medium"},
                           {"claim": "The hot dog costs $1.50", "check": "Costco food court menu", "risk": "high"}])


def test_fact_list_sorted_by_risk_with_absolute_words(tmp_path):
    script = "The hot dog costs $1.50. Costco has 76 million members. This trick always works for everyone."
    facts = qc.fact_list(Writer(), script, "How They Profit")
    assert facts[0]["risk"] == "high" and any("always works" in f["claim"] for f in facts)
    qc.save(tmp_path, {"ok": True}, facts)
    assert "[HIGH] The hot dog costs $1.50" in (tmp_path / "FACTS_TO_CHECK.txt").read_text()
    assert json.loads((tmp_path / "checks.json").read_text())["originality"]["ok"]
