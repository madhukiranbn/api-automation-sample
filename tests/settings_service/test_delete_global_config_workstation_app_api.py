"""
Test cases for DELETE GlobalConfig Workstation App API.

DELETE /api/global-config/workstations/{workstationId}

Base URL: config.base_url_settings_qa

Query param: appName (string, optional)
  - appName provided → unassign a single app by name
  - appName omitted/null → bulk-deactivate ALL apps from the workstation

Response: ApiResponse<WorkstationAppAssignmentResponse>
  - success=true
  - data: { wsid: Guid, appId: int?, appName: string? }
  - message: "App removed from workstation." (single) or "All apps removed from workstation." (bulk)
  - errorCode: null

Backend evidence (GlobalConfigServiceTests.cs):
  UnassignWorkstationAppAsync:
    H: RemovesSingleApp_WhenAppNameProvided                     → COVERED
    H: ReturnsSuccess_WhenNoAppsAreActive (bulk, idempotent)    → COVERED
    N: ReturnsFail_WhenAppNameProvidedButNotAssigned            → COVERED
    N: ReturnsFail_WhenAppNameNotFoundInMaster                  → COVERED
    N: ReturnsFail_WhenRepositoryThrows                         → NOT_APPLICABLE (infra)

Setup:
  POST /api/workstations → create automation workstation → capture id
  POST /api/global-config/workstations/{id}/apps?appName=BulkTransactions → assign
  DELETE /api/global-config/workstations/{id}?appName=BulkTransactions → unassign (test)
  Teardown: DELETE /api/workstations/{id}

Cleanup verification (X):
  After unassign, GET /api/global-config/workstations/{id}/apps confirms app is gone.
"""

import pytest
from uuid import uuid4

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.global_config_workstation_test_data import (
    GlobalConfigWorkstationTestData,
)
from test_data.settings_service.workstation_test_data import WorkstationTestData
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
def created_workstation_id(settings_client: APIClient) -> str:
    """Create an automation-owned workstation and yield its ID. Delete on teardown."""
    payload = {
        "workstationCode": GlobalConfigWorkstationTestData.generate_unique_workstation_code(),
        "workstationName": "AUTO_GlobalConfig_Test",
        "isLogixProWS": True,
        "isBulkProWS": False,
    }
    response = settings_client.post(
        WorkstationTestData.ENDPOINT_WORKSTATIONS,
        json=payload,
    )
    ResponseValidator.validate_status_code(
        response,
        [WorkstationTestData.STATUS_OK, WorkstationTestData.STATUS_CREATED],
    )
    json_data = ResponseValidator.validate_json_response(response)
    workstation_id = json_data["data"]["id"]

    yield workstation_id

    # Teardown: delete the automation workstation
    try:
        delete_endpoint = WorkstationTestData.get_workstation_endpoint(workstation_id)
        settings_client.delete(delete_endpoint)
    except Exception:
        pass  # Best-effort cleanup


