"""
Test data for Tenant Onboarding Service - Tenants controller Batch 2.

Batch 2 KEYs covered by this module:
  tenant|PUT|/api/tenants/draft/{id}
  tenant|PUT|/api/tenants/{id}
  tenant|PUT|/api/tenants/{requestnumber}
  tenant|POST|/api/tenants/{requestnumber}/submit
  tenant|POST|/api/tenants/{requestnumber}/return-draft
  tenant|PATCH|/api/tenants/{requestnumber}/prov-notes
  tenant|POST|/api/tenants/{requestnumber}/approve
  tenant|POST|/api/tenants/{requestnumber}/cancel

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Owner:   Madhu
Branch:  tenant/tenants-madhu

SWAGGER_GAP SG-009:
  PUT /api/tenants/draft/{id} 200 response is not documented in Swagger schema.
  Backend returns BuildUpdateEchoPayload() with: id, tenantName, tenantCode, status, etc.

SWAGGER_GAP SG-010:
  PUT /api/tenants/{id} 200 response documented as ApiResponse<TenantOnboardingResponse>.
  BLOCKED by CD-002 (TenantId scoping — same as GET/DELETE by GUID).

SWAGGER_GAP SG-011:
  PUT /api/tenants/{requestNumber} 200 response documented as ApiResponse<TenantOnboardingResponse>.
  Backend returns BuildUpdateEchoPayload() (not wrapped in ApiResponse envelope).

SWAGGER_GAP SG-012:
  POST /api/tenants/{requestNumber}/submit 200 response documented as TenantRequestResponse.
  No schema in Swagger. Backend returns TenantRequestResponse directly.

SWAGGER_GAP SG-013:
  POST /api/tenants/{requestNumber}/return-draft 200 response not documented in Swagger.
  Backend returns TenantRequestResponse directly.

SWAGGER_GAP SG-014:
  PATCH /api/tenants/{requestNumber}/prov-notes 200 response not documented in Swagger.
  Backend returns TenantRequestResponse directly.

SWAGGER_GAP SG-015:
  POST /api/tenants/{requestNumber}/approve 200 response documented as TenantRequestResponse.
  No schema in Swagger.

SWAGGER_GAP SG-016:
  POST /api/tenants/{requestNumber}/cancel 200 response not documented in Swagger.
  Backend returns TenantRequestResponse directly.
"""

import uuid


