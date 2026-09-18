"""
Test cases for PATCH /api/tenants/{requestNumber}/prov-notes.

KEY:     tenant|PATCH|/api/tenants/{requestnumber}/prov-notes
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   2

Swagger contract:
  Method:   PATCH
  Path:     /api/tenants/{requestNumber}/prov-notes
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  SaveProvisioningNotesRequest { notes: string }
  Response: 200 TenantRequestResponse (no schema documented in Swagger)
            404 {message: string}

SWAGGER_GAP SG-014:
  Swagger 200 has no response schema.
  Backend returns TenantRequestResponse directly.

NOTE: SaveProvisioningNotesByRequestNumberAsync does NOT filter by TenantId.
  This endpoint can be called on any status (no lifecycle state restriction).

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  SaveProvNotes_WhenFound_ReturnsOk      | H | "REQ-1" | 200 -> COVERED
  SaveProvNotes_WhenNotFound_ReturnsNotFound | N | "MISSING" | 404 -> COVERED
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
    Prov-notes can be set on any status; Draft is sufficient.
    No teardown (CD-002 blocks DELETE by GUID).
    """
    payload = TenantsBatch2TestData.get_create_payload()
    response = tenant_client.post("/api/tenants/draft", json=payload)

    assert response.status_code == TenantsBatch2TestData.STATUS_CREATED, (
        f"Fixture setup failed: {response.status_code}. Response: {response.text[:500]}"
    )

    request_number = response.json().get("id")
    assert request_number, "Could not extract requestNumber"

    yield {"requestNumber": request_number}
    # NOTE_PP: No teardown - DELETE by GUID is BLOCKED (CD-002).


# ======================================================================
# Test class
# ======================================================================


class TestProvNotesAPI:
    """
    Tests for PATCH /api/tenants/{requestNumber}/prov-notes.

    KEY: tenant|PATCH|/api/tenants/{requestnumber}/prov-notes

    Saves provisioning notes for an onboarding request.
    Callable on any status. Not TenantId-scoped.
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_prov_notes_returns_200(
        self,
        tenant_client: APIClient,
        draft_tenant: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: PATCH /api/tenants/{requestNumber}/prov-notes returns 200.

        Developer xUnit: SaveProvNotes_WhenFound_ReturnsOk -> COVERED.
        """
        request_number = draft_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/prov-notes"
        payload = TenantsBatch2TestData.get_prov_notes_payload()

        response = tenant_client.patch(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S -- Schema / contract assertion
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.positive
    def test_prov_notes_response_fields(
        self,
        tenant_client: APIClient,
        draft_tenant: dict,
    ) -> None:
        """
        S: PATCH /api/tenants/{requestNumber}/prov-notes 200 response contains
        TenantRequestResponse fields.

        SWAGGER_GAP SG-014: Swagger documents no response schema.
        """
        request_number = draft_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/prov-notes"
        payload = TenantsBatch2TestData.get_prov_notes_payload()

        response = tenant_client.patch(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in TenantsBatch2TestData.LIFECYCLE_RESPONSE_FIELDS:
            assert field in json_data, (
                f"SWAGGER_GAP SG-014: Expected field '{field}' in prov-notes response. "
                f"Response keys: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.positive
    def test_prov_notes_response_id_matches_request_number(
        self,
        tenant_client: APIClient,
        draft_tenant: dict,
    ) -> None:
        """
        S: PATCH prov-notes response id matches the requestNumber used in the path.
        """
        request_number = draft_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/prov-notes"
        payload = TenantsBatch2TestData.get_prov_notes_payload()

        response = tenant_client.patch(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        returned_id = json_data.get("id")
        assert returned_id == request_number, (
            f"Expected response id='{request_number}', got '{returned_id}'"
        )

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.positive
    def test_prov_notes_with_empty_string_returns_200(
        self,
        tenant_client: APIClient,
        draft_tenant: dict,
    ) -> None:
        """
        B: PATCH prov-notes with empty string notes returns 200.

        SaveProvisioningNotesRequest.Notes defaults to empty string per DTO.
        """
        request_number = draft_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}/prov-notes"
        payload = TenantsBatch2TestData.get_prov_notes_payload(notes="")

        response = tenant_client.patch(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # N -- Not found
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.negative
    def test_prov_notes_nonexistent_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: PATCH /api/tenants/{requestNumber}/prov-notes with non-existent requestNumber returns 404.

        Developer xUnit: SaveProvNotes_WhenNotFound_ReturnsNotFound -> COVERED.
        """
        url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}/prov-notes"
        payload = TenantsBatch2TestData.get_prov_notes_payload()
        response = tenant_client.patch(url, json=payload)

        assert response.status_code == TenantsBatch2TestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existent requestNumber, got {response.status_code}. "
            f"Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.security
    def test_prov_notes_without_token_returns_401(self) -> None:
        """
        A: PATCH /api/tenants/{requestNumber}/prov-notes without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}/prov-notes"
            payload = TenantsBatch2TestData.get_prov_notes_payload()
            response = client.patch(url, json=payload)

            assert response.status_code == TenantsBatch2TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated prov-notes, got {response.status_code}."
            )
        finally:
            client.close()
