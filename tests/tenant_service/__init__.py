"""
Test cases for PATCH /api/tenants/{requestNumber}/verify-url.

KEY:     tenant|PATCH|/api/tenants/{requestnumber}/verify-url
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   4

Swagger contract:
  Method:   PATCH
  Path:     /api/tenants/{requestNumber}/verify-url
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  VerifyUrlRequest { appId: string }
  Response: 200 TenantRequestResponse
            400 {message: string}
            404 {message: string}

SWAGGER_GAP SG-025:
  Swagger 200 has no response schema.
  Backend returns TenantRequestResponse directly.

ORIGINAL BLOCK (2026-09-14):
  VerifyUrl requires tenant in Ready state (PLN-14151).
  Ready state requires: Provisioning Ã¢â€ â€™ mark-ready (requires GitHub Actions provision chain).
  H-case was transitively BLOCKED.

UNBLOCK STRATEGY (2026-09-15):
  Two observable paths that do NOT require infrastructure:

  Path 1 Ã¢â‚¬â€ Controller validation (400):
    Controller validates AppId BEFORE calling the service:
    if (string.IsNullOrWhiteSpace(request?.AppId)) Ã¢â€ â€™ return BadRequest
    Sending empty/null AppId returns 400 at the controller level.
    This does NOT require Ready state.

  Path 2 Ã¢â‚¬â€ State-error (400 or 404):
    Sending a valid AppId to a Draft-state tenant:
    the service rejects the call (wrong state) Ã¢â€ â€™ 400 or 404.
    Controller: if ErrorCode == NOT_FOUND Ã¢â€ â€™ 404, else Ã¢â€ â€™ 400.

Controller validation (from TenantsController.cs):
  if (string.IsNullOrWhiteSpace(request?.AppId))
      return BadRequest(new { message = "AppId is required." });
  Ã¢â€ â€™ V-case (missing AppId returns 400) is COVERED for any requestNumber.

Developer xUnit: No controller xUnit test exists for VerifyUrl.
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
# Constants
# ======================================================================

NON_EXISTENT_REQUEST_NUMBER = TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER
STATUS_OK = 200
STATUS_BAD_REQUEST = 400
STATUS_UNAUTHORIZED = 401
STATUS_NOT_FOUND = 404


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


class TestVerifyUrlAPI:
    """
    Tests for PATCH /api/tenants/{requestNumber}/verify-url.

    KEY: tenant|PATCH|/api/tenants/{requestnumber}/verify-url

    H-case BLOCKED (requires Ready state via provision chain).
    V-case (missing AppId) COVERED via controller validation Ã¢â‚¬â€ no state dependency.
    N-case (state-error / non-existent) COVERED.
    A-case (no token) COVERED.
    """

    # ------------------------------------------------------------------
    # V Ã¢â‚¬â€ Missing AppId returns 400 (controller validation Ã¢â‚¬â€ no state dependency)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.smoke
    @pytest.mark.negative
    def test_verify_url_missing_app_id_returns_400(
        self, tenant_client: APIClient
    ) -> None:
        """
        V: PATCH verify-url with empty AppId returns 400.

        Controller validates: if (string.IsNullOrWhiteSpace(request?.AppId))
            return BadRequest(new { message = "AppId is required." });
        This validation fires before any state or service check.
        Uses non-existent requestNumber to avoid state dependency.
        """
        url = f"/api/tenants/{NON_EXISTENT_REQUEST_NUMBER}/verify-url"
        payload = {"appId": ""}
        response = tenant_client.patch(url, json=payload)

        assert response.status_code == STATUS_BAD_REQUEST, (
            f"Expected 400 for empty AppId in verify-url, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.negative
    def test_verify_url_null_app_id_returns_400(
        self, tenant_client: APIClient
    ) -> None:
        """
        V: PATCH verify-url with null AppId returns 400.

        VerifyUrlRequest.AppId defaults to empty string per DTO.
        Null/missing AppId also fails the IsNullOrWhiteSpace check.
        """
        url = f"/api/tenants/{NON_EXISTENT_REQUEST_NUMBER}/verify-url"
        payload = {"appId": None}
        response = tenant_client.patch(url, json=payload)

        assert response.status_code == STATUS_BAD_REQUEST, (
            f"Expected 400 for null AppId in verify-url, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # N (state-error) Ã¢â‚¬â€ Draft tenant + valid AppId Ã¢â€ â€™ 400 or 404
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.negative
    def test_verify_url_wrong_state_returns_400(
        self,
        tenant_client: APIClient,
        created_tenant: tuple[str, str],
    ) -> None:
        """
        N (state-error): PATCH verify-url on Draft-state tenant returns 400.

        Original skip reason: BLOCKED (2026-09-14) Ã¢â‚¬â€ requires Ready state via provision chain.
        Unblocked 2026-09-15 by testing the observable state-error path.

        AUDIT CORRECTION (2026-09-15):
        The original implementation used `in (400, 404)` which is a forbidden broad
        assertion. The correct deterministic result is established from the controller:

          TenantsController.cs (VerifyUrl action):
            if (!r.Success)
            {
                return r.ErrorCode == "NOT_FOUND"
                    ? NotFound(new { message = r.Message })
                    : BadRequest(new { message = r.Message });
            }

        A Draft-state tenant EXISTS in the database (it was just created). The service
        will find the record but reject it due to wrong lifecycle state. The service
        returns a non-NOT_FOUND error code (e.g. INVALID_STATE / VALIDATION_ERROR).
        Therefore the controller returns BadRequest (400), NOT NotFound (404).

        404 is only returned when the record is genuinely not found (NOT_FOUND error code).
        For an existing Draft tenant, the controller path is deterministically 400.

        No xUnit developer test for this scenario.
        """
        _, request_number = created_tenant
        url = f"/api/tenants/{request_number}/verify-url"
        payload = {"appId": "pickpro-auto-test"}
        response = tenant_client.patch(url, json=payload)

        assert response.status_code == STATUS_BAD_REQUEST, (
            f"Expected 400 for verify-url on Draft-state tenant (record exists, wrong state), "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # N -- Non-existent requestNumber with valid AppId (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.negative
    def test_verify_url_nonexistent_returns_404(
        self, tenant_client: APIClient
    ) -> None:
        """
        N: PATCH verify-url with non-existent requestNumber returns 404.

        AUDIT CORRECTION (2026-09-15):
        For a genuinely non-existent requestNumber, the service returns NOT_FOUND
        error code. The controller maps NOT_FOUND Ã¢â€ â€™ NotFound (404):

          TenantsController.cs (VerifyUrl action):
            return r.ErrorCode == "NOT_FOUND"
                ? NotFound(new { message = r.Message })
                : BadRequest(new { message = r.Message });

        With a valid AppId, controller passes AppId validation and calls the service.
        The service cannot find the record Ã¢â€ â€™ returns NOT_FOUND error code Ã¢â€ â€™
        controller returns NotFound (404). The 400 path requires the record to exist
        but be in the wrong state. A genuinely non-existent record always returns 404.

        Swagger documents both 400 and 404 as possible responses, but the deterministic
        result for a non-existent requestNumber is 404.
        """
        url = f"/api/tenants/{NON_EXISTENT_REQUEST_NUMBER}/verify-url"
        payload = {"appId": "pickpro"}
        response = tenant_client.patch(url, json=payload)

        assert response.status_code == STATUS_NOT_FOUND, (
            f"Expected 404 for non-existent requestNumber in verify-url, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing token (COVERED)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.security
    def test_verify_url_without_token_returns_401(self) -> None:
        """
        A: PATCH verify-url without Bearer token returns 401.

        Auth check fires before AppId validation and service call.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{NON_EXISTENT_REQUEST_NUMBER}/verify-url"
            payload = {"appId": "pickpro"}
            response = client.patch(url, json=payload)

            assert response.status_code == STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated verify-url, "
                f"got {response.status_code}."
            )
        finally:
            client.close()
