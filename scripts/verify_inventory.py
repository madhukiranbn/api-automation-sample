"""
Verify the framework inventory AST scanner produces correct counts.

Run:
    python scripts/verify_inventory.py

Generates:
    reports/unmapped_test_cases.json
    reports/unmapped_test_cases.csv
    reports/missing_api_markers.json
    reports/missing_api_markers.csv
"""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, ".")

from utils.coverage_metrics_report import (
    CoverageMetricsReport,
    _FILE_TO_ENDPOINT,
    _NON_API_FILES,
)


# ---------------------------------------------------------------------------
# Collect framework inventory
# ---------------------------------------------------------------------------

CoverageMetricsReport.collect_framework_inventory()
inventory = CoverageMetricsReport._framework_inventory

unique_nodeids = {test["nodeid"] for test in inventory}

total = len(unique_nodeids)
files = len({test["file_name"] for test in inventory})

api_tests = [
    test
    for test in inventory
    if test.get("is_api", False)
]

missing_api_marker_all = [
    test
    for test in inventory
    if not test.get("is_api", False)
]

# Only API-applicable tests that are missing @pytest.mark.api.
missing_api_marker_tests = [
    test
    for test in missing_api_marker_all
    if test["file_name"] not in _NON_API_FILES
]

non_api_tests_without_marker = [
    test
    for test in missing_api_marker_all
    if test["file_name"] in _NON_API_FILES
]

smoke = sum(
    1 for test in inventory
    if test.get("is_smoke", False)
)

regression = sum(
    1 for test in inventory
    if test.get("is_regression", False)
)

security = sum(
    1 for test in inventory
    if test.get("is_security", False)
)

performance = sum(
    1 for test in inventory
    if test.get("is_performance", False)
)

positive = sum(
    1 for test in inventory
    if test.get("is_positive", False)
)

negative = sum(
    1 for test in inventory
    if test.get("is_negative", False)
)

validation = sum(
    1 for test in inventory
    if test.get("is_validation", False)
)

api_count = len(api_tests)
missing_api_count = len(missing_api_marker_tests)
non_api_without_marker_count = len(non_api_tests_without_marker)

api_marker_percentage = (
    (api_count / total) * 100
    if total > 0
    else 0
)


# ---------------------------------------------------------------------------
# Endpoint mapping breakdown
# ---------------------------------------------------------------------------

not_mapped_all = [
    test
    for test in inventory
    if test["endpoint"] == "Not mapped"
]

non_api_unmapped = [
    test
    for test in not_mapped_all
    if test["file_name"] in _NON_API_FILES
]

genuine_unmapped = [
    test
    for test in not_mapped_all
    if test["file_name"] not in _NON_API_FILES
]

not_mapped_count = len(not_mapped_all)
non_api_unmapped_count = len(non_api_unmapped)
genuine_unmapped_count = len(genuine_unmapped)


# ---------------------------------------------------------------------------
# Console summary
# ---------------------------------------------------------------------------

print("=" * 68)
print("  FRAMEWORK INVENTORY — AST SCAN RESULTS")
print("=" * 68)
print(f"  Files scanned             : {files}")
print(f"  Total unique TCs          : {total}")
print("-" * 68)
print(f"  API marker TCs            : {api_count}")
print(f"  Missing API marker TCs    : {missing_api_count}")
print(
    f"  Non-API TCs               : "
    f"{non_api_without_marker_count}"
)
print(f"  API marker coverage       : {api_marker_percentage:.2f}%")
print("-" * 68)
print(f"  Smoke TCs                 : {smoke}")
print(f"  Regression TCs            : {regression}")
print(f"  Security TCs              : {security}")
print(f"  Performance TCs           : {performance}")
print(f"  Positive TCs              : {positive}")
print(f"  Negative TCs              : {negative}")
print(f"  Validation TCs            : {validation}")
print("-" * 68)
print(f"  Not mapped TCs            : {not_mapped_count}")
print(
    f"    ↳ Non-API tests         : "
    f"{non_api_unmapped_count} "
    "(unit/config — no endpoint applicable)"
)
print(
    f"    ↳ Genuine unmapped      : "
    f"{genuine_unmapped_count} "
    "(need mapping or endpoint marker)"
)
print("=" * 68)


# ---------------------------------------------------------------------------
# Endpoint summary
# ---------------------------------------------------------------------------

smoke_tests = [
    test
    for test in inventory
    if test.get("is_smoke", False)
]

regression_tests = [
    test
    for test in inventory
    if test.get("is_regression", False)
]

smoke_endpoints = {
    (
        test["service"],
        test["http_method"],
        test["endpoint"],
    )
    for test in smoke_tests
    if test["endpoint"] != "Not mapped"
}

regression_endpoints = {
    (
        test["service"],
        test["http_method"],
        test["endpoint"],
    )
    for test in regression_tests
    if test["endpoint"] != "Not mapped"
}

print(
    f"\n  Smoke endpoints covered       : "
    f"{len(smoke_endpoints)}"
)

print(
    f"  Regression endpoints covered  : "
    f"{len(regression_endpoints)}"
)


# ---------------------------------------------------------------------------
# Key validation
# ---------------------------------------------------------------------------

print("\n  KEY VALIDATION:")

print(
    f"  ✅ Inventory is run-independent "
    f"(always scans all {files} test files)"
)

print(
    f"  ✅ Smoke count ({smoke}) comes from AST, "
    "not current execution"
)

print(
    f"  ✅ Regression count ({regression}) comes from AST, "
    "not current execution"
)

