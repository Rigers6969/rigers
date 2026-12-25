# Daily run: what the morning session does (Dec 21 2026 to Mar 20 2027)

The owner set this plan on Dec 20 2026. A new session starts every morning at 08:13 UTC (09:13 Albania),
reads this file, makes **tomorrow's** videos, sends them to the owner, updates the log below and pushes.

**STOPPED Dec 24: the owner said "dont post anything or run anything". Make, schedule and post nothing until they ask again.** (Autopilot was on from Dec 23.) Videos go out only through `autopost/` for these 3 channels. If the owner says "stop autopilot", set mode "off".
Send video files in the chat only for a video the robot failed to make.

## The plan (Albania time, UTC+1), the same for every channel

| Channel | Shorts | Long videos |
|---|---|---|
| What If Lab (YouTube: Deep Field44) | 3 a day: 9:00, 15:00, 21:00 | 2 a week: Wednesday and Sunday 18:00 |
| How They Profit | 3 a day: 9:00, 15:00, 21:00 | 2 a week: Wednesday and Sunday 18:00 |
| The Forgotten Lab | 3 a day: 9:00, 15:00, 21:00 | 2 a week: Wednesday and Sunday 18:00 |

So each day: 9 Shorts. Each Wednesday and Sunday: 3 long videos (start them 2 days before).

## Every morning, in order

1. `git fetch origin claude/dreamy-einstein-imeyk4 && git checkout claude/dreamy-einstein-imeyk4`.
2. Read the log at the bottom: what was made already, which topics were used. Never repeat a topic.
2b. **Setup (free voice):** `pip install -q kokoro-onnx soundfile skia-python edge-tts moderngl` and
   `python shorts_src/engine/download_models.py` (350 MB from GitHub, once per session).
2c. **Analytics bot first, before any topic is chosen (the owner wants every video based on the numbers).**
   Run `python analytics_bot.py` and read all of it. No vidIQ (the owner does not want it).
   - It shows every recent video on our 3 channels (WINNER / FLOP against that channel's own normal pace), what changed
     since yesterday, and which Shorts of small rivals are taking off. Ignore EARLY ones.
   - Then choose tomorrow's 3 Shorts per channel like this:
     1. **Double down:** a new topic in the same format as that channel's best WINNER.
     2. **Proven outside:** a rival topic with a high views/subscribers number, told our own way.
     3. **Test:** one new hook or format, so we keep learning.
     Never a format that flopped twice. Same visual style and length as the winners unless testing.
   - Write in the log, per Short: which number or video made you choose it. If you can't name one, choose another topic.
   - Private numbers (how long people watch, where they leave) come only from a "CHANNEL REPORT" the owner pastes.
     When there is one, fix the exact second where people leave.
   - If the bot can't read YouTube, say so in the final message and use the last `plans/analytics/latest.txt`.
   - Write tomorrow's posts into `plans/analytics/next.json` (per channel: day, time, title, why), then run the bot again if you changed
     it after the first run, and refresh the owner's ONE private dashboard (all 3 channels, numbers kept separate; owner asked Dec 23):
     claude-artifacts `get_artifact` for the live version, then `publish_files` with slug 5d5c7561-b1ff-4fb5-8c93-f26ecf4582ed, base_version,
     and `<folder>/data.json` + `<folder>/pics.json` for what-if-lab, how-they-profit and forgotten-lab from `plans/analytics/dashboard/`.
     The page is `dashboard/index.html`. The 3 older one-channel pages are no longer refreshed.
   - Commit `plans/analytics/` every day: the bot compares with the days before.
   - Every Sunday, add a short scoreboard: subscribers and Shorts views per channel against 1,000 subs and 10M views in 90 days.
3. **Make tomorrow's 9 Shorts**, 4K. **Use the cheap template path wherever you can** (the owner is on
   Claude Pro, so usage is tight): write only a small `spec.py` with library scenes, no new drawing code.
   - **Template Shorts (default for How They Profit and The Forgotten Lab, fine for What If Lab too):**
     a folder `longs_src/shorts_<channel><NN>_<topic>/spec.py` with SLUG, TITLE, HOOK (the line on top),
     CHANNEL, `VOICE = "kokoro:am_michael@1.08"`, 4-6 SCENES using only the scene kinds in
     `longs_src/engine/templates.py` / `templates_doc.py` and icons in `draw.py` / `icons_doc.py`, and UPLOAD.
     Copy `longs_src/shorts_htp01_hotdog/spec.py`. **Cheapest of all:** re-use a run of scenes from a finished
     long episode with `engine/shortcut.py` (see `longs_src/shorts_fl01_street/spec.py`): pick scene numbers from
     that episode's `content/<slug>/plan.json`. Never re-use the same run twice (check the log). 25-45 s. Make text appear early (`at=0.1`) so no scene
     sits empty. Forgotten Lab: `THEME = "archive"`, `FONT_MAP`, `MUSIC = "doc"` like `fl01_semmelweis`.
     Run `cd longs_src/engine && SHORTS_SCALE=1 python explainer.py ../<folder> --stills --vertical`,
     look at the sheet once, then `python explainer.py ../<folder> --vertical` (4K out).
   - **Custom What If Lab Shorts** (GLSL scenes, `shorts_src/dayNN_*`) cost far more usage: at most one
     a day, and only for a topic that needs a real simulation. Add `SHORTS_VOICE=kokoro` for the free voice.
   - Re-using facts from a channel's long episode is fine and cheap: those facts are already checked.
