"""How They Profit - race to $1M of sales. Seconds = 31,536,000 / (revenue / 1e6). FY2025: AMZN 716.9B, AAPL 416.2B,
COST 275.2B, NKE 46.3B, SBUX 37.2B."""
SLUG = "how-they-profit-short-007-race-to-one-million"
TITLE = "How fast do they make $1 million?"
HOOK = "Who makes $1 million the fastest?"
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
BPM = 100
SCENES = [
    dict(kind="money", at=0.3, lead=0.05, rows=[
        dict(name="AMAZON", sec=44.0, col="#FF9900", at="forty-four"), dict(name="APPLE", sec=75.8, col="#A9B4C2", at="seventy-six"),
        dict(name="COSTCO", sec=114.6, col="#E31837", at="two"), dict(name="NIKE", sec=681, col="#FF5A1F", at="eleven"),
        dict(name="STARBUCKS", sec=848, col="#00A862", at="fourteen")],
         lines=["Five giants race to one million dollars in sales. Amazon gets there in just forty-four seconds.",
                "Apple needs seventy-six. Costco, under two minutes.",
                "Then there's a huge gap. Nike takes more than eleven minutes.",
                "And Starbucks? Fourteen minutes, one coffee at a time.",
                "But that's sales, not profit. Who do you think keeps the most?"]),
]
UPLOAD = {"title": "Who Makes $1 Million the FASTEST? 💰 #shorts",
          "description": "Average time to make $1 million in sales, from each company's fiscal 2025 revenue: Amazon $716.9B, Apple $416.2B, Costco $275.2B, Nike $46.3B, Starbucks $37.2B.\n\nSales, not profit.\n\n#business #money #amazon #apple #shorts",
          "tags": ["how fast companies make 1 million", "amazon", "apple", "costco", "business", "how they profit"],
          "pinned": "Which company should race next? 👇"}
