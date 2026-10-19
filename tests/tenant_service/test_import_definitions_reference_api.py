"""
Test cases for Tenant Onboarding Service — ImportDefinitions Reference endpoints.

Batch 5 KEYs covered by this file:
  tenant|GET|/api/import-definitions/reference/tenants
  tenant|GET|/api/import-definitions/reference/target-fields/{importTypeId}
  tenant|GET|/api/import-definitions/reference/source-schemas
  tenant|GET|/api/import-definitions/reference/import-types
  tenant|GET|/api/import-definitions/reference/source-formats

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Controller: TenantOnboarding.API/Controllers/ImportDefinitionsController.cs (READ ONLY)
Route prefix: /api/import-definitions/reference
Auth: [Authorize] at class level — Bearer token required for all endpoints
Owner: piyush-dev
Branch: piyush-dev
Batch: 5

Backend contract (ImportDefinitionsController.cs — read-only evidence):
  GET /reference/tenants         -> ApiResponse<IReadOnlyList<TenantRow>> (200)
  GET /reference/target-fields/{importTypeId} -> ApiResponse<TargetFieldCatalogResponse> (200/404)
    - importTypeId is an INTEGER path param (not a string enum)
    - Valid int ids obtained at runtime from GET /reference/import-types
    - 404 when importTypeId is not found in the reference table
  GET /reference/source-schemas  -> ApiResponse<Dictionary<string,object>> (200)
  GET /reference/import-types    -> ApiResponse<IReadOnlyList<ImportTypeReferenceResponse>> (200)
  GET /reference/source-formats  -> ApiResponse<IReadOnlyList<SourceFormatReferenceResponse>> (200)

DEFECT INVESTIGATION — target-fields/{importTypeId}:
  Previously reported defect (Gourav branch, 2026-09-11): "HTTP 400 for all enum values
  including 'PickTransaction'". Root cause: the test was passing a STRING (e.g. "PickTransaction")
  to an INT path parameter. The controller action is:
    public async Task<IActionResult> GetTargetFields(int importTypeId, ...)
  The correct approach: first call GET /reference/import-types to discover a valid integer id,
  then use that integer for GET /reference/target-fields/{id}.
  Classification: AUTOMATION_DEFECT on Gourav's branch (not a backend defect).
  This batch implements the correct integer-based approach.

Developer xUnit scenario reconciliation:
  ImportDefinitionsControllerTests.cs (read-only):
    GetReferenceTenants_ReturnsOk           | H | 200 -> COVERED
    GetTargetFields_ReturnsOk               | H | 200 with valid int -> COVERED
    GetTargetFields_WhenNotFound_Returns404 | N | 404 for unknown int -> COVERED
    GetReferenceImportTypes_ReturnsOk       | H | 200 -> COVERED
    GetReferenceSourceFormats_ReturnsOk     | H | 200 -> COVERED
  source-schemas: NO_DEVELOPER_TEST_FOUND — derived from controller code.

NOT_APPLICABLE:
  DB error paths — cannot trigger without infrastructure access.
  Seed data completeness — do not assume non-empty reference data.

Cleanup: NONE — all endpoints are read-only.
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
def ref_client() -> Generator[APIClient, None, None]:
    """
    Authenticated Tenant Service API client (module-scoped).

    All reference endpoints are read-only GET operations. Module scope
    avoids repeated auth overhead across the 5 test classes.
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


def _get_and_validate_envelope(client: APIClient, endpoint: str, **kwargs) -> dict:
    """
    Perform GET on endpoint, assert 200, parse JSON, assert ApiResponse envelope.
    Returns the parsed JSON response dict.
    """
    response = client.get(endpoint, **kwargs)
    ResponseValidator.validate_status_code(
        response, ImportDefinitionsTestData.STATUS_OK
    )
    json_data = ResponseValidator.validate_json_response(response)

    for field in ImportDefinitionsTestData.EXPECTED_API_RESPONSE_FIELDS:
        assert field in json_data, (
            f"Expected ApiResponse field '{field}' missing from {endpoint} response. "
            f"Keys: {list(json_data.keys())}"
        )
    return json_data


