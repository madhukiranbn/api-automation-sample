"""
Test data for Inventory Zones APIs.

Endpoints covered:
    GET    /api/inventory/zones
    POST   /api/inventory/zones
    GET    /api/inventory/zones/{id}
    GET    /api/inventory/zones/by-code/{code}
    PUT    /api/inventory/zones/{id}
    DELETE /api/inventory/zones/{id}

ZoneResponse schema (from ZoneResponse.cs — Swagger does not document the response schema;
fields are asserted from backend DTO evidence per playbook G3 / SWAGGER_GAP rule):
    id (guid), zone (str), code (str), name (str|null), warehouseCode (str),
    warehouseId (guid|null), parentZone (str|null), parentZoneId (guid|null),
    storageZoneTypeId (int|null), storageZoneTypeName (str),
    carousel (bool), cartonFlow (bool), includeCfCarouselPick (bool),
    includeInTransactions (bool), includeInAutoBatch (bool),
    replenishmentZone (bool), stagingZone (bool), dynamicWarehouse (bool),
    allocable (bool), kanbanZone (bool), kanbanReplenishmentZone (bool),
    keepMasterLocation (bool), allowWholeClearLocation (bool),
    locationName (str|null), label1 (str|null), label2 (str|null),
    label3 (str|null), label4 (str|null), caseLabel (str|null),
    sequence (int|null), isActive (bool)

NOTE_PP: ZoneResponse is not documented in Swagger components (SWAGGER_GAP).
         Field assertions below are derived from ZoneResponse.cs (backend DTO evidence).
         Per G3, only fields confirmed from Swagger OR observed response OR backend DTO
         may be asserted. All fields below have backend DTO evidence.
"""


import uuid


