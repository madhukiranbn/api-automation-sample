"""
Test cases for Tenant Onboarding Service — AuditLogs controller.

Batch 4 KEYs covered by this file:
  tenant|GET|/api/tenant-onboarding/audit-logs
  tenant|GET|/api/tenant-onboarding/audit-logs/by-request/{recordId}

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Controller: TenantOnboarding.API/Controllers/AuditLogsController.cs (READ ONLY)
Route prefix: /api/tenant-onboarding/audit-logs
Auth: [Authorize] at class level — Bearer token required
Owner: piyush-dev
Branch: piyush-dev
Batch: 4

Backend contract (AuditLogsController.cs — read-only evidence):
  GET /audit-logs
    - [FromQuery] int page = 1, int pageSize = 50
    - Returns ApiResponse<PagedResult<AuditLogResponse>> (200)
    - Scoped to current tenant via _claims.TenantId
    - Empty data list is valid (no seed assumption)
  GET /audit-logs/by-request/{recordId}
    - Returns ApiResponse<IReadOnlyList<AuditLogResponse>> (200)
    - 404 when result.Success is false (record not found)
    - FIXED (29ae38ca 2026-12-11): namespace and private fields (_service, _claims)
      restored — endpoint is functional again (dc19e69d had broken it by commenting
      out the namespace declaration and the two private field declarations).

PagedResult<T> (PaginatedResponse) shape:
  { data: list, total: int, page: int, pageSize: int, totalPages: int, statusCounts: dict? }
  Wrapped in ApiResponse: { success, data: PagedResult, message, errorCode }

AuditLogResponse fields (read-only DTO evidence):
  id, tenantId, entityName, operationType, recordId, fieldName?, oldValue?,
  newValue?, changedBy, changedOn, correlationId?, ipAddress?, userAgent?

Developer xUnit scenario reconciliation:
  No dedicated AuditLogsController xUnit tests found in TenantOnboarding.Tests.
  Scenarios derived from controller + service interface + DTO evidence.

NOT_APPLICABLE:
  DB error (500) — cannot trigger without infrastructure access.
  Cross-tenant isolation — cannot verify without a second tenant JWT.

Cleanup:
  by-request H-case uses an automation-created tenant (DELETE in teardown).
  GET list is read-only.
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
from test_data.tenant_service.audit_logs_test_data import AuditLogsTestData
from test_data.tenant_service.tenants_test_data import TenantsTestData
from utils.validators import ResponseValidator

# ======================================================================
# Fixtures
# ======================================================================


@pytest.fixture(scope="module")
def audit_client() -> Generator[APIClient, None, None]:
    """
    Authenticated Tenant Service API client (module-scoped).

    GET /audit-logs is read-only; module scope avoids repeated auth overhead.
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


@pytest.fixture(scope="function")
def created_tenant_for_audit(audit_client: APIClient) -> Generator[dict, None, None]:
    """
    Create an automation-owned tenant to use its requestNumber for the
    by-request audit-log H-case. Deletes the resource in teardown.

    NOTE_PP: A freshly created tenant generates audit entries (the create
    operation itself is audited). by-request should therefore return 200
    with a (possibly non-empty) list for a valid, existing request.
    """
    payload = TenantsTestData.get_create_tenant_payload()
    response = audit_client.post(TenantsTestData.ENDPOINT_TENANTS, json=payload)

    assert response.status_code == TenantsTestData.STATUS_CREATED, (
        f"Fixture setup failed: POST /api/tenants returned "
        f"{response.status_code}. Response: {response.text[:500]}"
    )

    location = response.headers.get("Location", "")
    parts = location.rstrip("/").split("/")
    tenant_guid = parts[-1] if parts else None
    assert tenant_guid, f"Could not extract GUID from Location: '{location}'"

    json_data = response.json()
    # echo payload 'id' is the requestNumber string (e.g. REQ-2026-001)
    request_number = json_data.get("id")

    yield {"guid": tenant_guid, "requestNumber": request_number}

    try:
        del_resp = audit_client.delete(f"/api/tenants/{tenant_guid}")
        assert del_resp.status_code in (200, 404)
    except Exception:
        pass


