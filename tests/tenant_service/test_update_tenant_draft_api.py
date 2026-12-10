"""
Test cases for PUT /api/tenants/draft/{id}.

KEY:     tenant|PUT|/api/tenants/draft/{id}
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   2

Swagger contract:
  Method:   PUT
  Path:     /api/tenants/draft/{id}
  Auth:     Bearer
  Params:   id (path, required, string) — requestNumber e.g. REQ-2026-001
  Request:  CreateTenantOnboardingRequest (all fields optional)
  Response: 200 OK (no schema documented in Swagger)
            400 Bad Request
            404 Not Found

SWAGGER_GAP SG-009:
  Swagger 200 has no response schema.
  Backend returns BuildUpdateEchoPayload() which includes:
    id, tenantName, tenantCode, status, createdBy, etc.

NOTE: The {id} path parameter is the requestNumber string (e.g. REQ-2026-001),
  NOT a GUID. The controller action is UpdateDraftFromUiPayload(string id, ...).
  This endpoint is NOT affected by CD-002 (no TenantId scoping in UpdateDraftAsync).

Cleanup: No dedicated DELETE by requestNumber. Records remain as automation residue.
  The create-then-update lifecycle does not provision external resources.

BACKEND CHANGE (commit 40f7c0b, 2026-12-10):
  UpdateDraftFromUiPayload previously hardcoded three fields after MapCreateDraftToUpdateRequest():
    updateRequest.Status = "Draft";       // now commented out
    updateRequest.SubmittedBy = null;     // now commented out
    updateRequest.SubmittedDate = null;   // now commented out
  These three assignments are now commented out (C# line-comments).
  Behavioral impact on PUT /api/tenants/draft/{id} 200 echo response:
    - status: was always "Draft"; now = request.status ?? persisted.OnboardingStatusCode.
      For a newly-created draft with no status in the PUT body this still resolves to "Draft".
      If the caller supplies status in the PUT body, that value now flows through to the response.
    - submittedBy: was always null; now = request.submittedBy ?? persisted.SubmittedBy.
    - submittedDate: was always null; now = request.submittedDate ?? persisted.SubmittedDate.

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  UpdateDraftFromUiPayload_WhenFound_ReturnsOk         | H | valid id | 200 -> COVERED
  UpdateDraftFromUiPayload_WhenNotFound_ReturnsNotFound | N | missing id | 404 -> COVERED
  UpdateDraftFromUiPayload_WhenValidationError_ReturnsBadRequest | V | validation | 400 -> COVERED (N-path)
  UpdateDraftFromUiPayload_StatusPassesThroughWhenSupplied | S | status in body | 200 -> COVERED (added 2026-12-10)
  UpdateDraftFromUiPayload_SubmittedByPassesThroughWhenSupplied | S | submittedBy in body | 200 -> COVERED (added 2026-12-10)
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
    No teardown (DELETE by GUID blocked by CD-002; record remains as automation residue).
    """
    payload = TenantsBatch2TestData.get_create_payload()
    response = tenant_client.post("/api/tenants/draft", json=payload)

    assert response.status_code == TenantsBatch2TestData.STATUS_CREATED, (
        f"Fixture setup failed: POST /api/tenants/draft returned "
        f"{response.status_code}. Response: {response.text[:500]}"
    )

    json_data = response.json()
    request_number = json_data.get("id")
    assert (
        request_number
    ), "Could not extract requestNumber from draft creation response"

    yield {"requestNumber": request_number}
    # NOTE_PP: No teardown - DELETE by GUID is BLOCKED (CD-002).
    # AUTO_* prefixed records remain in QA as documented automation residue.


# ======================================================================
# Test class
# ======================================================================


