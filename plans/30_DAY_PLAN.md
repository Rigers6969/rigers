# 30-Day Posting Plan (19 Dec 2026 - 17 Jan 2027)

**What gets posted in 30 days:**
- **What If Lab:** 30 Shorts, one every day at 7 pm.
- **How They Profit:** 5 long videos, every Sunday at 6 pm.
- **The Forgotten Lab:** 4 long videos, every Wednesday at 5 pm.

**Days 1-8 are made** (What If Lab, the first week), and so are **the first two long videos**:
How They Profit #1 (Costco, Sun Dec 20) and The Forgotten Lab #1 (Semmelweis, Wed Dec 23). The rest are not made yet. They copy *how* this month's viral videos are made: the
editing, pace, captions, sound and hook. I found 35 of them (19 Dec), one folder per channel, in
`viral_examples/` (open `VIRAL_VIDEOS.html` there).
We copy the **style**, never their story, clips or voice. Copying content gets a channel
demonetized for "reused content".

Each topic was checked for demand. Every fact is checked again, with sources, when its video is made.
Topics can still change after I study your examples, or when one of our videos takes off (then we
make more like it).

**All the videos in one folder on your PC:** download the `YouTube Videos - ....zip` files from
the chat, then run this line in PowerShell. It makes `C:\Users\<you>\YouTube Videos` (and a
"YouTube Videos" icon on the Desktop) with one folder per channel and one folder per video, named
with the day to post it. It also adds the older Shorts. Run it again whenever new zips come.

```
irm "https://raw.githubusercontent.com/Rigers6969/rigers/claude/sweet-dijkstra-lyzrb5/get_videos.ps1?v=$(Get-Random)" | iex
```

---

## The calendar

