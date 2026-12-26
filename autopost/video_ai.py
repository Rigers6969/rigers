"""AI Video Generation & Short Assembly Pipeline powered by fal.ai.

Supports both Image-to-Video (animating crisp keyframes) and Text-to-Video
(generating surreal Roblox+Pixar / 3D animated scenes from scratch), with:
  - Safe FAL_KEY loading from environment or repo-root .env (never printed)
  - Per-clip disk caching so re-edits never pay twice for generated video
  - Native 1080x1920 30 fps FFmpeg stitching + loudness normalization (-14 LUFS)
  - Bold yellow outlined 1-2 word viral captions (@dabolian3 / @ZelvaStudio style)
  - Expressive Edge-TTS narration with exact word-level caption timing
"""

from __future__ import annotations

import asyncio
import base64
import json
import os
import pathlib
import subprocess
import sys
import time
from dataclasses import dataclass
from typing import Any, Optional

import requests

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
FAL_QUEUE_BASE = "https://queue.fal.run"

MODEL_PRESETS: dict[str, dict[str, Any]] = {
    "hailuo-i2v": {
        "endpoint": "fal-ai/minimax/hailuo-02/standard/image-to-video",
        "mode": "i2v",
        "default_duration": "6",
    },
    "hailuo-t2v": {
        "endpoint": "fal-ai/minimax/hailuo-02/standard/text-to-video",
        "mode": "t2v",
        "default_duration": "6",
    },
    "kling-i2v": {
        "endpoint": "fal-ai/kling-video/v2.1/standard/image-to-video",
        "mode": "i2v",
        "default_duration": "5",
    },
    "wan-t2v": {
        "endpoint": "fal-ai/wan/v2.2-a14b/text-to-video",
        "mode": "t2v",
        "default_duration": "5",
    },
    "wan-i2v": {
        "endpoint": "fal-ai/wan-i2v",
        "mode": "i2v",
        "default_duration": "5",
    },
}


class FalError(RuntimeError):
    """Raised when a fal.ai request fails (auth, balance, timeout, or API error)."""


def load_fal_key(env_path: Optional[pathlib.Path] = None) -> str:
    """Load FAL_KEY from environment or .env file without ever printing it."""
    key = os.environ.get("FAL_KEY", "").strip()
    if key:
        return key

    path = env_path or (REPO_ROOT / ".env")
    if path.exists():
        for raw in path.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
            line = raw.lstrip("\ufeff").strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("FAL_KEY="):
                val = line.split("=", 1)[1].lstrip("\ufeff").strip().strip('"').strip("'")
                if val:
                    return val
            elif "=" not in line and ":" in line and len(line) >= 32:
                return line.lstrip("\ufeff").strip()
    raise FalError("FAL_KEY not found in environment or .env")


