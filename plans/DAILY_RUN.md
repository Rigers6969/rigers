# Daily run: what the morning session does (Dec 21 2026 to Mar 20 2027)

The owner set this plan on Dec 20 2026. A new session starts every morning at 08:13 UTC (09:13 Albania),
reads this file, makes **tomorrow's** videos, sends them to the owner, updates the log below and pushes.

**The owner posts every video by hand.** Do not post, schedule or publish anything through vidIQ
or any other tool. Only make the videos and send them.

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
3. **Make tomorrow's 9 Shorts**, 4K (the Shorts engine's default):
   - What If Lab: a new folder `shorts_src/dayNN_<topic>/` (spec.py + scenes.glsl, copy the style of the
     newest day folders), then `cd shorts_src/engine && python engine.py ../dayNN_<topic> --stills`,
     look at `content/<slug>/sheet.jpg`, fix what's wrong, then render without `--stills`.
   - How They Profit and The Forgotten Lab: cut 30-50 s from that channel's newest long video around its
     strongest moment (with a hook title on top and captions), or make them with the Shorts engine in the
     channel's own look (money/business for How They Profit, dark archive for The Forgotten Lab).
4. **On Monday and Friday:** make the 3 long videos due Wednesday or Sunday (`longs_src/<channel><NN>_<topic>/spec.py`,
   engine `longs_src/engine/explainer.py`). Long videos take longest: start them first that day.
5. **Hook rule:** every video opens with the question or claim **plus** a punch line in the first 3 seconds
   (stakes, a surprising number, or "almost everyone gets this wrong"), never the question alone.
   Topics: `plans/30_DAY_PLAN.md`, or what is trending this week if it fits the channel. Check every fact.
6. **Send the videos** with SendUserFile (status "proactive", display "attach"), one card per channel.
   Name each file so the owner knows when to post it:
   `<Mon DD> - <HH-MM> - <Channel> - <Title>.mp4`, and next to it `... - UPLOAD.txt`
   (title, description, tags, pinned comment; altered content: Yes). Put the files in
   `content/to_post/<Mon DD>/` first.
7. Commit the specs (not the mp4s, `content/` is not in git) and push to `claude/dreamy-einstein-imeyk4`
   and `claude/sweet-dijkstra-lyzrb5`. Add a line to the log.
8. End with one short message to the owner: the list of what to post tomorrow and when.

## Rules

- The owner's Claude usage is limited: no helper agents, short replies, read only the parts of files you need.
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
