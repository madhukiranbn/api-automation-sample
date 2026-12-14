"""
Test cases for POST /api/tenants/{requestNumber}/approve.

KEY:     tenant|POST|/api/tenants/{requestnumber}/approve
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   2

Swagger contract:
  Method:   POST
  Path:     /api/tenants/{requestNumber}/approve
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  ApproveRequest { notes: string? }
  Response: 200 TenantRequestResponse (no schema documented in Swagger)
            400 {message: string}
            404 {message: string}

SWAGGER_GAP SG-015:
  Swagger documents TenantRequestResponse for 200 but no schema.
  Backend returns TenantRequestResponse directly (no ApiResponse wrapper).

Lifecycle: Submitted -> Approved (ApproveByRequestNumberAsync)
Prerequisite: tenant must be in Submitted status.
Cleanup: Use return-draft to restore to Draft after approve.

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  Approve_WhenFound_ReturnsOk      | H | valid reqNum | 200 -> COVERED
  Approve_WhenNotFound_ReturnsNotFound | N | missing reqNum | 404 -> COVERED (via 400 path)
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
from test_data.tenant_service.tenants_batch2_test_data import TenantsBatch2TestData
from utils.validators import ResponseValidator


# ======================================================================
# Fixtures Testing Updated \\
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
    Teardown: attempt return-draft to restore Draft status.
    """
    # Create draft
    payload = TenantsBatch2TestData.get_create_payload()
    create_response = tenant_client.post("/api/tenants/draft", json=payload)

    assert create_response.status_code == TenantsBatch2TestData.STATUS_CREATED, (
        f"Fixture setup (create) failed: {create_response.status_code}. "
        f"Response: {create_response.text[:500]}"
    )

    request_number = create_response.json().get("id")
    assert request_number, "Could not extract requestNumber"

    # Submit
    submit_response = tenant_client.post(
        f"/api/tenants/{request_number}/submit",
        json=None,
    )
    assert submit_response.status_code == TenantsBatch2TestData.STATUS_OK, (
        f"Fixture setup (submit) failed: {submit_response.status_code}. "
        f"Response: {submit_response.text[:500]}"
    )

    yield {"requestNumber": request_number}

    # Teardown: try to return to Draft (best-effort)
    try:
        tenant_client.post(
            f"/api/tenants/{request_number}/return-draft",
            json=TenantsBatch2TestData.get_return_draft_payload(),
        )
    except Exception:
        pass


# ======================================================================
# Test class
# ======================================================================


class TestApproveTenantAPI:
    """
    Tests for POST /api/tenants/{requestNumber}/approve.

    KEY: tenant|POST|/api/tenants/{requestnumber}/approve

    Transitions a Submitted request to Approved status.
    Requires Submitted status as prerequisite.
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_approve_tenant_returns_200(
        self,
        tenant_client: APIClient,
        submitted_tenant: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST /api/tenants/{requestNumber}/approve on a Submitted tenant returns 200.

        Developer xUnit: Approve_WhenFound_ReturnsOk -> COVERED.
        Prerequisite: tenant is in Submitted status (from fixture).
        Teardown: return-draft restores Draft status.
        """
        request_number = submitted_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/approve"
        payload = TenantsBatch2TestData.get_approve_payload()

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
    def test_approve_tenant_response_fields(
        self,
        tenant_client: APIClient,
        submitted_tenant: dict,
    ) -> None:
        """
        S: POST /api/tenants/{requestNumber}/approve 200 response contains
        TenantRequestResponse fields.

        SWAGGER_GAP SG-015: Swagger documents no response schema.
        """
        request_number = submitted_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/approve"
        payload = TenantsBatch2TestData.get_approve_payload()

        response = tenant_client.post(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in TenantsBatch2TestData.LIFECYCLE_RESPONSE_FIELDS:
            assert field in json_data, (
                f"SWAGGER_GAP SG-015: Expected field '{field}' in approve response. "
                f"Response keys: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_approve_tenant_status_changes_to_approved(
        self,
        tenant_client: APIClient,
        submitted_tenant: dict,
    ) -> None:
        """
        S: After approve, the tenant status transitions from Submitted to Approved.
        """
        request_number = submitted_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/approve"
        payload = TenantsBatch2TestData.get_approve_payload()

        response = tenant_client.post(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        status = json_data.get("status")
        assert status == "Approved", (
            f"Expected status='Approved' after approve, got '{status}'"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_approve_tenant_with_null_notes_returns_200(
        self,
        tenant_client: APIClient,
        submitted_tenant: dict,
    ) -> None:
        """
        B: POST approve with null notes (optional field) returns 200.

        ApproveRequest.notes is optional (string?).
        """
        request_number = submitted_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/approve"
        payload = {"notes": None}

        response = tenant_client.post(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # N -- Not found
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_approve_tenant_nonexistent_returns_400_or_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: POST /api/tenants/{requestNumber}/approve with non-existent requestNumber
        returns 400 or 404.

        Developer xUnit: Approve_WhenNotFound_ReturnsNotFound -> returns BadRequest
        (controller returns BadRequest when service fails, not NotFound).
        Swagger documents 400 and 404. Backend returns BadRequest for not-found in approve.
        """
        url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}/approve"
        payload = TenantsBatch2TestData.get_approve_payload()
        response = tenant_client.post(url, json=payload)

        # NOTE_PP: Approve controller returns BadRequest (not NotFound) when service fails.
        # Both 400 and 404 are documented in Swagger. Backend returns 400 for not-found.
        assert response.status_code in (
            TenantsBatch2TestData.STATUS_BAD_REQUEST,
            TenantsBatch2TestData.STATUS_NOT_FOUND,
        ), (
            f"Expected 400 or 404 for non-existent requestNumber in approve, "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    def test_approve_tenant_without_token_returns_401(self) -> None:
        """
        A: POST /api/tenants/{requestNumber}/approve without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}/approve"
            payload = TenantsBatch2TestData.get_approve_payload()
            response = client.post(url, json=payload)

            assert response.status_code == TenantsBatch2TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated approve, got {response.status_code}."
            )
        finally:
            client.close()
