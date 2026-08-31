"""
Test data for Legacy GlobalConfig Alias APIs.

These are 5 legacy GET endpoints that remain active in the current Swagger catalog
and delegate to the same GlobalConfigService as the newer /api/global-config/* routes.
Each Swagger KEY requires direct HTTP evidence — existing /api/global-config/* coverage
does NOT automatically count for these legacy aliases.

Legacy alias endpoints:
    GET /api/GlobalConfig/applicense        → LegacyAppLicense
    GET /api/GlobalConfig/appnamebyworkstation → AppNameByWorkstation
    GET /api/GlobalConfig/menu             → LegacyMenu
    GET /api/GlobalConfig/workstationapp   → LegacyWorkstationAppSelect
    GET /api/GlobalConfig/workstationdefaultapp → LegacyWorkstationDefaultAppSelect

Base URL: config.base_url_settings_qa
Auth: [Authorize] — Bearer token required for all 5 endpoints.

Backend evidence (GlobalConfigController.cs):
    applicense:
        [HttpGet("/api/GlobalConfig/applicense")]
        Query: isLogixProApp=bool?, isBulkProApp=bool?
        Response: ApiResponse<Dictionary<string, AppLicenseDto>>
        AppLicenseDto: { IsLicenseValid: bool, NumLicenses: int, Info: AppDataDto }
        AppDataDto: { Name: str, LicenseString: str?, URL: str, DisplayName: str }

    appnamebyworkstation:
        [HttpGet("/api/GlobalConfig/appnamebyworkstation")]
        Query: workstationId=Guid (required), isLogixProApp=bool?, isBulkProApp=bool?
        Response: ApiResponse<AppNameByWorkstationResponse>
        AppNameByWorkstationResponse: {
            AppLicenses: Dict<str, AppFeatureLicenseDto>,
            WSAllAppPermission: List<str>
        }

    menu:
        [HttpGet("/api/GlobalConfig/menu")]
        Query: none
        Response: ApiResponse<GlobalMenuResponse>
        GlobalMenuResponse: { connectionString, printers, workstations, laConnectionString }
        (same shape as GET /api/global-config/menu)

    workstationapp:
        [HttpGet("/api/GlobalConfig/workstationapp")]
        Query: workstationid=Guid (case-insensitive, required)
        Response: ApiResponse<IReadOnlyList<string>> (app names)

    workstationdefaultapp:
        [HttpGet("/api/GlobalConfig/workstationdefaultapp")]
        Query: workstationid=Guid (case-insensitive, required)
        Response: ApiResponse<string> (default app name or null/empty)

Workstation ID for tests:
    Obtained dynamically from the JWT token claims (wsid from auth token).
    The JWT wsid is: f060263e-d66a-4a1f-8ddf-a51953b2ce72 (confirmed from probe).
    This is stable QA data — the test runner's workstation.

Developer xUnit scenarios:
    NO_DEVELOPER_TEST_FOUND for these specific legacy alias actions.
    Derived from: controller code + service behavior + DTO evidence.
"""

from test_data.common.api_status_codes import APIStatusCodes


