"""
Test data for GlobalConfig Workstation APIs.

Endpoints:
    GET    /api/global-config/workstations/{workstationId}/apps
    POST   /api/global-config/workstations/{workstationId}/apps
    DELETE /api/global-config/workstations/{workstationId}
    GET    /api/global-config/workstations/{workstationId}/default-app
    POST   /api/global-config/workstations/{workstationId}/default-app

Base URL: config.base_url_settings_qa
Auth: Bearer token via AuthService(config.base_url_frontend_qa)

Backend evidence (GlobalConfigController.cs + GlobalConfigService.cs):
    - GET apps → ApiResponse<IReadOnlyList<string>> (app names, active only)
    - POST apps → ?appName= query param → ApiResponse<WorkstationAppAssignmentResponse>
      { Wsid: Guid, AppId: int?, AppName: string? }
    - DELETE → ?appName= query param → ApiResponse<WorkstationAppAssignmentResponse>
      appName=null → bulk-deactivate all apps ("All apps removed from workstation.")
    - GET default-app → ApiResponse<string> (app name or empty string)
    - POST default-app → ?appName= query param → ApiResponse<WorkstationAppAssignmentResponse>
      CONSTRAINT: only "ICSAdmin" and "Induction" are allowed default apps.
      Any other appName → success=false, errorCode="SET_DEFAULT_APP_ERROR"
      appName=null or empty → clears the default app (success=true)

Setup chain:
    POST /api/workstations → create automation workstation → capture id (UUID)
    Use that workstationId for all 5 GlobalConfig tests.
    DELETE /api/workstations/{id} in fixture teardown.

App names:
    Valid app names in QA: "BulkTransactions", "Consolidation Manager"
    Allowed default app names: "ICSAdmin", "Induction" (backend AllowedDefaultApps set)
"""

from uuid import uuid4

from test_data.common.api_status_codes import APIStatusCodes


class GlobalConfigWorkstationTestData(APIStatusCodes):
    """Test data for GlobalConfig Workstation App Assignment APIs."""

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------

    @staticmethod
    def get_workstation_apps_endpoint(workstation_id: str) -> str:
        """GET/POST /api/global-config/workstations/{workstationId}/apps"""
        return f"/api/global-config/workstations/{workstation_id}/apps"

    @staticmethod
    def get_unassign_app_endpoint(workstation_id: str) -> str:
        """DELETE /api/global-config/workstations/{workstationId}"""
        return f"/api/global-config/workstations/{workstation_id}"

    @staticmethod
    def get_default_app_endpoint(workstation_id: str) -> str:
        """GET/POST /api/global-config/workstations/{workstationId}/default-app"""
        return f"/api/global-config/workstations/{workstation_id}/default-app"

    # ------------------------------------------------------------------
    # HTTP status codes
    # ------------------------------------------------------------------

    STATUS_OK: int = 200
    STATUS_BAD_REQUEST: int = 400
    STATUS_UNAUTHORIZED: int = 401
    STATUS_FORBIDDEN: int = 403
    STATUS_NOT_FOUND: int = 404
    STATUS_UNPROCESSABLE_ENTITY: int = 422

    # ------------------------------------------------------------------
    # Common response envelope fields
    # ------------------------------------------------------------------

    EXPECTED_TOP_LEVEL_FIELDS: tuple = (
        "success",
        "data",
        "message",
        "errorCode",
    )

    # ------------------------------------------------------------------
    # WorkstationAppAssignmentResponse fields
    # ------------------------------------------------------------------

    EXPECTED_ASSIGNMENT_RESPONSE_FIELDS: tuple = (
        "wsid",
        "appId",
        "appName",
    )

    # ------------------------------------------------------------------
    # Known app names in QA ApplicationMaster
    # (confirmed from EXPECTED_BULKPRO_APPS in bulkpro_app_test_data.py)
    # ------------------------------------------------------------------

    KNOWN_APP_NAME: str = "BulkTransactions"
    KNOWN_APP_NAME_2: str = "Consolidation Manager"

    # ------------------------------------------------------------------
    # Allowed default app names (from GlobalConfigService.AllowedDefaultApps)
    # Only "ICSAdmin" and "Induction" are permitted as default app values.
    # ------------------------------------------------------------------

    ALLOWED_DEFAULT_APP: str = "ICSAdmin"
    ALLOWED_DEFAULT_APP_2: str = "Induction"

    # An app name that is NOT in the AllowedDefaultApps set
    DISALLOWED_DEFAULT_APP: str = "BulkTransactions"

    # ------------------------------------------------------------------
    # Expected messages (from GlobalConfigService.cs)
    # ------------------------------------------------------------------

    MSG_APP_ASSIGNED: str = "App assigned to workstation."
    MSG_APP_REMOVED: str = "App removed from workstation."
    MSG_ALL_APPS_REMOVED: str = "All apps removed from workstation."
    MSG_DEFAULT_APP_UPDATED: str = "Default app updated."

    # ------------------------------------------------------------------
    # Error codes (from GlobalConfigService.cs)
    # ------------------------------------------------------------------

    ERROR_INVALID_APP_PARAMETER: str = "INVALID_APP_PARAMETER"
    ERROR_APP_NOT_ASSIGNED: str = "APP_NOT_ASSIGNED"
    ERROR_SET_DEFAULT_APP_ERROR: str = "SET_DEFAULT_APP_ERROR"

    # ------------------------------------------------------------------
    # Workstation setup helpers (reuse WorkstationTestData pattern)
    # ------------------------------------------------------------------

    @staticmethod
    def generate_unique_workstation_code() -> str:
        """Generate a unique workstation code for automation-owned workstations."""
        return f"AUTO_GC_{str(uuid4())[:8].upper()}"
