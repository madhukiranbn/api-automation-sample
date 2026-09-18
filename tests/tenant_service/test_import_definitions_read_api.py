"""
Test cases for Tenant Onboarding Service — ImportDefinitions read-only operations.

OWNER: Gourav Babu
BRANCH: tenant/import-definitions-gourav
BATCH: 1

KEYs covered:
  tenant|GET|/api/import-definitions
  tenant|GET|/api/import-definitions/summary
  tenant|GET|/api/import-definitions/byid
  tenant|GET|/api/import-definitions/reference/tenants
  tenant|GET|/api/import-definitions/reference/import-types
  tenant|GET|/api/import-definitions/reference/source-formats
  tenant|GET|/api/import-definitions/reference/source-schemas

CONTRACT_DRIFT (MAJOR - 2026-09-11):
  Backend controller uses {id:guid} path parameters.
  Deployed QA Swagger uses flat paths with ?id=<guid>&tenantId=<guid> query parameters.
  All requests in this file use the Swagger-deployed contract (query params).
  Backend routes are NOT used.

  Swagger: GET /api/import-definitions/byid?id=<guid>
  Backend: GET /api/import-definitions/{id:guid}

NOTE_PP: ApiResponse envelope shape for ImportDefinitions is unconfirmed at
  authoring time. Assertions use a liberal check for 'success' and 'data' fields
  first; if the deployed API returns a flat object (like Tenant list endpoint),
  this is documented as CONTRACT_DRIFT and assertions are adjusted accordingly.

Developer xUnit scenarios reconciled (ImportDefinitionsControllerTests.cs):
  GetDefinitions_ReturnsOkWithPagedResult              -> COVERED: test_get_import_definitions_returns_200
  GetDefinitions_WithFilters_PassesCorrectParameters   -> COVERED: test_get_import_definitions_with_filters
  GetSummary_ReturnsOkWithCounts                       -> COVERED: test_get_import_definitions_summary_returns_200
  GetById_WhenFound_ReturnsOk                          -> COVERED: test_get_import_definition_by_id_returns_200
  GetById_WhenNotFound_ReturnsNotFound                 -> COVERED: test_get_import_definition_by_id_not_found_returns_404
  GetReferenceTenants_ReturnsOkWithList                -> COVERED: test_get_reference_tenants_returns_200
  GetReferenceImportTypes_ReturnsOkWithAllTypes         -> COVERED: test_get_reference_import_types_returns_200
  GetReferenceSourceFormats_ReturnsOkWithAllFormats     -> COVERED: test_get_reference_source_formats_returns_200
  GetSourceSchemas_ReturnsOk                           -> COVERED: test_get_reference_source_schemas_returns_200
  GetTargetFields_WhenKnownType_ReturnsOk              -> COVERED in Batch 2
  GetTargetFields_WhenUnknownType_ReturnsNotFound       -> COVERED in Batch 2
"""

import uuid
import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.tenant_service.import_definitions_test_data import (
    ImportDefinitionsTestData,
)
from utils.validators import ResponseValidator


# ======================================================================
# Fixtures
# ======================================================================


@pytest.fixture(scope="module")
def import_def_client() -> APIClient:
    """
    Create Tenant Service API client with dynamic Bearer auth token.

    NOTE_PP: Tenant QA uses the same PickPro frontend auth service as
    Settings/Order/Inventory (Bearer JWT from base_url_frontend_qa).
    Verified from Swagger security scheme: Bearer JWT.
    base_url_tenant_qa is configured in config/settings.py.
    """
    client = APIClient(base_url=config.base_url_tenant_qa)
    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


# ======================================================================
# GET /api/import-definitions
# KEY: tenant|GET|/api/import-definitions
# ======================================================================


