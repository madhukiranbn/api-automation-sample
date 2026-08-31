"""
Pytest configuration and shared fixtures.

Changes in this version (Enterprise Dashboard upgrade):
  - pytest_sessionstart: records session start time for execution duration.
  - pytest_runtest_makereport: extracts endpoint marker (if present) and
    forwards it to CoverageMetricsReport.add_result().
  - pytest_sessionfinish: records session end time and forwards exec_type
    to CoverageMetricsReport.generate() so Section 1 shows it correctly.

How to add endpoint attribution to a test class (Section 4):
    Register the marker in pytest.ini first:
        endpoint: Endpoint under test (e.g. POST /api/orders)

    Then decorate the class:
        @pytest.mark.endpoint("POST /api/orders")
        class TestCreateOrderAPI:
            ...

    The marker value is automatically picked up here and forwarded to
    CoverageMetricsReport — no other changes needed.
"""

import time
from datetime import datetime
from pathlib import Path
from typing import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from utils.coverage_metrics_report import CoverageMetricsReport
# from utils.coverage_metrics_report_v2 import CoverageMetricsReport
# from utils.coverage_metrics_report_v2_1 import CoverageMetricsReport
from utils.custom_html_report import CustomHTMLReport
from utils.logger import get_logger


logger = get_logger(__name__)


@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Log test suite start and completion."""
    logger.info("=" * 60)
    logger.info("Starting PickPro 2.0 API Automation Test Suite")
    logger.info(f"Environment: {config.environment}")
    logger.info("=" * 60)

    yield

    logger.info("=" * 60)
    logger.info("PickPro 2.0 API Automation Test Suite Completed")
    logger.info("=" * 60)


def pytest_sessionstart(session) -> None:
    """
    Record session start time so the coverage metrics report can display
    the total execution duration in Section 1.
    """
    CoverageMetricsReport.set_session_start()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Capture test result, feed both CustomHTMLReport and CoverageMetricsReport,
    and log a separator after each test execution.

    Endpoint marker extraction:
        If a test (or its class) carries @pytest.mark.endpoint("METHOD /path"),
        the value is extracted here and passed to CoverageMetricsReport so that
        Section 4 (Endpoint Coverage) can group tests by endpoint precisely.
        Falls back to file-name-based derivation if the marker is absent.
    """
    outcome = yield
    report  = outcome.get_result()

    setattr(item, f"rep_{report.when}", report)

    if report.when == "call":
        # ── Existing custom HTML report (unchanged) ───────────────────
        CustomHTMLReport.add_result(
            nodeid=report.nodeid,
            outcome=report.outcome,
        )

        # ── Collect marker names as plain strings ─────────────────────
        marker_names: list = [
            marker.name
            for marker in item.iter_markers()
        ]

        # ── Extract endpoint marker value (if present) ────────────────
        # Supports: @pytest.mark.endpoint("POST /api/orders")
        endpoint_value: str = ""
        for marker in item.iter_markers():
            if marker.name == "endpoint" and marker.args:
                endpoint_value = str(marker.args[0])
                break

        # ── Coverage metrics report ───────────────────────────────────
        CoverageMetricsReport.add_result(
            nodeid=report.nodeid,
            outcome=report.outcome,
            markers=marker_names,
            endpoint=endpoint_value,
        )

        logger.info("=" * 90)
        logger.info(
            f"TEST EXECUTED: {item.name} | RESULT: {report.outcome.upper()}"
        )
        logger.info("=" * 90)


def detect_execution_type(session) -> str:
    """
    Detect the type of test execution based on pytest CLI options.

    Returns:
        "smoke"      — when -m smoke is used
        "regression" — when -m api or -m regression is used, or both
                       order_service and settings_service paths are selected,
                       or the full tests/ folder is targeted
        "custom"     — any other targeted execution (single file, etc.)
    """
    marker_expr       = getattr(session.config.option, "markexpr", "") or ""
    marker_expr_lower = marker_expr.lower()

    if "smoke" in marker_expr_lower:
        return "smoke"

    if "api" in marker_expr_lower or "regression" in marker_expr_lower:
        return "regression"

    args     = [str(a) for a in session.config.args]
    args_str = " ".join(args).lower().replace("\\", "/")

    has_order    = "order_service"    in args_str
    has_settings = "settings_service" in args_str
    has_bulkpro  = "bulkpro_service"  in args_str
    has_tests    = "tests" in args_str and not any(
        f in args_str
        for f in [".py", "order_service", "settings_service",
                  "bulkpro_service", "auth/"]
    )

    if (has_order and has_settings) or has_tests or not args:
        return "regression"

    if has_bulkpro:
        return "regression"

    return "custom"


