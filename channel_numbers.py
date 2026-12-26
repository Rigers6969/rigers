"""Public numbers of the 3 new channels, newest video first: python channel_numbers.py  (views, views per hour, likes)"""
import datetime as dt
import json
import urllib.parse
import urllib.request

CHANNELS = {"Inside You Lab": "UC_WChbrNSn36HDcUqn3Ndpw", "Maps Gone Wrong": "UCmIfhST62h_zfAqZfdo9vWA", "How Big Really": "UCLpAgOk3LpfScAMwhVuxJmA"}


def get(path, **q):
    with urllib.request.urlopen("https://youtube.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(q), timeout=30) as r:
        return json.load(r)


now = dt.datetime.now(dt.timezone.utc)
for name, cid in CHANNELS.items():
    st = get("channels", part="statistics", id=cid)["items"][0]["statistics"]
    print(f"\n{name}: {st['subscriberCount']} subscribers, {st['viewCount']} views")
    ids = [i["contentDetails"]["videoId"] for i in get("playlistItems", part="contentDetails", playlistId="UU" + cid[2:], maxResults=30)["items"]]
    for v in get("videos", part="snippet,statistics", id=",".join(ids))["items"]:
        h = (now - dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))).total_seconds() / 3600
        n = int(v["statistics"].get("viewCount", 0))
        print(f"  {n:>8} views  {h:5.0f} h old  {n / max(h, 1):6.0f}/h  {v['statistics'].get('likeCount', 0):>4} likes  {v['snippet']['title'][:70]}")
