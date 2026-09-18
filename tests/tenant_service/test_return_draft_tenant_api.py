"""
Test cases for POST /api/tenants/{requestNumber}/return-draft.

KEY:     tenant|POST|/api/tenants/{requestnumber}/return-draft
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   2

Swagger contract:
  Method:   POST
  Path:     /api/tenants/{requestNumber}/return-draft
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  ReturnToDraftRequest { reason: string }
  Response: 200 TenantRequestResponse (no schema documented in Swagger)
            404 {message: string}

SWAGGER_GAP SG-013:
  Swagger 200 has no response schema.
  Backend returns TenantRequestResponse directly.

Lifecycle: Submitted -> Draft (ReturnToDraftByRequestNumberAsync)
Prerequisite: tenant must be in Submitted status.
Inverse: POST /api/tenants/{requestNumber}/submit

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  ReturnToDraft_WhenFound_ReturnsOk      | H | "REQ-1" | 200 -> COVERED
  ReturnToDraft_WhenNotFound_ReturnsNotFound | N | "MISSING" | 404 -> COVERED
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
def submitted_tenant(tenant_client: APIClient) -> Generator[dict, None, None]:
    """
    Create a draft tenant, submit it, and yield {requestNumber}.
    The tenant is in Submitted status when yielded.
    Teardown: no further action needed (return-draft is the test action itself).
    """
    # Create draft
    payload = TenantsBatch2TestData.get_create_payload()
    create_response = tenant_client.post("/api/tenants/draft", json=payload)

    assert create_response.status_code == TenantsBatch2TestData.STATUS_CREATED, (
        f"Fixture setup (create) failed: {create_response.status_code}. "
        f"Response: {create_response.text[:500]}"
    )

    request_number = create_response.json().get("id")
    assert request_number, "Could not extract requestNumber from creation response"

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
    # NOTE_PP: No teardown needed. The test itself returns to Draft, which is
    # the final desired state. AUTO_* records remain as automation residue.


# ======================================================================
# Test class
# ======================================================================


class TestReturnDraftTenantAPI:
    """
    Tests for POST /api/tenants/{requestNumber}/return-draft.

    KEY: tenant|POST|/api/tenants/{requestnumber}/return-draft

    Returns a Submitted request back to Draft status.
    Requires the tenant to be in Submitted status.
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_return_draft_returns_200(
        self,
        tenant_client: APIClient,
        submitted_tenant: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST /api/tenants/{requestNumber}/return-draft on a Submitted tenant returns 200.

        Developer xUnit: ReturnToDraft_WhenFound_ReturnsOk -> COVERED.
        Prerequisite: tenant is in Submitted status (from fixture).
        """
        request_number = submitted_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/return-draft"
        payload = TenantsBatch2TestData.get_return_draft_payload()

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
    def test_return_draft_response_fields(
        self,
        tenant_client: APIClient,
        submitted_tenant: dict,
    ) -> None:
        """
        S: POST /api/tenants/{requestNumber}/return-draft 200 response contains
        TenantRequestResponse fields.

        SWAGGER_GAP SG-013: Swagger documents no response schema.
        """
        request_number = submitted_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/return-draft"
        payload = TenantsBatch2TestData.get_return_draft_payload()

        response = tenant_client.post(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in TenantsBatch2TestData.LIFECYCLE_RESPONSE_FIELDS:
            assert field in json_data, (
                f"SWAGGER_GAP SG-013: Expected field '{field}' in return-draft response. "
                f"Response keys: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_return_draft_status_changes_to_draft(
        self,
        tenant_client: APIClient,
        submitted_tenant: dict,
    ) -> None:
        """
        S: After return-draft, the tenant status transitions back to Draft.
        """
        request_number = submitted_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/return-draft"
        payload = TenantsBatch2TestData.get_return_draft_payload()

        response = tenant_client.post(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        status = json_data.get("status")
        assert status == "Draft", (
            f"Expected status='Draft' after return-draft, got '{status}'"
        )

    # ------------------------------------------------------------------
    # N -- Not found
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_return_draft_nonexistent_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: POST /api/tenants/{requestNumber}/return-draft with non-existent requestNumber returns 404.

        Developer xUnit: ReturnToDraft_WhenNotFound_ReturnsNotFound -> COVERED.
        """
        url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}/return-draft"
        payload = TenantsBatch2TestData.get_return_draft_payload()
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
    def test_return_draft_without_token_returns_401(self) -> None:
        """
        A: POST /api/tenants/{requestNumber}/return-draft without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}/return-draft"
            payload = TenantsBatch2TestData.get_return_draft_payload()
            response = client.post(url, json=payload)

            assert response.status_code == TenantsBatch2TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated return-draft, got {response.status_code}."
            )
        finally:
            client.close()
