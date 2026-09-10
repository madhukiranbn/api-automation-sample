#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════════════
# Notify Teams — API Automation Test Result
# ═══════════════════════════════════════════════════════════════════════════════
# Sends a MessageCard to Microsoft Teams with test execution summary.
# Used by both the Smoke Tests and Regression Tests workflows.
# Uses jq to build the JSON payload dynamically. No external schema URLs.
#
# Environment Variables (required):
#   TEAMS_WEBHOOK_URL   - Microsoft Teams incoming webhook URL
#   RUN_URL             - GitHub Actions run URL
#   SUITE_NAME          - Human-readable suite label (e.g. "Smoke Tests")
#   TEST_RESULT         - pytest step outcome: success | failure
#   JUNIT_XML           - Path to the JUnit XML results file
#
# Environment Variables (optional):
#   ARTIFACT_URL        - Direct URL to the uploaded test report artifact
#                         (from actions/upload-artifact@v4 outputs.artifact-url)
#   ARTIFACT_NAME       - Human-readable artifact name (e.g. "smoke-test-report")
#
# Usage:
#   bash .github/scripts/notify_teams.sh
# ═══════════════════════════════════════════════════════════════════════════════

set -euo pipefail

# ─────────────────────────────────────────────────────────────────────────────
# Validate required environment variables
# ─────────────────────────────────────────────────────────────────────────────

if [ -z "${TEAMS_WEBHOOK_URL:-}" ]; then
    echo "⚠️  TEAMS_WEBHOOK_URL not set — skipping Teams notification."
    exit 0
fi

if [ -z "${RUN_URL:-}" ]; then
    echo "❌ RUN_URL not set."
    exit 1
fi

if [ -z "${TEST_RESULT:-}" ]; then
    echo "❌ TEST_RESULT not set."
    exit 1
fi

SUITE_NAME="${SUITE_NAME:-API Tests}"
JUNIT_XML="${JUNIT_XML:-reports/results.xml}"
ARTIFACT_URL="${ARTIFACT_URL:-}"
ARTIFACT_NAME="${ARTIFACT_NAME:-}"

# ─────────────────────────────────────────────────────────────────────────────
# Parse JUnit XML to extract test metrics
# Uses Python (always available in the runner) to robustly parse the XML
# regardless of whether it is single-line or multi-line.
# ─────────────────────────────────────────────────────────────────────────────

parse_junit() {
    local xml_file="$1"

    python3 - "$xml_file" <<'PYEOF'
import sys, xml.etree.ElementTree as ET

xml_file = sys.argv[1]
total = failures = errors = skipped = duration = 0

try:
    tree = ET.parse(xml_file)
    root = tree.getroot()

    # Support both <testsuite> root and <testsuites><testsuite> wrapper
    if root.tag == "testsuites":
        suite = root.find("testsuite")
    elif root.tag == "testsuite":
        suite = root
    else:
        suite = None

    if suite is not None:
        total    = int(suite.get("tests",    0))
        failures = int(suite.get("failures", 0))
        errors   = int(suite.get("errors",   0))
        skipped  = int(suite.get("skipped",  0))
        raw_dur  = suite.get("time", "0")
        # Strip decimal part for integer arithmetic
        duration = int(float(raw_dur))
except Exception:
    pass  # defaults stay 0 on any parse error

passed = max(total - failures - errors - skipped, 0)
failed = failures + errors

print(f'{{"total":{total},"passed":{passed},"failed":{failed},"skipped":{skipped},"duration":{duration}}}')
PYEOF
}

# ─────────────────────────────────────────────────────────────────────────────
# Build MessageCard JSON payload
# ─────────────────────────────────────────────────────────────────────────────

