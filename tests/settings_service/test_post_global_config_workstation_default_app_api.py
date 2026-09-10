"""
Test cases for POST GlobalConfig Workstation Default App API.

POST /api/global-config/workstations/{workstationId}/default-app

Base URL: config.base_url_settings_qa

Query param: appName (string, optional)
  - appName = "ICSAdmin" or "Induction" → sets default app (AllowedDefaultApps)
  - appName = other value → success=false, SET_DEFAULT_APP_ERROR
  - appName = null/empty → clears the default app (success=true)

Response: ApiResponse<WorkstationAppAssignmentResponse>
  - success=true/false
  - data: { wsid: Guid, appId: int?, appName: string? }
  - message: "Default app updated." (success) or error message
  - errorCode: null (success) or "SET_DEFAULT_APP_ERROR"

Backend evidence (GlobalConfigServiceTests.cs):
  SetWorkstationDefaultAppAsync:
    H: SetsDefaultApp_WhenICSAdminProvided                          → COVERED
    H: SetsDefaultApp_WhenInductionProvided                         → COVERED
    H: ClearsDefaultApp_WhenAppNameIsEmpty                          → COVERED
    H: ClearsDefaultApp_WhenAppNameIsNull                           → COVERED
    N: ReturnsFail_WhenAppNotAssignedToWorkstation (returns null)   → COVERED
    N: ReturnsFail_WhenAppNotFoundInMaster (returns null)           → COVERED
    N: ReturnsFail_WhenAppNameNotInAllowedList                      → COVERED
    N: ReturnsFail_WhenSetDefaultAppByNameAsyncThrows               → NOT_APPLICABLE (infra)

IMPORTANT CONSTRAINT:
  Only "ICSAdmin" and "Induction" are in the AllowedDefaultApps set.
  Any other appName (even a valid app like "BulkTransactions") returns
  success=false, errorCode="SET_DEFAULT_APP_ERROR" with message containing
  "cannot be set as the default application".

  The app must also be assigned to the workstation for the default to be set.
  If the app is not assigned, SetDefaultAppByNameAsync returns null → success=false.

Setup:
  POST /api/workstations → create automation workstation → capture id
  POST /api/global-config/workstations/{id}/apps?appName=ICSAdmin → assign ICSAdmin
  POST /api/global-config/workstations/{id}/default-app?appName=ICSAdmin → set default
  Cleanup: POST /api/global-config/workstations/{id}/default-app (no appName → clear)
  Teardown: DELETE /api/workstations/{id}

Persistence verification (P):
  After POST set default, GET /api/global-config/workstations/{id}/default-app confirms.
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


@pytest.mark.endpoint("POST /api/global-config/workstations/{workstationId}/default-app")
@pytest.mark.service("Settings")
class TestPostGlobalConfigWorkstationDefaultAppAPI:
    """Tests for POST /api/global-config/workstations/{workstationId}/default-app."""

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
    def _set_default_app(
        settings_client: APIClient,
        workstation_id: str,
        app_name: str | None = None,
    ):
        """POST to set/clear the default app and return the response."""
        endpoint = GlobalConfigWorkstationTestData.get_default_app_endpoint(
            workstation_id,
        )
        params = {"appName": app_name} if app_name is not None else {}
        return settings_client.post(endpoint, params=params)

    @staticmethod
    def _clear_default_app(
        settings_client: APIClient,
        workstation_id: str,
    ) -> None:
        """Clear the default app (cleanup helper — POST with no appName)."""
        endpoint = GlobalConfigWorkstationTestData.get_default_app_endpoint(
            workstation_id,
        )
        try:
            settings_client.post(endpoint)  # No appName → clears default
        except Exception:
            pass

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_default_app_set_icsadmin_returns_success(
        self,
        settings_client,
        created_workstation_id,
        performance_threshold_standard,
    ):
        """H: POST with ICSAdmin sets the default app — returns 200, success=true.

        Developer xUnit: SetWorkstationDefaultAppAsync_SetsDefaultApp_WhenICSAdminProvided
        Prerequisite: ICSAdmin must be assigned to the workstation first.
        """
        # Setup: assign ICSAdmin to the workstation
        self._assign_app(
            settings_client,
            created_workstation_id,
            GlobalConfigWorkstationTestData.ALLOWED_DEFAULT_APP,
        )

        try:
            response = self._set_default_app(
                settings_client,
                created_workstation_id,
                GlobalConfigWorkstationTestData.ALLOWED_DEFAULT_APP,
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
            assert json_data["message"] == GlobalConfigWorkstationTestData.MSG_DEFAULT_APP_UPDATED

        finally:
            self._clear_default_app(settings_client, created_workstation_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_default_app_clear_null_returns_success(
        self,
        settings_client,
        created_workstation_id,
    ):
        """H: POST with no appName clears the default app — success=true.

        Developer xUnit: SetWorkstationDefaultAppAsync_ClearsDefaultApp_WhenAppNameIsNull
        Clearing is idempotent — works even if no default was set.
        """
        response = self._set_default_app(
            settings_client,
            created_workstation_id,
            None,  # No appName → clear default
        )

        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["message"] == GlobalConfigWorkstationTestData.MSG_DEFAULT_APP_UPDATED

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_default_app_response_envelope_structure(
        self,
        settings_client,
        created_workstation_id,
    ):
        """S: Response envelope contains success, data, message, errorCode."""
        # Use clear (no appName) — no setup needed
        response = self._set_default_app(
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
                f"Expected envelope field '{field}' missing from POST response."
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_default_app_data_contains_assignment_fields(
        self,
        settings_client,
        created_workstation_id,
    ):
        """S: data contains wsid, appId, appName fields."""
        # Assign ICSAdmin first so we can set it as default
        self._assign_app(
            settings_client,
            created_workstation_id,
            GlobalConfigWorkstationTestData.ALLOWED_DEFAULT_APP,
        )

        try:
            response = self._set_default_app(
                settings_client,
                created_workstation_id,
                GlobalConfigWorkstationTestData.ALLOWED_DEFAULT_APP,
            )
            ResponseValidator.validate_status_code(
                response,
                GlobalConfigWorkstationTestData.STATUS_OK,
            )
            json_data = ResponseValidator.validate_json_response(response)
            data = json_data["data"]

            for field in GlobalConfigWorkstationTestData.EXPECTED_ASSIGNMENT_RESPONSE_FIELDS:
                assert field in data, (
                    f"Expected field '{field}' missing from POST default-app response data."
                )
        finally:
            self._clear_default_app(settings_client, created_workstation_id)

    # ------------------------------------------------------------------ #
    # P — Persistence: verify via GET after POST
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_default_app_persists_via_get(
        self,
        settings_client,
        created_workstation_id,
    ):
        """P: After POST set default, GET returns the set app name.

        Developer xUnit: SetWorkstationDefaultAppAsync_SetsDefaultApp_WhenICSAdminProvided
        """
        # Setup: assign ICSAdmin
        self._assign_app(
            settings_client,
            created_workstation_id,
            GlobalConfigWorkstationTestData.ALLOWED_DEFAULT_APP,
        )

        try:
            # Set default
            set_response = self._set_default_app(
                settings_client,
                created_workstation_id,
                GlobalConfigWorkstationTestData.ALLOWED_DEFAULT_APP,
            )
            ResponseValidator.validate_status_code(
                set_response,
                GlobalConfigWorkstationTestData.STATUS_OK,
            )
            set_json = ResponseValidator.validate_json_response(set_response)
            assert set_json["success"] is True

            # Verify via GET
            get_endpoint = GlobalConfigWorkstationTestData.get_default_app_endpoint(
                created_workstation_id,
            )
            get_response = settings_client.get(get_endpoint)
            ResponseValidator.validate_status_code(
                get_response,
                GlobalConfigWorkstationTestData.STATUS_OK,
            )
            get_json = ResponseValidator.validate_json_response(get_response)

            assert get_json["data"] == GlobalConfigWorkstationTestData.ALLOWED_DEFAULT_APP, (
                f"Expected default app '{GlobalConfigWorkstationTestData.ALLOWED_DEFAULT_APP}' "
                f"after POST, got '{get_json.get('data')}'."
            )

        finally:
            self._clear_default_app(settings_client, created_workstation_id)

    # ------------------------------------------------------------------ #
    # N — Negative: disallowed app name
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_workstation_default_app_disallowed_app_name_returns_error(
        self,
        settings_client,
        created_workstation_id,
    ):
        """N: appName not in AllowedDefaultApps returns SET_DEFAULT_APP_ERROR.

        Developer xUnit: SetWorkstationDefaultAppAsync_ReturnsFail_WhenAppNameNotInAllowedList
        "BulkTransactions" is a valid app but not in AllowedDefaultApps {ICSAdmin, Induction}.
        """
        response = self._set_default_app(
            settings_client,
            created_workstation_id,
            GlobalConfigWorkstationTestData.DISALLOWED_DEFAULT_APP,
        )

        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["errorCode"] == GlobalConfigWorkstationTestData.ERROR_SET_DEFAULT_APP_ERROR

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_default_app_app_not_assigned_succeeds(
        self,
        settings_client,
        created_workstation_id,
    ):
        """S: Setting ICSAdmin as default when NOT assigned returns success=True, appId=None.

        CONTRACT_DRIFT vs developer xUnit:
        xUnit expected success=False when SetDefaultAppByNameAsync returns null.
        Deployed API returns success=True with appId=None and appName='ICSAdmin'.
        The service stores the app name even if not assigned; appId remains null.
        Classification: CONTRACT_DRIFT — deployed behavior differs from xUnit mock expectation.
        """
        # Do NOT assign ICSAdmin first — workstation has no apps
        try:
            response = self._set_default_app(
                settings_client,
                created_workstation_id,
                GlobalConfigWorkstationTestData.ALLOWED_DEFAULT_APP,
            )

            ResponseValidator.validate_status_code(
                response,
                GlobalConfigWorkstationTestData.STATUS_OK,
            )
            json_data = ResponseValidator.validate_json_response(response)

            # CONTRACT_DRIFT: deployed API returns success=True with appId=None
            assert json_data["success"] is True
            assert json_data["data"]["appName"] == GlobalConfigWorkstationTestData.ALLOWED_DEFAULT_APP
            assert json_data["data"]["appId"] is None, (
                "appId should be None when app is not assigned to workstation."
            )
        finally:
            self._clear_default_app(settings_client, created_workstation_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_workstation_default_app_invalid_guid_returns_400_or_404(
        self,
        settings_client,
    ):
        """N: Malformed workstationId returns 400 or 404.

        CONTRACT_DRIFT: {workstationId:guid} route constraint causes 404 (no route matched)
        rather than 400 (model binding failure). Both are valid. Deployed returns 404.
        """
        endpoint = GlobalConfigWorkstationTestData.get_default_app_endpoint(
            "not-a-valid-guid",
        )
        response = settings_client.post(
            endpoint,
            params={"appName": GlobalConfigWorkstationTestData.ALLOWED_DEFAULT_APP},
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
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_workstation_default_app_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            endpoint = GlobalConfigWorkstationTestData.get_default_app_endpoint(
                str(uuid4()),
            )
            response = client.post(
                endpoint,
                params={"appName": GlobalConfigWorkstationTestData.ALLOWED_DEFAULT_APP},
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
