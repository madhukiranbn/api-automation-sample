"""
Test cases for GET WorkstationApps API.

GET /api/settings/workstations/apps

Base URL: config.base_url_settings_qa
WorkstationId: resolved from JWT claims (never from URL).

Response: ApiResponse<IReadOnlyList<WorkstationApplicationResponse>>
  - 200: success=true, data=[ { appId, appName, appDisplayName, isActive, createdDate, createdBy } ]
  - data may be an empty list if no apps are assigned to this workstation.

Backend evidence (WorkstationApplicationController.cs):
  [Route("api/settings/workstations/apps")]
  [Authorize]
  [HttpGet]
  GetAssignedApps(ct) → service.GetAssignedAppsAsync(claims, ct)

Developer xUnit scenarios (WorkstationApplicationServiceTests.cs):
  GetAssignedAppsAsync_ReturnsOk_WithMappedApps_WhenWorkstationExists → COVERED (H test)
  GetAssignedAppsAsync_ReturnsEmptyList_WhenNoAppsAssigned           → COVERED (B test)
  GetAssignedAppsAsync_MapsAllResponseFields_Correctly               → COVERED (S test)
  GetAssignedAppsAsync_UsesTenantIdAndWorkstationIdFromClaims        → NOT_APPLICABLE (infra)
  GetAssignedAppsAsync_DoesNotCallRepo_WhenWorkstationNotFound       → NOT_APPLICABLE (infra)
  GetAssignedAppsAsync_ThrowsWorkstationNotFoundException            → NOT_APPLICABLE (infra — exception maps to HTTP error)
  GetAssignedAppsAsync_MapsNullAppName_ToEmptyString                 → NOT_APPLICABLE (infra)

Developer xUnit scenarios (WorkstationApplicationControllerTests.cs):
  GetAssignedApps_Returns200_WithApps                                → COVERED (H test)
  GetAssignedApps_Returns200_WithEmptyList                           → COVERED (B test)
  DelegatesToService                                                 → NOT_APPLICABLE (infra)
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


@pytest.mark.endpoint("GET /api/settings/workstations/apps")
@pytest.mark.service("BulkPro")
class TestWorkstationAppsGetAPI:
    """Tests for GET /api/settings/workstations/apps."""

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_apps_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET /apps returns 200 with success=true and data as list.

        Developer xUnit: GetAssignedAppsAsync_ReturnsOk_WithMappedApps_WhenWorkstationExists
        """
        response = settings_client.get(WorkstationAppsTestData.ENDPOINT_WORKSTATION_APPS)

        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True
        assert json_data["errorCode"] is None
        assert isinstance(json_data.get("data"), list), (
            f"Expected data to be a list, got: {type(json_data.get('data'))}"
        )

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_apps_response_envelope_structure(self, settings_client):
        """S: Response envelope contains success, data, message, errorCode."""
        response = settings_client.get(WorkstationAppsTestData.ENDPOINT_WORKSTATION_APPS)
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in WorkstationAppsTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, f"Missing top-level field: {field}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_apps_items_have_required_fields(self, settings_client):
        """S: Each item in data list has all required fields.

        Developer xUnit: GetAssignedAppsAsync_MapsAllResponseFields_Correctly
        Skips assertion if no apps are assigned (empty list is valid).
        """
        response = settings_client.get(WorkstationAppsTestData.ENDPOINT_WORKSTATION_APPS)
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        items = json_data.get("data", [])
        if not items:
            pytest.skip("No apps assigned to this workstation — empty list is valid (B scenario).")

        for item in items:
            for field in WorkstationAppsTestData.EXPECTED_WORKSTATION_APP_FIELDS:
                assert field in item, f"Missing field '{field}' in app item: {item}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_apps_field_types_are_correct(self, settings_client):
        """S: Each item has correct field types.

        Developer xUnit: GetAssignedAppsAsync_MapsAllResponseFields_Correctly
        """
        response = settings_client.get(WorkstationAppsTestData.ENDPOINT_WORKSTATION_APPS)
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        items = json_data.get("data", [])
        if not items:
            pytest.skip("No apps assigned to this workstation — field type check requires at least one item.")

        for item in items:
            assert isinstance(item["appId"], int), f"appId must be int, got: {type(item['appId'])}"
            assert isinstance(item["appName"], str), f"appName must be str, got: {type(item['appName'])}"
            assert isinstance(item["appDisplayName"], str), f"appDisplayName must be str, got: {type(item['appDisplayName'])}"
            assert isinstance(item["isActive"], bool), f"isActive must be bool, got: {type(item['isActive'])}"
            assert isinstance(item["createdDate"], str), f"createdDate must be str (ISO 8601), got: {type(item['createdDate'])}"
            assert isinstance(item["createdBy"], str), f"createdBy must be str (UUID), got: {type(item['createdBy'])}"

    # ------------------------------------------------------------------ #
    # B — Boundary: empty list is valid
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstation_apps_data_is_list_even_when_empty(self, settings_client):
        """B: data is always a list (may be empty when no apps assigned).

        Developer xUnit: GetAssignedAppsAsync_ReturnsEmptyList_WhenNoAppsAssigned
        """
        response = settings_client.get(WorkstationAppsTestData.ENDPOINT_WORKSTATION_APPS)
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data.get("data"), list), (
            f"data must always be a list (empty or populated), got: {type(json_data.get('data'))}"
        )

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_workstation_apps_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403.

        [Authorize] attribute confirmed on WorkstationApplicationController.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(WorkstationAppsTestData.ENDPOINT_WORKSTATION_APPS)
            ResponseValidator.validate_status_code(
                response,
                [WorkstationAppsTestData.STATUS_UNAUTHORIZED, WorkstationAppsTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
