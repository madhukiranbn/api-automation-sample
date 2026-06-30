"""
Generate PickPro 2.0 API Automation Coverage Report as a Word document.
Output: docs/pickpro_api_automation_coverage_report.docx
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from datetime import datetime
from pathlib import Path

# -----------------------------------------------------------------------
# Data
# -----------------------------------------------------------------------

GENERATED_DATE = datetime.now().strftime("%d %B %Y")

ORDER_ENDPOINTS = [
    # (method, endpoint, status, test_file, test_data_file, notes)
    ("GET",    "/api/orders",                                     "Automated", "test_get_orders_filter_api.py",              "get_orders_test_data.py",            ""),
    ("POST",   "/api/orders",                                     "Automated", "test_create_order_api.py",                   "create_order_test_data.py",          ""),
    ("GET",    "/api/orders/{id}",                                "Automated", "test_get_order_by_id_api.py",                "create_order_test_data.py",          ""),
    ("PUT",    "/api/orders/{id}",                                "Automated", "test_update_order_api.py",                   "create_order_test_data.py",          ""),
    ("DELETE", "/api/orders/{id}",                                "Automated", "test_delete_order_api.py",                   "create_order_test_data.py",          ""),
    ("GET",    "/api/orders/{id}/history",                        "Automated", "test_get_order_history_api.py",              "create_order_test_data.py",          ""),
    ("PUT",    "/api/orders/{id}/status",                         "Automated", "test_update_order_status_api.py",            "create_order_test_data.py",          ""),
    ("GET",    "/api/orders/{orderId}/lines",                     "Automated", "test_get_order_lines_by_order_id_api.py",    "add_order_line_test_data.py",        ""),
    ("POST",   "/api/orders/{orderId}/lines",                     "Automated", "test_add_order_line_api.py",                 "add_order_line_test_data.py",        ""),
    ("DELETE", "/api/orders/{orderId}/lines/{lineId}",            "Automated", "test_delete_order_line_api.py",              "update_order_line_test_data.py",     ""),
    ("PUT",    "/api/orders/{orderId}/lines/{lineId}",            "Automated", "test_update_order_line_api.py",              "update_order_line_test_data.py",     ""),
    ("PUT",    "/api/orders/{orderId}/lines/{lineId}/status",     "Automated", "test_update_order_line_status_api.py",       "update_order_line_test_data.py",     ""),
    ("POST",   "/api/orders/{orderId}/lines/bulk",                "Automated", "test_bulk_order_lines_api.py",               "bulk_order_lines_test_data.py",      ""),
    ("DELETE", "/api/orders/{orderId}/lines/bulk",                "Automated", "test_bulk_delete_order_lines_api.py",        "bulk_order_lines_test_data.py",      ""),
    ("PUT",    "/api/orders/{orderId}/lines/bulk",                "Needs Review", "—",                                       "bulk_order_lines_test_data.py",      "Test data exists; no dedicated test file"),
    ("PUT",    "/api/orders/bulk-release",                        "Automated", "test_bulk_release_order_api.py",             "create_order_test_data.py",          ""),
    ("DELETE", "/api/orders/bulk-delete",                         "Pending",   "—",                                          "—",                                  ""),
    ("GET",    "/api/orders/by-number/{orderNumber}",             "Automated", "test_get_order_by_number_api.py",            "create_order_test_data.py",          ""),
    ("POST",   "/api/orders/release",                             "Automated", "test_release_order_api.py",                  "create_order_test_data.py",          ""),
    ("GET",    "/api/orderlines",                                  "Automated", "test_get_orderlines_api.py",                 "get_orders_test_data.py",            ""),
    ("GET",    "/api/v2/orders",                                   "Automated", "test_order_filters_smoke.py, test_order_filters_regression.py", "orders_filter_test_data.py", "v2 filter API"),
    ("GET",    "/api/lookups/order-line-statuses",                "Pending",   "—",                                          "—",                                  "Reference lookup"),
    ("GET",    "/api/lookups/order-sources",                      "Pending",   "—",                                          "—",                                  "Reference lookup"),
    ("GET",    "/api/lookups/order-states",                       "Pending",   "—",                                          "—",                                  "Reference lookup"),
    ("GET",    "/api/lookups/order-types",                        "Pending",   "—",                                          "—",                                  "Reference lookup"),
    ("GET",    "/api/lookups/wave-statuses",                      "Pending",   "—",                                          "—",                                  "Reference lookup"),
]

SETTINGS_ENDPOINTS = [
    ("GET",    "/api/settings/devices",                                    "Automated", "test_get_devices_api.py",                          "device_configuration_test_data.py",    ""),
    ("POST",   "/api/settings/devices",                                    "Automated", "test_device_configuration_api.py",                 "device_configuration_test_data.py",    ""),
    ("GET",    "/api/settings/devices/information",                        "Automated", "test_get_device_information_api.py",               "device_configuration_test_data.py",    ""),
    ("PUT",    "/api/settings/devices/zone-update-all",                    "Automated", "test_put_zone_update_all_api.py",                  "device_configuration_test_data.py",    ""),
    ("DELETE", "/api/settings/devices/{id}",                               "Automated", "test_delete_device_configuration_api.py",          "device_configuration_test_data.py",    ""),
    ("GET",    "/api/settings/induction",                                  "Automated", "test_get_induction_settings_api.py",               "induction_settings_test_data.py",      ""),
    ("PUT",    "/api/settings/induction/auto-print-putaway",               "Automated", "test_put_induction_auto_print_putaway_api.py",     "induction_settings_test_data.py",      ""),
    ("PUT",    "/api/settings/induction/misc",                             "Automated", "test_put_induction_misc_api.py",                   "induction_settings_test_data.py",      ""),
    ("PUT",    "/api/settings/induction/pick",                             "Automated", "test_put_induction_pick_api.py",                   "induction_settings_test_data.py",      ""),
    ("PUT",    "/api/settings/induction/pick-tote-induction",              "Automated", "test_put_induction_pick_tote_induction_api.py",    "induction_settings_test_data.py",      ""),
    ("PUT",    "/api/settings/induction/print",                            "Automated", "test_put_induction_print_api.py",                  "induction_settings_test_data.py",      ""),
    ("PUT",    "/api/settings/induction/putaway",                          "Automated", "test_put_induction_putaway_api.py",                "induction_settings_test_data.py",      ""),
    ("PUT",    "/api/settings/induction/reel-tracking",                    "Automated", "test_put_induction_reel_tracking_api.py",          "induction_settings_test_data.py",      ""),
    ("PUT",    "/api/settings/induction/system",                           "Automated", "test_put_induction_system_api.py",                 "induction_settings_test_data.py",      ""),
    ("DELETE", "/api/settings/lookup/entry/{id}",                          "Automated", "test_delete_lookup_entry_api.py",                  "lookup_entry_test_data.py",            ""),
    ("GET",    "/api/settings/lookup/entry/{listKey}",                     "Automated", "test_get_lookup_entry_api.py",                     "lookup_entry_test_data.py",            ""),
    ("POST",   "/api/settings/lookup/entry/{listKey}",                     "Automated", "test_post_lookup_entry_api.py",                    "lookup_entry_test_data.py",            ""),
    ("PUT",    "/api/settings/lookup/entry/{listKey}/{id}",                "Automated", "test_put_lookup_entry_api.py",                     "lookup_entry_test_data.py",            ""),
    ("DELETE", "/api/settings/lookup/{id}",                                "Automated", "test_delete_lookup_api.py",                        "lookup_test_data.py",                  ""),
    ("GET",    "/api/settings/lookup/{listName}",                          "Automated", "test_get_lookup_api.py",                           "lookup_test_data.py",                  ""),
    ("POST",   "/api/settings/lookup/{listName}",                          "Automated", "test_post_lookup_api.py",                          "lookup_test_data.py",                  ""),
    ("PUT",    "/api/settings/lookup/{listName}/{id}",                     "Automated", "test_put_lookup_api.py",                           "lookup_test_data.py",                  ""),
    ("GET",    "/api/settings/order-manager",                              "Automated", "test_get_order_manager_settings_api.py",           "order_manager_settings_test_data.py",  ""),
    ("PUT",    "/api/settings/order-manager",                              "Automated", "test_put_order_manager_settings_api.py",           "order_manager_settings_test_data.py",  ""),
    ("GET",    "/api/settings/system/company-info",                        "Automated", "test_get_system_company_info_api.py",              "system_company_info_test_data.py",     ""),
    ("PUT",    "/api/settings/system/company-info",                        "Automated", "test_system_company_info_api.py",                  "system_company_info_test_data.py",     ""),
    ("GET",    "/api/settings/system/pod-setup",                           "Automated", "test_get_pod_setup_api.py",                        "pod_setup_test_data.py",               ""),
    ("PATCH",  "/api/settings/system/pod-setup",                           "Automated", "test_patch_pod_setup_api.py",                      "pod_setup_test_data.py",               ""),
    ("PUT",    "/api/settings/system/pod-setup",                           "Automated", "test_put_pod_setup_api.py",                        "pod_setup_test_data.py",               ""),
    ("GET",    "/api/settings/system/system-logic-settings",               "Automated", "test_get_system_logic_settings_api.py",            "system_logic_settings_test_data.py",   ""),
    ("PUT",    "/api/settings/system/system-logic-settings",               "Automated", "test_system_logic_settings_api.py",                "system_logic_settings_test_data.py",   ""),
    ("PUT",    "/api/settings/workstations",                               "Automated", "test_workstation_preferences_api.py",              "workstation_preferences_test_data.py", ""),
    ("GET",    "/api/settings/workstations/setup",                         "Automated", "test_workstation_setup_api.py",                    "workstation_preferences_test_data.py", ""),
    ("PUT",    "/api/settings/workstations/tote-management",               "Automated", "test_tote_management_api.py",                      "tote_management_test_data.py",         ""),
    ("PUT",    "/api/settings/workstations/location-assignment",           "Automated", "test_location_assignment_api.py",                  "location_assignment_test_data.py",     ""),
    ("GET",    "/api/workstations",                                        "Automated", "test_get_workstations_api.py",                     "workstation_test_data.py",             ""),
    ("POST",   "/api/workstations",                                        "Automated", "test_post_workstation_api.py",                     "workstation_test_data.py",             ""),
    ("DELETE", "/api/workstations/{id}",                                   "Automated", "test_delete_workstation_api.py",                   "workstation_test_data.py",             ""),
    ("PUT",    "/api/workstations/{id}",                                   "Automated", "test_put_workstation_api.py",                      "workstation_test_data.py",             ""),
    # Pending
    ("GET",    "/api/settings/system/field-name-mapping",                  "Pending",   "—", "—", ""),
    ("PUT",    "/api/settings/system/field-name-mapping",                  "Pending",   "—", "—", ""),
    ("PUT",    "/api/settings/system/field-name-mapping/reset-to-default", "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/system/order-sort-options",                  "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/consolidation",                              "Pending",   "—", "—", ""),
    ("PUT",    "/api/settings/consolidation",                              "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/consolidation/markout",                      "Pending",   "—", "—", ""),
    ("PUT",    "/api/settings/consolidation/markout",                      "Pending",   "—", "—", ""),
    ("PUT",    "/api/settings/consolidation/shipping",                     "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/printers",                                   "Pending",   "—", "—", ""),
    ("POST",   "/api/settings/printers",                                   "Pending",   "—", "—", ""),
    ("DELETE", "/api/settings/printers/{id}",                              "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/printers/{id}",                              "Pending",   "—", "—", ""),
    ("PUT",    "/api/settings/printers/{id}",                              "Pending",   "—", "—", ""),
    ("POST",   "/api/settings/printers/service/restart",                   "Pending",   "—", "—", "Printer service control"),
    ("POST",   "/api/settings/printers/service/start",                     "Pending",   "—", "—", "Printer service control"),
    ("GET",    "/api/settings/printers/service/status",                    "Pending",   "—", "—", "Printer service control"),
    ("POST",   "/api/settings/printers/service/stop",                      "Pending",   "—", "—", "Printer service control"),
    ("GET",    "/api/settings/params",                                     "Pending",   "—", "—", ""),
    ("DELETE", "/api/settings/params",                                     "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/params/paged",                               "Pending",   "—", "—", ""),
    ("DELETE", "/api/settings/params/{id}",                                "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/params/{paramName}",                         "Pending",   "—", "—", ""),
    ("POST",   "/api/settings/params/{paramName}",                         "Pending",   "—", "—", ""),
    ("PUT",    "/api/settings/params/{paramName}",                         "Pending",   "—", "—", ""),
    ("PATCH",  "/api/settings/params/{paramName}/value",                   "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/audit",                                      "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/bulkpro/App",                                "Pending",   "—", "—", "BulkPro module"),
    ("DELETE", "/api/settings/bulkpro/App/{id}",                          "Pending",   "—", "—", "BulkPro module"),
    ("PUT",    "/api/settings/bulkpro/App/{id}",                          "Pending",   "—", "—", "BulkPro module"),
    ("GET",    "/api/settings/bulkpro/config/menus",                       "Pending",   "—", "—", "BulkPro module"),
    ("DELETE", "/api/settings/bulkpro/config/menus/{menuName}",           "Pending",   "—", "—", "BulkPro module"),
    ("PUT",    "/api/settings/bulkpro/config/menus/{menuName}",           "Pending",   "—", "—", "BulkPro module"),
    ("DELETE", "/api/settings/workstations/bulk-zone",                    "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/workstations/bulk-zone",                    "Pending",   "—", "—", ""),
    ("POST",   "/api/settings/workstations/bulk-zone",                    "Pending",   "—", "—", ""),
    ("PUT",    "/api/settings/workstations/bulk-zone",                    "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/workstations/bulk-zone/available",          "Pending",   "—", "—", ""),
    ("DELETE", "/api/settings/workstations/bulk-zone/bulk",               "Pending",   "—", "—", ""),
    ("POST",   "/api/settings/workstations/bulk-zone/bulk",               "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/workstations/bulk-zones",                   "Pending",   "—", "—", ""),
    ("POST",   "/api/settings/workstations/bulk-zones",                   "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/workstations/carton-flow",                  "Pending",   "—", "—", ""),
    ("PUT",    "/api/settings/workstations/carton-flow",                  "Pending",   "—", "—", ""),
    ("GET",    "/api/settings/workstations/carton-flow/zones",            "Pending",   "—", "—", ""),
    ("GET",    "/api/workstations/by-code/{workstationCode}",             "Pending",   "—", "—", ""),
    ("GET",    "/api/workstations/by-code/{workstationCode}/logixpro-context", "Pending", "—", "—", ""),
    ("GET",    "/api/workstations/{id}",                                  "Pending",   "—", "—", "GET single workstation"),
    ("PATCH",  "/api/workstations/{id}",                                  "Pending",   "—", "—", ""),
]

# -----------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------

STATUS_COLORS = {
    "Automated":    RGBColor(0x1E, 0x8A, 0x44),   # green
    "Pending":      RGBColor(0xC0, 0x39, 0x2B),   # red
    "Needs Review": RGBColor(0xF3, 0x9C, 0x12),   # amber
    "Partial":      RGBColor(0xF3, 0x9C, 0x12),   # amber
}

METHOD_COLORS = {
    "GET":    RGBColor(0x27, 0xAE, 0x60),
    "POST":   RGBColor(0x27, 0x6C, 0xBF),
    "PUT":    RGBColor(0xE6, 0x7E, 0x22),
    "PATCH":  RGBColor(0x8E, 0x44, 0xAD),
    "DELETE": RGBColor(0xC0, 0x39, 0x2B),
}

def set_cell_bg(cell, hex_color):
    """Set cell background colour."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)

