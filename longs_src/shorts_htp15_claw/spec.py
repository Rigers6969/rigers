"""How They Profit - claw machine settings. Coastal Double Play manual (quoted on MetaFilter / Vox 2015): the operator picks the number of plays before
full strength; setting 0 = every 256 plays. Other manuals work it out from coin value, prize value and profit (BoingBoing). Moving scene."""
from draw import RED, GOLD, GREEN
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
BPM = 100
SLUG = "how-they-profit-short-015-claw-machine-manual"
TITLE = "What the claw machine's manual says"
HOOK = "It's not you. It's in the manual."
SCENES = [
    dict(kind="claw", lead=0.05, lead_in=.9, per=2.7,
         lines=["You had it. And then the claw just let go. That can be a setting."]),
    dict(kind="claw", big="1 IN 256", sub="FULL-STRENGTH GRIPS, ON ONE SETTING", at="two", col=RED, lead_in=.3, per=2.2,
         lines=["In one machine's manual, the owner picks how often the claw grips at full strength. One option is once every two hundred and fifty-six plays."]),
    dict(kind="flow", dark=True, title="THE MACHINE DOES THE MATH", nodes=[
        dict(text="COIN", at=0.2, col=GOLD, x=360), dict(text="PRIZE", at="prize", col=GOLD, x=960), dict(text="PROFIT", at="profit", col=RED, x=1560)],
         edges=[dict(a=0, b=1, at="prize", col=GOLD, pad=190), dict(a=1, b=2, at="profit", col=GOLD, pad=190)],
         lines=["Other machines ask for the coin, the prize, and the profit the owner wants. Then they choose when to grip."]),
    dict(kind="claw", win=True, big="SOMEONE HAS TO WIN", at="wins", size=92, col=GREEN, lead_in=.3, per=3.4,
         lines=["And sometimes, somebody wins. Because a winner is the best advert it has."]),
]
UPLOAD = {"title": "It's Not You. It's in the Claw Machine's Manual 🧸 #shorts",
          "description": "Some claw machine manuals let the owner choose how often the claw grips at full strength. One lists a setting of once every 256 plays. Others work it out from the coin, the prize value and the target profit.\n\nSettings differ by machine, and rules differ by country. Not every machine works like this.\n\n#clawmachine #arcade #business #money #shorts",
          "tags": ["claw machine", "claw machine settings", "arcade", "how claw machines make money", "business", "how they profit"],
          "pinned": "What's the most you ever spent on one of these? 👇"}
