"""
Test data for the final 2 safe Settings Service APIs:

1. GET /  (root endpoint — minimal API)
2. GET /api/workstations/by-code/{workstationCode}/logixpro-context

Base URL: config.base_url_settings_qa

Backend evidence:

Root endpoint (Program.cs):
    app.MapGet("/", () => Results.Ok("Settings Service is running"))
    - PUBLIC (no auth) — minimal API mapped directly, not a controller
    - Returns HTTP 200 with body "Settings Service is running"

LogixPro context (WorkstationsController.cs):
    [HttpGet("by-code/{workstationCode}/logixpro-context")]
    [AllowAnonymous]  ← overrides class-level [Authorize]
    GetLogixProContext(workstationCode) → service.GetLogixProContextAsync(...)
    → returns ApiResponse<LogixProContextResponse>
    - 200: success with context data
    - 404: workstation not found
    - 403: forbidden (non-LogixPro workstation)

    LogixProContextResponse: {
        Workstation: WorkstationSummaryDto { id, workstationCode, workstationName?, isLogixProWS, isActive },
        AvailableApps: List<AvailableAppDto> { appName, appDisplayName, appUrl?, appOrder, status },
        Settings: WorkstationContextSettingsDto { defaultAppId?, bpLabelPrinterName? }
    }

Prerequisite:
    A valid workstationCode. Created dynamically via POST /api/workstations
    (must be a LogixPro workstation: isLogixProWS=true) to avoid 403.
    Cleaned up via DELETE /api/workstations/{id} in fixture teardown.

Developer xUnit scenarios:
    NO_DEVELOPER_TEST_FOUND for GetLogixProContext specifically.
    Derived from: controller + LogixProContextResponse DTO + deployed behavior.
"""

from uuid import uuid4

from test_data.common.api_status_codes import APIStatusCodes


class SettingsRootLogixProTestData(APIStatusCodes):
    """Test data for the root endpoint and logixpro-context API."""

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------

    ENDPOINT_ROOT: str = "/"
    ENDPOINT_WORKSTATIONS: str = "/api/workstations"  # for creating disposable workstation

    # ------------------------------------------------------------------
    # HTTP status codes
    # ------------------------------------------------------------------

    STATUS_OK: int = 200
    STATUS_CREATED: int = 201
    STATUS_BAD_REQUEST: int = 400
    STATUS_UNAUTHORIZED: int = 401
    STATUS_FORBIDDEN: int = 403
    STATUS_NOT_FOUND: int = 404

    # ------------------------------------------------------------------
    # Root endpoint expected body
    # ------------------------------------------------------------------

    ROOT_EXPECTED_BODY: str = "Settings Service is running"

    # ------------------------------------------------------------------
    # LogixPro context response fields
    # ------------------------------------------------------------------

    EXPECTED_TOP_LEVEL_FIELDS: tuple = (
        "success",
        "data",
        "message",
        "errorCode",
    )

    EXPECTED_LOGIXPRO_CONTEXT_DATA_KEYS: tuple = (
        "workstation",
        "availableApps",
        "settings",
    )

    EXPECTED_WORKSTATION_SUMMARY_FIELDS: tuple = (
        "id",
        "workstationCode",
        "workstationName",
        "isLogixProWS",
        "isActive",
    )

    # A workstationCode that does not exist
    NON_EXISTING_WORKSTATION_CODE: str = "NONEXIST_WS_AUTO_XYZ"

    # ------------------------------------------------------------------
    # Endpoint builder
    # ------------------------------------------------------------------

    @staticmethod
    def get_logixpro_context_endpoint(workstation_code: str) -> str:
        """Return GET /api/workstations/by-code/{workstationCode}/logixpro-context."""
        return f"/api/workstations/by-code/{workstation_code}/logixpro-context"

    @staticmethod
    def get_delete_workstation_endpoint(workstation_id: str) -> str:
        """Return DELETE /api/workstations/{id} for cleanup."""
        return f"/api/workstations/{workstation_id}"

    # ------------------------------------------------------------------
    # Disposable LogixPro workstation payload
    # ------------------------------------------------------------------

    @staticmethod
    def get_logixpro_workstation_payload() -> dict:
        """Create a disposable LogixPro workstation payload.

        isLogixProWS=true is required for logixpro-context to return 200 (not 403).
        workstationCode is unique per test run.
        """
        unique_id = str(uuid4())[:8]
        return {
            "workstationCode": f"PLN_AUTO_LP_{unique_id}",
            "workstationName": f"Automation LogixPro WS {unique_id}",
            "isLogixProWS": True,
            "isBulkProWS": False,
        }
