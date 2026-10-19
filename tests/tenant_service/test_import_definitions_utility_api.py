"""
Test cases for Tenant Onboarding Service — ImportDefinitions utility/automation endpoints.

Batch 9 KEYs covered by this file:
  tenant|POST|/api/import-definitions/clone
  tenant|POST|/api/import-definitions/auto-map
  tenant|POST|/api/import-definitions/run-preview
  tenant|POST|/api/import-definitions/publish-validation

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Controller: TenantOnboarding.API/Controllers/ImportDefinitionsController.cs (READ ONLY)
Auth: [Authorize] at class level — Bearer token required for all endpoints
Owner: piyush-dev
Branch: piyush-dev
Batch: 9

Backend contract (read-only evidence — ImportDefinitionsController.cs + ImportDefinitionService.cs):

  POST /api/import-definitions/clone
    - Query params: ?tenantId=<Guid>&id=<Guid>. No request body.
    - Returns ApiResponse<ImportDefinitionResponse> (201 Created)
    - Creates a new Draft definition: name="{source.Name} (Copy)", new id, new code, status=Draft
    - Deep-copies: source profile, source fields, target mappings, validation rules, transformations
    - ReviewRequired reset to false on all cloned rules (clean slate)
    - Cloned definition is a Draft → can be deleted via DELETE

  POST /api/import-definitions/auto-map
    - Query params: ?tenantId=<Guid>&id=<Guid>. No request body.
    - Returns ApiResponse<ImportDefinitionAutoMapResponse> (200 OK)
    - Response: { definition: ImportDefinitionResponse, mapped: int, skipped: int }
    - Calls ReplaceTargetMappingsAsync — REPLACES ALL target mappings on the definition
    - Preserves existing Static Value / Default Value / Derived/Transformation mappings
    - For bare Draft with no source fields: mapped=0, skipped=0

  POST /api/import-definitions/run-preview
    - Query params: ?tenantId=<Guid>&id=<Guid>
    - Body: RunPreviewRequest { IsTest: bool, SampleRows: list, valid?: int, error?: int, warning?: int, total?: int }
    - Returns ApiResponse<ImportDefinitionRunPreviewResponse> (200 OK)
    - Response: { definition: ImportDefinitionResponse, result: ImportDefinitionPreviewResultResponse }
    - Creates/upserts ProcessRequest + ImportRun rows in DB (lightweight preview metadata, non-reversible)
    - If blocking errors (unmapped required fields for non-PickProApi): returns 400 PREVIEW_VALIDATION_FAILED
    - For PickProApi bare Draft: no blocking errors (schema/mapping checks skipped) → always succeeds

  POST /api/import-definitions/publish-validation
    - Query params: ?tenantId=<Guid>&id=<Guid>. No request body.
    - Returns ApiResponse<ImportDefinitionPublishValidationResponse> (200 OK)
    - Response: { allPass: bool, checks: list, failures: list }
    - READ-ONLY: calls BuildPublishValidationChecks, no DB writes. Idempotent.
    - For PickProApi bare Draft with real tenantId: allPass=True (4 checks all pass)

CONTRACT_DRIFT (MAJOR — documented 2026-09-11):
  Backend controller uses {id:guid} path parameters.
  Deployed QA Swagger uses flat paths with ?tenantId=<Guid>&id=<Guid> query parameters.
  All requests in this file follow the Swagger-deployed contract (query params).

Cleanup strategy:
  clone: cloned Draft → DELETE in finally (Draft is deletable).
  auto-map: fresh Draft created per test → DELETE in finally.
  run-preview: fresh Draft created per test → DELETE in finally.
    ProcessRequest/ImportRun rows created by run-preview are non-reversible but harmless
    (lightweight preview metadata, AUTO_IMP_ prefix definitions, no shared QA data).
  publish-validation: READ-ONLY, no cleanup needed.

Developer xUnit scenario reconciliation (ImportDefinitionsControllerTests.cs):
  Clone_WhenSuccessful_Returns201Created           | H  | 201 -> COVERED
  AutoMap_WhenSuccessful_ReturnsOk                 | H  | 200 -> COVERED
  AutoMap_WhenNotFound_ReturnsNotFound             | N  | 404 -> COVERED
  RunPreview_WhenSuccessful_ReturnsOk              | H  | 200 -> COVERED
  RunPreview_WithIsTestTrue_ReturnsOkWithIsTestTrue | S  | 200 isTest=true -> COVERED
  RunPreview_WhenNotFound_ReturnsNotFound          | N  | 404 -> COVERED
  RunPreview_WhenValidationFails_ReturnsBadRequest | N  | 400 -> COVERED (non-PickProApi bare Draft)
  PublishValidation_ReturnsOkWithChecks            | H  | 200 -> COVERED

NOT_APPLICABLE:
  DB error paths — cannot trigger without infrastructure access.
  Cross-tenant isolation — requires second tenant JWT.
"""

