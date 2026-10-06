"""
Test cases for POST /api/tenants/validate-code.

KEY:     tenant|POST|/api/tenants/validate-code
Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Tag:     Tenants
Owner:   Madhu Kiran
Branch:  tenant/tenants-madhu
Batch:   1

Swagger contract:
  Method:   POST
  Path:     /api/tenants/validate-code
  Auth:     Bearer (global Swagger security)
  Request:  CheckTenantCodeRequest { code: string? }
  Response: 200 OK (no schema documented in Swagger)

CONTRACT_DRIFT CD-001 (recorded in tenant-enriched.md):
  Swagger documents global Bearer security but the controller action has
  [AllowAnonymous]. The endpoint is callable without a Bearer token.
  -> Tests do NOT assert 401 for unauthenticated requests.
  -> Tests verify the endpoint works both with and without a Bearer token.

SWAGGER_GAP SG-001 (recorded in tenant-enriched.md):
  Swagger 200 has no response schema. Actual observed response (2026-09-10):
    { "success": true, "data": { "available": true }, "message": null, "errorCode": null }
  Backend returns ApiResponse<TenantCodeAvailabilityResponse> envelope.
  The `available` field is nested under `data`, not at the top level.
  Assertions use observed response shape (evidence-based, not invented).

Developer xUnit scenario reconciliation (TenantsControllerTests.cs):
  ValidateCode_ReturnsOkWithAvailable | H | { Code: "C1" } | 200 -> COVERED
    -> test_validate_code_returns_200

Additional scenarios from Swagger + DTO + controller analysis:
  H  - valid code string returns 200                          -> COVERED
  S  - response envelope fields present (SWAGGER_GAP SG-001) -> COVERED
  S  - data.available field is bool (SWAGGER_GAP SG-001)     -> COVERED
  B  - empty string code returns 200 (no [Required] on Code) -> COVERED
  B  - empty body (missing code field) returns 200            -> COVERED
  A  - no Bearer token returns 200 (AllowAnonymous CD-001)    -> COVERED
  A  - valid Bearer token also returns 200                    -> COVERED

Cleanup: NONE Ã¢â‚¬â€ read-only endpoint, no state change.
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
from test_data.tenant_service.validate_code_test_data import ValidateCodeTestData
from utils.validators import ResponseValidator


# ======================================================================
# Fixtures
# ======================================================================


@pytest.fixture(scope="function")
def tenant_client() -> Generator[APIClient, None, None]:
    """
    Create an authenticated Tenant Service API client.

    Uses TenantAuthService which authenticates via the same QA Frontend/BFF
    as other PickPro QA services (PICKPRO_USERNAME / PICKPRO_PASSWORD).
    """
    client = APIClient(base_url=config.base_url_tenant_qa)
    auth = TenantAuthService()

    try:
        token = auth.generate_token()
        client.set_auth_token(token)
        yield client
    finally:
        client.close()
        auth.close()


# ======================================================================
# Test class
# ======================================================================


class TestValidateCodeAPI:
    """
    Tests for POST /api/tenants/validate-code.

    KEY: tenant|POST|/api/tenants/validate-code

    This endpoint checks whether a given tenant code is available.
    It has [AllowAnonymous] in the controller despite Swagger showing
    global Bearer security (CONTRACT_DRIFT CD-001).
    Response schema is undocumented in Swagger (SWAGGER_GAP SG-001).
    """

    # ------------------------------------------------------------------
    # H -- Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_validate_code_returns_200(
        self,
        tenant_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: POST /api/tenants/validate-code with a valid code string returns 200.

        Developer xUnit scenario: ValidateCode_ReturnsOkWithAvailable -> COVERED.
        Uses an authenticated client (Bearer token present).
        """
        payload = ValidateCodeTestData.get_valid_code_payload()
        response = tenant_client.post(
            ValidateCodeTestData.ENDPOINT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ValidateCodeTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data.get("success") is True
        assert isinstance(json_data.get("data"), dict)

    # ------------------------------------------------------------------
    # S -- Schema / contract assertion
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_validate_code_response_envelope_fields(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        S: Response body contains all expected ApiResponse envelope fields.

        SWAGGER_GAP SG-001: Swagger documents no response schema for 200.
        Envelope shape observed from live API (2026-09-10):
          { "success": true, "data": {...}, "message": null, "errorCode": null }
        Assertions are evidence-based (observed + DTO evidence).
        TODO_PP: Remove SWAGGER_GAP annotation once Swagger is updated.
        """
        payload = ValidateCodeTestData.get_valid_code_payload()
        response = tenant_client.post(
            ValidateCodeTestData.ENDPOINT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ValidateCodeTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in ValidateCodeTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"SWAGGER_GAP SG-001: Expected top-level field '{field}' "
                f"missing from response. Response keys: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_validate_code_response_contains_available_field(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        S: Response data contains the `available` field (bool).

        SWAGGER_GAP SG-001: Swagger documents no response schema for 200.
        The `available` field is asserted from TenantCodeAvailabilityResponse
        DTO evidence (backend source, read-only).
        Observed: { "data": { "available": true } } (2026-09-10).
        TODO_PP: Remove SWAGGER_GAP annotation once Swagger is updated.
        """
        payload = ValidateCodeTestData.get_valid_code_payload()
        response = tenant_client.post(
            ValidateCodeTestData.ENDPOINT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ValidateCodeTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert "data" in json_data, (
            "SWAGGER_GAP SG-001: Expected ApiResponse envelope with 'data' key. "
            f"Response keys: {list(json_data.keys())}"
        )

        data = json_data["data"]

        assert isinstance(data, dict), (
            f"Expected 'data' to be a dict, got {type(data).__name__}: {data}"
        )

        for field in ValidateCodeTestData.EXPECTED_DATA_FIELDS:
            assert field in data, (
                f"SWAGGER_GAP SG-001: Expected '{field}' field in response data "
                f"per TenantCodeAvailabilityResponse DTO. "
                f"data keys: {list(data.keys())}"
            )

        assert isinstance(data[ValidateCodeTestData.RESPONSE_FIELD_AVAILABLE], bool), (
            f"Expected '{ValidateCodeTestData.RESPONSE_FIELD_AVAILABLE}' to be a bool, "
            f"got {type(data[ValidateCodeTestData.RESPONSE_FIELD_AVAILABLE]).__name__}"
        )

    # ------------------------------------------------------------------
    # B -- Boundary: empty string code (no [Required] on Code field)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_validate_code_empty_string_returns_200(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: POST with code="" returns 200.

        CheckTenantCodeRequest.Code has no [Required] annotation.
        An empty string is accepted per the DTO contract.
        """
        payload = ValidateCodeTestData.get_empty_code_payload()
        response = tenant_client.post(
            ValidateCodeTestData.ENDPOINT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ValidateCodeTestData.STATUS_OK,
        )
        ResponseValidator.validate_json_response(response)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_validate_code_empty_body_returns_200(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        B: POST with empty body (no code field) returns 200.

        CheckTenantCodeRequest.Code is nullable/optional per DTO.
        Missing field is accepted without validation error.
        """
        payload = ValidateCodeTestData.get_empty_body_payload()
        response = tenant_client.post(
            ValidateCodeTestData.ENDPOINT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ValidateCodeTestData.STATUS_OK,
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # A -- Auth: AllowAnonymous verification (CONTRACT_DRIFT CD-001)
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.positive
    def test_validate_code_without_bearer_token_returns_200(
        self,
    ) -> None:
        """
        A (CONTRACT_DRIFT CD-001): POST without Bearer token returns 200.

        The controller has [AllowAnonymous] despite Swagger showing global
        Bearer security. This test verifies the deployed behavior matches
        the backend implementation (AllowAnonymous), not the Swagger security hint.

        CONTRACT_DRIFT CD-001: Swagger global Bearer vs [AllowAnonymous] controller.
        Expected behavior: 200 OK without any auth header.
        Do NOT assert 401/403 here Ã¢â‚¬â€ AllowAnonymous means unauthenticated is valid.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)

        try:
            payload = ValidateCodeTestData.get_valid_code_payload()
            response = client.post(
                ValidateCodeTestData.ENDPOINT,
                json=payload,
            )

            # CONTRACT_DRIFT CD-001: AllowAnonymous -> 200 expected, NOT 401/403.
            assert response.status_code == ValidateCodeTestData.STATUS_OK, (
                f"CONTRACT_DRIFT CD-001: Expected 200 for AllowAnonymous endpoint "
                f"without Bearer token, got {response.status_code}. "
                f"Response: {response.text[:300]}"
            )
            ResponseValidator.validate_json_response(response)

        finally:
            client.close()

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.positive
    def test_validate_code_with_bearer_token_also_returns_200(
        self,
        tenant_client: APIClient,
    ) -> None:
        """
        A: POST with a valid Bearer token also returns 200.

        Both authenticated and unauthenticated requests work because of
        [AllowAnonymous] (CONTRACT_DRIFT CD-001). Verifies that providing
        a valid token does not break the endpoint.
        """
        payload = ValidateCodeTestData.get_valid_code_payload()
        response = tenant_client.post(
            ValidateCodeTestData.ENDPOINT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ValidateCodeTestData.STATUS_OK,
        )
        ResponseValidator.validate_json_response(response)
