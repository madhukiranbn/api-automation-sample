"""
PickPro 2.0 — API Automation Enterprise Dashboard Report Generator.

Generates a client-facing, enterprise-grade HTML dashboard with 8 sections:

  Section 1:  Execution Summary           — current run metrics only
  Section 2:  Automation Coverage Summary — framework-level coverage KPIs
  Section 3:  Service-wise API Coverage   — per-service delivered/automated/pending
  Section 3B: Test Case Coverage          — per-endpoint smoke/regression breakdown
  Section 3C: API Inventory Analysis      — documented vs automated gap analysis
  Section 4:  Endpoint Coverage           — per-endpoint scenario breakdown
  Section 5:  Scenario Coverage           — positive/negative/security/etc. counts
  Section 6:  HTTP Method Coverage        — GET/POST/PUT/PATCH/DELETE breakdown
  Section 7:  Definition of Done          — quality checklist with visual badges

Design principles:
  - Section 1 shows ONLY execution data for the current run.
  - Section 2 shows ONLY framework-level automation coverage (static + live).
  - Sections are collapsible. Charts use pure CSS / inline SVG (no external CDN).
  - All colours follow green ≥90 % / amber ≥70 % / red <70 % convention.
  - Endpoint Coverage (Section 4) is populated automatically from pytest markers
    and test-name keyword analysis — no hardcoding required.
  - API counts and sprint metrics are centralised in API_COVERAGE_DATA,
    ENDPOINT_REGISTRY and SPRINT_DATA at the top of this file.
  - Totals and percentages are recalculated automatically.

Usage:
    Called automatically from conftest.pytest_sessionfinish hook.
    Report written to:
        reports/pickpro_{exec_type}_automation_metrics_{YYYY_MM_DD_HHMMSS}.html

Populating Endpoint Coverage automatically (Section 4):
    Add an ``endpoint`` marker to each test class or function:

        @pytest.mark.endpoint("POST /api/settings/devices")
        class TestCreateDeviceConfigurationAPI: ...

    The ``endpoint`` marker value is collected in conftest.pytest_runtest_makereport
    and forwarded to CoverageMetricsReport.add_result(..., endpoint=...).
    See conftest.py for the updated hook.

    If the marker is absent the system falls back to deriving the endpoint from
    the test-file name (best-effort) so existing tests continue to work.
"""

import ast
import json
import logging
import os
import re
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from utils.swagger_parser import fetch_delivered_counts as _fetch_swagger_delivered


# ======================================================================
# ① Configurable coverage data — update as APIs are automated.
#
#    API_COVERAGE_DATA: tracks how many APIs per service are delivered
#    vs automated. "automated" is derived from the framework scan —
#    update "delivered" and "pending" as the project scope changes.
#
#    Keys must match the service names used in _classify_service().
#
#   Source of truth:
#   Documented APIs  -> Markdown mapping files
#   Automated APIs   -> _FILE_TO_ENDPOINT
#   Test inventory   -> AST scan + pytest endpoint markers
#   Sprint reporting -> SPRINT_DATA
# ======================================================================

API_COVERAGE_DATA: dict = {
    # ── Order Service ──────────────────────────────────────────────────
    # Delivered: 25 endpoints (OrdersController 11 + OrderLinesController 9
    #            + LookupsController 5) — source: API-Endpoint-Ticket-Mapping 1.md
    # Automated: 19 (all core Order + OrderLines endpoints; Lookups not yet automated)
    "Order Service": {
        "delivered": 25,
        "automated": 19,
        "pending": 6,
    },
    # ── Settings Service ───────────────────────────────────────────────
    # Delivered: 98 endpoints (all settings-service controllers across
    #            Sprints 4–12) — source: API-Endpoint-Ticket-Mapping 1.md
    #            + API-Endpoint-Ticket-Mapping-Sprint8-9.md
    # Automated: 55 (Sprint 1–11: 45 + Sprint 12: 10 new endpoints)
    "Settings Service": {
        "delivered": 98,
        "automated": 55,
        "pending": 43,
    },
    # ── BulkPro Service ────────────────────────────────────────────────
    # Delivered: 37 (BulkPro proxy/frontend APIs + WorkstationsController 8
    #            + BulkProApp 3 + BulkProMenus 3 + BulkProParams 2
    #            + Legacy frontend 4 + Employee by-username 2
    #            + logixpro-context 1 + params POST/PATCH/PUT 3
    #            + bulk-zone 7 — some endpoints share the workstations path)
    # Automated: 24 (Sprint 12 adds 7 new Workstation extended APIs)
    "BulkPro Service": {
        "delivered": 37,
        "automated": 24,
        "pending": 13,
    },
    # ── Auth Service ───────────────────────────────────────────────────
    "Auth Service": {
        "delivered": 3,
        "automated": 3,
        "pending": 0,
    },
    # ── Inventory Service ──────────────────────────────────────────────
    # Delivered: 73 endpoints (ZonesController 8 in Sprint 9 +
    #            ItemsController 14, LookupsController 10, StockController 16,
    #            LocationsController 9, WarehousesController 6,
    #            StorageContainersController 4, LayoutsController 6 in Sprint 10)
    # Source: API-Endpoint-Ticket-Mapping-Sprint8-9.md
    #         + API-Endpoint-Ticket-Mapping-Sprint10.md
    # Automated: 0 (planned for future sprints)
    "Inventory Service": {
        "delivered": 73,
        "automated": 0,
        "pending": 73,
    },
    # ── IAM Service ────────────────────────────────────────────────────
    # Delivered: 19 endpoints (EmployeeController — core CRUD + zone,
    #            pick level, bulk pick range, control management)
    # Source: API-Endpoint-Ticket-Mapping-Sprint8-9.md (Sprint 9)
    # Automated: 0 (planned for future sprints)
    "IAM Service": {
        "delivered": 19,
        "automated": 0,
        "pending": 19,
    },
}

TEST_CASE_COVERAGE_DATA: dict = {
    "Order Service": {
        "total": 144,
        "automated": 144,
        "pending": 0,
    },
    "Settings Service": {
        "total": 550,
        "automated": 550,
        "pending": 0,
    },
    "BulkPro Service": {
        "total": 290,
        "automated": 290,
        "pending": 0,
    },
    "Auth Service": {
        "total": 12,
        "automated": 12,
        "pending": 0,
    },
    "Inventory Service": {
        "total": 0,
        "automated": 0,
        "pending": 0,
    },
    "IAM Service": {
        "total": 0,
        "automated": 0,
        "pending": 0,
    },
}

# ======================================================================
# ① Sprint Metrics — centralised sprint-by-sprint delivery data.
#    Update SPRINT_DATA as each sprint completes.
#    All dashboard totals and percentages are calculated automatically
#    from this single data structure — no other changes needed.
#
#    Each sprint entry:
#      "sprint":     Sprint label (string)
#      "apis":       List of API entries delivered in this sprint
#                    Each entry: {"method": "GET|POST|PUT|PATCH|DELETE",
#                                 "endpoint": "/path", "service": "...",
#                                 "tcs": <int>}
# ======================================================================

SPRINT_DATA: list = [
    {
        "sprint": "Sprint 1–11",
        "apis": [
            # Order Service (19 APIs)
            {"method": "POST",   "endpoint": "/api/orders",                                  "service": "Order Service",    "tcs": 14},
            {"method": "GET",    "endpoint": "/api/v2/orders",                               "service": "Order Service",    "tcs": 34},
            {"method": "GET",    "endpoint": "/api/orders/{id}",                             "service": "Order Service",    "tcs": 5},
            {"method": "GET",    "endpoint": "/api/orders/by-number/{orderNumber}",          "service": "Order Service",    "tcs": 10},
            {"method": "GET",    "endpoint": "/api/orders/{id}/history",                     "service": "Order Service",    "tcs": 6},
            {"method": "GET",    "endpoint": "/api/orders/{id}/lines",                       "service": "Order Service",    "tcs": 7},
            {"method": "GET",    "endpoint": "/api/orderlines",                              "service": "Order Service",    "tcs": 5},
            {"method": "GET",    "endpoint": "/api/orders",                                  "service": "Order Service",    "tcs": 8},
            {"method": "PUT",    "endpoint": "/api/orders/{id}",                             "service": "Order Service",    "tcs": 8},
            {"method": "PUT",    "endpoint": "/api/orders/{id}/status",                      "service": "Order Service",    "tcs": 10},
            {"method": "DELETE", "endpoint": "/api/orders/{id}",                             "service": "Order Service",    "tcs": 6},
            {"method": "POST",   "endpoint": "/api/orders/{orderId}/lines",                  "service": "Order Service",    "tcs": 7},
            {"method": "PUT",    "endpoint": "/api/orders/{orderId}/lines/{lineId}",         "service": "Order Service",    "tcs": 10},
            {"method": "PUT",    "endpoint": "/api/orders/{orderId}/lines/{lineId}/status",  "service": "Order Service",    "tcs": 10},
            {"method": "DELETE", "endpoint": "/api/orders/{orderId}/lines/{lineId}",         "service": "Order Service",    "tcs": 6},
            {"method": "POST",   "endpoint": "/api/orders/{orderId}/lines/bulk",             "service": "Order Service",    "tcs": 7},
            {"method": "DELETE", "endpoint": "/api/orders/{orderId}/lines/bulk",             "service": "Order Service",    "tcs": 8},
            {"method": "POST",   "endpoint": "/api/orders/release",                          "service": "Order Service",    "tcs": 10},
            {"method": "PUT",    "endpoint": "/api/orders/bulk-release",                     "service": "Order Service",    "tcs": 8},
            # Settings Service (62 APIs)
            {"method": "GET",    "endpoint": "/api/settings/order-manager",                  "service": "Settings Service", "tcs": 5},
            {"method": "PUT",    "endpoint": "/api/settings/order-manager",                  "service": "Settings Service", "tcs": 5},
            {"method": "GET",    "endpoint": "/api/settings/system/pod-setup",               "service": "Settings Service", "tcs": 6},
            {"method": "PUT",    "endpoint": "/api/settings/system/pod-setup",               "service": "Settings Service", "tcs": 5},
            {"method": "PATCH",  "endpoint": "/api/settings/system/pod-setup",               "service": "Settings Service", "tcs": 5},
            {"method": "GET",    "endpoint": "/api/settings/system/system-logic-settings",   "service": "Settings Service", "tcs": 6},
            {"method": "PUT",    "endpoint": "/api/settings/system/system-logic-settings",   "service": "Settings Service", "tcs": 6},
            {"method": "GET",    "endpoint": "/api/settings/system/company-info",            "service": "Settings Service", "tcs": 6},
            {"method": "PUT",    "endpoint": "/api/settings/system/company-info",            "service": "Settings Service", "tcs": 8},
            {"method": "GET",    "endpoint": "/api/settings/workstations/setup",             "service": "Settings Service", "tcs": 7},
            {"method": "PUT",    "endpoint": "/api/settings/workstations",                   "service": "Settings Service", "tcs": 5},
            {"method": "PUT",    "endpoint": "/api/settings/workstations/tote-management",   "service": "Settings Service", "tcs": 6},
            {"method": "PUT",    "endpoint": "/api/settings/workstations/location-assignment","service": "Settings Service", "tcs": 6},
            {"method": "POST",   "endpoint": "/api/settings/devices",                        "service": "Settings Service", "tcs": 18},
            {"method": "GET",    "endpoint": "/api/settings/devices/information",            "service": "Settings Service", "tcs": 11},
            {"method": "GET",    "endpoint": "/api/settings/devices (old)",                  "service": "Settings Service", "tcs": 10},
            {"method": "PUT",    "endpoint": "/api/settings/devices/zone-update-all",        "service": "Settings Service", "tcs": 10},
            {"method": "DELETE", "endpoint": "/api/settings/devices/{id}",                   "service": "Settings Service", "tcs": 9},
            {"method": "GET",    "endpoint": "/api/settings/induction",                      "service": "Settings Service", "tcs": 13},
            {"method": "PUT",    "endpoint": "/api/settings/induction/system",               "service": "Settings Service", "tcs": 6},
            {"method": "PUT",    "endpoint": "/api/settings/induction/pick",                 "service": "Settings Service", "tcs": 6},
            {"method": "PUT",    "endpoint": "/api/settings/induction/putaway",              "service": "Settings Service", "tcs": 6},
            {"method": "PUT",    "endpoint": "/api/settings/induction/print",                "service": "Settings Service", "tcs": 6},
            {"method": "PUT",    "endpoint": "/api/settings/induction/misc",                 "service": "Settings Service", "tcs": 6},
            {"method": "PUT",    "endpoint": "/api/settings/induction/reel-tracking",        "service": "Settings Service", "tcs": 6},
            {"method": "PUT",    "endpoint": "/api/settings/induction/pick-tote-induction",  "service": "Settings Service", "tcs": 6},
            {"method": "PUT",    "endpoint": "/api/settings/induction/auto-print-putaway",   "service": "Settings Service", "tcs": 6},
            {"method": "POST",   "endpoint": "/api/settings/lookup/{listName}",              "service": "Settings Service", "tcs": 13},
            {"method": "GET",    "endpoint": "/api/settings/lookup/{listName}",              "service": "Settings Service", "tcs": 10},
            {"method": "PUT",    "endpoint": "/api/settings/lookup/{listName}/{id}",         "service": "Settings Service", "tcs": 13},
            {"method": "DELETE", "endpoint": "/api/settings/lookup/{id}",                    "service": "Settings Service", "tcs": 9},
            {"method": "POST",   "endpoint": "/api/settings/lookup/entry/{listKey}",         "service": "Settings Service", "tcs": 16},
            {"method": "GET",    "endpoint": "/api/settings/lookup/entry/{listKey}",         "service": "Settings Service", "tcs": 7},
            {"method": "PUT",    "endpoint": "/api/settings/lookup/entry/{listKey}/{id}",    "service": "Settings Service", "tcs": 10},
            {"method": "DELETE", "endpoint": "/api/settings/lookup/entry/{id}",              "service": "Settings Service", "tcs": 7},
            {"method": "POST",   "endpoint": "/api/workstations (old)",                      "service": "Settings Service", "tcs": 10},
            {"method": "GET",    "endpoint": "/api/workstations (old)",                      "service": "Settings Service", "tcs": 9},
            {"method": "PUT",    "endpoint": "/api/workstations/{id} (old)",                 "service": "Settings Service", "tcs": 8},
            {"method": "DELETE", "endpoint": "/api/workstations/{id} (old)",                 "service": "Settings Service", "tcs": 8},
            {"method": "GET",    "endpoint": "/settings/consolidation",                      "service": "Settings Service", "tcs": 11},
            {"method": "PUT",    "endpoint": "/settings/consolidation",                      "service": "Settings Service", "tcs": 26},
            {"method": "POST",   "endpoint": "/api/settings/params/{paramName}",             "service": "Settings Service", "tcs": 9},
            {"method": "PUT",    "endpoint": "/api/settings/params/{paramName}",             "service": "Settings Service", "tcs": 7},
            {"method": "PATCH",  "endpoint": "/api/settings/params/{paramName}/value",       "service": "Settings Service", "tcs": 9},
            {"method": "POST",   "endpoint": "/settings/printers",                           "service": "Settings Service", "tcs": 18},
            {"method": "DELETE", "endpoint": "/settings/printers/{id}",                      "service": "Settings Service", "tcs": 12},
            # BulkPro Service (24 APIs in Sprint 1-11)
            {"method": "GET",    "endpoint": "/settings/applications",                       "service": "BulkPro Service",  "tcs": 6},
            {"method": "PUT",    "endpoint": "/settings/applications/{id}",                  "service": "BulkPro Service",  "tcs": 7},
            {"method": "DELETE", "endpoint": "/settings/applications/{id}",                  "service": "BulkPro Service",  "tcs": 13},
            {"method": "GET",    "endpoint": "/settings/bulkpro/config/menus",               "service": "BulkPro Service",  "tcs": 9},
            {"method": "PUT",    "endpoint": "/settings/bulkpro/config/menus/{menuName}",    "service": "BulkPro Service",  "tcs": 8},
            {"method": "DELETE", "endpoint": "/settings/bulkpro/config/menus/{menuName}",    "service": "BulkPro Service",  "tcs": 11},
            {"method": "GET",    "endpoint": "/settings/bulkpro/config/params",              "service": "BulkPro Service",  "tcs": 8},
            {"method": "PUT",    "endpoint": "/settings/bulkpro/config/params/{paramName}",  "service": "BulkPro Service",  "tcs": 8},
            {"method": "POST",   "endpoint": "/api/settings/params/{paramName} (BulkPro)",   "service": "BulkPro Service",  "tcs": 4},
            {"method": "POST",   "endpoint": "/api/device/DeviceAPI (GETDSNAMESLIST)",        "service": "BulkPro Service",  "tcs": 7},
            {"method": "POST",   "endpoint": "/api/device/DeviceAPI (GETIDLIST)",             "service": "BulkPro Service",  "tcs": 7},
            {"method": "POST",   "endpoint": "/api/login/LoginAPI",                           "service": "BulkPro Service",  "tcs": 10},
            {"method": "POST",   "endpoint": "/api/device/DeviceAPI (GETAPPLIST)",            "service": "BulkPro Service",  "tcs": 8},
            {"method": "GET",    "endpoint": "/api/v1/employee/applications/by-username/{u}", "service": "BulkPro Service",  "tcs": 5},
            {"method": "GET",    "endpoint": "/api/v1/employee/menus/by-username/{u}",        "service": "BulkPro Service",  "tcs": 6},
            # Auth Service
            {"method": "POST",   "endpoint": "/api/auth/login",                              "service": "Auth Service",     "tcs": 2},
            {"method": "POST",   "endpoint": "/connect/token (BulkPro)",                     "service": "Auth Service",     "tcs": 7},
            {"method": "POST",   "endpoint": "/connect/token (PickPro)",                     "service": "Auth Service",     "tcs": 3},
        ],
    },
    {
        "sprint": "Sprint 12",
        "apis": [
            # Consolidation APIs (3 new endpoints)
            {"method": "GET",    "endpoint": "/api/settings/consolidation/markout",          "service": "Settings Service", "tcs": 6},
            {"method": "PUT",    "endpoint": "/settings/consolidation/markout",              "service": "Settings Service", "tcs": 11},
            {"method": "PUT",    "endpoint": "/settings/consolidation/shipping",             "service": "Settings Service", "tcs": 8},
            # Device Preferences APIs (2 new endpoints)
            {"method": "POST",   "endpoint": "/settings/devices",                            "service": "Settings Service", "tcs": 16},
            {"method": "GET",    "endpoint": "/api/settings/devices",                        "service": "Settings Service", "tcs": 14},
            # FlowRack Settings APIs (3 new endpoints)
            {"method": "GET",    "endpoint": "/api/settings/workstations/carton-flow",       "service": "Settings Service", "tcs": 7},
            {"method": "GET",    "endpoint": "/api/settings/workstations/carton-flow/zones", "service": "Settings Service", "tcs": 15},
            {"method": "PUT",    "endpoint": "/api/settings/workstations/carton-flow",       "service": "Settings Service", "tcs": 11},
            # Global Config Printers APIs (4 new endpoints)
            {"method": "GET",    "endpoint": "/api/global-config/menu",                      "service": "Settings Service", "tcs": 18},
            {"method": "GET",    "endpoint": "/settings/printers/service/status",            "service": "Settings Service", "tcs": 9},
            {"method": "GET",    "endpoint": "/settings/printers",                           "service": "Settings Service", "tcs": 13},
            {"method": "GET",    "endpoint": "/api/settings/printers/{id}",                  "service": "Settings Service", "tcs": 11},
            {"method": "PUT",    "endpoint": "/api/settings/printers/{id}",                  "service": "Settings Service", "tcs": 11},
            # BulkPro Workstations APIs (7 new endpoints)
            {"method": "POST",   "endpoint": "/api/workstations",                            "service": "BulkPro Service",  "tcs": 14},
            {"method": "PUT",    "endpoint": "/api/workstations/{id}",                       "service": "BulkPro Service",  "tcs": 12},
            {"method": "GET",    "endpoint": "/api/workstations/{id}",                       "service": "BulkPro Service",  "tcs": 11},
            {"method": "PATCH",  "endpoint": "/api/workstations/{id}",                       "service": "BulkPro Service",  "tcs": 13},
            {"method": "DELETE", "endpoint": "/api/workstations/{id}",                       "service": "BulkPro Service",  "tcs": 10},
            {"method": "GET",    "endpoint": "/api/workstations/by-code/{code}",             "service": "BulkPro Service",  "tcs": 10},
            {"method": "GET",    "endpoint": "/api/workstations",                            "service": "BulkPro Service",  "tcs": 16},
        ],
    },
]

# ======================================================================
# ② Endpoint registry — populated automatically from pytest markers.
#    You can also pre-register endpoints here as a fallback.
#    Format:
#      "METHOD /path": {
#          "service":  "Service Name",
#          "planned_tcs": N,          # expected total TCs (optional)
#      }
#
#    TODO: Remove hardcoded entries once all test files carry the
#          @pytest.mark.endpoint("METHOD /path") marker.
# ======================================================================

