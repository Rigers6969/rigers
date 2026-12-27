"""Builds the live page: python private_numbers/build_live.py  ->  content/dash/live.html (one file; public numbers as a start, small logos)."""
import base64
import contextlib
import datetime as dt
import io
import json
import sys
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    from channel_numbers import CHANNELS, get

D = {"at": int(time.time() * 1000), "subs": {}, "vids": {}}
for cid in CHANNELS.values():
    D["subs"][cid] = int(get("channels", part="statistics", id=cid)["items"][0]["statistics"]["subscriberCount"])
    ids = [i["contentDetails"]["videoId"] for i in get("playlistItems", part="contentDetails", playlistId="UU" + cid[2:], maxResults=50)["items"]]
    for v in get("videos", part="snippet,statistics", id=",".join(ids))["items"]:
        s = v["statistics"]
        D["vids"][v["id"]] = {"ch": cid, "t": v["snippet"]["title"], "pub": int(dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00")).timestamp() * 1000),
                              "n": int(s.get("viewCount", 0)), "l": int(s.get("likeCount", 0))}
logo = {}
for k in ("maps-gone-wrong", "inside-you-lab", "how-big-really"):
    b = io.BytesIO()
    Image.open(ROOT / f"content/dash/logo/{k}.jpg").convert("RGB").resize((72, 72)).save(b, "JPEG", quality=85)
    logo[k] = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
js = lambda x: json.dumps(x, ensure_ascii=False).replace("<", "\\u003c")
p = (ROOT / "private_numbers/live.html").read_text().replace("/*SEED*/null", js(D)).replace("/*LOGO*/{}", js(logo))
(ROOT / "content/dash/live.html").write_text(p)
print("content/dash/live.html", len(p))
