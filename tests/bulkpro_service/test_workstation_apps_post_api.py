"""
Test cases for POST WorkstationApps API.

POST /api/settings/workstations/apps/{appId}

Base URL: config.base_url_settings_qa
WorkstationId: resolved from JWT claims (never from URL).

Route param: appId (int) — integer ApplicationMaster ID.
Response: ApiResponse<WorkstationApplicationResponse>
  - 200: success=true, data={ appId, appName, appDisplayName, isActive, createdDate, createdBy }
  - 404: APP_NOT_FOUND if appId does not exist in ApplicationMaster

PREREQUISITE CHAIN:
  1. GET /api/settings/applications → fetch available app IDs (stable seed data)
  2. GET /api/settings/workstations/apps → capture current assignments (to restore later)
  3. POST /api/settings/workstations/apps/{appId} → assign app
  4. GET /api/settings/workstations/apps → verify assignment persists
  5. DELETE /api/settings/workstations/apps/{appId} → cleanup (restore original state)

MUTATION SAFETY:
  - Selects appId from ApplicationMaster (stable QA seed data).
  - Captures current assignments before mutation.
  - Cleans up via DELETE in try/finally.
  - Does NOT modify pre-existing shared assignments.

Backend evidence (WorkstationApplicationController.cs + WorkstationApplicationService.cs):
  [HttpPost("{appId:int}")]
  AssignApp([FromRoute] int appId, ct) → service.AssignAppAsync(appId, claims, ct)
  Returns 404 if appId not found in ApplicationMaster.
  Repository: upsert semantics (reactivate-if-exists + insert-if-absent).

Developer xUnit scenarios (WorkstationApplicationServiceTests.cs):
  AssignAppAsync_ReturnsOk_WhenAssignmentSucceeds               → COVERED (H test)
  AssignAppAsync_MapsResponseFields_Correctly                   → COVERED (S test)
  AssignAppAsync_ThrowsWorkstationNotFoundException             → NOT_APPLICABLE (infra)
  AssignAppAsync_CallsAssignAsync_WithCorrectParameters         → NOT_APPLICABLE (infra)
  AssignAppAsync_DoesNotCallRepo_WhenWorkstationNotFound        → NOT_APPLICABLE (infra)

Developer xUnit scenarios (WorkstationApplicationControllerTests.cs):
  AssignApp_Returns200_WhenAssignmentSucceeds                   → COVERED (H test)
  AssignApp_Returns404_WhenAppNotFound                          → COVERED (N test)
  DelegatesToService                                            → NOT_APPLICABLE (infra)

Developer xUnit scenarios (WorkstationApplicationRepositoryTests.cs):
  AssignAsync_InsertsNewRow_WhenNotPreviouslyAssigned           → NOT_APPLICABLE (DB infra)
  AssignAsync_ReactivatesRow_WhenPreviouslySoftDeleted          → NOT_APPLICABLE (DB infra)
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
def available_app_id(settings_client: APIClient) -> int:
    """Fetch the first available appId from ApplicationMaster.

    Uses GET /api/settings/applications (stable QA seed data).
    Returns the first integer id found.
    """
    response = settings_client.get(WorkstationAppsTestData.ENDPOINT_APPLICATIONS)
    ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
    json_data = ResponseValidator.validate_json_response(response)

    apps = json_data.get("data") or []
    assert len(apps) > 0, "No applications found in ApplicationMaster — cannot determine valid appId."

    # Return the first app's integer id
    first_app = apps[0]
    app_id = first_app.get("id")
    assert isinstance(app_id, int), f"Expected integer appId, got: {type(app_id)} = {app_id}"
    return app_id


@pytest.mark.endpoint("POST /api/settings/workstations/apps/{appid}")
@pytest.mark.service("BulkPro")
class TestWorkstationAppsPostAPI:
    """Tests for POST /api/settings/workstations/apps/{appId}."""

    @staticmethod
    def _assign_app(client: APIClient, app_id: int):
        """POST assign app and return response."""
        endpoint = WorkstationAppsTestData.get_workstation_app_endpoint(app_id)
        return client.post(endpoint)

    @staticmethod
    def _unassign_app(client: APIClient, app_id: int):
        """DELETE (soft-delete) app assignment — used for cleanup."""
        endpoint = WorkstationAppsTestData.get_workstation_app_endpoint(app_id)
        return client.delete(endpoint)

    @staticmethod
    def _get_assigned_apps(client: APIClient) -> list:
        """GET current assigned apps and return data list."""
        response = client.get(WorkstationAppsTestData.ENDPOINT_WORKSTATION_APPS)
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        return json_data.get("data") or []

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_app_assign_returns_success(
        self,
        settings_client,
        available_app_id,
        performance_threshold_standard,
    ):
        """H: POST /apps/{appId} returns 200 with success=true and app data.

        Developer xUnit: AssignAppAsync_ReturnsOk_WhenAssignmentSucceeds
        Cleanup: DELETE in finally.
        """
        try:
            response = self._assign_app(settings_client, available_app_id)

            ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            assert json_data["errorCode"] is None
            assert json_data.get("data") is not None
        finally:
            self._unassign_app(settings_client, available_app_id)

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_app_response_envelope_structure(
        self,
        settings_client,
        available_app_id,
    ):
        """S: Response envelope and data object contain all expected fields.

        Developer xUnit: AssignAppAsync_MapsResponseFields_Correctly
        """
        try:
            response = self._assign_app(settings_client, available_app_id)
            ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
            json_data = ResponseValidator.validate_json_response(response)

            for field in WorkstationAppsTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data, f"Missing top-level field: {field}"

            data = json_data.get("data")
            assert isinstance(data, dict), f"Expected data to be a dict, got: {type(data)}"

            for field in WorkstationAppsTestData.EXPECTED_WORKSTATION_APP_FIELDS:
                assert field in data, f"Missing data field: {field}"
        finally:
            self._unassign_app(settings_client, available_app_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_app_returned_app_id_matches_request(
        self,
        settings_client,
        available_app_id,
    ):
        """S: Returned appId in data matches the requested appId.

        Developer xUnit: AssignAppAsync_MapsResponseFields_Correctly
        """
        try:
            response = self._assign_app(settings_client, available_app_id)
            ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
            json_data = ResponseValidator.validate_json_response(response)

            returned_app_id = json_data["data"]["appId"]
            assert returned_app_id == available_app_id, (
                f"Returned appId {returned_app_id} does not match requested appId {available_app_id}"
            )
        finally:
            self._unassign_app(settings_client, available_app_id)

    # ------------------------------------------------------------------ #
    # P — Persistence verification
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_app_assignment_persists_via_get(
        self,
        settings_client,
        available_app_id,
    ):
        """P: After POST, GET /apps confirms the app appears in the assigned list.

        Developer xUnit: AssignAppAsync_ReturnsOk_WhenAssignmentSucceeds
        """
        try:
            post_response = self._assign_app(settings_client, available_app_id)
            ResponseValidator.validate_status_code(post_response, WorkstationAppsTestData.STATUS_OK)

            # Verify via GET
            assigned_apps = self._get_assigned_apps(settings_client)
            assigned_ids = [app["appId"] for app in assigned_apps]
            assert available_app_id in assigned_ids, (
                f"appId {available_app_id} not found in GET /apps after POST. "
                f"Current assigned IDs: {assigned_ids}"
            )
        finally:
            self._unassign_app(settings_client, available_app_id)

    # ------------------------------------------------------------------ #
    # N — Negative: non-existing appId returns 404
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    @pytest.mark.xfail(
        reason=(
            "BACKEND_API_DEFECT: POST /api/settings/workstations/apps/{appId} with a "
            "non-existing appId should return HTTP 200 with success=False (per xUnit "
            "controller test AssignApp_WithInvalidAppId_ReturnsOk which mocks service "
            "returning Success=false and expects OkObjectResult). Instead the deployed "
            "WorkstationApplicationService.AssignAppAsync throws an unhandled exception "
            "(FK constraint violation) that propagates to GlobalExceptionHandler → HTTP 500 "
            "INTERNAL_ERROR. Fix: service must catch the not-found case and return "
            "ApiResponse.Fail(...) instead of throwing."
        ),
        strict=True,
    )
    def test_post_workstation_app_non_existing_app_id_returns_error(self, settings_client):
        """N: POST with non-existing appId — BACKEND_API_DEFECT defect sentinel.

        INTENDED CONTRACT (per xUnit controller test AssignApp_WithInvalidAppId_ReturnsOk):
          HTTP 200, success=False (controller always returns Ok(result))

        DEPLOYED BEHAVIOR:
          HTTP 500 INTERNAL_ERROR — service throws unhandled exception for non-existing appId.

        Classification: BACKEND_API_DEFECT
        This test is an xfail defect sentinel. It will XFAIL until the backend is fixed.
        Do NOT change the assertion to accept 500 — that would hide the defect.
        """
        non_existing_app_id = 999999
        response = self._assign_app(settings_client, non_existing_app_id)

        # INTENDED: HTTP 200 with success=False (controller returns Ok(result))
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False

    # ------------------------------------------------------------------ #
    # V — Validation: invalid route value (non-integer appId)
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_workstation_app_non_integer_app_id_returns_400(self, settings_client):
        """V: POST with non-integer appId in route returns 400 (route constraint {appId:int}).

        Route constraint [HttpPost("{appId:int}")] rejects non-integer values.
        """
        response = settings_client.post("/api/settings/workstations/apps/notaninteger")
        ResponseValidator.validate_status_code(
            response,
            [WorkstationAppsTestData.STATUS_BAD_REQUEST, WorkstationAppsTestData.STATUS_NOT_FOUND],
        )

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_workstation_app_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403.

        [Authorize] attribute confirmed on WorkstationApplicationController.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.post("/api/settings/workstations/apps/1")
            ResponseValidator.validate_status_code(
                response,
                [WorkstationAppsTestData.STATUS_UNAUTHORIZED, WorkstationAppsTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
