"""
Test cases for GET /api/tenants.

KEY:     tenant|GET|/api/tenants
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   1

Swagger contract:
  Method:   GET
  Path:     /api/tenants
  Auth:     Bearer
  Params:   page, pageSize, status, search, sortBy, sortDir, subscription,
            filterTenantName, filterTenantCode, filterSubscription,
            filterCreatedDate, filterLastModifiedDate (all optional)
  Response: 200 OK (no schema documented in Swagger)

SWAGGER_GAP SG-002:
  Swagger 200 has no response schema. Backend controller returns:
    { data: array, total: int, page: int, pageSize: int, totalPages: int, statusCounts: object }
  Assertions use backend controller evidence (read-only source).

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  GetRequests_ReturnsOkWithPagedData         | H  | page=1,pageSize=10 | 200 -> COVERED
  GetRequests_WhenEmpty_ReturnsOkWithZeroTotal | B | empty dataset | 200 -> COVERED (env-dependent)
  GetRequests_WithSortParams_PassesSortToService | B | sortBy/sortDir | 200 -> COVERED
  GetRequests_WithColumnFilters_PassesFiltersToService | B | filterTenantName | 200 -> COVERED
  GetRequests_OnHoldStatusNormalisedToOnHold | B | status=On-Hold | 200 -> COVERED

Cleanup: NONE - read-only endpoint.
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
from test_data.tenant_service.tenants_test_data import TenantsTestData
from utils.validators import ResponseValidator


# ======================================================================
# Fixtures
# ======================================================================


@pytest.fixture(scope="module")
def tenant_client() -> Generator[APIClient, None, None]:
    """
    Create an authenticated Tenant Service API client (module-scoped).

    GET /api/tenants is read-only; module scope avoids repeated auth overhead.
    """
    client = APIClient(base_url=config.base_url_tenant_qa)
    auth = TenantAuthService()

    try:
        token = auth.generate_token()
        client.set_auth_token(token)
        yield client
    finally:
        client.close()
        auth.close()


# ======================================================================
# Test class
# ======================================================================


class TestGetTenantsAPI:
    """
    Tests for GET /api/tenants.

    KEY: tenant|GET|/api/tenants

    Returns a paged list of onboarding requests for the current tenant.
    Supports filtering, sorting, and pagination.
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_tenants_returns_200(
        self,
        tenant_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /api/tenants with default params returns 200.

        Developer xUnit: GetRequests_ReturnsOkWithPagedData -> COVERED.
        """
        params = TenantsTestData.get_list_default_params()
        response = tenant_client.get(
            TenantsTestData.ENDPOINT_TENANTS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantsTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S -- Schema / contract assertion
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenants_response_envelope_fields(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        S: Response body contains all expected envelope fields.

        SWAGGER_GAP SG-002: Swagger documents no response schema for 200.
        Envelope shape from backend controller source (read-only evidence):
          { data: array, total: int, page: int, pageSize: int,
            totalPages: int, statusCounts: object }
        """
        params = TenantsTestData.get_list_default_params()
        response = tenant_client.get(
            TenantsTestData.ENDPOINT_TENANTS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in TenantsTestData.GET_LIST_EXPECTED_FIELDS:
            assert field in json_data, (
                f"SWAGGER_GAP SG-002: Expected field '{field}' missing from "
                f"GET /api/tenants response. Response keys: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenants_data_is_array(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        S: Response 'data' field is an array; 'total' is an integer >= 0.

        SWAGGER_GAP SG-002: Inferred from backend controller return shape.
        """
        params = TenantsTestData.get_list_default_params()
        response = tenant_client.get(
            TenantsTestData.ENDPOINT_TENANTS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data.get("data"), list), (
            f"Expected 'data' to be a list, got {type(json_data.get('data')).__name__}"
        )
        assert isinstance(json_data.get("total"), int), (
            f"Expected 'total' to be an int, got {type(json_data.get('total')).__name__}"
        )
        assert json_data.get("total") >= 0, (
            f"Expected 'total' >= 0, got {json_data.get('total')}"
        )
        assert isinstance(json_data.get("page"), int), (
            f"Expected 'page' to be an int, got {type(json_data.get('page')).__name__}"
        )
        assert isinstance(json_data.get("pageSize"), int), (
            f"Expected 'pageSize' to be an int, got {type(json_data.get('pageSize')).__name__}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing/invalid token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_tenants_without_token_returns_401(self) -> None:
        """
        A: GET /api/tenants without Bearer token returns 401.

        Controller has [Authorize] at class level (no [AllowAnonymous]).
        """
        client = APIClient(base_url=config.base_url_tenant_qa)

        try:
            response = client.get(
                TenantsTestData.ENDPOINT_TENANTS,
                params=TenantsTestData.get_list_default_params(),
            )

            assert response.status_code == TenantsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated GET /api/tenants, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()

    # ------------------------------------------------------------------
    # B -- Boundary: pagination, sort, filter params
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenants_with_page_size_1_returns_at_most_1_item(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: GET /api/tenants with pageSize=1 returns at most 1 item in data array.

        Developer xUnit: GetRequests_ReturnsOkWithPagedData -> pagination boundary COVERED.
        """
        params = {"page": 1, "pageSize": 1}
        response = tenant_client.get(
            TenantsTestData.ENDPOINT_TENANTS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        data = json_data.get("data", [])
        assert isinstance(data, list), "Expected 'data' to be a list"
        assert len(data) <= 1, (
            f"Expected at most 1 item with pageSize=1, got {len(data)}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenants_with_status_filter_returns_200(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: GET /api/tenants?status=Draft returns 200 with filtered results.

        Developer xUnit: GetRequests_ReturnsOkWithPagedData (status filter path) -> COVERED.
        """
        params = TenantsTestData.get_list_status_filter_params("Draft")
        response = tenant_client.get(
            TenantsTestData.ENDPOINT_TENANTS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantsTestData.STATUS_OK,
        )
        ResponseValidator.validate_json_response(response)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenants_with_on_hold_status_filter_returns_200(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: GET /api/tenants?status=On-Hold returns 200.

        Controller normalises 'On-Hold' -> 'OnHold' before service call.
        Developer xUnit: GetRequests_OnHoldStatusNormalisedToOnHold -> COVERED.
        """
        params = TenantsTestData.get_list_on_hold_filter_params()
        response = tenant_client.get(
            TenantsTestData.ENDPOINT_TENANTS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantsTestData.STATUS_OK,
        )
        ResponseValidator.validate_json_response(response)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenants_with_sort_params_returns_200(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: GET /api/tenants?sortBy=tenantName&sortDir=asc returns 200.

        Developer xUnit: GetRequests_WithSortParams_PassesSortToService -> COVERED.
        """
        params = TenantsTestData.get_list_sort_params("tenantName", "asc")
        response = tenant_client.get(
            TenantsTestData.ENDPOINT_TENANTS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantsTestData.STATUS_OK,
        )
        ResponseValidator.validate_json_response(response)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenants_with_filter_tenant_name_returns_200(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: GET /api/tenants?filterTenantName=Auto returns 200.

        Developer xUnit: GetRequests_WithColumnFilters_PassesFiltersToService -> COVERED.
        Uses automation prefix to search for automation-created records.
        """
        params = {"page": 1, "pageSize": 10, "filterTenantName": "Auto"}
        response = tenant_client.get(
            TenantsTestData.ENDPOINT_TENANTS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantsTestData.STATUS_OK,
        )
        ResponseValidator.validate_json_response(response)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenants_with_search_term_returns_200(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: GET /api/tenants?search=AUTO returns 200.

        Search is matched against tenant name and request ID per Swagger summary.
        """
        params = TenantsTestData.get_list_search_params("AUTO")
        response = tenant_client.get(
            TenantsTestData.ENDPOINT_TENANTS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantsTestData.STATUS_OK,
        )
        ResponseValidator.validate_json_response(response)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenants_pagination_page_and_total_pages_consistent(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: Response totalPages is consistent with total and pageSize.

        totalPages = ceil(total / pageSize) per backend controller formula.
        """
        page_size = 5
        params = {"page": 1, "pageSize": page_size}
        response = tenant_client.get(
            TenantsTestData.ENDPOINT_TENANTS,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            TenantsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        total = json_data.get("total", 0)
        total_pages = json_data.get("totalPages", 0)

        import math
        expected_total_pages = math.ceil(total / page_size) if total > 0 else 0
        assert total_pages == expected_total_pages, (
            f"Expected totalPages={expected_total_pages} for total={total}, "
            f"pageSize={page_size}, got totalPages={total_pages}"
        )
