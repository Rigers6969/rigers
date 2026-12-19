"""chapters.py: section names placed on the narration's word times, cleaned to YouTube's chapter rules."""
import json

import chapters


def _words(n_sentences=12, per=10, sec=0.45):
    """A narration of numbered sentences: 'Part three begins with word ...'"""
    words, t = [], 0.0
    names = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
    for i in range(n_sentences):
        for w in ["Part", names[i], "begins", "with", "these"] + ["word"] * (per - 5):
            words.append({"start": round(t, 2), "end": round(t + 0.3, 2), "text": w})
            t += sec
        t += 3.0  # pauses so the parts are long enough for chapters
    return words


def test_stamp_format():
    assert chapters.stamp(0) == "0:00" and chapters.stamp(65.9) == "1:05" and chapters.stamp(3729) == "1:02:09"


def test_place_follows_youtube_rules():
    words = _words()
    total = words[-1]["end"]
    sections = [{"title": "Intro", "starts_with": "whatever"},
                {"title": "Too soon", "starts_with": "Part two begins with these"},       # < 30 s after 0:00: dropped
                {"title": "The turn", "starts_with": "Part five begins with these"},
                {"title": "Not in the script", "starts_with": "zebra quantum lettuce"},  # not found: dropped
                {"title": "The reveal", "starts_with": "Part nine begins with these"},
                {"title": "", "starts_with": "Part ten begins"}]                          # no title: dropped
    out = chapters.place(sections, words, total)
    assert [t for _, t in out] == ["Intro", "The turn", "The reveal"]
    assert out[0][0] == 0.0 and all(b[0] - a[0] >= 30 for a, b in zip(out, out[1:]))
    assert chapters.place(sections[:3], words, total) == []  # only 2 left: YouTube needs 3


def test_description_block_replaced_not_doubled():
    ch = [(0.0, "Intro"), (75.0, "The card"), (200.0, "Kirkland")]
    d = chapters.add_to_description("How Costco makes money.\n\n#business", ch)
    assert d.endswith("Chapters:\n0:00 Intro\n1:15 The card\n3:20 Kirkland")
    d2 = chapters.add_to_description(d, [(0.0, "Start"), (90.0, "Card"), (210.0, "Brand")])
    assert d2.count("Chapters:") == 1 and "0:00 Start" in d2 and "1:15 The card" not in d2 and "#business" in d2


def test_make_chapters_with_writer(tmp_path):
    words = _words()
    (tmp_path / "words.json").write_text(json.dumps(words))

    class W:
        def _call_model(self, prompt, max_tokens):
            assert "How They Profit" in prompt
            return json.dumps([{"title": "Intro", "starts_with": "Part one"}, {"title": "Middle", "starts_with": "Part five begins"},
                               {"title": "End", "starts_with": "Part ten begins with"}])
    out = chapters.make_chapters(W(), "script", "How They Profit", tmp_path)
    assert [t for _, t in out] == ["Intro", "Middle", "End"]
    assert json.loads((tmp_path / "chapters.json").read_text())[1]["title"] == "Middle"
