"""
Test cases for POST Printers API.
POST /api/settings/printers

Base URL: config.base_url_bulkpro_qa
  (https://pickpro-settings-service-qa.azurewebsites.net)

Creates a new printer record. Returns the full printer object in `data`
including the generated `id` (UUID), which is used by the DELETE API.

Every test that successfully creates a printer cleans up after itself by
deleting the created record in a try/finally block   QA environment is
always left in its original state.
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


@pytest.mark.endpoint("POST /api/settings/printers")
@pytest.mark.service("Printers")
class TestPostPrintersAPI:
    """Tests for POST /api/settings/printers."""

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _create_printer(client: APIClient, payload: dict):
        """POST /api/settings/printers and return the raw response."""
        return client.post(
            PrintersTestData.ENDPOINT_PRINTERS,
            json=payload,
        )

    @staticmethod
    def _delete_printer(client: APIClient, printer_id: str) -> None:
        """DELETE /api/settings/printers/{id}   best-effort cleanup helper.

        Silently ignores failures so cleanup never masks a test failure.
        """
        try:
            client.delete(
                PrintersTestData.get_delete_printer_endpoint(printer_id),
            )
        except Exception:
            pass

    @classmethod
    def _create_printer_and_get_id(
        cls,
        client: APIClient,
        payload: dict,
    ) -> str:
        """Create a printer and return the generated id from data.id.

        Args:
            client: Authenticated APIClient instance.
            payload: POST request body.

        Returns:
            UUID string of the created printer.
        """
        response = cls._create_printer(client, payload)

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_OK,
                PrintersTestData.STATUS_CREATED,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is not None

        return json_data["data"]["id"]

    # ------------------------------------------------------------------
    # Smoke
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_printer_returns_success(
        self,
        printers_client,
        performance_threshold_standard,
    ):
        """Smoke: POST printer returns HTTP 200/201 within threshold."""
        payload = PrintersTestData.get_valid_post_payload()
        printer_id = None

        try:
            response = self._create_printer(printers_client, payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    PrintersTestData.STATUS_OK,
                    PrintersTestData.STATUS_CREATED,
                ],
            )

            ResponseValidator.validate_response_time(
                response,
                performance_threshold_standard,
            )

            json_data = ResponseValidator.validate_json_response(response)

            assert json_data["success"] is True, (
                "Expected success=True after creating printer"
            )
            assert json_data["data"] is not None, (
                "Expected data object in POST printer response"
            )

            printer_id = json_data["data"]["id"]

        finally:
            if printer_id:
                self._delete_printer(printers_client, printer_id)

    # ------------------------------------------------------------------
    # Positive   Response envelope
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_printer_response_structure(
        self,
        printers_client,
    ):
        """Positive: POST response must contain all top-level envelope fields."""
        payload = PrintersTestData.get_valid_post_payload()
        printer_id = None

        try:
            response = self._create_printer(printers_client, payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    PrintersTestData.STATUS_OK,
                    PrintersTestData.STATUS_CREATED,
                ],
            )

            json_data = ResponseValidator.validate_json_response(response)

            printer_id = json_data["data"]["id"]

            for field in PrintersTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data, (
                    f"Expected top-level field '{field}' not found "
                    f"in POST printer response"
                )

        finally:
            if printer_id:
                self._delete_printer(printers_client, printer_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_printer_success_is_true(
        self,
        printers_client,
    ):
        """Positive: success field must be True after a valid POST."""
        payload = PrintersTestData.get_valid_post_payload()
        printer_id = None

        try:
            response = self._create_printer(printers_client, payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    PrintersTestData.STATUS_OK,
                    PrintersTestData.STATUS_CREATED,
                ],
            )

            json_data = ResponseValidator.validate_json_response(response)

            printer_id = json_data["data"]["id"]

            assert json_data["success"] is True, (
                "Expected success=True in POST printer response"
            )

        finally:
            if printer_id:
                self._delete_printer(printers_client, printer_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_printer_message_equals_created_successfully(
        self,
        printers_client,
    ):
        """Positive: message must equal 'Printer created successfully.'"""
        payload = PrintersTestData.get_valid_post_payload()
        printer_id = None

        try:
            response = self._create_printer(printers_client, payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    PrintersTestData.STATUS_OK,
                    PrintersTestData.STATUS_CREATED,
                ],
            )

            json_data = ResponseValidator.validate_json_response(response)

            printer_id = json_data["data"]["id"]

            assert (
                json_data["message"]
                == PrintersTestData.POST_SUCCESS_MESSAGE
            ), (
                f"Expected message='{PrintersTestData.POST_SUCCESS_MESSAGE}', "
                f"got '{json_data['message']}'"
            )

        finally:
            if printer_id:
                self._delete_printer(printers_client, printer_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_printer_error_code_is_null(
        self,
        printers_client,
    ):
        """Positive: errorCode must be null on a successful POST."""
        payload = PrintersTestData.get_valid_post_payload()
        printer_id = None

        try:
            response = self._create_printer(printers_client, payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    PrintersTestData.STATUS_OK,
                    PrintersTestData.STATUS_CREATED,
                ],
            )

            json_data = ResponseValidator.validate_json_response(response)

            printer_id = json_data["data"]["id"]

            assert json_data["errorCode"] is None, (
                f"Expected errorCode=null, got '{json_data['errorCode']}'"
            )

        finally:
            if printer_id:
                self._delete_printer(printers_client, printer_id)

    # ------------------------------------------------------------------
    # Positive   Data object
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_printer_data_contains_required_fields(
        self,
        printers_client,
    ):
        """Positive: data object must contain all 8 expected fields."""
        payload = PrintersTestData.get_valid_post_payload()
        printer_id = None

        try:
            response = self._create_printer(printers_client, payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    PrintersTestData.STATUS_OK,
                    PrintersTestData.STATUS_CREATED,
                ],
            )

            json_data = ResponseValidator.validate_json_response(response)
            data = json_data["data"]
            printer_id = data["id"]

            for field in PrintersTestData.EXPECTED_POST_DATA_FIELDS:
                assert field in data, (
                    f"Expected field '{field}' not found in POST "
                    f"printer response data"
                )

        finally:
            if printer_id:
                self._delete_printer(printers_client, printer_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_printer_data_reflects_payload(
        self,
        printers_client,
    ):
        """Positive: response data must reflect the submitted payload values."""
        payload = PrintersTestData.get_valid_post_payload()
        printer_id = None

        try:
            response = self._create_printer(printers_client, payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    PrintersTestData.STATUS_OK,
                    PrintersTestData.STATUS_CREATED,
                ],
            )

            json_data = ResponseValidator.validate_json_response(response)
            data = json_data["data"]
            printer_id = data["id"]

            assert data["printerName"] == payload["printerName"], (
                f"printerName mismatch: expected '{payload['printerName']}', "
                f"got '{data['printerName']}'"
            )
            assert data["printerAddress"] == payload["printerAddress"], (
                f"printerAddress mismatch: expected "
                f"'{payload['printerAddress']}', got '{data['printerAddress']}'"
            )
            assert data["isDefaultLabel"] == payload["isDefaultLabel"], (
                f"isDefaultLabel mismatch: expected "
                f"{payload['isDefaultLabel']}, got {data['isDefaultLabel']}"
            )
            assert data["isDefaultReport"] == payload["isDefaultReport"], (
                f"isDefaultReport mismatch: expected "
                f"{payload['isDefaultReport']}, got {data['isDefaultReport']}"
            )

        finally:
            if printer_id:
                self._delete_printer(printers_client, printer_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_printer_returns_valid_uuid_id(
        self,
        printers_client,
    ):
        """Positive: data.id must be a non-empty string (UUID)."""
        payload = PrintersTestData.get_valid_post_payload()
        printer_id = None

        try:
            response = self._create_printer(printers_client, payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    PrintersTestData.STATUS_OK,
                    PrintersTestData.STATUS_CREATED,
                ],
            )

            json_data = ResponseValidator.validate_json_response(response)
            data = json_data["data"]
            printer_id = data["id"]

            assert isinstance(printer_id, str), (
                f"Expected data.id to be a str, got {type(printer_id)}"
            )
            assert len(printer_id) > 0, (
                "Expected data.id to be a non-empty UUID string"
            )

        finally:
            if printer_id:
                self._delete_printer(printers_client, printer_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_printer_created_date_is_present(
        self,
        printers_client,
    ):
        """Positive: data.createdDate must be a non-null string."""
        payload = PrintersTestData.get_valid_post_payload()
        printer_id = None

        try:
            response = self._create_printer(printers_client, payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    PrintersTestData.STATUS_OK,
                    PrintersTestData.STATUS_CREATED,
                ],
            )

            json_data = ResponseValidator.validate_json_response(response)
            data = json_data["data"]
            printer_id = data["id"]

            assert data["createdDate"] is not None, (
                "Expected createdDate to be non-null after POST"
            )
            assert isinstance(data["createdDate"], str), (
                f"Expected createdDate to be a str, "
                f"got {type(data['createdDate'])}"
            )

        finally:
            if printer_id:
                self._delete_printer(printers_client, printer_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_printer_with_both_defaults_true(
        self,
        printers_client,
    ):
        """Positive: POST accepts isDefaultLabel=True and isDefaultReport=True."""
        payload = (
            PrintersTestData.get_post_payload_with_both_defaults_true()
        )
        printer_id = None

        try:
            response = self._create_printer(printers_client, payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    PrintersTestData.STATUS_OK,
                    PrintersTestData.STATUS_CREATED,
                ],
            )

            json_data = ResponseValidator.validate_json_response(response)
            data = json_data["data"]
            printer_id = data["id"]

            assert json_data["success"] is True, (
                "Expected success=True when both defaults are True"
            )
            assert data["isDefaultLabel"] is True
            assert data["isDefaultReport"] is True

        finally:
            if printer_id:
                self._delete_printer(printers_client, printer_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_printer_with_both_defaults_false(
        self,
        printers_client,
    ):
        """Positive: POST accepts isDefaultLabel=False and isDefaultReport=False."""
        payload = (
            PrintersTestData.get_post_payload_with_both_defaults_false()
        )
        printer_id = None

        try:
            response = self._create_printer(printers_client, payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    PrintersTestData.STATUS_OK,
                    PrintersTestData.STATUS_CREATED,
                ],
            )

            json_data = ResponseValidator.validate_json_response(response)
            data = json_data["data"]
            printer_id = data["id"]

            assert json_data["success"] is True, (
                "Expected success=True when both defaults are False"
            )
            assert data["isDefaultLabel"] is False
            assert data["isDefaultReport"] is False

        finally:
            if printer_id:
                self._delete_printer(printers_client, printer_id)

    # ------------------------------------------------------------------
    # Negative
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_printer_missing_printer_name_returns_error(
        self,
        printers_client,
    ):
        """Negative: POST without printerName must return 400/422."""
        payload = PrintersTestData.get_post_payload_missing_printer_name()

        response = self._create_printer(printers_client, payload)

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_BAD_REQUEST,
                PrintersTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False, (
            "Expected success=False when printerName is missing"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_printer_blank_printer_name_returns_error(
        self,
        printers_client,
    ):
        """Negative: POST with empty printerName string must return 400/422."""
        payload = PrintersTestData.get_post_payload_blank_printer_name()

        response = self._create_printer(printers_client, payload)

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_BAD_REQUEST,
                PrintersTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False, (
            "Expected success=False when printerName is blank"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_printer_null_printer_name_returns_error(
        self,
        printers_client,
    ):
        """Negative: POST with printerName=null must return 400/422."""
        payload = PrintersTestData.get_post_payload_null_printer_name()

        response = self._create_printer(printers_client, payload)

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_BAD_REQUEST,
                PrintersTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False, (
            "Expected success=False when printerName is null"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_printer_missing_printer_address_defaults_to_empty_string(
        self,
        printers_client,
    ):
        """
        POST without printerAddress should succeed.

        The API defaults the missing printerAddress field to an empty string.
        """
        payload = (
            PrintersTestData.get_post_payload_missing_printer_address()
        )

        response = self._create_printer(
            printers_client,
            payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_OK,
                PrintersTestData.STATUS_CREATED,
            ],
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is True
        assert isinstance(json_data["data"], dict)
        assert json_data["data"]["printerAddress"] == ""
        assert json_data["errorCode"] is None

        printer_id = json_data["data"]["id"]

        try:
            assert printer_id
            assert (
                json_data["data"]["printerName"]
                == payload["printerName"]
            )
        finally:
            cleanup_response = printers_client.delete(
                PrintersTestData.get_delete_printer_endpoint(
                    printer_id,
                ),
            )

            ResponseValidator.validate_status_code(
                cleanup_response,
                PrintersTestData.STATUS_OK,
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_printer_with_empty_payload_returns_error(
        self,
        printers_client,
    ):
        """Negative: POST with empty payload {} must return 400/422."""
        response = self._create_printer(printers_client, {})

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_BAD_REQUEST,
                PrintersTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False, (
            "Expected success=False for empty payload"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_printer_with_no_body_returns_error(
        self,
        printers_client,
    ):
        """Negative: POST with no body must return 400/415/422."""
        response = printers_client.post(
            PrintersTestData.ENDPOINT_PRINTERS,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_BAD_REQUEST,
                415,
                PrintersTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    # ------------------------------------------------------------------
    # Security
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_printer_without_auth_returns_401(self):
        """Security: POST without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_bulkpro_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.post(
                PrintersTestData.ENDPOINT_PRINTERS,
                json=PrintersTestData.get_valid_post_payload(),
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
