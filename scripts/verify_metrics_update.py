"""Verification script for the updated coverage_metrics_report.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.coverage_metrics_report import (
    CoverageMetricsReport,
    API_COVERAGE_DATA,
    SPRINT_DATA,
    _FILE_TO_ENDPOINT,
)

# ── 1. API Coverage Summary ───────────────────────────────────────────
print("=== API Coverage Summary ===")
total_delivered = sum(v["delivered"] for v in API_COVERAGE_DATA.values())
total_automated = sum(v["automated"] for v in API_COVERAGE_DATA.values())
total_pending   = sum(v["pending"]   for v in API_COVERAGE_DATA.values())
overall_pct     = round((total_automated / total_delivered) * 100, 1)

for svc, data in API_COVERAGE_DATA.items():
    pct = round((data["automated"] / data["delivered"]) * 100, 1) if data["delivered"] else 0
    delivered  = data["delivered"]
    automated  = data["automated"]
    pending    = data["pending"]
    print(f"  {svc:<22}: delivered={delivered:3d}  automated={automated:3d}  pending={pending:3d}  coverage={pct}%")

print(f"  {'TOTAL':<22}: delivered={total_delivered:3d}  automated={total_automated:3d}  pending={total_pending:3d}  coverage={overall_pct}%")

# ── 2. Sprint 12 APIs ─────────────────────────────────────────────────
print()
print("=== Sprint 12 APIs ===")
for sprint in SPRINT_DATA:
    if sprint["sprint"] == "Sprint 12":
        apis      = sprint["apis"]
        settings  = [a for a in apis if a["service"] == "Settings Service"]
        bulkpro   = [a for a in apis if a["service"] == "BulkPro Service"]
        consol    = [a for a in settings if "consolidation" in a["endpoint"]]
        devices   = [a for a in settings if "devices" in a["endpoint"]]
        flowrack  = [a for a in settings if "carton-flow" in a["endpoint"]]
        glblcfg   = [a for a in settings if "global-config" in a["endpoint"]]
        printers  = [a for a in settings if "printers" in a["endpoint"]]
        print(f"  Total Sprint 12 APIs : {len(apis)}")
        print(f"  Settings Service     : {len(settings)}")
        print(f"    Consolidation APIs : {len(consol)}")
        print(f"    Device Preferences : {len(devices)}")
        print(f"    FlowRack Settings  : {len(flowrack)}")
        print(f"    Global Config Menu : {len(glblcfg)}")
        print(f"    Printers           : {len(printers)}")
        print(f"  BulkPro Workstations : {len(bulkpro)}")

# ── 3. New _FILE_TO_ENDPOINT entries ─────────────────────────────────
print()
print("=== New Sprint 12 file mappings ===")
new_files = [
    "test_get_consolidation_markout_api.py",
    "test_put_consolidation_markout_api.py",
    "test_put_consolidation_shipping_api.py",
    "test_get_flowrack_carton_flow_api.py",
    "test_get_flowrack_carton_flow_zones_api.py",
    "test_put_flowrack_carton_flow_api.py",
    "test_post_device_preference_api.py",
    "test_get_devices_list_api.py",
    "test_get_printer_service_status_api.py",
    "test_get_printers_api.py",
    "test_get_printer_by_id_api.py",
    "test_put_printer_api.py",
    "test_get_global_config_menu_api.py",
]
all_mapped = True
for f in new_files:
    ep = _FILE_TO_ENDPOINT.get(f, "MISSING")
    status = "OK" if ep != "MISSING" else "MISSING"
    if status == "MISSING":
        all_mapped = False
    print(f"  [{status}] {f}")
    print(f"         -> {ep}")

# ── 4. Generate a test report ─────────────────────────────────────────
print()
print("=== Generating test report ===")
CoverageMetricsReport.reset()
CoverageMetricsReport.add_result(
    "tests/settings_service/test_get_order_manager_settings_api.py::TestGetOrderManagerSettingsAPI::test_get_order_manager_settings_returns_200",
    "passed",
    ["api", "get", "smoke", "positive", "validation"],
)
output = "reports/test_metrics_verification.html"
CoverageMetricsReport.generate(output, "smoke")
p = Path(output)
size_kb = p.stat().st_size // 1024
print(f"  Report generated : {output}")
print(f"  File size        : {size_kb} KB")

# ── 5. Section presence check ─────────────────────────────────────────
content = p.read_text(encoding="utf-8")
has_sec7  = 'id="sec7"' in content
has_sec8  = 'id="sec8"' in content
has_sec9  = 'id="sec9"' in content
has_sec10 = 'id="sec10"' in content
has_nav8  = "History" in content and "sec8" in content
has_nav9  = "Coverage Gaps" in content and "sec9" in content
has_nav10 = "Recommendations" in content and "sec10" in content

print()
print("=== Section presence check ===")
print(f"  Section 7 present  : {'PASS' if has_sec7  else 'FAIL'}")
print(f"  Section 8 absent   : {'PASS' if not has_sec8  else 'FAIL - sec8 still in HTML'}")
print(f"  Section 9 absent   : {'PASS' if not has_sec9  else 'FAIL - sec9 still in HTML'}")
print(f"  Section 10 absent  : {'PASS' if not has_sec10 else 'FAIL - sec10 still in HTML'}")
print(f"  Nav History absent : {'PASS' if not has_nav8  else 'FAIL - History nav still present'}")
print(f"  Nav Gaps absent    : {'PASS' if not has_nav9  else 'FAIL - Gaps nav still present'}")
print(f"  Nav Recs absent    : {'PASS' if not has_nav10 else 'FAIL - Recs nav still present'}")

# ── 6. Summary ────────────────────────────────────────────────────────
print()
all_pass = (
    has_sec7
    and not has_sec8
    and not has_sec9
    and not has_sec10
    and not has_nav8
    and not has_nav9
    and not has_nav10
    and all_mapped
)
if all_pass:
    print("=== ALL CHECKS PASSED ===")
    print(f"  Total delivered APIs : {total_delivered}")
    print(f"  Total automated APIs : {total_automated}")
    print(f"  Overall coverage     : {overall_pct}%")
    print(f"  Sections in report   : 1, 2, 3, 3B, 4, 5, 6, 7 (internal 8/9/10 excluded)")
else:
    print("=== SOME CHECKS FAILED - review output above ===")
    sys.exit(1)