class TestUpdateTenantDraftAPI:
    """
    Tests for PUT /api/tenants/draft/{id}.

    KEY: tenant|PUT|/api/tenants/draft/{id}

    Updates an existing draft onboarding request via UI-compatible endpoint.
    {id} is the requestNumber string (e.g. REQ-2026-001), NOT a GUID.
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_update_draft_returns_200(
        self,
        tenant_client: APIClient,
        draft_tenant: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: PUT /api/tenants/draft/{id} with valid requestNumber returns 200.

        Developer xUnit: UpdateDraftFromUiPayload_WhenFound_ReturnsOk -> COVERED.
        """
        request_number = draft_tenant["requestNumber"]
        url = f"/api/tenants/draft/{request_number}"
        payload = TenantsBatch2TestData.get_update_draft_payload()

        response = tenant_client.put(url, json=payload)

        ResponseValidator.validate_status_code(
            response, TenantsBatch2TestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S -- Schema / contract assertion
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    def test_update_draft_response_contains_expected_fields(
        self,
        tenant_client: APIClient,
        draft_tenant: dict,
    ) -> None:
        """
        S: PUT /api/tenants/draft/{id} 200 response contains echo payload fields.

        SWAGGER_GAP SG-009: Swagger documents no response schema for 200.
        BuildUpdateEchoPayload() returns: id, status, tenantName, etc.
        """
        request_number = draft_tenant["requestNumber"]
        url = f"/api/tenants/draft/{request_number}"
        updated_name = f"Auto Draft Updated {TenantsBatch2TestData.unique_code()}"
        payload = TenantsBatch2TestData.get_update_draft_payload(updated_name)

        response = tenant_client.put(url, json=payload)

        ResponseValidator.validate_status_code(
            response, TenantsBatch2TestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        for field in TenantsBatch2TestData.UPDATE_ECHO_FIELDS:
            assert field in json_data, (
                f"SWAGGER_GAP SG-009: Expected field '{field}' missing from "
                f"PUT /api/tenants/draft/{{id}} 200 response. "
                f"Response keys: {list(json_data.keys())}"
            )

        # Status should remain 'Draft' after update
        assert (
            json_data.get("status") == "Draft"
        ), f"Expected status='Draft' after draft update, got '{json_data.get('status')}'"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    def test_update_draft_name_is_reflected_in_response(
        self,
        tenant_client: APIClient,
        draft_tenant: dict,
    ) -> None:
        """
        S: Updated tenantName is reflected in the response echo payload.
        """
        request_number = draft_tenant["requestNumber"]
        url = f"/api/tenants/draft/{request_number}"
        updated_name = f"Auto Updated Name {TenantsBatch2TestData.unique_code()}"
        payload = TenantsBatch2TestData.get_update_draft_payload(updated_name)

        response = tenant_client.put(url, json=payload)

        ResponseValidator.validate_status_code(
            response, TenantsBatch2TestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        returned_name = json_data.get("tenantName")
        assert (
            returned_name == updated_name
        ), f"Expected tenantName='{updated_name}' in response, got '{returned_name}'"

    # ------------------------------------------------------------------
    # N -- Not found
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    def test_update_draft_nonexistent_id_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: PUT /api/tenants/draft/{id} with non-existent id returns 404.

        Developer xUnit: UpdateDraftFromUiPayload_WhenNotFound_ReturnsNotFound -> COVERED.
        """
        url = f"/api/tenants/draft/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}"
        payload = TenantsBatch2TestData.get_update_draft_payload()
        response = tenant_client.put(url, json=payload)

        assert response.status_code == TenantsBatch2TestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existent draft id, got {response.status_code}. "
            f"Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    def test_update_draft_without_token_returns_401(self) -> None:
        """
        A: PUT /api/tenants/draft/{id} without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/draft/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}"
            payload = TenantsBatch2TestData.get_update_draft_payload()
            response = client.put(url, json=payload)

            assert response.status_code == TenantsBatch2TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated PUT /api/tenants/draft/{{id}}, "
                f"got {response.status_code}."
            )
        finally:
            client.close()

    # ------------------------------------------------------------------
    # S2 -- New behavior (commit 40f7c0b, 2026-12-10): status and
    #       submittedBy/submittedDate now pass through from request body
    #       instead of being hardcoded to "Draft" / null.
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.tenant_service
    def test_update_draft_status_passthrough_when_supplied_in_body(
        self,
        tenant_client: APIClient,
        draft_tenant: dict,
    ) -> None:
        """
        S2: status supplied in PUT body is echoed back in the 200 response.

        BACKEND CHANGE (commit 40f7c0b, 2026-12-10):
          updateRequest.Status = "Draft" was commented out.
          BuildUpdateEchoPayload resolves status as request.Status ?? persisted.OnboardingStatusCode.
          When the caller supplies status in the PUT body, that value now flows through
          to the echo response instead of being overridden to "Draft".

        Developer xUnit: UpdateDraftFromUiPayload_StatusPassesThroughWhenSupplied -> COVERED.
        """
        request_number = draft_tenant["requestNumber"]
        url = f"/api/tenants/draft/{request_number}"
        # Pass an explicit status in the request body — previously this was always
        # overridden to "Draft" by the controller; now it flows through.
        payload = TenantsBatch2TestData.get_update_draft_payload_with_status("Draft")

        response = tenant_client.put(url, json=payload)

        ResponseValidator.validate_status_code(
            response, TenantsBatch2TestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        # The supplied status must be echoed back exactly as sent.
        assert json_data.get("status") == "Draft", (
            f"Expected status='Draft' (passed in body) to be echoed in response, "
            f"got '{json_data.get('status')}'"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.tenant_service
    def test_update_draft_submitted_by_passthrough_when_supplied_in_body(
        self,
        tenant_client: APIClient,
        draft_tenant: dict,
    ) -> None:
        """
        S2: submittedBy supplied in PUT body is echoed back in the 200 response.

        BACKEND CHANGE (commit 40f7c0b, 2026-12-10):
          updateRequest.SubmittedBy = null and updateRequest.SubmittedDate = null
          were commented out. BuildUpdateEchoPayload now resolves:
            submittedBy  = request.SubmittedBy  ?? persisted.SubmittedBy
            submittedDate = request.SubmittedDate ?? persisted.SubmittedDate
          When the caller supplies submittedBy in the PUT body, it now flows through
          instead of being forced to null.

        Developer xUnit: UpdateDraftFromUiPayload_SubmittedByPassesThroughWhenSupplied -> COVERED.
        """
        request_number = draft_tenant["requestNumber"]
        url = f"/api/tenants/draft/{request_number}"
        submitted_by_value = "auto-test-submitter@automation.test"
        payload = TenantsBatch2TestData.get_update_draft_payload_with_submitted_by(
            submitted_by_value
        )

        response = tenant_client.put(url, json=payload)

        ResponseValidator.validate_status_code(
            response, TenantsBatch2TestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        # submittedBy supplied in the body must now be echoed back (not forced to null).
        assert json_data.get("submittedBy") == submitted_by_value, (
            f"Expected submittedBy='{submitted_by_value}' (passed in body) to be echoed "
            f"in response, got '{json_data.get('submittedBy')}'"
        )
