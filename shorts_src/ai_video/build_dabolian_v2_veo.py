"""Character-Locked @dabolian3-style Roblox+Giant Short with Native Voices & SFX (Veo 3.1 Fast).

Uses the 4 Flux Kontext character-locked 9:16 frames (100% identical mayor & giant),
animates all 4 in parallel via fal-ai/veo3.1/fast/image-to-video with NATIVE
lip-synced character dialogue + sound effects, stitches at 1080x1920 30fps,
and burns bold yellow outlined 1-2 word captions.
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

OUT_DIR = REPO_ROOT / "content" / "ai-dabolian-v2"
FRAMES_DIR = OUT_DIR / "frames"
CLIPS_DIR = OUT_DIR / "clips"

SHOTS = [
    {
        "id": "01_mayor_intro",
        "frame": FRAMES_DIR / "01_mayor_intro.jpg",
        "caption_text": "EVERYBODY FREEZE! The giant's nose is itchy!",
        "prompt": (
            "Lively 3D Roblox-style comedy animation. The blocky yellow-headed mayor in the brown top hat "
            "waves his raised arm frantically and yells urgently at the camera while the huge bearded giant behind the village "
            "scrunches his face and twitches his nose.\n"
            "Sample Dialogue:\n"
            "Mayor (energetic cartoon voice): \"Everybody freeze! The giant's nose is itchy!\""
        ),
    },
    {
        "id": "02_giant_itchy",
        "frame": FRAMES_DIR / "02_giant_itchy.jpg",
        "caption_text": "IT'S SO ITCHY! Hurry up, tiny guy!",
        "prompt": (
            "Lively 3D comedy animation. The giant bearded man squints his big goofy eyes and talks in a deep booming silly voice "
            "while the tiny blocky toy worker climbs rapidly up the wooden ladder to reach his face. Funny cartoon ladder clacking sound effects.\n"
            "Sample Dialogue:\n"
            "Giant (deep booming goofy voice): \"It's so itchy! Hurry up, tiny guy!\""
        ),
    },
    {
        "id": "03_giant_sneeze",
        "frame": FRAMES_DIR / "03_giant_sneeze.jpg",
        "caption_text": "AH-CHOOO! Hold onto your hats!",
        "prompt": (
            "Hilarious 3D Roblox-style comedy animation. The huge bearded giant rears back and lets out a massive comical booming sneeze "
            "that blasts swirling yellow leaves and wind gusts down the sunny village street while the blocky mayors duck and hold their brown top hats. "
            "Loud funny cartoon sneeze and howling wind sound effects.\n"
            "Sample Dialogue:\n"
            "Giant: \"AH-CHOOO!\"\n"
            "Mayor (shouting in wind): \"Hold onto your hats!\""
        ),
    },
    {
        "id": "04_mayor_happy",
        "frame": FRAMES_DIR / "04_mayor_happy.jpg",
        "caption_text": "Crisis avoided! Same time tomorrow, buddy!",
        "prompt": (
            "Cheerful 3D Roblox-style comedy animation. The blocky mayor in the brown top hat grins proudly and nods to the camera "
            "while the huge bearded giant behind the village laughs heartily and pumps his giant thumbs-up in the blue sky. "
            "Upbeat comedic chime and cheering villager sound effects.\n"
            "Sample Dialogue:\n"
            "Mayor (proud cheerful voice): \"Crisis avoided! Same time tomorrow, buddy!\""
        ),
    },
]


def generate_veo_clip(shot: dict) -> pathlib.Path:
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
        "prompt": shot["prompt"],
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
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(generate_veo_clip, s) for s in SHOTS]
        raw_clips = [f.result() for f in futs]

    # Normalize each clip to 1080x1920 30fps keeping Veo's native dialogue + SFX audio
    norm_clips: list[pathlib.Path] = []
    all_words: list[dict] = []
    cursor = 0.0
    for s, raw in zip(SHOTS, raw_clips):
        dur = _ffprobe_duration(raw)
        norm = CLIPS_DIR / f"{s['id']}_norm.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(raw),
                "-vf",
                "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30",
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
                "-ar",
                "48000",
                "-ac",
                "2",
                "-b:a",
                "192k",
                str(norm),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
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
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(v_list), "-c", "copy", str(stitched)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    ass_path = OUT_DIR / "captions.ass"
    _build_viral_ass(all_words, ass_path)
    ass_escaped = ass_path.as_posix().replace(":", r"\:")

    final_mp4 = OUT_DIR / "final.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(stitched),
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
            str(final_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    sheet = OUT_DIR / "contact_sheet.jpg"
    dur_total = _ffprobe_duration(final_mp4)
    fps_sample = max(0.15, 6.0 / max(1.0, dur_total))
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
            str(sheet),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"\nDONE -> {final_mp4} ({dur_total:.1f}s)")


if __name__ == "__main__":
    main()
