"""
Test cases for POST /api/tenants/{requestNumber}/submit.

KEY:     tenant|POST|/api/tenants/{requestnumber}/submit
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   2

Swagger contract:
  Method:   POST
  Path:     /api/tenants/{requestNumber}/submit
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  none (no body)
  Response: 200 TenantRequestResponse (no schema documented in Swagger)
            404 {message: string}

SWAGGER_GAP SG-012:
  Swagger documents TenantRequestResponse for 200 but no schema.
  Backend returns TenantRequestResponse directly (no ApiResponse wrapper).

Lifecycle: Draft -> Submitted (SubmitByRequestNumberAsync)
Cleanup: Use return-draft (POST /api/tenants/{requestNumber}/return-draft)
  to restore Draft status after submit. This is the inverse operation.

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  Submit_WhenFound_ReturnsOk      | H | "REQ-1" | 200 -> COVERED
  Submit_WhenNotFound_ReturnsNotFound | N | "MISSING" | 404 -> COVERED
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
from test_data.tenant_service.tenants_batch2_test_data import TenantsBatch2TestData
from utils.validators import ResponseValidator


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
def draft_tenant(tenant_client: APIClient) -> Generator[dict, None, None]:
    """
    Create a draft tenant and yield {requestNumber}.
    Teardown: attempt to return to Draft status using return-draft endpoint.
    """
    payload = TenantsBatch2TestData.get_create_payload()
    response = tenant_client.post("/api/tenants/draft", json=payload)

    assert response.status_code == TenantsBatch2TestData.STATUS_CREATED, (
        f"Fixture setup failed: POST /api/tenants/draft returned "
        f"{response.status_code}. Response: {response.text[:500]}"
    )

    json_data = response.json()
    request_number = json_data.get("id")
    assert request_number, "Could not extract requestNumber from draft creation response"

    yield {"requestNumber": request_number}

    # Teardown: try to return to Draft (in case submit was called).
    # This is best-effort; failures do not affect test results.
    try:
        return_payload = TenantsBatch2TestData.get_return_draft_payload()
        tenant_client.post(
            f"/api/tenants/{request_number}/return-draft",
            json=return_payload,
        )
    except Exception:
        pass


# ======================================================================
# Test class
# ======================================================================


class TestSubmitTenantAPI:
    """
    Tests for POST /api/tenants/{requestNumber}/submit.

    KEY: tenant|POST|/api/tenants/{requestnumber}/submit

    Transitions a Draft request to Submitted status.
    Inverse: POST /api/tenants/{requestNumber}/return-draft
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_submit_tenant_returns_200(
        self,
        tenant_client: APIClient,
        draft_tenant: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST /api/tenants/{requestNumber}/submit on a Draft tenant returns 200.

        Developer xUnit: Submit_WhenFound_ReturnsOk -> COVERED.
        Teardown: return-draft restores Draft status.
        """
        request_number = draft_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/submit"

        response = tenant_client.post(url, json=None)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S -- Schema / contract assertion
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_submit_tenant_response_fields(
        self,
        tenant_client: APIClient,
        draft_tenant: dict,
    ) -> None:
        """
        S: POST /api/tenants/{requestNumber}/submit 200 response contains
        TenantRequestResponse fields.

        SWAGGER_GAP SG-012: Swagger documents no response schema.
        TenantRequestResponse fields: id, tenantName, status.
        """
        request_number = draft_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/submit"

        response = tenant_client.post(url, json=None)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in TenantsBatch2TestData.LIFECYCLE_RESPONSE_FIELDS:
            assert field in json_data, (
                f"SWAGGER_GAP SG-012: Expected field '{field}' in submit response. "
                f"Response keys: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_submit_tenant_status_changes_to_submitted(
        self,
        tenant_client: APIClient,
        draft_tenant: dict,
    ) -> None:
        """
        S: After submit, the tenant status transitions from Draft to Submitted.

        Verifies the lifecycle transition is externally observable via the response.
        """
        request_number = draft_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/submit"

        response = tenant_client.post(url, json=None)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        status = json_data.get("status")
        assert status == "Submitted", (
            f"Expected status='Submitted' after submit, got '{status}'"
        )

    # ------------------------------------------------------------------
    # N -- Not found
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_submit_tenant_nonexistent_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: POST /api/tenants/{requestNumber}/submit with non-existent requestNumber returns 404.

        Developer xUnit: Submit_WhenNotFound_ReturnsNotFound -> COVERED.
        """
        url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}/submit"
        response = tenant_client.post(url, json=None)

        assert response.status_code == TenantsBatch2TestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existent requestNumber, got {response.status_code}. "
            f"Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    def test_submit_tenant_without_token_returns_401(self) -> None:
        """
        A: POST /api/tenants/{requestNumber}/submit without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}/submit"
            response = client.post(url, json=None)

            assert response.status_code == TenantsBatch2TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated submit, got {response.status_code}."
            )
        finally:
            client.close()
