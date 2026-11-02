"""
Pytest configuration and shared fixtures.

Responsibilities:
  - Initialize and finalize test-session reporting.
  - Capture pytest execution results.
  - Forward execution data to CustomHTMLReport and CoverageMetricsReport.
  - Detect execution type (smoke / regression / custom).
  - Provide shared API-client and framework fixtures.
  - Extract optional endpoint attribution from @pytest.mark.endpoint.

Endpoint attribution example:

    Register in pytest.ini:

        markers =
            endpoint(value): Endpoint under test,
                             e.g. POST /api/orders

    Then:

        @pytest.mark.endpoint("POST /api/orders")
        class TestCreateOrderAPI:
            ...

CoverageMetricsReport receives this endpoint value automatically.
"""

# import os
import time
from datetime import datetime
from pathlib import Path
from typing import Generator

import pytest


from config.settings import config
from services.api_client import APIClient
from utils.coverage_metrics_report import CoverageMetricsReport
from utils.custom_html_report import CustomHTMLReport
from utils.logger import get_logger


logger = get_logger(__name__)



# # ============================================================
# # OWASP ZAP Security Testing Configuration
# # ============================================================

# USE_ZAP = os.getenv("USE_ZAP", "false").lower() == "true"

# ZAP_ADDRESS = os.getenv(
#     "ZAP_ADDRESS",
#     "http://127.0.0.1:8081"
# )

# ZAP_CA_BUNDLE = os.getenv("ZAP_CA_BUNDLE")


def configure_zap_proxy(client: APIClient) -> APIClient:
    """
    Configure OWASP ZAP proxy for API security testing.

    ZAP remains disabled for normal automation executions.
    """

    if not USE_ZAP:
        return client

    if str(config.environment).lower() in ("prod", "production"):
        pytest.fail(
            "OWASP ZAP execution is blocked in production."
        )

    if not ZAP_CA_BUNDLE:
        pytest.fail(
            "ZAP_CA_BUNDLE is required when USE_ZAP=true."
        )

    ca_path = Path(ZAP_CA_BUNDLE)

    if not ca_path.is_file():
        pytest.fail(
            f"ZAP CA certificate not found: {ca_path}"
        )

    session = getattr(client, "session", None)

    if session is None:
        pytest.fail(
            "APIClient does not expose a session attribute. "
            "Review services/api_client.py."
        )

    session.proxies.update({
        "http": ZAP_ADDRESS,
        "https": ZAP_ADDRESS,
    })

    session.verify = str(ca_path)

    session.trust_env = False

    logger.info(
        "OWASP ZAP proxy enabled for API security testing"
    )

    return client

# ============================================================
# Session Setup
# ============================================================

@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Log test-suite start and completion."""

    logger.info("=" * 60)
    logger.info(
        "Starting PickPro 2.0 API Automation Test Suite"
    )
    logger.info(
        f"Environment: {config.environment}"
    )
    logger.info("=" * 60)

    yield

    logger.info("=" * 60)
    logger.info(
        "PickPro 2.0 API Automation Test Suite Completed"
    )
    logger.info("=" * 60)


def pytest_sessionstart(session) -> None:
    """Initialize reporting state for a new pytest session."""

    CustomHTMLReport.reset()

    CoverageMetricsReport.set_session_start()


# ============================================================
# Test Result Collection
# ============================================================

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Capture pytest results and forward them to reporting components.

    Endpoint attribution:
        @pytest.mark.endpoint("METHOD /path")

    If no endpoint marker exists, CoverageMetricsReport may use its
    existing fallback attribution logic.
    """

    outcome = yield
    report = outcome.get_result()

    setattr(
        item,
        f"rep_{report.when}",
        report,
    )

    if report.when != "call":
        return

    # --------------------------------------------------------
    # Custom HTML execution report
    #
    # Extract wasxfail so the report can distinguish
    # xfail (expected failures) and xpass (unexpected passes)
    # from ordinary skipped/passed outcomes.
    #
    # pytest sets report.wasxfail on xfail/xpass testcases:
    #   xfail  -> outcome="skipped", wasxfail starts with "xfail"
    #   xpass  -> outcome="passed",  wasxfail starts with "xpass"
    # --------------------------------------------------------

    wasxfail_value = getattr(report, "wasxfail", "") or ""

    CustomHTMLReport.add_result(
        nodeid=report.nodeid,
        outcome=report.outcome,
        wasxfail=wasxfail_value,
    )

    # --------------------------------------------------------
    # Collect marker names
    # --------------------------------------------------------

    marker_names = [
        marker.name
        for marker in item.iter_markers()
    ]

    # --------------------------------------------------------
    # Extract endpoint marker
    # --------------------------------------------------------

    endpoint_value = ""

    endpoint_marker = item.get_closest_marker(
        "endpoint"
    )

    if (
        endpoint_marker
        and endpoint_marker.args
    ):
        endpoint_value = str(
            endpoint_marker.args[0]
        )

    # --------------------------------------------------------
    # Coverage metrics
    # --------------------------------------------------------

    CoverageMetricsReport.add_result(
        nodeid=report.nodeid,
        outcome=report.outcome,
        wasxfail=wasxfail_value,
        markers=marker_names,
        endpoint=endpoint_value,
    )

    logger.info("=" * 90)
    logger.info(
        f"TEST EXECUTED: {item.name} | RESULT: {report.outcome.upper()}"
    )
    logger.info("=" * 90)


