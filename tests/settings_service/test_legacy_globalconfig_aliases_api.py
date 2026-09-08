"""
Test cases for 5 Legacy GlobalConfig Alias APIs.

These 5 GET endpoints are current Swagger operations that delegate to the same
GlobalConfigService as the newer /api/global-config/* routes. However, they are
DISTINCT Swagger operations and require direct HTTP evidence for coverage.

Swagger KEYs covered:
    settings|GET|/api/globalconfig/applicense
    settings|GET|/api/globalconfig/appnamebyworkstation
    settings|GET|/api/globalconfig/menu
    settings|GET|/api/globalconfig/workstationapp
    settings|GET|/api/globalconfig/workstationdefaultapp

Base URL: config.base_url_settings_qa
Auth: [Authorize] — Bearer token required for all 5.

Backend evidence (GlobalConfigController.cs):
    All 5 routes are ACTIVE (not commented out).
    All delegate to IGlobalConfigService methods.
    All have [Authorize] at the controller class level.

Legacy-vs-Modern contract differences:
    /api/GlobalConfig/menu vs /api/global-config/menu:
        Same response shape (GlobalMenuResponse). CONTRACT_CLARIFICATION: same service,
        same response — intentional dual-path for backward compatibility.
    /api/GlobalConfig/workstationapp vs /api/global-config/workstations/{id}/apps:
        Legacy uses query param ?workstationid=Guid;
        Modern uses route param {workstationId:guid}.
        Response shape differs: legacy returns IReadOnlyList<string> (app names only);
        modern returns IReadOnlyList<string> (same shape).
        CONTRACT_CLARIFICATION: same service method, same response.
    /api/GlobalConfig/workstationdefaultapp vs /api/global-config/workstations/{id}/default-app:
        Legacy uses query param ?workstationid=Guid;
        Modern uses route param.
        Response: legacy returns ApiResponse<string> (app name);
        modern returns ApiResponse<WorkstationAppAssignmentResponse>.
        CONTRACT_CLARIFICATION: different response shapes for same concept.
    /api/GlobalConfig/applicense:
        No direct modern equivalent.
        Returns ApiResponse<Dictionary<string, AppLicenseDto>>.
    /api/GlobalConfig/appnamebyworkstation:
        No direct modern equivalent.
        Returns ApiResponse<AppNameByWorkstationResponse>.

Developer xUnit scenarios:
    NO_DEVELOPER_TEST_FOUND for any of these specific legacy action methods.
    Derived from: controller code + DTO evidence + deployed API behavior.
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
# 1. GET /api/GlobalConfig/applicense
# ======================================================================

@pytest.mark.endpoint("GET /api/globalconfig/applicense")
@pytest.mark.service("Settings")
class TestLegacyGlobalConfigAppLicenseAPI:
    """Tests for GET /api/GlobalConfig/applicense."""

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_applicense_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET /api/GlobalConfig/applicense returns 200 success=true.

        NO_DEVELOPER_TEST_FOUND — derived from controller evidence.
        Returns Dictionary<string, AppLicenseDto> keyed by app name.
        """
        response = settings_client.get(LegacyGlobalConfigTestData.ENDPOINT_APPLICENSE)

        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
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
    def test_get_applicense_response_envelope_structure(self, settings_client):
        """S: Response envelope contains success, data, message, errorCode.

        data is a dict keyed by app name → AppLicenseDto.
        """
        response = settings_client.get(LegacyGlobalConfigTestData.ENDPOINT_APPLICENSE)
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in LegacyGlobalConfigTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, f"Missing top-level field: {field}"

        data = json_data.get("data")
        assert isinstance(data, dict), f"Expected data to be a dict, got: {type(data)}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_applicense_data_items_have_required_fields(self, settings_client):
        """S: Each AppLicenseDto has isLicenseValid, numLicenses, info fields."""
        response = settings_client.get(LegacyGlobalConfigTestData.ENDPOINT_APPLICENSE)
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data.get("data", {})
        if not data:
            pytest.skip("No app license entries returned — empty dict is valid.")

        for app_name, license_dto in data.items():
            assert isinstance(app_name, str), f"App name key must be str, got: {type(app_name)}"
            for field in LegacyGlobalConfigTestData.EXPECTED_APP_LICENSE_DTO_FIELDS:
                assert field in license_dto, f"Missing '{field}' in AppLicenseDto for '{app_name}'"

    # ------------------------------------------------------------------ #
    # B — Boundary: filter by isLogixProApp
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_applicense_filtered_by_logixpro_returns_200(self, settings_client):
        """B: GET with isLogixProApp=true filter returns 200."""
        response = settings_client.get(
            LegacyGlobalConfigTestData.ENDPOINT_APPLICENSE,
            params=LegacyGlobalConfigTestData.get_applicense_params(is_logix_pro_app=True),
        )
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True
        assert isinstance(json_data.get("data"), dict)

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_applicense_without_auth_returns_401(self):
        """A: Request without Authorization returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(LegacyGlobalConfigTestData.ENDPOINT_APPLICENSE)
            ResponseValidator.validate_status_code(
                response,
                [LegacyGlobalConfigTestData.STATUS_UNAUTHORIZED, LegacyGlobalConfigTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()


# ======================================================================
# 2. GET /api/GlobalConfig/appnamebyworkstation
# ======================================================================

@pytest.mark.endpoint("GET /api/globalconfig/appnamebyworkstation")
@pytest.mark.service("Settings")
class TestLegacyGlobalConfigAppNameByWorkstationAPI:
    """Tests for GET /api/GlobalConfig/appnamebyworkstation."""

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_appnamebyworkstation_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET /api/GlobalConfig/appnamebyworkstation returns 200.

        Uses KNOWN_WORKSTATION_ID from JWT claims (QA test runner workstation).
        """
        params = LegacyGlobalConfigTestData.get_appnamebyworkstation_params(
            LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        )
        response = settings_client.get(
            LegacyGlobalConfigTestData.ENDPOINT_APPNAMEBYWORKSTATION,
            params=params,
        )

        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_appnamebyworkstation_response_structure(self, settings_client):
        """S: data contains AppLicenses (dict) and WSAllAppPermission (list)."""
        params = LegacyGlobalConfigTestData.get_appnamebyworkstation_params(
            LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        )
        response = settings_client.get(
            LegacyGlobalConfigTestData.ENDPOINT_APPNAMEBYWORKSTATION,
            params=params,
        )
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in LegacyGlobalConfigTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, f"Missing top-level field: {field}"

        data = json_data.get("data")
        assert isinstance(data, dict), f"Expected data to be a dict, got: {type(data)}"
        assert "appLicenses" in data, "Missing 'appLicenses' in AppNameByWorkstationResponse"
        assert "wSAllAppPermission" in data or "wsAllAppPermission" in data, (
            "Missing 'wSAllAppPermission' in AppNameByWorkstationResponse"
        )

    # ------------------------------------------------------------------ #
    # N — Negative: missing workstationId returns error
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_appnamebyworkstation_missing_workstation_id_falls_back_to_jwt(self, settings_client):
        """N: Missing workstationId query param — deployed API falls back to JWT claims.

        CONTRACT_CLARIFICATION: The deployed API does NOT require workstationId as a
        mandatory query param. When omitted, it falls back to the workstationId from JWT
        claims and returns 200 with full app license data.
        This differs from the controller signature which declares it as a required param.
        """
        response = settings_client.get(LegacyGlobalConfigTestData.ENDPOINT_APPNAMEBYWORKSTATION)
        # CONTRACT_CLARIFICATION: returns 200 with fallback to JWT workstation
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_appnamebyworkstation_without_auth_returns_401(self):
        """A: Request without Authorization returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                LegacyGlobalConfigTestData.ENDPOINT_APPNAMEBYWORKSTATION,
                params={"workstationId": LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID},
            )
            ResponseValidator.validate_status_code(
                response,
                [LegacyGlobalConfigTestData.STATUS_UNAUTHORIZED, LegacyGlobalConfigTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()


# ======================================================================
# 3. GET /api/GlobalConfig/menu
# ======================================================================

@pytest.mark.endpoint("GET /api/globalconfig/menu")
@pytest.mark.service("Settings")
class TestLegacyGlobalConfigMenuAPI:
    """Tests for GET /api/GlobalConfig/menu."""

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_legacy_menu_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET /api/GlobalConfig/menu returns 200 success=true.

        CONTRACT_CLARIFICATION: Same service method as GET /api/global-config/menu.
        Same GlobalMenuResponse shape. Direct HTTP evidence required for this KEY.
        """
        response = settings_client.get(LegacyGlobalConfigTestData.ENDPOINT_MENU)

        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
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
    def test_get_legacy_menu_response_envelope_structure(self, settings_client):
        """S: Response envelope and data keys match GlobalMenuResponse."""
        response = settings_client.get(LegacyGlobalConfigTestData.ENDPOINT_MENU)
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in LegacyGlobalConfigTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, f"Missing top-level field: {field}"

        data = json_data.get("data")
        assert isinstance(data, dict), f"Expected data to be a dict, got: {type(data)}"

        for key in LegacyGlobalConfigTestData.EXPECTED_MENU_DATA_KEYS:
            assert key in data, f"Missing data key: {key}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_legacy_menu_printers_and_workstations_are_lists(self, settings_client):
        """S: printers and workstations are always lists (may be empty)."""
        response = settings_client.get(LegacyGlobalConfigTestData.ENDPOINT_MENU)
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data["data"]
        assert isinstance(data["printers"], list), "printers must be a list"
        assert isinstance(data["workstations"], list), "workstations must be a list"

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_legacy_menu_without_auth_returns_401(self):
        """A: Request without Authorization returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(LegacyGlobalConfigTestData.ENDPOINT_MENU)
            ResponseValidator.validate_status_code(
                response,
                [LegacyGlobalConfigTestData.STATUS_UNAUTHORIZED, LegacyGlobalConfigTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()


# ======================================================================
# 4. GET /api/GlobalConfig/workstationapp
# ======================================================================

@pytest.mark.endpoint("GET /api/globalconfig/workstationapp")
@pytest.mark.service("Settings")
class TestLegacyGlobalConfigWorkstationAppAPI:
    """Tests for GET /api/GlobalConfig/workstationapp."""

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstationapp_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET /api/GlobalConfig/workstationapp returns 200.

        CONTRACT_CLARIFICATION: Legacy uses ?workstationid=Guid (query param);
        modern uses {workstationId:guid} (route param).
        Response: ApiResponse<IReadOnlyList<string>> (app names, active only).
        """
        params = LegacyGlobalConfigTestData.get_workstationapp_params(
            LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        )
        response = settings_client.get(
            LegacyGlobalConfigTestData.ENDPOINT_WORKSTATIONAPP,
            params=params,
        )

        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstationapp_data_is_list_of_strings(self, settings_client):
        """S: data is a list of strings (app names).

        Empty list is valid when no apps are assigned to this workstation.
        """
        params = LegacyGlobalConfigTestData.get_workstationapp_params(
            LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        )
        response = settings_client.get(
            LegacyGlobalConfigTestData.ENDPOINT_WORKSTATIONAPP,
            params=params,
        )
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in LegacyGlobalConfigTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, f"Missing top-level field: {field}"

        data = json_data.get("data")
        assert isinstance(data, list), f"Expected data to be a list, got: {type(data)}"

        # Each item must be a string (app name)
        for item in data:
            assert isinstance(item, str), f"Each app name must be a string, got: {type(item)}"

    # ------------------------------------------------------------------ #
    # N — Negative: missing workstationid returns error
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstationapp_missing_workstationid_falls_back_to_jwt(self, settings_client):
        """N: Missing workstationid query param — deployed API falls back to JWT claims.

        CONTRACT_CLARIFICATION: When workstationid is omitted, the deployed API falls
        back to the workstationId from JWT claims and returns 200 with an empty list
        (no apps assigned to that workstation in this QA environment).
        The query param is optional in practice, not mandatory.
        """
        response = settings_client.get(LegacyGlobalConfigTestData.ENDPOINT_WORKSTATIONAPP)
        # CONTRACT_CLARIFICATION: returns 200 with fallback to JWT workstation
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True
        assert isinstance(json_data.get("data"), list)

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_workstationapp_without_auth_returns_401(self):
        """A: Request without Authorization returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                LegacyGlobalConfigTestData.ENDPOINT_WORKSTATIONAPP,
                params={"workstationid": LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID},
            )
            ResponseValidator.validate_status_code(
                response,
                [LegacyGlobalConfigTestData.STATUS_UNAUTHORIZED, LegacyGlobalConfigTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()


# ======================================================================
# 5. GET /api/GlobalConfig/workstationdefaultapp
# ======================================================================

@pytest.mark.endpoint("GET /api/globalconfig/workstationdefaultapp")
@pytest.mark.service("Settings")
class TestLegacyGlobalConfigWorkstationDefaultAppAPI:
    """Tests for GET /api/GlobalConfig/workstationdefaultapp."""

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstationdefaultapp_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET /api/GlobalConfig/workstationdefaultapp returns 200.

        CONTRACT_CLARIFICATION: Legacy returns ApiResponse<string> (app name or null);
        modern /api/global-config/workstations/{id}/default-app returns
        ApiResponse<WorkstationAppAssignmentResponse> (different shape).
        """
        params = LegacyGlobalConfigTestData.get_workstationdefaultapp_params(
            LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        )
        response = settings_client.get(
            LegacyGlobalConfigTestData.ENDPOINT_WORKSTATIONDEFAULTAPP,
            params=params,
        )

        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_workstationdefaultapp_data_is_string_or_null(self, settings_client):
        """S: data is a string (default app name) or null if no default is set.

        CONTRACT_CLARIFICATION: Legacy returns ApiResponse<string> — data is the
        app name string or null/empty. Modern returns a different response shape.
        """
        params = LegacyGlobalConfigTestData.get_workstationdefaultapp_params(
            LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID
        )
        response = settings_client.get(
            LegacyGlobalConfigTestData.ENDPOINT_WORKSTATIONDEFAULTAPP,
            params=params,
        )
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in LegacyGlobalConfigTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, f"Missing top-level field: {field}"

        data = json_data.get("data")
        # data is a string (app name) or null
        assert data is None or isinstance(data, str), (
            f"Expected data to be string or null, got: {type(data)}"
        )

    # ------------------------------------------------------------------ #
    # N — Negative: missing workstationid returns error
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_workstationdefaultapp_missing_workstationid_falls_back_to_jwt(self, settings_client):
        """N: Missing workstationid query param — deployed API falls back to JWT claims.

        CONTRACT_CLARIFICATION: When workstationid is omitted, the deployed API falls
        back to the workstationId from JWT claims and returns 200 with empty string
        (no default app set for that workstation).
        Deployed response: {"success":true,"data":"","message":"Data Available"}
        """
        response = settings_client.get(LegacyGlobalConfigTestData.ENDPOINT_WORKSTATIONDEFAULTAPP)
        # CONTRACT_CLARIFICATION: returns 200 with fallback to JWT workstation
        ResponseValidator.validate_status_code(response, LegacyGlobalConfigTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True
        # data is empty string or null when no default app set
        data = json_data.get("data")
        assert data is None or isinstance(data, str), (
            f"Expected data to be string or null, got: {type(data)}"
        )

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_workstationdefaultapp_without_auth_returns_401(self):
        """A: Request without Authorization returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                LegacyGlobalConfigTestData.ENDPOINT_WORKSTATIONDEFAULTAPP,
                params={"workstationid": LegacyGlobalConfigTestData.KNOWN_WORKSTATION_ID},
            )
            ResponseValidator.validate_status_code(
                response,
                [LegacyGlobalConfigTestData.STATUS_UNAUTHORIZED, LegacyGlobalConfigTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
