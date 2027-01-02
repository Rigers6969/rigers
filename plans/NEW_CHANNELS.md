# Daily run for the 3 new channels (since Dec 26 2026)

Channels: Inside You Lab (`iyl`), Maps Gone Wrong (`mgw`), How Big Really (`hbr`). Since Dec 27, evening: **until Mar 27, 2027: 4 Shorts on each channel on Tuesday, Thursday and Saturday (12 that day), 3 on other days (9)**, owner's order.
Topics: `plans/TOPICS_3_MONTHS.md` (tick what is queued).
Their list is `newchannels/queue.json`, posted by the "New channels" workflow. `autopost/queue.json` belongs to the owner's PC tool, which marks these channels frozen and
focuses on an old one: the owner's own words here win. Never touch that file, never copy its freeze, never add an old channel.
Goal: 1,000 subscribers and 20M Shorts views in 90 days on each channel (the rule from Feb 1, 2027). Owner's rules: no use of their PC, no vidIQ, no helper agents, low usage.

Every day, for tomorrow:
1. `git fetch origin claude/dreamy-einstein-imeyk4 claude/sweet-dijkstra-lyzrb5`, check out `claude/dreamy-einstein-imeyk4`, merge both.
2. `python channel_numbers.py`. More of what beats that channel's normal, never a format that flopped twice, never a used topic.
3. Tomorrow's count per channel (4 on Tue/Thu/Sat, else 3), each with its own topic and its own unique `OPENING_TEMPLATE` (the check refuses two alike on one day): `shorts_src/<iyl|mgw|hbr>NN_topic/` (`spec.py`, `scenes.glsl`). Start from that channel's newest folder.
   15-20 s, 5-6 lines, one surprise every 3 s, the title question in the first second, last line leads back to the start. Check every fact.
   Maps: `make_map.js` (needs `npm i world-atlas topojson-client d3-geo` in a scratch folder), always equal-area.
4. In the folder: `SHORTS_SCALE=1 SHORTS_VOICE=kokoro python ../engine/engine.py . --stills`, look at `content/<slug>/sheet.jpg`, fix, then a full
   preview without `--stills` (background). Fresh machine first: `pip install -q kokoro-onnx soundfile skia-python moderngl` and `python shorts_src/engine/download_models.py`.
5. Add those lines (9 or 12) to `newchannels/queue.json` (drop lines whose day has passed), morning, afternoon and evening for each channel: different, uneven minutes, changed every day, and 30 minutes or more from every other line that day.
   `AUTOPOST_QUEUE=newchannels/queue.json python autopost/post.py check --strict` must pass. Commit, push to both branches (the push starts the robot), then read the run's result.
6. Log below. Tell the owner in a few short lines: numbers, what is scheduled and when, anything they must do.

## Log
- Dec 25: noise at 3 AM, countries in the wrong place, Earth as a marble. Dec 26: stood up too fast, Moon on America, ocean depth.
- Dec 26, 14:45: Maps 1,508 and 1,390; Big 1,222 and 1,064; Inside 189 (noise) and 1,264 (stand up). An everyday feeling beat the scary night one;
  maps lead. Dec 27 therefore: hot chili (everyday feeling), true size of Alaska and others (map drop), Megalodon (size, with an animal as a test).
- Dec 27, 9:13: the owner published the Dec 27 videos by hand around midnight (so nothing was left for that evening). After 9 h: Maps true sizes 1,385
  (148/h, best), Chili 1,188 (127/h), Megalodon 1,038 (111/h). Older: Moon on America 1,786, Stand up 1,506, Ocean 1,335. Subscribers 2 / 2 / 0.
  Dec 28 therefore: Russia on Africa (country drop with a "what if" title), foot falls asleep (everyday feeling), distance to the Moon (space beats animals).
  Already dropped on maps: Australia, Chile, Japan, Indonesia, Moon, Pluto, Olympus Mons, asteroid, Alaska, Brazil, Madagascar, Kazakhstan, Russia, Greenland, India, Antarctica.
- Dec 27, evening (public numbers 16:10): Maps 5,313 views, Big 3,866, Inside 3,159; subscribers 2 / 0 / 2. True sizes (1,915) leads.
  Made: Australia on the Moon, Sun size, brain freeze (tonight); Texas on Europe, countries flipped, black hole sizes, Everest, knuckles, goosebumps (Dec 28).
  Also dropped on maps now: Texas, California, Montana, Florida (on Europe); flipped: Norway, Japan, Britain, Chile.
