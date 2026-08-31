"""
Test cases for GET Settings Audit API.

GET /api/settings/audit

Base URL: config.base_url_settings_qa
Auth: [Authorize] — Bearer token required.

Query parameters (AuditQueryRequest):
  Page: int (default 1, must be >= 1)
  PageSize: int (default 20, max 25 per AuditMaxPageSize config)
  FromDate: datetime? (optional, UTC)
  ToDate: datetime? (optional, UTC)

Response: ApiResponse<AuditPagedResponse>
  - 200: success=true, data={ Items: [...], TotalCount: int, Page: int, PageSize: int }
  - 422: INVALID_PAGE if Page < 1
  - 422: INVALID_PAGE_SIZE if PageSize < 1 or > max
  - 422: INVALID_DATE_RANGE if FromDate > ToDate

Backend evidence (SettingAuditController.cs + SettingAuditService.cs):
  [Route("api/settings/audit")]
  [Authorize]
  [HttpGet]
  GetAudit([FromQuery] AuditQueryRequest request)
  → service.QueryAsync(request, claims)
  → returns ApiResponse<AuditPagedResponse>

AuditPagedResponse: { Items: AuditEntryResponse[], TotalCount: int, Page: int, PageSize: int }

Developer xUnit scenarios:
  NO_DEVELOPER_TEST_FOUND for GetAudit specifically.
  Derived from: controller + service validation logic + DTO evidence.

NOTE: Zero records is a valid response (fresh tenant or no mutations).
      Do NOT assert on specific record counts.
      Do NOT skip H/S tests because data is empty.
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


@pytest.mark.endpoint("GET /api/settings/audit")
@pytest.mark.service("Settings")
class TestGetSettingsAuditAPI:
    """Tests for GET /api/settings/audit."""

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_settings_audit_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET /audit with default params returns 200 success=true.

        NO_DEVELOPER_TEST_FOUND — derived from controller evidence.
        Zero records is valid (empty data list is an acceptable response).
        """
        response = settings_client.get(
            WorkstationAppsTestData.ENDPOINT_SETTINGS_AUDIT,
            params={"Page": 1, "PageSize": 20},
        )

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
    def test_get_settings_audit_response_envelope_structure(self, settings_client):
        """S: Response envelope contains success, data, message, errorCode."""
        response = settings_client.get(
            WorkstationAppsTestData.ENDPOINT_SETTINGS_AUDIT,
            params={"Page": 1, "PageSize": 20},
        )
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in WorkstationAppsTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, f"Missing top-level field: {field}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_settings_audit_data_contains_paged_response_fields(self, settings_client):
        """S: data contains Items (list), TotalCount (int), Page (int), PageSize (int)."""
        response = settings_client.get(
            WorkstationAppsTestData.ENDPOINT_SETTINGS_AUDIT,
            params={"Page": 1, "PageSize": 20},
        )
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data.get("data")
        assert isinstance(data, dict), f"Expected data to be a dict, got: {type(data)}"

        # Required paged response fields
        assert "items" in data, "Missing 'items' in AuditPagedResponse"
        assert "totalCount" in data, "Missing 'totalCount' in AuditPagedResponse"
        assert "page" in data, "Missing 'page' in AuditPagedResponse"
        assert "pageSize" in data, "Missing 'pageSize' in AuditPagedResponse"

        assert isinstance(data["items"], list), f"items must be a list, got: {type(data['items'])}"
        assert isinstance(data["totalCount"], int), f"totalCount must be int, got: {type(data['totalCount'])}"
        assert isinstance(data["page"], int), f"page must be int, got: {type(data['page'])}"
        assert isinstance(data["pageSize"], int), f"pageSize must be int, got: {type(data['pageSize'])}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_settings_audit_page_and_pagesize_reflected_in_response(self, settings_client):
        """S: Requested Page and PageSize are reflected in the response data."""
        response = settings_client.get(
            WorkstationAppsTestData.ENDPOINT_SETTINGS_AUDIT,
            params={"Page": 1, "PageSize": 5},
        )
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data["data"]
        assert data["page"] == 1, f"Expected page=1, got: {data['page']}"
        assert data["pageSize"] == 5, f"Expected pageSize=5, got: {data['pageSize']}"

    # ------------------------------------------------------------------ #
    # B — Boundary: zero records is valid
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_settings_audit_items_is_list_even_when_empty(self, settings_client):
        """B: items is always a list (may be empty when no audit records exist).

        Zero records is valid — do NOT skip or fail on empty data.
        """
        response = settings_client.get(
            WorkstationAppsTestData.ENDPOINT_SETTINGS_AUDIT,
            params={"Page": 1, "PageSize": 20},
        )
        ResponseValidator.validate_status_code(response, WorkstationAppsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data["data"]["items"], list), (
            "items must always be a list (empty or populated)"
        )

    # ------------------------------------------------------------------ #
    # V — Validation: invalid Page returns 422
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_settings_audit_invalid_page_zero_returns_422(self, settings_client):
        """V: Page=0 returns 422 INVALID_PAGE.

        Service: if (request.Page < 1) return Fail("Page must be >= 1", "INVALID_PAGE")
        """
        response = settings_client.get(
            WorkstationAppsTestData.ENDPOINT_SETTINGS_AUDIT,
            params={"Page": 0, "PageSize": 20},
        )
        ResponseValidator.validate_status_code(
            response,
            [WorkstationAppsTestData.STATUS_UNPROCESSABLE_ENTITY, WorkstationAppsTestData.STATUS_BAD_REQUEST],
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_settings_audit_invalid_page_size_zero_returns_422(self, settings_client):
        """V: PageSize=0 returns 422 INVALID_PAGE_SIZE.

        Service: if (request.PageSize < 1 || request.PageSize > max) return Fail(...)
        """
        response = settings_client.get(
            WorkstationAppsTestData.ENDPOINT_SETTINGS_AUDIT,
            params={"Page": 1, "PageSize": 0},
        )
        ResponseValidator.validate_status_code(
            response,
            [WorkstationAppsTestData.STATUS_UNPROCESSABLE_ENTITY, WorkstationAppsTestData.STATUS_BAD_REQUEST],
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_settings_audit_invalid_date_range_returns_422(self, settings_client):
        """V: FromDate > ToDate returns 422 INVALID_DATE_RANGE.

        Service: if (FromDate > ToDate) return Fail("FromDate must not be later than ToDate", ...)
        """
        response = settings_client.get(
            WorkstationAppsTestData.ENDPOINT_SETTINGS_AUDIT,
            params={
                "Page": 1,
                "PageSize": 20,
                "FromDate": "2026-12-31T00:00:00Z",
                "ToDate": "2026-01-01T00:00:00Z",
            },
        )
        ResponseValidator.validate_status_code(
            response,
            [WorkstationAppsTestData.STATUS_UNPROCESSABLE_ENTITY, WorkstationAppsTestData.STATUS_BAD_REQUEST],
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_settings_audit_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403.

        [Authorize] attribute confirmed on SettingAuditController.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                WorkstationAppsTestData.ENDPOINT_SETTINGS_AUDIT,
                params={"Page": 1, "PageSize": 20},
            )
            ResponseValidator.validate_status_code(
                response,
                [WorkstationAppsTestData.STATUS_UNAUTHORIZED, WorkstationAppsTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
