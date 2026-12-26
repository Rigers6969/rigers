"""@sharmabrothers00-style 2.5D Bean-Character Viral Story Short via fal.ai.

Topic: How British spies hid real escape kits inside Monopoly board games (WW2).
Style: Cute round-headed 2D/2.5D bean characters with thick black outlines,
expressive eyebrows, stick limbs, and comic icons inside cozy 3D/2.5D cutaway rooms,
with bold WHITE ALL-CAPS captions + YELLOW highlight on punch words.
Cost: ~$1.55 total (1 Flux Pro anchor + 4 Flux Kontext locked + 5 Hailuo-02 i2v).
"""
from __future__ import annotations

import asyncio
import base64
from concurrent.futures import ThreadPoolExecutor
import pathlib
import subprocess
import sys

import requests

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))

from autopost.video_ai import (
    FalError,
    _ffprobe_duration,
    _fmt_ass_time,
    _tts_with_words,
    generate_fal_clip,
    generate_fal_image,
    load_fal_key,
)

OUT_DIR = REPO_ROOT / "content" / "ai-bean-monopoly-escape"
FRAMES_DIR = OUT_DIR / "frames"
CLIPS_DIR = OUT_DIR / "clips"
AUDIO_DIR = OUT_DIR / "audio"

BEAN_STYLE = (
    "Stylized 2.5D indie animated cartoon diorama (like OverSimplified meets cozy 3D dollhouse room). "
    "Cute round-headed cartoon bean characters with large circular white-beige heads, thick crisp black ink outlines, "
    "simple expressive dot eyes and bold eyebrows, oval capsule bodies, and thin dark stick arms and legs. "
    "Warm hand-painted 3D cutaway interior room with soft shadows, cel-shaded cartoon props, crisp clean look, "
    "zero text, zero watermarks, vertical 9:16 composition."
)

PUNCH_WORDS = {
    "BOARD", "GAME.", "MONOPOLY", "APPROVED", "NIGHT,", "PEEL", "SILK", "MAP",
    "COMPASS", "REAL", "CASH", "35,000", "SOLDIERS", "ESCAPED", "NEVER",
}

