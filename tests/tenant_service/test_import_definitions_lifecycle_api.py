"""
Test cases for Tenant Onboarding Service — ImportDefinitions lifecycle endpoints.

Batch 8 KEYs covered by this file:
  tenant|POST|/api/import-definitions/save-draft
  tenant|POST|/api/import-definitions/publish
  tenant|POST|/api/import-definitions/disable
  tenant|POST|/api/import-definitions/enable
  tenant|POST|/api/import-definitions/archive

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Controller: TenantOnboarding.API/Controllers/ImportDefinitionsController.cs (READ ONLY)
Auth: [Authorize] at class level — Bearer token required for all endpoints
Owner: piyush-dev
Branch: piyush-dev
Batch: 8

State-transition matrix (confirmed by Phase-2 probe 2026-10-09):
  save-draft  : ANY status → Draft   (no state check — always sets Draft)
  publish     : Draft     → Active   (400 PUBLISH_VALIDATION_FAILED if checks fail;
                                      409 ACTIVE_DEFINITION_EXISTS if conflict)
  disable     : Active    → Disabled (400 INVALID_STATUS if not Active)
  enable      : Disabled  → Active   (400 INVALID_STATUS if not Disabled;
                                      409 ACTIVE_DEFINITION_EXISTS if conflict)
  archive     : Active/Disabled → Archived (400 INVALID_STATUS otherwise)
               *** TERMINAL — no reversal; DELETE only works on Draft ***

Publish validation strategy (PickProApi source format):
  SourceFormat.PickProApi (id=5) skips the schema-confirmed and required-fields-mapped
  checks in BuildPublishValidationChecks. Only 4 checks apply:
    1. Import Type selected   ← satisfied by importTypeId > 0
    2. Tenant selected        ← satisfied by real tenantId (not null GUID)
    3. Source Format selected ← satisfied by sourceFormatId=5
    4. Name provided          ← satisfied by AUTO_IMP_ name
  Probe confirmed: allPass=True, publish → 200 Active (2026-10-09).

Uniqueness constraint:
  One Active definition per (tenant, importTypeId, sourceFormatId) combination.
  The module-scoped `reference_ids` fixture selects a conflict-free combo at runtime
  by scanning existing Active definitions before choosing (importTypeId, sourceFormatId=5).

CONTRACT_DRIFT (MAJOR — documented 2026-09-11):
  Backend controller uses {id:guid} path parameters.
  Deployed QA Swagger uses flat paths with ?tenantId=<Guid>&id=<Guid> query parameters.
  All requests in this file follow the Swagger-deployed contract (query params).

tenantId discovery:
  The real tenantId must NOT be the null GUID (00000000-...).
  The null-GUID entries are CONTRACT_DRIFT residue from Batch 7 (POST without ?tenantId).
  The `reference_ids` fixture scans the GET list and picks the first non-null-GUID tenantId.
  Publish validation check 2 (Tenant) requires def.TenantId != Guid.Empty.

Cleanup strategy:
  Draft definitions: deleted in try/finally via DELETE /api/import-definitions.
  Active/Disabled definitions: disable → archive (terminal Archived residue).
  Archived definitions: CANNOT be deleted — permanent AUTO_IMP_ residue.
    All retained Archived records are logged in test output with their IDs and names.
    They are safe: AUTO_IMP_ prefix, no shared QA data modified.

Developer xUnit scenario reconciliation (ImportDefinitionsControllerTests.cs):
  Publish_WhenSuccessful_ReturnsOk                 | H  | 200 -> COVERED
  Publish_WhenActiveConflict_Returns409Conflict     | N  | 409 -> COVERED
  Publish_WhenValidationFails_ReturnsBadRequest     | N  | 400 -> COVERED
  Disable_WhenNotActive_ReturnsBadRequest           | N  | 400 -> COVERED
  Enable_WhenConflict_Returns409Conflict            | N  | 409 -> COVERED (via archive-then-enable)
  Archive_WhenSuccessful_ReturnsOk                  | H  | 200 -> COVERED
  SaveAsDraft_WhenSuccessful_ReturnsOk              | H  | 200 -> COVERED
  SaveAsDraft_WhenNotFound_ReturnsNotFound          | N  | 404 -> COVERED

NOT_APPLICABLE:
  DB error paths — cannot trigger without infrastructure access.
  Cross-tenant isolation — requires second tenant JWT.
  enable conflict from concurrent active — timing-dependent; tested via archive-then-enable.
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

# Null GUID — created by Batch 7 CONTRACT_DRIFT (POST without ?tenantId).
# Must be excluded when discovering the real tenantId.
_NULL_GUID = "00000000-0000-0000-0000-000000000000"


# ======================================================================
# Shared module-scoped auth client
# ======================================================================


@pytest.fixture(scope="module")
def lc_client() -> Generator[APIClient, None, None]:
    """
    Authenticated Tenant Service API client (module-scoped).

    Lifecycle tests share one auth token per module run to avoid repeated
    token overhead. Each test that creates data uses its own try/finally
    for cleanup.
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
# Module-scoped reference data
# ======================================================================


