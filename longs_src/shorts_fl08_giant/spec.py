"""The Forgotten Lab - Charles Byrne (1761-1783), the Irish Giant. Hunterian Museum; Irish Times; Smithsonian."""
from draw import RED, GOLD
THEME = "archive"
FONT_MAP = {"anton": "serif", "xb": "serif_i"}
MUSIC = "doc"
BPM = 60
CRF = 20
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.04"
SLUG = "the-forgotten-lab-short-008-the-irish-giant"
TITLE = "The giant who begged not to be put on display"
HOOK = "He begged for a sea burial. They put him in a museum."
SCENES = [
    dict(kind="heights", dark=True, lead=0.05, rows=[
        dict(name="AVERAGE MAN", m=1.68, show="1.68 M", at=0.0), dict(name="CHARLES BYRNE", m=2.31, show="2.31 M", at="Byrne", col="#F2B632")],
         lines=["Charles Byrne was two metres thirty-one. In seventeen eighties London, crowds paid just to look at him."]),
    dict(kind="portrait", dark=True, name=["CHARLES", "BYRNE"], name_size=120, years="1761  –  1783", beard="none", plate="THE IRISH GIANT",
         info=[dict(text="AFRAID OF THE SURGEONS", at="terrified"), dict(text="LAST WISH: THE SEA", at="sea")],
         lines=["But he was terrified that surgeons would take his body. So he asked his friends to bury him at sea."]),
    dict(kind="statement", dark=True, heads=[dict(text="HE DIED AT 22", at=0.1), dict(text="HIS BODY WAS SOLD", at="famous", hl={"sold": RED})],
         lines=["He died at twenty-two. And a famous surgeon, John Hunter, secretly paid to get his body."]),
    dict(kind="counter", dark=True, value=200, suffix="+ YEARS", label="ON DISPLAY IN LONDON", col=GOLD, at=0.4, count=2.2, size=190,
         lines=["His skeleton stood in a London museum for more than two hundred years."]),
    dict(kind="statement", dark=True, heads=[dict(text="REMOVED IN 2023", at="twenty", hl={"2023": GOLD}), dict(text="BUT KEPT BY THE MUSEUM", at="kept", size=96)],
         lines=["In twenty twenty-three, the museum finally took him off display. But it kept the bones."]),
]
UPLOAD = {"title": "He Begged for a Sea Burial. They Put Him in a Museum 😨 #shorts",
          "description": "Charles Byrne, the 'Irish Giant', feared the surgeons. After he died in 1783, John Hunter got his body anyway. His skeleton was taken off display at London's Hunterian Museum in 2023.\n\n#history #irishgiant #charlesbyrne #museum #shorts",
          "tags": ["charles byrne", "irish giant", "john hunter", "hunterian museum", "history", "the forgotten lab"],
          "pinned": "Should the museum bury him at sea now? 👇"}
