# What If Lab Shorts engine

Makes the viral-style What If Lab Shorts (Days 2-8 so far). Each day is one folder next to this one:

- `scenes.glsl` - the pictures, drawn by a GPU shader, one scene per shot
- `spec.py` - the script, captions, live counter (HUD), effects, sounds and the YouTube upload text

Make one Short:

    python engine.py ../day08_hold_breath            # full video -> content/<slug>/final.mp4
    python engine.py ../day08_hold_breath --stills   # quick contact sheet only

Needs: Python 3.10+, `pip install moderngl numpy pillow edge-tts`, and ffmpeg on the PATH.
The voice comes from edge-tts (internet needed). The planet pictures download once into `tex/`.

Every video: 1080x1920, 30 fps, about -14 LUFS loudness, 20-32 seconds.
