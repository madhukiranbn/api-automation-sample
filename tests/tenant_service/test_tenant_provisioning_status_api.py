"""
Test cases for Tenant Onboarding Service — ProvisioningStatus GET endpoint.

Batch 4 KEY covered by this file:
  tenant|GET|/api/tenant-onboarding/requests/{requestNumber}/provisioning-status

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Controller: TenantOnboarding.API/Controllers/ProvisioningStatusController.cs (READ ONLY)
Route: api/tenant-onboarding/requests/{requestNumber}/provisioning-status
Auth: [Authorize] on the GET action
Owner: piyush-dev
Branch: piyush-dev
Batch: 4

SAFETY NOTE:
  This file tests ONLY the GET (read) side of provisioning-status.
  It NEVER triggers provisioning (no GitHub Actions / Terraform / auto-provision).
  The GET endpoint reports the CURRENT status of an EXISTING onboarding request.
  A freshly created Draft tenant is a valid existing request, so the happy path
  is safely executable with no external infrastructure.

Backend contract (GetProvisioningStatus — read-only evidence):
  GET returns ApiResponse<ProvisioningStatusResponse> (200) when request exists.
  Returns 404 (NOT_FOUND) when the request number is not recognised.

Developer xUnit scenario reconciliation:
  ProvisioningStatusControllerTests.cs (read-only):
    GetProvisioningStatus_ReturnsOk_WhenRequestExists | H | 200 -> COVERED
    GetProvisioningStatus_ReturnsNotFound_WhenMissing | N | 404 -> COVERED

NOT_APPLICABLE:
  Provisioning-in-progress / Ready-state scenarios — require external GitHub
  Actions/Terraform provisioning which is EXCLUDED from this batch. Those states
  are only reachable after a real pipeline run; not safely executable here.

Cleanup:
  H-case uses an automation-created tenant (DELETE in teardown).
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
from test_data.tenant_service.provisioning_status_test_data import (
    ProvisioningStatusTestData,
)
from test_data.tenant_service.tenants_test_data import TenantsTestData
from utils.validators import ResponseValidator


# ======================================================================
# Fixtures
# ======================================================================


@pytest.fixture(scope="function")
def prov_status_client() -> Generator[APIClient, None, None]:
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
def created_tenant_for_prov(
    prov_status_client: APIClient,
) -> Generator[dict, None, None]:
    """
    Create an automation-owned Draft tenant and yield {guid, requestNumber}.

    The GET provisioning-status endpoint reports the current status of an
    existing request. A Draft tenant is a valid existing request — NO
    provisioning is triggered. Deletes the resource in teardown.
    """
    payload = TenantsTestData.get_create_tenant_payload()
    response = prov_status_client.post(
        TenantsTestData.ENDPOINT_TENANTS, json=payload
    )

    assert response.status_code == TenantsTestData.STATUS_CREATED, (
        f"Fixture setup failed: POST /api/tenants returned "
        f"{response.status_code}. Response: {response.text[:500]}"
    )

    location = response.headers.get("Location", "")
    parts = location.rstrip("/").split("/")
    tenant_guid = parts[-1] if parts else None
    assert tenant_guid, f"Could not extract GUID from Location: '{location}'"

    json_data = response.json()
    # echo payload 'id' is the requestNumber string (e.g. REQ-2026-001)
    request_number = json_data.get("id")

    yield {"guid": tenant_guid, "requestNumber": request_number}

    try:
        del_resp = prov_status_client.delete(f"/api/tenants/{tenant_guid}")
        assert del_resp.status_code in (200, 404)
    except Exception:
        pass


# ======================================================================
# Test class — GET /api/tenant-onboarding/requests/{requestNumber}/provisioning-status
# ======================================================================


class TestGetProvisioningStatusAPI:
    """
    Tests for GET /api/tenant-onboarding/requests/{requestNumber}/provisioning-status.

    KEY: tenant|GET|/api/tenant-onboarding/requests/{requestNumber}/provisioning-status

    Returns the current provisioning status for an existing onboarding request.
    Does NOT trigger provisioning.
    """

    # ------------------------------------------------------------------
    # H — Happy path (automation-created Draft request)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_provisioning_status_returns_200(
        self,
        prov_status_client: APIClient,
        created_tenant_for_prov: dict,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET provisioning-status for an existing (Draft) request returns 200.

        Source: ProvisioningStatusController.GetProvisioningStatus (read-only).
        NOTE_PP: No provisioning is triggered — this reports current status only.
        """
        request_number = created_tenant_for_prov.get("requestNumber")
        if not request_number:
            pytest.skip("requestNumber not available from echo payload.")

        url = ProvisioningStatusTestData.get_provisioning_status_endpoint(request_number)
        response = prov_status_client.get(url)

        ResponseValidator.validate_status_code(
            response, ProvisioningStatusTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_provisioning_status_response_envelope(
        self,
        prov_status_client: APIClient,
        created_tenant_for_prov: dict,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True; data is an object.

        Source: ApiResponse<ProvisioningStatusResponse> in GetProvisioningStatus.
        """
        request_number = created_tenant_for_prov.get("requestNumber")
        if not request_number:
            pytest.skip("requestNumber not available from echo payload.")

        url = ProvisioningStatusTestData.get_provisioning_status_endpoint(request_number)
        response = prov_status_client.get(url)

        ResponseValidator.validate_status_code(
            response, ProvisioningStatusTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        for field in ProvisioningStatusTestData.ENVELOPE_FIELDS:
            assert field in json_data, (
                f"Expected ApiResponse envelope field '{field}' missing. "
                f"Keys: {list(json_data.keys())}"
            )
        assert json_data.get("success") is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )
        assert isinstance(json_data.get("data"), dict), (
            f"Expected data to be an object, got {type(json_data.get('data')).__name__}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_provisioning_status_data_fields(
        self,
        prov_status_client: APIClient,
        created_tenant_for_prov: dict,
    ) -> None:
        """
        S: data contains the required ProvisioningStatusResponse fields.

        Source: ProvisioningStatusResponse DTO (read-only evidence).
        Required: requestNumber, statusCode, statusDescription, isTerminal.
        """
        request_number = created_tenant_for_prov.get("requestNumber")
        if not request_number:
            pytest.skip("requestNumber not available from echo payload.")

        url = ProvisioningStatusTestData.get_provisioning_status_endpoint(request_number)
        response = prov_status_client.get(url)

        ResponseValidator.validate_status_code(
            response, ProvisioningStatusTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data.get("data", {})
        assert isinstance(data, dict), "Expected data to be an object"

        for field in ProvisioningStatusTestData.PROVISIONING_STATUS_REQUIRED_FIELDS:
            assert field in data, (
                f"Expected ProvisioningStatusResponse field '{field}' missing. "
                f"Keys: {list(data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_provisioning_status_request_number_matches(
        self,
        prov_status_client: APIClient,
        created_tenant_for_prov: dict,
    ) -> None:
        """
        S: data.requestNumber echoes the requested request number.

        Source: ProvisioningStatusResponse.RequestNumber (read-only evidence).
        """
        request_number = created_tenant_for_prov.get("requestNumber")
        if not request_number:
            pytest.skip("requestNumber not available from echo payload.")

        url = ProvisioningStatusTestData.get_provisioning_status_endpoint(request_number)
        response = prov_status_client.get(url)

        ResponseValidator.validate_status_code(
            response, ProvisioningStatusTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        data = json_data.get("data", {})
        assert data.get("requestNumber") == request_number, (
            f"Expected data.requestNumber='{request_number}', "
            f"got '{data.get('requestNumber')}'"
        )
        # isTerminal is a required boolean per DTO contract.
        assert isinstance(data.get("isTerminal"), bool), (
            f"Expected isTerminal to be a boolean, "
            f"got {type(data.get('isTerminal')).__name__}"
        )

    # ------------------------------------------------------------------
    # N — Not found
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    def test_get_provisioning_status_nonexistent_returns_404(
        self,
        prov_status_client: APIClient,
    ) -> None:
        """
        N: GET provisioning-status with a non-existent requestNumber returns 404.

        Source: GetProvisioningStatus returns NotFound when the request is not
        recognised (read-only evidence).
        """
        url = ProvisioningStatusTestData.get_provisioning_status_endpoint(
            ProvisioningStatusTestData.NON_EXISTENT_REQUEST_NUMBER
        )
        response = prov_status_client.get(url)

        assert response.status_code == ProvisioningStatusTestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existent requestNumber, got {response.status_code}. "
            f"Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_provisioning_status_without_token_returns_401(self) -> None:
        """
        A: GET provisioning-status without Bearer token returns 401.

        The GET action has [Authorize] (standard JWT bearer).
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            url = ProvisioningStatusTestData.get_provisioning_status_endpoint(
                ProvisioningStatusTestData.NON_EXISTENT_REQUEST_NUMBER
            )
            response = client.get(url)
            assert response.status_code == ProvisioningStatusTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()
