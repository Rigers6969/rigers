"""How They Profit - net profit kept from $100 of sales. Net income / revenue, fiscal 2025: Apple 112.0/416.2 = 26.9; Amazon 77.7/716.9 = 10.8;
Nike 3.2/46.3 = 7.0; Starbucks 1.86/37.2 = 5.0; Costco 8.1/275.2 = 2.9. Follows the question that ended the $1 million race Short."""
from draw import GREEN, GOLD, RED
SLUG = "how-they-profit-short-010-who-keeps-the-most"
TITLE = "You spend $100. Who keeps the most?"
HOOK = "You spend $100. Who keeps the most?"
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
BPM = 102
SCENES = [
    dict(kind="counter", lead=0.05, value=3, prefix="$", label="WHAT COSTCO KEEPS FROM $100", icon="cart", col=RED, at=0.1, count=.8,
         lines=["Spend a hundred dollars at Costco, and it keeps less than three."]),
    dict(kind="hbars", title="PROFIT FROM $100 OF SALES", rows=[
        dict(label="STARBUCKS", v=5, show="$5", at="Starbucks", col="#00A862"), dict(label="NIKE", v=7, show="$7", at="Nike", col="#FF5A1F"),
        dict(label="AMAZON", v=10.8, show="$11", at="Amazon", col="#FF9900")],
         lines=["Starbucks keeps five. Nike keeps seven. Amazon, about eleven."]),
    dict(kind="counter", dark=True, value=27, prefix="$", label="WHAT APPLE KEEPS FROM $100", col=GREEN, at="twenty-seven", count=1.2,
         lines=["And Apple? Twenty-seven dollars, after paying for everything. Staff, factories, even taxes."]),
    dict(kind="statement", dark=True, heads=[dict(text="COSTCO SELLS A LOT", at="Costco"), dict(text="APPLE KEEPS A LOT", at="Apple", hl={"keeps": GOLD})],
         lines=["Costco wins by selling a lot. Apple wins by keeping a lot."]),
]
UPLOAD = {"title": "You Spend $100. Apple Keeps $27. Costco Keeps...? 💵 #shorts",
          "description": "Net profit from every $100 of sales, from each company's fiscal 2025 results: Apple about $27, Amazon about $11, Nike about $7, Starbucks about $5, Costco about $3.\n\nWhole-company averages, after all costs and taxes.\n\n#business #money #apple #costco #shorts",
          "tags": ["profit margin", "apple profit", "costco profit", "nike", "starbucks", "amazon", "business", "how they profit"],
          "pinned": "Which company should we check next? 👇"}