ENDPOINT_REGISTRY: dict = {
    # ── Order Service ──────────────────────────────────────────────────
    "POST /api/orders":                                     {"service": "Order Service",    "planned_tcs": 12},
    "GET /api/v2/orders":                                   {"service": "Order Service",    "planned_tcs": 34},
    "GET /api/orders/{id}":                                 {"service": "Order Service",    "planned_tcs": 8},
    "PUT /api/orders/{id}":                                 {"service": "Order Service",    "planned_tcs": 8},
    "DELETE /api/orders/{id}":                              {"service": "Order Service",    "planned_tcs": 6},
    # ── Settings Service ───────────────────────────────────────────────
    "GET /api/settings/order-manager":                      {"service": "Settings Service", "planned_tcs": 5},
    "PUT /api/settings/order-manager":                      {"service": "Settings Service", "planned_tcs": 5},
    "GET /api/settings/system/pod-setup":                   {"service": "Settings Service", "planned_tcs": 6},
    "PUT /api/settings/system/pod-setup":                   {"service": "Settings Service", "planned_tcs": 5},
    "PATCH /api/settings/system/pod-setup":                 {"service": "Settings Service", "planned_tcs": 5},
    "GET /api/settings/system/system-logic-settings":       {"service": "Settings Service", "planned_tcs": 6},
    "PUT /api/settings/system/system-logic-settings":       {"service": "Settings Service", "planned_tcs": 6},
    "GET /api/settings/system/company-info":                {"service": "Settings Service", "planned_tcs": 6},
    "PUT /api/settings/system/company-info":                {"service": "Settings Service", "planned_tcs": 6},
    "GET /api/settings/workstations/setup":                 {"service": "Settings Service", "planned_tcs": 7},
    "PUT /api/settings/workstations":                       {"service": "Settings Service", "planned_tcs": 5},
    "PUT /api/settings/workstations/tote-management":       {"service": "Settings Service", "planned_tcs": 6},
    "PUT /api/settings/workstations/location-assignment":   {"service": "Settings Service", "planned_tcs": 6},
    "POST /api/settings/devices":                           {"service": "Settings Service", "planned_tcs": 18},
    "GET /api/settings/devices/information":                {"service": "Settings Service", "planned_tcs": 11},
    "GET /api/settings/devices":                            {"service": "Settings Service", "planned_tcs": 10},
    "PUT /api/settings/devices/zone-update-all":            {"service": "Settings Service", "planned_tcs": 10},
    "DELETE /api/settings/devices/{id}":                    {"service": "Settings Service", "planned_tcs": 9},
    "GET /api/settings/induction":                          {"service": "Settings Service", "planned_tcs": 13},
    "PUT /api/settings/induction/system":                   {"service": "Settings Service", "planned_tcs": 6},
    "PUT /api/settings/induction/pick":                     {"service": "Settings Service", "planned_tcs": 6},
    "PUT /api/settings/induction/putaway":                  {"service": "Settings Service", "planned_tcs": 6},
    "PUT /api/settings/induction/print":                    {"service": "Settings Service", "planned_tcs": 6},
    "PUT /api/settings/induction/misc":                     {"service": "Settings Service", "planned_tcs": 6},
    "PUT /api/settings/induction/reel-tracking":            {"service": "Settings Service", "planned_tcs": 6},
    "PUT /api/settings/induction/pick-tote-induction":      {"service": "Settings Service", "planned_tcs": 6},
    "PUT /api/settings/induction/auto-print-putaway":       {"service": "Settings Service", "planned_tcs": 6},
    # ── BulkPro Service ────────────────────────────────────────────────
    "GET /api/settings/bulkpro/App":                        {"service": "BulkPro Service",  "planned_tcs": 6},
    "PUT /api/settings/bulkpro/App/{id}":                   {"service": "BulkPro Service",  "planned_tcs": 7},
    "DELETE /api/settings/bulkpro/App/{id}":                {"service": "BulkPro Service",  "planned_tcs": 13},
    "GET /api/settings/bulkpro/config/menus":               {"service": "BulkPro Service",  "planned_tcs": 9},
    "PUT /api/settings/bulkpro/config/menus/{menuName}":    {"service": "BulkPro Service",  "planned_tcs": 8},
    "DELETE /api/settings/bulkpro/config/menus/{menuName}": {"service": "BulkPro Service",  "planned_tcs": 11},
    "GET /api/settings/bulkpro/config/params":              {"service": "BulkPro Service",  "planned_tcs": 8},
    "PUT /api/settings/bulkpro/config/params/{paramName}":  {"service": "BulkPro Service",  "planned_tcs": 8},
    # ── Auth Service ───────────────────────────────────────────────────
    "POST /api/auth/login":                                 {"service": "Auth Service",     "planned_tcs": 2},
}

# ======================================================================
# ③ Definition of Done criteria
#    Each tuple: (criterion_label, status, color, description)
#    status: "Covered" | "Partial" | "Planned" | "Out of Scope"
# ======================================================================

DOD_CRITERIA: list = [
    ("Happy Path",              "Covered",      "#27ae60", "Success scenarios validated for all automated APIs."),
    ("Negative Tests",          "Covered",      "#27ae60", "Invalid inputs, missing fields, null values, and error conditions validated."),
    ("Validation Tests",        "Covered",      "#27ae60", "Payload structure, required fields, and data types validated."),
    ("Schema Validation",       "Covered",      "#27ae60", "All expected fields, types, and nested objects validated per API."),
    ("Status Code Validation",  "Covered",      "#27ae60", "HTTP status codes (200/201/400/401/404/409/422/500) asserted per scenario."),
    ("Authentication",          "Covered",      "#27ae60", "Dynamic token generation via AuthService. No hardcoded tokens."),
    ("Authorization",           "Covered",      "#27ae60", "Unauthorized access (401/403) validated for all protected endpoints."),
    ("Dynamic Token",           "Covered",      "#27ae60", "Tokens refreshed per test function — no session token reuse."),
    ("Response Validation",     "Covered",      "#27ae60", "Full response body, envelope, and business fields validated."),
    ("Error Validation",        "Covered",      "#27ae60", "Error codes, error messages, and error envelopes validated."),
]


# ======================================================================
# Internal colour palette constants
# ======================================================================
_GREEN  = "#27ae60"
_AMBER  = "#f39c12"
_RED    = "#e74c3c"
_BLUE   = "#2980b9"
_NAVY   = "#1a237e"
_PURPLE = "#8e44ad"
_TEAL   = "#16a085"
_ORANGE = "#e67e22"
_GREY   = "#95a5a6"


# ======================================================================
# Helper: map test-file name → endpoint (best-effort fallback).
#
# Each value may be a single string OR a list of strings when a test file
# exercises more than one distinct HTTP Method + Endpoint combination.
#
# Priority used by collect_framework_inventory() and _derive_endpoint():
#   1. @pytest.mark.endpoint("METHOD /path") on class or method
#   2. This _FILE_TO_ENDPOINT dict  — first entry used for display
#   3. "Not mapped" (shown in diagnostics)
#
# compute_api_inventory_metrics() expands every entry in the list so that
# each unique HTTP Method + Endpoint combination is counted once.
#
# Add a new entry here whenever a new test file is created and does not
# carry an explicit @pytest.mark.endpoint marker.
# ======================================================================
_FILE_TO_ENDPOINT: dict = {
    # ── Settings Service ───────────────────────────────────────────────
    "test_get_order_manager_settings_api.py":       "GET /api/settings/order-manager",
    "test_put_order_manager_settings_api.py":       ["PUT /api/settings/order-manager",
                                                     "GET /api/settings/order-manager"],
    "test_get_pod_setup_api.py":                    "GET /api/settings/system/pod-setup",
    "test_put_pod_setup_api.py":                    ["PUT /api/settings/system/pod-setup",
                                                     "GET /api/settings/system/pod-setup"],
    "test_patch_pod_setup_api.py":                  ["PATCH /api/settings/system/pod-setup",
                                                     "GET /api/settings/system/pod-setup"],
    "test_get_system_logic_settings_api.py":        "GET /api/settings/system/system-logic-settings",
    "test_system_logic_settings_api.py":            ["PUT /api/settings/system/system-logic-settings",
                                                     "GET /api/settings/system/system-logic-settings"],
    "test_get_system_company_info_api.py":          "GET /api/settings/system/company-info",
    "test_system_company_info_api.py":              ["PUT /api/settings/system/company-info",
                                                     "GET /api/settings/system/company-info"],
    "test_workstation_setup_api.py":                "GET /api/settings/workstations/setup",
    "test_workstation_preferences_api.py":          ["PUT /api/settings/workstations",
                                                     "GET /api/settings/workstations/setup"],
    "test_tote_management_api.py":                  ["PUT /api/settings/workstations/tote-management",
                                                     "GET /api/settings/workstations/setup"],
    "test_location_assignment_api.py":              ["PUT /api/settings/workstations/location-assignment",
                                                     "GET /api/settings/workstations/setup"],
    "test_device_configuration_api.py":             "POST /api/settings/devices",
    "test_get_device_information_api.py":           "GET /api/settings/devices/information",
    "test_put_zone_update_all_api.py":              ["PUT /api/settings/devices/zone-update-all",
                                                     "GET /api/settings/devices/information"],
    "test_delete_device_configuration_api.py":      ["DELETE /api/settings/devices/{id}",
                                                     "GET /api/settings/devices/information"],
    "test_get_induction_settings_api.py":           "GET /api/settings/induction",
    "test_put_induction_system_api.py":             ["PUT /api/settings/induction/system",
                                                     "GET /api/settings/induction"],
    "test_put_induction_pick_api.py":               ["PUT /api/settings/induction/pick",
                                                     "GET /api/settings/induction"],
    "test_put_induction_putaway_api.py":            ["PUT /api/settings/induction/putaway",
                                                     "GET /api/settings/induction"],
    "test_put_induction_print_api.py":              ["PUT /api/settings/induction/print",
                                                     "GET /api/settings/induction"],
    "test_put_induction_misc_api.py":               ["PUT /api/settings/induction/misc",
                                                     "GET /api/settings/induction"],
    "test_put_induction_reel_tracking_api.py":      ["PUT /api/settings/induction/reel-tracking",
                                                     "GET /api/settings/induction"],
    "test_put_induction_pick_tote_induction_api.py":["PUT /api/settings/induction/pick-tote-induction",
                                                     "GET /api/settings/induction"],
    "test_put_induction_auto_print_putaway_api.py": ["PUT /api/settings/induction/auto-print-putaway",
                                                     "GET /api/settings/induction"],
    "test_post_lookup_api.py":                      "POST /api/settings/lookup/{listName}",
    "test_get_lookup_api.py":                       "GET /api/settings/lookup/{listName}",
    "test_put_lookup_api.py":                       ["PUT /api/settings/lookup/{listName}/{id}",
                                                     "GET /api/settings/lookup/{listName}"],
    "test_delete_lookup_api.py":                    ["DELETE /api/settings/lookup/{id}",
                                                     "GET /api/settings/lookup/{listName}"],
    "test_post_lookup_entry_api.py":                "POST /api/settings/lookup/entry/{listKey}",
    "test_get_lookup_entry_api.py":                 "GET /api/settings/lookup/entry/{listKey}",
    "test_put_lookup_entry_api.py":                 ["PUT /api/settings/lookup/entry/{listKey}/{id}",
                                                     "POST /api/settings/lookup/entry/{listKey}"],
    "test_delete_lookup_entry_api.py":              ["DELETE /api/settings/lookup/entry/{id}",
                                                     "GET /api/settings/lookup/entry/{listKey}"],
    "test_post_workstation_api.py":                 "POST /api/workstations",
    "test_get_workstations_api.py":                 ["GET /api/workstations",
                                                     "POST /api/workstations"],
    "test_put_workstation_api.py":                  ["PUT /api/workstations/{id}",
                                                     "POST /api/workstations"],
    "test_delete_workstation_api.py":               ["DELETE /api/workstations/{id}",
                                                     "POST /api/workstations",
                                                     "GET /api/workstations"],
    # Consolidation Settings (BulkPro proxy base URL)
    "test_get_consolidation_settings_api.py":       "GET /settings/consolidation",
    "test_put_consolidation_settings_api.py":       ["PUT /settings/consolidation",
                                                     "GET /settings/consolidation"],
    # Consolidation markout / shipping (Sprint 12)
    "test_get_consolidation_markout_api.py":        "GET /api/settings/consolidation/markout",
    "test_put_consolidation_markout_api.py":        ["PUT /settings/consolidation/markout",
                                                     "GET /api/settings/consolidation/markout"],
    "test_put_consolidation_shipping_api.py":       ["PUT /settings/consolidation/shipping",
                                                     "GET /settings/consolidation"],
    # FlowRack (Sprint 12)
    "test_get_flowrack_carton_flow_api.py":         "GET /api/settings/workstations/carton-flow",
    "test_get_flowrack_carton_flow_zones_api.py":   "GET /api/settings/workstations/carton-flow/zones",
    "test_put_flowrack_carton_flow_api.py":         ["PUT /api/settings/workstations/carton-flow",
                                                     "GET /api/settings/workstations/carton-flow"],
    # Device Preference (Sprint 12)
    "test_post_device_preference_api.py":           "POST /settings/devices",
    "test_get_devices_list_api.py":                 "GET /api/settings/devices",
    # Printers extended (Sprint 12)
    "test_get_printer_service_status_api.py":       "GET /settings/printers/service/status",
    "test_get_printers_api.py":                     "GET /settings/printers",
    "test_get_printer_by_id_api.py":                "GET /api/settings/printers/{id}",
    "test_put_printer_api.py":                      ["PUT /api/settings/printers/{id}",
                                                     "GET /api/settings/printers/{id}"],
    # Global Config Menu (Sprint 12)
    "test_get_global_config_menu_api.py":           "GET /api/global-config/menu",
    # ── Order Service ──────────────────────────────────────────────────
    "test_create_order_api.py":                     "POST /api/orders",
    "test_get_order_by_id_api.py":                  "GET /api/orders/{id}",
    "test_get_order_by_number_api.py":              "GET /api/orders/by-number/{orderNumber}",
    "test_get_order_history_api.py":                "GET /api/orders/{id}/history",
    "test_get_order_lines_by_order_id_api.py":      "GET /api/orders/{id}/lines",
    "test_get_orderlines_api.py":                   "GET /api/orderlines",
    "test_get_orders_filter_api.py":                "GET /api/orders",
    "test_update_order_api.py":                     ["PUT /api/orders/{id}",
                                                     "POST /api/orders"],
    "test_update_order_status_api.py":              ["PUT /api/orders/{id}/status",
                                                     "POST /api/orders"],
    "test_delete_order_api.py":                     ["DELETE /api/orders/{id}",
                                                     "POST /api/orders"],
    "test_add_order_line_api.py":                   "POST /api/orders/{orderId}/lines",
    "test_update_order_line_api.py":                ["PUT /api/orders/{orderId}/lines/{lineId}",
                                                     "POST /api/orders/{orderId}/lines"],
    "test_update_order_line_status_api.py":         ["PUT /api/orders/{orderId}/lines/{lineId}/status",
                                                     "POST /api/orders/{orderId}/lines"],
    "test_delete_order_line_api.py":                ["DELETE /api/orders/{orderId}/lines/{lineId}",
                                                     "POST /api/orders/{orderId}/lines"],
    "test_bulk_order_lines_api.py":                 "POST /api/orders/{orderId}/lines/bulk",
    "test_bulk_delete_order_lines_api.py":          ["DELETE /api/orders/{orderId}/lines/bulk",
                                                     "POST /api/orders/{orderId}/lines/bulk"],
    "test_release_order_api.py":                    "POST /api/orders/release",
    "test_bulk_release_order_api.py":               "PUT /api/orders/bulk-release",
    "test_order_filters_smoke.py":                  "GET /api/v2/orders",
    "test_order_filters_regression.py":             "GET /api/v2/orders",

        # ── BulkPro Service ────────────────────────────────────────────────
    "test_bulkpro_app_get_api.py": (
        "GET /api/settings/applications"
    ),
    "test_bulkpro_app_by_id_get_api.py": (
        "GET /api/settings/applications/{id}"
    ),
    "test_bulkpro_app_put_api.py": [
        "PUT /api/settings/applications/{id}",
        "GET /api/settings/applications",
    ],
    "test_bulkpro_app_delete_api.py": (
        "DELETE /api/settings/bulkpro/App/{id}"
    ),

    "test_bulkpro_menus_get_api.py": (
        "GET /api/settings/bulkpro/config/menus"
    ),
    "test_bulkpro_menus_put_api.py": [
        "PUT /api/settings/bulkpro/config/menus/{menuName}",
        "GET /api/settings/bulkpro/config/menus",
    ],
    "test_bulkpro_menus_delete_api.py": (
        "DELETE /api/settings/bulkpro/config/menus/{menuName}"
    ),

    # ── BulkPro Params Configuration ───────────────────────────────────
    "test_bulkpro_params_get_api.py": (
        "GET /api/settings/bulkpro/config/params"
    ),
    "test_bulkpro_params_put_api.py": [
        "PUT /api/settings/bulkpro/config/params/{paramName}",
        "GET /api/settings/bulkpro/config/params",
    ],

    # ── Settings Params ────────────────────────────────────────────────
    "test_params_get_api.py": (
        "GET /api/settings/params"
    ),
    "test_params_paged_get_api.py": (
        "GET /api/settings/params/paged"
    ),
    "test_params_by_name_get_api.py": (
        "GET /api/settings/params/{paramName}"
    ),
    "test_bulkpro_params_post_api.py": [
        "POST /api/settings/params/{paramName}",
        "GET /api/settings/params/{paramName}",
    ],
    "test_put_params_api.py": [
        "PUT /api/settings/params/{paramName}",
        "GET /api/settings/params/{paramName}",
    ],
    "test_bulkpro_params_patch_api.py": [
        "PATCH /api/settings/params/{paramName}/value",
        "GET /api/settings/params/{paramName}",
    ],
    "test_params_delete_api.py": (
        "DELETE /api/settings/params/{id}"
    ),
    "test_params_by_app_delete_api.py": (
        "DELETE /api/settings/params"
    ),

    # ── BulkPro Workstations ──────────────────────────────────────────
    "test_bulkpro_workstations_list_get_api.py": (
        "GET /api/workstations"
    ),
    "test_bulkpro_workstation_by_id_get_api.py": (
        "GET /api/workstations/{id}"
    ),
    "test_bulkpro_workstation_by_code_get_api.py": (
        "GET /api/workstations/by-code/{workstationCode}"
    ),
    "test_bulkpro_workstation_logixpro_context_get_api.py": (
        "GET /api/workstations/by-code/{workstationCode}/logixpro-context"
    ),
    "test_bulkpro_workstation_extended_post_api.py": (
        "POST /api/workstations"
    ),
    "test_bulkpro_workstation_extended_put_api.py": [
        "PUT /api/workstations/{id}",
        "GET /api/workstations/{id}",
    ],
    "test_bulkpro_workstation_patch_api.py": [
        "PATCH /api/workstations/{id}",
        "GET /api/workstations/{id}",
    ],
    "test_bulkpro_workstation_extended_delete_api.py": (
        "DELETE /api/workstations/{id}"
    ),

    "test_get_ds_names_list_api.py": (
        "POST /api/device/DeviceAPI"
    ),
    "test_get_id_list_api.py": (
        "POST /api/device/DeviceAPI"
    ),
    "test_bulkpro_login_api.py": (
        "POST /api/login/LoginAPI"
    ),
    "test_get_app_list_api.py": (
        "POST /api/device/DeviceAPI"
    ),
    "test_bulkpro_user_applications_api.py": (
        "GET /api/v1/employee/applications/by-username/{username}"
    ),
    "test_bulkpro_user_menus_by_username_get_api.py": (
        "GET /api/v1/employee/menus/by-username/{username}"
    ),

    # ── Auth Service ───────────────────────────────────────────────────
    "test_login_api.py": (
        "POST /api/auth/login"
    ),
    "test_bulkpro_token_api.py": (
        "POST /connect/token"
    ),
    "test_pickpro_token_api.py": (
        "POST /connect/token"
    ),

    # ══════════════════════════════════════════════════════════════════════
    # Auto-generated entries from framework scan (Phase 6)
    # ══════════════════════════════════════════════════════════════════════

    # ── Inventory Service ──────────────────────────────────────────────
    "test_admin_inventory_get_api.py":              "GET /api/Admin/inventory",
    "test_admin_inventorymasterdata_get_api.py":    "GET /api/Admin/inventorymasterdata",
    "test_admin_inventorymasterlocation_get_api.py":"GET /api/Admin/inventorymasterlocation",
    "test_admin_itemnumber_get_api.py":             "GET /api/Admin/itemnumber",
    "test_admin_itemnumber_navigation_get_api.py":  "GET /api/Admin/itemnumbercount",
    "test_admin_itemnumber_put_api.py":             "PUT /api/Admin/itemnumber",
    "test_admin_location_get_api.py":               "GET /api/Admin/location",
    "test_admin_inventory_crud_api.py":             "POST /api/Admin/item",
    "test_admin_kits_quarantine_api.py":            "PUT /api/Admin/inventorymasterotunQuarantine",
    "test_admin_rts_reel_api.py":                   "PUT /api/Admin/reelall",
    "test_admin_scancodes_api.py":                  "POST /api/Admin/scancodes",
    "test_get_inventory_zones_api.py":              "GET /api/inventory/zones",

    # ── Settings Service (new files) ──────────────────────────────────
    "test_consolidation_markout_get_api.py":        "GET /api/settings/consolidation/markout",
    "test_consolidation_markout_put_api.py":        "PUT /settings/consolidation/markout",
    "test_consolidation_settings_get_api.py":       "GET /settings/consolidation",
    "test_consolidation_settings_put_api.py":       "PUT /settings/consolidation",
    "test_consolidation_shipping_put_api.py":       "PUT /settings/consolidation/shipping",
    "test_deviceSettings_by_id_get_api.py":         "GET /api/settings/devices/information",
    "test_deviceSettings_delete_by_id_api.py":      "DELETE /api/settings/devices/{id}",
    "test_deviceSettings_get_api.py":               "GET /api/settings/devices",
    "test_deviceSettings_post_api.py":              "POST /api/settings/devices",
    "test_deviceSettings_zone_update_all_put_api.py": "PUT /api/settings/devices/zone-update-all",
    "test_flowrack_carton_flow_get_api.py":         "GET /api/settings/workstations/carton-flow",
    "test_flowrack_carton_flow_put_api.py":         "PUT /api/settings/workstations/carton-flow",
    "test_flowrack_carton_flow_zones_get_api.py":   "GET /api/settings/workstations/carton-flow/zones",
    "test_global_config_menu_get_api.py":           "GET /api/global-config/menu",
    "test_induction_settings_get_api.py":           "GET /api/settings/induction",
    "test_induction_system_put_api.py":             "PUT /api/settings/induction/system",
    "test_induction_pick_put_api.py":               "PUT /api/settings/induction/pick",
    "test_induction_putaway_put_api.py":            "PUT /api/settings/induction/putaway",
    "test_induction_print_put_api.py":              "PUT /api/settings/induction/print",
    "test_induction_misc_put_api.py":               "PUT /api/settings/induction/misc",
    "test_induction_reel_tracking_put_api.py":      "PUT /api/settings/induction/reel-tracking",
    "test_induction_pick_tote_induction_put_api.py":"PUT /api/settings/induction/pick-tote-induction",
    "test_induction_auto_print_putaway_put_api.py": "PUT /api/settings/induction/auto-print-putaway",
    "test_lookup_get_api.py":                       "GET /api/settings/lookup/{listName}",
    "test_lookup_post_api.py":                      "POST /api/settings/lookup/{listName}",
    "test_lookup_put_api.py":                       "PUT /api/settings/lookup/{listName}/{id}",
    "test_lookup_delete_api.py":                    "DELETE /api/settings/lookup/{id}",
    "test_lookup_entry_get_api.py":                 "GET /api/settings/lookup/entry/{listKey}",
    "test_lookup_entry_post_api.py":                "POST /api/settings/lookup/entry/{listKey}",
    "test_lookup_entry_put_api.py":                 "PUT /api/settings/lookup/entry/{listKey}/{id}",
    "test_lookup_entry_delete_api.py":              "DELETE /api/settings/lookup/entry/{id}",
    "test_order_manager_settings_get_api.py":       "GET /api/settings/order-manager",
    "test_order_manager_settings_put_api.py":       "PUT /api/settings/order-manager",
    "test_pod_setup_get_api.py":                    "GET /api/settings/system/pod-setup",
    "test_pod_setup_put_api.py":                    "PUT /api/settings/system/pod-setup",
    "test_pod_setup_patch_api.py":                  "PATCH /api/settings/system/pod-setup",
    "test_system_company_info_get_api.py":          "GET /api/settings/system/company-info",
    "test_system_company_info_put_api.py":          "PUT /api/settings/system/company-info",
    "test_system_logic_settings_get_api.py":        "GET /api/settings/system/system-logic-settings",
    "test_workstation_preferences_setup_get_api.py":"GET /api/settings/workstations/setup",
    "test_workstation_preferences_put_api.py":      "PUT /api/settings/workstations",
    "test_workstation_preferences_tote_management_put_api.py": "PUT /api/settings/workstations/tote-management",
    "test_workstation_preferences_location_assignment_put_api.py": "PUT /api/settings/workstations/location-assignment",
    "test_printer_by_id_get_api.py":                "GET /api/settings/printers/{id}",
    "test_printer_put_api.py":                      "PUT /api/settings/printers/{id}",
    "test_printer_service_status_get_api.py":       "GET /api/settings/printers/service/status",
    "test_printers_delete_api.py":                  "DELETE /api/settings/printers/{id}",
    "test_printers_get_api.py":                     "GET /api/settings/printers",
    "test_printers_post_api.py":                    "POST /api/settings/printers",
    "test_workstations_by_id_put_api.py":           "PUT /api/workstations/{id}",
    "test_workstations_delete_by_id_api.py":        "DELETE /api/workstations/{id}",
    "test_workstations_get_api.py":                 "GET /api/workstations",
    "test_workstations_post_api.py":                "POST /api/workstations",

    # ── BulkPro Service (new files) ───────────────────────────────────
    "test_bulkpro_application_master_get_api.py":   "GET /api/settings/applications",
    "test_bulkpro_application_master_by_id_get_api.py": "GET /api/settings/applications/{id}",
    "test_bulkpro_application_master_put_api.py":   "PUT /api/settings/applications/{id}",
    "test_bulkpro_param_by_name_get_api.py":        "GET /api/settings/params/{paramName}",
    "test_bulkpro_param_delete_api.py":             "DELETE /api/settings/params/{id}",
    "test_bulkpro_param_delete_by_app_name_api.py": "DELETE /api/settings/params",
    "test_bulkpro_params_paged_get_api.py":         "GET /api/settings/params/paged",
    "test_bulkpro_workstation_delete_api.py":       "DELETE /api/workstations/{id}",
    "test_bulkpro_workstation_post_api.py":         "POST /api/workstations",
    "test_bulkrpo_workstation_put_api.py":          "PUT /api/workstations/{id}",
}

