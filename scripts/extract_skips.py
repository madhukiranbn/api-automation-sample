"""
Extract exact skipped test node IDs from the regression HTML report.
Report: pickpro_regression_execution_report_2026_09_17_010732.html
"""
import re
import pathlib

BASE = pathlib.Path(__file__).parents[1]
report = BASE / "reports" / "pickpro_regression_execution_report_2026_09_17_010732.html"
content = report.read_text(encoding="utf-8", errors="replace")

# The CustomHTMLReport stores results in cls.results as a list of dicts.
# When generating HTML it iterates over results.
# Let's look at what patterns exist in the HTML for skipped tests.

# First, let's find all unique patterns
print("=== HTML structure probe ===")
print(f"Total length: {len(content):,}")

# Look for table rows with outcome indicators
# Find all <tr> tags and their content
rows = re.findall(r'<tr[^>]*>(.*?)</tr>', content, re.DOTALL)
print(f"Table rows found: {len(rows)}")

# Look for patterns that contain test outcomes
skip_rows = []
for row in rows:
    if 'skipped' in row.lower() or 'SKIP' in row:
        skip_rows.append(row)

print(f"Rows containing 'skip': {len(skip_rows)}")

# Show first few skip rows to understand structure
for i, row in enumerate(skip_rows[:5]):
    clean = re.sub(r'\s+', ' ', row)[:300]
    print(f"\nSkip row {i+1}: {clean}")

# Look for test node IDs in the HTML
# Try different patterns
print("\n=== Node ID extraction attempts ===")

# Pattern 1: tests/service/file.py::Class::method
nodeids_1 = re.findall(r'tests/[a-z_]+/test_[a-z_]+\.py::[A-Za-z_]+::[a-z_\[\]0-9]+', content)
print(f"Pattern 1 (full nodeid): {len(nodeids_1)} found")

# Pattern 2: any test function name in context
nodeids_2 = re.findall(r'test_[a-z_]+(?:\[[^\]]*\])?', content)
print(f"Pattern 2 (test function names): {len(set(nodeids_2))} unique")

# Pattern 3: look for what's near 'skipped' in the HTML
skip_contexts = re.findall(r'.{0,200}(?:skipped|SKIPPED).{0,200}', content, re.IGNORECASE)
print(f"\nContexts around 'skipped': {len(skip_contexts)}")
for ctx in skip_contexts[:3]:
    clean = re.sub(r'\s+', ' ', ctx)[:200]
    print(f"  {clean}")

# Pattern 4: look at the data embedded in script tags
scripts = re.findall(r'<script[^>]*>(.*?)</script>', content, re.DOTALL)
print(f"\nScript blocks: {len(scripts)}")
for i, s in enumerate(scripts):
    if 'skip' in s.lower() or 'test_' in s:
        print(f"\nScript {i+1} (first 500 chars):")
        print(s[:500])