class ZonesTestData:
    """Test data and constants for Inventory Zones APIs."""

    # =========================================================================
    # Endpoints
    # =========================================================================

    ENDPOINT_GET_ZONES = "/api/inventory/zones"
    ENDPOINT_CREATE_ZONE = "/api/inventory/zones"

    @staticmethod
    def endpoint_get_zone_by_id(zone_id: str) -> str:
        """Build GET /api/inventory/zones/{id} endpoint."""
        return f"/api/inventory/zones/{zone_id}"

    @staticmethod
    def endpoint_get_zone_by_code(code: str) -> str:
        """Build GET /api/inventory/zones/by-code/{code} endpoint."""
        return f"/api/inventory/zones/by-code/{code}"

    @staticmethod
    def endpoint_update_zone(zone_id: str) -> str:
        """Build PUT /api/inventory/zones/{id} endpoint."""
        return f"/api/inventory/zones/{zone_id}"

    @staticmethod
    def endpoint_delete_zone(zone_id: str) -> str:
        """Build DELETE /api/inventory/zones/{id} endpoint."""
        return f"/api/inventory/zones/{zone_id}"

    # =========================================================================
    # HTTP Status Codes
    # =========================================================================

    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_CONFLICT = 409
    STATUS_INTERNAL_SERVER_ERROR = 500

    # =========================================================================
    # Automation zone code prefix — ensures unique, identifiable test data
    # NOTE_PP: All automation-owned zones use this prefix so they can be
    # identified and never confused with real QA data.
    # =========================================================================

    AUTO_ZONE_PREFIX = "AUTO-"

    @staticmethod
    def generate_unique_zone_code() -> str:
        """Generate a unique automation-owned zone code.

        Format: AUTO-XXXXXXXX (8 hex chars from uuid4).
        Ensures uniqueness per call and avoids collision with real QA zones.
        """
        return f"AUTO-{str(uuid.uuid4()).replace('-', '').upper()[:8]}"

    # =========================================================================
    # POST /api/inventory/zones — CreateZoneRequest
    # Swagger-confirmed required field: code (string, maxLength 255)
    # Optional: name, warehouseId, storageZoneTypeId, sequence
    # =========================================================================

    @staticmethod
    def get_valid_create_zone_payload(code: str | None = None) -> dict:
        """Return a valid CreateZoneRequest payload.

        SWAGGER_CONFIRMED_ASSERTION: code is [Required][MaxLength(255)]
        Uses automation-owned code prefix to avoid collision with QA data.
        """
        return {
            "code": code or ZonesTestData.generate_unique_zone_code(),
            "name": "Automation Test Zone",
            "sequence": 999,
        }

    @staticmethod
    def get_create_zone_payload_missing_code() -> dict:
        """Return a CreateZoneRequest with code omitted (V case — missing required field)."""
        return {
            "name": "Zone without code",
        }

    @staticmethod
    def get_create_zone_payload_empty_code() -> dict:
        """Return a CreateZoneRequest with code as empty string (V case — blank required field)."""
        return {
            "code": "",
            "name": "Zone with empty code",
        }

    @staticmethod
    def get_create_zone_payload_code_too_long() -> dict:
        """Return a CreateZoneRequest with code exceeding maxLength 255 (B case).

        SWAGGER_CONFIRMED_ASSERTION: maxLength=255 from CreateZoneRequest.code.
        """
        return {
            "code": "A" * 256,
            "name": "Zone with oversized code",
        }

    # =========================================================================
    # PUT /api/inventory/zones/{id} — UpdateZoneRequest
    # Swagger-confirmed required field: code (string, maxLength 255)
    # All boolean flags default to false except includeInTransactions=true,
    # allocable=true (from UpdateZoneRequest.cs defaults)
    # =========================================================================

    @staticmethod
    def get_valid_update_zone_payload(code: str | None = None) -> dict:
        """Return a valid UpdateZoneRequest payload.

        Sends the minimum required fields. Boolean flags not sent default
        to false on the server (except includeInTransactions and allocable
        which default to true per UpdateZoneRequest.cs).

        SWAGGER_CONFIRMED_ASSERTION: code is [Required][MaxLength(255)]
        BACKEND_IMPLEMENTATION_OBSERVATION: includeInTransactions defaults to true,
          allocable defaults to true — both are safe defaults for a test zone.
        """
        return {
            "code": code or ZonesTestData.generate_unique_zone_code(),
            "name": "Updated Automation Test Zone",
            "sequence": 998,
            "isActive": True,
            "carousel": False,
            "cartonFlow": False,
            "includeCfCarouselPick": False,
            "includeInTransactions": True,
            "includeInAutoBatch": False,
            "replenishmentZone": False,
            "stagingZone": False,
            "dynamicWarehouse": False,
            "allocable": True,
            "kanbanZone": False,
            "kanbanReplenishmentZone": False,
            "keepMasterLocation": False,
            "allowWholeClearLocation": False,
        }

    @staticmethod
    def get_update_zone_payload_missing_code() -> dict:
        """Return an UpdateZoneRequest with code omitted (V case)."""
        return {
            "name": "Update without code",
            "isActive": True,
        }

    # =========================================================================
    # Expected response envelope fields (standard ApiResponse wrapper)
    # =========================================================================

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    # =========================================================================
    # Expected ZoneResponse fields (from ZoneResponse.cs backend DTO)
    # NOTE_PP: These fields are SWAGGER_GAP — present in DTO but absent from
    # Swagger 200 response schema. Asserted from backend DTO evidence only.
    # Do not add fields not present in ZoneResponse.cs.
    # =========================================================================

    EXPECTED_ZONE_REQUIRED_FIELDS = [
        "id",
        "zone",
        "code",
        "isActive",
    ]

    EXPECTED_ZONE_BOOLEAN_FLAGS = [
        "carousel",
        "cartonFlow",
        "includeCfCarouselPick",
        "includeInTransactions",
        "includeInAutoBatch",
        "replenishmentZone",
        "stagingZone",
        "dynamicWarehouse",
        "allocable",
        "kanbanZone",
        "kanbanReplenishmentZone",
        "keepMasterLocation",
        "allowWholeClearLocation",
        "isActive",
    ]

    EXPECTED_ZONE_ALL_FIELDS = [
        "id",
        "zone",
        "code",
        "name",
        "warehouseCode",
        "warehouseId",
        "parentZone",
        "parentZoneId",
        "storageZoneTypeId",
        "storageZoneTypeName",
        "carousel",
        "cartonFlow",
        "includeCfCarouselPick",
        "includeInTransactions",
        "includeInAutoBatch",
        "replenishmentZone",
        "stagingZone",
        "dynamicWarehouse",
        "allocable",
        "kanbanZone",
        "kanbanReplenishmentZone",
        "keepMasterLocation",
        "allowWholeClearLocation",
        "locationName",
        "label1",
        "label2",
        "label3",
        "label4",
        "caseLabel",
        "sequence",
        "isActive",
    ]
