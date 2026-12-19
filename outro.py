"""The end-screen outro for long videos: 12 quiet seconds after the narration for YouTube's end screen.

YouTube lets you put "watch next" and Subscribe boxes on the last 5-20 seconds of a video.
Without an outro those boxes would cover the narrator's last sentence, so the video gets
12 extra seconds: its last picture, blurred and darker, the channel name, and the music
fading out. In YouTube Studio: Editor -> End screen -> a template with 1 video + Subscribe.

The outro is encoded exactly like the main video (size, frame rate, time base, audio
format), so the two are joined without re-encoding the whole video. Any problem -> the
video is kept as it was, without an outro.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, Optional

from video_assembler import _run_ffmpeg, get_duration_seconds

APP_DIR = Path(__file__).resolve().parent
FONT = APP_DIR / "fonts" / "Anton-Regular.ttf"
OUTRO_SECONDS = 12.0


def _probe(path: Path) -> dict:
    out = _run_ffmpeg(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)], timeout=30,
                      error_prefix="Could not read the video").stdout
    streams = json.loads(out).get("streams", [])
    v = next(s for s in streams if s.get("codec_type") == "video")
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    num, den = (v.get("r_frame_rate") or "30/1").split("/")
    tb = (v.get("time_base") or "1/15360").split("/")[1]
    return {"w": int(v["width"]), "h": int(v["height"]), "fps": round(int(num) / max(1, int(den)), 3),
            "timescale": tb, "rate": int((a or {}).get("sample_rate") or 48000), "ch": int((a or {}).get("channels") or 2),
            "audio": a is not None}


def outro_picture(frame: Path, out: Path, title: str, w: int, h: int) -> Path:
    """The last frame, blurred and darkened, with the channel name and a thank-you line."""
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

    img = Image.open(frame).convert("RGB").resize((w, h))
    img = img.filter(ImageFilter.GaussianBlur(max(6, w // 60)))
    img = ImageEnhance.Brightness(img).enhance(0.42)
    d = ImageDraw.Draw(img)
    try:
        big = ImageFont.truetype(str(FONT), max(24, w // 14))
        small = ImageFont.truetype(str(FONT), max(14, w // 40))
    except OSError:
        big = small = ImageFont.load_default()
    d.text((w // 2, int(h * 0.16)), title.upper(), font=big, fill=(255, 255, 255), anchor="mm")
    d.text((w // 2, int(h * 0.16) + max(24, w // 14)), "THANKS FOR WATCHING", font=small, fill=(235, 196, 72), anchor="mm")
    img.save(out)
    return out


def build_outro(video: Path, title: str, music: Optional[Path], work_dir: Path, seconds: float = OUTRO_SECONDS) -> Path:
    info = _probe(video)
    frame = work_dir / "outro_frame.png"
    _run_ffmpeg(["ffmpeg", "-y", "-sseof", "-0.6", "-i", str(video), "-frames:v", "1", str(frame)], timeout=60,
                error_prefix="Could not read the last frame")
    pic = outro_picture(frame, work_dir / "outro.png", title, info["w"], info["h"])
    layout = "mono" if info["ch"] == 1 else "stereo"
    fade = f"afade=t=in:d=1.5,afade=t=out:st={seconds - 4:.2f}:d=4"
    if music and Path(music).exists():  # the same music the video used, fading out
        audio = ["-stream_loop", "-1", "-ss", "15", "-i", str(music)]
        af = f"volume=0.35,{fade},aformat=sample_rates={info['rate']}:channel_layouts={layout}"
    else:
        audio = ["-f", "lavfi", "-i", f"anullsrc=r={info['rate']}:cl={layout}"]
        af = f"aformat=sample_rates={info['rate']}:channel_layouts={layout}"
    out = work_dir / "outro.mp4"
    _run_ffmpeg(["ffmpeg", "-y", "-loop", "1", "-framerate", str(info["fps"]), "-i", str(pic), *audio,
                 "-t", f"{seconds:.2f}", "-map", "0:v", "-map", "1:a", "-af", af,
                 "-c:v", "libx264", "-preset", "faster", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(info["fps"]),
                 "-video_track_timescale", info["timescale"], "-c:a", "aac", "-b:a", "192k",
                 "-ar", str(info["rate"]), "-ac", str(info["ch"]), str(out)],
                timeout=300, error_prefix="Could not make the outro")
    return out


def append_outro(video: Path, title: str, music: Optional[Path], work_dir: Path,
                 report: Callable[[str], None] = lambda m: None, seconds: float = OUTRO_SECONDS) -> Path:
    """video + outro as a new file in work_dir. Raises if the join doesn't come out right (caller keeps the original)."""
    if not _probe(video)["audio"]:
        raise RuntimeError("the video has no sound track")
    report(f"Adding a {seconds:.0f}-second end screen...")
    outro = build_outro(video, title, music, work_dir, seconds)
    lst = work_dir / "outro_list.txt"
    quoted = (p.resolve().as_posix().replace("'", "'\\''") for p in (video, outro))  # a ' in a folder name
    lst.write_text("".join(f"file '{q}'\n" for q in quoted), encoding="utf-8")
    joined = work_dir / "with_outro.mp4"
    _run_ffmpeg(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(joined)],
                timeout=300, error_prefix="Could not join the outro")
    want = get_duration_seconds(video) + seconds
    got = get_duration_seconds(joined)
    if abs(got - want) > 1.0:
        raise RuntimeError(f"joined video is {got:.1f}s, expected {want:.1f}s")
    return joined
