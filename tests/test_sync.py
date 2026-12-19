"""sync.py: anchors found in Whisper words, shots placed on their lines, long shots split at the channel pace."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

import sync


def W(text, step=0.4):
    return [{"start": round(i * step, 2), "end": round(i * step + 0.3, 2), "text": w} for i, w in enumerate(text.split())]


def test_find_anchor_tolerates_punctuation_and_misheard_words():
    words = [sync._norm(w) for w in "Costco sells you a hot dog. But the real business, is the card in your wallet".split()]
    assert sync.find_anchor(words, "But the real business is") == 6
    assert sync.find_anchor(words, "the REAL bizness is the card") == 7  # one misheard word still matches
    assert sync.find_anchor(words, "something never said at all") is None


def test_anchor_times_interpolates_missing_and_starts_at_zero():
    words = W("one two three four five six seven eight nine ten eleven twelve")
    times = sync.anchor_times(["two three", "nothing like this", "nine ten"], words, total=6.0)
    assert times[0] == 0.0 and times[2] == pytest.approx(3.2)
    assert 0.0 < times[1] < times[2]  # the missing one lands between its neighbours


def test_anchor_times_never_go_backwards():
    words = W("alpha beta gamma delta alpha beta")
    times = sync.anchor_times(["alpha", "delta", "beta"], words, total=3.0)
    assert times == sorted(times)


def test_plan_segments_covers_total_and_splits_long_shots(tmp_path):
    a, b = tmp_path / "a.jpg", tmp_path / "b.jpg"
    shots = [{"start": 0.0, "media": [a]}, {"start": 2.0, "media": [b, a]}]
    segs = sync.plan_segments(shots, total=20.0, pace=4.0)
    assert sum(d for _, d, _ in segs) == pytest.approx(20.0)
    assert segs[0] == (a, 2.0, False)
    assert len(segs) >= 4 and all(d >= sync.MIN_SEG for _, d, _ in segs)  # 18 s shot cut into pieces
    assert {p for p, _, _ in segs[1:]} == {a, b}  # cycles the shot's own pictures


def test_plan_segments_merges_flicker_cuts(tmp_path):
    a, b = tmp_path / "a.jpg", tmp_path / "b.jpg"
    segs = sync.plan_segments([{"start": 0.0, "media": [a]}, {"start": 4.9, "media": [b]}], total=5.0, pace=4.0)
    assert len(segs) == 1 and segs[0][1] == pytest.approx(5.0)


def _manifest(video_dir, rows):
    media = video_dir / "media"
    media.mkdir(parents=True, exist_ok=True)
    lines = ["shot_id,rank,local_path"] + [f"{sid},{rank},{path}" for sid, rank, path in rows]
    (media / "manifest.csv").write_text("\n".join(lines), encoding="utf-8")


def test_synced_segments_from_files(tmp_path):
    imgs = []
    for i in range(3):
        p = tmp_path / f"i{i}.jpg"
        p.write_bytes(b"x")
        imgs.append(p)
    _manifest(tmp_path, [("shot-001", 1, imgs[0]), ("shot-002", 1, imgs[1]), ("shot-003", 1, imgs[2])])
    (tmp_path / "shot_anchors.json").write_text(json.dumps(["one two", "five six", "nine ten"]))
    (tmp_path / "words.json").write_text(json.dumps(W("one two three four five six seven eight nine ten", 1.0)))
    segs = sync.synced_segments(tmp_path, total=10.0, pace=6.0)
    assert [round(d, 1) for _, d, _ in segs] == [4.0, 4.0, 2.0]
    assert [p for p, _, _ in segs] == imgs


def test_no_anchors_means_no_sync(tmp_path):
    assert sync.synced_segments(tmp_path, 10.0, 5.0) is None


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_assemble_video_uses_synced_cuts(tmp_path):
    from PIL import Image

    import video_assembler as va

    imgs = []
    for i, color in enumerate(["red", "green", "blue"]):
        p = tmp_path / f"i{i}.png"
        Image.new("RGB", (640, 360), color).save(p)
        imgs.append(p)
    _manifest(tmp_path, [(f"shot-00{i + 1}", 1, p) for i, p in enumerate(imgs)])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=9",
                    str(tmp_path / "voiceover.mp3")], check=True)
    (tmp_path / "shot_anchors.json").write_text(json.dumps(["a b", "e f", "i j"]))
    (tmp_path / "words.json").write_text(json.dumps(W("a b c d e f g h i", 1.0)))
    msgs = []
    out = va.assemble_video(tmp_path, progress=msgs.append, sync=True)
    assert out.exists() and any("synced" in m for m in msgs)
    assert va.get_duration_seconds(out) == pytest.approx(9.0, abs=0.3)


class PlanWriter:
    def __init__(self, reply):
        self.reply, self.prompts = reply, []

    def _call_model(self, prompt, max_tokens=0):
        self.prompts.append(prompt)
        return self.reply


def test_generate_shot_plan_returns_anchors_and_falls_back():
    import producer

    w = PlanWriter(json.dumps([{"at": "Costco sells you", "shot": "hot dog"}, {"at": "But the card", "shot": "wallet"}]))
    shots, anchors = producer.generate_shot_plan(w, "Costco sells you a hot dog. But the card...")
    assert shots == ["hot dog", "wallet"] and anchors == ["Costco sells you", "But the card"]
    assert "word for word" in w.prompts[0]
    shots, anchors = producer.generate_shot_plan(PlanWriter(json.dumps(["hot dog", "wallet"])), "x")
    assert shots == ["hot dog", "wallet"] and anchors == []


def test_sfx_plan_spaces_whooshes_and_hits_numbers(tmp_path):
    import numpy as np

    import sfx

    ev = sfx.plan([0.0, 3.0, 8.0, 9.0, 20.0], [{"kind": "money", "start": 12.0}], total=30.0)
    whooshes = [t for t, n, _ in ev if n == "whoosh"]
    assert whooshes == [2.75, 8.75, 19.75]  # 0.0 is the start, 8.0 is too close to 3.0, 9.0 is 6 s after it
    assert "ching" in [n for _, n, _ in ev]
    track = sfx.render(ev, 30.0)
    assert len(track) == 30 * sfx.SR and abs(np.abs(track).max() - sfx.PEAK) < 1e-3
    out = sfx.write_wav(track, tmp_path / "s.wav")
    assert out.stat().st_size > 30 * sfx.SR * 2


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_assembled_video_gets_sound_effects(tmp_path):
    from PIL import Image

    import video_assembler as va

    imgs = []
    for i in range(3):
        p = tmp_path / f"i{i}.png"
        Image.new("RGB", (320, 180), (80 * i, 40, 90)).save(p)
        imgs.append(p)
    _manifest(tmp_path, [(f"shot-00{i + 1}", 1, p) for i, p in enumerate(imgs)])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=300:duration=20",
                    str(tmp_path / "voiceover.mp3")], check=True)
    (tmp_path / "shot_anchors.json").write_text(json.dumps(["w0 w1", "w7 w8", "w14 w15"]))
    (tmp_path / "words.json").write_text(json.dumps(W(" ".join(f"w{i}" for i in range(20)), 1.0)))
    msgs = []
    out = va.assemble_video(tmp_path, progress=msgs.append, sync=True)
    assert any("Sound effects: 2" in m for m in msgs), msgs
    assert va.get_duration_seconds(out) == pytest.approx(20.0, abs=0.3)