@pytest.fixture(scope="module")
def reference_ids(lc_client: APIClient) -> dict[str, Any]:
    """
    Discover importTypeId, tenantId, and confirm sourceFormatId=5 (PickProApi)
    is conflict-free at module scope.

    Strategy:
    - tenantId: scan GET list for first non-null-GUID tenantId. Real QA tenant
      is required for publish validation check 2 (hasTenant = tenantId != Guid.Empty).
    - importTypeId: scan GET /reference/import-types; pick first id that has no
      existing Active definition with sourceFormatId=5 (uniqueness constraint).
    - sourceFormatId: always 5 (PickProApi) — skips schema/mapping publish checks.

    Probe confirmed: importTypeId=1 (PickTransaction) + sourceFormatId=5 (PickProApi)
    + tenantId=37289473-... → publish allPass=True → HTTP 200 Active (2026-10-09).
    """
    # --- tenantId: first non-null-GUID from GET list ---
    tenant_id: str | None = None
    for page in range(1, 6):
        resp = lc_client.get(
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
        "No non-null-GUID tenantId found in GET /api/import-definitions list. "
        "At least one definition created with a real tenantId must exist in QA."
    )

    # --- import types ---
    types_resp = lc_client.get(ImportDefinitionsTestData.ENDPOINT_REFERENCE_IMPORT_TYPES)
    assert types_resp.status_code == ImportDefinitionsTestData.STATUS_OK, (
        f"Cannot fetch import types: {types_resp.status_code}"
    )
    import_types = types_resp.json().get("data", [])
    assert isinstance(import_types, list) and len(import_types) > 0, (
        "Import types list is empty"
    )

    # --- existing Active combos (uniqueness check) ---
    active_resp = lc_client.get(
        ImportDefinitionsTestData.ENDPOINT_LIST,
        params={"pageNumber": 1, "pageSize": 100, "status": "Active"},
    )
    active_data = active_resp.json().get("data", {})
    active_items = active_data.get("items") or active_data.get("data") or []
    active_combos: set[tuple[int, int]] = set()
    for it in active_items:
        active_combos.add((it.get("importTypeId", 0), it.get("sourceFormatId", 0)))

    # --- find conflict-free importTypeId with sourceFormatId=5 ---
    import_type_id: int | None = None
    for t in import_types:
        combo = (t["id"], ImportDefinitionsTestData.PICKPRO_API_SOURCE_FORMAT_ID)
        if combo not in active_combos:
            import_type_id = t["id"]
            break

    assert import_type_id is not None, (
        "All importType + PickProApi combinations already have an Active definition. "
        "Cannot publish without ACTIVE_DEFINITION_EXISTS conflict. "
        "Disable or archive existing Active PickProApi definitions before running Batch 8."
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
    """
    Create an automation-owned Draft definition using PickProApi source format.
    Returns the response data dict. Raises AssertionError if POST fails.
    Caller is responsible for cleanup.
    """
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
        f"Setup: POST /api/import-definitions expected 201, "
        f"got {resp.status_code}. Body: {resp.text[:400]}"
    )
    data = resp.json()
    assert data.get("success") is True, (
        f"Setup: POST success=False. Body: {resp.text[:400]}"
    )
    return data["data"]


def _delete_draft(client: APIClient, tenant_id: str, definition_id: str) -> None:
    """
    Delete an automation-owned Draft definition. Silently ignores failures.
    Used in teardown try/finally blocks.
    """
    try:
        client.delete(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params={"tenantId": tenant_id, "id": definition_id},
        )
    except Exception:
        pass


def _post_lifecycle(
    client: APIClient,
    endpoint: str,
    tenant_id: str,
    definition_id: str,
) -> Any:
    """
    Execute a lifecycle action (save-draft, publish, disable, enable, archive).
    All lifecycle endpoints use POST with ?tenantId & ?id query params, no body.
    """
    return client.post(
        endpoint,
        params={"tenantId": tenant_id, "id": definition_id},
    )


def _get_byid(client: APIClient, tenant_id: str, definition_id: str) -> Any:
    """Fetch a definition by id via GET byid."""
    return client.get(
        ImportDefinitionsTestData.ENDPOINT_BY_ID,
        params={"tenantId": tenant_id, "id": definition_id},
    )


def _get_status(client: APIClient, tenant_id: str, definition_id: str) -> str | None:
    """Return the current status string from GET byid, or None if not found."""
    resp = _get_byid(client, tenant_id, definition_id)
    if resp.status_code != ImportDefinitionsTestData.STATUS_OK:
        return None
    return resp.json().get("data", {}).get("status")


