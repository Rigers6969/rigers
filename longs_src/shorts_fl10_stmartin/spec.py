"""The Forgotten Lab - Alexis St. Martin (d. 1880) and William Beaumont. Shot June 6, 1822, Mackinac Island. 238 experiments 1825-1833, food on a silk string.
Family delayed the burial until the body decomposed and dug the grave 8 feet deep (Wikipedia, Mysteries of Canada). Same theme as our best Short (Irish Giant, x5.6);
rival on the topic: 66K views with 230 subs."""
from draw import RED, GOLD, GREEN
THEME = "archive"
FONT_MAP = {"anton": "serif", "xb": "serif_i"}
MUSIC = "doc"
BPM = 60
CRF = 20
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.04"
SLUG = "the-forgotten-lab-short-010-alexis-st-martin"
TITLE = "His family let his body rot to keep doctors away"
HOOK = "His family let his body rot"
SCENES = [
    dict(kind="stampicon", dark=True, lead=0.05, icon="headstone", size=520, y=520, icon_at=0.0, title="HIDDEN FROM DOCTORS", title_at="doctors",
         lines=["When this man died, his family let his body rot, just to keep the doctors away."]),
    dict(kind="portrait", dark=True, name=["ALEXIS", "ST. MARTIN"], name_size=104, years="DIED 1880", beard="none", plate="FUR TRADE WORKER",
         info=[dict(text="SHOT IN 1822", at="shot"), dict(text="THE HOLE STAYED OPEN", at="never")],
         lines=["In eighteen twenty-two, Alexis Saint Martin was shot by accident. He lived, but a hole into his stomach never closed."]),
    dict(kind="statement", dark=True, heads=[dict(text="FOOD ON A SILK STRING", at="string", size=96, hl={"silk": GOLD}), dict(text="STRAIGHT INTO HIS STOMACH", at="straight", size=80)],
         lines=["His doctor, William Beaumont, tied food to a silk string, and lowered it straight into his stomach."]),
    dict(kind="counter", dark=True, value=238, label="EXPERIMENTS ON ONE MAN", col=RED, at=0.2, count=1.8,
         lines=["He did two hundred and thirty-eight experiments. They taught the world how digestion works."]),
    dict(kind="statement", dark=True, heads=[dict(text="A GRAVE 8 FEET DEEP", at="eight"), dict(text="SO NOBODY COULD TAKE HIM", at="nobody", size=84, hl={"nobody": RED})],
         lines=["When he died, doctors still wanted that stomach. So his family waited, then buried him eight feet deep, where nobody could take him."]),
]
UPLOAD = {"title": "His Family Let His Body Rot to Keep Doctors Away 😨 #shorts",
          "description": "Alexis St. Martin was shot in 1822 and lived with an opening into his stomach. Dr. William Beaumont used it for 238 experiments on digestion. When St. Martin died in 1880, his family delayed the burial and dug the grave extra deep, so doctors could not take his body.\n\n#history #medicalhistory #alexisstmartin #science #shorts",
          "tags": ["alexis st martin", "william beaumont", "medical history", "digestion", "history", "the forgotten lab"],
          "pinned": "Was Beaumont a great scientist, or did he use him? 👇"}