# ============================================================
# Execution Type Detection
# ============================================================

def detect_execution_type(session) -> str:
    """
    Detect execution type from pytest CLI arguments.

    Returns:
        smoke
            - when -m smoke is used

        regression
            - when -m api or -m regression is used
            - when the complete tests/ directory is executed
            - when one or more application service suites are executed

        custom
            - individual files/tests or other targeted executions
    """

    marker_expr = (
        getattr(
            session.config.option,
            "markexpr",
            "",
        )
        or ""
    ).lower()

    if "smoke" in marker_expr:
        return "smoke"

    if (
        "api" in marker_expr
        or "regression" in marker_expr
    ):
        return "regression"

    args = [
        str(arg)
        for arg in session.config.args
    ]

    args_str = (
        " ".join(args)
        .lower()
        .replace("\\", "/")
    )

    # Application service suites included in API coverage.
    service_folders = (
        "order_service",
        "settings_service",
        "bulkpro_service",
        "inventory_service",
        "event_service",
        "employee_service",
        "tenant_service",
    )

    has_service_suite = any(
        service in args_str
        for service in service_folders
    )

    # Detect complete tests/ execution while excluding targeted
    # files, individual service folders and auth-only execution.
    normalized_args = [
        arg.lower().replace("\\", "/").rstrip("/")
        for arg in args
    ]

    has_full_tests = any(
        arg == "tests"
        or arg.endswith("/tests")
        for arg in normalized_args
    )

    if (
        has_full_tests
        or has_service_suite
        or not args
    ):
        return "regression"

    return "custom"


# ============================================================
# Session Finish / Report Generation
# ============================================================

def pytest_sessionfinish(
    session,
    exitstatus,
) -> None:
    """
    Generate execution and coverage reports.

    Report naming:

        smoke
            pickpro_smoke_execution_report_*
            pickpro_smoke_automation_metrics_*

        regression
            pickpro_regression_execution_report_*
            pickpro_regression_automation_metrics_*

        custom
            pickpro_custom_execution_report_*
            pickpro_custom_automation_metrics_*
    """

    CoverageMetricsReport.set_session_end()

    timestamp = datetime.now().strftime(
        "%Y_%m_%d_%H%M%S"
    )

    exec_type = detect_execution_type(
        session
    )

    report_dir = Path("reports")
    report_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    # --------------------------------------------------------
    # Custom HTML execution report
    # --------------------------------------------------------

    custom_report_path = (
        report_dir
        / (
            f"pickpro_{exec_type}_"
            f"execution_report_{timestamp}.html"
        )
    )

    CustomHTMLReport.generate(
        output_path=str(
            custom_report_path
        )
    )

    # --------------------------------------------------------
    # Coverage metrics dashboard
    # --------------------------------------------------------

    coverage_report_path = (
        report_dir
        / (
            f"pickpro_{exec_type}_"
            f"automation_metrics_{timestamp}.html"
        )
    )

    CoverageMetricsReport.generate(
        output_path=str(
            coverage_report_path
        ),
        exec_type=exec_type,
    )

    logger.info(
        f"[{exec_type.upper()}] Execution report  : {custom_report_path}"
    )

    logger.info(
        f"[{exec_type.upper()}] Coverage dashboard: {coverage_report_path}"
    )


