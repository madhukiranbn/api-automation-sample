"""
Analyze the latest regression execution HTML report to extract:
- Exact skipped tests (count + list grouped by reason)
- Exact deselected test count (flagged_for_deletion)
- Exact xfail/xpass lists
"""

import re
import pathlib
import json
from collections import defaultdict

BASE = pathlib.Path(__file__).parents[1]
report_dir = BASE / "reports"

# ── Find latest regression execution report ───────────────────────────────────
reports = sorted(
    report_dir.glob("pickpro_regression_execution_report_*.html"),
    reverse=True,
)
if not reports:
    print("ERROR: No regression execution report found")
    exit(1)

latest = reports[0]
print(f"Report: {latest.name}")
content = latest.read_text(encoding="utf-8", errors="replace")

# ── Extract embedded JSON results array ───────────────────────────────────────
# CustomHTMLReport embeds results as: const reportData = [...];
# or var reportData = [...];
json_match = re.search(
    r"(?:const|var|let)\s+reportData\s*=\s*(\[.*?\])\s*;",
    content,
    re.DOTALL,
)
if not json_match:
    # Try alternative: testResults = [...]
    json_match = re.search(
        r"(?:const|var|let)\s+testResults\s*=\s*(\[.*?\])\s*;",
        content,
        re.DOTALL,
    )
if not json_match:
    # Try: results = [...]
    json_match = re.search(
        r'"results"\s*:\s*(\[.*?\])',
        content,
        re.DOTALL,
    )

if json_match:
    try:
        test_data = json.loads(json_match.group(1))
        print(f"Embedded JSON records found: {len(test_data)}\n")
    except Exception as e:
        print(f"JSON parse error: {e}")
        test_data = []
else:
    print("No embedded JSON found — will use HTML row parsing\n")
    test_data = []

# ── If JSON found, extract counts ─────────────────────────────────────────────
if test_data:
    skipped = [t for t in test_data if t.get("status") == "skipped" and not t.get("wasxfail", "")]
    xfailed = [t for t in test_data if t.get("status") == "skipped" and t.get("wasxfail", "").startswith("xfail")]
    xpassed = [t for t in test_data if t.get("status") == "passed" and t.get("wasxfail", "").startswith("xpass")]
    passed  = [t for t in test_data if t.get("status") == "passed" and not t.get("wasxfail", "")]
    failed  = [t for t in test_data if t.get("status") == "failed" and not t.get("wasxfail", "")]

    print(f"=== COUNTS FROM JSON ===")
    print(f"  PASSED  : {len(passed)}")
    print(f"  FAILED  : {len(failed)}")
    print(f"  SKIPPED : {len(skipped)}")
    print(f"  XFAILED : {len(xfailed)}")
    print(f"  XPASSED : {len(xpassed)}")
    print(f"  TOTAL   : {len(test_data)}")

    print(f"\n=== SKIPPED TESTS ({len(skipped)}) ===")
    for t in sorted(skipped, key=lambda x: x.get("testcase", "")):
        print(f"  {t.get('testcase', t.get('nodeid', '?'))}")

    print(f"\n=== XFAILED TESTS ({len(xfailed)}) ===")
    for t in sorted(xfailed, key=lambda x: x.get("testcase", "")):
        tc = t.get("testcase", t.get("nodeid", "?"))
        reason = t.get("wasxfail", "")[:80]
        print(f"  {tc}")

    print(f"\n=== XPASSED TESTS ({len(xpassed)}) ===")
    for t in xpassed:
        print(f"  {t.get('testcase', t.get('nodeid', '?'))}")

# ── Flagged for deletion analysis ─────────────────────────────────────────────
print("\n=== FLAGGED FOR DELETION FILES ===")
flagged_files = sorted((BASE / "tests" / "order_service").glob("flaggeddelete_test_*.py"))
print(f"Files: {len(flagged_files)}")

total_tests = 0
regression_count = 0
for f in flagged_files:
    txt = f.read_text(encoding="utf-8", errors="replace")
    tests = re.findall(r"^\s*def (test_\w+)", txt, re.MULTILINE)
    reg = re.findall(r"@pytest\.mark\.regression", txt)
    total_tests += len(tests)
    regression_count += len(reg)
    print(f"  {f.name}: {len(tests)} tests, {len(reg)} regression markers")

print(f"\n  Total tests in flagged files  : {total_tests}")
print(f"  Regression-marked in flagged  : {regression_count}")
print(f"  NOTE: 'deselected' = tests that have a marker but were excluded by")
print(f"        the regression filter. With '-m regression', all tests without")
print(f"        @pytest.mark.regression are excluded (deselected).")

# ── Static @pytest.mark.skip ──────────────────────────────────────────────────
print("\n=== STATIC @pytest.mark.skip MARKERS ===")
static_skip_total = 0
for f in (BASE / "tests").rglob("test_*.py"):
    txt = f.read_text(encoding="utf-8", errors="replace")
    marks = re.findall(r"@pytest\.mark\.skip\b", txt)
    if marks:
        static_skip_total += len(marks)
        rel = f.relative_to(BASE)
        print(f"  {rel}: {len(marks)} static skip(s)")
print(f"\n  Total static @pytest.mark.skip: {static_skip_total}")