def add_colored_run(para, text, rgb, bold=False, size_pt=9):
    run = para.add_run(text)
    run.font.color.rgb = rgb
    run.font.bold = bold
    run.font.size = Pt(size_pt)
    return run

def add_run(para, text, bold=False, size_pt=9, rgb=None):
    run = para.add_run(text)
    run.font.bold = bold
    run.font.size = Pt(size_pt)
    if rgb:
        run.font.color.rgb = rgb
    return run

def add_table_header(table, headers, bg_hex="1A237E"):
    hdr_row = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        set_cell_bg(cell, bg_hex)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(h)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(9)

def add_endpoint_row(table, row_idx, method, endpoint, status, test_file, test_data, notes):
    row = table.rows[row_idx]
    cells = row.cells

    # Method
    p = cells[0].paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_colored_run(p, method, METHOD_COLORS.get(method, RGBColor(0,0,0)), bold=True, size_pt=8)

    # Endpoint
    p = cells[1].paragraphs[0]
    add_run(p, endpoint, size_pt=8)

    # Status
    p = cells[2].paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_colored_run(p, status, STATUS_COLORS.get(status, RGBColor(0,0,0)), bold=True, size_pt=8)

    # Test file
    p = cells[3].paragraphs[0]
    add_run(p, test_file, size_pt=8)

    # Test data
    p = cells[4].paragraphs[0]
    add_run(p, test_data, size_pt=8)

    # Notes
    p = cells[5].paragraphs[0]
    add_run(p, notes, size_pt=8)

