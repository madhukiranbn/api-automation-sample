"""
Test data for POST /api/tenants/validate-code.

KEY:        tenant|POST|/api/tenants/validate-code
Swagger:    https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Controller: TenantsController.ValidateCode([AllowAnonymous])
Request DTO: CheckTenantCodeRequest { Code: string? }
Response DTO: TenantCodeAvailabilityResponse { Available: bool }

CONTRACT_DRIFT CD-001:
  Swagger shows global Bearer security but controller has [AllowAnonymous].
  The endpoint is callable without a Bearer token. Do NOT assert 401 for
  unauthenticated requests.

SWAGGER_GAP SG-001:
  Swagger 200 has no response schema.
  Actual observed response (2026-09-10):
    { "success": true, "data": { "available": true }, "message": null, "errorCode": null }
  Backend returns ApiResponse<TenantCodeAvailabilityResponse> envelope.
  The `available` field is nested under `data`, not at the top level.
"""


class ValidateCodeTestData:
    """Test data constants for POST /api/tenants/validate-code."""

    # ------------------------------------------------------------------
    # Endpoint
    # ------------------------------------------------------------------

    ENDPOINT = "/api/tenants/validate-code"

    # ------------------------------------------------------------------
    # HTTP status codes (from Swagger contract)
    # ------------------------------------------------------------------

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404

    # NOTE_PP: Swagger documents only 200 for this endpoint.
    # AllowAnonymous (CD-001) means 401/403 are NOT expected for missing auth.
    # These status codes are retained for completeness; no auth-negative test
    # should assert 401/403 for this endpoint.

    # ------------------------------------------------------------------
    # Expected top-level response envelope fields
    # SWAGGER_GAP SG-001: observed from live API (2026-09-10).
    # Swagger documents no response schema for 200.
    # ------------------------------------------------------------------

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    # ------------------------------------------------------------------
    # Expected data fields
    # SWAGGER_GAP SG-001: from TenantCodeAvailabilityResponse DTO evidence.
    # ------------------------------------------------------------------

    EXPECTED_DATA_FIELDS = [
        "available",
    ]

    # ------------------------------------------------------------------
    # Response field names
    # ------------------------------------------------------------------

    RESPONSE_FIELD_AVAILABLE = "available"

    # ------------------------------------------------------------------
    # Request payloads
    # ------------------------------------------------------------------

    @staticmethod
    def get_valid_code_payload(code: str = "AUTOTEST-UNIQUE-CODE-XYZ") -> dict:
        """
        Return a valid CheckTenantCodeRequest payload with a likely-available code.

        Uses an unlikely-to-exist code so the response returns available=True.
        The exact value of `available` is not asserted as True/False since
        we cannot guarantee the QA environment state; we assert the field exists.
        """
        return {"code": code}

    @staticmethod
    def get_empty_code_payload() -> dict:
        """
        Return a payload with an empty string code.

        B-case: Code field has no [Required] annotation in CheckTenantCodeRequest.
        An empty string is a valid input per the DTO contract.
        Expected: 200 OK (no validation error).
        """
        return {"code": ""}

    @staticmethod
    def get_empty_body_payload() -> dict:
        """
        Return an empty body (no code field).

        B-case: Code field is nullable/optional per DTO.
        Expected: 200 OK (no validation error for missing field).
        """
        return {}

    @staticmethod
    def get_existing_code_payload() -> dict:
        """
        Return a payload with a code that is likely already taken in QA.

        NOTE_PP: We cannot guarantee which codes exist in QA, so this is
        used only to verify the response shape — not to assert available=False.
        Use a short, common-looking code that is likely registered.
        """
        return {"code": "DEMO"}
