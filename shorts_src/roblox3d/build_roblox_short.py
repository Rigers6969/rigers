"""End-to-end builder for Roblox-Style 3D Animated Shorts (Blender EEVEE GPU + Bold Yellow Outlined Captions + TTS/SFX)."""
from __future__ import annotations

import asyncio
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "longs_src" / "engine"))
sys.path.insert(0, str(ROOT / "shorts_src" / "engine"))

import audio as A  # noqa: E402
import explainer as E  # noqa: E402

SLUG = "roblox-3d-phone-town"
OUT_DIR = ROOT / "content" / SLUG
FPS = 30
SR = A.SR

SCRIPT_LINES = [
    "In this town, every time you check your phone, you age one full year!",
    "The Mayor warned everyone at sunrise: lock your screens or pay the price.",
    "One teenager ignored the rule and peeked at a single text message.",
    "Instantly, the giant town clock spun forward and his hair turned silver!",
    "Now the whole village guards the clock tower so nobody ever checks a notification again.",
    "Be honest — how old would you be by tonight?",
]


def find_blender() -> Path:
    for base in (Path(r"C:\Program Files\Blender Foundation"), Path(r"C:\Program Files")):
        if base.exists():
            hits = sorted(base.glob("**/blender.exe"), reverse=True)
            if hits:
                return hits[0]
    raise RuntimeError("blender.exe not found! Install Blender first.")


def make_face_pngs(faces_dir: Path) -> None:
    faces_dir.mkdir(parents=True, exist_ok=True)
    skin = (246, 200, 164, 255)
    for name, expr in (("face_mayor.png", "mayor"), ("face_happy.png", "happy"), ("face_shock.png", "shock")):
        im = Image.new("RGBA", (512, 512), skin)
        d = ImageDraw.Draw(im)
        # Expressive cartoon Roblox eyes
        for cx in (180, 332):
            if expr == "shock":
                d.ellipse([cx - 34, 155, cx + 34, 245], fill=(255, 255, 255, 255), outline=(25, 20, 18, 255), width=8)
                d.ellipse([cx - 15, 182, cx + 15, 218], fill=(20, 18, 18, 255))
                d.ellipse([cx - 6, 188, cx + 4, 198], fill=(255, 255, 255, 255))
            else:
                d.ellipse([cx - 22, 168, cx + 22, 232], fill=(22, 18, 16, 255))
                d.ellipse([cx - 8, 178, cx + 6, 194], fill=(255, 255, 255, 255))
            # Eyebrows
            by = 135 if expr == "shock" else 148
            d.rounded_rectangle([cx - 36, by, cx + 36, by + 16], 8, fill=(45, 28, 18, 255))
        # Rosy cheeks
        for cx in (125, 387):
            d.ellipse([cx - 34, 245, cx + 34, 285], fill=(240, 155, 138, 140))
        # Mouth
        if expr == "happy":
            d.arc([185, 255, 327, 365], 15, 165, fill=(25, 18, 16, 255), width=14)
        elif expr == "shock":
            d.ellipse([212, 285, 300, 395], fill=(55, 18, 22, 255), outline=(20, 14, 14, 255), width=10)
        else:
            d.ellipse([222, 305, 290, 365], fill=(45, 16, 18, 255), outline=(20, 14, 14, 255), width=8)
        im.save(faces_dir / name)