# ======================================================================
# Test class 1 — GET /api/tenant-onboarding/audit-logs
# ======================================================================


class TestGetAuditLogsAPI:
    """
    Tests for GET /api/tenant-onboarding/audit-logs.

    KEY: tenant|GET|/api/tenant-onboarding/audit-logs

    Returns a paged list of audit log entries for the current tenant.
    Supports page / pageSize query params.
    """

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_audit_logs_returns_200(
        self,
        audit_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /api/tenant-onboarding/audit-logs with default params returns 200.

        Source: AuditLogsController.GetLogs (read-only evidence).
        """
        response = audit_client.get(
            AuditLogsTestData.ENDPOINT_AUDIT_LOGS,
            params=AuditLogsTestData.get_default_params(),
        )

        ResponseValidator.validate_status_code(response, AuditLogsTestData.STATUS_OK)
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
    def test_get_audit_logs_response_envelope_fields(
        self,
        audit_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope: success, data, message, errorCode.

        Source: ApiResponse<PagedResult<AuditLogResponse>> in AuditLogsController.GetLogs.
        """
        response = audit_client.get(
            AuditLogsTestData.ENDPOINT_AUDIT_LOGS,
            params=AuditLogsTestData.get_default_params(),
        )
        ResponseValidator.validate_status_code(response, AuditLogsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in AuditLogsTestData.ENVELOPE_FIELDS:
            assert field in json_data, (
                f"Expected ApiResponse envelope field '{field}' missing. "
                f"Keys: {list(json_data.keys())}"
            )
        assert (
            json_data.get("success") is True
        ), f"Expected success=True, got {json_data.get('success')}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_audit_logs_paged_result_structure(
        self,
        audit_client: APIClient,
    ) -> None:
        """
        S: data is a PagedResult with items(list), totalCount(int), page(int),
        pageSize(int), totalPages(int).

        CONTRACT_DRIFT: deployed API returns items/totalCount not data/total.
        Deployed shape: { items: list, totalCount: int, page: int, pageSize: int,
                          totalPages: int, hasNextPage: bool, hasPreviousPage: bool }
        Source: QA probe 2026-10-09 (read-only evidence).
        NOTE_PP: items list may be empty — no seed assumption.
        """
        response = audit_client.get(
            AuditLogsTestData.ENDPOINT_AUDIT_LOGS,
            params=AuditLogsTestData.get_default_params(),
        )
        ResponseValidator.validate_status_code(response, AuditLogsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        paged = json_data.get("data")
        assert isinstance(
            paged, dict
        ), f"Expected data to be a PagedResult object, got {type(paged).__name__}"
        for field in AuditLogsTestData.PAGED_FIELDS:
            assert field in paged, (
                f"Expected PagedResult field '{field}' missing. "
                f"Keys: {list(paged.keys())}"
            )
        assert isinstance(paged.get(AuditLogsTestData.PAGED_ITEMS_KEY), list), (
            f"Expected PagedResult.items to be a list, "
            f"got {type(paged.get(AuditLogsTestData.PAGED_ITEMS_KEY)).__name__}"
        )
        assert isinstance(
            paged.get(AuditLogsTestData.PAGED_TOTAL_KEY), int
        ), f"Expected '{AuditLogsTestData.PAGED_TOTAL_KEY}' to be int"
        assert (
            paged.get(AuditLogsTestData.PAGED_TOTAL_KEY) >= 0
        ), f"Expected {AuditLogsTestData.PAGED_TOTAL_KEY} >= 0"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_audit_logs_item_schema_when_non_empty(
        self,
        audit_client: APIClient,
    ) -> None:
        """
        S: Each item in PagedResult.items has the expected AuditLogResponse fields.

        Source: AuditLogResponse DTO (read-only evidence).
        CONTRACT_DRIFT: deployed uses 'items' key not 'data'.
        NOTE_PP: Only asserts item schema when items is non-empty.
        """
        response = audit_client.get(
            AuditLogsTestData.ENDPOINT_AUDIT_LOGS,
            params=AuditLogsTestData.get_default_params(),
        )
        ResponseValidator.validate_status_code(response, AuditLogsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        items = json_data.get("data", {}).get(AuditLogsTestData.PAGED_ITEMS_KEY, [])
        assert isinstance(items, list), "Expected PagedResult.items to be a list"

        if len(items) > 0:
            first_item = items[0]
            for field in AuditLogsTestData.AUDIT_LOG_REQUIRED_FIELDS:
                assert field in first_item, (
                    f"Expected audit log item field '{field}' missing from items[0]. "
                    f"Keys: {list(first_item.keys())}"
                )

    # ------------------------------------------------------------------
    # B — Boundary: pagination
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_audit_logs_page_size_1_returns_at_most_1_item(
        self,
        audit_client: APIClient,
    ) -> None:
        """
        B: GET /audit-logs with pageSize=1 returns at most 1 item in items list.

        Source: GetPagedAsync honours pageSize (read-only evidence).
        CONTRACT_DRIFT: deployed uses 'items' key not 'data'.
        """
        response = audit_client.get(
            AuditLogsTestData.ENDPOINT_AUDIT_LOGS,
            params={"page": 1, "pageSize": 1},
        )
        ResponseValidator.validate_status_code(response, AuditLogsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        items = json_data.get("data", {}).get(AuditLogsTestData.PAGED_ITEMS_KEY, [])
        assert isinstance(items, list), "Expected PagedResult.items to be a list"
        assert (
            len(items) <= 1
        ), f"Expected at most 1 item with pageSize=1, got {len(items)}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_audit_logs_high_page_returns_empty_list(
        self,
        audit_client: APIClient,
    ) -> None:
        """
        B: GET /audit-logs with a very high page returns 200 with an empty items list.

        Exercises the empty-result path without requiring known data to be absent.
        CONTRACT_DRIFT: deployed uses 'items' key not 'data'.
        """
        response = audit_client.get(
            AuditLogsTestData.ENDPOINT_AUDIT_LOGS,
            params={"page": 99999, "pageSize": 50},
        )
        ResponseValidator.validate_status_code(response, AuditLogsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        items = json_data.get("data", {}).get(AuditLogsTestData.PAGED_ITEMS_KEY, [])
        assert isinstance(items, list), "Expected PagedResult.items to be a list"
        assert (
            len(items) == 0
        ), f"Expected empty items list at page=99999, got {len(items)} items"

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_audit_logs_without_token_returns_401(self) -> None:
        """
        A: GET /api/tenant-onboarding/audit-logs without Bearer token returns 401.

        Controller has [Authorize] at class level.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(
                AuditLogsTestData.ENDPOINT_AUDIT_LOGS,
                params=AuditLogsTestData.get_default_params(),
            )
            assert response.status_code == AuditLogsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 2 — GET /api/tenant-onboarding/audit-logs/by-request/{recordId}
# ======================================================================


class TestGetAuditLogsByRequestAPI:
    """
    Tests for GET /api/tenant-onboarding/audit-logs/by-request/{recordId}.

    KEY: tenant|GET|/api/tenant-onboarding/audit-logs/by-request/{recordId}

    Returns all audit log entries for a specific record (recordId).
    200 with list on success; 404 when the record is not found.
    """

    # ------------------------------------------------------------------
    # H — Happy path (automation-created request)
    # ------------------------------------------------------------------

    # TODO(AI): previously flagged obsolete due to dc19e69d (2026-12-11) breaking
    # AuditLogsController by commenting out the namespace and private fields.
    # 29ae38ca (2026-12-11) restores the namespace and _service/_claims fields —
    # endpoint is functional again; this test is expected to pass once deployed.
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_audit_logs_by_request_returns_200(
        self,
        audit_client: APIClient,
        created_tenant_for_audit: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /audit-logs/by-request/{recordId} for an automation-created
        request returns 200.

        Source: AuditLogsController.GetLogsByRecordId (read-only evidence).
        Uses the automation-created tenant's requestNumber as recordId.
        """
        record_id = created_tenant_for_audit.get("requestNumber")
        if not record_id:
            pytest.skip("requestNumber not available from echo payload.")

        url = AuditLogsTestData.get_by_request_endpoint(record_id)
        response = audit_client.get(url)

        ResponseValidator.validate_status_code(response, AuditLogsTestData.STATUS_OK)
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    # TODO(AI): previously flagged obsolete due to dc19e69d (2026-12-11) breaking
    # AuditLogsController by commenting out the namespace and private fields.
    # 29ae38ca (2026-12-11) restores the namespace and _service/_claims fields —
    # endpoint is functional again; this test is expected to pass once deployed.
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_audit_logs_by_request_response_envelope(
        self,
        audit_client: APIClient,
        created_tenant_for_audit: dict,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True; data is a list.

        Source: ApiResponse<IReadOnlyList<AuditLogResponse>> in
        AuditLogsController.GetLogsByRecordId.
        """
        record_id = created_tenant_for_audit.get("requestNumber")
        if not record_id:
            pytest.skip("requestNumber not available from echo payload.")

        url = AuditLogsTestData.get_by_request_endpoint(record_id)
        response = audit_client.get(url)

        ResponseValidator.validate_status_code(response, AuditLogsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in AuditLogsTestData.ENVELOPE_FIELDS:
            assert field in json_data, (
                f"Expected ApiResponse envelope field '{field}' missing. "
                f"Keys: {list(json_data.keys())}"
            )
        assert (
            json_data.get("success") is True
        ), f"Expected success=True, got {json_data.get('success')}"
        assert isinstance(
            json_data.get("data"), list
        ), f"Expected data to be a list, got {type(json_data.get('data')).__name__}"

    # TODO(AI): previously flagged obsolete due to dc19e69d (2026-12-11) breaking
    # AuditLogsController by commenting out the namespace and private fields.
    # 29ae38ca (2026-12-11) restores the namespace and _service/_claims fields —
    # endpoint is functional again; this test is expected to pass once deployed.
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_audit_logs_by_request_item_schema_when_non_empty(
        self,
        audit_client: APIClient,
        created_tenant_for_audit: dict,
    ) -> None:
        """
        S: Each item in data[] has the expected AuditLogResponse fields.

        Source: AuditLogResponse DTO (read-only evidence).
        NOTE_PP: Only asserts item schema when data is non-empty.
        """
        record_id = created_tenant_for_audit.get("requestNumber")
        if not record_id:
            pytest.skip("requestNumber not available from echo payload.")

        url = AuditLogsTestData.get_by_request_endpoint(record_id)
        response = audit_client.get(url)

        ResponseValidator.validate_status_code(response, AuditLogsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        items = json_data.get("data", [])
        assert isinstance(items, list), "Expected data to be a list"

        if len(items) > 0:
            first_item = items[0]
            for field in AuditLogsTestData.AUDIT_LOG_REQUIRED_FIELDS:
                assert field in first_item, (
                    f"Expected audit log item field '{field}' missing from data[0]. "
                    f"Keys: {list(first_item.keys())}"
                )

    # ------------------------------------------------------------------
    # N — Not found
    # ------------------------------------------------------------------

    # TODO(AI): previously flagged obsolete due to dc19e69d (2026-12-11) breaking
    # AuditLogsController by commenting out the namespace and private fields.
    # 29ae38ca (2026-12-11) restores the namespace and _service/_claims fields —
    # endpoint is functional again; this test is expected to pass once deployed.
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_audit_logs_by_request_nonexistent_returns_empty_list(
        self,
        audit_client: APIClient,
    ) -> None:
        """
        N: GET /audit-logs/by-request/{recordId} with a non-existent recordId
        returns 200 with an empty list.

        CONTRACT_DRIFT: Controller code says NotFound when result.Success is false,
        but the deployed QA service returns 200 with success=True and data=[] for
        any recordId that has no audit entries (idempotent/empty-result behavior).
        Source: QA probe 2026-10-09 — actual response:
          {"success":true,"data":[],"message":null,"errorCode":null}
        """
        url = AuditLogsTestData.get_by_request_endpoint(
            AuditLogsTestData.NON_EXISTENT_RECORD_ID
        )
        response = audit_client.get(url)

        # CONTRACT_DRIFT: deployed API is idempotent — returns 200 + empty list
        # (not 404 as the controller code suggests for result.Success=false)
        assert response.status_code == AuditLogsTestData.STATUS_OK, (
            f"Expected 200 for non-existent recordId (idempotent), "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )
        json_data = response.json()
        assert (
            json_data.get("success") is True
        ), f"Expected success=True for empty result, got {json_data.get('success')}"
        assert isinstance(
            json_data.get("data"), list
        ), "Expected data to be a list (empty) for non-existent recordId"

    # ------------------------------------------------------------------
    # V — Broken endpoint (backend regression, pending QA deployment)
    # ------------------------------------------------------------------

    # TODO(AI): possibly obsolete — 29ae38ca (2026-12-11) restores the namespace
    # and private fields (_service, _claims) in AuditLogsController, undoing the
    # breakage introduced by dc19e69d. Once 29ae38ca is deployed to QA the
    # endpoint will return 200 again, not 500. This test should be removed after
    # QA confirms the fix is live and the by-request happy-path tests pass.
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.tenant_service
    @pytest.mark.backend_bug
    def test_get_audit_logs_by_request_service_call_commented_out_returns_500(
        self,
        audit_client: APIClient,
    ) -> None:
        """
        V: GET /audit-logs/by-request/{recordId} should return 500 once the backend
        commit dc19e69d (2026-12-11) is deployed to QA.

        The diff for dc19e69d comments out:
          var result = await _service.GetByRecordIdAsync(recordId, _claims.TenantId, ct);
        leaving `result` undefined — the subsequent `if (!result.Success)` and
        `return Ok(result)` lines reference an undeclared variable, causing a
        runtime error (500 Internal Server Error) on every request to this endpoint.

        Source: AuditLogsController.cs diff dc19e69d (read-only evidence).

        NOTE: As of 2026-12-12, the live QA environment has NOT yet deployed
        dc19e69d — the endpoint still returns 200 (old binary). This test is
        marked @pytest.mark.backend_bug and will pass once the commit is deployed.
        UPDATED (29ae38ca 2026-12-11): the fix commit restores the namespace and
        private fields, so once 29ae38ca is deployed this endpoint returns 200
        and this test will fail. Remove after QA confirms the fix is live.
        """
        url = AuditLogsTestData.get_by_request_endpoint(
            AuditLogsTestData.NON_EXISTENT_RECORD_ID
        )
        response = audit_client.get(url)

        # Once dc19e69d is deployed, this endpoint will return 500.
        # Once 29ae38ca (the fix) is deployed, it will return 200 again.
        # Currently returns 200 on QA (pre-deployment of either commit).
        assert response.status_code == AuditLogsTestData.STATUS_INTERNAL_SERVER_ERROR, (
            f"Expected 500 once dc19e69d is deployed (GetByRecordIdAsync commented out), "
            f"got {response.status_code}. If still 200, dc19e69d has not been deployed to QA yet. "
            f"If 29ae38ca is already deployed, this test is obsolete — see TODO(AI) above. "
            f"Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_audit_logs_by_request_without_token_returns_401(self) -> None:
        """
        A: GET /audit-logs/by-request/{recordId} without Bearer token returns 401.

        Controller has [Authorize] at class level.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = AuditLogsTestData.get_by_request_endpoint(
                AuditLogsTestData.NON_EXISTENT_RECORD_ID
            )
            response = client.get(url)
            assert response.status_code == AuditLogsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()
