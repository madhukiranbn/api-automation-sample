"""
Get exact skipped test node IDs by running pytest programmatically
and capturing skip outcomes without log noise.

Runs only the files known to have conditional pytest.skip() calls.
Uses pytest plugin API to capture results cleanly.
"""
import sys
import pathlib
import pytest

BASE = pathlib.Path(__file__).parents[1]
sys.path.insert(0, str(BASE))


class SkipCollector:
    """pytest plugin that captures skipped test outcomes."""

    def __init__(self):
        self.skipped = []   # list of (nodeid, reason)
        self.passed = []
        self.failed = []
        self.errors = []

    def pytest_runtest_logreport(self, report):
        if report.when != "call":
            # Also capture setup-phase skips (from fixtures)
            if report.when == "setup" and report.skipped:
                reason = ""
                if hasattr(report, "wasxfail"):
                    return
                longrepr = report.longrepr
                if isinstance(longrepr, tuple):
                    reason = str(longrepr[2]) if len(longrepr) > 2 else ""
                else:
                    reason = str(longrepr)
                # Clean up reason
                reason = reason.replace("Skipped: ", "").strip()
                self.skipped.append((report.nodeid, reason))
            return

        if report.skipped:
            if hasattr(report, "wasxfail"):
                return  # xfail — not a skip
            reason = ""
            longrepr = report.longrepr
            if isinstance(longrepr, tuple):
                reason = str(longrepr[2]) if len(longrepr) > 2 else ""
            else:
                reason = str(longrepr)
            reason = reason.replace("Skipped: ", "").strip()
            self.skipped.append((report.nodeid, reason))
        elif report.passed:
            self.passed.append(report.nodeid)
        elif report.failed:
            self.failed.append(report.nodeid)

    def pytest_runtest_makereport(self, item, call):
        pass


# Files known to have conditional pytest.skip() calls
SKIP_PRONE_FILES = [
    # BulkPro
    "tests/bulkpro_service/test_bulkpro_menus_delete_api.py",
    "tests/bulkpro_service/test_bulkzone_available_get_api.py",
    "tests/bulkpro_service/test_workstation_apps_get_api.py",
    "tests/bulkpro_service/test_bulkpro_params_paged_get_api.py",
    "tests/bulkpro_service/test_bulkpro_params_put_api.py",
    # Settings / Devices
    "tests/settings_service/test_deviceSettings_zone_update_all_put_api.py",
    "tests/settings_service/test_deviceSettings_by_id_get_api.py",
    "tests/settings_service/test_deviceSettings_get_api.py",
    "tests/settings_service/test_deviceSettings_post_api.py",
    "tests/settings_service/test_deviceSettings_delete_by_id_api.py",
    # Inventory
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
    # Employee / Event
    "tests/employee_service/test_employee_zone_api.py",
    "tests/employee_service/test_permissions_api.py",
    "tests/employee_service/test_picklevel_api.py",
    "tests/event_service/test_get_audit_event_by_id_api.py",
    "tests/event_service/test_get_audit_events_by_correlation_id_api.py",
    "tests/event_service/test_get_audit_filter_typeahead_api.py",
    "tests/event_service/test_query_audit_events_api.py",
    # Tenant
    "tests/tenant_service/test_create_tenant_api.py",
    "tests/tenant_service/test_create_tenant_draft_api.py",
    "tests/tenant_service/test_get_tenant_by_request_number_api.py",
    "tests/tenant_service/test_get_tenant_status_api.py",
    "tests/tenant_service/test_update_checklist_api.py",
    # Settings misc
    "tests/settings_service/test_get_gridview_columns_api.py",
    "tests/settings_service/test_legacy_globalconfig_aliases_api.py",
]


def main():
    collector = SkipCollector()

    # Build args: -m api, --tb=no, suppress log output
    args = [
        "-m", "api",
        "--tb=no",
        "--no-header",
        "--log-level=CRITICAL",
        "-q",
    ] + SKIP_PRONE_FILES

    # Run pytest with our plugin — output goes to terminal (ignored)
    try:
        ret = pytest.main(args, plugins=[collector])
    except SystemExit as e:
        ret = e.code

    # Write results to file directly
    out_path = BASE / "reports" / "exact_skips_result.txt"
    lines = []
    lines.append(f"{'='*70}")
    lines.append(f"SKIPPED TESTS: {len(collector.skipped)}")
    lines.append(f"PASSED:  {len(collector.passed)}")
    lines.append(f"FAILED:  {len(collector.failed)}")
    lines.append(f"ERRORS:  {len(collector.errors)}")
    lines.append(f"{'='*70}")
    lines.append(f"")
    lines.append(f"--- ALL {len(collector.skipped)} SKIPPED TESTS ---")
    for i, (nodeid, reason) in enumerate(collector.skipped, 1):
        lines.append(f"")
        lines.append(f"{i:2d}. {nodeid}")
        lines.append(f"    REASON: {reason[:150]}")
    lines.append(f"")
    lines.append(f"{'='*70}")
    lines.append(f"TOTAL SKIPPED: {len(collector.skipped)}")

    out_path.write_text("\n".join(lines), encoding="utf-8")
    sys.stderr.write(f"\n\nResults written to: {out_path}\n")
    sys.stderr.write(f"Total skipped: {len(collector.skipped)}\n")


if __name__ == "__main__":
    main()