4. **On Monday and Friday:** make the 3 long videos due Wednesday or Sunday (`longs_src/<channel><NN>_<topic>/spec.py`,
   engine `longs_src/engine/explainer.py`, `VOICE = "kokoro:am_michael"`, library scenes only unless one custom
   scene really matters). Long videos take longest: start them first that day.
5. **Hook rule:** every video opens with the question or claim **plus** a punch line in the first 3 seconds
   (stakes, a surprising number, or "almost everyone gets this wrong"), never the question alone.
   Topics: `plans/30_DAY_PLAN.md`, or what is trending this week if it fits the channel. Check every fact.
6. **Send the videos** with SendUserFile (status "proactive", display "attach"), one card per channel.
   Name each file so the owner knows when to post it:
   `<Mon DD> - <HH-MM> - <Channel> - <Title>.mp4`, and next to it `... - UPLOAD.txt`
   (title, description, tags, pinned comment; altered content: Yes). Put the files in
   `content/to_post/<Mon DD>/` first.
   **Autopost** (owner asked Dec 22, "posting is autopilot"): GitHub makes and schedules the videos listed in `autopost/queue.json`
   (rules in `autopost/post.py`). Every video for tomorrow gets a line there (channel, Albania time, spec folder, `"long": true` for long ones);
   drop lines older than 2 days, run `python autopost/post.py check`, and push to `claude/sweet-dijkstra-lyzrb5`: the push starts it.
   Then read the result: `gh api repos/rigers6969/rigers/actions/runs?per_page=1` and, if it failed, that run's jobs and logs.
   **ON since Dec 23, the owner said "turn autopilot now".** Tell the owner each day what was scheduled and what they must post themselves.
   `mode`: "test" = private copies, "on" = real scheduling. Both `longs_src` specs and `shorts_src/dayNN` folders work there.
   While the mode is not "on", the owner posts by hand and still gets the files. Never list a video the owner has already posted.
7. Commit the specs (not the mp4s, `content/` is not in git) and push to `claude/dreamy-einstein-imeyk4`
   and `claude/sweet-dijkstra-lyzrb5`. Add a line to the log.
8. End with one short message to the owner: the list of what to post tomorrow and when.

## YouTube safety (owner asked Dec 21: keep 3 Shorts a day, add these rules)

YouTube refuses to monetize "inauthentic content": mass-produced videos that look the same with small changes.
- Every Short must say something new: a new fact, angle or story. Never re-use a scene run or clip already
  in the log, never re-upload anything, never use other people's videos.
- Vary the look every day: rotate scene kinds (counter, tag, quote, timeline, flow, compare, people, chart...),
  dark and light scenes, and the hook style (number, question, claim, "almost everyone gets this wrong").
  No two Shorts of one channel on the same day may open with the same scene kind.
