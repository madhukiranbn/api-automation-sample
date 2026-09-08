"""
Test cases for GET BulkZone Saved API.

GET /api/settings/workstations/bulk-zone

Base URL: config.base_url_settings_qa
WorkstationId: resolved from JWT claims.

Response: ApiResponse<IReadOnlyList<BulkZoneItem>>
  - success=true
  - data: list of { zone: string } objects (saved zones for this workstation)
  - message: null
  - errorCode: null

Backend evidence (BulkZonesControllerTests.cs):
  GetSelectedZones:
    H: Returns200_WhenSucceeds → COVERED
    H: DelegatesToService     → NOT_APPLICABLE (infra)

Probe (2026-08-24): data: [] (no zones saved for QA JWT workstation — expected).
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkzone_test_data import BulkZoneTestData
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


@pytest.mark.endpoint("GET /api/settings/workstations/bulk-zone")
@pytest.mark.service("BulkPro")
class TestBulkZoneSavedGetAPI:
    """Tests for GET /api/settings/workstations/bulk-zone."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_zone_saved_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET returns 200, success=true, data is a list (empty or populated)."""
        response = settings_client.get(BulkZoneTestData.ENDPOINT_BULK_ZONE)

        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True
        assert isinstance(json_data["data"], list)
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_zone_saved_response_envelope_structure(self, settings_client):
        """S: Response envelope contains success, data, message, errorCode."""
        response = settings_client.get(BulkZoneTestData.ENDPOINT_BULK_ZONE)
        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in BulkZoneTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_zone_saved_data_is_list(self, settings_client):
        """S: data is a list (may be empty for a fresh workstation context)."""
        response = settings_client.get(BulkZoneTestData.ENDPOINT_BULK_ZONE)
        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_zone_saved_items_have_zone_field(self, settings_client):
        """S: Each item in data has a 'zone' field (string).

        Only validates if data is non-empty; probe showed empty list for QA JWT workstation.
        """
        response = settings_client.get(BulkZoneTestData.ENDPOINT_BULK_ZONE)
        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        items = json_data["data"]
        for item in items:
            for field in BulkZoneTestData.EXPECTED_SAVED_ZONE_FIELDS:
                assert field in item, f"Expected field '{field}' missing from BulkZoneItem."
            assert isinstance(item["zone"], str), "zone should be a string."

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_bulk_zone_saved_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(BulkZoneTestData.ENDPOINT_BULK_ZONE)
            ResponseValidator.validate_status_code(
                response,
                [BulkZoneTestData.STATUS_UNAUTHORIZED, BulkZoneTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
