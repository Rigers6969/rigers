"""Connects your YouTube channels for the Channel Report (read-only: it can't post, change or delete anything).

Run by connect_channels.ps1. Opens Google's login once per channel and saves each login in tokens/ on this PC.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
TOKENS_DIR = APP_DIR / "tokens"
SCOPES = ["https://www.googleapis.com/auth/youtube.readonly", "https://www.googleapis.com/auth/yt-analytics.readonly"]


def explain(exc: Exception) -> str:
    msg = str(exc)
    if "accessNotConfigured" in msg or "has not been used" in msg:
        return "Turn on 'YouTube Data API v3' in Google Cloud (same project), wait 2 minutes, then try again."
    if "access_denied" in msg:
        return "Google said access denied. In Google Auth Platform -> Audience press 'Publish app', then try again."
    if "Scope has changed" in msg:
        return "Tick ALL the boxes on Google's page, then try again."
    return msg[:300]


def connect() -> str:
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    flow = InstalledAppFlow.from_client_secrets_file(str(APP_DIR / "client_secret.json"), SCOPES)
    creds = flow.run_local_server(port=0, open_browser=True, timeout_seconds=600, prompt="select_account consent",
                                  authorization_prompt_message="Waiting for you in the browser...",
                                  success_message="Connected. Close this tab and go back to the blue window.")
    items = build("youtube", "v3", credentials=creds, cache_discovery=False).channels().list(
        part="snippet", mine=True).execute().get("items") or []
    if not items:
        raise RuntimeError("That login has no YouTube channel. Pick the channel itself on Google's page.")
    TOKENS_DIR.mkdir(exist_ok=True)
    (TOKENS_DIR / f"{items[0]['id']}.json").write_text(creds.to_json(), encoding="utf-8")
    return items[0]["snippet"]["title"]


def main() -> int:
    kind = next(iter(json.loads((APP_DIR / "client_secret.json").read_text(encoding="utf-8"))), "")
    if kind != "installed":
        print("This Google file is the wrong type. In Google Cloud -> Clients, create one of type 'Desktop app'.")
        return 1
    while True:
        n = len(list(TOKENS_DIR.glob("*.json"))) if TOKENS_DIR.exists() else 0
        print(f"\nChannels connected: {n}")
        if input("Connect a channel now? Type y and Enter (or just Enter to finish): ").strip().lower() not in ("y", "yes"):
            return 0 if n else 1
        try:
            print("OK - connected:", connect())
        except Exception as exc:
            print("That didn't work:", explain(exc))


if __name__ == "__main__":
    sys.exit(main())
