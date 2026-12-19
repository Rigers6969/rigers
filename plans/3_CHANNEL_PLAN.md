# The 3-Channel Plan

Three faceless channels, made on your PC by the app that's already in this folder.
Each channel has a **playbook** (`playbooks/*.json`) built from 5 reference channels.
The app follows it for every script, hook, voice and edit, and **learns from your own
results every week**, so each video is written with what the last ones taught.

> **The honest part first.** "I touch nothing" is how channels get *rejected* from
> monetization. Since **15 July 2025** YouTube calls mass-produced, template content
> **"inauthentic content"**, and a human reviewer checks every channel that applies. The
> app does ~95% of the work. **You** do the 5% that keeps you monetizable:
> **about 10 minutes a video** to check facts, add one opinion and press Approve.
> That's ~1.5 hours a week for all 3 channels.

---

## What the app does now (added for launch)

- **Cuts follow the voice.** Each long-video shot starts on the line it shows (Whisper finds the
  words), long shots are split, and zooms alternate, so it no longer feels like a slideshow.
- **Sound effects** on long videos: a soft whoosh on cuts (not every one), a *ching* on money
  numbers, a pop on percentages, a stamp on dates. Made by the app, so no copyright issue.
- **What If Lab Shorts** go through the real-clip Shorts engine (fast cuts, big captions, 8 to 12
  lines) when a Pexels or Pixabay key is saved; otherwise the normal engine makes them.
- **Topic queue:** 2+ weeks of hand-picked topics per channel in `playbooks/topics/`. They're used
  first. When they run out, Claude writes 10 new topics that fit the channel's playbook (it may use
  today's news for ideas), so the plan never runs dry. Your own topics: add them to that file.
- **Weekly learning:** after 4 uploads a channel compares its own videos' views and writes lessons
  into its next scripts. It runs by itself before making a video, at most once a week.
- **Setup check:** the Autopilot page shows a "Before the first video" box listing anything
  missing (Claude key, Pexels key...) with the fix; it disappears when everything is ready.
  `check_setup.bat` shows the same list in a window. Neither ever shows your keys.
- **YouTube loudness:** every long video ends at YouTube's volume level (-14 LUFS), like the
  Shorts already did, so the voice doesn't sound weaker than other channels.
- **Claude:** uses the current Sonnet model (same price per word), with room to think before it
  writes, so scripts don't come back cut off. The page shows **"Claude this month: $X"**.
- **Chapters:** long videos get "0:00 ..." chapters in the description (timeline markers, and
  Google's "key moments").
- **End screen:** long videos end with 12 quiet seconds (blurred last picture, channel name,
  music fading) so YouTube's "watch next" + Subscribe boxes don't cover the last sentence.
- **Upload it yourself box** on every Review card: download buttons, copy title/description/tags,
  then paste the link back so the weekly learning sees the views.

---

## 1. The 3 channels (and why these 3)

| | **HOW THEY PROFIT** | **WHAT IF LAB** | **THE FORGOTTEN LAB** |
|---|---|---|---|
| Niche | How famous companies really make money | "What happens if...?" science and body | True science/history stories nobody tells |
| Format | 8–12 min long videos | 30–40 s Shorts | 12–18 min documentaries |
| Posting | 1 a week (Sun 18:00) | 1 a day (19:00) | 1 a week (Wed 17:00) |
| Its job | **Money:** business viewers = high ad rates | **Growth:** fast subscribers, tests ideas daily | **Watch hours:** long videos pile up the 4,000 h |
| Voice | Ryan (British), calm, dry | Guy (American), fast, curious | Ryan (British), quiet, serious |
| Cut every | 3–5 s | 1.5–2.5 s | 4–7 s |
| Already in the repo | logo, banner, 5 scripts (`channels/NEW_CHANNELS.md`) | logo, banner, 5 scripts | logo, banner, watermark (`channel-kits/the-forgotten-lab`) |

They don't compete with each other, they use three different formats (so you learn which
one your production does best), and all three can be made from stock footage, archive
photos and AI voice, with no camera and no face.

---

## 2. YouTube's rules: what to get right

### Getting into the Partner Program (monetization)
| Level | What you need | What you get |
|---|---|---|
| Fan funding | 500 subscribers + 3 public uploads in 90 days + **3,000 watch hours** (12 months) **or 3M Shorts views** (90 days) | memberships, Super Thanks |
| **Ad money** | **1,000 subscribers + 4,000 public watch hours** in 12 months **or 1,000 subscribers + 10M public Shorts views** in 90 days | ad revenue share |

- Shorts views **don't count** toward the 4,000 watch hours. That's why The Forgotten Lab
  and How They Profit carry the watch hours while What If Lab brings subscribers.
- Also needed: 2-step verification on the Google account, an AdSense account, no active
  Community Guidelines strike, and living in a country where YPP is available.
- After you apply, **a human reviews the channel** (its main theme, most-viewed videos,
  newest videos, titles and thumbnails).

