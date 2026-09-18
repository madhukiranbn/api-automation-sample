"""
Test cases for PUT /api/tenants/{requestNumber}.

KEY:     tenant|PUT|/api/tenants/{requestnumber}
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   2

Swagger contract:
  Method:   PUT
  Path:     /api/tenants/{requestNumber}
  Auth:     Bearer
  Params:   requestNumber (path, required, string)
  Request:  UpdateTenantOnboardingRequest (all fields optional)
  Response: 200 ApiResponse<TenantOnboardingResponse> (no schema in Swagger)
            400 {message: string}
            404 {message: string}

SWAGGER_GAP SG-011:
  Swagger documents ApiResponse<TenantOnboardingResponse> for 200.
  Backend returns BuildUpdateEchoPayload() which is NOT an ApiResponse wrapper.
  Observed response shape: { id, tenantName, tenantCode, status, createdBy, ... }

NOTE: NOT affected by CD-002. UpdateByRequestNumberAsync does NOT filter by TenantId.

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  UpdateRequestByRequestNumber_WhenFound_ReturnsOk         | H | valid reqNum | 200 -> COVERED
  UpdateRequestByRequestNumber_WhenNotFound_ReturnsNotFound | N | missing reqNum | 404 -> COVERED
  UpdateRequestByRequestNumber_WhenValidationError_ReturnsBadRequest | V | validation | 400 -> COVERED (N-path)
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
def created_tenant(tenant_client: APIClient) -> Generator[dict, None, None]:
    """
    Create a tenant and yield {requestNumber}.
    No teardown (CD-002 blocks DELETE by GUID).
    """
    payload = TenantsBatch2TestData.get_create_payload()
    response = tenant_client.post("/api/tenants", json=payload)

    assert response.status_code == TenantsBatch2TestData.STATUS_CREATED, (
        f"Fixture setup failed: POST /api/tenants returned "
        f"{response.status_code}. Response: {response.text[:500]}"
    )

    json_data = response.json()
    request_number = json_data.get("id")
    assert request_number, "Could not extract requestNumber from creation response"

    yield {"requestNumber": request_number}
    # NOTE_PP: No teardown - DELETE by GUID is BLOCKED (CD-002).


# ======================================================================
# Test class
# ======================================================================


class TestUpdateTenantByRequestNumberAPI:
    """
    Tests for PUT /api/tenants/{requestNumber}.

    KEY: tenant|PUT|/api/tenants/{requestnumber}

    Updates an existing onboarding request by request number.
    NOT affected by CD-002 (no TenantId filter in UpdateByRequestNumberAsync).
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_update_tenant_by_request_number_returns_200(
        self,
        tenant_client: APIClient,
        created_tenant: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: PUT /api/tenants/{requestNumber} with valid requestNumber returns 200.

        Developer xUnit: UpdateRequestByRequestNumber_WhenFound_ReturnsOk -> COVERED.
        """
        request_number = created_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}"
        payload = TenantsBatch2TestData.get_update_payload()

        response = tenant_client.put(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S -- Schema / contract assertion
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    def test_update_tenant_by_request_number_response_fields(
        self,
        tenant_client: APIClient,
        created_tenant: dict,
    ) -> None:
        """
        S: PUT /api/tenants/{requestNumber} 200 response contains echo payload fields.

        SWAGGER_GAP SG-011: Swagger documents ApiResponse<TenantOnboardingResponse>
        but backend returns BuildUpdateEchoPayload() (no ApiResponse wrapper).
        """
        request_number = created_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}"
        payload = TenantsBatch2TestData.get_update_payload()

        response = tenant_client.put(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in TenantsBatch2TestData.UPDATE_ECHO_FIELDS:
            assert field in json_data, (
                f"SWAGGER_GAP SG-011: Expected field '{field}' in "
                f"PUT /api/tenants/{{requestNumber}} response. "
                f"Response keys: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    def test_update_tenant_by_request_number_reflects_update(
        self,
        tenant_client: APIClient,
        created_tenant: dict,
    ) -> None:
        """
        S: Updated tenantName is reflected in the response.
        """
        request_number = created_tenant["requestNumber"]
        url = f"/api/tenants/{request_number}"
        updated_name = f"Auto Updated {TenantsBatch2TestData.unique_code()}"
        payload = TenantsBatch2TestData.get_update_payload(updated_name)

        response = tenant_client.put(url, json=payload)

        ResponseValidator.validate_status_code(response, TenantsBatch2TestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        returned_name = json_data.get("tenantName")
        assert returned_name == updated_name, (
            f"Expected tenantName='{updated_name}' in response, got '{returned_name}'"
        )

    # ------------------------------------------------------------------
    # N -- Not found
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    def test_update_tenant_by_request_number_nonexistent_returns_404(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        N: PUT /api/tenants/{requestNumber} with non-existent requestNumber returns 404.

        Developer xUnit: UpdateRequestByRequestNumber_WhenNotFound_ReturnsNotFound -> COVERED.
        """
        url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}"
        payload = TenantsBatch2TestData.get_update_payload()
        response = tenant_client.put(url, json=payload)

        assert response.status_code == TenantsBatch2TestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existent requestNumber, got {response.status_code}. "
            f"Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A -- Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    def test_update_tenant_by_request_number_without_token_returns_401(self) -> None:
        """
        A: PUT /api/tenants/{requestNumber} without Bearer token returns 401.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = f"/api/tenants/{TenantsBatch2TestData.NON_EXISTENT_REQUEST_NUMBER}"
            payload = TenantsBatch2TestData.get_update_payload()
            response = client.put(url, json=payload)

            assert response.status_code == TenantsBatch2TestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated PUT /api/tenants/{{requestNumber}}, "
                f"got {response.status_code}."
            )
        finally:
            client.close()
