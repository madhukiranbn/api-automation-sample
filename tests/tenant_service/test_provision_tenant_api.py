"""
Test cases for POST /api/tenants/{requestNumber}/provision.

KEY:     tenant|POST|/api/tenants/{requestnumber}/provision
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   3

Swagger contract:
  Method:   POST
  Path:     /api/tenants/{requestNumber}/provision
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  StartProvisioningRequest { owner: string, notes: string?, provAttempt: int? }
  Response: 200 TenantRequestResponse
            404 {message: string}

ORIGINAL BLOCK (2026-09-11):
  POST /provision triggers the GitHub Actions tenant-provisioning workflow and
  provisions real infrastructure (Terraform, databases, tenant users).
  Cannot safely execute without confirmed isolated environment and proven
  cleanup capability. H-case is BLOCKED by infrastructure safety rule.

UNBLOCK STRATEGY (2026-09-15):
  The controller returns 404 when the service cannot find/transition the record.
  A Draft-state tenant cannot be provisioned (wrong state); the service returns
  NOT_FOUND and the controller returns 404. This is observable, real,
  contract-compliant behaviour that does NOT trigger GitHub Actions.
  Strategy: create a Draft-state tenant, call provision → assert 404.

  SAFETY: This test does NOT trigger GitHub Actions or real infrastructure.
  The Draft-state tenant is rejected by the service before any workflow is started.

Developer xUnit: StartProvisioning_WhenFound_ReturnsOk → still infra-blocked for 200.
                 This test covers the observable state-error path (Draft → 404).

# TODO(AI): Backend commit f7b562a9 (2026-12-10) restored the private field
# declarations _autoProvisioningService and _claims in AutoProvisioningController
# (POST /api/tenant-onboarding/requests/{requestNumber}/auto-provision) — they
# were previously commented out (486a284f) and are now uncommented/active again.
# This is an internal C# refactoring only — the public HTTP contract
# (routes, status codes, request/response DTOs, error codes) is UNCHANGED.
# No test changes are required for this diff. This file covers a DIFFERENT
# controller (POST /api/tenants/{requestNumber}/provision via TenantsController).
# A dedicated test file for AutoProvisioningController does not yet exist in
# this suite; if one is created in future, reconcile against this commit.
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
    request_number = (
        data.get("requestNumber")
        or data.get("data", {}).get("requestNumber")
        or data.get("id")
    )
    assert guid, f"Setup failed: no 'id' in POST /api/tenants response: {data}"
    assert (
        request_number
    ), f"Setup failed: no 'requestNumber' in POST /api/tenants response: {data}"

    yield guid, request_number

    # Teardown — best-effort cleanup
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


class TestProvisionTenantAPI:
    """
    Tests for POST /api/tenants/{requestNumber}/provision.
    KEY: tenant|POST|/api/tenants/{requestnumber}/provision

    H-case (200) triggers GitHub Actions + real infra — not automatable without
    isolated environment and proven cleanup capability.
    Observable state-error path (Draft → 404) is fully testable and COVERED.
    N and A cases COVERED.
    """

    # ------------------------------------------------------------------
    # N (state-error) — Draft tenant cannot be provisioned → 404
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.negative
    def test_provision_tenant_draft_state_returns_404(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        N (state-error): POST provision on Draft-state tenant returns 404.

        Original skip reason: BLOCKED (2026-09-11) — POST /provision triggers
        GitHub Actions + real infrastructure. Cannot execute without isolated env.
        Unblocked 2026-09-15 by testing the observable state-error path:
        a Draft tenant cannot be provisioned; the service returns NOT_FOUND
        (wrong lifecycle state) and the controller returns 404.

        SAFETY: This test does NOT trigger GitHub Actions or real infrastructure.
        The Draft-state tenant is rejected before any workflow is started.

        Developer xUnit: StartProvisioning_WhenFound_ReturnsOk → still infra-blocked.
        See rulebook: 'Destructive and lifecycle safety for Tenant'.
        """
        _, request_number = created_tenant
        url = f"/api/tenants/{request_number}/provision"
        payload = TenantsBatch3TestData.get_provision_payload()
        response = tenant_client.post(url, json=payload)

        assert response.status_code == TenantsBatch3TestData.STATUS_NOT_FOUND, (
            f"Expected 404 for provision on Draft-state tenant, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # N -- Non-existent requestNumber (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_provision_tenant_nonexistent_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """N: POST provision with non-existent requestNumber returns 404."""
        url = f"/api/tenants/{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/provision"
        payload = TenantsBatch3TestData.get_provision_payload()
        response = tenant_client.post(url, json=payload)

        assert (
            response.status_code == TenantsBatch3TestData.STATUS_NOT_FOUND
        ), f"Expected 404, got {response.status_code}. Response: {response.text[:300]}"

    # ------------------------------------------------------------------
    # A -- Auth: missing token (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    def test_provision_tenant_without_token_returns_401(self) -> None:
        """A: POST provision without Bearer token returns 401."""
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/provision"
            payload = TenantsBatch3TestData.get_provision_payload()
            response = client.post(url, json=payload)
            assert (
                response.status_code == TenantsBatch3TestData.STATUS_UNAUTHORIZED
            ), f"Expected 401, got {response.status_code}."
        finally:
            client.close()
