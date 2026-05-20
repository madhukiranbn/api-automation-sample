"""
Pytest configuration and shared fixtures.
"""

import time
from typing import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from utils.logger import get_logger

logger = get_logger(__name__)

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Log separator after every test execution."""

    outcome = yield
    report = outcome.get_result()

    if report.when == "call":
        logger.info(
            "=" * 90
        )

        logger.info(
            f"TEST EXECUTED: {item.name} | RESULT: {report.outcome.upper()}"
        )

        logger.info(
            "=" * 90
        )

        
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


@pytest.fixture(autouse=True)
def log_test_info(request):
    """Log test start and completion."""
    test_name = request.node.name

    logger.info(f"[TEST START] {test_name}")

    start_time = time.time()

    def log_completion():
        duration = time.time() - start_time

        if hasattr(request.node, "rep_call"):
            outcome = "PASSED" if request.node.rep_call.passed else "FAILED"
        else:
            outcome = "COMPLETED"

        logger.log_test_result(test_name, outcome, duration)

    request.addfinalizer(log_completion)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture test result."""
    outcome = yield
    report = outcome.get_result()

    setattr(item, f"rep_{report.when}", report)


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