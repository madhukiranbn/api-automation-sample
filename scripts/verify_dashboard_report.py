"""
Standalone script to verify the enterprise dashboard report generates correctly.
Run from the project root:
    python scripts/verify_dashboard_report.py
"""
import os
import sys
import time
from pathlib import Path

# Ensure project root is on path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.coverage_metrics_report import CoverageMetricsReport

# ── Simulate a test session ───────────────────────────────────────────────
CoverageMetricsReport.reset()
CoverageMetricsReport.set_session_start()

mock_tests = [
    (
        "tests/order_service/test_order_filters_smoke.py"
        "::TestOrderFiltersSmokeAPI::test_get_orders_returns_200",
        "passed", ["api", "get", "smoke"],
    ),
    (
        "tests/order_service/test_order_filters_smoke.py"
        "::TestOrderFiltersSmokeAPI::test_get_orders_response_structure",
        "passed", ["api", "get", "regression"],
    ),
    (
        "tests/order_service/test_order_filters_regression.py"
        "::TestOrderFiltersRegressionAPI::test_get_orders_with_invalid_filter_returns_400",
        "passed", ["api", "get", "regression"],
    ),
    (
        "tests/order_service/test_order_filters_regression.py"
        "::TestOrderFiltersRegressionAPI::test_get_orders_without_auth_returns_401",
        "passed", ["api", "get", "regression", "security"],
    ),
    (
        "tests/settings_service/test_device_configuration_api.py"
        "::TestCreateDeviceConfigurationAPI::test_create_device_configuration_returns_success",
        "passed", ["api", "post", "smoke"],
    ),
    (
        "tests/settings_service/test_device_configuration_api.py"
        "::TestCreateDeviceConfigurationAPI::test_create_device_with_missing_model_id_returns_error",
        "failed", ["api", "post", "regression"],
    ),
    (
        "tests/settings_service/test_device_configuration_api.py"
        "::TestCreateDeviceConfigurationAPI::test_create_device_without_auth_returns_401",
        "passed", ["api", "post", "regression", "security"],
    ),
    (
        "tests/settings_service/test_get_device_information_api.py"
        "::TestGetDeviceInformationAPI::test_get_device_information_returns_200",
        "passed", ["api", "get", "smoke"],
    ),
    (
        "tests/settings_service/test_get_device_information_api.py"
        "::TestGetDeviceInformationAPI::test_get_device_information_response_structure",
        "passed", ["api", "get", "regression"],
    ),
    (
        "tests/bulkpro_service/test_get_bulkpro_app_api.py"
        "::TestGetBulkProAppAPI::test_get_bulkpro_app_returns_200",
        "passed", ["api", "get", "smoke"],
    ),
    (
        "tests/bulkpro_service/test_get_bulkpro_app_api.py"
        "::TestGetBulkProAppAPI::test_get_bulkpro_app_response_structure",
        "passed", ["api", "get", "regression"],
    ),
    (
        "tests/auth/test_login_api.py"
        "::TestLoginAPI::test_login_returns_token",
        "passed", ["api", "post", "smoke"],
    ),
]

for nodeid, outcome, markers in mock_tests:
    CoverageMetricsReport.add_result(
        nodeid=nodeid, outcome=outcome, markers=markers
    )

time.sleep(0.05)
CoverageMetricsReport.set_session_end()

# ── Generate report ───────────────────────────────────────────────────────
os.makedirs("reports", exist_ok=True)
out = "reports/test_dashboard_preview.html"
CoverageMetricsReport.generate(out, exec_type="smoke")
print(f"Report generated: {out}")

# ── Verify file ───────────────────────────────────────────────────────────
size    = Path(out).stat().st_size
content = Path(out).read_text(encoding="utf-8")
print(f"File size: {size:,} bytes  ({size // 1024} KB)")

sections = [
    ("sec1",  "Section 1 — Execution Summary"),
    ("sec2",  "Section 2 — Automation Coverage Summary"),
    ("sec3",  "Section 3 — Service-wise API Coverage"),
    ("sec4",  "Section 4 — Endpoint Coverage"),
    ("sec5",  "Section 5 — Scenario Coverage"),
    ("sec6",  "Section 6 — HTTP Method Coverage"),
    ("sec7",  "Section 7 — Definition of Done"),
    ("sec8",  "Section 8 — Execution History"),
    ("sec9",  "Section 9 — Coverage Gap Analysis"),
    ("sec10", "Section 10 — Recommendations"),
]

all_ok = True
for sid, label in sections:
    present = (sid + "-body") in content
    status  = "OK" if present else "MISSING"
    marker  = "✓" if present else "✗"
    print(f"  {marker}  {label}: {status}")
    if not present:
        all_ok = False

# Verify key structural elements
checks = [
    ("Sticky nav bar",          "top-nav" in content),
    ("Collapsible sections",    "toggleSection" in content),
    ("Progress bars",           "_progress_bar" not in content and "border-radius:4px" in content),
    ("SVG donut chart",         "<svg viewBox" in content),
    ("Coverage gap analysis",   "Coverage Gap" in content),
    ("Recommendations section", "Top 5 APIs" in content),
    ("Execution history",       "execution_history.json" in content),
    ("DoD checklist",           "Definition of Done" in content),
    ("Endpoint registry rows",  "/api/settings/devices" in content),
    ("BulkPro endpoints",       "bulkpro" in content.lower()),
]

print()
for label, check in checks:
    status = "OK" if check else "MISSING"
    marker = "✓" if check else "✗"
    print(f"  {marker}  {label}: {status}")
    if not check:
        all_ok = False

print()
if all_ok:
    print("ALL CHECKS PASSED — Dashboard report is fully functional.")
else:
    print("SOME CHECKS FAILED — Review output above.")
    sys.exit(1)
