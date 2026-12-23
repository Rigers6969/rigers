# Adding this video engine to Seedcast

For Claude Code on the owner's Windows PC. The owner (GERSI, not technical, short plain English) owns both projects and asked on
Dec 23, 2026 to move the video code into Seedcast. Goal: a second video style, "Animated explainer", next to the one Seedcast has now.

## Safety first
- `C:\Users\GERSI` itself is a git repo linked to `rigers007`. Never run `git add`, `commit` or `push` there or in Seedcast.
- Back up `C:\Users\GERSI\Downloads\voice-generator\autopilot` to a dated folder next to it before changing anything.
- Seedcast is live and has customers: keep the current style as the default, and don't touch billing, licence keys, `.env` files,
  the website or the customer zip until the owner has watched a test video and said yes.
- Seedcast's code and keys stay on the PC. Never copy them into the public `rigers` repo.

## 1. Get the engine (about 10 MB, not the whole project)
In a temporary folder:

    git clone --depth 1 --filter=blob:none --sparse -b claude/sweet-dijkstra-lyzrb5 https://github.com/Rigers6969/rigers engine_src
    cd engine_src
    git sparse-checkout set longs_src/engine longs_src/fonts longs_src/example_json longs_src/shorts_wil17_weigh longs_src/shorts_wil18_drop longs_src/shorts_htp07_million longs_src/shorts_htp09_printer longs_src/shorts_fl04_rule fonts shorts_src/engine

Copy `longs_src`, `shorts_src` and `fonts` into one folder inside Seedcast (for example `autopilot/explainer_engine/`), keeping
their places next to each other: the code finds fonts and planet pictures by those paths. Don't copy the `.git` folder.

## 2. Install (use Seedcast's own Python environment)
    pip install kokoro-onnx soundfile skia-python scipy numpy pillow edge-tts
    python shorts_src/engine/download_models.py     (free Kokoro voice, about 350 MB, once)
`ffmpeg` must be on PATH; Seedcast probably ships one already, so reuse it.

## 3. Prove it works before connecting anything
    cd longs_src/engine
    set SHORTS_SCALE=1
    python explainer.py ../example_json --vertical --check
    python explainer.py ../example_json --vertical
Result: `content/example-json-short/final.mp4`, `cover.jpg`, `metadata.json`, `subtitles.srt`. SHORTS_SCALE=1 is 1080x1920; leave it out for 4K.
The Windows path (spawn workers) was tested on Linux with `ENGINE_SPAWN=1` and gave the same frames. It has not run on real Windows yet.

## 4. Connect it to Seedcast
Seedcast's AI writes one `spec.json` per video in its own new folder, then runs `explainer.py <folder> --vertical`.
Use `spec.json`, never `spec.py`: json is only data, so text written by an AI can't run code.

- Fields: `SLUG` (a-z 0-9 -), `TITLE`, `HOOK` (line on top), `CHANNEL`, `VOICE` ("kokoro:am_michael@1.08"), `SCENES` (4-6), `UPLOAD`
  (`title`, `description`, `tags`, `pinned`). See `example_json/spec.json`.
- Every scene has `kind`, `lines` (what the voice says) and that kind's own settings. `at` = a word from that scene's own `lines`:
  the item appears when the voice says it.
- Give the AI this short list first, with the settings copied from the example specs and the drawing functions in `templates.py`
  and `templates_vert.py`: statement, counter, reveal, checklist, hbars, vbars, timeline, cards2, share, icons_row, world, drop, money, endcard.
- Colours are hex strings in json (in the .py examples GOLD, RED and so on are constants from `draw.py`).
- Run `--check` after every AI answer. It names the wrong scene, setting or cue word: send that text back to the AI, up to 3 tries,
  then fall back to the current style.
- The AI must list a source for each fact, and Seedcast should keep its own fact check.

## 5. Before customers get it (tell the owner, don't skip)
- **Licences:** check each package's licence before shipping it in a paid product. Look hard at `phonemizer-fork` and `espeakng-loader`
  (they come with kokoro-onnx; espeak-ng is GPL) and `edge-tts` (an unofficial way to use Microsoft's voices: leave it out of the product).
  `explainer.py` imports edge_tts at the top, so make that import optional. Fonts: Inter, Anton and DM Serif are open fonts; ship their licence files.
- Leave out this project's Autopost and API keys. Posting for customers needs Seedcast's own Google app, probably with Google's review.
- Test on a second Windows PC without Python installed, the way a customer would have it.

## Done means
One Short made by Seedcast from a typed topic in the new style, watched by the owner, with the old style still working.
