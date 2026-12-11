#!/usr/bin/env python3
# =============================================================================
# notify_teams.py — DECOMMISSIONED
# =============================================================================
# This script is no longer used by the AI test-updates notification pipeline.
#
# Notifications are now sent directly from the GitHub Actions workflow:
#   sample-api-automation/.github/workflows/ai-test-updates-notify.yml
#
# The notify job in that workflow builds and sends the
# "QA AI - suite execution result (qa)" Adaptive Card via inline jq + curl,
# using the TEAMS_WEBHOOK_URL repository secret.
#
# This file is preserved for reference only. All functional code below is
# commented out and will not execute.
# =============================================================================

# import argparse
# import json
# import os
# import sys
# import urllib.request
#
# ap = argparse.ArgumentParser()
# ap.add_argument("--title", required=True)
# ap.add_argument("--body-file", required=True)
# ap.add_argument("--link", action="append", default=[])
# ap.add_argument(
#     "--env-file",
#
#     default=None,
#     help="Path to a .env file to load (optional). "
#     "Falls back to searching CWD and parent directories.",
# )
# ap.add_argument(
#     "--compact",
#     action="store_true",
#     default=False,
#     help="Legacy: send a minimal card — title + first non-empty body line + "
#     "all links as OpenUrl buttons only.  New callers should omit this flag.",
# )
# a = ap.parse_args()
#
# # Load .env so TEAMS_WEBHOOK_URL set in a local .env file is picked up when
# # the script is run locally.  Graceful no-op if python-dotenv is not installed.
# try:
#     from dotenv import load_dotenv
#
#     load_dotenv(dotenv_path=a.env_file)  # None → searches CWD and parents
# except ImportError:
#     pass
#
# url = os.environ.get("TEAMS_WEBHOOK_URL", "").strip()
# if not url:
#     print("TEAMS_WEBHOOK_URL not set; skipping notification.")
#     sys.exit(0)
#
# # Read body lines once.
# body_lines = open(a.body_file, encoding="utf-8").read().splitlines()
#
# # ── Parse --link args ──────────────────────────────────────────────────────────
# # Each is "label=url".  Identify the report link (last one whose label contains
# # "report", case-insensitive) so it can become a ShowCard button.
# parsed_links = []
# for lnk in a.link:
#     label, _, href = lnk.partition("=")
#     if href:
#         parsed_links.append((label.strip(), href.strip()))
#
# report_link_idx = None
# for i, (label, _) in reversed(list(enumerate(parsed_links))):
#     if "report" in label.lower():
#         report_link_idx = i
#         break
#
# # ── Build card ─────────────────────────────────────────────────────────────────
# first_line = next((ln for ln in body_lines if ln.strip()), "")
#
# if a.compact:
#     # Legacy compact mode: title + first line + all links as OpenUrl.
#     card_body = [
#         {
#             "type": "TextBlock",
#             "text": a.title,
#             "weight": "Bolder",
#             "size": "Medium",
#             "wrap": True,
#         }
#     ]
#     if first_line:
#         card_body.append(
#             {
#                 "type": "TextBlock",
#                 "text": first_line,
#                 "wrap": True,
#                 "spacing": "Small",
#                 "isSubtle": True,
#             }
#         )
#     actions = [
#         {"type": "Action.OpenUrl", "title": label, "url": href}
#         for label, href in parsed_links
#     ]
#     mode_label = "compact (legacy)"
#
# else:
#     # Default mode: compact header + summary line + RUN (OpenUrl) + REPORT (ShowCard).
#     #
#     # Card body: bold title + first body line as a subtle summary.
#     card_body = [
#         {
#             "type": "TextBlock",
#             "text": a.title,
#             "weight": "Bolder",
#             "size": "Medium",
#             "wrap": True,
#         }
#     ]
#     if first_line:
#         card_body.append(
#             {
#                 "type": "TextBlock",
#                 "text": first_line,
#                 "wrap": True,
#                 "spacing": "Small",
#                 "isSubtle": True,
#             }
#         )
#
#     # Build the ShowCard body from ALL body lines (each line → its own TextBlock).
#     show_card_body = []
#     for line in body_lines:
#         show_card_body.append(
#             {
#                 "type": "TextBlock",
#                 "text": line if line.strip() else " ",
#                 "wrap": True,
#                 "spacing": "Small",
#             }
#         )
#
#     # Build actions list.
#     actions = []
#     for i, (label, href) in enumerate(parsed_links):
#         if i == report_link_idx:
#             # This link becomes a ShowCard button — the URL is added as a
#             # "Full Report" OpenUrl button inside the expanded card.
#             actions.append(
#                 {
#                     "type": "Action.ShowCard",
#                     "title": label,
#                     "card": {
#                         "type": "AdaptiveCard",
#                         "body": show_card_body,
#                         "actions": [
#                             {
#                                 "type": "Action.OpenUrl",
#                                 "title": "Full Report",
#                                 "url": href,
#                             }
#                         ],
#                     },
#                 }
#             )
#         else:
#             actions.append({"type": "Action.OpenUrl", "title": label, "url": href})
#
#     # If no report link was identified among the --link args, append a generic
#     # "Details" ShowCard button so the full body is always accessible.
#     if report_link_idx is None and body_lines:
#         actions.append(
#             {
#                 "type": "Action.ShowCard",
#                 "title": "Details",
#                 "card": {
#                     "type": "AdaptiveCard",
#                     "body": show_card_body,
#                 },
#             }
#         )
#
#     mode_label = "compact+ShowCard"
#
# # ── Assemble and send payload ──────────────────────────────────────────────────
# card = {"type": "AdaptiveCard", "version": "1.2", "body": card_body, "actions": actions}
# payload = {
#     "type": "message",
#     "attachments": [
#         {
#             "contentType": "application/vnd.microsoft.card.adaptive",
#             "contentUrl": None,
#             "content": card,
#         }
#     ],
# }
#
# try:
#     req = urllib.request.Request(
#         url,
#         data=json.dumps(payload).encode(),
#         headers={"Content-Type": "application/json"},
#     )
#     urllib.request.urlopen(req, timeout=30).read()
#     print(f"Teams notified ({mode_label} card).")
# except Exception as e:
#     print(f"::warning::Teams notification failed: {e}")
