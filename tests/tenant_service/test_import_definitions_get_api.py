"""
Test cases for Tenant Onboarding Service — ImportDefinitions GET endpoints.

Batch 6 KEYs covered by this file:
  tenant|GET|/api/import-definitions
  tenant|GET|/api/import-definitions/summary
  tenant|GET|/api/import-definitions/byid

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Controller: TenantOnboarding.API/Controllers/ImportDefinitionsController.cs (READ ONLY)
Auth: [Authorize] at class level — Bearer token required for all endpoints
Owner: piyush-dev
Branch: piyush-dev
Batch: 6

Backend contract (ImportDefinitionsController.cs — read-only evidence):

  GET /api/import-definitions
    - Query params: pageNumber (default 1), pageSize (default 10), sortBy, sortOrder,
      search, status (list), importType (list), sourceFormat (list), category, filters (JSON)
    - Returns ApiResponse<PagedResult<ImportDefinitionResponse>> (200)
    - Scoped to current tenant via JWT claims

  GET /api/import-definitions/summary
    - No query params
    - Returns ApiResponse<ImportDefinitionSummaryResponse> (200)
      { Draft, Active, Disabled, Archived, Categories, Total, CategoryCounts }

  GET /api/import-definitions/byid
    - Query params: tenantId (Guid, required), id (Guid, required)
    - Returns ApiResponse<ImportDefinitionResponse> (200) or 404 when not found

CONTRACT_DRIFT (MAJOR — documented 2026-09-11):
  Backend controller uses {id:guid} path parameters.
  Deployed QA Swagger uses flat paths with ?id=<guid>&tenantId=<guid> query parameters.
  All requests in this file follow the Swagger-deployed contract (query params).

POST 500 DEFECT (pre-existing, documented 2026-09-11):
  POST /api/import-definitions returns HTTP 500 in QA.
  This is a BACKEND_API_DEFECT — cannot create automation-owned Draft definitions.
  GET byid H-case therefore uses an existing definition discovered via GET list.
  If the list is empty, the H-case is skipped gracefully (TEST_DATA_PREREQUISITE).

BACKEND_REGRESSION (documented 2026-12-10 — commit 3ee0cbc3):
  GET /api/import-definitions — GetDefinitions action broken.
  In commit 3ee0cbc3 ("Fix namespace declaration and comment formatting") the line
  `var result = await _service.GetPagedAsync(` was accidentally commented out with
  a `///` XML-doc prefix inside the GetDefinitions action body. The controller no
  longer compiles / the action body is incomplete, causing GET /api/import-definitions
  to fail at runtime. Tests in TestGetImportDefinitionsListAPI are marked TODO(AI)
  until the backend regression is resolved.
  Namespace fix in the same commit (/// namespace → namespace) is correct and
  has no impact on the API surface or these tests.
  Tracking: backend commit 3ee0cbc3 on QA branch (peaklogix-tenant-onboarding-service).

Developer xUnit scenario reconciliation (ImportDefinitionsControllerTests.cs):
  GetDefinitions_ReturnsOkWithPagedData        | H | 200 -> COVERED (see TODO(AI) below)
  GetDefinitions_WithFilters_PassesCorrectParams | B | filters -> COVERED (see TODO(AI) below)
  GetSummary_ReturnsOk                          | H | 200 -> COVERED
  GetById_WhenFound_ReturnsOk                   | H | 200 -> COVERED (if list non-empty)
  GetById_WhenNotFound_ReturnsNotFound          | N | 404 -> COVERED

NOT_APPLICABLE:
  DB error paths — cannot trigger without infrastructure access.
  Cross-tenant isolation — requires second tenant JWT.

Cleanup: NONE — all endpoints are read-only. No automation-created data.
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
from test_data.tenant_service.import_definitions_test_data import (
    ImportDefinitionsTestData,
)
from utils.validators import ResponseValidator

# ======================================================================
# Shared fixture
# ======================================================================


@pytest.fixture(scope="module")
def imp_def_client() -> Generator[APIClient, None, None]:
    """
    Authenticated Tenant Service API client (module-scoped).

    All 3 GET endpoints are read-only. Module scope avoids repeated auth overhead.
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
# Helper
# ======================================================================


