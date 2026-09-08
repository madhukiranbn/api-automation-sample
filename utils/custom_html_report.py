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
    """

    results = []

    # Registry is static for the duration of one pytest execution.
    # Cache it so every testcase does not reread/parse the JSON file.
    _registry_cache = None

    # Expected project structure:
    #
    # pickpro-2.0-api-automation-dev-backend/
    # ├── api-coverage/
    # │   └── current/
    # │       └── operation-registry.json
    # └── AutomationRepo/
    #     └── utils/
    #         └── custom_html_report.py

    THIS_FILE = Path(__file__).resolve()

    AUTOMATION_REPO_ROOT = THIS_FILE.parents[1]
    REPO_ROOT = THIS_FILE.parents[1]

    OPERATION_REGISTRY_PATH = (
        REPO_ROOT
        / "api-coverage"
        / "current"
        / "operation-registry.json"
    )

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

        Examples:

            /api/v1/picklevels/
                -> /api/v1/picklevels

            /api/v1/employees/{id}
                -> /api/v1/employees/{}

            /api/v1/employees/{employeeId}
                -> /api/v1/employees/{}

        Parameter names are intentionally normalized because:

            GET /employees/{id}

        and:

            GET /employees/{employeeId}

        represent the same canonical route.
        """

        value = str(path or "").strip()

        if "?" in value:
            value = value.split("?", 1)[0]

        if len(value) > 1:
            value = value.rstrip("/")

        # Normalize Swagger/OpenAPI path-parameter names.
        value = re.sub(
            r"\{[^{}\/]+\}",
            "{}",
            value,
        )

        return value.lower()

    @classmethod
    def _load_registry(cls, force_reload=False):
        """
        Load and validate the canonical operation registry.

        Source:
            api-coverage/current/operation-registry.json

        Returns:
            {
                "valid": bool,
                "errors": list[str],
                "service_counts": dict[str, int],
                "services": list[str],
                "total_api_count": int,
                "registry_path": str,
            }

        Rules:
        - Only operations with swagger_present == True contribute
          to the application API denominator.
        - Duplicate canonical METHOD + PATH operations invalidate
          registry-derived coverage counts.
        - Services are still discovered even if validation fails,
          so pytest execution can still be attributed correctly.
        """

        if (
            cls._registry_cache is not None
            and not force_reload
        ):
            return cls._registry_cache

        result = {
            "valid": False,
            "errors": [],
            "service_counts": {},
            "services": [],
            "total_api_count": 0,
            "registry_path": str(
                cls.OPERATION_REGISTRY_PATH
            ),
        }

        if not cls.OPERATION_REGISTRY_PATH.exists():
            result["errors"].append(
                "Operation registry not found: "
                f"{cls.OPERATION_REGISTRY_PATH}"
            )

            cls._registry_cache = result
            return result

        try:
            payload = json.loads(
                cls.OPERATION_REGISTRY_PATH.read_text(
                    encoding="utf-8"
                )
            )

        except Exception as exc:
            result["errors"].append(
                "Unable to read operation registry: "
                f"{exc}"
            )

            cls._registry_cache = result
            return result

        operations = payload.get(
            "operations"
        )

        if not isinstance(
            operations,
            list,
        ):
            result["errors"].append(
                "Operation registry does not contain "
                "a valid 'operations' list."
            )

            cls._registry_cache = result
            return result

        service_counts = defaultdict(int)

        services = []
        seen_services = set()
        seen_operations = set()

        for index, operation in enumerate(
            operations,
            start=1,
        ):
            if not isinstance(
                operation,
                dict,
            ):
                result["errors"].append(
                    "Invalid registry operation at "
                    f"index {index}: expected object."
                )
                continue

            service = str(
                operation.get(
                    "service",
                    "",
                )
            ).strip()

            method = str(
                operation.get(
                    "method",
                    "",
                )
            ).strip().upper()

            path = str(
                operation.get(
                    "path",
                    "",
                )
            ).strip()

            # Missing swagger_present must NOT silently
            # count the operation as Swagger-present.
            swagger_present = operation.get(
                "swagger_present",
                False,
            )

            if (
                not service
                or not method
                or not path
            ):
                result["errors"].append(
                    "Invalid registry operation at "
                    f"index {index}: service, method "
                    "and path are required."
                )
                continue

            # Discover services regardless of later registry
            # validation errors. This allows execution reporting
            # to classify test folders even when coverage data
            # itself is invalid.
            if service not in seen_services:
                seen_services.add(
                    service
                )
                services.append(
                    service
                )

            canonical_key = (
                service.lower(),
                method,
                cls._normalize_registry_path(
                    path
                ),
            )

            if canonical_key in seen_operations:
                result["errors"].append(
                    "duplicate canonical operation: "
                    f"{service}|{method}|{path}"
                )
                continue

            seen_operations.add(
                canonical_key
            )

            # Only current Swagger operations contribute to
            # the application API denominator.
            if swagger_present is True:
                service_counts[
                    service
                ] += 1

        # Preserve service discovery even when the registry
        # contains validation errors.
        result["services"] = services

        if result["errors"]:
            cls._registry_cache = result
            return result

        result["valid"] = True

        result["service_counts"] = dict(
            service_counts
        )

        result["total_api_count"] = sum(
            service_counts.values()
        )

        cls._registry_cache = result

        return result

    # -------------------------------------------------------------------------
    # SERVICE DETECTION
    # -------------------------------------------------------------------------

    @classmethod
    def _registry_service_folder_map(cls):
        """
        Build pytest-folder -> registry-service mapping dynamically.

        Examples:

            Inventory Service
                -> inventory_service

            Employee Service
                -> employee_service

            BulkPro Service
                -> bulkpro_service

        Service discovery remains available even if registry-derived
        API counts are invalid.
        """

        registry = cls._load_registry()

        mapping = {}

        for service in registry.get(
            "services",
            [],
        ):
            base_name = str(
                service
            ).strip()

            if base_name.lower().endswith(
                " service"
            ):
                base_name = base_name[:-8]

            slug = (
                base_name
                .strip()
                .lower()
                .replace("-", "_")
                .replace(" ", "_")
            )

            folder_name = (
                f"{slug}_service"
            )

            mapping[
                folder_name
            ] = service

        return mapping

    @classmethod
    def _detect_service(cls, nodeid):
        """
        Map pytest nodeid to framework service.

        Application service mappings are discovered dynamically
        from the operation registry.

        Auth remains an execution/framework-only category unless
        explicitly represented in the canonical API registry.
        """

        normalized = (
            str(nodeid)
            .replace("\\", "/")
            .lower()
        )

        folder_mapping = (
            cls._registry_service_folder_map()
        )

        for (
            folder_name,
            service_name,
        ) in folder_mapping.items():

            if (
                f"/{folder_name}/"
                in normalized
                or normalized.startswith(
                    f"tests/{folder_name}/"
                )
            ):
                return service_name

        if (
            "/auth/" in normalized
            or normalized.startswith(
                "tests/auth/"
            )
            or "/auth_service/" in normalized
            or normalized.startswith(
                "tests/auth_service/"
            )
        ):
            return "Auth Service"

        return "Unmapped"

    # -------------------------------------------------------------------------
    # PYTEST RESULT COLLECTION
    # -------------------------------------------------------------------------

    @classmethod
    def add_result(
        cls,
        nodeid,
        outcome,
    ):
        """
        Store one pytest result.
        """

        service = cls._detect_service(
            nodeid
        )

        # File path only, not testcase function.
        test_file = (
            str(nodeid)
            .replace("\\", "/")
            .split("::")[0]
        )

        if test_file.startswith(
            "tests/"
        ):
            test_file = test_file[
                len("tests/"):
            ]

        cls.results.append(
            {
                "service": service,
                "test_file": test_file,
                "testcase": str(nodeid),
                "status": str(
                    outcome
                ).lower(),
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
            "other": 0,
        }

    @staticmethod
    def _pass_percent(data):
        """
        Calculate pytest execution pass percentage.
        """

        if not data["total"]:
            return 0

        return round(
            (
                data["passed"]
                / data["total"]
            )
            * 100,
            2,
        )

    # -------------------------------------------------------------------------
    # HTML GENERATION
    # -------------------------------------------------------------------------

    @classmethod
    def generate(
        cls,
        output_path=(
            "reports/custom_summary_report.html"
        ),
    ):

        output_path = Path(
            output_path
        )

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        registry = cls._load_registry()

        service_summary = defaultdict(
            cls._empty_summary
        )

        test_file_summary = defaultdict(
            cls._empty_summary
        )

        # ---------------------------------------------------------------------
        # CURRENT PYTEST EXECUTION DATA
        # ---------------------------------------------------------------------

        for result in cls.results:

            service = result[
                "service"
            ]

            test_file = result[
                "test_file"
            ]

            status = result[
                "status"
            ]

            service_summary[
                service
            ]["total"] += 1

            test_file_summary[
                (service, test_file)
            ]["total"] += 1

            if status == "passed":

                service_summary[
                    service
                ]["passed"] += 1

                test_file_summary[
                    (service, test_file)
                ]["passed"] += 1

            elif status == "failed":

                service_summary[
                    service
                ]["failed"] += 1

                test_file_summary[
                    (service, test_file)
                ]["failed"] += 1

            elif status == "skipped":

                service_summary[
                    service
                ]["skipped"] += 1

                test_file_summary[
                    (service, test_file)
                ]["skipped"] += 1

            else:

                service_summary[
                    service
                ]["other"] += 1

                test_file_summary[
                    (service, test_file)
                ]["other"] += 1

        # ---------------------------------------------------------------------
        # EXECUTION TOTALS
        # ---------------------------------------------------------------------

        total_tests = sum(
            data["total"]
            for data in service_summary.values()
        )

        total_passed = sum(
            data["passed"]
            for data in service_summary.values()
        )

        total_failed = sum(
            data["failed"]
            for data in service_summary.values()
        )

        total_skipped = sum(
            data["skipped"]
            for data in service_summary.values()
        )

        total_other = sum(
            data["other"]
            for data in service_summary.values()
        )

        total_pass_percent = (
            round(
                (
                    total_passed
                    / total_tests
                )
                * 100,
                2,
            )
            if total_tests
            else 0
        )

        # ---------------------------------------------------------------------
        # REGISTRY COVERAGE INFORMATION
        # ---------------------------------------------------------------------

        if registry["valid"]:

            api_counts = registry[
                "service_counts"
            ]

            registry_services = registry[
                "services"
            ]

            total_api_count = registry[
                "total_api_count"
            ]

            api_count_lines = (
                "<br/>".join(
                    (
                        f"{escape(service)} "
                        f"= {count}"
                    )
                    for service, count
                    in api_counts.items()
                )
            )

            registry_status_html = f"""
            <div class="note success">

                <b>Coverage Source:</b><br/>
                <code>
                    {escape(registry["registry_path"])}
                </code>

                <br/><br/>

                <b>API Count</b> is loaded dynamically
                from the canonical operation registry
                and is not based on pytest file count.

                <br/><br/>

                {api_count_lines}

                <br/><br/>

                <b>
                    Total Application APIs =
                    {total_api_count}
                </b>

                <br/><br/>

                Testcase totals represent only the
                current pytest execution.

                API counts represent the complete
                canonical Swagger registry.

            </div>
            """

        else:

            api_counts = {}

            registry_services = []

            total_api_count = None

            error_lines = (
                "<br/>".join(
                    f"- {escape(error)}"
                    for error in registry[
                        "errors"
                    ]
                )
            )

            registry_status_html = f"""
            <div class="note invalid">

                <b>COVERAGE DATA INVALID</b>

                <br/><br/>

                <b>Coverage Source:</b><br/>

                <code>
                    {escape(registry["registry_path"])}
                </code>

                <br/><br/>

                {error_lines}

                <br/><br/>

                Registry-derived API counts are
                intentionally shown as N/A until
                the registry is corrected.

            </div>
            """

        # ---------------------------------------------------------------------
        # SERVICES TO DISPLAY
        # ---------------------------------------------------------------------

        services_to_render = []

        # Registry services first.
        for service in registry_services:

            if service not in services_to_render:
                services_to_render.append(
                    service
                )

        # Execution-only categories after registry services.
        for service in service_summary:

            if service not in services_to_render:
                services_to_render.append(
                    service
                )

        # ---------------------------------------------------------------------
        # HTML HEADER
        # ---------------------------------------------------------------------

        html = f"""
        <html>

        <head>

            <meta charset="utf-8"/>

            <title>
                API Automation Summary Report
            </title>

            <style>

                body {{
                    font-family:
                        Arial,
                        sans-serif;

                    margin: 20px;

                    color: #222;
                }}

                table {{
                    border-collapse: collapse;

                    margin-bottom: 30px;

                    width: 95%;
                }}

                th {{
                    background-color: blue;

                    color: white;

                    padding: 8px;

                    border:
                        1px solid black;

                    text-align: left;
                }}

                td {{
                    padding: 8px;

                    border:
                        1px solid black;
                }}

                h1 {{
                    margin-bottom: 20px;
                }}

                h2 {{
                    margin-top: 40px;
                }}

                .note {{
                    margin:
                        10px
                        0
                        20px
                        0;

                    padding: 12px;

                    width: 92%;
                }}

                .success {{
                    background: #f4f4f4;

                    border-left:
                        4px solid #666;
                }}

                .invalid {{
                    background: #fff1f1;

                    border-left:
                        4px solid #c00000;

                    color: #8a0000;
                }}

                .zero-execution {{
                    color: #666;

                    font-style: italic;
                }}

                code {{
                    word-break:
                        break-all;
                }}

            </style>

        </head>

        <body>

        <h1>
            API Automation Execution Summary
        </h1>

        {registry_status_html}

        <table>

            <tr>

                <th>Service</th>

                <th>API Count</th>

                <th>Total Testcases</th>

                <th>Passed</th>

                <th>Failed</th>

                <th>Skipped</th>

                <th>Other Outcome</th>

                <th>Pass %</th>

            </tr>
        """

        # ---------------------------------------------------------------------
        # SERVICE SUMMARY ROWS
        # ---------------------------------------------------------------------

        for service in services_to_render:

            data = service_summary[
                service
            ]

            percent = cls._pass_percent(
                data
            )

            if (
                registry["valid"]
                and service in api_counts
            ):

                api_count_display = (
                    api_counts[service]
                )

            else:

                api_count_display = "N/A"

            html += f"""
            <tr>

                <td>
                    {escape(service)}
                </td>

                <td>
                    {api_count_display}
                </td>

                <td>
                    {data["total"]}
                </td>

                <td>
                    {data["passed"]}
                </td>

                <td>
                    {data["failed"]}
                </td>

                <td>
                    {data["skipped"]}
                </td>

                <td>
                    {data["other"]}
                </td>

                <td>
                    {percent}
                </td>

            </tr>
            """

        # ---------------------------------------------------------------------
        # TOTAL ROW
        # ---------------------------------------------------------------------

        total_api_display = (
            str(total_api_count)
            if registry["valid"]
            else "N/A"
        )

        html += f"""
            <tr>

                <td>
                    <b>Total</b>
                </td>

                <td>
                    <b>{total_api_display}</b>
                </td>

                <td>
                    <b>{total_tests}</b>
                </td>

                <td>
                    <b>{total_passed}</b>
                </td>

                <td>
                    <b>{total_failed}</b>
                </td>

                <td>
                    <b>{total_skipped}</b>
                </td>

                <td>
                    <b>{total_other}</b>
                </td>

                <td>
                    <b>{total_pass_percent}</b>
                </td>

            </tr>

        </table>
        """

        # ---------------------------------------------------------------------
        # PER-SERVICE TEST FILE DETAILS
        # ---------------------------------------------------------------------

        for service in services_to_render:

            data = service_summary[
                service
            ]

            html += (
                f"<h2>{escape(service)}</h2>"
            )

            if service == "Unmapped":

                html += """
                <div class="note invalid">

                    These tests could not be mapped
                    to a service discovered from the
                    canonical operation registry,
                    or to Auth.

                    Review their pytest folder
                    classification.

                </div>
                """

            if data["total"] == 0:

                html += """
                <div
                    class="
                        note
                        success
                        zero-execution
                    "
                >

                    No tests for this service were
                    executed in the current pytest
                    command.

                    The API Count above still comes
                    from the complete canonical
                    operation registry.

                </div>
                """

            html += """
            <table>

                <tr>

                    <th>
                        Test File
                    </th>

                    <th>
                        Total Testcases
                    </th>

                    <th>
                        Passed
                    </th>

                    <th>
                        Failed
                    </th>

                    <th>
                        Skipped
                    </th>

                    <th>
                        Other Outcome
                    </th>

                    <th>
                        Pass %
                    </th>

                </tr>
            """

            rows = [
                (
                    (svc, test_file),
                    row_data,
                )
                for (
                    svc,
                    test_file,
                ), row_data
                in test_file_summary.items()
                if svc == service
            ]

            if rows:

                for (
                    svc,
                    test_file,
                ), row_data in sorted(
                    rows,
                    key=lambda item:
                    item[0][1].lower(),
                ):

                    percent = (
                        cls._pass_percent(
                            row_data
                        )
                    )

                    html += f"""
                    <tr>

                        <td>
                            {escape(test_file)}
                        </td>

                        <td>
                            {row_data["total"]}
                        </td>

                        <td>
                            {row_data["passed"]}
                        </td>

                        <td>
                            {row_data["failed"]}
                        </td>

                        <td>
                            {row_data["skipped"]}
                        </td>

                        <td>
                            {row_data["other"]}
                        </td>

                        <td>
                            {percent}
                        </td>

                    </tr>
                    """

            else:

                html += """
                <tr>

                    <td colspan="7">

                        No test files executed for
                        this service in the current
                        pytest run.

                    </td>

                </tr>
                """

            html += """
            </table>
            """

        # ---------------------------------------------------------------------
        # HTML END
        # ---------------------------------------------------------------------

        html += """
        </body>
        </html>
        """

        output_path.write_text(
            html,
            encoding="utf-8",
        )
