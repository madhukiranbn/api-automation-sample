#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════════════
# Notify Teams — API Automation Test Result
# ═══════════════════════════════════════════════════════════════════════════════
# Sends an Adaptive Card to Microsoft Teams with test execution summary.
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

# ─────────────────────────────────────────────────────────────────────────────
# Parse JUnit XML to extract test metrics
# ─────────────────────────────────────────────────────────────────────────────

parse_junit() {
    local xml_file="$1"

    if [ ! -f "$xml_file" ]; then
        echo '{"total":0,"passed":0,"failed":0,"skipped":0,"duration":0}'
        return
    fi

    local total=0 failures=0 errors=0 skipped=0 duration=0

    while IFS= read -r line; do
        total=$(echo    "$line" | grep -oP 'tests="\K[^"]+' || true)
        failures=$(echo "$line" | grep -oP 'failures="\K[^"]+' || true)
        errors=$(echo   "$line" | grep -oP 'errors="\K[^"]+' || true)
        skipped=$(echo  "$line" | grep -oP 'skipped="\K[^"]+' || true)
        duration=$(echo "$line" | grep -oP 'time="\K[^"]+' || true)
        [ -n "${total:-}" ] && break
    done < <(grep -E '<testsuite' "$xml_file" || true)

    total=${total:-0}
    failures=${failures:-0}
    errors=${errors:-0}
    skipped=${skipped:-0}
    duration=${duration:-0}

    local passed=$(( total - failures - errors - skipped ))
    [ "$passed" -lt 0 ] && passed=0

    echo "{\"total\":$total,\"passed\":$passed,\"failed\":$((failures + errors)),\"skipped\":$skipped,\"duration\":$duration}"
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
    duration_mins=$(( ${duration%.*} / 60 ))
    duration_secs=$(( ${duration%.*} % 60 ))
    formatted_duration="${duration_mins}m ${duration_secs}s"

    jq -n \
        --arg suite_name      "$suite_name"       \
        --arg status_icon     "$status_icon"      \
        --arg status_text     "$status_text"      \
        --arg accent_color    "$accent_color"     \
        --arg total           "$total"            \
        --arg passed          "$passed"           \
        --arg failed          "$failed"           \
        --arg skipped         "$skipped"          \
        --arg pass_rate       "$pass_rate"        \
        --arg duration        "$formatted_duration" \
        --arg run_url         "$run_url"          \
        '{
            "@type":    "MessageCard",
            "@context": "https://schema.org/extensions",
            "summary":  ($suite_name + " – Execution Summary"),
            "themeColor": $accent_color,
            "sections": [
                {
                    "activityTitle":    ($status_icon + " " + $suite_name + " – Execution Summary"),
                    "activitySubtitle": $status_text,
                    "facts": [
                        { "name": "Status:",    "value": ($status_icon + " " + $status_text) },
                        { "name": "Total:",     "value": $total    },
                        { "name": "Passed:",    "value": $passed   },
                        { "name": "Failed:",    "value": $failed   },
                        { "name": "Skipped:",   "value": $skipped  },
                        { "name": "Pass Rate:", "value": ($pass_rate + "%") },
                        { "name": "Duration:",  "value": $duration }
                    ]
                }
            ],
            "potentialAction": [
                {
                    "@type": "OpenUri",
                    "name":  "View GitHub Actions Run",
                    "targets": [ { "os": "default", "uri": $run_url } ]
                }
            ]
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

payload=$(build_card "$SUITE_NAME" "$TEST_RESULT" "$total" "$passed" "$failed" "$skipped" "$duration" "$RUN_URL")

echo "📤 Sending Teams notification for: $SUITE_NAME"
response=$(curl -s -X POST "$TEAMS_WEBHOOK_URL" \
    -H 'Content-Type: application/json' \
    -d "$payload" \
    -w "\n%{http_code}")

http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

if [ "$http_code" = "200" ]; then
    echo "✅ Teams notification sent successfully (HTTP $http_code)"
else
    echo "⚠️  Teams notification may have failed (HTTP $http_code) — Response: $body"
fi