- Cut-downs from a long episode: at most 1 a day per channel. The other Shorts are new template Shorts on
  new topics (new facts, checked). The well of long-episode scenes runs dry fast, so plan new topics.
- Every UPLOAD.txt says: Altered or synthetic content: Yes.

## Rules

- The owner's Claude usage is limited (Claude Pro): no helper agents, look at one contact sheet per video
  (not many frames), short replies, read only the parts of files you need.
- Never put the owner's name, email or keys in any request. Never print keys.
- If something fails, still send what is ready and say plainly what is missing.

## Already made (log)

- What If Lab Days 1-15 (`shorts_src/what_if_every_star`, `shorts_src/day02` ... `day15`).
  Days 1-6 are on YouTube. Day 3 (fixed, 4K) and Days 7-15 (4K, new hooks) were sent to the owner on Dec 20-21.
  Day 13 (Chase Midnight) is for Dec 31.
- What If Lab slots already filled (sent Dec 20-21, the owner posts them): Dec 21 Day 3, 7, 8;
  Dec 22 Day 4 (was scheduled on YouTube earlier, goes out by itself at 9:00), 9, 10;
  Dec 23 Day 5 (by itself at 9:00), 11, 12; Dec 24 Day 6 (by itself at 9:00), 14, 15; Dec 31 9:00 Day 13.
  So What If Lab needs new Shorts from Dec 25 on (and only 2 for Dec 31). How They Profit and
  The Forgotten Lab need 3 Shorts each from Dec 22 on.
- How They Profit 01 Costco (`longs_src/htp01_costco`), 02 McDonald's (`longs_src/htp02_mcdonalds`, not rendered yet).
- The Forgotten Lab 01 Semmelweis (`longs_src/fl01_semmelweis`), 02 Henrietta Lacks (`longs_src/fl02_hela`, not rendered yet).
- What If Lab topics still free: Days 16-30 in `plans/30_DAY_PLAN.md` (Drink Seawater, Earth Rings, Mariana Trench, ...).
- Dec 21: built the free voice (Kokoro) and the template Short mode (`explainer.py --vertical`).
  Test Short: How They Profit "Costco hot dog" (`longs_src/shorts_htp01_hotdog`), sent for Dec 22 9:00.
- Dec 21 (made Dec 21 night): How They Profit Shorts from Costco scenes 7-16 (2 cents), 18-22 (renewal),
  30-32 (chicken); Forgotten Lab Shorts from Semmelweis scenes 0-4 (street), 23-27 (scalpel), 48-52 (locked away).
  Slots: Dec 21 HTP 9:00 two cents, 15:00 renewal, 21:00 chicken; FL 9:00 street, 15:00 scalpel, 21:00 locked away.
  Dec 22 9:00 HTP = Costco hot dog (already sent). So for Dec 22 still needed: HTP 15:00, 21:00 and FL 9:00, 15:00, 21:00.
  Costco/Semmelweis runs left unused: Costco 0-4, 26-29, 33-41, 43-52; Semmelweis 7-14, 16-21, 31-35, 38-46, 54-60.
- Dec 21 morning run (its push to GitHub was refused, so its specs are NOT in the repo; this line records
  what it made and sent): Dec 22 HTP 15:00 Costco (another angle), 21:00 Starbucks; FL 9:00 Semmelweis,
  15:00 water pump (John Snow), 21:00 Alice Ball. Long videos rendered: McDonald's, Henrietta Lacks,
  What If Lab "Body in Space". Long schedule set Dec 21: Wed Dec 23 18:00 = Semmelweis (FL, first episode),
  McDonald's (HTP), Body in Space (WIL); Henrietta Lacks moves to Sun Dec 27. Do not repeat Starbucks,
  John Snow, Alice Ball. Costco and Semmelweis are now used enough: pick new companies and people.
