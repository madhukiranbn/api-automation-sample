"""
Test cases for POST /api/tenants/{requestNumber}/mark-live.

KEY:     tenant|POST|/api/tenants/{requestnumber}/mark-live
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   3

Swagger contract:
  Method:   POST
  Path:     /api/tenants/{requestNumber}/mark-live
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  (no body)
  Response: 200 TenantRequestResponse
            400 {message: string}
            404 {message: string}

ORIGINAL BLOCK (2026-09-11):
  Requires Ready state which requires Provisioning state which can only be
  reached via POST /provision (GitHub Actions + real infra). H-case was
  transitively BLOCKED.

UNBLOCK STRATEGY (2026-09-15):
  The controller returns BadRequest (400) when the service cannot transition
  a record to Live state (wrong lifecycle state). This is observable, real,
  contract-compliant behaviour that does NOT require the GitHub Actions pipeline.
  NOTE: mark-live returns 400 (not 404) on state error Ã¢â‚¬â€ confirmed from
  TenantsController.cs: if (!r.Success) return BadRequest({ message: r.Message })
  Strategy: create a Draft-state tenant, call mark-live Ã¢â€ â€™ assert 400.

Developer xUnit: MarkLive_WhenFound_ReturnsOk | H | 200 -> infra-blocked (not automatable)
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
from test_data.tenant_service.tenants_batch2_test_data import TenantsBatch2TestData
from test_data.tenant_service.tenants_batch3_test_data import TenantsBatch3TestData
from test_data.tenant_service.tenants_test_data import TenantsTestData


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
    Create an automation-owned Draft-state tenant and yield (guid, request_number).

    Teardown cancels the tenant to avoid orphan records.
    """
    payload = TenantsBatch3TestData.get_create_payload()
    response = tenant_client.post("/api/tenants", json=payload)
    assert response.status_code == TenantsTestData.STATUS_CREATED, (
        f"Setup failed: POST /api/tenants returned {response.status_code}. "
        f"Response: {response.text[:300]}"
    )
    data = response.json()
    guid = data.get("id") or data.get("data", {}).get("id")
    request_number = data.get("requestNumber") or data.get("data", {}).get("requestNumber") or data.get("id")
    assert guid, f"Setup failed: no 'id' in POST /api/tenants response: {data}"
    assert request_number, f"Setup failed: no 'requestNumber' in POST /api/tenants response: {data}"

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


class TestMarkLiveTenantAPI:
    """
    Tests for POST /api/tenants/{requestNumber}/mark-live.
    KEY: tenant|POST|/api/tenants/{requestnumber}/mark-live

    H-case (200) requires Ready state via provision chain Ã¢â‚¬â€ not reachable without GitHub Actions.
    Observable state-error path (Draft Ã¢â€ â€™ 400) is fully testable and COVERED.
    NOTE: mark-live controller returns BadRequest (400) on failure, unlike other lifecycle
    endpoints that return NotFound (404). Confirmed from TenantsController.cs line 177-186.
    N and A cases COVERED.
    """

    # ------------------------------------------------------------------
    # N (state-error) Ã¢â‚¬â€ Draft tenant cannot be marked live Ã¢â€ â€™ 400
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.negative
    def test_mark_live_tenant_wrong_state_returns_400(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        N (state-error): POST mark-live on Draft-state tenant returns 400.

        Original skip reason: BLOCKED (2026-09-11) Ã¢â‚¬â€ requires GitHub Actions + real infra.
        Unblocked 2026-09-15 by testing the observable state-error path:
        a Draft tenant cannot be marked live; the service returns an error
        and the controller returns BadRequest (400).

        IMPORTANT: mark-live returns 400 (not 404) on state error.
        Confirmed from TenantsController.cs:
          if (!r.Success) return BadRequest(new { message = r.Message });

        Developer xUnit: MarkLive_WhenFound_ReturnsOk Ã¢â€ â€™ still infra-blocked for 200.
        This test covers the observable N-case (wrong state Ã¢â€ â€™ 400).
        """
        _, request_number = created_tenant
        url = f"/api/tenants/{request_number}/mark-live"
        response = tenant_client.post(url)

        assert response.status_code == TenantsBatch3TestData.STATUS_BAD_REQUEST, (
            f"Expected 400 for mark-live on Draft-state tenant, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # N -- Non-existent requestNumber (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_mark_live_tenant_nonexistent_returns_400(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: POST mark-live with non-existent requestNumber returns 400.

        mark-live controller always returns BadRequest on service failure.
        """
        url = f"/api/tenants/{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/mark-live"
        response = tenant_client.post(url)

        assert response.status_code == TenantsBatch3TestData.STATUS_BAD_REQUEST, (
            f"Expected 400, got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing token (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    def test_mark_live_tenant_without_token_returns_401(self) -> None:
        """A: POST mark-live without Bearer token returns 401."""
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/mark-live"
            response = client.post(url)
            assert response.status_code == TenantsBatch3TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401, got {response.status_code}."
            )
        finally:
            client.close()
