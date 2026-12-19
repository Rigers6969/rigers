"""Assembles a finished, uploadable .mp4 from a produced video's voiceover
and found media - the piece the rest of this pipeline never did (it hands
back raw materials, not a video file).

v1, intentionally simple: the audio's total duration is split evenly
across every shot that has at least one kept image (shots with zero
images are skipped, same "even split" approach files/pipeline/stages/cut.py
already uses), each image gets a slow Ken Burns zoom for its slice, and
the slices are concatenated and muxed with the voiceover. If there are
too few images for the runtime (each would be held longer than
MAX_SHOT_SECONDS), the found images are cycled instead, alternating
zoom-in/zoom-out on repeats, rather than holding one static photo for
the whole video. With sync=True and a shot list that has anchors, sync.py
places every shot on the second its line is spoken instead.
"""
from __future__ import annotations

import csv
import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Callable, Optional

ProgressCB = Callable[[str], None]

WIDTH, HEIGHT, FPS = 1920, 1080, 30
ASPECT_SIZES = {"16:9": (1920, 1080), "9:16": (1080, 1920)}
MAX_ZOOM = 1.15  # 15% zoom over a segment's full duration
MIN_SHOT_SECONDS = 1.5  # a shot slice shorter than this looks like a flicker cut
MAX_SHOT_SECONDS = 12.0  # never hold one static image longer than this, however few were found


class AssemblyError(RuntimeError):
    pass


def _require_ffmpeg() -> None:
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        raise AssemblyError(
            "ffmpeg/ffprobe not found on PATH. Install ffmpeg (https://ffmpeg.org/download.html) "
            "and make sure it's on your PATH, then try again."
        )


def _run_ffmpeg(args: list[str], timeout: float, error_prefix: str) -> subprocess.CompletedProcess:
    """subprocess.run wrapper shared by every ffmpeg/ffprobe call here - a
    hung filter graph (we hit exactly this with an earlier version of the
    zoom-out effect) would otherwise block the background job forever."""
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise AssemblyError(f"{error_prefix}: timed out after {timeout:.0f}s.")
    if result.returncode != 0:
        raise AssemblyError(f"{error_prefix}: {result.stderr[-1500:]}")
    return result


def get_duration_seconds(path: Path) -> float:
    result = _run_ffmpeg(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        timeout=30, error_prefix=f"Could not read duration of {path}",
    )
    if not result.stdout.strip():
        raise AssemblyError(f"Could not read duration of {path}: empty ffprobe output.")
    return float(result.stdout.strip())


def get_video_dimensions(path: Path) -> tuple[int, int]:
    """Real (width, height) of an already-rendered video file - used
    instead of trusting the module's own WIDTH/HEIGHT constants, which
    are only the 16:9 default and wrong for a 9:16 short."""
    result = _run_ffmpeg(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
         "-of", "csv=s=x:p=0", str(path)],
        timeout=30, error_prefix=f"Could not read dimensions of {path}",
    )
    try:
        w, h = result.stdout.strip().split("x")
        return int(w), int(h)
    except ValueError:
        raise AssemblyError(f"Could not parse dimensions of {path}: {result.stdout!r}")


def top_image_per_shot(manifest_path: Path) -> list[tuple[str, Path]]:
    """Returns [(shot_id, image_path), ...] - each shot's best-ranked
    surviving image, in the order shots were first seen in the manifest
    (which follows the original shot list order)."""
    best_rank: dict[str, int] = {}
    best_path: dict[str, Path] = {}
    order: list[str] = []

    with manifest_path.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            shot_id = row["shot_id"]
            rank = int(row["rank"])
            if shot_id not in best_rank:
                order.append(shot_id)
            if shot_id not in best_rank or rank < best_rank[shot_id]:
                best_rank[shot_id] = rank
                best_path[shot_id] = Path(row["local_path"])

    return [(shot_id, best_path[shot_id]) for shot_id in order]


def _make_ken_burns_segment(
    image_path: Path, duration: float, out_path: Path, reverse: bool = False,
    width: int = WIDTH, height: int = HEIGHT,
) -> None:
    """reverse=True zooms out instead of in - used to give repeated
    occurrences of the same image (when there are fewer images than the
    runtime needs) some visual variety instead of looking like an
    identical clip pasted back to back. Implemented as a zoompan
    expression that starts at MAX_ZOOM and decreases, not ffmpeg's
    `reverse` filter - `reverse` needs to see the input's true EOF before
    it can emit anything, which never arrives with a `-loop 1` image
    input and hangs ffmpeg indefinitely."""
    n_frames = max(1, round(duration * FPS))
    zoom_step = (MAX_ZOOM - 1.0) / n_frames
    if reverse:
        zoom_expr = f"if(eq(on,0),{MAX_ZOOM},max(zoom-{zoom_step:.6f},1.0))"
    else:
        zoom_expr = f"min(zoom+{zoom_step:.6f},{MAX_ZOOM})"
    vf = (
        f"scale={width * 2}:{height * 2}:force_original_aspect_ratio=increase,"
        f"crop={width * 2}:{height * 2},"
        f"zoompan=z='{zoom_expr}':d={n_frames}:s={width}x{height}:fps={FPS},"
        f"format=yuv420p"
    )
    _run_ffmpeg(
        ["ffmpeg", "-y", "-loop", "1", "-i", str(image_path), "-t", f"{duration:.3f}",
         "-vf", vf, "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-threads", "2",
         "-pix_fmt", "yuv420p", str(out_path)],
        timeout=120, error_prefix=f"ffmpeg failed rendering {image_path.name}",
    )


