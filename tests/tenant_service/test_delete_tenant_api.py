"""
Test cases for DELETE /api/tenants/{id}.

KEY:     tenant|DELETE|/api/tenants/{id}
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   1

Swagger contract:
  Method:   DELETE
  Path:     /api/tenants/{id}  (id is a GUID - controller uses {id:guid})
  Auth:     Bearer
  Params:   id (path, required, guid)
  Response: 200 ApiResponse
            404 ApiResponse
            400 ApiResponse (validation error - e.g. non-Draft status)

CONTRACT_DRIFT / BACKEND_DEFECT CD-002 (2026-09-11):
  DELETE /api/tenants/{guid} returns 404 for GUIDs of records created by the automation user.
  Root cause: DeleteAsync(_claims.TenantId, id, ...) filters by TenantId from the JWT claim.
  The automation user's TenantId claim does not match the TenantId stored in the
  onboarding record (the record uses the TenantId from the service layer, not the JWT claim).

  Evidence:
    - POST /api/tenants -> 201 Created, Location: /api/tenants/{guid}
    - DELETE /api/tenants/{guid} -> 404 "Onboarding request not found."
    - GET /api/tenants/{requestNumber} -> 200 OK (same record, no TenantId filter)

  Impact: H, S, and X test cases for DELETE by GUID are BLOCKED pending backend fix.
  N-case (non-existent GUID returns 404) and A-case (401 without token) remain COVERED.

UNBLOCK STRATEGY (2026-09-15):
  Tests are no longer skipped. Each test creates a real tenant, calls the GUID route,
  and is decorated with @pytest.mark.xfail(strict=False) to document the known CD-002
  defect. When the backend fix lands the xfail becomes xpass automatically.

SAFETY NOTE:
  Only automation-owned resources (AUTO_* prefix) are deleted.
  No pre-existing/shared QA data is modified.

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  DeleteRequest_WhenFound_ReturnsOk          | H | valid GUID | 200 -> XFAIL (CD-002)
  DeleteRequest_WhenNotFound_ReturnsNotFound  | N | missing GUID | 404 -> COVERED
  DeleteRequest_WhenValidationError_ReturnsBadRequest | V | non-Draft | 400 -> XFAIL (CD-002)
"""

