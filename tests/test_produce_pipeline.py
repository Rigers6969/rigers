"""produce_video end to end with a fake AI writer, a fake voice and generated pictures - real ffmpeg editing.

Checks the new pieces work together: playbook in the prompts, anchored shot list, cuts synced to the voice,
sound effects, originality + fact checks, and the captions step reusing the Whisper words."""
import json
import shutil
import subprocess

import pytest

SCRIPT = ("Costco sells you a hot dog for a dollar fifty and barely makes anything on it. "
          "So how is it one of the most successful retailers on Earth? "
          "The real business is the card in your wallet. Members pay every year, and most of them renew. "
          "Then there is Kirkland, the store brand that shoppers trust. "
          "And the hot dog? It is the promise that keeps you coming back.")


from studio import BaseScriptWriter


class FakeWriter(BaseScriptWriter):
    def __init__(self):
        self.prompts = []

    def _call_model(self, prompt, max_tokens=0):
        self.prompts.append(prompt)
        low = prompt.lower()
        if "split it into" in low and "chapters" in low:
            return json.dumps([{"title": "The cheap hot dog", "starts_with": "Costco sells you a hot dog"},
                               {"title": "The membership", "starts_with": "The real business is the card"}])
        if "fact-checker" in low:
            return json.dumps([{"claim": "hot dog costs $1.50", "check": "Costco food court", "risk": "high"}])
        if "opening hooks" in low or "write 5 different opening" in low:
            return json.dumps(["Welcome back everyone"])  # worse than the script's own opening: kept as is
        if "word for word" in low:
            return json.dumps([{"at": "Costco sells you a hot dog", "shot": "hot dog close up"},
                               {"at": "The real business is the card", "shot": "membership card wallet"},
                               {"at": "Then there is Kirkland", "shot": "store shelves"},
                               {"at": "And the hot dog", "shot": "food court"}])
        if "social media manager" in low:
            return json.dumps({"youtube": {"title": "How Costco Really Makes Money", "description": "d", "tags": ["costco"]},
                               "instagram": {"caption": "c", "hashtags": ["a"]}, "facebook": {"text": "t", "hashtags": ["a"]}})
        if "outline" in low:
            return "1. The card"
        return SCRIPT


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_produce_video_long_with_sync_sfx_and_checks(tmp_path, monkeypatch):
    from PIL import Image

    import obsidian_export
    import producer
    import pro_thumbnails
    import sync
    import video_editor
    from shotsource import pipeline

    monkeypatch.setattr(producer, "CONTENT_ROOT", tmp_path / "content")

    def fake_voice(text, voice, out, progress=None):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=220:duration=24",
                        str(out)], check=True)
    monkeypatch.setattr(producer, "synthesize_speech", fake_voice)

    def fake_media(shots_path, output_dir_override=None, progress=None, portrait=False):
        out = tmp_path / "content" / "m"
        out.mkdir(parents=True, exist_ok=True)
        shots = pipeline.parse_shots(shots_path)
        rows = ["shot_id,rank,local_path"]
        for i, sh in enumerate(shots):
            for r in (1, 2):
                p = out / f"{sh.id}_{r}.png"
                Image.new("RGB", (320, 180), (40 * i, 30 * r, 120)).save(p)
                rows.append(f"{sh.id},{r},{p}")
        media = tmp_path / "media_manifest"
        media.mkdir(exist_ok=True)
        man = media / "manifest.csv"
        man.write_text("\n".join(rows))
        dest = __import__("pathlib").Path(output_dir_override)
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "manifest.csv").write_text("\n".join(rows))
        return dest / "manifest.csv"
    monkeypatch.setattr(pipeline, "run_pipeline", fake_media)

    words = [{"start": i * 0.4, "end": i * 0.4 + 0.3, "text": w} for i, w in enumerate(SCRIPT.split())]
    monkeypatch.setattr(sync, "voice_words", lambda d, progress=None, model="base": (d / "words.json").write_text(json.dumps(words)) and words)
    monkeypatch.setattr(producer, "_auto_pick_music", lambda *a: None)
    seen = {}
    monkeypatch.setattr(video_editor, "apply_edits", lambda d, **kw: seen.update(kw))
    monkeypatch.setattr(pro_thumbnails, "make_thumbnails", lambda *a, **k: None)
    monkeypatch.setattr(obsidian_export, "write_video_note", lambda *a, **k: None)
    monkeypatch.setattr(obsidian_export, "update_index", lambda *a, **k: None)

    w = FakeWriter()
    msgs = []
    res = producer.produce_video("How Costco makes money", "How They Profit", w, target_words=80, length="long",
                                 progress=msgs.append)
    assert not res.get("video_error"), res
    vdir = tmp_path / "content" / res["slug"]
    # playbook went into the script prompts
    assert any(p.startswith("CHANNEL PLAYBOOK") for p in w.prompts)
    # anchored shot list -> synced cuts + sound effects
    assert json.loads((vdir / "shot_anchors.json").read_text())[1] == "The real business is the card"
    assert any("Cuts synced to the voice" in m for m in msgs), msgs
    assert any("Sound effects" in m for m in msgs)
    assert json.loads((vdir / "cut_plan.json").read_text())["shot_starts"][0] == 0.0
    # checks written, captions step got the cached words
    checks = json.loads((vdir / "checks.json").read_text())
    assert checks["originality"]["ok"] and checks["facts"][0]["risk"] == "high"
    assert seen["known_words"] == words
    # chapters were asked for; a 24-second video is too short for them, so none are added
    assert any("Chapters: not enough" in m for m in msgs), msgs
    assert "Chapters:" not in json.loads((vdir / "metadata.json").read_text())["youtube"]["description"]
    import video_assembler as va
    assert va.get_duration_seconds(vdir / "final.mp4") == pytest.approx(24.0, abs=0.5)