def build_voice_and_audio(out_dir: Path) -> tuple[float, list[dict], Path]:
    voice = "en-GB-RyanNeural"
    all_words = []
    segs = []
    t = 0.15
    for ln in SCRIPT_LINES:
        a, words = E.voice_line(ln, voice, "+8%", "+0Hz")
        segs.append((t, a))
        for w in words:
            all_words.append({"text": w["text"], "start": t + w["start"], "end": t + w["end"]})
        t += len(a) / SR + 0.18
    total = t + 0.45

    N = A.n_(total)
    v_arr = np.zeros(N)
    speech = np.zeros(N)
    for t0, a in segs:
        i0 = A.n_(t0)
        i1 = min(N, i0 + len(a))
        v_arr[i0:i1] += a[: i1 - i0]
        speech[i0:i1] = 1.0
    v_arr = v_arr / (np.max(np.abs(v_arr)) or 1.0) * 0.88
    speech = E.box_smooth(speech, A.n_(0.28))

    mus = E.music(total, 0.0, bpm=108)
    mus *= (1.0 - 0.58 * speech)[:, None]

    fx = np.zeros((N, 2))
    A.place(fx, 0.05, A.boom(1.2, 54), 0.36)
    for cut_frac in (0.20, 0.40, 0.58, 0.74, 0.88):
        A.place(fx, total * cut_frac, A.whoosh(0.32, True), 0.18)
    A.place(fx, total * 0.42, A.boom(1.4, 48), 0.35)
    mix = np.stack([v_arr, v_arr], 1) + mus * 0.48 + fx

    raw_wav = out_dir / "mix_raw.wav"
    norm_wav = out_dir / "mix.wav"
    E.write_wav(raw_wav, mix)
    E.loudnorm(raw_wav, norm_wav)
    raw_wav.unlink(missing_ok=True)
    return total, all_words, norm_wav


def write_ass_captions(words: list[dict], ass_path: Path) -> None:
    """Bold bright-yellow 1-2 word outlined captions matching @dabolian3 / @ZelvaStudio."""
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        n = sum(len(x["text"]) for x in cur)
        if len(cur) >= 2 or n >= 11 or w["text"][-1:] in ",.!?;:":
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)

    def fmt_ts(sec: float) -> str:
        h = int(sec // 3600)
        m = int((sec % 3600) // 60)
        s = sec % 60
        return f"{h}:{m:02d}:{s:05.2f}"

    header = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Default,Arial Black,92,&H002EE0FF,&H002EE0FF,&H00000000,&H90000000,"
        "-1,0,0,0,100,100,0,0,1,9,4,2,60,60,420,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    lines = [header]
    for i, ch in enumerate(chunks):
        t0 = ch[0]["start"]
        t1 = ch[-1]["end"] + 0.14
        if i + 1 < len(chunks):
            t1 = min(t1, chunks[i + 1][0]["start"])
        txt = " ".join(w["text"].strip(",;") for w in ch)
        lines.append(f"Dialogue: 0,{fmt_ts(t0)},{fmt_ts(t1)},Default,,0,0,0,,{txt}\n")
    ass_path.write_text("".join(lines), encoding="utf-8")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    blender = find_blender()
    print(f"Using Blender: {blender}", flush=True)

    faces_dir = OUT_DIR / "faces"
    make_face_pngs(faces_dir)

    print("1/3  Voice & audio mix...", flush=True)
    total, words, norm_wav = build_voice_and_audio(OUT_DIR)
    frames = int(math.ceil(total * FPS))
    print(f"     {total:.1f}s ({frames} frames @ {FPS} fps)", flush=True)

    frames_out = OUT_DIR / "frames_3d"
    frames_out.mkdir(parents=True, exist_ok=True)
    cfg_path = OUT_DIR / "render_cfg.json"
    cfg_path.write_text(json.dumps({
        "frames_out": str(frames_out),
        "frames": frames,
        "fps": FPS,
        "faces_dir": str(faces_dir),
    }), encoding="utf-8")

    print("2/3  Rendering 1080x1920 30fps 3D world in Blender EEVEE...", flush=True)
    subprocess.run(
        [str(blender), "--background", "--factory-startup", "--python", str(HERE / "scene_phone_town.py"), "--", str(cfg_path)],
        check=True,
    )

    print("3/3  Encoding MP4, burning yellow outlined captions & muxing audio...", flush=True)
    ass_path = OUT_DIR / "captions.ass"
    write_ass_captions(words, ass_path)
    final_mp4 = OUT_DIR / "final.mp4"
    ass_esc = str(ass_path).replace("\\", "/").replace(":", r"\:")
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-framerate", str(FPS), "-i", str(frames_out / "f_%04d.jpg"),
            "-i", str(norm_wav),
            "-vf", f"scale=1080:1920:flags=lanczos,ass='{ass_esc}'",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
            "-shortest", "-movflags", "+faststart", str(final_mp4),
        ],
        check=True,
    )
    print(f"DONE: {final_mp4}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
