from collections import defaultdict
from pathlib import Path


class CustomHTMLReport:
    """
    Custom execution summary grouped by framework service.

    IMPORTANT:
    - API Count is NOT derived from test-file count.
    - API Count is the canonical Swagger/OpenAPI operation count.
    - BulkPro is reported under Setting Service.
    - Auth tests are shown separately as framework/auth prerequisite tests and
      do not increase the 248 Swagger API denominator because there is no
      separate Auth Swagger catalog in the current 248-operation baseline.
    """

    results = []

    # Canonical Swagger/API counts for the current framework baseline.
    # Inventory 109 + Order 27 + Settings/BulkPro 112 = 248.
    SERVICE_API_COUNTS = {
        "Inventory Service": 109,
        "Order Service": 27,
        "Setting Service": 112,  # Settings (82) + BulkPro (30)
        "Auth Service": 0,       # prerequisite/framework tests; not in 248 Swagger denominator
    }

    SERVICE_ORDER = [
        "Inventory Service",
        "Order Service",
        "Setting Service",
        "Auth Service",
        "Unmapped",
    ]

    @classmethod
    def reset(cls):
        """Clear results before a new regression run."""
        cls.results = []

    @classmethod
    def _detect_service(cls, nodeid):
        """Map a pytest nodeid to the framework service."""
        normalized = str(nodeid).replace("\\", "/").lower()

        if "/inventory_service/" in normalized or normalized.startswith("tests/inventory_service/"):
            return "Inventory Service"

        if "/order_service/" in normalized or normalized.startswith("tests/order_service/"):
            return "Order Service"

        if (
            "/settings_service/" in normalized
            or normalized.startswith("tests/settings_service/")
            or "/bulkpro_service/" in normalized
            or normalized.startswith("tests/bulkpro_service/")
        ):
            return "Setting Service"

        if "/auth/" in normalized or normalized.startswith("tests/auth/"):
            return "Auth Service"

        # Avoid the vague "Other" bucket. If this appears, the path mapping
        # needs to be reviewed explicitly.
        return "Unmapped"

    @classmethod
    def add_result(cls, nodeid, outcome):
        service = cls._detect_service(nodeid)

        # This is a test-file identifier, NOT an API endpoint.
        test_file = str(nodeid).replace("\\", "/").split("::")[0]
        if test_file.startswith("tests/"):
            test_file = test_file[len("tests/"):]

        cls.results.append(
            {
                "service": service,
                "test_file": test_file,
                "testcase": nodeid,
                "status": str(outcome).lower(),
            }
        )

    @classmethod
    def generate(cls, output_path="reports/custom_summary_report.html"):
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        service_summary = defaultdict(
            lambda: {"total": 0, "passed": 0, "failed": 0, "skipped": 0, "other": 0}
        )
        test_file_summary = defaultdict(
            lambda: {"total": 0, "passed": 0, "failed": 0, "skipped": 0, "other": 0}
        )

        for result in cls.results:
            service = result["service"]
            test_file = result["test_file"]
            status = result["status"]

            service_summary[service]["total"] += 1
            test_file_summary[(service, test_file)]["total"] += 1

            if status == "passed":
                service_summary[service]["passed"] += 1
                test_file_summary[(service, test_file)]["passed"] += 1
            elif status == "failed":
                service_summary[service]["failed"] += 1
                test_file_summary[(service, test_file)]["failed"] += 1
            elif status == "skipped":
                service_summary[service]["skipped"] += 1
                test_file_summary[(service, test_file)]["skipped"] += 1
            else:
                service_summary[service]["other"] += 1
                test_file_summary[(service, test_file)]["other"] += 1

        total_tests = sum(v["total"] for v in service_summary.values())
        total_passed = sum(v["passed"] for v in service_summary.values())
        total_failed = sum(v["failed"] for v in service_summary.values())
        total_skipped = sum(v["skipped"] for v in service_summary.values())
        total_other = sum(v["other"] for v in service_summary.values())

        # Canonical current Swagger/API denominator.
        total_api_count = sum(
            cls.SERVICE_API_COUNTS.get(service, 0)
            for service in ("Inventory Service", "Order Service", "Setting Service")
        )

        total_pass_percent = round((total_passed / total_tests) * 100, 2) if total_tests else 0

        html = """
        <html>
        <head>
            <title>API Automation Summary Report</title>
            <style>
                body { font-family: Arial; margin: 20px; }
                table { border-collapse: collapse; margin-bottom: 30px; width: 95%; }
                th { background-color: blue; color: white; padding: 8px; border: 1px solid black; }
                td { padding: 8px; border: 1px solid black; }
                h2 { margin-top: 40px; }
                .note { margin: 10px 0 20px 0; padding: 10px; background: #f4f4f4; border-left: 4px solid #666; width: 92%; }
            </style>
        </head>
        <body>
        <h1>API Automation Execution Summary</h1>

        <div class="note">
            <b>API Count</b> is based on the current Swagger/API catalog baseline,
            not on the number of pytest files.<br/>
            Inventory = 109, Order = 27, Setting Service (Settings + BulkPro) = 112,
            Total = 248.<br/>
            Auth tests are shown separately as authentication/prerequisite automation
            and do not increase the 248 Swagger denominator.
        </div>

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

        services_to_render = [service for service in cls.SERVICE_ORDER if service in service_summary]
        for service in service_summary:
            if service not in services_to_render:
                services_to_render.append(service)

        for service in services_to_render:
            data = service_summary[service]
            percent = round((data["passed"] / data["total"]) * 100, 2) if data["total"] else 0

            if service in ("Auth Service", "Unmapped"):
                api_count_display = "N/A"
            else:
                api_count_display = cls.SERVICE_API_COUNTS.get(service, "N/A")

            html += f"""
            <tr>
                <td>{service}</td>
                <td>{api_count_display}</td>
                <td>{data['total']}</td>
                <td>{data['passed']}</td>
                <td>{data['failed']}</td>
                <td>{data['skipped']}</td>
                <td>{data['other']}</td>
                <td>{percent}</td>
            </tr>
            """

        html += f"""
            <tr>
                <td><b>Total</b></td>
                <td><b>{total_api_count}</b></td>
                <td><b>{total_tests}</b></td>
                <td><b>{total_passed}</b></td>
                <td><b>{total_failed}</b></td>
                <td><b>{total_skipped}</b></td>
                <td><b>{total_other}</b></td>
                <td><b>{total_pass_percent}</b></td>
            </tr>
        </table>
        """

        for service in services_to_render:
            html += f"<h2>{service}</h2>"

            if service == "Unmapped":
                html += """
                <div class="note">
                    These tests could not be mapped to Inventory, Order, Setting/BulkPro,
                    or Auth from their pytest nodeid. Review their folder/classification.
                </div>
                """

            html += """
            <table>
                <tr>
                    <th>Test File</th>
                    <th>Total Testcases</th>
                    <th>Passed</th>
                    <th>Failed</th>
                    <th>Skipped</th>
                    <th>Other Outcome</th>
                    <th>Pass %</th>
                </tr>
            """

            rows = [
                ((svc, test_file), data)
                for (svc, test_file), data in test_file_summary.items()
                if svc == service
            ]

            for (svc, test_file), data in sorted(rows, key=lambda item: item[0][1].lower()):
                percent = round((data["passed"] / data["total"]) * 100, 2) if data["total"] else 0
                html += f"""
                <tr>
                    <td>{test_file}</td>
                    <td>{data['total']}</td>
                    <td>{data['passed']}</td>
                    <td>{data['failed']}</td>
                    <td>{data['skipped']}</td>
                    <td>{data['other']}</td>
                    <td>{percent}</td>
                </tr>
                """

            html += "</table>"

        html += """
        </body>
        </html>
        """

        output_path.write_text(html, encoding="utf-8")
