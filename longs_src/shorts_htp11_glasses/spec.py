"""How They Profit - EssilorLuxottica. Owns Ray-Ban, Oakley, Persol, LensCrafters, Sunglass Hut and the vision insurer EyeMed (Fortune 2025; company site).
Revenue 2025: EUR 28.49B (company results, Feb 11, 2026). Same "same X, two Y" shape as our best Short (Same Medicine, x3.9)."""
from draw import RED, GOLD, GREEN
SLUG = "how-they-profit-short-011-same-owner-glasses"
TITLE = "Same owner: the glasses, the shop and the insurance"
HOOK = "Two rivals. Same owner."
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
BPM = 98
SCENES = [
    dict(kind="compare", lead=0.05, left=dict(icon="tag", title="RAY-BAN", at=0.0), right=dict(icon="tag", title="OAKLEY", at="Oakley"),
         mid="=", mid_at="same",
         lines=["Ray-Ban and Oakley look like rivals. They have the same owner."]),
    dict(kind="statement", dark=True, icon="store", icon_size=260, heads=[dict(text="THE SHOP? ALSO THEIRS", at=0.2, hl={"theirs": GOLD}), dict(text="LENSCRAFTERS + SUNGLASS HUT", at="LensCrafters", size=72)],
         lines=["The shop you compare them in? LensCrafters and Sunglass Hut belong to it too."]),
    dict(kind="stampicon", dark=True, icon="card", size=460, y=520, icon_at=0.1, title="THE INSURANCE? ALSO THEIRS", title_at="EyeMed",
         lines=["And the vision insurance that helps you pay? One of the biggest in America, EyeMed, is theirs as well."]),
    dict(kind="counter", dark=True, value=28.5, dec=1, prefix="€", suffix="B", label="SALES IN 2025", sub="EssilorLuxottica", col=GREEN, at="twenty-eight",
         lines=["The company is called EssilorLuxottica. It sold twenty-eight and a half billion euros last year."]),
    dict(kind="statement", dark=True, heads=[dict(text="IT DOESN'T HAVE TO WIN", at=0.1, size=96), dict(text="IT OWNS THE PLAYERS", at="owns", hl={"owns": RED})],
         lines=["It doesn't have to win the race. It owns the players."]),
]
UPLOAD = {"title": "Your Glasses, the Shop and the Insurance: Same Owner 🕶️ #shorts",
          "description": "EssilorLuxottica owns Ray-Ban and Oakley, the stores LensCrafters and Sunglass Hut, and the US vision insurer EyeMed.\n\nSource: EssilorLuxottica 2025 results (revenue €28.49 billion); Fortune, June 2025. Other eyewear companies exist too.\n\n#business #rayban #oakley #glasses #shorts",
          "tags": ["essilorluxottica", "luxottica", "ray-ban", "oakley", "lenscrafters", "sunglass hut", "why glasses are expensive", "how they profit"],
          "pinned": "Did you know they had the same owner? 👇"}
