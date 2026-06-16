"""
API Automation Coverage Metrics Report Generator.

Generates a client-ready HTML coverage metrics report with:
  - Section 1:  Executive Summary (KPI tiles including API & TC coverage)
  - Section 1A: API Automation Coverage (configurable per-service data)
  - Section 1B: Test Case Coverage (configurable per-service data)
  - Section 1C: Definition of Done Coverage (static quality checklist)
  - Section 2:  Service-wise Execution Summary
  - Section 3:  HTTP Method Coverage
  - Section 4:  Scenario Type Coverage (multi-label: Positive/Negative/Validation/Security/Performance/Smoke)
  - Section 5:  API / File-wise Execution Summary
  - Section 6:  Coverage Metrics — Current & Planned

Usage:
    Called automatically from conftest.pytest_sessionfinish hook.
    Report written to: reports/api_automation_coverage_metrics_YYYYMMDD_HHMMSS.html
"""

from pathlib import Path


# ======================================================================
# Configurable coverage data — update these dictionaries as APIs are
# automated. Do NOT hardcode values inside the HTML generation methods.
# ======================================================================

API_COVERAGE_DATA = {
    "Order Service": {
        "delivered": 18,
        "automated": 18,
        "pending": 0,
    },
    "Settings Service": {
        "delivered": 51,
        "automated": 31,
        "pending": 20,
    },
    "Auth Service": {
        "delivered": 3,
        "automated": 3,
        "pending": 0,
    },
}

TEST_CASE_COVERAGE_DATA = {
    "Order Service": {
        "total": 180,
        "automated": 150,
        "pending": 30,
    },
    "Settings Service": {
        "total": 220,
        "automated": 170,
        "pending": 50,
    },
    "Auth Service": {
        "total": 15,
        "automated": 15,
        "pending": 0,
    },
}


