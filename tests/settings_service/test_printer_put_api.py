"""
Test cases for PUT Printer API.
PUT /api/settings/printers/{id}

Base URL: config.base_url_settings_qa
  (https://pickpro-settings-service-qa.azurewebsites.net)

Updates a printer by its UUID id using UpdatePrinterRequest (all fields nullable).
Setup chain: POST /settings/printers (bulkpro proxy) → capture id
             → PUT /api/settings/printers/{id} (direct settings service)

Every modifying test restores the original printer values via try/finally
to preserve QA environment integrity.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.printers_test_data import PrintersTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create direct Settings Service API client with a fresh auth token."""
    client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def bulkpro_client() -> APIClient:
    """Create BulkPro proxy API client used for POST/DELETE setup/cleanup."""
    client = APIClient(base_url=config.base_url_bulkpro_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def created_printer_id(bulkpro_client) -> str:
    """Create a printer via POST and yield its id; delete it on teardown."""
    payload = PrintersTestData.get_valid_post_payload()

    response = bulkpro_client.post(
        PrintersTestData.ENDPOINT_PRINTERS,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        response,
        [PrintersTestData.STATUS_OK, PrintersTestData.STATUS_CREATED],
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data["success"] is True, (
        "Setup failed: POST /settings/printers did not return success=True"
    )

    printer_id = json_data["data"]["id"]

    yield printer_id

    # Teardown — always clean up the created printer
    try:
        bulkpro_client.delete(
            PrintersTestData.get_delete_printer_endpoint(printer_id),
        )
    except Exception:
        pass


@pytest.mark.endpoint("PUT /api/settings/printers/{id}")
@pytest.mark.service("Printers")
class TestPutPrinterAPI:
    """Tests for PUT /api/settings/printers/{id}."""

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _put_printer(
        client: APIClient,
        printer_id: str,
        payload: dict,
    ):
        """PUT /api/settings/printers/{id} and return the raw response."""
        return client.put(
            PrintersTestData.get_put_printer_endpoint(printer_id),
            json=payload,
        )

    @staticmethod
    def _get_printer_by_id(
        client: APIClient,
        printer_id: str,
    ) -> dict:
        """GET /api/settings/printers/{id} and return validated JSON."""
        response = client.get(
            PrintersTestData.get_printer_by_id_endpoint(printer_id),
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
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_printer_returns_success(
        self,
        settings_client,
        created_printer_id,
        performance_threshold_standard,
    ):
        """Smoke: PUT printer returns HTTP 200 with success=True."""
        # Capture original values before mutating
        original = self._get_printer_by_id(
            settings_client,
            created_printer_id,
        )
        restore_payload = PrintersTestData.build_restore_payload(
            original["data"],
        )

        payload = PrintersTestData.get_valid_put_payload()

        try:
            response = self._put_printer(
                settings_client,
                created_printer_id,
                payload,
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
                "Expected success=True after updating printer"
            )

        finally:
            self._put_printer(
                settings_client,
                created_printer_id,
                restore_payload,
            )

    # ------------------------------------------------------------------
    # Positive — Response envelope
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_printer_response_structure(
        self,
        settings_client,
        created_printer_id,
    ):
        """Positive: PUT response must contain all top-level envelope fields."""
        original = self._get_printer_by_id(
            settings_client,
            created_printer_id,
        )
        restore_payload = PrintersTestData.build_restore_payload(
            original["data"],
        )
        payload = PrintersTestData.get_valid_put_payload()

        try:
            response = self._put_printer(
                settings_client,
                created_printer_id,
                payload,
            )

            ResponseValidator.validate_status_code(
                response,
                PrintersTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(response)

            for field in PrintersTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data, (
                    f"Expected top-level field '{field}' not found in "
                    f"PUT printer response"
                )

        finally:
            self._put_printer(
                settings_client,
                created_printer_id,
                restore_payload,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_printer_success_is_true(
        self,
        settings_client,
        created_printer_id,
    ):
        """Positive: success field must be True after a valid PUT."""
        original = self._get_printer_by_id(
            settings_client,
            created_printer_id,
        )
        restore_payload = PrintersTestData.build_restore_payload(
            original["data"],
        )
        payload = PrintersTestData.get_valid_put_payload()

        try:
            response = self._put_printer(
                settings_client,
                created_printer_id,
                payload,
            )

            ResponseValidator.validate_status_code(
                response,
                PrintersTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(response)

            assert json_data["success"] is True, (
                "Expected success=True in PUT printer response"
            )

        finally:
            self._put_printer(
                settings_client,
                created_printer_id,
                restore_payload,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_printer_error_code_is_null(
        self,
        settings_client,
        created_printer_id,
    ):
        """Positive: errorCode must be null on a successful PUT."""
        original = self._get_printer_by_id(
            settings_client,
            created_printer_id,
        )
        restore_payload = PrintersTestData.build_restore_payload(
            original["data"],
        )
        payload = PrintersTestData.get_valid_put_payload()

        try:
            response = self._put_printer(
                settings_client,
                created_printer_id,
                payload,
            )

            ResponseValidator.validate_status_code(
                response,
                PrintersTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(response)

            assert json_data["errorCode"] is None, (
                f"Expected errorCode=null, got '{json_data['errorCode']}'"
            )

        finally:
            self._put_printer(
                settings_client,
                created_printer_id,
                restore_payload,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_printer_data_contains_required_fields(
        self,
        settings_client,
        created_printer_id,
    ):
        """Positive: data object must contain all expected printer fields."""
        original = self._get_printer_by_id(
            settings_client,
            created_printer_id,
        )
        restore_payload = PrintersTestData.build_restore_payload(
            original["data"],
        )
        payload = PrintersTestData.get_valid_put_payload()

        try:
            response = self._put_printer(
                settings_client,
                created_printer_id,
                payload,
            )

            ResponseValidator.validate_status_code(
                response,
                PrintersTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(response)
            data = json_data["data"]

            for field in PrintersTestData.EXPECTED_POST_DATA_FIELDS:
                assert field in data, (
                    f"Expected field '{field}' not found in PUT "
                    f"printer response data"
                )

        finally:
            self._put_printer(
                settings_client,
                created_printer_id,
                restore_payload,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_printer_update_persists_via_get(
        self,
        settings_client,
        created_printer_id,
    ):
        """Positive: PUT changes must be reflected in subsequent GET by id."""
        # Capture original values
        original = self._get_printer_by_id(
            settings_client,
            created_printer_id,
        )
        restore_payload = PrintersTestData.build_restore_payload(
            original["data"],
        )

        changed_payload = PrintersTestData.get_put_payload_with_changed_name(
            original["data"]["printerName"],
        )

        try:
            put_response = self._put_printer(
                settings_client,
                created_printer_id,
                changed_payload,
            )

            ResponseValidator.validate_status_code(
                put_response,
                PrintersTestData.STATUS_OK,
            )

            # Verify via GET
            get_data = self._get_printer_by_id(
                settings_client,
                created_printer_id,
            )

            assert (
                get_data["data"]["printerName"]
                == changed_payload["printerName"]
            ), (
                f"PUT did not persist printerName. "
                f"Expected '{changed_payload['printerName']}', "
                f"got '{get_data['data']['printerName']}'"
            )

        finally:
            self._put_printer(
                settings_client,
                created_printer_id,
                restore_payload,
            )

    # ------------------------------------------------------------------
    # Negative
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_printer_with_non_existing_id_returns_404(
        self,
        settings_client,
    ):
        """Negative: PUT with a non-existing UUID must return 404/400."""
        import uuid

        response = self._put_printer(
            settings_client,
            str(uuid.uuid4()),
            PrintersTestData.get_valid_put_payload(),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_NOT_FOUND,
                PrintersTestData.STATUS_BAD_REQUEST,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False, (
            "Expected success=False for non-existing printer id"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_printer_with_empty_payload_preserves_existing_data(
        self,
        settings_client,
        created_printer_id,
    ):
        """
        Sending an empty payload should preserve all business fields.

        The API treats omitted fields as unchanged but updates modifiedDate
        because the PUT request is processed successfully.
        """
        get_before_response = settings_client.get(
            PrintersTestData.get_printer_by_id_endpoint(
                created_printer_id,
            ),
        )

        ResponseValidator.validate_status_code(
            get_before_response,
            PrintersTestData.STATUS_OK,
        )

        before_json = ResponseValidator.validate_json_response(
            get_before_response,
        )
        before_data = before_json["data"]

        put_response = self._put_printer(
            settings_client,
            created_printer_id,
            {},
        )

        ResponseValidator.validate_status_code(
            put_response,
            PrintersTestData.STATUS_OK,
        )

        put_json = ResponseValidator.validate_json_response(
            put_response,
        )

        assert put_json.get("success") is True
        assert isinstance(put_json.get("data"), dict)
        assert put_json["data"]["id"] == created_printer_id

        get_after_response = settings_client.get(
            PrintersTestData.get_printer_by_id_endpoint(
                created_printer_id,
            ),
        )

        ResponseValidator.validate_status_code(
            get_after_response,
            PrintersTestData.STATUS_OK,
        )

        after_json = ResponseValidator.validate_json_response(
            get_after_response,
        )
        after_data = after_json["data"]

        business_fields = [
            "id",
            "printerName",
            "printerAddress",
            "printerDisplayName",
            "isDefaultReport",
            "isDefaultLabel",
            "createdDate",
        ]

        for field in business_fields:
            assert after_data.get(field) == before_data.get(field), (
                f"Printer field '{field}' changed after sending "
                f"an empty PUT payload. "
                f"Before: {before_data.get(field)!r}, "
                f"after: {after_data.get(field)!r}."
            )

        assert after_data.get("modifiedDate") is not None, (
            "Expected modifiedDate to be populated after the PUT request."
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_printer_with_no_body_returns_error(
        self,
        settings_client,
        created_printer_id,
    ):
        """Negative: PUT with no body must return 400/415/422."""
        response = settings_client.put(
            PrintersTestData.get_put_printer_endpoint(created_printer_id),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_BAD_REQUEST,
                415,
                PrintersTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_printer_with_invalid_id_format_returns_400(
        self,
        settings_client,
    ):
        """Negative: PUT with plaintext id must return 400."""
        response = self._put_printer(
            settings_client,
            PrintersTestData.INVALID_ID_PLAINTEXT,
            PrintersTestData.get_valid_put_payload(),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_BAD_REQUEST,
                PrintersTestData.STATUS_NOT_FOUND,
                PrintersTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    # ------------------------------------------------------------------
    # Security
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_printer_without_auth_returns_401(self):
        """Security: PUT without Authorization header must return 401/403."""
        import uuid

        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.put(
                PrintersTestData.get_put_printer_endpoint(
                    str(uuid.uuid4()),
                ),
                json=PrintersTestData.get_valid_put_payload(),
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
