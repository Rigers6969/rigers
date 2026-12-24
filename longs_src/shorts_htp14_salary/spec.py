"""How They Profit - seconds of net PROFIT needed to reach $50,000: 31,536,000 x 50,000 / net income. FY2025: Apple 112.0B 14.1 s, Amazon 77.7B 20.3 s,
Costco 8.1B 195 s, Nike 3.2B 493 s, Starbucks 1.86B 848 s. Moving race from the first second (test: movement instead of cards)."""
from draw import RED, GOLD, GREEN
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
BPM = 100
SLUG = "how-they-profit-short-014-your-salary-in-seconds"
TITLE = "Your yearly salary, in seconds of profit"
HOOK = "Your whole salary = 14 seconds for Apple"
SCENES = [
    dict(kind="money", at=0.1, lead=0.05, goal=50000, rows=[
        dict(name="APPLE", sec=14.1, col="#A9B4C2", at="fourteen"), dict(name="AMAZON", sec=20.3, col="#FF9900", at="twenty"),
        dict(name="COSTCO", sec=195, col="#E31837", at="three"), dict(name="NIKE", sec=493, col="#FF5A1F", at="eight"),
        dict(name="STARBUCKS", sec=848, col="#00A862", at="lunch")],
         lines=["You work a whole year for fifty thousand dollars. Apple makes that in fourteen seconds. And that's pure profit.",
                "Amazon needs twenty.",
                "Costco, a little over three minutes. Nike, about eight.",
                "Starbucks needs fourteen minutes. That's half your lunch break.",
                "So, how many seconds are you worth?"]),
]
UPLOAD = {"title": "Your Yearly Salary = 14 Seconds for Apple ⏱️💰 #shorts",
          "description": "How long each company needs to make $50,000 of net profit, on average, day and night: Apple 14 seconds, Amazon 20 seconds, Costco 3 min 15, Nike 8 min 13, Starbucks 14 min 8.\n\nCalculated from fiscal 2025 net income: Apple $112.0B, Amazon $77.7B, Costco $8.1B, Nike $3.2B, Starbucks $1.86B.\n\n#money #apple #amazon #business #shorts",
          "tags": ["how much apple makes per second", "salary", "profit per second", "amazon", "nike", "starbucks", "how they profit"],
          "pinned": "Divide your salary by 3,551. That's your time in Apple seconds 👇"}
