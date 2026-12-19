"""apply_edits finishes long videos at YouTube's loudness (-14 LUFS)."""
import re
import shutil
import subprocess

import pytest

import video_editor

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")


def _lufs(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])


def test_quiet_video_comes_out_at_youtube_loudness(tmp_path):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=gray:s=320x180:d=6",
                    "-f", "lavfi", "-i", "sine=frequency=300:duration=6,volume=0.02", "-shortest",
                    "-c:v", "libx264", "-c:a", "aac", str(tmp_path / "final.mp4")], check=True)
    assert _lufs(tmp_path / "final.mp4") < -30
    out = video_editor.apply_edits(tmp_path, graphics=False, grade="clean_bright")
    assert abs(_lufs(out) - (-14)) < 2
    out = video_editor.apply_edits(tmp_path, graphics=False, grade="clean_bright", loudness=False)
    assert _lufs(out) < -30