VIDEO_EXTS = (".mp4", ".mov", ".webm", ".mkv")


def _make_clip_segment(clip_path: Path, duration: float, out_path: Path, offset: float = 0.0,
                       width: int = WIDTH, height: int = HEIGHT) -> None:
    """A stock video clip cut to `duration`, filling the frame (looped if the clip is shorter), no sound."""
    vf = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},fps={FPS},format=yuv420p"
    _run_ffmpeg(
        ["ffmpeg", "-y", "-stream_loop", "-1", "-ss", f"{offset:.2f}", "-i", str(clip_path), "-t", f"{duration:.3f}",
         "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-threads", "2",
         "-pix_fmt", "yuv420p", str(out_path)],
        timeout=180, error_prefix=f"ffmpeg failed cutting clip {clip_path.name}",
    )


def _make_segment(path: Path, duration: float, out_path: Path, reverse: bool = False,
                  width: int = WIDTH, height: int = HEIGHT) -> None:
    if Path(path).suffix.lower() in VIDEO_EXTS:
        _make_clip_segment(path, duration, out_path, offset=1.5 if reverse else 0.0, width=width, height=height)
    else:
        _make_ken_burns_segment(path, duration, out_path, reverse=reverse, width=width, height=height)


def _dynamic_durations(n: int, avg_seconds: float, short_range: tuple[float, float]) -> list[float]:
    """Varies segment length around avg_seconds instead of a flat identical
    duration per segment - a repeating short/long/medium pattern that
    mimics the mixed quick-cut/held-shot rhythm a style profile measured,
    rather than every segment being exactly the same length."""
    lo, hi = short_range
    lo, hi = max(MIN_SHOT_SECONDS, lo), max(MIN_SHOT_SECONDS, hi)
    multipliers = [0.6, 1.3, 0.9, 1.1, 0.7]
    raw = [max(lo, min(hi, avg_seconds * multipliers[i % len(multipliers)])) for i in range(n)]
    # Rescale so the segments still sum to n * avg_seconds exactly (the
    # caller uses that as the target total), preserving the relative shape.
    scale = (n * avg_seconds) / sum(raw)
    return [d * scale for d in raw]


def _sound_effects(video_dir: Path, total: float, tmp_dir: Path, report) -> Optional[Path]:
    """Whooshes on shot changes + hits on big numbers (sfx.py), or None if there's nothing to add."""
    import json

    try:
        import sfx

        cuts = json.loads((video_dir / "cut_plan.json").read_text(encoding="utf-8")).get("shot_starts", [])
        words_file = video_dir / "words.json"
        words = json.loads(words_file.read_text(encoding="utf-8")) if words_file.exists() else []
        out = tmp_dir / "sfx.wav"
        n = sfx.build_track(cuts, words, total, out)
        if n:
            report(f"Sound effects: {n} (whooshes on shot changes, hits on big numbers)")
            return out
    except Exception as exc:  # effects are a bonus - the video is still made without them
        report(f"Sound effects skipped ({type(exc).__name__}: {exc})")
    return None


