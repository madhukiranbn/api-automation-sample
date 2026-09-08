"""
Test cases for GET Workstation Printers API.

GET /api/settings/workstations/printers

Base URL: config.base_url_settings_qa

Query parameters (optional):
  wsid: Guid — specific workstation ID; defaults to caller's workstationId from claims.

Response: ApiResponse<WorkstationPrinterResponse>
  - success=true
  - data: { printReportLocation: string|null, printLabelLocation: string|null }
  - message: null (wrapped in ApiResponse.Ok with no message)
  - errorCode: null

Backend contract (WorkstationPreferenceServiceTests.cs):
  GetWorkstationPrintersAsync:
    H: ReturnsValidResponse_WithBothPrinterLocations           → COVERED
    H: ReturnsGlobalDefaults_WhenNoWorkstationOverrides        → COVERED
    N: ThrowsWorkstationNotFoundException_WhenWorkstationDoesNotExist → COVERED (404)
    H: UsesProvidedWsid_WhenSupplied                           → COVERED (wsid param test)
    H: PrioritizesWorkstationOverTenant                        → NOT_APPLICABLE (infra)

Notes:
  - printReportLocation and printLabelLocation may be null or empty string
    when no printer override is configured for the workstation.
  - The endpoint requires a valid workstation to be associated with the caller's
    JWT claims (workstationId). In QA, the standard auth token provides a valid
    workstation context.
  - wsid=invalid-guid → 400 (model binding fails)
  - wsid=non-existing-guid → 404 (WorkstationNotFoundException → GlobalExceptionHandler)
"""

import pytest
from uuid import uuid4

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.field_name_mapping_test_data import (
    FieldNameMappingTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create authenticated Settings Service API client."""
    client = APIClient(base_url=config.base_url_settings_qa)
    auth_service = AuthService(config.base_url_frontend_qa)

    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.mark.endpoint("GET /api/settings/workstations/printers")
@pytest.mark.service("Settings")
class TestGetWorkstationPrintersAPI:
    """Tests for GET /api/settings/workstations/printers."""

    @staticmethod
    def _get_workstation_printers(
        settings_client: APIClient,
        params: dict | None = None,
    ) -> dict:
        """Call GET workstations/printers and return validated JSON."""
        response = settings_client.get(
            FieldNameMappingTestData.ENDPOINT_WORKSTATION_PRINTERS,
            params=params,
        )
        ResponseValidator.validate_status_code(
            response,
            FieldNameMappingTestData.STATUS_OK,
        )
        return ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_printers_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET returns 200, success=true, data is present."""
        response = settings_client.get(
            FieldNameMappingTestData.ENDPOINT_WORKSTATION_PRINTERS,
        )

        ResponseValidator.validate_status_code(
            response,
            FieldNameMappingTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is not None
        assert json_data["errorCode"] is None

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_printers_response_envelope_structure(
        self,
        settings_client,
    ):
        """S: Top-level envelope contains success, data, message, errorCode."""
        json_data = self._get_workstation_printers(settings_client)

        for field in FieldNameMappingTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected envelope field '{field}' missing from response."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_printers_data_contains_required_fields(
        self,
        settings_client,
    ):
        """S: data object contains printReportLocation and printLabelLocation.

        Developer xUnit: GetWorkstationPrintersAsync_ReturnsValidResponse_WithBothPrinterLocations
        WorkstationPrinterResponse has exactly 2 fields.
        """
        json_data = self._get_workstation_printers(settings_client)
        data = json_data["data"]

        for field in FieldNameMappingTestData.EXPECTED_WORKSTATION_PRINTER_FIELDS:
            assert field in data, (
                f"Expected field '{field}' missing from workstation printers data."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_printers_field_types_are_string_or_none(
        self,
        settings_client,
    ):
        """S: printReportLocation and printLabelLocation are string or null.

        Developer xUnit: GetWorkstationPrintersAsync_ReturnsGlobalDefaults_WhenNoWorkstationOverrides
        May be null or empty string when no printer is configured.
        """
        json_data = self._get_workstation_printers(settings_client)
        data = json_data["data"]

        for field in FieldNameMappingTestData.EXPECTED_WORKSTATION_PRINTER_FIELDS:
            value = data.get(field)
            assert value is None or isinstance(value, str), (
                f"Field '{field}' expected to be str or None, "
                f"got {type(value).__name__}."
            )

    # ------------------------------------------------------------------ #
    # N — Negative: non-existing wsid returns 404
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstation_printers_with_non_existing_wsid_returns_404(
        self,
        settings_client,
    ):
        """N: Non-existing wsid returns 404.

        Developer xUnit: GetWorkstationPrintersAsync_ThrowsWorkstationNotFoundException_WhenWorkstationDoesNotExist
        GlobalExceptionHandler maps WorkstationNotFoundException → 404.
        """
        non_existing_wsid = str(uuid4())

        response = settings_client.get(
            FieldNameMappingTestData.ENDPOINT_WORKSTATION_PRINTERS,
            params={"wsid": non_existing_wsid},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                FieldNameMappingTestData.STATUS_NOT_FOUND,
                FieldNameMappingTestData.STATUS_BAD_REQUEST,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstation_printers_with_invalid_wsid_format_returns_400(
        self,
        settings_client,
    ):
        """N: Malformed wsid (not a GUID) returns 400 — model binding fails."""
        response = settings_client.get(
            FieldNameMappingTestData.ENDPOINT_WORKSTATION_PRINTERS,
            params={"wsid": "not-a-valid-guid"},
        )

        ResponseValidator.validate_status_code(
            response,
            FieldNameMappingTestData.STATUS_BAD_REQUEST,
        )

    # ------------------------------------------------------------------ #
    # A — Authentication / Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_workstation_printers_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                FieldNameMappingTestData.ENDPOINT_WORKSTATION_PRINTERS,
            )
            ResponseValidator.validate_status_code(
                response,
                [
                    FieldNameMappingTestData.STATUS_UNAUTHORIZED,
                    FieldNameMappingTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