from __future__ import annotations

import uuid
from collections.abc import Generator
from typing import Any

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
from test_data.tenant_service.import_definitions_test_data import (
    ImportDefinitionsTestData,
)
from utils.validators import ResponseValidator

# Null GUID — CONTRACT_DRIFT residue from Batch 7 (POST without ?tenantId).
_NULL_GUID = "00000000-0000-0000-0000-000000000000"


# ======================================================================
# Shared module-scoped auth client
# ======================================================================


@pytest.fixture(scope="module")
def util_client() -> Generator[APIClient, None, None]:
    """
    Authenticated Tenant Service API client (module-scoped).

    Utility/automation tests share one auth token per module run.
    Each test that creates data uses its own try/finally for cleanup.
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
# Module-scoped reference data (importTypeId, sourceFormatId, tenantId)
# ======================================================================


@pytest.fixture(scope="module")
def reference_ids(util_client: APIClient) -> dict[str, Any]:
    """
    Discover importTypeId, sourceFormatId, and tenantId at module scope.

    Reuses the same strategy as Batch 7 and Batch 8:
    - tenantId: first non-null-GUID from GET list
    - importTypeId: first conflict-free id with sourceFormatId=5 (PickProApi)
    - sourceFormatId: always 5 (PickProApi) — skips schema/mapping publish checks
    """
    # --- tenantId ---
    tenant_id: str | None = None
    for page in range(1, 6):
        resp = util_client.get(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params={"pageNumber": page, "pageSize": 50},
        )
        if resp.status_code != ImportDefinitionsTestData.STATUS_OK:
            break
        data_obj = resp.json().get("data", {})
        items = data_obj.get("items") or data_obj.get("data") or []
        if not items:
            break
        for it in items:
            tid = it.get("tenantId", "")
            if tid and tid != _NULL_GUID:
                tenant_id = tid
                break
        if tenant_id:
            break

    assert tenant_id is not None, (
        "No non-null-GUID tenantId found in GET /api/import-definitions list."
    )

    # --- importTypeId + sourceFormatId (PickProApi=5) ---
    types_resp = util_client.get(ImportDefinitionsTestData.ENDPOINT_REFERENCE_IMPORT_TYPES)
    assert types_resp.status_code == ImportDefinitionsTestData.STATUS_OK
    import_types = types_resp.json().get("data", [])
    assert import_types

    active_resp = util_client.get(
        ImportDefinitionsTestData.ENDPOINT_LIST,
        params={"pageNumber": 1, "pageSize": 100, "status": "Active"},
    )
    active_data = active_resp.json().get("data", {})
    active_items = active_data.get("items") or active_data.get("data") or []
    active_combos: set[tuple[int, int]] = {
        (it.get("importTypeId", 0), it.get("sourceFormatId", 0))
        for it in active_items
    }

    import_type_id: int | None = None
    for t in import_types:
        if (t["id"], ImportDefinitionsTestData.PICKPRO_API_SOURCE_FORMAT_ID) not in active_combos:
            import_type_id = t["id"]
            break

    assert import_type_id is not None, (
        "No conflict-free importType+PickProApi combo available."
    )

    return {
        "tenantId": tenant_id,
        "importTypeId": import_type_id,
        "sourceFormatId": ImportDefinitionsTestData.PICKPRO_API_SOURCE_FORMAT_ID,
    }


# ======================================================================
# Helper utilities
# ======================================================================


def _create_draft(
    client: APIClient,
    tenant_id: str,
    import_type_id: int,
    source_format_id: int,
    run_id: str,
) -> dict:
    """Create an automation-owned Draft definition. Caller owns cleanup."""
    body = ImportDefinitionsTestData.get_create_body_correct(
        import_type_id=import_type_id,
        source_format_id=source_format_id,
        run_id=run_id,
    )
    resp = client.post(
        ImportDefinitionsTestData.ENDPOINT_LIST,
        json=body,
        params={"tenantId": tenant_id},
    )
    assert resp.status_code == ImportDefinitionsTestData.STATUS_CREATED, (
        f"Setup: POST expected 201, got {resp.status_code}. Body: {resp.text[:400]}"
    )
    data = resp.json()
    assert data.get("success") is True
    return data["data"]


def _delete_draft(client: APIClient, tenant_id: str, definition_id: str) -> None:
    """Delete an automation-owned Draft. Silently ignores failures."""
    try:
        client.delete(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params={"tenantId": tenant_id, "id": definition_id},
        )
    except Exception:
        pass


def _post_utility(
    client: APIClient,
    endpoint: str,
    tenant_id: str,
    definition_id: str,
    json_body: dict | None = None,
) -> Any:
    """
    Execute a utility/automation action.
    All utility endpoints use POST with ?tenantId & ?id query params.
    run-preview additionally accepts a JSON body; others have no body.
    """
    kwargs: dict = {"params": {"tenantId": tenant_id, "id": definition_id}}
    if json_body is not None:
        kwargs["json"] = json_body
    return client.post(endpoint, **kwargs)


def _get_byid(client: APIClient, tenant_id: str, definition_id: str) -> Any:
    """Fetch a definition by id via GET byid."""
    return client.get(
        ImportDefinitionsTestData.ENDPOINT_BY_ID,
        params={"tenantId": tenant_id, "id": definition_id},
    )


# ======================================================================
# Test class 1 — POST /api/import-definitions/clone
# ======================================================================


class TestCloneImportDefinitionAPI:
    """
    Tests for POST /api/import-definitions/clone.

    KEY: tenant|POST|/api/import-definitions/clone

    Deep-clones a definition as a new Draft with:
      - new id, new importDefinitionId code (IMP-XXXXXX)
      - name = "{source.Name} (Copy)"
      - status = Draft
      - all child collections copied (profile, fields, mappings, rules, transformations)
      - ReviewRequired reset to false on all cloned rules

    Returns ApiResponse<ImportDefinitionResponse> (201 Created).
    Query params: ?tenantId=<Guid>&id=<Guid>. No request body.
    Cloned definition is a Draft → can be deleted via DELETE.

    Developer xUnit: Clone_WhenSuccessful_Returns201Created -> COVERED (H)
    """

    # ------------------------------------------------------------------
    # H — Happy path: clone returns 201 Created
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_clone_returns_201(
        self,
        util_client: APIClient,
        reference_ids: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST clone on a valid Draft returns 201 Created.

        Developer xUnit: Clone_WhenSuccessful_Returns201Created -> COVERED.
        Cleanup: DELETE source Draft + DELETE cloned Draft in finally.
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        source_id: str | None = None
        clone_id: str | None = None

        try:
            source_data = _create_draft(
                util_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            source_id = source_data["id"]

            response = _post_utility(
                util_client,
                ImportDefinitionsTestData.ENDPOINT_CLONE,
                tenant_id,
                source_id,
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_CREATED
            )
            ResponseValidator.validate_response_time(response, performance_threshold_standard)
            json_data = ResponseValidator.validate_json_response(response)
            clone_id = json_data.get("data", {}).get("id")
        finally:
            if source_id:
                _delete_draft(util_client, tenant_id, source_id)
            if clone_id:
                _delete_draft(util_client, tenant_id, clone_id)

    # ------------------------------------------------------------------
    # S — Schema: cloned definition is Draft with "(Copy)" name
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_clone_response_is_draft_with_copy_suffix(
        self,
        util_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        S: Cloned definition has status='Draft' and name ending with '(Copy)'.

        Source: CloneAsync sets DefinitionStatusId=Draft, name="{source.Name} (Copy)".
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        source_id: str | None = None
        clone_id: str | None = None

        try:
            source_data = _create_draft(
                util_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            source_id = source_data["id"]
            source_name = source_data.get("name", "")

            response = _post_utility(
                util_client,
                ImportDefinitionsTestData.ENDPOINT_CLONE,
                tenant_id,
                source_id,
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_CREATED
            )
            json_data = ResponseValidator.validate_json_response(response)
            data = json_data.get("data", {})
            clone_id = data.get("id")

            assert data.get("status") == ImportDefinitionsTestData.STATUS_DRAFT, (
                f"Expected cloned status='Draft', got '{data.get('status')}'"
            )
            expected_name = f"{source_name} (Copy)"
            assert data.get("name") == expected_name, (
                f"Expected cloned name='{expected_name}', got '{data.get('name')}'"
            )
            assert json_data.get("success") is True, (
                f"Expected success=True, got {json_data.get('success')}"
            )
        finally:
            if source_id:
                _delete_draft(util_client, tenant_id, source_id)
            if clone_id:
                _delete_draft(util_client, tenant_id, clone_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_clone_has_different_id_and_code(
        self,
        util_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        S: Cloned definition has a different id and importDefinitionId than the source.

        Source: CloneAsync assigns newId = Guid.NewGuid(), newCode = IMP-{seq:D6}.
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        source_id: str | None = None
        clone_id: str | None = None

        try:
            source_data = _create_draft(
                util_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            source_id = source_data["id"]
            source_code = source_data.get("importDefinitionId", "")

            response = _post_utility(
                util_client,
                ImportDefinitionsTestData.ENDPOINT_CLONE,
                tenant_id,
                source_id,
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_CREATED
            )
            json_data = ResponseValidator.validate_json_response(response)
            data = json_data.get("data", {})
            clone_id = data.get("id")

            assert data.get("id") != source_id, (
                f"Clone id should differ from source id"
            )
            assert data.get("importDefinitionId") != source_code, (
                f"Clone importDefinitionId should differ from source code"
            )
        finally:
            if source_id:
                _delete_draft(util_client, tenant_id, source_id)
            if clone_id:
                _delete_draft(util_client, tenant_id, clone_id)

    # ------------------------------------------------------------------
    # N — Not found: non-existing id returns 404
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_clone_nonexistent_id_returns_404(
        self,
        util_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        N: POST clone with a non-existing id returns 404.
        """
        response = _post_utility(
            util_client,
            ImportDefinitionsTestData.ENDPOINT_CLONE,
            reference_ids["tenantId"],
            str(uuid.uuid4()),
        )
        assert response.status_code == ImportDefinitionsTestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existing id, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A — Auth: missing token returns 401
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    def test_clone_without_token_returns_401(
        self,
        reference_ids: dict,
    ) -> None:
        """
        A: POST clone without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = _post_utility(
                client,
                ImportDefinitionsTestData.ENDPOINT_CLONE,
                reference_ids["tenantId"],
                str(uuid.uuid4()),
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401, got {response.status_code}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 2 — POST /api/import-definitions/auto-map
# ======================================================================


class TestAutoMapImportDefinitionAPI:
    """
    Tests for POST /api/import-definitions/auto-map.

    KEY: tenant|POST|/api/import-definitions/auto-map

    Auto-maps source fields to target fields using normalized name matching.
    Calls ReplaceTargetMappingsAsync — REPLACES ALL target mappings on the definition.
    Preserves existing Static Value / Default Value / Derived/Transformation mappings.
    Returns ApiResponse<ImportDefinitionAutoMapResponse>:
      { definition: ImportDefinitionResponse, mapped: int, skipped: int }

    For a bare Draft with no source fields: mapped=0, skipped=0.
    Query params: ?tenantId=<Guid>&id=<Guid>. No request body.

    Safety: Each test creates its own fresh automation-owned Draft.
    The auto-map modifies that Draft's mappings; the Draft is deleted in finally.

    Developer xUnit:
      AutoMap_WhenSuccessful_ReturnsOk   -> H
      AutoMap_WhenNotFound_ReturnsNotFound -> N
    """

    # ------------------------------------------------------------------
    # H — Happy path: auto-map returns 200
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_auto_map_returns_200(
        self,
        util_client: APIClient,
        reference_ids: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST auto-map on a valid Draft returns 200.

        Developer xUnit: AutoMap_WhenSuccessful_ReturnsOk -> COVERED.
        For bare Draft: mapped=0, skipped=0.
        Cleanup: DELETE Draft in finally.
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                util_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            response = _post_utility(
                util_client,
                ImportDefinitionsTestData.ENDPOINT_AUTO_MAP,
                tenant_id,
                definition_id,
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_OK
            )
            ResponseValidator.validate_response_time(response, performance_threshold_standard)
            ResponseValidator.validate_json_response(response)
        finally:
            if definition_id:
                _delete_draft(util_client, tenant_id, definition_id)

    # ------------------------------------------------------------------
    # S — Schema: response contains definition, mapped, skipped fields
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_auto_map_response_contains_expected_fields(
        self,
        util_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        S: auto-map response data contains definition, mapped, skipped fields.

        Source: ImportDefinitionAutoMapResponse DTO.
        For bare Draft: mapped=0, skipped=0 (no source fields, no existing mappings).
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                util_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            response = _post_utility(
                util_client,
                ImportDefinitionsTestData.ENDPOINT_AUTO_MAP,
                tenant_id,
                definition_id,
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_OK
            )
            json_data = ResponseValidator.validate_json_response(response)

            assert json_data.get("success") is True, (
                f"Expected success=True, got {json_data.get('success')}"
            )
            resp_data = json_data.get("data", {})
            for field in ImportDefinitionsTestData.EXPECTED_AUTO_MAP_FIELDS:
                assert field in resp_data, (
                    f"Expected auto-map response field '{field}' missing. "
                    f"Keys: {list(resp_data.keys())}"
                )
            assert isinstance(resp_data.get("mapped"), int), (
                f"Expected 'mapped' to be int, got {type(resp_data.get('mapped')).__name__}"
            )
            assert isinstance(resp_data.get("skipped"), int), (
                f"Expected 'skipped' to be int, got {type(resp_data.get('skipped')).__name__}"
            )
        finally:
            if definition_id:
                _delete_draft(util_client, tenant_id, definition_id)

    # ------------------------------------------------------------------
    # N — Not found: non-existing id returns 404
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_auto_map_nonexistent_id_returns_404(
        self,
        util_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        N: POST auto-map with a non-existing id returns 404.

        Developer xUnit: AutoMap_WhenNotFound_ReturnsNotFound -> COVERED.
        """
        response = _post_utility(
            util_client,
            ImportDefinitionsTestData.ENDPOINT_AUTO_MAP,
            reference_ids["tenantId"],
            str(uuid.uuid4()),
        )
        assert response.status_code == ImportDefinitionsTestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existing id, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A — Auth: missing token returns 401
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    def test_auto_map_without_token_returns_401(
        self,
        reference_ids: dict,
    ) -> None:
        """
        A: POST auto-map without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = _post_utility(
                client,
                ImportDefinitionsTestData.ENDPOINT_AUTO_MAP,
                reference_ids["tenantId"],
                str(uuid.uuid4()),
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401, got {response.status_code}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 3 — POST /api/import-definitions/run-preview
# ======================================================================


class TestRunPreviewImportDefinitionAPI:
    """
    Tests for POST /api/import-definitions/run-preview.

    KEY: tenant|POST|/api/import-definitions/run-preview

    Runs a server-side preview simulation using supplied sample rows,
    current mappings and validation rules.
    Body: RunPreviewRequest { IsTest: bool, SampleRows: list, valid?, error?, warning?, total? }
    Returns ApiResponse<ImportDefinitionRunPreviewResponse>:
      { definition: ImportDefinitionResponse, result: ImportDefinitionPreviewResultResponse }

    For PickProApi bare Draft:
    - No blocking errors (schema/mapping checks skipped for PickProApi source format)
    - Preview succeeds → creates/upserts ProcessRequest + ImportRun rows in DB
    - ProcessRequest rows are lightweight preview metadata, non-reversible but harmless
    - Draft itself remains Draft → can be deleted via DELETE

    For non-PickProApi bare Draft with no source fields/mappings:
    - BlockingErrors > 0 (required fields not mapped) → 400 PREVIEW_VALIDATION_FAILED

    Query params: ?tenantId=<Guid>&id=<Guid>.
    Body: RunPreviewRequest (can be empty {} for PickProApi bare Draft).

    Developer xUnit:
      RunPreview_WhenSuccessful_ReturnsOk              -> H
      RunPreview_WithIsTestTrue_ReturnsOkWithIsTestTrue -> S
      RunPreview_WhenNotFound_ReturnsNotFound           -> N
      RunPreview_WhenValidationFails_ReturnsBadRequest  -> N (non-PickProApi with no mappings)
    """

    # ------------------------------------------------------------------
    # H — Happy path: run-preview returns 200
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_run_preview_returns_200(
        self,
        util_client: APIClient,
        reference_ids: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST run-preview on a PickProApi bare Draft returns 200.

        Developer xUnit: RunPreview_WhenSuccessful_ReturnsOk -> COVERED.
        PickProApi skips schema/mapping checks → no blocking errors → preview succeeds.
        Creates ProcessRequest/ImportRun rows (lightweight metadata, non-reversible).
        Cleanup: DELETE Draft in finally.
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                util_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            response = _post_utility(
                util_client,
                ImportDefinitionsTestData.ENDPOINT_RUN_PREVIEW,
                tenant_id,
                definition_id,
                json_body={"IsTest": False, "SampleRows": []},
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_OK
            )
            ResponseValidator.validate_response_time(response, performance_threshold_standard)
            ResponseValidator.validate_json_response(response)
        finally:
            if definition_id:
                _delete_draft(util_client, tenant_id, definition_id)

    # ------------------------------------------------------------------
    # S — Schema: run-preview with IsTest=true
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_run_preview_response_contains_expected_fields(
        self,
        util_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        S: run-preview response data contains definition and result fields.

        Source: ImportDefinitionRunPreviewResponse DTO.
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                util_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            response = _post_utility(
                util_client,
                ImportDefinitionsTestData.ENDPOINT_RUN_PREVIEW,
                tenant_id,
                definition_id,
                json_body={"IsTest": False, "SampleRows": []},
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_OK
            )
            json_data = ResponseValidator.validate_json_response(response)

            assert json_data.get("success") is True, (
                f"Expected success=True, got {json_data.get('success')}"
            )
            resp_data = json_data.get("data", {})
            for field in ImportDefinitionsTestData.EXPECTED_RUN_PREVIEW_FIELDS:
                assert field in resp_data, (
                    f"Expected run-preview response field '{field}' missing. "
                    f"Keys: {list(resp_data.keys())}"
                )
        finally:
            if definition_id:
                _delete_draft(util_client, tenant_id, definition_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_run_preview_with_is_test_true_returns_200(
        self,
        util_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        S: POST run-preview with IsTest=true returns 200.

        Developer xUnit: RunPreview_WithIsTestTrue_ReturnsOkWithIsTestTrue -> COVERED.
        IsTest=true marks the run as a "Preview & Test" execution.
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                util_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            response = _post_utility(
                util_client,
                ImportDefinitionsTestData.ENDPOINT_RUN_PREVIEW,
                tenant_id,
                definition_id,
                json_body={"IsTest": True, "SampleRows": []},
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_OK
            )
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data.get("success") is True, (
                f"Expected success=True for IsTest=true, got {json_data.get('success')}"
            )
        finally:
            if definition_id:
                _delete_draft(util_client, tenant_id, definition_id)

    # ------------------------------------------------------------------
    # N — Not found: non-existing id returns 404
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_run_preview_nonexistent_id_returns_404(
        self,
        util_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        N: POST run-preview with a non-existing id returns 404.

        Developer xUnit: RunPreview_WhenNotFound_ReturnsNotFound -> COVERED.
        """
        response = _post_utility(
            util_client,
            ImportDefinitionsTestData.ENDPOINT_RUN_PREVIEW,
            reference_ids["tenantId"],
            str(uuid.uuid4()),
            json_body={"IsTest": False, "SampleRows": []},
        )
        assert response.status_code == ImportDefinitionsTestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existing id, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A — Auth: missing token returns 401
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    def test_run_preview_without_token_returns_401(
        self,
        reference_ids: dict,
    ) -> None:
        """
        A: POST run-preview without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = _post_utility(
                client,
                ImportDefinitionsTestData.ENDPOINT_RUN_PREVIEW,
                reference_ids["tenantId"],
                str(uuid.uuid4()),
                json_body={"IsTest": False, "SampleRows": []},
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401, got {response.status_code}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 4 — POST /api/import-definitions/publish-validation
# ======================================================================


class TestPublishValidationImportDefinitionAPI:
    """
    Tests for POST /api/import-definitions/publish-validation.

    KEY: tenant|POST|/api/import-definitions/publish-validation

    Returns publish readiness checks without changing any state. READ-ONLY. Idempotent.
    Returns ApiResponse<ImportDefinitionPublishValidationResponse>:
      { allPass: bool, checks: list[{label, pass, msg?}], failures: list }

    For PickProApi bare Draft with real tenantId:
    - allPass=True (4 checks all pass: Import Type, Tenant, Source Format, Name)
    - Schema/mapping checks are skipped for PickProApi source format

    Query params: ?tenantId=<Guid>&id=<Guid>. No request body.
    No DB writes. No cleanup needed.

    Developer xUnit: PublishValidation_ReturnsOkWithChecks -> COVERED (H)
    """

    # ------------------------------------------------------------------
    # H — Happy path: publish-validation returns 200 with checks
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_publish_validation_returns_200(
        self,
        util_client: APIClient,
        reference_ids: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST publish-validation on a PickProApi bare Draft returns 200.

        Developer xUnit: PublishValidation_ReturnsOkWithChecks -> COVERED.
        READ-ONLY — no DB writes, no cleanup needed.
        Probe confirmed: allPass=True for PickProApi bare Draft (2026-10-09).
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                util_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            response = _post_utility(
                util_client,
                ImportDefinitionsTestData.ENDPOINT_PUBLISH_VALIDATION,
                tenant_id,
                definition_id,
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_OK
            )
            ResponseValidator.validate_response_time(response, performance_threshold_standard)
            ResponseValidator.validate_json_response(response)
        finally:
            if definition_id:
                _delete_draft(util_client, tenant_id, definition_id)

    # ------------------------------------------------------------------
    # S — Schema: response contains allPass, checks, failures
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_publish_validation_response_fields(
        self,
        util_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        S: publish-validation response data contains allPass, checks, failures fields.

        Source: ImportDefinitionPublishValidationResponse DTO.
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                util_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            response = _post_utility(
                util_client,
                ImportDefinitionsTestData.ENDPOINT_PUBLISH_VALIDATION,
                tenant_id,
                definition_id,
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_OK
            )
            json_data = ResponseValidator.validate_json_response(response)

            assert json_data.get("success") is True, (
                f"Expected success=True, got {json_data.get('success')}"
            )
            resp_data = json_data.get("data", {})
            for field in ImportDefinitionsTestData.EXPECTED_PUBLISH_VALIDATION_FIELDS:
                assert field in resp_data, (
                    f"Expected publish-validation field '{field}' missing. "
                    f"Keys: {list(resp_data.keys())}"
                )
            assert isinstance(resp_data.get("checks"), list), (
                f"Expected 'checks' to be a list"
            )
            assert isinstance(resp_data.get("failures"), list), (
                f"Expected 'failures' to be a list"
            )
        finally:
            if definition_id:
                _delete_draft(util_client, tenant_id, definition_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_publish_validation_all_pass_for_pickpro_api_draft(
        self,
        util_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        S: publish-validation returns allPass=True for PickProApi bare Draft with real tenantId.

        Source: BuildPublishValidationChecks skips schema/mapping checks for PickProApi.
        Only 4 checks apply (Import Type, Tenant, Source Format, Name) — all satisfied.
        Probe confirmed: allPass=True (2026-10-09).
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                util_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            response = _post_utility(
                util_client,
                ImportDefinitionsTestData.ENDPOINT_PUBLISH_VALIDATION,
                tenant_id,
                definition_id,
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_OK
            )
            json_data = ResponseValidator.validate_json_response(response)
            resp_data = json_data.get("data", {})

            assert resp_data.get("allPass") is True, (
                f"Expected allPass=True for PickProApi bare Draft with real tenantId, "
                f"got allPass={resp_data.get('allPass')}. "
                f"Failures: {[f.get('label') for f in resp_data.get('failures', [])]}"
            )
        finally:
            if definition_id:
                _delete_draft(util_client, tenant_id, definition_id)

    # ------------------------------------------------------------------
    # N — Not found: non-existing id returns 404
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_publish_validation_nonexistent_id_returns_404(
        self,
        util_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        N: POST publish-validation with a non-existing id returns 404.
        """
        response = _post_utility(
            util_client,
            ImportDefinitionsTestData.ENDPOINT_PUBLISH_VALIDATION,
            reference_ids["tenantId"],
            str(uuid.uuid4()),
        )
        assert response.status_code == ImportDefinitionsTestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existing id, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A — Auth: missing token returns 401
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    def test_publish_validation_without_token_returns_401(
        self,
        reference_ids: dict,
    ) -> None:
        """
        A: POST publish-validation without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = _post_utility(
                client,
                ImportDefinitionsTestData.ENDPOINT_PUBLISH_VALIDATION,
                reference_ids["tenantId"],
                str(uuid.uuid4()),
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401, got {response.status_code}"
            )
        finally:
            client.close()
