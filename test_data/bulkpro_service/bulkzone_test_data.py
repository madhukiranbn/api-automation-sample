"""
Test data for BulkZone APIs.

Endpoints (all use JWT workstationId from claims):
    GET    /api/settings/workstations/bulk-zone/available
    GET    /api/settings/workstations/bulk-zone
    POST   /api/settings/workstations/bulk-zone
    PUT    /api/settings/workstations/bulk-zone
    DELETE /api/settings/workstations/bulk-zone

Base URL: config.base_url_settings_qa
Auth: Bearer token via AuthService(config.base_url_frontend_qa)

Backend evidence (BulkZonesController.cs + BulkZoneService.cs):
    - GET available → ApiResponse<IReadOnlyList<AvailableZoneItem>>
      { zone: string, locationName: string?, carousel: bool, cartonFlow: bool, ... }
      Returns 503 if inventory service unavailable.
    - GET saved → ApiResponse<IReadOnlyList<BulkZoneItem>> { zone: string }
    - POST → [FromBody] AddBulkZoneRequest { Zone: string }
      200 OK: ApiResponse<bool> { success=true, data=true }
      422: INVALID_ZONE_CODE (zone not in catalogue)
      404: other error (e.g. inventory unavailable)
    - PUT → [FromBody] UpdateBulkZoneRequest { OldZone: string, NewZone: string }
      200 OK: ApiResponse<bool> { success=true, data=true }
      404: ZONE_NOT_SAVED (OldZone not in workstation list)
      409: ZONE_ALREADY_SAVED (NewZone already in list)
      422: INVALID_ZONE_CODE (NewZone not in catalogue)
    - DELETE → [FromQuery] zone: string
      200 OK: ApiResponse<bool> { success=true, data=true }
      404: ZONE_NOT_SAVED

Probe results (2026-08-24):
    Available zone codes in QA: az, BK, BN, CC, GR, JU, MN, QZ, T2, X1
    Saved zones for QA JWT workstation: [] (empty — safe to use MN for tests)
    POST Zone='01' → 422 INVALID_ZONE_CODE (confirmed validation works)

Test strategy:
    - Use zone code "MN" for POST (confirmed valid in available catalogue)
    - Use zone code "GR" for PUT rename target
    - Cleanup: DELETE after POST/PUT tests
    - Tests are independent — each creates/deletes its own zone
    - JWT workstationId is fixed per QA user (from claims, not URL)
"""

from test_data.common.api_status_codes import APIStatusCodes


class BulkZoneTestData(APIStatusCodes):
    """Test data for BulkZone APIs."""

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------

    ENDPOINT_BULK_ZONE_AVAILABLE: str = (
        "/api/settings/workstations/bulk-zone/available"
    )

    ENDPOINT_BULK_ZONE: str = (
        "/api/settings/workstations/bulk-zone"
    )

    # ------------------------------------------------------------------
    # HTTP status codes
    # ------------------------------------------------------------------

    STATUS_OK: int = 200
    STATUS_BAD_REQUEST: int = 400
    STATUS_UNAUTHORIZED: int = 401
    STATUS_FORBIDDEN: int = 403
    STATUS_NOT_FOUND: int = 404
    STATUS_CONFLICT: int = 409
    STATUS_UNPROCESSABLE_ENTITY: int = 422
    STATUS_SERVICE_UNAVAILABLE: int = 503

    # ------------------------------------------------------------------
    # Known valid zone codes in QA (from probe 2026-08-24)
    # ------------------------------------------------------------------

    KNOWN_ZONE_CODE: str = "MN"         # Used for POST (add zone)
    KNOWN_ZONE_CODE_2: str = "GR"       # Used as PUT rename target
    KNOWN_ZONE_CODE_3: str = "BK"       # Alternative valid zone
    INVALID_ZONE_CODE: str = "ZZINVALID"  # Does not exist in catalogue

    # ------------------------------------------------------------------
    # Error codes (from BulkZoneService.cs)
    # ------------------------------------------------------------------

    ERROR_INVALID_ZONE_CODE: str = "INVALID_ZONE_CODE"
    ERROR_ZONE_NOT_SAVED: str = "ZONE_NOT_SAVED"
    ERROR_ZONE_ALREADY_SAVED: str = "ZONE_ALREADY_SAVED"
    ERROR_INVENTORY_UNAVAILABLE: str = "INVENTORY_UNAVAILABLE"

    # ------------------------------------------------------------------
    # Expected response fields
    # ------------------------------------------------------------------

    EXPECTED_TOP_LEVEL_FIELDS: tuple = (
        "success",
        "data",
        "message",
        "errorCode",
    )

    EXPECTED_AVAILABLE_ZONE_FIELDS: tuple = (
        "zone",
        "locationName",
        "carousel",
        "cartonFlow",
    )

    EXPECTED_SAVED_ZONE_FIELDS: tuple = (
        "zone",
    )

    # ------------------------------------------------------------------
    # Request payload helpers
    # ------------------------------------------------------------------

    @staticmethod
    def get_add_zone_payload(zone_code: str) -> dict:
        """Return AddBulkZoneRequest payload."""
        return {"Zone": zone_code}

    @staticmethod
    def get_rename_zone_payload(old_zone: str, new_zone: str) -> dict:
        """Return UpdateBulkZoneRequest payload."""
        return {"OldZone": old_zone, "NewZone": new_zone}