SHOTS = [
    {
        "id": "01_guard_box",
        "narration": "In 1941, British spies smuggled real escape kits into enemy camps using a children's board game.",
        "image_prompt": (
            f"{BEAN_STYLE} Inside a cozy dimly lit 1941 inspection room with warm lamp light and a window showing blue dusk sky, "
            "a grumpy cute round-headed cartoon bean guard wearing a grey uniform cap, thick black mustache, and grey coat "
            "leans over a wooden table squinting suspiciously at a colorful classic board game box with a red comic exclamation icon above his head."
        ),
        "video_prompt": (
            "Smooth 2.5D indie cartoon animation preserving the exact round-headed bean character with thick black outlines. "
            "The mustached bean guard narrows his eyebrows suspiciously, leans closer over the wooden table, and taps the colorful "
            "board game box with his thin stick arm while the overhead lamp sways gently. Slow smooth camera zoom in."
        ),
    },
    {
        "id": "02_guard_approves",
        "narration": "Imagine you're the guard checking a care package. You shake the box, count the fake paper bills — nothing suspicious. You stamp it approved.",
        "kontext_prompt": (
            "Keep the EXACT same 2.5D cute round-headed bean cartoon art style and the EXACT same mustached grey-uniformed bean guard "
            "from this image. Now the bean guard is smiling casually and holding up colorful play money bills in one stick hand "
            "while stamping a bright green checkmark on the board game box on the wooden table, with a floating cartoon question mark icon fading away. "
            "Same cozy lamp-lit cutaway room, thick crisp black outlines, zero text."
        ),
        "video_prompt": (
            "Smooth 2.5D indie cartoon animation preserving the exact round-headed bean guard. "
            "The guard shrugs casually, flips through the colorful play money bills with his stick hands, nods happily, "
            "and slams a stamp onto the board game box with a cheerful bounce. Crisp playful 2.5D camera drift."
        ),
    },
    {
        "id": "03_night_peel",
        "narration": "That night, every light goes out. The prisoners huddle around the board in the dark — and peel open the corner of the cardboard.",
        "kontext_prompt": (
            "Keep the EXACT same 2.5D cute round-headed bean cartoon art style with thick black outlines and stick limbs from this image. "
            "Change the scene to a cozy nighttime cutaway wooden barracks room lit by one glowing candle on a table, blue starry night outside the window. "
            "Three cute round-headed cartoon bean prisoners in simple blue-grey sweaters huddle wide-eyed with excited smiles around the open board game "
            "on the table as one of them peels back the top corner of the cardboard board, with golden comic sparkle stars popping out. Zero text."
        ),
        "video_prompt": (
            "Smooth 2.5D indie cartoon animation preserving the exact round-headed bean characters. "
            "In the warm candlelight, the three wide-eyed bean prisoners lean in excitedly as one carefully peels back the corner "
            "of the board game cardboard and golden sparkles shimmer out. Cozy nighttime shadows, smooth push-in camera."
        ),
    },
    {
        "id": "04_hidden_kit",
        "narration": "Hidden inside the board: a real silk map that never rustles, a real compass disguised as a metal piece, and real cash tucked under the fake bills.",
        "kontext_prompt": (
            "Keep the EXACT same 2.5D cute hand-painted cartoon diorama style with thick crisp black outlines from this image. "
            "Show a dramatic close-up looking down at the peeled-open board game on the candlelit wooden table: tucked inside the hollow cardboard layer "
            "is a glowing folded silk map, a shiny golden miniature compass next to a tiny metal game token, and real folded green banknotes hidden "
            "under colorful play money, surrounded by bright yellow comic sparkles and a glowing golden key icon. Zero text."
        ),
        "video_prompt": (
            "Smooth 2.5D indie cartoon animation. Close-up on the open board game as a thin dark stick hand lifts out the glowing "
            "folded silk map and shiny golden compass from inside the hollow cardboard while golden comic sparkles twinkle brightly "
            "in the warm candlelight. Smooth cinematic camera orbit."
        ),
    },
    {
        "id": "05_escape_night",
        "narration": "Over 35,000 soldiers escaped using a simple board game — and the guards never suspected a thing.",
        "kontext_prompt": (
            "Keep the EXACT same 2.5D cute round-headed bean cartoon art style, the exact same mustached grey-uniformed bean guard, "
            "and the cute bean prisoners with thick black outlines from this image. "
            "Show a wide cutaway dollhouse view of the wooden building at night under a big bright moon: on the left room the mustached bean guard "
            "is fast asleep snoring with floating comic Zzz bubbles beside the open board game box; on the right side outside in the moonlit yard, "
            "the three cute bean prisoners are happily tiptoeing away into the night with tiny glowing compasses. Zero text."
        ),
        "video_prompt": (
            "Smooth 2.5D indie cartoon animation preserving the exact cutaway dollhouse room and round-headed bean characters. "
            "Inside the left room, the mustached guard snores peacefully with bobbing comic Zzz bubbles beside the board game. "
            "Outside in the moonlit night, the three cute bean characters tiptoe swiftly away smiling and looking back. Smooth wide pan."
        ),
    },
]


