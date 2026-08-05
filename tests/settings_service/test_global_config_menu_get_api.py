"""
Test cases for GET Global Config Menu API.
GET /api/global-config/menu

Base URL: config.base_url_settings_qa
  (https://pickpro-settings-service-qa.azurewebsites.net)

Returns a data object containing:
  connectionString   — list (may be empty)
  printers           — list of printer objects (printerName, printerAddress, label)
  workstations       — list of workstation objects (pcName, wsid)
  laConnectionString — list (may be empty)
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.global_config_menu_test_data import (
    GlobalConfigMenuTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def get_global_config_menu_client() -> APIClient:
    """Create Settings Service API client with a fresh dynamic auth token."""
    settings_client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    settings_client.set_auth_token(token)

    yield settings_client

    settings_client.close()
    auth_service.close()


@pytest.mark.endpoint("GET /api/global-config/menu")
@pytest.mark.service("GlobalConfigMenu")
class TestGetGlobalConfigMenuAPI:
    """Tests for GET /api/global-config/menu."""

    # ------------------------------------------------------------------
    # Internal helper
    # ------------------------------------------------------------------

    @staticmethod
    def _get_global_config_menu_response(settings_client: APIClient) -> dict:
        """Call GET /api/global-config/menu and return the validated JSON.

        Validates HTTP 200 and a parseable JSON body before returning.
        All test methods share this helper to avoid duplicated request code.

        Args:
            settings_client: Authenticated APIClient instance.

        Returns:
            Parsed response body as a dict.
        """
        response = settings_client.get(
            GlobalConfigMenuTestData.ENDPOINT_GET_GLOBAL_CONFIG_MENU,
        )

        ResponseValidator.validate_status_code(
            response,
            GlobalConfigMenuTestData.STATUS_OK,
        )

        return ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # Smoke
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_returns_200(
        self,
        get_global_config_menu_client,
        performance_threshold_standard,
    ):
        """Smoke: GET global config menu returns HTTP 200 within threshold."""
        response = get_global_config_menu_client.get(
            GlobalConfigMenuTestData.ENDPOINT_GET_GLOBAL_CONFIG_MENU,
        )

        ResponseValidator.validate_status_code(
            response,
            GlobalConfigMenuTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True, (
            "Expected success=True in global config menu response"
        )
        assert json_data["data"] is not None, (
            "Expected data to be present in global config menu response"
        )

    # ------------------------------------------------------------------
    # Positive — Response envelope
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_success_is_true(
        self,
        get_global_config_menu_client,
    ):
        """Positive: success field must be True."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        assert json_data["success"] is True, (
            "Expected success=True in global config menu response"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_message_equals_data_available(
        self,
        get_global_config_menu_client,
    ):
        """Positive: message field must equal 'Data Available'."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        assert json_data["message"] == GlobalConfigMenuTestData.EXPECTED_MESSAGE, (
            f"Expected message='{GlobalConfigMenuTestData.EXPECTED_MESSAGE}', "
            f"got '{json_data['message']}'"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_error_code_is_null(
        self,
        get_global_config_menu_client,
    ):
        """Positive: errorCode must be null on a successful response."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        assert json_data["errorCode"] is None, (
            f"Expected errorCode=null, got '{json_data['errorCode']}'"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_response_contains_data(
        self,
        get_global_config_menu_client,
    ):
        """Positive: response must contain a non-null data object."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        assert "data" in json_data, (
            "Expected 'data' key in global config menu response"
        )
        assert json_data["data"] is not None, (
            "Expected data to be non-null in global config menu response"
        )

    # ------------------------------------------------------------------
    # Positive — Data keys
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_data_contains_required_keys(
        self,
        get_global_config_menu_client,
    ):
        """Positive: data object must contain all four required keys."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        data = json_data["data"]

        for key in GlobalConfigMenuTestData.EXPECTED_DATA_KEYS:
            assert key in data, (
                f"Expected key '{key}' not found in global config menu data"
            )

    # ------------------------------------------------------------------
    # Positive — Connection strings
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_connection_string_is_list(
        self,
        get_global_config_menu_client,
    ):
        """Positive: connectionString must be a list (may be empty)."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        connection_strings = GlobalConfigMenuTestData.get_connection_strings(
            json_data,
        )

        assert isinstance(connection_strings, list), (
            f"Expected connectionString to be a list, "
            f"got {type(connection_strings)}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_la_connection_string_is_list(
        self,
        get_global_config_menu_client,
    ):
        """Positive: laConnectionString must be a list (may be empty)."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        la_connection_strings = GlobalConfigMenuTestData.get_la_connection_strings(
            json_data,
        )

        assert isinstance(la_connection_strings, list), (
            f"Expected laConnectionString to be a list, "
            f"got {type(la_connection_strings)}"
        )

    # ------------------------------------------------------------------
    # Positive — Printers
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_printers_is_list(
        self,
        get_global_config_menu_client,
    ):
        """Positive: printers must be a list (may be empty)."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        printers = GlobalConfigMenuTestData.get_printers(json_data)

        assert isinstance(printers, list), (
            f"Expected printers to be a list, got {type(printers)}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_each_printer_has_required_fields(
        self,
        get_global_config_menu_client,
    ):
        """Positive: each printer object must contain printerName, printerAddress, label."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        printers = GlobalConfigMenuTestData.get_printers(json_data)

        for index, printer in enumerate(printers):
            for field in GlobalConfigMenuTestData.EXPECTED_PRINTER_FIELDS:
                assert field in printer, (
                    f"Printer at index {index} is missing required field "
                    f"'{field}'. Got keys: {list(printer.keys())}"
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_printer_name_is_string(
        self,
        get_global_config_menu_client,
    ):
        """Positive: printerName must be a string for every printer."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        printers = GlobalConfigMenuTestData.get_printers(json_data)

        for index, printer in enumerate(printers):
            assert isinstance(printer["printerName"], str), (
                f"Printer at index {index}: printerName expected str, "
                f"got {type(printer['printerName'])}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_printer_address_is_string(
        self,
        get_global_config_menu_client,
    ):
        """Positive: printerAddress must be a string for every printer."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        printers = GlobalConfigMenuTestData.get_printers(json_data)

        for index, printer in enumerate(printers):
            assert isinstance(printer["printerAddress"], str), (
                f"Printer at index {index}: printerAddress expected str, "
                f"got {type(printer['printerAddress'])}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_printer_label_is_boolean(
        self,
        get_global_config_menu_client,
    ):
        """Positive: label must be a boolean for every printer."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        printers = GlobalConfigMenuTestData.get_printers(json_data)

        for index, printer in enumerate(printers):
            assert isinstance(printer["label"], bool), (
                f"Printer at index {index}: label expected bool, "
                f"got {type(printer['label'])}"
            )

    # ------------------------------------------------------------------
    # Positive — Workstations
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_workstations_is_list(
        self,
        get_global_config_menu_client,
    ):
        """Positive: workstations must be a list (may be empty)."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        workstations = GlobalConfigMenuTestData.get_workstations(json_data)

        assert isinstance(workstations, list), (
            f"Expected workstations to be a list, got {type(workstations)}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_each_workstation_has_required_fields(
        self,
        get_global_config_menu_client,
    ):
        """Positive: each workstation must contain pcName and wsid."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        workstations = GlobalConfigMenuTestData.get_workstations(json_data)

        for index, workstation in enumerate(workstations):
            for field in GlobalConfigMenuTestData.EXPECTED_WORKSTATION_FIELDS:
                assert field in workstation, (
                    f"Workstation at index {index} is missing required field "
                    f"'{field}'. Got keys: {list(workstation.keys())}"
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_workstation_pc_name_is_string(
        self,
        get_global_config_menu_client,
    ):
        """Positive: pcName must be a string for every workstation."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        workstations = GlobalConfigMenuTestData.get_workstations(json_data)

        for index, workstation in enumerate(workstations):
            assert isinstance(workstation["pcName"], str), (
                f"Workstation at index {index}: pcName expected str, "
                f"got {type(workstation['pcName'])}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_global_config_menu_workstation_wsid_is_string(
        self,
        get_global_config_menu_client,
    ):
        """Positive: wsid must be a string for every workstation."""
        json_data = self._get_global_config_menu_response(
            get_global_config_menu_client,
        )

        workstations = GlobalConfigMenuTestData.get_workstations(json_data)

        for index, workstation in enumerate(workstations):
            assert isinstance(workstation["wsid"], str), (
                f"Workstation at index {index}: wsid expected str, "
                f"got {type(workstation['wsid'])}"
            )

    # ------------------------------------------------------------------
    # Security
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_global_config_menu_without_auth_returns_401(self):
        """Security: request without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                GlobalConfigMenuTestData.ENDPOINT_GET_GLOBAL_CONFIG_MENU,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    GlobalConfigMenuTestData.STATUS_UNAUTHORIZED,
                    GlobalConfigMenuTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
