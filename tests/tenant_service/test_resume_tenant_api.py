"""
Test cases for POST /api/tenants/{requestNumber}/resume.

KEY:     tenant|POST|/api/tenants/{requestnumber}/resume
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   3

Swagger contract:
  Method:   POST
  Path:     /api/tenants/{requestNumber}/resume
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  ResumeRequest { targetStatus: string?, notes: string? }
  Response: 200 TenantRequestResponse (no schema documented in Swagger)
            404 {message: string}

SWAGGER_GAP SG-018:
  Swagger 200 has no response schema.
  Backend returns TenantRequestResponse directly.

Lifecycle: OnHold -> previousStatus (ResumeByRequestNumberAsync)
  Backend auto-restores to entity.PreviousOnboardingStatus (ignores targetStatus).
Prerequisite: tenant must be in OnHold status.
Inverse: POST /api/tenants/{requestNumber}/hold

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  Resume_WhenFound_ReturnsOk      | H | "REQ-1" | 200 -> COVERED
  Resume_WhenNotFound_ReturnsNotFound | N | "MISSING" | 404 -> COVERED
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
def on_hold_tenant(tenant_client: APIClient) -> Generator[dict, None, None]:
    """
    Create a draft, submit it, place on hold, and yield {requestNumber}.
    The tenant is in OnHold status when yielded.
    Teardown: no further action needed (resume is the test action itself).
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

    # Hold
    hold_response = tenant_client.post(
        f"/api/tenants/{request_number}/hold",
        json=TenantsBatch3TestData.get_hold_payload(),
    )
    assert hold_response.status_code == TenantsBatch3TestData.STATUS_OK, (
        f"Fixture setup (hold) failed: {hold_response.status_code}. "
        f"Response: {hold_response.text[:500]}"
    )

    yield {"requestNumber": request_number}
    # NOTE_PP: No teardown needed. The test itself resumes, restoring to Submitted.


# ======================================================================
# Test class
# ======================================================================


class TestResumeTenantAPI:
    """
    Tests for POST /api/tenants/{requestNumber}/resume.

    KEY: tenant|POST|/api/tenants/{requestnumber}/resume

    Resumes an OnHold request. Backend auto-restores to previousStatus.
    Requires OnHold status as prerequisite.
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_resume_tenant_returns_200(
        self,
        tenant_client: APIClient,
        on_hold_tenant: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST /api/tenants/{requestNumber}/resume on an OnHold tenant returns 200.

        Developer xUnit: Resume_WhenFound_ReturnsOk -> COVERED.
        Prerequisite: tenant is in OnHold status (from fixture).
        """
        request_number = on_hold_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/resume"
        payload = TenantsBatch3TestData.get_resume_payload()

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
    def test_resume_tenant_response_fields(
        self,
        tenant_client: APIClient,
        on_hold_tenant: dict,
    ) -> None:
        """
        S: POST /api/tenants/{requestNumber}/resume 200 response contains
        TenantRequestResponse fields.

        SWAGGER_GAP SG-018: Swagger documents no response schema.
        """
        request_number = on_hold_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/resume"
        payload = TenantsBatch3TestData.get_resume_payload()

        response = tenant_client.post(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch3TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in TenantsBatch3TestData.LIFECYCLE_RESPONSE_FIELDS:
            assert field in json_data, (
                f"SWAGGER_GAP SG-018: Expected field '{field}' in resume response. "
                f"Response keys: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_resume_tenant_status_restores_to_previous(
        self,
        tenant_client: APIClient,
        on_hold_tenant: dict,
    ) -> None:
        """
        S: After resume, the tenant status restores to its previousStatus (Submitted).

        Backend auto-restores to entity.PreviousOnboardingStatus.
        The fixture set up: Draft -> Submitted -> OnHold.
        So previousStatus = Submitted.
        """
        request_number = on_hold_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/resume"
        payload = TenantsBatch3TestData.get_resume_payload()

        response = tenant_client.post(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch3TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        status = json_data.get("status")
        assert status == "Submitted", (
            f"Expected status='Submitted' after resume (previousStatus), got '{status}'"
        )

    # ------------------------------------------------------------------
    # N -- Not found
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    def test_resume_tenant_nonexistent_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: POST /api/tenants/{requestNumber}/resume with non-existent requestNumber returns 404.

        Developer xUnit: Resume_WhenNotFound_ReturnsNotFound -> COVERED.
        """
        url = f"/api/tenants/{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/resume"
        payload = TenantsBatch3TestData.get_resume_payload()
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
    def test_resume_tenant_without_token_returns_401(self) -> None:
        """
        A: POST /api/tenants/{requestNumber}/resume without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsBatch3TestData.NON_EXISTENT_REQUEST_NUMBER}/resume"
            payload = TenantsBatch3TestData.get_resume_payload()
            response = client.post(url, json=payload)

            assert response.status_code == TenantsBatch3TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated resume, got {response.status_code}."
            )
        finally:
            client.close()
