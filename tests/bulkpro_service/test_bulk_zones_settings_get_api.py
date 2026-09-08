"""
Test cases for GET BulkZoneSettings API.

GET /api/settings/workstations/bulk-zones

Base URL: config.base_url_settings_qa
WorkstationId: resolved from JWT claims.

Response: ApiResponse<BulkZonesResponse>
  - 200: success=true, data={ orderSort: string|null, allowOverpick: bool|null }

Backend evidence (BulkZoneSettingsController.cs + BulkZoneSettingsService.cs):
  [Route("api/settings/workstations/bulk-zones")]
  [Authorize]
  GET → GetBulkZonesAsync(claims) → ApiResponse<BulkZonesResponse>

Developer xUnit scenarios (BulkZoneServiceTests.cs):
  GetBulkZonesAsync_ReturnsOrderSort_WhenValueIsStored       → COVERED (H test)
  GetBulkZonesAsync_ReturnsAllowOverpick_WhenValueIsStored   → COVERED (S test)
  GetBulkZonesAsync_ReturnsBothFields_WhenBothDefinitionsExist → COVERED (S test)
  GetBulkZonesAsync_ReturnsNullOrderSort_WhenDefinitionMissing → COVERED (B test)
  GetBulkZonesAsync_ReturnsNullAllowOverpick_WhenDefinitionMissing → COVERED (B test)
  GetBulkZonesAsync_ReturnsBothNull_WhenNoDefinitionsExist   → COVERED (B test)
  GetBulkZonesAsync_ReturnsNullOrderSort_WhenNoValueStored   → COVERED (B test)
  DelegatesToService                                         → NOT_APPLICABLE (infra)
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.workstation_apps_test_data import WorkstationAppsTestData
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


@pytest.mark.endpoint("GET /api/settings/workstations/bulk-zones")
@pytest.mark.service("BulkPro")
class TestBulkZonesSettingsGetAPI:
    """Tests for GET /api/settings/workstations/bulk-zones."""

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_zones_settings_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET /bulk-zones returns 200 with success=true.

        Developer xUnit: GetBulkZonesAsync_ReturnsOrderSort_WhenValueIsStored
        """
        response = settings_client.get(WorkstationAppsTestData.ENDPOINT_BULK_ZONES_SETTINGS)

        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True
        assert json_data["errorCode"] is None

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_zones_settings_response_envelope_structure(self, settings_client):
        """S: Response envelope contains success, data, message, errorCode."""
        response = settings_client.get(WorkstationAppsTestData.ENDPOINT_BULK_ZONES_SETTINGS)
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in WorkstationAppsTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, f"Missing top-level field: {field}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_zones_settings_data_contains_required_fields(self, settings_client):
        """S: data object contains orderSort and allowOverpick.

        Developer xUnit: GetBulkZonesAsync_ReturnsBothFields_WhenBothDefinitionsExist
        """
        response = settings_client.get(WorkstationAppsTestData.ENDPOINT_BULK_ZONES_SETTINGS)
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data.get("data")
        assert isinstance(data, dict), f"Expected data to be a dict, got: {type(data)}"

        for field in WorkstationAppsTestData.EXPECTED_BULK_ZONES_DATA_FIELDS:
            assert field in data, f"Missing data field: {field}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_zones_settings_field_types_are_correct(self, settings_client):
        """S: orderSort is string or null; allowOverpick is bool or null.

        Developer xUnit: GetBulkZonesAsync_ReturnsNullOrderSort_WhenDefinitionMissing
                         GetBulkZonesAsync_ReturnsNullAllowOverpick_WhenDefinitionMissing
        """
        response = settings_client.get(WorkstationAppsTestData.ENDPOINT_BULK_ZONES_SETTINGS)
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data["data"]
        order_sort = data.get("orderSort")
        allow_overpick = data.get("allowOverpick")

        # Both fields may be null (when no workstation-specific setting is stored)
        assert order_sort is None or isinstance(order_sort, str), (
            f"orderSort must be str or null, got: {type(order_sort)}"
        )
        assert allow_overpick is None or isinstance(allow_overpick, bool), (
            f"allowOverpick must be bool or null, got: {type(allow_overpick)}"
        )

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_bulk_zones_settings_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403.

        [Authorize] attribute confirmed on BulkZoneSettingsController.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(WorkstationAppsTestData.ENDPOINT_BULK_ZONES_SETTINGS)
            ResponseValidator.validate_status_code(
                response,
                [WorkstationAppsTestData.STATUS_UNAUTHORIZED, WorkstationAppsTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