- Dec 28 (9:13, public numbers): Foot asleep 1,754 (best, 30 likes), Stand up 1,527, Chili 1,431, Bigger 2,154, Australia on the Moon 1,855 (138/h, fastest). Subscribers 3 / 2 / 0.
  Made for Dec 29 (4 each): Mexico on Europe, Europe next to America, dig through Earth, China on the USA; stomach growl, sneeze, dizzy, hiccups; Burj Khalifa, Saturn's rings, Jupiter, all the gold.
  Also dropped on maps now: China, Algeria, New Zealand, UK (on the USA); Mexico, Argentina, Vietnam, Cuba (on Europe).
- Dec 29 (9:13, public numbers): Australia on the Moon 3,319 (best of all), Foot asleep 2,284, true sizes 2,225; knuckles 1,548, Megalodon 1,549. Moon distance slowest (569 after 13 h), Russia on Africa and flipped about 1,300 to 1,400. Subscribers 3 / 2 / 2.
  Made for Dec 30 (3 each): USA on Mars (another world, like the Moon one), Canada on Africa, USA on Australia; hold in a fart, yawn, funny bone; all the water in one ball, Titanoboa (an animal, like Megalodon), neutron star.
  Also dropped on maps now: Canada, Mongolia, Sweden, Spain (on Africa); France + Spain + Germany + Italy, Bangladesh, Ireland (on Australia); all continents on Mars.
  Reusable drawings: iyl13 `eyeS` (eye), `face`; iyl12 `bugs`, `puff`, `tube`; iyl14 `arm`, `hand`; hbr13 `snake`, `coil`, `bus`, `car`, `fish`; hbr14 `town`, `nstar`, `crowd`; hbr12 `wball`, `dryE`, `apple`.
  New helpers to make days faster: `shorts_src/kit/maps.py` + `maps_head.js` (country drops), `shorts_src/kit/plain.py` (any shader video: one INFO table).
- Dec 30 (9:13, public numbers): Maps 19,742 views, Inside 12,472, Big 8,288; subscribers 3 / 3 / 5. Best: Australia on the Moon 3,402, flipped 2,672, Foot asleep 2,373, true sizes 2,257; China on the USA fastest (137/h), gold cube 104/h. Weakest: Hiccups, Saturn's rings, Mexico on Europe.
  Made for Dec 31 (4 each): Jupiter's storm on the USA, more flipped countries, Africa on Russia, Germany on Texas (one state each); wrinkly fingers, wrong pipe, hold your pee, rub your eyes; blue whale, dino asteroid, a trillion dollars, Andromeda.
  Also flipped now: Italy, Sweden, Vietnam, Argentina. Dropped: red spot, Mars canyon, Ceres, Enceladus, Germany, Turkey, Italy, Poland (on the USA); Africa, Antarctica, Egypt, New Zealand (on Russia).
  Maps kit: base rings tagged "hi" are highlighted; "decor" in map.json paints craters or bands on a piece. Captions split numbers with a comma or a dot: write "31 thousand", not "31,000".
  Reusable drawings: iyl15 `tip`, `under`, `tyre`; iyl16 `throat`; iyl17 `bladder`, `kid`, `fruit`; iyl18 `ball`, `cells`, `phos`; hbr15 `eleph`, `krill`, `bal`; hbr16 `roid`, `crater`, `ballB`; hbr17 `cubeM`, `bill`, `man2`; hbr18 `gal`, `hill`.
- Dec 31 (9:13, public numbers): Maps 25,674 views, Big 18,423, Inside 13,084 (YouTube counts late); subscribers 3 / 6 / 4. Best: Australia on the Moon 3,498, Yawn 2,935 in 19 h (fastest ever on Inside), flipped 2,807, dig through Earth 2,391, Foot asleep 2,380; dino asteroid 1,198 in 7 h. Weakest: Hiccups, neutron star, USA on Mars, Stomach growl.
  Made for Jan 1 (3 each): Pluto on Russia (worlds peeled flat), land and sea swapped, everyone in Texas; leg cramp, cry, falling jerk; biggest star, biggest wave, deepest hole.
  Maps kit: `drop(..., LABEL="...")` changes the small line over the name. Dropped: Pluto, the whole surface of Pluto (Russia), the Moon (Africa + Australia) and Ceres (Argentina); all people in Texas, California, Nebraska, Rhode Island.
  Reusable drawings: iyl19 `leg`, `fibre`; iyl20 `drain` (eye with tear pipes); iyl21 `nerves`, `bed`, `night`; hbr19 `giant`; hbr20 `bigW`, `esb`, `slope`, `tree`; hbr21 `strata`, `derrick`, `plate2`; mgw20: a map with land and sea swapped. The head drawing needs `OPEN = 0.` set, or it turns white.
