"""
Test data for Tenant Onboarding Service - ProvisioningStatus GET endpoint.

Batch 4 KEY covered by this module:
  tenant|GET|/api/tenant-onboarding/requests/{requestNumber}/provisioning-status

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Controller: TenantOnboarding.API/Controllers/ProvisioningStatusController.cs (READ ONLY)
Route: api/tenant-onboarding/requests/{requestNumber}/provisioning-status
Auth: [Authorize] on the GET action (standard JWT bearer, same as UI endpoints)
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
    """Test data constants for the ProvisioningStatus GET endpoint."""

    # ------------------------------------------------------------------
    # Endpoint
    # ------------------------------------------------------------------
    ENDPOINT_PROVISIONING_STATUS = (
        "/api/tenant-onboarding/requests/{requestNumber}/provisioning-status"
    )

    # ------------------------------------------------------------------
    # HTTP status codes (from Swagger contract + controller evidence)
    # ------------------------------------------------------------------
    STATUS_OK = 200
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
    # Endpoint builder
    # ------------------------------------------------------------------

    @staticmethod
    def get_provisioning_status_endpoint(request_number: str) -> str:
        """Build the provisioning-status GET endpoint for a given requestNumber."""
        return ProvisioningStatusTestData.ENDPOINT_PROVISIONING_STATUS.format(
            requestNumber=request_number
        )
