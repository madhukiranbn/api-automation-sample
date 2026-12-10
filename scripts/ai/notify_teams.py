#!/usr/bin/env python3
"""Post an Adaptive Card to Teams. Env: TEAMS_WEBHOOK_URL. Never fails the pipeline.

Usage: notify_teams.py --title T --body-file F [--link "label=url" ...] [--env-file PATH]
(body-file is plain text/markdown lines; build it in the workflow.)
NOTE: uses the Adaptive-Card-in-attachments payload (Teams Workflows webhooks). If your existing
notification step uses a different payload format, keep that format and just reuse the body text.
"""

import argparse
import json
import os
import sys
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("--title", required=True)
ap.add_argument("--body-file", required=True)
ap.add_argument("--link", action="append", default=[])
ap.add_argument(
    "--env-file",
    default=None,
    help="Path to a .env file to load (optional). "
    "Falls back to searching CWD and parent directories.",
)
a = ap.parse_args()

# Load .env so TEAMS_WEBHOOK_URL set in a local .env file is picked up when
# the script is run locally. --env-file lets the caller point at any .env
# (e.g. sample-api-automation/.env). Graceful no-op if python-dotenv is not
# installed — CI runners set env vars directly via secrets.
try:
    from dotenv import load_dotenv

    load_dotenv(dotenv_path=a.env_file)  # None → searches CWD and parents
except ImportError:
    pass

url = os.environ.get("TEAMS_WEBHOOK_URL", "").strip()
if not url:
    print("TEAMS_WEBHOOK_URL not set; skipping notification.")
    sys.exit(0)

body = [
    {
        "type": "TextBlock",
        "text": a.title,
        "weight": "Bolder",
        "size": "Medium",
        "wrap": True,
    }
]
for line in open(a.body_file, encoding="utf-8").read().splitlines():
    body.append(
        {"type": "TextBlock", "text": line or " ", "wrap": True, "spacing": "Small"}
    )
actions = []
for lnk in a.link:
    label, _, href = lnk.partition("=")
    if href:
        actions.append({"type": "Action.OpenUrl", "title": label, "url": href})
# Matches the existing repo notification: card v1.2, no external $schema (Power Automate rejects it), contentUrl null.
card = {"type": "AdaptiveCard", "version": "1.2", "body": body, "actions": actions}
payload = {
    "type": "message",
    "attachments": [
        {
            "contentType": "application/vnd.microsoft.card.adaptive",
            "contentUrl": None,
            "content": card,
        }
    ],
}
try:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    urllib.request.urlopen(req, timeout=30).read()
    print("Teams notified.")
except Exception as e:
    print(f"::warning::Teams notification failed: {e}")