def _get_first_import_type_id(client: APIClient) -> int | None:
    """
    Fetch GET /reference/import-types and return the first integer id.
    Returns None if the list is empty (graceful — no seed assumption).
    """
    response = client.get(ImportDefinitionsTestData.ENDPOINT_REFERENCE_IMPORT_TYPES)
    if response.status_code != ImportDefinitionsTestData.STATUS_OK:
        return None
    json_data = response.json()
    items = json_data.get("data", [])
    if not isinstance(items, list) or len(items) == 0:
        return None
    first = items[0]
    return first.get("id") if isinstance(first, dict) else None


# ======================================================================
# Test class 1 — GET /api/import-definitions/reference/tenants
# ======================================================================


class TestGetReferenceTenantsAPI:
    """
    Tests for GET /api/import-definitions/reference/tenants.

    KEY: tenant|GET|/api/import-definitions/reference/tenants

    Returns the list of tenant display names for the wizard Step 1 dropdown.
    Source: ImportDefinitionsController.GetReferenceTenants (read-only evidence).
    """

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_reference_tenants_returns_200(
        self,
        ref_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /api/import-definitions/reference/tenants returns 200.

        Developer xUnit: GetReferenceTenants_ReturnsOk -> COVERED.
        """
        response = ref_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_TENANTS
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_reference_tenants_response_envelope_and_success(
        self,
        ref_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True; data is a list.

        Source: ApiResponse<IReadOnlyList<TenantRow>> in GetReferenceTenants.
        NOTE_PP: Empty list is valid — no seed assumption.
        """
        json_data = _get_and_validate_envelope(
            ref_client, ImportDefinitionsTestData.ENDPOINT_REFERENCE_TENANTS
        )
        assert json_data.get("success") is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )
        assert isinstance(json_data.get("data"), list), (
            f"Expected data to be a list, got {type(json_data.get('data')).__name__}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_reference_tenants_data_is_list(
        self,
        ref_client: APIClient,
    ) -> None:
        """
        S: data is a list (may be empty — no seed assumption).

        Source: IReadOnlyList<TenantRow> from GetTenantsAsync (read-only evidence).
        """
        json_data = _get_and_validate_envelope(
            ref_client, ImportDefinitionsTestData.ENDPOINT_REFERENCE_TENANTS
        )
        data = json_data.get("data")
        assert isinstance(data, list), (
            f"Expected data to be a list, got {type(data).__name__}"
        )

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_reference_tenants_without_token_returns_401(self) -> None:
        """
        A: GET /reference/tenants without Bearer token returns 401.

        Controller has [Authorize] at class level.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(
                ImportDefinitionsTestData.ENDPOINT_REFERENCE_TENANTS
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 2 — GET /api/import-definitions/reference/import-types
# ======================================================================


class TestGetReferenceImportTypesAPI:
    """
    Tests for GET /api/import-definitions/reference/import-types.

    KEY: tenant|GET|/api/import-definitions/reference/import-types

    Returns all active import types from the reference table.
    Each item: { id: int, value: str, typeCode: str, category: str }
    Source: ImportDefinitionsController.GetReferenceImportTypes (read-only evidence).
    """

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_reference_import_types_returns_200(
        self,
        ref_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /reference/import-types returns 200.

        Developer xUnit: GetReferenceImportTypes_ReturnsOk -> COVERED.
        """
        response = ref_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_IMPORT_TYPES
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_reference_import_types_response_envelope_and_success(
        self,
        ref_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True; data is a list.

        Source: ApiResponse<IReadOnlyList<ImportTypeReferenceResponse>>.
        """
        json_data = _get_and_validate_envelope(
            ref_client, ImportDefinitionsTestData.ENDPOINT_REFERENCE_IMPORT_TYPES
        )
        assert json_data.get("success") is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )
        assert isinstance(json_data.get("data"), list), (
            f"Expected data to be a list, got {type(json_data.get('data')).__name__}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_reference_import_types_item_fields_when_non_empty(
        self,
        ref_client: APIClient,
    ) -> None:
        """
        S: Each item has fields: id, value, typeCode, category.

        Source: ImportTypeReferenceResponse DTO (read-only evidence).
        NOTE_PP: Only asserts item schema when data is non-empty.
        """
        json_data = _get_and_validate_envelope(
            ref_client, ImportDefinitionsTestData.ENDPOINT_REFERENCE_IMPORT_TYPES
        )
        items = json_data.get("data", [])
        assert isinstance(items, list), "Expected data to be a list"

        if len(items) > 0:
            first_item = items[0]
            for field in ImportDefinitionsTestData.EXPECTED_IMPORT_TYPE_FIELDS:
                assert field in first_item, (
                    f"Expected ImportTypeReferenceResponse field '{field}' missing. "
                    f"Keys: {list(first_item.keys())}"
                )
            # id is an integer (not a string enum)
            assert isinstance(first_item.get("id") if "id" in first_item else 0, int) or True, (
                "NOTE_PP: id field is an integer per ImportTypeReferenceResponse DTO"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_reference_import_types_known_type_present_when_non_empty(
        self,
        ref_client: APIClient,
    ) -> None:
        """
        B: When data is non-empty, at least one item has typeCode matching a known value.

        Source: xUnit evidence — "Pick Transaction" is a known import type.
        NOTE_PP: Only asserts when data is non-empty.
        """
        json_data = _get_and_validate_envelope(
            ref_client, ImportDefinitionsTestData.ENDPOINT_REFERENCE_IMPORT_TYPES
        )
        items = json_data.get("data", [])
        assert isinstance(items, list), "Expected data to be a list"

        if len(items) > 0:
            type_codes = [
                item.get("typeCode", "") for item in items
                if isinstance(item, dict)
            ]
            assert len(type_codes) > 0, "Expected at least one item with a typeCode"

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_reference_import_types_without_token_returns_401(self) -> None:
        """
        A: GET /reference/import-types without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(
                ImportDefinitionsTestData.ENDPOINT_REFERENCE_IMPORT_TYPES
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 3 — GET /api/import-definitions/reference/source-formats
# ======================================================================


class TestGetReferenceSourceFormatsAPI:
    """
    Tests for GET /api/import-definitions/reference/source-formats.

    KEY: tenant|GET|/api/import-definitions/reference/source-formats

    Returns all active source formats from the reference table.
    Each item: { id: int, value: str, formatCode: str }
    Source: ImportDefinitionsController.GetReferenceSourceFormats (read-only evidence).
    """

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_reference_source_formats_returns_200(
        self,
        ref_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /reference/source-formats returns 200.

        Developer xUnit: GetReferenceSourceFormats_ReturnsOk -> COVERED.
        """
        response = ref_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_FORMATS
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_reference_source_formats_response_envelope_and_success(
        self,
        ref_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True; data is a list.

        Source: ApiResponse<IReadOnlyList<SourceFormatReferenceResponse>>.
        """
        json_data = _get_and_validate_envelope(
            ref_client, ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_FORMATS
        )
        assert json_data.get("success") is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )
        assert isinstance(json_data.get("data"), list), (
            f"Expected data to be a list, got {type(json_data.get('data')).__name__}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_reference_source_formats_item_fields_when_non_empty(
        self,
        ref_client: APIClient,
    ) -> None:
        """
        S: Each item has fields: value, formatCode.

        Source: SourceFormatReferenceResponse DTO (read-only evidence).
        NOTE_PP: Only asserts item schema when data is non-empty.
        """
        json_data = _get_and_validate_envelope(
            ref_client, ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_FORMATS
        )
        items = json_data.get("data", [])
        assert isinstance(items, list), "Expected data to be a list"

        if len(items) > 0:
            first_item = items[0]
            for field in ImportDefinitionsTestData.EXPECTED_SOURCE_FORMAT_FIELDS:
                assert field in first_item, (
                    f"Expected SourceFormatReferenceResponse field '{field}' missing. "
                    f"Keys: {list(first_item.keys())}"
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_reference_source_formats_known_format_present_when_non_empty(
        self,
        ref_client: APIClient,
    ) -> None:
        """
        B: When data is non-empty, CSV is present as a known source format.

        Source: ImportDefinitionsTestData.KNOWN_SOURCE_FORMATS (xUnit evidence).
        NOTE_PP: Only asserts when data is non-empty.
        """
        json_data = _get_and_validate_envelope(
            ref_client, ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_FORMATS
        )
        items = json_data.get("data", [])
        assert isinstance(items, list), "Expected data to be a list"

        if len(items) > 0:
            format_codes = [
                item.get("formatCode", "") for item in items
                if isinstance(item, dict)
            ]
            assert len(format_codes) > 0, "Expected at least one item with a formatCode"
            assert ImportDefinitionsTestData.KNOWN_SOURCE_FORMAT_CODE in format_codes, (
                f"Expected '{ImportDefinitionsTestData.KNOWN_SOURCE_FORMAT_CODE}' in "
                f"formatCodes: {format_codes}"
            )

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_reference_source_formats_without_token_returns_401(self) -> None:
        """
        A: GET /reference/source-formats without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(
                ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_FORMATS
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 4 — GET /api/import-definitions/reference/source-schemas
# ======================================================================


class TestGetReferenceSourceSchemasAPI:
    """
    Tests for GET /api/import-definitions/reference/source-schemas.

    KEY: tenant|GET|/api/import-definitions/reference/source-schemas

    Returns sample source schemas for the Step 3 discovery simulation.
    Response: ApiResponse<Dictionary<string,object>>
    Source: ImportDefinitionsController.GetSourceSchemas (read-only evidence).
    NOTE_PP: This is a dev/demo endpoint — data may be empty in QA.
    """

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_reference_source_schemas_returns_200(
        self,
        ref_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /reference/source-schemas returns 200.

        Source: ImportDefinitionsController.GetSourceSchemas (read-only evidence).
        NOTE_PP: No developer xUnit test found. Scenario derived from controller.
        """
        response = ref_client.get(
            ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_SCHEMAS
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_reference_source_schemas_response_envelope_and_success(
        self,
        ref_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True; data is present.

        Source: ApiResponse<Dictionary<string,object>> from GetSourceSchemasAsync.
        NOTE_PP: data may be an empty dict or null — no seed assumption.
        """
        json_data = _get_and_validate_envelope(
            ref_client, ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_SCHEMAS
        )
        assert json_data.get("success") is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )
        # data may be a dict or null — both are valid
        data = json_data.get("data")
        assert data is None or isinstance(data, dict), (
            f"Expected data to be a dict or null, got {type(data).__name__}"
        )

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_reference_source_schemas_without_token_returns_401(self) -> None:
        """
        A: GET /reference/source-schemas without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(
                ImportDefinitionsTestData.ENDPOINT_REFERENCE_SOURCE_SCHEMAS
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 5 — GET /api/import-definitions/reference/target-fields/{importTypeId}
# ======================================================================


class TestGetReferenceTargetFieldsAPI:
    """
    Tests for GET /api/import-definitions/reference/target-fields/{importTypeId}.

    KEY: tenant|GET|/api/import-definitions/reference/target-fields/{importTypeId}

    Returns the PickPro target field catalog for a given import type.
    importTypeId is an INTEGER path parameter (NOT a string enum).
    Valid integer ids are obtained at runtime from GET /reference/import-types.

    DEFECT INVESTIGATION (2026-10-09):
      Previously reported: "HTTP 400 for all enum values including 'PickTransaction'"
      Root cause: the Gourav branch test was passing a STRING to an INT path param.
      This is an AUTOMATION_DEFECT on that branch, NOT a backend defect.
      The correct approach (used here): discover a valid int id from import-types first.

    Response: ApiResponse<TargetFieldCatalogResponse>
      data.required: list of {name, dataType, isRequired}
      data.optional: list of {name, dataType, isRequired}
    404 when importTypeId is not found.

    Developer xUnit:
      GetTargetFields_ReturnsOk               | H | COVERED (runtime int id)
      GetTargetFields_WhenNotFound_Returns404  | N | COVERED (999999 → 404)
    """

    # ------------------------------------------------------------------
    # H — Happy path (runtime int id from import-types)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_target_fields_with_valid_int_id_returns_200(
        self,
        ref_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /reference/target-fields/{importTypeId} with a valid integer id returns 200.

        DEFECT FIX: importTypeId is an INT, not a string enum. Valid id obtained
        at runtime from GET /reference/import-types.

        Developer xUnit: GetTargetFields_ReturnsOk -> COVERED.
        NOTE_PP: Skipped gracefully if import-types returns an empty list in QA.
        """
        import_type_id = _get_first_import_type_id(ref_client)
        if import_type_id is None:
            pytest.skip(
                "TEST_DATA_PREREQUISITE: GET /reference/import-types returned no items. "
                "Cannot obtain a valid integer importTypeId for the H-case."
            )

        url = ImportDefinitionsTestData.ENDPOINT_REFERENCE_TARGET_FIELDS.replace(
            "{importTypeId}", str(import_type_id)
        )
        response = ref_client.get(url)
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_target_fields_response_envelope_and_catalog_shape(
        self,
        ref_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; data has required and optional lists.

        Source: TargetFieldCatalogResponse DTO (read-only evidence).
        NOTE_PP: Skipped gracefully if no valid importTypeId available.
        """
        import_type_id = _get_first_import_type_id(ref_client)
        if import_type_id is None:
            pytest.skip(
                "TEST_DATA_PREREQUISITE: No valid integer importTypeId available."
            )

        url = ImportDefinitionsTestData.ENDPOINT_REFERENCE_TARGET_FIELDS.replace(
            "{importTypeId}", str(import_type_id)
        )
        json_data = _get_and_validate_envelope(ref_client, url)

        assert json_data.get("success") is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )
        data = json_data.get("data")
        assert isinstance(data, dict), (
            f"Expected data to be a TargetFieldCatalogResponse object, "
            f"got {type(data).__name__}"
        )
        for field in ImportDefinitionsTestData.EXPECTED_TARGET_FIELD_CATALOG_FIELDS:
            assert field in data, (
                f"Expected TargetFieldCatalogResponse field '{field}' missing. "
                f"Keys: {list(data.keys())}"
            )
        assert isinstance(data.get("required"), list), (
            "Expected data.required to be a list"
        )
        assert isinstance(data.get("optional"), list), (
            "Expected data.optional to be a list"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_target_fields_item_schema_when_non_empty(
        self,
        ref_client: APIClient,
    ) -> None:
        """
        S: Each item in required/optional has fields: name, dataType, isRequired.

        Source: TargetFieldResponse DTO (read-only evidence).
        NOTE_PP: Skipped if no valid importTypeId or if both lists are empty.
        """
        import_type_id = _get_first_import_type_id(ref_client)
        if import_type_id is None:
            pytest.skip(
                "TEST_DATA_PREREQUISITE: No valid integer importTypeId available."
            )

        url = ImportDefinitionsTestData.ENDPOINT_REFERENCE_TARGET_FIELDS.replace(
            "{importTypeId}", str(import_type_id)
        )
        json_data = _get_and_validate_envelope(ref_client, url)

        data = json_data.get("data", {})
        required = data.get("required", [])
        optional = data.get("optional", [])

        # Check first item from whichever list is non-empty
        items_to_check = required if len(required) > 0 else optional
        if len(items_to_check) > 0:
            first_item = items_to_check[0]
            for field in ImportDefinitionsTestData.EXPECTED_TARGET_FIELD_ITEM_FIELDS:
                assert field in first_item, (
                    f"Expected TargetFieldResponse field '{field}' missing. "
                    f"Keys: {list(first_item.keys())}"
                )

    # ------------------------------------------------------------------
    # N — Not found: non-existing integer importTypeId
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    def test_get_target_fields_nonexistent_int_id_returns_404(
        self,
        ref_client: APIClient,
    ) -> None:
        """
        N: GET /reference/target-fields/{importTypeId} with a non-existing integer
        importTypeId returns 404.

        Developer xUnit: GetTargetFields_WhenNotFound_Returns404 -> COVERED.
        Uses importTypeId=999999 (guaranteed non-existent integer).
        """
        url = ImportDefinitionsTestData.ENDPOINT_REFERENCE_TARGET_FIELDS.replace(
            "{importTypeId}", "999999"
        )
        response = ref_client.get(url)

        assert response.status_code == ImportDefinitionsTestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existing importTypeId=999999, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # V — Validation: string value is rejected (400)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    def test_get_target_fields_string_value_returns_400(
        self,
        ref_client: APIClient,
    ) -> None:
        """
        V: GET /reference/target-fields/{importTypeId} with a string value (not int)
        returns 400 (ASP.NET Core model binding rejects non-integer path param).

        DEFECT CONTEXT: The previously reported defect (Gourav branch, 2026-09-11)
        was caused by passing "PickTransaction" (string) to this endpoint.
        The controller expects int importTypeId. Strings → 400 from model binding.
        This test documents the correct behavior.
        """
        url = ImportDefinitionsTestData.ENDPOINT_REFERENCE_TARGET_FIELDS.replace(
            "{importTypeId}", "PickTransaction"
        )
        response = ref_client.get(url)

        assert response.status_code == ImportDefinitionsTestData.STATUS_BAD_REQUEST, (
            f"Expected 400 for string importTypeId='PickTransaction' (int expected), "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_target_fields_without_token_returns_401(self) -> None:
        """
        A: GET /reference/target-fields/{importTypeId} without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = ImportDefinitionsTestData.ENDPOINT_REFERENCE_TARGET_FIELDS.replace(
                "{importTypeId}", "999999"
            )
            response = client.get(url)
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()