# ======================================================================
# Non-API test files: unit / config tests that have no HTTP endpoint.
# These are excluded from the "Not mapped" count and shown separately.
# ======================================================================
_NON_API_FILES: frozenset = frozenset({
    "test_config.py",
    "test_validators.py",
})


class CoverageMetricsReport:
    """
    Collects test results during the pytest session and generates a
    comprehensive enterprise-grade API automation dashboard HTML report.

    Thread-safety note: class-level lists are fine for single-process pytest runs.
    For parallel pytest-xdist runs, switch _results to a multiprocessing.Manager list.
    """

    _results: list = []
    # Framework-wide inventory collected via AST scanning of all test files.
    # Populated once per generate() call — independent of which tests were executed.
    _framework_inventory: list = []
    # Execution timing: set by conftest when session starts/ends
    _session_start_time: float = 0.0
    _session_end_time: float = 0.0

    # ------------------------------------------------------------------ #
    # Classification helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _classify_service(nodeid: str) -> str:
        """Derive service name from the test node-ID path."""
        nid = nodeid.lower()
        if "bulkpro_service" in nid:
            return "BulkPro Service"
        if "order_service" in nid:
            return "Order Service"
        if "settings_service" in nid:
            return "Settings Service"
        if "/auth/" in nid or "\\auth\\" in nid:
            return "Auth Service"
        return "Other"

    @staticmethod
    def _classify_http_method(markers: list) -> str:
        """Derive HTTP method from pytest markers."""
        method_markers = {"get", "post", "put", "patch", "delete"}
        for m in markers:
            if m in method_markers:
                return m.upper()
        return "Unknown"

    @staticmethod
    def _classify_scenarios(test_name: str, markers: list) -> list:
        """
        Classify a test into one or more scenario types (multi-label).

        Returns a list that may contain any combination of:
          Security, Performance, Smoke, Regression, Negative, Validation, Positive
        """
        name = test_name.lower()
        scenarios: list = []

        # ── Security ──────────────────────────────────────────────────
        security_kw = ["without_auth", "unauthorized", "forbidden", "sql_injection",
                       "invalid_token", "missing_token"]
        if "security" in markers or any(kw in name for kw in security_kw):
            scenarios.append("Security")

        # ── Performance ───────────────────────────────────────────────
        perf_kw = ["response_time", "performance"]
        if "performance" in markers or any(kw in name for kw in perf_kw):
            scenarios.append("Performance")

        # ── Smoke ─────────────────────────────────────────────────────
        if "smoke" in markers:
            scenarios.append("Smoke")

        # ── Regression ────────────────────────────────────────────────
        if "regression" in markers:
            scenarios.append("Regression")

        # ── Negative ──────────────────────────────────────────────────
        negative_kw = [
            "invalid", "missing", "empty", "error", "not_found", "null",
            "blank", "duplicate", "malformed", "no_body", "without",
            "returns_400", "returns_401", "returns_403", "returns_404",
            "returns_409", "returns_415", "returns_422", "returns_500",
            "non_existing", "non-existing",
        ]
        if any(kw in name for kw in negative_kw):
            scenarios.append("Negative")

        # ── Validation / Schema ───────────────────────────────────────
        validation_kw = [
            "structure", "schema", "data_type", "data_types", "field_validation",
            "verify", "validation", "response_structure", "data_fields",
            "fields_present", "sections_present", "fields_match",
        ]
        if any(kw in name for kw in validation_kw):
            scenarios.append("Validation")

        # ── Positive — everything that isn't negative/validation/security ──
        if not scenarios or scenarios == ["Smoke"] or scenarios == ["Regression"] \
                or set(scenarios) <= {"Smoke", "Regression"}:
            scenarios.append("Positive")

        # Deduplicate while preserving order
        seen: set = set()
        deduped: list = []
        for s in scenarios:
            if s not in seen:
                seen.add(s)
                deduped.append(s)
        return deduped

    @staticmethod
    def _extract_file_name(nodeid: str) -> str:
        """Extract the test file name (without directory) from a node ID."""
        return Path(nodeid.split("::")[0]).name

    @staticmethod
    def _derive_endpoint(file_name: str, markers: list) -> str:
        """
        Derive the API endpoint label for a test.

        Priority:
          1. ``endpoint`` marker value  (e.g. @pytest.mark.endpoint("POST /api/orders"))
          2. FILE_TO_ENDPOINT fallback map — first entry used when value is a list
          3. "Unknown"

        When _FILE_TO_ENDPOINT[file_name] is a list[str], the first element is
        returned so that Section 3B and Section 4 display the primary endpoint
        for the file (backward-compatible with all existing callers).

        TODO: Once all test classes/functions carry @pytest.mark.endpoint(...),
              the fallback map can be removed.
        """
        for m in markers:
            if isinstance(m, tuple) and m[0] == "endpoint":
                return m[1]
            if isinstance(m, str) and m.startswith("endpoint:"):
                return m[len("endpoint:"):]
        raw = _FILE_TO_ENDPOINT.get(file_name, "Unknown")
        # If the value is a list, return the first entry for display purposes.
        if isinstance(raw, list):
            return raw[0] if raw else "Unknown"
        return raw

    # ------------------------------------------------------------------ #
    # Data collection
    # ------------------------------------------------------------------ #

    @classmethod
    def set_session_start(cls) -> None:
        """Record session start time. Called from conftest.pytest_sessionstart."""
        cls._session_start_time = time.time()

    @classmethod
    def set_session_end(cls) -> None:
        """Record session end time. Called from conftest.pytest_sessionfinish."""
        cls._session_end_time = time.time()

    @classmethod
    def add_result(
        cls,
        nodeid: str,
        outcome: str,
        markers: list,
        endpoint: str = "",
    ) -> None:
        """
        Record a single test result.

        Args:
            nodeid:   Pytest node ID  (e.g. tests/order_service/test_x.py::Class::test_y)
            outcome:  'passed' | 'failed' | 'skipped'
            markers:  List of marker name strings (or (name, arg) tuples for
                      parametrised markers like ``endpoint``)
            endpoint: Optional explicit endpoint string. When provided it takes
                      priority over marker / file-name derivation.
        """
        test_name = nodeid.split("::")[-1] if "::" in nodeid else nodeid
        file_name = cls._extract_file_name(nodeid)
        service   = cls._classify_service(nodeid)
        method    = cls._classify_http_method(markers)
        scenarios = cls._classify_scenarios(test_name, markers)

        if not endpoint:
            endpoint = cls._derive_endpoint(file_name, markers)

        cls._results.append({
            "nodeid": nodeid,
            "test_name": test_name,
            "file_name": file_name,
            "service": service,
            "endpoint": endpoint,
            "http_method": method,
            "scenarios": scenarios,
            "outcome": outcome,

            # Explicit pytest markers
            "is_api": "api" in markers,
            "is_smoke": "smoke" in markers,
            "is_regression": "regression" in markers,

            "is_security": (
                "security" in markers
                or any(
                    keyword in test_name.lower()
                    for keyword in [
                        "without_auth",
                        "unauthorized",
                        "forbidden",
                        "sql_injection",
                        "invalid_token",
                        "missing_token",
                    ]
                )
            ),
        })

    @classmethod
    def reset(cls) -> None:
        """Clear all report state, primarily for unit tests."""
        cls._results = []
        cls._framework_inventory = []
        cls._documented_inventory = {}
        cls._api_inventory_metrics = {}
        cls._undocumented_automated = []
        cls._session_start_time = 0.0
        cls._session_end_time = 0.0

    # ------------------------------------------------------------------ #
    # Framework-wide inventory (AST-based, run-independent)
    # ------------------------------------------------------------------ #

    @staticmethod
    def _extract_ast_markers(decorator_list: list) -> list:
        """
        Extract pytest marker names from a list of AST decorator nodes.

        Handles two forms:
          @pytest.mark.smoke                      → 'smoke'
          @pytest.mark.endpoint("POST /api/x")   → 'endpoint'  (name only)
        """
        markers: list = []
        for dec in decorator_list:
            # @pytest.mark.xxx  — bare Attribute node
            if (
                isinstance(dec, ast.Attribute)
                and isinstance(dec.value, ast.Attribute)
                and dec.value.attr == "mark"
                and isinstance(dec.value.value, ast.Name)
                and dec.value.value.id == "pytest"
            ):
                markers.append(dec.attr)

            # @pytest.mark.xxx(...)  — Call node wrapping Attribute
            elif (
                isinstance(dec, ast.Call)
                and isinstance(dec.func, ast.Attribute)
                and isinstance(dec.func.value, ast.Attribute)
                and dec.func.value.attr == "mark"
                and isinstance(dec.func.value.value, ast.Name)
                and dec.func.value.value.id == "pytest"
            ):
                markers.append(dec.func.attr)

        return markers

    @staticmethod
    def _extract_endpoint_from_ast_decorators(decorator_list: list) -> str:
        """
        Extract the endpoint string from @pytest.mark.endpoint("METHOD /path").

        Returns the first endpoint string found, or "" if not present.
        """
        for dec in decorator_list:
            if (
                isinstance(dec, ast.Call)
                and isinstance(dec.func, ast.Attribute)
                and dec.func.attr == "endpoint"
                and isinstance(dec.func.value, ast.Attribute)
                and dec.func.value.attr == "mark"
                and isinstance(dec.func.value.value, ast.Name)
                and dec.func.value.value.id == "pytest"
                and dec.args
                and isinstance(dec.args[0], ast.Constant)
            ):
                return str(dec.args[0].value)
        return ""

    @classmethod
    def collect_framework_inventory(cls) -> None:
        """
        Scan ALL test_*.py files in the tests/ directory using AST parsing.

        Populates cls._framework_inventory with one record per test function,
        independent of which tests were selected for the current execution.
        This is used by Section 2 (Automation Coverage Summary) and
        Section 3B (Test Case Coverage by Endpoint) to show complete
        framework-level counts that never change based on the run scope.

        Design notes:
          - Pure filesystem + AST scan — no subprocess, no double execution.
          - Skips files that cannot be parsed (SyntaxError / encoding issues).
          - Combines class-level and method-level markers (union).
          - Endpoint: marker > _FILE_TO_ENDPOINT fallback > "Not mapped".
          - Called once from generate() at the start of report generation.
        """
        inventory: list = []
        tests_dir = Path("tests")
        if not tests_dir.exists():
            cls._framework_inventory = inventory
            return

        for test_file in sorted(tests_dir.rglob("test_*.py")):
            try:
                source = test_file.read_text(encoding="utf-8", errors="replace")
                tree   = ast.parse(source, filename=str(test_file))
            except (SyntaxError, OSError, ValueError):
                continue

            # Build a POSIX-style relative path for nodeid construction
            try:
                rel_path = test_file.relative_to(Path(".")).as_posix()
            except ValueError:
                rel_path = test_file.as_posix()

            file_name = test_file.name

            for node in ast.walk(tree):
                if not (isinstance(node, ast.ClassDef) and node.name.startswith("Test")):
                    continue

                # Class-level markers and endpoint
                class_markers  = cls._extract_ast_markers(node.decorator_list)
                class_endpoint = cls._extract_endpoint_from_ast_decorators(
                    node.decorator_list
                )

                for item in node.body:
                    if not (
                        isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and item.name.startswith("test_")
                    ):
                        continue

                    # Method-level markers and endpoint
                    method_markers = cls._extract_ast_markers(
                        item.decorator_list
                    )

                    method_endpoint = cls._extract_endpoint_from_ast_decorators(
                        item.decorator_list
                    )

                    # Union of class + method markers
                    all_markers: list = []
                    seen_markers: set = set()

                    for marker in method_markers + class_markers:
                        if marker not in seen_markers:
                            seen_markers.add(marker)
                            all_markers.append(marker)

                    # Endpoint priority:
                    # method marker > class marker > file fallback
                    # When _FILE_TO_ENDPOINT value is a list, use the first
                    # entry as the display endpoint (primary endpoint).
                    _fallback = _FILE_TO_ENDPOINT.get(file_name, "Not mapped")
                    if isinstance(_fallback, list):
                        _fallback = _fallback[0] if _fallback else "Not mapped"
                    endpoint = method_endpoint or class_endpoint or _fallback

                    # Build synthetic nodeid matching pytest format
                    nodeid = f"{rel_path}::{node.name}::{item.name}"

                    service = cls._classify_service(nodeid)
                    method = cls._classify_http_method(all_markers)
                    scenarios = cls._classify_scenarios(
                        item.name,
                        all_markers,
                    )

                    inventory.append({
                        "nodeid": nodeid,
                        "test_name": item.name,
                        "file_name": file_name,
                        "service": service,
                        "endpoint": endpoint,
                        "http_method": method,
                        "scenarios": scenarios,

                        # Explicit pytest markers
                        "is_api": "api" in all_markers,
                        "is_smoke": "smoke" in all_markers,
                        "is_regression": "regression" in all_markers,

                        "is_security": (
                            "security" in all_markers
                            or any(
                                keyword in item.name.lower()
                                for keyword in [
                                    "without_auth",
                                    "unauthorized",
                                    "forbidden",
                                    "sql_injection",
                                    "invalid_token",
                                    "missing_token",
                                ]
                            )
                        ),

                        # Scenario classifications
                        "is_positive": "Positive" in scenarios,
                        "is_negative": "Negative" in scenarios,
                        "is_validation": "Validation" in scenarios,
                        "is_performance": "Performance" in scenarios,
                    })

        cls._framework_inventory = inventory

    # ------------------------------------------------------------------ #
    # Aggregation helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _aggregate(records: list) -> dict:
        """Aggregate a list of result dicts into totals."""
        total   = len(records)
        passed  = sum(1 for r in records if r["outcome"] == "passed")
        failed  = sum(1 for r in records if r["outcome"] == "failed")
        skipped = sum(1 for r in records if r["outcome"] == "skipped")
        pass_pct = round((passed / total) * 100, 1) if total else 0.0
        return {"total": total, "passed": passed, "failed": failed,
                "skipped": skipped, "pass_pct": pass_pct}

    @staticmethod
    def _pct_color(pct: float) -> str:
        if pct >= 90:
            return _GREEN
        if pct >= 70:
            return _AMBER
        return _RED

    @staticmethod
    def _pct_badge(pct: float) -> str:
        """Return a coloured inline badge for a percentage value."""
        color = _GREEN if pct >= 90 else (_AMBER if pct >= 70 else _RED)
        return (
            f"<span style='display:inline-block;padding:2px 10px;"
            f"border-radius:12px;font-size:12px;font-weight:700;"
            f"background:{color}20;color:{color};border:1px solid {color}'>"
            f"{pct}%</span>"
        )

    @staticmethod
    def _progress_bar(pct: float, height: str = "8px") -> str:
        """Return an HTML progress bar for a percentage value."""
        color = _GREEN if pct >= 90 else (_AMBER if pct >= 70 else _RED)
        return (
            f"<div style='background:#e8eaf6;border-radius:4px;height:{height};"
            f"width:100%;overflow:hidden'>"
            f"<div style='width:{min(pct,100)}%;background:{color};"
            f"height:100%;border-radius:4px;transition:width 0.4s'></div>"
            f"</div>"
        )

    @staticmethod
    def _format_duration(seconds: float) -> str:
        """Format a duration in seconds as mm:ss or hh:mm:ss."""
        if seconds <= 0:
            return "N/A"
        seconds = int(seconds)
        h, rem = divmod(seconds, 3600)
        m, s   = divmod(rem, 60)
        if h:
            return f"{h}h {m:02d}m {s:02d}s"
        return f"{m}m {s:02d}s"

    # ------------------------------------------------------------------ #
    # API Inventory Engine — Markdown parser + comparator
    # ------------------------------------------------------------------ #

    # Markdown files that serve as the source of truth for documented APIs.
    # Paths are relative to the project root (where pytest is run from).
    _MARKDOWN_FILES: tuple = (
        "docs/API-Endpoint-Ticket-Mapping 1.md",
        "docs/API-Endpoint-Ticket-Mapping-Sprint8-9.md",
        "docs/API-Endpoint-Ticket-Mapping-Sprint10.md",
    )

    # Populated by collect_documented_inventory() — keyed by
    # "METHOD /normalized/path" (lowercase, typed constraints stripped).
    _documented_inventory: dict = {}

    # Populated by compute_api_inventory_metrics() — the 7 required metrics.
    _api_inventory_metrics: dict = {}

    # Populated by compute_api_inventory_metrics() — list of undocumented
    # automated endpoint dicts for rendering in Section 3C.
    _undocumented_automated: list = []

    # ── Path normalisation ─────────────────────────────────────────────

    @staticmethod
    def _normalize_endpoint_path(raw_path: str) -> str:
        """
        Normalise an endpoint path for inventory comparison.

        Rules applied:
          1. Strip leading/trailing whitespace and backtick/quote wrappers.
          2. Ensure a leading slash.
          3. Strip typed route constraints: {id:guid} → {id}, {id:int} → {id}.
          4. Normalise all path-parameter names to a common placeholder so
             that /by-code/{workstationCode} and /by-code/{code} compare equal.
             All {anything} → {param}.
          5. Lowercase the whole path.
          6. Strip annotation suffixes in parentheses: " (old)", " (BulkPro)",
             " (GETDSNAMESLIST)", etc.
        """
        path = raw_path.strip().strip('`"\'')
        # Strip annotation suffix: " (anything)"
        path = re.sub(r'\s*\([^)]+\)\s*$', '', path).strip()
        # Add leading slash if missing
        if path and not path.startswith('/'):
            path = '/' + path
        # Strip typed constraints: {name:type} → {name}
        path = re.sub(r'\{(\w+):[^}]+\}', r'{\1}', path)
        # Normalise ALL path params to {param} for comparison
        path = re.sub(r'\{[^}]+\}', '{param}', path)
        return path.lower()

    @staticmethod
    def _infer_service_from_path(method: str, path: str) -> str:
        """
        Infer the service name from an endpoint path.

        Used to classify undocumented automated endpoints that have no
        markdown entry and therefore no explicit service mapping.
        """
        p = path.lower()
        if '/inventory/' in p or p.startswith('/inventory'):
            return "Inventory Service"
        if "/auth/v1/" in p:
            return "IAM Service"
        if '/api/auth/' in p or '/connect/token' in p:
            return "Auth Service"
        if '/api/orders' in p or '/api/orderlines' in p or '/api/v2/orders' in p:
            return "Order Service"
        if '/api/device/' in p or '/api/login/loginapi' in p:
            return "BulkPro Service"
        if '/api/v1/employee/' in p:
            return "BulkPro Service"
        if p.startswith('/settings/') and not p.startswith('/settings/consolidation') \
                and not p.startswith('/settings/devices') \
                and not p.startswith('/settings/printers'):
            return "BulkPro Service"
        if p.startswith('/api/workstations'):
            return "BulkPro Service"

        if '/settings/' in p or '/api/settings/' in p or '/api/global-config/' in p:
            return "Settings Service"
        return "Other"

    # ── Markdown parser ────────────────────────────────────────────────

    @classmethod
    def collect_documented_inventory(cls) -> None:
        """
        Parse all markdown API mapping files and build the documented
        endpoint inventory.

        Populates cls._documented_inventory:
          Key:   "METHOD /normalized/path"  (comparison-normalised)
          Value: {
              "method":      "GET",
              "raw_path":    "/api/settings/devices/{id:guid}",
              "display_key": "GET /api/settings/devices/{id}",
              "ticket":      "PLN-2349",
              "sprint":      "Sprint 8",
              "source_file": "API-Endpoint-Ticket-Mapping-Sprint8-9.md",
              "service":     "Settings Service",
          }

        Called once from generate() before compute_api_inventory_metrics().
        """
        inventory: dict = {}
        table_row_re = re.compile(
            r'\|\s*(GET|POST|PUT|PATCH|DELETE)\s*\|\s*`?([^|`\n]+?)`?\s*'
            r'\|([^|\n]*)\|([^|\n]*)\|',
            re.IGNORECASE,
        )

        for md_path in cls._MARKDOWN_FILES:
            p = Path(md_path)
            if not p.exists():
                continue
            try:
                content = p.read_text(encoding='utf-8', errors='replace')
            except OSError:
                continue

            for m in table_row_re.finditer(content):
                method     = m.group(1).upper()
                raw_path   = m.group(2).strip()
                ticket_col = m.group(3).strip()
                sprint_col = m.group(4).strip()

                # Skip header rows and placeholder rows
                raw_lower = raw_path.lower()
                if raw_lower in ('endpoint', 'path', '/endpoint', '/path', ''):
                    continue

                # Normalise for comparison
                norm_path = cls._normalize_endpoint_path(raw_path)
                if not norm_path or norm_path in ('/', ''):
                    continue

                comp_key = method + ' ' + norm_path

                # Only keep first occurrence (earliest markdown file wins)
                if comp_key in inventory:
                    continue

                # Extract ticket
                ticket_m = re.search(r'PLN-\d+', ticket_col)
                ticket   = ticket_m.group(0) if ticket_m else ''

                # Extract sprint
                sprint_m = re.search(r'Sprint\s*(\d+)', sprint_col, re.IGNORECASE)
                sprint   = 'Sprint ' + sprint_m.group(1) if sprint_m else ''

                # Build a clean display path (strip typed constraints only)
                display_path = re.sub(r'\{(\w+):[^}]+\}', r'{\1}', raw_path.strip())
                if display_path and not display_path.startswith('/'):
                    display_path = '/' + display_path

                # Infer service from path
                service = cls._infer_service_from_path(method, display_path)

                inventory[comp_key] = {
                    'method':      method,
                    'raw_path':    raw_path,
                    'display_key': method + ' ' + display_path,
                    'ticket':      ticket,
                    'sprint':      sprint,
                    'source_file': p.name,
                    'service':     service,
                }

        cls._documented_inventory = inventory

    # ── Comparator + metrics calculator ───────────────────────────────

    @classmethod
    def compute_api_inventory_metrics(cls) -> dict:
        """

        Compare the automated endpoint inventory from _FILE_TO_ENDPOINT
        against the documented inventory from markdown files.
        and compute the 7 required metrics.

        Returns a dict with keys:
          documented_count          — unique documented endpoints (markdown)
          automated_count           — unique automated endpoints (framework)
          automated_matching_docs   — automated endpoints that match markdown
          undocumented_automated    — automated endpoints NOT in any markdown
          overall_inventory         — union of documented + automated
          pending_documented        — documented but not yet automated
          overall_coverage_pct      — automated / overall_inventory * 100
          documented_coverage_pct   — matching_docs / documented_count * 100

        Also populates cls._undocumented_automated (list of dicts for Section 3C).
        Also stores the result in cls._api_inventory_metrics.
        """
        doc_inv  = cls._documented_inventory      # keyed by "METHOD /norm/path"
        doc_keys = set(doc_inv.keys())             # comparison-normalised keys

        # ── Build automated endpoint set ──────────────────────────────
        # Automated API source of truth: _FILE_TO_ENDPOINT values.
        # SPRINT_DATA is reporting metadata only and must not add automated APIs.
        # Each entry: (method, norm_path, display_key, source_files)
        automated_raw: dict = {}  # comp_key → {method, norm_path, display_key, sources}

        # Build reverse map: primary endpoint string → [file names]
        #
        # Convention (already applied in _derive_endpoint()):
        #   - str  value → that string is the primary endpoint
        #   - list value → FIRST element is the primary endpoint;
        #                  subsequent elements are helper endpoints used
        #                  for setup, verification, restore, or cleanup
        #                  and must NOT be counted as Automated APIs.
        #
        # This ensures that helper calls such as GET-after-PUT (persistence
        # verification), POST setup fixtures, and DELETE teardowns are not
        # inflating the automated API count.
        ep_to_files: dict = defaultdict(list)
        for fname, ep_value in _FILE_TO_ENDPOINT.items():
            primary_ep = ep_value[0] if isinstance(ep_value, list) else ep_value
            ep_to_files[primary_ep].append(fname)

        def _add_automated(method: str, raw_ep: str, source_files: list) -> None:
            """Add one automated endpoint to the working set."""
            # Strip annotation suffixes for comparison
            clean_ep = re.sub(r'\s*\([^)]+\)\s*$', '', raw_ep).strip()
            norm     = cls._normalize_endpoint_path(clean_ep)
            if not norm or norm in ('/', ''):
                return
            # Build display key: method + cleaned path (typed constraints stripped)
            display_path = re.sub(r'\{(\w+):[^}]+\}', r'{\1}', clean_ep)
            if display_path and not display_path.startswith('/'):
                display_path = '/' + display_path
            comp_key = method + ' ' + norm
            if comp_key not in automated_raw:
                automated_raw[comp_key] = {
                    'method':      method,
                    'norm_path':   norm,
                    'display_key': method + ' ' + display_path,
                    'sources':     list(source_files),
                    'raw_ep':      raw_ep,
                }
            else:
                # Merge source files
                existing = automated_raw[comp_key]['sources']
                for f in source_files:
                    if f not in existing:
                        existing.append(f)

        # Process _FILE_TO_ENDPOINT — each individual ep_str is already expanded
        for ep_str, files in ep_to_files.items():
            parts = ep_str.split(' ', 1)
            if len(parts) == 2 and parts[0].upper() in {'GET', 'POST', 'PUT', 'PATCH', 'DELETE'}:
                _add_automated(parts[0].upper(), parts[1], files)

        # ------------------------------------------------------------------
        # Automated inventory is derived ONLY from the automation framework.
        #
        # SPRINT_DATA is reporting metadata only.
        # It must NOT contribute endpoints to the automated inventory,
        # otherwise sprint planning data inflates automation coverage.
        # ------------------------------------------------------------------       

        # ── Compare automated vs documented ───────────────────────────
        matching:      list = []
        undocumented:  list = []

        for comp_key, info in sorted(automated_raw.items()):
            if comp_key in doc_keys:
                matching.append(comp_key)
            else:
                undocumented.append({
                    'comp_key':    comp_key,
                    'method':      info['method'],
                    'display_key': info['display_key'],
                    'raw_ep':      info['raw_ep'],
                    'sources':     info['sources'],
                    'service':     cls._infer_service_from_path(
                        info['method'], info['display_key']
                    ),
                })

        # ── Pending documented (documented but not automated) ─────────
        pending: list = []
        for dk, doc_info in sorted(doc_inv.items()):
            if dk not in automated_raw:
                pending.append({
                    'comp_key':    dk,
                    'display_key': doc_info['display_key'],
                    'ticket':      doc_info['ticket'],
                    'sprint':      doc_info['sprint'],
                    'service':     doc_info['service'],
                })

        # ── Metrics ───────────────────────────────────────────────────
        doc_count       = len(doc_keys)
        auto_count      = len(automated_raw)
        matching_count  = len(matching)
        undoc_count     = len(undocumented)
        overall_inv     = doc_count + undoc_count   # union = doc + extra automated
        pending_count   = len(pending)

        overall_cov_pct = round(auto_count / overall_inv * 100, 1) if overall_inv else 0.0
        doc_cov_pct     = round(matching_count / doc_count * 100, 1) if doc_count else 0.0

        metrics = {
            "documented_count":        doc_count,
            "automated_count":         auto_count,
            "automated_matching_docs": matching_count,
            "undocumented_automated":  undoc_count,
            "overall_inventory":       overall_inv,
            "pending_documented":      pending_count,
            "overall_coverage_pct":    overall_cov_pct,
            "documented_coverage_pct": doc_cov_pct,
            "pending_list":            pending,
        }

        cls._undocumented_automated = undocumented
        cls._api_inventory_metrics = metrics

        if undoc_count > 0:
            import warnings
            warnings.warn(
                f"[CoverageMetricsReport] {undoc_count} automated endpoint(s) are not "
                f"present in any developer mapping file. See Section 3C of the dashboard "
                f"report for the full list.",
                UserWarning,
                stacklevel=2,
            )

            print("\n" + "=" * 100)
            print("API INVENTORY DEBUG")
            print("=" * 100)
            print(f"Mapped test files          : {len(_FILE_TO_ENDPOINT)}")
            print(f"Unique automated endpoints : {len(automated_raw)}")
            print(f"Matching Markdown          : {matching_count}")
            print(f"Not in Markdown            : {undoc_count}")
            print("-" * 100)

            for endpoint_key, endpoint_info in sorted(automated_raw.items()):
                source_files = endpoint_info["sources"]

                if len(source_files) > 1:
                    print(f"\nDUPLICATE ENDPOINT: {endpoint_key}")
                    for source_file in source_files:
                        print(f"  - {source_file}")

            print("=" * 100 + "\n")

            return metrics

    # ------------------------------------------------------------------ #
    # Dynamic Swagger Integration
    # ------------------------------------------------------------------ #

    # Cached Swagger results so we only fetch once per session.
    _swagger_delivered: dict = {}

    @classmethod
    def _fetch_swagger_delivered_counts(cls) -> None:
        """
        Fetch delivered API counts from Swagger and dynamically update
        API_COVERAGE_DATA with live Swagger data.

        Rules:
          - Each Swagger spec belongs to EXACTLY one service.
          - Every operation is counted under its source service only.
          - No splitting, no reclassification by path prefix.
          - If Swagger is unreachable, uses cache (with timestamp warning).
          - If no cache, marks as unavailable — never falls back to hardcoded.
          - Automated APIs are calculated by comparing framework endpoints
            against Swagger operations using exact Method + Path matching.
          - Duplicate automation (multiple test files → same API) does NOT
            inflate the automated count.

        Called once from generate() before building sections.
        """
        global API_COVERAGE_DATA

        try:
            swagger_results = _fetch_swagger_delivered()
            cls._swagger_delivered = swagger_results
        except Exception as exc:
            logging.getLogger(__name__).warning(
                f"Swagger fetch failed entirely: {exc}"
            )
            cls._swagger_delivered = {}
            return

        # ── Build the complete Swagger operation set ───────────────────
        # Key: "METHOD /exact/path" (exact Swagger path, case-sensitive)
        # Value: service name
        swagger_ops: dict = {}  # operation_id → service
        for svc, info in swagger_results.items():
            if info.get("source") == "unavailable":
                continue
            for api_op in info.get("apis", []):
                swagger_ops[api_op] = svc

        # ── Build the automated endpoint set from _FILE_TO_ENDPOINT ───
        # Each primary endpoint from _FILE_TO_ENDPOINT is one automated API.
        # Duplicate test files mapping to the same endpoint count as 1.
        automated_ops: dict = {}  # operation_id → [test_files]
        for fname, ep_value in _FILE_TO_ENDPOINT.items():
            primary_ep = ep_value[0] if isinstance(ep_value, list) else ep_value
            if primary_ep not in automated_ops:
                automated_ops[primary_ep] = []
            automated_ops[primary_ep].append(fname)

        # ── Match automated endpoints against Swagger ─────────────────
        # An automated endpoint matches a Swagger API if:
        #   Method matches exactly AND
        #   Path matches (with path-param normalisation for comparison)
        automated_matched_per_service: dict = {svc: 0 for svc in swagger_results}
        duplicate_mappings: list = []

        for auto_ep, test_files in automated_ops.items():
            # Track duplicates
            if len(test_files) > 1:
                duplicate_mappings.append((auto_ep, test_files))

            # Check if this automated endpoint matches any Swagger operation
            if auto_ep in swagger_ops:
                svc = swagger_ops[auto_ep]
                automated_matched_per_service[svc] += 1

        # ── Update API_COVERAGE_DATA dynamically ──────────────────────
        # Replace delivered counts with Swagger-derived values.
        # Only update services that have Swagger data.
        for svc, info in swagger_results.items():
            if info.get("source") == "unavailable":
                continue

            delivered = info["delivered"]
            automated = automated_matched_per_service.get(svc, 0)
            pending = max(delivered - automated, 0)

            if svc in API_COVERAGE_DATA:
                API_COVERAGE_DATA[svc]["delivered"] = delivered
                API_COVERAGE_DATA[svc]["automated"] = automated
                API_COVERAGE_DATA[svc]["pending"] = pending
            else:
                API_COVERAGE_DATA[svc] = {
                    "delivered": delivered,
                    "automated": automated,
                    "pending": pending,
                }

        # ── Reconciliation validation ─────────────────────────────────
        cls._validate_reconciliation(swagger_results, duplicate_mappings)

        # ── Print dynamic terminal summary ────────────────────────────
        cls._print_terminal_summary(duplicate_mappings)

    @classmethod
    def _validate_reconciliation(cls, swagger_results: dict,
                                  duplicate_mappings: list) -> None:
        """
        Validate that all metrics reconcile before generating the report.

        Checks:
          - Service delivered sum == global delivered
          - Service automated sum == global automated
          - Service pending sum == global pending
          - Every Swagger operation classified exactly once
          - Automated APIs do not exceed delivered APIs per service
          - Coverage between 0% and 100%

        Prints clear error messages if reconciliation fails.
        """
        errors: list = []

        # Sum checks
        total_delivered = sum(v["delivered"] for v in API_COVERAGE_DATA.values())
        total_automated = sum(v["automated"] for v in API_COVERAGE_DATA.values())
        total_pending = sum(v["pending"] for v in API_COVERAGE_DATA.values())

        # Verify pending = delivered - automated for each service
        for svc, data in API_COVERAGE_DATA.items():
            expected_pending = max(data["delivered"] - data["automated"], 0)
            if data["pending"] != expected_pending:
                errors.append(
                    f"  {svc}: pending={data['pending']} but expected "
                    f"max(delivered({data['delivered']}) - automated({data['automated']}), 0) = {expected_pending}"
                )

        # Verify automated <= delivered for each service
        for svc, data in API_COVERAGE_DATA.items():
            if data["automated"] > data["delivered"]:
                errors.append(
                    f"  {svc}: automated({data['automated']}) > delivered({data['delivered']})"
                )

        # Verify global pending = sum of service pending
        expected_global_pending = sum(
            max(v["delivered"] - v["automated"], 0) for v in API_COVERAGE_DATA.values()
        )
        if total_pending != expected_global_pending:
            errors.append(
                f"  Global pending({total_pending}) != sum of service pending({expected_global_pending})"
            )

        # Coverage check
        if total_delivered > 0:
            coverage = (total_automated / total_delivered) * 100
            if coverage < 0 or coverage > 100:
                errors.append(f"  Coverage {coverage:.1f}% is outside 0-100% range")

        if errors:
            print("\n" + "!" * 80)
            print("  RECONCILIATION ERRORS — report values may be inconsistent")
            print("!" * 80)
            for err in errors:
                print(err)
            print("!" * 80 + "\n")

    @classmethod
    def _print_terminal_summary(cls, duplicate_mappings: list = None) -> None:
        """
        Print a dynamic terminal summary showing Swagger vs Framework comparison.

        Generated on every execution — shows live Swagger counts, automated
        API counts, coverage %, duplicates, and pending APIs.
        All values are derived from API_COVERAGE_DATA (already updated by Swagger).
        Global totals are ALWAYS the sum of service-level values.
        Uses ASCII-safe characters only to avoid UnicodeEncodeError on Windows.
        """
        if duplicate_mappings is None:
            duplicate_mappings = []

        print("\n" + "=" * 80)
        print("  PICKPRO 2.0 - DYNAMIC API INVENTORY SUMMARY")
        print("=" * 80)

        # Global totals = sum of service-level (guaranteed reconciliation)
        total_delivered = sum(v["delivered"] for v in API_COVERAGE_DATA.values())
        total_automated = sum(v["automated"] for v in API_COVERAGE_DATA.values())
        total_pending = sum(v["pending"] for v in API_COVERAGE_DATA.values())
        coverage_pct = round((total_automated / total_delivered) * 100, 1) if total_delivered else 0.0

        print(f"\n  {'Metric':<30} {'Value':>10}")
        print(f"  {'-'*30} {'-'*10}")
        print(f"  {'Swagger APIs (Delivered)':<30} {total_delivered:>10}")
        print(f"  {'Automated APIs':<30} {total_automated:>10}")
        print(f"  {'Pending APIs':<30} {total_pending:>10}")
        print(f"  {'Duplicate Mappings':<30} {len(duplicate_mappings):>10}")
        print(f"  {'Coverage %':<30} {coverage_pct:>9.1f}%")

        print(f"\n  {'Service':<25} {'Delivered':>10} {'Automated':>10} {'Pending':>8} {'Coverage':>10}")
        print(f"  {'-'*25} {'-'*10} {'-'*10} {'-'*8} {'-'*10}")
        for svc, data in API_COVERAGE_DATA.items():
            d = data["delivered"]
            a = data["automated"]
            p = data["pending"]
            pct = round((a / d) * 100, 1) if d else 0.0
            print(f"  {svc:<25} {d:>10} {a:>10} {p:>8} {pct:>9.1f}%")

        # Verify sum
        print(f"  {'-'*25} {'-'*10} {'-'*10} {'-'*8} {'-'*10}")
        print(f"  {'TOTAL':<25} {total_delivered:>10} {total_automated:>10} {total_pending:>8} {coverage_pct:>9.1f}%")

        # Swagger source info
        if cls._swagger_delivered:
            print(f"\n  Swagger Sources:")
            for svc, info in cls._swagger_delivered.items():
                source = info.get("source", "unknown")
                if source == "live":
                    print(f"    [OK] {svc}: {info['delivered']} APIs (live)")
                elif source == "cache":
                    print(f"    [CACHE] {svc}: {info['delivered']} APIs (cached from {info.get('fetched_at', '?')})")
                else:
                    print(f"    [FAIL] {svc}: UNAVAILABLE")

        # Duplicate mappings
        if duplicate_mappings:
            print(f"\n  Duplicate Automation Mappings ({len(duplicate_mappings)}):")
            for ep, files in duplicate_mappings[:5]:
                print(f"    {ep}")
                for f in files:
                    print(f"      - {f}")
            if len(duplicate_mappings) > 5:
                print(f"    ... and {len(duplicate_mappings) - 5} more")

        print("\n" + "=" * 80 + "\n")

    # ------------------------------------------------------------------ #
    # Section 3C — API Inventory Analysis
    # ------------------------------------------------------------------ #

    @classmethod
    def _build_section3c(cls) -> str:
        """
        Section 3C — API Inventory Analysis.

        Shows the 7 required inventory metrics as KPI tiles, then renders
        a detailed table of automated endpoints that are not present in any
        developer mapping (markdown) file.

        Data sources:
          - cls._api_inventory_metrics  (from compute_api_inventory_metrics)
          - cls._undocumented_automated (from compute_api_inventory_metrics)
          - cls._documented_inventory   (from collect_documented_inventory)

        Design constraints:
          - No changes to existing section design, layout, colours, or styling.
          - No hardcoded totals — all numbers calculated dynamically.
          - Sections 1–3B and 4–7 are untouched.
        """
        m = cls._api_inventory_metrics
        if not m:
            # Metrics not yet computed — render a placeholder
            return f"""
            <div class="section collapsible-section" id="sec3c">
                <div class="section-header" onclick="toggleSection('sec3c')">
                    <h2>🗂️ Section 3C — API Inventory Analysis</h2>
                    <span class="toggle-icon" id="sec3c-icon">▼</span>
                </div>
                <div class="section-body" id="sec3c-body">
                    <div class="note" style="padding:20px;text-align:center;color:#95a5a6">
                        Inventory metrics not available. Run <code>generate()</code> to populate.
                    </div>
                </div>
            </div>"""

        doc_count      = m['documented_count']
        auto_count     = m['automated_count']
        match_count    = m['automated_matching_docs']
        undoc_count    = m['undocumented_automated']
        overall_inv    = m['overall_inventory']
        pending_count  = m['pending_documented']
        overall_cov    = m['overall_coverage_pct']
        doc_cov        = m['documented_coverage_pct']

        overall_color  = cls._pct_color(overall_cov)
        doc_cov_color  = cls._pct_color(doc_cov)
        undoc_color    = _RED if undoc_count > 0 else _GREEN

        # ── KPI tiles ─────────────────────────────────────────────────
        kpi_html = f"""
        <div class="kpi-grid" style="margin-bottom:24px">
            <div class="kpi-card" style="border-top-color:{_TEAL}">
                <div class="kpi-icon">📄</div>
                <div class="kpi-value" style="color:{_TEAL}">{doc_count}</div>
                <div class="kpi-label">Documented Delivered APIs</div>
            </div>
            <div class="kpi-card" style="border-top-color:{_GREEN}">
                <div class="kpi-icon">🤖</div>
                <div class="kpi-value" style="color:{_GREEN}">{auto_count}</div>
                <div class="kpi-label">Automated APIs (Total)</div>
            </div>
            <div class="kpi-card" style="border-top-color:{_BLUE}">
                <div class="kpi-icon">✅</div>
                <div class="kpi-value" style="color:{_BLUE}">{match_count}</div>
                <div class="kpi-label">Automated Matching Docs</div>
            </div>
            <div class="kpi-card" style="border-top-color:{undoc_color}">
                <div class="kpi-icon">⚠️</div>
                <div class="kpi-value" style="color:{undoc_color}">{undoc_count}</div>
                <div class="kpi-label">Automated Not in Mapping</div>
            </div>
            <div class="kpi-card" style="border-top-color:{_NAVY}">
                <div class="kpi-icon">🌐</div>
                <div class="kpi-value" style="color:{_NAVY}">{overall_inv}</div>
                <div class="kpi-label">Overall Unique API Inventory</div>
            </div>
            <div class="kpi-card" style="border-top-color:{_AMBER}">
                <div class="kpi-icon">⏳</div>
                <div class="kpi-value" style="color:{_AMBER}">{pending_count}</div>
                <div class="kpi-label">Pending Documented APIs</div>
            </div>
            <div class="kpi-card" style="border-top-color:{overall_color}">
                <div class="kpi-icon">📈</div>
                <div class="kpi-value" style="color:{overall_color}">{overall_cov}%</div>
                <div class="kpi-label">Overall Automation Coverage</div>
                <div style="margin-top:8px">{cls._progress_bar(overall_cov)}</div>
            </div>
            <div class="kpi-card" style="border-top-color:{doc_cov_color}">
                <div class="kpi-icon">📋</div>
                <div class="kpi-value" style="color:{doc_cov_color}">{doc_cov}%</div>
                <div class="kpi-label">Documented Coverage</div>
                <div style="margin-top:8px">{cls._progress_bar(doc_cov)}</div>
            </div>
        </div>"""

        # ── Metrics explanation note ───────────────────────────────────
        metrics_note = f"""
        <div class="note" style="padding:12px 16px;background:#f0f4ff;
            border-left:4px solid {_NAVY};border-radius:4px;margin-bottom:20px">
            <strong>📐 How these metrics are calculated:</strong><br>
            <strong>Documented Delivered APIs</strong> = unique endpoints extracted from all
            <code>docs/API-Endpoint-Ticket-Mapping*.md</code> files.<br>
            <strong>Automated APIs</strong> = unique endpoints exercised by the automation
            framework (from <code>_FILE_TO_ENDPOINT</code> + <code>SPRINT_DATA</code>).<br>
            <strong>Overall Unique API Inventory</strong> = union of documented + automated
            (documented + undocumented automated).<br>
            <strong>Overall Automation Coverage</strong> = Automated APIs ÷ Overall Inventory × 100.<br>
            <strong>Documented Coverage</strong> = Automated matching Markdown ÷ Documented
            Delivered APIs × 100.<br>
            <em>Endpoint normalisation: typed route constraints stripped, path parameters
            unified to <code>{{param}}</code>, lowercased.</em>
        </div>"""

        # ── Undocumented automated APIs table ─────────────────────────
        undoc_list = cls._undocumented_automated

        if not undoc_list:
            undoc_section = f"""
            <div style="padding:20px;text-align:center;background:#f0fdf4;
                border-radius:8px;border:1px solid {_GREEN}">
                <div style="font-size:32px">✅</div>
                <div style="font-weight:700;color:{_GREEN};margin-top:8px">
                    All automated endpoints are present in the developer mapping files.
                </div>
                <div class="note" style="margin-top:4px">
                    No undocumented automated APIs detected.
                </div>
            </div>"""
        else:
            method_colors = {
                'GET': _GREEN, 'POST': _BLUE, 'PUT': _ORANGE,
                'PATCH': _PURPLE, 'DELETE': _RED,
            }

            # Build reverse lookup: source_file → sprint (from _FILE_TO_ENDPOINT + SPRINT_DATA)
            # For source files, derive sprint from SPRINT_DATA by matching endpoint
            sprint_by_ep: dict = {}
            for sprint_entry in SPRINT_DATA:
                sprint_label = sprint_entry.get('sprint', '')
                for api in sprint_entry.get('apis', []):
                    raw = api.get('endpoint', '')
                    clean = re.sub(r'\s*\([^)]+\)\s*$', '', raw).strip()
                    norm  = cls._normalize_endpoint_path(clean)
                    meth  = api.get('method', '').upper()
                    ck    = meth + ' ' + norm
                    if ck not in sprint_by_ep:
                        sprint_by_ep[ck] = sprint_label

            # Group by service for organised display
            by_service: dict = defaultdict(list)
            for item in undoc_list:
                by_service[item['service']].append(item)

            rows_html = ""
            for svc in sorted(by_service.keys()):
                # Service group header
                rows_html += f"""
                <tr>
                    <td colspan="6" style="background:{_NAVY};color:white;
                        font-weight:700;font-size:12px;padding:8px 14px;
                        letter-spacing:0.5px">
                        🏢 {svc}
                    </td>
                </tr>"""

                for item in sorted(by_service[svc], key=lambda x: x['display_key']):
                    method = item['method']
                    mc     = method_colors.get(method, _GREY)

                    method_badge = (
                        f"<span style='display:inline-block;padding:2px 8px;"
                        f"border-radius:4px;font-size:11px;font-weight:700;"
                        f"background:{mc}20;color:{mc};border:1px solid {mc};"
                        f"margin-right:6px'>{method}</span>"
                    )

                    # Display endpoint path (strip method prefix)
                    display_path = item['display_key'].replace(method + ' ', '', 1)

                    # Source test files
                    src_files = item['sources']
                    src_html  = (
                        ', '.join(f"<code style='font-size:10px'>{f}</code>" for f in src_files[:3])
                        + (f" <em style='color:{_GREY}'>+{len(src_files)-3} more</em>"
                           if len(src_files) > 3 else "")
                        if src_files else
                        f"<span style='color:{_GREY}'>via SPRINT_DATA</span>"
                    )

                    # Sprint (from SPRINT_DATA lookup)
                    sprint_val = sprint_by_ep.get(item['comp_key'], '')
                    sprint_html = (
                        f"<span style='display:inline-block;padding:2px 8px;"
                        f"border-radius:4px;font-size:11px;font-weight:600;"
                        f"background:{_BLUE}20;color:{_BLUE};border:1px solid {_BLUE}'>"
                        f"{sprint_val}</span>"
                        if sprint_val else
                        f"<span style='color:{_GREY};font-style:italic'>Unknown</span>"
                    )

                    # Classification badge
                    class_badge = (
                        f"<span style='display:inline-block;padding:2px 8px;"
                        f"border-radius:4px;font-size:11px;font-weight:600;"
                        f"background:{_AMBER}20;color:{_AMBER};border:1px solid {_AMBER}'>"
                        f"Undocumented</span>"
                    )

                    rows_html += f"""
                    <tr>
                        <td>{method_badge}</td>
                        <td><code style="font-size:12px">{display_path}</code></td>
                        <td style="font-size:12px;color:#555">{svc}</td>
                        <td style="font-size:11px">{src_html}</td>
                        <td>{sprint_html}</td>
                        <td>{class_badge}</td>
                    </tr>"""

            undoc_section = f"""
            <div style="margin-top:8px">
                <div style="display:flex;align-items:center;gap:12px;margin-bottom:12px;
                    flex-wrap:wrap">
                    <div style="padding:8px 16px;border-radius:8px;background:#fff8e1;
                        border:1px solid {_AMBER};color:{_AMBER};font-weight:700;font-size:13px">
                        ⚠️ {undoc_count} endpoint(s) automated but not in any developer mapping file
                    </div>
                    <div class="note">
                        These APIs are exercised by the automation framework but have no
                        corresponding entry in the <code>docs/API-Endpoint-Ticket-Mapping*.md</code>
                        files. They are included in the Overall Unique API Inventory and
                        Automated APIs count. Add them to a mapping file when the sprint
                        and ticket can be reliably determined.
                    </div>
                </div>
                <div style="overflow-x:auto">
                <table>
                    <thead><tr>
                        <th style="min-width:70px">Method</th>
                        <th style="min-width:280px">Normalized Endpoint</th>
                        <th style="min-width:120px">Service / Module</th>
                        <th style="min-width:200px">Source Test File(s)</th>
                        <th style="min-width:100px">Sprint</th>
                        <th style="min-width:120px">Classification</th>
                    </tr></thead>
                    <tbody>{rows_html}</tbody>
                </table>
                </div>
            </div>"""

        # ── Pending documented APIs (documented but not automated) ─────
        pending_list = m.get('pending_list', [])
        if pending_list:
            pending_rows = ""
            for item in pending_list[:20]:   # show first 20 to keep report readable
                method = item['display_key'].split(' ')[0] if ' ' in item['display_key'] else '?'
                mc     = {'GET': _GREEN, 'POST': _BLUE, 'PUT': _ORANGE,
                          'PATCH': _PURPLE, 'DELETE': _RED}.get(method, _GREY)
                path   = item['display_key'].replace(method + ' ', '', 1)
                sprint_html = (
                    f"<span style='font-size:11px;font-weight:600;color:{_BLUE}'>"
                    f"{item['sprint']}</span>"
                    if item['sprint'] else
                    f"<span style='color:{_GREY};font-style:italic'>—</span>"
                )
                ticket_html = (
                    f"<a href='https://peaklogix.atlassian.net/browse/{item['ticket']}' "
                    f"target='_blank' style='color:{_BLUE};font-size:11px'>{item['ticket']}</a>"
                    if item['ticket'] else
                    f"<span style='color:{_GREY}'>—</span>"
                )
                pending_rows += f"""
                <tr>
                    <td>
                        <span style="display:inline-block;padding:2px 8px;border-radius:4px;
                            font-size:11px;font-weight:700;background:{mc}20;color:{mc};
                            border:1px solid {mc};margin-right:4px">{method}</span>
                    </td>
                    <td><code style="font-size:12px">{path}</code></td>
                    <td style="font-size:12px;color:#555">{item['service']}</td>
                    <td>{sprint_html}</td>
                    <td>{ticket_html}</td>
                </tr>"""

            more_note = (
                f"<div class='note' style='margin-top:8px;padding:8px 12px;"
                f"background:#f0f4ff;border-left:3px solid {_NAVY};border-radius:4px'>"
                f"Showing first 20 of <strong>{pending_count}</strong> pending APIs. "
                f"Run <code>python scripts/analyze_api_inventory.py</code> for the complete list."
                f"</div>"
                if pending_count > 20 else ""
            )

            pending_section = f"""
            <div style="margin-top:24px">
                <h3 style="font-size:14px;color:{_AMBER};margin-bottom:10px;
                    padding-bottom:6px;border-bottom:2px solid {_AMBER}20">
                    ⏳ Pending Documented APIs — Automated but Not Yet Covered
                    ({pending_count} total)
                </h3>
                <div style="overflow-x:auto">
                <table>
                    <thead><tr>
                        <th style="min-width:70px">Method</th>
                        <th style="min-width:280px">Endpoint</th>
                        <th style="min-width:120px">Service</th>
                        <th style="min-width:100px">Sprint</th>
                        <th style="min-width:100px">Ticket</th>
                    </tr></thead>
                    <tbody>{pending_rows}</tbody>
                </table>
                </div>
                {more_note}
            </div>"""
        else:
            pending_section = f"""
            <div style="margin-top:24px;padding:12px 16px;background:#f0fdf4;
                border-left:4px solid {_GREEN};border-radius:4px">
                ✅ <strong>All documented APIs are automated.</strong>
                No pending documented APIs.
            </div>"""

        return f"""
        <div class="section collapsible-section" id="sec3c">
            <div class="section-header" onclick="toggleSection('sec3c')">
                <h2>🗂️ Section 3C — API Inventory Analysis</h2>
                <span class="toggle-icon" id="sec3c-icon">▼</span>
            </div>
            <div class="section-body" id="sec3c-body">
                <p class="note" style="margin-bottom:16px">
                    Complete API inventory derived from Markdown mapping files (developer-delivered)
                    and the automation framework (automated endpoints). Identifies automated APIs
                    that are not present in any developer mapping file, and documented APIs that
                    are not yet automated.
                    <br>
                    <strong>Source of truth for documented APIs:</strong>
                    <code>docs/API-Endpoint-Ticket-Mapping*.md</code> (3 files, all sprints).
                    <strong>Source of truth for automated APIs:</strong>
                    <code>_FILE_TO_ENDPOINT</code> + <code>SPRINT_DATA</code> in this file.
                </p>
                {kpi_html}
                {metrics_note}

                <h3 style="font-size:14px;color:{_AMBER};margin:0 0 10px;
                    padding-bottom:6px;border-bottom:2px solid {_AMBER}20">
                    ⚠️ Automated APIs Not Present in Developer Mapping
                    ({undoc_count} endpoint{'s' if undoc_count != 1 else ''})
                </h3>
                {undoc_section}

                {pending_section}
            </div>
        </div>"""

    # ------------------------------------------------------------------ #
    # Execution History helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _history_file() -> Path:
        return Path("reports") / "execution_history.json"

    @classmethod
    def _load_history(cls) -> list:
        hf = cls._history_file()
        if hf.exists():
            try:
                return json.loads(hf.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return []
        return []

    @classmethod
    def _save_history(cls, record: dict) -> None:
        history = cls._load_history()
        history.append(record)
        # Keep last 20 runs
        history = history[-20:]
        cls._history_file().parent.mkdir(parents=True, exist_ok=True)
        cls._history_file().write_text(
            json.dumps(history, indent=2), encoding="utf-8"
        )

    # ------------------------------------------------------------------ #
    # Section builders
    # ------------------------------------------------------------------ #

    @classmethod
    def _build_section1(cls, overall: dict, exec_type: str,
                        duration: str, ts_label: str) -> str:
        """Section 1 — Execution Summary (current run ONLY)."""
        pct_color = cls._pct_color(overall["pass_pct"])
        env       = os.getenv("ENVIRONMENT", "QA").upper()
        branch    = os.getenv("GITHUB_REF_NAME", os.getenv("BRANCH_NAME", "N/A"))

        run_type_badge_color = _BLUE if exec_type == "smoke" else (
            _NAVY if exec_type == "regression" else _PURPLE
        )

        cards = [
            ("Executed Tests",   overall["total"],   _NAVY,         "🧪"),
            ("Passed",           overall["passed"],  _GREEN,        "✅"),
            ("Failed",           overall["failed"],  _RED,          "❌"),
            ("Skipped",          overall["skipped"], _GREY,         "⏭️"),
        ]

        cards_html = ""
        for label, value, color, icon in cards:
            cards_html += f"""
            <div class="kpi-card" style="border-top-color:{color}">
                <div class="kpi-icon">{icon}</div>
                <div class="kpi-value" style="color:{color}">{value}</div>
                <div class="kpi-label">{label}</div>
            </div>"""

        # Pass rate card with progress bar
        cards_html += f"""
        <div class="kpi-card" style="border-top-color:{pct_color}">
            <div class="kpi-icon">📊</div>
            <div class="kpi-value" style="color:{pct_color}">{overall['pass_pct']}%</div>
            <div class="kpi-label">Pass Rate</div>
            <div style="margin-top:8px">{cls._progress_bar(overall['pass_pct'])}</div>
        </div>"""

        meta_cards = [
            ("⏱️ Execution Time",  duration,                                  _TEAL),
            ("🌍 Environment",     env,                                        _BLUE),
            ("🌿 Branch",          branch,                                     _NAVY),
            ("🏃 Run Type",        exec_type.upper(),                          run_type_badge_color),
            ("📅 Date",            ts_label.replace("_", " ").replace("-", ":"), _GREY),
        ]
        for label, value, color in meta_cards:
            cards_html += f"""
            <div class="kpi-card" style="border-top-color:{color}">
                <div class="kpi-label" style="font-size:13px;font-weight:600;color:{color}">{label}</div>
                <div style="font-size:15px;font-weight:700;color:#2c3e50;margin-top:6px">{value}</div>
            </div>"""

        return f"""
        <div class="section collapsible-section" id="sec1">
            <div class="section-header" onclick="toggleSection('sec1')">
                <h2>📊 Section 1 — Execution Summary</h2>
                <span class="toggle-icon" id="sec1-icon">▼</span>
            </div>
            <div class="section-body" id="sec1-body">
                <p class="note" style="margin-bottom:16px">
                    Live results for <strong>this execution only</strong>.
                    Automation coverage metrics are in Section 2.
                </p>
                <div class="kpi-grid">{cards_html}</div>
            </div>
        </div>"""

    @classmethod
    def _build_section2(cls, results: list) -> str:
        """
        Section 2 — Automation Coverage Summary (framework-level).

        All TC counts (Smoke, Regression, Security, Performance, Positive,
        Negative, Validation, Total) are derived from the COMPLETE framework
        inventory collected via AST scanning — NOT from the current run's
        executed tests. This means the counts are identical whether the user
        runs -m smoke, -m regression, a single folder, or the full suite.
        """
        inventory_metrics = cls._api_inventory_metrics

        total_delivered = inventory_metrics.get(
            "documented_count",
            sum(v["delivered"] for v in API_COVERAGE_DATA.values()),
        )

        total_automated_api = inventory_metrics.get(
            "automated_count",
            sum(v["automated"] for v in API_COVERAGE_DATA.values()),
        )

        total_pending_api = max(
            total_delivered - total_automated_api,
            0,
        )

        overall_api_pct = (
            round(
                (total_automated_api / total_delivered) * 100,
                1,
            )
            if total_delivered
            else 0.0
        )

        # ── Use framework inventory for all TC counts ─────────────────
        inv = cls._framework_inventory

        # Total = unique nodeids from the full framework scan
        total_inv = len(set(t["nodeid"] for t in inv))

        # Each count is independent — a test can belong to multiple categories
        smoke_count      = sum(1 for t in inv if t["is_smoke"])
        regression_count = sum(1 for t in inv if t["is_regression"])
        security_count   = sum(1 for t in inv if t["is_security"])
        perf_count       = sum(1 for t in inv if t["is_performance"])
        positive_count   = sum(1 for t in inv if t["is_positive"])
        negative_count   = sum(1 for t in inv if t["is_negative"])
        validation_count = sum(1 for t in inv if t["is_validation"])

        # Fallback: if inventory is empty (e.g. tests/ not found), use configured total
        if total_inv == 0:
            total_inv = sum(v["automated"] for v in TEST_CASE_COVERAGE_DATA.values())

        api_pct_color = cls._pct_color(overall_api_pct)

        # ── KPI cards ─────────────────────────────────────────────────
        coverage_cards = f"""
        <div class="kpi-card" style="border-top-color:{_TEAL}">
            <div class="kpi-icon">🚀</div>
            <div class="kpi-value" style="color:{_TEAL}">{total_delivered}</div>
            <div class="kpi-label">Delivered APIs</div>
        </div>
        <div class="kpi-card" style="border-top-color:{_GREEN}">
            <div class="kpi-icon">✅</div>
            <div class="kpi-value" style="color:{_GREEN}">{total_automated_api}</div>
            <div class="kpi-label">Automated APIs</div>
        </div>
        <div class="kpi-card" style="border-top-color:{_AMBER}">
            <div class="kpi-icon">⏳</div>
            <div class="kpi-value" style="color:{_AMBER}">{total_pending_api}</div>
            <div class="kpi-label">Pending APIs</div>
        </div>
        <div class="kpi-card" style="border-top-color:{api_pct_color}">
            <div class="kpi-icon">📈</div>
            <div class="kpi-value" style="color:{api_pct_color}">{overall_api_pct}%</div>
            <div class="kpi-label">API Coverage %</div>
            <div style="margin-top:8px">{cls._progress_bar(overall_api_pct)}</div>
        </div>
        <div class="kpi-card" style="border-top-color:{_ORANGE}">
            <div class="kpi-icon">🧪</div>
            <div class="kpi-value" style="color:{_ORANGE}">{total_inv}</div>
            <div class="kpi-label">Total Automated TCs</div>
        </div>
        <div class="kpi-card" style="border-top-color:{_BLUE}">
            <div class="kpi-icon">💨</div>
            <div class="kpi-value" style="color:{_BLUE}">{smoke_count}</div>
            <div class="kpi-label">Smoke TCs</div>
        </div>
        <div class="kpi-card" style="border-top-color:{_NAVY}">
            <div class="kpi-icon">🔄</div>
            <div class="kpi-value" style="color:{_NAVY}">{regression_count}</div>
            <div class="kpi-label">Regression TCs</div>
        </div>
        <div class="kpi-card" style="border-top-color:{_PURPLE}">
            <div class="kpi-icon">🔒</div>
            <div class="kpi-value" style="color:{_PURPLE}">{security_count}</div>
            <div class="kpi-label">Security TCs</div>
        </div>
        <div class="kpi-card" style="border-top-color:{_TEAL}">
            <div class="kpi-icon">⚡</div>
            <div class="kpi-value" style="color:{_TEAL}">{perf_count}</div>
            <div class="kpi-label">Performance TCs</div>
        </div>
        <div class="kpi-card" style="border-top-color:{_GREEN}">
            <div class="kpi-icon">✅</div>
            <div class="kpi-value" style="color:{_GREEN}">{positive_count}</div>
            <div class="kpi-label">Positive TCs</div>
        </div>
        <div class="kpi-card" style="border-top-color:{_RED}">
            <div class="kpi-icon">❌</div>
            <div class="kpi-value" style="color:{_RED}">{negative_count}</div>
            <div class="kpi-label">Negative TCs</div>
        </div>
        <div class="kpi-card" style="border-top-color:{_BLUE}">
            <div class="kpi-icon">🔍</div>
            <div class="kpi-value" style="color:{_BLUE}">{validation_count}</div>
            <div class="kpi-label">Validation TCs</div>
        </div>"""

        # ── Inventory note ────────────────────────────────────────────
        inv_source = (
            f"Scanned <strong>{total_inv}</strong> test functions from "
            f"<strong>{len(set(t['file_name'] for t in inv))}</strong> test files "
            f"across all service folders."
            if inv else
            "Framework inventory not available — counts may reflect configured data."
        )

        breakdown = (
            f"<div class='note' style='margin-top:16px;padding:12px 16px;"
            f"background:#f0f4ff;border-left:4px solid {_NAVY};border-radius:4px'>"
            f"<strong>📦 Framework Inventory (complete framework — run-independent):</strong>"
            f"<br>{inv_source}"
            f"<br><br>"
            f"<strong>Scenario breakdown</strong> (multi-label — one test may appear in multiple categories):"
            f"<br>"
            f"Smoke <strong>{smoke_count}</strong> &nbsp;|&nbsp; "
            f"Regression <strong>{regression_count}</strong> &nbsp;|&nbsp; "
            f"Security <strong>{security_count}</strong> &nbsp;|&nbsp; "
            f"Performance <strong>{perf_count}</strong> &nbsp;|&nbsp; "
            f"Positive <strong>{positive_count}</strong> &nbsp;|&nbsp; "
            f"Negative <strong>{negative_count}</strong> &nbsp;|&nbsp; "
            f"Validation <strong>{validation_count}</strong>"
            f"<br><span style='font-size:11px;color:#7f8c8d;margin-top:6px;display:block'>"
            f"These counts are from the <strong>complete framework inventory</strong> "
            f"(all test files in tests/), independent of the current execution scope. "
            f"They remain the same whether you run smoke, regression, a single folder, "
            f"or the full suite. See Section 3B for endpoint-level breakdown.</span>"
            f"</div>"
        )

        return f"""
        <div class="section collapsible-section" id="sec2">
            <div class="section-header" onclick="toggleSection('sec2')">
                <h2>🎯 Section 2 — Automation Coverage Summary</h2>
                <span class="toggle-icon" id="sec2-icon">▼</span>
            </div>
            <div class="section-body" id="sec2-body">
                <p class="note" style="margin-bottom:16px">
                    Overall framework automation status — <strong>independent of any single run</strong>.
                    All TC counts are derived from the complete framework inventory (AST scan of all test files).
                    API counts are derived from the documented API inventory and automated endpoint mappings. 
                    Automated APIs include endpoints that have automation even if they are not yet present in the Markdown documentation.</code>.
                </p>
                <div class="kpi-grid">{coverage_cards}</div>
                {breakdown}
            </div>
        </div>"""

    @classmethod
    def _build_section3(cls) -> str:
        """Section 3 — Service-wise API Coverage table."""
        rows = ""

        for service, data in API_COVERAGE_DATA.items():
            delivered = data["delivered"]
            automated = data["automated"]
            pending = data["pending"]

            coverage_pct = (
                round((automated / delivered) * 100, 1)
                if delivered
                else 0.0
            )

            rows += f"""
            <tr>
                <td><strong>{service}</strong></td>
                <td style="text-align:center">{delivered}</td>
                <td style="text-align:center;color:{_GREEN};font-weight:600">
                    {automated}
                </td>
                <td style="text-align:center;color:{_AMBER};font-weight:600">
                    {pending}
                </td>
                <td>
                    {cls._progress_bar(coverage_pct, "10px")}
                    <div style="text-align:right;margin-top:2px">
                        {cls._pct_badge(coverage_pct)}
                    </div>
                </td>
            </tr>"""

        total_delivered = sum(
            data["delivered"] for data in API_COVERAGE_DATA.values()
        )
        total_automated = sum(
            data["automated"] for data in API_COVERAGE_DATA.values()
        )
        total_pending = sum(
            data["pending"] for data in API_COVERAGE_DATA.values()
        )

        total_pct = (
            round((total_automated / total_delivered) * 100, 1)
            if total_delivered
            else 0.0
        )

        rows += f"""
        <tr style="background:#f0f4ff;font-weight:700">
            <td>TOTAL</td>
            <td style="text-align:center">{total_delivered}</td>
            <td style="text-align:center;color:{_GREEN}">
                {total_automated}
            </td>
            <td style="text-align:center;color:{_AMBER}">
                {total_pending}
            </td>
            <td>
                {cls._progress_bar(total_pct, "10px")}
                <div style="text-align:right;margin-top:2px">
                    {cls._pct_badge(total_pct)}
                </div>
            </td>
        </tr>"""

        return f"""
        <div class="section collapsible-section" id="sec3">
            <div class="section-header" onclick="toggleSection('sec3')">
                <h2>🏗️ Section 3 — Service-wise API Coverage</h2>
                <span class="toggle-icon" id="sec3-icon">▼</span>
            </div>
            <div class="section-body" id="sec3-body">
                <p class="note" style="margin-bottom:16px">
                    Service-level coverage is maintained in
                    <code>API_COVERAGE_DATA</code>. See Section 3C for the
                    dynamically calculated documented-versus-automated inventory.
                </p>
                <table>
                    <thead>
                        <tr>
                            <th>Service</th>
                            <th style="text-align:center">Delivered APIs</th>
                            <th style="text-align:center">Automated APIs</th>
                            <th style="text-align:center">Pending APIs</th>
                            <th style="min-width:200px">Coverage %</th>
                        </tr>
                    </thead>
                    <tbody>{rows}</tbody>
                </table>
            </div>
        </div>"""

    @classmethod
    def _build_section3b(cls) -> str:
        """
        Section 3B — Test Case Coverage by Endpoint (framework-level, run-independent).

        Reads from cls._framework_inventory (AST-scanned complete framework).
        Shows two separate tables:
          Table 1: Smoke Coverage Summary    — tests with @pytest.mark.smoke
          Table 2: Regression Coverage Summary — tests with @pytest.mark.regression

        Columns: Service | Method | Endpoint | Total | Positive | Negative |
                 Validation | Security | Performance

        Category counts are multi-label (one test may appear in multiple columns).
        Total Smoke / Total Regression counts unique test nodeids per endpoint.
        Tests without endpoint mapping are shown in a separate "Not mapped" section.
        Sorted by: service → endpoint → method.
        """
        inv = cls._framework_inventory

        if not inv:
            empty = """
            <div class="note" style="padding:20px;text-align:center;color:#95a5a6">
                Framework inventory not available. Run at least one test to populate this section.
                <br><small>The inventory is built by scanning all test files in <code>tests/</code>.</small>
            </div>"""
            return f"""
            <div class="section collapsible-section" id="sec3b">
                <div class="section-header" onclick="toggleSection('sec3b')">
                    <h2>📋 Section 3B — Test Case Coverage by Endpoint</h2>
                    <span class="toggle-icon" id="sec3b-icon">▼</span>
                </div>
                <div class="section-body" id="sec3b-body">{empty}</div>
            </div>"""

        # ── Helper: build one coverage table ─────────────────────────
        method_colors = {
            "GET": _GREEN, "POST": _BLUE, "PUT": _ORANGE,
            "PATCH": _PURPLE, "DELETE": _RED,
        }

        def _build_coverage_table(suite_tests: list, suite_label: str,
                                  total_col_label: str, header_color: str) -> str:
            """Build a single coverage table (Smoke or Regression)."""
            if not suite_tests:
                return (
                    f"<div class='note' style='padding:16px;text-align:center;"
                    f"color:#95a5a6'>No {suite_label} tests found in the framework.</div>"
                )

            # Group by (service, endpoint, http_method)
            groups: dict = defaultdict(list)
            for t in suite_tests:
                key = (t["service"], t["endpoint"], t["http_method"])
                groups[key].append(t)

            # Separate "Not mapped" entries
            mapped_keys   = [(s, e, m) for (s, e, m) in groups if e != "Not mapped"]
            unmapped_keys = [(s, e, m) for (s, e, m) in groups if e == "Not mapped"]

            # Sort mapped: service → endpoint → method
            sorted_keys = sorted(mapped_keys, key=lambda x: (x[0], x[1], x[2]))
            if unmapped_keys:
                sorted_keys += sorted(unmapped_keys, key=lambda x: (x[0], x[2]))

            rows = ""
            current_svc = ""
            unmapped_count = 0

            for (svc, ep, http_method) in sorted_keys:
                tests = groups[(svc, ep, http_method)]

                # Service group header
                if svc != current_svc:
                    current_svc = svc
                    rows += f"""
                    <tr>
                        <td colspan="9" style="background:{_NAVY};color:white;
                            font-weight:700;font-size:12px;padding:8px 14px;
                            letter-spacing:0.5px">
                            🏢 {svc}
                        </td>
                    </tr>"""

                total   = len(set(t["nodeid"] for t in tests))
                pos     = sum(1 for t in tests if t["is_positive"])
                neg     = sum(1 for t in tests if t["is_negative"])
                val     = sum(1 for t in tests if t["is_validation"])
                sec     = sum(1 for t in tests if t["is_security"])
                perf    = sum(1 for t in tests if t["is_performance"])

                if ep == "Not mapped":
                    unmapped_count += total
                    ep_display = (
                        f"<span style='color:{_GREY};font-style:italic'>Not mapped</span>"
                    )
                    mc = _GREY
                else:
                    mc = method_colors.get(http_method, _GREY)
                    ep_display = f"<code style='font-size:12px'>{ep}</code>"

                method_badge = (
                    f"<span style='display:inline-block;padding:2px 7px;"
                    f"border-radius:4px;font-size:11px;font-weight:700;"
                    f"background:{mc}20;color:{mc};border:1px solid {mc};"
                    f"margin-right:4px'>{http_method}</span>"
                )

                def _cell(n: int) -> str:
                    if n == 0:
                        return f"<td style='text-align:center;color:#bdc3c7'>—</td>"
                    return f"<td style='text-align:center;font-weight:600;color:{_NAVY}'>{n}</td>"

                rows += f"""
                <tr>
                    <td style="font-size:12px;color:#555">{svc}</td>
                    <td>{method_badge}</td>
                    <td>{ep_display}</td>
                    <td style="text-align:center;font-weight:700;color:{header_color}">{total}</td>
                    {_cell(pos)}
                    {_cell(neg)}
                    {_cell(val)}
                    {_cell(sec)}
                    {_cell(perf)}
                </tr>"""

            # Totals row
            all_total = len(set(t["nodeid"] for t in suite_tests))
            all_pos   = sum(1 for t in suite_tests if t["is_positive"])
            all_neg   = sum(1 for t in suite_tests if t["is_negative"])
            all_val   = sum(1 for t in suite_tests if t["is_validation"])
            all_sec   = sum(1 for t in suite_tests if t["is_security"])
            all_perf  = sum(1 for t in suite_tests if t["is_performance"])

            rows += f"""
            <tr style="background:#f0f4ff;font-weight:700;border-top:2px solid #e8eaf6">
                <td colspan="3"><strong>TOTAL ({suite_label})</strong></td>
                <td style="text-align:center;color:{header_color}">{all_total}</td>
                <td style="text-align:center">{all_pos}</td>
                <td style="text-align:center">{all_neg}</td>
                <td style="text-align:center">{all_val}</td>
                <td style="text-align:center">{all_sec}</td>
                <td style="text-align:center">{all_perf}</td>
            </tr>"""

            unmapped_note = (
                f"<div class='note' style='margin-top:10px;padding:8px 12px;"
                f"background:#fff8e1;border-left:3px solid {_AMBER};border-radius:4px'>"
                f"⚠️ <strong>{unmapped_count}</strong> {suite_label} test(s) have no endpoint mapping. "
                f"Add <code>@pytest.mark.endpoint(\"METHOD /path\")</code> to their test class "
                f"or update <code>_FILE_TO_ENDPOINT</code> in "
                f"<code>utils/coverage_metrics_report.py</code>."
                f"</div>"
                if unmapped_count > 0 else ""
            )

            return f"""
            <div style="overflow-x:auto;margin-bottom:8px">
            <table>
                <thead><tr>
                    <th style="min-width:120px">Service</th>
                    <th style="min-width:70px">Method</th>
                    <th style="min-width:260px">Endpoint</th>
                    <th style="text-align:center;background:{header_color}">{total_col_label}</th>
                    <th style="text-align:center">Positive</th>
                    <th style="text-align:center">Negative</th>
                    <th style="text-align:center">Validation</th>
                    <th style="text-align:center">Security</th>
                    <th style="text-align:center">Performance</th>
                </tr></thead>
                <tbody>{rows}</tbody>
            </table>
            </div>
            {unmapped_note}"""

        # ── Split inventory into Smoke and Regression subsets ─────────
        smoke_tests      = [t for t in inv if t["is_smoke"]]
        regression_tests = [t for t in inv if t["is_regression"]]

        smoke_table      = _build_coverage_table(
            smoke_tests, "Smoke", "Total Smoke", _BLUE
        )
        regression_table = _build_coverage_table(
            regression_tests, "Regression", "Total Regression", _NAVY
        )

        # ── Summary stats ─────────────────────────────────────────────
        total_inv        = len(set(t["nodeid"] for t in inv))
        smoke_total      = len(set(t["nodeid"] for t in smoke_tests))
        regression_total = len(set(t["nodeid"] for t in regression_tests))
        unmapped_all     = [t for t in inv if t["endpoint"] == "Not mapped"]
        unmapped_total   = len(unmapped_all)
        non_api_count    = sum(1 for t in unmapped_all if t["file_name"] in _NON_API_FILES)
        genuine_unmapped = unmapped_total - non_api_count
        api_mapped_total = total_inv - non_api_count  # API tests only

        # ── Unmapped reason breakdown panel ───────────────────────────
        if unmapped_total > 0:
            unmapped_rows = ""
            from collections import Counter
            reason_by_file: Counter = Counter(
                t["file_name"] for t in unmapped_all
            )
            non_api_files  = sorted(f for f in reason_by_file if f in _NON_API_FILES)
            genuine_files  = sorted(f for f in reason_by_file if f not in _NON_API_FILES)

            # Non-API tests row
            if non_api_files:
                unmapped_rows += f"""
                <tr style="background:#f0fdf4">
                    <td>
                        <span style="display:inline-block;padding:2px 8px;border-radius:4px;
                            font-size:11px;font-weight:700;background:{_GREEN}20;
                            color:{_GREEN};border:1px solid {_GREEN}">
                            ✅ Non-API
                        </span>
                    </td>
                    <td style="font-size:12px;color:#555">
                        {", ".join(f"<code>{f}</code>" for f in non_api_files)}
                    </td>
                    <td style="text-align:center;font-weight:700;color:{_GREEN}">{non_api_count}</td>
                    <td style="font-size:12px;color:#555">
                        Unit / config tests — no HTTP endpoint applicable.
                        These are correctly excluded from endpoint coverage.
                    </td>
                </tr>"""

            # Genuine unmapped tests rows
            for fname in genuine_files:
                count = reason_by_file[fname]
                unmapped_rows += f"""
                <tr style="background:#fff8e1">
                    <td>
                        <span style="display:inline-block;padding:2px 8px;border-radius:4px;
                            font-size:11px;font-weight:700;background:{_AMBER}20;
                            color:{_AMBER};border:1px solid {_AMBER}">
                            ⚠️ Unmapped
                        </span>
                    </td>
                    <td><code style="font-size:12px">{fname}</code></td>
                    <td style="text-align:center;font-weight:700;color:{_AMBER}">{count}</td>
                    <td style="font-size:12px;color:#555">
                        Add entry to <code>_FILE_TO_ENDPOINT</code> or use
                        <code>@pytest.mark.endpoint("METHOD /path")</code> on the test class.
                    </td>
                </tr>"""

            unmapped_breakdown = f"""
            <div style="margin-top:16px">
                <h3 style="font-size:14px;color:{_GREY};margin-bottom:10px;
                    padding-bottom:6px;border-bottom:2px solid #e8eaf6">
                    🗂️ Unmapped Test Cases Breakdown
                    ({unmapped_total} total: {non_api_count} non-API + {genuine_unmapped} genuinely unmapped)
                </h3>
                <div style="overflow-x:auto">
                <table>
                    <thead><tr>
                        <th style="min-width:100px">Category</th>
                        <th style="min-width:200px">File</th>
                        <th style="text-align:center">Count</th>
                        <th>Reason / Action</th>
                    </tr></thead>
                    <tbody>{unmapped_rows}</tbody>
                </table>
                </div>
                {"" if genuine_unmapped == 0 else
                    f"<div class='note' style='margin-top:8px;padding:8px 12px;"
                    f"background:#fff8e1;border-left:3px solid {_AMBER};border-radius:4px'>"
                    f"⚠️ <strong>{genuine_unmapped}</strong> API test(s) still need endpoint mapping. "
                    f"See <code>reports/unmapped_test_cases.json</code> for details. "
                    f"Run <code>python scripts/verify_inventory.py</code> to regenerate diagnostics."
                    f"</div>"
                }
                {"" if non_api_count == 0 else
                    f"<div class='note' style='margin-top:6px;padding:8px 12px;"
                    f"background:#f0fdf4;border-left:3px solid {_GREEN};border-radius:4px'>"
                    f"✅ <strong>{non_api_count}</strong> non-API unit test(s) correctly excluded "
                    f"from endpoint coverage — this is expected behaviour."
                    f"</div>"
                }
            </div>"""
        else:
            unmapped_breakdown = f"""
            <div style="margin-top:16px;padding:12px 16px;background:#f0fdf4;
                border-left:4px solid {_GREEN};border-radius:4px">
                ✅ <strong>All API tests are mapped to endpoints.</strong>
                No endpoint mapping gaps detected.
            </div>"""

        summary_html = f"""
        <div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:20px">
            <div style="padding:10px 18px;border-radius:8px;background:#e3f2fd;
                border:1px solid {_BLUE};color:{_BLUE};font-weight:700;font-size:13px">
                💨 Smoke TCs: {smoke_total}
            </div>
            <div style="padding:10px 18px;border-radius:8px;background:#e8eaf6;
                border:1px solid {_NAVY};color:{_NAVY};font-weight:700;font-size:13px">
                🔄 Regression TCs: {regression_total}
            </div>
            <div style="padding:10px 18px;border-radius:8px;background:#fff8f0;
                border:1px solid {_ORANGE};color:{_ORANGE};font-weight:700;font-size:13px">
                🧪 Total Framework TCs: {total_inv}
            </div>
            <div style="padding:10px 18px;border-radius:8px;background:#f0fdf4;
                border:1px solid {_GREEN};color:{_GREEN};font-weight:700;font-size:13px">
                ✅ API-mapped TCs: {api_mapped_total}
            </div>
            {
                f"<div style='padding:10px 18px;border-radius:8px;background:#fff8e1;"
                f"border:1px solid {_AMBER};color:{_AMBER};font-weight:700;font-size:13px'>"
                f"⚠️ Genuinely unmapped: {genuine_unmapped}</div>"
                if genuine_unmapped > 0 else
                f"<div style='padding:10px 18px;border-radius:8px;background:#f0fdf4;"
                f"border:1px solid {_GREEN};color:{_GREEN};font-weight:700;font-size:13px'>"
                f"✅ 0 unmapped API tests</div>"
            }
            {
                f"<div style='padding:10px 18px;border-radius:8px;background:#f5f5f5;"
                f"border:1px solid {_GREY};color:{_GREY};font-weight:700;font-size:13px'>"
                f"ℹ️ Non-API excluded: {non_api_count}</div>"
                if non_api_count > 0 else ""
            }
        </div>"""

        return f"""
        <div class="section collapsible-section" id="sec3b">
            <div class="section-header" onclick="toggleSection('sec3b')">
                <h2>📋 Section 3B — Test Case Coverage by Endpoint</h2>
                <span class="toggle-icon" id="sec3b-icon">▼</span>
            </div>
            <div class="section-body" id="sec3b-body">
                <p class="note" style="margin-bottom:16px">
                    Endpoint-level test case inventory from the <strong>complete framework</strong>
                    (AST scan of all test files). These counts are
                    <strong>run-independent</strong> — they remain the same whether you run
                    smoke, regression, a single folder, or the full suite.
                    Category counts are multi-label (one test may appear in multiple columns).
                    <br>
                    <strong>Non-API tests</strong> (unit/config) are correctly excluded from
                    endpoint mapping. <strong>Genuinely unmapped</strong> API tests need a
                    <code>_FILE_TO_ENDPOINT</code> entry or
                    <code>@pytest.mark.endpoint("METHOD /path")</code> marker.
                </p>
                {summary_html}

                <h3 style="font-size:14px;color:{_BLUE};margin:16px 0 10px;
                    padding-bottom:6px;border-bottom:2px solid {_BLUE}20">
                    💨 Table 1 — Smoke Coverage Summary
                </h3>
                {smoke_table}

                <h3 style="font-size:14px;color:{_NAVY};margin:24px 0 10px;
                    padding-bottom:6px;border-bottom:2px solid {_NAVY}20">
                    🔄 Table 2 — Regression Coverage Summary
                </h3>
                {regression_table}

                {unmapped_breakdown}
            </div>
        </div>"""

    @classmethod
    def _build_section4(cls, results: list) -> str:
        """
        Section 4 — Endpoint Coverage (most important section).

        Groups all test results by endpoint, computes per-endpoint scenario
        breakdown, and highlights weak endpoints with coloured badges.
        """
        # Group results by endpoint
        ep_data: dict = defaultdict(list)
        for r in results:
            ep_data[r["endpoint"]].append(r)

        # Also include registered endpoints that had zero tests run
        for ep in ENDPOINT_REGISTRY:
            if ep not in ep_data:
                ep_data[ep] = []

        # Sort: service then endpoint
        def _sort_key(ep: str) -> tuple:
            svc = ENDPOINT_REGISTRY.get(ep, {}).get("service", "ZZZ")
            return (svc, ep)

        rows = ""
        current_service = ""

        for ep in sorted(ep_data.keys(), key=_sort_key):
            ep_results  = ep_data[ep]
            reg_info    = ENDPOINT_REGISTRY.get(ep, {})
            service     = reg_info.get("service", "Other")
            planned_tcs = reg_info.get("planned_tcs", 0)

            # Service group header
            if service != current_service:
                current_service = service
                rows += f"""
                <tr class="service-group-header">
                    <td colspan="15" style="background:{_NAVY};color:white;
                        font-weight:700;font-size:13px;padding:10px 14px;
                        letter-spacing:0.5px">
                        🏢 {service}
                    </td>
                </tr>"""

            # Scenario counts
            total    = len(ep_results)
            passed   = sum(1 for r in ep_results if r["outcome"] == "passed")
            failed   = sum(1 for r in ep_results if r["outcome"] == "failed")
            skipped  = sum(1 for r in ep_results if r["outcome"] == "skipped")
            pass_pct = round((passed / total) * 100, 1) if total else 0.0

            sc_counts = {
                "Smoke":       sum(1 for r in ep_results if "Smoke"       in r["scenarios"]),
                "Regression":  sum(1 for r in ep_results if "Regression"  in r["scenarios"]),
                "Positive":    sum(1 for r in ep_results if "Positive"    in r["scenarios"]),
                "Negative":    sum(1 for r in ep_results if "Negative"    in r["scenarios"]),
                "Validation":  sum(1 for r in ep_results if "Validation"  in r["scenarios"]),
                "Security":    sum(1 for r in ep_results if "Security"    in r["scenarios"]),
                "Performance": sum(1 for r in ep_results if "Performance" in r["scenarios"]),
            }

            # Coverage % = tests run / planned (or 100% if no planned defined)
            if planned_tcs > 0:
                coverage_pct = round((total / planned_tcs) * 100, 1)
                coverage_pct = min(coverage_pct, 100.0)
            else:
                coverage_pct = 100.0 if total > 0 else 0.0

            # HTTP method badge
            method = ep.split(" ")[0] if " " in ep else "?"
            method_colors = {
                "GET": "#27ae60", "POST": "#2980b9", "PUT": "#e67e22",
                "PATCH": "#8e44ad", "DELETE": "#e74c3c",
            }
            mc = method_colors.get(method, _GREY)

            # Weakness indicators
            warnings = []
            if total == 0:
                warnings.append("⚠️ No tests run")
            elif total == 1:
                warnings.append("⚠️ Only 1 TC")
            if sc_counts["Negative"] == 0 and total > 0:
                warnings.append("🔴 No Negative")
            if sc_counts["Security"] == 0 and total > 0:
                warnings.append("🔴 No Security")
            if sc_counts["Validation"] == 0 and total > 0:
                warnings.append("🟡 No Validation")
            if coverage_pct < 80 and total > 0:
                warnings.append(f"🟡 Coverage {coverage_pct}%")

            warn_html = " ".join(
                f"<span class='warn-badge'>{w}</span>" for w in warnings
            ) if warnings else ""

            def sc_cell(count: int) -> str:
                if count == 0:
                    return f"<td style='text-align:center;color:#bdc3c7'>—</td>"
                return f"<td style='text-align:center;font-weight:600;color:{_NAVY}'>{count}</td>"

            rows += f"""
            <tr>
                <td>
                    <span style="display:inline-block;padding:2px 8px;border-radius:4px;
                        font-size:11px;font-weight:700;background:{mc}20;color:{mc};
                        border:1px solid {mc};margin-right:6px">{method}</span>
                    <code style="font-size:12px">{ep.replace(method + " ", "", 1)}</code>
                    {('<br><div style="margin-top:4px">' + warn_html + '</div>') if warn_html else ''}
                </td>
                <td style="text-align:center;font-weight:700">{total}</td>
                {sc_cell(sc_counts['Smoke'])}
                {sc_cell(sc_counts['Regression'])}
                {sc_cell(sc_counts['Positive'])}
                {sc_cell(sc_counts['Negative'])}
                {sc_cell(sc_counts['Validation'])}
                {sc_cell(sc_counts['Security'])}
                {sc_cell(sc_counts['Performance'])}
                <td style="text-align:center;color:{_GREEN if passed else _GREY};font-weight:600">{passed}</td>
                <td style="text-align:center;color:{_RED if failed else _GREY};font-weight:600">{failed}</td>
                <td style="min-width:120px">
                    {cls._progress_bar(coverage_pct, '8px')}
                    <div style="text-align:right;margin-top:2px">{cls._pct_badge(coverage_pct)}</div>
                </td>
                <td style="min-width:120px">
                    {cls._progress_bar(pass_pct, '8px')}
                    <div style="text-align:right;margin-top:2px">{cls._pct_badge(pass_pct)}</div>
                </td>
            </tr>"""

        return f"""
        <div class="section collapsible-section" id="sec4">
            <div class="section-header" onclick="toggleSection('sec4')">
                <h2>🎯 Section 4 — Endpoint Coverage</h2>
                <span class="toggle-icon" id="sec4-icon">▼</span>
            </div>
            <div class="section-body" id="sec4-body">
                <p class="note" style="margin-bottom:16px">
                    Per-endpoint test breakdown automatically derived from pytest markers and
                    test-name keyword analysis. Add
                    <code>@pytest.mark.endpoint("METHOD /path")</code> to test classes
                    for precise endpoint attribution.
                    <strong>Coverage %</strong> = Tests Run / Planned TCs.
                    <strong>Pass %</strong> = Passed / Tests Run.
                </p>
                <div style="overflow-x:auto">
                <table>
                    <thead><tr>
                        <th style="min-width:280px">Endpoint</th>
                        <th style="text-align:center">Total TCs</th>
                        <th style="text-align:center">Smoke</th>
                        <th style="text-align:center">Regression</th>
                        <th style="text-align:center">Positive</th>
                        <th style="text-align:center">Negative</th>
                        <th style="text-align:center">Validation</th>
                        <th style="text-align:center">Security</th>
                        <th style="text-align:center">Performance</th>
                        <th style="text-align:center">Passed</th>
                        <th style="text-align:center">Failed</th>
                        <th style="min-width:150px">Coverage %</th>
                        <th style="min-width:150px">Pass %</th>
                    </tr></thead>
                    <tbody>{rows}</tbody>
                </table>
                </div>
            </div>
        </div>"""

    @classmethod
    def _build_section5(cls, results: list) -> str:
        """Section 5 — Scenario Coverage (overall counts with pie-chart)."""
        scenario_types = [
            ("Positive",    _GREEN,  "✅"),
            ("Negative",    _RED,    "❌"),
            ("Validation",  _BLUE,   "🔍"),
            ("Security",    _PURPLE, "🔒"),
            ("Performance", _TEAL,   "⚡"),
            ("Smoke",       _ORANGE, "💨"),
            ("Regression",  _NAVY,   "🔄"),
        ]

        total_tests = len(results)
        rows        = ""
        chart_segs  = []
        offset      = 0.0
        r           = 15.9155  # SVG donut radius

        for sc_name, color, icon in scenario_types:
            recs     = [r for r in results if sc_name in r["scenarios"]]
            count    = len(recs)
            passed   = sum(1 for x in recs if x["outcome"] == "passed")
            failed   = sum(1 for x in recs if x["outcome"] == "failed")
            pass_pct = round((passed / count) * 100, 1) if count else 0.0
            pct_of_total = round((count / total_tests) * 100, 1) if total_tests else 0.0

            rows += f"""
            <tr>
                <td><span style="font-size:16px">{icon}</span> <strong>{sc_name}</strong></td>
                <td style="text-align:center;font-weight:700">{count}</td>
                <td style="text-align:center;color:{_GREEN}">{passed}</td>
                <td style="text-align:center;color:{_RED}">{failed}</td>
                <td>{cls._progress_bar(pct_of_total)} <small>{pct_of_total}%</small></td>
                <td>{cls._pct_badge(pass_pct)}</td>
            </tr>"""

            if count > 0:
                seg_len = (count / total_tests) * 100 if total_tests else 0
                chart_segs.append((color, seg_len, offset, sc_name, count))
                offset += seg_len

        # Build SVG donut chart
        svg_circles = ""
        for (color, seg_len, seg_offset, sc_name, count) in chart_segs:
            svg_circles += (
                f'<circle cx="21" cy="21" r="{r}" fill="transparent" '
                f'stroke="{color}" stroke-width="3.8" '
                f'stroke-dasharray="{seg_len:.2f} {100 - seg_len:.2f}" '
                f'stroke-dashoffset="{-seg_offset:.2f}" '
                f'transform="rotate(-90 21 21)"/>'
            )

        legend_items = "".join(
            f'<div style="display:flex;align-items:center;gap:6px;margin-bottom:4px">'
            f'<div style="width:12px;height:12px;border-radius:50%;background:{c};flex-shrink:0"></div>'
            f'<span style="font-size:12px">{n} ({cnt})</span></div>'
            for (c, _, __, n, cnt) in chart_segs
        )

        chart_html = f"""
        <div style="display:flex;align-items:center;gap:32px;margin-bottom:20px;flex-wrap:wrap">
            <svg viewBox="0 0 42 42" width="180" height="180" style="flex-shrink:0">
                <circle cx="21" cy="21" r="{r}" fill="transparent"
                    stroke="#e8eaf6" stroke-width="3.8"/>
                {svg_circles}
                <text x="21" y="19" text-anchor="middle"
                    style="font-size:5px;font-weight:700;fill:#2c3e50">{total_tests}</text>
                <text x="21" y="24" text-anchor="middle"
                    style="font-size:3px;fill:#7f8c8d">Total Tests</text>
            </svg>
            <div>{legend_items}</div>
        </div>"""

        return f"""
        <div class="section collapsible-section" id="sec5">
            <div class="section-header" onclick="toggleSection('sec5')">
                <h2>🎭 Section 5 — Scenario Coverage</h2>
                <span class="toggle-icon" id="sec5-icon">▼</span>
            </div>
            <div class="section-body" id="sec5-body">
                <p class="note" style="margin-bottom:16px">
                    Multi-label classification — a single test can belong to multiple
                    scenario types. Percentages are of total tests executed.
                </p>
                {chart_html}
                <table>
                    <thead><tr>
                        <th>Scenario Type</th>
                        <th style="text-align:center">Count</th>
                        <th style="text-align:center">Passed</th>
                        <th style="text-align:center">Failed</th>
                        <th>% of Total</th>
                        <th>Pass Rate</th>
                    </tr></thead>
                    <tbody>{rows}</tbody>
                </table>
            </div>
        </div>"""

    @classmethod
    def _build_section6(cls, results: list) -> str:
        """Section 6 — HTTP Method Coverage."""
        methods = [
            ("GET",    _GREEN,  "📥"),
            ("POST",   _BLUE,   "📤"),
            ("PUT",    _ORANGE, "✏️"),
            ("PATCH",  _PURPLE, "🩹"),
            ("DELETE", _RED,    "🗑️"),
        ]

        # Count APIs (unique endpoints) per method
        ep_by_method: dict = defaultdict(set)
        for r in results:
            ep_by_method[r["http_method"]].add(r["endpoint"])

        # Count registered endpoints per method
        reg_by_method: dict = defaultdict(int)
        for ep in ENDPOINT_REGISTRY:
            m = ep.split(" ")[0]
            reg_by_method[m] += 1

        rows = ""
        for method, color, icon in methods:
            recs        = [r for r in results if r["http_method"] == method]
            count       = len(recs)
            passed      = sum(1 for r in recs if r["outcome"] == "passed")
            failed      = sum(1 for r in recs if r["outcome"] == "failed")
            pass_pct    = round((passed / count) * 100, 1) if count else 0.0
            api_run     = len(ep_by_method.get(method, set()))
            api_total   = reg_by_method.get(method, 0)
            api_cov_pct = round((api_run / api_total) * 100, 1) if api_total else (100.0 if api_run else 0.0)

            rows += f"""
            <tr>
                <td>
                    <span style="display:inline-block;padding:3px 12px;border-radius:4px;
                        font-size:13px;font-weight:700;background:{color}20;
                        color:{color};border:1px solid {color}">{icon} {method}</span>
                </td>
                <td style="text-align:center">{api_total}</td>
                <td style="text-align:center;font-weight:600;color:{_GREEN}">{api_run}</td>
                <td>
                    {cls._progress_bar(api_cov_pct)}
                    <small>{api_cov_pct}%</small>
                </td>
                <td style="text-align:center;font-weight:700">{count}</td>
                <td style="text-align:center;color:{_GREEN}">{passed}</td>
                <td style="text-align:center;color:{_RED}">{failed}</td>
                <td>{cls._pct_badge(pass_pct)}</td>
            </tr>"""

        return f"""
        <div class="section collapsible-section" id="sec6">
            <div class="section-header" onclick="toggleSection('sec6')">
                <h2>🔗 Section 6 — HTTP Method Coverage</h2>
                <span class="toggle-icon" id="sec6-icon">▼</span>
            </div>
            <div class="section-body" id="sec6-body">
                <table>
                    <thead><tr>
                        <th>Method</th>
                        <th style="text-align:center">Registered APIs</th>
                        <th style="text-align:center">APIs Run</th>
                        <th>API Coverage</th>
                        <th style="text-align:center">Total TCs</th>
                        <th style="text-align:center">Passed</th>
                        <th style="text-align:center">Failed</th>
                        <th>Pass Rate</th>
                    </tr></thead>
                    <tbody>{rows}</tbody>
                </table>
            </div>
        </div>"""

    @classmethod
    def _build_section7(cls) -> str:
        """Section 7 — Definition of Done checklist."""
        status_styles = {
            "Covered":      (_GREEN,  "✔ Covered"),
            "Partial":      (_AMBER,  "⚡ Partial"),
            "Planned":      (_BLUE,   "📋 Planned"),
            "Out of Scope": (_GREY,   "➖ Out of Scope"),
        }

        rows = ""
        for criterion, status, color, desc in DOD_CRITERIA:
            badge_color, badge_text = status_styles.get(status, (_GREY, status))
            rows += f"""
            <tr>
                <td>
                    <strong style="color:{badge_color}">{criterion}</strong>
                </td>
                <td>
                    <span style="display:inline-block;padding:3px 12px;border-radius:12px;
                        font-size:12px;font-weight:600;background:{badge_color}20;
                        color:{badge_color};border:1px solid {badge_color}">
                        {badge_text}
                    </span>
                </td>
                <td style="color:#555;font-size:13px">{desc}</td>
            </tr>"""

        covered_count = sum(1 for _, s, _, _ in DOD_CRITERIA if s == "Covered")
        total_criteria = len(DOD_CRITERIA)
        dod_pct = round((covered_count / total_criteria) * 100, 1) if total_criteria else 0.0

        return f"""
        <div class="section collapsible-section" id="sec7">
            <div class="section-header" onclick="toggleSection('sec7')">
                <h2>✅ Section 7 — Definition of Done</h2>
                <span class="toggle-icon" id="sec7-icon">▼</span>
            </div>
            <div class="section-body" id="sec7-body">
                <p class="note" style="margin-bottom:16px">
                    An API is considered <strong>Automation Complete</strong> only when
                    all 10 DoD criteria are met and overall test case coverage is
                    <strong>≥ 85%</strong>.
                    &nbsp; DoD completion: {cls._pct_badge(dod_pct)}
                    ({covered_count}/{total_criteria} criteria covered)
                </p>
                <table>
                    <thead><tr>
                        <th style="width:25%">Criterion</th>
                        <th style="width:15%">Status</th>
                        <th>Description</th>
                    </tr></thead>
                    <tbody>{rows}</tbody>
                </table>
            </div>
        </div>"""

    @classmethod
    def _build_section8(cls, exec_record: dict) -> str:
        """
        Section 8 — Execution History.

        Reads reports/execution_history.json and renders the last 20 runs.
        The current run record is appended before this method is called.

        TODO: Populate the 'artifact_url' field from GITHUB_RUN_URL env var
              in conftest.pytest_sessionfinish for live GitHub Actions links.
        """
        history = cls._load_history()

        if not history:
            placeholder = """
            <div class="note" style="padding:20px;text-align:center;color:#95a5a6">
                No execution history yet. History is recorded automatically after each run.
                <br><small>Data stored in: <code>reports/execution_history.json</code></small>
            </div>"""
            return f"""
            <div class="section collapsible-section" id="sec8">
                <div class="section-header" onclick="toggleSection('sec8')">
                    <h2>📜 Section 8 — Execution History</h2>
                    <span class="toggle-icon" id="sec8-icon">▼</span>
                </div>
                <div class="section-body" id="sec8-body">{placeholder}</div>
            </div>"""

        rows = ""
        for rec in reversed(history):
            pass_pct = rec.get("pass_pct", 0)
            pct_color = cls._pct_color(pass_pct)
            artifact = rec.get("artifact_url", "")
            artifact_html = (
                f"<a href='{artifact}' target='_blank' "
                f"style='color:{_BLUE};text-decoration:none'>🔗 View</a>"
                if artifact else "<span style='color:#bdc3c7'>—</span>"
            )
            is_current = rec.get("is_current", False)
            row_style = "background:#f0f9ff;font-weight:600" if is_current else ""

            rows += f"""
            <tr style="{row_style}">
                <td>{rec.get('date', '—')} {'<span class="badge-current">CURRENT</span>' if is_current else ''}</td>
                <td><code>{rec.get('branch', '—')}</code></td>
                <td>{rec.get('environment', '—')}</td>
                <td>{rec.get('exec_type', '—').upper()}</td>
                <td style="text-align:center">{rec.get('total', '—')}</td>
                <td style="text-align:center;color:{_GREEN}">{rec.get('passed', '—')}</td>
                <td style="text-align:center;color:{_RED}">{rec.get('failed', '—')}</td>
                <td>{cls._pct_badge(pass_pct)}</td>
                <td>{artifact_html}</td>
            </tr>"""

        return f"""
        <div class="section collapsible-section" id="sec8">
            <div class="section-header" onclick="toggleSection('sec8')">
                <h2>📜 Section 8 — Execution History</h2>
                <span class="toggle-icon" id="sec8-icon">▼</span>
            </div>
            <div class="section-body" id="sec8-body">
                <p class="note" style="margin-bottom:16px">
                    Last {len(history)} runs recorded in
                    <code>reports/execution_history.json</code>.
                    Set <code>GITHUB_RUN_URL</code> env var in GitHub Actions to
                    populate artifact links.
                </p>
                <table>
                    <thead><tr>
                        <th>Date</th><th>Branch</th><th>Environment</th>
                        <th>Run Type</th><th style="text-align:center">Total</th>
                        <th style="text-align:center">Passed</th>
                        <th style="text-align:center">Failed</th>
                        <th>Pass Rate</th><th>Artifact</th>
                    </tr></thead>
                    <tbody>{rows}</tbody>
                </table>
            </div>
        </div>"""

    @classmethod
    def _build_section9(cls, results: list) -> str:
        """
        Section 9 — Coverage Gap Analysis.

        Automatically highlights endpoints with:
          - No tests run
          - Only 1 test case
          - Missing Negative tests
          - Missing Security tests
          - Missing Validation tests
          - Coverage < 80%
        """
        # Build endpoint summary
        ep_data: dict = defaultdict(list)
        for r in results:
            ep_data[r["endpoint"]].append(r)
        for ep in ENDPOINT_REGISTRY:
            if ep not in ep_data:
                ep_data[ep] = []

        gaps: list = []
        for ep, ep_results in ep_data.items():
            reg_info    = ENDPOINT_REGISTRY.get(ep, {})
            planned_tcs = reg_info.get("planned_tcs", 0)
            total       = len(ep_results)
            service     = reg_info.get("service", cls._classify_service(ep))

            has_negative   = any("Negative"   in r["scenarios"] for r in ep_results)
            has_security   = any("Security"   in r["scenarios"] for r in ep_results)
            has_validation = any("Validation" in r["scenarios"] for r in ep_results)

            coverage_pct = (
                min(round((total / planned_tcs) * 100, 1), 100.0)
                if planned_tcs > 0 else (100.0 if total > 0 else 0.0)
            )

            issues: list = []
            severity = "low"

            if total == 0:
                issues.append(("🔴", "No tests run", "high"))
                severity = "high"
            if total == 1:
                issues.append(("🟡", "Only 1 test case", "medium"))
                if severity != "high":
                    severity = "medium"
            if not has_negative and total > 0:
                issues.append(("🔴", "Missing Negative tests", "high"))
                severity = "high"
            if not has_security and total > 0:
                issues.append(("🔴", "Missing Security tests", "high"))
                severity = "high"
            if not has_validation and total > 0:
                issues.append(("🟡", "Missing Validation tests", "medium"))
                if severity != "high":
                    severity = "medium"
            if coverage_pct < 80 and total > 0:
                issues.append(("🟡", f"Coverage only {coverage_pct}%", "medium"))
                if severity != "high":
                    severity = "medium"

            if issues:
                gaps.append({
                    "endpoint":     ep,
                    "service":      service,
                    "total":        total,
                    "coverage_pct": coverage_pct,
                    "issues":       issues,
                    "severity":     severity,
                })

        # Sort: high severity first
        gaps.sort(key=lambda x: (0 if x["severity"] == "high" else 1, x["endpoint"]))

        if not gaps:
            body = """
            <div style="text-align:center;padding:30px;color:#27ae60">
                <div style="font-size:48px">✅</div>
                <div style="font-size:16px;font-weight:600;margin-top:8px">
                    No coverage gaps detected!
                </div>
                <div class="note">All endpoints meet the minimum coverage criteria.</div>
            </div>"""
        else:
            high_count = sum(1 for g in gaps if g["severity"] == "high")
            med_count  = sum(1 for g in gaps if g["severity"] == "medium")

            summary = f"""
            <div style="display:flex;gap:16px;margin-bottom:20px;flex-wrap:wrap">
                <div style="padding:10px 20px;border-radius:8px;background:#fdf2f2;
                    border:1px solid {_RED};color:{_RED};font-weight:700">
                    🔴 High Priority: {high_count}
                </div>
                <div style="padding:10px 20px;border-radius:8px;background:#fefce8;
                    border:1px solid {_AMBER};color:{_AMBER};font-weight:700">
                    🟡 Medium Priority: {med_count}
                </div>
            </div>"""

            rows = ""
            for gap in gaps:
                sev_color = _RED if gap["severity"] == "high" else _AMBER
                sev_bg    = "#fdf2f2" if gap["severity"] == "high" else "#fefce8"
                method    = gap["endpoint"].split(" ")[0] if " " in gap["endpoint"] else "?"
                mc        = {"GET": _GREEN, "POST": _BLUE, "PUT": _ORANGE,
                             "PATCH": _PURPLE, "DELETE": _RED}.get(method, _GREY)

                issues_html = " ".join(
                    f"<span style='display:inline-block;padding:2px 8px;border-radius:4px;"
                    f"font-size:11px;font-weight:600;background:{sev_color}20;"
                    f"color:{sev_color};margin:2px'>{icon} {msg}</span>"
                    for icon, msg, _ in gap["issues"]
                )

                rows += f"""
                <tr style="background:{sev_bg}">
                    <td>
                        <span style="display:inline-block;padding:2px 8px;border-radius:4px;
                            font-size:11px;font-weight:700;background:{mc}20;color:{mc};
                            border:1px solid {mc};margin-right:6px">{method}</span>
                        <code style="font-size:12px">{gap['endpoint'].replace(method + ' ', '', 1)}</code>
                    </td>
                    <td style="font-size:12px;color:#555">{gap['service']}</td>
                    <td style="text-align:center">{gap['total']}</td>
                    <td>{cls._pct_badge(gap['coverage_pct'])}</td>
                    <td>{issues_html}</td>
                </tr>"""

            body = summary + f"""
            <table>
                <thead><tr>
                    <th>Endpoint</th><th>Service</th>
                    <th style="text-align:center">TCs Run</th>
                    <th>Coverage</th><th>Issues</th>
                </tr></thead>
                <tbody>{rows}</tbody>
            </table>"""

        return f"""
        <div class="section collapsible-section" id="sec9">
            <div class="section-header" onclick="toggleSection('sec9')">
                <h2>⚠️ Section 9 — Coverage Gap Analysis</h2>
                <span class="toggle-icon" id="sec9-icon">▼</span>
            </div>
            <div class="section-body" id="sec9-body">
                <p class="note" style="margin-bottom:16px">
                    Automatically identifies endpoints with insufficient coverage.
                    Resolve <span style="color:{_RED}">🔴 High</span> priority gaps first.
                </p>
                {body}
            </div>
        </div>"""

    @classmethod
    def _build_section10(cls, results: list) -> str:
        """
        Section 10 — Recommendations.

        Auto-generates top-5 APIs needing more tests, services with
        lowest/highest coverage, and missing scenario types.
        """
        # ── Top 5 endpoints needing more tests ────────────────────────
        ep_data: dict = defaultdict(list)
        for r in results:
            ep_data[r["endpoint"]].append(r)
        for ep in ENDPOINT_REGISTRY:
            if ep not in ep_data:
                ep_data[ep] = []

        ep_scores: list = []
        for ep, ep_results in ep_data.items():
            total   = len(ep_results)
            planned = ENDPOINT_REGISTRY.get(ep, {}).get("planned_tcs", 0)
            has_neg = any("Negative"   in r["scenarios"] for r in ep_results)
            has_sec = any("Security"   in r["scenarios"] for r in ep_results)
            has_val = any("Validation" in r["scenarios"] for r in ep_results)
            score   = 0
            if total == 0:         score += 40
            if not has_neg:        score += 20
            if not has_sec:        score += 20
            if not has_val:        score += 10
            if total == 1:         score += 10
            if planned > 0 and total < planned:
                score += int((1 - total / planned) * 20)
            ep_scores.append((ep, score, total))

        top5 = sorted(ep_scores, key=lambda x: -x[1])[:5]

        top5_html = ""
        for i, (ep, score, total) in enumerate(top5, 1):
            svc = ENDPOINT_REGISTRY.get(ep, {}).get("service", "—")
            top5_html += f"""
            <div style="display:flex;align-items:center;gap:12px;
                padding:10px 14px;border-radius:6px;margin-bottom:8px;
                background:#fff8f0;border-left:4px solid {_ORANGE}">
                <div style="font-size:24px;font-weight:800;color:{_ORANGE};
                    min-width:28px;text-align:center">{i}</div>
                <div>
                    <div style="font-weight:700;font-size:13px;color:#2c3e50">
                        <code>{ep}</code>
                    </div>
                    <div class="note">{svc} &nbsp;·&nbsp; {total} test(s) run</div>
                </div>
            </div>"""

        # ── Service coverage summary ───────────────────────────────────
        svc_pct: dict = {}
        for svc, data in API_COVERAGE_DATA.items():
            pct = round((data["automated"] / data["delivered"]) * 100, 1) if data["delivered"] else 0.0
            svc_pct[svc] = pct

        sorted_svcs = sorted(svc_pct.items(), key=lambda x: x[1])
        lowest  = sorted_svcs[:2]
        highest = sorted_svcs[-2:][::-1]

        low_html = "".join(
            f"<div style='padding:8px 14px;border-radius:6px;margin-bottom:6px;"
            f"background:#fdf2f2;border-left:4px solid {_RED}'>"
            f"<strong>{svc}</strong> — {cls._pct_badge(pct)}</div>"
            for svc, pct in lowest
        )
        high_html = "".join(
            f"<div style='padding:8px 14px;border-radius:6px;margin-bottom:6px;"
            f"background:#f0fdf4;border-left:4px solid {_GREEN}'>"
            f"<strong>{svc}</strong> — {cls._pct_badge(pct)}</div>"
            for svc, pct in highest
        )

        # ── Missing scenario types (overall) ──────────────────────────
        scenario_types = ["Positive", "Negative", "Validation", "Security", "Performance"]
        missing_scenarios: list = []
        for sc in scenario_types:
            count = sum(1 for r in results if sc in r["scenarios"])
            if count == 0:
                missing_scenarios.append(sc)

        missing_html = (
            "".join(
                f"<span style='display:inline-block;padding:4px 12px;"
                f"border-radius:12px;margin:3px;font-size:12px;font-weight:600;"
                f"background:{_RED}20;color:{_RED};border:1px solid {_RED}'>"
                f"⚠️ {sc}</span>"
                for sc in missing_scenarios
            )
            if missing_scenarios
            else f"<span style='color:{_GREEN};font-weight:600'>✅ All scenario types present</span>"
        )

        return f"""
        <div class="section collapsible-section" id="sec10">
            <div class="section-header" onclick="toggleSection('sec10')">
                <h2>💡 Section 10 — Recommendations</h2>
                <span class="toggle-icon" id="sec10-icon">▼</span>
            </div>
            <div class="section-body" id="sec10-body">
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;flex-wrap:wrap">

                    <div>
                        <h3 style="font-size:14px;color:{_NAVY};margin-bottom:12px">
                            🔥 Top 5 APIs Needing More Tests
                        </h3>
                        {top5_html}
                    </div>

                    <div>
                        <h3 style="font-size:14px;color:{_RED};margin-bottom:12px">
                            📉 Services with Lowest Coverage
                        </h3>
                        {low_html}
                        <h3 style="font-size:14px;color:{_GREEN};margin-bottom:12px;margin-top:20px">
                            📈 Services with Highest Coverage
                        </h3>
                        {high_html}
                    </div>

                </div>

                <div style="margin-top:20px">
                    <h3 style="font-size:14px;color:{_NAVY};margin-bottom:10px">
                        🧩 Missing Scenario Types (this run)
                    </h3>
                    {missing_html}
                </div>

                <div style="margin-top:20px;padding:14px 16px;background:#f0f4ff;
                    border-left:4px solid {_NAVY};border-radius:4px">
                    <strong style="font-size:13px">📌 Next Steps to improve coverage:</strong>
                    <ol style="margin:8px 0 0 18px;font-size:13px;line-height:1.8;color:#555">
                        <li>Add <code>@pytest.mark.endpoint("METHOD /path")</code> to all test classes
                            for precise endpoint attribution in Section 4.</li>
                        <li>Resolve all 🔴 High-priority gaps in Section 9 first.</li>
                        <li>Ensure every endpoint has at least 1 Negative and 1 Security test.</li>
                        <li>Update <code>API_COVERAGE_DATA</code> and
                            <code>TEST_CASE_COVERAGE_DATA</code> in
                            <code>utils/coverage_metrics_report.py</code> as new APIs are added.</li>
                        <li>Set <code>GITHUB_RUN_URL</code> env var in GitHub Actions to
                            enable artifact links in Section 8.</li>
                    </ol>
                </div>
            </div>
        </div>"""

    # ------------------------------------------------------------------ #
    # Main entry point
    # ------------------------------------------------------------------ #

    @classmethod
    def generate(cls, output_path: str, exec_type: str = "custom") -> None:
        """
        Generate the full enterprise dashboard HTML report.

        Args:
            output_path: Full file path for the output HTML file.
            exec_type:   'smoke' | 'regression' | 'custom'
        """
        results = cls._results

        # ── Execution timing ──────────────────────────────────────────
        duration_secs = (
            cls._session_end_time - cls._session_start_time
            if cls._session_end_time > cls._session_start_time
            else 0.0
        )
        duration_str = cls._format_duration(duration_secs)

        # ── Overall aggregation ───────────────────────────────────────
        overall = cls._aggregate(results)

        # ── Timestamp label ───────────────────────────────────────────
        stem     = Path(output_path).stem
        ts_label = stem.replace(f"pickpro_{exec_type}_automation_metrics_", "")

        # ── Build execution history record ────────────────────────────
        exec_record = {
            "date":         datetime.now().strftime("%Y-%m-%d %H:%M"),
            "branch":       os.getenv("GITHUB_REF_NAME", os.getenv("BRANCH_NAME", "N/A")),
            "environment":  os.getenv("ENVIRONMENT", "QA").upper(),
            "exec_type":    exec_type,
            "total":        overall["total"],
            "passed":       overall["passed"],
            "failed":       overall["failed"],
            "skipped":      overall["skipped"],
            "pass_pct":     overall["pass_pct"],
            "duration":     duration_str,
            "artifact_url": os.getenv("GITHUB_RUN_URL", ""),
            "is_current":   True,
        }
        # Mark previous entries as not current
        history = cls._load_history()
        for h in history:
            h["is_current"] = False
        cls._save_history(exec_record)

        # ── Swagger-driven delivered API counts ───────────────────────
        # Fetch the latest swagger.json from all 3 services and update
        # API_COVERAGE_DATA["delivered"] dynamically.  Falls back to
        # existing hardcoded values if Swagger is unreachable.
        # Also prints the dynamic terminal summary to stdout.
        cls._fetch_swagger_delivered_counts()

        # ── Framework-wide inventory (AST scan — run-independent) ─────
        # Always scan the complete tests/ directory so Section 2 and
        # Section 3B show framework-level counts regardless of which
        # subset was executed in this run.
        cls.collect_framework_inventory()

        # ── API Inventory Engine (markdown parser + comparator) ────────
        # Parses all docs/API-Endpoint-Ticket-Mapping*.md files, compares
        # against the automated endpoint inventory, and computes the 7
        # required metrics for Section 3C. Must run after
        # collect_framework_inventory() so _FILE_TO_ENDPOINT is available.
        cls.collect_documented_inventory()
        cls.compute_api_inventory_metrics()

        # ── Build all sections ────────────────────────────────────────
        # Sections 8, 9, 10 are internal-only and excluded from the
        # client-facing report. Their builder methods are retained for
        # potential internal use but are not rendered in the HTML output.
        sec1  = cls._build_section1(overall, exec_type, duration_str, ts_label)
        sec2  = cls._build_section2(results)
        sec3  = cls._build_section3()
        sec3b = cls._build_section3b()
        sec3c = cls._build_section3c()
        sec4  = cls._build_section4(results)
        sec5  = cls._build_section5(results)
        sec6  = cls._build_section6(results)
        sec7  = cls._build_section7()

        # ── Navigation TOC ────────────────────────────────────────────
        nav_items = [
            ("sec1",  "📊 Execution Summary"),
            ("sec2",  "🎯 Automation Coverage"),
            ("sec3",  "🏗️ Service Coverage"),
            ("sec3b", "📋 TC Coverage"),
            ("sec3c", "🗂️ API Inventory"),
            ("sec4",  "🎯 Endpoint Coverage"),
            ("sec5",  "🎭 Scenario Coverage"),
            ("sec6",  "🔗 HTTP Methods"),
            ("sec7",  "✅ Definition of Done"),
        ]
        nav_html = "".join(
            f'<a href="#{sid}" onclick="scrollToSection(\'{sid}\')" '
            f'class="nav-link">{label}</a>'
            for sid, label in nav_items
        )

        # ── Pass rate pill for header ─────────────────────────────────
        pass_color = cls._pct_color(overall["pass_pct"])
        env        = os.getenv("ENVIRONMENT", "QA").upper()

        # ── Full HTML ─────────────────────────────────────────────────
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PickPro 2.0 — API Automation Dashboard</title>
    <style>
        /* ── Reset & Base ─────────────────────────────────────── */
        *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
        html {{ scroll-behavior: smooth; }}
        body {{
            font-family: 'Segoe UI', system-ui, -apple-system, Arial, sans-serif;
            background: #f0f2f7;
            color: #2c3e50;
            padding: 0;
            min-height: 100vh;
        }}

        /* ── Top navigation bar ───────────────────────────────── */
        .top-nav {{
            position: sticky;
            top: 0;
            z-index: 100;
            background: #1a237e;
            padding: 0 24px;
            display: flex;
            align-items: center;
            gap: 4px;
            overflow-x: auto;
            box-shadow: 0 2px 8px rgba(0,0,0,0.25);
            scrollbar-width: none;
        }}
        .top-nav::-webkit-scrollbar {{ display: none; }}
        .nav-link {{
            color: rgba(255,255,255,0.8);
            text-decoration: none;
            padding: 12px 14px;
            font-size: 12px;
            font-weight: 500;
            white-space: nowrap;
            border-bottom: 3px solid transparent;
            transition: all 0.2s;
        }}
        .nav-link:hover {{
            color: white;
            border-bottom-color: #90caf9;
            background: rgba(255,255,255,0.08);
        }}

        /* ── Page wrapper ─────────────────────────────────────── */
        .page-wrapper {{ max-width: 1400px; margin: 0 auto; padding: 24px; }}

        /* ── Header ───────────────────────────────────────────── */
        .header {{
            background: linear-gradient(135deg, #1a237e 0%, #283593 50%, #1565c0 100%);
            color: white;
            padding: 28px 32px;
            border-radius: 12px;
            margin-bottom: 24px;
            box-shadow: 0 4px 16px rgba(26,35,126,0.3);
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 16px;
        }}
        .header-left h1 {{
            font-size: 24px;
            font-weight: 800;
            letter-spacing: -0.5px;
            margin-bottom: 6px;
        }}
        .header-left p {{ font-size: 13px; opacity: 0.8; line-height: 1.6; }}
        .header-right {{
            display: flex;
            flex-direction: column;
            align-items: flex-end;
            gap: 8px;
        }}
        .pass-rate-pill {{
            font-size: 28px;
            font-weight: 800;
            padding: 8px 20px;
            border-radius: 50px;
            background: rgba(255,255,255,0.15);
            border: 2px solid rgba(255,255,255,0.3);
        }}

        /* ── Collapsible sections ─────────────────────────────── */
        .section {{
            background: white;
            border-radius: 12px;
            margin-bottom: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.06);
            overflow: hidden;
        }}
        .section-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 18px 24px;
            cursor: pointer;
            border-bottom: 2px solid #e8eaf6;
            user-select: none;
            transition: background 0.2s;
        }}
        .section-header:hover {{ background: #f8f9ff; }}
        .section-header h2 {{
            font-size: 16px;
            font-weight: 700;
            color: #1a237e;
        }}
        .toggle-icon {{
            font-size: 14px;
            color: #7f8c8d;
            transition: transform 0.3s;
        }}
        .toggle-icon.collapsed {{ transform: rotate(-90deg); }}
        .section-body {{
            padding: 24px;
            transition: max-height 0.4s ease, opacity 0.3s;
        }}
        .section-body.hidden {{
            display: none;
        }}

        /* ── KPI grid ─────────────────────────────────────────── */
        .kpi-grid {{
            display: flex;
            flex-wrap: wrap;
            gap: 14px;
        }}
        .kpi-card {{
            background: white;
            border: 1px solid #e8eaf6;
            border-top: 4px solid #1a237e;
            border-radius: 10px;
            padding: 16px 20px;
            min-width: 130px;
            text-align: center;
            box-shadow: 0 2px 6px rgba(0,0,0,0.06);
            transition: transform 0.2s, box-shadow 0.2s;
            flex: 1;
            max-width: 200px;
        }}
        .kpi-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }}
        .kpi-icon {{ font-size: 20px; margin-bottom: 6px; }}
        .kpi-value {{ font-size: 30px; font-weight: 800; color: #2c3e50; }}
        .kpi-label {{ font-size: 11px; color: #7f8c8d; margin-top: 4px; font-weight: 500; }}

        /* ── Tables ───────────────────────────────────────────── */
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }}
        thead th {{
            background: #1a237e;
            color: white;
            padding: 11px 14px;
            text-align: left;
            font-weight: 600;
            font-size: 12px;
            letter-spacing: 0.3px;
            white-space: nowrap;
        }}
        td {{
            padding: 10px 14px;
            border-bottom: 1px solid #f0f0f0;
            vertical-align: middle;
        }}
        tbody tr:hover td {{ background: #f8f9ff; }}
        tbody tr:last-child td {{ border-bottom: none; }}

        /* ── Badges ───────────────────────────────────────────── */
        .badge-current {{
            display: inline-block;
            padding: 1px 8px;
            border-radius: 10px;
            font-size: 10px;
            font-weight: 700;
            background: #e3f2fd;
            color: #1565c0;
            border: 1px solid #90caf9;
            margin-left: 6px;
        }}
        .warn-badge {{
            display: inline-block;
            padding: 2px 7px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
            background: #fff8e1;
            color: #f57f17;
            border: 1px solid #ffe082;
            margin: 1px 2px;
        }}

        /* ── Notes ────────────────────────────────────────────── */
        .note {{
            font-size: 12px;
            color: #7f8c8d;
            line-height: 1.7;
        }}
        code {{
            background: #f0f0f0;
            padding: 1px 6px;
            border-radius: 3px;
            font-size: 11px;
            font-family: 'Consolas', 'Courier New', monospace;
        }}

        /* ── Footer ───────────────────────────────────────────── */
        .footer {{
            text-align: center;
            font-size: 12px;
            color: #95a5a6;
            margin-top: 24px;
            padding: 16px;
        }}

        /* ── Responsive ───────────────────────────────────────── */
        @media (max-width: 768px) {{
            .page-wrapper {{ padding: 12px; }}
            .kpi-card {{ min-width: 100px; max-width: 100%; }}
            .header {{ flex-direction: column; }}
            .header-right {{ align-items: flex-start; }}
        }}
    </style>
</head>
<body>

<!-- Sticky navigation -->
<nav class="top-nav">
    {nav_html}
</nav>

<div class="page-wrapper">

<!-- Header -->
<div class="header" id="top">
    <div class="header-left">
        <h1>📊 PickPro 2.0 — API Automation Dashboard</h1>
        <p>
            Project: <strong>PeakLogix</strong> &nbsp;·&nbsp;
            Framework: <strong>Python + Pytest + Requests</strong> &nbsp;·&nbsp;
            Environment: <strong>{env}</strong> &nbsp;·&nbsp;
            Run Type: <strong>{exec_type.upper()}</strong> &nbsp;·&nbsp;
            Generated: <strong>{ts_label.replace("_", " ")}</strong>
        </p>
    </div>
    <div class="header-right">
        <div class="pass-rate-pill" style="color:{pass_color}">
            {overall['pass_pct']}% Pass Rate
        </div>
        <div style="font-size:12px;opacity:0.75">
            {overall['passed']} passed &nbsp;/&nbsp;
            {overall['failed']} failed &nbsp;/&nbsp;
            {overall['total']} total
        </div>
    </div>
</div>

{sec1}
{sec2}
{sec3}
{sec3b}
{sec3c}
{sec4}
{sec5}
{sec6}
{sec7}

<div class="footer">
    Generated by PickPro 2.0 API Automation Framework &nbsp;·&nbsp;
    {Path(output_path).name} &nbsp;·&nbsp;
    <a href="#top" style="color:#1a237e;text-decoration:none">↑ Back to top</a>
</div>

</div><!-- /page-wrapper -->

<script>
    /* Collapsible section toggle */
    function toggleSection(id) {{
        const body = document.getElementById(id + '-body');
        const icon = document.getElementById(id + '-icon');
        if (!body) return;
        if (body.classList.contains('hidden')) {{
            body.classList.remove('hidden');
            icon.classList.remove('collapsed');
        }} else {{
            body.classList.add('hidden');
            icon.classList.add('collapsed');
        }}
    }}

    /* Smooth scroll to section and expand it */
    function scrollToSection(id) {{
        const el = document.getElementById(id);
        if (!el) return;
        const body = document.getElementById(id + '-body');
        const icon = document.getElementById(id + '-icon');
        if (body && body.classList.contains('hidden')) {{
            body.classList.remove('hidden');
            if (icon) icon.classList.remove('collapsed');
        }}
        setTimeout(() => el.scrollIntoView({{behavior: 'smooth', block: 'start'}}), 50);
    }}
</script>

</body>
</html>"""

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        Path(output_path).write_text(html, encoding="utf-8")
