"""Logs in to the 3 YouTube channels for Autopost. Run by connect_autopost.ps1 on the owner's PC.

The login may upload videos and read the channel and its numbers. It can't delete videos or change the ones already posted.
Writes autopost_login.json next to this file; its text is what goes into the GitHub secret YOUTUBE_LOGIN. Never prints it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "autopost_login.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly",
          "https://www.googleapis.com/auth/yt-analytics.readonly"]
CHANNELS = {"UCBL9FpFfYCo_foO8ohgUKUQ": "What If Lab (Deep Field44)", "UCVpRIQY8NPxzhnu3FbtvNbA": "How They Profit (How do they profit)",
            "UCpcONHy4pAkJWkAyeDa4hYg": "The Forgotten Lab (THE Archive)"}


def explain(exc: Exception) -> str:
    msg = str(exc)
    if "accessNotConfigured" in msg or "has not been used" in msg:
        return "Turn on 'YouTube Data API v3' in Google Cloud (same project), wait 2 minutes, then try again."
    if "access_denied" in msg:
        return "Google said access denied. In Google Auth Platform -> Audience press 'Publish app', then try again."
    if "Scope has changed" in msg:
        return "Tick ALL the boxes on Google's page, then try again."
    return msg[:300]


def connect() -> tuple[str, str]:
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    flow = InstalledAppFlow.from_client_secrets_file(str(HERE / "client_secret.json"), SCOPES)
    creds = flow.run_local_server(port=0, open_browser=True, timeout_seconds=600, prompt="select_account consent",
                                  authorization_prompt_message="Waiting for you in the browser...",
                                  success_message="Connected. Close this tab and go back to the blue window.")
    items = build("youtube", "v3", credentials=creds, cache_discovery=False).channels().list(part="snippet", mine=True).execute().get("items") or []
    if not items:
        raise RuntimeError("That login has no YouTube channel. Pick the channel itself on Google's page.")
    if items[0]["id"] not in CHANNELS:
        raise RuntimeError(f"You picked '{items[0]['snippet']['title']}'. That is not one of the 3 channels. Try again and pick another one.")
    if not creds.refresh_token:
        raise RuntimeError("Google didn't give a lasting login. Try again.")
    return items[0]["id"], creds.refresh_token


def main() -> int:
    app = json.loads((HERE / "client_secret.json").read_text(encoding="utf-8")).get("installed")
    if not app:
        print("This Google file is the wrong type. In Google Cloud -> Clients, create one of type 'Desktop app'.")
        return 1
    data = {"client_id": app["client_id"], "client_secret": app["client_secret"], "tokens": {}}
    if OUT.exists():
        old = json.loads(OUT.read_text(encoding="utf-8"))
        if old.get("client_id") == data["client_id"]:
            data["tokens"] = old["tokens"]
    while True:
        left = [n for c, n in CHANNELS.items() if c not in data["tokens"]]
        print(f"\nConnected: {3 - len(left)} of 3")
        if not left:
            return 0
        print("Still to connect: " + ", ".join(left))
        if input("Press Enter to open Google (or type q to stop): ").strip().lower() == "q":
            return 0 if data["tokens"] else 1
        try:
            cid, token = connect()
            data["tokens"][cid] = token
            OUT.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
            print("OK - connected:", CHANNELS[cid])
        except Exception as exc:
            print("That didn't work:", explain(exc))


if __name__ == "__main__":
    sys.exit(main())