### What gets faceless channels rejected or demonetized
| Rule | What it means for us | How the app handles it |
|---|---|---|
| **Inauthentic content** (was "repetitious") | Videos that look mass-produced from one template, or are hard to tell apart | Every playbook demands your own verdict/opinion; new twist each video; the learning loop changes the formula over time |
| **Reused content** | Other people's clips, compilations, reading someone else's text | Only the *pattern* of reference channels is studied, never their words, footage or thumbnails |
| **Copyright** | Footage, music and photos must be licensed | Pexels/Pixabay footage (free licence), YouTube Audio Library or royalty-free music; Wikipedia/Commons photos: **check each licence and credit CC BY photos in the description** |
| **Misleading metadata** | A thumbnail or title the video doesn't deliver on | Title patterns in each playbook are claims the script pays off |
| **Medical misinformation** | Health claims that contradict health authorities | What If Lab playbook: reliable sources only, "doctors say", never advice or "cures" |
| **Altered or synthetic content** | Must tick the box for **realistic** AI scenes of real people, places or events | Tick it whenever a video has realistic AI visuals; ticking it doesn't reduce ad money. A plain AI narrator voice isn't the main target, but when unsure, tick it |
| **Made for kids** | Set "No, not made for kids" (our audiences are 13+) | Keep cartoon styles from looking like kids' content |
| **Spam** | No tag-stuffing, no posting the same video on two channels | Max 15 relevant tags; each channel has its own topics |

### Important: the automatic upload
Videos uploaded **by an app** (the YouTube Data API) from a Google Cloud project that **hasn't
passed YouTube's API audit** are **locked to private**. Until your project is audited:
1. Keep each channel's Autopilot on **"review"** (the default).
2. Upload the finished file in YouTube Studio yourself (2 minutes), **or**
3. Apply for the audit: Google Cloud Console → YouTube Data API → "YouTube API Services
   Audit and Quota Extension Form". After approval, Approve-and-schedule works by itself.

The free API quota (10,000 units a day) allows about 6 uploads a day: enough for all 3 channels.

---

## 3. The 5 reference channels per channel

The full breakdown of each one (hook, script, voice, editing and what we take from it) is in the
playbook files. They feed the AI writer automatically. In short:

### How They Profit (`playbooks/how_they_profit.json`)
| Channel | Hook | Script | Voice | Editing | We take |
|---|---|---|---|---|---|
| Logically Answered | paradox / shocking stat | question → 3–4 reasons → outlook | neutral, steady | stock + text, fast | the "How X makes money" formula |
| Company Man | odd fact, "so what happened?" | company story + opinion | deadpan, personal | photos, slow zooms | **opinion and dry humour** |
| MagnatesMedia | cold open in the drama | chapters with cliffhangers | dramatic, controlled | dense b-roll, sound design | chapter cliffhangers |
| Business Casual | underdog or villain in one line | rise → problem → clever move | friendly, upbeat | simple 2D animation | the "clever move" moment |
| Modern MBA | the strategic question | thesis → data → competitor | analytical | charts, screenshots | one competitor comparison + a chart per number |

### What If Lab (`playbooks/what_if_lab.json`)
| Channel | Hook | Script | Voice | Editing | We take |
|---|---|---|---|---|---|
| Zack D. Films | the question as the first line | cause → effect → twist | fast, calm | 3D, new shot every 1–2 s | question-first, constant motion |
| What If | "you wake up and..." | timeline of consequences | documentary | cinematic 3D | the "after 1 second... 1 hour..." timeline |
| Life Noggin | relatable silly question | friendly, one joke a beat | energetic | bright 2D, mascot | fun tone (mascot later) |
| The Infographics Show | bold scenario read out | direct, "and then" | neutral | simple 2D | topic research: what people search |
| Kurzgesagt | huge question made personal | heavily sourced | warm, calm | flat vector art | **a source for every claim** |

### The Forgotten Lab (`playbooks/the_forgotten_lab.json`)
| Channel | Hook | Script | Voice | Editing | We take |
|---|---|---|---|---|---|
| LEMMiNO | slow mysterious cold open | layered reveals | calm, precise | custom graphics, original music | withholding the key fact |
| Mustard | the impossible machine | ambition → problem → legacy | warm, nostalgic | 3D + archive | reconstructing unfilmed scenes |
| Plainly Difficult | the disaster, plainly | step-by-step timeline | dry, plain | simple diagrams | cheap diagrams work |
| Fern | tense rebuilt scene | investigation format | low, intense | atmospheric 3D, sound | atmosphere from sound + grade |
| Simple History | puts you in the time and place | chronological | clear | simple 2D | never let viewers get lost |

> These breakdowns come from what's publicly known about these channels' style. They're
> starting points, not measurements. **On your PC, `study_channels.bat` measures the real
> thing**: it downloads each reference channel's 2 most-viewed videos, transcribes them, counts
> cuts, speaking speed and hook type, and saves the averages so the app matches them.
> Channel names and handles change: if one isn't found, the tool searches for it by name, and
> you can put a `"url"` on any reference in the playbook file.

