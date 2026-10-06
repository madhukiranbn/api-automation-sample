import json
import re
from collections import defaultdict
from html import escape
from pathlib import Path


class CustomHTMLReport:
    """
    Custom pytest execution summary with API counts loaded dynamically
    from the canonical operation registry.

    IMPORTANT:
    - API Count is NOT derived from pytest test-file count.
    - API Count is loaded dynamically from operation-registry.json.
    - Service names/counts are discovered dynamically from the registry.
    - Duplicate canonical operations invalidate registry-derived API counts.
    - Auth remains framework/execution-only unless it exists in the registry.
    - Testcase totals represent only the CURRENT pytest execution.

    Execution outcome semantics:
    - PASSED  : test ran and assertions passed (not xpass)
    - FAILED  : test ran and assertions failed (not xfail-strict)
    - SKIPPED : test was explicitly skipped via pytest.skip()
    - XFAIL   : test was expected to fail and did fail (xfail marker, strict=False)
    - XPASS   : test was expected to fail but passed (xfail marker, strict=False)
    - ERROR   : setup/teardown/collection error or any unclassified outcome

    Pass % = PASSED / total * 100.
    XFAIL and XPASS are shown separately and NOT counted as PASSED or SKIPPED.
    """

    results = []

    # Registry is static for the duration of one pytest execution.
    # Cache it so every testcase does not reread/parse the JSON file.
    _registry_cache = None

    THIS_FILE = Path(__file__).resolve()
    AUTOMATION_REPO_ROOT = THIS_FILE.parents[1]
    REPO_ROOT = THIS_FILE.parents[1]

    OPERATION_REGISTRY_PATH = (
        REPO_ROOT / "api-coverage" / "current" / "operation-registry.json"
    )

    # Explicit folder alias for services whose test folder name does not
    # match the slug derived from the registry service name.
    #
    # "Tenant Onboarding Service"
    #     -> slug: "tenant_onboarding"
    #     -> generated folder: "tenant_onboarding_service"
    #     -> actual folder:    "tenant_service"
    #
    # Add further aliases here whenever the folder name diverges from the
    # registry-derived slug.
    _FOLDER_ALIASES: dict = {
        "tenant_service": "Tenant Onboarding Service",
    }

    @classmethod
    def reset(cls):
        """
        Clear collected pytest execution results.

        Registry cache is also cleared so a new pytest session always
        starts from the latest canonical operation registry.
        """
        cls.results = []
        cls._registry_cache = None

    # -------------------------------------------------------------------------
    # REGISTRY HELPERS
    # -------------------------------------------------------------------------

    @staticmethod
    def _normalize_registry_path(path):
        """
        Normalize an API path for canonical duplicate detection.

        Path parameter NAMES are preserved (lowercased) so that different
        parameter names remain distinct canonical operations:

        /api/v1/employees/{id}          -> /api/v1/employees/{id}
        /api/v1/employees/{Id}          -> /api/v1/employees/{id}   (casing only)
        /api/tenants/{id}               -> /api/tenants/{id}
        /api/tenants/{requestNumber}    -> /api/tenants/{requestnumber}

        {id} and {requestNumber} are DIFFERENT canonical routes and must NOT
        collapse to the same key. Typed route constraints ({id:guid}) are
        reduced to the bare parameter name ({id}) so /{id} and /{id:guid}
        compare equal.
        """
        value = str(path or "").strip()
        if "?" in value:
            value = value.split("?", 1)[0]
        if len(value) > 1:
            value = value.rstrip("/")
        # Strip typed route constraints: {id:guid} -> {id}, {id:int} -> {id}.
        # Parameter NAMES are intentionally preserved so distinct parameter
        # names stay distinct canonical operations.
        value = re.sub(r"\{(\w+):[^{}\/]+\}", r"{\1}", value)
        return value.lower()

    @classmethod
    def _load_registry(cls, force_reload=False):
        """
        Load and validate the canonical operation registry.

        Returns a dict with keys:
            valid, errors, service_counts, services, total_api_count, registry_path
        """
        if cls._registry_cache is not None and not force_reload:
            return cls._registry_cache

        result = {
            "valid": False,
            "errors": [],
            "service_counts": {},
            "services": [],
            "total_api_count": 0,
            "registry_path": str(cls.OPERATION_REGISTRY_PATH),
        }

        if not cls.OPERATION_REGISTRY_PATH.exists():
            result["errors"].append(
                f"Operation registry not found: {cls.OPERATION_REGISTRY_PATH}"
            )
            cls._registry_cache = result
            return result

        try:
            payload = json.loads(
                cls.OPERATION_REGISTRY_PATH.read_text(encoding="utf-8")
            )
        except Exception as exc:
            result["errors"].append(f"Unable to read operation registry: {exc}")
            cls._registry_cache = result
            return result

        operations = payload.get("operations")
        if not isinstance(operations, list):
            result["errors"].append(
                "Operation registry does not contain a valid 'operations' list."
            )
            cls._registry_cache = result
            return result

        service_counts = defaultdict(int)
        services = []
        seen_services = set()
        seen_operations = set()

        for index, operation in enumerate(operations, start=1):
            if not isinstance(operation, dict):
                result["errors"].append(
                    f"Invalid registry operation at index {index}: expected object."
                )
                continue

            service = str(operation.get("service", "")).strip()
            method = str(operation.get("method", "")).strip().upper()
            path = str(operation.get("path", "")).strip()
            swagger_present = operation.get("swagger_present", False)

            if not service or not method or not path:
                result["errors"].append(
                    f"Invalid registry operation at index {index}: "
                    "service, method and path are required."
                )
                continue

            if service not in seen_services:
                seen_services.add(service)
                services.append(service)

            canonical_key = (
                service.lower(),
                method,
                cls._normalize_registry_path(path),
            )

            if canonical_key in seen_operations:
                result["errors"].append(
                    f"duplicate canonical operation: {service}|{method}|{path}"
                )
                continue

            seen_operations.add(canonical_key)

            if swagger_present is True:
                service_counts[service] += 1

        result["services"] = services

        if result["errors"]:
            cls._registry_cache = result
            return result

        result["valid"] = True
        result["service_counts"] = dict(service_counts)
        result["total_api_count"] = sum(service_counts.values())
        cls._registry_cache = result
        return result

    # -------------------------------------------------------------------------
    # SERVICE DETECTION
    # -------------------------------------------------------------------------

    @classmethod
    def _registry_service_folder_map(cls):
        """
        Build pytest-folder -> registry-service mapping dynamically.

        "Inventory Service"  -> inventory_service
        "Employee Service"   -> employee_service
        "BulkPro Service"    -> bulkpro_service
        """
        registry = cls._load_registry()
        mapping = {}

        for service in registry.get("services", []):
            base_name = str(service).strip()
            if base_name.lower().endswith(" service"):
                base_name = base_name[:-8]
            slug = base_name.strip().lower().replace("-", "_").replace(" ", "_")
            folder_name = f"{slug}_service"
            mapping[folder_name] = service

        return mapping

    @classmethod
    def _detect_service(cls, nodeid):
        """
        Map pytest nodeid to framework service name.

        Priority:
          1. Explicit _FOLDER_ALIASES (handles tenant_service -> Tenant Onboarding Service)
          2. Dynamic registry-derived slug mapping
          3. Auth fallback
          4. "Unmapped"
        """
        normalized = str(nodeid).replace("\\", "/").lower()

        # 1. Explicit folder aliases take priority
        for alias_folder, service_name in cls._FOLDER_ALIASES.items():
            if (
                f"/{alias_folder}/" in normalized
                or normalized.startswith(f"tests/{alias_folder}/")
            ):
                return service_name

        # 2. Dynamic registry-derived slug mapping
        folder_mapping = cls._registry_service_folder_map()
        for folder_name, service_name in folder_mapping.items():
            if (
                f"/{folder_name}/" in normalized
                or normalized.startswith(f"tests/{folder_name}/")
            ):
                return service_name

        # 3. Auth fallback
        if (
            "/auth/" in normalized
            or normalized.startswith("tests/auth/")
            or "/auth_service/" in normalized
            or normalized.startswith("tests/auth_service/")
        ):
            return "Auth Service"

        return "Unmapped"

    # -------------------------------------------------------------------------
    # PYTEST RESULT COLLECTION
    # -------------------------------------------------------------------------

    @classmethod
    def add_result(cls, nodeid, outcome, wasxfail=""):
        """
        Store one pytest result.

        Parameters
        ----------
        nodeid : str
            Full pytest node id (path::class::method).
        outcome : str
            pytest report.outcome value: "passed", "failed", or "skipped".
        wasxfail : str
            Value of report.wasxfail if present, empty string otherwise.
            Starts with "xfail" for expected failures, "xpass" for unexpected passes.
        """
        service = cls._detect_service(nodeid)

        test_file = str(nodeid).replace("\\", "/").split("::")[0]
        if test_file.startswith("tests/"):
            test_file = test_file[len("tests/"):]

        cls.results.append(
            {
                "service": service,
                "test_file": test_file,
                "testcase": str(nodeid),
                "status": str(outcome).lower(),
                "wasxfail": str(wasxfail),
            }
        )

    # -------------------------------------------------------------------------
    # SUMMARY HELPERS
    # -------------------------------------------------------------------------

    @staticmethod
    def _empty_summary():
        return {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "xfailed": 0,
            "xpassed": 0,
            "error": 0,
        }

    @staticmethod
    def _pass_percent(data):
        """
        Pass % = PASSED / total * 100.
        XFAIL and XPASS are NOT counted as PASSED.
        """
        if not data["total"]:
            return 0
        return round((data["passed"] / data["total"]) * 100, 2)

    @staticmethod
    def _classify_outcome(status, wasxfail):
        """
        Map pytest outcome + report.wasxfail to the execution-report bucket.

        pytest behavior:
          skipped + wasxfail -> XFAIL
          passed  + wasxfail -> XPASS
          failed  + wasxfail -> FAILED (strict XPASS)
          skipped without wasxfail -> SKIPPED
        """
        status = str(status or "").lower()
        has_xfail_marker = bool(str(wasxfail or "").strip())

        if has_xfail_marker and status == "skipped":
            return "xfailed"

        if has_xfail_marker and status == "passed":
            return "xpassed"

        if status == "passed":
            return "passed"

        if status == "failed":
            return "failed"

        if status == "skipped":
            return "skipped"

        return "error"

    # -------------------------------------------------------------------------
    # HTML GENERATION
    # -------------------------------------------------------------------------

    @classmethod
    def generate(cls, output_path="reports/custom_summary_report.html"):

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        registry = cls._load_registry()

        service_summary = defaultdict(cls._empty_summary)
        test_file_summary = defaultdict(cls._empty_summary)

        # ── Aggregate execution results ───────────────────────────────────────
        for result in cls.results:
            service = result["service"]
            test_file = result["test_file"]
            status = result["status"]
            wasxfail = result.get("wasxfail", "")

            bucket = cls._classify_outcome(status, wasxfail)

            service_summary[service]["total"] += 1
            service_summary[service][bucket] += 1

            test_file_summary[(service, test_file)]["total"] += 1
            test_file_summary[(service, test_file)][bucket] += 1

        # ── Execution totals ──────────────────────────────────────────────────
        total_tests   = sum(d["total"]   for d in service_summary.values())
        total_passed  = sum(d["passed"]  for d in service_summary.values())
        total_failed  = sum(d["failed"]  for d in service_summary.values())
        total_skipped = sum(d["skipped"] for d in service_summary.values())
        total_xfailed = sum(d["xfailed"] for d in service_summary.values())
        total_xpassed = sum(d["xpassed"] for d in service_summary.values())
        total_error   = sum(d["error"]   for d in service_summary.values())

        total_pass_pct = (
            round((total_passed / total_tests) * 100, 2) if total_tests else 0
        )

        # ── Registry coverage info ────────────────────────────────────────────
        if registry["valid"]:
            api_counts        = registry["service_counts"]
            registry_services = registry["services"]
            total_api_count   = registry["total_api_count"]

            api_count_lines = "<br/>".join(
                f"{escape(svc)} = {cnt}" for svc, cnt in api_counts.items()
            )

            registry_status_html = f"""
            <div class="note success">
                <b>Coverage Source:</b><br/>
                <code>{escape(registry["registry_path"])}</code>
                <br/><br/>
                <b>API Count</b> is loaded dynamically from the canonical operation
                registry and is not based on pytest file count.
                <br/><br/>
                {api_count_lines}
                <br/><br/>
                <b>Total Application APIs = {total_api_count}</b>
                <br/><br/>
                Testcase totals represent only the current pytest execution.
                API counts represent the complete canonical Swagger registry.
            </div>
            """
        else:
            api_counts        = {}
            registry_services = []
            total_api_count   = None

            error_lines = "<br/>".join(
                f"- {escape(e)}" for e in registry["errors"]
            )

            registry_status_html = f"""
            <div class="note invalid">
                <b>COVERAGE DATA INVALID</b>
                <br/><br/>
                <b>Coverage Source:</b><br/>
                <code>{escape(registry["registry_path"])}</code>
                <br/><br/>
                {error_lines}
                <br/><br/>
                Registry-derived API counts are intentionally shown as N/A
                until the registry is corrected.
            </div>
            """

        # ── Services to display ───────────────────────────────────────────────
        services_to_render = []
        for service in registry_services:
            if service not in services_to_render:
                services_to_render.append(service)
        for service in service_summary:
            if service not in services_to_render:
                services_to_render.append(service)

        total_api_display = str(total_api_count) if registry["valid"] else "N/A"

        # ── HTML ──────────────────────────────────────────────────────────────
        html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8"/>
  <title>API Automation Summary Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 20px; color: #222; }}
    table {{ border-collapse: collapse; margin-bottom: 30px; width: 95%; }}
    th {{ background-color: #003399; color: white; padding: 8px; border: 1px solid #333; text-align: left; }}
    td {{ padding: 8px; border: 1px solid #ccc; }}
    h1 {{ margin-bottom: 20px; }}
    h2 {{ margin-top: 40px; }}
    .note {{ margin: 10px 0 20px 0; padding: 12px; width: 92%; }}
    .success {{ background: #f4f4f4; border-left: 4px solid #666; }}
    .invalid {{ background: #fff1f1; border-left: 4px solid #c00000; color: #8a0000; }}
    .zero-execution {{ color: #666; font-style: italic; }}
    .xfail {{ color: #8a6d00; background: #fffbe6; }}
    .xpass {{ color: #155724; background: #d4edda; }}
    .error {{ color: #721c24; background: #f8d7da; }}
    code {{ word-break: break-all; }}
  </style>
</head>
<body>

<h1>API Automation Execution Summary</h1>

{registry_status_html}

<h2>Execution Summary</h2>
<table>
  <tr>
    <th>Service</th>
    <th>API Count</th>
    <th>Total</th>
    <th>Passed</th>
    <th>Failed</th>
    <th>Skipped</th>
    <th>XFailed</th>
    <th>XPassed</th>
    <th>Error</th>
    <th>Pass %</th>
  </tr>
"""

        for service in services_to_render:
            data = service_summary[service]
            pct = cls._pass_percent(data)
            api_count_display = (
                api_counts[service] if registry["valid"] and service in api_counts
                else "N/A"
            )
            html += f"""  <tr>
    <td>{escape(service)}</td>
    <td>{api_count_display}</td>
    <td>{data["total"]}</td>
    <td>{data["passed"]}</td>
    <td>{data["failed"]}</td>
    <td>{data["skipped"]}</td>
    <td class="xfail">{data["xfailed"]}</td>
    <td class="xpass">{data["xpassed"]}</td>
    <td class="error">{data["error"]}</td>
    <td>{pct}</td>
  </tr>
"""

        html += f"""  <tr>
    <td><b>Total</b></td>
    <td><b>{total_api_display}</b></td>
    <td><b>{total_tests}</b></td>
    <td><b>{total_passed}</b></td>
    <td><b>{total_failed}</b></td>
    <td><b>{total_skipped}</b></td>
    <td class="xfail"><b>{total_xfailed}</b></td>
    <td class="xpass"><b>{total_xpassed}</b></td>
    <td class="error"><b>{total_error}</b></td>
    <td><b>{total_pass_pct}</b></td>
  </tr>
</table>

<p class="note success">
  <b>Pass % definition:</b> PASSED / Total &times; 100.
  XFAIL (expected failures) and XPASS (unexpected passes) are shown separately
  and are NOT counted as PASSED or SKIPPED.
  A setup/teardown ERROR is shown in the Error column and is NOT hidden as Skipped.
</p>
"""

        # ── Per-service test file detail tables ───────────────────────────────
        for service in services_to_render:
            data = service_summary[service]
            html += f"\n<h2>{escape(service)}</h2>\n"

            if service == "Unmapped":
                html += """<div class="note invalid">
  These tests could not be mapped to a service discovered from the canonical
  operation registry, or to Auth. Review their pytest folder classification.
</div>\n"""

            if data["total"] == 0:
                html += """<div class="note success zero-execution">
  No tests for this service were executed in the current pytest command.
  The API Count above still comes from the complete canonical operation registry.
</div>\n"""

            html += """<table>
  <tr>
    <th>Test File</th>
    <th>Total</th>
    <th>Passed</th>
    <th>Failed</th>
    <th>Skipped</th>
    <th>XFailed</th>
    <th>XPassed</th>
    <th>Error</th>
    <th>Pass %</th>
  </tr>
"""

            rows = [
                ((svc, tf), rd)
                for (svc, tf), rd in test_file_summary.items()
                if svc == service
            ]

            if rows:
                for (svc, test_file), row_data in sorted(
                    rows, key=lambda item: item[0][1].lower()
                ):
                    pct = cls._pass_percent(row_data)
                    html += f"""  <tr>
    <td>{escape(test_file)}</td>
    <td>{row_data["total"]}</td>
    <td>{row_data["passed"]}</td>
    <td>{row_data["failed"]}</td>
    <td>{row_data["skipped"]}</td>
    <td class="xfail">{row_data["xfailed"]}</td>
    <td class="xpass">{row_data["xpassed"]}</td>
    <td class="error">{row_data["error"]}</td>
    <td>{pct}</td>
  </tr>
"""
            else:
                html += """  <tr>
    <td colspan="9">No test files executed for this service in the current pytest run.</td>
  </tr>
"""

            html += "</table>\n"

        html += "\n</body>\n</html>\n"

        output_path.write_text(html, encoding="utf-8")
