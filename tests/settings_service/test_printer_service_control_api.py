"""
Settings Service — Printer Service Control API tests.

Swagger KEYs covered:
  1. settings|POST|/api/settings/printers/service/start
  2. settings|POST|/api/settings/printers/service/stop
  3. settings|POST|/api/settings/printers/service/restart

Backend evidence (PrinterService.cs — confirmed 2026-08-26):
  StartServiceAsync()   → Task.FromResult(true)   # STUB — no real Windows service interaction
  StopServiceAsync()    → Task.FromResult(true)   # STUB — no real Windows service interaction
  RestartServiceAsync() → Task.FromResult(true)   # STUB — no real Windows service interaction

Controller response (PrinterController.cs):
  POST service/start   → ApiResponse<bool>.Ok(true, "Print service start requested.")
  POST service/stop    → ApiResponse<bool>.Ok(true, "Print service stop requested.")
  POST service/restart → ApiResponse<bool>.Ok(true, "Print service restart requested.")

Authentication: [Authorize] on class — Bearer token required.

SAFETY ANALYSIS:
  The service methods are stubs. They do NOT interact with any Windows background service.
  Calling start/stop/restart in QA has NO side effect on the actual print service or
  on other tests. The original BLOCKED reason (MANUAL_SAFETY_REVIEW_REQUIRED) is
  no longer valid — the implementation is a no-op stub that always returns true.

Developer xUnit: NO_DEVELOPER_TEST_FOUND for start/stop/restart specific scenarios.
  Derived from: PrinterService.cs stub implementation + PrinterController.cs response contract.
"""
import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.printers_test_data import PrintersTestData as TD


# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="function")
def settings_client():
    """Authenticated Settings Service client."""
    auth = AuthService(config.base_url_frontend_qa)
    token = auth.generate_token()
    client = APIClient(base_url=config.base_url_settings_qa)
    client.set_auth_token(token)
    yield client
    client.close()


# ===========================================================================
# Class 1 — Printer Service Start
# ===========================================================================

@pytest.mark.api
@pytest.mark.post
@pytest.mark.smoke
@pytest.mark.positive
@pytest.mark.validation
@pytest.mark.service("Settings")
@pytest.mark.endpoint("POST /api/settings/printers/service/start")
class TestPrinterServiceStartAPI:
    """
    Tests for POST /api/settings/printers/service/start.

    Backend: PrinterService.StartServiceAsync() is a stub → Task.FromResult(true).
    No real Windows service is started. Safe to call in any environment.
    Controller returns: ApiResponse<bool>.Ok(true, "Print service start requested.")
    """

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_printer_service_start_returns_200(self, settings_client):
        """H — POST /service/start returns HTTP 200."""
        resp = settings_client.post(TD.ENDPOINT_PRINTER_SERVICE_START)
        assert resp.status_code == TD.STATUS_OK, (
            f"Expected 200, got {resp.status_code}: {resp.text[:200]}"
        )

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_printer_service_start_success_is_true(self, settings_client):
        """S — Response has success=True."""
        resp = settings_client.post(TD.ENDPOINT_PRINTER_SERVICE_START)
        assert resp.status_code == TD.STATUS_OK
        json_data = resp.json()
        assert json_data.get("success") is True

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_printer_service_start_data_is_true(self, settings_client):
        """S — Response data=True (stub always returns true)."""
        resp = settings_client.post(TD.ENDPOINT_PRINTER_SERVICE_START)
        assert resp.status_code == TD.STATUS_OK
        json_data = resp.json()
        assert json_data.get("data") is True

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_printer_service_start_message_is_start_requested(self, settings_client):
        """S — Response message contains start request confirmation."""
        resp = settings_client.post(TD.ENDPOINT_PRINTER_SERVICE_START)
        assert resp.status_code == TD.STATUS_OK
        json_data = resp.json()
        message = json_data.get("message", "")
        assert message is not None
        assert "start" in message.lower() or "service" in message.lower(), (
            f"Expected start-related message, got: {message!r}"
        )

    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.security
    def test_printer_service_start_without_auth_returns_401(self):
        """A — [Authorize] on controller: request without token returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            resp = client.post(TD.ENDPOINT_PRINTER_SERVICE_START)
            assert resp.status_code in [TD.STATUS_UNAUTHORIZED, TD.STATUS_FORBIDDEN], (
                f"Expected 401 or 403, got {resp.status_code}"
            )
        finally:
            client.close()


# ===========================================================================
# Class 2 — Printer Service Stop
# ===========================================================================

@pytest.mark.api
@pytest.mark.post
@pytest.mark.smoke
@pytest.mark.positive
@pytest.mark.validation
@pytest.mark.service("Settings")
@pytest.mark.endpoint("POST /api/settings/printers/service/stop")
class TestPrinterServiceStopAPI:
    """
    Tests for POST /api/settings/printers/service/stop.

    Backend: PrinterService.StopServiceAsync() is a stub → Task.FromResult(true).
    No real Windows service is stopped. Safe to call in any environment.
    Controller returns: ApiResponse<bool>.Ok(true, "Print service stop requested.")
    """

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_printer_service_stop_returns_200(self, settings_client):
        """H — POST /service/stop returns HTTP 200."""
        resp = settings_client.post(TD.ENDPOINT_PRINTER_SERVICE_STOP)
        assert resp.status_code == TD.STATUS_OK, (
            f"Expected 200, got {resp.status_code}: {resp.text[:200]}"
        )

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_printer_service_stop_success_is_true(self, settings_client):
        """S — Response has success=True."""
        resp = settings_client.post(TD.ENDPOINT_PRINTER_SERVICE_STOP)
        assert resp.status_code == TD.STATUS_OK
        json_data = resp.json()
        assert json_data.get("success") is True

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_printer_service_stop_data_is_true(self, settings_client):
        """S — Response data=True (stub always returns true)."""
        resp = settings_client.post(TD.ENDPOINT_PRINTER_SERVICE_STOP)
        assert resp.status_code == TD.STATUS_OK
        json_data = resp.json()
        assert json_data.get("data") is True

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_printer_service_stop_message_is_stop_requested(self, settings_client):
        """S — Response message contains stop request confirmation."""
        resp = settings_client.post(TD.ENDPOINT_PRINTER_SERVICE_STOP)
        assert resp.status_code == TD.STATUS_OK
        json_data = resp.json()
        message = json_data.get("message", "")
        assert message is not None
        assert "stop" in message.lower() or "service" in message.lower(), (
            f"Expected stop-related message, got: {message!r}"
        )

    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.security
    def test_printer_service_stop_without_auth_returns_401(self):
        """A — [Authorize] on controller: request without token returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            resp = client.post(TD.ENDPOINT_PRINTER_SERVICE_STOP)
            assert resp.status_code in [TD.STATUS_UNAUTHORIZED, TD.STATUS_FORBIDDEN], (
                f"Expected 401 or 403, got {resp.status_code}"
            )
        finally:
            client.close()