- Dec 21 evening (made in the owner's chat, since the morning run's files were not in it): Dec 22 FL 9:00
  Semmelweis scenes 31,33,34 (the rule), 15:00 John Snow pump, 21:00 Alice Ball; HTP 15:00 Costco scenes 44-45
  (one credit card), 21:00 McDonald's landlord (95% franchised, Sonneborn quote). Semmelweis is now used up for Shorts.
- The owner wants every video sent in the main chat too. Always send all 9 Shorts of the day, every day.
- Dec 22 morning, competitor research (vidIQ outliers, Shorts). What works right now, mostly on tiny channels:
  - What If Lab niche: "same thing on every world" comparisons (Speed Nova 1.2M, Physik Compass 682K with 638 subs),
    "which bite cracks the ISS window" (Extinct Odds 2.9M), Zack D. Films "How having four arms would work" (4.9M).
  - How They Profit niche: "how fast do companies make $1 million" races (Peakline 5.8M, MsProject 1.4M),
    branding price tricks (50-cent juice sold for $6: 16.3M), printers (202K), cinema economics (268K).
  - The Forgotten Lab niche: Clarence Dally (929K), Irish Giant on display (613K), Down syndrome discovery credit (520K),
    HeLa cells (1.7M, 519K), "Father of gynecology" (918K), three ancient remedies (595K).
  Use the topic and format only, with our own script, facts and drawings. Never copy a script, footage or thumbnail.
- New full-screen scene kinds in `longs_src/engine/templates_vert.py`: world (jump/weigh), drop, money, heights.
- Dec 22 made: WIL jump 15:00, weigh 21:00 (9:00 = Day 4 by itself), WIL drop race Dec 23 15:00; HTP million race 9:00,
  cinema popcorn 15:00, printer ink 21:00; FL Dally 9:00, Irish Giant 15:00, Marthe Gautier 21:00.
  The older Dec 22 HTP and FL Shorts move to Dec 23 (same times); WIL Days 9 and 10 move to Dec 25, Day 11 to Dec 26.