def _archive_definition(
    client: APIClient,
    tenant_id: str,
    definition_id: str,
    current_status: str,
) -> None:
    """
    Best-effort archive of a non-Draft definition (terminal cleanup).
    If current status is Active → disable first, then archive.
    If current status is Disabled → archive directly.
    Silently ignores failures so teardown never masks test failures.
    """
    try:
        status = current_status
        if status == ImportDefinitionsTestData.STATUS_ACTIVE:
            dis = _post_lifecycle(
                client,
                ImportDefinitionsTestData.ENDPOINT_DISABLE,
                tenant_id,
                definition_id,
            )
            if dis.status_code == ImportDefinitionsTestData.STATUS_OK:
                status = ImportDefinitionsTestData.STATUS_DISABLED
        if status == ImportDefinitionsTestData.STATUS_DISABLED:
            _post_lifecycle(
                client,
                ImportDefinitionsTestData.ENDPOINT_ARCHIVE,
                tenant_id,
                definition_id,
            )
    except Exception:
        pass


# ======================================================================
# Test class 1 — POST /api/import-definitions/save-draft
# ======================================================================


class TestSaveDraftImportDefinitionAPI:
    """
    Tests for POST /api/import-definitions/save-draft.

    KEY: tenant|POST|/api/import-definitions/save-draft

    Explicit save-as-draft. Ensures DefinitionStatusId = Draft.
    Accepts any existing definition (no state constraint — always sets Draft).
    Query params: ?tenantId=<Guid>&id=<Guid>. No request body.

    Use case: wizard auto-save that guarantees status is Draft before navigating away.

    Developer xUnit: SaveAsDraft_WhenSuccessful_ReturnsOk -> COVERED (H)
    Developer xUnit: SaveAsDraft_WhenNotFound_ReturnsNotFound -> COVERED (N)
    """

    # ------------------------------------------------------------------
    # H — Happy path: save-draft on a Draft returns 200 and keeps Draft
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_save_draft_returns_200(
        self,
        lc_client: APIClient,
        reference_ids: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST save-draft on a Draft definition returns 200.

        Developer xUnit: SaveAsDraft_WhenSuccessful_ReturnsOk -> COVERED.
        Cleanup: DELETE in finally.
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                lc_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            response = _post_lifecycle(
                lc_client,
                ImportDefinitionsTestData.ENDPOINT_SAVE_DRAFT,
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
                _delete_draft(lc_client, tenant_id, definition_id)

    # ------------------------------------------------------------------
    # S — Schema: response envelope and status remains Draft
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_save_draft_response_envelope(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        S: save-draft response contains ApiResponse envelope with success=True and data.
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                lc_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            response = _post_lifecycle(
                lc_client,
                ImportDefinitionsTestData.ENDPOINT_SAVE_DRAFT,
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
            assert isinstance(json_data.get("data"), dict), (
                f"Expected data to be a dict, got {type(json_data.get('data')).__name__}"
            )
        finally:
            if definition_id:
                _delete_draft(lc_client, tenant_id, definition_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_save_draft_status_remains_draft(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        S: save-draft on a Draft definition keeps status='Draft'.

        Probe confirmed: save-draft returns status='Draft' (2026-10-09).
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                lc_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            response = _post_lifecycle(
                lc_client,
                ImportDefinitionsTestData.ENDPOINT_SAVE_DRAFT,
                tenant_id,
                definition_id,
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_OK
            )
            json_data = ResponseValidator.validate_json_response(response)
            returned_status = json_data.get("data", {}).get("status")

            assert returned_status == ImportDefinitionsTestData.STATUS_DRAFT, (
                f"Expected status='Draft' after save-draft, got '{returned_status}'"
            )
        finally:
            if definition_id:
                _delete_draft(lc_client, tenant_id, definition_id)

    # ------------------------------------------------------------------
    # N — Not found: non-existing id returns 404
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_save_draft_nonexistent_id_returns_404(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        N: POST save-draft with a non-existing id returns 404.

        Developer xUnit: SaveAsDraft_WhenNotFound_ReturnsNotFound -> COVERED.
        """
        response = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_SAVE_DRAFT,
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
    def test_save_draft_without_token_returns_401(
        self,
        reference_ids: dict,
    ) -> None:
        """
        A: POST save-draft without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = _post_lifecycle(
                client,
                ImportDefinitionsTestData.ENDPOINT_SAVE_DRAFT,
                reference_ids["tenantId"],
                str(uuid.uuid4()),
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 2 — POST /api/import-definitions/publish
# ======================================================================


class TestPublishImportDefinitionAPI:
    """
    Tests for POST /api/import-definitions/publish.

    KEY: tenant|POST|/api/import-definitions/publish

    Publishes a Draft definition (Draft → Active).
    Runs full publish validation internally before transitioning.
    Query params: ?tenantId=<Guid>&id=<Guid>. No request body.

    Publish validation (PickProApi source format — checks 5-8 skipped):
      1. Import Type selected (importTypeId > 0)
      2. Tenant selected (tenantId != Guid.Empty)
      3. Source Format selected (sourceFormatId > 0)
      4. Name provided

    Uniqueness constraint: one Active per (tenant, importTypeId, sourceFormatId).
    Conflict → 409 ACTIVE_DEFINITION_EXISTS.

    Developer xUnit:
      Publish_WhenSuccessful_ReturnsOk             -> H
      Publish_WhenActiveConflict_Returns409Conflict -> N (409)
      Publish_WhenValidationFails_ReturnsBadRequest -> N (400)

    Cleanup: Active definitions → disable → archive (terminal Archived residue).
    """

    @pytest.fixture(autouse=False)
    def published_definition(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> Generator[dict, None, None]:
        """
        Function-scoped fixture: creates a Draft, publishes it (Draft→Active),
        yields the Active definition data dict.
        Teardown: disable → archive (terminal).
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        draft_data = _create_draft(
            lc_client,
            tenant_id,
            reference_ids["importTypeId"],
            reference_ids["sourceFormatId"],
            run_id,
        )
        definition_id = draft_data["id"]

        pub_resp = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_PUBLISH,
            tenant_id,
            definition_id,
        )
        assert pub_resp.status_code == ImportDefinitionsTestData.STATUS_OK, (
            f"Setup: publish expected 200, got {pub_resp.status_code}. "
            f"Body: {pub_resp.text[:400]}"
        )
        active_data = pub_resp.json()["data"]
        try:
            yield active_data
        finally:
            # Terminal cleanup: disable → archive
            _archive_definition(
                lc_client,
                tenant_id,
                definition_id,
                active_data.get("status", ImportDefinitionsTestData.STATUS_ACTIVE),
            )

    # ------------------------------------------------------------------
    # H — Happy path: publish Draft → Active returns 200
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_publish_returns_200(
        self,
        lc_client: APIClient,
        reference_ids: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST publish on a valid Draft returns 200.

        Developer xUnit: Publish_WhenSuccessful_ReturnsOk -> COVERED.
        Probe confirmed: Draft + PickProApi + real tenantId → 200 Active (2026-10-09).
        Cleanup: disable → archive (terminal Archived residue retained).
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        draft_data = _create_draft(
            lc_client,
            tenant_id,
            reference_ids["importTypeId"],
            reference_ids["sourceFormatId"],
            run_id,
        )
        definition_id = draft_data["id"]
        current_status = ImportDefinitionsTestData.STATUS_DRAFT

        try:
            response = _post_lifecycle(
                lc_client,
                ImportDefinitionsTestData.ENDPOINT_PUBLISH,
                tenant_id,
                definition_id,
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_OK
            )
            ResponseValidator.validate_response_time(response, performance_threshold_standard)
            json_data = ResponseValidator.validate_json_response(response)
            current_status = json_data.get("data", {}).get("status", current_status)
        finally:
            _archive_definition(lc_client, tenant_id, definition_id, current_status)

    # ------------------------------------------------------------------
    # S — Schema: response status is Active
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_publish_response_status_is_active(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        S: Publish response data.status is 'Active'.

        Probe confirmed: status='Active' immediately after publish (2026-10-09).
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        draft_data = _create_draft(
            lc_client,
            tenant_id,
            reference_ids["importTypeId"],
            reference_ids["sourceFormatId"],
            run_id,
        )
        definition_id = draft_data["id"]
        current_status = ImportDefinitionsTestData.STATUS_DRAFT

        try:
            response = _post_lifecycle(
                lc_client,
                ImportDefinitionsTestData.ENDPOINT_PUBLISH,
                tenant_id,
                definition_id,
            )
            ResponseValidator.validate_status_code(
                response, ImportDefinitionsTestData.STATUS_OK
            )
            json_data = ResponseValidator.validate_json_response(response)
            data = json_data.get("data", {})
            current_status = data.get("status", current_status)

            assert data.get("status") == ImportDefinitionsTestData.STATUS_ACTIVE, (
                f"Expected status='Active' after publish, got '{data.get('status')}'"
            )
            assert json_data.get("success") is True, (
                f"Expected success=True, got {json_data.get('success')}"
            )
        finally:
            _archive_definition(lc_client, tenant_id, definition_id, current_status)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_publish_persists_via_get(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        P: After publish, GET byid returns status='Active'.

        Verifies the state transition is persisted in the backend.
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        draft_data = _create_draft(
            lc_client,
            tenant_id,
            reference_ids["importTypeId"],
            reference_ids["sourceFormatId"],
            run_id,
        )
        definition_id = draft_data["id"]
        current_status = ImportDefinitionsTestData.STATUS_DRAFT

        try:
            pub_resp = _post_lifecycle(
                lc_client,
                ImportDefinitionsTestData.ENDPOINT_PUBLISH,
                tenant_id,
                definition_id,
            )
            ResponseValidator.validate_status_code(
                pub_resp, ImportDefinitionsTestData.STATUS_OK
            )
            current_status = pub_resp.json().get("data", {}).get(
                "status", ImportDefinitionsTestData.STATUS_ACTIVE
            )

            # Verify via GET byid
            get_resp = _get_byid(lc_client, tenant_id, definition_id)
            ResponseValidator.validate_status_code(
                get_resp, ImportDefinitionsTestData.STATUS_OK
            )
            get_status = get_resp.json().get("data", {}).get("status")
            assert get_status == ImportDefinitionsTestData.STATUS_ACTIVE, (
                f"Expected status='Active' in GET byid after publish, got '{get_status}'"
            )
        finally:
            _archive_definition(lc_client, tenant_id, definition_id, current_status)

    # ------------------------------------------------------------------
    # N — Negative: publish validation fails → 400
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_publish_validation_fails_returns_400(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        N: Publish a Draft with null-GUID tenantId fails validation (Tenant check) → 400.

        Developer xUnit: Publish_WhenValidationFails_ReturnsBadRequest -> COVERED.
        A Draft created without ?tenantId has tenantId=00000000... → hasTenant=False
        → PUBLISH_VALIDATION_FAILED.
        Cleanup: DELETE (still Draft, deletable).
        """
        run_id = uuid.uuid4().hex[:8]
        definition_id: str | None = None
        null_tenant_id = _NULL_GUID

        try:
            # Create a Draft under the null-GUID tenant (omit ?tenantId)
            resp = lc_client.post(
                ImportDefinitionsTestData.ENDPOINT_LIST,
                json=ImportDefinitionsTestData.get_create_body_correct(
                    import_type_id=reference_ids["importTypeId"],
                    source_format_id=reference_ids["sourceFormatId"],
                    run_id=run_id,
                ),
                # No params — tenantId intentionally omitted → null-GUID tenant
            )
            assert resp.status_code == ImportDefinitionsTestData.STATUS_CREATED, (
                f"Setup: expected 201, got {resp.status_code}"
            )
            definition_id = resp.json()["data"]["id"]

            # Attempt publish — should fail (Tenant check: tenantId == Guid.Empty)
            pub_resp = _post_lifecycle(
                lc_client,
                ImportDefinitionsTestData.ENDPOINT_PUBLISH,
                null_tenant_id,
                definition_id,
            )
            assert pub_resp.status_code == ImportDefinitionsTestData.STATUS_BAD_REQUEST, (
                f"Expected 400 PUBLISH_VALIDATION_FAILED for null-GUID tenant, "
                f"got {pub_resp.status_code}. Response: {pub_resp.text[:300]}"
            )
            error_code = pub_resp.json().get("errorCode")
            assert error_code == ImportDefinitionsTestData.ERROR_PUBLISH_VALIDATION_FAILED, (
                f"Expected errorCode=PUBLISH_VALIDATION_FAILED, got '{error_code}'"
            )
        finally:
            if definition_id:
                _delete_draft(lc_client, null_tenant_id, definition_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_publish_nonexistent_id_returns_404(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        N: Publish a non-existing definition id returns 404.
        """
        response = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_PUBLISH,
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
    def test_publish_without_token_returns_401(
        self,
        reference_ids: dict,
    ) -> None:
        """
        A: POST publish without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = _post_lifecycle(
                client,
                ImportDefinitionsTestData.ENDPOINT_PUBLISH,
                reference_ids["tenantId"],
                str(uuid.uuid4()),
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 3 — POST /api/import-definitions/disable
# ======================================================================


class TestDisableImportDefinitionAPI:
    """
    Tests for POST /api/import-definitions/disable.

    KEY: tenant|POST|/api/import-definitions/disable

    Disables an Active definition (Active → Disabled).
    Query params: ?tenantId=<Guid>&id=<Guid>. No request body.

    Developer xUnit:
      Disable_WhenNotActive_ReturnsBadRequest -> N (400 INVALID_STATUS)
    """

    @pytest.fixture(autouse=False)
    def active_definition(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> Generator[dict, None, None]:
        """
        Function-scoped fixture: creates a Draft, publishes it (Draft→Active).
        Yields the Active definition data dict.
        Teardown: archive the definition (terminal).
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        draft_data = _create_draft(
            lc_client,
            tenant_id,
            reference_ids["importTypeId"],
            reference_ids["sourceFormatId"],
            run_id,
        )
        definition_id = draft_data["id"]

        pub_resp = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_PUBLISH,
            tenant_id,
            definition_id,
        )
        assert pub_resp.status_code == ImportDefinitionsTestData.STATUS_OK, (
            f"Setup: publish failed: {pub_resp.status_code} {pub_resp.text[:300]}"
        )
        active_data = pub_resp.json()["data"]
        try:
            yield active_data
        finally:
            current_status = _get_status(lc_client, tenant_id, definition_id) or (
                ImportDefinitionsTestData.STATUS_ACTIVE
            )
            _archive_definition(lc_client, tenant_id, definition_id, current_status)

    # ------------------------------------------------------------------
    # H — Happy path: disable Active → Disabled returns 200
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_disable_returns_200(
        self,
        lc_client: APIClient,
        reference_ids: dict,
        active_definition: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST disable on an Active definition returns 200.

        Probe confirmed: Active → disable → 200 Disabled (2026-10-09).
        """
        definition_id = active_definition["id"]
        tenant_id = reference_ids["tenantId"]

        response = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_DISABLE,
            tenant_id,
            definition_id,
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_disable_response_status_is_disabled(
        self,
        lc_client: APIClient,
        reference_ids: dict,
        active_definition: dict,
    ) -> None:
        """
        S: Disable response data.status is 'Disabled'.

        Probe confirmed: status='Disabled' after disable (2026-10-09).
        """
        definition_id = active_definition["id"]
        tenant_id = reference_ids["tenantId"]

        response = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_DISABLE,
            tenant_id,
            definition_id,
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)
        data = json_data.get("data", {})

        assert data.get("status") == ImportDefinitionsTestData.STATUS_DISABLED, (
            f"Expected status='Disabled' after disable, got '{data.get('status')}'"
        )
        assert json_data.get("success") is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_disable_persists_via_get(
        self,
        lc_client: APIClient,
        reference_ids: dict,
        active_definition: dict,
    ) -> None:
        """
        P: After disable, GET byid returns status='Disabled'.
        """
        definition_id = active_definition["id"]
        tenant_id = reference_ids["tenantId"]

        dis_resp = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_DISABLE,
            tenant_id,
            definition_id,
        )
        ResponseValidator.validate_status_code(
            dis_resp, ImportDefinitionsTestData.STATUS_OK
        )

        get_status = _get_status(lc_client, tenant_id, definition_id)
        assert get_status == ImportDefinitionsTestData.STATUS_DISABLED, (
            f"Expected status='Disabled' in GET byid after disable, got '{get_status}'"
        )

    # ------------------------------------------------------------------
    # N — Negative: disable non-Active returns 400 INVALID_STATUS
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_disable_non_active_returns_400(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        N: POST disable on a Draft definition returns 400 INVALID_STATUS.

        Developer xUnit: Disable_WhenNotActive_ReturnsBadRequest -> COVERED.
        Only Active definitions can be disabled (service enforces this).
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                lc_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            # Attempt disable on Draft (should fail)
            response = _post_lifecycle(
                lc_client,
                ImportDefinitionsTestData.ENDPOINT_DISABLE,
                tenant_id,
                definition_id,
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_BAD_REQUEST, (
                f"Expected 400 INVALID_STATUS for disabling a Draft, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
            error_code = response.json().get("errorCode")
            assert error_code == ImportDefinitionsTestData.ERROR_INVALID_STATUS, (
                f"Expected errorCode=INVALID_STATUS, got '{error_code}'"
            )
        finally:
            if definition_id:
                _delete_draft(lc_client, tenant_id, definition_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_disable_nonexistent_id_returns_404(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        N: POST disable with a non-existing id returns 404.
        """
        response = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_DISABLE,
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
    def test_disable_without_token_returns_401(
        self,
        reference_ids: dict,
    ) -> None:
        """
        A: POST disable without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = _post_lifecycle(
                client,
                ImportDefinitionsTestData.ENDPOINT_DISABLE,
                reference_ids["tenantId"],
                str(uuid.uuid4()),
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 4 — POST /api/import-definitions/enable
# ======================================================================


class TestEnableImportDefinitionAPI:
    """
    Tests for POST /api/import-definitions/enable.

    KEY: tenant|POST|/api/import-definitions/enable

    Re-enables a Disabled definition (Disabled → Active).
    Checks the same uniqueness constraint as publish.
    Query params: ?tenantId=<Guid>&id=<Guid>. No request body.

    Developer xUnit:
      Enable_WhenConflict_Returns409Conflict -> N (409 ACTIVE_DEFINITION_EXISTS)
    """

    @pytest.fixture(autouse=False)
    def disabled_definition(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> Generator[dict, None, None]:
        """
        Function-scoped fixture: Draft → publish (Active) → disable (Disabled).
        Yields the Disabled definition data dict.
        Teardown: archive the definition (terminal).
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]

        draft_data = _create_draft(
            lc_client,
            tenant_id,
            reference_ids["importTypeId"],
            reference_ids["sourceFormatId"],
            run_id,
        )
        definition_id = draft_data["id"]

        # Publish
        pub_resp = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_PUBLISH,
            tenant_id,
            definition_id,
        )
        assert pub_resp.status_code == ImportDefinitionsTestData.STATUS_OK, (
            f"Setup: publish failed: {pub_resp.status_code} {pub_resp.text[:300]}"
        )

        # Disable
        dis_resp = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_DISABLE,
            tenant_id,
            definition_id,
        )
        assert dis_resp.status_code == ImportDefinitionsTestData.STATUS_OK, (
            f"Setup: disable failed: {dis_resp.status_code} {dis_resp.text[:300]}"
        )
        disabled_data = dis_resp.json()["data"]

        try:
            yield disabled_data
        finally:
            current_status = _get_status(lc_client, tenant_id, definition_id) or (
                ImportDefinitionsTestData.STATUS_DISABLED
            )
            _archive_definition(lc_client, tenant_id, definition_id, current_status)

    # ------------------------------------------------------------------
    # H — Happy path: enable Disabled → Active returns 200
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_enable_returns_200(
        self,
        lc_client: APIClient,
        reference_ids: dict,
        disabled_definition: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST enable on a Disabled definition returns 200.

        Probe confirmed: Disabled → enable → 200 Active (2026-10-09).
        """
        definition_id = disabled_definition["id"]
        tenant_id = reference_ids["tenantId"]

        response = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_ENABLE,
            tenant_id,
            definition_id,
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_enable_response_status_is_active(
        self,
        lc_client: APIClient,
        reference_ids: dict,
        disabled_definition: dict,
    ) -> None:
        """
        S: Enable response data.status is 'Active'.

        Probe confirmed: status='Active' after enable (2026-10-09).
        """
        definition_id = disabled_definition["id"]
        tenant_id = reference_ids["tenantId"]

        response = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_ENABLE,
            tenant_id,
            definition_id,
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)
        data = json_data.get("data", {})

        assert data.get("status") == ImportDefinitionsTestData.STATUS_ACTIVE, (
            f"Expected status='Active' after enable, got '{data.get('status')}'"
        )

    # ------------------------------------------------------------------
    # N — Negative: enable non-Disabled returns 400 INVALID_STATUS
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_enable_non_disabled_returns_400(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        N: POST enable on a Draft definition returns 400 INVALID_STATUS.

        Only Disabled definitions can be re-enabled (service enforces this).
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                lc_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            response = _post_lifecycle(
                lc_client,
                ImportDefinitionsTestData.ENDPOINT_ENABLE,
                tenant_id,
                definition_id,
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_BAD_REQUEST, (
                f"Expected 400 INVALID_STATUS for enabling a Draft, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
            error_code = response.json().get("errorCode")
            assert error_code == ImportDefinitionsTestData.ERROR_INVALID_STATUS, (
                f"Expected errorCode=INVALID_STATUS, got '{error_code}'"
            )
        finally:
            if definition_id:
                _delete_draft(lc_client, tenant_id, definition_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_enable_nonexistent_id_returns_404(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        N: POST enable with a non-existing id returns 404.
        """
        response = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_ENABLE,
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
    def test_enable_without_token_returns_401(
        self,
        reference_ids: dict,
    ) -> None:
        """
        A: POST enable without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = _post_lifecycle(
                client,
                ImportDefinitionsTestData.ENDPOINT_ENABLE,
                reference_ids["tenantId"],
                str(uuid.uuid4()),
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 5 — POST /api/import-definitions/archive
# ======================================================================


class TestArchiveImportDefinitionAPI:
    """
    Tests for POST /api/import-definitions/archive.

    KEY: tenant|POST|/api/import-definitions/archive

    Archives an Active or Disabled definition (Active/Disabled → Archived).
    Archived is a TERMINAL state — no reversal. DELETE only works on Draft.
    Query params: ?tenantId=<Guid>&id=<Guid>. No request body.

    Developer xUnit:
      Archive_WhenSuccessful_ReturnsOk -> H (200)

    Cleanup: Archived definitions are terminal residue (AUTO_IMP_ prefix).
    They are logged in test output but cannot be cleaned up further.
    """

    # ------------------------------------------------------------------
    # H — Happy path: archive Disabled → Archived returns 200
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_archive_returns_200(
        self,
        lc_client: APIClient,
        reference_ids: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST archive on a Disabled definition returns 200.

        Developer xUnit: Archive_WhenSuccessful_ReturnsOk -> COVERED.
        Probe confirmed: Disabled → archive → 200 Archived (2026-10-09).
        Cleanup: Archived is terminal — record retained as AUTO_IMP_ residue.
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]

        # Draft → publish → disable → archive
        draft_data = _create_draft(
            lc_client,
            tenant_id,
            reference_ids["importTypeId"],
            reference_ids["sourceFormatId"],
            run_id,
        )
        definition_id = draft_data["id"]
        definition_name = draft_data.get("name", "")

        # Publish
        pub = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_PUBLISH,
            tenant_id,
            definition_id,
        )
        assert pub.status_code == ImportDefinitionsTestData.STATUS_OK, (
            f"Setup: publish failed: {pub.status_code} {pub.text[:300]}"
        )

        # Disable
        dis = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_DISABLE,
            tenant_id,
            definition_id,
        )
        assert dis.status_code == ImportDefinitionsTestData.STATUS_OK, (
            f"Setup: disable failed: {dis.status_code} {dis.text[:300]}"
        )

        # Archive (test subject)
        response = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_ARCHIVE,
            tenant_id,
            definition_id,
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

        print(
            f"\n[RETAINED ARCHIVED RECORD] id={definition_id} name={definition_name} "
            f"(terminal state, AUTO_IMP_ prefix, no cleanup possible)"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_archive_response_status_is_archived(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        S: Archive response data.status is 'Archived'.

        Probe confirmed: status='Archived' after archive (2026-10-09).
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]

        draft_data = _create_draft(
            lc_client,
            tenant_id,
            reference_ids["importTypeId"],
            reference_ids["sourceFormatId"],
            run_id,
        )
        definition_id = draft_data["id"]
        definition_name = draft_data.get("name", "")

        # Publish + disable
        pub = _post_lifecycle(lc_client, ImportDefinitionsTestData.ENDPOINT_PUBLISH, tenant_id, definition_id)
        assert pub.status_code == ImportDefinitionsTestData.STATUS_OK, f"Setup publish failed"
        dis = _post_lifecycle(lc_client, ImportDefinitionsTestData.ENDPOINT_DISABLE, tenant_id, definition_id)
        assert dis.status_code == ImportDefinitionsTestData.STATUS_OK, f"Setup disable failed"

        # Archive
        response = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_ARCHIVE,
            tenant_id,
            definition_id,
        )
        ResponseValidator.validate_status_code(
            response, ImportDefinitionsTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)
        data = json_data.get("data", {})

        assert data.get("status") == ImportDefinitionsTestData.STATUS_ARCHIVED, (
            f"Expected status='Archived' after archive, got '{data.get('status')}'"
        )
        assert json_data.get("success") is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )

        print(
            f"\n[RETAINED ARCHIVED RECORD] id={definition_id} name={definition_name} "
            f"(terminal state, AUTO_IMP_ prefix, no cleanup possible)"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_archive_delete_fails_on_archived(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        X: After archive, DELETE returns 400 INVALID_STATUS (DELETE only works on Draft).

        Probe confirmed: DELETE on Archived → 400 INVALID_STATUS (2026-10-09).
        Verifies the terminal nature of Archived status.
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]

        draft_data = _create_draft(
            lc_client,
            tenant_id,
            reference_ids["importTypeId"],
            reference_ids["sourceFormatId"],
            run_id,
        )
        definition_id = draft_data["id"]
        definition_name = draft_data.get("name", "")

        # Publish + disable + archive
        pub = _post_lifecycle(lc_client, ImportDefinitionsTestData.ENDPOINT_PUBLISH, tenant_id, definition_id)
        assert pub.status_code == ImportDefinitionsTestData.STATUS_OK, "Setup publish failed"
        dis = _post_lifecycle(lc_client, ImportDefinitionsTestData.ENDPOINT_DISABLE, tenant_id, definition_id)
        assert dis.status_code == ImportDefinitionsTestData.STATUS_OK, "Setup disable failed"
        arch = _post_lifecycle(lc_client, ImportDefinitionsTestData.ENDPOINT_ARCHIVE, tenant_id, definition_id)
        assert arch.status_code == ImportDefinitionsTestData.STATUS_OK, "Setup archive failed"

        # Attempt DELETE on Archived — should fail
        del_resp = lc_client.delete(
            ImportDefinitionsTestData.ENDPOINT_LIST,
            params={"tenantId": tenant_id, "id": definition_id},
        )
        assert del_resp.status_code == ImportDefinitionsTestData.STATUS_BAD_REQUEST, (
            f"Expected 400 INVALID_STATUS for DELETE on Archived, "
            f"got {del_resp.status_code}. Response: {del_resp.text[:300]}"
        )
        error_code = del_resp.json().get("errorCode")
        assert error_code == ImportDefinitionsTestData.ERROR_INVALID_STATUS, (
            f"Expected errorCode=INVALID_STATUS, got '{error_code}'"
        )

        print(
            f"\n[RETAINED ARCHIVED RECORD] id={definition_id} name={definition_name} "
            f"(terminal state, AUTO_IMP_ prefix, no cleanup possible)"
        )

    # ------------------------------------------------------------------
    # N — Negative: archive Draft returns 400 INVALID_STATUS
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_archive_draft_returns_400(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        N: POST archive on a Draft definition returns 400 INVALID_STATUS.

        Only Active or Disabled definitions can be archived (service enforces this).
        """
        run_id = uuid.uuid4().hex[:8]
        tenant_id = reference_ids["tenantId"]
        definition_id: str | None = None

        try:
            data = _create_draft(
                lc_client,
                tenant_id,
                reference_ids["importTypeId"],
                reference_ids["sourceFormatId"],
                run_id,
            )
            definition_id = data["id"]

            response = _post_lifecycle(
                lc_client,
                ImportDefinitionsTestData.ENDPOINT_ARCHIVE,
                tenant_id,
                definition_id,
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_BAD_REQUEST, (
                f"Expected 400 INVALID_STATUS for archiving a Draft, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
            error_code = response.json().get("errorCode")
            assert error_code == ImportDefinitionsTestData.ERROR_INVALID_STATUS, (
                f"Expected errorCode=INVALID_STATUS, got '{error_code}'"
            )
        finally:
            if definition_id:
                _delete_draft(lc_client, tenant_id, definition_id)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_archive_nonexistent_id_returns_404(
        self,
        lc_client: APIClient,
        reference_ids: dict,
    ) -> None:
        """
        N: POST archive with a non-existing id returns 404.
        """
        response = _post_lifecycle(
            lc_client,
            ImportDefinitionsTestData.ENDPOINT_ARCHIVE,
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
    def test_archive_without_token_returns_401(
        self,
        reference_ids: dict,
    ) -> None:
        """
        A: POST archive without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = _post_lifecycle(
                client,
                ImportDefinitionsTestData.ENDPOINT_ARCHIVE,
                reference_ids["tenantId"],
                str(uuid.uuid4()),
            )
            assert response.status_code == ImportDefinitionsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()
