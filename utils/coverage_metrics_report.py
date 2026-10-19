"""
PickPro 2.0  -  API Automation Enterprise Dashboard Report Generator (Registry-Based V2).

Purpose
---
Generate the client-facing HTML execution/coverage dashboard without allowing
test-file names, historical diffs, sprint metadata, or hardcoded counters to
silently become the API-coverage source of truth.

Coverage source-of-truth hierarchy
---
1. api-coverage/current/operation-registry.json
2. api-coverage/current/*-operation-registry.json
3. TEMPORARY migration fallback: latest "Accepted <Service> Baseline" in
   api-coverage/automation-backlog.md

The canonical registry is authoritative for API coverage. One operation is:

    SERVICE + HTTP METHOD + CANONICAL PATH

Final coverage states:
    AUTOMATED_VERIFIED
    PARTIAL
    BLOCKED
    NOT_AUTOMATED

Required invariant per service:
    AUTOMATED_VERIFIED + PARTIAL + BLOCKED + NOT_AUTOMATED
    == CURRENT_SWAGGER_OPERATIONS

PENDING_WORK:
    PARTIAL + BLOCKED + NOT_AUTOMATED

Important rules
---
- A Python test file is NOT an API.
- A test-data endpoint constant is NOT automation evidence.
- A passing test alone is NOT AUTOMATED_VERIFIED.
- POST/PUT/PATCH/DELETE/GET on the same route are separate Swagger operations.
- Historical diff/report files are audit artifacts only.
- SPRINT_DATA, ENDPOINT_REGISTRY and _FILE_TO_ENDPOINT may support display,
  diagnostics and migration, but MUST NOT drive current API coverage totals.
- IAM is excluded from API-coverage reporting unless explicitly enabled with a
  canonical Swagger registry.
- Auth is framework support by default and does not contribute to application
  service coverage.
- Live Swagger fetching is NOT performed automatically by this report generator.
- Full repository AST scanning is opt-in via COVERAGE_FULL_SCAN=1.

Execution Summary remains current-run only. API coverage is independent of which
pytest subset was executed.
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


# ======================================================================
# Coverage source configuration
# ======================================================================

# Resolve coverage paths from this file location, NOT from pytest's working directory.
#
# Expected repository layout:
#   <repo-root>/
#       api-coverage/
#       AutomationRepo/
#           utils/
#               coverage_metrics_report.py
#
# coverage_metrics_report.py lives at:
#   <repo-root>/AutomationRepo/utils/coverage_metrics_report.py
#
# Therefore:
#   parents[1] -> AutomationRepo
#   parents[1] -> automation repository root
REPORT_FILE = Path(__file__).resolve()
AUTOMATION_REPO_ROOT = REPORT_FILE.parents[1]
REPO_ROOT = REPORT_FILE.parents[1]

COVERAGE_ROOT = REPO_ROOT / "api-coverage"
CURRENT_COVERAGE_ROOT = COVERAGE_ROOT / "current"
CATALOG_ROOT = COVERAGE_ROOT / "catalog"
AUTOMATION_BACKLOG_PATH = COVERAGE_ROOT / "automation-backlog.md"

GLOBAL_OPERATION_REGISTRY = CURRENT_COVERAGE_ROOT / "operation-registry.json"
PER_SERVICE_REGISTRY_GLOB = "*-operation-registry.json"

FINAL_COVERAGE_STATES = frozenset({
    "AUTOMATED_VERIFIED",
    "PARTIAL",
    "BLOCKED",
    "NOT_AUTOMATED",
})

# These are application API-coverage services.
# Auth is support-only by default. IAM is intentionally excluded.
REPORTING_SERVICES = (
    "Order Service",
    "Settings Service",
    "BulkPro Service",
    "Inventory Service",
    "Event Service",
    "Employee Service",
    "Tenant Onboarding Service",
)

SERVICE_SLUG_TO_NAME = {
    "order": "Order Service",
    "settings": "Settings Service",
    "bulkpro": "BulkPro Service",
    "inventory": "Inventory Service",
    "event": "Event Service",
    "employee": "Employee Service",
    # Tenant Onboarding Service uses "tenant_service" as its test folder.
    # The slug "tenant_onboarding" would map to "tenant_onboarding_service"
    # which does not match the actual folder. The explicit alias in
    # custom_html_report._FOLDER_ALIASES handles folder detection.
    # This slug entry maps the catalog/registry service name to the display name.
    "tenant_onboarding": "Tenant Onboarding Service",
}

SERVICE_NAME_TO_SLUG = {
    value: key for key, value in SERVICE_SLUG_TO_NAME.items()
}

# Populated dynamically from the canonical registry / accepted baseline.
# Keep "pending" as a compatibility alias for old dashboard builders.
API_COVERAGE_DATA: dict = {
    service: {
        "delivered": 0,
        "automated": 0,
        "partial": 0,
        "blocked": 0,
        "not_automated": 0,
        "pending": 0,
        "pending_work": 0,
        "coverage_pct": 0.0,
        "source": "unavailable",
        "reconciled": False,
        "unreconciled": 0,
    }
    for service in REPORTING_SERVICES
}

# Test-case counts are execution/inventory metrics, NOT API coverage.
# They are populated from current-run results or an explicit full AST scan.
TEST_CASE_COVERAGE_DATA: dict = {
    service: {"total": 0, "automated": 0, "pending": 0}
    for service in REPORTING_SERVICES
}


# ======================================================================
# ^ Sprint Metrics  -  centralised sprint-by-sprint delivery data.
#    Update SPRINT_DATA as each sprint completes.
# ======================================================================
# Historical sprint delivery metadata
#
# IMPORTANT:
# This structure is retained only for historical/internal reporting.
#
# It MUST NOT determine:
#   - current Swagger operation counts
#   - AUTOMATED_VERIFIED counts
#   - pending API counts
#   - current API coverage percentages
#
# Current API coverage comes exclusively from the canonical
# operation registry when available.
# ======================================================================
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
        "sprint": "Sprint 111",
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
# * Endpoint registry  -  populated automatically from pytest markers.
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
    # -- Order Service ---
    "POST /api/orders":                                     {"service": "Order Service",    "planned_tcs": 12},
    "GET /api/v2/orders":                                   {"service": "Order Service",    "planned_tcs": 34},
    "GET /api/orders/{id}":                                 {"service": "Order Service",    "planned_tcs": 8},
    "PUT /api/orders/{id}":                                 {"service": "Order Service",    "planned_tcs": 8},
    "DELETE /api/orders/{id}":                              {"service": "Order Service",    "planned_tcs": 6},
    # -- Settings Service ---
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
    # -- BulkPro Service ---
    "GET /api/settings/bulkpro/App":                        {"service": "BulkPro Service",  "planned_tcs": 6},
    "PUT /api/settings/bulkpro/App/{id}":                   {"service": "BulkPro Service",  "planned_tcs": 7},
    "DELETE /api/settings/bulkpro/App/{id}":                {"service": "BulkPro Service",  "planned_tcs": 13},
    "GET /api/settings/bulkpro/config/menus":               {"service": "BulkPro Service",  "planned_tcs": 9},
    "PUT /api/settings/bulkpro/config/menus/{menuName}":    {"service": "BulkPro Service",  "planned_tcs": 8},
    "DELETE /api/settings/bulkpro/config/menus/{menuName}": {"service": "BulkPro Service",  "planned_tcs": 11},
    "GET /api/settings/bulkpro/config/params":              {"service": "BulkPro Service",  "planned_tcs": 8},
    "PUT /api/settings/bulkpro/config/params/{paramName}":  {"service": "BulkPro Service",  "planned_tcs": 8},
    # -- Auth Service ---
    "POST /api/auth/login":                                 {"service": "Auth Service",     "planned_tcs": 2},
}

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
# Helper: map test-file name  endpoint (best-effort fallback).
#
# Each value may be a single string OR a list of strings when a test file
# exercises more than one distinct HTTP Method + Endpoint combination.
#
# Priority used by collect_framework_inventory() and _derive_endpoint():
#   1. @pytest.mark.endpoint("METHOD /path") on class or method
#   2. This _FILE_TO_ENDPOINT dict   -  first entry used for display
#   3. "Not mapped" (shown in diagnostics)
#
# compute_api_inventory_metrics() expands every entry in the list so that
# each unique HTTP Method + Endpoint combination is counted once.
#
# Add a new entry here whenever a new test file is created and does not
# carry an explicit @pytest.mark.endpoint marker.
# ======================================================================
_FILE_TO_ENDPOINT: dict = {
    # -- Settings Service ---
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
    # -- Order Service ---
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

        # -- BulkPro Service ---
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

    # -- BulkPro Params Configuration ---
    "test_bulkpro_params_get_api.py": (
        "GET /api/settings/bulkpro/config/params"
    ),
    "test_bulkpro_params_put_api.py": [
        "PUT /api/settings/bulkpro/config/params/{paramName}",
        "GET /api/settings/bulkpro/config/params",
    ],

    # -- Settings Params ---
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

    # -- BulkPro Workstations ---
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

    # -- Auth Service ---
    "test_login_api.py": (
        "POST /api/auth/login"
    ),
    "test_bulkpro_token_api.py": (
        "POST /connect/token"
    ),
    "test_pickpro_token_api.py": (
        "POST /connect/token"
    ),

    # ->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->
    # Auto-generated entries from framework scan (Phase 6)
    # ->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->->

    # -- Inventory Service ---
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

    # -- Settings Service (new files) ---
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

    # -- BulkPro Service (new files) ---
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
    # Test-case inventory used by reporting.
    #
    # Default:
    #     current pytest execution
    #
    # COVERAGE_FULL_SCAN=1:
    #     complete repository AST scan
    #
    # API coverage itself remains independent of this inventory.
    _framework_inventory: list = []
    # Execution timing: set by conftest when session starts/ends
    _session_start_time: float = 0.0
    _session_end_time: float = 0.0

    # Canonical coverage state.
    _coverage_registry: list = []
    _coverage_registry_by_key: dict = {}
    _coverage_source: str = "unavailable"
    _coverage_valid: bool = False
    _coverage_proof_level: str = "NONE"  # REGISTRY | BASELINE_ONLY | NONE
    _coverage_errors: list = []
    _framework_inventory_scope: str = "current_run"

    # --- #
    # Classification helpers
    # --- #

    @staticmethod
    def _classify_service(nodeid: str) -> str:
        """Derive service name from the test node-ID path."""
        nid = nodeid.lower().replace("\\", "/")

        if "inventory_service" in nid:
            return "Inventory Service"
        if "bulkpro_service" in nid:
            return "BulkPro Service"
        if "order_service" in nid:
            return "Order Service"
        if "settings_service" in nid:
            return "Settings Service"
        if "event_service" in nid:
            return "Event Service"
        if "employee_service" in nid:
            return "Employee Service"
        # tenant_service folder maps to "Tenant Onboarding Service".
        # The slug-derived folder would be "tenant_onboarding_service"
        # which does not match the actual folder name.
        if "tenant_service" in nid:
            return "Tenant Onboarding Service"
        if "/auth/" in nid or "auth_service" in nid:
            return "Auth Support"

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
        Classify a test into one or more scenario types.

        Explicit pytest markers are authoritative. Test-name inference is used only
        as a supplement so Section 2/3B/5 remain consistent.
        """
        name = test_name.lower()
        marker_names = {
            (m[0] if isinstance(m, tuple) and m else m)
            for m in markers
            if isinstance(m, (str, tuple))
        }
        scenarios: list = []

        security_kw = [
            "without_auth", "unauthorized", "forbidden", "sql_injection",
            "invalid_token", "missing_token",
        ]
        if "security" in marker_names or any(kw in name for kw in security_kw):
            scenarios.append("Security")

        perf_kw = ["response_time", "performance"]
        if "performance" in marker_names or any(kw in name for kw in perf_kw):
            scenarios.append("Performance")

        if "smoke" in marker_names:
            scenarios.append("Smoke")
        if "regression" in marker_names:
            scenarios.append("Regression")

        negative_kw = [
            "invalid", "missing", "empty", "error", "not_found", "null",
            "blank", "duplicate", "malformed", "no_body", "without",
            "returns_400", "returns_401", "returns_403", "returns_404",
            "returns_409", "returns_415", "returns_422", "returns_500",
            "non_existing", "non-existing",
        ]
        if "negative" in marker_names or any(kw in name for kw in negative_kw):
            scenarios.append("Negative")

        validation_kw = [
            "structure", "schema", "data_type", "data_types", "field_validation",
            "verify", "validation", "response_structure", "data_fields",
            "fields_present", "sections_present", "fields_match",
        ]
        if "validation" in marker_names or any(kw in name for kw in validation_kw):
            scenarios.append("Validation")

        # Positive is explicitly multi-label. A validation/smoke/regression test can
        # still be positive when @pytest.mark.positive is present.
        if "positive" in marker_names:
            scenarios.append("Positive")
        elif "Negative" not in scenarios and "Security" not in scenarios:
            scenarios.append("Positive")

        seen = set()
        return [s for s in scenarios if not (s in seen or seen.add(s))]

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
          2. FILE_TO_ENDPOINT fallback map  -  first entry used when value is a list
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

    # --- #
    # Data collection
    # --- #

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
        wasxfail: str = "",
    ) -> None:
        """
        Record one current-run pytest result.

        HTTP method priority:
        1. Explicit pytest method marker
            (@pytest.mark.get / post / put / patch / delete)

        2. Endpoint attribution
            (@pytest.mark.endpoint("POST /api/..."))

        3. "Unknown" when neither source is available
        """

        test_name = (
            nodeid.split("::")[-1]
            if "::" in nodeid
            else nodeid
        )

        file_name = cls._extract_file_name(
            nodeid
        )

        service = cls._classify_service(
            nodeid
        )

        method = cls._classify_http_method(
            markers
        )

        scenarios = cls._classify_scenarios(
            test_name,
            markers,
        )

        if not endpoint:
            endpoint = cls._derive_endpoint(
                file_name,
                markers,
            )

        # If HTTP-method marker is absent, derive the method
        # from endpoint attribution when possible.
        if (
            method == "Unknown"
            and endpoint
            and endpoint not in {
                "Unknown",
                "Not mapped",
            }
        ):
            endpoint_parts = (
                str(endpoint)
                .strip()
                .split(" ", 1)
            )

            if (
                len(endpoint_parts) == 2
                and endpoint_parts[0].upper()
                in {
                    "GET",
                    "POST",
                    "PUT",
                    "PATCH",
                    "DELETE",
                }
            ):
                method = (
                    endpoint_parts[0]
                    .upper()
                )

        # ---
        # Normalize marker names
        # ---

        marker_names = {
            (
                marker[0]
                if isinstance(marker, tuple)
                and marker
                else marker
            )
            for marker in markers
            if isinstance(
                marker,
                (
                    str,
                    tuple,
                ),
            )
        }

        # ---
        # Store current-run result
        # ---

        cls._results.append({
            "nodeid": nodeid,
            "test_name": test_name,
            "file_name": file_name,
            "service": service,
            "endpoint": endpoint,
            "http_method": method,
            "scenarios": scenarios,
            "outcome": cls._resolve_outcome(str(outcome).lower(), wasxfail),

            "is_api": (
                "api"
                in marker_names
            ),

            "is_smoke": (
                "Smoke"
                in scenarios
            ),

            "is_regression": (
                "Regression"
                in scenarios
            ),

            "is_security": (
                "Security"
                in scenarios
            ),

            "is_performance": (
                "Performance"
                in scenarios
            ),

            "is_positive": (
                "Positive"
                in scenarios
            ),

            "is_negative": (
                "Negative"
                in scenarios
            ),

            "is_validation": (
                "Validation"
                in scenarios
            ),
        })

    @classmethod
    def reset(cls) -> None:
        """
        Clear all execution, inventory and coverage state.
        """

        cls._results = []
        cls._framework_inventory = []

        cls._documented_inventory = {}
        cls._api_inventory_metrics = {}
        cls._undocumented_automated = []

        cls._session_start_time = 0.0
        cls._session_end_time = 0.0

        cls._coverage_registry = []
        cls._coverage_registry_by_key = {}

        cls._coverage_source = "unavailable"
        cls._coverage_valid = False
        cls._coverage_proof_level = "NONE"
        cls._coverage_errors = []

        cls._framework_inventory_scope = (
            "current_run"
        )

        for service in REPORTING_SERVICES:
            API_COVERAGE_DATA[
                service
            ].update({
                "delivered": 0,
                "automated": 0,
                "partial": 0,
                "blocked": 0,
                "not_automated": 0,
                "pending": 0,
                "pending_work": 0,
                "coverage_pct": 0.0,
                "source": "unavailable",
                "reconciled": False,
                "unreconciled": 0,
            })

            TEST_CASE_COVERAGE_DATA[
                service
            ].update({
                "total": 0,
                "automated": 0,
                "pending": 0,
            })

    # --- #
    # Framework-wide inventory (AST-based, run-independent)
    # --- #

    @staticmethod
    def _extract_ast_markers(decorator_list: list) -> list:
        """
        Extract pytest marker names from a list of AST decorator nodes.

        Handles two forms:
          @pytest.mark.smoke                       'smoke'
          @pytest.mark.endpoint("POST /api/x")    'endpoint'  (name only)
        """
        markers: list = []
        for dec in decorator_list:
            # @pytest.mark.xxx   -  bare Attribute node
            if (
                isinstance(dec, ast.Attribute)
                and isinstance(dec.value, ast.Attribute)
                and dec.value.attr == "mark"
                and isinstance(dec.value.value, ast.Name)
                and dec.value.value.id == "pytest"
            ):
                markers.append(dec.attr)

            # @pytest.mark.xxx(...)   -  Call node wrapping Attribute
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
        Scan all test_*.py files using AST parsing.

        Supports:
          - Test* class methods
          - module-level test_* functions

        No tests are executed during this scan.

        Endpoint priority:
          1. method/function @pytest.mark.endpoint
          2. class @pytest.mark.endpoint
          3. _FILE_TO_ENDPOINT fallback
          4. "Not mapped"
        """

        inventory = []

        tests_dir = (
            AUTOMATION_REPO_ROOT
            / "tests"
        )

        if not tests_dir.exists():
            cls._framework_inventory = []
            return

        def build_record(
            *,
            test_file,
            rel_path,
            file_name,
            test_name,
            nodeid,
            function_node,
            inherited_markers=None,
            inherited_endpoint="",
        ):
            inherited_markers = (
                inherited_markers
                or []
            )

            function_markers = (
                cls._extract_ast_markers(
                    function_node.decorator_list
                )
            )

            function_endpoint = (
                cls._extract_endpoint_from_ast_decorators(
                    function_node.decorator_list
                )
            )

            all_markers = []
            seen_markers = set()

            for marker in (
                function_markers
                + inherited_markers
            ):
                if marker not in seen_markers:
                    seen_markers.add(marker)
                    all_markers.append(marker)

            fallback = _FILE_TO_ENDPOINT.get(
                file_name,
                "Not mapped",
            )

            if isinstance(
                fallback,
                list,
            ):
                fallback = (
                    fallback[0]
                    if fallback
                    else "Not mapped"
                )

            endpoint = (
                function_endpoint
                or inherited_endpoint
                or fallback
            )

            service = (
                cls._classify_service(
                    nodeid
                )
            )

            method = (
                cls._classify_http_method(
                    all_markers
                )
            )

            # If HTTP-method marker is absent, derive the method
            # from endpoint attribution when possible.
            if (
                method == "Unknown"
                and endpoint
                and endpoint != "Not mapped"
            ):
                endpoint_parts = (
                    str(endpoint)
                    .strip()
                    .split(" ", 1)
                )

                if (
                    len(endpoint_parts) == 2
                    and endpoint_parts[0].upper()
                    in {
                        "GET",
                        "POST",
                        "PUT",
                        "PATCH",
                        "DELETE",
                    }
                ):
                    method = (
                        endpoint_parts[0]
                        .upper()
                    )

            scenarios = (
                cls._classify_scenarios(
                    test_name,
                    all_markers,
                )
            )

            inventory.append({
                "nodeid": nodeid,
                "test_name": test_name,
                "file_name": file_name,
                "service": service,
                "endpoint": endpoint,
                "http_method": method,
                "scenarios": scenarios,

                "is_api": (
                    "api"
                    in all_markers
                ),

                "is_smoke": (
                    "smoke"
                    in all_markers
                ),

                "is_regression": (
                    "regression"
                    in all_markers
                ),

                "is_security": (
                    "Security"
                    in scenarios
                ),

                "is_positive": (
                    "Positive"
                    in scenarios
                ),

                "is_negative": (
                    "Negative"
                    in scenarios
                ),

                "is_validation": (
                    "Validation"
                    in scenarios
                ),

                "is_performance": (
                    "Performance"
                    in scenarios
                ),
            })

        for test_file in sorted(
            tests_dir.rglob(
                "test_*.py"
            )
        ):
            try:
                source = test_file.read_text(
                    encoding="utf-8",
                    errors="replace",
                )

                tree = ast.parse(
                    source,
                    filename=str(
                        test_file
                    ),
                )

            except (
                SyntaxError,
                OSError,
                ValueError,
            ):
                continue

            try:
                rel_path = (
                    test_file
                    .relative_to(
                        AUTOMATION_REPO_ROOT
                    )
                    .as_posix()
                )

            except ValueError:
                rel_path = (
                    test_file.as_posix()
                )

            file_name = (
                test_file.name
            )

            # ---
            # Module-level test functions
            # ---

            for node in tree.body:

                if (
                    isinstance(
                        node,
                        (
                            ast.FunctionDef,
                            ast.AsyncFunctionDef,
                        ),
                    )
                    and node.name.startswith(
                        "test_"
                    )
                ):
                    nodeid = (
                        f"{rel_path}"
                        f"::{node.name}"
                    )

                    build_record(
                        test_file=test_file,
                        rel_path=rel_path,
                        file_name=file_name,
                        test_name=node.name,
                        nodeid=nodeid,
                        function_node=node,
                    )

            # ---
            # Test classes
            # ---

            for node in tree.body:

                if not (
                    isinstance(
                        node,
                        ast.ClassDef,
                    )
                    and node.name.startswith(
                        "Test"
                    )
                ):
                    continue

                class_markers = (
                    cls._extract_ast_markers(
                        node.decorator_list
                    )
                )

                class_endpoint = (
                    cls._extract_endpoint_from_ast_decorators(
                        node.decorator_list
                    )
                )

                for item in node.body:

                    if not (
                        isinstance(
                            item,
                            (
                                ast.FunctionDef,
                                ast.AsyncFunctionDef,
                            ),
                        )
                        and item.name.startswith(
                            "test_"
                        )
                    ):
                        continue

                    nodeid = (
                        f"{rel_path}"
                        f"::{node.name}"
                        f"::{item.name}"
                    )

                    build_record(
                        test_file=test_file,
                        rel_path=rel_path,
                        file_name=file_name,
                        test_name=item.name,
                        nodeid=nodeid,
                        function_node=item,
                        inherited_markers=(
                            class_markers
                        ),
                        inherited_endpoint=(
                            class_endpoint
                        ),
                    )

        cls._framework_inventory = (
            inventory
        )

    # --- #
    # Aggregation helpers
    # --- #

    @staticmethod
    def _resolve_outcome(outcome: str, wasxfail: str) -> str:
        """
        Map pytest raw outcome + wasxfail to the correct execution bucket.

        pytest behavior:
          skipped + wasxfail -> xfailed  (expected failure, did fail)
          passed  + wasxfail -> xpassed  (expected failure, but passed)
          "error"            -> error    (setup/teardown error, when forwarded)
          all others         -> outcome as-is

        NOTE on scope: conftest.pytest_runtest_makereport only forwards the
        'call' phase to this reporter. Pure setup/teardown ERRORS and
        COLLECTION errors are therefore not captured here by default; they are
        correctly surfaced by pytest's own exit status and by
        CustomHTMLReport (the execution report), which classifies setup/
        teardown/collection failures as ERROR. The 'error' bucket below exists
        so that IF an error outcome is forwarded, the reconciliation total
        stays correct:
            total == passed + failed + skipped + xfailed + xpassed + error
        DESELECTED tests are never passed to this hook by pytest, so they are
        inherently excluded and cannot be double-counted.
        """
        if wasxfail and outcome == "skipped":
            return "xfailed"
        if wasxfail and outcome == "passed":
            return "xpassed"
        return outcome

    @staticmethod
    def _aggregate(records: list) -> dict:
        """
        Aggregate a list of result dicts into totals.

        Reconciliation invariant (single execution scope):
            total == passed + failed + skipped + xfailed + xpassed + error

        Pass rate is intentionally passed / total (xfailed/xpassed/error are
        NOT counted as passed). xpassed is reported separately for review.
        """
        total   = len(records)
        passed  = sum(1 for r in records if r["outcome"] == "passed")
        failed  = sum(1 for r in records if r["outcome"] == "failed")
        skipped = sum(1 for r in records if r["outcome"] == "skipped")
        xfailed = sum(1 for r in records if r["outcome"] == "xfailed")
        xpassed = sum(1 for r in records if r["outcome"] == "xpassed")
        error   = sum(1 for r in records if r["outcome"] == "error")
        pass_pct = round((passed / total) * 100, 1) if total else 0.0

        # Reconciliation self-check: any record whose outcome is none of the
        # known buckets is counted as "other" so the invariant can be verified.
        known = {"passed", "failed", "skipped", "xfailed", "xpassed", "error"}
        other = sum(1 for r in records if r["outcome"] not in known)

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "xfailed": xfailed,
            "xpassed": xpassed,
            "error": error,
            "other": other,
            "reconciles": (
                passed + failed + skipped + xfailed + xpassed + error + other
                == total
            ),
            "pass_pct": pass_pct,
        }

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

    # --- #
    # API Inventory Engine  -  Markdown parser + comparator
    # --- #

    # Markdown files that serve as the source of truth for documented APIs.
    # Paths are relative to the project root (where pytest is run from).
    _MARKDOWN_FILES: tuple = (
        "docs/API-Endpoint-Ticket-Mapping 1.md",
        "docs/API-Endpoint-Ticket-Mapping-Sprint8-9.md",
        "docs/API-Endpoint-Ticket-Mapping-Sprint10.md",
    )

    # Populated by collect_documented_inventory()  -  keyed by
    # "METHOD /normalized/path" (lowercase, typed constraints stripped).
    _documented_inventory: dict = {}

    # Populated by compute_api_inventory_metrics()  -  the 7 required metrics.
    _api_inventory_metrics: dict = {}

    # Populated by compute_api_inventory_metrics()  -  list of undocumented
    # automated endpoint dicts for rendering in Section 3C.
    _undocumented_automated: list = []

    # -- Path normalisation ---

    @staticmethod
    def _normalize_endpoint_path(raw_path: str) -> str:
        """
        Normalise an endpoint path for inventory comparison.

        Rules applied:
          1. Strip leading/trailing whitespace and backtick/quote wrappers.
          2. Ensure a leading slash.
          3. Strip typed route constraints: {id:guid} -> {id}, {id:int} -> {id}.
          4. PRESERVE path-parameter NAMES (lowercased) so that different
             parameter names remain distinct canonical operations:
               /api/tenants/{id}            -> /api/tenants/{id}
               /api/tenants/{requestNumber} -> /api/tenants/{requestnumber}
             {id} and {requestNumber} are DIFFERENT canonical routes and must
             NOT collapse to the same key. This matches
             CustomHTMLReport._normalize_registry_path so BOTH reporting
             implementations use identical canonical identity.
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
        # Strip typed constraints: {name:type} -> {name}
        # Parameter NAMES are intentionally preserved so distinct parameter
        # names stay distinct canonical operations. Casing is normalised by
        # the final .lower().
        path = re.sub(r'\{(\w+):[^}]+\}', r'{\1}', path)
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

    # -- Markdown parser ---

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

    # -- Comparator + metrics calculator ---

    @classmethod
    def compute_api_inventory_metrics(cls) -> dict:
        """

        Compare the automated endpoint inventory from _FILE_TO_ENDPOINT
        against the documented inventory from markdown files.
        and compute the 7 required metrics.

        Returns a dict with keys:
          documented_count           -  unique documented endpoints (markdown)
          automated_count            -  unique automated endpoints (framework)
          automated_matching_docs    -  automated endpoints that match markdown
          undocumented_automated     -  automated endpoints NOT in any markdown
          overall_inventory          -  union of documented + automated
          pending_documented         -  documented but not yet automated
          overall_coverage_pct       -  automated / overall_inventory * 100
          documented_coverage_pct    -  matching_docs / documented_count * 100

        Also populates cls._undocumented_automated (list of dicts for Section 3C).
        Also stores the result in cls._api_inventory_metrics.
        """
        doc_inv  = cls._documented_inventory      # keyed by "METHOD /norm/path"
        doc_keys = set(doc_inv.keys())             # comparison-normalised keys

        # -- Build automated endpoint set ---
        # Automated API source of truth: _FILE_TO_ENDPOINT values.
        # SPRINT_DATA is reporting metadata only and must not add automated APIs.
        # Each entry: (method, norm_path, display_key, source_files)
        automated_raw: dict = {}  # comp_key  {method, norm_path, display_key, sources}

        # Build reverse map: primary endpoint string  [file names]
        #
        # Convention (already applied in _derive_endpoint()):
        #   - str  value  that string is the primary endpoint
        #   - list value  FIRST element is the primary endpoint;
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

        # Process _FILE_TO_ENDPOINT  -  each individual ep_str is already expanded
        for ep_str, files in ep_to_files.items():
            parts = ep_str.split(' ', 1)
            if len(parts) == 2 and parts[0].upper() in {'GET', 'POST', 'PUT', 'PATCH', 'DELETE'}:
                _add_automated(parts[0].upper(), parts[1], files)

        # ---
        # Automated inventory is derived ONLY from the automation framework.
        #
        # SPRINT_DATA is reporting metadata only.
        # It must NOT contribute endpoints to the automated inventory,
        # otherwise sprint planning data inflates automation coverage.
        # ---

        # -- Compare automated vs documented ---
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

        # -- Pending documented (documented but not automated) ---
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

        # -- Metrics ---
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
                (
                    "[CoverageMetricsReport] "
                    f"{undoc_count} automated endpoint(s) "
                    "are not present in any developer "
                    "mapping file."
                ),
                UserWarning,
                stacklevel=2,
            )

        return metrics


        # if undoc_count > 0:
        #     import warnings
        #     warnings.warn(
        #         f"[CoverageMetricsReport] {undoc_count} automated endpoint(s) are not "
        #         f"present in any developer mapping file. See Section 3C of the dashboard "
        #         f"report for the full list.",
        #         UserWarning,
        #         stacklevel=2,
        #     )

        #     print("\n" + "=" * 100)
        #     print("API INVENTORY DEBUG")
        #     print("=" * 100)
        #     print(f"Mapped test files          : {len(_FILE_TO_ENDPOINT)}")
        #     print(f"Unique automated endpoints : {len(automated_raw)}")
        #     print(f"Matching Markdown          : {matching_count}")
        #     print(f"Not in Markdown            : {undoc_count}")
        #     print("-" * 100)

        #     for endpoint_key, endpoint_info in sorted(automated_raw.items()):
        #         source_files = endpoint_info["sources"]

        #         if len(source_files) > 1:
        #             print(f"\nDUPLICATE ENDPOINT: {endpoint_key}")
        #             for source_file in source_files:
        #                 print(f"  - {source_file}")

        #     print("=" * 100 + "\n")

        #     return metrics

    # --- #
    # Canonical operation-registry coverage integration
    # --- #

    @staticmethod
    def _canonical_service_name(raw_service: str) -> str:
        """Normalize registry service labels to report service names."""
        raw = (raw_service or "").strip()
        if raw in REPORTING_SERVICES:
            return raw
        key = raw.lower().replace(" service", "").strip()
        return SERVICE_SLUG_TO_NAME.get(key, raw)

    @classmethod
    def _canonical_operation_key(cls, service: str, method: str, path: str) -> str:
        """
        Canonical operation identity.

        Path parameter names are intentionally normalized by
        _normalize_endpoint_path(), so {id}, {zoneId}, {code}, etc. compare by
        route position rather than variable naming.
        """
        svc = cls._canonical_service_name(service)
        method = (method or "").upper().strip()
        norm_path = cls._normalize_endpoint_path(path or "")
        return f"{svc}|{method}|{norm_path}"

    @staticmethod
    def _extract_registry_records(payload) -> list:
        """Accept either a JSON list or {'operations': [...]} registry shape."""
        if isinstance(payload, list):
            return payload
        if isinstance(payload, dict):
            operations = payload.get("operations")
            if isinstance(operations, list):
                return operations
        return []

    @classmethod
    def _find_registry_files(cls) -> list:
        """
        Return canonical registry files in precedence order.

        A global registry wins. Otherwise all per-service registries are merged.
        """
        if GLOBAL_OPERATION_REGISTRY.exists():
            return [GLOBAL_OPERATION_REGISTRY]

        if not CURRENT_COVERAGE_ROOT.exists():
            return []

        return sorted(
            p for p in CURRENT_COVERAGE_ROOT.glob(PER_SERVICE_REGISTRY_GLOB)
            if p.name != GLOBAL_OPERATION_REGISTRY.name
        )

    @classmethod
    def _load_canonical_operation_registry(cls) -> bool:
        """
        Load and strictly validate canonical operation records.

        Required fields per record:
            service, method, path, state

        Optional:
            swagger_present (defaults True)
            canonical_key
            test_files
            test_data
            coverage
            partial_reason
            blocked_reason
            batch
            evidence
        """
        cls._coverage_registry = []
        cls._coverage_registry_by_key = {}
        cls._coverage_errors = []

        registry_files = cls._find_registry_files()
        if not registry_files:
            return False

        records: list = []
        for path in registry_files:
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except Exception as exc:
                cls._coverage_errors.append(f"{path}: unreadable JSON: {exc}")
                continue

            file_records = cls._extract_registry_records(payload)
            if not file_records:
                cls._coverage_errors.append(f"{path}: no 'operations' list found")
                continue
            records.extend(file_records)

        seen: dict = {}

        for index, raw in enumerate(records, start=1):
            if not isinstance(raw, dict):
                cls._coverage_errors.append(
                    f"registry row {index}: expected object, got {type(raw).__name__}"
                )
                continue

            service = cls._canonical_service_name(
                str(raw.get("service", ""))
            )

            method = str(
                raw.get("method", "")
            ).upper().strip()

            path = str(
                raw.get("path", "")
            ).strip()

            state = str(
                raw.get("state", "")
            ).upper().strip()

            swagger_present = raw.get(
                "swagger_present"
            )

            if service not in REPORTING_SERVICES:
                continue

            if method not in {
                "GET",
                "POST",
                "PUT",
                "PATCH",
                "DELETE",
            }:
                cls._coverage_errors.append(
                    (
                        f"registry row {index}: "
                        f"invalid method {method!r}"
                    )
                )
                continue

            if not path:
                cls._coverage_errors.append(
                    f"registry row {index}: missing path"
                )
                continue

            if state not in FINAL_COVERAGE_STATES:
                cls._coverage_errors.append(
                    (
                        f"registry row {index}: "
                        f"invalid state {state!r} "
                        f"for {method} {path}"
                    )
                )
                continue

            if not isinstance(
                swagger_present,
                bool,
            ):
                cls._coverage_errors.append(
                    (
                        f"registry row {index}: "
                        "swagger_present must be "
                        f"true/false for {method} {path}"
                    )
                )
                continue

            if swagger_present is False:
                continue

            key = cls._canonical_operation_key(service, method, path)
            if key in seen:
                cls._coverage_errors.append(
                    f"duplicate canonical operation: {key}"
                )
                continue

            normalized = dict(raw)
            normalized.update({
                "service": service,
                "method": method,
                "path": path,
                "state": state,
                "canonical_key": key,
                "swagger_present": True,
            })

            if state == "AUTOMATED_VERIFIED" and not normalized.get("test_files"):
                cls._coverage_errors.append(
                    f"{key}: AUTOMATED_VERIFIED has no test_files evidence"
                )

            if state == "PARTIAL" and not normalized.get("partial_reason"):
                cls._coverage_errors.append(
                    f"{key}: PARTIAL has no partial_reason"
                )

            if state == "BLOCKED" and not normalized.get("blocked_reason"):
                cls._coverage_errors.append(
                    f"{key}: BLOCKED has no blocked_reason"
                )

            seen[key] = normalized

        cls._coverage_registry = list(seen.values())
        cls._coverage_registry_by_key = seen

        if cls._coverage_errors:
            cls._coverage_valid = False
            cls._coverage_source = ", ".join(str(p) for p in registry_files)
            cls._coverage_proof_level = "REGISTRY_INVALID"
            return False

        cls._coverage_valid = True
        cls._coverage_source = ", ".join(str(p) for p in registry_files)
        cls._coverage_proof_level = "REGISTRY"
        return True

    @classmethod
    def _load_accepted_service_baselines(
        cls,
    ) -> bool:
        """
        Temporary legacy migration fallback.

        Supported legacy baseline services:
            Order Service
            Settings Service
            BulkPro Service
            Inventory Service

        Event Service and Employee Service should use
        the canonical operation registry. If no canonical
        registry exists, catalog-only denominators may be
        shown as UNRECONCILED.

        This fallback must never override an existing
        canonical operation registry.
        """
        if not AUTOMATION_BACKLOG_PATH.exists():
            return False

        try:
            body = AUTOMATION_BACKLOG_PATH.read_text(encoding="utf-8")
        except Exception as exc:
            cls._coverage_errors.append(
                f"Cannot read {AUTOMATION_BACKLOG_PATH}: {exc}"
            )
            return False

        service_patterns = {
            "Order Service": r"Accepted\s+Order(?:\s+Service)?\s+Baseline",
            "Settings Service": r"Accepted\s+Settings(?:\s+Service)?\s+Baseline",
            "BulkPro Service": r"Accepted\s+BulkPro(?:\s+Service)?\s+Baseline",
            "Inventory Service": r"Accepted\s+Inventory(?:\s+Service)?\s+Baseline",
        }

        loaded_services = []

        def _num(section: str, name: str):
            match = re.search(
                rf"{re.escape(name)}\s*=\s*(\d+)",
                section,
                flags=re.IGNORECASE,
            )
            return int(match.group(1)) if match else None

        for service_name, heading_pattern in service_patterns.items():

            matches = list(
                re.finditer(
                    rf"{heading_pattern}.*?(?=\n##\s|\Z)",
                    body,
                    flags=re.IGNORECASE | re.DOTALL,
                )
            )

            if not matches:
                # No accepted baseline yet for this service.
                # Leave it unavailable rather than inventing counts.
                continue

            section = matches[-1].group(0)

            delivered = _num(section, "CURRENT_SWAGGER_OPERATIONS")
            automated = _num(section, "AUTOMATED_VERIFIED")
            partial = _num(section, "PARTIAL")
            blocked = _num(section, "BLOCKED")
            not_automated = _num(section, "NOT_AUTOMATED")

            values = (
                delivered,
                automated,
                partial,
                blocked,
                not_automated,
            )

            if any(value is None for value in values):
                cls._coverage_errors.append(
                    f"{service_name}: accepted baseline is incomplete"
                )
                continue

            calculated_total = (
                automated
                + partial
                + blocked
                + not_automated
            )

            if calculated_total != delivered:
                cls._coverage_errors.append(
                    f"{service_name}: accepted baseline does not reconcile: "
                    f"{automated}+{partial}+{blocked}+{not_automated}"
                    f"!={delivered}"
                )
                continue

            pending_work = (
                partial
                + blocked
                + not_automated
            )

            coverage_pct = (
                round((automated / delivered) * 100, 1)
                if delivered
                else 0.0
            )

            API_COVERAGE_DATA[service_name].update({
                "delivered": delivered,
                "automated": automated,
                "partial": partial,
                "blocked": blocked,
                "not_automated": not_automated,
                "pending": pending_work,
                "pending_work": pending_work,
                "coverage_pct": coverage_pct,
                "source": "accepted_backlog_baseline",
                "reconciled": True,
                "unreconciled": 0,
            })

            loaded_services.append(service_name)

        if not loaded_services:
            return False

        cls._coverage_valid = True
        cls._coverage_source = str(AUTOMATION_BACKLOG_PATH)
        cls._coverage_proof_level = "BASELINE_ONLY"

        return True


    @classmethod
    def _load_catalog_counts_for_unreconciled_services(cls) -> bool:
        """
        Load Swagger-operation denominators from existing normalized catalog JSON.

        This does NOT infer automation state. If a service has a catalog but no
        accepted baseline/registry state, the service is shown as UNRECONCILED
        rather than as 0% or NOT_AUTOMATED.
        """
        if not CATALOG_ROOT.exists():
            return False

        loaded = False

        for service_name in REPORTING_SERVICES:
            data = API_COVERAGE_DATA[service_name]
            if data.get("reconciled"):
                continue

            slug = SERVICE_NAME_TO_SLUG[service_name]
            candidates = [
                CATALOG_ROOT / f"{slug}-apis-v2.json",
                CATALOG_ROOT / f"{slug}-apis.json",
            ]

            catalog_path = next((p for p in candidates if p.exists()), None)
            if catalog_path is None:
                continue

            try:
                payload = json.loads(catalog_path.read_text(encoding="utf-8"))
            except Exception as exc:
                cls._coverage_errors.append(f"{catalog_path}: unreadable JSON: {exc}")
                continue

            operation_count = payload.get("operation_count")
            if not isinstance(operation_count, int):
                keys = payload.get("keys")
                entries = payload.get("entries")
                if isinstance(keys, list):
                    operation_count = len(keys)
                elif isinstance(entries, dict):
                    operation_count = len(entries)

            if not isinstance(operation_count, int) or operation_count < 0:
                cls._coverage_errors.append(
                    f"{catalog_path}: unable to determine operation_count"
                )
                continue

            data.update({
                "delivered": operation_count,
                "automated": 0,
                "partial": 0,
                "blocked": 0,
                "not_automated": 0,
                "pending": 0,
                "pending_work": 0,
                "coverage_pct": 0.0,
                "source": f"catalog_only:{catalog_path.as_posix()}",
                "reconciled": False,
                "unreconciled": operation_count,
            })
            loaded = True

        return loaded

    @classmethod
    def _apply_registry_coverage_metrics(cls) -> None:
        """Populate API_COVERAGE_DATA entirely from canonical operation states."""
        for service in REPORTING_SERVICES:
            records = [
                r for r in cls._coverage_registry
                if r["service"] == service and r.get("swagger_present", True)
            ]
            delivered = len(records)
            automated = sum(
                1 for r in records if r["state"] == "AUTOMATED_VERIFIED"
            )
            partial = sum(1 for r in records if r["state"] == "PARTIAL")
            blocked = sum(1 for r in records if r["state"] == "BLOCKED")
            not_automated = sum(
                1 for r in records if r["state"] == "NOT_AUTOMATED"
            )
            pending_work = partial + blocked + not_automated

            if delivered and (
                automated + partial + blocked + not_automated != delivered
            ):
                cls._coverage_errors.append(
                    f"{service}: state totals do not equal current operations"
                )
                cls._coverage_valid = False

            API_COVERAGE_DATA[service].update({
                "delivered": delivered,
                "automated": automated,
                "partial": partial,
                "blocked": blocked,
                "not_automated": not_automated,
                "pending": pending_work,
                "pending_work": pending_work,
                "coverage_pct": (
                    round((automated / delivered) * 100, 1)
                    if delivered else 0.0
                ),
                "source": "canonical_operation_registry",
                "reconciled": True,
                "unreconciled": 0,
            })

        total_delivered = sum(v["delivered"] for v in API_COVERAGE_DATA.values())
        total_automated = sum(v["automated"] for v in API_COVERAGE_DATA.values())
        total_pending = sum(v["pending_work"] for v in API_COVERAGE_DATA.values())

        cls._api_inventory_metrics = {
            "documented_count": total_delivered,
            "automated_count": total_automated,
            "automated_matching_docs": total_automated,
            "undocumented_automated": 0,
            "overall_inventory": total_delivered,
            "pending_documented": total_pending,
            "overall_coverage_pct": (
                round(total_automated / total_delivered * 100, 1)
                if total_delivered else 0.0
            ),
            "documented_coverage_pct": (
                round(total_automated / total_delivered * 100, 1)
                if total_delivered else 0.0
            ),
            "pending_list": [
                {
                    "display_key": f"{r['method']} {r['path']}",
                    "service": r["service"],
                    "state": r["state"],
                    "reason": (
                        r.get("partial_reason")
                        or r.get("blocked_reason")
                        or ""
                    ),
                }
                for r in cls._coverage_registry
                if r["state"] != "AUTOMATED_VERIFIED"
            ],
        }
        cls._undocumented_automated = []

    @classmethod
    def _fetch_swagger_delivered_counts(cls) -> None:
        """
        Load current API coverage without performing network calls.

        Priority:
          1. canonical operation registry
          2. accepted service baselines
          3. catalog-only operation counts for services not yet reconciled

        Catalog-only services are explicitly UNRECONCILED. Their delivered count is
        visible, but no automation state or coverage percentage is invented.
        """
        for service in REPORTING_SERVICES:
            API_COVERAGE_DATA[service].update({
                "delivered": 0,
                "automated": 0,
                "partial": 0,
                "blocked": 0,
                "not_automated": 0,
                "pending": 0,
                "pending_work": 0,
                "coverage_pct": 0.0,
                "source": "unavailable",
                "reconciled": False,
                "unreconciled": 0,
            })

        cls._coverage_valid = False
        cls._coverage_source = "unavailable"
        cls._coverage_proof_level = "NONE"
        cls._coverage_errors = []

        if cls._load_canonical_operation_registry():
            cls._apply_registry_coverage_metrics()
            cls._coverage_proof_level = "REGISTRY"
            cls._coverage_source = cls._coverage_source or str(GLOBAL_OPERATION_REGISTRY)
        elif not cls._coverage_errors:
            baseline_loaded = cls._load_accepted_service_baselines()
            catalog_loaded = cls._load_catalog_counts_for_unreconciled_services()

            if baseline_loaded or catalog_loaded:
                reconciled_services = [
                    s for s, d in API_COVERAGE_DATA.items() if d.get("reconciled")
                ]
                unreconciled_services = [
                    s for s, d in API_COVERAGE_DATA.items()
                    if d.get("delivered", 0) > 0 and not d.get("reconciled")
                ]

                if reconciled_services and unreconciled_services:
                    cls._coverage_proof_level = "MIXED_BASELINE_CATALOG"
                elif reconciled_services:
                    cls._coverage_proof_level = "BASELINE_ONLY"
                else:
                    cls._coverage_proof_level = "CATALOG_ONLY"

                sources = sorted({
                    d["source"]
                    for d in API_COVERAGE_DATA.values()
                    if d.get("source") != "unavailable"
                })
                cls._coverage_source = "; ".join(sources) if sources else "unavailable"
                cls._coverage_valid = True

                reconciled_records = [
                    d for d in API_COVERAGE_DATA.values() if d.get("reconciled")
                ]
                total_reconciled = sum(d["delivered"] for d in reconciled_records)
                total_automated = sum(d["automated"] for d in reconciled_records)
                total_pending = sum(d["pending_work"] for d in reconciled_records)
                reconciled_pct = (
                    round(total_automated / total_reconciled * 100, 1)
                    if total_reconciled else 0.0
                )

                cls._api_inventory_metrics = {
                    "documented_count": sum(
                        d["delivered"] for d in API_COVERAGE_DATA.values()
                    ),
                    "automated_count": total_automated,
                    "automated_matching_docs": total_automated,
                    "undocumented_automated": 0,
                    "overall_inventory": sum(
                        d["delivered"] for d in API_COVERAGE_DATA.values()
                    ),
                    "pending_documented": total_pending,
                    "overall_coverage_pct": reconciled_pct,
                    "documented_coverage_pct": reconciled_pct,
                    "pending_list": [],
                }
                cls._undocumented_automated = []

        cls._validate_reconciliation({}, [])
        cls._print_terminal_summary([])

    @classmethod
    def _validate_reconciliation(
        cls,
        swagger_results: dict = None,
        duplicate_mappings: list = None,
    ) -> None:
        """Validate reconciled states without treating catalog-only services as 0%."""
        errors = list(cls._coverage_errors)

        for service, data in API_COVERAGE_DATA.items():
            delivered = data["delivered"]
            automated = data["automated"]
            partial = data.get("partial", 0)
            blocked = data.get("blocked", 0)
            not_automated = data.get("not_automated", 0)
            pending_work = data.get("pending_work", 0)
            reconciled = data.get("reconciled", False)
            unreconciled = data.get("unreconciled", 0)

            if reconciled:
                if automated + partial + blocked + not_automated != delivered:
                    errors.append(
                        f"{service}: reconciled state totals "
                        f"{automated}+{partial}+{blocked}+{not_automated}!={delivered}"
                    )
                if partial + blocked + not_automated != pending_work:
                    errors.append(
                        f"{service}: pending_work={pending_work}, expected "
                        f"{partial + blocked + not_automated}"
                    )
                if unreconciled != 0:
                    errors.append(f"{service}: reconciled service has unreconciled rows")
            elif delivered:
                if any((automated, partial, blocked, not_automated, pending_work)):
                    errors.append(
                        f"{service}: catalog-only service must not invent coverage states"
                    )
                if unreconciled != delivered:
                    errors.append(
                        f"{service}: unreconciled={unreconciled}, expected {delivered}"
                    )

        cls._coverage_errors = list(dict.fromkeys(errors))
        cls._coverage_valid = bool(
            any(d["delivered"] for d in API_COVERAGE_DATA.values())
            and not cls._coverage_errors
        )

        if cls._coverage_errors:
            print("\n" + "!" * 88)
            print("  COVERAGE DATA INVALID")
            print("!" * 88)
            for err in cls._coverage_errors:
                print(f"  - {err}")
            print("!" * 88 + "\n")

    @classmethod
    def _print_terminal_summary(cls, duplicate_mappings: list = None) -> None:
        """Print an honest service summary including unreconciled catalog-only scope."""
        print("\n" + "=" * 112)
        print("  PICKPRO 2.0 - API COVERAGE SUMMARY")
        print("=" * 112)
        print(f"  Coverage source : {cls._coverage_source}")
        print(f"  Proof level     : {cls._coverage_proof_level}")
        print(f"  Data valid      : {'YES' if cls._coverage_valid else 'NO'}")

        print(
            f"\n  {'Service':<22} {'Swagger':>8} {'Verified':>9} "
            f"{'Partial':>8} {'Blocked':>8} {'NotAuto':>8} "
            f"{'Pending':>8} {'Unrecon':>8} {'Coverage':>10}"
        )
        print("  " + "-" * 103)

        for service, data in API_COVERAGE_DATA.items():
            if data.get("reconciled"):
                coverage = f"{data.get('coverage_pct', 0.0):.1f}%"
                verified = str(data.get("automated", 0))
                partial = str(data.get("partial", 0))
                blocked = str(data.get("blocked", 0))
                not_auto = str(data.get("not_automated", 0))
                pending = str(data.get("pending_work", 0))
            else:
                coverage = "N/A"
                verified = partial = blocked = not_auto = pending = "-"

            print(
                f"  {service:<22} {data.get('delivered', 0):>8} {verified:>9} "
                f"{partial:>8} {blocked:>8} {not_auto:>8} "
                f"{pending:>8} {data.get('unreconciled', 0):>8} {coverage:>10}"
            )

        # Overall API coverage totals.
        total_delivered = sum(
            data.get("delivered", 0)
            for data in API_COVERAGE_DATA.values()
        )
        total_automated = sum(
            data.get("automated", 0)
            for data in API_COVERAGE_DATA.values()
        )
        total_partial = sum(
            data.get("partial", 0)
            for data in API_COVERAGE_DATA.values()
        )
        total_blocked = sum(
            data.get("blocked", 0)
            for data in API_COVERAGE_DATA.values()
        )
        total_not_auto = sum(
            data.get("not_automated", 0)
            for data in API_COVERAGE_DATA.values()
        )
        total_pending = sum(
            data.get("pending_work", 0)
            for data in API_COVERAGE_DATA.values()
        )
        total_unreconciled = sum(
            data.get("unreconciled", 0)
            for data in API_COVERAGE_DATA.values()
        )

        # Only show an overall percentage when all delivered operations
        # are reconciled. This prevents misleading coverage for
        # catalog-only/unreconciled API inventories.
        if total_delivered > 0 and total_unreconciled == 0:
            total_coverage = f"{(total_automated / total_delivered) * 100:.1f}%"
        else:
            total_coverage = "N/A"

        print("  " + "-" * 103)
        print(
            f"  {'TOTAL':<22} {total_delivered:>8} {total_automated:>9} "
            f"{total_partial:>8} {total_blocked:>8} {total_not_auto:>8} "
            f"{total_pending:>8} {total_unreconciled:>8} {total_coverage:>10}"
        )

        print("=" * 112 + "\n")

    # --- #
    # Section 3C - API Inventory Analysis
    # --- #

    @classmethod
    def _build_section3c(cls) -> str:
        """Section 3C - coverage-source and reconciliation integrity view."""
        rows = ""
        for service, data in API_COVERAGE_DATA.items():
            status = "RECONCILED" if data.get("reconciled") else "UNRECONCILED"
            color = _GREEN if data.get("reconciled") else _AMBER
            rows += f"""
            <tr>
                <td><strong>{service}</strong></td>
                <td style="text-align:center">{data['delivered']}</td>
                <td><span style="color:{color};font-weight:700">{status}</span></td>
                <td><code>{data.get('source', 'unavailable')}</code></td>
            </tr>"""

        detail = ""
        pending_list = cls._api_inventory_metrics.get("pending_list", [])
        if cls._coverage_proof_level == "REGISTRY" and pending_list:
            pending_rows = ""
            for item in pending_list[:25]:
                pending_rows += f"""
                <tr>
                    <td>{item.get('service','')}</td>
                    <td><code>{item.get('display_key','')}</code></td>
                    <td>{item.get('state','')}</td>
                    <td>{item.get('reason','')}</td>
                </tr>"""
            detail = f"""
            <h3 style="margin:20px 0 10px">Outstanding operation details</h3>
            <table>
                <thead><tr>
                    <th>Service</th><th>Operation</th><th>State</th><th>Reason</th>
                </tr></thead>
                <tbody>{pending_rows}</tbody>
            </table>"""
        else:
            detail = """
            <div class="note" style="margin-top:16px;padding:12px 16px;
                background:#fff8e1;border-left:4px solid #f39c12;border-radius:4px">
                Operation-level pending details are not shown until the canonical
                operation registry exists. Baseline/catalog summaries must not be
                expanded using historical Markdown mappings or hardcoded filename maps.
            </div>"""

        return f"""
        <div class="section collapsible-section" id="sec3c">
            <div class="section-header" onclick="toggleSection('sec3c')">
                <h2>Section 3C - Coverage Data Integrity</h2>
                <span class="toggle-icon" id="sec3c-icon">v</span>
            </div>
            <div class="section-body" id="sec3c-body">
                <p class="note" style="margin-bottom:16px">
                    Coverage source hierarchy: canonical operation registry ->
                    accepted service baseline -> catalog-only denominator.
                    Historical diff/report files, SPRINT_DATA and filename mappings
                    are not current coverage authority.
                </p>
                <table>
                    <thead><tr>
                        <th>Service</th><th style="text-align:center">Swagger Ops</th>
                        <th>State</th><th>Source</th>
                    </tr></thead>
                    <tbody>{rows}</tbody>
                </table>
                {detail}
            </div>
        </div>"""

    # --- #
    # Execution History helpers
    # --- #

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
    def _save_history(
        cls,
        record: dict,
    ) -> None:
        history = cls._load_history()

        for item in history:
            item["is_current"] = False

        history.append(
            record
        )

        history = (
            history[-20:]
        )

        history_file = (
            cls._history_file()
        )

        history_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        history_file.write_text(
            json.dumps(
                history,
                indent=2,
            ),
            encoding="utf-8",
        )

    # --- #
    # Section builders
    # --- #

    @classmethod
    def _build_section1(cls, overall: dict, exec_type: str,
                        duration: str, ts_label: str) -> str:
        """
        Section 1  -  Execution Summary (current run ONLY).

        Displays two groups:
          Group 1 - Execution Outcomes : Executed, Passed, Failed, Skipped,
                                         XFAILED, XPASSED, Pass Rate
          Group 2 - Run Context        : Execution Time, Environment

        Removed from stakeholder view: Branch, Run Type, Date field
        (a single human-readable timestamp is shown in the header instead).
        """
        pct_color = cls._pct_color(overall["pass_pct"])
        env       = os.getenv("ENVIRONMENT", "QA").upper()

        # --- Group 1: Execution outcome cards ---
        xfailed = overall.get("xfailed", 0)
        xpassed = overall.get("xpassed", 0)
        error   = overall.get("error", 0)

        outcome_cards = [
            ("Executed Tests", overall["total"],   _NAVY,   ""),
            ("Passed",         overall["passed"],  _GREEN,  ""),
            ("Failed",         overall["failed"],  _RED,    ""),
            ("Skipped",        overall["skipped"], _GREY,   ""),
            ("XFailed",        xfailed,            _AMBER,  ""),
            ("XPassed",        xpassed,            _TEAL,   ""),
            ("Errors",         error,              _ORANGE, ""),
        ]

        cards_html = ""
        for label, value, color, icon in outcome_cards:
            cards_html += f"""
            <div class="kpi-card" style="border-top-color:{color}">
                <div class="kpi-icon">{icon}</div>
                <div class="kpi-value" style="color:{color}">{value}</div>
                <div class="kpi-label">{label}</div>
            </div>"""

        # Pass rate card with progress bar
        cards_html += f"""
        <div class="kpi-card" style="border-top-color:{pct_color}">
            <div class="kpi-icon"></div>
            <div class="kpi-value" style="color:{pct_color}">{overall['pass_pct']}%</div>
            <div class="kpi-label">Pass Rate</div>
            <div style="margin-top:8px">{cls._progress_bar(overall['pass_pct'])}</div>
        </div>"""

        # --- Horizontal divider between groups ---
        divider = """
        <div style="width:100%;border-top:1px solid #e8eaf6;margin:16px 0 8px 0;
                    flex-basis:100%;height:0"></div>
        <div style="width:100%;font-size:11px;font-weight:700;color:#7f8c8d;
                    text-transform:uppercase;letter-spacing:1px;
                    margin-bottom:8px;flex-basis:100%">
            Run Context
        </div>"""

        cards_html += divider

        # --- Group 2: Run context cards (Environment + Execution Time only) ---
        meta_cards = [
            (" Execution Time", duration, _TEAL),
            (" Environment",    env,      _BLUE),
        ]
        for label, value, color in meta_cards:
            cards_html += f"""
            <div class="kpi-card" style="border-top-color:{color}">
                <div class="kpi-label" style="font-size:13px;font-weight:600;color:{color}">{label}</div>
                <div style="font-size:15px;font-weight:700;color:#2c3e50;margin-top:6px">{value}</div>
            </div>"""

        # Reconciliation note: xfail/xpass semantics explanation
        xfail_note = ""
        if xfailed > 0 or xpassed > 0:
            xfail_note = f"""
            <div class="note" style="margin-top:12px;padding:10px 14px;
                background:#fffbe6;border-left:3px solid {_AMBER};border-radius:4px">
                <strong>XFailed ({xfailed}):</strong> Tests expected to fail that did fail
                (known backend defects &mdash; defect sentinels working correctly).
                &nbsp;&nbsp;
                <strong>XPassed ({xpassed}):</strong> Tests expected to fail that passed
                (possible backend fix &mdash; review and remove xfail marker if confirmed).
            </div>"""

        return f"""
        <div class="section collapsible-section" id="sec1">
            <div class="section-header" onclick="toggleSection('sec1')">
                <h2> Section 1  -  Execution Summary</h2>
                <span class="toggle-icon" id="sec1-icon">v</span>
            </div>
            <div class="section-body" id="sec1-body">
                <p class="note" style="margin-bottom:16px">
                    Live results for <strong>this execution only</strong>.
                    Automation coverage metrics are in Section 2.
                </p>
                <div class="kpi-grid">{cards_html}</div>
                {xfail_note}
            </div>
        </div>"""

    @classmethod
    def _build_section2(cls, results: list) -> str:
        """
        Section 2  -  Framework-wide Automation Coverage Summary.

        API coverage is RUN-INDEPENDENT:
          - Swagger/OpenAPI catalog defines which current API operations exist.
          - Canonical operation reconciliation defines AUTOMATED_VERIFIED /
            PARTIAL / BLOCKED / NOT_AUTOMATED.
          - The latest pytest execution is NOT used to calculate API coverage.

        Test-case inventory depends on the configured inventory scope:

            COVERAGE_FULL_SCAN=1
                Complete repository AST inventory.

            Default
                Current pytest execution only.

        API coverage remains run-independent and registry-based.
          - They are not calculated from only the tests selected in the latest run.

        Missing/unreconciled API state is shown explicitly and is never silently
        converted to 0% automated coverage.
        """

        # ---
        # API coverage  -  use canonical reconciled coverage data only.
        # _fetch_swagger_delivered_counts() is called before Section 2.
        # ---
        service_data = [
            API_COVERAGE_DATA[service]
            for service in REPORTING_SERVICES
            if service in API_COVERAGE_DATA
        ]

        known_swagger_ops = sum(
            int(d.get("delivered", 0) or 0)
            for d in service_data
        )

        reconciled_ops = sum(
            int(d.get("delivered", 0) or 0)
            for d in service_data
            if d.get("reconciled")
        )

        unreconciled_ops = sum(
            int(d.get("unreconciled", 0) or 0)
            for d in service_data
            if not d.get("reconciled")
        )

        automated_verified = sum(
            int(d.get("automated", 0) or 0)
            for d in service_data
            if d.get("reconciled")
        )

        partial = sum(
            int(d.get("partial", 0) or 0)
            for d in service_data
            if d.get("reconciled")
        )

        blocked = sum(
            int(d.get("blocked", 0) or 0)
            for d in service_data
            if d.get("reconciled")
        )

        not_automated = sum(
            int(d.get("not_automated", 0) or 0)
            for d in service_data
            if d.get("reconciled")
        )

        pending_work = partial + blocked + not_automated

        reconciled_state_total = (
            automated_verified + partial + blocked + not_automated
        )

        # The framework-wide coverage percentage is only authoritative when
        # every known Swagger operation has reconciled state evidence.
        coverage_complete = (
            known_swagger_ops > 0
            and unreconciled_ops == 0
            and reconciled_ops == known_swagger_ops
            and reconciled_state_total == known_swagger_ops
        )

        if coverage_complete:
            api_coverage_pct = round(
                (automated_verified / known_swagger_ops) * 100, 1
            )
            coverage_display = f"{api_coverage_pct}%"
            coverage_label = "API Coverage %"
            coverage_bar = cls._progress_bar(api_coverage_pct)
            api_pct_color = cls._pct_color(api_coverage_pct)
        else:
            reconciled_pct = (
                round((automated_verified / reconciled_ops) * 100, 1)
                if reconciled_ops
                else None
            )
            coverage_display = (
                f"{reconciled_pct}%*"
                if reconciled_pct is not None
                else "N/A"
            )
            coverage_label = "Coverage (Reconciled Scope)"
            coverage_bar = (
                cls._progress_bar(reconciled_pct)
                if reconciled_pct is not None
                else ""
            )
            api_pct_color = (
                cls._pct_color(reconciled_pct)
                if reconciled_pct is not None
                else _GREY
            )

        # ---
        # Test-case inventory  -  always scan the COMPLETE framework for
        # Section 2. Do not use only the current pytest run.
        # ---
        # if cls._framework_inventory_scope != "full_repository_ast_scan":
        #     cls.collect_framework_inventory()
        #     cls._framework_inventory_scope = "full_repository_ast_scan"

        # inv = cls._framework_inventory



        # Respect the inventory scope selected in generate().
        #
        # COVERAGE_FULL_SCAN=1:
        #     Complete repository AST inventory.
        #
        # Otherwise:
        #     Current pytest execution only.
        #
        # API coverage itself remains registry-based and run-independent.
        inv = cls._framework_inventory
        inventory_available = bool(inv)

        if inventory_available:
            total_inv = len({t["nodeid"] for t in inv})
            smoke_count = sum(1 for t in inv if t.get("is_smoke"))
            regression_count = sum(1 for t in inv if t.get("is_regression"))
            security_count = sum(1 for t in inv if t.get("is_security"))
            perf_count = sum(1 for t in inv if t.get("is_performance"))
            positive_count = sum(1 for t in inv if t.get("is_positive"))
            negative_count = sum(1 for t in inv if t.get("is_negative"))
            validation_count = sum(1 for t in inv if t.get("is_validation"))
            test_file_count = len({
                t.get("file_name")
                for t in inv
                if t.get("file_name")
            })
        else:
            # Missing inventory must not silently look like genuine zero coverage.
            total_inv = smoke_count = regression_count = security_count = None
            perf_count = positive_count = negative_count = validation_count = None
            test_file_count = None

        def _tc_value(value):
            return value if value is not None else "N/A"

        # ---
        # API KPI cards  (Group 1 — API Coverage)
        # ---
        # Group 1 shows the four coverage KPIs plus Total Automated TCs.
        # pending_work (partial + blocked + not_automated) is still computed
        # above for the reconciliation note, but is intentionally NOT shown as
        # a separate "Remaining APIs to Automate" tile (removed per stakeholder
        # request — the pending breakdown remains available in Section 3).

        coverage_cards = f"""

        <div style="width:100%;font-size:11px;font-weight:700;color:#7f8c8d;
                    text-transform:uppercase;letter-spacing:1px;
                    margin-bottom:4px;flex-basis:100%">
            API Coverage
        </div>

        <div class="kpi-card" style="border-top-color:{_TEAL}">
            <div class="kpi-icon"></div>
            <div class="kpi-value" style="color:{_TEAL}">{known_swagger_ops}</div>
            <div class="kpi-label">Total Swagger APIs</div>
        </div>

        <div class="kpi-card" style="border-top-color:{_GREEN}">
            <div class="kpi-icon"></div>
            <div class="kpi-value" style="color:{_GREEN}">{automated_verified}</div>
            <div class="kpi-label">Automated &amp; Verified APIs</div>
        </div>

        <div class="kpi-card" style="border-top-color:{api_pct_color}">
            <div class="kpi-icon"></div>
            <div class="kpi-value" style="color:{api_pct_color}">{coverage_display}</div>
            <div class="kpi-label">{coverage_label}</div>
            <div style="margin-top:8px">{coverage_bar}</div>
        </div>

        <div class="kpi-card" style="border-top-color:{_ORANGE}">
            <div class="kpi-icon"></div>
            <div class="kpi-value" style="color:{_ORANGE}">{_tc_value(total_inv)}</div>
            <div class="kpi-label">Total Automated TCs</div>
        </div>


        <div style="width:100%;border-top:1px solid #e8eaf6;margin:12px 0 4px 0;
                    flex-basis:100%;height:0"></div>
        <div style="width:100%;font-size:11px;font-weight:700;color:#7f8c8d;
                    text-transform:uppercase;letter-spacing:1px;
                    margin-bottom:4px;flex-basis:100%">
            Test Execution Metrics
        </div>
        """

        # ---
        # TC KPI cards  (Group 2 — Test Execution Metrics)
        # Note: "Total Automated TCs" is already shown in Group 1 (coverage_cards).
        # Group 2 shows only the scenario-type breakdowns.
        # ---
        tc_cards = f"""
        <div class="kpi-card" style="border-top-color:{_BLUE}">
            <div class="kpi-icon"></div>
            <div class="kpi-value" style="color:{_BLUE}">{_tc_value(smoke_count)}</div>
            <div class="kpi-label">Smoke TCs</div>
        </div>

        <div class="kpi-card" style="border-top-color:{_NAVY}">
            <div class="kpi-icon"></div>
            <div class="kpi-value" style="color:{_NAVY}">{_tc_value(regression_count)}</div>
            <div class="kpi-label">Regression TCs</div>
        </div>

        <div class="kpi-card" style="border-top-color:{_PURPLE}">
            <div class="kpi-icon"></div>
            <div class="kpi-value" style="color:{_PURPLE}">{_tc_value(security_count)}</div>
            <div class="kpi-label">Security TCs</div>
        </div>

        <div class="kpi-card" style="border-top-color:{_TEAL}">
            <div class="kpi-icon"></div>
            <div class="kpi-value" style="color:{_TEAL}">{_tc_value(perf_count)}</div>
            <div class="kpi-label">Performance TCs</div>
        </div>

        <div class="kpi-card" style="border-top-color:{_GREEN}">
            <div class="kpi-icon"></div>
            <div class="kpi-value" style="color:{_GREEN}">{_tc_value(positive_count)}</div>
            <div class="kpi-label">Positive TCs</div>
        </div>

        <div class="kpi-card" style="border-top-color:{_RED}">
            <div class="kpi-icon"></div>
            <div class="kpi-value" style="color:{_RED}">{_tc_value(negative_count)}</div>
            <div class="kpi-label">Negative TCs</div>
        </div>

        <div class="kpi-card" style="border-top-color:{_BLUE}">
            <div class="kpi-icon"></div>
            <div class="kpi-value" style="color:{_BLUE}">{_tc_value(validation_count)}</div>
            <div class="kpi-label">Validation TCs</div>
        </div>
        """

        # ---
        # Reconciliation/inventory note.
        # ---
        if coverage_complete:
            coverage_note = (
                f"<strong>{automated_verified} of {known_swagger_ops} "
                f"Swagger operations are Automated &amp; Verified [OK]</strong>"
            )
        else:
            coverage_note = (
                f"<strong>Coverage is not fully reconciled.</strong> "
                f"Known Swagger operations: {known_swagger_ops}; "
                f"reconciled operations: {reconciled_ops}; "
                f"unreconciled operations: {unreconciled_ops}. "
                f"Overall coverage is intentionally not presented as authoritative "
                f"until all current Swagger operations have accepted states."
            )

        if inventory_available:
            inventory_note = (
                f"Scanned <strong>{total_inv}</strong> test functions from "
                f"<strong>{test_file_count}</strong> test files across the complete "
                f"automation framework."
            )
        else:
            inventory_note = (
                "<strong>Framework test inventory unavailable.</strong> "
                "TC KPI values are shown as N/A rather than silently treated as zero."
            )

        return f"""
        <div class="section collapsible-section" id="sec2">
            <div class="section-header" onclick="toggleSection('sec2')">
                <h2> Section 2  -  Automation Coverage Summary</h2>
                <span class="toggle-icon" id="sec2-icon">v</span>
            </div>

            <div class="section-body" id="sec2-body">
                <p class="note" style="margin-bottom:16px">
                    <strong>Framework-wide API automation coverage  -  independent of
                    the current pytest execution.</strong>
                    Swagger/OpenAPI is the primary source of truth for current API
                    operations. Automation coverage comes from accepted
                    operation-level reconciliation against active pytest automation.
                    Test-case metrics come independently from a complete AST scan of
                    the automation framework, not only from the latest run.
                    APIs with valid automation remain counted even when auxiliary
                    Markdown/documentation mappings are missing; missing or
                    unreconciled coverage data is reported explicitly and is never
                    silently treated as zero.
                    <br><br>
                    <strong>Swagger defines what exists. AutomationRepo defines what
                    is automated. The latest pytest run defines execution status only.</strong>
                </p>

                <div class="kpi-grid">
                    {coverage_cards}
                    {tc_cards}
                </div>

                <div class="note"
                     style="margin-top:16px;padding:12px 16px;
                            background:#f0f4ff;border-left:4px solid {_NAVY};
                            border-radius:4px">
                    <strong> Framework Coverage Inventory</strong><br>
                    {coverage_note}<br><br>
                    {inventory_note}
                    <br><br>
                    <strong>Scenario breakdown</strong>
                    (multi-label  -  one test may appear in multiple categories):
                    <br>
                    Smoke <strong>{_tc_value(smoke_count)}</strong> &nbsp;|&nbsp;
                    Regression <strong>{_tc_value(regression_count)}</strong> &nbsp;|&nbsp;
                    Security <strong>{_tc_value(security_count)}</strong> &nbsp;|&nbsp;
                    Performance <strong>{_tc_value(perf_count)}</strong> &nbsp;|&nbsp;
                    Positive <strong>{_tc_value(positive_count)}</strong> &nbsp;|&nbsp;
                    Negative <strong>{_tc_value(negative_count)}</strong> &nbsp;|&nbsp;
                    Validation <strong>{_tc_value(validation_count)}</strong>
                </div>
            </div>
        </div>"""

    @classmethod
    def _build_section3(cls) -> str:
        """Section 3  -  service-wise current Swagger scope and reconciliation state."""
        rows = ""
        total_swagger = total_verified = total_partial = 0
        total_blocked = total_not_auto = total_pending = total_unreconciled = 0
        total_reconciled_ops = 0

        for service, data in API_COVERAGE_DATA.items():
            delivered = data["delivered"]
            reconciled = data.get("reconciled", False)
            total_swagger += delivered
            total_unreconciled += data.get("unreconciled", 0)

            if reconciled:
                automated = data["automated"]
                partial = data.get("partial", 0)
                blocked = data.get("blocked", 0)
                not_auto = data.get("not_automated", 0)
                pending = data.get("pending_work", 0)
                pct = data.get("coverage_pct", 0.0)

                total_reconciled_ops += delivered
                total_verified += automated
                total_partial += partial
                total_blocked += blocked
                total_not_auto += not_auto
                total_pending += pending

                state_cells = (
                    f"<td style='text-align:center;color:{_GREEN};font-weight:600'>{automated}</td>"
                    f"<td style='text-align:center;color:{_BLUE};font-weight:600'>{partial}</td>"
                    f"<td style='text-align:center;color:{_RED};font-weight:600'>{blocked}</td>"
                    f"<td style='text-align:center'>{not_auto}</td>"
                    f"<td style='text-align:center;color:{_AMBER};font-weight:600'>{pending}</td>"
                )
                coverage_html = (
                    f"{cls._progress_bar(pct, '10px')}"
                    f"<div style='text-align:right;margin-top:2px'>{cls._pct_badge(pct)}</div>"
                )
                status = "<span style='color:#27ae60;font-weight:700'>RECONCILED</span>"
            else:
                state_cells = "".join(
                    "<td style='text-align:center;color:#95a5a6'> - </td>"
                    for _ in range(5)
                )
                coverage_html = "<span style='color:#95a5a6;font-weight:600'>N/A</span>"
                status = "<span style='color:#f39c12;font-weight:700'>UNRECONCILED</span>"

            rows += f"""
            <tr>
                <td><strong>{service}</strong></td>
                <td style="text-align:center">{delivered}</td>
                {state_cells}
                <td>{coverage_html}</td>
            </tr>"""


        reconciled_pct = (
            round(total_verified / total_reconciled_ops * 100, 1)
            if total_reconciled_ops else 0.0
        )
        overall_cov = (
            cls._pct_badge(reconciled_pct)
            if total_unreconciled == 0
            else f"<span style='color:#7f8c8d'>N/A overall<br>"
                 f"<small>{reconciled_pct}% of reconciled scope</small></span>"
        )

        rows += f"""
        <tr style="background:#f0f4ff;font-weight:700">
            <td>TOTAL</td>
            <td style="text-align:center">{total_swagger}</td>
            <td style="text-align:center;color:{_GREEN}">{total_verified}</td>
            <td style="text-align:center;color:{_BLUE}">{total_partial}</td>
            <td style="text-align:center;color:{_RED}">{total_blocked}</td>
            <td style="text-align:center">{total_not_auto}</td>
            <td style="text-align:center;color:{_AMBER}">{total_pending}</td>
            <td>{overall_cov}</td>
        </tr>"""

        return f"""
        <div class="section collapsible-section" id="sec3">
            <div class="section-header" onclick="toggleSection('sec3')">
                <h2> Section 3  -  Service-wise API Coverage</h2>
                <span class="toggle-icon" id="sec3-icon">v</span>
            </div>
            <div class="section-body" id="sec3-body">
                <p class="note" style="margin-bottom:16px">
                    Service-wise API automation coverage based on the latest accepted
                    Swagger/OpenAPI operation reconciliation. Each service shows its
                    current Swagger operation count and the breakdown into
                    Verified / Partial / Blocked / Not Automated states, with the
                    remaining Pending Work and overall coverage percentage.
                    Auth support and IAM are excluded.
                </p>
                <table>
                    <thead><tr>
                        <th>Service</th>
                        <th style="text-align:center">Swagger Ops</th>
                        <th style="text-align:center">Verified</th>
                        <th style="text-align:center">Partial</th>
                        <th style="text-align:center">Blocked</th>
                        <th style="text-align:center">Not Automated</th>
                        <th style="text-align:center">Pending Work</th>
                        <th>Coverage</th>
                    </tr></thead>
                    <tbody>{rows}</tbody>
                </table>
            </div>
        </div>"""


    @classmethod
    def _build_section3b(cls) -> str:
        """
        Section 3B  -  Test Case Coverage by Endpoint for the configured test-inventory scope.

        Reads from cls._framework_inventory (current run by default; full AST scan only when explicitly enabled).
        Shows two separate tables:
          Table 1: Smoke Coverage Summary     -  tests with @pytest.mark.smoke
          Table 2: Regression Coverage Summary  -  tests with @pytest.mark.regression

        Columns: Service | Method | Endpoint | Total | Positive | Negative |
                 Validation | Security | Performance

        Category counts are multi-label (one test may appear in multiple columns).
        Total Smoke / Total Regression counts unique test nodeids per endpoint.
        Tests without endpoint mapping are shown in a separate "Not mapped" section.
        Sorted by: service  endpoint  method.
        """
        inv = cls._framework_inventory

        if not inv:
            empty = """
            <div class="note" style="padding:20px;text-align:center;color:#95a5a6">
                Test inventory not available for the configured scope.
            </div>"""
            return f"""
            <div class="section collapsible-section" id="sec3b">
                <div class="section-header" onclick="toggleSection('sec3b')">
                    <h2> Section 3B  -  Test Case Coverage by Endpoint</h2>
                    <span class="toggle-icon" id="sec3b-icon">v</span>
                </div>
                <div class="section-body" id="sec3b-body">{empty}</div>
            </div>"""

        # -- Helper: build one coverage table ---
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
                    f"color:#95a5a6'>No {suite_label} tests found in the configured scope.</div>"
                )

            # Group by (service, endpoint, http_method)
            groups: dict = defaultdict(list)
            for t in suite_tests:
                key = (t["service"], t["endpoint"], t["http_method"])
                groups[key].append(t)

            # Separate "Not mapped" entries
            mapped_keys   = [(s, e, m) for (s, e, m) in groups if e != "Not mapped"]
            unmapped_keys = [(s, e, m) for (s, e, m) in groups if e == "Not mapped"]

            # Sort mapped: service  endpoint  method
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
                             {svc}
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
                        return f"<td style='text-align:center;color:#bdc3c7'> - </td>"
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
                f"[!] <strong>{unmapped_count}</strong> {suite_label} test(s) have no endpoint mapping. "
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

        # -- Split inventory into Smoke and Regression subsets ---
        smoke_tests      = [t for t in inv if t["is_smoke"]]
        regression_tests = [t for t in inv if t["is_regression"]]

        smoke_table      = _build_coverage_table(
            smoke_tests, "Smoke", "Total Smoke", _BLUE
        )
        regression_table = _build_coverage_table(
            regression_tests, "Regression", "Total Regression", _NAVY
        )

        # -- Summary stats ---
        total_inv        = len(set(t["nodeid"] for t in inv))
        smoke_total      = len(set(t["nodeid"] for t in smoke_tests))
        regression_total = len(set(t["nodeid"] for t in regression_tests))
        unmapped_all     = [t for t in inv if t["endpoint"] == "Not mapped"]
        unmapped_total   = len(unmapped_all)
        non_api_count    = sum(1 for t in unmapped_all if t["file_name"] in _NON_API_FILES)
        genuine_unmapped = unmapped_total - non_api_count
        api_mapped_total = total_inv - non_api_count  # API tests only

        # -- Unmapped reason breakdown panel ---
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
                            [OK] Non-API
                        </span>
                    </td>
                    <td style="font-size:12px;color:#555">
                        {", ".join(f"<code>{f}</code>" for f in non_api_files)}
                    </td>
                    <td style="text-align:center;font-weight:700;color:{_GREEN}">{non_api_count}</td>
                    <td style="font-size:12px;color:#555">
                        Unit / config tests  -  no HTTP endpoint applicable.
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
                            [!] Unmapped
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
                     Unmapped Test Cases Breakdown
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
                    f"[!] <strong>{genuine_unmapped}</strong> API test(s) still need endpoint mapping. "
                    f"See <code>reports/unmapped_test_cases.json</code> for details. "
                    f"Run <code>python scripts/verify_inventory.py</code> to regenerate diagnostics."
                    f"</div>"
                }
                {"" if non_api_count == 0 else
                    f"<div class='note' style='margin-top:6px;padding:8px 12px;"
                    f"background:#f0fdf4;border-left:3px solid {_GREEN};border-radius:4px'>"
                    f"[OK] <strong>{non_api_count}</strong> non-API unit test(s) correctly excluded "
                    f"from endpoint coverage  -  this is expected behaviour."
                    f"</div>"
                }
            </div>"""
        else:
            unmapped_breakdown = f"""
            <div style="margin-top:16px;padding:12px 16px;background:#f0fdf4;
                border-left:4px solid {_GREEN};border-radius:4px">
                [OK] <strong>All API tests are mapped to endpoints.</strong>
                No endpoint mapping gaps detected.
            </div>"""

        summary_html = f"""
        <div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:20px">
            <div style="padding:10px 18px;border-radius:8px;background:#e3f2fd;
                border:1px solid {_BLUE};color:{_BLUE};font-weight:700;font-size:13px">
                 Smoke TCs: {smoke_total}
            </div>
            <div style="padding:10px 18px;border-radius:8px;background:#e8eaf6;
                border:1px solid {_NAVY};color:{_NAVY};font-weight:700;font-size:13px">
                 Regression TCs: {regression_total}
            </div>
            <div style="padding:10px 18px;border-radius:8px;background:#fff8f0;
                border:1px solid {_ORANGE};color:{_ORANGE};font-weight:700;font-size:13px">
                 Tests in Scope: {total_inv}
            </div>
            <div style="padding:10px 18px;border-radius:8px;background:#f0fdf4;
                border:1px solid {_GREEN};color:{_GREEN};font-weight:700;font-size:13px">
                [OK] API-mapped TCs: {api_mapped_total}
            </div>
            {
                f"<div style='padding:10px 18px;border-radius:8px;background:#fff8e1;"
                f"border:1px solid {_AMBER};color:{_AMBER};font-weight:700;font-size:13px'>"
                f"[!] Genuinely unmapped: {genuine_unmapped}</div>"
                if genuine_unmapped > 0 else
                f"<div style='padding:10px 18px;border-radius:8px;background:#f0fdf4;"
                f"border:1px solid {_GREEN};color:{_GREEN};font-weight:700;font-size:13px'>"
                f"[OK] 0 unmapped API tests</div>"
            }
            {
                f"<div style='padding:10px 18px;border-radius:8px;background:#f5f5f5;"
                f"border:1px solid {_GREY};color:{_GREY};font-weight:700;font-size:13px'>"
                f"[i] Non-API excluded: {non_api_count}</div>"
                if non_api_count > 0 else ""
            }
        </div>"""

        return f"""
        <div class="section collapsible-section" id="sec3b">
            <div class="section-header" onclick="toggleSection('sec3b')">
                <h2> Section 3B  -  Test Case Coverage by Endpoint</h2>
                <span class="toggle-icon" id="sec3b-icon">v</span>
            </div>
            <div class="section-body" id="sec3b-body">
                <p class="note" style="margin-bottom:16px">
                    Endpoint-level test case inventory from <strong>{cls._framework_inventory_scope}</strong>. These counts are
                    <strong>run-independent</strong>  -  they remain the same whether you run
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
                     Table 1  -  Smoke Coverage Summary
                </h3>
                {smoke_table}

                <h3 style="font-size:14px;color:{_NAVY};margin:24px 0 10px;
                    padding-bottom:6px;border-bottom:2px solid {_NAVY}20">
                     Table 2  -  Regression Coverage Summary
                </h3>
                {regression_table}

                {unmapped_breakdown}
            </div>
        </div>"""

    @classmethod
    def _build_section4(cls, results: list) -> str:
        """Section 4  -  endpoint results for the current pytest execution only."""
        groups = defaultdict(list)
        for r in results:
            key = (r.get("service", "Other"), r.get("http_method", ""),
                   r.get("endpoint", "Unknown"))
            groups[key].append(r)

        rows = ""
        for (service, method, endpoint), recs in sorted(groups.items()):
            total = len(recs)
            passed = sum(1 for r in recs if r["outcome"] == "passed")
            failed = sum(1 for r in recs if r["outcome"] == "failed")
            skipped = sum(1 for r in recs if r["outcome"] == "skipped")
            pass_pct = round(passed / total * 100, 1) if total else 0.0
            scenarios = {
                name: sum(1 for r in recs if name in r.get("scenarios", []))
                for name in ["Smoke", "Regression", "Positive", "Negative",
                             "Validation", "Security", "Performance"]
            }
            rows += f"""
            <tr>
                <td><strong>{service}</strong></td>
                <td>{method}</td>
                <td><code>{endpoint}</code></td>
                <td style="text-align:center">{total}</td>
                <td style="text-align:center;color:{_GREEN}">{passed}</td>
                <td style="text-align:center;color:{_RED}">{failed}</td>
                <td style="text-align:center">{skipped}</td>
                <td>{cls._pct_badge(pass_pct)}</td>
                <td style="font-size:11px">
                    H/Positive={scenarios['Positive']} &middot;
                    Negative={scenarios['Negative']} &middot;
                    Validation={scenarios['Validation']} &middot;
                    Security={scenarios['Security']} &middot;
                    Performance={scenarios['Performance']}
                </td>
            </tr>"""

        if not rows:
            rows = "<tr><td colspan='9' style='text-align:center;color:#95a5a6'>No test results.</td></tr>"

        return f"""
        <div class="section collapsible-section" id="sec4">
            <div class="section-header" onclick="toggleSection('sec4')">
                <h2> Section 4  -  Current Run Endpoint Results</h2>
                <span class="toggle-icon" id="sec4-icon">v</span>
            </div>
            <div class="section-body" id="sec4-body">
                <p class="note" style="margin-bottom:16px">
                    This section shows only endpoints exercised in the current pytest
                    run. It is execution evidence, not framework-wide API coverage.
                </p>
                <table>
                    <thead><tr>
                        <th>Service</th><th>Method</th><th>Endpoint</th>
                        <th>Total</th><th>Passed</th><th>Failed</th><th>Skipped</th>
                        <th>Pass Rate</th><th>Scenario Evidence</th>
                    </tr></thead>
                    <tbody>{rows}</tbody>
                </table>
            </div>
        </div>"""

    @classmethod
    def _build_section5(cls, results: list) -> str:
        """
        Section 5  -  Scenario Coverage (overall counts with donut chart).

        Classification is multi-label: one test can appear in several scenario
        rows (e.g. a test may be both Negative and Validation). Therefore the
        per-row Count values are NOT expected to sum to the total executed
        count, and the donut segments are proportional to each scenario's share
        of the total test count (also not additive to 100% under multi-label).

        Per-row execution reconciliation (within each scenario subset):
            count == passed + failed + skipped + xfailed + xpassed + error

        Every row now exposes all pytest outcome buckets so the Count column
        always reconciles with the sum of its outcome columns. Pass Rate is
        passed / count; when a scenario has zero tests it is shown as "N/A"
        rather than a misleading red 0.0% badge.
        """
        scenario_types = [
            ("Positive",    _GREEN),
            ("Negative",    _RED),
            ("Validation",  _BLUE),
            ("Security",    _PURPLE),
            ("Performance", _TEAL),
            ("Smoke",       _ORANGE),
            ("Regression",  _NAVY),
        ]

        total_tests = len(results)
        rows        = ""
        chart_segs  = []
        offset      = 0.0
        r           = 15.9155  # SVG donut radius

        def _na_badge() -> str:
            """Neutral grey N/A badge for zero-count scenario rows."""
            return (
                f"<span style='display:inline-block;padding:2px 10px;"
                f"border-radius:12px;font-size:12px;font-weight:700;"
                f"background:{_GREY}20;color:{_GREY};border:1px solid {_GREY}'>"
                f"N/A</span>"
            )

        for sc_name, color in scenario_types:
            recs     = [x for x in results if sc_name in x["scenarios"]]
            count    = len(recs)
            passed   = sum(1 for x in recs if x["outcome"] == "passed")
            failed   = sum(1 for x in recs if x["outcome"] == "failed")
            skipped  = sum(1 for x in recs if x["outcome"] == "skipped")
            xfailed  = sum(1 for x in recs if x["outcome"] == "xfailed")
            xpassed  = sum(1 for x in recs if x["outcome"] == "xpassed")
            error    = sum(1 for x in recs if x["outcome"] == "error")

            # Pass Rate is only meaningful when the scenario has executed tests.
            pass_badge = (
                cls._pct_badge(round((passed / count) * 100, 1))
                if count else _na_badge()
            )
            pct_of_total = round((count / total_tests) * 100, 1) if total_tests else 0.0

            rows += f"""
            <tr>
                <td><strong>{sc_name}</strong></td>
                <td style="text-align:center;font-weight:700">{count}</td>
                <td style="text-align:center;color:{_GREEN}">{passed}</td>
                <td style="text-align:center;color:{_RED}">{failed}</td>
                <td style="text-align:center;color:{_GREY}">{skipped}</td>
                <td style="text-align:center;color:{_AMBER}">{xfailed}</td>
                <td style="text-align:center;color:{_TEAL}">{xpassed}</td>
                <td style="text-align:center;color:{_ORANGE}">{error}</td>
                <td>{cls._progress_bar(pct_of_total)} <small>{pct_of_total}%</small></td>
                <td>{pass_badge}</td>
            </tr>"""

            if count > 0 and total_tests:
                seg_len = (count / total_tests) * 100
                chart_segs.append((color, seg_len, offset, sc_name, count))
                offset += seg_len

        # Build SVG donut chart (guard against an empty run).
        if chart_segs:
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
        else:
            chart_html = (
                "<div class='note' style='padding:16px;text-align:center;"
                "color:#95a5a6'>No tests were executed in this run, so there is "
                "no scenario distribution to chart.</div>"
            )

        return f"""
        <div class="section collapsible-section" id="sec5">
            <div class="section-header" onclick="toggleSection('sec5')">
                <h2> Section 5  -  Scenario Coverage</h2>
                <span class="toggle-icon" id="sec5-icon">v</span>
            </div>
            <div class="section-body" id="sec5-body">
                <p class="note" style="margin-bottom:16px">
                    Multi-label classification  -  a single test can belong to multiple
                    scenario types, so per-row Count values are not additive to the
                    total executed count. Within each scenario row the outcome columns
                    (Passed + Failed + Skipped + XFailed + XPassed + Errors) reconcile
                    exactly with the row Count. Pass Rate is Passed / Count; scenarios
                    with no executed tests show <strong>N/A</strong> rather than 0%.
                    "% of Total" is each scenario's share of the total executed tests.
                </p>
                {chart_html}
                <table>
                    <thead><tr>
                        <th>Scenario Type</th>
                        <th style="text-align:center">Count</th>
                        <th style="text-align:center">Passed</th>
                        <th style="text-align:center">Failed</th>
                        <th style="text-align:center">Skipped</th>
                        <th style="text-align:center">XFailed</th>
                        <th style="text-align:center">XPassed</th>
                        <th style="text-align:center">Errors</th>
                        <th>% of Total</th>
                        <th>Pass Rate</th>
                    </tr></thead>
                    <tbody>{rows}</tbody>
                </table>
            </div>
        </div>"""


    @classmethod
    def _build_section6(cls, results: list) -> str:
        """Section 6  -  HTTP method execution summary for the current run."""
        methods = [
            ("GET", _GREEN, ""),
            ("POST", _BLUE, ""),
            ("PUT", _ORANGE, ""),
            ("PATCH", _PURPLE, ""),
            ("DELETE", _RED, ""),
        ]
        rows = ""
        for method, color, icon in methods:
            recs = [r for r in results if r.get("http_method") == method]
            endpoints = {
                (r.get("service"), r.get("endpoint"))
                for r in recs
            }
            count = len(recs)
            passed = sum(1 for r in recs if r["outcome"] == "passed")
            failed = sum(1 for r in recs if r["outcome"] == "failed")
            skipped = sum(1 for r in recs if r["outcome"] == "skipped")
            pct = round(passed / count * 100, 1) if count else 0.0
            rows += f"""
            <tr>
                <td><span style="font-weight:700;color:{color}">{icon} {method}</span></td>
                <td style="text-align:center">{len(endpoints)}</td>
                <td style="text-align:center">{count}</td>
                <td style="text-align:center;color:{_GREEN}">{passed}</td>
                <td style="text-align:center;color:{_RED}">{failed}</td>
                <td style="text-align:center">{skipped}</td>
                <td>{cls._pct_badge(pct)}</td>
            </tr>"""

        return f"""
        <div class="section collapsible-section" id="sec6">
            <div class="section-header" onclick="toggleSection('sec6')">
                <h2> Section 6  -  Current Run HTTP Methods</h2>
                <span class="toggle-icon" id="sec6-icon">v</span>
            </div>
            <div class="section-body" id="sec6-body">
                <p class="note" style="margin-bottom:16px">
                    Current-run execution only. Registered/historical endpoint maps
                    are intentionally excluded.
                </p>
                <table>
                    <thead><tr>
                        <th>Method</th><th>Unique Endpoints Run</th><th>Total TCs</th>
                        <th>Passed</th><th>Failed</th><th>Skipped</th><th>Pass Rate</th>
                    </tr></thead>
                    <tbody>{rows}</tbody>
                </table>
            </div>
        </div>"""

    @classmethod
    def _build_section7(cls) -> str:
        """Section 7  -  quality-gate reference, not a hardcoded completion claim."""
        criteria = [
            ("Happy Path", "Required", "Successful behavior validated."),
            ("Negative Tests", "As applicable", "Invalid/missing/error behavior validated."),
            ("Validation Tests", "As applicable", "Required fields, types and constraints validated."),
            ("Schema / Contract", "Required", "Meaningful response contract validated."),
            ("Status Codes", "Required", "Expected HTTP status behavior asserted."),
            ("Authentication", "As applicable", "Protected endpoints reject missing/invalid auth."),
            ("Authorization", "As applicable", "Role/permission behavior validated where applicable."),
            ("Dynamic Test Data", "Required", "No unsafe environment-specific positive placeholders."),
            ("Persistence / Read-back", "Mutations", "POST/PUT/PATCH verified through read-back when possible."),
            ("Cleanup / Restore", "Mutations", "Automation-owned data cleaned; shared data restored."),
        ]
        rows = "".join(
            f"<tr><td><strong>{name}</strong></td><td>{applicability}</td><td>{desc}</td></tr>"
            for name, applicability, desc in criteria
        )
        return f"""
        <div class="section collapsible-section" id="sec7">
            <div class="section-header" onclick="toggleSection('sec7')">
                <h2>[OK] Section 7  -  Automation Quality Gate Reference</h2>
                <span class="toggle-icon" id="sec7-icon">v</span>
            </div>
            <div class="section-body" id="sec7-body">
                <p class="note" style="margin-bottom:16px">
                    These are quality requirements, not a global 100% completion score.
                    Final API state is determined per Swagger operation by the accepted
                    reconciliation process.
                </p>
                <table>
                    <thead><tr><th>Criterion</th><th>Applicability</th><th>Description</th></tr></thead>
                    <tbody>{rows}</tbody>
                </table>
            </div>
        </div>"""

    @classmethod
    def _build_section8(cls, exec_record: dict) -> str:
        """
        Section 8  -  Execution History.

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
                    <h2> Section 8  -  Execution History</h2>
                    <span class="toggle-icon" id="sec8-icon">v</span>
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
                f"style='color:{_BLUE};text-decoration:none'> View</a>"
                if artifact else "<span style='color:#bdc3c7'> - </span>"
            )
            is_current = rec.get("is_current", False)
            row_style = "background:#f0f9ff;font-weight:600" if is_current else ""

            rows += f"""
            <tr style="{row_style}">
                <td>{rec.get('date', ' - ')} {'<span class="badge-current">CURRENT</span>' if is_current else ''}</td>
                <td><code>{rec.get('branch', ' - ')}</code></td>
                <td>{rec.get('environment', ' - ')}</td>
                <td>{rec.get('exec_type', ' - ').upper()}</td>
                <td style="text-align:center">{rec.get('total', ' - ')}</td>
                <td style="text-align:center;color:{_GREEN}">{rec.get('passed', ' - ')}</td>
                <td style="text-align:center;color:{_RED}">{rec.get('failed', ' - ')}</td>
                <td>{cls._pct_badge(pass_pct)}</td>
                <td>{artifact_html}</td>
            </tr>"""

        return f"""
        <div class="section collapsible-section" id="sec8">
            <div class="section-header" onclick="toggleSection('sec8')">
                <h2> Section 8  -  Execution History</h2>
                <span class="toggle-icon" id="sec8-icon">v</span>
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
        Section 9  -  Coverage Gap Analysis.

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
                issues.append(("[!]", "No tests run", "high"))
                severity = "high"
            if total == 1:
                issues.append(("[~]", "Only 1 test case", "medium"))
                if severity != "high":
                    severity = "medium"
            if not has_negative and total > 0:
                issues.append(("[!]", "Missing Negative tests", "high"))
                severity = "high"
            if not has_security and total > 0:
                issues.append(("[!]", "Missing Security tests", "high"))
                severity = "high"
            if not has_validation and total > 0:
                issues.append(("[~]", "Missing Validation tests", "medium"))
                if severity != "high":
                    severity = "medium"
            if coverage_pct < 80 and total > 0:
                issues.append(("[~]", f"Coverage only {coverage_pct}%", "medium"))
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
                <div style="font-size:48px">[OK]</div>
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
                    [!] High Priority: {high_count}
                </div>
                <div style="padding:10px 20px;border-radius:8px;background:#fefce8;
                    border:1px solid {_AMBER};color:{_AMBER};font-weight:700">
                    [~] Medium Priority: {med_count}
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
                <h2>[!] Section 9  -  Coverage Gap Analysis</h2>
                <span class="toggle-icon" id="sec9-icon">v</span>
            </div>
            <div class="section-body" id="sec9-body">
                <p class="note" style="margin-bottom:16px">
                    Automatically identifies endpoints with insufficient coverage.
                    Resolve <span style="color:{_RED}">[!] High</span> priority gaps first.
                </p>
                {body}
            </div>
        </div>"""

    @classmethod
    def _build_section10(cls, results: list) -> str:
        """
        Section 10  -  Recommendations.

        Auto-generates top-5 APIs needing more tests, services with
        lowest/highest coverage, and missing scenario types.
        """
        # -- Top 5 endpoints needing more tests ---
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
            svc = ENDPOINT_REGISTRY.get(ep, {}).get("service", " - ")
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
                    <div class="note">{svc} &nbsp;&middot;&nbsp; {total} test(s) run</div>
                </div>
            </div>"""

        # -- Service coverage summary ---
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
            f"<strong>{svc}</strong>  -  {cls._pct_badge(pct)}</div>"
            for svc, pct in lowest
        )
        high_html = "".join(
            f"<div style='padding:8px 14px;border-radius:6px;margin-bottom:6px;"
            f"background:#f0fdf4;border-left:4px solid {_GREEN}'>"
            f"<strong>{svc}</strong>  -  {cls._pct_badge(pct)}</div>"
            for svc, pct in highest
        )

        # -- Missing scenario types (overall) ---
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
                f"[!] {sc}</span>"
                for sc in missing_scenarios
            )
            if missing_scenarios
            else f"<span style='color:{_GREEN};font-weight:600'>[OK] All scenario types present</span>"
        )

        return f"""
        <div class="section collapsible-section" id="sec10">
            <div class="section-header" onclick="toggleSection('sec10')">
                <h2> Section 10  -  Recommendations</h2>
                <span class="toggle-icon" id="sec10-icon">v</span>
            </div>
            <div class="section-body" id="sec10-body">
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;flex-wrap:wrap">

                    <div>
                        <h3 style="font-size:14px;color:{_NAVY};margin-bottom:12px">
                             Top 5 APIs Needing More Tests
                        </h3>
                        {top5_html}
                    </div>

                    <div>
                        <h3 style="font-size:14px;color:{_RED};margin-bottom:12px">
                             Services with Lowest Coverage
                        </h3>
                        {low_html}
                        <h3 style="font-size:14px;color:{_GREEN};margin-bottom:12px;margin-top:20px">
                             Services with Highest Coverage
                        </h3>
                        {high_html}
                    </div>

                </div>

                <div style="margin-top:20px">
                    <h3 style="font-size:14px;color:{_NAVY};margin-bottom:10px">
                         Missing Scenario Types (this run)
                    </h3>
                    {missing_html}
                </div>

                <div style="margin-top:20px;padding:14px 16px;background:#f0f4ff;
                    border-left:4px solid {_NAVY};border-radius:4px">
                    <strong style="font-size:13px"> Next Steps to improve coverage:</strong>
                    <ol style="margin:8px 0 0 18px;font-size:13px;line-height:1.8;color:#555">
                        <li>Add <code>@pytest.mark.endpoint("METHOD /path")</code> to all test classes
                            for precise endpoint attribution in Section 4.</li>
                        <li>Resolve all [!] High-priority gaps in Section 9 first.</li>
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

    # --- #
    # Main entry point
    # --- #

    @classmethod
    def generate(cls, output_path: str, exec_type: str = "custom") -> None:
        """
        Generate the full enterprise dashboard HTML report.

        Args:
            output_path: Full file path for the output HTML file.
            exec_type:   'smoke' | 'regression' | 'custom'
        """
        results = cls._results

        # -- Execution timing ---
        duration_secs = (
            cls._session_end_time - cls._session_start_time
            if cls._session_end_time > cls._session_start_time
            else 0.0
        )
        duration_str = cls._format_duration(duration_secs)

        # -- Overall aggregation ---
        overall = cls._aggregate(results)

        # -- Timestamp label ---
        # Build a human-readable timestamp for the stakeholder-facing header.
        # Format: "14 Oct 2026, 03:00 AM IST"
        # The actual execution time is used. No timezone conversion is performed
        # on the server; IST is appended as the known deployment timezone.
        # Cross-platform: use %d and strip leading zero manually (works on Windows + Linux).
        now_dt = datetime.now()
        ts_human = now_dt.strftime("%d %b %Y, %I:%M %p IST").lstrip("0")

        stem     = Path(output_path).stem
        ts_label = stem.replace(f"pickpro_{exec_type}_automation_metrics_", "")

        # -- Build execution history record ---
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
        cls._save_history(exec_record)

        # -- Canonical API coverage ---
        # Despite the legacy method name, this performs NO live Swagger call.
        # It loads the canonical registry, or the accepted backlog baseline
        # during migration.
        cls._fetch_swagger_delivered_counts()

        # -- Test-case inventory scope ---
        # Full repository AST scanning is opt-in because targeted batch runs
        # must remain cost controlled.
        full_scan = os.getenv("COVERAGE_FULL_SCAN", "0").strip().lower() in {
            "1", "true", "yes", "on"
        }
        if full_scan:
            cls.collect_framework_inventory()
            cls._framework_inventory_scope = "full_repository_ast_scan"
        else:
            # Current-run records are truthful for execution/report sections.
            # They must not be presented as complete framework test inventory.
            cls._framework_inventory = list(results)
            cls._framework_inventory_scope = "current_run_only"

        # Markdown sprint/ticket mapping and _FILE_TO_ENDPOINT are historical/
        # diagnostic helpers only. They are deliberately NOT used to calculate
        # current API coverage here.

        # -- Build all sections ---
        # Sections 8, 9, 10 are internal-only and excluded from the
        # client-facing report. Their builder methods are retained for
        # potential internal use but are not rendered in the HTML output.
        sec1  = cls._build_section1(overall, exec_type, duration_str, ts_label)
        sec2  = cls._build_section2(results)
        sec3  = cls._build_section3()
        # Test-case coverage section intentionally not rendered.
        # API coverage is operation-based and comes from the canonical registry.
        sec3b = ""
        sec3c = ""
        sec4  = cls._build_section4(results)
        sec5  = cls._build_section5(results)
        # Section 6 (Current Run HTTP Methods) intentionally not rendered.
        # Its builder method is retained for potential internal use but is
        # excluded from the client-facing report per stakeholder request.
        sec6  = ""
        sec7  = cls._build_section7()

        # -- Navigation TOC ---
        nav_items = [
            ("sec1",  " Execution Summary"),
            ("sec2",  " Automation Coverage"),
            ("sec3",  " Service Coverage"),
            ("sec4",  " Endpoint Coverage"),
            ("sec5",  " Scenario Coverage"),
            ("sec7",  "[OK] Definition of Done"),
        ]

        nav_html = "".join(
            f'<a href="#{sid}" onclick="scrollToSection(\'{sid}\')" '
            f'class="nav-link">{label}</a>'
            for sid, label in nav_items
        )

        # -- Pass rate pill for header ---
        pass_color = cls._pct_color(overall["pass_pct"])
        env        = os.getenv("ENVIRONMENT", "QA").upper()

        # -- Full HTML ---
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PickPro 2.0  -  API Automation Dashboard</title>
    <style>
        /* -- Reset & Base --- */
        *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
        html {{ scroll-behavior: smooth; }}
        body {{
            font-family: 'Segoe UI', system-ui, -apple-system, Arial, sans-serif;
            background: #f0f2f7;
            color: #2c3e50;
            padding: 0;
            min-height: 100vh;
        }}

        /* -- Top navigation bar --- */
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

        /* -- Page wrapper --- */
        .page-wrapper {{ max-width: 1400px; margin: 0 auto; padding: 24px; }}

        /* -- Header --- */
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

        /* -- Collapsible sections --- */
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

        /* -- KPI grid --- */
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

        /* -- Tables --- */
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

        /* -- Badges --- */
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

        /* -- Notes --- */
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

        /* -- Footer --- */
        .footer {{
            text-align: center;
            font-size: 12px;
            color: #95a5a6;
            margin-top: 24px;
            padding: 16px;
        }}

        /* -- Responsive --- */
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
        <h1> PickPro 2.0  -  API Automation Dashboard</h1>
        <p>
            Project: <strong>PeakLogix</strong> &nbsp;&middot;&nbsp;
            Framework: <strong>Python + Pytest + Requests</strong> &nbsp;&middot;&nbsp;
            Environment: <strong>{env}</strong> &nbsp;&middot;&nbsp;
            Generated: <strong>{ts_human}</strong>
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
{sec3c}
{sec4}
{sec5}
{sec6}
{sec7}

<div class="footer">
    Generated by PickPro 2.0 API Automation Framework &nbsp;&middot;&nbsp;
    {Path(output_path).name} &nbsp;&middot;&nbsp;
    <a href="#top" style="color:#1a237e;text-decoration:none">* Back to top</a>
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
