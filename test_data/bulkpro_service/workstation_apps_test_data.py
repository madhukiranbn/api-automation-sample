"""
Test data for BulkZoneSettings and WorkstationApps APIs.

BulkZoneSettings:
    GET  /api/settings/workstations/bulk-zones
    POST /api/settings/workstations/bulk-zones

WorkstationApps:
    GET    /api/settings/workstations/apps
    POST   /api/settings/workstations/apps/{appId}
    DELETE /api/settings/workstations/apps/{appId}

All use config.base_url_settings_qa.
WorkstationId resolved from JWT claims (never from URL).
Auth: Bearer token via AuthService(config.base_url_frontend_qa).

Backend evidence (BulkZoneSettingsController.cs + WorkstationApplicationController.cs):

BulkZoneSettings:
    [Route("api/settings/workstations/bulk-zones")]
    [Authorize]
    GET  → ApiResponse<BulkZonesResponse> { OrderSort: string?, AllowOverpick: bool? }
    POST → AddBulkZoneRequest { OrderSort: string, AllowOverpick: bool }
           → ApiResponse<BulkZonesResponse>
           OrderSort skipped when null/empty; AllowOverpick always persisted.

WorkstationApps:
    [Route("api/settings/workstations/apps")]
    [Authorize]
    GET    → ApiResponse<IReadOnlyList<WorkstationApplicationResponse>>
             { appId: int, appName: str, appDisplayName: str, isActive: bool,
               createdDate: datetime, createdBy: uuid }
    POST   /{appId:int} → ApiResponse<WorkstationApplicationResponse>
             Returns 404 if appId not found in ApplicationMaster.
    DELETE /{appId:int} → ApiResponse<bool>  (SOFT DELETE — IsActive=false)
             Returns 404 if app not currently assigned (success=false).

AppId discovery:
    GET /api/settings/applications (ApplicationMasterTestData.ENDPOINT_APPLICATIONS)
    → list of { id: int, appName: str, ... }
    First id in the list is used as the test appId (stable seed data).

Developer xUnit files inspected:
    WorkstationApplicationServiceTests.cs
    WorkstationApplicationControllerTests.cs
    WorkstationApplicationRepositoryTests.cs
    BulkZoneServiceTests.cs (covers BulkZoneSettingsService)
    BulkZoneControllerTests.cs (covers BulkZoneSettingsController)
"""

from test_data.common.api_status_codes import APIStatusCodes


class WorkstationAppsTestData(APIStatusCodes):
    """Test data for BulkZoneSettings and WorkstationApps APIs."""

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------

    ENDPOINT_BULK_ZONES_SETTINGS: str = "/api/settings/workstations/bulk-zones"
    ENDPOINT_WORKSTATION_APPS: str = "/api/settings/workstations/apps"
    ENDPOINT_APPLICATIONS: str = "/api/settings/applications"  # ApplicationMaster — source of valid appIds

    # Bulk zone bulk operations
    ENDPOINT_BULK_ZONE_BULK: str = "/api/settings/workstations/bulk-zone/bulk"

    # Settings audit
    ENDPOINT_SETTINGS_AUDIT: str = "/api/settings/audit"

    # GridView columns (AllowAnonymous — public endpoint)
    ENDPOINT_GRIDVIEW_COLUMNS: str = "/api/settings/gridviews/{viewname}/columns"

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
    # Error codes
    # ------------------------------------------------------------------

    ERROR_APP_NOT_FOUND: str = "APP_NOT_FOUND"
    ERROR_NOT_FOUND: str = "NOT_FOUND"

    # ------------------------------------------------------------------
    # BulkZoneSettings — known valid OrderSort values (from xUnit evidence)
    # ------------------------------------------------------------------

    ORDER_SORT_FIFO: str = "FIFO"
    ORDER_SORT_PRIORITY: str = "Priority"

    # ------------------------------------------------------------------
    # Expected response fields
    # ------------------------------------------------------------------

    EXPECTED_TOP_LEVEL_FIELDS: tuple = (
        "success",
        "data",
        "message",
        "errorCode",
    )

    EXPECTED_BULK_ZONES_DATA_FIELDS: tuple = (
        "orderSort",
        "allowOverpick",
    )

    EXPECTED_WORKSTATION_APP_FIELDS: tuple = (
        "appId",
        "appName",
        "appDisplayName",
        "isActive",
        "createdDate",
        "createdBy",
    )

    # ------------------------------------------------------------------
    # Endpoint builders
    # ------------------------------------------------------------------

    @staticmethod
    def get_workstation_app_endpoint(app_id: int) -> str:
        """Return endpoint for POST/DELETE /api/settings/workstations/apps/{appId}."""
        return f"/api/settings/workstations/apps/{app_id}"

    # ------------------------------------------------------------------
    # BulkZoneSettings request payload helpers
    # ------------------------------------------------------------------

    @staticmethod
    def get_bulk_zones_update_payload(
        order_sort: str = "FIFO",
        allow_overpick: bool = False,
    ) -> dict:
        """Return AddBulkZoneRequest payload for POST /bulk-zones."""
        return {
            "OrderSort": order_sort,
            "AllowOverpick": allow_overpick,
        }

    @staticmethod
    def build_restore_payload(original_data: dict) -> dict:
        """Build a restore payload from GET /bulk-zones response data."""
        return {
            "OrderSort": original_data.get("orderSort") or "",
            "AllowOverpick": original_data.get("allowOverpick") or False,
        }
