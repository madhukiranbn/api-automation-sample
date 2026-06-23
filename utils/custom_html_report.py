from collections import defaultdict
from pathlib import Path


class CustomHTMLReport:
    results = []

    @classmethod
    def add_result(cls, nodeid, outcome):
        service = "Other"
        endpoint = "Unknown"

        if "order_service" in nodeid:
            service = "Order Service"
        elif "settings_service" in nodeid:
            service = "Setting Service"

        endpoint = nodeid.split("::")[0].replace("tests/", "")

        cls.results.append(
            {
                "service": service,
                "endpoint": endpoint,
                "testcase": nodeid,
                "status": outcome,
            }
        )

    @classmethod
    def generate(cls, output_path="reports/custom_summary_report.html"):
        Path("reports").mkdir(exist_ok=True)

        service_summary = defaultdict(lambda: {"total": 0, "passed": 0, "failed": 0})
        endpoint_summary = defaultdict(lambda: {"total": 0, "passed": 0, "failed": 0})

        for result in cls.results:
            service = result["service"]
            endpoint = result["endpoint"]
            status = result["status"]

            service_summary[service]["total"] += 1
            endpoint_summary[(service, endpoint)]["total"] += 1

            if status == "passed":
                service_summary[service]["passed"] += 1
                endpoint_summary[(service, endpoint)]["passed"] += 1
            elif status == "failed":
                service_summary[service]["failed"] += 1
                endpoint_summary[(service, endpoint)]["failed"] += 1

        total = sum(v["total"] for v in service_summary.values())
        passed = sum(v["passed"] for v in service_summary.values())
        failed = sum(v["failed"] for v in service_summary.values())
        pass_percent = round((passed / total) * 100, 2) if total else 0

        html = """
        <html>
        <head>
            <title>API Automation Summary Report</title>
            <style>
                body { font-family: Arial; margin: 20px; }
                table { border-collapse: collapse; margin-bottom: 30px; width: 80%; }
                th { background-color: blue; color: white; padding: 8px; border: 1px solid black; }
                td { padding: 8px; border: 1px solid black; }
                h2 { margin-top: 40px; }
                .passed { color: green; font-weight: bold; }
                .failed { color: red; font-weight: bold; }
            </style>
        </head>
        <body>
        <h1>API Automation Execution Summary</h1>

        <table>
            <tr>
                <th>Service</th>
                <th>API Count</th>
                <th>Total Testcases</th>
                <th>Passed</th>
                <th>Failed</th>
                <th>Pass %</th>
            </tr>
        """

        for service, data in service_summary.items():
            percent = round((data["passed"] / data["total"]) * 100, 2)
            api_count = len(
                [key for key in endpoint_summary.keys() if key[0] == service]
            )

            html += f"""
            <tr>
                <td>{service}</td>
                <td>{api_count}</td>
                <td>{data["total"]}</td>
                <td>{data["passed"]}</td>
                <td>{data["failed"]}</td>
                <td>{percent}</td>
            </tr>
            """

        html += f"""
            <tr>
                <td><b>Total</b></td>
                <td><b>{len(endpoint_summary)}</b></td>
                <td><b>{total}</b></td>
                <td><b>{passed}</b></td>
                <td><b>{failed}</b></td>
                <td><b>{pass_percent}</b></td>
            </tr>
        </table>
        """

        for service in service_summary.keys():
            html += f"<h2>{service}</h2>"
            html += """
            <table>
                <tr>
                    <th>API Endpoint</th>
                    <th>Total Testcases</th>
                    <th>Passed</th>
                    <th>Failed</th>
                    <th>Pass %</th>
                </tr>
            """

            for (svc, endpoint), data in endpoint_summary.items():
                if svc == service:
                    percent = round((data["passed"] / data["total"]) * 100, 2)
                    html += f"""
                    <tr>
                        <td>{endpoint}</td>
                        <td>{data["total"]}</td>
                        <td>{data["passed"]}</td>
                        <td>{data["failed"]}</td>
                        <td>{percent}</td>
                    </tr>
                    """

            html += "</table>"

        html += """
        </body>
        </html>
        """

        Path(output_path).write_text(html, encoding="utf-8")
