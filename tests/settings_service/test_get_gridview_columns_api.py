"""
Test cases for GET GridView Columns API.

GET /api/settings/gridviews/{viewName}/columns

Base URL: config.base_url_settings_qa
Auth: [AllowAnonymous] — this endpoint is PUBLIC (no token required).

IMPORTANT: The GridViewController class has [Authorize] at class level,
but the GetColumns action has [AllowAnonymous] which OVERRIDES the class-level
[Authorize]. This endpoint is intentionally public.

Route param: viewName (string) — the name of the grid view.

Response: GridViewGetResponse (NOT wrapped in ApiResponse)
  { Data: GridViewColumnDetail[], IsExecuted: bool, StatusCode: int,
    ResponseMessage: string, Messages: string? }
  - 200: always (even for not-found — StatusCode=1 indicates not found)
  - StatusCode=0: success
  - StatusCode=1: view not found (Data=[], Messages=null)

GridViewColumnDetail: { Id: Guid, ColumnName: string, DefaultSortOrder: int, IsVisible: bool }

Backend evidence (GridViewController.cs + GridViewService.cs):
  [Route("api/settings/gridviews")]
  [Authorize] (class level)
  [HttpGet("{viewName}/columns")]
  [AllowAnonymous] (overrides class-level Authorize)
  GetColumns([FromRoute] string viewName)
  → service.GetColumnsByViewNameAsync(viewName, claims, ct)
  → returns GridViewGetResponse (no ApiResponse wrapper)

GridViewService:
  - If no columns found: returns { StatusCode=1, IsExecuted=false, Messages=null }
  - If columns found: returns { StatusCode=0, IsExecuted=true, Data=[...] }
  - On exception: returns { StatusCode≠0, IsExecuted=false, ResponseMessage=error }

Valid viewName values: discovered dynamically from backend seed data.
  Known valid viewName from existing framework: 'OrderManager' (used in order service tests).

Developer xUnit scenarios:
  NO_DEVELOPER_TEST_FOUND for GetColumns specifically.
  Derived from: GridViewController.cs + GridViewService.cs + GridViewGetResponse DTO.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.workstation_apps_test_data import WorkstationAppsTestData
from utils.validators import ResponseValidator

# Known valid viewName from backend seed data / existing order service automation
KNOWN_VALID_VIEW_NAME = "OrderManager"

# A viewName that is unlikely to exist in the system
NON_EXISTING_VIEW_NAME = "NonExistingViewXYZ_AutomationTest"


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create authenticated Settings Service API client (for non-anonymous tests)."""
    client = APIClient(base_url=config.base_url_settings_qa)
    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)
    yield client
    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def anonymous_client() -> APIClient:
    """Create unauthenticated Settings Service API client.

    GridView columns endpoint is [AllowAnonymous] — no token needed.
    """
    client = APIClient(base_url=config.base_url_settings_qa)
    # Explicitly remove any Authorization header
    client.session.headers.pop("Authorization", None)
    yield client
    client.close()


@pytest.mark.endpoint("GET /api/settings/gridviews/{viewname}/columns")
@pytest.mark.service("Settings")
class TestGetGridViewColumnsAPI:
    """Tests for GET /api/settings/gridviews/{viewName}/columns."""

    @staticmethod
    def _get_columns(client: APIClient, view_name: str):
        """GET grid view columns for the given viewName."""
        endpoint = f"/api/settings/gridviews/{view_name}/columns"
        return client.get(endpoint)

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke (with auth)
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_gridview_columns_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET /gridviews/{viewName}/columns returns 200.

        NO_DEVELOPER_TEST_FOUND — derived from controller evidence.
        GridViewGetResponse is always HTTP 200 (not-found indicated by StatusCode=1).
        """
        response = self._get_columns(settings_client, KNOWN_VALID_VIEW_NAME)

        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data is not None

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_gridview_columns_response_structure(self, settings_client):
        """S: Response is GridViewGetResponse { Data, IsExecuted, StatusCode, ResponseMessage, Messages }.

        NOTE: Response is NOT wrapped in ApiResponse — it is GridViewGetResponse directly.
        """
        response = self._get_columns(settings_client, KNOWN_VALID_VIEW_NAME)
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in ("data", "isExecuted", "statusCode", "responseMessage"):
            assert field in json_data, f"Missing field '{field}' in GridViewGetResponse"

        assert isinstance(json_data["data"], list), f"data must be a list, got: {type(json_data['data'])}"
        assert isinstance(json_data["isExecuted"], bool), f"isExecuted must be bool"
        assert isinstance(json_data["statusCode"], int), f"statusCode must be int"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_gridview_columns_data_items_have_required_fields(self, settings_client):
        """S: Each item in data has Id, ColumnName, DefaultSortOrder, IsVisible.

        Skips field validation if data is empty (no columns configured for this view).
        """
        response = self._get_columns(settings_client, KNOWN_VALID_VIEW_NAME)
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        items = json_data.get("data", [])
        if not items:
            pytest.skip(f"No columns returned for viewName='{KNOWN_VALID_VIEW_NAME}' — empty data is valid.")

        for item in items:
            assert "id" in item, f"Missing 'id' in GridViewColumnDetail"
            assert "columnName" in item, f"Missing 'columnName' in GridViewColumnDetail"
            assert "defaultSortOrder" in item, f"Missing 'defaultSortOrder' in GridViewColumnDetail"
            assert "isVisible" in item, f"Missing 'isVisible' in GridViewColumnDetail"

            assert isinstance(item["columnName"], str), f"columnName must be str"
            assert isinstance(item["defaultSortOrder"], int), f"defaultSortOrder must be int"
            assert isinstance(item["isVisible"], bool), f"isVisible must be bool"

    # ------------------------------------------------------------------ #
    # A — Authentication: endpoint is PUBLIC (AllowAnonymous)
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_gridview_columns_is_publicly_accessible_without_auth(self, anonymous_client):
        """A: Endpoint is [AllowAnonymous] — returns 200 without Authorization header.

        GridViewController class has [Authorize] but GetColumns action has [AllowAnonymous]
        which overrides the class-level authorization. This is intentional — the SPA needs
        to load grid column definitions before user authentication.
        """
        response = self._get_columns(anonymous_client, KNOWN_VALID_VIEW_NAME)

        # Must return 200 (not 401/403) because endpoint is AllowAnonymous
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data is not None, "Expected JSON response from public endpoint"

    # ------------------------------------------------------------------ #
    # N — Negative: non-existing viewName returns 200 with StatusCode=1
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_gridview_columns_non_existing_view_returns_200_with_status_code_1(
        self,
        settings_client,
    ):
        """N: Non-existing viewName returns HTTP 200 with StatusCode=1 and empty data.

        GridViewService returns { StatusCode=1, IsExecuted=false, Data=[] }
        when no columns exist for the requested viewName.
        HTTP status is always 200 — errors are indicated via StatusCode field.
        """
        response = self._get_columns(settings_client, NON_EXISTING_VIEW_NAME)

        # Always HTTP 200
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        # StatusCode=1 indicates not found
        assert json_data["statusCode"] == 1, (
            f"Expected statusCode=1 for non-existing viewName, got: {json_data['statusCode']}"
        )
        assert json_data["isExecuted"] is False, (
            f"Expected isExecuted=False for non-existing viewName, got: {json_data['isExecuted']}"
        )
        assert json_data["data"] == [], (
            f"Expected empty data for non-existing viewName, got: {json_data['data']}"
        )