# ===========================================================================
# Class 3 — Printer Service Restart
# ===========================================================================

@pytest.mark.api
@pytest.mark.post
@pytest.mark.smoke
@pytest.mark.positive
@pytest.mark.validation
@pytest.mark.service("Settings")
@pytest.mark.endpoint("POST /api/settings/printers/service/restart")
class TestPrinterServiceRestartAPI:
    """
    Tests for POST /api/settings/printers/service/restart.

    Backend: PrinterService.RestartServiceAsync() is a stub → Task.FromResult(true).
    No real Windows service is restarted. Safe to call in any environment.
    Controller returns: ApiResponse<bool>.Ok(true, "Print service restart requested.")
    """

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_printer_service_restart_returns_200(self, settings_client):
        """H — POST /service/restart returns HTTP 200."""
        resp = settings_client.post(TD.ENDPOINT_PRINTER_SERVICE_RESTART)
        assert resp.status_code == TD.STATUS_OK, (
            f"Expected 200, got {resp.status_code}: {resp.text[:200]}"
        )

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_printer_service_restart_success_is_true(self, settings_client):
        """S — Response has success=True."""
        resp = settings_client.post(TD.ENDPOINT_PRINTER_SERVICE_RESTART)
        assert resp.status_code == TD.STATUS_OK
        json_data = resp.json()
        assert json_data.get("success") is True

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_printer_service_restart_data_is_true(self, settings_client):
        """S — Response data=True (stub always returns true)."""
        resp = settings_client.post(TD.ENDPOINT_PRINTER_SERVICE_RESTART)
        assert resp.status_code == TD.STATUS_OK
        json_data = resp.json()
        assert json_data.get("data") is True

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_printer_service_restart_message_is_restart_requested(self, settings_client):
        """S — Response message contains restart request confirmation."""
        resp = settings_client.post(TD.ENDPOINT_PRINTER_SERVICE_RESTART)
        assert resp.status_code == TD.STATUS_OK
        json_data = resp.json()
        message = json_data.get("message", "")
        assert message is not None
        assert "restart" in message.lower() or "service" in message.lower(), (
            f"Expected restart-related message, got: {message!r}"
        )

    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.security
    def test_printer_service_restart_without_auth_returns_401(self):
        """A — [Authorize] on controller: request without token returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            resp = client.post(TD.ENDPOINT_PRINTER_SERVICE_RESTART)
            assert resp.status_code in [TD.STATUS_UNAUTHORIZED, TD.STATUS_FORBIDDEN], (
                f"Expected 401 or 403, got {resp.status_code}"
            )
        finally:
            client.close()