class CoverageMetricsReport:
    """
    Collects test result data during the pytest session and generates
    a comprehensive API automation coverage metrics HTML report.
    """

    # Internal store: list of dicts, one per test
    _results: list = []

    # ------------------------------------------------------------------ #
    # Classification helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _classify_service(nodeid: str) -> str:
        """Derive service name from the test node ID path."""
        if "order_service" in nodeid:
            return "Order Service"
        if "settings_service" in nodeid:
            return "Settings Service"
        if "/auth/" in nodeid or "\\auth\\" in nodeid:
            return "Auth Service"
        return "Other"

    @staticmethod
    def _classify_http_method(markers: list) -> str:
        """
        Derive HTTP method from pytest markers.
        Checks for: get, post, put, patch, delete.
        Falls back to 'Unknown' if none found.
        """
        method_markers = {"get", "post", "put", "patch", "delete"}
        for marker in markers:
            if marker in method_markers:
                return marker.upper()
        return "Unknown"

    @staticmethod
    def _classify_scenarios(test_name: str, markers: list) -> list:
        """
        Classify the test into one or more scenario types.
        A test may belong to multiple categories.

        Priority / multi-label rules:
          - Security   : marker 'security' OR name contains without_auth/unauthorized/forbidden
          - Performance: marker 'performance' OR name contains response_time/performance
          - Smoke      : marker 'smoke'
          - Negative   : name contains invalid/missing/empty/error/not_found/null/blank/
                         duplicate/malformed/no_body/without
          - Validation : name contains structure/schema/data_type/field_validation/verify/
                         validation/response_structure/data_fields/fields_present/sections_present
          - Positive   : all others (also added alongside Smoke when smoke marker present)
        """
        name_lower = test_name.lower()
        scenarios = []

        # Security
        security_keywords = ["without_auth", "unauthorized", "forbidden"]
        if "security" in markers or any(kw in name_lower for kw in security_keywords):
            scenarios.append("Security")

        # Performance
        performance_keywords = ["response_time", "performance"]
        if "performance" in markers or any(kw in name_lower for kw in performance_keywords):
            scenarios.append("Performance")

        # Smoke
        if "smoke" in markers:
            scenarios.append("Smoke")

        # Negative
        negative_keywords = [
            "invalid", "missing", "empty", "error", "not_found", "null",
            "blank", "duplicate", "malformed", "no_body", "without",
            "returns_400", "returns_401", "returns_403", "returns_404",
            "returns_422", "returns_415", "returns_500",
        ]
        if any(kw in name_lower for kw in negative_keywords):
            scenarios.append("Negative")

        # Validation / Schema
        validation_keywords = [
            "structure", "schema", "data_type", "field_validation", "verify",
            "validation", "response_structure", "data_fields",
            "fields_present", "sections_present", "data_types",
        ]
        if any(kw in name_lower for kw in validation_keywords):
            scenarios.append("Validation")

        # Positive — if none of the above, OR if smoke (smoke tests are also positive)
        if not scenarios or "Smoke" in scenarios:
            if "Negative" not in scenarios and "Validation" not in scenarios and "Security" not in scenarios:
                if "Positive" not in scenarios:
                    scenarios.append("Positive")

        # Ensure at least one label
        if not scenarios:
            scenarios.append("Positive")

        return scenarios

    @staticmethod
    def _extract_file_name(nodeid: str) -> str:
        """Extract the test file name (without path) from a node ID."""
        parts = nodeid.split("::")
        file_path = parts[0]
        return Path(file_path).name

    # ------------------------------------------------------------------ #
    # Data collection
    # ------------------------------------------------------------------ #

    @classmethod
    def add_result(
        cls,
        nodeid: str,
        outcome: str,
        markers: list,
    ) -> None:
        """
        Record a single test result.

        Args:
            nodeid:  Pytest node ID
            outcome: 'passed', 'failed', or 'skipped'
            markers: List of marker name strings applied to the test
        """
        test_name = nodeid.split("::")[-1] if "::" in nodeid else nodeid

        cls._results.append({
            "nodeid": nodeid,
            "test_name": test_name,
            "file_name": cls._extract_file_name(nodeid),
            "service": cls._classify_service(nodeid),
            "http_method": cls._classify_http_method(markers),
            "scenarios": cls._classify_scenarios(test_name, markers),
            "outcome": outcome,
            "is_smoke": "smoke" in markers,
            "is_security": (
                "security" in markers
                or any(kw in test_name.lower() for kw in ["without_auth", "unauthorized", "forbidden"])
            ),
        })

    @classmethod
    def reset(cls) -> None:
        """Clear all collected results (useful for testing)."""
        cls._results = []

    # ------------------------------------------------------------------ #
    # Aggregation helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _aggregate(records: list) -> dict:
        """Aggregate a list of result dicts into totals."""
        total = len(records)
        passed = sum(1 for r in records if r["outcome"] == "passed")
        failed = sum(1 for r in records if r["outcome"] == "failed")
        skipped = sum(1 for r in records if r["outcome"] == "skipped")
        pass_pct = round((passed / total) * 100, 1) if total else 0.0
        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "pass_pct": pass_pct,
        }

    # ------------------------------------------------------------------ #
    # HTML helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _pct_color(pct: float) -> str:
        if pct >= 90:
            return "#27ae60"
        if pct >= 70:
            return "#f39c12"
        return "#e74c3c"

    @classmethod
    def _exec_row(cls, label: str, agg: dict, bold: bool = False) -> str:
        """Render a row for execution summary tables."""
        pct_color = cls._pct_color(agg["pass_pct"])
        tag = "th" if bold else "td"
        return (
            f"<tr>"
            f"<{tag}>{label}</{tag}>"
            f"<{tag}>{agg['total']}</{tag}>"
            f"<{tag} style='color:#27ae60'>{agg['passed']}</{tag}>"
            f"<{tag} style='color:#e74c3c'>{agg['failed']}</{tag}>"
            f"<{tag} style='color:#95a5a6'>{agg['skipped']}</{tag}>"
            f"<{tag} style='color:{pct_color};font-weight:bold'>{agg['pass_pct']}%</{tag}>"
            f"</tr>"
        )

    @classmethod
    def _coverage_row(
        cls,
        label: str,
        delivered: int,
        automated: int,
        pending: int,
        bold: bool = False,
    ) -> str:
        """Render a row for API/TC coverage tables."""
        pct = round((automated / delivered) * 100, 1) if delivered else 0.0
        pct_color = cls._pct_color(pct)
        tag = "th" if bold else "td"
        return (
            f"<tr>"
            f"<{tag}>{label}</{tag}>"
            f"<{tag}>{delivered}</{tag}>"
            f"<{tag} style='color:#27ae60'>{automated}</{tag}>"
            f"<{tag} style='color:#e74c3c'>{pending}</{tag}>"
            f"<{tag} style='color:{pct_color};font-weight:bold'>{pct}%</{tag}>"
            f"</tr>"
        )

    # ------------------------------------------------------------------ #
    # Report generation
    # ------------------------------------------------------------------ #

    @classmethod
    def generate(cls, output_path: str) -> None:
        """
        Generate the full HTML coverage metrics report.

        Args:
            output_path: Full file path for the output HTML file.
        """
        results = cls._results

        # ---- Execution aggregations -----------------------------------
        overall = cls._aggregate(results)
        smoke_count = sum(1 for r in results if r["is_smoke"])
        security_count = sum(1 for r in results if r["is_security"])

        services_exec = ["Order Service", "Settings Service", "Auth Service", "Other"]
        service_exec_agg = {}
        for svc in services_exec:
            recs = [r for r in results if r["service"] == svc]
            if recs:
                service_exec_agg[svc] = cls._aggregate(recs)

        methods = ["GET", "POST", "PUT", "PATCH", "DELETE", "Unknown"]
        method_agg = {}
        for m in methods:
            recs = [r for r in results if r["http_method"] == m]
            if recs:
                method_agg[m] = cls._aggregate(recs)

        # Scenario type — multi-label: count each test once per scenario it belongs to
        scenario_types = ["Positive", "Negative", "Validation", "Security", "Performance", "Smoke"]
        scenario_agg = {}
        for s in scenario_types:
            recs = [r for r in results if s in r["scenarios"]]
            if recs:
                scenario_agg[s] = cls._aggregate(recs)

        file_names = sorted({r["file_name"] for r in results})
        file_agg = {}
        for fn in file_names:
            recs = [r for r in results if r["file_name"] == fn]
            svc = recs[0]["service"] if recs else "Other"
            file_agg[fn] = {"service": svc, **cls._aggregate(recs)}

        # ---- API coverage aggregations --------------------------------
        total_delivered = sum(v["delivered"] for v in API_COVERAGE_DATA.values())
        total_automated_api = sum(v["automated"] for v in API_COVERAGE_DATA.values())
        total_pending_api = sum(v["pending"] for v in API_COVERAGE_DATA.values())
        overall_api_pct = round((total_automated_api / total_delivered) * 100, 1) if total_delivered else 0.0

        # ---- TC coverage aggregations ---------------------------------
        total_tc = sum(v["total"] for v in TEST_CASE_COVERAGE_DATA.values())
        total_automated_tc = sum(v["automated"] for v in TEST_CASE_COVERAGE_DATA.values())
        total_pending_tc = sum(v["pending"] for v in TEST_CASE_COVERAGE_DATA.values())
        overall_tc_pct = round((total_automated_tc / total_tc) * 100, 1) if total_tc else 0.0

        # ---- Timestamp label ------------------------------------------
        ts_label = Path(output_path).stem.replace("api_automation_coverage_metrics_", "")

        # ================================================================
        # Section 1 — Executive Summary
        # ================================================================
        pct_color = cls._pct_color(overall["pass_pct"])
        api_pct_color = cls._pct_color(overall_api_pct)
        tc_pct_color = cls._pct_color(overall_tc_pct)

        sec1 = f"""
        <div class="section">
            <h2>&#128200; Section 1: Executive Summary</h2>
            <div class="kpi-grid">
                <div class="kpi-card">
                    <div class="kpi-value">{overall['total']}</div>
                    <div class="kpi-label">Total Tests Run</div>
                </div>
                <div class="kpi-card kpi-green">
                    <div class="kpi-value">{overall['passed']}</div>
                    <div class="kpi-label">Passed</div>
                </div>
                <div class="kpi-card kpi-red">
                    <div class="kpi-value">{overall['failed']}</div>
                    <div class="kpi-label">Failed</div>
                </div>
                <div class="kpi-card kpi-grey">
                    <div class="kpi-value">{overall['skipped']}</div>
                    <div class="kpi-label">Skipped</div>
                </div>
                <div class="kpi-card" style="border-top:4px solid {pct_color}">
                    <div class="kpi-value" style="color:{pct_color}">{overall['pass_pct']}%</div>
                    <div class="kpi-label">Pass Rate</div>
                </div>
                <div class="kpi-card kpi-blue">
                    <div class="kpi-value">{smoke_count}</div>
                    <div class="kpi-label">Smoke Tests</div>
                </div>
                <div class="kpi-card kpi-purple">
                    <div class="kpi-value">{security_count}</div>
                    <div class="kpi-label">Security Tests</div>
                </div>
                <div class="kpi-card kpi-teal">
                    <div class="kpi-value">{total_delivered}</div>
                    <div class="kpi-label">Delivered APIs</div>
                </div>
                <div class="kpi-card kpi-teal">
                    <div class="kpi-value">{total_automated_api}</div>
                    <div class="kpi-label">Automated APIs</div>
                </div>
                <div class="kpi-card" style="border-top:4px solid {api_pct_color}">
                    <div class="kpi-value" style="color:{api_pct_color}">{overall_api_pct}%</div>
                    <div class="kpi-label">API Coverage</div>
                </div>
                <div class="kpi-card kpi-orange">
                    <div class="kpi-value">{total_automated_tc}</div>
                    <div class="kpi-label">Automated Test Cases</div>
                </div>
                <div class="kpi-card" style="border-top:4px solid {tc_pct_color}">
                    <div class="kpi-value" style="color:{tc_pct_color}">{overall_tc_pct}%</div>
                    <div class="kpi-label">TC Coverage</div>
                </div>
            </div>
        </div>
        """

        # ================================================================
        # Section 1A — API Automation Coverage
        # ================================================================
        sec1a_rows = ""
        for svc, data in API_COVERAGE_DATA.items():
            sec1a_rows += cls._coverage_row(
                svc, data["delivered"], data["automated"], data["pending"]
            )
        sec1a_rows += cls._coverage_row(
            "TOTAL", total_delivered, total_automated_api, total_pending_api, bold=True
        )

        sec1a = f"""
        <div class="section">
            <h2>&#128268; Section 1A: API Automation Coverage</h2>
            <p class="note" style="margin-bottom:14px">
                Shows how many of the delivered APIs have been automated.
                <b>API Coverage % = Automated APIs / Delivered APIs × 100</b>
            </p>
            <table>
                <tr>
                    <th>Service</th>
                    <th>Delivered APIs</th>
                    <th>Automated APIs</th>
                    <th>Pending APIs</th>
                    <th>API Coverage %</th>
                </tr>
                {sec1a_rows}
            </table>
        </div>
        """

        # ================================================================
        # Section 1B — Test Case Coverage
        # ================================================================
        sec1b_rows = ""
        for svc, data in TEST_CASE_COVERAGE_DATA.items():
            sec1b_rows += cls._coverage_row(
                svc, data["total"], data["automated"], data["pending"]
            )
        sec1b_rows += cls._coverage_row(
            "TOTAL", total_tc, total_automated_tc, total_pending_tc, bold=True
        )

        sec1b = f"""
        <div class="section">
            <h2>&#128203; Section 1B: Test Case Coverage</h2>
            <p class="note" style="margin-bottom:14px">
                Shows how many of the planned test cases have been automated.
                <b>TC Coverage % = Automated Test Cases / Total Test Cases × 100</b>
            </p>
            <table>
                <tr>
                    <th>Service</th>
                    <th>Total Test Cases</th>
                    <th>Automated Test Cases</th>
                    <th>Pending Test Cases</th>
                    <th>Test Case Coverage %</th>
                </tr>
                {sec1b_rows}
            </table>
        </div>
        """

        # ================================================================
        # Section 1C — Definition of Done Coverage
        # ================================================================
        dod_rows = [
            ("Positive Testing",                    "Covered",      "#27ae60", "Happy path scenarios validated for all automated APIs."),
            ("Negative Testing",                    "Covered",      "#27ae60", "Invalid inputs, missing fields, null values, and error conditions validated."),
            ("Request Validation",                  "Covered",      "#27ae60", "Payload structure, required fields, and data types validated before sending."),
            ("Response Validation",                 "Covered",      "#27ae60", "Status codes, response body, and JSON structure validated for every test."),
            ("Response Structure / Schema Validation", "Covered",   "#27ae60", "All expected fields, data types, and nested objects validated per API."),
            ("Authentication Testing",              "Covered",      "#27ae60", "Dynamic token generation via AuthService for every test. No hardcoded tokens."),
            ("Security Testing",                    "Partial",      "#f39c12", "Unauthorized access (401/403) validated. OWASP/penetration testing out of scope."),
            ("Performance / Response Time Validation", "Partial",   "#f39c12", "Response time thresholds validated per test. Load/stress testing out of scope."),
            ("Requirement Traceability",            "Planned",      "#e67e22", "Jira/AgileTest mapping planned. Requires Jira project configuration."),
            ("Backend Code / Integration Coverage", "Out of Scope", "#95a5a6", "Requires backend source-code instrumentation. Not applicable for black-box API automation."),
        ]

        sec1c_rows = ""
        for area, status, color, desc in dod_rows:
            sec1c_rows += (
                f"<tr>"
                f"<td><b>{area}</b></td>"
                f"<td><span class='badge' style='background:{color}20;color:{color};border:1px solid {color}'>{status}</span></td>"
                f"<td>{desc}</td>"
                f"</tr>"
            )

        sec1c = f"""
        <div class="section">
            <h2>&#9989; Section 1C: Definition of Done Coverage</h2>
            <table>
                <tr>
                    <th style="width:28%">Coverage Area</th>
                    <th style="width:12%">Status</th>
                    <th>Description</th>
                </tr>
                {sec1c_rows}
            </table>
        </div>
        """

        # ================================================================
        # Section 2 — Service-wise Execution Summary (renamed)
        # ================================================================
        sec2_rows = ""
        for svc, agg in service_exec_agg.items():
            sec2_rows += cls._exec_row(svc, agg)
        sec2_rows += cls._exec_row("TOTAL", overall, bold=True)

        sec2 = f"""
        <div class="section">
            <h2>&#127959; Section 2: Service-wise Execution Summary</h2>
            <p class="note" style="margin-bottom:14px">
                Shows test execution results (passed/failed/skipped) per service for this run.
            </p>
            <table>
                <tr>
                    <th>Service</th><th>Total</th><th>Passed</th>
                    <th>Failed</th><th>Skipped</th><th>Pass %</th>
                </tr>
                {sec2_rows}
            </table>
        </div>
        """

        # ================================================================
        # Section 3 — HTTP Method Coverage
        # ================================================================
        sec3_rows = ""
        for method, agg in method_agg.items():
            sec3_rows += cls._exec_row(method, agg)

        sec3 = f"""
        <div class="section">
            <h2>&#128279; Section 3: HTTP Method Coverage</h2>
            <table>
                <tr>
                    <th>Method</th><th>Total</th><th>Passed</th>
                    <th>Failed</th><th>Skipped</th><th>Pass %</th>
                </tr>
                {sec3_rows}
            </table>
        </div>
        """

        # ================================================================
        # Section 4 — Scenario Type Coverage (multi-label)
        # ================================================================
        sec4_rows = ""
        for scenario, agg in scenario_agg.items():
            sec4_rows += cls._exec_row(scenario, agg)

        sec4 = f"""
        <div class="section">
            <h2>&#127919; Section 4: Scenario Type Coverage</h2>
            <p class="note" style="margin-bottom:14px">
                A single test may be counted in multiple scenario types (e.g. a smoke test is also Positive;
                a <code>without_auth</code> test is both Security and Negative).
            </p>
            <table>
                <tr>
                    <th>Scenario Type</th><th>Total</th><th>Passed</th>
                    <th>Failed</th><th>Skipped</th><th>Pass %</th>
                </tr>
                {sec4_rows}
            </table>
            <p class="note" style="margin-top:12px">
                <b>Classification rules:</b><br>
                <b>Security</b> = marker <code>security</code> or name contains <code>without_auth / unauthorized / forbidden</code><br>
                <b>Performance</b> = marker <code>performance</code> or name contains <code>response_time / performance</code><br>
                <b>Smoke</b> = marker <code>smoke</code><br>
                <b>Negative</b> = name contains <code>invalid / missing / empty / error / not_found / null / blank / duplicate / malformed / no_body / without</code><br>
                <b>Validation</b> = name contains <code>structure / schema / data_type / validation / response_structure / fields_present</code><br>
                <b>Positive</b> = all others (also applied to Smoke tests that are not Negative/Validation/Security)
            </p>
        </div>
        """

        # ================================================================
        # Section 5 — API / File-wise Execution Summary (renamed)
        # ================================================================
        sec5_rows = ""
        for fn, agg in sorted(file_agg.items()):
            pct_c = cls._pct_color(agg["pass_pct"])
            sec5_rows += (
                f"<tr>"
                f"<td><code>{fn}</code></td>"
                f"<td>{agg['service']}</td>"
                f"<td>{agg['total']}</td>"
                f"<td style='color:#27ae60'>{agg['passed']}</td>"
                f"<td style='color:#e74c3c'>{agg['failed']}</td>"
                f"<td style='color:#95a5a6'>{agg['skipped']}</td>"
                f"<td style='color:{pct_c};font-weight:bold'>{agg['pass_pct']}%</td>"
                f"</tr>"
            )

        sec5 = f"""
        <div class="section">
            <h2>&#128196; Section 5: API / File-wise Execution Summary</h2>
            <table>
                <tr>
                    <th>Test File</th><th>Service</th><th>Total</th>
                    <th>Passed</th><th>Failed</th><th>Skipped</th><th>Pass %</th>
                </tr>
                {sec5_rows}
            </table>
        </div>
        """

        # ================================================================
        # Section 6 — Coverage Metrics: Current & Planned (updated statuses)
        # ================================================================
        metrics_rows = [
            ("API Coverage",                        "Captured",             "#27ae60", "Number of APIs automated vs total delivered APIs. Tracked per service and HTTP method."),
            ("Test Execution Coverage",             "Captured",             "#27ae60", "Total tests executed, passed, failed, skipped and pass rate. Reported per service and per file."),
            ("Test Scenario Coverage",              "Captured",             "#27ae60", "Breakdown of Positive, Negative, Validation, Security, Performance, and Smoke scenarios."),
            ("Test Case Coverage",                  "Captured / In Progress", "#2980b9", "Automated vs planned test cases per service. Data maintained in API_COVERAGE_DATA / TEST_CASE_COVERAGE_DATA dictionaries."),
            ("Requirement / Test Case Traceability","Planned",              "#e67e22", "Mapping of automated tests to Jira stories via AgileTest or Xray. Requires Jira project setup."),
            ("Defect Detection Rate",               "Planned",              "#e67e22", "Ratio of defects found by automation vs total defects. Requires Jira defect linking to test runs."),
            ("Code / Integration Coverage",         "Out of Scope",         "#95a5a6", "Backend code coverage requires source-code instrumentation. Not applicable for black-box API automation."),
            ("Flakiness Rate",                      "Planned",              "#e67e22", "Percentage of tests with inconsistent results across runs. Requires multi-run history tracking."),
            ("Mean Time to Detect (MTTD)",          "Planned",              "#e67e22", "Average time from defect introduction to detection. Requires CI pipeline integration with build timestamps."),
        ]

        sec6_rows = ""
        for metric, status, color, desc in metrics_rows:
            sec6_rows += (
                f"<tr>"
                f"<td><b>{metric}</b></td>"
                f"<td><span class='badge' style='background:{color}20;color:{color};border:1px solid {color}'>{status}</span></td>"
                f"<td>{desc}</td>"
                f"</tr>"
            )

        sec6 = f"""
        <div class="section">
            <h2>&#128218; Section 6: Coverage Metrics — Current &amp; Planned</h2>
            <table>
                <tr>
                    <th style="width:25%">Metric</th>
                    <th style="width:18%">Status</th>
                    <th>Description</th>
                </tr>
                {sec6_rows}
            </table>
        </div>
        """

        # ================================================================
        # Full HTML document
        # ================================================================
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PickPro 2.0 — API Automation Coverage Metrics</title>
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            background: #f4f6f9;
            color: #2c3e50;
            padding: 24px;
        }}
        .header {{
            background: linear-gradient(135deg, #1a237e, #283593);
            color: white;
            padding: 28px 32px;
            border-radius: 10px;
            margin-bottom: 28px;
        }}
        .header h1 {{ font-size: 26px; margin-bottom: 6px; }}
        .header p {{ font-size: 13px; opacity: 0.85; }}
        .section {{
            background: white;
            border-radius: 10px;
            padding: 24px 28px;
            margin-bottom: 24px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.07);
        }}
        .section h2 {{
            font-size: 17px;
            margin-bottom: 18px;
            color: #1a237e;
            border-bottom: 2px solid #e8eaf6;
            padding-bottom: 10px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }}
        th {{
            background: #1a237e;
            color: white;
            padding: 10px 12px;
            text-align: left;
            font-weight: 600;
        }}
        td {{
            padding: 9px 12px;
            border-bottom: 1px solid #ecf0f1;
            vertical-align: middle;
        }}
        tr:hover td {{ background: #f8f9ff; }}
        tr:last-child td {{ border-bottom: none; }}
        .kpi-grid {{
            display: flex;
            flex-wrap: wrap;
            gap: 14px;
        }}
        .kpi-card {{
            background: white;
            border: 1px solid #e0e0e0;
            border-top: 4px solid #1a237e;
            border-radius: 8px;
            padding: 14px 18px;
            min-width: 120px;
            text-align: center;
            box-shadow: 0 1px 4px rgba(0,0,0,0.06);
        }}
        .kpi-green  {{ border-top-color: #27ae60; }}
        .kpi-red    {{ border-top-color: #e74c3c; }}
        .kpi-grey   {{ border-top-color: #95a5a6; }}
        .kpi-blue   {{ border-top-color: #2980b9; }}
        .kpi-purple {{ border-top-color: #8e44ad; }}
        .kpi-teal   {{ border-top-color: #16a085; }}
        .kpi-orange {{ border-top-color: #e67e22; }}
        .kpi-value  {{ font-size: 28px; font-weight: 700; color: #2c3e50; }}
        .kpi-label  {{ font-size: 11px; color: #7f8c8d; margin-top: 4px; }}
        .badge {{
            display: inline-block;
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
        }}
        .note {{
            font-size: 12px;
            color: #7f8c8d;
            line-height: 1.7;
        }}
        code {{
            background: #f0f0f0;
            padding: 1px 5px;
            border-radius: 3px;
            font-size: 11px;
        }}
        .footer {{
            text-align: center;
            font-size: 12px;
            color: #95a5a6;
            margin-top: 20px;
        }}
    </style>
</head>
<body>

<div class="header">
    <h1>&#128202; PickPro 2.0 — API Automation Coverage Metrics</h1>
    <p>
        Project: PeakLogix &nbsp;|&nbsp;
        Framework: Python + Pytest + Requests &nbsp;|&nbsp;
        Environment: QA &nbsp;|&nbsp;
        Generated: {ts_label}
    </p>
</div>

{sec1}
{sec1a}
{sec1b}
{sec1c}
{sec2}
{sec3}
{sec4}
{sec5}
{sec6}

<div class="footer">
    Generated by PickPro 2.0 API Automation Framework &nbsp;|&nbsp; {Path(output_path).name}
</div>

</body>
</html>"""

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        Path(output_path).write_text(html, encoding="utf-8")
