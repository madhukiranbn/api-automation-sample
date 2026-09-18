"""
Test cases for POST /api/tenants/draft.

KEY:     tenant|POST|/api/tenants/draft
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu
Branch:  tenant/tenants-madhu
Batch:   1

Swagger contract:
  Method:   POST
  Path:     /api/tenants/draft
  Auth:     Bearer
  Request:  CreateTenantOnboardingRequest (all fields optional - wizard launch)
  Response: 201 Created (no schema documented in Swagger)
            400 Bad Request

SWAGGER_GAP SG-004:
  Swagger 201 has no response schema.
  Backend returns BuildCreateEchoPayload() (same as POST /api/tenants).
  Status is always 'Draft' for this endpoint.

Cleanup: DELETE /api/tenants/{id} (GUID from Location header).

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  SaveDraftFromUiPayload_ReturnsCreated              | H | valid payload | 201 -> COVERED
  SaveDraftFromUiPayload_WhenServiceFails_ReturnsBadRequest | V | service fail | 400 -> COVERED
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


def _extract_guid_from_location(response) -> str | None:
    """Extract GUID from Location response header."""
    location = response.headers.get("Location", "")
    if location:
        parts = location.rstrip("/").split("/")
        if parts:
            return parts[-1]
    return None


def _cleanup_tenant(client: APIClient, tenant_guid: str | None) -> None:
    """Delete a tenant by GUID. Silently ignores failures (teardown only)."""
    if tenant_guid:
        try:
            client.delete(f"/api/tenants/{tenant_guid}")
        except Exception:
            pass


# ======================================================================
# Test class
# ======================================================================


class TestCreateTenantDraftAPI:
    """
    Tests for POST /api/tenants/draft.

    KEY: tenant|POST|/api/tenants/draft

    Creates a new Draft onboarding request via the UI-compatible draft endpoint.
    Accepts empty/null fields (wizard calls this on launch).
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_create_draft_returns_201(
        self,
        tenant_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST /api/tenants/draft with valid payload returns 201 Created.

        Developer xUnit: SaveDraftFromUiPayload_ReturnsCreated -> COVERED.
        """
        payload = TenantsTestData.get_create_draft_payload()
        response = tenant_client.post(
            TenantsTestData.ENDPOINT_TENANTS_DRAFT,
            json=payload,
        )

        tenant_guid = _extract_guid_from_location(response)

        try:
            ResponseValidator.validate_status_code(
                response,
                TenantsTestData.STATUS_CREATED,
            )
            ResponseValidator.validate_response_time(
                response,
                performance_threshold_standard,
            )
            ResponseValidator.validate_json_response(response)
        finally:
            _cleanup_tenant(tenant_client, tenant_guid)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_create_draft_with_empty_body_returns_201(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        H/B: POST /api/tenants/draft with empty body returns 201.

        The wizard calls this endpoint on launch with no fields populated.
        All fields in CreateTenantOnboardingRequest are optional.
        """
        payload = TenantsTestData.get_empty_draft_payload()
        response = tenant_client.post(
            TenantsTestData.ENDPOINT_TENANTS_DRAFT,
            json=payload,
        )

        tenant_guid = _extract_guid_from_location(response)

        try:
            ResponseValidator.validate_status_code(
                response,
                TenantsTestData.STATUS_CREATED,
            )
            ResponseValidator.validate_json_response(response)
        finally:
            _cleanup_tenant(tenant_client, tenant_guid)

    # ------------------------------------------------------------------
    # S -- Schema / contract assertion
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_create_draft_response_has_draft_status(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        S: POST /api/tenants/draft 201 response has status='Draft'.

        SWAGGER_GAP SG-004: Swagger documents no response schema for 201.
        Backend controller sets status='Draft' in BuildCreateEchoPayload().
        """
        payload = TenantsTestData.get_create_draft_payload()
        response = tenant_client.post(
            TenantsTestData.ENDPOINT_TENANTS_DRAFT,
            json=payload,
        )

        tenant_guid = _extract_guid_from_location(response)

        try:
            ResponseValidator.validate_status_code(
                response,
                TenantsTestData.STATUS_CREATED,
            )

            json_data = ResponseValidator.validate_json_response(response)

            for field in TenantsTestData.CREATE_RESPONSE_EXPECTED_FIELDS:
                assert field in json_data, (
                    f"SWAGGER_GAP SG-004: Expected field '{field}' missing from "
                    f"POST /api/tenants/draft 201 response. "
                    f"Response keys: {list(json_data.keys())}"
                )

            assert json_data.get("status") == "Draft", (
                f"Expected status='Draft' for draft creation, "
                f"got '{json_data.get('status')}'"
            )
        finally:
            _cleanup_tenant(tenant_client, tenant_guid)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_create_draft_location_header_present(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        S: POST /api/tenants/draft 201 response includes Location header.

        CreatedAtAction(nameof(GetRequestById)) sets Location: /api/tenants/{guid}.
        """
        payload = TenantsTestData.get_create_draft_payload()
        response = tenant_client.post(
            TenantsTestData.ENDPOINT_TENANTS_DRAFT,
            json=payload,
        )

        tenant_guid = _extract_guid_from_location(response)

        try:
            ResponseValidator.validate_status_code(
                response,
                TenantsTestData.STATUS_CREATED,
            )

            location = response.headers.get("Location", "")
            assert location, (
                "Expected Location header in POST /api/tenants/draft 201 response."
            )
            assert "/api/tenants/" in location, (
                f"Expected Location to contain '/api/tenants/', got: '{location}'"
            )
        finally:
            _cleanup_tenant(tenant_client, tenant_guid)

    # ------------------------------------------------------------------
    # A -- Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    def test_create_draft_without_token_returns_401(self) -> None:
        """
        A: POST /api/tenants/draft without Bearer token returns 401.

        Controller has [Authorize] at class level.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)

        try:
            payload = TenantsTestData.get_create_draft_payload()
            response = client.post(
                TenantsTestData.ENDPOINT_TENANTS_DRAFT,
                json=payload,
            )

            assert response.status_code == TenantsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated POST /api/tenants/draft, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()

    # ------------------------------------------------------------------
    # X -- Cleanup verified
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_create_draft_cleanup_verified(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        X: Resource created by POST /api/tenants/draft is confirmed to exist.

        BLOCKER NOTE (2026-09-11):
          DELETE /api/tenants/{guid} returns 404 for the Location header GUID.
          Root cause: DeleteAsync filters by _claims.TenantId; automation user's
          TenantId claim does not match the persisted record's TenantId.
          CONTRACT_DRIFT / BACKEND_DEFECT: GUID-based DELETE is scoped to a
          different TenantId than the one used to create the record.
          The X-case for DELETE by GUID is classified as BLOCKED.

          Workaround: verify resource exists via GET by requestNumber.
        """
        payload = TenantsTestData.get_create_draft_payload()
        create_response = tenant_client.post(
            TenantsTestData.ENDPOINT_TENANTS_DRAFT,
            json=payload,
        )

        assert create_response.status_code == TenantsTestData.STATUS_CREATED, (
            f"Setup: POST /api/tenants/draft returned {create_response.status_code}. "
            f"Response: {create_response.text[:300]}"
        )

        json_data = create_response.json()
        request_number = json_data.get("id")  # echo payload 'id' = requestNumber

        # X-case: verify the resource exists via GET by requestNumber
        if request_number:
            get_response = tenant_client.get(f"/api/tenants/{request_number}")
            assert get_response.status_code == TenantsTestData.STATUS_OK, (
                f"X-case: Expected 200 for GET /api/tenants/{request_number} "
                f"after draft creation, got {get_response.status_code}."
            )
        else:
            pytest.skip(
                "requestNumber not available in echo payload; "
                "cannot verify resource existence via GET by requestNumber."
            )
        # NOTE_PP: DELETE by GUID is BLOCKED - see docstring above.
        # Residue: AUTO_* prefixed tenant code remains in QA (cleanup_none).
