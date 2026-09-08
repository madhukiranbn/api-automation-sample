"""
Test cases for GET Printer Service Status API.

Endpoint:
    GET /api/settings/printers/service/status

Base URL:
    config.base_url_settings_qa

Expected successful response:

{
    "success": true,
    "data": {
        "isRunning": false,
        "status": "Unknown"
    },
    "message": null,
    "errorCode": null
}
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.printers_test_data import (
    PrintersTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def printers_client() -> APIClient:
    """Create an authenticated Settings Service API client."""
    client = APIClient(
        base_url=config.base_url_settings_qa,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )

    token = auth_service.generate_token()
    client.set_auth_token(token)

    try:
        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.mark.endpoint(
    "GET /api/settings/printers/service/status"
)
@pytest.mark.service("Printers")
class TestGetPrinterServiceStatusAPI:
    """Tests for GET /api/settings/printers/service/status."""

    # ------------------------------------------------------------------ #
    # Internal helper
    # ------------------------------------------------------------------ #

    @staticmethod
    def _get_service_status_response(
        client: APIClient,
    ) -> dict:
        """Call the endpoint and return validated JSON."""
        response = client.get(
            PrintersTestData.ENDPOINT_PRINTER_SERVICE_STATUS,
        )

        ResponseValidator.validate_status_code(
            response,
            PrintersTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert isinstance(json_data, dict), (
            f"Expected response JSON to be a dictionary, "
            f"got {type(json_data).__name__}."
        )

        assert json_data.get("success") is True, (
            f"Expected success=True. Response: {json_data}"
        )

        assert isinstance(json_data.get("data"), dict), (
            f"Expected data to be a dictionary, "
            f"got {type(json_data.get('data')).__name__}."
        )

        return json_data

    # ------------------------------------------------------------------ #
    # Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_service_status_returns_200(
        self,
        printers_client,
        performance_threshold_standard,
    ):
        """Printer service status should return HTTP 200."""
        response = printers_client.get(
            PrintersTestData.ENDPOINT_PRINTER_SERVICE_STATUS,
        )

        ResponseValidator.validate_status_code(
            response,
            PrintersTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data.get("success") is True
        assert isinstance(json_data.get("data"), dict)

    # ------------------------------------------------------------------ #
    # Response envelope
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_service_status_response_structure(
        self,
        printers_client,
    ):
        """Validate top-level response fields."""
        json_data = self._get_service_status_response(
            printers_client,
        )

        expected_fields = set(
            PrintersTestData.EXPECTED_TOP_LEVEL_FIELDS
        )
        actual_fields = set(json_data.keys())

        assert expected_fields <= actual_fields, (
            "Printer service status response is missing fields. "
            f"Expected at least {expected_fields}, "
            f"received {actual_fields}."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_service_status_success_is_true(
        self,
        printers_client,
    ):
        """Validate success=True."""
        json_data = self._get_service_status_response(
            printers_client,
        )

        assert json_data.get("success") is True

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_service_status_message_is_null_or_string(
        self,
        printers_client,
    ):
        """Validate message is null or a string."""
        json_data = self._get_service_status_response(
            printers_client,
        )

        message = json_data.get("message")

        assert message is None or isinstance(message, str), (
            f"Expected message to be a string or None, "
            f"got {type(message).__name__}."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_service_status_error_code_is_null(
        self,
        printers_client,
    ):
        """Validate errorCode is null for a successful response."""
        json_data = self._get_service_status_response(
            printers_client,
        )

        assert json_data.get("errorCode") is None, (
            f"Expected errorCode=None, "
            f"got {json_data.get('errorCode')!r}."
        )

    # ------------------------------------------------------------------ #
    # Data object
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_service_status_data_contains_required_fields(
        self,
        printers_client,
    ):
        """Validate data contains isRunning and status."""
        json_data = self._get_service_status_response(
            printers_client,
        )

        data = json_data["data"]

        expected_fields = set(
            PrintersTestData
            .EXPECTED_SERVICE_STATUS_DATA_FIELDS
        )
        actual_fields = set(data.keys())

        assert expected_fields <= actual_fields, (
            "Printer service status data is missing fields. "
            f"Expected at least {expected_fields}, "
            f"received {actual_fields}."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_service_status_is_running_is_boolean(
        self,
        printers_client,
    ):
        """Validate isRunning is Boolean."""
        json_data = self._get_service_status_response(
            printers_client,
        )

        is_running = json_data["data"]["isRunning"]

        assert isinstance(is_running, bool), (
            f"Expected isRunning to be bool, "
            f"got {type(is_running).__name__}."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_service_status_status_is_string(
        self,
        printers_client,
    ):
        """Validate status is a string."""
        json_data = self._get_service_status_response(
            printers_client,
        )

        status = json_data["data"]["status"]

        assert isinstance(status, str), (
            f"Expected status to be str, "
            f"got {type(status).__name__}."
        )

        assert status.strip(), (
            "Expected status to contain a non-empty value."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_service_status_value_is_known(
        self,
        printers_client,
    ):
        """Validate status is one of the supported values."""
        json_data = self._get_service_status_response(
            printers_client,
        )

        status = json_data["data"]["status"]

        assert status in PrintersTestData.KNOWN_STATUS_VALUES, (
            f"Unexpected status value {status!r}. "
            f"Expected one of "
            f"{PrintersTestData.KNOWN_STATUS_VALUES}."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_service_status_running_state_matches_status(
        self,
        printers_client,
    ):
        """
        Validate isRunning is consistent with a known Running status.

        The status 'Unknown' is not treated as running.
        """
        json_data = self._get_service_status_response(
            printers_client,
        )

        data = json_data["data"]
        status = data["status"]
        is_running = data["isRunning"]

        if status == "Running":
            assert is_running is True, (
                "Expected isRunning=True when status is 'Running'."
            )
        elif status in {"Stopped", "Unknown"}:
            assert is_running is False, (
                f"Expected isRunning=False when status is "
                f"{status!r}."
            )

    # ------------------------------------------------------------------ #
    # Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_printer_service_status_without_auth_returns_401(
        self,
    ):
        """Request without authorization should return 401 or 403."""
        client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        try:
            response = client.get(
                PrintersTestData.ENDPOINT_PRINTER_SERVICE_STATUS,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    PrintersTestData.STATUS_UNAUTHORIZED,
                    PrintersTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()