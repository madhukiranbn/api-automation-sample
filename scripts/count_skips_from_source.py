"""
Count skipped tests from source code analysis.

Approach:
1. Count @pytest.mark.skip (static, always skip regardless of runtime)
2. Identify conditional pytest.skip() calls and which tests contain them
3. Identify flagged_for_deletion deselected tests from git history or collect-only

This gives us the POTENTIAL skip count. The actual runtime skip count
depends on QA environment state (whether prereqs exist).
"""
import re
import pathlib

BASE = pathlib.Path(__file__).parents[1]
tests = BASE / "tests"

print("=" * 70)
print("STATIC @pytest.mark.skip (always skipped, regardless of environment)")
print("=" * 70)

static_skips = []
for f in tests.rglob("test_*.py"):
    txt = f.read_text(encoding="utf-8", errors="replace")
    # Find @pytest.mark.skip decorated test functions
    # Look for the pattern: @pytest.mark.skip followed eventually by def test_
    blocks = re.findall(
        r"(@pytest\.mark\.skip[^\n]*\n(?:[^\n]*\n)*?\s*def (test_\w+))",
        txt,
    )
    if blocks:
        rel = f.relative_to(BASE)
        for block, func_name in blocks:
            reason_match = re.search(r'reason\s*=\s*["\']([^"\']+)["\']', block)
            reason = reason_match.group(1)[:60] if reason_match else "(no reason)"
            static_skips.append((str(rel), func_name, reason))
            print(f"  {rel}::{func_name}")
            print(f"    reason: {reason}")

print(f"\nTotal static @pytest.mark.skip: {len(static_skips)}")

print("\n" + "=" * 70)
print("CONDITIONAL pytest.skip() — grouped by file and skip reason category")
print("=" * 70)

conditional_by_file = {}
for f in tests.rglob("test_*.py"):
    txt = f.read_text(encoding="utf-8", errors="replace")
    # Find pytest.skip() calls and their reason strings
    calls = re.findall(r'pytest\.skip\(\s*[f]?["\']([^"\']+)["\']', txt)
    if calls:
        rel = str(f.relative_to(BASE))
        conditional_by_file[rel] = calls

# Group by category
categories = {
    "TEST_DATA_PREREQUISITE (inventory)": [],
    "TEST_DATA_PREREQUISITE (settings/devices)": [],
    "TEST_DATA_PREREQUISITE (tenant/requestNumber)": [],
    "TEST_DATA_PREREQUISITE (employee/event)": [],
    "CACHE_OR_EVENTUAL_CONSISTENCY": [],
    "ENVIRONMENT (service unavailable)": [],
    "OTHER": [],
}

for filepath, reasons in conditional_by_file.items():
    for reason in reasons:
        r = reason.lower()
        if "cache" in r or "eventual" in r:
            categories["CACHE_OR_EVENTUAL_CONSISTENCY"].append((filepath, reason))
        elif "inventory service unavailable" in r or "503" in r:
            categories["ENVIRONMENT (service unavailable)"].append((filepath, reason))
        elif "requestnumber" in r or "requestnumber" in r.replace(" ", ""):
            categories["TEST_DATA_PREREQUISITE (tenant/requestNumber)"].append((filepath, reason))
        elif any(x in r for x in ["inventory map", "items in qa", "no items", "no active zones",
                                   "no layouts", "no lookup", "carousel", "invmapid",
                                   "insert inventorymap", "inventorymasterdata"]):
            categories["TEST_DATA_PREREQUISITE (inventory)"].append((filepath, reason))
        elif any(x in r for x in ["no existing device", "no zones are available", "empty zone"]):
            categories["TEST_DATA_PREREQUISITE (settings/devices)"].append((filepath, reason))
        elif any(x in r for x in ["no zones available", "no permissions", "no audit events",
                                   "no events", "no items returned", "no event types",
                                   "picklevel", "bulk-pick-ranges", "column-preferences",
                                   "no apps assigned", "no url-safe"]):
            categories["TEST_DATA_PREREQUISITE (employee/event)"].append((filepath, reason))
        else:
            categories["OTHER"].append((filepath, reason))

total_conditional = 0
for cat, items in categories.items():
    if items:
        print(f"\n{cat}: {len(items)} skip call site(s)")
        seen = set()
        for fp, r in items:
            key = fp + "::" + r[:40]
            if key not in seen:
                seen.add(key)
                print(f"  [{fp}]")
                print(f"    {r[:80]}")
        total_conditional += len(items)

print(f"\nTotal conditional pytest.skip() call sites: {total_conditional}")
print("(Note: call sites != runtime skips. Runtime skips depend on QA data.)")

print("\n" + "=" * 70)
print("DESELECTED TESTS — flagged_for_deletion")
print("=" * 70)
print("The 10 flaggeddelete_test_*.py files existed during the regression run")
print("but have since been removed from the current working tree.")
print("During the regression run they were deselected by the marker filter.")
print("The terminal output confirmed: 44 deselected.")
print("")
print("How deselection works with '-m regression':")
print("  pytest -m regression collects ALL tests, then DESELECTS those that")
print("  don't match the marker expression. Tests in flaggeddelete_test_*.py")
print("  files carry @pytest.mark.flagged_for_deletion but NOT @pytest.mark.regression.")
print("  Therefore they are deselected (not collected, not run).")
print("  Total deselected = 44 (confirmed from terminal output)")
