"""
Test cases for PATCH /api/tenants/{requestNumber}/checklist.

KEY:     tenant|PATCH|/api/tenants/{requestnumber}/checklist
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   1

Swagger contract:
  Method:   PATCH
  Path:     /api/tenants/{requestNumber}/checklist
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  UpdateChecklistRequest { checklist: ChecklistItemDto[] }
            ChecklistItemDto { label: string, checked: bool }
  Response: 200 TenantRequestResponse (no schema documented in Swagger)
            404 {message: string}

SWAGGER_GAP SG-008:
  Swagger 200 has no response schema.
  Backend returns TenantRequestResponse.
  TenantRequestResponse fields: id (requestNumber), tenantName, status, etc.

Cleanup: DELETE /api/tenants/{guid} for automation-created resources.

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  UpdateChecklist_WhenFound_ReturnsOk      | H | valid checklist | 200 -> COVERED
  UpdateChecklist_WhenNotFound_ReturnsNotFound | N | missing reqNum | 404 -> COVERED
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
from test_data.tenant_service.tenants_test_data import TenantsTestData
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
def created_tenant(tenant_client: APIClient) -> Generator[dict, None, None]:
    """
    Create an automation-owned tenant and yield {guid, requestNumber}.
    Deletes the resource in teardown.
    """
    payload = TenantsTestData.get_create_tenant_payload()
    response = tenant_client.post(TenantsTestData.ENDPOINT_TENANTS, json=payload)

    assert response.status_code == TenantsTestData.STATUS_CREATED, (
        f"Fixture setup failed: POST /api/tenants returned "
        f"{response.status_code}. Response: {response.text[:500]}"
    )

    location = response.headers.get("Location", "")
    parts = location.rstrip("/").split("/")
    tenant_guid = parts[-1] if parts else None
    assert tenant_guid, f"Could not extract GUID from Location: '{location}'"

    json_data = response.json()
    # NOTE_PP: echo payload 'id' is the requestNumber string (e.g. REQ-2026-001)
    request_number = json_data.get("id")

    yield {"guid": tenant_guid, "requestNumber": request_number}

    try:
        del_resp = tenant_client.delete(f"/api/tenants/{tenant_guid}")
        assert del_resp.status_code in (200, 404)
    except Exception:
        pass


# ======================================================================
# Test class
# ======================================================================


class TestUpdateChecklistAPI:
    """
    Tests for PATCH /api/tenants/{requestNumber}/checklist.

    KEY: tenant|PATCH|/api/tenants/{requestnumber}/checklist

    Updates the provisioning checklist items for an onboarding request.
    ChecklistItemDto: { label: string, checked: bool }
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_update_checklist_returns_200(
        self,
        tenant_client: APIClient,
        created_tenant: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: PATCH /api/tenants/{requestNumber}/checklist with valid checklist returns 200.

        Developer xUnit: UpdateChecklist_WhenFound_ReturnsOk -> COVERED.
        """
        request_number = created_tenant.get("requestNumber")
        if not request_number:
            pytest.skip("requestNumber not available from echo payload.")

        url = f"/api/tenants/{request_number}/checklist"
        payload = TenantsTestData.get_checklist_payload()
        response = tenant_client.patch(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_update_checklist_with_empty_list_returns_200(
        self,
        tenant_client: APIClient,
        created_tenant: dict,
    ) -> None:
        """
        H/B: PATCH /api/tenants/{requestNumber}/checklist with empty checklist returns 200.

        UpdateChecklistRequest.Checklist defaults to an empty list.
        An empty checklist is valid per DTO definition.
        """
        request_number = created_tenant.get("requestNumber")
        if not request_number:
            pytest.skip("requestNumber not available from echo payload.")

        url = f"/api/tenants/{request_number}/checklist"
        payload = TenantsTestData.get_empty_checklist_payload()
        response = tenant_client.patch(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsTestData.STATUS_OK)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S -- Schema / contract assertion
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.positive
    def test_update_checklist_response_contains_expected_fields(
        self,
        tenant_client: APIClient,
        created_tenant: dict,
    ) -> None:
        """
        S: PATCH /api/tenants/{requestNumber}/checklist 200 response contains
        TenantRequestResponse fields.

        SWAGGER_GAP SG-008: Swagger documents no response schema for 200.
        TenantRequestResponse fields: id, tenantName, status.
        """
        request_number = created_tenant.get("requestNumber")
        if not request_number:
            pytest.skip("requestNumber not available from echo payload.")

        url = f"/api/tenants/{request_number}/checklist"
        payload = TenantsTestData.get_checklist_payload()
        response = tenant_client.patch(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in TenantsTestData.CHECKLIST_RESPONSE_FIELDS:
            assert field in json_data, (
                f"SWAGGER_GAP SG-008: Expected field '{field}' in "
                f"PATCH /api/tenants/{{requestNumber}}/checklist response. "
                f"Response keys: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.positive
    def test_update_checklist_response_id_matches_request_number(
        self,
        tenant_client: APIClient,
        created_tenant: dict,
    ) -> None:
        """
        S: PATCH checklist response id matches the requestNumber used in the path.
        """
        request_number = created_tenant.get("requestNumber")
        if not request_number:
            pytest.skip("requestNumber not available from echo payload.")

        url = f"/api/tenants/{request_number}/checklist"
        payload = TenantsTestData.get_checklist_payload()
        response = tenant_client.patch(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        returned_id = json_data.get("id")
        assert returned_id == request_number, (
            f"Expected response id='{request_number}', got '{returned_id}'"
        )

    # ------------------------------------------------------------------
    # B -- Boundary: multiple checklist items
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.positive
    def test_update_checklist_with_multiple_items_returns_200(
        self,
        tenant_client: APIClient,
        created_tenant: dict,
    ) -> None:
        """
        B: PATCH checklist with multiple items (mix of checked/unchecked) returns 200.
        """
        request_number = created_tenant.get("requestNumber")
        if not request_number:
            pytest.skip("requestNumber not available from echo payload.")

        url = f"/api/tenants/{request_number}/checklist"
        items = [
            {"label": "Database Setup", "checked": True},
            {"label": "Application Deployment", "checked": True},
            {"label": "User Configuration", "checked": False},
            {"label": "DNS Configuration", "checked": False},
            {"label": "SSL Certificate", "checked": True},
        ]
        payload = TenantsTestData.get_checklist_payload(items)
        response = tenant_client.patch(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsTestData.STATUS_OK)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # N -- Not found
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.negative
    def test_update_checklist_nonexistent_request_number_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: PATCH /api/tenants/{requestNumber}/checklist with non-existent requestNumber returns 404.

        Developer xUnit: UpdateChecklist_WhenNotFound_ReturnsNotFound -> COVERED.
        """
        url = f"/api/tenants/{TenantsTestData.NON_EXISTENT_REQUEST_NUMBER}/checklist"
        payload = TenantsTestData.get_checklist_payload()
        response = tenant_client.patch(url, json=payload)

        assert response.status_code == TenantsTestData.STATUS_NOT_FOUND, (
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
    def test_update_checklist_without_token_returns_401(self) -> None:
        """
        A: PATCH /api/tenants/{requestNumber}/checklist without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsTestData.NON_EXISTENT_REQUEST_NUMBER}/checklist"
            payload = TenantsTestData.get_checklist_payload()
            response = client.patch(url, json=payload)

            assert response.status_code == TenantsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated PATCH checklist, "
                f"got {response.status_code}."
            )
        finally:
            client.close()