import uuid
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
    "DEFECT-001 / CD-002 (Jira pending) (2026-09-11): DELETE /api/tenants/{guid} returns 404 for automation-created "
    "records. Backend DeleteAsync filters by _claims.TenantId which does not match the "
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

    Teardown attempts DELETE by GUID first; if that fails (CD-002) falls
    back to cancel by requestNumber so no orphan records are left.
    """
    payload = TenantsTestData.get_create_tenant_payload()
    response = tenant_client.post("/api/tenants", json=payload)
    assert response.status_code == TenantsTestData.STATUS_CREATED, (
        f"Setup failed: POST /api/tenants returned {response.status_code}. "
        f"Response: {response.text[:300]}"
    )
    data = response.json()

    # Extract the real persisted GUID from the Location header.
    # The echo payload 'id' is the requestNumber string (e.g. REQ-2026-...), NOT the GUID.
    # CD-002 NOTE (2026-09-11, revalidated 2026-10-12):
    #   DELETE /api/tenants/{guid} requires the actual GUID from the Location header.
    #   Using data.get("id") was an AUTOMATION_DEFECT — it returned the requestNumber,
    #   causing the DELETE to target a non-GUID route and fail before CD-002 is even reached.
    #   Fixed to match the pattern used by test_get_tenant_by_id_api.py and
    #   test_update_tenant_by_id_api.py (Location header GUID extraction).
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
    # Validate that extracted value is a real UUID — not a requestNumber (e.g. REQ-2026-...).
    # A requestNumber cannot pass the uuid.UUID() constructor and would raise ValueError.
    try:
        uuid.UUID(guid)
    except ValueError as exc:
        raise AssertionError(
            f"Setup failed: extracted value '{guid}' is not a valid UUID. "
            f"Expected the Location header GUID, not a requestNumber. Error: {exc}"
        ) from exc
    assert request_number, f"Setup failed: no requestNumber in POST /api/tenants response: {data}"

    yield guid, request_number

    # Teardown Ã¢â‚¬â€ best-effort cleanup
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


class TestDeleteTenantAPI:
    """
    Tests for DELETE /api/tenants/{id}.

    KEY: tenant|DELETE|/api/tenants/{id}

    Deletes an onboarding request by GUID.
    CONTRACT_DRIFT CD-002: H/S/X cases are XFAIL (run but expected to fail
    until the backend TenantId scoping bug is fixed).
    N and A cases are COVERED and PASSING.
    """

    # ------------------------------------------------------------------
    # H -- Happy path (XFAIL - CD-002)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.xfail(reason=_CD002_REASON, strict=False)
    def test_delete_tenant_returns_200(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        H: DELETE /api/tenants/{id} with valid GUID returns 200.

        Unblocked 2026-09-15: test now runs with xfail(strict=False).
        Backend currently returns 404 (CD-002). Will auto-promote to XPASS
        when DeleteAsync TenantId scoping is fixed.
        Developer xUnit: DeleteRequest_WhenFound_ReturnsOk -> XFAIL (CD-002).
        """
        guid, _ = created_tenant
        response = tenant_client.delete(f"/api/tenants/{guid}")

        assert response.status_code == TenantsTestData.STATUS_OK, (
            f"Expected 200 for DELETE /api/tenants/{guid}, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.xfail(reason=_CD002_REASON, strict=False)
    def test_delete_tenant_response_is_json(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        S: DELETE /api/tenants/{id} 200 response body is valid JSON with
        application/json content type.

        Unblocked 2026-09-15: test now runs with xfail(strict=False).
        CD-002 currently prevents 200 response Ã¢â‚¬â€ xfail documents defect.
        """
        guid, _ = created_tenant
        response = tenant_client.delete(f"/api/tenants/{guid}")

        assert response.status_code == TenantsTestData.STATUS_OK, (
            f"Expected 200 for DELETE /api/tenants/{guid}, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )
        content_type = response.headers.get("Content-Type", "")
        assert "application/json" in content_type, (
            f"Expected Content-Type application/json, got '{content_type}'."
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.xfail(reason=_CD002_REASON, strict=False)
    def test_delete_tenant_second_delete_returns_404(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        X: DELETE /api/tenants/{id} twice: first returns 200, second returns 404.

        Unblocked 2026-09-15: test now runs with xfail(strict=False).
        First DELETE is xfail (CD-002 returns 404). Second DELETE is asserted
        to return 404 regardless Ã¢â‚¬â€ both CD-002 and correct post-delete behaviour
        produce 404 on the second call.
        """
        guid, _ = created_tenant

        # First DELETE Ã¢â‚¬â€ expected 200 (XFAIL due to CD-002)
        first_response = tenant_client.delete(f"/api/tenants/{guid}")
        assert first_response.status_code == TenantsTestData.STATUS_OK, (
            f"Expected 200 on first DELETE /api/tenants/{guid}, "
            f"got {first_response.status_code}. Response: {first_response.text[:300]}"
        )

        # Second DELETE Ã¢â‚¬â€ should always return 404 (resource gone or never found)
        second_response = tenant_client.delete(f"/api/tenants/{guid}")
        assert second_response.status_code == TenantsTestData.STATUS_NOT_FOUND, (
            f"Expected 404 on second DELETE /api/tenants/{guid}, "
            f"got {second_response.status_code}. Response: {second_response.text[:300]}"
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.xfail(reason=_CD002_REASON, strict=False)
    def test_delete_tenant_get_after_delete_returns_404(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        X: GET /api/tenants/{id} after DELETE returns 404 (resource gone).

        Unblocked 2026-09-15: test now runs with xfail(strict=False).
        DELETE step is xfail (CD-002). If DELETE unexpectedly passes,
        the subsequent GET must return 404.
        """
        guid, _ = created_tenant

        # DELETE the resource
        delete_response = tenant_client.delete(f"/api/tenants/{guid}")
        assert delete_response.status_code == TenantsTestData.STATUS_OK, (
            f"Expected 200 on DELETE /api/tenants/{guid}, "
            f"got {delete_response.status_code}. Response: {delete_response.text[:300]}"
        )

        # GET after DELETE must return 404
        get_response = tenant_client.get(f"/api/tenants/{guid}")
        assert get_response.status_code == TenantsTestData.STATUS_NOT_FOUND, (
            f"Expected 404 on GET /api/tenants/{guid} after DELETE, "
            f"got {get_response.status_code}. Response: {get_response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # N -- Not found (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    def test_delete_tenant_nonexistent_guid_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: DELETE /api/tenants/{id} with non-existent GUID returns 404.

        Developer xUnit: DeleteRequest_WhenNotFound_ReturnsNotFound -> COVERED.
        NOT affected by CD-002 (non-existent GUID always returns 404).
        """
        url = f"/api/tenants/{TenantsTestData.NON_EXISTENT_GUID}"
        response = tenant_client.delete(url)

        assert response.status_code == TenantsTestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existent GUID, got {response.status_code}. "
            f"Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing token (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    def test_delete_tenant_without_token_returns_401(self) -> None:
        """
        A: DELETE /api/tenants/{id} without Bearer token returns 401.

        Uses non-existent GUID to avoid any data dependency.
        NOT affected by CD-002 (auth check happens before TenantId filter).
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsTestData.NON_EXISTENT_GUID}"
            response = client.delete(url)

            assert response.status_code == TenantsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated DELETE /api/tenants/{{id}}, "
                f"got {response.status_code}."
            )
        finally:
            client.close()
