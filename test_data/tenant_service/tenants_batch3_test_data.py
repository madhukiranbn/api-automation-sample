"""
Test data for Tenant Onboarding Service - Tenants controller Batch 3.

Batch 3 KEYs (current state 2026-10-09):
  tenant|POST|/api/tenants/{requestnumber}/hold              -> AUTOMATED_VERIFIED
  tenant|POST|/api/tenants/{requestnumber}/resume            -> AUTOMATED_VERIFIED
  tenant|POST|/api/tenants/{requestnumber}/provision         -> PARTIAL (triggers GitHub Actions/external infra)
  tenant|POST|/api/tenants/{requestnumber}/retry             -> PARTIAL (requires Provisioning state)
  tenant|POST|/api/tenants/{requestnumber}/mark-ready        -> AUTOMATED_VERIFIED (Draft->Ready validated in QA)
  tenant|POST|/api/tenants/{requestnumber}/mark-failed       -> AUTOMATED_VERIFIED (Draft->Failed validated in QA)
  tenant|POST|/api/tenants/{requestnumber}/mark-live         -> AUTOMATED_VERIFIED (Draft->Ready->Live lifecycle)
  tenant|POST|/api/tenants/{requestnumber}/verify-customer-login -> PARTIAL (requires provisioned credentials)

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Owner:   Madhu
Branch:  tenant/tenants-madhu

SAFETY NOTE - PROVISION BLOCKER:
  POST /api/tenants/{requestNumber}/provision
  Swagger summary: "Triggers the GitHub Actions tenant-provisioning workflow for
  the given onboarding request and waits for the GitHub API response."
  This endpoint provisions real infrastructure. Automation cannot safely execute
  this without confirmed environment isolation and cleanup capability.
  retry and provision remain PARTIAL due to this constraint.

RECONCILIATION NOTE (2026-09-16 -> 2026-10-09):
  mark-ready: Originally BLOCKED (assumed Provisioning required). Reconciliation
    with latest backend code confirmed Draft->Ready is valid (no Provisioning guard).
    QA validated: Draft -> mark-ready -> 200 / Ready. Now AUTOMATED_VERIFIED.
  mark-failed: Originally BLOCKED (assumed Provisioning required). Reconciliation
    confirmed Draft->Failed is valid. QA validated: Draft -> mark-failed -> 200 / Failed.
    Now AUTOMATED_VERIFIED.
  mark-live: Originally BLOCKED (assumed Provisioning->Ready required). Unblocked
    because mark-ready is now achievable without external infra. Lifecycle:
    Draft -> mark-ready -> mark-live -> 200 / Live. Now AUTOMATED_VERIFIED (2026-10-09).

SWAGGER_GAP SG-017: POST /api/tenants/{requestNumber}/hold — no 200 schema
SWAGGER_GAP SG-018: POST /api/tenants/{requestNumber}/resume — no 200 schema
SWAGGER_GAP SG-019: POST /api/tenants/{requestNumber}/provision — PARTIAL (external infra)
SWAGGER_GAP SG-020: POST /api/tenants/{requestNumber}/retry — PARTIAL (Provisioning prereq)
SWAGGER_GAP SG-021: POST /api/tenants/{requestNumber}/mark-ready — AUTOMATED_VERIFIED
SWAGGER_GAP SG-022: POST /api/tenants/{requestNumber}/mark-failed — AUTOMATED_VERIFIED
SWAGGER_GAP SG-023: POST /api/tenants/{requestNumber}/mark-live — AUTOMATED_VERIFIED (2026-10-09)
SWAGGER_GAP SG-024: POST /api/tenants/{requestNumber}/verify-customer-login — PARTIAL
"""

import uuid


class TenantsBatch3TestData:
    """Test data constants for Tenants controller Batch 3 endpoints."""

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------
    ENDPOINT_HOLD = "/api/tenants/{requestNumber}/hold"
    ENDPOINT_RESUME = "/api/tenants/{requestNumber}/resume"
    ENDPOINT_PROVISION = "/api/tenants/{requestNumber}/provision"
    ENDPOINT_RETRY = "/api/tenants/{requestNumber}/retry"
    ENDPOINT_MARK_READY = "/api/tenants/{requestNumber}/mark-ready"
    ENDPOINT_MARK_FAILED = "/api/tenants/{requestNumber}/mark-failed"
    ENDPOINT_MARK_LIVE = "/api/tenants/{requestNumber}/mark-live"
    ENDPOINT_VERIFY_CUSTOMER_LOGIN = "/api/tenants/{requestNumber}/verify-customer-login"

    # ------------------------------------------------------------------
    # HTTP status codes
    # ------------------------------------------------------------------
    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_NOT_FOUND = 404

    # ------------------------------------------------------------------
    # Expected response fields (TenantRequestResponse)
    # ------------------------------------------------------------------
    LIFECYCLE_RESPONSE_FIELDS = ["id", "status"]

    # ------------------------------------------------------------------
    # Non-existent identifiers
    # ------------------------------------------------------------------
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
        code = TenantsBatch3TestData.unique_code(run_id)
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
    def get_hold_payload() -> dict:
        """
        Return a PlaceOnHoldRequest payload.

        PlaceOnHoldRequest { reason: string, additionalReason: string?, notes: string, resumeDate: string? }
        """
        return {
            "reason": "Automation test: placing on hold for verification",
            "additionalReason": None,
            "notes": "Automation test hold notes",
            "resumeDate": None,
        }

    @staticmethod
    def get_resume_payload() -> dict:
        """
        Return a ResumeRequest payload.

        ResumeRequest { targetStatus: string?, notes: string? }
        Backend ignores targetStatus and auto-restores to previousStatus.
        """
        return {
            "targetStatus": None,
            "notes": "Automation test resume notes",
        }

    @staticmethod
    def get_provision_payload() -> dict:
        """
        Return a StartProvisioningRequest payload.

        StartProvisioningRequest { owner: string, notes: string?, provAttempt: int? }
        NOTE: This endpoint is BLOCKED - payload provided for documentation only.
        """
        return {
            "owner": "automation-test",
            "notes": "Automation test provision notes",
            "provAttempt": 1,
        }

    @staticmethod
    def get_mark_failed_payload() -> dict:
        """
        Return a MarkFailedRequest payload.

        MarkFailedRequest { reason: string, additionalReason: string?, notes: string?, failedStage: string? }
        NOTE: This endpoint is BLOCKED - payload provided for documentation only.
        """
        return {
            "reason": "Automation test mark-failed",
            "additionalReason": None,
            "notes": "Automation test failure notes",
            "failedStage": "Database Setup",
        }

    @staticmethod
    def get_verify_customer_login_payload() -> dict:
        """
        Return a VerifyCustomerLoginRequest payload.

        VerifyCustomerLoginRequest { email: string, username: string, password: string, appIds: List<string>? }
        NOTE: This endpoint is BLOCKED - requires real customer credentials and Ready state.
        """
        return {
            "email": "auto.test@automation.test",
            "username": "autotest",
            "password": "AutoTest@123",
            "appIds": None,
        }

    @staticmethod
    def get_verify_customer_login_missing_fields_payload() -> dict:
        """
        Return a VerifyCustomerLoginRequest payload with missing required fields.

        Controller validates: Email, Username, Password are all required.
        Missing any returns 400.
        """
        return {
            "email": "",
            "username": "",
            "password": "",
        }