def _get_first_definition(client: APIClient) -> dict | None:
    """
    Fetch GET /api/import-definitions page 1 and return the first item.
    Returns None if the list is empty or the request fails.

    Used by GET byid H-case to discover a valid (tenantId, id) pair without
    creating automation-owned data (POST returns HTTP 500 in QA — BACKEND_API_DEFECT).
    """
    response = client.get(
        ImportDefinitionsTestData.ENDPOINT_LIST,
        params=ImportDefinitionsTestData.get_default_list_params(),
    )
    if response.status_code != ImportDefinitionsTestData.STATUS_OK:
        return None
    json_data = response.json()
    # PagedResult — field may be 'items' or 'data' depending on deployed shape
    data = json_data.get("data", {})
    items = data.get("items") or data.get("data") or []
    if not isinstance(items, list) or len(items) == 0:
        return None
    return items[0]


# ======================================================================
# Test class 1 — GET /api/import-definitions  (paged list)
# ======================================================================


class TestGetImportDefinitionsListAPI:
    """
    Tests for GET /api/import-definitions.

    KEY: tenant|GET|/api/import-definitions

    Returns a paged, filtered, and sorted list of import definitions for the
    current tenant. Supports generic filtering via the filters parameter.
    """

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    # TODO(AI): possibly obsolete - BACKEND_REGRESSION commit 3ee0cbc3 commented out
    # `var result = await _service.GetPagedAsync(` inside GetDefinitions action body,
    # breaking GET /api/import-definitions. This test will fail against the 3ee0cbc3
    # build until the backend regression is fixed. Keep test; do not delete.
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_import_definitions_returns_200(
        self,
        imp_def_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /api/import-definitions with default params returns 200.

        Developer xUnit: GetDefinitions_ReturnsOkWithPagedData -> COVERED.
        """
        response = imp_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params=ImportDefinitionsTestData.get_default_list_params(),
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    # TODO(AI): possibly obsolete - BACKEND_REGRESSION commit 3ee0cbc3 broke
    # GET /api/import-definitions (GetPagedAsync call commented out). This test
    # will fail against the 3ee0cbc3 build until the backend regression is fixed.
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_response_envelope(
        self,
        imp_def_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True; data is present.

        Source: ApiResponse<PagedResult<ImportDefinitionResponse>>.
        """
        response = imp_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params=ImportDefinitionsTestData.get_default_list_params(),
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        for field in ImportDefinitionsTestData.EXPECTED_API_RESPONSE_FIELDS:
            assert field in json_data, (
                f"Expected ApiResponse field '{field}' missing. "
                f"Keys: {list(json_data.keys())}"
            )
        assert (
            json_data.get("success") is True
        ), f"Expected success=True, got {json_data.get('success')}"

    # TODO(AI): possibly obsolete - BACKEND_REGRESSION commit 3ee0cbc3 broke
    # GET /api/import-definitions (GetPagedAsync call commented out). This test
    # will fail against the 3ee0cbc3 build until the backend regression is fixed.
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_data_is_paged_result(
        self,
        imp_def_client: APIClient,
    ) -> None:
        """
        S: data is a PagedResult object with pagination fields.

        Source: PagedResult<ImportDefinitionResponse> (read-only evidence).
        NOTE_PP: Items list may be empty — no seed assumption.
        """
        response = imp_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params=ImportDefinitionsTestData.get_default_list_params(),
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data.get("data")
        assert isinstance(
            data, dict
        ), f"Expected data to be a PagedResult object, got {type(data).__name__}"
        # PagedResult has page and pageSize fields regardless of items key name
        assert (
            "page" in data
        ), f"Expected 'page' field in PagedResult. Keys: {list(data.keys())}"
        assert (
            "pageSize" in data
        ), f"Expected 'pageSize' field in PagedResult. Keys: {list(data.keys())}"

    # TODO(AI): possibly obsolete - BACKEND_REGRESSION commit 3ee0cbc3 broke
    # GET /api/import-definitions (GetPagedAsync call commented out). This test
    # will fail against the 3ee0cbc3 build until the backend regression is fixed.
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_item_schema_when_non_empty(
        self,
        imp_def_client: APIClient,
    ) -> None:
        """
        S: Each item in the list has the expected ImportDefinitionResponse fields.

        Source: ImportDefinitionResponse DTO (read-only evidence).
        NOTE_PP: Only asserts item schema when list is non-empty.
        """
        response = imp_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params=ImportDefinitionsTestData.get_default_list_params(),
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data.get("data", {})
        items = data.get("items") or data.get("data") or []
        assert isinstance(items, list), "Expected items to be a list"

        if len(items) > 0:
            first_item = items[0]
            for field in ImportDefinitionsTestData.EXPECTED_DEFINITION_FIELDS:
                assert field in first_item, (
                    f"Expected ImportDefinitionResponse field '{field}' missing. "
                    f"Keys: {list(first_item.keys())}"
                )

    # ------------------------------------------------------------------
    # B — Boundary: pagination and filtering
    # ------------------------------------------------------------------

    # TODO(AI): possibly obsolete - BACKEND_REGRESSION commit 3ee0cbc3 broke
    # GET /api/import-definitions (GetPagedAsync call commented out). This test
    # will fail against the 3ee0cbc3 build until the backend regression is fixed.
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_page_size_1_returns_at_most_1_item(
        self,
        imp_def_client: APIClient,
    ) -> None:
        """
        B: GET /api/import-definitions with pageSize=1 returns at most 1 item.

        Source: GetDefinitions respects pageSize (read-only evidence).
        """
        response = imp_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params=ImportDefinitionsTestData.get_list_params_with_pagination(1, 1),
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data.get("data", {})
        items = data.get("items") or data.get("data") or []
        assert isinstance(items, list), "Expected items to be a list"
        assert (
            len(items) <= 1
        ), f"Expected at most 1 item with pageSize=1, got {len(items)}"

    # TODO(AI): possibly obsolete - BACKEND_REGRESSION commit 3ee0cbc3 broke
    # GET /api/import-definitions (GetPagedAsync call commented out). This test
    # will fail against the 3ee0cbc3 build until the backend regression is fixed.
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_search_nonexistent_returns_empty(
        self,
        imp_def_client: APIClient,
    ) -> None:
        """
        B: GET /api/import-definitions?search=AUTO_NONEXISTENT returns 200 with empty list.

        Developer xUnit: GetDefinitions_WithFilters_PassesCorrectParams -> COVERED.
        Uses a guaranteed non-matching search term so no real data dependency exists.
        """
        response = imp_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params=ImportDefinitionsTestData.get_list_params_with_search(
                "AUTO_FILTER_NONEXISTENT_IMPDEF_XYZ"
            ),
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data.get("data", {})
        items = data.get("items") or data.get("data") or []
        assert isinstance(items, list), "Expected items to be a list"
        # With a guaranteed non-matching search, items should be empty
        assert (
            len(items) == 0
        ), f"Expected empty list for non-matching search, got {len(items)} items"

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_import_definitions_without_token_returns_401(self) -> None:
        """
        A: GET /api/import-definitions without Bearer token returns 401.

        Controller has [Authorize] at class level.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(
                ImportDefinitionsTestData.ENDPOINT_LIST,
                params=ImportDefinitionsTestData.get_default_list_params(),
            )
            assert (
                response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED
            ), (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 2 — GET /api/import-definitions/summary
# ======================================================================


class TestGetImportDefinitionsSummaryAPI:
    """
    Tests for GET /api/import-definitions/summary.

    KEY: tenant|GET|/api/import-definitions/summary

    Returns status counts for the summary dashboard cards.
    Response: ApiResponse<ImportDefinitionSummaryResponse>
      { Draft, Active, Disabled, Archived, Categories, Total, CategoryCounts }
    """

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_import_definitions_summary_returns_200(
        self,
        imp_def_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /api/import-definitions/summary returns 200.

        Developer xUnit: GetSummary_ReturnsOk -> COVERED.
        """
        response = imp_def_client.get(ImportDefinitionsTestData.ENDPOINT_SUMMARY)
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_summary_response_envelope(
        self,
        imp_def_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True.

        Source: ApiResponse<ImportDefinitionSummaryResponse>.
        """
        response = imp_def_client.get(ImportDefinitionsTestData.ENDPOINT_SUMMARY)
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        for field in ImportDefinitionsTestData.EXPECTED_API_RESPONSE_FIELDS:
            assert field in json_data, (
                f"Expected ApiResponse field '{field}' missing. "
                f"Keys: {list(json_data.keys())}"
            )
        assert (
            json_data.get("success") is True
        ), f"Expected success=True, got {json_data.get('success')}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_summary_data_fields(
        self,
        imp_def_client: APIClient,
    ) -> None:
        """
        S: data contains ImportDefinitionSummaryResponse fields.

        Source: ImportDefinitionSummaryResponse DTO (read-only evidence).
        Fields: draft, active, disabled, archived, categories, total.
        NOTE_PP: All counts may be 0 — no seed assumption.
        """
        response = imp_def_client.get(ImportDefinitionsTestData.ENDPOINT_SUMMARY)
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data.get("data")
        assert isinstance(
            data, dict
        ), f"Expected data to be a SummaryResponse object, got {type(data).__name__}"
        for field in ImportDefinitionsTestData.EXPECTED_SUMMARY_FIELDS:
            assert field in data, (
                f"Expected ImportDefinitionSummaryResponse field '{field}' missing. "
                f"Keys: {list(data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definitions_summary_counts_are_non_negative(
        self,
        imp_def_client: APIClient,
    ) -> None:
        """
        S: All count fields in data are non-negative integers.

        Source: ImportDefinitionSummaryResponse DTO — all counts are int.
        NOTE_PP: Counts may be 0 — no seed assumption.
        """
        response = imp_def_client.get(ImportDefinitionsTestData.ENDPOINT_SUMMARY)
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data.get("data", {})
        count_fields = [
            "draft",
            "active",
            "disabled",
            "archived",
            "categories",
            "total",
        ]
        for field in count_fields:
            if field in data:
                value = data[field]
                assert isinstance(
                    value, int
                ), f"Expected '{field}' to be an int, got {type(value).__name__}"
                assert value >= 0, f"Expected '{field}' >= 0, got {value}"

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_import_definitions_summary_without_token_returns_401(self) -> None:
        """
        A: GET /api/import-definitions/summary without Bearer token returns 401.

        Controller has [Authorize] at class level.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(ImportDefinitionsTestData.ENDPOINT_SUMMARY)
            assert (
                response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED
            ), (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 3 — GET /api/import-definitions/byid
# ======================================================================


class TestGetImportDefinitionByIdAPI:
    """
    Tests for GET /api/import-definitions/byid.

    KEY: tenant|GET|/api/import-definitions/byid

    Returns the full import definition (including all child collections) for a given ID.
    Query params: tenantId (Guid, required), id (Guid, required).

    CONTRACT_DRIFT (MAJOR): Swagger uses ?id=<guid>&tenantId=<guid> query params
    (not /{id:guid} path param). All requests use query params per Swagger contract.

    GET byid test-data strategy:
      POST /api/import-definitions returns HTTP 500 in QA (BACKEND_API_DEFECT — pre-existing).
      Cannot create automation-owned Draft definitions for H-case setup.
      Strategy: discover a valid (tenantId, id) pair from GET /api/import-definitions list.
      If the list is empty → H-case is skipped gracefully (TEST_DATA_PREREQUISITE).
      N-case (not found) uses random UUID — safe regardless of list state.
    """

    # ------------------------------------------------------------------
    # H — Happy path (runtime id from GET list)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_import_definition_byid_returns_200(
        self,
        imp_def_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /api/import-definitions/byid with a valid id returns 200.

        Developer xUnit: GetById_WhenFound_ReturnsOk -> COVERED.
        Uses an existing definition discovered via GET list (read-only, no POST).
        NOTE_PP: Skipped gracefully if GET list returns no definitions in QA.
        """
        first_def = _get_first_definition(imp_def_client)
        if first_def is None:
            pytest.skip(
                "TEST_DATA_PREREQUISITE: GET /api/import-definitions returned no items. "
                "Cannot obtain a valid (tenantId, id) pair for the H-case without "
                "creating automation-owned data (POST returns HTTP 500 — BACKEND_API_DEFECT)."
            )

        definition_id = first_def.get("id") or first_def.get("importDefinitionId")
        tenant_id = first_def.get("tenantId")

        if not definition_id or not tenant_id:
            pytest.skip(
                "TEST_DATA_PREREQUISITE: Could not extract id/tenantId from "
                "GET list response item."
            )

        response = imp_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_BY_ID,
            params={"tenantId": str(tenant_id), "id": str(definition_id)},
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definition_byid_response_envelope(
        self,
        imp_def_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True; data is an object.

        Source: ApiResponse<ImportDefinitionResponse> (read-only evidence).
        NOTE_PP: Skipped gracefully if no valid id available.
        """
        first_def = _get_first_definition(imp_def_client)
        if first_def is None:
            pytest.skip("TEST_DATA_PREREQUISITE: No valid definition id available.")

        definition_id = first_def.get("id") or first_def.get("importDefinitionId")
        tenant_id = first_def.get("tenantId")

        if not definition_id or not tenant_id:
            pytest.skip("TEST_DATA_PREREQUISITE: Could not extract id/tenantId.")

        response = imp_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_BY_ID,
            params={"tenantId": str(tenant_id), "id": str(definition_id)},
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        for field in ImportDefinitionsTestData.EXPECTED_API_RESPONSE_FIELDS:
            assert field in json_data, (
                f"Expected ApiResponse field '{field}' missing. "
                f"Keys: {list(json_data.keys())}"
            )
        assert (
            json_data.get("success") is True
        ), f"Expected success=True, got {json_data.get('success')}"
        assert isinstance(json_data.get("data"), dict), (
            f"Expected data to be an ImportDefinitionResponse object, "
            f"got {type(json_data.get('data')).__name__}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_import_definition_byid_data_fields(
        self,
        imp_def_client: APIClient,
    ) -> None:
        """
        S: data contains the expected ImportDefinitionResponse fields.

        Source: ImportDefinitionResponse DTO (read-only evidence).
        NOTE_PP: Skipped gracefully if no valid id available.
        """
        first_def = _get_first_definition(imp_def_client)
        if first_def is None:
            pytest.skip("TEST_DATA_PREREQUISITE: No valid definition id available.")

        definition_id = first_def.get("id") or first_def.get("importDefinitionId")
        tenant_id = first_def.get("tenantId")

        if not definition_id or not tenant_id:
            pytest.skip("TEST_DATA_PREREQUISITE: Could not extract id/tenantId.")

        response = imp_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_BY_ID,
            params={"tenantId": str(tenant_id), "id": str(definition_id)},
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data.get("data", {})
        assert isinstance(data, dict), "Expected data to be a dict"

        for field in ImportDefinitionsTestData.EXPECTED_DEFINITION_FIELDS:
            assert field in data, (
                f"Expected ImportDefinitionResponse field '{field}' missing. "
                f"Keys: {list(data.keys())}"
            )

    # ------------------------------------------------------------------
    # N — Not found
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    def test_get_import_definition_byid_nonexistent_returns_404(
        self,
        imp_def_client: APIClient,
    ) -> None:
        """
        N: GET /api/import-definitions/byid with a non-existing id returns 404.

        Developer xUnit: GetById_WhenNotFound_ReturnsNotFound -> COVERED.
        Uses random non-existing GUIDs — safe regardless of list state.
        """
        response = imp_def_client.get(
            ImportDefinitionsTestData.ENDPOINT_BY_ID,
            params=ImportDefinitionsTestData.get_nonexistent_id_params(),
        )
        assert response.status_code == ImportDefinitionsTestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existing id, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_import_definition_byid_without_token_returns_401(self) -> None:
        """
        A: GET /api/import-definitions/byid without Bearer token returns 401.

        Controller has [Authorize] at class level.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(
                ImportDefinitionsTestData.ENDPOINT_BY_ID,
                params=ImportDefinitionsTestData.get_nonexistent_id_params(),
            )
            assert (
                response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED
            ), (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()