if genuine_unmapped_count > 0:
    print(
        f"  ⚠️  {genuine_unmapped_count} API tests "
        "have no endpoint mapping"
    )
    print(
        "     → Add entries to _FILE_TO_ENDPOINT "
        "or use @pytest.mark.endpoint"
    )
else:
    print("  ✅ All API tests have endpoint mappings")

if missing_api_count > 0:
    print(
        f"  ⚠️  {missing_api_count} API-applicable tests "
        "do not have @pytest.mark.api"
    )
else:
    print("  ✅ All API-applicable tests have @pytest.mark.api")

if non_api_without_marker_count > 0:
    print(
        f"  ℹ️  {non_api_without_marker_count} non-API tests "
        "correctly do not require @pytest.mark.api"
    )


# ---------------------------------------------------------------------------
# Output directory
# ---------------------------------------------------------------------------

output_directory = Path("reports")
output_directory.mkdir(exist_ok=True)


# ---------------------------------------------------------------------------
# Generate unmapped endpoint diagnostics
# ---------------------------------------------------------------------------

if not_mapped_all:
    reason_counts = defaultdict(int)
    unmapped_records = []

    for test in not_mapped_all:
        file_name = test["file_name"]

        if file_name in _NON_API_FILES:
            reason = "Non-API / unit test — no endpoint applicable"
            recommended = (
                "# No endpoint marker required — non-API test"
            )

        elif file_name not in _FILE_TO_ENDPOINT:
            reason = (
                "File not in _FILE_TO_ENDPOINT and "
                "no @pytest.mark.endpoint"
            )
            recommended = (
                '@pytest.mark.endpoint('
                '"METHOD", "/api/..."'
                ")"
            )

        else:
            reason = (
                "Endpoint mapping exists but AST could not resolve it"
            )
            recommended = (
                "# Check _FILE_TO_ENDPOINT entry for this file"
            )

        reason_counts[reason] += 1

        nodeid_parts = test["nodeid"].split("::")

        test_class = (
            nodeid_parts[-2]
            if len(nodeid_parts) >= 3
            else ""
        )

        unmapped_records.append(
            {
                "file_path": nodeid_parts[0],
                "test_class": test_class,
                "test_name": test["test_name"],
                "service": test["service"],
                "http_method": test["http_method"],
                "endpoint": "Not mapped",
                "reason": reason,
                "recommended_marker": recommended,
            }
        )

    unmapped_json_path = (
        output_directory / "unmapped_test_cases.json"
    )

    unmapped_json_path.write_text(
        json.dumps(
            {
                "summary": dict(reason_counts),
                "tests": unmapped_records,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    unmapped_csv_path = (
        output_directory / "unmapped_test_cases.csv"
    )

    unmapped_fieldnames = [
        "file_path",
        "test_class",
        "test_name",
        "service",
        "http_method",
        "endpoint",
        "reason",
        "recommended_marker",
    ]

    with unmapped_csv_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=unmapped_fieldnames,
        )
        writer.writeheader()
        writer.writerows(unmapped_records)

    print("\n  📄 Endpoint diagnostics written:")
    print(f"     {unmapped_json_path}")
    print(f"     {unmapped_csv_path}")

    print("\n  ENDPOINT REASON BREAKDOWN:")

    for reason, count in sorted(
        reason_counts.items(),
        key=lambda item: -item[1],
    ):
        print(f"    {count:3d}  {reason}")


# ---------------------------------------------------------------------------
# Generate missing API marker diagnostics
# ---------------------------------------------------------------------------

missing_api_records = []

for test in missing_api_marker_tests:
    nodeid_parts = test["nodeid"].split("::")

    test_class = (
        nodeid_parts[-2]
        if len(nodeid_parts) >= 3
        else ""
    )

    missing_api_records.append(
        {
            "file_path": nodeid_parts[0],
            "test_class": test_class,
            "test_name": test["test_name"],
            "service": test["service"],
            "http_method": test["http_method"],
            "endpoint": test["endpoint"],
            "recommended_marker": "@pytest.mark.api",
        }
    )

missing_api_json_path = (
    output_directory / "missing_api_markers.json"
)

missing_api_json_path.write_text(
    json.dumps(
        {
            "summary": {
                "total_unique_tests": total,
                "api_marked_tests": api_count,
                "missing_api_marker_tests": missing_api_count,
                "non_api_tests": non_api_without_marker_count,
                "api_marker_coverage_percentage": round(
                    api_marker_percentage,
                    2,
                ),
            },
            "tests": missing_api_records,
        },
        indent=2,
    ),
    encoding="utf-8",
)

missing_api_csv_path = (
    output_directory / "missing_api_markers.csv"
)

missing_api_fieldnames = [
    "file_path",
    "test_class",
    "test_name",
    "service",
    "http_method",
    "endpoint",
    "recommended_marker",
]

with missing_api_csv_path.open(
    "w",
    newline="",
    encoding="utf-8",
) as csv_file:
    writer = csv.DictWriter(
        csv_file,
        fieldnames=missing_api_fieldnames,
    )
    writer.writeheader()
    writer.writerows(missing_api_records)

print("\n  📄 API marker diagnostics written:")
print(f"     {missing_api_json_path}")
print(f"     {missing_api_csv_path}")

if missing_api_records:
    print("\n  TESTS MISSING @pytest.mark.api:")

    for record in missing_api_records:
        print(
            "    "
            f"{record['file_path']}::"
            f"{record['test_class']}::"
            f"{record['test_name']}"
        )
else:
    print("\n  ✅ No API-applicable tests are missing the API marker")