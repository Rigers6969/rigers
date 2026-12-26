"""First true AI-Animated Short using fal.ai Hailuo-02 Image-to-Video.

Animates the 5 @ZelvaStudio-style editorial caricature keyframes for
'Why Starbucks Holds More Cash Than Most US Banks' (~$1.35 total on fal.ai),
stitches at 1080x1920 30fps with Edge-TTS narration and bold yellow outlined
1-2 word captions.
"""
from __future__ import annotations

import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))

from autopost.video_ai import SceneSpec, build_ai_short

FRAMES = REPO_ROOT / "longs_src" / "shorts_htp16_starbucks_bank" / "frames"
OUT_DIR = REPO_ROOT / "content" / "ai-starbucks-bank-zelva"

SCENES = [
    SceneSpec(
        id="01_vault_hook",
        image_path=FRAMES / "01_hook_coffee_vault.jpg",
        preset="hailuo-i2v",
        narration="Starbucks is not really a coffee shop. It is secretly a giant bank.",
        video_prompt=(
            "Smooth 2D hand-drawn editorial cartoon animation preserving the exact ink line art and warm colors. "
            "The coffee executive raises his eyebrows with a sly grin, leans forward, gently gestures with his hand "
            "toward the giant vault door behind him while hot steam curls upward from his coffee cup. "
            "Subtle cinematic slow push-in camera movement."
        ),
    ),
    SceneSpec(
        id="02_app_coins",
        image_path=FRAMES / "02_customer_loading_app.jpg",
        preset="hailuo-i2v",
        narration="Every morning, millions of customers load cash onto their Starbucks app before buying a single latte.",
        video_prompt=(
            "Smooth 2D hand-drawn editorial cartoon animation preserving the exact ink line art. "
            "The commuter taps his glowing smartphone screen with his thumb, smiles eagerly, and shiny gold coins "
            "pour smoothly out of the phone into the air while warm coffee steam drifts upward. "
            "Gentle dynamic camera pan."
        ),
    ),
    SceneSpec(
        id="03_gold_mountain",
        image_path=FRAMES / "03_giant_coin_pile.jpg",
        preset="hailuo-i2v",
        narration="Right now, Starbucks holds nearly two billion dollars of customer cash — more than 85 percent of US banks.",
        video_prompt=(
            "Smooth 2D hand-drawn editorial cartoon animation preserving the exact ink line art. "
            "Inside the massive glowing bank vault, shimmering gold coins cascade down the towering mountain of cash "
            "with sparkling golden light rays sweeping across the vault room. Slow dramatic upward camera tilt."
        ),
    ),
    SceneSpec(
        id="04_zero_interest",
        image_path=FRAMES / "04_zero_interest.jpg",
        preset="hailuo-i2v",
        narration="And the wildest part? Unlike a real bank, Starbucks pays you zero percent interest to hold it.",
        video_prompt=(
            "Smooth 2D hand-drawn editorial cartoon animation preserving the exact ink line art. "
            "The suited executive smugly pats the giant emerald piggy bank, winks at the camera, and drops another "
            "gleaming gold coin into the slot as the piggy bank wobbles slightly. Crisp smooth cartoon motion."
        ),
    ),
    SceneSpec(
        id="05_rocket_loop",
        image_path=FRAMES / "05_rocket_expansion.jpg",
        preset="hailuo-i2v",
        narration="They use your free loan to open thousands of new stores — and that is why...",
        video_prompt=(
            "Smooth 2D hand-drawn editorial cartoon animation preserving the exact ink line art. "
            "The giant emerald coffee-cup rocket ignites with roaring golden-orange cartoon flames and billowing "
            "clouds of glowing smoke, lifting dramatically upward into the starry sky as the camera tracks the launch."
        ),
    ),
]


if __name__ == "__main__":
    final = build_ai_short(OUT_DIR, SCENES, voice="en-US-AndrewMultilingualNeural", rate="+12%")
    print(f"READY: {final}")
