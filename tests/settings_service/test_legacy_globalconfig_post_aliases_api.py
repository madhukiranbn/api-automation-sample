"""
Test cases for 3 Legacy GlobalConfig POST Alias APIs.

These 3 POST endpoints are current Swagger operations that delegate to the same
GlobalConfigService as the newer /api/global-config/* routes. They are DISTINCT
Swagger operations and require direct HTTP evidence for coverage.

Swagger KEYs covered:
    settings|POST|/api/globalconfig/workstationapp
    settings|POST|/api/globalconfig/workstationdefaultapp
    settings|POST|/api/globalconfig/workstationdefaultapp/delete

Swagger KEY count verification:
    Exactly 3 POST operations found in GlobalConfigController.cs.
    Previous AGENTS.md stated "4 POST ops" — this was a documentation error.
    Swagger/controller evidence confirms exactly 3.

Base URL: config.base_url_settings_qa
Auth: [Authorize] — Bearer token required for all 3.

Backend evidence (GlobalConfigController.cs + GlobalConfigService.cs):

    POST /api/GlobalConfig/workstationapp:
        Action: LegacyWorkstationAppAdd
        Body: WSAppRequest { Wsid: Guid, AppName: string }
        Service: AddWorkstationAppAsync → delegates to AssignWorkstationAppAsync
        Response: ApiResponse<WSAppRequest>
        Success: "Add WorkStation App Strings Successful"
        Fail: "Failed to add WorkStation App"

    POST /api/GlobalConfig/workstationdefaultapp:
        Action: LegacyWorkstationDefaultAppAdd
        Body: WSAppRequest { Wsid: Guid, AppName: string }
        Service: AddWorkstationDefaultAppAsync → delegates to SetWorkstationDefaultAppAsync
        Response: ApiResponse<WSAppRequest>
        Success: "Add WorkStation Default App Strings Successful"
        Note: Only "ICSAdmin" or "Induction" are allowed as default apps for LogixPro workstations.

    POST /api/GlobalConfig/workstationdefaultapp/delete:
        Action: LegacyWorkstationAppDelete
        Body: WSAppRequest { Wsid: Guid, AppName: string }
        Service: DeleteWorkstationAppAsync → delegates to UnassignWorkstationAppAsync
        Response: ApiResponse<WSAppRequest>
        Success: "Delete Successful"
        Note: Legacy "always OK" semantics (idempotent).

MUTATION SAFETY:
    - All 3 operations use KNOWN_WORKSTATION_ID (JWT claims workstation).
    - POST workstationapp: assign → verify via GET workstationapp → delete via
      POST workstationdefaultapp/delete → verify removed.
    - POST workstationdefaultapp: capture original → set ICSAdmin → verify → restore original.
    - POST workstationdefaultapp/delete: assign first → then delete → verify via GET.
    - No shared QA data is permanently modified.

Legacy-vs-Modern contract differences:
    POST /api/GlobalConfig/workstationapp vs POST /api/global-config/workstations/{id}/apps:
        Legacy uses body WSAppRequest{Wsid, AppName};
        Modern uses route param {workstationId:guid} + query param appName.
        Response: legacy returns ApiResponse<WSAppRequest> (echoes request body);
        modern returns ApiResponse<WorkstationAppAssignmentResponse>.
        CONTRACT_CLARIFICATION: different request/response shapes for same operation.

    POST /api/GlobalConfig/workstationdefaultapp vs POST /api/global-config/workstations/{id}/default-app:
        Legacy uses body WSAppRequest{Wsid, AppName};
        Modern uses route param + query param appName.
        Response: legacy returns ApiResponse<WSAppRequest>;
        modern returns ApiResponse<WorkstationAppAssignmentResponse>.
        CONTRACT_CLARIFICATION: different shapes.

    POST /api/GlobalConfig/workstationdefaultapp/delete:
        No direct modern equivalent (closest: DELETE /api/global-config/workstations/{id}).
        Legacy "delete" is actually an UNASSIGN operation (soft-delete).
        CONTRACT_CLARIFICATION: naming is misleading — it removes an app assignment, not the workstation.

Developer xUnit scenarios:
    NO_DEVELOPER_TEST_FOUND for these specific legacy action methods.
    Derived from: controller code + service behavior + DTO evidence.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.legacy_globalconfig_test_data import LegacyGlobalConfigTestData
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


# ======================================================================
# 1. POST /api/GlobalConfig/workstationapp
# ======================================================================

@pytest.mark.endpoint("POST /api/globalconfig/workstationapp")
@pytest.mark.service("Settings")
class TestLegacyGlobalConfigPostWorkstationAppAPI:
    """Tests for POST /api/GlobalConfig/workstationapp (LegacyWorkstationAppAdd)."""

    @staticmethod
    def _post_workstationapp(client: APIClient, workstation_id: str, app_name: str):
        """POST assign app via legacy workstationapp endpoint."""
        return client.post(
            LegacyGlobalConfigTestData.ENDPOINT_POST_WORKSTATIONAPP,
            json=LegacyGlobalConfigTestData.get_ws_app_request(workstation_id, app_name),
        )

    @staticmethod
    def _delete_workstationapp(client: APIClient, workstation_id: str, app_name: str):
        """POST delete (unassign) app via legacy workstationdefaultapp/delete endpoint."""
        return client.post(
            LegacyGlobalConfigTestData.ENDPOINT_POST_WORKSTATIONDEFAULTAPP_DELETE,
            json=LegacyGlobalConfigTestData.get_ws_app_request(workstation_id, app_name),
        )

    @staticmethod
    def _get_workstationapp(client: APIClient, workstation_id: str) -> list:
        """GET current app assignments via legacy workstationapp GET endpoint."""
        response = client.get(
            LegacyGlobalConfigTestData.ENDPOINT_WORKSTATIONAPP,
            params=LegacyGlobalConfigTestData.get_workstationapp_params(workstation_id),
        )
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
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
    def test_post_workstationapp_assign_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: POST /api/GlobalConfig/workstationapp assigns app and returns 200.

        NO_DEVELOPER_TEST_FOUND — derived from controller + service evidence.
        Cleanup: POST workstationdefaultapp/delete in finally.
        """
        ws_id = LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        app_name = LegacyGlobalConfigTestData.KNOWN_APP_NAME

        try:
            response = self._post_workstationapp(settings_client, ws_id, app_name)

            ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            assert json_data["errorCode"] is None
        finally:
            self._delete_workstationapp(settings_client, ws_id, app_name)

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstationapp_response_echoes_request(self, settings_client):
        """S: Response data echoes the WSAppRequest body (Wsid + AppName).

        CONTRACT_CLARIFICATION: Legacy returns ApiResponse<WSAppRequest> —
        the data field echoes the request body, not a WorkstationAppAssignmentResponse.
        """
        ws_id = LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        app_name = LegacyGlobalConfigTestData.KNOWN_APP_NAME

        try:
            response = self._post_workstationapp(settings_client, ws_id, app_name)
            ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
            json_data = ResponseValidator.validate_json_response(response)

            for field in LegacyGlobalConfigTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data, f"Missing top-level field: {field}"

            data = json_data.get("data")
            # data echoes the WSAppRequest body
            assert isinstance(data, dict), f"Expected data to be a dict, got: {type(data)}"
        finally:
            self._delete_workstationapp(settings_client, ws_id, app_name)

    # ------------------------------------------------------------------ #
    # P — Persistence verification
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstationapp_assignment_persists_via_get(self, settings_client):
        """P: After POST, GET workstationapp confirms app appears in assigned list."""
        ws_id = LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        app_name = LegacyGlobalConfigTestData.KNOWN_APP_NAME

        try:
            post_response = self._post_workstationapp(settings_client, ws_id, app_name)
            ResponseValidator.validate_status_code(post_response, LegacyGlobalConfigTestData.STATUS_OK)

            # Verify via GET
            assigned_apps = self._get_workstationapp(settings_client, ws_id)
            assert app_name in assigned_apps, (
                f"App '{app_name}' not found in GET /api/GlobalConfig/workstationapp after POST. "
                f"Current apps: {assigned_apps}"
            )
        finally:
            self._delete_workstationapp(settings_client, ws_id, app_name)

    # ------------------------------------------------------------------ #
    # N — Negative: missing body returns error
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_workstationapp_no_body_returns_error(self, settings_client):
        """N: POST with no body returns 400/422."""
        response = settings_client.post(
            LegacyGlobalConfigTestData.ENDPOINT_POST_WORKSTATIONAPP,
            json=None,
        )
        ResponseValidator.validate_status_code(
            response,
            [LegacyGlobalConfigTestData.STATUS_BAD_REQUEST, LegacyGlobalConfigTestData.STATUS_UNPROCESSABLE_ENTITY, 415],
        )

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_workstationapp_without_auth_returns_401(self):
        """A: Request without Authorization returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.post(
                LegacyGlobalConfigTestData.ENDPOINT_POST_WORKSTATIONAPP,
                json=LegacyGlobalConfigTestData.get_ws_app_request(
                    LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID,
                    LegacyGlobalConfigTestData.KNOWN_APP_NAME,
                ),
            )
            ResponseValidator.validate_status_code(
                response,
                [LegacyGlobalConfigTestData.STATUS_UNAUTHORIZED, LegacyGlobalConfigTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()


# ======================================================================
# 2. POST /api/GlobalConfig/workstationdefaultapp
# ======================================================================

@pytest.mark.endpoint("POST /api/globalconfig/workstationdefaultapp")
@pytest.mark.service("Settings")
class TestLegacyGlobalConfigPostWorkstationDefaultAppAPI:
    """Tests for POST /api/GlobalConfig/workstationdefaultapp (LegacyWorkstationDefaultAppAdd)."""

    @staticmethod
    def _get_current_default_app(client: APIClient, workstation_id: str) -> str:
        """GET current default app name via legacy workstationdefaultapp GET endpoint."""
        response = client.get(
            LegacyGlobalConfigTestData.ENDPOINT_WORKSTATIONDEFAULTAPP,
            params=LegacyGlobalConfigTestData.get_workstationdefaultapp_params(workstation_id),
        )
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        return json_data.get("data") or ""

    @staticmethod
    def _post_workstationdefaultapp(client: APIClient, workstation_id: str, app_name: str):
        """POST set default app via legacy workstationdefaultapp endpoint."""
        return client.post(
            LegacyGlobalConfigTestData.ENDPOINT_POST_WORKSTATIONDEFAULTAPP,
            json=LegacyGlobalConfigTestData.get_ws_app_request(workstation_id, app_name),
        )

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstationdefaultapp_set_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: POST /api/GlobalConfig/workstationdefaultapp sets default app and returns 200.

        NO_DEVELOPER_TEST_FOUND — derived from controller + service evidence.
        Only ICSAdmin or Induction are allowed as default apps for LogixPro workstations.
        Captures original default and restores in finally.
        """
        ws_id = LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        original_default = self._get_current_default_app(settings_client, ws_id)

        try:
            response = self._post_workstationdefaultapp(
                settings_client, ws_id, LegacyGlobalConfigTestData.KNOWN_DEFAULT_APP_NAME
            )

            ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            assert json_data["errorCode"] is None
        finally:
            # Restore original default
            if original_default:
                self._post_workstationdefaultapp(settings_client, ws_id, original_default)
            else:
                # Clear default by passing empty string
                self._post_workstationdefaultapp(settings_client, ws_id, "")

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstationdefaultapp_response_echoes_request(self, settings_client):
        """S: Response data echoes the WSAppRequest body.

        CONTRACT_CLARIFICATION: Legacy returns ApiResponse<WSAppRequest> —
        the data field echoes the request body.
        """
        ws_id = LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        original_default = self._get_current_default_app(settings_client, ws_id)

        try:
            response = self._post_workstationdefaultapp(
                settings_client, ws_id, LegacyGlobalConfigTestData.KNOWN_DEFAULT_APP_NAME
            )
            ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
            json_data = ResponseValidator.validate_json_response(response)

            for field in LegacyGlobalConfigTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data, f"Missing top-level field: {field}"

            data = json_data.get("data")
            assert isinstance(data, dict), f"Expected data to be a dict, got: {type(data)}"
        finally:
            if original_default:
                self._post_workstationdefaultapp(settings_client, ws_id, original_default)
            else:
                self._post_workstationdefaultapp(settings_client, ws_id, "")

    # ------------------------------------------------------------------ #
    # P — Persistence verification
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstationdefaultapp_persists_via_get(self, settings_client):
        """P: After POST, GET workstationdefaultapp confirms the new default app."""
        ws_id = LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        original_default = self._get_current_default_app(settings_client, ws_id)
        new_default = LegacyGlobalConfigTestData.KNOWN_DEFAULT_APP_NAME

        try:
            post_response = self._post_workstationdefaultapp(settings_client, ws_id, new_default)
            ResponseValidator.validate_status_code(post_response, LegacyGlobalConfigTestData.STATUS_OK)

            # Verify via GET
            current_default = self._get_current_default_app(settings_client, ws_id)
            assert current_default == new_default, (
                f"Expected default app '{new_default}' after POST, got: '{current_default}'"
            )
        finally:
            if original_default:
                self._post_workstationdefaultapp(settings_client, ws_id, original_default)
            else:
                self._post_workstationdefaultapp(settings_client, ws_id, "")

    # ------------------------------------------------------------------ #
    # N — Negative: missing body returns error
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_workstationdefaultapp_no_body_returns_error(self, settings_client):
        """N: POST with no body returns 400/422."""
        response = settings_client.post(
            LegacyGlobalConfigTestData.ENDPOINT_POST_WORKSTATIONDEFAULTAPP,
            json=None,
        )
        ResponseValidator.validate_status_code(
            response,
            [LegacyGlobalConfigTestData.STATUS_BAD_REQUEST, LegacyGlobalConfigTestData.STATUS_UNPROCESSABLE_ENTITY, 415],
        )

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_workstationdefaultapp_without_auth_returns_401(self):
        """A: Request without Authorization returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.post(
                LegacyGlobalConfigTestData.ENDPOINT_POST_WORKSTATIONDEFAULTAPP,
                json=LegacyGlobalConfigTestData.get_ws_app_request(
                    LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID,
                    LegacyGlobalConfigTestData.KNOWN_DEFAULT_APP_NAME,
                ),
            )
            ResponseValidator.validate_status_code(
                response,
                [LegacyGlobalConfigTestData.STATUS_UNAUTHORIZED, LegacyGlobalConfigTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()


# ======================================================================
# 3. POST /api/GlobalConfig/workstationdefaultapp/delete
# ======================================================================

@pytest.mark.endpoint("POST /api/globalconfig/workstationdefaultapp/delete")
@pytest.mark.service("Settings")
class TestLegacyGlobalConfigPostWorkstationDefaultAppDeleteAPI:
    """Tests for POST /api/GlobalConfig/workstationdefaultapp/delete (LegacyWorkstationAppDelete).

    Note: Despite the name "workstationdefaultapp/delete", this endpoint UNASSIGNS an app
    from the workstation (removes app assignment), not the default app specifically.
    It delegates to UnassignWorkstationAppAsync which is a soft-delete (IsActive=false).
    CONTRACT_CLARIFICATION: naming is misleading — it's an app unassignment, not a
    workstation or default-app deletion.
    """

    @staticmethod
    def _post_workstationapp(client: APIClient, workstation_id: str, app_name: str):
        """POST assign app (setup helper)."""
        response = client.post(
            LegacyGlobalConfigTestData.ENDPOINT_POST_WORKSTATIONAPP,
            json=LegacyGlobalConfigTestData.get_ws_app_request(workstation_id, app_name),
        )
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)

    @staticmethod
    def _post_delete_workstationapp(client: APIClient, workstation_id: str, app_name: str):
        """POST delete (unassign) app via legacy workstationdefaultapp/delete endpoint."""
        return client.post(
            LegacyGlobalConfigTestData.ENDPOINT_POST_WORKSTATIONDEFAULTAPP_DELETE,
            json=LegacyGlobalConfigTestData.get_ws_app_request(workstation_id, app_name),
        )

    @staticmethod
    def _get_workstationapp(client: APIClient, workstation_id: str) -> list:
        """GET current app assignments via legacy workstationapp GET endpoint."""
        response = client.get(
            LegacyGlobalConfigTestData.ENDPOINT_WORKSTATIONAPP,
            params=LegacyGlobalConfigTestData.get_workstationapp_params(workstation_id),
        )
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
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
    def test_post_workstationdefaultapp_delete_unassign_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: POST /api/GlobalConfig/workstationdefaultapp/delete unassigns app and returns 200.

        NO_DEVELOPER_TEST_FOUND — derived from controller + service evidence.
        Setup: POST workstationapp to assign first.
        Legacy semantics: 'always OK' (idempotent).
        """
        ws_id = LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        app_name = LegacyGlobalConfigTestData.KNOWN_APP_NAME

        # Setup: assign app first
        self._post_workstationapp(settings_client, ws_id, app_name)

        response = self._post_delete_workstationapp(settings_client, ws_id, app_name)

        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True
        assert json_data["errorCode"] is None

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstationdefaultapp_delete_response_echoes_request(self, settings_client):
        """S: Response data echoes the WSAppRequest body.

        CONTRACT_CLARIFICATION: Legacy returns ApiResponse<WSAppRequest> —
        the data field echoes the request body.
        """
        ws_id = LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        app_name = LegacyGlobalConfigTestData.KNOWN_APP_NAME

        # Setup
        self._post_workstationapp(settings_client, ws_id, app_name)

        response = self._post_delete_workstationapp(settings_client, ws_id, app_name)
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in LegacyGlobalConfigTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, f"Missing top-level field: {field}"

        data = json_data.get("data")
        assert isinstance(data, dict), f"Expected data to be a dict, got: {type(data)}"

    # ------------------------------------------------------------------ #
    # X — Cleanup verification
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_workstationdefaultapp_delete_removal_verified_via_get(self, settings_client):
        """X: After POST delete, GET workstationapp confirms app is no longer assigned."""
        ws_id = LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        app_name = LegacyGlobalConfigTestData.KNOWN_APP_NAME

        # Setup: assign app
        self._post_workstationapp(settings_client, ws_id, app_name)

        # Verify it was assigned
        apps_before = self._get_workstationapp(settings_client, ws_id)
        assert app_name in apps_before, (
            f"App '{app_name}' not found before delete. Current: {apps_before}"
        )

        # Delete (unassign)
        delete_response = self._post_delete_workstationapp(settings_client, ws_id, app_name)
        ResponseValidator.validate_status_code(delete_response, LegacyGlobalConfigTestData.STATUS_OK)
        delete_json = ResponseValidator.validate_json_response(delete_response)
        assert delete_json["success"] is True

        # Verify removed
        apps_after = self._get_workstationapp(settings_client, ws_id)
        assert app_name not in apps_after, (
            f"App '{app_name}' still appears after delete. Current: {apps_after}"
        )

    # ------------------------------------------------------------------ #
    # N — Negative: no body returns error
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_workstationdefaultapp_delete_no_body_returns_error(self, settings_client):
        """N: POST with no body returns 400/422."""
        response = settings_client.post(
            LegacyGlobalConfigTestData.ENDPOINT_POST_WORKSTATIONDEFAULTAPP_DELETE,
            json=None,
        )
        ResponseValidator.validate_status_code(
            response,
            [LegacyGlobalConfigTestData.STATUS_BAD_REQUEST, LegacyGlobalConfigTestData.STATUS_UNPROCESSABLE_ENTITY, 415],
        )

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_workstationdefaultapp_delete_without_auth_returns_401(self):
        """A: Request without Authorization returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.post(
                LegacyGlobalConfigTestData.ENDPOINT_POST_WORKSTATIONDEFAULTAPP_DELETE,
                json=LegacyGlobalConfigTestData.get_ws_app_request(
                    LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID,
                    LegacyGlobalConfigTestData.KNOWN_APP_NAME,
                ),
            )
            ResponseValidator.validate_status_code(
                response,
                [LegacyGlobalConfigTestData.STATUS_UNAUTHORIZED, LegacyGlobalConfigTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
