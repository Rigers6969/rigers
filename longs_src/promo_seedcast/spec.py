"""Seedcast explainer Short (the owner's own product). Claims only from the Seedcast website as filmed by the owner."""
from draw import GREEN, GOLD, RED, MUTED

SLUG = "seedcast-explainer-short"
TITLE = "Seedcast: plant an idea, wake up to videos"
HOOK = "This app makes YouTube videos while you sleep"
CHANNEL = "SEEDCAST"
VOICE = "kokoro:am_michael@1.08"
BPM = 104
PILL = "#1FAE5B"

SCENES = [
    dict(kind="statement", dark=True, lead=0.05,
         heads=[dict(text="PLANT AN IDEA.", at=0.1, hl={"idea": GREEN}),
                dict(text="WAKE UP TO VIDEOS.", at="sleep", hl={"videos": GREEN})],
         lines=["Making one YouTube video can take a whole day.", "Seedcast makes them while you sleep."]),
    dict(kind="timeline", dark=True, title="ONE SHORT, START TO FINISH", points=[
        dict(label="PICKS THE TOPIC", v="01:00", at="topic", col=MUTED, up=True),
        dict(label="FACTS + FOOTAGE", v="01:01", at="facts", col=GOLD, up=False),
        dict(label="VOICE + CAPTIONS", v="01:04", at="records", col=GREEN, up=True),
        dict(label="EDIT + MUSIC", v="01:06", at="edits", col=RED, up=False)],
         note="NO EDITING BY YOU", note_at="music", note_hl={"no": GREEN},
         lines=["Type a topic.", "Seedcast finds the facts and free archive footage,", "records the voice, times every caption,",
                "and edits the shots, zooms, sound and music."]),
    dict(kind="checklist", dark=True, icon="magnifier", title="RIGHT ON YOUR OWN PC", items=[
        dict(text="FINISHED VIDEO", at="finished"), dict(text="TITLE + DESCRIPTION", at="description"),
        dict(text="TAGS INCLUDED", at="tags"), dict(text="~10 MIN A SHORT", at="ten")],
         lines=["You get a finished faceless video on your own Windows PC,", "with the description and tags done.",
                "About ten minutes for a Short."]),
    dict(kind="counter", dark=True, value=1319, suffix=" VIEWS", label="A SHORT IT MADE. NOBODY EDITED IT.",
         sub="Chernobyl reactor design", col=GREEN, at="thirteen",
         lines=["This one, straight out of the machine, got over thirteen hundred views."]),
    dict(kind="statement", dark=True,
         heads=[dict(text="TRY 5 VIDEOS FREE", at=0.1, hl={"free": GREEN}),
                dict(text="NO CARD NEEDED", at="card", size=90, col=MUTED)],
         lines=["Try your first five videos free. No card needed.", "Seedcast. Link in bio."]),
]

UPLOAD = {
    "title": "This App Makes YouTube Videos While You Sleep 🌱 #shorts",
    "description": ("Seedcast: type a topic and it researches it, writes the script, records the voice and edits a finished "
                    "faceless YouTube video on your Windows PC. Description and tags included.\n\n"
                    "Try 5 videos free, no card needed. Link in bio.\n\n#seedcast #youtubeautomation #faceless #ai #shorts"),
    "tags": ["seedcast", "youtube automation", "faceless youtube", "ai video maker", "shorts maker"],
    "pinned": "What topic would you make your first video about? 🌱👇",
}
