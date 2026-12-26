"""@dabolian3-style Roblox-meets-Pixar Surreal AI-Animated Short via fal.ai.

Generates 4 crisp 9:16 Roblox+Pixar keyframes (Flux Pro 1.1 on fal.ai, ~$0.16)
and animates all 4 in parallel with Hailuo-02 Image-to-Video (~$1.08),
then stitches at 1080x1920 30fps with bold yellow outlined 1-2 word captions.
Total cost: ~$1.24.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))

from autopost.video_ai import SceneSpec, build_ai_short, generate_fal_image

OUT_DIR = REPO_ROOT / "content" / "ai-dabolian-roblox-giant"
FRAMES_DIR = OUT_DIR / "frames"

STYLE = (
    "Bright sunlit 3D video game screenshot blending glossy blocky Roblox-style R6 characters "
    "with a huge expressive Pixar-style cartoon giant in a vibrant European cobblestone village "
    "with red terracotta tile roofs, white stone walls, wooden scaffolding, and a crisp clear blue sky. "
    "Sharp shadows, playful surreal humor, zero text, zero watermarks, vertical 9:16 framing."
)

SHOTS = [
    {
        "id": "01_mayor_balcony",
        "image_prompt": (
            f"{STYLE} Foreground left: a blocky Roblox-style mayor wearing a brown top hat, curly brown mustache, "
            "brown tuxedo suit, and gold chain necklace standing on a stone balcony waving one blocky arm excitedly "
            "at the camera with his mouth open talking. Background right: a colossal Pixar-style cartoon giant with "
            "messy dark hair, huge round expressive eyes, and a blue tunic peeking over the red tile rooftops and stone wall. "
            "Tiny blocky Roblox villagers gather in the sunny town square below."
        ),
        "video_prompt": (
            "Smooth 3D animated Roblox and Pixar hybrid video. The blocky Roblox mayor on the balcony gestures "
            "wildly with his arms while talking excitedly to the camera, his mustache bouncing. Behind the village wall, "
            "the huge Pixar-style giant blinks his massive eyes and tilts his head down toward the tiny waving villagers below. "
            "Bright sunny daylight, lively camera motion."
        ),
        "narration": "In this town, every single morning, the villagers have one bizarre job: keep the giant from sneezing.",
    },
    {
        "id": "02_giant_itchy",
        "image_prompt": (
            f"{STYLE} Extreme close-up of the colossal Pixar-style giant's expressive face filling the background — "
            "huge glossy wide eyes staring nervously at a tiny blocky Roblox villager wearing suspenders, yellow scarf, "
            "and curly brown hair standing on a tall wooden scaffolding platform right in front of the giant's giant nose, "
            "holding up a bright yellow garden rake to scratch between the giant's eyebrows."
        ),
        "video_prompt": (
            "Smooth 3D animated Roblox and Pixar hybrid video. The tiny blocky Roblox villager on the wooden scaffolding "
            "vigorously scratches the giant's forehead with the bright yellow rake while smiling. The giant's massive "
            "expressive Pixar eyes cross slightly and squint in hilarious relief as his huge nose twitches. "
            "Crisp sunlit 3D cartoon animation."
        ),
        "narration": "If his nose gets even a tiny bit itchy, two brave workers climb the scaffold with a giant yellow rake.",
    },
    {
        "id": "03_giant_sneeze",
        "image_prompt": (
            f"{STYLE} Wide dramatic shot of the sunlit cobblestone village square as the colossal Pixar-style giant "
            "behind the town wall puffs up his cheeks and lets out a massive comical cartoon sneeze — sending a swirling "
            "gust of white wind clouds and flying yellow leaves across the red tile rooftops while tiny blocky Roblox "
            "villagers hold onto lampposts and top hats flying off their heads."
        ),
        "video_prompt": (
            "Smooth 3D animated Roblox and Pixar hybrid video. The colossal Pixar giant rears back and lets out a huge "
            "comical sneeze, blasting swirling cartoon wind gusts and golden leaves across the village roofs. Tiny blocky "
            "Roblox villagers lean back clinging to lampposts as the mayor's brown top hat flies off into the blue sky. "
            "Dynamic shaky camera."
        ),
        "narration": "Because last Tuesday they were three seconds late — and one sneeze blew every roof straight into the next county.",
    },
    {
        "id": "04_mayor_smile",
        "image_prompt": (
            f"{STYLE} Close-up of the blocky Roblox-style mayor in his brown top hat and gold necklace standing proudly "
            "in the sunlit village street holding a shiny golden trophy feather while the colossal Pixar-style giant "
            "in the background gives a huge happy thumbs-up with a giant goofy grin over the red rooftops."
        ),
        "video_prompt": (
            "Smooth 3D animated Roblox and Pixar hybrid video. The blocky Roblox mayor grins proudly, nods at the camera, "
            "and waves the golden feather while tiny blocky villagers cheer and jump behind him. Over the rooftops, "
            "the giant beams with a huge happy smile and gives a massive thumbs-up. Bright cheerful 3D animation."
        ),
        "narration": "Now the mayor pays triple overtime for nose duty — and that is why...",
    },
]


def main() -> None:
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    # 1. Generate all 4 9:16 Roblox+Pixar keyframes in parallel on fal.ai
    img_paths = [FRAMES_DIR / f"{s['id']}.jpg" for s in SHOTS]
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = [
            pool.submit(generate_fal_image, s["image_prompt"], p)
            for s, p in zip(SHOTS, img_paths)
        ]
        for f in futs:
            f.result()

    # 2. Animate all 4 keyframes in parallel with Hailuo-02 & stitch final.mp4
    scenes = [
        SceneSpec(
            id=s["id"],
            image_path=p,
            preset="hailuo-i2v",
            narration=s["narration"],
            video_prompt=s["video_prompt"],
        )
        for s, p in zip(SHOTS, img_paths)
    ]
    final = build_ai_short(OUT_DIR, scenes, voice="en-US-AndrewMultilingualNeural", rate="+14%")
    print(f"READY: {final}")


if __name__ == "__main__":
    main()