def pytest_sessionfinish(session, exitstatus) -> None:
    """
    Generate both reports at the end of the test session.

    Report names are prefixed with the execution type:
      smoke      → pickpro_smoke_execution_report_*  / pickpro_smoke_automation_metrics_*
      regression → pickpro_regression_execution_report_* / pickpro_regression_automation_metrics_*
      custom     → pickpro_custom_execution_report_*  / pickpro_custom_automation_metrics_*

    Both reports are timestamped (YYYY_MM_DD_HHMMSS) and written to reports/.
    """
    # Record session end time BEFORE generating the report so duration is accurate
    CoverageMetricsReport.set_session_end()

    timestamp = datetime.now().strftime("%Y_%m_%d_%H%M%S")
    exec_type = detect_execution_type(session)

    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)

    # ── Custom HTML execution summary report ──────────────────────────
    custom_report_path = (
        report_dir / f"pickpro_{exec_type}_execution_report_{timestamp}.html"
    )
    CustomHTMLReport.generate(output_path=str(custom_report_path))

    # ── Enterprise coverage metrics dashboard ─────────────────────────
    coverage_report_path = (
        report_dir / f"pickpro_{exec_type}_automation_metrics_{timestamp}.html"
    )
    CoverageMetricsReport.generate(
        output_path=str(coverage_report_path),
        exec_type=exec_type,
    )

    logger.info(
        f"[{exec_type.upper()}] Execution report  : {custom_report_path}"
    )
    logger.info(
        f"[{exec_type.upper()}] Coverage dashboard: {coverage_report_path}"
    )


@pytest.fixture(autouse=True)
def log_test_info(request):
    """Log test start and completion."""
    test_name  = request.node.name
    start_time = time.time()

    logger.info(f"[TEST START] {test_name}")

    def log_completion():
        duration = time.time() - start_time

        if hasattr(request.node, "rep_call"):
            outcome = "PASSED" if request.node.rep_call.passed else "FAILED"
        else:
            outcome = "COMPLETED"

        logger.log_test_result(test_name, outcome, duration)

    request.addfinalizer(log_completion)


@pytest.fixture(scope="session")
def api_client_session() -> Generator[APIClient, None, None]:
    """Create session-level API client."""
    client = APIClient()

    yield client

    client.close()


@pytest.fixture(scope="function")
def api_client_function() -> Generator[APIClient, None, None]:
    """Create function-level API client."""
    client = APIClient()

    yield client

    client.close()


@pytest.fixture(scope="function")
def authenticated_client(
    api_client_function,
) -> APIClient:
    """Create authenticated API client."""
    client = api_client_function

    if config.auth_token:
        client.set_auth_token(config.auth_token)

    elif config.api_key:
        client.set_api_key(config.api_key)

    return client


@pytest.fixture
def base_url() -> str:
    """Return base URL."""
    return config.base_url


@pytest.fixture
def request_timeout() -> int:
    """Return request timeout."""
    return config.request_timeout


@pytest.fixture
def common_headers() -> dict:
    """Return common headers."""
    return config.get_headers()


@pytest.fixture
def performance_threshold_standard() -> float:
    """Return standard response time threshold."""
    return config.response_time_standard


@pytest.fixture
def performance_threshold() -> float:
    """Return standard response time threshold."""
    return config.response_time_standard


@pytest.fixture
def performance_threshold_fast() -> float:
    """Return fast response time threshold."""
    return config.response_time_fast


@pytest.fixture
def performance_threshold_slow() -> float:
    """Return slow response time threshold."""
    return config.response_time_slow


@pytest.fixture(params=[200, 201, 204])
def success_status_codes(request):
    """Return success status codes."""
    return request.param


@pytest.fixture(params=[400, 401, 403, 404, 500])
def error_status_codes(request):
    """Return error status codes."""
    return request.param


@pytest.fixture
def skip_if_prod():
    """Skip test in production environment."""
    if config.environment == "prod":
        pytest.skip("Skipping test in production environment")


@pytest.fixture
def require_auth():
    """Skip test if authentication is not configured."""
    if not (config.auth_token or config.api_key):
        pytest.skip("Test requires authentication credentials")