class TenantsBatch2TestData:
    """Test data constants for Tenants controller Batch 2 endpoints."""

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------
    ENDPOINT_UPDATE_DRAFT = "/api/tenants/draft/{id}"
    ENDPOINT_UPDATE_BY_ID = "/api/tenants/{id}"
    ENDPOINT_UPDATE_BY_REQUEST_NUMBER = "/api/tenants/{requestNumber}"
    ENDPOINT_SUBMIT = "/api/tenants/{requestNumber}/submit"
    ENDPOINT_RETURN_DRAFT = "/api/tenants/{requestNumber}/return-draft"
    ENDPOINT_PROV_NOTES = "/api/tenants/{requestNumber}/prov-notes"
    ENDPOINT_APPROVE = "/api/tenants/{requestNumber}/approve"
    ENDPOINT_CANCEL = "/api/tenants/{requestNumber}/cancel"

    # ------------------------------------------------------------------
    # HTTP status codes
    # ------------------------------------------------------------------
    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_NOT_FOUND = 404

    # ------------------------------------------------------------------
    # Expected response fields
    # SWAGGER_GAP SG-009 through SG-016
    # ------------------------------------------------------------------

    # PUT /api/tenants/draft/{id} and PUT /api/tenants/{requestNumber}
    # BuildUpdateEchoPayload() fields
    UPDATE_ECHO_FIELDS = [
        "id",
        "status",
    ]

    # Lifecycle action response fields (TenantRequestResponse)
    LIFECYCLE_RESPONSE_FIELDS = [
        "id",
        "status",
    ]

    # ------------------------------------------------------------------
    # Non-existent identifiers
    # ------------------------------------------------------------------
    NON_EXISTENT_GUID = "00000000-0000-0000-0000-000000000001"
    NON_EXISTENT_REQUEST_NUMBER = "REQ-AUTO-NONEXISTENT-99999"

    # ------------------------------------------------------------------
    # Request payload builders
    # ------------------------------------------------------------------

    @staticmethod
    def unique_code(run_id: str = "") -> str:
        """Generate a unique automation-owned tenant code."""
        short_id = str(uuid.uuid4()).replace("-", "")[:8].upper()
        if run_id:
            return f"AUTO-{run_id}-{short_id}"
        return f"AUTO-{short_id}"

    @staticmethod
    def get_create_payload(run_id: str = "") -> dict:
        """Return a minimal CreateTenantOnboardingRequest payload for setup."""
        code = TenantsBatch2TestData.unique_code(run_id)
        return {
            "legalName": f"Auto Test Tenant {code}",
            "tenantName": f"Auto Test Tenant {code}",
            "tenantCode": code,
            "subscription": "Standard",
            "tenantType": "Customer",
            "environment": "Production",
            "region": "US-EAST",
        }

    @staticmethod
    def get_update_payload(updated_name: str = None) -> dict:
        """
        Return a minimal UpdateTenantOnboardingRequest payload.

        All fields are optional per DTO. Only supplies tenantName to
        verify the update is applied.
        """
        if updated_name is None:
            updated_name = f"Auto Updated {TenantsBatch2TestData.unique_code()}"
        return {
            "tenantName": updated_name,
            "onboardingNotes": "Updated by automation test",
        }

    @staticmethod
    def get_update_draft_payload(updated_name: str = None) -> dict:
        """
        Return a minimal CreateTenantOnboardingRequest payload for PUT /draft/{id}.

        PUT /api/tenants/draft/{id} uses CreateTenantOnboardingRequest (same as POST).
        """
        if updated_name is None:
            updated_name = f"Auto Draft Updated {TenantsBatch2TestData.unique_code()}"
        return {
            "tenantName": updated_name,
            "legalName": updated_name,
            "onboardingNotes": "Draft updated by automation test",
        }

    @staticmethod
    def get_return_draft_payload() -> dict:
        """
        Return a ReturnToDraftRequest payload.

        ReturnToDraftRequest { reason: string }
        """
        return {"reason": "Automation test: returning to draft for re-verification"}

    @staticmethod
    def get_prov_notes_payload(notes: str = None) -> dict:
        """
        Return a SaveProvisioningNotesRequest payload.

        SaveProvisioningNotesRequest { notes: string }
        """
        if notes is None:
            notes = "Automation test provisioning notes"
        return {"notes": notes}

    @staticmethod
    def get_approve_payload(notes: str = None) -> dict:
        """
        Return an ApproveRequest payload.

        ApproveRequest { notes: string? } — notes is optional.
        """
        return {"notes": notes or "Automation test approval"}

    @staticmethod
    def get_cancel_payload() -> dict:
        """
        Return a CancelRequest payload.

        CancelRequest { reason: string, additionalReason: string?, notes: string }
        """
        return {
            "reason": "Automation test cancellation",
            "additionalReason": None,
            "notes": "Cancelled by automation test lifecycle",
        }

    @staticmethod
    def get_update_draft_payload_with_status(status: str) -> dict:
        """
        Return a CreateTenantOnboardingRequest payload for PUT /draft/{id} that
        explicitly includes the status field.

        BACKEND CHANGE (commit 40f7c0b, 2026-12-10):
          updateRequest.Status = "Draft" was commented out in UpdateDraftFromUiPayload.
          The echo response now resolves status as request.Status ?? persisted.OnboardingStatusCode.
          This builder supplies status so the passthrough behaviour can be asserted.
        """
        updated_name = f"Auto Draft Updated {TenantsBatch2TestData.unique_code()}"
        return {
            "tenantName": updated_name,
            "legalName": updated_name,
            "status": status,
            "onboardingNotes": "Draft updated by automation test (status passthrough)",
        }

    @staticmethod
    def get_update_draft_payload_with_submitted_by(submitted_by: str) -> dict:
        """
        Return a CreateTenantOnboardingRequest payload for PUT /draft/{id} that
        explicitly includes the submittedBy field.

        BACKEND CHANGE (commit 40f7c0b, 2026-12-10):
          updateRequest.SubmittedBy = null and updateRequest.SubmittedDate = null were
          commented out in UpdateDraftFromUiPayload. The echo response now resolves:
            submittedBy   = request.SubmittedBy  ?? persisted.SubmittedBy
            submittedDate = request.SubmittedDate ?? persisted.SubmittedDate
          This builder supplies submittedBy so the passthrough behaviour can be asserted.
        """
        updated_name = f"Auto Draft Updated {TenantsBatch2TestData.unique_code()}"
        return {
            "tenantName": updated_name,
            "legalName": updated_name,
            "submittedBy": submitted_by,
            "onboardingNotes": "Draft updated by automation test (submittedBy passthrough)",
        }
