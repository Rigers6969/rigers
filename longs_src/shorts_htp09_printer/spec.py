"""How They Profit - printers and ink. HP 10-K fiscal 2025: Printing net revenue 16.7B, of which Supplies 10.9B (65%)."""
from draw import RED, GREEN, GOLD, INK
SLUG = "how-they-profit-short-009-printer-ink"
TITLE = "Why your printer was so cheap"
HOOK = "Your printer was cheap for a reason"
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
BPM = 100
SCENES = [
    dict(kind="compare", lead=0.05, left=dict(icon="printer", title="THE PRINTER", at=0.0, size=300, verdict="YOU BUY IT ONCE", verdict_at="once", col=INK),
         right=dict(icon="ink", title="THE INK", at="ink", size=300, verdict="AGAIN AND AGAIN", verdict_at="again", col=RED),
         lines=["You buy the printer once. But you buy the ink again, and again, and again."]),
    dict(kind="math", title="HP PRINTING  ·  FISCAL 2025", rows=[
        dict(left="ALL PRINTING SALES", right="$16.7B", at=0.5), dict(left="SUPPLIES (INK, TONER)", right="$10.9B", at="eleven", col=RED)],
         lines=["Look at HP. Its printing business sells about sixteen point seven billion dollars a year. Almost eleven billion of that is supplies, mostly ink and toner."]),
    dict(kind="counter", value=65, suffix="%", label="OF HP'S PRINTING SALES = SUPPLIES", sub="fiscal 2025 annual report", col=RED, at="sixty-five", icon="ink",
         lines=["That's sixty-five percent."]),
    dict(kind="statement", dark=True, heads=[dict(text="SELL THE RAZOR CHEAP", at=0.3), dict(text="EARN ON THE BLADES", at="blades", hl={"blades": GOLD})],
         lines=["It's called the razor and blades model. Sell the razor cheap, and earn on the blades."]),
    dict(kind="statement", dark=True, icon="printer", icon_size=280, heads=[dict(text="THE PRINTER IS THE RAZOR", at=0.2, size=104, hl={"razor": RED})],
         lines=["Your printer is the razor."]),
]
UPLOAD = {"title": "Your Printer Was Cheap for a Reason 🖨️ #shorts",
          "description": "The printer is the razor. The ink is the blades.\n\nSource: HP Inc. annual report, fiscal 2025 (Printing $16.7B, of which Supplies $10.9B).\n\n#business #printer #ink #money #shorts",
          "tags": ["printer ink", "why is ink so expensive", "hp", "razor and blades", "business", "how they profit"],
          "pinned": "What else is cheap to buy but expensive to keep? 👇"}
