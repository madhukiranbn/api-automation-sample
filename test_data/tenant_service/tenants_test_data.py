"""
Test data for Tenant Onboarding Service - Tenants controller.

Batch 1 KEYs covered by this module:
  tenant|GET|/api/tenants
  tenant|POST|/api/tenants
  tenant|POST|/api/tenants/draft
  tenant|GET|/api/tenants/{id}
  tenant|DELETE|/api/tenants/{id}
  tenant|GET|/api/tenants/{requestnumber}
  tenant|GET|/api/tenants/{requestnumber}/status
  tenant|PATCH|/api/tenants/{requestnumber}/checklist

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Owner:   Madhu
Branch:  tenant/tenants-madhu

SWAGGER_GAP SG-002:
  GET /api/tenants 200 response is not documented in Swagger schema.
  Observed from backend controller: returns object with keys:
    data (array), total (int), page (int), pageSize (int), totalPages (int), statusCounts (object)

SWAGGER_GAP SG-003:
  POST /api/tenants 201 response is not documented in Swagger schema.
  Backend returns BuildCreateEchoPayload() which includes: id, tenantName, tenantCode,
  status, createdBy, createdDate, etc.

SWAGGER_GAP SG-004:
  POST /api/tenants/draft 201 response is not documented in Swagger schema.
  Same BuildCreateEchoPayload() shape as POST /api/tenants.

SWAGGER_GAP SG-005:
  GET /api/tenants/{id} 200 response documented as ApiResponse<TenantOnboardingResponse>.
  Observed envelope: { success: bool, data: {...}, message: string|null, errorCode: string|null }

SWAGGER_GAP SG-006:
  GET /api/tenants/{requestNumber} 200 response is not documented in Swagger schema.
  Backend returns TenantRequestResponse directly (no ApiResponse wrapper).

SWAGGER_GAP SG-007:
  GET /api/tenants/{requestNumber}/status 200 response is not documented in Swagger schema.
  Backend returns TenantRequestResponse via GetUiByRequestNumberAsync.

SWAGGER_GAP SG-008:
  PATCH /api/tenants/{requestNumber}/checklist 200 response is not documented in Swagger schema.
  Backend returns TenantRequestResponse.
"""

import uuid


