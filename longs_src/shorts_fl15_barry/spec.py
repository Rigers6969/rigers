"""The Forgotten Lab - Dr James Barry (c. 1789-1865), born Margaret Bulkley, Cork. Edinburgh degree, British Army surgeon; Cape Town caesarean 26 July 1826, mother and
child both lived, baby named after Barry (University of Edinburgh, UCC, ASU Embryo Project). Rival: 884K views."""
from draw import RED, GOLD, GREEN
THEME = "archive"
FONT_MAP = {"anton": "serif", "xb": "serif_i"}
MUSIC = "doc"
BPM = 60
CRF = 20
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.04"
SLUG = "the-forgotten-lab-short-015-dr-james-barry"
TITLE = "The army doctor's secret came out at the funeral"
HOOK = "Nobody knew this doctor's secret"
SCENES = [
    dict(kind="portrait", dark=True, lead=0.05, name=["DR JAMES", "BARRY"], name_size=120, years="DIED 1865", beard="none", plate="BRITISH ARMY SURGEON",
         info=[dict(text="40+ YEARS IN THE ARMY", at="forty"), dict(text="ONE SECRET", at="secret")],
         lines=["Doctor James Barry served the British Army for more than forty years. And kept one secret the whole time."]),
    dict(kind="surgery", dark=True, people=2, big="CAPE TOWN, 1826", at="Cape", sub="MOTHER AND BABY BOTH LIVED",
         lines=["In Cape Town, in eighteen twenty-six, Barry did a caesarean. The mother and the baby both lived. Back then, that almost never happened."]),
    dict(kind="statement", dark=True, icon="mother", icon_size=280, heads=[dict(text="THEY NAMED HIM JAMES", at="named", size=96, hl={"james": GOLD})],
         lines=["The parents named the boy after the doctor. James Barry."]),
    dict(kind="stampicon", dark=True, icon="bed", size=460, y=520, icon_at=0.1, title="LONDON, 1865", title_at="sixty-five",
         lines=["In eighteen sixty-five, Barry died in London. The maid who prepared the body kept quiet until after the funeral."]),
    dict(kind="statement", dark=True, heads=[dict(text="BORN MARGARET BULKLEY", at="Margaret", size=96, hl={"margaret": RED}), dict(text="WHEN WOMEN COULDN'T STUDY", at="women", size=76)],
         lines=["The doctor had been born Margaret Bulkley, in Ireland. At a time when British medical schools wouldn't teach women."]),
]
UPLOAD = {"title": "This Doctor's Secret Came Out After the Funeral 🤫 #shorts",
          "description": "Dr James Barry studied medicine in Edinburgh and became a senior British Army surgeon. In Cape Town in 1826, Barry performed one of the first recorded caesareans in the British Empire where both mother and child survived. After Barry's death in 1865, it came out that the doctor had been born Margaret Bulkley in Cork, Ireland.\n\n#history #jamesbarry #medicalhistory #ireland #shorts",
          "tags": ["james barry", "margaret bulkley", "medical history", "army surgeon", "ireland history", "the forgotten lab"],
          "pinned": "What would you have done in Barry's place? 👇"}
