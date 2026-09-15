"""
Test cases for GET /api/tenants/{requestNumber}.

KEY:     tenant|GET|/api/tenants/{requestnumber}
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   1

Swagger contract:
  Method:   GET
  Path:     /api/tenants/{requestNumber}
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Response: 200 (no schema documented in Swagger)
            404 {message: string}

NOTE: The controller has TWO GET routes with path parameters:
  GET /api/tenants/{id:guid}          -> GetRequestById (GUID constraint)
  GET /api/tenants/{requestNumber}    -> GetRequestByRequestNumber (string, no constraint)
  ASP.NET Core routes the request to {id:guid} first if the value is a GUID.
  A non-GUID string (e.g. REQ-2026-001) routes to GetRequestByRequestNumber.

SWAGGER_GAP SG-006:
  Swagger 200 has no response schema.
  Backend returns TenantRequestResponse (no ApiResponse wrapper).
  TenantRequestResponse fields: id (requestNumber), tenantName, status, etc.

Cleanup: DELETE /api/tenants/{guid} for automation-created resources.

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  GetRequestByRequestNumber_WhenFound_ReturnsOk    | H | "REQ-1" | 200 -> COVERED
  GetRequestByRequestNumber_NotFound_ReturnsNotFound | N | "MISSING" | 404 -> COVERED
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

    # Extract GUID from Location header
    location = response.headers.get("Location", "")
    parts = location.rstrip("/").split("/")
    tenant_guid = parts[-1] if parts else None
    assert tenant_guid, f"Could not extract GUID from Location: '{location}'"

    # Extract requestNumber from echo payload
    json_data = response.json()
    # NOTE_PP: The echo payload 'id' field is the requestNumber (e.g. REQ-2026-001)
    # not the GUID. The GUID is in the Location header.
    request_number = json_data.get("id")

    yield {"guid": tenant_guid, "requestNumber": request_number}

    # Teardown
    try:
        del_resp = tenant_client.delete(f"/api/tenants/{tenant_guid}")
        assert del_resp.status_code in (200, 404)
    except Exception:
        pass


# ======================================================================
# Test class
# ======================================================================


class TestGetTenantByRequestNumberAPI:
    """
    Tests for GET /api/tenants/{requestNumber}.

    KEY: tenant|GET|/api/tenants/{requestnumber}

    Returns a single onboarding request by request number string.
    Uses TenantRequestResponse (no ApiResponse wrapper per backend source).
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_tenant_by_request_number_returns_200(
        self,
        tenant_client: APIClient,
        created_tenant: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /api/tenants/{requestNumber} with valid request number returns 200.

        Developer xUnit: GetRequestByRequestNumber_WhenFound_ReturnsOk -> COVERED.
        """
        request_number = created_tenant.get("requestNumber")
        if not request_number:
            pytest.skip(
                "requestNumber not available from echo payload; "
                "cannot exercise GET by request number."
            )

        url = f"/api/tenants/{request_number}"
        response = tenant_client.get(url)

        ResponseValidator.validate_status_code(response, TenantsTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S -- Schema / contract assertion
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenant_by_request_number_response_fields(
        self,
        tenant_client: APIClient,
        created_tenant: dict,
    ) -> None:
        """
        S: GET /api/tenants/{requestNumber} 200 response contains TenantRequestResponse fields.

        SWAGGER_GAP SG-006: Swagger documents no response schema for 200.
        TenantRequestResponse fields: id (requestNumber), tenantName, status.
        """
        request_number = created_tenant.get("requestNumber")
        if not request_number:
            pytest.skip("requestNumber not available from echo payload.")

        url = f"/api/tenants/{request_number}"
        response = tenant_client.get(url)

        ResponseValidator.validate_status_code(response, TenantsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in TenantsTestData.TENANT_REQUEST_RESPONSE_FIELDS:
            assert field in json_data, (
                f"SWAGGER_GAP SG-006: Expected field '{field}' in "
                f"GET /api/tenants/{{requestNumber}} response. "
                f"Response keys: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_tenant_by_request_number_returns_correct_id(
        self,
        tenant_client: APIClient,
        created_tenant: dict,
    ) -> None:
        """
        S: GET /api/tenants/{requestNumber} response id matches the requested requestNumber.
        """
        request_number = created_tenant.get("requestNumber")
        if not request_number:
            pytest.skip("requestNumber not available from echo payload.")

        url = f"/api/tenants/{request_number}"
        response = tenant_client.get(url)

        ResponseValidator.validate_status_code(response, TenantsTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        returned_id = json_data.get("id")
        assert returned_id == request_number, (
            f"Expected id='{request_number}', got '{returned_id}'"
        )

    # ------------------------------------------------------------------
    # N -- Not found
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    def test_get_tenant_by_request_number_nonexistent_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: GET /api/tenants/{requestNumber} with non-existent request number returns 404.

        Developer xUnit: GetRequestByRequestNumber_NotFound_ReturnsNotFound -> COVERED.
        """
        url = f"/api/tenants/{TenantsTestData.NON_EXISTENT_REQUEST_NUMBER}"
        response = tenant_client.get(url)

        assert response.status_code == TenantsTestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existent requestNumber, got {response.status_code}. "
            f"Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_tenant_by_request_number_without_token_returns_401(self) -> None:
        """
        A: GET /api/tenants/{requestNumber} without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsTestData.NON_EXISTENT_REQUEST_NUMBER}"
            response = client.get(url)

            assert response.status_code == TenantsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, got {response.status_code}."
            )
        finally:
            client.close()