def _run_kontext(ref_uri: str, name: str, prompt: str) -> pathlib.Path:
    out = FRAMES_DIR / name
    if out.exists() and out.stat().st_size > 20_000:
        print(f"  [cache] Reusing {name}")
        return out
    fal_key = load_fal_key()
    headers = {"Authorization": f"Key {fal_key}", "Content-Type": "application/json"}
    payload = {
        "prompt": prompt,
        "image_url": ref_uri,
        "aspect_ratio": "9:16",
        "output_format": "jpeg",
        "safety_tolerance": "5",
    }
    print(f"  [kontext] Generating {name} ...")
    r = requests.post("https://fal.run/fal-ai/flux-pro/kontext", headers=headers, json=payload, timeout=120)
    if r.status_code >= 400:
        raise FalError(f"Kontext failed ({r.status_code}): {r.text[:300]}")
    d = r.json()
    img_url = (d.get("images") or [{}])[0].get("url")
    with requests.get(img_url, stream=True, timeout=60) as dl:
        dl.raise_for_status()
        with open(out, "wb") as f:
            for c in dl.iter_content(65536):
                if c:
                    f.write(c)
    print(f"  [kontext] Saved {name} ({out.stat().st_size / 1024:.0f} KB)")
    return out


def _build_sharma_ass(word_events: list[dict], ass_path: pathlib.Path) -> None:
    """Bold WHITE ALL-CAPS 1-2 word captions with YELLOW highlight on punch words (@sharmabrothers00 style)."""
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: SharmaWhite,Arial Black,84,&H00FFFFFF,&H002EE0FF,&H00000000,&H90000000,-1,0,0,0,100,100,1,0,1,10,4,2,60,60,510,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    chunks: list[tuple[float, float, str]] = []
    i = 0
    while i < len(word_events):
        w1 = word_events[i]
        text = w1["text"].upper()
        start = w1["start"]
        end = w1["start"] + max(0.16, w1["dur"])
        if i + 1 < len(word_events):
            w2 = word_events[i + 1]
            gap = w2["start"] - end
            cand = f"{text} {w2['text'].upper()}"
            if len(cand) <= 13 and gap < 0.22 and not text.endswith((".", "!", "?", ",")):
                text = cand
                end = w2["start"] + max(0.16, w2["dur"])
                i += 1
        chunks.append((start, end, text))
        i += 1

    lines = [header]
    for idx, (s, e, txt) in enumerate(chunks):
        if idx + 1 < len(chunks):
            e = min(e + 0.06, chunks[idx + 1][0])
        else:
            e += 0.14
        parts = []
        for tok in txt.split():
            clean_tok = tok.strip(".,!?:;\"'")
            if clean_tok in PUNCH_WORDS or tok in PUNCH_WORDS:
                parts.append(r"{\c&H002EE0FF&}" + tok + r"{\c&H00FFFFFF&}")
            else:
                parts.append(tok)
        styled = " ".join(parts)
        pop = r"{\fscx88\fscy88\t(0,65,\fscx105\fscy105)\t(65,125,\fscx100\fscy100)}"
        lines.append(f"Dialogue: 0,{_fmt_ass_time(s)},{_fmt_ass_time(e)},SharmaWhite,,0,0,0,,{pop}{styled}\n")

    ass_path.write_text("".join(lines), encoding="utf-8")