# -----------------------------------------------------------------------
# Build document
# -----------------------------------------------------------------------

doc = Document()

# Page margins
for section in doc.sections:
    section.top_margin    = Cm(1.5)
    section.bottom_margin = Cm(1.5)
    section.left_margin   = Cm(1.5)
    section.right_margin  = Cm(1.5)

# ---- Title ----
title = doc.add_heading("PickPro 2.0 — API Automation Coverage Report", level=1)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
for run in title.runs:
    run.font.color.rgb = RGBColor(0x1A, 0x23, 0x7E)

doc.add_paragraph(f"Project: PeakLogix  |  Environment: QA  |  Generated: {GENERATED_DATE}").alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph()

# ---- Executive Summary ----
doc.add_heading("Executive Summary", level=2)

total    = len(ORDER_ENDPOINTS) + len(SETTINGS_ENDPOINTS)
auto     = sum(1 for r in ORDER_ENDPOINTS + SETTINGS_ENDPOINTS if r[2] == "Automated")
pending  = sum(1 for r in ORDER_ENDPOINTS + SETTINGS_ENDPOINTS if r[2] == "Pending")
review   = sum(1 for r in ORDER_ENDPOINTS + SETTINGS_ENDPOINTS if r[2] in ("Needs Review", "Partial"))
coverage = round(auto / total * 100, 1)

