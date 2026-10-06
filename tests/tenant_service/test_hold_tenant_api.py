"""
Test cases for POST /api/tenants/{requestNumber}/hold.

KEY:     tenant|POST|/api/tenants/{requestnumber}/hold
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   3

Swagger contract:
  Method:   POST
  Path:     /api/tenants/{requestNumber}/hold
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  PlaceOnHoldRequest { reason: string, additionalReason: string?, notes: string, resumeDate: string? }
  Response: 200 TenantRequestResponse (no schema documented in Swagger)
            404 {message: string}

SWAGGER_GAP SG-017:
  Swagger 200 has no response schema.
  Backend returns TenantRequestResponse directly.

Lifecycle: Submitted -> OnHold (PlaceOnHoldByRequestNumberAsync)
Prerequisite: tenant must be in Submitted status.
Inverse: POST /api/tenants/{requestNumber}/resume

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  PlaceOnHold_WhenFound_ReturnsOk      | H | "REQ-1" | 200 -> COVERED
  PlaceOnHold_WhenNotFound_ReturnsNotFound | N | "MISSING" | 404 -> COVERED
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
from test_data.tenant_service.tenants_batch3_test_data import TenantsBatch3TestData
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
def submitted_tenant(tenant_client: APIClient) -> Generator[dict, None, None]:
    """
    Create a draft tenant, submit it, and yield {requestNumber}.
    Teardown: attempt resume to restore to Submitted status.
    """
    # Create draft
    payload = TenantsBatch3TestData.get_create_payload()
    create_response = tenant_client.post("/api/tenants/draft", json=payload)
    assert create_response.status_code == TenantsBatch3TestData.STATUS_CREATED, (
        f"Fixture setup (create) failed: {create_response.status_code}. "
        f"Response: {create_response.text[:500]}"
    )

    request_number = create_response.json().get("id")
    assert request_number, "Could not extract requestNumber"

    # Submit
    submit_response = tenant_client.post(
        f"/api/tenants/{request_number}/submit", json=None
    )
    assert submit_response.status_code == TenantsBatch3TestData.STATUS_OK, (
        f"Fixture setup (submit) failed: {submit_response.status_code}. "
        f"Response: {submit_response.text[:500]}"
    )

    yield {"requestNumber": request_number}

    # Teardown: try to resume (best-effort)
    try:
        tenant_client.post(
            f"/api/tenants/{request_number}/resume",
            json=TenantsBatch3TestData.get_resume_payload(),
        )
    except Exception:
        pass


# ======================================================================
# Test class
# ======================================================================


class TestHoldTenantAPI:
    """
    Tests for POST /api/tenants/{requestNumber}/hold.

    KEY: tenant|POST|/api/tenants/{requestnumber}/hold

    Places a Submitted request on hold.
    Inverse: POST /api/tenants/{requestNumber}/resume
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_hold_tenant_returns_200(
        self,
        tenant_client: APIClient,
        submitted_tenant: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST /api/tenants/{requestNumber}/hold on a Submitted tenant returns 200.

        Developer xUnit: PlaceOnHold_WhenFound_ReturnsOk -> COVERED.
        Prerequisite: tenant is in Submitted status (from fixture).
        Teardown: resume restores Submitted status.
        """
        request_number = submitted_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/hold"
        payload = TenantsBatch3TestData.get_hold_payload()

        response = tenant_client.post(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch3TestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S -- Schema / contract assertion
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_hold_tenant_response_fields(
        self,
        tenant_client: APIClient,
        submitted_tenant: dict,
    ) -> None:
        """
        S: POST /api/tenants/{requestNumber}/hold 200 response contains
        TenantRequestResponse fields.

        SWAGGER_GAP SG-017: Swagger documents no response schema.
        """
        request_number = submitted_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/hold"
        payload = TenantsBatch3TestData.get_hold_payload()

        response = tenant_client.post(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch3TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in TenantsBatch3TestData.LIFECYCLE_RESPONSE_FIELDS:
            assert field in json_data, (
                f"SWAGGER_GAP SG-017: Expected field '{field}' in hold response. "
                f"Response keys: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_hold_tenant_status_changes_to_on_hold(
        self,
        tenant_client: APIClient,
        submitted_tenant: dict,
    ) -> None:
        """
        S: After hold, the tenant status transitions to OnHold.
        """
        request_number = submitted_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/hold"
        payload = TenantsBatch3TestData.get_hold_payload()

        response = tenant_client.post(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch3TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        status = json_data.get("status")
        # NOTE_PP: The API returns 'On-Hold' (UI-friendly form) in TenantRequestResponse.
        # The controller normalizes 'On-Hold' -> 'OnHold' only for the GET /api/tenants
        # status query parameter filter, not in the response payload.
        # Evidence: observed response 2026-09-11: { "status": "On-Hold" }
        assert status == "On-Hold", (
            f"Expected status='On-Hold' after hold, got '{status}'"
        )

    # ------------------------------------------------------------------
    # N -- Not found
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_hold_tenant_nonexistent_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: POST /api/tenants/{requestNumber}/hold with non-existent requestNumber returns 404.

        Developer xUnit: PlaceOnHold_WhenNotFound_ReturnsNotFound -> COVERED.
        """
        url = f"/api/tenants/{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/hold"
        payload = TenantsBatch3TestData.get_hold_payload()
        response = tenant_client.post(url, json=payload)

        assert response.status_code == TenantsBatch3TestData.STATUS_NOT_FOUND, (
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
    def test_hold_tenant_without_token_returns_401(self) -> None:
        """
        A: POST /api/tenants/{requestNumber}/hold without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/hold"
            payload = TenantsBatch3TestData.get_hold_payload()
            response = client.post(url, json=payload)

            assert response.status_code == TenantsBatch3TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated hold, got {response.status_code}."
            )
        finally:
            client.close()
