#!/usr/bin/env python3
"""Publish a Markdown test summary to GITHUB_STEP_SUMMARY.

Reads a JUnit XML file produced by pytest and renders a compact, readable
summary (totals, pass/fail/skip counts, duration) on the GitHub Actions run
page. Designed to be invoked from the API Tests workflow with the following
environment variables:

    SUITE_NAME      - Human-readable suite label, e.g. "Smoke Tests".
    JUNIT_XML       - Path to the JUnit XML produced by pytest.
    HTML_REPORT     - Path to the pytest-html report (referenced in summary).
    ARTIFACT_NAME   - Name of the uploaded artifact containing the reports.
    ARTIFACT_URL    - (Optional) Direct URL to the uploaded artifact (output
                      of the actions/upload-artifact@v4 step). Preferred
                      target when present.
    RUN_URL         - (Optional) Direct URL to the workflow run; used as a
                      fallback when ARTIFACT_URL is unavailable.

The script never raises on missing/unparsable input — it produces a clear
warning section instead so the workflow keeps reporting useful information
even when a test step crashed early.
"""
from __future__ import annotations

import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional


def _parse_junit(path: Path) -> Optional[dict]:
    """Parse a JUnit XML file and return aggregated counters.

    Returns None if the file is missing or cannot be parsed. Handles both
    ``<testsuites>`` and single ``<testsuite>`` document roots.
    """
    if not path.exists():
        return None
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        return None

    suites = root.findall("testsuite") if root.tag == "testsuites" else [root]
    total = failures = errors = skipped = 0
    duration = 0.0
    for suite in suites:
        # Defensive int/float parsing — JUnit producers occasionally emit
        # missing or malformed attributes.
        total += int(suite.attrib.get("tests", 0) or 0)
        failures += int(suite.attrib.get("failures", 0) or 0)
        errors += int(suite.attrib.get("errors", 0) or 0)
        skipped += int(suite.attrib.get("skipped", 0) or 0)
        try:
            duration += float(suite.attrib.get("time", 0) or 0)
        except ValueError:
            pass

    passed = max(total - failures - errors - skipped, 0)
    return {
        "total": total,
        "passed": passed,
        "failed": failures + errors,
        "skipped": skipped,
        "duration": duration,
    }


def _list_custom_reports(reports_dir: Path) -> list[str]:
    """Return the basenames of any auto-generated custom summary HTMLs.

    The repo's ``conftest.py`` writes several timestamped HTML reports on
    session finish:
      - ``custom_summary_report_<timestamp>.html``       — per-run HTML summary
      - ``pickpro_smoke_automation_metrics_<ts>.html``   — smoke metrics dashboard
      - ``pickpro_regression_automation_metrics_<ts>.html`` — regression metrics dashboard

    Surfacing the actual filenames in the summary makes it obvious to reviewers
    what's bundled inside the downloaded artifact.
    """
    if not reports_dir.is_dir():
        return []
    patterns = [
        "custom_summary_report_*.html",
        "pickpro_smoke_automation_metrics_*.html",
        "pickpro_regression_automation_metrics_*.html",
    ]
    found: list[str] = []
    for pattern in patterns:
        found.extend(p.name for p in reports_dir.glob(pattern))
    return sorted(found)


def _render(
    suite_name: str,
    html_report: str,
    artifact_name: str,
    artifact_url: str,
    run_url: str,
    custom_reports: list[str],
    data: Optional[dict],
) -> str:
    """Render the Markdown section for one test suite."""
    lines = [f"## :test_tube: {suite_name}", ""]

    if data is None:
        lines.append(
            "> :warning: No JUnit results file was produced. The test step "
            "likely failed before pytest could write its report."
        )
        lines.append("")
        return "\n".join(lines)

    overall_passed = data["failed"] == 0 and data["total"] > 0
    status_icon = ":white_check_mark:" if overall_passed else ":x:"
    overall = "PASSED" if overall_passed else "FAILED"

    pass_rate = (data["passed"] / data["total"] * 100.0) if data["total"] else 0.0

    lines.extend(
        [
            f"**Status:** {status_icon} {overall}",
            "",
            "| Metric    | Value |",
            "| ---       | ---:  |",
            f"| Total     | {data['total']} |",
            f"| Passed    | {data['passed']} |",
            f"| Failed    | {data['failed']} |",
            f"| Skipped   | {data['skipped']} |",
            f"| Pass Rate | {pass_rate:.1f}% |",
            f"| Duration  | {data['duration']:.2f}s |",
            "",
        ]
    )

    # Artifact / report links — prefer the per-artifact direct URL when
    # available; otherwise deep-link to the run page's Artifacts section.
    lines.append("### :package: Reports")
    lines.append("")
    if artifact_url:
        lines.append(
            f"- **Artifact:** [`{artifact_name}`]({artifact_url}) "
            "(direct download)"
        )
    elif run_url:
        lines.append(
            f"- **Artifact:** [`{artifact_name}`]({run_url}#artifacts) "
            "(download from the workflow run page)"
        )
    else:
        lines.append(f"- **Artifact:** `{artifact_name}`")
    lines.append(f"- **Pytest HTML report:** `{Path(html_report).name}`")
    if custom_reports:
        bullet_list = ", ".join(f"`{name}`" for name in custom_reports)
        lines.append(f"- **Custom summary report(s):** {bullet_list}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    suite_name = os.environ.get("SUITE_NAME", "Test Suite")
    junit_xml = os.environ.get("JUNIT_XML", "")
    html_report = os.environ.get("HTML_REPORT", "")
    artifact_name = os.environ.get("ARTIFACT_NAME", "test-report")
    artifact_url = os.environ.get("ARTIFACT_URL", "")
    run_url = os.environ.get("RUN_URL", "")
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")

    data = _parse_junit(Path(junit_xml)) if junit_xml else None
    reports_dir = Path(html_report).parent if html_report else Path("reports")
    custom_reports = _list_custom_reports(reports_dir)

    section = _render(
        suite_name=suite_name,
        html_report=html_report,
        artifact_name=artifact_name,
        artifact_url=artifact_url,
        run_url=run_url,
        custom_reports=custom_reports,
        data=data,
    )

    # Always echo to the action log so the data is visible there too.
    print(section)

    if summary_path:
        try:
            with open(summary_path, "a", encoding="utf-8") as fh:
                fh.write(section)
        except OSError as exc:
            # Don't fail the build for a summary write failure — just log it.
            print(f"::warning::Could not write to GITHUB_STEP_SUMMARY: {exc}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