summary_data = [
    ("Total Swagger APIs",          str(total)),
    ("Automated APIs",              str(auto)),
    ("Pending APIs",                str(pending)),
    ("Needs Review / Partial",      str(review)),
    ("Automation Coverage %",       f"{coverage}%"),
    ("Framework",                   "Python 3.11 + Pytest + Requests"),
    ("Test Files",                  "tests/order_service/ + tests/settings_service/ + tests/auth/"),
    ("Test Data Files",             "test_data/order_service/ + test_data/settings_service/"),
]

stbl = doc.add_table(rows=len(summary_data), cols=2)
stbl.style = "Table Grid"
stbl.alignment = WD_TABLE_ALIGNMENT.LEFT
for i, (k, v) in enumerate(summary_data):
    row = stbl.rows[i]
    p0 = row.cells[0].paragraphs[0]
    add_run(p0, k, bold=True, size_pt=9)
    p1 = row.cells[1].paragraphs[0]
    color = None
    if k == "Automation Coverage %":
        color = RGBColor(0x27, 0xAE, 0x60) if coverage >= 70 else RGBColor(0xE6, 0x7E, 0x22)
    elif k == "Automated APIs":
        color = RGBColor(0x27, 0xAE, 0x60)
    elif k == "Pending APIs":
        color = RGBColor(0xC0, 0x39, 0x2B)
    add_run(p1, v, bold=(k == "Automation Coverage %"), size_pt=9, rgb=color)