@pytest.mark.endpoint("DELETE /api/global-config/workstations/{workstationId}")
@pytest.mark.service("Settings")
class TestDeleteGlobalConfigWorkstationAppAPI:
    """Tests for DELETE /api/global-config/workstations/{workstationId}."""

    @staticmethod
    def _assign_app(
        settings_client: APIClient,
        workstation_id: str,
        app_name: str,
    ) -> None:
        """Assign an app to a workstation (setup helper)."""
        endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
            workstation_id,
        )
        response = settings_client.post(endpoint, params={"appName": app_name})
        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )

    @staticmethod
    def _unassign_app(
        settings_client: APIClient,
        workstation_id: str,
        app_name: str | None = None,
    ):
        """Unassign an app from a workstation and return the response."""
        endpoint = GlobalConfigWorkstationTestData.get_unassign_app_endpoint(
            workstation_id,
        )
        params = {"appName": app_name} if app_name is not None else {}
        return settings_client.delete(endpoint, params=params)

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_app_single_returns_success(
        self,
        settings_client,
        created_workstation_id,
        performance_threshold_standard,
    ):
        """H: DELETE with appName unassigns a single app — returns 200, success=true.

        Developer xUnit: UnassignWorkstationAppAsync_RemovesSingleApp_WhenAppNameProvided
        """
        # Setup: assign the app first
        self._assign_app(
            settings_client,
            created_workstation_id,
            GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
        )

        response = self._unassign_app(
            settings_client,
            created_workstation_id,
            GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
        )

        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["errorCode"] is None
        assert json_data["message"] == GlobalConfigWorkstationTestData.MSG_APP_REMOVED

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_app_bulk_null_returns_success(
        self,
        settings_client,
        created_workstation_id,
    ):
        """H: DELETE without appName bulk-deactivates all apps — idempotent.

        Developer xUnit: UnassignWorkstationAppAsync_ReturnsSuccess_WhenNoAppsAreActive
        Even with no apps assigned, bulk deactivate returns success.
        """
        # No setup needed — a fresh workstation has no apps
        response = self._unassign_app(
            settings_client,
            created_workstation_id,
            None,  # No appName → bulk deactivate
        )

        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["message"] == GlobalConfigWorkstationTestData.MSG_ALL_APPS_REMOVED

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_app_response_envelope_structure(
        self,
        settings_client,
        created_workstation_id,
    ):
        """S: Response envelope contains success, data, message, errorCode."""
        # Use bulk deactivate (no appName) — no setup needed
        response = self._unassign_app(
            settings_client,
            created_workstation_id,
            None,
        )
        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        for field in GlobalConfigWorkstationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected envelope field '{field}' missing from DELETE response."
            )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_app_data_contains_assignment_fields(
        self,
        settings_client,
        created_workstation_id,
    ):
        """S: data contains wsid, appId, appName fields."""
        # Setup: assign first
        self._assign_app(
            settings_client,
            created_workstation_id,
            GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
        )

        response = self._unassign_app(
            settings_client,
            created_workstation_id,
            GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
        )
        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)
        data = json_data["data"]

        for field in GlobalConfigWorkstationTestData.EXPECTED_ASSIGNMENT_RESPONSE_FIELDS:
            assert field in data, (
                f"Expected field '{field}' missing from DELETE response data."
            )

    # ------------------------------------------------------------------ #
    # X — Cleanup verification
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_app_removal_verified_via_get(
        self,
        settings_client,
        created_workstation_id,
    ):
        """X: After DELETE, GET confirms the app is no longer in the assigned list."""
        # Setup: assign the app
        self._assign_app(
            settings_client,
            created_workstation_id,
            GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
        )

        # Verify it was assigned
        get_endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
            created_workstation_id,
        )
        get_before = settings_client.get(get_endpoint)
        get_before_json = ResponseValidator.validate_json_response(get_before)
        assert GlobalConfigWorkstationTestData.KNOWN_APP_NAME in get_before_json["data"]

        # Unassign
        delete_response = self._unassign_app(
            settings_client,
            created_workstation_id,
            GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
        )
        ResponseValidator.validate_status_code(
            delete_response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        delete_json = ResponseValidator.validate_json_response(delete_response)
        assert delete_json["success"] is True

        # Verify it was removed
        get_after = settings_client.get(get_endpoint)
        get_after_json = ResponseValidator.validate_json_response(get_after)
        assert GlobalConfigWorkstationTestData.KNOWN_APP_NAME not in get_after_json["data"], (
            f"Expected '{GlobalConfigWorkstationTestData.KNOWN_APP_NAME}' "
            "to be absent from GET apps list after unassignment."
        )

    # ------------------------------------------------------------------ #
    # N — Negative
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_workstation_app_not_assigned_returns_error(
        self,
        settings_client,
        created_workstation_id,
    ):
        """N: Unassigning an app that was never assigned returns APP_NOT_ASSIGNED.

        Developer xUnit: UnassignWorkstationAppAsync_ReturnsFail_WhenAppNameProvidedButNotAssigned
        """
        response = self._unassign_app(
            settings_client,
            created_workstation_id,
            GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
        )

        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["errorCode"] == GlobalConfigWorkstationTestData.ERROR_APP_NOT_ASSIGNED

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_workstation_app_nonexistent_app_name_returns_error(
        self,
        settings_client,
        created_workstation_id,
    ):
        """N: Unassigning an app name not in ApplicationMaster returns INVALID_APP_PARAMETER.

        Developer xUnit: UnassignWorkstationAppAsync_ReturnsFail_WhenAppNameNotFoundInMaster
        """
        response = self._unassign_app(
            settings_client,
            created_workstation_id,
            f"NonExistent_{str(uuid4())[:8]}",
        )

        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["errorCode"] == GlobalConfigWorkstationTestData.ERROR_INVALID_APP_PARAMETER

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_workstation_app_invalid_guid_returns_400_or_404(
        self,
        settings_client,
    ):
        """N: Malformed workstationId returns 400 or 404.

        CONTRACT_DRIFT: {workstationId:guid} route constraint causes 404 (no route matched)
        rather than 400 (model binding failure). Both are valid. Deployed returns 404.
        """
        endpoint = GlobalConfigWorkstationTestData.get_unassign_app_endpoint(
            "not-a-valid-guid",
        )
        response = settings_client.delete(
            endpoint,
            params={"appName": GlobalConfigWorkstationTestData.KNOWN_APP_NAME},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                GlobalConfigWorkstationTestData.STATUS_BAD_REQUEST,
                GlobalConfigWorkstationTestData.STATUS_NOT_FOUND,
            ],
        )

    # ------------------------------------------------------------------ #
    # A — Authentication / Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_workstation_app_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            endpoint = GlobalConfigWorkstationTestData.get_unassign_app_endpoint(
                str(uuid4()),
            )
            response = client.delete(
                endpoint,
                params={"appName": GlobalConfigWorkstationTestData.KNOWN_APP_NAME},
            )
            ResponseValidator.validate_status_code(
                response,
                [
                    GlobalConfigWorkstationTestData.STATUS_UNAUTHORIZED,
                    GlobalConfigWorkstationTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