def main() -> None:
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Anchor frame
    anchor = FRAMES_DIR / "01_guard_box.jpg"
    generate_fal_image(SHOTS[0]["image_prompt"], anchor)
    ref_uri = "data:image/jpeg;base64," + base64.b64encode(anchor.read_bytes()).decode("ascii")

    # 2. Remaining 4 frames locked to anchor via Flux Kontext in parallel
    frame_paths = [anchor]
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = [
            pool.submit(_run_kontext, ref_uri, f"{s['id']}.jpg", s["kontext_prompt"])
            for s in SHOTS[1:]
        ]
        for f in futs:
            frame_paths.append(f.result())

    # 3. Animate all 5 frames in parallel with Hailuo-02 Image-to-Video
    raw_clips = [CLIPS_DIR / f"{s['id']}_raw.mp4" for s in SHOTS]
    with ThreadPoolExecutor(max_workers=5) as pool:
        futs = [
            pool.submit(
                generate_fal_clip,
                s["video_prompt"],
                rc,
                preset="hailuo-i2v",
                image_path=fp,
            )
            for s, fp, rc in zip(SHOTS, frame_paths, raw_clips)
        ]
        for f in futs:
            f.result()

    # 4. Generate narration + normalize clips + stitch
    all_words: list[dict] = []
    norm_clips: list[pathlib.Path] = []
    audio_parts: list[pathlib.Path] = []
    cursor = 0.0

    for idx, (s, raw_clip) in enumerate(zip(SHOTS, raw_clips), 1):
        mp3_path = AUDIO_DIR / f"{idx:02d}_{s['id']}.mp3"
        words = asyncio.run(_tts_with_words(s["narration"], mp3_path, voice="en-US-AndrewMultilingualNeural", rate="+11%"))
        aud_dur = _ffprobe_duration(mp3_path)
        seg_dur = aud_dur + 0.14

        if not words:
            tokens = [tok for tok in s["narration"].split() if tok.strip()]
            total_w = sum(max(2, len(t)) for t in tokens) or 1
            t_pos = 0.04
            usable = max(0.3, aud_dur - 0.08)
            for tok in tokens:
                wdur = usable * (max(2, len(tok)) / total_w)
                words.append({"text": tok, "start": t_pos, "dur": wdur})
                t_pos += wdur

        wav_path = AUDIO_DIR / f"{idx:02d}_{s['id']}.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(mp3_path), "-af", f"apad=whole_dur={seg_dur:.3f}", "-ar", "48000", "-ac", "2", str(wav_path)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        audio_parts.append(wav_path)

        for w in words:
            all_words.append({"text": w["text"], "start": cursor + w["start"], "dur": w["dur"]})
        cursor += seg_dur

        clip_dur = _ffprobe_duration(raw_clip)
        pts_factor = seg_dur / max(0.5, clip_dur)
        vf_parts = []
        if 0.68 <= pts_factor <= 1.55:
            vf_parts.append(f"setpts={pts_factor:.4f}*PTS")
        vf_parts += [
            "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos",
            "crop=1080:1920",
            "fps=30",
        ]
        norm_clip = CLIPS_DIR / f"{idx:02d}_{s['id']}_norm.mp4"
        cmd = ["ffmpeg", "-y"]
        if clip_dur < seg_dur and not (0.68 <= pts_factor <= 1.55):
            cmd += ["-stream_loop", "-1"]
        cmd += [
            "-i", str(raw_clip), "-t", f"{seg_dur:.3f}",
            "-vf", ",".join(vf_parts), "-an",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            str(norm_clip),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        norm_clips.append(norm_clip)

    v_list = OUT_DIR / "concat_v.txt"
    a_list = OUT_DIR / "concat_a.txt"
    v_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in norm_clips), encoding="utf-8")
    a_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in audio_parts), encoding="utf-8")

    stitched_v = OUT_DIR / "stitched_v.mp4"
    stitched_a = OUT_DIR / "stitched_a.wav"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(v_list), "-c", "copy", str(stitched_v)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(a_list), "-c", "copy", str(stitched_a)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    ass_path = OUT_DIR / "captions.ass"
    _build_sharma_ass(all_words, ass_path)
    ass_escaped = ass_path.as_posix().replace(":", r"\:")

    final_mp4 = OUT_DIR / "final.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(stitched_v), "-i", str(stitched_a),
            "-vf", f"ass='{ass_escaped}'",
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=7",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
            str(final_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    sheet = OUT_DIR / "contact_sheet.jpg"
    dur = _ffprobe_duration(final_mp4)
    fps_sample = max(0.12, 6.0 / max(1.0, dur))
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(final_mp4), "-vf", f"fps={fps_sample:.4f},scale=360:-1,tile=3x2", "-frames:v", "1", str(sheet)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"\nDONE -> {final_mp4} ({dur:.1f}s)")


if __name__ == "__main__":
    main()