doc.add_paragraph()

# ---- Status Legend ----
doc.add_heading("Status Legend", level=2)
legend_tbl = doc.add_table(rows=1, cols=4)
legend_tbl.style = "Table Grid"
for cell, (label, color_hex) in zip(legend_tbl.rows[0].cells, [
    ("Automated",    "1E8A44"),
    ("Pending",      "C0392B"),
    ("Needs Review", "F39C12"),
    ("Partial",      "F39C12"),
]):
    set_cell_bg(cell, color_hex)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(label)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    run.font.size = Pt(9)

doc.add_paragraph()

# ---- Table headers ----
HEADERS = ["Method", "Endpoint", "Status", "Test File", "Test Data File", "Notes"]
COL_WIDTHS = [Cm(1.5), Cm(7.5), Cm(2.5), Cm(5.5), Cm(5.0), Cm(3.0)]

def build_endpoint_table(doc, title_text, rows_data):
    doc.add_heading(title_text, level=2)
    tbl = doc.add_table(rows=1 + len(rows_data), cols=len(HEADERS))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Set column widths
    for row in tbl.rows:
        for i, w in enumerate(COL_WIDTHS):
            row.cells[i].width = w

    add_table_header(tbl, HEADERS)

    for idx, (method, endpoint, status, tf, td, notes) in enumerate(rows_data, start=1):
        add_endpoint_row(tbl, idx, method, endpoint, status, tf, td, notes)

    doc.add_paragraph()

