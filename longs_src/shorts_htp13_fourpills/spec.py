"""How They Profit - Nurofen Specific Pain, Australia. Four boxes (back, period, migraine, tension headache), identical caplets, ibuprofen lysine 342 mg;
almost double the price of standard Nurofen; 5.9M packets 2011-2015, A$45M revenue; penalty raised to A$6M in Dec 2016 (ACCC, Federal Court). Shape of our
best Short, Same Medicine (x6.7)."""
from draw import RED, GOLD, GREEN
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
BPM = 100
SLUG = "how-they-profit-short-013-four-boxes-one-pill"
TITLE = "Four boxes. The same pill."
HOOK = "4 boxes. 4 pains. The same pill."
SCENES = [
    dict(kind="checklist", dark=True, lead=0.05, icon="boxes", title="PICK YOUR PAIN", items=[
        dict(text="BACK PAIN", at=0.1), dict(text="PERIOD PAIN", at="period"), dict(text="MIGRAINE", at="migraine"), dict(text="HEADACHE", at="headache")],
         lines=["Back pain, period pain, migraine, headache. Four different boxes in the shop."]),
    dict(kind="statement", dark=True, heads=[dict(text="INSIDE: THE SAME PILL", at="same", hl={"same": RED}), dict(text="342 MG IN ALL FOUR", at="dose", size=84)],
         lines=["Open them, and it's the same pill. Same medicine, same dose, all four times."]),
    dict(kind="compare", left=dict(icon="tag", title="NORMAL BOX", at=0.1), right=dict(icon="tag", title="'SPECIFIC PAIN' BOX", at="double", verdict="ALMOST 2X THE PRICE", verdict_at="double", col=RED),
         mid="VS", mid_at="double",
         lines=["This was Nurofen, in Australia. The special boxes cost almost double the normal one."]),
    dict(kind="counter", dark=True, value=45, prefix="$", suffix="M", label="SALES IN AUSTRALIA, 2011-2015", sub="Australian dollars", col=GREEN, at="forty-five", count=1.0,
         lines=["In about five years, those boxes sold forty-five million dollars."]),
    dict(kind="statement", dark=True, heads=[dict(text="THE FINE: $6 MILLION", at="six", hl={"fine": GOLD}), dict(text="CHECK THE SMALL PRINT", at="read", size=88)],
         lines=["Then a court called it misleading, and the fine was six million. So read the ingredients, not the front of the box."]),
]
UPLOAD = {"title": "4 Boxes. 4 Pains. The SAME Pill 💊 #shorts",
          "description": "In Australia, Nurofen sold 'Specific Pain' boxes for back pain, period pain, migraine and tension headache. The caplets were identical (ibuprofen lysine 342 mg) and cost almost double the standard product. In 2016 the maker's penalty was raised to A$6 million. The company said it did not intend to mislead consumers.\n\nSource: ACCC and the Federal Court of Australia. Not medical advice.\n\n#business #marketing #money #shorts",
          "tags": ["nurofen specific pain", "same pill different box", "marketing tricks", "pricing", "business", "how they profit"],
          "pinned": "Do you read the ingredients or the front of the box? 👇"}