class TenantsTestData:
    """Test data constants for Tenants controller endpoints."""

    # ------------------------------------------------------------------
    # Automation namespace prefix
    # ------------------------------------------------------------------
    # NOTE_PP: All automation-created resources use this prefix so they
    # can be identified and cleaned up. Never delete resources not
    # created by the current automation lifecycle.
    AUTO_PREFIX = "AUTO"

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------
    ENDPOINT_TENANTS = "/api/tenants"
    ENDPOINT_TENANTS_DRAFT = "/api/tenants/draft"
    ENDPOINT_TENANTS_BY_ID = "/api/tenants/{id}"
    ENDPOINT_TENANTS_BY_REQUEST_NUMBER = "/api/tenants/{requestNumber}"
    ENDPOINT_TENANTS_STATUS = "/api/tenants/{requestNumber}/status"
    ENDPOINT_TENANTS_CHECKLIST = "/api/tenants/{requestNumber}/checklist"

    # ------------------------------------------------------------------
    # HTTP status codes (from Swagger contract)
    # ------------------------------------------------------------------
    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404

    # ------------------------------------------------------------------
    # GET /api/tenants - expected response envelope fields
    # SWAGGER_GAP SG-002: observed from backend controller source.
    # ------------------------------------------------------------------
    GET_LIST_EXPECTED_FIELDS = [
        "data",
        "total",
        "page",
        "pageSize",
        "totalPages",
        "statusCounts",
    ]

    # ------------------------------------------------------------------
    # GET /api/tenants - expected item fields in each data[] element
    # TenantRequestResponse DTO fields (read-only backend evidence).
    # SWAGGER_GAP SG-002: item schema inferred from DTO + observed QA response.
    # Sourced from: gourav-dev comparison (2026-09-30).
    # ------------------------------------------------------------------
    GET_LIST_ITEM_FIELDS = [
        "id",
        "tenantName",
        "tenantCode",
        "status",
        "owner",
        "createdBy",
        "createdDate",
    ]

    # ------------------------------------------------------------------
    # POST /api/tenants and POST /api/tenants/draft
    # expected response echo payload fields
    # SWAGGER_GAP SG-003/SG-004: observed from BuildCreateEchoPayload().
    # ------------------------------------------------------------------
    CREATE_RESPONSE_EXPECTED_FIELDS = [
        "id",
        "status",
        "createdBy",
    ]

    # ------------------------------------------------------------------
    # GET /api/tenants/{id} - ApiResponse<TenantOnboardingResponse>
    # SWAGGER_GAP SG-005: envelope wrapper observed from backend.
    # ------------------------------------------------------------------
    GET_BY_ID_ENVELOPE_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    # TenantOnboardingResponse fields (from DTO, read-only backend evidence)
    TENANT_ONBOARDING_RESPONSE_FIELDS = [
        "id",
        "requestNumber",
        "legalName",
        "tenantCode",
        "onboardingStatusCode",
        "createdBy",
        "createdDate",
    ]

    # ------------------------------------------------------------------
    # GET /api/tenants/{requestNumber} and /status
    # TenantRequestResponse fields (from DTO, read-only backend evidence)
    # SWAGGER_GAP SG-006/SG-007
    # ------------------------------------------------------------------
    TENANT_REQUEST_RESPONSE_FIELDS = [
        "id",
        "tenantName",
        "status",
    ]

    # ------------------------------------------------------------------
    # PATCH /api/tenants/{requestNumber}/checklist
    # SWAGGER_GAP SG-008
    # ------------------------------------------------------------------
    CHECKLIST_RESPONSE_FIELDS = [
        "id",
        "status",
    ]

    # ------------------------------------------------------------------
    # Request payload builders
    # ------------------------------------------------------------------

    @staticmethod
    def unique_code(run_id: str = "") -> str:
        """
        Generate a unique automation-owned tenant code.

        Uses AUTO_<run_id>_<short_uuid> pattern to ensure uniqueness
        and identify automation-created resources for cleanup.
        """
        short_id = str(uuid.uuid4()).replace("-", "")[:8].upper()
        if run_id:
            return f"AUTO-{run_id}-{short_id}"
        return f"AUTO-{short_id}"

    @staticmethod
    def get_create_tenant_payload(run_id: str = "") -> dict:
        """
        Return a minimal valid CreateTenantOnboardingRequest payload.

        All fields are optional per DTO (no [Required] annotations).
        Uses automation-owned unique code to avoid conflicts.
        The status defaults to 'Draft' on creation.
        """
        code = TenantsTestData.unique_code(run_id)
        return {
            "legalName": f"Auto Test Tenant {code}",
            "tenantName": f"Auto Test Tenant {code}",
            "tenantCode": code,
            "subscription": "Standard",
            "tenantType": "Customer",
            "adminFirstName": "Auto",
            "adminLastName": "Test",
            "adminEmail": f"auto.test.{code.lower()}@automation.test",
            "adminUsername": f"autotest_{code.lower()}",
            "environment": "Production",
            "region": "US-EAST",
        }

    @staticmethod
    def get_create_draft_payload(run_id: str = "") -> dict:
        """
        Return a minimal valid CreateTenantOnboardingRequest payload for draft.

        POST /api/tenants/draft uses the same DTO as POST /api/tenants.
        Only legalName is supplied - all other fields are optional.
        """
        code = TenantsTestData.unique_code(run_id)
        return {
            "legalName": f"Auto Draft Tenant {code}",
            "tenantName": f"Auto Draft Tenant {code}",
            "tenantCode": code,
        }

    @staticmethod
    def get_empty_draft_payload() -> dict:
        """
        Return an empty body for draft creation.

        POST /api/tenants/draft accepts empty/null fields (wizard launch).
        Expected: 201 Created.
        """
        return {}

    @staticmethod
    def get_duplicate_code_payload(existing_code: str) -> dict:
        """
        Return a payload that reuses an existing tenant code.

        Used for C-case (conflict): POST /api/tenants with a code that
        already exists should return 400.
        """
        return {
            "legalName": "Duplicate Code Test",
            "tenantName": "Duplicate Code Test",
            "tenantCode": existing_code,
        }

    @staticmethod
    def get_checklist_payload(items: list = None) -> dict:
        """
        Return a valid UpdateChecklistRequest payload.

        PATCH /api/tenants/{requestNumber}/checklist
        UpdateChecklistRequest.Checklist is a list of ChecklistItemDto.
        """
        if items is None:
            items = [
                {"label": "Database Setup", "checked": True},
                {"label": "Application Deployment", "checked": False},
                {"label": "User Configuration", "checked": False},
            ]
        return {"checklist": items}

    @staticmethod
    def get_empty_checklist_payload() -> dict:
        """Return an empty checklist payload (valid - empty list is accepted)."""
        return {"checklist": []}

    # ------------------------------------------------------------------
    # GET /api/tenants query param helpers
    # ------------------------------------------------------------------

    @staticmethod
    def get_list_default_params() -> dict:
        """Return default query parameters for GET /api/tenants."""
        return {"page": 1, "pageSize": 10}

    @staticmethod
    def get_list_page2_params() -> dict:
        """Return page 2 params for pagination boundary test."""
        return {"page": 2, "pageSize": 5}

    @staticmethod
    def get_list_status_filter_params(status: str = "Draft") -> dict:
        """Return params with status filter."""
        return {"page": 1, "pageSize": 10, "status": status}

    @staticmethod
    def get_list_search_params(search: str) -> dict:
        """Return params with search term."""
        return {"page": 1, "pageSize": 10, "search": search}

    @staticmethod
    def get_list_sort_params(sort_by: str = "tenantName", sort_dir: str = "asc") -> dict:
        """Return params with sort options."""
        return {"page": 1, "pageSize": 10, "sortBy": sort_by, "sortDir": sort_dir}

    @staticmethod
    def get_list_on_hold_filter_params() -> dict:
        """
        Return params with On-Hold status filter.

        NOTE_PP: Controller normalizes 'On-Hold' -> 'OnHold' before service call.
        The API accepts 'On-Hold' (UI-friendly form). This exercises the normalization.
        """
        return {"page": 1, "pageSize": 10, "status": "On-Hold"}

    # ------------------------------------------------------------------
    # Non-existent / invalid resource identifiers
    # ------------------------------------------------------------------

    # A well-formed GUID that is guaranteed not to exist in QA
    NON_EXISTENT_GUID = "00000000-0000-0000-0000-000000000001"

    # A request number that is guaranteed not to exist in QA
    NON_EXISTENT_REQUEST_NUMBER = "REQ-AUTO-NONEXISTENT-99999"
