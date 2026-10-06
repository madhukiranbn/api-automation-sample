"""
Test cases for POST /api/tenants/{requestNumber}/verify-customer-login.

KEY:     tenant|POST|/api/tenants/{requestnumber}/verify-customer-login
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   3

Swagger contract:
  Method:   POST
  Path:     /api/tenants/{requestNumber}/verify-customer-login
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  VerifyCustomerLoginRequest { email: string, username: string, password: string, appIds: List<string>? }
  Response: 200 TenantRequestResponse
            400 {message: string}
            404 {message: string}

ORIGINAL BLOCK (2026-09-11):
  Doubly blocked:
  (1) Requires Ready state which requires Provisioning Ã¢â€ â€™ mark-ready (GitHub Actions + real infra).
  (2) Requires real customer credentials (email/username/password) provisioned during tenant
      setup Ã¢â‚¬â€ not available in automation.

UNBLOCK STRATEGY (2026-09-15):
  Two observable paths that do NOT require infrastructure:

  Path 1 Ã¢â‚¬â€ Controller validation (400):
    Controller validates required fields BEFORE calling the service.
    if (request is null || IsNullOrWhiteSpace(Email) || IsNullOrWhiteSpace(Username)
        || IsNullOrWhiteSpace(Password)) Ã¢â€ â€™ return BadRequest
    Sending empty/missing fields returns 400 at the controller level.
    This does NOT require Ready state or real credentials.

  Path 2 Ã¢â‚¬â€ State-error (400 or 404):
    Sending valid-looking credentials to a Draft-state tenant:
    the service rejects the call (wrong state / no credentials) Ã¢â€ â€™ 400 or 404.
    This does NOT require real credentials or infrastructure.

Developer xUnit: No xUnit test for this scenario.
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


class TestVerifyCustomerLoginAPI:
    """
    Tests for POST /api/tenants/{requestNumber}/verify-customer-login.
    KEY: tenant|POST|/api/tenants/{requestnumber}/verify-customer-login

    H-case (200) is doubly blocked: requires Ready state (infra) + real credentials.
    Observable paths without infrastructure:
      V-case: missing fields Ã¢â€ â€™ 400 (controller validation fires before service call).
      N-case: valid-looking credentials on Draft tenant Ã¢â€ â€™ 400 or 404 (state error).
    A-case COVERED.
    """

    # ------------------------------------------------------------------
    # V Ã¢â‚¬â€ Missing required fields returns 400 (controller-level validation)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.negative
    def test_verify_customer_login_missing_fields_returns_400(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        V: POST verify-customer-login with missing required fields returns 400.

        Controller validates Email, Username, Password are all non-empty BEFORE
        calling the service. This fires regardless of tenant state or infrastructure.
        Uses non-existent requestNumber to avoid any state dependency.

        Confirmed from TenantsController.cs:
          if (request is null || IsNullOrWhiteSpace(request.Email) ||
              IsNullOrWhiteSpace(request.Username) || IsNullOrWhiteSpace(request.Password))
              return BadRequest(new { message = "Email, username, and password are required." });
        """
        url = f"/api/tenants/{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/verify-customer-login"
        payload = TenantsBatch3TestData.get_verify_customer_login_missing_fields_payload()
        response = tenant_client.post(url, json=payload)

        assert response.status_code == TenantsBatch3TestData.STATUS_BAD_REQUEST, (
            f"Expected 400 for missing fields in verify-customer-login, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # N (state-error) Ã¢â‚¬â€ Draft tenant + valid-looking credentials Ã¢â€ â€™ 400 or 404
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_verify_customer_login_wrong_state_returns_400(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        N (state-error): POST verify-customer-login on Draft-state tenant returns 400.

        Original skip reason: BLOCKED (2026-09-11) Ã¢â‚¬â€ doubly blocked by infra + real credentials.
        Unblocked 2026-09-15 by testing the observable state-error path.

        AUDIT CORRECTION (2026-09-15):
        The original implementation used `in (400, 404)` which is a forbidden broad
        assertion. The correct deterministic result is established from the controller:

          TenantsController.cs (VerifyCustomerLogin action):
            if (!r.Success)
            {
                return r.ErrorCode == "NOT_FOUND"
                    ? NotFound(new { message = r.Message })
                    : BadRequest(new { message = r.Message });
            }

        A Draft-state tenant EXISTS in the database (it was just created). The service
        will find the record but reject it due to wrong lifecycle state / missing
        provisioned credentials. The service returns a non-NOT_FOUND error code.
        Therefore the controller returns BadRequest (400), NOT NotFound (404).

        404 is only returned when the record is genuinely not found (NOT_FOUND error code).
        For an existing Draft tenant, the controller path is deterministically 400.

        No xUnit developer test for this scenario.
        """
        _, request_number = created_tenant
        url = f"/api/tenants/{request_number}/verify-customer-login"
        payload = TenantsBatch3TestData.get_verify_customer_login_payload()
        response = tenant_client.post(url, json=payload)

        assert response.status_code == TenantsBatch3TestData.STATUS_BAD_REQUEST, (
            f"Expected 400 for verify-customer-login on Draft-state tenant "
            f"(record exists, wrong state Ã¢â‚¬â€ service returns non-NOT_FOUND error), "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # N -- Non-existent requestNumber (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_verify_customer_login_nonexistent_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: POST verify-customer-login with non-existent requestNumber returns 404.

        AUDIT CORRECTION (2026-09-15):
        For a genuinely non-existent requestNumber, the service returns NOT_FOUND
        error code. The controller maps NOT_FOUND Ã¢â€ â€™ NotFound (404):

          TenantsController.cs:
            return r.ErrorCode == "NOT_FOUND"
                ? NotFound(new { message = r.Message })
                : BadRequest(new { message = r.Message });

        xUnit confirms: MarkFailed_WhenNotFound_ReturnsNotFound Ã¢â€ â€™ NotFoundObjectResult.
        The same pattern applies to verify-customer-login (same controller structure).
        Therefore the deterministic expected status is 404, not a broad (400, 404).
        """
        url = f"/api/tenants/{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/verify-customer-login"
        payload = TenantsBatch3TestData.get_verify_customer_login_payload()
        response = tenant_client.post(url, json=payload)

        assert response.status_code == TenantsBatch3TestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existent requestNumber in verify-customer-login, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing token (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    def test_verify_customer_login_without_token_returns_401(self) -> None:
        """A: POST verify-customer-login without Bearer token returns 401."""
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/verify-customer-login"
            payload = TenantsBatch3TestData.get_verify_customer_login_payload()
            response = client.post(url, json=payload)
            assert response.status_code == TenantsBatch3TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401, got {response.status_code}."
            )
        finally:
            client.close()
