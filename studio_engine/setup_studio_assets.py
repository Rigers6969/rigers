"""Build the reusable Deep Field44 Pro Studio Asset Library under rigers/studio_assets/.

Creates organized folders used by every future documentary video:
  - studio_assets/fonts/       (Montserrat, Bebas Neue, Inter, JetBrains Mono - OFL free)
  - studio_assets/sfx/         (sub_boom, riser_tension, whoosh_fast, whoosh_deep, heartbeat, clock_tick, hud_click)
  - studio_assets/music/       (dark cinematic documentary drones - zero cheesy BPM loops)
  - studio_assets/overlays/    (cinema vignette, subtle film grain texture)
  - studio_assets/clips/       (categorized real HD B-roll: space, storms, brain_body, city_night, time_clock)
  - studio_assets/animations/  (custom bespoke 16:9 visual keyframes & motion plates)
"""
from __future__ import annotations

import math
import struct
import wave
from pathlib import Path
import numpy as np
import requests
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "studio_assets"

FONT_URLS = {
    "BebasNeue-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/bebasneue/BebasNeue-Regular.ttf",
    "Montserrat-Black.ttf": "https://github.com/google/fonts/raw/main/ofl/montserrat/static/Montserrat-Black.ttf",
    "Montserrat-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/montserrat/static/Montserrat-Bold.ttf",
    "Montserrat-SemiBold.ttf": "https://github.com/google/fonts/raw/main/ofl/montserrat/static/Montserrat-SemiBold.ttf",
    "Inter-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/inter/static/Inter_18pt-Bold.ttf",
    "Inter-Medium.ttf": "https://github.com/google/fonts/raw/main/ofl/inter/static/Inter_18pt-Medium.ttf",
    "JetBrainsMono-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/jetbrainsmono/static/JetBrainsMono-Bold.ttf",
}

SR = 48000


