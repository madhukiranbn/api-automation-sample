"""
Test data for Tenant Onboarding Service - ProvisioningStatus endpoints.

Batch 4 KEY covered by this module:
  tenant|GET|/api/tenant-onboarding/requests/{requestNumber}/provisioning-status
  tenant|POST|/api/tenant-onboarding/requests/{requestNumber}/provisioning-status

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Controller: TenantOnboarding.API/Controllers/ProvisioningStatusController.cs
Route: api/tenant-onboarding/requests/{requestNumber}/provisioning-status
Auth (GET):  [Authorize] — standard JWT bearer (same as UI endpoints)
Auth (POST): [AllowAnonymous] — validated via X-Callback-Token request header
             (pipeline cannot supply a user JWT; uses a pre-shared secret)
Owner: piyush-dev
Branch: piyush-dev
Batch: 4

Backend contract (GetProvisioningStatus — read-only evidence):
  GET returns ApiResponse<ProvisioningStatusResponse> (200) when the request exists.
  Returns 404 (NOT_FOUND) when the request number is not recognised.

  The GET endpoint reports the CURRENT provisioning status for an existing
  onboarding request. It does NOT trigger provisioning. A freshly created
  (Draft) request is a valid, existing request, so the happy path is safely
  executable without any external provisioning / GitHub Actions / Terraform.

Backend contract (RecordProvisioningStatus — POST callback endpoint):
  POST accepts the auto-provisioning outcome from the GitHub Actions pipeline.
  Auth: X-Callback-Token header (pre-shared secret; [AllowAnonymous] on the action).
  Returns 200 OK when the status is recorded.
  Returns 400 Bad Request when the status value is not recognised (INVALID_STATUS).
  Returns 401 Unauthorized when X-Callback-Token is missing or invalid.
  Returns 404 Not Found when the request number is not recognised (NOT_FOUND).

  TODO(AI): commit 501b3cf7 commented out the RecordAsync service call in
  RecordProvisioningStatus. The POST endpoint will not compile/run correctly
  until that line is restored. POST callback tests are added below but marked
  xfail pending the service-call being re-enabled. Re-enable when 501b3cf7 is
  reverted or the service call is restored.

ProvisioningStatusResponse fields (read-only DTO evidence):
  requestNumber (str, required)
  statusCode (str, required)
  statusDescription (str, required)
  previousStatusCode (str?, nullable)
  isTerminal (bool, required)
  latestPipelineMessage (str?, nullable)
  lastCallbackReceivedOn (datetime?, nullable)
  lastCallbackStatusCode (str?, nullable)
  provisioningStartedDate (datetime?, nullable)
  readyDate (datetime?, nullable)

Wrapped in ApiResponse: { success, data: ProvisioningStatusResponse, message, errorCode }

Cleanup: H-case uses an automation-created tenant (cleaned up by the test fixture).
NO provisioning is triggered.
"""


class ProvisioningStatusTestData:
    """Test data constants for the ProvisioningStatus GET and POST (callback) endpoints."""

    # ------------------------------------------------------------------
    # Endpoint (shared by GET and POST — same path, different verbs)
    # ------------------------------------------------------------------
    ENDPOINT_PROVISIONING_STATUS = (
        "/api/tenant-onboarding/requests/{requestNumber}/provisioning-status"
    )

    # ------------------------------------------------------------------
    # HTTP status codes (from Swagger contract + controller evidence)
    # ------------------------------------------------------------------
    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404

    # ------------------------------------------------------------------
    # ApiResponse envelope fields
    # ------------------------------------------------------------------
    ENVELOPE_FIELDS = ["success", "data", "message", "errorCode"]

    # ------------------------------------------------------------------
    # ProvisioningStatusResponse required (non-nullable) fields
    # Source: ProvisioningStatusResponse.cs (read-only DTO evidence).
    # ------------------------------------------------------------------
    PROVISIONING_STATUS_REQUIRED_FIELDS = [
        "requestNumber",
        "statusCode",
        "statusDescription",
        "isTerminal",
    ]

    # ------------------------------------------------------------------
    # Non-existent request number (guaranteed not to exist in QA)
    # ------------------------------------------------------------------
    NON_EXISTENT_REQUEST_NUMBER = "REQ-AUTO-PROVSTATUS-NONEXISTENT-99999"

    # ------------------------------------------------------------------
    # POST callback: X-Callback-Token header name
    # Source: ProvisioningStatusController.CallbackTokenHeader (read-only evidence).
    # ------------------------------------------------------------------
    CALLBACK_TOKEN_HEADER = "X-Callback-Token"

    # ------------------------------------------------------------------
    # POST callback: known valid status values
    # Source: ProvisioningStatusController / IProvisioningStatusService contract.
    # ------------------------------------------------------------------
    CALLBACK_STATUS_SUCCESS = "success"
    CALLBACK_STATUS_FAILED = "failed"
    CALLBACK_STATUS_INVALID = "INVALID_STATUS_VALUE_FOR_TESTING"

    # ------------------------------------------------------------------
    # POST callback: error codes returned in ApiResponse.errorCode
    # ------------------------------------------------------------------
    ERROR_CODE_NOT_FOUND = "NOT_FOUND"
    ERROR_CODE_INVALID_STATUS = "INVALID_STATUS"

    # ------------------------------------------------------------------
    # Endpoint builders
    # ------------------------------------------------------------------

    @staticmethod
    def get_provisioning_status_endpoint(request_number: str) -> str:
        """Build the provisioning-status GET endpoint for a given requestNumber."""
        return ProvisioningStatusTestData.ENDPOINT_PROVISIONING_STATUS.format(
            requestNumber=request_number
        )

    @staticmethod
    def get_record_provisioning_status_endpoint(request_number: str) -> str:
        """Build the provisioning-status POST (callback) endpoint for a given requestNumber."""
        return ProvisioningStatusTestData.ENDPOINT_PROVISIONING_STATUS.format(
            requestNumber=request_number
        )

    @staticmethod
    def get_callback_payload(
        request_number: str,
        status: str = "success",
        message: str = "Provisioning completed successfully.",
    ) -> dict:
        """
        Build a minimal ProvisioningStatusCallbackRequest payload.

        Source: ProvisioningStatusCallbackRequest DTO
        (RequestNumber, Status, Message, Extra1/2/3 optional).
        The route-parameter requestNumber is authoritative; the body value
        is included for completeness per the controller's normalisation logic.
        """
        return {
            "requestNumber": request_number,
            "status": status,
            "message": message,
        }