| Day | Date | What If Lab Short (7 pm) | Long video |
|---|---|---|---|
| 1 | Sat Dec 19 | **What If Every Star Disappeared for 5 Seconds?** - READY | |
| 2 | Sun Dec 20 | **What If You Fell Into a Black Hole?** - READY | How They Profit (6 pm): **How Costco Really Makes Money** |
| 3 | Mon Dec 21 | **What If Earth Had No Tilt?** - READY *(shortest day of the year - no tilt means no seasons)* | |
| 4 | Tue Dec 22 | **What Happens If You Stay Awake for 24 Hours?** - READY | |
| 5 | Wed Dec 23 | **What If Friction Disappeared for 5 Seconds?** - READY *(changed from "Earth lost gravity": nobody can say for sure what that would do, and we only post facts we can back up)* | The Forgotten Lab (5 pm): **The Doctor Who Told Doctors to Wash Their Hands** |
| 6 | Thu Dec 24 | **What Happens If You Swallow Chewing Gum?** - READY | |
| 7 | Fri Dec 25 | **What If the Moon Disappeared?** - READY | |
| 8 | Sat Dec 26 | **What Happens If You Hold Your Breath Too Long?** - READY | |
| 9 | Sun Dec 27 | What If You Went to Space Without a Suit? | How They Profit: **McDonald's Isn't a Burger Company** |
| 10 | Mon Dec 28 | What Happens If You Crack Your Knuckles Every Day? | |
| 11 | Tue Dec 29 | What If Earth Stopped Spinning for 5 Seconds? *(twist: at the North Pole you'd just turn)* | |
| 12 | Wed Dec 30 | What Happens If Lightning Hits a Plane? | The Forgotten Lab: **The Woman Whose Cells Never Died** |
| 13 | Thu Dec 31 | What If You Chased Midnight Around the World? *(New Year takes about 26 hours to cross the planet)* | |
| 14 | Fri Jan 1 | What Happens If You Wake Up a Sleepwalker? | |
| 15 | Sat Jan 2 | What If the Sun Turned Into a Black Hole? | |
| 16 | Sun Jan 3 | What Happens If You Drink Seawater? | How They Profit: **How Ryanair Sells 10 Euro Flights and Still Makes Money** |
| 17 | Mon Jan 4 | What If Earth Had Rings Like Saturn? | |
| 18 | Tue Jan 5 | What Happens If You Fall Into the Mariana Trench? | |
| 19 | Wed Jan 6 | What Happens If You Drop a Penny From a Skyscraper? | The Forgotten Lab: **The Man Who Couldn't Make New Memories** |
| 20 | Thu Jan 7 | What Happens to Your Body in Space? | |
| 21 | Fri Jan 8 | What If You Stood on Jupiter? | |
| 22 | Sat Jan 9 | Why Is Yawning Contagious? | |
| 23 | Sun Jan 10 | What If You Could Travel at the Speed of Light? | How They Profit: **Visa Never Lends You a Cent. So How Does It Make Billions?** |
| 24 | Mon Jan 11 | What Happens If You Never Cut Your Hair? | |
| 25 | Tue Jan 12 | What If You Fell Through a Tunnel to the Other Side of Earth? | |
| 26 | Wed Jan 13 | What Happens If You Sneeze With Your Eyes Open? | The Forgotten Lab: **The Girls Who Glowed in the Dark** |
| 27 | Thu Jan 14 | What Happens If You Swallow a Watermelon Seed? | |
| 28 | Fri Jan 15 | What Happens When a Mosquito Bites You? | |
| 29 | Sat Jan 16 | What If You Lived on Mars for a Year? | |
| 30 | Sun Jan 17 | **Part 2 of our best Short of the month** (decided by the views) | How They Profit: **Starbucks Is Secretly a Bank** |

The mix: space, body and "5 seconds" topics take turns, so the channel never repeats the same
video two days in a row.

---

## Who makes what

| Channel | Who makes it | What you do |
|---|---|---|
| **What If Lab** (Shorts) | **Me (Claude)**, here in the chat, **7 at a time** (one week). I send you the video files plus the title, description and tags for each. | Download them and schedule the whole week in YouTube Studio at once (5 minutes, see below). |
| **How They Profit** + **The Forgotten Lab** (long videos) | **Episode 1 of each: me (Claude), here in the chat**, as animated explainers (no stock footage needed). After that: **your app** on your PC (the Autopilot makes them at night), or me again if you ask. | Upload each one yourself with its `UPLOAD.txt` (about 10 minutes per video, see below). |

### The first two long videos (made here, sent in the chat)

| When | Channel | Video | Length |
|---|---|---|---|
| **Sun Dec 20, 6 pm** | How They Profit | The Real Reason Costco Makes Billions (Hint: It's the Card) | 8:13 |
| **Wed Dec 23, 5 pm** | The Forgotten Lab | The Doctor They Locked Away for Saying 'Wash Your Hands' | 9:20 |

Each one comes with 4 files: `final.mp4`, `thumbnail.jpg`, `subtitles.srt` and `UPLOAD.txt`
(title, description with chapters, tags, pinned comment). To post one:
1. YouTube Studio -> **Create -> Upload videos** -> pick `final.mp4`.
2. Copy the title, description and tags from `UPLOAD.txt`. Upload `thumbnail.jpg`.
3. **Altered or synthetic content: Yes** (AI voice). **Made for kids: No.**
4. **Subtitles** -> Add language English -> Upload file -> With timing -> `subtitles.srt`.
5. **End screen**: add "Subscribe" plus "Best for viewer" on the empty box at the end.
6. **Visibility -> Schedule** for the day and time above. After it goes live, post the pinned comment and pin it.

Both are over 8 minutes, so YouTube can put ad breaks in the middle once the channel is monetized.
Their source is in `longs_src/` (one folder per episode, the engine in `longs_src/engine/`).

---

## How to post a whole week in 5 minutes (Shorts)

1. Download the 7 videos and `UPLOAD.txt` that I send you.
2. Open **studio.youtube.com** on your PC, on the **What If Lab** channel.
3. Click **Create -> Upload videos** and drop in **all 7 videos at once**.
4. For each video:
   - copy the title and description from `UPLOAD.txt`;
   - choose **Not made for kids** and **Altered content: Yes**;
   - under **Visibility**, choose **Schedule** and set its day at **7:00 pm**.
5. Done. YouTube posts one every day by itself.

---

## The viral examples (found 19 Dec)

They are in the `viral_examples` folder, one folder per channel:

| Folder | What's inside |
|---|---|
| `1_What_If_Lab` | 14 viral Shorts (up to 23.9M views) |
| `2_How_They_Profit` | 11 viral business videos (up to 4,626x their channel's normal views) |
| `3_The_Forgotten_Lab` | 10 viral science-history videos (one is about Semmelweis, our first episode) |

- Double-click **`VIRAL_VIDEOS.html`** to see them all with pictures; click a picture to watch it.
- Each folder's **`WHAT_TO_COPY.txt`** says what the viral ones do, what we copy, and new titles
  for our planned videos.
- **`DOWNLOAD_THE_VIDEOS.bat`** puts the real videos on your PC (about 1.5 GB), only for studying.

Still like a Short that isn't in there? Send me a screen recording or the link and I'll add it.

**Days 2-8 are done** in this style. Each one has a hook title, a big live counter on screen,
1-3 word captions with yellow key words, punch-in zooms, shakes and flashes on key moments,
sound effects, and an ending that loops back to the start.
All 7 were sent in the chat. Titles, descriptions, tags and pinned comments are in
**`plans/WHAT_IF_LAB_WEEK_1_UPLOAD.txt`**. Schedule each one in YouTube Studio for 7 pm on its day.
The source of every video is in `shorts_src/` (one folder per day).

---

## Check-ins

- **Day 8 (Sat Dec 26):** send me a screenshot of YouTube Studio -> Analytics (views, swipe-away
  rate, average view duration). I'll change the next week's videos based on what works.
- **Day 15 and Day 22:** the same. Topics that win get a Part 2; topics that flop get replaced.
- **Day 30:** we pick the best Short and make its Part 2.