def write_wav_stereo(path: Path, left: np.ndarray, right: np.ndarray | None = None) -> None:
    if right is None:
        right = left
    l = np.clip(left, -0.98, 0.98)
    r = np.clip(right, -0.98, 0.98)
    interleaved = np.empty(l.size * 2, dtype=np.int16)
    interleaved[0::2] = (l * 32767.0).astype(np.int16)
    interleaved[1::2] = (r * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(interleaved.tobytes())


def lowpass(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    rc = 1.0 / (2.0 * math.pi * max(cutoff_hz, 10.0))
    dt = 1.0 / SR
    a = dt / (rc + dt)
    out = np.empty_like(x)
    y = 0.0
    for i in range(x.size):
        y += a * (x[i] - y)
        out[i] = y
    return out


def build_sfx(sfx_dir: Path) -> None:
    rng = np.random.default_rng(42)

    # 1. sub_boom.wav — deep Hollywood sub-bass impact (1.8s)
    t = np.linspace(0, 1.8, int(SR * 1.8), endpoint=False)
    freq = 95.0 * np.exp(-t * 3.8) + 34.0
    phase = 2 * math.pi * np.cumsum(freq) / SR
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * 2.4)
    punch = np.sin(phase) * env * 0.85
    grit = lowpass(rng.standard_normal(t.size), 420.0) * np.exp(-t * 14.0) * 0.35
    sig = np.tanh((punch + grit) * 1.35) * 0.9
    write_wav_stereo(sfx_dir / "sub_boom.wav", sig, sig)

    # 2. riser_tension.wav — 3.2s cinematic tension swell leading to hard cut
    t = np.linspace(0, 3.2, int(SR * 3.2), endpoint=False)
    u = t / 3.2
    f1 = 55.0 + 280.0 * (u ** 2.4)
    f2 = 110.0 + 520.0 * (u ** 2.7)
    p1 = 2 * math.pi * np.cumsum(f1) / SR
    p2 = 2 * math.pi * np.cumsum(f2) / SR
    noise = lowpass(rng.standard_normal(t.size), 900.0)
    env = (u ** 2.2) * np.where(t > 3.12, np.maximum(0.0, (3.2 - t) / 0.08), 1.0)
    sig_l = (0.45 * np.sin(p1) + 0.25 * np.sin(p2) + 0.35 * noise) * env * 0.72
    sig_r = (0.45 * np.sin(p1 + 0.4) + 0.25 * np.sin(p2 - 0.3) + 0.35 * lowpass(rng.standard_normal(t.size), 950.0)) * env * 0.72
    write_wav_stereo(sfx_dir / "riser_tension.wav", sig_l, sig_r)

    # 3. whoosh_fast.wav — crisp 0.45s air-sweep cut transition
    t = np.linspace(0, 0.45, int(SR * 0.45), endpoint=False)
    env = np.sin(math.pi * (t / 0.45)) ** 1.7
    n_l = lowpass(rng.standard_normal(t.size), 1400.0) - lowpass(rng.standard_normal(t.size), 220.0)
    n_r = lowpass(rng.standard_normal(t.size), 1500.0) - lowpass(rng.standard_normal(t.size), 240.0)
    sweep = np.sin(2 * math.pi * (140 + 260 * np.sin(math.pi * t / 0.45)) * t) * 0.14
    write_wav_stereo(sfx_dir / "whoosh_fast.wav", (n_l * 0.8 + sweep) * env * 0.75, (n_r * 0.8 + sweep) * env * 0.75)

    # 4. whoosh_deep.wav — darker 0.75s documentary chapter sweep
    t = np.linspace(0, 0.75, int(SR * 0.75), endpoint=False)
    env = np.sin(math.pi * (t / 0.75)) ** 1.4
    n = lowpass(rng.standard_normal(t.size), 550.0)
    sub = np.sin(2 * math.pi * (75.0 - 30.0 * (t / 0.75)) * t) * 0.35
    write_wav_stereo(sfx_dir / "whoosh_deep.wav", (n * 0.9 + sub) * env * 0.8)

    # 5. heartbeat_pulse.wav — realistic double lub-dub heartbeat (1.1s)
    t = np.linspace(0, 1.1, int(SR * 1.1), endpoint=False)
    def thump(center, f0, amp):
        dt_ = np.maximum(0.0, t - center)
        active = (t >= center).astype(float)
        return active * amp * np.sin(2 * math.pi * f0 * dt_) * np.exp(-dt_ * 16.0)
    hb = thump(0.05, 58.0, 0.9) + thump(0.05, 110.0, 0.25) + thump(0.32, 48.0, 0.65) + thump(0.32, 92.0, 0.18)
    write_wav_stereo(sfx_dir / "heartbeat_pulse.wav", np.tanh(hb * 1.4) * 0.85)

    # 6. clock_tick.wav — crisp mechanical documentary tick (0.22s)
    t = np.linspace(0, 0.22, int(SR * 0.22), endpoint=False)
    click = np.sin(2 * math.pi * 2400 * t) * np.exp(-t * 95.0) * 0.55
    body = np.sin(2 * math.pi * 780 * t) * np.exp(-t * 48.0) * 0.35
    write_wav_stereo(sfx_dir / "clock_tick.wav", click + body)

    # 7. hud_click.wav — subtle high-tech telemetry/data reveal click (0.15s)
    t = np.linspace(0, 0.15, int(SR * 0.15), endpoint=False)
    sig = (np.sin(2 * math.pi * 1650 * t) * 0.35 + np.sin(2 * math.pi * 3300 * t) * 0.18) * np.exp(-t * 55.0)
    write_wav_stereo(sfx_dir / "hud_click.wav", sig)


def build_music_drones(music_dir: Path) -> None:
    """Create 2 lush, dark atmospheric documentary drones (60s loopable, Lemmino/Fern vibe)."""
    dur = 60.0
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(7)

    # Drone 1: dark_science_drone.wav (D minor atmospheric cinema pad — D1/A1/F2/A2/E3 slowly breathing)
    freqs_l = [36.71, 73.42, 110.0, 174.61, 220.0, 329.63]
    freqs_r = [36.71, 73.55, 110.18, 174.82, 219.75, 329.20]
    amps = [0.34, 0.24, 0.16, 0.10, 0.08, 0.045]
    l = np.zeros_like(t)
    r = np.zeros_like(t)
    for idx, (fl, fr, a) in enumerate(zip(freqs_l, freqs_r, amps)):
        mod = 0.72 + 0.28 * np.sin(2 * math.pi * (0.04 + 0.017 * idx) * t + idx)
        l += a * mod * np.sin(2 * math.pi * fl * t)
        r += a * mod * np.sin(2 * math.pi * fr * t + 0.5)
    # Subtle warm dark air texture
    air_l = lowpass(rng.standard_normal(t.size), 280.0) * 0.08
    air_r = lowpass(rng.standard_normal(t.size), 300.0) * 0.08
    # Gentle slow deep pulse every 2.0s (not a cheesy drum beat — just cinema tension breath)
    pulse = (0.88 + 0.12 * np.sin(2 * math.pi * 0.5 * t))
    # Smooth loop fade
    fade = np.minimum(1.0, np.minimum(t / 1.5, (dur - t) / 1.5))
    write_wav_stereo(music_dir / "dark_science_drone.wav", (l + air_l) * pulse * fade * 0.72, (r + air_r) * pulse * fade * 0.72)

    # Drone 2: tense_medical_pulse.wav (C minor darker suspense pad for survival/body stories)
    freqs_l2 = [32.70, 65.41, 98.00, 155.56, 233.08]
    freqs_r2 = [32.70, 65.54, 98.18, 155.30, 233.40]
    amps2 = [0.36, 0.25, 0.15, 0.10, 0.06]
    l2 = np.zeros_like(t)
    r2 = np.zeros_like(t)
    for idx, (fl, fr, a) in enumerate(zip(freqs_l2, freqs_r2, amps2)):
        mod = 0.68 + 0.32 * np.sin(2 * math.pi * (0.055 + 0.02 * idx) * t + idx * 1.3)
        l2 += a * mod * np.sin(2 * math.pi * fl * t)
        r2 += a * mod * np.sin(2 * math.pi * fr * t + 0.7)
    write_wav_stereo(music_dir / "tense_medical_pulse.wav", (l2 + air_l) * fade * 0.72, (r2 + air_r) * fade * 0.72)


def build_overlays(ov_dir: Path) -> None:
    """Create reusable 1920x1080 soft cinema vignette + 4 tileable 35mm film-grain textures."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w]
    nx = (xx - w / 2.0) / (w / 2.0)
    ny = (yy - h / 2.0) / (h / 2.0)
    r2 = nx * nx + ny * ny
    alpha = np.clip((r2 - 0.38) / 1.15, 0.0, 1.0) ** 1.6 * 155.0
    vig = np.zeros((h, w, 4), dtype=np.uint8)
    vig[:, :, 3] = alpha.astype(np.uint8)
    Image.fromarray(vig, "RGBA").save(ov_dir / "cinema_vignette.png")

    rng = np.random.default_rng(123)
    for i in range(4):
        g = rng.integers(0, 256, size=(540, 960), dtype=np.uint8)
        arr = np.zeros((540, 960, 4), dtype=np.uint8)
        arr[:, :, 0] = g
        arr[:, :, 1] = g
        arr[:, :, 2] = g
        arr[:, :, 3] = 16  # subtle authentic 35mm film texture
        Image.fromarray(arr, "RGBA").save(ov_dir / f"film_grain_{i}.png")


def download_fonts(fonts_dir: Path) -> None:
    for name, url in FONT_URLS.items():
        dst = fonts_dir / name
        if dst.exists() and dst.stat().st_size > 10_000:
            print(f"[font] cached {name}")
            continue
        try:
            r = requests.get(url, timeout=25)
            r.raise_for_status()
            dst.write_bytes(r.content)
            print(f"[font] downloaded {name} ({len(r.content)//1024} KB)")
        except Exception as exc:
            print(f"[font] WARN failed {name}: {exc}")


def main() -> int:
    for sub in (
        "fonts",
        "sfx",
        "music",
        "overlays",
        "animations",
        "clips/space",
        "clips/storms",
        "clips/brain_body",
        "clips/city_night",
        "clips/time_clock",
    ):
        (ASSETS / sub).mkdir(parents=True, exist_ok=True)

    download_fonts(ASSETS / "fonts")
    build_sfx(ASSETS / "sfx")
    build_music_drones(ASSETS / "music")
    build_overlays(ASSETS / "overlays")
    print("STUDIO_ASSETS_READY:", ASSETS)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