# ============================================================
# Per-Test Logging
# ============================================================

@pytest.fixture(autouse=True)
def log_test_info(request):
    """Log test start, result and execution duration."""

    test_name = request.node.name
    start_time = time.time()

    logger.info(
        f"[TEST START] {test_name}"
    )

    def log_completion():
        duration = (
            time.time() - start_time
        )

        report = getattr(
            request.node,
            "rep_call",
            None,
        )

        if report is None:
            result = "COMPLETED"

        elif report.skipped:
            result = "SKIPPED"

        elif report.passed:
            result = "PASSED"

        elif report.failed:
            result = "FAILED"

        else:
            result = report.outcome.upper()

        logger.log_test_result(
            test_name,
            result,
            duration,
        )

    request.addfinalizer(
        log_completion
    )


# ============================================================
# Shared API Client Fixtures
# ============================================================

@pytest.fixture(scope="session")
def api_client_session() -> Generator[
    APIClient,
    None,
    None,
]:
    """Create session-level API client."""

    client = APIClient()

    try:
        yield client
    finally:
        client.close()


@pytest.fixture(scope="function")
def api_client_function() -> Generator[
    APIClient,
    None,
    None,
]:
    """Create function-level API client."""

    client = APIClient()

    try:
        yield client
    finally:
        client.close()


@pytest.fixture(scope="function")
def authenticated_client(
    api_client_function,
) -> APIClient:
    """
    Create API client using an optional preconfigured static token/API key.

    Most PickPro service suites use AuthService or
    CoreServiceAuthService for dynamic token generation.
    """

    client = api_client_function

    if config.auth_token:
        client.set_auth_token(
            config.auth_token
        )

    elif config.api_key:
        client.set_api_key(
            config.api_key
        )

    return client


# ============================================================
# Configuration Fixtures
# ============================================================

@pytest.fixture
def base_url() -> str:
    """Return configured default base URL."""

    return config.base_url


@pytest.fixture
def request_timeout() -> int:
    """Return request timeout."""

    return config.request_timeout


@pytest.fixture
def common_headers() -> dict:
    """Return common request headers."""

    return config.get_headers()


# ============================================================
# Performance Fixtures
# ============================================================

@pytest.fixture
def performance_threshold_standard() -> float:
    """Return standard response-time threshold."""

    return config.response_time_standard


@pytest.fixture
def performance_threshold() -> float:
    """Backward-compatible standard performance threshold."""

    return config.response_time_standard


@pytest.fixture
def performance_threshold_fast() -> float:
    """Return fast response-time threshold."""

    return config.response_time_fast


@pytest.fixture
def performance_threshold_slow() -> float:
    """Return slow response-time threshold."""

    return config.response_time_slow


# ============================================================
# Status-Code Fixtures
#
# These fixtures provide data only. Individual API tests must
# still assert the exact status code defined by the API contract.
# ============================================================

@pytest.fixture(
    params=[
        200,
        201,
        204,
    ]
)
def success_status_codes(request):
    """Return common successful HTTP status codes."""

    return request.param


@pytest.fixture(
    params=[
        400,
        401,
        403,
        404,
        500,
    ]
)
def error_status_codes(request):
    """Return common error HTTP status codes."""

    return request.param


# ============================================================
# Environment Safety
# ============================================================

@pytest.fixture
def skip_if_prod():
    """Skip destructive/unsafe tests in production."""

    if config.environment == "prod":
        pytest.skip(
            "Skipping test in production environment"
        )


@pytest.fixture
def require_static_auth():
    """
    Skip when a test explicitly requires a preconfigured
    static AUTH_TOKEN or API_KEY.

    Dynamic AuthService/CoreServiceAuthService tests should not
    use this fixture.
    """

    if not (
        config.auth_token
        or config.api_key
    ):
        pytest.skip(
            "Test requires a static AUTH_TOKEN or API_KEY"
        )