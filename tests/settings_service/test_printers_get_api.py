"""
Test cases for GET Printers List API.
GET /api/settings/printers

Base URL: config.base_url_bulkpro_qa
  (https://pickpro-settings-service-qa.azurewebsites.net)

Returns a list of all printer objects in data[].
Each item has: id, printerName, printerAddress, printerDisplayName,
               isDefaultReport, isDefaultLabel, createdDate, modifiedDate
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.printers_test_data import PrintersTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def printers_client() -> APIClient:
    """Create BulkPro proxy API client with a fresh dynamic auth token."""
    client = APIClient(base_url=config.base_url_bulkpro_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.mark.endpoint("GET /api/settings/printers")
@pytest.mark.service("Printers")
class TestGetPrintersAPI:
    """Tests for GET /api/settings/printers."""

    # ------------------------------------------------------------------
    # Internal helper
    # ------------------------------------------------------------------

    @staticmethod
    def _get_printers_response(client: APIClient) -> dict:
        """Call GET /api/settings/printers and return the validated JSON.

        Args:
            client: Authenticated APIClient instance.

        Returns:
            Parsed response body as a dict.
        """
        response = client.get(
            PrintersTestData.ENDPOINT_GET_PRINTERS_LIST,
        )

        ResponseValidator.validate_status_code(
            response,
            PrintersTestData.STATUS_OK,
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
    def test_get_printers_returns_200(
        self,
        printers_client,
        performance_threshold_standard,
    ):
        """Smoke: GET printers list returns HTTP 200 within threshold."""
        response = printers_client.get(
            PrintersTestData.ENDPOINT_GET_PRINTERS_LIST,
        )

        ResponseValidator.validate_status_code(
            response,
            PrintersTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True, (
            "Expected success=True in GET printers list response"
        )
        assert json_data["data"] is not None, (
            "Expected data to be present in GET printers list response"
        )

    # ------------------------------------------------------------------
    # Positive   Response envelope
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printers_response_structure(
        self,
        printers_client,
    ):
        """Positive: response must contain all top-level envelope fields."""
        json_data = self._get_printers_response(printers_client)

        for field in PrintersTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected top-level field '{field}' not found in "
                f"GET printers list response"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printers_success_is_true(
        self,
        printers_client,
    ):
        """Positive: success field must be True."""
        json_data = self._get_printers_response(printers_client)

        assert json_data["success"] is True, (
            "Expected success=True in GET printers list response"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printers_error_code_is_null(
        self,
        printers_client,
    ):
        """Positive: errorCode must be null on a successful response."""
        json_data = self._get_printers_response(printers_client)

        assert json_data["errorCode"] is None, (
            f"Expected errorCode=null, got '{json_data['errorCode']}'"
        )

    # ------------------------------------------------------------------
    # Positive   Data list
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printers_data_is_list(
        self,
        printers_client,
    ):
        """Positive: data must be a list (may be empty)."""
        json_data = self._get_printers_response(printers_client)

        assert isinstance(json_data["data"], list), (
            f"Expected data to be a list, got {type(json_data['data'])}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printers_list_is_non_empty(
        self,
        printers_client,
    ):
        """Positive: data list must contain at least one printer."""
        json_data = self._get_printers_response(printers_client)
        printers = json_data["data"]

        assert len(printers) > 0, (
            "Expected at least one printer in GET printers list response"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printers_each_item_has_required_fields(
        self,
        printers_client,
    ):
        """Positive: each printer item must contain all expected fields."""
        json_data = self._get_printers_response(printers_client)
        printers = json_data["data"]

        for index, printer in enumerate(printers):
            for field in PrintersTestData.EXPECTED_PRINTER_LIST_ITEM_FIELDS:
                assert field in printer, (
                    f"Printer at index {index} is missing required field "
                    f"'{field}'. Got keys: {list(printer.keys())}"
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printers_id_is_non_empty_string(
        self,
        printers_client,
    ):
        """Positive: id must be a non-empty string for every printer."""
        json_data = self._get_printers_response(printers_client)

        for index, printer in enumerate(json_data["data"]):
            assert isinstance(printer["id"], str), (
                f"Printer at index {index}: id expected str, "
                f"got {type(printer['id'])}"
            )
            assert len(printer["id"]) > 0, (
                f"Printer at index {index}: id must not be empty"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printers_name_is_string(
        self,
        printers_client,
    ):
        """Positive: printerName must be a string for every printer."""
        json_data = self._get_printers_response(printers_client)

        for index, printer in enumerate(json_data["data"]):
            assert isinstance(printer["printerName"], str), (
                f"Printer at index {index}: printerName expected str, "
                f"got {type(printer['printerName'])}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printers_boolean_fields_are_booleans(
        self,
        printers_client,
    ):
        """Positive: isDefaultReport and isDefaultLabel must be booleans."""
        json_data = self._get_printers_response(printers_client)

        for index, printer in enumerate(json_data["data"]):
            assert isinstance(printer["isDefaultReport"], bool), (
                f"Printer at index {index}: isDefaultReport expected bool, "
                f"got {type(printer['isDefaultReport'])}"
            )
            assert isinstance(printer["isDefaultLabel"], bool), (
                f"Printer at index {index}: isDefaultLabel expected bool, "
                f"got {type(printer['isDefaultLabel'])}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printers_created_date_is_present(
        self,
        printers_client,
    ):
        """Positive: createdDate must be a non-null string for every printer."""
        json_data = self._get_printers_response(printers_client)

        for index, printer in enumerate(json_data["data"]):
            assert printer["createdDate"] is not None, (
                f"Printer at index {index}: createdDate must not be null"
            )
            assert isinstance(printer["createdDate"], str), (
                f"Printer at index {index}: createdDate expected str, "
                f"got {type(printer['createdDate'])}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printers_created_after_post_contains_new_printer(
        self,
        printers_client,
    ):
        """Positive: a newly created printer must appear in the GET list."""
        # Create a printer
        payload = PrintersTestData.get_valid_post_payload()
        post_response = printers_client.post(
            PrintersTestData.ENDPOINT_PRINTERS,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            post_response,
            [
                PrintersTestData.STATUS_OK,
                PrintersTestData.STATUS_CREATED,
            ],
        )

        post_data = ResponseValidator.validate_json_response(post_response)
        printer_id = post_data["data"]["id"]
        printer_name = payload["printerName"]

        try:
            # GET list and verify the new printer is present
            list_data = self._get_printers_response(printers_client)
            ids_in_list = [p["id"] for p in list_data["data"]]

            assert printer_id in ids_in_list, (
                f"Newly created printer id '{printer_id}' "
                f"(name='{printer_name}') not found in GET printers list"
            )
        finally:
            # Cleanup   delete the created printer
            printers_client.delete(
                PrintersTestData.get_delete_printer_endpoint(printer_id),
            )

    # ------------------------------------------------------------------
    # Security
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_printers_without_auth_returns_401(self):
        """Security: request without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_bulkpro_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                PrintersTestData.ENDPOINT_GET_PRINTERS_LIST,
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