build_card() {
    local suite_name="$1"
    local test_result="$2"
    local total="$3"
    local passed="$4"
    local failed="$5"
    local skipped="$6"
    local duration="$7"
    local run_url="$8"
    local artifact_url="$9"
    local artifact_name="${10:-}"

    # Pass rate (integer %)
    local pass_rate=0
    [ "$total" -gt 0 ] && pass_rate=$(( (passed * 100) / total ))

    # Status icon, label, and card colour
    local status_icon status_text accent_color
    if [ "$failed" -gt 0 ] || [ "$test_result" != "success" ]; then
        status_icon="❌"
        status_text="Failed"
        accent_color="dc3545"   # Red — smoke tests are blocking
    else
        status_icon="✅"
        status_text="Passed"
        accent_color="28a745"   # Green
    fi

    # Duration formatted as Xm Ys
    local duration_mins duration_secs formatted_duration
    duration_mins=$(( duration / 60 ))
    duration_secs=$(( duration % 60 ))
    formatted_duration="${duration_mins}m ${duration_secs}s"

    # Build potentialAction array:
    #   - "View Run" → GitHub Actions run page (always present)
    #   - "Download Test Reports" → artifact URL (only when available)
    local actions_json
    actions_json=$(jq -n \
        --arg run_url      "$run_url"      \
        --arg artifact_url "$artifact_url" \
        '
        [
            {
                "@type": "OpenUri",
                "name":  "View Run",
                "targets": [ { "os": "default", "uri": $run_url } ]
            }
        ]
        +
        (
            if ($artifact_url | length) > 0 then
            [
                {
                    "@type": "OpenUri",
                    "name":  "Download Test Reports",
                    "targets": [ { "os": "default", "uri": $artifact_url } ]
                }
            ]
            else [] end
        )
        ')

    jq -n \
        --arg suite_name      "$suite_name"         \
        --arg status_icon     "$status_icon"        \
        --arg status_text     "$status_text"        \
        --arg accent_color    "$accent_color"       \
        --arg total           "$total"              \
        --arg passed          "$passed"             \
        --arg failed          "$failed"             \
        --arg skipped         "$skipped"            \
        --arg pass_rate       "$pass_rate"          \
        --arg duration        "$formatted_duration" \
        --arg artifact_name   "$artifact_name"      \
        --argjson actions     "$actions_json"       \
        '{
            "@type":    "MessageCard",
            "@context": "https://schema.org/extensions",
            "summary":  ($suite_name + " – Execution Summary"),
            "themeColor": $accent_color,
            "sections": [
                {
                    "activityTitle":    ($status_icon + " " + $suite_name + " – Execution Summary"),
                    "activitySubtitle": $status_text,
                    "facts": (
                        [
                            { "name": "Status:",    "value": ($status_icon + " " + $status_text) },
                            { "name": "Total:",     "value": $total    },
                            { "name": "Passed:",    "value": $passed   },
                            { "name": "Failed:",    "value": $failed   },
                            { "name": "Skipped:",   "value": $skipped  },
                            { "name": "Pass Rate:", "value": ($pass_rate + "%") },
                            { "name": "Duration:",  "value": $duration }
                        ]
                        + (if ($artifact_name | length) > 0 then
                            [{ "name": "Artifact:", "value": $artifact_name }]
                           else [] end)
                    )
                }
            ],
            "potentialAction": $actions
        }'
}

# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

echo "📊 Parsing JUnit XML: $JUNIT_XML"
metrics=$(parse_junit "$JUNIT_XML")

total=$(echo    "$metrics" | jq -r '.total')
passed=$(echo   "$metrics" | jq -r '.passed')
failed=$(echo   "$metrics" | jq -r '.failed')
skipped=$(echo  "$metrics" | jq -r '.skipped')
duration=$(echo "$metrics" | jq -r '.duration')

echo "📈 Metrics — Total: $total | Passed: $passed | Failed: $failed | Skipped: $skipped | Duration: ${duration}s"

if [ -n "$ARTIFACT_URL" ]; then
    echo "📎 Artifact URL: $ARTIFACT_URL"
else
    echo "ℹ️  No artifact URL provided — 'Download Test Reports' button will be omitted."
fi

payload=$(build_card "$SUITE_NAME" "$TEST_RESULT" "$total" "$passed" "$failed" "$skipped" "$duration" "$RUN_URL" "$ARTIFACT_URL" "$ARTIFACT_NAME")

echo "📤 Sending Teams notification for: $SUITE_NAME"
response=$(curl -s -X POST "$TEAMS_WEBHOOK_URL" \
    -H 'Content-Type: application/json' \
    -d "$payload" \
    -w "\n%{http_code}")

http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

# Power Automate webhooks return 202 Accepted; standard webhooks return 200 OK
if [ "$http_code" = "200" ] || [ "$http_code" = "202" ]; then
    echo "✅ Teams notification sent successfully (HTTP $http_code)"
else
    echo "⚠️  Teams notification may have failed (HTTP $http_code) — Response: $body"
fi