- Jan 1 (9:13, public numbers): Maps 30,908 views, Big 23,868, Inside 23,457; subscribers 5 / 7 / 4. Best: Australia on the Moon 3,518, Yawn 2,937, flipped 2,834, dig through Earth 2,401, Foot asleep 2,380; from Dec 31: blue whale 1,622, Italy flipped 1,529, Jupiter's storm 1,447, dino asteroid 1,355. Weakest: Andromeda 454, Wrinkly fingers 4 (stuck).
  Lesson: animals and concrete things win on Big (far space loses); everyday feelings win on Inside; other worlds, flips, digging and USA drops win on Maps.
  Made for Jan 2 (4 each): dig from Africa, Mars on the USA, the world upside down, Africa splitting; mosquito bite, paper cut, ears pop, cold water; jellyfish, squid eye, T. rex, Titanic.
  Dug so far: Spain, China, USA, Greenland, Botswana, Peru, Borneo, Australia. Dropped: Mars, Mercury, Europa, Mimas (on the USA).
  Reusable drawings: iyl22 `msq`, `skinCut`, `rbc`; iyl23 `paper`; iyl24 `earCut`, `skyP`; iyl25 `sea`, `above`, `floe`, `swim`; hbr22 `jelly`, `tower`; hbr23 `eyeQ`, `sball`, `squid`, `sperm`; hbr24 `rex`, `jung`, `tooth`, `stego`; hbr25 `tita`, `icon`, `prop`, `oce`; mgw24 and mgw25: map labels with `pin`.
- Jan 2 (9:13, public numbers): Maps 37,343 views, Inside 27,138, Big 24,505 (counted late); subscribers 6 / 4 / 8. Best new ones: land and sea swapped 3,821 in 18 h (20 likes, best of all maps), everyone in Texas 2,895 in 15 h (28 likes), deepest hole 2,192. Weakest: Andromeda 481, Pluto on Russia 821, Wrinkly fingers 9 (stuck).
  Lesson: maps that change the whole world, and maps about people, now beat country drops.
  Made for Jan 3 (3 each): all oceans drained, half the world in one circle, Russia slides to the equator; burp, butterflies in the stomach, door shock; Quetzalcoatlus, all people in one ball, the Great Pyramid.
  Slid on the flat map so far: Russia, Greenland, India, Iceland, Canada. People maps used: the circle, Canada, Australia, Egypt, Bangladesh.
  Reusable drawings: mgw26 `sea_map` (real sea depth PNGs, any water level), mgw28 `slide` + `merc` (move any country on a flat map), mgw27 circle and city dots; iyl26 `gate`, `bub`; iyl27 `bfly`; iyl28 `bolt`, `zap`, `finger`, `door`; hbr26 `qstand`, `qfly`, `jet`, `gir`; hbr27 `pball`, `cityB`; hbr28 `pyW`, `lib`, `pitch`.

## The private dashboard (white, one page per channel)
- Page: `private_numbers/page.html`. Built files go in `content/dash/`, which stays out of git: this repo is public and the numbers are private.
- Refresh: run the "Private numbers" workflow, unlock its log with the private key, run `private_numbers/build.py numbers.json say.json`, publish to the same private artifact.
- The private key lives only in the session's scratchpad. If it is gone, make a new pair and commit only the new `key.pub`.
- The rules for ad money double on Feb 1, 2027 (1,000 subs + 20M Shorts views in 90 days, or 8,000 long-video hours).

## STOPPED on Dec 27, 2026 by the owner
- The 3 old channels (Deep Field44, How do they profit, THE Archive): never post there again unless the owner asks.
- Dec 27, evening: the owner turned the 3 NEW channels back on, 3 Shorts a day each. The old "Autopost" workflow stays disabled.
