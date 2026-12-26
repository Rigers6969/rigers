# Daily run for the 3 new channels (since Dec 26 2026)

Channels: Inside You Lab (`iyl`), Maps Gone Wrong (`mgw`), How Big Really (`hbr`). The owner's PC tool runs the 3 old channels
(What If Lab, How They Profit, The Forgotten Lab) in the same `autopost/queue.json`: never touch its lines or files.
Goal: 1,000 subscribers and 10M Shorts views in 90 days on each channel. Owner's rules: no use of their PC, no vidIQ, no helper agents, low usage.

Every day, for tomorrow:
1. `git fetch origin claude/dreamy-einstein-imeyk4 claude/sweet-dijkstra-lyzrb5`, check out `claude/dreamy-einstein-imeyk4`, merge both.
2. `python channel_numbers.py`. More of what beats that channel's normal, never a format that flopped twice, never a used topic.
3. One Short per channel: `shorts_src/<iyl|mgw|hbr>NN_topic/` (`spec.py`, `scenes.glsl`). Start from that channel's newest folder.
   15-20 s, 5-6 lines, one surprise every 3 s, the title question in the first second, last line leads back to the start. Check every fact.
   Maps: `make_map.js` (needs `npm i world-atlas topojson-client d3-geo` in a scratch folder), always equal-area.
4. In the folder: `SHORTS_SCALE=1 SHORTS_VOICE=kokoro python ../engine/engine.py . --stills`, look at `content/<slug>/sheet.jpg`, fix, then a full
   preview without `--stills` (background). Fresh machine first: `pip install -q kokoro-onnx soundfile skia-python moderngl` and `python shorts_src/engine/download_models.py`.
5. Add 3 lines to `autopost/queue.json`: different, uneven minutes, changed every day, and 30 minutes or more from every other line that day.
   `python autopost/post.py check --strict` must pass. Commit, push to both branches (the push starts the robot), then read the run's result.
6. Log below. Tell the owner in a few short lines: numbers, what is scheduled and when, anything they must do.

## Log
- Dec 25: noise at 3 AM, countries in the wrong place, Earth as a marble. Dec 26: stood up too fast, Moon on America, ocean depth.
- Dec 26, 14:45: Maps 1,508 and 1,390; Big 1,222 and 1,064; Inside 189 (noise) and 1,264 (stand up). An everyday feeling beat the scary night one;
  maps lead. Dec 27 therefore: hot chili (everyday feeling), true size of Alaska and others (map drop), Megalodon (size, with an animal as a test).
