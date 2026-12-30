"""Ultra-Realistic Albanian (sq-AL) Voice Generator using Google Gemini-TTS (Free Tier).

Generates 2 distinct, natural-sounding Albanian YouTuber voices via Google AI Studio
(no credit card required for free tier):
  1. "storyteller" (Charon) — Deep, charismatic Albanian documentary/mystery narrator
  2. "viral"       (Puck)   — Fast, energetic young Albanian Shorts/TikTok narrator

Usage:
  1. Get a free API key at https://aistudio.google.com/apikey
  2. Add GEMINI_API_KEY=AIza... to .env
  3. Run: python autopost/albanian_tts.py --audition
"""
from __future__ import annotations

import base64
import os
import pathlib
import sys
import wave

import requests

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

VOICES = {
    "storyteller": {
        "voice_name": "Charon",
        "label": "1. Alban Storyteller (Deep Male · Charon)",
        "style": (
            "Read the following Albanian text like a charismatic, natural Albanian YouTube documentary narrator "
            "with warm deep tone, authentic native Albanian pronunciation (clean ë, rr, dh, th, ll), "
            "natural human pauses, and engaging curiosity:"
        ),
    },
    "viral": {
        "voice_name": "Puck",
        "label": "2. Alban Viral Shorts (Energetic Young Male · Puck)",
        "style": (
            "Read the following Albanian text like an energetic young Albanian TikTok and YouTube Shorts creator, "
            "fast lively pacing, authentic native Albanian pronunciation (clean ë, rr, dh, th, ll), "
            "natural human emphasis on shocking words, zero robotic cadence:"
        ),
    },
}

DEFAULT_SAMPLE_TEXT = (
    "A e di çfarë ndodh me trupin tënd nëse nuk mbyll sytë për gjashtëdhjetë sekonda? "
    "Brenda dhjetë sekondave, shtresa e lotëve fillon të thahet dhe truri yt jep alarmin!"
)


def load_gemini_key() -> str:
    key = os.environ.get("GEMINI_API_KEY", "").strip() or os.environ.get("GOOGLE_API_KEY", "").strip()
    if key:
        return key
    env_path = REPO_ROOT / ".env"
    if env_path.exists():
        for raw in env_path.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
            line = raw.lstrip("\ufeff").strip()
            if line.startswith(("GEMINI_API_KEY=", "GOOGLE_API_KEY=")):
                val = line.split("=", 1)[1].strip().strip('"').strip("'")
                if val:
                    return val
    raise RuntimeError(
        "GEMINI_API_KEY not found. Get a free key at https://aistudio.google.com/apikey "
        "and add GEMINI_API_KEY=... to .env"
    )


def synthesize_albanian(
    text: str,
    out_wav: pathlib.Path,
    preset: str = "viral",
    model: str = "gemini-2.5-flash-preview-tts",
) -> pathlib.Path:
    """Synthesize natural Albanian speech via Gemini-TTS and save as 24kHz 16-bit WAV."""
    if preset not in VOICES:
        raise ValueError(f"Unknown preset {preset!r}. Choose from {list(VOICES)}")
    cfg = VOICES[preset]
    key = load_gemini_key()

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": f"{cfg['style']}\n\n{text}"}
                ]
            }
        ],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {
                        "voiceName": cfg["voice_name"]
                    }
                }
            },
        },
    }
    resp = requests.post(url, json=payload, timeout=90)
    if resp.status_code >= 400:
        raise RuntimeError(f"Gemini-TTS failed (HTTP {resp.status_code}): {resp.text[:350]}")
    data = resp.json()
    parts = (
        data.get("candidates", [{}])[0]
        .get("content", {})
        .get("parts", [])
    )
    pcm_b64 = None
    for part in parts:
        inline = part.get("inlineData") or {}
        if inline.get("data"):
            pcm_b64 = inline["data"]
            break
    if not pcm_b64:
        raise RuntimeError(f"Gemini-TTS response had no audio data: {str(data)[:300]}")

    pcm_bytes = base64.b64decode(pcm_b64)
    out_wav = pathlib.Path(out_wav)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(pcm_bytes)
    print(f"Saved {out_wav.name} ({out_wav.stat().st_size // 1024} KB)")
    return out_wav


def run_audition() -> None:
    out_dir = pathlib.Path(
        r"C:\Users\GERSI\.gemini\antigravity\brain\e5ceb096-22ea-4623-82ee-b4cb2da269ab\albanian_voices"
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    cards = []
    for preset, cfg in VOICES.items():
        wav_path = out_dir / f"gemini_{preset}.wav"
        synthesize_albanian(DEFAULT_SAMPLE_TEXT, wav_path, preset=preset)
        cards.append(
            f"""
            <div class="card">
              <div class="title">{cfg['label']}</div>
              <div class="meta">Engine: <code>Gemini 2.5 Flash TTS</code> · Voice: <code>{cfg['voice_name']}</code> · Cost: <code>$0 Free Tier</code></div>
              <audio controls preload="auto" src="{wav_path.name}"></audio>
            </div>"""
        )

    html = f"""<!DOCTYPE html>
<html lang="sq">
<head>
<meta charset="utf-8">
<title>Ultra-Realistic Albanian AI Voices (Gemini-TTS)</title>
<style>
  body {{ font-family: -apple-system, Segoe UI, sans-serif; background: #0e1015; color: #f3f4f6; margin: 0; padding: 32px; }}
  h1 {{ color: #fbbf24; margin-bottom: 6px; }}
  p.sub {{ color: #9ca3af; margin-top: 0; margin-bottom: 24px; max-width: 680px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 16px; max-width: 900px; }}
  .card {{ background: #171a22; border: 1px solid #2b3040; border-radius: 14px; padding: 18px; }}
  .title {{ font-weight: 700; font-size: 16px; margin-bottom: 6px; color: #fff; }}
  .meta {{ font-size: 12px; color: #9ca3af; margin-bottom: 12px; }}
  code {{ background: #232838; padding: 2px 6px; border-radius: 5px; color: #fde68a; }}
  audio {{ width: 100%; }}
</style>
</head>
<body>
  <h1>2 Ultra-Realistic Albanian Voices (Gemini-TTS · $0)</h1>
  <p class="sub">Sample: "{DEFAULT_SAMPLE_TEXT}"</p>
  <div class="grid">{''.join(cards)}</div>
</body>
</html>"""
    player = out_dir / "gemini_audition.html"
    player.write_text(html, encoding="utf-8")
    print(f"PLAYER: {player}")


if __name__ == "__main__":
    if "--audition" in sys.argv:
        run_audition()
    else:
        print("Usage: python autopost/albanian_tts.py --audition")