---

## 4. How the app gets better every time

```
 Research topic ─► Script (playbook + lessons) ─► 5 hooks, best wins ─► Voice ─► Footage
       ▲                                                                           │
       │                                                                           ▼
 Lessons saved ◄── AI compares best vs worst ◄── reads views/likes/comments ◄── Edit (playbook pace) ─► Review ─► YouTube
   (weekly)              videos                     of every upload
```

1. **Playbook in every prompt.** The script writer, the outline and the hook tester all get
   the channel's structure, rules, tone and "never do" list. (Before this, every script used
   the same generic "psychology" prompt.)
2. **Measured pace.** The editor cuts at the speed measured from the reference channels
   (or the playbook's range until you've run the study).
3. **Weekly learning.** Before writing a channel's next video, if a week has passed, the
   Autopilot reads the public stats of that channel's uploads, scores each one (views per day
   against the channel's typical video), gives the AI the titles and openings of the best and
   worst, and saves 3–5 concrete lessons. The newest 12 go into every script prompt. Learning
   starts once a channel has 4 uploads.
4. **You can see it all:** `python playbook.py show "What If Lab"` prints exactly what the AI is
   told, lessons included. The web app has `/api/playbooks` for the same.

---

## 5. Set it up on your PC (one time, about 1 hour)

1. **Update the app:** run `update.bat`. If it says *"Wayne Factory is not on this PC yet"*,
   press **y**: that installs the YouTube app (into `C:\Users\<you>\WayneFactory`) and a
   "Wayne Factory" icon on the Desktop. Start it, open the Autopilot page and fix everything
   in the **"Before the first video"** box until the box disappears.
2. **Create the 3 channels** on YouTube (Brand Accounts under one Google account). Search
   each name first; backups are in `channels/NEW_CHANNELS.md` and `channel-kits/README.md`.
   Upload the logos and banners from `channels/` and `channel-kits/the-forgotten-lab/`.
3. **Script engine:** Claude (best quality: paste your Anthropic key on the Autopilot page)
   or Ollama (free, local, weaker scripts).
4. **Study the references:** double-click `study_channels.bat` (needs internet, ffmpeg; takes a while).
5. **Autopilot page:** switch on *How They Profit* (1/week, long), *What If Lab* (7/week,
   short, voice Guy) and *The Forgotten Lab* (1/week, long). On a new install they are already
   on; if you used the Autopilot before, they are added for you but switched off, so switch
   them on. Keep publish on **review**.
6. **Connect YouTube** for each channel (Connect button, once each).
7. **Research page:** the two new channels have search words built in; adjust them anytime.
8. Leave the app running; it works at night (default 02:30).

## 6. Your 10 minutes per video

The Review card now does part of the checking for you:
- **Originality box:** how much of the script repeats your last 10 videos of that channel.
  The app already rewrote a too-similar opening; if it still says *repeats*, reject the video.
- **Facts to check box:** the numbers, names and dates in the script, riskiest first, also saved as
  `FACTS_TO_CHECK.txt` in the video folder. Check those lines; that is most of step 2 below.

1. Open the Review list, watch the first 30 seconds and skim the rest.
2. Check every number and name against the source (annual report, encyclopedia, health site).
3. Fix the title if you can do better; pick the best thumbnail; tick the 3 checks.
4. In the card's **Upload it yourself** box: *Download the video*, *Download the thumbnail*,
   then on studio.youtube.com upload it and use *Copy title / Copy description / Copy tags*.
   Add **one sentence of your own** to the description (what surprised you, your opinion).
   Made for kids: **No**. Altered or synthetic content: **Yes** (safe choice, the voice is AI).
   Schedule it for the channel's posting time.
5. Copy the video's link from Studio, paste it in the card and click **I uploaded it**. This is
   how the app learns from your views each week, so don't skip it.

---

## 7. The first 90 days

| When | Goal | Do |
|---|---|---|
| Week 1 | Setup | Steps 1–8 above; produce the first 5 scripts already written in `channels/NEW_CHANNELS.md` |
| Weeks 2–4 | Consistency | 7 Shorts + 2 long videos a week, no skipped days. Don't judge numbers yet |
| Weeks 5–8 | First lessons | Learning loop has data; read the lessons and delete any you disagree with (`playbooks/learned/*.json`) |
| Day 60 | Decide | Judge each channel only after **30 Shorts or 10 long videos**. Double down on the one growing fastest; fix or pause the weakest |
| Day 90 | Packaging | Re-run `study_channels.bat`; test new title patterns on the best channel |

**Realistic expectations:** most channels need 6–12 months to reach monetization, and
some never do. Nothing guarantees it. What raises the odds: posting on schedule, strong first
15 seconds, accurate facts, and your own voice in every video.
