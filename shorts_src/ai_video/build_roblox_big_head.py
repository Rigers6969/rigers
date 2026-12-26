"""Viral Roblox Comedy Short via fal.ai: 'In This Town, Every Lie Makes Your Head Grow!'

1. Uses character-locked Flux Kontext frames (100% identical blue-hoodie Roblox boy & cop).
2. Animates all 4 shots in parallel via Veo 3.1 Fast with NATIVE lip-synced character voices + comedic SFX.
3. Stitches at 1080x1920 30fps with bold yellow outlined 1-2 word captions.
"""
from __future__ import annotations

import base64
from concurrent.futures import ThreadPoolExecutor
import pathlib
import subprocess
import sys
import time

import requests

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))

from autopost.video_ai import FalError, _build_viral_ass, _ffprobe_duration, load_fal_key

OUT_DIR = REPO_ROOT / "content" / "ai-roblox-big-head"
FRAMES_DIR = OUT_DIR / "frames"
CLIPS_DIR = OUT_DIR / "clips"

SHOTS = [
    {
        "id": "01_lie_cop",
        "frame": FRAMES_DIR / "01_lie_cop.jpg",
        "caption_text": "Officer, I swear I didn't eat the mayor's cake!",
        "veo_prompt": (
            "Hilarious 3D Roblox-style comedy animation. The blocky boy in the blue hoodie with white cake frosting on his cheeks "
            "nervously waves his hands and talks to the blocky police officer. As he finishes speaking, there is a loud cartoon balloon POP sound "
            "and his blocky head suddenly inflates twice as big while the officer's eyes widen in shock.\n"
            "Sample Dialogue:\n"
            "Boy (nervous teen voice): \"Officer, I swear I didn't eat the mayor's cake!\""
        ),
    },
    {
        "id": "02_head_grows",
        "frame": FRAMES_DIR / "02_head_grows.jpg",
        "kontext_prompt": (
            "Keep the EXACT same blocky toy boy with spiky brown hair, blue hoodie, tan pants, white frosting on his cheek, "
            "and the EXACT same blocky police officer in dark blue uniform from this image. "
            "Now the boy's blocky yellow head has hilariously inflated 3 times bigger than his body like a giant cube balloon "
            "while he looks shocked and panicked on the sunny town street, and the police officer points up at the huge head laughing. "
            "Same bright sunny blue sky and red-roofed town houses, zero text."
        ),
        "caption_text": "Okay fine! Maybe I ate ONE tiny slice!",
        "veo_prompt": (
            "Hilarious 3D Roblox-style comedy animation. The boy with the giant inflated blocky head wobbles around panicking "
            "and shouts defensively at the officer. Right as he finishes, another huge comedic cartoon POP sound blasts and his giant head "
            "swells even bigger while the cop stumbles backward laughing.\n"
            "Sample Dialogue:\n"
            "Boy (panicked funny voice): \"Okay fine! Maybe I ate one tiny slice!\""
        ),
    },
    {
        "id": "03_blocks_sun",
        "frame": FRAMES_DIR / "03_blocks_sun.jpg",
        "kontext_prompt": (
            "Keep the EXACT same blocky boy with spiky brown hair and blue hoodie and the EXACT same blocky police officer from this image. "
            "Show a wide hilarious shot of the sunny town street where the boy's blocky head is now ENORMOUS — taller than the red-roofed houses "
            "like a massive hot-air balloon casting a shadow over the whole street, while his tiny blue-hoodie body dangles underneath "
            "and the police officer runs down the street waving his arms in panic. Bright blue sky, zero text."
        ),
        "caption_text": "STOP LYING! You're blocking the sun!",
        "veo_prompt": (
            "Hilarious 3D Roblox-style comedy animation. Wide shot of the boy's skyscraper-sized blocky head wobbling above the red-roofed houses "
            "blocking the sun while his tiny legs kick underneath. The blocky police officer runs down the street waving his arms and yelling up at him. "
            "Funny cartoon rumble and wind sound effects.\n"
            "Sample Dialogue:\n"
            "Officer (shouting desperately): \"Stop lying! You're blocking the sun!\""
        ),
    },
    {
        "id": "04_truth_shrink",
        "frame": FRAMES_DIR / "04_truth_shrink.jpg",
        "kontext_prompt": (
            "Keep the EXACT same blocky boy with spiky brown hair and blue hoodie and the EXACT same blocky police officer from this image. "
            "Now the boy's head has shrunk back to normal size — he is grinning sheepishly holding his hands up in surrender "
            "while the police officer crosses his arms with a funny smirk on the bright sunny town street. Crisp daylight, zero text."
        ),
        "caption_text": "ALRIGHT! I ate the whole cake!",
        "veo_prompt": (
            "Hilarious 3D Roblox-style comedy animation. A fast comedic cartoon deflate WHOOSH and BOING sound plays as the boy's head pops back to normal size. "
            "He grins sheepishly with cake frosting on his cheeks and confesses loudly while the police officer shakes his head laughing.\n"
            "Sample Dialogue:\n"
            "Boy (relieved funny voice): \"Alright! I ate the whole cake!\""
        ),
    },
]


