"""
Test cases for POST /api/tenants/{requestNumber}/cancel.

KEY:     tenant|POST|/api/tenants/{requestnumber}/cancel
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   2

Swagger contract:
  Method:   POST
  Path:     /api/tenants/{requestNumber}/cancel
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  CancelRequest { reason: string, additionalReason: string?, notes: string }
  Response: 200 TenantRequestResponse (no schema documented in Swagger)
            404 {message: string}

SWAGGER_GAP SG-016:
  Swagger 200 has no response schema.
  Backend returns TenantRequestResponse directly.

Lifecycle: Any valid status -> Cancelled (CancelByRequestNumberAsync)
  Cancel can be called from multiple source statuses (Draft, Submitted, etc.).
Cleanup: NONE - Cancelled is a terminal state for this test flow.
  Automation-created records remain as residue after cancel.

SAFETY NOTE:
  Only automation-owned (AUTO_* prefix) resources are cancelled.
  No pre-existing shared QA data is modified.

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  Cancel_WhenFound_ReturnsOk      | H | valid reqNum | 200 -> COVERED
  Cancel_WhenNotFound_ReturnsNotFound | N | missing reqNum | 404 -> COVERED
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
def draft_tenant_for_cancel(tenant_client: APIClient) -> Generator[dict, None, None]:
    """
    Create a draft tenant and yield {requestNumber}.
    Cancel can be called from Draft status.
    No teardown: Cancelled is a terminal state; record remains as automation residue.
    """
    payload = TenantsBatch2TestData.get_create_payload()
    response = tenant_client.post("/api/tenants/draft", json=payload)

    assert response.status_code == TenantsBatch2TestData.STATUS_CREATED, (
        f"Fixture setup failed: {response.status_code}. Response: {response.text[:500]}"
    )

    request_number = response.json().get("id")
    assert request_number, "Could not extract requestNumber"

    yield {"requestNumber": request_number}
    # NOTE_PP: No teardown. Cancel is terminal. AUTO_* records remain as automation residue.


# ======================================================================
# Test class
# ======================================================================


class TestCancelTenantAPI:
    """
    Tests for POST /api/tenants/{requestNumber}/cancel.

    KEY: tenant|POST|/api/tenants/{requestnumber}/cancel

    Cancels an onboarding request. Cancel can be called from multiple statuses.
    Only automation-owned (AUTO_* prefix) resources are cancelled.
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_cancel_tenant_returns_200(
        self,
        tenant_client: APIClient,
        draft_tenant_for_cancel: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST /api/tenants/{requestNumber}/cancel on an automation-created tenant returns 200.

        Developer xUnit: Cancel_WhenFound_ReturnsOk -> COVERED.
        Uses automation-owned resource (AUTO_* prefix).
        """
        request_number = draft_tenant_for_cancel["requestNumber"]
        url = f"/api/tenants/{request_number}/cancel"
        payload = TenantsBatch2TestData.get_cancel_payload()

        response = tenant_client.post(url, json=payload)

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
    def test_cancel_tenant_response_fields(
        self,
        tenant_client: APIClient,
        draft_tenant_for_cancel: dict,
    ) -> None:
        """
        S: POST /api/tenants/{requestNumber}/cancel 200 response contains
        TenantRequestResponse fields.

        SWAGGER_GAP SG-016: Swagger documents no response schema.
        """
        request_number = draft_tenant_for_cancel["requestNumber"]
        url = f"/api/tenants/{request_number}/cancel"
        payload = TenantsBatch2TestData.get_cancel_payload()

        response = tenant_client.post(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in TenantsBatch2TestData.LIFECYCLE_RESPONSE_FIELDS:
            assert field in json_data, (
                f"SWAGGER_GAP SG-016: Expected field '{field}' in cancel response. "
                f"Response keys: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_cancel_tenant_status_changes_to_cancelled(
        self,
        tenant_client: APIClient,
        draft_tenant_for_cancel: dict,
    ) -> None:
        """
        S: After cancel, the tenant status transitions to Cancelled.
        """
        request_number = draft_tenant_for_cancel["requestNumber"]
        url = f"/api/tenants/{request_number}/cancel"
        payload = TenantsBatch2TestData.get_cancel_payload()

        response = tenant_client.post(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        status = json_data.get("status")
        assert status == "Cancelled", (
            f"Expected status='Cancelled' after cancel, got '{status}'"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_cancel_tenant_response_id_matches_request_number(
        self,
        tenant_client: APIClient,
        draft_tenant_for_cancel: dict,
    ) -> None:
        """
        S: Cancel response id matches the requestNumber used in the path.
        """
        request_number = draft_tenant_for_cancel["requestNumber"]
        url = f"/api/tenants/{request_number}/cancel"
        payload = TenantsBatch2TestData.get_cancel_payload()

        response = tenant_client.post(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        returned_id = json_data.get("id")
        assert returned_id == request_number, (
            f"Expected response id='{request_number}', got '{returned_id}'"
        )

    # ------------------------------------------------------------------
    # N -- Not found
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_cancel_tenant_nonexistent_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: POST /api/tenants/{requestNumber}/cancel with non-existent requestNumber returns 404.

        Developer xUnit: Cancel_WhenNotFound_ReturnsNotFound -> COVERED.
        No automation-owned resource is cancelled.
        """
        url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}/cancel"
        payload = TenantsBatch2TestData.get_cancel_payload()
        response = tenant_client.post(url, json=payload)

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
    def test_cancel_tenant_without_token_returns_401(self) -> None:
        """
        A: POST /api/tenants/{requestNumber}/cancel without Bearer token returns 401.

        Uses non-existent requestNumber to avoid modifying any resource.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}/cancel"
            payload = TenantsBatch2TestData.get_cancel_payload()
            response = client.post(url, json=payload)

            assert response.status_code == TenantsBatch2TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated cancel, got {response.status_code}."
            )
        finally:
            client.close()
