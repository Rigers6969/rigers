"""Post-production edits on an already-assembled video: add background
music and/or burn in styled captions, without touching the script,
shots, metadata, voiceover, media, or re-running Produce at all.

Always rebuilds from video_dir/final.mp4 (the pristine output of
video_assembler.assemble_video) into video_dir/final_edited.mp4, so
re-applying with different options never stacks on top of a previous
edit - toggling captions off and re-applying genuinely removes them.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
from pathlib import Path
from typing import Callable, Optional

from video_assembler import HEIGHT, WIDTH, AssemblyError, _require_ffmpeg, _run_ffmpeg, get_video_dimensions

ProgressCB = Callable[[str], None]

APP_DIR = Path(__file__).resolve().parent
MUSIC_LIBRARY_DIR = APP_DIR / "content" / "_music"

# ASS colours are &HAABBGGRR (alpha, blue, green, red), not RGB - these
# are pre-converted so the values in code stay boring hex, not math.
CAPTION_STYLES = {
    "bold-white": {
        "label": "Bold White",
        "fontname": "Arial",
        "fontsize": 72,
        "primary": "&H00FFFFFF",       # white fill
        "outline_color": "&H00000000",  # black outline
        "bold": -1,
        "outline": 4,
        "shadow": 1,
        "alignment": 2,  # ASS: bottom-center
        "margin_v": 90,
    },
    "gold-highlight": {
        "label": "Gold Highlight",
        "fontname": "Arial",
        "fontsize": 72,
        "primary": "&H004BA2C9",  # the site's #c9a24b gold, in ASS BGR order
        "outline_color": "&H00000000",
        "bold": -1,
        "outline": 4,
        "shadow": 1,
        "alignment": 2,
        "margin_v": 90,
    },
    "short-center": {
        "label": "Centered (Shorts)",
        "fontname": "Arial",
        # No fixed fontsize - Shorts are 9:16 (1080x1920) while a fixed
        # pixel size tuned for 16:9 would read too small (relative to the
        # taller canvas) or too big (relative to the narrower one), so
        # this scales with the real video's width instead - see
        # build_ass_subtitles's fontsize_ratio fallback.
        "fontsize_ratio": 0.075,
        "primary": "&H00FFFFFF",
        "outline_color": "&H00000000",
        "bold": -1,
        "outline": 5,
        "shadow": 1,
        "alignment": 5,  # ASS: middle-center
        "margin_v": 0,
    },
}
DEFAULT_CAPTION_STYLE = "bold-white"


def list_music_library() -> list[str]:
    if not MUSIC_LIBRARY_DIR.exists():
        return []
    return sorted(
        p.name for p in MUSIC_LIBRARY_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg")
    )


def transcribe_words(audio_path: Path, model_size: str = "base", progress: Optional[ProgressCB] = None) -> list[dict]:
    """Real word-level timestamps via faster-whisper, run in-process
    (this already runs inside jobs.py's own background thread, unlike
    the Streamlit app's _whisper_worker.py subprocess)."""
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise AssemblyError(
            "faster-whisper is not installed - run: pip install faster-whisper"
        ) from exc

    if progress:
        progress(f"Loading Whisper model '{model_size}'...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)

    if progress:
        progress("Transcribing voiceover for captions...")
    segments_iter, _info = model.transcribe(
        str(audio_path), beam_size=1, vad_filter=True, word_timestamps=True  # greedy: ~2-3x faster, same words for clear narration
    )

    words: list[dict] = []
    for seg in segments_iter:
        for w in (seg.words or []):
            text = (w.word or "").strip()
            if text:
                words.append({"start": w.start, "end": w.end, "text": text})
    return words


def _group_words_into_captions(words: list[dict], max_words: int = 5, max_chars: int = 28) -> list[dict]:
    """Groups word-level timestamps into short on-screen caption chunks,
    each timed to when those words are actually spoken - reads far better
    than one subtitle card per full sentence."""
    captions: list[dict] = []
    current: list[dict] = []
    for w in words:
        current.append(w)
        text = " ".join(x["text"] for x in current)
        if len(current) >= max_words or len(text) >= max_chars:
            captions.append({"start": current[0]["start"], "end": current[-1]["end"], "text": text})
            current = []
    if current:
        captions.append({"start": current[0]["start"], "end": current[-1]["end"], "text": " ".join(x["text"] for x in current)})
    return captions


def _ass_time(seconds: float) -> str:
    seconds = max(0.0, seconds)
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h:d}:{m:02d}:{s:05.2f}"


def build_ass_subtitles(
    captions: list[dict], out_path: Path, style_name: str, width: int = WIDTH, height: int = HEIGHT,
) -> None:
    """width/height should be the real dimensions of the video these
    captions are burned into - PlayResX/Y (and short-center's fontsize,
    which has no fixed value) have to match the actual canvas, not just
    the 16:9 default, or a 9:16 short gets captions sized/positioned for
    the wrong resolution."""
    style = CAPTION_STYLES.get(style_name, CAPTION_STYLES[DEFAULT_CAPTION_STYLE])
    fontsize = style.get("fontsize") or round(width * style.get("fontsize_ratio", 0.0667))
    alignment = style.get("alignment", 2)
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,{style['fontname']},{fontsize},{style['primary']},&H000000FF,{style['outline_color']},&H00000000,{style['bold']},0,0,0,100,100,0,0,1,{style['outline']},{style['shadow']},{alignment},60,60,{style['margin_v']},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for cap in captions:
        text = cap["text"].upper().replace("\n", " ").strip()
        if not text:
            continue
        lines.append(f"Dialogue: 0,{_ass_time(cap['start'])},{_ass_time(cap['end'])},Caption,,0,0,0,,{text}\n")
    out_path.write_text("".join(lines), encoding="utf-8")


_CF = None


def clip_factory_styles():
    """Clip Factory's caption styles (viral captions, zoom punch-ins, saved style presets). Clip Factory sits
    next to this app in the same folder; when it isn't there, only the classic styles above are offered."""
    global _CF
    if _CF is None:
        _CF = False
        for folder in (APP_DIR.parent / "clip-factory", APP_DIR / "clip-factory"):
            path = folder / "styles.py"
            if path.exists():
                try:
                    spec = importlib.util.spec_from_file_location("clip_factory_styles", path)
                    mod = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(mod)
                    _CF = mod
                except Exception:
                    _CF = False
                break
    return _CF or None


def caption_options() -> list[dict]:
    """Every caption style to pick from: the classic ones, Clip Factory's viral ones and your saved presets."""
    opts = [{"id": k, "label": v["label"]} for k, v in CAPTION_STYLES.items()]
    cf = clip_factory_styles()
    if cf:
        opts += [{"id": k, "label": v} for k, v in cf.LABELS.items()]
        opts += [{"id": "preset:" + n, "label": f"Preset: {n}"} for n in sorted(cf.load_presets())]
    return opts


def resolve_look(caption_style: str, caption_size: str = "m", zooms: bool = False) -> tuple[str, str, bool, str]:
    """(style, size, zooms, position) - a "preset:<name>" choice is turned into the preset's own settings."""
    position = "auto"
    cf = clip_factory_styles()
    if caption_style.startswith("preset:") and cf:
        st = (cf.load_presets().get(caption_style[7:]) or {}).get("settings") or {}
        caption_style = {"simple": "bold-white", "pop": "hormozi"}.get(st.get("captions"), st.get("captions") or DEFAULT_CAPTION_STYLE)
        caption_size = st.get("capSize", caption_size)
        zooms = bool(st.get("zooms", zooms))
        position = st.get("capPos", "auto")
    return caption_style, caption_size, zooms, position


LOOK_FILE = APP_DIR / "video_look.json"
LOOK_DEFAULTS = {"caption_style": "short-center", "caption_size": "m", "zooms": False, "long_captions": False,
                 "grade": "doc_warm"}

# Colour grades: one ffmpeg filter each. "lut:<file>" uses a .cube LUT from the luts/ folder instead.
LUT_DIR = APP_DIR / "luts"
GRADES = {
    "none": ("No grade", ""),
    "doc_warm": ("Documentary warm", "eq=contrast=1.07:saturation=1.05,colorbalance=rs=0.03:bs=-0.03:rh=0.03:bh=-0.03,vignette=PI/5"),
    "money_gold": ("Money gold", "eq=contrast=1.12:saturation=0.92,colorbalance=rm=0.05:gm=0.02:bm=-0.07:rh=0.05:bh=-0.05,vignette=PI/4"),
    "teal_orange": ("Teal & orange (movie)", "colorbalance=rs=-0.06:bs=0.07:rh=0.07:bh=-0.07,eq=contrast=1.1:saturation=1.12"),
    "cold_thriller": ("Cold thriller", "eq=contrast=1.15:saturation=0.8:brightness=-0.02,colorbalance=rs=-0.03:bs=0.07:bm=0.04,vignette=PI/4"),
    "vintage_film": ("Vintage film", "curves=preset=vintage,eq=saturation=0.85,noise=alls=7:allf=t,vignette=PI/4"),
    "clean_bright": ("Clean & bright", "eq=contrast=1.05:brightness=0.02:saturation=1.1,unsharp=5:5:0.4"),
    "black_white": ("Black & white drama", "hue=s=0,eq=contrast=1.25,vignette=PI/4"),
}


def grade_options() -> list[dict]:
    """The colour grades to pick from, plus any .cube LUT files in the luts/ folder."""
    opts = [{"id": k, "label": v[0]} for k, v in GRADES.items()]
    if LUT_DIR.exists():
        opts += [{"id": "lut:" + p.name, "label": f"LUT: {p.stem}"} for p in sorted(LUT_DIR.glob("*.cube"))]
    return opts


def grade_filter(grade: str) -> str:
    if (grade or "").startswith("lut:"):
        lut = LUT_DIR / Path(grade[4:]).name
        return f"lut3d=file='{_ffmpeg_subtitle_path_arg(lut)}'" if lut.exists() else ""
    return GRADES.get(grade or "none", GRADES["none"])[1]


def load_look() -> dict:
    """How finished videos look (used when a video is produced): caption style, size, zooms, captions on long videos."""
    try:
        data = json.loads(LOOK_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    return {k: data.get(k, v) for k, v in LOOK_DEFAULTS.items()}


def save_look(changes: dict) -> dict:
    look = load_look()
    if isinstance(changes.get("caption_style"), str) and changes["caption_style"]:
        look["caption_style"] = changes["caption_style"][:80]
    if changes.get("caption_size") in ("s", "m", "l", "xl"):
        look["caption_size"] = changes["caption_size"]
    for k in ("zooms", "long_captions"):
        if k in changes:
            look[k] = bool(changes[k])
    if isinstance(changes.get("grade"), str) and (changes["grade"] in GRADES or changes["grade"].startswith("lut:")):
        look["grade"] = changes["grade"][:120]
    LOOK_FILE.write_text(json.dumps(look, indent=1), encoding="utf-8")
    return look


def _ffmpeg_subtitle_path_arg(ass_path: Path) -> str:
    """ffmpeg's subtitles filter takes its file path as a filter option
    value, where ':' and '\\' need their own escaping (a Windows drive
    letter like D:\\... breaks the filter's own option-separator syntax
    otherwise) - this is ffmpeg's own documented workaround, not a guess."""
    posix_like = str(ass_path).replace("\\", "/")
    escaped = posix_like.replace(":", "\\:")
    return escaped


def _loudness(src: Path, work_dir: Path, report) -> Path:
    """The same video at YouTube's loudness (-14 LUFS, peaks under -1.5 dB); the picture is copied untouched.
    Returns src unchanged if ffmpeg can't do it - a quieter video beats no video."""
    out = work_dir / "loud.mp4"
    report("Setting the volume to YouTube's level...")
    try:
        _run_ffmpeg(["ffmpeg", "-y", "-i", str(src), "-map", "0:v", "-map", "0:a?", "-c:v", "copy",
                     "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                     "-movflags", "+faststart", str(out)],
                    timeout=600, error_prefix="ffmpeg failed setting the volume")
        return out
    except Exception as exc:
        report(f"Volume step skipped ({exc}).")
        return src


def apply_edits(
    video_dir: Path,
    add_captions: bool = False,
    caption_style: str = DEFAULT_CAPTION_STYLE,
    whisper_model: str = "base",
    music_path: Optional[Path] = None,
    music_volume_db: float = -18.0,
    progress: Optional[ProgressCB] = None,
    caption_size: str = "m",
    zooms: bool = False,
    graphics: bool = True,
    grade: str = "none",
    known_words: Optional[list] = None,
    loudness: bool = True,
    outro_title: str = "",
) -> Path:
    """Always starts fresh from video_dir/final.mp4 and writes
    video_dir/final_edited.mp4 - never edits final.mp4 itself, so it
    stays a clean base to re-derive from on the next Apply.

    loudness: finish with YouTube's loudness (-14 LUFS). YouTube turns loud videos
    down but never turns quiet ones up, so without this a video sounds weaker than
    the ones next to it - the music mix halves the voice.

    outro_title: the channel name - adds the 12-second end-screen outro (outro.py). Long videos only."""
    def report(msg: str) -> None:
        if progress:
            progress(msg)

    _require_ffmpeg()
    base_path = video_dir / "final.mp4"
    if not base_path.exists():
        raise AssemblyError("No final.mp4 yet - assemble the video first.")

    out_path = video_dir / "final_edited.mp4"
    marker = video_dir / "end_screen.json"  # tells the Review card the last seconds are free for YouTube's end screen
    marker.unlink(missing_ok=True)

    caption_style, caption_size, zooms, position = resolve_look(caption_style, caption_size, zooms)
    cf = clip_factory_styles()
    if caption_style in ("none", ""):
        add_captions = False
    zooms = bool(zooms and cf)
    grade_vf = grade_filter(grade)
    if not add_captions and not music_path and not zooms and not graphics and not grade_vf and not outro_title:
        shutil.copyfile(base_path, out_path)
        report("Done.")
        return out_path

    work_dir = video_dir / "_edit_tmp"
    work_dir.mkdir(exist_ok=True)
    current_input = base_path

    try:
        if grade_vf:  # colour grade first, so captions and graphics keep their own colours
            report("Colour grading...")
            graded_path = work_dir / "graded.mp4"
            _run_ffmpeg(["ffmpeg", "-y", "-i", str(current_input), "-vf", grade_vf + ",format=yuv420p",
                         "-c:v", "libx264", "-preset", "faster", "-crf", "20", "-c:a", "copy", str(graded_path)],
                        timeout=600, error_prefix="ffmpeg failed colour grading")
            current_input = graded_path
        words = []
        if add_captions or zooms or graphics:
            voiceover_path = video_dir / "voiceover.mp3"
            if known_words is not None:  # the caller already knows when each word is said - no Whisper needed
                words = known_words
            elif not voiceover_path.exists():
                raise AssemblyError("No voiceover.mp3 to transcribe for captions.")
            else:
                words = transcribe_words(voiceover_path, whisper_model, progress)
            if not words:
                report("No speech detected for captions - skipping captions.")
            elif add_captions or zooms:
                real_width, real_height = get_video_dimensions(base_path)
                duration = words[-1]["end"] + 1
                viral = bool(cf) and caption_style in cf.LABELS
                ass_path = None
                if add_captions:
                    ass_path = work_dir / "captions.ass"
                    if viral:  # Clip Factory's caption styles
                        ass_path.write_text(cf.make_ass(words, real_width, real_height, caption_style, caption_size,
                                                        position if real_height > real_width else "auto"), encoding="utf-8")
                    else:
                        build_ass_subtitles(_group_words_into_captions(words), ass_path, caption_style,
                                            width=real_width, height=real_height)
                chain, cur = "", "0:v"
                if zooms:  # punch-ins on the big moments (fewer on long videos)
                    moments = cf.zoom_moments(words, duration, gap=2.5 if duration < 120 else 8.0)
                    chain, cur = cf.zoom_filter(real_width, real_height, moments, "0:v", "vz"), "vz"
                if ass_path:
                    subs = f"subtitles='{_ffmpeg_subtitle_path_arg(ass_path)}'"
                    if viral:
                        subs += f":fontsdir='{_ffmpeg_subtitle_path_arg(cf.FONTS_DIR)}'"
                    chain += (";" if chain else "") + f"[{cur}]{subs}[v]"
                else:
                    chain += ";[vz]null[v]"
                report("Burning in captions..." if ass_path else "Adding zoom punch-ins...")
                captioned_path = work_dir / "captioned.mp4"
                _run_ffmpeg(
                    ["ffmpeg", "-y", "-i", str(current_input), "-filter_complex", chain,
                     "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "faster", "-crf", "20",
                     "-pix_fmt", "yuv420p", "-c:a", "copy", str(captioned_path)],
                    timeout=max(300, duration * 4), error_prefix="ffmpeg failed burning in captions",
                )
                current_input = captioned_path

        if graphics and words:
            # animated money counters / dates / percentages when the narrator says them
            try:
                from story_graphics import add_graphics

                gw, gh = get_video_dimensions(current_input)
                graphics_path = work_dir / "graphics.mp4"
                if add_graphics(current_input, words, graphics_path, gw, gh, work_dir, report):
                    current_input = graphics_path
            except Exception as exc:  # graphics are a bonus - never lose the video over them
                report(f"Story graphics skipped ({exc}).")

        if music_path:
            report("Mixing in background music...")
            mixed_path = work_dir / "mixed.mp4"
            volume_factor = 10 ** (music_volume_db / 20)
            _run_ffmpeg(
                ["ffmpeg", "-y", "-i", str(current_input),
                 "-stream_loop", "-1", "-i", str(music_path),
                 "-filter_complex",
                 f"[1:a]volume={volume_factor:.4f}[music];"
                 "[0:a][music]amix=inputs=2:duration=first:dropout_transition=2[aout]",
                 "-map", "0:v", "-map", "[aout]",
                 "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                 str(mixed_path)],
                timeout=300, error_prefix="ffmpeg failed mixing in music",
            )
            current_input = mixed_path

        if outro_title:
            try:
                from outro import OUTRO_SECONDS, append_outro

                current_input = append_outro(current_input, outro_title, music_path, work_dir, report)
                marker.write_text(json.dumps({"seconds": OUTRO_SECONDS}), encoding="utf-8")
            except Exception as exc:  # the video is complete without it
                report(f"End screen skipped ({exc}).")

        if loudness and current_input != base_path:
            current_input = _loudness(current_input, work_dir, report)
        shutil.copyfile(current_input, out_path)
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)

    report("Done.")
    return out_path