def _run_kontext(ref_uri: str, out: pathlib.Path, prompt: str) -> pathlib.Path:
    if out.exists() and out.stat().st_size > 20_000:
        print(f"  [cache] Reusing {out.name}")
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
    print(f"  [kontext] Generating {out.name} ...")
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
    print(f"  [kontext] Saved {out.name} ({out.stat().st_size / 1024:.0f} KB)")
    return out


def _generate_veo_clip(shot: dict) -> pathlib.Path:
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    out = CLIPS_DIR / f"{shot['id']}_veo.mp4"
    if out.exists() and out.stat().st_size > 20_000:
        print(f"  [cache] Reusing {out.name}")
        return out

    fal_key = load_fal_key()
    headers = {"Authorization": f"Key {fal_key}", "Content-Type": "application/json"}
    img_uri = "data:image/jpeg;base64," + base64.b64encode(shot["frame"].read_bytes()).decode("ascii")

    endpoint = "fal-ai/veo3.1/fast/image-to-video"
    payload = {
        "prompt": shot["veo_prompt"],
        "image_url": img_uri,
        "aspect_ratio": "9:16",
        "duration": "4s",
        "generate_audio": True,
        "resolution": "720p",
    }
    print(f"  [veo3.1] Submitting {out.name} ...")
    r = requests.post(f"https://queue.fal.run/{endpoint}", headers=headers, json=payload, timeout=60)
    if r.status_code >= 400:
        raise FalError(f"Veo submit failed ({r.status_code}): {r.text[:400]}")
    d = r.json()
    status_url = d["status_url"]
    response_url = d["response_url"]
    req_id = d.get("request_id", "?")

    t0 = time.time()
    last = ""
    while True:
        if time.time() - t0 > 360:
            raise FalError(f"Veo job {req_id} timed out")
        time.sleep(3)
        st = requests.get(status_url, headers=headers, timeout=30).json()
        state = st.get("status", "")
        if state != last:
            print(f"  [veo3.1] {out.name} ({req_id[:8]}): {state} ({int(time.time() - t0)}s)")
            last = state
        if state == "COMPLETED":
            break
        if state in ("FAILED", "CANCELLED"):
            raise FalError(f"Veo job {req_id} {state}: {str(st)[:300]}")

    res = requests.get(response_url, headers=headers, timeout=60).json()
    vid_url = (res.get("video") or {}).get("url")
    if not vid_url:
        raise FalError(f"Veo result missing video.url: {str(res)[:300]}")

    with requests.get(vid_url, stream=True, timeout=120) as dl:
        dl.raise_for_status()
        with open(out, "wb") as f:
            for c in dl.iter_content(65536):
                if c:
                    f.write(c)
    print(f"  [veo3.1] Saved {out.name} ({out.stat().st_size / 1024:.0f} KB)")
    return out


def main() -> None:
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    anchor = SHOTS[0]["frame"]
    ref_uri = "data:image/jpeg;base64," + base64.b64encode(anchor.read_bytes()).decode("ascii")

    # 1. Lock Shots 2-4 via Flux Kontext in parallel
    with ThreadPoolExecutor(max_workers=3) as pool:
        futs = [pool.submit(_run_kontext, ref_uri, s["frame"], s["kontext_prompt"]) for s in SHOTS[1:]]
        for f in futs:
            f.result()

    # 2. Animate all 4 via Veo 3.1 Fast with native voices & SFX in parallel
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(_generate_veo_clip, s) for s in SHOTS]
        raw_clips = [f.result() for f in futs]

    # 3. Normalize + stitch + bold yellow 1-2 word captions
    norm_clips: list[pathlib.Path] = []
    all_words: list[dict] = []
    cursor = 0.0
    for s, raw in zip(SHOTS, raw_clips):
        dur = _ffprobe_duration(raw)
        norm = CLIPS_DIR / f"{s['id']}_norm.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(raw),
                "-vf", "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
                str(norm),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        norm_clips.append(norm)

        tokens = [tok for tok in s["caption_text"].split() if tok.strip()]
        total_w = sum(max(2, len(t)) for t in tokens) or 1
        t_pos = 0.25
        usable = max(0.5, dur - 0.55)
        for tok in tokens:
            wdur = usable * (max(2, len(tok)) / total_w)
            all_words.append({"text": tok, "start": cursor + t_pos, "dur": wdur})
            t_pos += wdur
        cursor += dur

    v_list = OUT_DIR / "concat.txt"
    v_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in norm_clips), encoding="utf-8")
    stitched = OUT_DIR / "stitched.mp4"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(v_list), "-c", "copy", str(stitched)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    ass_path = OUT_DIR / "captions.ass"
    _build_viral_ass(all_words, ass_path)
    ass_escaped = ass_path.as_posix().replace(":", r"\:")

    final_mp4 = OUT_DIR / "final.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(stitched),
            "-vf", f"ass='{ass_escaped}'",
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=7",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            str(final_mp4),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    sheet = OUT_DIR / "contact_sheet.jpg"
    dur_total = _ffprobe_duration(final_mp4)
    fps_sample = max(0.15, 6.0 / max(1.0, dur_total))
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(final_mp4), "-vf", f"fps={fps_sample:.4f},scale=360:-1,tile=3x2", "-frames:v", "1", str(sheet)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    print(f"\nDONE -> {final_mp4} ({dur_total:.1f}s)")


if __name__ == "__main__":
    main()
