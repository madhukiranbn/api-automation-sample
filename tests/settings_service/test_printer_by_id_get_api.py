"""
Test cases for GET Printer by ID API.
GET /api/settings/printers/{id}

Base URL: config.base_url_settings_qa
  (https://pickpro-settings-service-qa.azurewebsites.net)

Returns the full printer object for the given id.
Setup chain: POST /settings/printers (bulkpro proxy) → capture id
             → GET /api/settings/printers/{id} (direct settings service)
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


@pytest.mark.endpoint("GET /api/settings/printers/{id}")
@pytest.mark.service("Printers")
class TestGetPrinterByIdAPI:
    """Tests for GET /api/settings/printers/{id}."""

    # ------------------------------------------------------------------
    # Internal helper
    # ------------------------------------------------------------------

    @staticmethod
    def _get_printer_by_id(
        client: APIClient,
        printer_id: str,
    ) -> dict:
        """Call GET /api/settings/printers/{id} and return validated JSON.

        Args:
            client: Authenticated Settings Service APIClient.
            printer_id: UUID of the printer to fetch.

        Returns:
            Parsed response body as a dict.
        """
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
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_by_id_returns_200(
        self,
        settings_client,
        created_printer_id,
        performance_threshold_standard,
    ):
        """Smoke: GET printer by id returns HTTP 200 within threshold."""
        response = settings_client.get(
            PrintersTestData.get_printer_by_id_endpoint(
                created_printer_id,
            ),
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
            "Expected success=True in GET printer by id response"
        )
        assert json_data["data"] is not None, (
            "Expected data to be present in GET printer by id response"
        )

    # ------------------------------------------------------------------
    # Positive — Response envelope
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_by_id_response_structure(
        self,
        settings_client,
        created_printer_id,
    ):
        """Positive: response must contain all top-level envelope fields."""
        json_data = self._get_printer_by_id(
            settings_client,
            created_printer_id,
        )

        for field in PrintersTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected top-level field '{field}' not found in "
                f"GET printer by id response"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_by_id_success_is_true(
        self,
        settings_client,
        created_printer_id,
    ):
        """Positive: success field must be True."""
        json_data = self._get_printer_by_id(
            settings_client,
            created_printer_id,
        )

        assert json_data["success"] is True, (
            "Expected success=True in GET printer by id response"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_by_id_error_code_is_null(
        self,
        settings_client,
        created_printer_id,
    ):
        """Positive: errorCode must be null on a successful response."""
        json_data = self._get_printer_by_id(
            settings_client,
            created_printer_id,
        )

        assert json_data["errorCode"] is None, (
            f"Expected errorCode=null, got '{json_data['errorCode']}'"
        )

    # ------------------------------------------------------------------
    # Positive — Data object
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_by_id_data_contains_required_fields(
        self,
        settings_client,
        created_printer_id,
    ):
        """Positive: data must contain all expected printer fields."""
        json_data = self._get_printer_by_id(
            settings_client,
            created_printer_id,
        )
        data = json_data["data"]

        for field in PrintersTestData.EXPECTED_POST_DATA_FIELDS:
            assert field in data, (
                f"Expected field '{field}' not found in GET printer "
                f"by id response data"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_by_id_returns_correct_id(
        self,
        settings_client,
        created_printer_id,
    ):
        """Positive: data.id must match the requested printer id."""
        json_data = self._get_printer_by_id(
            settings_client,
            created_printer_id,
        )

        assert json_data["data"]["id"] == created_printer_id, (
            f"Expected data.id='{created_printer_id}', "
            f"got '{json_data['data']['id']}'"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_printer_by_id_data_types(
        self,
        settings_client,
        created_printer_id,
    ):
        """Positive: data fields must have the correct types."""
        json_data = self._get_printer_by_id(
            settings_client,
            created_printer_id,
        )
        data = json_data["data"]

        assert isinstance(data["id"], str), (
            f"id expected str, got {type(data['id'])}"
        )
        assert isinstance(data["printerName"], str), (
            f"printerName expected str, got {type(data['printerName'])}"
        )
        assert isinstance(data["printerAddress"], (str, type(None))), (
            f"printerAddress expected str or None, "
            f"got {type(data['printerAddress'])}"
        )
        assert isinstance(data["isDefaultReport"], bool), (
            f"isDefaultReport expected bool, "
            f"got {type(data['isDefaultReport'])}"
        )
        assert isinstance(data["isDefaultLabel"], bool), (
            f"isDefaultLabel expected bool, "
            f"got {type(data['isDefaultLabel'])}"
        )

    # ------------------------------------------------------------------
    # Negative
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_printer_by_id_with_non_existing_id_returns_404(
        self,
        settings_client,
    ):
        """Negative: GET with a non-existing UUID must return 404/400."""
        import uuid

        response = settings_client.get(
            PrintersTestData.get_printer_by_id_endpoint(
                str(uuid.uuid4()),
            ),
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
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_printer_by_id_with_invalid_id_format_returns_400(
        self,
        settings_client,
    ):
        """Negative: GET with plaintext id must return 400."""
        response = settings_client.get(
            PrintersTestData.get_printer_by_id_endpoint(
                PrintersTestData.INVALID_ID_PLAINTEXT,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_BAD_REQUEST,
                PrintersTestData.STATUS_NOT_FOUND,
                PrintersTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_printer_by_id_with_null_guid_returns_error(
        self,
        settings_client,
    ):
        """Negative: GET with null GUID must return 400/404."""
        response = settings_client.get(
            PrintersTestData.get_printer_by_id_endpoint(
                PrintersTestData.NULL_GUID,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                PrintersTestData.STATUS_BAD_REQUEST,
                PrintersTestData.STATUS_NOT_FOUND,
            ],
        )

    # ------------------------------------------------------------------
    # Security
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_printer_by_id_without_auth_returns_401(self):
        """Security: request without Authorization header must return 401/403."""
        import uuid

        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                PrintersTestData.get_printer_by_id_endpoint(
                    str(uuid.uuid4()),
                ),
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