def _image_to_data_uri(image_path: pathlib.Path) -> str:
    ext = image_path.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext or 'png'}"
    b64 = base64.b64encode(image_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def generate_fal_image(
    prompt: str,
    out_path: pathlib.Path,
    *,
    endpoint: str = "fal-ai/flux-pro/v1.1",
    image_size: str = "portrait_16_9",
    force: bool = False,
) -> pathlib.Path:
    """Generate a crisp 9:16 keyframe image via fal.ai and cache it to disk."""
    out_path = pathlib.Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists() and out_path.stat().st_size > 10_000 and not force:
        print(f"  [cache] Reusing {out_path.name}")
        return out_path

    fal_key = load_fal_key()
    headers = {
        "Authorization": f"Key {fal_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "prompt": prompt,
        "image_size": image_size,
        "output_format": "jpeg",
        "safety_tolerance": "2",
    }
    url = f"https://fal.run/{endpoint}"
    print(f"  [fal-img] Generating {out_path.name} -> {endpoint} ...")
    resp = requests.post(url, headers=headers, json=payload, timeout=120)
    if resp.status_code >= 400:
        raise FalError(f"fal.ai image failed (HTTP {resp.status_code}): {resp.text[:300]}")
    data = resp.json()
    imgs = data.get("images") or []
    img_url = imgs[0].get("url") if imgs else (data.get("image") or {}).get("url")
    if not img_url:
        raise FalError(f"fal.ai image missing url: {str(data)[:300]}")
    with requests.get(img_url, stream=True, timeout=60) as dl:
        dl.raise_for_status()
        with open(out_path, "wb") as f:
            for chunk in dl.iter_content(chunk_size=65536):
                if chunk:
                    f.write(chunk)
    print(f"  [fal-img] Saved {out_path.name} ({out_path.stat().st_size / 1024:.0f} KB)")
    return out_path


def generate_fal_clip(
    prompt: str,
    out_path: pathlib.Path,
    *,
    preset: str = "hailuo-t2v",
    image_path: Optional[pathlib.Path] = None,
    aspect_ratio: str = "9:16",
    duration: Optional[str] = None,
    poll_interval: float = 3.0,
    timeout_s: float = 420.0,
    force: bool = False,
) -> pathlib.Path:
    """Submit a video generation job to fal.ai queue and save the resulting MP4."""
    out_path = pathlib.Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists() and out_path.stat().st_size > 10_000 and not force:
        print(f"  [cache] Reusing {out_path.name}")
        return out_path

    if preset not in MODEL_PRESETS:
        raise FalError(f"Unknown preset {preset!r}. Choose from {list(MODEL_PRESETS)}")

    cfg = MODEL_PRESETS[preset]
    endpoint = cfg["endpoint"]
    mode = cfg["mode"]
    dur = str(duration or cfg["default_duration"])

    payload: dict[str, Any] = {"prompt": prompt}

    if mode == "i2v":
        if not image_path or not pathlib.Path(image_path).exists():
            raise FalError(f"Preset {preset} requires an existing image_path")
        payload["image_url"] = _image_to_data_uri(pathlib.Path(image_path))
        if preset.startswith("hailuo"):
            payload["duration"] = dur
            payload["prompt_optimizer"] = True
        elif preset.startswith("kling"):
            payload["duration"] = dur
            payload["aspect_ratio"] = aspect_ratio
        elif preset == "wan-i2v":
            payload["aspect_ratio"] = aspect_ratio
    else:
        if preset.startswith("hailuo"):
            payload["duration"] = dur
            payload["prompt_optimizer"] = True
        elif preset == "wan-t2v":
            payload["aspect_ratio"] = aspect_ratio
            payload["resolution"] = "720p"

    fal_key = load_fal_key()
    headers = {
        "Authorization": f"Key {fal_key}",
        "Content-Type": "application/json",
    }

    submit_url = f"{FAL_QUEUE_BASE}/{endpoint}"
    print(f"  [fal] Submitting {out_path.name} -> {endpoint} ...")
    resp = requests.post(submit_url, headers=headers, json=payload, timeout=60)
    if resp.status_code >= 400:
        detail = resp.text[:400]
        raise FalError(f"fal.ai submit failed (HTTP {resp.status_code}): {detail}")

    data = resp.json()
    status_url = data.get("status_url")
    response_url = data.get("response_url")
    req_id = data.get("request_id", "unknown")

    if not status_url or not response_url:
        # Synchronous response fallback
        video_url = (data.get("video") or {}).get("url")
        if not video_url:
            raise FalError(f"Unexpected fal.ai response: {str(data)[:300]}")
    else:
        t0 = time.time()
        last_status = ""
        while True:
            if time.time() - t0 > timeout_s:
                raise FalError(f"fal.ai job {req_id} timed out after {timeout_s}s")
            time.sleep(poll_interval)
            st = requests.get(status_url, headers=headers, timeout=30)
            if st.status_code >= 400:
                raise FalError(f"fal.ai status check failed (HTTP {st.status_code}): {st.text[:300]}")
            sj = st.json()
            state = sj.get("status", "")
            if state != last_status:
                print(f"  [fal] {out_path.name} ({req_id[:8]}): {state} ({int(time.time() - t0)}s)")
                last_status = state
            if state == "COMPLETED":
                break
            if state in ("FAILED", "CANCELLED"):
                raise FalError(f"fal.ai job {req_id} {state}: {str(sj)[:300]}")

        res = requests.get(response_url, headers=headers, timeout=60)
        if res.status_code >= 400:
            raise FalError(f"fal.ai result fetch failed (HTTP {res.status_code}): {res.text[:300]}")
        rj = res.json()
        video_url = (rj.get("video") or {}).get("url")
        if not video_url:
            raise FalError(f"fal.ai result missing video.url: {str(rj)[:300]}")

    print(f"  [fal] Downloading {out_path.name} ...")
    with requests.get(video_url, stream=True, timeout=120) as dl:
        dl.raise_for_status()
        with open(out_path, "wb") as f:
            for chunk in dl.iter_content(chunk_size=65536):
                if chunk:
                    f.write(chunk)

    print(f"  [fal] Saved {out_path.name} ({out_path.stat().st_size / 1024:.0f} KB)")
    return out_path


@dataclass
class SceneSpec:
    id: str
    narration: str
    video_prompt: str
    image_path: Optional[pathlib.Path] = None
    preset: str = "hailuo-t2v"


async def _tts_with_words(text: str, mp3_path: pathlib.Path, voice: str = "en-US-AndrewMultilingualNeural", rate: str = "+12%") -> list[dict[str, Any]]:
    import edge_tts

    voices_to_try = [voice, "en-US-GuyNeural", "en-GB-RyanNeural"]
    last_err: Exception | None = None
    for attempt in range(4):
        v = voices_to_try[min(attempt, len(voices_to_try) - 1)]
        try:
            try:
                comm = edge_tts.Communicate(text, voice=v, rate=rate, boundary="WordBoundary")
            except TypeError:
                comm = edge_tts.Communicate(text, voice=v, rate=rate)
            words: list[dict[str, Any]] = []
            with open(mp3_path, "wb") as f:
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        words.append(
                            {
                                "text": chunk["text"],
                                "start": chunk["offset"] / 1e7,
                                "dur": chunk["duration"] / 1e7,
                            }
                        )
            if mp3_path.exists() and mp3_path.stat().st_size > 500:
                return words
        except Exception as e:
            last_err = e
            await asyncio.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Edge-TTS failed after retries: {last_err}")


def _ffprobe_duration(path: pathlib.Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def _fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _build_viral_ass(word_events: list[dict[str, Any]], ass_path: pathlib.Path) -> None:
    """Build bold yellow outlined 1-2 word ASS captions (@dabolian3 / @ZelvaStudio style)."""
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ViralYellow,Arial Black,88,&H002EE0FF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,9,4,2,60,60,490,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    # Group into punchy 1-2 word chunks (max ~13 chars)
    chunks: list[tuple[float, float, str]] = []
    i = 0
    while i < len(word_events):
        w1 = word_events[i]
        text = w1["text"]
        start = w1["start"]
        end = w1["start"] + max(0.18, w1["dur"])
        if i + 1 < len(word_events):
            w2 = word_events[i + 1]
            gap = w2["start"] - end
            cand = f"{text} {w2['text']}"
            if len(cand) <= 13 and gap < 0.25 and not text.endswith((".", "!", "?", ",")):
                text = cand
                end = w2["start"] + max(0.18, w2["dur"])
                i += 1
        chunks.append((start, end, text))
        i += 1

    # Prevent overlaps and add subtle pop-in animation
    lines = [header]
    for idx, (s, e, txt) in enumerate(chunks):
        if idx + 1 < len(chunks):
            next_s = chunks[idx + 1][0]
            e = min(e + 0.08, next_s)
        else:
            e += 0.15
        clean = txt.replace("{", "").replace("}", "")
        pop = r"{\fscx85\fscy85\t(0,70,\fscx106\fscy106)\t(70,130,\fscx100\fscy100)}"
        lines.append(f"Dialogue: 0,{_fmt_ass_time(s)},{_fmt_ass_time(e)},ViralYellow,,0,0,0,,{pop}{clean}\n")

    ass_path.write_text("".join(lines), encoding="utf-8")


def build_ai_short(
    out_dir: pathlib.Path,
    scenes: list[SceneSpec],
    *,
    voice: str = "en-US-AndrewMultilingualNeural",
    rate: str = "+12%",
) -> pathlib.Path:
    """Generate TTS + fal.ai clips for each scene, stitch at 1080x1920 30fps, add viral captions."""
    out_dir = pathlib.Path(out_dir)
    clips_dir = out_dir / "clips"
    audio_dir = out_dir / "audio"
    clips_dir.mkdir(parents=True, exist_ok=True)
    audio_dir.mkdir(parents=True, exist_ok=True)

    all_words: list[dict[str, Any]] = []
    norm_clips: list[pathlib.Path] = []
    audio_parts: list[pathlib.Path] = []
    cursor = 0.0

    # Generate all missing fal.ai clips in parallel (saves 4x wall-clock time!)
    from concurrent.futures import ThreadPoolExecutor

    raw_paths = [clips_dir / f"{idx:02d}_{sc.id}_raw.mp4" for idx, sc in enumerate(scenes, 1)]
    with ThreadPoolExecutor(max_workers=min(5, len(scenes))) as pool:
        futs = [
            pool.submit(
                generate_fal_clip,
                sc.video_prompt,
                raw_path,
                preset=sc.preset,
                image_path=sc.image_path,
            )
            for sc, raw_path in zip(scenes, raw_paths)
        ]
        for fut in futs:
            fut.result()

    for idx, (sc, raw_clip) in enumerate(zip(scenes, raw_paths), 1):
        print(f"\n=== Scene {idx}/{len(scenes)}: {sc.id} ===")
        mp3_path = audio_dir / f"{idx:02d}_{sc.id}.mp3"
        words = asyncio.run(_tts_with_words(sc.narration, mp3_path, voice=voice, rate=rate))
        aud_dur = _ffprobe_duration(mp3_path)
        seg_dur = aud_dur + 0.14  # tight viral pacing

        # Fallback word timing if TTS engine omitted WordBoundary events
        if not words:
            tokens = [tok for tok in sc.narration.split() if tok.strip()]
            total_w = sum(max(2, len(t)) for t in tokens) or 1
            t_pos = 0.04
            usable = max(0.3, aud_dur - 0.08)
            for tok in tokens:
                wdur = usable * (max(2, len(tok)) / total_w)
                words.append({"text": tok, "start": t_pos, "dur": wdur})
                t_pos += wdur

        # Pad audio slightly to match seg_dur
        wav_path = audio_dir / f"{idx:02d}_{sc.id}.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(mp3_path),
                "-af",
                f"apad=whole_dur={seg_dur:.3f}",
                "-ar",
                "48000",
                "-ac",
                "2",
                str(wav_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        audio_parts.append(wav_path)

        for w in words:
            all_words.append(
                {
                    "text": w["text"],
                    "start": cursor + w["start"],
                    "dur": w["dur"],
                }
            )
        cursor += seg_dur

        # Normalize clip to 1080x1920 30fps, exact seg_dur (speed-fit smoothly if needed)
        clip_dur = _ffprobe_duration(raw_clip)
        pts_factor = seg_dur / max(0.5, clip_dur)
        # Keep speed natural (0.7x .. 1.45x); otherwise trim/loop cleanly
        vf_parts = []
        if 0.72 <= pts_factor <= 1.45:
            vf_parts.append(f"setpts={pts_factor:.4f}*PTS")
        vf_parts.append("scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos")
        vf_parts.append("crop=1080:1920")
        vf_parts.append("fps=30")
        vf_parts.append("unsharp=3:3:0.35:3:3:0.0")
        vf = ",".join(vf_parts)

        norm_clip = clips_dir / f"{idx:02d}_{sc.id}_norm.mp4"
        cmd = ["ffmpeg", "-y"]
        if clip_dur < seg_dur and not (0.72 <= pts_factor <= 1.45):
            cmd += ["-stream_loop", "-1"]
        cmd += [
            "-i",
            str(raw_clip),
            "-t",
            f"{seg_dur:.3f}",
            "-vf",
            vf,
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            str(norm_clip),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        norm_clips.append(norm_clip)

    # Concat video + audio
    v_list = out_dir / "concat_video.txt"
    v_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in norm_clips), encoding="utf-8")
    a_list = out_dir / "concat_audio.txt"
    a_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in audio_parts), encoding="utf-8")

    stitched_v = out_dir / "stitched_video.mp4"
    stitched_a = out_dir / "stitched_audio.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(v_list), "-c", "copy", str(stitched_v)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(a_list), "-c", "copy", str(stitched_a)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Build ASS captions
    ass_path = out_dir / "captions.ass"
    _build_viral_ass(all_words, ass_path)
    ass_escaped = ass_path.as_posix().replace(":", r"\:")

    final_mp4 = out_dir / "final.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(stitched_v),
            "-i",
            str(stitched_a),
            "-vf",
            f"ass='{ass_escaped}'",
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=7",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-shortest",
            str(final_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Generate 2x3 contact sheet for instant visual review
    sheet_path = out_dir / "contact_sheet.jpg"
    dur = _ffprobe_duration(final_mp4)
    fps_sample = max(0.1, 6.0 / max(1.0, dur))
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(final_mp4),
            "-vf",
            f"fps={fps_sample:.4f},scale=360:-1,tile=3x2",
            "-frames:v",
            "1",
            str(sheet_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"\nDONE -> {final_mp4} ({dur:.1f}s)")
    return final_mp4


if __name__ == "__main__":
    # Quick CLI smoke test: python autopost/video_ai.py --check
    if "--check" in sys.argv:
        k = load_fal_key()
        print(f"FAL_KEY loaded OK (length={len(k)}, format={'valid' if ':' in k else 'unknown'})")
    else:
        print("Usage: python autopost/video_ai.py --check")