- Next ideas from the research: branding (same product, two prices), bite force vs materials, ancient remedies, four arms style body changes.
- Dec 22 audit of Deep Field44 (What If Lab): best is "Every Star Disappeared" (2K views, 9x the channel's normal, 3 subs).
  Also good: 5 Tsunamis 1.2K, Reactor 4 1.3K, 5 Space Facts 1.2K. Viewers: 69% male, mostly 25-44; 96% from the Shorts feed.
  Weak spot: 114% watching at 10% of the video, 81% at 25%, 57% at half. So: 20-30 s Shorts, a new visual by second 3,
  the payoff teased early, and no slow setup. Disaster and space topics win; abstract "science" topics get under 50 views.
- YouTube Partner Program: from 2027-02-01 new applicants need 8K watch hours or 20M Shorts views (reported by vidIQ).
- Dec 22 night, **first run of analytics_bot.py** (key works). What If Lab: weighing Short x3.9 and jump Short x3.6 its normal
  pace, everything else about x1, so comparisons / step-by-step escalation win. How They Profit (@financashqip, UCDKiM6NCtIjwKWGLGbq9aHA):
  only ONE public video, Costco 2 cents, 0 views after 31 h; settings look fine (public, not made for kids), so ask the owner whether
  the others are private/deleted. The Forgotten Lab: channel not found, owner must send the link.
  Made from the numbers: WIL19 "What If Gravity Got 100x Stronger?" for Dec 23 9:00 (our weighing format + a rival's 312K views on 213 subs).
  Ideas the bot found (check the log, then use):
  WIL: standing on a neutron star (1.1M / 661 subs, 14 s long), all continents moved to Mars (481K / 478), sleeping for one year, bones made
  of steel, would Saturn float on water. HTP: how all-you-can-eat buffets make money (48K / 146), why Rolls-Royce costs so much.
  FL: the hole in a man's stomach (Alexis St. Martin, 66K / 231), why the stethoscope was invented (28K / 222), Vivien Thomas's blue-baby
  operation (309K / 4.4K), James Barry (864K).
- Dec 22 night: The Forgotten Lab is the YouTube channel "THE Archive" (@thearchive-o3u, UCpcONHy4pAkJWkAyeDa4hYg), confirmed by exact
  titles, descriptions and lengths. All 3 channels are now in the bot. ("Rewriting the Rules" used one similar title; it is NOT ours.)
- Dec 22 night: the real How They Profit channel is @howdotheyprofit008 (UCVpRIQY8NPxzhnu3FbtvNbA, 19 subs), not @financashqip.
  **Why it gets no views:** the two Costco Shorts got 0-1 views; a title search shows dozens of channels posted the same topics with the
  SAME words this month ("Why Costco's Hot Dog Is Still $1.50", "McDonald's Isn't a Burger Company. It's a Landlord."). The generic-medicine
  Short got 36 views in 12 h. So for HTP: no more Costco / McDonald's landlord; before making any video, search the exact title with the
  bot's API and, if 3+ channels already used it, change the topic or the angle and title.
  Title check: 43 channels used the hot dog title in the last month. YouTube allows only about 100 searches a day (resets 9:00 Albania time);
  the bot uses 6. Keep title checks to about 20 searches a day. Dec 22's HTP videos (million, popcorn, printer) were NOT posted on Dec 22:
  told the owner to post those on Dec 23 instead of hot dog / one credit card / McDonald's.
- Dec 23 morning: all three 9:00 autopilot Shorts went public on time. Numbers: WIL Drop a Ball x13.6 (637 views in 1 h), Jump x2.3, Weigh x1.7;
  HTP Same Medicine x3.9 (36 views), both Costco Shorts flops; FL Irish Giant x5.6 (553), Scalpel flop (1). "Drop a Ball" went out at 8:00, not 15:00
  (time changed in Studio, not by the robot). autopost/post.py now also makes `shorts_src/dayNN` videos.
  Made for Dec 24: WIL Earth spins faster 9:00 (scale format = our winners), Sleepwalker 15:00, Sun->black hole 21:00; HTP glasses same owner 9:00
  (shape of Same Medicine), $100 who keeps the most 15:00 (sequel to the million race), Rolls-Royce vs Toyota 21:00 (rival 66K);
  FL Laennec 9:00 (rival 28K/223 subs), Alexis St. Martin 15:00 (theme of Irish Giant + rival 66K/230), Vivien Thomas 21:00 (rivals 690K, 322K).
  Title check found these titles used by 12-24 channels this month, so avoid the plain wording: How Old on Every Planet, Earth Spun 17x Faster,
  $20 Shrimp / Red Lobster, Man With a Hole in His Stomach, Why the Stethoscope Was Invented.
- Dec 24 morning: WIL +3,080 views in a day (11 subs). Lightning Plane x3.1 (1,191 in 13 h), Drop a Ball x1.6 (1,171), Earth Spin 174 in its first minutes.
  FL: Irish Giant x4.4 (682), Alice Ball x1.6 (76 in 12 h), pump handle flop (31), long Semmelweis 0 in 15 h. HTP: Same Medicine 37, the 5 others 0-2.
  HTP check: all public, processed, not made for kids, no region block; YouTube just isn't showing them. Card videos and the money race both got 0.
  New moving scenes in templates_vert.py: `claw` (claw machine), `surgery` (candle-lit table), `world` now takes `r=(from, to)` so a planet shrinks; `money` takes `goal`.
  Made for Dec 25: WIL shrinking Earth 9:00, Day 9 space no suit 15:00, Day 10 knuckles 21:00; HTP four boxes same pill 9:00 (shape of Same Medicine),
  claw machine 15:00 and salary in seconds 21:00 (tests, moving from second 1); FL James Barry 9:00 (rival 884K), Crawford's Christmas surgery 15:00
  (rival 542K / 555 subs), Julia Pastrana 21:00 (theme of Irish Giant).
  Saturated: claw machines "programmed to lose", What If Earth Kept Shrinking (3), Julia Pastrana "exhibited after death" (3).
  Day 11 is for Dec 26. Draft, NOT scheduled: shorts_src/day16_awake_3_days (owner said no for now; use only if they ask).
  Dec 25 is Friday: also make the 3 long videos for Sunday Dec 27 (FL Hela is ready to finish; HTP and WIL need one each).
