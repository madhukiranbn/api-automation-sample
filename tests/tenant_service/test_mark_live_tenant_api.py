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
  NOTE: mark-live returns 400 (not 404) on state error — confirmed from
  TenantsController.cs: if (!r.Success) return BadRequest({ message = r.Message })
  Strategy: create a Draft-state tenant, call mark-live -> assert 400.

H-CASE UNBLOCKED (2026-10-09):
  mark-ready now validated in QA: Draft -> mark-ready -> 200 / Ready (no Provisioning required).
  Therefore Ready state is achievable without external provisioning infrastructure.
  H-case lifecycle: POST /api/tenants -> POST .../mark-ready -> POST .../mark-live -> 200.
  ready_tenant fixture establishes this prerequisite safely.

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  MarkLive_WhenFound_ReturnsOk | H | Ready state | 200 -> COVERED (2026-10-09)
  MarkLive_WhenNotFound_ReturnsNotFound | N | wrong state | 400 -> COVERED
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

    # Teardown - best-effort cleanup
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


@pytest.fixture(scope="function")
def ready_tenant(tenant_client: APIClient) -> Generator[str, None, None]:
    """
    Create an automation-owned tenant and transition it to Ready state.

    Lifecycle: POST /api/tenants -> POST .../mark-ready -> yield request_number.

    H-CASE UNBLOCKED (2026-10-09): mark-ready now validated (Draft->Ready=200)
    without requiring Provisioning or external infrastructure.

    Teardown: mark-failed is the only safe reverse from Ready that does not
    require external infrastructure. Falls back to cancel if mark-failed fails.

    NOTE: POST /api/tenants returns the request number in the top-level 'id'
    field (e.g. REQ-2026-...). This is NOT the persisted tenant GUID.
    """
    payload = TenantsBatch3TestData.get_create_payload()
    create_response = tenant_client.post("/api/tenants", json=payload)
    assert create_response.status_code == TenantsTestData.STATUS_CREATED, (
        f"ready_tenant setup failed: POST /api/tenants returned "
        f"{create_response.status_code}. Response: {create_response.text[:300]}"
    )
    data = create_response.json()
    request_number = (
        data.get("requestNumber")
        or data.get("data", {}).get("requestNumber")
        or data.get("id")
    )
    assert request_number, (
        f"ready_tenant setup failed: no request number in POST /api/tenants response: {data}"
    )
    assert str(request_number).startswith("REQ-"), (
        f"ready_tenant setup failed: expected request number but got {request_number!r}"
    )

    # Transition to Ready
    ready_response = tenant_client.post(f"/api/tenants/{request_number}/mark-ready")
    assert ready_response.status_code == TenantsTestData.STATUS_OK, (
        f"ready_tenant setup failed: POST .../mark-ready returned "
        f"{ready_response.status_code}. Response: {ready_response.text[:300]}"
    )

    yield str(request_number)

    # Teardown - best-effort: mark-failed then cancel
    try:
        tenant_client.post(
            f"/api/tenants/{request_number}/mark-failed",
            json=TenantsBatch3TestData.get_mark_failed_payload(),
        )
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

    H-case (200): UNBLOCKED (2026-10-09) via Draft->mark-ready->mark-live lifecycle.
    Ready state is now achievable without external provisioning infrastructure.

    N-case: Draft-state tenant returns 400 (wrong state).
    NOTE: mark-live controller returns BadRequest (400) on failure, unlike other
    lifecycle endpoints that return NotFound (404).
    Confirmed from TenantsController.cs line 177-186.
    N and A cases COVERED.
    """

    # ------------------------------------------------------------------
    # H -- Happy path: Ready tenant can be marked Live
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_mark_live_tenant_returns_200(
        self,
        tenant_client: APIClient,
        ready_tenant: str,
    ) -> None:
        """
        H: POST mark-live on a Ready-state tenant returns 200.

        Lifecycle: POST /api/tenants -> POST .../mark-ready -> POST .../mark-live.
        H-CASE UNBLOCKED (2026-10-09): mark-ready now validated (Draft->Ready=200)
        without requiring Provisioning or external infrastructure.

        Developer xUnit: MarkLive_WhenFound_ReturnsOk -> COVERED.
        """
        request_number = ready_tenant
        url = f"/api/tenants/{request_number}/mark-live"
        response = tenant_client.post(url)

        assert response.status_code == TenantsBatch3TestData.STATUS_OK, (
            f"Expected 200 for mark-live on Ready-state tenant, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # S -- Schema / contract assertion
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_mark_live_tenant_response_contains_lifecycle_fields(
        self,
        tenant_client: APIClient,
        ready_tenant: str,
    ) -> None:
        """
        S: POST mark-live 200 response contains id and status fields.

        SWAGGER_GAP SG-023: Swagger documents TenantRequestResponse for 200
        but provides no schema. Response shape from backend DTO evidence:
        { id: string, status: string, ... }
        LIFECYCLE_RESPONSE_FIELDS = ["id", "status"] from TenantsBatch3TestData.
        """
        request_number = ready_tenant
        url = f"/api/tenants/{request_number}/mark-live"
        response = tenant_client.post(url)

        assert response.status_code == TenantsBatch3TestData.STATUS_OK, (
            f"Expected 200 for mark-live on Ready-state tenant, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

        data = response.json()
        for field in TenantsBatch3TestData.LIFECYCLE_RESPONSE_FIELDS:
            assert field in data, (
                f"SWAGGER_GAP SG-023: Expected field '{field}' in mark-live 200 response. "
                f"Response keys: {list(data.keys())}"
            )

        actual_status = data.get("status")
        assert actual_status == "Live", (
            f"Expected status='Live' after mark-live, got '{actual_status}'. "
            f"Response: {data}"
        )

    # ------------------------------------------------------------------
    # N (state-error) - Draft tenant cannot be marked live -> 400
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