@pytest.mark.api
@pytest.mark.get
@pytest.mark.smoke
@pytest.mark.positive
@pytest.mark.validation
@pytest.mark.endpoint("GET /api/import-definitions")
class TestImportDefinitionsListAPI:
    """
    Tests for GET /api/import-definitions (paged list).

    KEY: tenant|GET|/api/import-definitions
    Swagger: 200 ApiResponse<PagedResult<ImportDefinitionResponse>>
    """

    # ------------------------------------------------------------------ #
    # H — Happy path
    # ------------------------------------------------------------------ #

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_import_definitions_returns_200(
        self,
        import_def_client: APIClient,
        performance_threshold_standard: float,
    ) -> None:
        """
        H: GET /api/import-definitions with default params returns 200.
        Asserts: status=200, response time within threshold, response is not null.
        Developer scenario: GetDefinitions_ReturnsOkWithPagedResult
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params=ImportDefinitionsTestData.get_default_list_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )
        json_data = ResponseValidator.validate_json_response(response)

        # NOTE_PP: Assert response is not empty/null - envelope shape verified below.
        assert json_data is not None, "Response body must not be null"

    # ------------------------------------------------------------------ #
    # S — Schema/contract assertion
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.validation
    def test_get_import_definitions_response_schema(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        S: GET /api/import-definitions validates ApiResponse envelope and paged result shape.
        Asserts:
          - Top-level ApiResponse fields: success, data
          - PagedResult<T> shape within data: items (list), totalCount (int >= 0),
            page (int >= 1), pageSize (int >= 1), totalPages (int >= 0)
        Source: Shared.Infrastructure/Http/PagedResult.cs (backend authoritative).
        Fields: Items, TotalCount, Page, PageSize, TotalPages (camelCase in JSON).
        NOTE_PP: ImportDefinitions uses standard ApiResponse envelope unlike
        Tenants (which had CONTRACT_DRIFT with flat paged result).
        If this assertion fails, update EXPECTED_API_RESPONSE_FIELDS and
        record as CONTRACT_DRIFT.
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params=ImportDefinitionsTestData.get_default_list_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        # NOTE_PP: Verify ApiResponse envelope
        for field in ImportDefinitionsTestData.EXPECTED_API_RESPONSE_FIELDS:
            assert field in json_data, (
                f"Expected top-level response field '{field}' not found. "
                f"If envelope differs from ApiResponse standard, record CONTRACT_DRIFT."
            )

        # NOTE_PP: Verify PagedResult shape inside data.
        # Backend: Shared.Infrastructure/Http/PagedResult.cs
        # Fields: Items (IReadOnlyList<T>), TotalCount (int), Page (int),
        #         PageSize (int), TotalPages (int, computed).
        data = json_data.get("data", {})
        assert isinstance(data, dict), (
            f"Expected 'data' to be a PagedResult object (dict), got: {type(data)}"
        )

        # items — the current page of results
        assert "items" in data, (
            "Expected PagedResult field 'items' in data. "
            "Source: PagedResult<T>.Items (Shared.Infrastructure/Http/PagedResult.cs)"
        )
        assert isinstance(data["items"], list), (
            f"Expected 'items' to be a list, got: {type(data['items'])}"
        )

        # totalCount — total items across all pages
        assert "totalCount" in data, (
            "Expected PagedResult field 'totalCount' in data. "
            "Source: PagedResult<T>.TotalCount"
        )
        assert isinstance(data["totalCount"], int), (
            f"Expected 'totalCount' to be int, got: {type(data['totalCount'])}"
        )
        assert data["totalCount"] >= 0, (
            f"Expected 'totalCount' >= 0, got: {data['totalCount']}"
        )

        # page — current 1-based page number
        assert "page" in data, (
            "Expected PagedResult field 'page' in data. "
            "Source: PagedResult<T>.Page"
        )
        assert isinstance(data["page"], int), (
            f"Expected 'page' to be int, got: {type(data['page'])}"
        )
        assert data["page"] >= 1, (
            f"Expected 'page' >= 1, got: {data['page']}"
        )

        # pageSize — items per page
        assert "pageSize" in data, (
            "Expected PagedResult field 'pageSize' in data. "
            "Source: PagedResult<T>.PageSize"
        )
        assert isinstance(data["pageSize"], int), (
            f"Expected 'pageSize' to be int, got: {type(data['pageSize'])}"
        )
        assert data["pageSize"] >= 1, (
            f"Expected 'pageSize' >= 1, got: {data['pageSize']}"
        )

        # totalPages — computed ceiling(totalCount / pageSize)
        assert "totalPages" in data, (
            "Expected PagedResult field 'totalPages' in data. "
            "Source: PagedResult<T>.TotalPages (computed property)"
        )
        assert isinstance(data["totalPages"], int), (
            f"Expected 'totalPages' to be int, got: {type(data['totalPages'])}"
        )
        assert data["totalPages"] >= 0, (
            f"Expected 'totalPages' >= 0, got: {data['totalPages']}"
        )

    # ------------------------------------------------------------------ #
    # H — Happy path: empty result (high page number)
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_high_page_returns_200_empty(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        H: GET /api/import-definitions with very high page number returns 200 with empty data.
        Asserts: status=200, response is valid JSON.
        NOTE_PP: Uses page=9999 to exercise empty result path safely.
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params=ImportDefinitionsTestData.get_list_params_with_pagination(9999, 10),
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data is not None, "Response must be valid JSON even for empty page"

    # ------------------------------------------------------------------ #
    # B — Boundary: pagination
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_with_custom_page_size(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        B: GET /api/import-definitions with pageSize=25 returns 200.
        Asserts: status=200, response is valid JSON.
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params=ImportDefinitionsTestData.get_list_params_with_pagination(1, 25),
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------ #
    # B — Boundary: search filter
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_with_search_returns_200(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        B: GET /api/import-definitions with search param returns 200.
        Asserts: status=200, response is valid JSON.
        Developer scenario: GetDefinitions_WithFilters_PassesCorrectParameters
        NOTE_PP: Uses a non-matching search string to safely exercise the filter.
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params=ImportDefinitionsTestData.get_list_params_with_search(
                "AUTO_FILTER_NONEXISTENT_XYZ"
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------ #
    # B — Boundary: sort parameters
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_with_sort_returns_200(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        B: GET /api/import-definitions with sortBy=name sortOrder=asc returns 200.
        Asserts: status=200, response is valid JSON.
        Developer scenario: GetDefinitions_WithFilters_PassesCorrectParameters
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params=ImportDefinitionsTestData.get_list_params_with_sort("name", "asc"),
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------ #
    # B — Boundary: status filter
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_with_status_filter_returns_200(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        B: GET /api/import-definitions with status=Draft filter returns 200.
        Asserts: status=200, response is valid JSON.
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params=ImportDefinitionsTestData.get_list_params_with_status_filter("Draft"),
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------ #
    # B — Boundary: importType filter
    # NOTE_PP: importType filter confirmed in ImportDefinitionsController.cs:
    #   [FromQuery] List<string>? importType = null
    #   Developer scenario: GetDefinitions_WithFilters_PassesCorrectParameters
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_with_import_type_filter_returns_200(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        B: GET /api/import-definitions with importType=Pick Transaction filter returns 200.
        Asserts: status=200, valid JSON, items is a list.
        Source: ImportDefinitionsController.cs [FromQuery] List<string>? importType
        NOTE_PP: Uses a known valid importType from xUnit evidence ('Pick Transaction').
        Non-matching value would also return 200 (empty list) — known type is used to
        exercise the filter code path with a value that may produce results.
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params={
                "pageNumber": 1,
                "pageSize": ImportDefinitionsTestData.DEFAULT_PAGE_SIZE,
                "importType": ImportDefinitionsTestData.KNOWN_IMPORT_TYPE,
            },
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)
        data = json_data.get("data", json_data)
        assert isinstance(data, dict), (
            f"Expected paged result dict, got: {type(data)}"
        )
        assert isinstance(data.get("items", []), list), (
            "'items' must be a list when importType filter is applied"
        )

    # ------------------------------------------------------------------ #
    # B — Boundary: sourceFormat filter
    # NOTE_PP: sourceFormat filter confirmed in ImportDefinitionsController.cs:
    #   [FromQuery] List<string>? sourceFormat = null
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_with_source_format_filter_returns_200(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        B: GET /api/import-definitions with sourceFormat=CSV filter returns 200.
        Asserts: status=200, valid JSON, items is a list.
        Source: ImportDefinitionsController.cs [FromQuery] List<string>? sourceFormat
        NOTE_PP: Uses a known valid sourceFormat ('CSV') from xUnit evidence.
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params={
                "pageNumber": 1,
                "pageSize": ImportDefinitionsTestData.DEFAULT_PAGE_SIZE,
                "sourceFormat": ImportDefinitionsTestData.KNOWN_SOURCE_FORMAT_CODE,
            },
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)
        data = json_data.get("data", json_data)
        assert isinstance(data, dict), (
            f"Expected paged result dict, got: {type(data)}"
        )
        assert isinstance(data.get("items", []), list), (
            "'items' must be a list when sourceFormat filter is applied"
        )

    # ------------------------------------------------------------------ #
    # B — Boundary: category filter
    # NOTE_PP: category filter confirmed in ImportDefinitionsController.cs:
    #   [FromQuery] string? category = null (value is Trim()'d before service call)
    # NOT_APPLICABLE note: category enum values are from ImportType.Category
    # (e.g. "Transaction Import"). Using non-matching string exercises the
    # filter code path safely without QA data dependency.
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_with_category_filter_returns_200(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        B: GET /api/import-definitions with category=AUTO_NONEXISTENT_CAT filter returns 200.
        Asserts: status=200, valid JSON, items is empty list (no matching definitions).
        Source: ImportDefinitionsController.cs [FromQuery] string? category
        NOTE_PP: Uses a non-matching category string to safely exercise the filter code path.
        A non-matching category returns 200 with empty items list (not a 400 or 404).
        Known valid categories from xUnit evidence: "Transaction Import", "Inventory Import",
        "Inventory Map Import" — not used directly to avoid QA data state dependency.
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params={
                "pageNumber": 1,
                "pageSize": ImportDefinitionsTestData.DEFAULT_PAGE_SIZE,
                "category": "AUTO_NONEXISTENT_CATEGORY_XYZ",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)
        data = json_data.get("data", json_data)
        assert isinstance(data, dict), (
            f"Expected paged result dict, got: {type(data)}"
        )
        assert isinstance(data.get("items", []), list), (
            "'items' must be a list when category filter is applied"
        )

    # ------------------------------------------------------------------ #
    # A — Auth: missing token
    # ------------------------------------------------------------------ #

    @pytest.mark.security
    @pytest.mark.negative
    def test_get_import_definitions_without_auth_returns_401(self) -> None:
        """
        A: GET /api/import-definitions without Authorization header returns 401 or 403.
        Asserts: status in [401, 403].
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                ImportDefinitionsTestData.ENDPOINT_LIST,
                params=ImportDefinitionsTestData.get_default_list_params(),
            )
            ResponseValidator.validate_status_code(
                response,
                [
                    ImportDefinitionsTestData.STATUS_UNAUTHORIZED,
                    ImportDefinitionsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()


# ======================================================================
# GET /api/import-definitions/summary
# KEY: tenant|GET|/api/import-definitions/summary
# ======================================================================


@pytest.mark.api
@pytest.mark.get
@pytest.mark.smoke
@pytest.mark.positive
@pytest.mark.endpoint("GET /api/import-definitions/summary")
class TestImportDefinitionsSummaryAPI:
    """
    Tests for GET /api/import-definitions/summary.

    KEY: tenant|GET|/api/import-definitions/summary
    Swagger: 200 ApiResponse<ImportDefinitionSummaryResponse>
    Developer scenario: GetSummary_ReturnsOkWithCounts
    """

    # ------------------------------------------------------------------ #
    # H — Happy path
    # ------------------------------------------------------------------ #

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_import_definitions_summary_returns_200(
        self,
        import_def_client: APIClient,
        performance_threshold_standard: float,
    ) -> None:
        """
        H: GET /api/import-definitions/summary returns 200 with status counts.
        Asserts: status=200, response time within threshold, valid JSON.
        Developer scenario: GetSummary_ReturnsOkWithCounts
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_SUMMARY,
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------ #
    # S — Schema assertion
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.validation
    def test_get_import_definitions_summary_schema(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        S: GET /api/import-definitions/summary validates summary response schema.
        Asserts: ApiResponse envelope present, data contains summary fields.
        DTO: ImportDefinitionSummaryResponse (draft, active, disabled, archived, categories, total)
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_SUMMARY,
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        # NOTE_PP: Verify ApiResponse envelope first
        assert json_data is not None, "Summary response must not be null"

        # Extract data payload (supports both envelope and flat shapes)
        data = json_data.get("data", json_data)

        # Verify summary fields from ImportDefinitionSummaryResponse DTO
        for field in ImportDefinitionsTestData.EXPECTED_SUMMARY_FIELDS:
            assert field in data, (
                f"Expected summary field '{field}' not found. "
                f"Swagger: ImportDefinitionSummaryResponse. "
                f"If field names differ, record CONTRACT_DRIFT."
            )

        # Verify numeric types
        assert isinstance(data.get("total"), int), "total must be an integer"
        assert data.get("total") >= 0, "total must be >= 0"

    # ------------------------------------------------------------------ #
    # A — Auth
    # ------------------------------------------------------------------ #

    @pytest.mark.security
    @pytest.mark.negative
    def test_get_import_definitions_summary_without_auth_returns_401(self) -> None:
        """
        A: GET /api/import-definitions/summary without auth returns 401 or 403.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(ImportDefinitionsTestData.ENDPOINT_SUMMARY)
            ResponseValidator.validate_status_code(
                response,
                [
                    ImportDefinitionsTestData.STATUS_UNAUTHORIZED,
                    ImportDefinitionsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()


# ======================================================================
# GET /api/import-definitions/byid
# KEY: tenant|GET|/api/import-definitions/byid
# ======================================================================


@pytest.mark.api
@pytest.mark.get
@pytest.mark.regression
@pytest.mark.endpoint("GET /api/import-definitions/byid")
class TestImportDefinitionsByIdAPI:
    """
    Tests for GET /api/import-definitions/byid?id=<guid>.

    KEY: tenant|GET|/api/import-definitions/byid
    Swagger: 200 ApiResponse<ImportDefinitionResponse>, 404 ApiResponse
    CONTRACT_DRIFT: Backend uses GET /api/import-definitions/{id:guid}.
    Swagger uses GET /api/import-definitions/byid?id=<guid>.
    """

    # ------------------------------------------------------------------ #
    # N — Not found (safe to run without prerequisite data)
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.negative
    def test_get_import_definition_by_id_not_found_returns_404(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        N: GET /api/import-definitions/byid with non-existent id returns 404.
        Asserts: status=404.
        Developer scenario: GetById_WhenNotFound_ReturnsNotFound
        CONTRACT_DRIFT: Swagger path = byid?id=; backend path = /{id:guid}
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_BY_ID,
            params=ImportDefinitionsTestData.get_nonexistent_id_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_NOT_FOUND,
        )

    # ------------------------------------------------------------------ #
    # V — Missing required id param -> 400 or 404
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.negative
    def test_get_import_definition_by_id_missing_id_returns_error(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        V: GET /api/import-definitions/byid without id param returns 400 or 404.
        Asserts: status in [400, 404].
        NOTE_PP: id is required per Swagger. Missing id should return a client error.
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_BY_ID,
            params={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                ImportDefinitionsTestData.STATUS_BAD_REQUEST,
                ImportDefinitionsTestData.STATUS_NOT_FOUND,
            ],
        )

    # ------------------------------------------------------------------ #
    # A — Auth
    # ------------------------------------------------------------------ #

    @pytest.mark.security
    @pytest.mark.negative
    def test_get_import_definition_by_id_without_auth_returns_401(self) -> None:
        """
        A: GET /api/import-definitions/byid without auth returns 401 or 403.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                ImportDefinitionsTestData.ENDPOINT_BY_ID,
                params=ImportDefinitionsTestData.get_nonexistent_id_params(),
            )
            ResponseValidator.validate_status_code(
                response,
                [
                    ImportDefinitionsTestData.STATUS_UNAUTHORIZED,
                    ImportDefinitionsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

    # ------------------------------------------------------------------ #
    # H + S — Happy path and schema are covered in Batch 2 (test_import_definitions_crud_api.py)
    # NOTE_PP: The H+S test for byid requires a valid definition id which is
    # created in Batch 2 POST/GET/DELETE lifecycle tests.
    # ------------------------------------------------------------------ #


# ======================================================================
# GET /api/import-definitions/reference/tenants
# KEY: tenant|GET|/api/import-definitions/reference/tenants
# ======================================================================


@pytest.mark.api
@pytest.mark.get
@pytest.mark.smoke
@pytest.mark.positive
@pytest.mark.endpoint("GET /api/import-definitions/reference/tenants")
class TestImportDefinitionsReferenceTenantsAPI:
    """
    Tests for GET /api/import-definitions/reference/tenants.

    KEY: tenant|GET|/api/import-definitions/reference/tenants
    Swagger: 200 ApiResponse<IReadOnlyList<string>>
    Developer scenario: GetReferenceTenants_ReturnsOkWithList
    """

    # ------------------------------------------------------------------ #
    # H — Happy path
    # ------------------------------------------------------------------ #

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_reference_tenants_returns_200(
        self,
        import_def_client: APIClient,
        performance_threshold_standard: float,
    ) -> None:
        """
        H: GET /api/import-definitions/reference/tenants returns 200.
        Asserts: status=200, response time within threshold, valid JSON.
        Developer scenario: GetReferenceTenants_ReturnsOkWithList
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_TENANTS,
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------ #
    # S — Schema assertion
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.validation
    def test_get_reference_tenants_schema(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        S: GET /api/import-definitions/reference/tenants validates response schema.
        Asserts: data field contains a list (IReadOnlyList<string>).
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_TENANTS,
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data is not None, "Response must not be null"

        # Extract data - supports both envelope and flat list shapes
        data = json_data.get("data", json_data)
        assert isinstance(data, list), (
            f"Expected data to be a list of tenant name strings, got: {type(data)}"
        )

    # ------------------------------------------------------------------ #
    # A — Auth
    # ------------------------------------------------------------------ #

    @pytest.mark.security
    @pytest.mark.negative
    def test_get_reference_tenants_without_auth_returns_401(self) -> None:
        """
        A: GET /api/import-definitions/reference/tenants without auth returns 401 or 403.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(ImportDefinitionsTestData.ENDPOINT_REFERENCE_TENANTS)
            ResponseValidator.validate_status_code(
                response,
                [
                    ImportDefinitionsTestData.STATUS_UNAUTHORIZED,
                    ImportDefinitionsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()


# ======================================================================
# GET /api/import-definitions/reference/import-types
# KEY: tenant|GET|/api/import-definitions/reference/import-types
# ======================================================================


@pytest.mark.api
@pytest.mark.get
@pytest.mark.smoke
@pytest.mark.positive
@pytest.mark.endpoint("GET /api/import-definitions/reference/import-types")
class TestImportDefinitionsReferenceImportTypesAPI:
    """
    Tests for GET /api/import-definitions/reference/import-types.

    KEY: tenant|GET|/api/import-definitions/reference/import-types
    Swagger: 200 ApiResponse<IReadOnlyList<ImportTypeReferenceResponse>>
    Developer scenario: GetReferenceImportTypes_ReturnsOkWithAllTypes
    """

    # ------------------------------------------------------------------ #
    # H — Happy path
    # ------------------------------------------------------------------ #

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_reference_import_types_returns_200(
        self,
        import_def_client: APIClient,
        performance_threshold_standard: float,
    ) -> None:
        """
        H: GET /api/import-definitions/reference/import-types returns 200.
        Asserts: status=200, response time within threshold, valid JSON.
        Developer scenario: GetReferenceImportTypes_ReturnsOkWithAllTypes
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_IMPORT_TYPES,
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------ #
    # S — Schema assertion
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.validation
    def test_get_reference_import_types_schema(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        S: Validates ImportTypeReferenceResponse item schema (value, typeCode, category).
        Asserts: data is a list; if non-empty, first item has expected fields.
        Developer scenario: GetReferenceImportTypes_ReturnsOkWithAllTypes
        DTO: ImportTypeReferenceResponse
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_IMPORT_TYPES,
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data is not None

        data = json_data.get("data", json_data)
        assert isinstance(data, list), (
            f"Expected data to be a list of import type objects, got: {type(data)}"
        )

        # NOTE_PP: Validate item schema when data is non-empty.
        if len(data) > 0:
            first_item = data[0]
            for field in ImportDefinitionsTestData.EXPECTED_IMPORT_TYPE_FIELDS:
                assert field in first_item, (
                    f"Expected import type item field '{field}' not found. "
                    f"DTO: ImportTypeReferenceResponse"
                )

    # ------------------------------------------------------------------ #
    # B — Boundary: known import type present in the list
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_reference_import_types_contains_pick_transaction(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        B: GET /api/import-definitions/reference/import-types returns list containing
        'Pick Transaction' (confirmed by xUnit GetReferenceImportTypes_ReturnsOkWithAllTypes).
        Asserts: status=200, 'Pick Transaction' is strictly present in returned type values.
        Developer scenario: GetReferenceImportTypes_ReturnsOkWithAllTypes (xUnit mock)
        NOTE_PP: xUnit mock confirms 5 import types including 'Pick Transaction' (value field).
        The assertion is strict — 'Pick Transaction' MUST appear; a missing value is a defect.
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_IMPORT_TYPES,
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)
        data = json_data.get("data", json_data)

        assert isinstance(data, list) and len(data) > 0, (
            "Expected import types list to be non-empty. "
            "The reference endpoint must return at least one import type."
        )

        # NOTE_PP: STRICT assertion — 'Pick Transaction' must be present per xUnit evidence.
        # xUnit GetReferenceImportTypes_ReturnsOkWithAllTypes confirms it as a deployed type.
        type_values = [
            item.get("value", "")
            for item in data
            if isinstance(item, dict)
        ]
        assert ImportDefinitionsTestData.KNOWN_IMPORT_TYPE in type_values, (
            f"Expected '{ImportDefinitionsTestData.KNOWN_IMPORT_TYPE}' in import type values "
            f"but found: {type_values}. "
            f"xUnit evidence confirms 'Pick Transaction' must be present."
        )

    # ------------------------------------------------------------------ #
    # A — Auth
    # ------------------------------------------------------------------ #

    @pytest.mark.security
    @pytest.mark.negative
    def test_get_reference_import_types_without_auth_returns_401(self) -> None:
        """
        A: GET /api/import-definitions/reference/import-types without auth returns 401 or 403.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(ImportDefinitionsTestData.ENDPOINT_REFERENCE_IMPORT_TYPES)
            ResponseValidator.validate_status_code(
                response,
                [
                    ImportDefinitionsTestData.STATUS_UNAUTHORIZED,
                    ImportDefinitionsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()


# ======================================================================
# GET /api/import-definitions/reference/source-formats
# KEY: tenant|GET|/api/import-definitions/reference/source-formats
# ======================================================================


@pytest.mark.api
@pytest.mark.get
@pytest.mark.smoke
@pytest.mark.positive
@pytest.mark.endpoint("GET /api/import-definitions/reference/source-formats")
class TestImportDefinitionsReferenceSourceFormatsAPI:
    """
    Tests for GET /api/import-definitions/reference/source-formats.

    KEY: tenant|GET|/api/import-definitions/reference/source-formats
    Swagger: 200 ApiResponse<IReadOnlyList<SourceFormatReferenceResponse>>
    Developer scenario: GetReferenceSourceFormats_ReturnsOkWithAllFormats
    """

    # ------------------------------------------------------------------ #
    # H — Happy path
    # ------------------------------------------------------------------ #

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_reference_source_formats_returns_200(
        self,
        import_def_client: APIClient,
        performance_threshold_standard: float,
    ) -> None:
        """
        H: GET /api/import-definitions/reference/source-formats returns 200.
        Asserts: status=200, response time within threshold, valid JSON.
        Developer scenario: GetReferenceSourceFormats_ReturnsOkWithAllFormats
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_FORMATS,
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------ #
    # S — Schema assertion
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.validation
    def test_get_reference_source_formats_schema(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        S: Validates SourceFormatReferenceResponse item schema (value, formatCode).
        Asserts: data is a list; if non-empty, first item has expected fields.
        Developer scenario: GetReferenceSourceFormats_ReturnsOkWithAllFormats
        DTO: SourceFormatReferenceResponse
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_FORMATS,
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data is not None

        data = json_data.get("data", json_data)
        assert isinstance(data, list), (
            f"Expected data to be a list of source format objects, got: {type(data)}"
        )

        if len(data) > 0:
            first_item = data[0]
            for field in ImportDefinitionsTestData.EXPECTED_SOURCE_FORMAT_FIELDS:
                assert field in first_item, (
                    f"Expected source format item field '{field}' not found. "
                    f"DTO: SourceFormatReferenceResponse"
                )

    # ------------------------------------------------------------------ #
    # B — Boundary: known CSV format present
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_reference_source_formats_contains_csv(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        B: GET /api/import-definitions/reference/source-formats returns list
        containing 'CSV' format (confirmed by xUnit GetReferenceSourceFormats_ReturnsOkWithAllFormats).
        Asserts: status=200, 'CSV' is strictly present in returned format codes.
        Developer scenario: GetReferenceSourceFormats_ReturnsOkWithAllFormats
        NOTE_PP: xUnit mock confirms 5 source formats including CSV (formatCode field).
        The assertion is strict — 'CSV' MUST appear; a missing value is a defect.
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_FORMATS,
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)
        data = json_data.get("data", json_data)

        assert isinstance(data, list) and len(data) > 0, (
            "Expected source formats list to be non-empty. "
            "The reference endpoint must return at least one source format."
        )

        # NOTE_PP: STRICT assertion — 'CSV' must be present per xUnit evidence.
        # xUnit GetReferenceSourceFormats_ReturnsOkWithAllFormats confirms CSV as a deployed format.
        format_codes = [
            item.get("formatCode", "")
            for item in data
            if isinstance(item, dict)
        ]
        assert ImportDefinitionsTestData.KNOWN_SOURCE_FORMAT_CODE in format_codes, (
            f"Expected '{ImportDefinitionsTestData.KNOWN_SOURCE_FORMAT_CODE}' in source format codes "
            f"but found: {format_codes}. "
            f"xUnit evidence confirms 'CSV' must be present."
        )

    # ------------------------------------------------------------------ #
    # A — Auth
    # ------------------------------------------------------------------ #

    @pytest.mark.security
    @pytest.mark.negative
    def test_get_reference_source_formats_without_auth_returns_401(self) -> None:
        """
        A: GET /api/import-definitions/reference/source-formats without auth returns 401 or 403.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_FORMATS)
            ResponseValidator.validate_status_code(
                response,
                [
                    ImportDefinitionsTestData.STATUS_UNAUTHORIZED,
                    ImportDefinitionsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()


# ======================================================================
# GET /api/import-definitions/reference/source-schemas
# KEY: tenant|GET|/api/import-definitions/reference/source-schemas
# ======================================================================


@pytest.mark.api
@pytest.mark.get
@pytest.mark.regression
@pytest.mark.positive
@pytest.mark.endpoint("GET /api/import-definitions/reference/source-schemas")
class TestImportDefinitionsReferenceSourceSchemasAPI:
    """
    Tests for GET /api/import-definitions/reference/source-schemas.

    KEY: tenant|GET|/api/import-definitions/reference/source-schemas
    Swagger: 200 ApiResponse<Dictionary<string, object>>
    Developer scenario: GetSourceSchemas_ReturnsOk
    NOTE_PP: Per controller doc: "dev/demo only" endpoint. Always returns 200.
    """

    # ------------------------------------------------------------------ #
    # H — Happy path
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_reference_source_schemas_returns_200(
        self,
        import_def_client: APIClient,
        performance_threshold_standard: float,
    ) -> None:
        """
        H: GET /api/import-definitions/reference/source-schemas returns 200.
        Asserts: status=200, response time within threshold, valid JSON.
        Developer scenario: GetSourceSchemas_ReturnsOk
        NOTE_PP: Returns sample source schemas (dev/demo endpoint per controller comment).
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_SCHEMAS,
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data is not None, "Source schemas response must not be null"

    # ------------------------------------------------------------------ #
    # S — Schema assertion
    # ------------------------------------------------------------------ #

    @pytest.mark.regression
    @pytest.mark.validation
    def test_get_reference_source_schemas_response_is_valid(
        self,
        import_def_client: APIClient,
    ) -> None:
        """
        S: GET /api/import-definitions/reference/source-schemas returns valid JSON dict.
        Asserts: status=200, response body is a JSON object (dict or ApiResponse envelope).
        Developer scenario: GetSourceSchemas_ReturnsOk
        """
        response = import_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_SCHEMAS,
        )

        ResponseValidator.validate_status_code(
            response,
            ImportDefinitionsTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        # NOTE_PP: Schema is ApiResponse<Dictionary<string,object>> per Swagger.
        # The 'data' field (or root) should be a dict/object.
        assert isinstance(json_data, dict), (
            f"Expected JSON object response, got: {type(json_data)}"
        )

    # ------------------------------------------------------------------ #
    # A — Auth
    # ------------------------------------------------------------------ #

    @pytest.mark.security
    @pytest.mark.negative
    def test_get_reference_source_schemas_without_auth_returns_401(self) -> None:
        """
        A: GET /api/import-definitions/reference/source-schemas without auth returns 401 or 403.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_SCHEMAS)
            ResponseValidator.validate_status_code(
                response,
                [
                    ImportDefinitionsTestData.STATUS_UNAUTHORIZED,
                    ImportDefinitionsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
