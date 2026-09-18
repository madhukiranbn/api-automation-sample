"""Probe the regression report for skip/xfail/xpass data."""
import re
import pathlib
import json

BASE = pathlib.Path(__file__).parents[1]
report = BASE / "reports" / "pickpro_regression_execution_report_2026_09_17_010732.html"
content = report.read_text(encoding="utf-8", errors="replace")

print(f"Report size: {len(content):,} chars")

# JS variable names in first 5000 chars
vars_found = re.findall(r"(?:const|var|let)\s+(\w+)\s*=\s*[\[\{]", content[:5000])
print(f"JS variables in first 5000 chars: {vars_found}")

# Count occurrences of key outcome strings
for kw in ["SKIPPED", "skipped", "XFAIL", "xfail", "XPASS", "xpass", "PASSED", "passed", "FAILED", "failed"]:
    print(f"  '{kw}': {content.count(kw)}")

# Find all JS variable assignments with arrays
all_vars = re.findall(r"(?:const|var|let)\s+(\w+)\s*=\s*\[", content)
print(f"\nAll JS array variables: {all_vars}")

# Try to find embedded test results in any JSON form
# Look for patterns like: {"testcase": or {"nodeid": or {"status":
json_patterns = re.findall(r'"\w*(?:testcase|nodeid|status|outcome)\w*"\s*:', content[:20000])
print(f"\nJSON-like keys in first 20000 chars: {json_patterns[:10]}")

# Check for test node IDs
nodeids = re.findall(r'tests/[a-z_]+/test_[a-z_]+\.py::[A-Za-z]+::[a-z_\[\]]+', content)
print(f"\nNode IDs found: {len(nodeids)}")
if nodeids:
    print(f"Sample: {nodeids[:5]}")

# Check for skipped test patterns in HTML
skip_patterns = re.findall(r'(?:SKIPPED|skipped)[^\n<]{0,200}', content)
print(f"\nSKIP context samples (first 3):")
for s in skip_patterns[:3]:
    print(f"  {s[:120]}")
