"""Seedcast promo Short (the owner's own product): his blurred selfie + his screen recording of the site + graphics.
Claims only from the Seedcast website as filmed by the owner. Footage frames: FOOT_SELFIE / FOOT_SCREEN (JPGs, 30 fps)."""
import os
from draw import GREEN, GOLD, RED, MUTED

SLUG = "seedcast-explainer-short"
TITLE = "Seedcast: plant an idea, wake up to videos"
HOOK = "This app makes YouTube videos while you sleep"
CHANNEL = "SEEDCAST"
PILL = "#1FAE5B"
VOICE = "kokoro:am_michael@1.08"
BPM = 104
SELFIE = os.environ.get("FOOT_SELFIE", "")
SCREEN = os.environ.get("FOOT_SCREEN", "")

SCENES = [
    dict(kind="footage", src=SELFIE, t0=0.0, zoom=1.05, focus=(0.5, 0.45), speed=0.7, lead=0.05,
         lines=["Making one YouTube video used to take him a whole day.", "So he built a machine to do it for him."]),
    dict(kind="footage", src=SCREEN, t0=0.6, zoom=1.15, speed=0.35,
         lines=["It's called Seedcast. Plant an idea, wake up to videos."]),
    dict(kind="timeline", dark=True, title="ONE SHORT, START TO FINISH", points=[
        dict(label="PICKS THE TOPIC", v="01:00", at="topic", col=MUTED, up=True),
        dict(label="FACTS + FOOTAGE", v="01:01", at="facts", col=GOLD, up=False),
        dict(label="VOICE + CAPTIONS", v="01:04", at="records", col=GREEN, up=True),
        dict(label="EDIT + MUSIC", v="01:06", at="edits", col=RED, up=False)],
         note="NO EDITING BY YOU", note_at="music", note_hl={"no": GREEN},
         lines=["Type a topic.", "It finds the facts and free archive footage,", "records the voice, times every caption,",
                "and edits the shots, zooms, sound and music."]),
    dict(kind="checklist", dark=True, icon="magnifier", title="RIGHT ON YOUR OWN PC", items=[
        dict(text="FINISHED VIDEO", at="finished"), dict(text="TITLE + DESCRIPTION", at="description"),
        dict(text="TAGS INCLUDED", at="tags"), dict(text="~10 MIN A SHORT", at="ten")],
         lines=["You get a finished faceless video on your own Windows PC, with the description and tags done.",
                "About ten minutes for a Short."]),
    dict(kind="footage", src=SCREEN, t0=5.2, zoom=1.12, speed=0.4,
         lines=["These are real Shorts it made. Nobody edited them.", "One got over thirteen hundred views."]),
    dict(kind="footage", src=SCREEN, t0=13.0, zoom=1.12, speed=0.4,
         lines=["Right now it runs his own channels, about six videos a day."]),
    dict(kind="statement", dark=True,
         heads=[dict(text="TRY 5 VIDEOS FREE", at=0.1, hl={"free": GREEN}),
                dict(text="NO CARD NEEDED", at="card", size=90, col=MUTED)],
         lines=["Try your first five videos free. No card needed."]),
    dict(kind="footage", src=SCREEN, t0=34.0, zoom=1.1, speed=0.5,
         lines=["Seedcast. Link in bio."]),
]

UPLOAD = {
    "title": "This App Makes YouTube Videos While You Sleep 🌱 #shorts",
    "description": ("Seedcast: type a topic and it researches it, writes the script, records the voice and edits a finished "
                    "faceless YouTube video on your Windows PC. Description and tags included.\n\n"
                    "Try 5 videos free, no card needed. Link in bio.\n\n#seedcast #youtubeautomation #faceless #ai #shorts"),
    "tags": ["seedcast", "youtube automation", "faceless youtube", "ai video maker", "shorts maker"],
    "pinned": "What topic would you make your first video about? 🌱👇",
}
