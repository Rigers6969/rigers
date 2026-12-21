"""The Forgotten Lab Short #5 - John Snow and the Broad Street pump (London, 1854). Template Short."""
from draw import RED, GOLD
THEME = "archive"
FONT_MAP = {"anton": "serif", "xb": "serif_i"}
MUSIC = "doc"
BPM = 60
CRF = 20
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.0"
SLUG = "the-forgotten-lab-short-005-john-snow-pump"
TITLE = "The doctor who stopped cholera by removing a pump handle"
HOOK = "He stopped a deadly outbreak with one pump handle"

SCENES = [
    dict(kind="statement", dark=True, lead=0.05, heads=[dict(text="LONDON, 1854", at=0.1, size=140, hl={"1854": GOLD})],
         lines=["London, 1854. In one small part of Soho, people started dying of cholera."]),
    dict(kind="counter", dark=True, value=600, suffix="+", label="PEOPLE DEAD", sub="mostly within a few weeks", col=RED, at="six",
         lines=["More than six hundred people died, most of them within a few weeks."]),
    dict(kind="portrait", dark=True, name=["JOHN", "SNOW"], years="1813  –  1858", beard="none", plate="LONDON DOCTOR",
         info=[dict(text="DOUBTED 'BAD AIR'", at="air"), dict(text="MAPPED EVERY DEATH", at="map")],
         lines=["Most doctors blamed bad air. Doctor John Snow didn't. So he marked every death on a map."]),
    dict(kind="statement", dark=True, heads=[dict(text="THE DEATHS CIRCLED", at=0.1),
                                             dict(text="ONE WATER PUMP", at="pump", hl={"pump": RED})],
         lines=["The deaths clustered around one water pump, on Broad Street."]),
    dict(kind="statement", dark=True, heads=[dict(text="HE TOOK THE HANDLE OFF", at=0.1, size=104, hl={"handle": GOLD})],
         lines=["He convinced officials to remove the pump's handle.",
                "The outbreak was already fading, but his map helped prove that cholera spreads through dirty water."]),
]
UPLOAD = {"title": "He Stopped a Deadly Outbreak by Removing One Pump Handle #shorts",
          "description": "London, 1854: more than 600 people died of cholera in Soho. Dr John Snow mapped the deaths and found the source.\n\n#history #johnsnow #cholera #medicine #forgottenhistory #shorts",
          "tags": ["john snow", "broad street pump", "cholera", "medical history", "history", "the forgotten lab"],
          "pinned": "Would you have trusted the map or the 'bad air' experts? 👇"}
