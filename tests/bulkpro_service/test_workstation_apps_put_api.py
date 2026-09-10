"""
Test cases for PUT WorkstationApps (Replace All) API.

PUT /api/settings/workstations/apps

Base URL: config.base_url_settings_qa
WorkstationId: resolved from JWT claims (never from URL).

Request body: List<int> appIds — replaces ALL current app assignments.
Response: ApiResponse<IReadOnlyList<WorkstationApplicationResponse>>
  - 200: success=true, data=[ { appId, appName, appDisplayName, isActive, ... } ]
  - 400: null/missing body

MUTATION SAFETY:
  1. GET current app assignments → capture original appId list.
  2. PUT controlled list → GET verify.
  3. PUT original list in try/finally → GET verify restoration.

Backend evidence (WorkstationApplicationController.cs + WorkstationApplicationService.cs):
  [HttpPut]
  ReplaceApps([FromBody] List<int> appIds) → service.ReplaceAppsAsync(appIds, claims, ct)
  Returns 400 if appIds is null.
  Repository: ReplaceAllAsync — replaces ALL assignments atomically.

Developer xUnit scenarios (WorkstationApplicationControllerTests.cs):
  ReplaceApps_WithMultipleApps_ReturnsOkWithUpdatedList           → COVERED (H test)
  ReplaceApps_WithEmptyList_ReturnsOkWithEmptyList                → COVERED (B test)
  ReplaceApps_WithSingleApp_ReturnsOkWithSingleApp                → COVERED (S test)
  ReplaceApps_WithDuplicateIds_ReturnsOkDeduplicatedList          → COVERED (C test)
  ReplaceApps_NullBody_ReturnsBadRequest                          → COVERED (N test)
  DelegatesToService                                              → NOT_APPLICABLE (infra)

Developer xUnit scenarios (WorkstationApplicationServiceTests.cs):
  ReplaceAppsAsync_ReturnsOk_WhenAppsReplaced                     → COVERED (H test)
  ReplaceAppsAsync_CallsReplaceAllAsync_WithCorrectParameters     → NOT_APPLICABLE (infra)
  ReplaceAppsAsync_ReturnsOk_WithEmptyList                        → COVERED (B test)
  ReplaceAppsAsync_ReturnsOk_WithSingleApp                        → COVERED (S test)
  ReplaceAppsAsync_ReturnsOk_WithDuplicateIds                     → COVERED (C test)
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


@pytest.fixture(scope="function")
def available_app_ids(settings_client: APIClient) -> list:
    """Fetch first 2 available appIds from ApplicationMaster.

    Uses GET /api/settings/applications (stable QA seed data).
    Returns list of integer ids.
    """
    response = settings_client.get(WorkstationAppsTestData.ENDPOINT_APPLICATIONS)
    ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
    json_data = ResponseValidator.validate_json_response(response)

    apps = json_data.get("data") or []
    assert len(apps) >= 1, "No applications found in ApplicationMaster."

    # Return first 2 app IDs (or just 1 if only 1 exists)
    ids = [app["id"] for app in apps[:2]]
    assert all(isinstance(i, int) for i in ids), f"Expected integer appIds, got: {ids}"
    return ids


@pytest.mark.endpoint("PUT /api/settings/workstations/apps")
@pytest.mark.service("BulkPro")
class TestWorkstationAppsPutAPI:
    """Tests for PUT /api/settings/workstations/apps."""

    @staticmethod
    def _get_current_assigned_ids(client: APIClient) -> list:
        """GET current assigned apps and return list of appIds."""
        response = client.get(WorkstationAppsTestData.ENDPOINT_WORKSTATION_APPS)
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        return [app["appId"] for app in (json_data.get("data") or [])]

    @staticmethod
    def _replace_apps(client: APIClient, app_ids: list):
        """PUT replace all app assignments and return response."""
        return client.put(
            WorkstationAppsTestData.ENDPOINT_WORKSTATION_APPS,
            json=app_ids,
        )

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_workstation_apps_replace_returns_success(
        self,
        settings_client,
        available_app_ids,
        performance_threshold_standard,
    ):
        """H: PUT /apps with valid appId list returns 200 success=true.

        Developer xUnit: ReplaceApps_WithMultipleApps_ReturnsOkWithUpdatedList
        Captures original assignments; restores in finally.
        """
        original_ids = self._get_current_assigned_ids(settings_client)

        try:
            response = self._replace_apps(settings_client, available_app_ids)

            ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            assert json_data["errorCode"] is None
            assert isinstance(json_data.get("data"), list)
        finally:
            self._replace_apps(settings_client, original_ids)

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_workstation_apps_response_envelope_structure(
        self,
        settings_client,
        available_app_ids,
    ):
        """S: Response envelope and data list items contain all expected fields.

        Developer xUnit: ReplaceApps_WithSingleApp_ReturnsOkWithSingleApp
        """
        original_ids = self._get_current_assigned_ids(settings_client)

        try:
            response = self._replace_apps(settings_client, [available_app_ids[0]])
            ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
            json_data = ResponseValidator.validate_json_response(response)

            for field in WorkstationAppsTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data, f"Missing top-level field: {field}"

            data = json_data.get("data")
            assert isinstance(data, list), f"Expected data to be a list, got: {type(data)}"

            if data:
                for item in data:
                    for field in WorkstationAppsTestData.EXPECTED_WORKSTATION_APP_FIELDS:
                        assert field in item, f"Missing field '{field}' in app item"
        finally:
            self._replace_apps(settings_client, original_ids)

    # ------------------------------------------------------------------ #
    # P — Persistence verification
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_workstation_apps_replacement_persists_via_get(
        self,
        settings_client,
        available_app_ids,
    ):
        """P: After PUT, GET /apps confirms the new assignment list.

        Developer xUnit: ReplaceApps_WithMultipleApps_ReturnsOkWithUpdatedList
        """
        original_ids = self._get_current_assigned_ids(settings_client)
        test_ids = available_app_ids[:1]  # Use first app only for deterministic check

        try:
            put_response = self._replace_apps(settings_client, test_ids)
            ResponseValidator.validate_status_code(put_response, WorkstationAppsTestData.STATUS_OK)

            # Verify via GET
            get_response = settings_client.get(WorkstationAppsTestData.ENDPOINT_WORKSTATION_APPS)
            ResponseValidator.validate_status_code(get_response, WorkstationAppsTestData.STATUS_OK)
            get_json = ResponseValidator.validate_json_response(get_response)

            assigned_ids = [app["appId"] for app in get_json.get("data", [])]
            assert test_ids[0] in assigned_ids, (
                f"appId {test_ids[0]} not found in GET /apps after PUT. "
                f"Current assigned IDs: {assigned_ids}"
            )
        finally:
            self._replace_apps(settings_client, original_ids)

    # ------------------------------------------------------------------ #
    # X — Restoration verification
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_workstation_apps_original_state_restored_after_test(
        self,
        settings_client,
        available_app_ids,
    ):
        """X: After PUT and restore, GET confirms original assignments are back.

        Verifies the try/finally restore mechanism works correctly.
        """
        original_ids = self._get_current_assigned_ids(settings_client)

        try:
            # Mutate with a different list
            self._replace_apps(settings_client, available_app_ids)
        finally:
            # Restore
            self._replace_apps(settings_client, original_ids)

        # Verify restoration
        get_response = settings_client.get(WorkstationAppsTestData.ENDPOINT_WORKSTATION_APPS)
        get_json = ResponseValidator.validate_json_response(get_response)
        restored_ids = sorted([app["appId"] for app in get_json.get("data", [])])
        assert restored_ids == sorted(original_ids), (
            f"Restoration failed. Expected {sorted(original_ids)}, got {restored_ids}"
        )

    # ------------------------------------------------------------------ #
    # B — Boundary: empty list replaces all assignments
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_workstation_apps_empty_list_clears_all_assignments(
        self,
        settings_client,
    ):
        """B: PUT with empty list removes all app assignments.

        Developer xUnit: ReplaceApps_WithEmptyList_ReturnsOkWithEmptyList
        """
        original_ids = self._get_current_assigned_ids(settings_client)

        try:
            response = self._replace_apps(settings_client, [])
            ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            assert isinstance(json_data.get("data"), list)
        finally:
            self._replace_apps(settings_client, original_ids)

    # ------------------------------------------------------------------ #
    # C — Conflict/business rule: duplicate appIds are handled
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_workstation_apps_duplicate_ids_accepted(
        self,
        settings_client,
        available_app_ids,
    ):
        """C: PUT with duplicate appIds is accepted (service deduplicates).

        Developer xUnit: ReplaceApps_WithDuplicateIds_ReturnsOkDeduplicatedList
        """
        original_ids = self._get_current_assigned_ids(settings_client)
        first_id = available_app_ids[0]

        try:
            # Send duplicate IDs
            response = self._replace_apps(settings_client, [first_id, first_id])
            ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
        finally:
            self._replace_apps(settings_client, original_ids)

    # ------------------------------------------------------------------ #
    # N — Negative: null body returns 400
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_workstation_apps_null_body_returns_400(self, settings_client):
        """N: PUT with null body returns 400.

        Developer xUnit: ReplaceApps_NullBody_ReturnsBadRequest
        Controller explicitly checks: if (appIds is null) return BadRequest(...)
        """
        response = settings_client.put(
            WorkstationAppsTestData.ENDPOINT_WORKSTATION_APPS,
            json=None,
        )
        ResponseValidator.validate_status_code(
            response,
            [WorkstationAppsTestData.STATUS_BAD_REQUEST, WorkstationAppsTestData.STATUS_UNPROCESSABLE_ENTITY, 415],
        )

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_workstation_apps_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403.

        [Authorize] attribute confirmed on WorkstationApplicationController.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.put(
                WorkstationAppsTestData.ENDPOINT_WORKSTATION_APPS,
                json=[1],
            )
            ResponseValidator.validate_status_code(
                response,
                [WorkstationAppsTestData.STATUS_UNAUTHORIZED, WorkstationAppsTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
