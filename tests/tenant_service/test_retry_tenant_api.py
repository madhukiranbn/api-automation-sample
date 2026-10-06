"""
Test cases for POST /api/tenants/{requestNumber}/retry.

KEY:     tenant|POST|/api/tenants/{requestnumber}/retry
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   3

Swagger contract:
  Method:   POST
  Path:     /api/tenants/{requestNumber}/retry
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  StartProvisioningRequest { owner: string, notes: string?, provAttempt: int? }
  Response: 200 TenantRequestResponse
            404 {message: string}

ORIGINAL BLOCK (2026-09-11):
  Requires Provisioning state which can only be reached via POST /provision
  (triggers GitHub Actions + real infra). H-case was transitively BLOCKED
  by infrastructure safety rule.

UNBLOCK STRATEGY (2026-09-15):
  The controller returns 404 when the service cannot find a record in the
  required Provisioning state. This is observable, real, contract-compliant
  behaviour that does NOT require the GitHub Actions pipeline.
  Strategy: create a Draft-state tenant, call retry Ã¢â€ â€™ assert 404.

Developer xUnit: RetryProvisioning_WhenFound_ReturnsOk Ã¢â€ â€™ still infra-blocked for 200.
                 This test covers the observable state-error path (Draft Ã¢â€ â€™ 404).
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


class TestRetryTenantAPI:
    """
    Tests for POST /api/tenants/{requestNumber}/retry.
    KEY: tenant|POST|/api/tenants/{requestnumber}/retry

    H-case (200) requires Provisioning state Ã¢â‚¬â€ not reachable without GitHub Actions.
    Observable state-error path (Draft Ã¢â€ â€™ 404) is fully testable and COVERED.
    N and A cases COVERED.
    """

    # ------------------------------------------------------------------
    # N (state-error) Ã¢â‚¬â€ Draft tenant cannot be retried Ã¢â€ â€™ 404
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.negative
    def test_retry_tenant_wrong_state_returns_404(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        N (state-error): POST retry on Draft-state tenant returns 404.

        Original skip reason: BLOCKED (2026-09-11) Ã¢â‚¬â€ requires Provisioning state
        which can only be reached via POST /provision (GitHub Actions + real infra).
        Unblocked 2026-09-15 by testing the observable state-error path:
        a Draft tenant cannot be retried; the service returns NOT_FOUND
        (wrong lifecycle state) and the controller returns 404.

        Developer xUnit: RetryProvisioning_WhenFound_ReturnsOk Ã¢â€ â€™ still infra-blocked.
        This test covers the observable N-case (wrong state Ã¢â€ â€™ 404).
        """
        _, request_number = created_tenant
        url = f"/api/tenants/{request_number}/retry"
        payload = TenantsBatch3TestData.get_provision_payload()
        response = tenant_client.post(url, json=payload)

        assert response.status_code == TenantsBatch3TestData.STATUS_NOT_FOUND, (
            f"Expected 404 for retry on Draft-state tenant, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # N -- Non-existent requestNumber (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_retry_tenant_nonexistent_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """N: POST retry with non-existent requestNumber returns 404."""
        url = f"/api/tenants/{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/retry"
        payload = TenantsBatch3TestData.get_provision_payload()
        response = tenant_client.post(url, json=payload)

        assert response.status_code == TenantsBatch3TestData.STATUS_NOT_FOUND, (
            f"Expected 404, got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing token (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    def test_retry_tenant_without_token_returns_401(self) -> None:
        """A: POST retry without Bearer token returns 401."""
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/retry"
            payload = TenantsBatch3TestData.get_provision_payload()
            response = client.post(url, json=payload)
            assert response.status_code == TenantsBatch3TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401, got {response.status_code}."
            )
        finally:
            client.close()
