"""
Test cases for POST /api/tenants/{requestNumber}/mark-failed.

KEY:     tenant|POST|/api/tenants/{requestnumber}/mark-failed
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   3

Swagger contract:
  Method:   POST
  Path:     /api/tenants/{requestNumber}/mark-failed
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  MarkFailedRequest {
              reason: string,
              additionalReason: string?,
              notes: string?,
              failedStage: string?
            }
  Response: 200 TenantRequestResponse
            404 {message: string}

Backend reconciliation (2026-09-16):
  Latest Development backend does not restrict mark-failed to Provisioning state.

  MarkFailedByRequestNumberAsync:
    - Gets the tenant by requestNumber.
    - Returns NOT_FOUND when the request does not exist.
    - Resolves the Failed status.
    - Transitions the existing request to Failed.
    - Stores failure-related information from the request.
    - Returns 200 with the updated TenantRequestResponse.

QA validation:
  An automation-created Draft tenant was successfully transitioned:
    Draft -> mark-failed -> 200 / Failed

Developer xUnit:
  MarkFailed_WhenFound_ReturnsOk
  MarkFailed_WhenNotFound_ReturnsNotFound

Previous assumption that mark-failed required Provisioning state was incorrect
and has been removed after reconciliation with the latest backend code and
observed QA behaviour.
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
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
def created_tenant(tenant_client: APIClient) -> Generator[str, None, None]:
    """
    Create an automation-owned Draft-state tenant and yield request_number.

    POST /api/tenants currently returns the request number in the top-level
    'id' field (for example, REQ-2026-123). That value must not be treated
    as the tenant GUID.

    No unsafe teardown is attempted here because mark-failed transitions the
    request to Failed, and Cancel is not supported from Failed. GUID-based
    DELETE must not be called with the request number.
    """
    payload = TenantsBatch3TestData.get_create_payload()

    response = tenant_client.post("/api/tenants", json=payload)

    assert response.status_code == TenantsTestData.STATUS_CREATED, (
        f"Setup failed: POST /api/tenants returned {response.status_code}. "
        f"Response: {response.text[:300]}"
    )

    data = response.json()

    request_number = (
        data.get("requestNumber")
        or data.get("data", {}).get("requestNumber")
        or data.get("id")
    )

    assert request_number, (
        f"Setup failed: no request number in POST /api/tenants response: {data}"
    )

    assert str(request_number).startswith("REQ-"), (
        f"Setup failed: expected request number but got {request_number!r}. "
        f"Response: {data}"
    )

    yield str(request_number)


# ======================================================================
# Test class
# ======================================================================


class TestMarkFailedTenantAPI:
    """
    Tests for POST /api/tenants/{requestNumber}/mark-failed.

    KEY: tenant|POST|/api/tenants/{requestnumber}/mark-failed

    H: Existing Draft tenant -> 200 / Failed
    S: Response contains id and status="Failed" fields
    N: Non-existent requestNumber -> 404
    A: Missing Bearer token -> 401
    """

    # ------------------------------------------------------------------
    # H -- Existing Draft tenant can be marked Failed
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    def test_mark_failed_tenant_returns_200_and_failed_status(
        self,
        tenant_client: APIClient,
        created_tenant: str,
    ) -> None:
        """
        H: POST mark-failed for an existing Draft tenant returns 200 and
        transitions the tenant to Failed.

        Latest backend implementation does not require Provisioning as the
        source state for MarkFailedByRequestNumberAsync.
        """
        request_number = created_tenant
        url = f"/api/tenants/{request_number}/mark-failed"
        payload = TenantsBatch3TestData.get_mark_failed_payload()

        response = tenant_client.post(url, json=payload)

        assert response.status_code == TenantsTestData.STATUS_OK, (
            f"Expected 200 for mark-failed on existing Draft tenant, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

        data = response.json()

        actual_status = (
            data.get("status")
            or data.get("data", {}).get("status")
        )

        assert actual_status == "Failed", (
            f"Expected tenant status 'Failed' after mark-failed, "
            f"got {actual_status!r}. Response: {data}"
        )

    # ------------------------------------------------------------------
    # S -- Schema / contract assertion
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_mark_failed_tenant_response_contains_lifecycle_fields(
        self,
        tenant_client: APIClient,
        created_tenant: str,
    ) -> None:
        """
        S: POST mark-failed 200 response contains id and status fields.

        SWAGGER_GAP SG-022: Swagger documents TenantRequestResponse for 200
        but provides no schema. Response shape from backend DTO evidence:
        { id: string, status: string, ... }
        LIFECYCLE_RESPONSE_FIELDS = ["id", "status"] from TenantsBatch3TestData.
        Asserts status="Failed" to verify the lifecycle transition is reflected
        in the response.
        """
        request_number = created_tenant
        url = f"/api/tenants/{request_number}/mark-failed"
        payload = TenantsBatch3TestData.get_mark_failed_payload()
        response = tenant_client.post(url, json=payload)

        assert response.status_code == TenantsTestData.STATUS_OK, (
            f"Expected 200 for mark-failed on existing Draft tenant, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

        data = response.json()
        for field in TenantsBatch3TestData.LIFECYCLE_RESPONSE_FIELDS:
            assert field in data, (
                f"SWAGGER_GAP SG-022: Expected field '{field}' in mark-failed 200 response. "
                f"Response keys: {list(data.keys())}"
            )

        actual_status = data.get("status") or data.get("data", {}).get("status")
        assert actual_status == "Failed", (
            f"Expected status='Failed' after mark-failed, got '{actual_status}'. "
            f"Response: {data}"
        )

    # ------------------------------------------------------------------
    # N -- Non-existent requestNumber
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_mark_failed_tenant_nonexistent_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """N: POST mark-failed with non-existent requestNumber returns 404."""
        url = (
            f"/api/tenants/"
            f"{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/mark-failed"
        )
        payload = TenantsBatch3TestData.get_mark_failed_payload()

        response = tenant_client.post(url, json=payload)

        assert response.status_code == TenantsBatch3TestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existent requestNumber, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Missing Bearer token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    def test_mark_failed_tenant_without_token_returns_401(self) -> None:
        """A: POST mark-failed without Bearer token returns 401."""
        client = APIClient(base_url=config.base_url_tenant_qa)

        try:
            url = (
                f"/api/tenants/"
                f"{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/mark-failed"
            )
            payload = TenantsBatch3TestData.get_mark_failed_payload()

            response = client.post(url, json=payload)

            assert response.status_code == TenantsBatch3TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 without Bearer token, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()