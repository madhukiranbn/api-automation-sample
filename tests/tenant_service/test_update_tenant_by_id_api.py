"""
Test cases for PUT /api/tenants/{id}.

KEY:     tenant|PUT|/api/tenants/{id}
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   2

Swagger contract:
  Method:   PUT
  Path:     /api/tenants/{id}  (id is a GUID - controller uses {id:guid})
  Auth:     Bearer
  Params:   id (path, required, guid)
  Request:  UpdateTenantOnboardingRequest (all fields optional)
  Response: 200 ApiResponse<TenantOnboardingResponse>
            400 ApiResponse
            404 ApiResponse

CONTRACT_DRIFT / BACKEND_DEFECT CD-002 (2026-09-11):
  PUT /api/tenants/{guid} returns 404 for GUIDs of records created by the automation user.
  Root cause: UpdateAsync(_claims.TenantId, id, ...) filters by TenantId from the JWT claim.
  The automation user's TenantId claim does not match the persisted record's TenantId.

  Evidence:
    - POST /api/tenants -> 201 Created, Location: /api/tenants/{guid}
    - PUT /api/tenants/{guid} -> 404 (same TenantId scoping issue as GET/DELETE)
    - PUT /api/tenants/{requestNumber} -> 200 OK (no TenantId filter)

  Impact: H, S cases for PUT by GUID are XFAIL pending backend fix.
  N-case (non-existent GUID returns 404) and A-case (401 without token) remain COVERED.

UNBLOCK STRATEGY (2026-09-15):
  H-case: xfail(strict=False) Ã¢â‚¬â€ creates real tenant, calls PUT /{guid}, asserts 200.
  V-case (400 validation): ModelState fires BEFORE UpdateAsync, so 400 is reachable
  even while CD-002 exists, provided UpdateTenantOnboardingRequest has [Required] fields.
  If no required fields exist the 400 path is also xfail.

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  UpdateRequest_WhenFound_ReturnsOk           | H | valid GUID | 200 -> XFAIL (CD-002)
  UpdateRequest_WhenNotFound_ReturnsNotFound   | N | missing GUID | 404 -> COVERED
  UpdateRequest_WhenValidationError_ReturnsBadRequest | V | validation | 400 -> COVERED/XFAIL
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
# CD-002 xfail reason
# ======================================================================
_CD002_REASON = (
    "DEFECT-001 / CD-002 (Jira pending) (2026-09-11): PUT /api/tenants/{guid} returns 404 for automation-created "
    "records. Backend UpdateAsync filters by _claims.TenantId which does not match the "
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
      PUT /api/tenants/{requestNumber} works (no TenantId filter).
      PUT /api/tenants/{guid} returns 404 (TenantId mismatch — CD-002).
      Using the Location header GUID correctly targets the GUID route and
      exposes the CD-002 defect in H/V tests.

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


class TestUpdateTenantByIdAPI:
    """
    Tests for PUT /api/tenants/{id}.

    KEY: tenant|PUT|/api/tenants/{id}

    Updates an existing onboarding request by GUID.
    CONTRACT_DRIFT CD-002: H/S cases are XFAIL (run but expected to fail
    until the backend TenantId scoping bug is fixed).
    N and A cases are COVERED and PASSING.
    """

    # ------------------------------------------------------------------
    # H -- Happy path (XFAIL - CD-002)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.xfail(reason=_CD002_REASON, strict=False)
    def test_update_tenant_by_id_returns_200(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        H: PUT /api/tenants/{id} with valid GUID returns 200.

        xfail(strict=False): Backend returns 404 (CD-002 — TenantId mismatch).
        AUTOMATION_DEFECT FIX (2026-10-09): fixture now uses Location header GUID
        instead of echo payload 'id' (which was the requestNumber, not the GUID).
        With the correct GUID, this test correctly exposes the CD-002 defect.
        Will auto-promote to XPASS when UpdateAsync TenantId scoping is fixed.
        Developer xUnit: UpdateRequest_WhenFound_ReturnsOk -> XFAIL (CD-002).
        """
        guid, _ = created_tenant
        payload = TenantsBatch2TestData.get_update_payload()
        response = tenant_client.put(f"/api/tenants/{guid}", json=payload)

        assert response.status_code == TenantsTestData.STATUS_OK, (
            f"Expected 200 for PUT /api/tenants/{guid}, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # V -- Validation error path: PARTIAL (CD-002 blocks service-level path)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.xfail(reason=_CD002_REASON, strict=False)
    def test_update_tenant_by_id_validation_error_returns_400(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        V (PARTIAL): PUT /api/tenants/{id} Ã¢â‚¬â€ validation error path.

        INTENDED CONTRACT (Swagger + xUnit):
          Swagger documents 400 for validation error.
          xUnit UpdateRequest_WhenValidationError_ReturnsBadRequest confirms:
          when UpdateAsync returns VALIDATION_ERROR, controller returns BadRequest (400).
          This is a SERVICE-LEVEL validation (not ModelState).

        WHY xfail:
          UpdateTenantOnboardingRequest has NO [Required] fields Ã¢â‚¬â€ confirmed from
          xUnit: UpdateRequest_WhenFound_ReturnsOk passes an empty
          UpdateTenantOnboardingRequest(). An empty body {} passes ModelState and
          reaches UpdateAsync. However, CD-002 causes UpdateAsync to return 404
          (NOT_FOUND) because _claims.TenantId does not match the record's TenantId.
          The service-level VALIDATION_ERROR path (which would return 400) is
          unreachable in QA until CD-002 is fixed.

        ACTUAL QA RESULT: 404 (CD-002 Ã¢â‚¬â€ UpdateAsync TenantId scoping prevents
          the service from finding the record, so VALIDATION_ERROR is never reached).

        RULE APPLIED: The intended contract (400) is preserved as the assertion.
          The xfail fires when QA returns 404 (CD-002 evidence). This test will
          auto-promote to XPASS when CD-002 is fixed AND a service-level
          validation-triggering payload is identified. Until then: PARTIAL.

        CLASSIFICATION: PARTIAL Ã¢â‚¬â€ CD-002 blocks both the 200 H-case and the 400
          V-case. The 400 path requires CD-002 to be fixed first, then a payload
          that triggers service-level VALIDATION_ERROR must be identified.
        Developer xUnit: UpdateRequest_WhenValidationError_ReturnsBadRequest
          -> PARTIAL (CD-002).
        """
        guid, _ = created_tenant
        # Empty payload: passes ModelState (no [Required] fields), reaches
        # UpdateAsync, which returns 404 (CD-002) instead of VALIDATION_ERROR.
        # Asserting the intended contract (400). xfail fires on actual 404.
        response = tenant_client.put(f"/api/tenants/{guid}", json={})

        assert response.status_code == TenantsTestData.STATUS_BAD_REQUEST, (
            f"Expected 400 (intended Swagger/xUnit contract: validation error) "
            f"for PUT /api/tenants/{guid}. "
            f"Actual QA returns 404 due to CD-002 (UpdateAsync TenantId scoping). "
            f"Got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # N -- Not found (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    def test_update_tenant_by_id_nonexistent_guid_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: PUT /api/tenants/{id} with non-existent GUID returns 404.

        Developer xUnit: UpdateRequest_WhenNotFound_ReturnsNotFound -> COVERED.
        NOT affected by CD-002 (non-existent GUID always returns 404).
        """
        url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_GUID}"
        payload = TenantsBatch2TestData.get_update_payload()
        response = tenant_client.put(url, json=payload)

        assert response.status_code == TenantsBatch2TestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existent GUID, got {response.status_code}. "
            f"Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing token (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    def test_update_tenant_by_id_without_token_returns_401(self) -> None:
        """
        A: PUT /api/tenants/{id} without Bearer token returns 401.

        NOT affected by CD-002 (auth check happens before TenantId filter).
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_GUID}"
            payload = TenantsBatch2TestData.get_update_payload()
            response = client.put(url, json=payload)

            assert response.status_code == TenantsBatch2TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated PUT /api/tenants/{{id}}, "
                f"got {response.status_code}."
            )
        finally:
            client.close()