build_endpoint_table(doc, "Order Service — API Coverage", ORDER_ENDPOINTS)
build_endpoint_table(doc, "Settings Service — API Coverage", SETTINGS_ENDPOINTS)

# ---- Pending APIs Summary ----
doc.add_heading("Pending APIs — Grouped by Module", level=2)

pending_groups = {
    "Order Service": [
        "DELETE /api/orders/bulk-delete",
        "GET    /api/lookups/order-line-statuses",
        "GET    /api/lookups/order-sources",
        "GET    /api/lookups/order-states",
        "GET    /api/lookups/order-types",
        "GET    /api/lookups/wave-statuses",
    ],
    "Settings — System": [
        "GET    /api/settings/system/field-name-mapping",
        "PUT    /api/settings/system/field-name-mapping",
        "PUT    /api/settings/system/field-name-mapping/reset-to-default",
        "GET    /api/settings/system/order-sort-options",
    ],
    "Settings — Consolidation": [
        "GET    /api/settings/consolidation",
        "PUT    /api/settings/consolidation",
        "GET    /api/settings/consolidation/markout",
        "PUT    /api/settings/consolidation/markout",
        "PUT    /api/settings/consolidation/shipping",
    ],
    "Settings — Printers": [
        "GET    /api/settings/printers",
        "POST   /api/settings/printers",
        "GET    /api/settings/printers/{id}",
        "PUT    /api/settings/printers/{id}",
        "DELETE /api/settings/printers/{id}",
        "POST   /api/settings/printers/service/restart",
        "POST   /api/settings/printers/service/start",
        "GET    /api/settings/printers/service/status",
        "POST   /api/settings/printers/service/stop",
    ],
    "Settings — Params": [
        "GET    /api/settings/params",
        "DELETE /api/settings/params",
        "GET    /api/settings/params/paged",
        "DELETE /api/settings/params/{id}",
        "GET    /api/settings/params/{paramName}",
        "POST   /api/settings/params/{paramName}",
        "PUT    /api/settings/params/{paramName}",
        "PATCH  /api/settings/params/{paramName}/value",
    ],
    "Settings — Audit": [
        "GET    /api/settings/audit",
    ],
    "Settings — BulkPro": [
        "GET    /api/settings/bulkpro/App",
        "DELETE /api/settings/bulkpro/App/{id}",
        "PUT    /api/settings/bulkpro/App/{id}",
        "GET    /api/settings/bulkpro/config/menus",
        "DELETE /api/settings/bulkpro/config/menus/{menuName}",
        "PUT    /api/settings/bulkpro/config/menus/{menuName}",
    ],
    "Settings — Workstation Bulk-Zone & Carton-Flow": [
        "GET/POST/PUT/DELETE /api/settings/workstations/bulk-zone",
        "GET    /api/settings/workstations/bulk-zone/available",
        "DELETE/POST /api/settings/workstations/bulk-zone/bulk",
        "GET/POST /api/settings/workstations/bulk-zones",
        "GET    /api/settings/workstations/carton-flow",
        "PUT    /api/settings/workstations/carton-flow",
        "GET    /api/settings/workstations/carton-flow/zones",
    ],
    "Workstations": [
        "GET    /api/workstations/by-code/{workstationCode}",
        "GET    /api/workstations/by-code/{workstationCode}/logixpro-context",
        "GET    /api/workstations/{id}",
        "PATCH  /api/workstations/{id}",
    ],
}

for group, items in pending_groups.items():
    p = doc.add_paragraph()
    add_run(p, group, bold=True, size_pt=10, rgb=RGBColor(0x1A, 0x23, 0x7E))
    for item in items:
        bp = doc.add_paragraph(style="List Bullet")
        add_run(bp, item, size_pt=9)

# ---- Footer note ----
doc.add_paragraph()
footer_p = doc.add_paragraph()
footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(footer_p, f"Generated by PickPro 2.0 API Automation Framework  |  {GENERATED_DATE}",
        size_pt=8, rgb=RGBColor(0x7F, 0x8C, 0x8D))

# ---- Save ----
out_path = Path("docs/pickpro_api_automation_coverage_report.docx")
out_path.parent.mkdir(exist_ok=True)
doc.save(str(out_path))
print(f"Report saved: {out_path.resolve()}")
