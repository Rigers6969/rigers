# What If Lab - "What If Every Star Disappeared for 5 Seconds?"

The source of the first What If Lab Short (made 19 Dec 2026). Everything is drawn by code - no stock clips:

- `shader.glsl` - the 12 scenes (night skies, Milky Way, Alpha Centauri, Polaris star trails, the Sun, Earth, the city at noon)
- `render.py` - runs the shader (moderngl, offscreen) and adds the on-screen labels, counters and the gold title
- `synth.py` - the music and sound effects, timed to the story
- `make_short.py` - the whole build: Microsoft voice (en-US-GuyNeural) with word timings -> pictures -> music -> the app's
  own captions / zoom punches / loudness pass (`video_editor.apply_edits`). The finished video lands in
  `content/what-if-lab-what-if-every-star-disappeared-for-5-seconds/`.

Rebuild (Linux with an OpenGL/EGL driver, e.g. a Claude Code cloud session):

    pip install moderngl edge-tts scipy pillow numpy
    python shorts_src/what_if_every_star/make_short.py

The Earth textures are downloaded on the first run (three.js examples, NASA imagery). `--fake-voice` tests the
pipeline without the voice server.