def assemble_video(
    video_dir: Path, progress: Optional[ProgressCB] = None, style: Optional[dict] = None,
    aspect: str = "16:9", sync: bool = False,
) -> Path:
    """Builds video_dir/final.mp4 from video_dir/voiceover.mp3 and the best
    image per shot in video_dir/media/manifest.csv. Raises AssemblyError
    with a clear reason if either input is missing or ffmpeg fails.

    `style` is an optional profile from style_analyzer.py (measured pacing
    from a reference video) - when given, segment durations vary around
    its avg_shot_seconds instead of every shot getting an identical flat
    share of the runtime, and its avg_shot_seconds substitutes for
    MAX_SHOT_SECONDS as the per-image cap.

    `aspect` is "16:9" (the default, for full-length videos) or "9:16"
    (vertical, for Shorts/Reels) - see ASPECT_SIZES.

    `sync=True`: if the shot list has anchors (shot_anchors.json), each shot
    starts when the narrator reaches its line (sync.py) instead of the even
    split; anything missing falls back to the even split below."""
    def report(msg: str) -> None:
        if progress:
            progress(msg)

    width, height = ASPECT_SIZES.get(aspect, ASPECT_SIZES["16:9"])
    _require_ffmpeg()

    audio_path = video_dir / "voiceover.mp3"
    manifest_path = video_dir / "media" / "manifest.csv"
    if not audio_path.exists():
        raise AssemblyError("No voiceover.mp3 - generate the voiceover first.")
    if not manifest_path.exists():
        raise AssemblyError("No media manifest - run the media search first.")

    shots = top_image_per_shot(manifest_path)
    if not shots:
        raise AssemblyError("No shots have any kept media - nothing to build a video from.")

    report("Reading voiceover length...")
    total_duration = get_duration_seconds(audio_path)
    n_found = len(shots)
    natural_per_image = total_duration / n_found

    max_shot_seconds = MAX_SHOT_SECONDS
    if style and style.get("avg_shot_seconds"):
        # A reference style's pacing is a target cap, not a hard rule - it
        # only kicks in when it's actually tighter than our own default.
        max_shot_seconds = min(MAX_SHOT_SECONDS, style["avg_shot_seconds"] * 1.5)

    synced = None
    if sync:
        from sync import synced_segments

        pace = (style or {}).get("avg_shot_seconds") or min(MAX_SHOT_SECONDS, 6.0)
        synced = synced_segments(video_dir, total_duration, pace, report)
    if synced:
        segments = synced
    elif natural_per_image <= max_shot_seconds:
        if style and style.get("avg_shot_seconds"):
            short_range = tuple(style.get("shot_length_range") or (max_shot_seconds * 0.5, max_shot_seconds * 1.3))
            durations = _dynamic_durations(n_found, natural_per_image, short_range)
            segments = [(image_path, durations[i], False) for i, (_, image_path) in enumerate(shots)]
        else:
            # Enough images that each can just get its natural, even share
            # of the runtime - the common case with decent media coverage.
            segments = [(image_path, natural_per_image, False) for _, image_path in shots]
    else:
        # Too few images for the runtime (e.g. 1 image for a 12-minute
        # video) - holding one static photo for minutes looks broken, so
        # cap every segment at MAX_SHOT_SECONDS and cycle through the
        # images that were found, alternating zoom-in/zoom-out on repeats
        # so it doesn't look like the exact same clip pasted back to back.
        n_segments = max(n_found, math.ceil(total_duration / max_shot_seconds))
        seg_duration = total_duration / n_segments
        report(
            f"Only {n_found} image(s) found for a {total_duration:.0f}s video - "
            f"repeating them across {n_segments} segments (~{seg_duration:.1f}s each) "
            "instead of holding one static image for the whole runtime."
        )
        seen_counts: dict[int, int] = {}
        segments = []
        for i in range(n_segments):
            idx = i % n_found
            occurrence = seen_counts.get(idx, 0)
            seen_counts[idx] = occurrence + 1
            segments.append((shots[idx][1], seg_duration, occurrence % 2 == 1))

    with tempfile.TemporaryDirectory(dir=video_dir) as tmp:
        tmp_dir = Path(tmp)
        segment_paths: list[Path] = []

        # Shots are independent, so render several at once (one ffmpeg per 2 CPU threads) instead of one by one.
        from concurrent.futures import ThreadPoolExecutor, as_completed

        segment_paths = [tmp_dir / f"seg_{i:03d}.mp4" for i in range(1, len(segments) + 1)]
        workers = max(1, min(6, (os.cpu_count() or 2) // 2))
        report(f"Rendering {len(segments)} shots, {workers} at a time...")
        with ThreadPoolExecutor(max_workers=workers) as pool:
            jobs = [pool.submit(_make_segment, image_path, duration, seg_path, reverse=reverse, width=width, height=height)
                    for (image_path, duration, reverse), seg_path in zip(segments, segment_paths)]
            for done, job in enumerate(as_completed(jobs), start=1):
                job.result()
                report(f"Rendered shot {done}/{len(segments)}...")

        report("Combining shots...")
        concat_list = tmp_dir / "concat.txt"
        concat_list.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in segment_paths), encoding="utf-8"
        )
        silent_path = tmp_dir / "silent.mp4"
        _run_ffmpeg(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(silent_path)],
            timeout=60, error_prefix="ffmpeg failed combining shots",
        )

        report("Adding voiceover...")
        final_path = video_dir / "final.mp4"
        sfx_path = _sound_effects(video_dir, total_duration, tmp_dir, report) if synced else None
        if sfx_path:
            _run_ffmpeg(
                ["ffmpeg", "-y", "-i", str(silent_path), "-i", str(audio_path), "-i", str(sfx_path),
                 "-filter_complex", "[1:a][2:a]amix=inputs=2:duration=first:normalize=0[a]",
                 "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                 str(final_path)],
                timeout=180, error_prefix="ffmpeg failed adding audio",
            )
        else:
            _run_ffmpeg(
                ["ffmpeg", "-y", "-i", str(silent_path), "-i", str(audio_path),
                 "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final_path)],
                timeout=120, error_prefix="ffmpeg failed adding audio",
            )

    report("Done.")
    return final_path
