"""
Test cases for GET /api/tenants/{id}.

KEY:     tenant|GET|/api/tenants/{id}
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   1

Swagger contract:
  Method:   GET
  Path:     /api/tenants/{id}  (id is a GUID - controller uses {id:guid})
  Auth:     Bearer
  Params:   id (path, required, guid)
  Response: 200 ApiResponse<TenantOnboardingResponse>
            404 ApiResponse

SWAGGER_GAP SG-005:
  Swagger documents ApiResponse<TenantOnboardingResponse> for 200.
  Observed envelope: { success: bool, data: {...}, message: string|null, errorCode: string|null }
  TenantOnboardingResponse fields from DTO (read-only): id, requestNumber, legalName,
    tenantCode, onboardingStatusCode, createdBy, createdDate, etc.

CONTRACT_DRIFT / BACKEND_DEFECT CD-002 (2026-09-11):
  GET /api/tenants/{guid} returns 404 for GUIDs of records created by the automation user.
  Root cause: GetByIdAsync(_claims.TenantId, id, ct) filters by TenantId from the JWT claim.
  The automation user's TenantId claim does not match the TenantId stored in the
  onboarding record (the record uses the TenantId from the service layer, not the JWT claim).
  This means GET by GUID is effectively scoped to a different tenant context than the
  record creation context.

  Evidence:
    - POST /api/tenants -> 201 Created, Location: /api/tenants/{guid}
    - GET /api/tenants/{guid} -> 404 "Onboarding request not found."
    - GET /api/tenants/{requestNumber} -> 200 OK (same record, no TenantId filter)
    - DELETE /api/tenants/{guid} -> 404 (same TenantId scoping issue)

  Impact: H, S, and X test cases for GET by GUID are BLOCKED pending backend fix.
  N-case (non-existent GUID returns 404) and A-case (401 without token) remain COVERED.

UNBLOCK STRATEGY (2026-09-15):
  Tests are no longer skipped. Each test creates a real tenant, calls the GUID route,
  and is decorated with @pytest.mark.xfail(strict=False) to document the known CD-002
  defect. When the backend fix lands the xfail becomes xpass automatically.

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  GetRequestById_WhenFound_ReturnsOk          | H | valid GUID | 200 -> XFAIL (CD-002)
  GetRequestById_WhenNotFound_ReturnsNotFound  | N | missing GUID | 404 -> COVERED
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
from test_data.tenant_service.tenants_batch2_test_data import TenantsBatch2TestData
from test_data.tenant_service.tenants_test_data import TenantsTestData
from utils.validators import ResponseValidator

# ======================================================================
# CD-002 xfail reason Ã¢â‚¬â€ shared across all GUID-route tests in this file
# ======================================================================
_CD002_REASON = (
    "DEFECT-001 / CD-002 (Jira pending) (2026-09-11): GET /api/tenants/{guid} returns 404 for automation-created "
    "records. Backend GetByIdAsync filters by _claims.TenantId which does not match the "
    "record's TenantId. Pending backend fix. Remove xfail once resolved."
)


# ======================================================================
# Fixtures
# ======================================================================


@pytest.fixture(scope="function")
def tenant_client() -> Generator[APIClient, None, None]:
    """Authenticated Tenant Service API client (function-scoped)."""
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
def created_tenant(tenant_client: APIClient) -> Generator[tuple[str, str], None, None]:
    """
    Create an automation-owned tenant and yield (guid, request_number).

    GUID is extracted from the Location response header (not from the echo
    payload 'id' field, which contains the request number REQ-...).

    CD-002 NOTE (2026-09-11, revalidated 2026-10-09):
      The echo payload 'id' field is the requestNumber (e.g. REQ-2026-...).
      GET /api/tenants/{requestNumber} works (no TenantId filter).
      GET /api/tenants/{guid} returns 404 (TenantId mismatch — CD-002).
      Using the Location header GUID correctly targets the GUID route and
      exposes the CD-002 defect in H/S tests.

    Teardown: best-effort — cancel by requestNumber since DELETE by GUID
    also fails due to CD-002.
    """
    payload = TenantsTestData.get_create_tenant_payload()
    response = tenant_client.post("/api/tenants", json=payload)
    assert response.status_code == TenantsTestData.STATUS_CREATED, (
        f"Setup failed: POST /api/tenants returned {response.status_code}. "
        f"Response: {response.text[:300]}"
    )
    data = response.json()

    # Extract the real persisted GUID from the Location header.
    # The echo payload 'id' is the requestNumber string, NOT the GUID.
    location = response.headers.get("Location", "")
    guid = None
    if location:
        parts = location.rstrip("/").split("/")
        if parts:
            guid = parts[-1]

    # Fall back: if no Location header, try data fields
    if not guid:
        guid = data.get("data", {}).get("id") or data.get("id")

    request_number = (
        data.get("requestNumber")
        or data.get("data", {}).get("requestNumber")
        or data.get("id")
    )
    assert guid, f"Setup failed: no GUID in Location header or response: {data}"
    assert request_number, f"Setup failed: no requestNumber in POST /api/tenants response: {data}"

    yield guid, request_number

    # Teardown - best-effort: cancel by requestNumber (DELETE by GUID fails due to CD-002)
    try:
        tenant_client.delete(f"/api/tenants/{guid}")
    except Exception:
        pass
    try:
        tenant_client.post(
            f"/api/tenants/{request_number}/cancel",
            json=TenantsBatch2TestData.get_cancel_payload(),
        )
    except Exception:
        pass


# ======================================================================
# Test class
# ======================================================================


class TestGetTenantByIdAPI:
    """
    Tests for GET /api/tenants/{id}.

    KEY: tenant|GET|/api/tenants/{id}

    Returns a single onboarding request by GUID.
    Route constraint: {id:guid} - only matches valid GUIDs.

    CONTRACT_DRIFT CD-002: H/S cases are XFAIL (run but expected to fail
    until the backend TenantId scoping bug is fixed).
    N and A cases are COVERED and PASSING.
    """

    # ------------------------------------------------------------------
    # H -- Happy path (XFAIL - CD-002)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.xfail(reason=_CD002_REASON, strict=False)
    def test_get_tenant_by_id_returns_200(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        H: GET /api/tenants/{id} with valid GUID returns 200.

        xfail(strict=False): Backend returns 404 (CD-002 — TenantId mismatch).
        AUTOMATION_DEFECT FIX (2026-10-09): fixture now uses Location header GUID
        instead of echo payload 'id' (which was the requestNumber, not the GUID).
        With the correct GUID, this test correctly exposes the CD-002 defect.
        Will auto-promote to XPASS when GetByIdAsync TenantId scoping is fixed.
        Developer xUnit: GetRequestById_WhenFound_ReturnsOk -> XFAIL (CD-002).
        """
        guid, _ = created_tenant
        response = tenant_client.get(f"/api/tenants/{guid}")

        assert response.status_code == TenantsTestData.STATUS_OK, (
            f"Expected 200 for GET /api/tenants/{guid}, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.xfail(reason=_CD002_REASON, strict=False)
    def test_get_tenant_by_id_response_envelope_fields(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        S: GET /api/tenants/{id} 200 response contains ApiResponse envelope fields.

        Unblocked 2026-09-15: test now runs with xfail(strict=False).
        Expected envelope (SWAGGER_GAP SG-005): success, data, message, errorCode.
        CD-002 currently prevents 200 response Ã¢â‚¬â€ xfail documents defect.
        """
        guid, _ = created_tenant
        response = tenant_client.get(f"/api/tenants/{guid}")

        assert response.status_code == TenantsTestData.STATUS_OK, (
            f"Expected 200 for GET /api/tenants/{guid}, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )
        body = response.json()
        for field in TenantsTestData.GET_BY_ID_ENVELOPE_FIELDS:
            assert field in body, (
                f"Expected envelope field '{field}' missing from response: {body}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.xfail(reason=_CD002_REASON, strict=False)
    def test_get_tenant_by_id_data_contains_expected_fields(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        S: GET /api/tenants/{id} 200 response data contains TenantOnboardingResponse fields.

        Unblocked 2026-09-15: test now runs with xfail(strict=False).
        Expected data fields: id, requestNumber, legalName, tenantCode,
        onboardingStatusCode, createdBy, createdDate.
        CD-002 currently prevents 200 response Ã¢â‚¬â€ xfail documents defect.
        """
        guid, _ = created_tenant
        response = tenant_client.get(f"/api/tenants/{guid}")

        assert response.status_code == TenantsTestData.STATUS_OK, (
            f"Expected 200 for GET /api/tenants/{guid}, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )
        data = response.json().get("data", {})
        for field in TenantsTestData.TENANT_ONBOARDING_RESPONSE_FIELDS:
            assert field in data, (
                f"Expected data field '{field}' missing from response data: {data}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.xfail(reason=_CD002_REASON, strict=False)
    def test_get_tenant_by_id_returns_correct_id(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        S: GET /api/tenants/{id} response data.id matches the requested GUID.

        Unblocked 2026-09-15: test now runs with xfail(strict=False).
        Verifies the response returns the exact record that was requested.
        CD-002 currently prevents 200 response Ã¢â‚¬â€ xfail documents defect.
        """
        guid, _ = created_tenant
        response = tenant_client.get(f"/api/tenants/{guid}")

        assert response.status_code == TenantsTestData.STATUS_OK, (
            f"Expected 200 for GET /api/tenants/{guid}, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )
        returned_id = str(response.json().get("data", {}).get("id", "")).lower()
        assert returned_id == guid.lower(), (
            f"Expected data.id '{guid}' but got '{returned_id}'."
        )

    # ------------------------------------------------------------------
    # N -- Not found (COVERED - 404 for non-existent GUID works correctly)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    def test_get_tenant_by_id_nonexistent_guid_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: GET /api/tenants/{id} with non-existent GUID returns 404.

        Developer xUnit: GetRequestById_WhenNotFound_ReturnsNotFound -> COVERED.
        This test is NOT affected by CD-002 (non-existent GUID always returns 404).
        """
        url = f"/api/tenants/{TenantsTestData.NON_EXISTENT_GUID}"
        response = tenant_client.get(url)

        assert response.status_code == TenantsTestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existent GUID, got {response.status_code}. "
            f"Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing token (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_tenant_by_id_without_token_returns_401(self) -> None:
        """
        A: GET /api/tenants/{id} without Bearer token returns 401.

        Uses non-existent GUID to avoid any data dependency.
        This test is NOT affected by CD-002 (auth check happens before TenantId filter).
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(f"/api/tenants/{TenantsTestData.NON_EXISTENT_GUID}")
            assert response.status_code == TenantsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated GET /api/tenants/{{id}}, "
                f"got {response.status_code}."
            )
        finally:
            client.close()
