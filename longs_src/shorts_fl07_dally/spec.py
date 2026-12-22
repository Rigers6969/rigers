"""The Forgotten Lab - Clarence Dally (1865-1904), Edison's assistant. Smithsonian; the quote is as reported in 1903."""
from draw import RED, GOLD
THEME = "archive"
FONT_MAP = {"anton": "serif", "xb": "serif_i"}
MUSIC = "doc"
BPM = 60
CRF = 20
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.04"
SLUG = "the-forgotten-lab-short-007-clarence-dally"
TITLE = "The man who made Edison fear X-rays"
HOOK = "This man made Edison afraid of X-rays"
SCENES = [
    dict(kind="stampicon", dark=True, lead=0.05, icon="xray", size=700, y=530, icon_at=0.0,
         notes=[dict(text="HE TESTED X-RAYS ON HIS OWN HANDS", at="own", y=960, col="#8A2B1E", size=40)],
         lines=["This man tested X-rays on his own hands. Again and again, for years."]),
    dict(kind="portrait", dark=True, name=["CLARENCE", "DALLY"], name_size=112, years="1865  –  1904", plate="EDISON'S ASSISTANT",
         info=[dict(text="WORKED FOR EDISON", at="Edison"), dict(text="NOBODY KNEW THE DANGER", at="danger")],
         lines=["Clarence Dally worked for Thomas Edison, in the eighteen nineties. Back then, nobody understood the danger."]),
    dict(kind="statement", dark=True, heads=[dict(text="FIRST, BURNS", at=0.2), dict(text="THEN, CANCER", at="cancer", hl={"cancer": RED})],
         lines=["First came the burns. Then, cancer. Surgeons had to amputate both of his arms."]),
    dict(kind="stampicon", dark=True, icon="headstone", size=480, y=520, icon_at=0.1, title="DIED IN 1904, AGED 39", title_at="thirty-nine",
         lines=["He died in nineteen oh four, at just thirty-nine."]),
    dict(kind="quote", dark=True, text="Don't talk to me about X-rays. I am afraid of them.", at=0.6, size=92, who="THOMAS EDISON, AS REPORTED IN 1903", who_at="afraid",
         lines=["Edison quit X-ray work completely. He said: don't talk to me about X-rays. I am afraid of them."]),
]
UPLOAD = {"title": "This Man Made Edison AFRAID of X-Rays 💀 #shorts",
          "description": "Clarence Dally, Edison's assistant, tested X-rays on his own hands. He is thought to be the first American to die from working with radiation.\n\nSource: Smithsonian Magazine.\n\n#history #edison #xray #science #shorts",
          "tags": ["clarence dally", "thomas edison", "x-ray history", "radiation", "history", "the forgotten lab"],
          "pinned": "Would you have trusted this new machine in 1896? 👇"}
