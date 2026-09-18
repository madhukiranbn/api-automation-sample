"""
Run all skip-prone test files with JUnit XML output,
then parse the XML to extract exact skip node IDs and reasons.
"""
import subprocess
import pathlib
import sys
import xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).parents[1]
JUNIT_PATH = BASE / "reports" / "all_skips_junit.xml"

SKIP_PRONE_FILES = [
    "tests/bulkpro_service/test_bulkpro_menus_delete_api.py",
    "tests/bulkpro_service/test_bulkzone_available_get_api.py",
    "tests/bulkpro_service/test_workstation_apps_get_api.py",
    "tests/bulkpro_service/test_bulkpro_params_paged_get_api.py",
    "tests/bulkpro_service/test_bulkpro_params_put_api.py",
    "tests/settings_service/test_deviceSettings_zone_update_all_put_api.py",
    "tests/settings_service/test_deviceSettings_by_id_get_api.py",
    "tests/settings_service/test_deviceSettings_get_api.py",
    "tests/settings_service/test_deviceSettings_post_api.py",
    "tests/settings_service/test_deviceSettings_delete_by_id_api.py",
    "tests/inventory_service/test_admin_inventorymap_crud_api.py",
    "tests/inventory_service/test_admin_inventorymap_mutations_api.py",
    "tests/inventory_service/test_admin_inventorymap_get_api.py",
    "tests/inventory_service/test_admin_itemquantity_api.py",
    "tests/inventory_service/test_admin_item_api.py",
    "tests/inventory_service/test_admin_descriptionbyitem_get_api.py",
    "tests/inventory_service/test_inventory_items_api.py",
    "tests/inventory_service/test_inventory_zones_get_api.py",
    "tests/inventory_service/test_inventory_lookups_crud_api.py",
    "tests/inventory_service/test_inventory_lookup_delete_api.py",
    "tests/inventory_service/test_inventory_lookup_update_api.py",
    "tests/inventory_service/test_layouts_api.py",
    "tests/inventory_service/test_common_searchitem_get_api.py",
    "tests/inventory_service/test_common_lookup_warehouses_get_api.py",
    "tests/inventory_service/test_common_userfieldtypeahead_get_api.py",
    "tests/inventory_service/test_product_images_lifecycle_api.py",
    "tests/employee_service/test_employee_zone_api.py",
    "tests/employee_service/test_permissions_api.py",
    "tests/employee_service/test_picklevel_api.py",
    "tests/event_service/test_get_audit_event_by_id_api.py",
    "tests/event_service/test_get_audit_events_by_correlation_id_api.py",
    "tests/event_service/test_get_audit_filter_typeahead_api.py",
    "tests/event_service/test_query_audit_events_api.py",
    "tests/tenant_service/test_create_tenant_api.py",
    "tests/tenant_service/test_create_tenant_draft_api.py",
    "tests/tenant_service/test_get_tenant_by_request_number_api.py",
    "tests/tenant_service/test_get_tenant_status_api.py",
    "tests/tenant_service/test_update_checklist_api.py",
    "tests/settings_service/test_get_gridview_columns_api.py",
    "tests/settings_service/test_legacy_globalconfig_aliases_api.py",
]

cmd = [
    sys.executable, "-m", "pytest",
    "-m", "api",
    "--tb=no",
    "--no-header",
    "-q",
    f"--junit-xml={JUNIT_PATH}",
] + SKIP_PRONE_FILES

print(f"Running pytest on {len(SKIP_PRONE_FILES)} files...")
print(f"Output: {JUNIT_PATH}")
result = subprocess.run(cmd, cwd=str(BASE), capture_output=False)
print(f"Return code: {result.returncode}")

# Parse XML
if not JUNIT_PATH.exists():
    print("ERROR: JUnit XML not created")
    sys.exit(1)

tree = ET.parse(str(JUNIT_PATH))
root = tree.getroot()

# Find all test suites
skipped_tests = []
passed_count = 0
failed_count = 0

for suite in root.iter("testsuite"):
    for tc in suite.iter("testcase"):
        classname = tc.get("classname", "")
        name = tc.get("name", "")
        # Build node ID
        # classname: tests.service.file.ClassName
        # name: test_function_name
        parts = classname.split(".")
        if len(parts) >= 3:
            # tests/service/file.py::ClassName::test_name
            nodeid = f"{'/'.join(parts[:3])}.py::{'.'.join(parts[3:])}::{name}"
        else:
            nodeid = f"{classname}::{name}"

        skip_elem = tc.find("skipped")
        fail_elem = tc.find("failure")
        error_elem = tc.find("error")

        if skip_elem is not None:
            reason = skip_elem.get("message", "")
            skipped_tests.append((nodeid, reason))
        elif fail_elem is not None:
            failed_count += 1
        elif error_elem is not None:
            failed_count += 1
        else:
            passed_count += 1

# Write results
out_path = BASE / "reports" / "all_skips_parsed.txt"
lines = []
lines.append(f"{'='*70}")
lines.append(f"TOTAL TESTS RUN : {passed_count + failed_count + len(skipped_tests)}")
lines.append(f"PASSED          : {passed_count}")
lines.append(f"FAILED/ERROR    : {failed_count}")
lines.append(f"SKIPPED         : {len(skipped_tests)}")
lines.append(f"{'='*70}")
lines.append("")
lines.append(f"--- ALL {len(skipped_tests)} SKIPPED TESTS ---")
for i, (nodeid, reason) in enumerate(skipped_tests, 1):
    lines.append("")
    lines.append(f"{i:2d}. {nodeid}")
    lines.append(f"    REASON: {reason[:200]}")
lines.append("")
lines.append(f"{'='*70}")
lines.append(f"TOTAL SKIPPED: {len(skipped_tests)}")

out_path.write_text("\n".join(lines), encoding="utf-8")
print(f"\nResults written to: {out_path}")
print(f"Total skipped: {len(skipped_tests)}")
