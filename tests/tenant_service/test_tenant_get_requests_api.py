"""
Test cases for Tenant Onboarding Service — GET /api/tenants.

KEY: tenant|GET|/api/tenants
OWNER: Gourav Babu
BRANCH: tenant/tenants-gourav
BATCH: 1

Swagger contract:
  GET /api/tenants
  Auth: Bearer JWT
  Response: 200 TenantOnboardingResponsePagedResultApiResponse

CONTRACT_DRIFT (evidence-based, 2026-09-10):
  Swagger references TenantOnboardingResponsePagedResultApiResponse.
  The deployed QA API returns a FLAT paged result — NO standard
  success/message/errorCode ApiResponse envelope.

  Observed actual response shape:
    {
      "data": [ {...TenantRequestResponse...}, ... ],
      "total": <int>,
      "page": <int>,
      "pageSize": <int>,
      "totalPages": <int>,
      "statusCounts": { "Draft": <int>, "Submitted": <int>, ... }
    }

  Assertions in this file are aligned to the OBSERVED DEPLOYED contract.
  The Swagger schema is still the primary authority for status code (200).
  The envelope shape discrepancy is recorded as CONTRACT_DRIFT for coordinator review.

Developer xUnit scenarios reconciled (TenantsControllerTests.cs):
  - GetRequests_ReturnsOkWithPagedData              -> COVERED: test_get_tenant_requests_returns_200
  - GetRequests_WhenEmpty_ReturnsOkWithZeroTotal    -> COVERED: test_get_tenant_requests_returns_200_when_empty
  - GetRequests_WithSortParams_PassesSortToService  -> COVERED: test_get_tenant_requests_with_sort_params
  - GetRequests_WithColumnFilters                   -> COVERED: test_get_tenant_requests_with_column_filters
  - GetRequests_OnHoldStatusNormalisedToOnHold      -> COVERED: test_get_tenant_requests_on_hold_status_filter
  - (auth negative — not in xUnit)                 -> COVERED: test_get_tenant_requests_without_auth_returns_401

SHARED FILE CHANGES REPORTED:
  config/settings.py: base_url_tenant_qa added (2026-09-10, this batch).
  pytest.ini: tenant_service marker not yet added — reported to Integration Owner.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.tenant_service.tenant_get_requests_test_data import (
    TenantGetRequestsTestData,
)
from utils.validators import ResponseValidator


# ======================================================================
# Fixtures
# ======================================================================


@pytest.fixture(scope="module")
def tenant_client() -> APIClient:
    """
    Create Tenant Service API client with dynamic Bearer auth token.

    NOTE_PP: Tenant QA uses the same PickPro frontend auth service as
    Settings/Order/Inventory (Bearer JWT from base_url_frontend_qa).
    Verified from Swagger security scheme: Bearer JWT.
    base_url_tenant_qa is configured in config/settings.py via BASE_URL_TENANT_QA env var.
    """
    client = APIClient(base_url=config.base_url_tenant_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


# ======================================================================
# GET /api/tenants
# ======================================================================


@pytest.mark.api
@pytest.mark.get
@pytest.mark.smoke
@pytest.mark.positive
@pytest.mark.validation
@pytest.mark.endpoint("GET /api/tenants")
class TestTenantGetRequestsAPI:
    """
    Tests for GET /api/tenants.

    KEY: tenant|GET|/api/tenants
    Swagger: 200 TenantOnboardingResponsePagedResultApiResponse

    CONTRACT_DRIFT: Deployed response is a flat paged result object, not the
    standard {success, data, message, errorCode} ApiResponse envelope used by
    other PickPro services. Assertions use the observed deployed shape.
    """

    # ------------------------------------------------------------------ #
    # H — Happy path
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_tenant_requests_returns_200(
        self,
        tenant_client: APIClient,
        performance_threshold_standard: float,
    ) -> None:
        """
        H: GET /api/tenants with default params returns 200.
        Asserts: status=200, response time within threshold, data is a list.
        Developer scenario: GetRequests_ReturnsOkWithPagedData
        CONTRACT_DRIFT: no success/errorCode envelope; data is at top level.
        """
        response = tenant_client.get(
            TenantGetRequestsTestData.ENDPOINT,
            params=TenantGetRequestsTestData.get_default_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            TenantGetRequestsTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        # NOTE_PP: CONTRACT_DRIFT - no ApiResponse envelope; assert flat paged result.
        assert "data" in json_data, (
            "Response must contain 'data' field"
        )
        assert isinstance(json_data["data"], list), (
            "Response 'data' must be a list"
        )
        assert "total" in json_data, (
            "Response must contain 'total' field"
        )
        assert isinstance(json_data["total"], int), (
            "Response 'total' must be an integer"
        )
        assert json_data["total"] >= 0, (
            f"Response 'total' must be >= 0, got {json_data['total']}"
        )

    # ------------------------------------------------------------------ #
    # S — Contract / schema assertion
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.validation
    def test_get_tenant_requests_response_schema_structure(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        S: Validates the actual deployed response schema fields are present.
        Asserts: data, total, page, pageSize, totalPages, statusCounts all present.
        CONTRACT_DRIFT: flat paged result, not the standard ApiResponse envelope.
        """
        response = tenant_client.get(
            TenantGetRequestsTestData.ENDPOINT,
            params=TenantGetRequestsTestData.get_default_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            TenantGetRequestsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in TenantGetRequestsTestData.EXPECTED_RESPONSE_FIELDS:
            assert field in json_data, (
                f"Expected response field '{field}' not found in response. "
                f"CONTRACT_DRIFT: response is a flat paged result."
            )

        assert isinstance(json_data["data"], list), (
            "data must be a list"
        )
        assert isinstance(json_data["total"], int), (
            "total must be an integer"
        )
        assert isinstance(json_data["page"], int), (
            "page must be an integer"
        )
        assert isinstance(json_data["pageSize"], int), (
            "pageSize must be an integer"
        )
        assert isinstance(json_data["totalPages"], int), (
            "totalPages must be an integer"
        )
        assert isinstance(json_data["statusCounts"], dict), (
            "statusCounts must be a dict"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.validation
    def test_get_tenant_requests_item_schema(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        S: Validates that each item in data[] has the expected TenantRequestResponse fields.
        Asserts: id, tenantName, tenantCode, status, owner, createdBy, createdDate present.
        Developer scenario: GetRequests_ReturnsOkWithPagedData
        """
        response = tenant_client.get(
            TenantGetRequestsTestData.ENDPOINT,
            params=TenantGetRequestsTestData.get_default_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            TenantGetRequestsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        items = json_data.get("data", [])
        assert isinstance(items, list)

        # NOTE_PP: Only assert item schema if items are present.
        # Empty result is covered by test_get_tenant_requests_returns_200_when_empty.
        if len(items) > 0:
            first_item = items[0]
            for field in TenantGetRequestsTestData.EXPECTED_ITEM_FIELDS:
                assert field in first_item, (
                    f"Expected item field '{field}' not found in data[0]"
                )

    # ------------------------------------------------------------------ #
    # H — Happy path: empty result set
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenant_requests_returns_200_when_empty(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        H: GET /api/tenants with page=9999 returns 200 with empty data list.
        Asserts: status=200, data is empty list, total >= 0.
        Developer scenario: GetRequests_WhenEmpty_ReturnsOkWithZeroTotal
        NOTE_PP: Using a very high page number exercises the empty result path
        safely without requiring known test data to be absent.
        """
        response = tenant_client.get(
            TenantGetRequestsTestData.ENDPOINT,
            params={"page": 9999, "pageSize": 10},
        )

        ResponseValidator.validate_status_code(
            response,
            TenantGetRequestsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert "data" in json_data
        assert isinstance(json_data["data"], list), (
            "data must be a list even when result is empty"
        )
        assert len(json_data["data"]) == 0, (
            f"Expected empty data list at page=9999 but got {len(json_data['data'])} items"
        )
        assert json_data.get("total", 0) >= 0, (
            "total must be >= 0"
        )

    # ------------------------------------------------------------------ #
    # B — Boundary: pagination
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenant_requests_pagination_respects_page_size(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: GET /api/tenants with pageSize=25 returns at most 25 items.
        Asserts: status=200, data.length <= 25, pageSize == 25.
        """
        params = TenantGetRequestsTestData.get_params_page1_size25()

        response = tenant_client.get(
            TenantGetRequestsTestData.ENDPOINT,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantGetRequestsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        items = json_data.get("data", [])
        assert isinstance(items, list)
        assert len(items) <= 25, (
            f"Expected at most 25 items but got {len(items)}"
        )
        assert json_data.get("pageSize") == 25, (
            f"Expected pageSize=25 but got {json_data.get('pageSize')}"
        )

    # ------------------------------------------------------------------ #
    # B — Boundary: sort parameters
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenant_requests_with_sort_params(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: GET /api/tenants with sortBy=tenantName sortDir=asc returns 200.
        Asserts: status=200, data is a list.
        Developer scenario: GetRequests_WithSortParams_PassesSortToService
        NOTE_PP: Verifies the API accepts sort parameters without error.
        Sort order assertion omitted — no guaranteed data state in QA.
        """
        params = TenantGetRequestsTestData.get_params_with_sort(
            sort_by="tenantName",
            sort_dir=TenantGetRequestsTestData.SORT_DIR_ASC,
        )

        response = tenant_client.get(
            TenantGetRequestsTestData.ENDPOINT,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantGetRequestsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data.get("data"), list), (
            "data must be a list when sort params are provided"
        )

    # ------------------------------------------------------------------ #
    # B — Boundary: column filters
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenant_requests_with_column_filters(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: GET /api/tenants with filterTenantName returns 200 without error.
        Asserts: status=200, data is a list (empty when filter matches nothing).
        Developer scenario: GetRequests_WithColumnFilters_PassesFiltersToService
        NOTE_PP: Filter value is a non-matching string to safely avoid depending
        on pre-existing shared QA data. Expects empty data list.
        """
        params = TenantGetRequestsTestData.get_params_with_tenant_name_filter(
            "AUTO_FILTER_TEST_NONEXISTENT"
        )

        response = tenant_client.get(
            TenantGetRequestsTestData.ENDPOINT,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantGetRequestsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data.get("data"), list), (
            "data must be a list even when filter matches nothing"
        )
        assert json_data.get("total") == 0, (
            f"Expected total=0 for non-existent filter but got {json_data.get('total')}"
        )

    # ------------------------------------------------------------------ #
    # B — Boundary: On-Hold status normalisation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenant_requests_on_hold_status_filter(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: GET /api/tenants with status=On-Hold (hyphenated) returns 200.
        Controller normalises "On-Hold" -> "OnHold" before passing to service.
        Asserts: status=200, data is a list.
        Developer scenario: GetRequests_OnHoldStatusNormalisedToOnHold
        """
        params = TenantGetRequestsTestData.get_params_on_hold_status()

        response = tenant_client.get(
            TenantGetRequestsTestData.ENDPOINT,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantGetRequestsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data.get("data"), list), (
            "data must be a list for On-Hold status filter"
        )

    # ------------------------------------------------------------------ #
    # B — Boundary: status filter (Draft)
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenant_requests_with_status_filter_draft(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: GET /api/tenants with status=Draft returns 200.
        Asserts: status=200, data is a list, all items have status=Draft.
        """
        params = TenantGetRequestsTestData.get_params_with_status_filter(
            TenantGetRequestsTestData.STATUS_FILTER_DRAFT
        )

        response = tenant_client.get(
            TenantGetRequestsTestData.ENDPOINT,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantGetRequestsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        items = json_data.get("data", [])
        assert isinstance(items, list)

        # NOTE_PP: Verify filter is applied — each returned item must be Draft.
        for item in items:
            assert item.get("status") == "Draft", (
                f"Expected status=Draft for all items but got status={item.get('status')} "
                f"for item id={item.get('id')}"
            )

    # ------------------------------------------------------------------ #
    # A — Auth: missing Bearer token -> 401
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_tenant_requests_without_auth_returns_401(self) -> None:
        """
        A: GET /api/tenants without Authorization header returns 401 or 403.
        Asserts: status in [401, 403].
        NOTE_PP: Swagger documents Bearer JWT as required. Unauthenticated
        requests must be rejected by the Tenant QA service.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        # NOTE_PP: Remove any default auth header to simulate unauthenticated call.
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                TenantGetRequestsTestData.ENDPOINT,
                params=TenantGetRequestsTestData.get_default_params(),
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    TenantGetRequestsTestData.STATUS_UNAUTHORIZED,
                    TenantGetRequestsTestData.STATUS_FORBIDDEN,
                ],
            )

        finally:
            client.close()
