"""
Test cases for POST GlobalConfig Workstation Apps API.

POST /api/global-config/workstations/{workstationId}/apps

Base URL: config.base_url_settings_qa

Query param: appName (string) — the app name to assign

Response: ApiResponse<WorkstationAppAssignmentResponse>
  - success=true
  - data: { wsid: Guid, appId: int?, appName: string? }
  - message: "App assigned to workstation."
  - errorCode: null

Backend evidence (GlobalConfigServiceTests.cs):
  AssignWorkstationAppAsync:
    H: AssignsApp_WhenAppNameProvided                → COVERED
    N: ReturnsFail_WhenAppNameIsNull                 → COVERED
    N: ReturnsFail_WhenAppNameIsEmpty                → COVERED
    N: ReturnsFail_WhenAppNameNotFoundInMaster        → COVERED
    N: ReturnsFail_WhenRepositoryThrows              → NOT_APPLICABLE (infra)

Setup:
  POST /api/workstations → create automation workstation → capture id
  Assign app: POST /api/global-config/workstations/{id}/apps?appName=BulkTransactions
  Cleanup: DELETE /api/global-config/workstations/{id}?appName=BulkTransactions
  Teardown: DELETE /api/workstations/{id}

Notes:
  - appName must exist in ApplicationMaster table.
  - Valid QA app names: "BulkTransactions", "Consolidation Manager"
  - Re-assigning an already-assigned app is idempotent (re-activates if inactive).
  - Assigning to a non-existing workstationId: service still returns 200
    (no workstation existence guard in AssignWorkstationAppAsync).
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


@pytest.mark.endpoint("POST /api/global-config/workstations/{workstationId}/apps")
@pytest.mark.service("Settings")
class TestPostGlobalConfigWorkstationAppsAPI:
    """Tests for POST /api/global-config/workstations/{workstationId}/apps."""

    @staticmethod
    def _assign_app(
        settings_client: APIClient,
        workstation_id: str,
        app_name: str,
    ):
        """Assign an app to a workstation and return the response."""
        endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
            workstation_id,
        )
        return settings_client.post(endpoint, params={"appName": app_name})

    @staticmethod
    def _unassign_app(
        settings_client: APIClient,
        workstation_id: str,
        app_name: str,
    ):
        """Unassign an app from a workstation (cleanup helper)."""
        endpoint = GlobalConfigWorkstationTestData.get_unassign_app_endpoint(
            workstation_id,
        )
        try:
            settings_client.delete(endpoint, params={"appName": app_name})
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
    def test_post_workstation_apps_assign_returns_success(
        self,
        settings_client,
        created_workstation_id,
        performance_threshold_standard,
    ):
        """H: POST assigns a known app to the workstation — returns 200, success=true.

        Developer xUnit: AssignWorkstationAppAsync_AssignsApp_WhenAppNameProvided
        """
        try:
            response = self._assign_app(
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
            assert json_data["message"] == GlobalConfigWorkstationTestData.MSG_APP_ASSIGNED

        finally:
            self._unassign_app(
                settings_client,
                created_workstation_id,
                GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
            )

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_apps_response_envelope_structure(
        self,
        settings_client,
        created_workstation_id,
    ):
        """S: Response envelope contains success, data, message, errorCode."""
        try:
            response = self._assign_app(
                settings_client,
                created_workstation_id,
                GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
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
        finally:
            self._unassign_app(
                settings_client,
                created_workstation_id,
                GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_apps_data_contains_assignment_fields(
        self,
        settings_client,
        created_workstation_id,
    ):
        """S: data contains wsid, appId, appName fields.

        Developer xUnit: AssignWorkstationAppAsync_AssignsApp_WhenAppNameProvided
        """
        try:
            response = self._assign_app(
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
                    f"Expected field '{field}' missing from assignment response data."
                )
        finally:
            self._unassign_app(
                settings_client,
                created_workstation_id,
                GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_apps_data_reflects_assigned_app(
        self,
        settings_client,
        created_workstation_id,
    ):
        """S: data.appName reflects the assigned app name; data.wsid matches workstation.

        Developer xUnit: AssignWorkstationAppAsync_AssignsApp_WhenAppNameProvided
        """
        try:
            response = self._assign_app(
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

            assert data["appName"] == GlobalConfigWorkstationTestData.KNOWN_APP_NAME, (
                f"Expected appName '{GlobalConfigWorkstationTestData.KNOWN_APP_NAME}', "
                f"got '{data.get('appName')}'."
            )
            assert data["wsid"].lower() == created_workstation_id.lower(), (
                "data.wsid should match the workstation ID used in the URL."
            )
        finally:
            self._unassign_app(
                settings_client,
                created_workstation_id,
                GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
            )

    # ------------------------------------------------------------------ #
    # P — Persistence: verify via GET after POST
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstation_apps_assignment_persists_via_get(
        self,
        settings_client,
        created_workstation_id,
    ):
        """P: After POST, GET returns the assigned app name in the list."""
        try:
            # Assign the app
            assign_response = self._assign_app(
                settings_client,
                created_workstation_id,
                GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
            )
            ResponseValidator.validate_status_code(
                assign_response,
                GlobalConfigWorkstationTestData.STATUS_OK,
            )
            assign_json = ResponseValidator.validate_json_response(assign_response)
            assert assign_json["success"] is True

            # Verify via GET
            get_endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
                created_workstation_id,
            )
            get_response = settings_client.get(get_endpoint)
            ResponseValidator.validate_status_code(
                get_response,
                GlobalConfigWorkstationTestData.STATUS_OK,
            )
            get_json = ResponseValidator.validate_json_response(get_response)

            assert GlobalConfigWorkstationTestData.KNOWN_APP_NAME in get_json["data"], (
                f"Expected '{GlobalConfigWorkstationTestData.KNOWN_APP_NAME}' "
                "to appear in GET apps list after assignment."
            )
        finally:
            self._unassign_app(
                settings_client,
                created_workstation_id,
                GlobalConfigWorkstationTestData.KNOWN_APP_NAME,
            )

    # ------------------------------------------------------------------ #
    # N — Negative
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_workstation_apps_null_app_name_returns_error(
        self,
        settings_client,
        created_workstation_id,
    ):
        """N: appName=null (omitted) returns success=false, INVALID_APP_PARAMETER.

        Developer xUnit: AssignWorkstationAppAsync_ReturnsFail_WhenAppNameIsNull
        """
        endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
            created_workstation_id,
        )
        # POST without appName param
        response = settings_client.post(endpoint)

        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["errorCode"] == GlobalConfigWorkstationTestData.ERROR_INVALID_APP_PARAMETER

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_workstation_apps_nonexistent_app_name_returns_error(
        self,
        settings_client,
        created_workstation_id,
    ):
        """N: appName that does not exist in ApplicationMaster returns INVALID_APP_PARAMETER.

        Developer xUnit: AssignWorkstationAppAsync_ReturnsFail_WhenAppNameNotFoundInMaster
        """
        endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
            created_workstation_id,
        )
        response = settings_client.post(
            endpoint,
            params={"appName": f"NonExistent_{str(uuid4())[:8]}"},
        )

        ResponseValidator.validate_status_code(
            response,
            GlobalConfigWorkstationTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["errorCode"] == GlobalConfigWorkstationTestData.ERROR_INVALID_APP_PARAMETER

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_workstation_apps_invalid_workstation_guid_returns_400_or_404(
        self,
        settings_client,
    ):
        """N: Malformed workstationId returns 400 or 404.

        CONTRACT_DRIFT: {workstationId:guid} route constraint causes 404 (no route matched)
        rather than 400 (model binding failure). Both are valid. Deployed returns 404.
        """
        endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
            "not-a-valid-guid",
        )
        response = settings_client.post(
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
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_workstation_apps_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            endpoint = GlobalConfigWorkstationTestData.get_workstation_apps_endpoint(
                str(uuid4()),
            )
            response = client.post(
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
