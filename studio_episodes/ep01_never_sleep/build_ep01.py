"""Deep Field44 — Cinema Master Cut: What Actually Happens If You Never Sleep Again?

Built on studio_engine/cinema_editor.py using the permanent studio_assets/ vault:
  - Real NASA HD moving video clips + 4 custom BBC/Netflix cinema plates
  - 2.8-4.0s visual shot pacing, 35mm film grain, unified cinema color grade
  - Live translucent EEG, ECG & Timeline HUD motion graphics (zero white PowerPoint boxes)
  - Real multi-track sound design: dark atmospheric drone (-20 dB), dramatic silence drops,
    sub-bass booms, tension risers, clock ticks, heartbeat pulses & -14 LUFS loudness.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "studio_engine"))

from cinema_editor import render_episode  # noqa: E402

EP_DIR = Path(__file__).resolve().parent
ANIM = "animations/ep01_never_sleep"

SPEC = {
    "channel": "DEEP FIELD44",
    "voice": "en-GB-RyanNeural",
    "voice_rate": "+1%",
    "voice_pitch": "+0Hz",
    "drone": "tense_medical_pulse.wav",
    "captions": True,
    "scenes": [
        # --- ACT 1: COLD OPEN (0:00 - 0:15) — Instant thumbnail validation + 3.2s cuts + silence drop ---
        {
            "narration": "By hour seventy-two without sleep, your brain stops waiting for you to close your eyes.",
            "sfx": "sub_boom",
            "sfx_gain": 0.52,
            "pulse_sfx": "clock_tick",
            "pulse_every": 1.0,
            "pulse_gain": 0.16,
            "dim": 0.24,
            "hud": {"type": "eeg", "label": "PREFRONTAL CORTEX · 72H", "value": "WARNING", "accent": "#EF4444", "stress": 1.3},
            "shots": [
                {"src": f"{ANIM}/macro_eye.jpg", "dur": 3.0, "zoom": 1.05, "motion": "push", "focus": (0.52, 0.48)},
                {"src": f"{ANIM}/brain_scan.jpg", "dur": 3.2, "zoom": 1.06, "motion": "pull", "focus": (0.48, 0.50)},
            ],
        },
        {
            "narration": "It begins shutting off pieces of itself... while you are still standing wide awake.",
            "silence_drop": True,
            "sfx": "sub_boom",
            "sfx_gain": 0.62,
            "riser_to_end": True,
            "dim": 0.30,
            "title": ["HOUR 72", "LOCAL SLEEP ONSET"],
            "subtitle": "NEURAL SHUTDOWN WHILE CONSCIOUS",
            "accent": "#EF4444",
            "shots": [
                {"src": f"{ANIM}/brain_scan.jpg", "dur": 3.2, "zoom": 1.12, "motion": "push", "focus": (0.42, 0.48)},
                {"src": "clips/city_night/nasa_earth_night_glow.mp4", "t0": 1.0, "dur": 3.8, "zoom": 1.20, "motion": "push", "focus": (0.48, 0.50)},
            ],
        },
        # --- ACT 2: HOUR 24 — THE FALSE EUPHORIA (0:15 - 0:34) ---
        {
            "narration": "During the first twenty-four hours without sleep, something deceptive happens. Instead of crashing immediately, your brain floods itself with dopamine to keep you hunting through the night.",
            "sfx": "whoosh_deep",
            "sfx_gain": 0.42,
            "dim": 0.28,
            "hud": {"type": "timeline", "steps": ["HOUR 24", "HOUR 48", "HOUR 72", "DAY 7", "DAY 11"], "active": 0, "accent": "#E5B84B"},
            "shots": [
                {"src": f"{ANIM}/desk_3am.jpg", "dur": 3.8, "zoom": 1.05, "motion": "pan_r", "focus": (0.45, 0.52)},
                {"src": "clips/time_clock/nasa_stars_night_timelapse.mp4", "t0": 0.5, "dur": 3.8, "zoom": 1.14, "motion": "push", "focus": (0.50, 0.46)},
                {"src": f"{ANIM}/macro_eye.jpg", "dur": 4.2, "zoom": 1.08, "motion": "push", "focus": (0.52, 0.50)},
            ],
        },
        {
            "narration": "You actually feel strangely wired. Yet behind that false confidence, your reaction speed has already dropped to the exact level of someone legally drunk.",
            "sfx": "hud_click",
            "sfx_gain": 0.35,
            "dim": 0.30,
            "hud": {"type": "stat_card", "kicker": "CLINICAL BENCHMARK · 24H", "big": "0.10% BAC EQUIVALENT", "sub": "Reaction time matches legal intoxication", "accent": "#E5B84B"},
            "shots": [
                {"src": "clips/city_night/nasa_earth_night_glow.mp4", "t0": 4.0, "dur": 4.0, "zoom": 1.22, "motion": "pull", "focus": (0.48, 0.50)},
                {"src": f"{ANIM}/desk_3am.jpg", "dur": 4.5, "zoom": 1.10, "motion": "push", "focus": (0.38, 0.55)},
            ],
        },
        # --- ACT 3: HOUR 48 — MICROSLEEPS & ADENOSINE STORM (0:34 - 0:54) ---
        {
            "narration": "Cross hour forty-eight, and the chemical brake called adenosine piles up so heavily that willpower stops working.",
            "sfx": "whoosh_deep",
            "sfx_gain": 0.45,
            "pulse_sfx": "heartbeat_pulse",
            "pulse_every": 1.35,
            "pulse_gain": 0.22,
            "dim": 0.28,
            "hud": {"type": "timeline", "steps": ["HOUR 24", "HOUR 48", "HOUR 72", "DAY 7", "DAY 11"], "active": 1, "accent": "#F59E0B"},
            "shots": [
                {"src": f"{ANIM}/brain_scan.jpg", "dur": 3.6, "zoom": 1.08, "motion": "push", "focus": (0.45, 0.46)},
                {"src": "clips/space/earth_orion_dark.mp4", "t0": 2.0, "dur": 4.0, "zoom": 1.20, "motion": "push", "focus": (0.64, 0.50)},
            ],
        },
        {
            "narration": "Your brain forces microsleeps — three-second blackouts where your eyes stay open, your hands stay on the wheel, and your visual cortex completely disconnects from reality.",
            "sfx": "sub_boom",
            "sfx_gain": 0.45,
            "dim": 0.26,
            "hud": {"type": "eeg", "label": "MICROSLEEP BURST · 48H", "value": "3.0s BLACKOUT", "accent": "#F59E0B", "stress": 1.7},
            "shots": [
                {"src": f"{ANIM}/macro_eye.jpg", "dur": 3.6, "zoom": 1.12, "motion": "push", "focus": (0.50, 0.48)},
                {"src": f"{ANIM}/hallway_4am.jpg", "dur": 3.8, "zoom": 1.06, "motion": "push", "focus": (0.50, 0.52)},
                {"src": f"{ANIM}/brain_scan.jpg", "dur": 4.0, "zoom": 1.10, "motion": "pull", "focus": (0.46, 0.48)},
            ],
        },
        # --- ACT 4: HOUR 72 — HALLUCINATIONS & THE DREAM INTRUSION (0:54 - 1:16) ---
        {
            "narration": "By day three, the wall between waking perception and dreaming fractures. Shadows at the edge of your vision begin moving on their own.",
            "sfx": "whoosh_deep",
            "sfx_gain": 0.48,
            "riser_to_end": True,
            "dim": 0.26,
            "hud": {"type": "timeline", "steps": ["HOUR 24", "HOUR 48", "HOUR 72", "DAY 7", "DAY 11"], "active": 2, "accent": "#EF4444"},
            "shots": [
                {"src": f"{ANIM}/hallway_4am.jpg", "dur": 4.2, "zoom": 1.08, "motion": "push", "focus": (0.50, 0.50)},
                {"src": "clips/storms/hurricane_atlantic_vortex.mp4", "t0": 2.0, "dur": 4.0, "zoom": 1.14, "motion": "push", "focus": (0.55, 0.56)},
            ],
        },
        {
            "narration": "Your brain isn't broken — it's desperate. Because it never received REM sleep, it starts projecting dream imagery directly over the real room in front of you.",
            "silence_drop": True,
            "sfx": "sub_boom",
            "sfx_gain": 0.56,
            "dim": 0.30,
            "title": ["DREAM INTRUSION", "AWAKE INSIDE REM"],
            "subtitle": "PERCEPTUAL CORTEX OVERLOAD",
            "accent": "#EF4444",
            "shots": [
                {"src": f"{ANIM}/hallway_4am.jpg", "dur": 4.0, "zoom": 1.14, "motion": "pull", "focus": (0.48, 0.50)},
                {"src": f"{ANIM}/brain_scan.jpg", "dur": 4.8, "zoom": 1.12, "motion": "push", "focus": (0.44, 0.46)},
            ],
        },
        # --- ACT 5: THE 1964 REAL-WORLD CASE — DAY 11 (264 HOURS) (1:16 - 1:42) ---
        {
            "narration": "In nineteen sixty-four, a seventeen-year-old student in San Diego named Randy Gardner stayed awake for eleven straight days — two hundred and sixty-four hours under Stanford medical observation.",
            "sfx": "whoosh_deep",
            "sfx_gain": 0.42,
            "pulse_sfx": "clock_tick",
            "pulse_every": 0.95,
            "pulse_gain": 0.15,
            "dim": 0.26,
            "hud": {"type": "stat_card", "kicker": "STANFORD CASE · 1964", "big": "264 HOURS AWAKE", "sub": "Randy Gardner · 11 consecutive days without sleep", "accent": "#38BDF8"},
            "shots": [
                {"src": f"{ANIM}/desk_3am.jpg", "dur": 4.2, "zoom": 1.06, "motion": "pan_l", "focus": (0.42, 0.50)},
                {"src": "clips/time_clock/nasa_stars_night_timelapse.mp4", "t0": 4.0, "dur": 4.0, "zoom": 1.14, "motion": "push", "focus": (0.50, 0.48)},
                {"src": f"{ANIM}/macro_eye.jpg", "dur": 4.2, "zoom": 1.07, "motion": "pull", "focus": (0.50, 0.50)},
            ],
        },
        {
            "narration": "By day eleven, doctors asked him to subtract seven from one hundred repeatedly. He stopped at sixty-five... and calmly forgot what he was even doing.",
            "sfx": "hud_click",
            "sfx_gain": 0.36,
            "dim": 0.28,
            "hud": {"type": "timeline", "steps": ["HOUR 24", "HOUR 48", "HOUR 72", "DAY 7", "DAY 11"], "active": 4, "accent": "#EF4444"},
            "shots": [
                {"src": f"{ANIM}/brain_scan.jpg", "dur": 4.2, "zoom": 1.10, "motion": "push", "focus": (0.44, 0.48)},
                {"src": f"{ANIM}/hallway_4am.jpg", "dur": 4.5, "zoom": 1.08, "motion": "pan_r", "focus": (0.50, 0.50)},
            ],
        },
        # --- ACT 6: THE REAL KILLER — GLYMPHATIC COLLAPSE & RECOVERY TWIST (1:42 - 2:10) ---
        {
            "narration": "So why doesn't total sleeplessness just make you tired? Because deep sleep is the only window when your brain shrinks its cells by twenty percent and flushes toxic metabolic waste out of your skull.",
            "sfx": "whoosh_deep",
            "sfx_gain": 0.44,
            "pulse_sfx": "heartbeat_pulse",
            "pulse_every": 1.15,
            "pulse_gain": 0.24,
            "dim": 0.28,
            "hud": {"type": "ecg", "label": "AUTONOMIC STRESS · SYSTEMIC", "value": "TOXIN BUILDUP", "accent": "#38BDF8", "stress": 1.5},
            "shots": [
                {"src": f"{ANIM}/brain_scan.jpg", "dur": 4.0, "zoom": 1.14, "motion": "push", "focus": (0.50, 0.48)},
                {"src": "clips/space/magnetic_field_diagram.mp4", "t0": 1.0, "dur": 4.2, "zoom": 1.10, "motion": "push", "focus": (0.54, 0.50)},
                {"src": "clips/space/earth_iss_horizon.mp4", "t0": 2.0, "dur": 4.5, "zoom": 1.16, "motion": "push", "focus": (0.54, 0.56)},
            ],
        },
        {
            "narration": "Cut off that nightly wash cycle permanently, and your immune system, temperature control, and nervous system unravel from the inside out. Sleep isn't downtime — it's the price of staying conscious.",
            "silence_drop": True,
            "sfx": "sub_boom",
            "sfx_gain": 0.54,
            "dim": 0.30,
            "title": ["SLEEP IS NOT DOWNTIME", "IT IS MAINTENANCE"],
            "subtitle": "NEXT: WHAT 15 YEARS OF ISOLATION DOES TO THE BRAIN",
            "accent": "#E5B84B",
            "tail": 1.6,
            "shots": [
                {"src": "clips/space/earth_iss_horizon.mp4", "t0": 6.0, "dur": 5.5, "zoom": 1.16, "motion": "push", "focus": (0.54, 0.56)},
                {"src": "clips/time_clock/nasa_stars_night_timelapse.mp4", "t0": 7.0, "dur": 6.5, "zoom": 1.14, "motion": "pull", "focus": (0.50, 0.48)},
            ],
        },
    ],
}


def main() -> int:
    out = render_episode(EP_DIR, SPEC)
    print("EP01_DONE:", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
