"""outro.py: 12 seconds for YouTube's end screen, joined to the video without re-encoding it."""
import shutil
import subprocess

import pytest

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")


def _make(path, seconds=6, size="1280x720", rate=30):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc2=size={size}:rate={rate}:d={seconds}",
                    "-f", "lavfi", "-i", f"sine=frequency=300:duration={seconds}", "-shortest",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(path)], check=True)


def test_long_video_gets_an_end_screen(tmp_path):
    import video_assembler as va
    import video_editor

    vdir = tmp_path / "John's videos" / "htp costco"   # spaces and an apostrophe, like a Windows user folder
    vdir.mkdir(parents=True)
    _make(vdir / "final.mp4")
    music = tmp_path / "music.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=500:duration=40", str(music)], check=True)
    msgs = []
    out = video_editor.apply_edits(vdir, graphics=False, grade="clean_bright", music_path=music,
                                   outro_title="How They Profit", progress=msgs.append)
    assert va.get_duration_seconds(out) == pytest.approx(18.0, abs=0.6), msgs
    assert any("end screen" in m for m in msgs) and not any("skipped" in m.lower() for m in msgs), msgs
    # the outro has sound (the music fading) and the picture is the darkened last frame
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_name",
                            "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout
    assert "aac" in probe
    frame = tmp_path / "f.png"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "14", "-i", str(out), "-frames:v", "1", str(frame)], check=True)
    from PIL import Image, ImageStat
    assert ImageStat.Stat(Image.open(frame).convert("L")).mean[0] < 90  # darkened
    assert (vdir / "end_screen.json").exists()  # the Review card shows the end-screen tip
    video_editor.apply_edits(vdir, graphics=False, grade="clean_bright")
    assert not (vdir / "end_screen.json").exists()  # edited again without the outro: tip gone


def test_no_outro_for_shorts_or_when_not_asked(tmp_path):
    import video_assembler as va
    import video_editor

    _make(tmp_path / "final.mp4", size="360x640")
    out = video_editor.apply_edits(tmp_path, graphics=False, grade="clean_bright")
    assert va.get_duration_seconds(out) == pytest.approx(6.0, abs=0.4)


def test_outro_failure_keeps_the_video(tmp_path, monkeypatch):
    import outro
    import video_assembler as va
    import video_editor

    _make(tmp_path / "final.mp4")
    monkeypatch.setattr(outro, "build_outro", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    msgs = []
    out = video_editor.apply_edits(tmp_path, graphics=False, grade="clean_bright", outro_title="X", progress=msgs.append)
    assert va.get_duration_seconds(out) == pytest.approx(6.0, abs=0.4)
    assert any("End screen skipped (boom)" in m for m in msgs)