class LegacyGlobalConfigTestData(APIStatusCodes):
    """Test data for Legacy GlobalConfig Alias APIs."""

    # ------------------------------------------------------------------
    # Endpoints (exact legacy alias paths — case-sensitive as in Swagger)
    # ------------------------------------------------------------------

    ENDPOINT_APPLICENSE: str = "/api/GlobalConfig/applicense"
    ENDPOINT_APPNAMEBYWORKSTATION: str = "/api/GlobalConfig/appnamebyworkstation"
    ENDPOINT_MENU: str = "/api/GlobalConfig/menu"
    ENDPOINT_WORKSTATIONAPP: str = "/api/GlobalConfig/workstationapp"
    ENDPOINT_WORKSTATIONDEFAULTAPP: str = "/api/GlobalConfig/workstationdefaultapp"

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
    # Known valid workstation ID from JWT claims (QA test runner)
    # Confirmed from probe: wsid = f060263e-d66a-4a1f-8ddf-a51953b2ce72
    # This is the workstation associated with the QA test user.
    # ------------------------------------------------------------------

    KNOWN_WORKSTATION_ID: str = "f060263e-d66a-4a1f-8ddf-a51953b2ce72"
    INVALID_WORKSTATION_ID: str = "00000000-0000-0000-0000-000000000000"  # null GUID
    MALFORMED_WORKSTATION_ID: str = "not-a-valid-guid"

    # ------------------------------------------------------------------
    # Expected response envelope fields (ApiResponse wrapper)
    # ------------------------------------------------------------------

    EXPECTED_TOP_LEVEL_FIELDS: tuple = (
        "success",
        "data",
        "message",
        "errorCode",
    )

    # ------------------------------------------------------------------
    # Expected fields for GlobalMenuResponse (same as /api/global-config/menu)
    # ------------------------------------------------------------------

    EXPECTED_MENU_DATA_KEYS: tuple = (
        "connectionString",
        "printers",
        "workstations",
        "laConnectionString",
    )

    # ------------------------------------------------------------------
    # Expected fields for AppLicenseDto
    # ------------------------------------------------------------------

    EXPECTED_APP_LICENSE_DTO_FIELDS: tuple = (
        "isLicenseValid",
        "numLicenses",
        "info",
    )

    # ------------------------------------------------------------------
    # Endpoint builders
    # ------------------------------------------------------------------

    @staticmethod
    def get_applicense_params(
        is_logix_pro_app: bool | None = None,
        is_bulkpro_app: bool | None = None,
    ) -> dict:
        """Build query params for /api/GlobalConfig/applicense."""
        params = {}
        if is_logix_pro_app is not None:
            params["isLogixProApp"] = str(is_logix_pro_app).lower()
        if is_bulkpro_app is not None:
            params["isBulkProApp"] = str(is_bulkpro_app).lower()
        return params

    @staticmethod
    def get_appnamebyworkstation_params(
        workstation_id: str,
        is_logix_pro_app: bool | None = None,
        is_bulkpro_app: bool | None = None,
    ) -> dict:
        """Build query params for /api/GlobalConfig/appnamebyworkstation."""
        params = {"workstationId": workstation_id}
        if is_logix_pro_app is not None:
            params["isLogixProApp"] = str(is_logix_pro_app).lower()
        if is_bulkpro_app is not None:
            params["isBulkProApp"] = str(is_bulkpro_app).lower()
        return params

    @staticmethod
    def get_workstationapp_params(workstation_id: str) -> dict:
        """Build query params for /api/GlobalConfig/workstationapp."""
        return {"workstationid": workstation_id}

    @staticmethod
    def get_workstationdefaultapp_params(workstation_id: str) -> dict:
        """Build query params for /api/GlobalConfig/workstationdefaultapp."""
        return {"workstationid": workstation_id}

    # ------------------------------------------------------------------
    # POST endpoints (legacy aliases)
    # ------------------------------------------------------------------

    ENDPOINT_POST_WORKSTATIONAPP: str = "/api/GlobalConfig/workstationapp"
    ENDPOINT_POST_WORKSTATIONDEFAULTAPP: str = "/api/GlobalConfig/workstationdefaultapp"
    ENDPOINT_POST_WORKSTATIONDEFAULTAPP_DELETE: str = "/api/GlobalConfig/workstationdefaultapp/delete"

    # Known valid app names from QA ApplicationMaster (stable seed data)
    # Confirmed from previous batch execution (appnamebyworkstation response)
    KNOWN_APP_NAME: str = "ICSAdmin"          # Safe to assign/unassign
    KNOWN_DEFAULT_APP_NAME: str = "ICSAdmin"  # Allowed default app (ICSAdmin or Induction only)

    # ------------------------------------------------------------------
    # WSAppRequest payload builder
    # ------------------------------------------------------------------

    @staticmethod
    def get_ws_app_request(workstation_id: str, app_name: str) -> dict:
        """Build WSAppRequest payload for POST legacy GlobalConfig operations.

        WSAppRequest: { Wsid: Guid, AppName: string }
        """
        return {
            "Wsid": workstation_id,
            "AppName": app_name,
        }
