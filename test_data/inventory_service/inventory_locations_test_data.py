"""
Test data for Inventory Service Locations APIs (Batch 4).

Endpoints covered:
    POST   /api/inventory/locations       — CreateLocation
    GET    /api/inventory/locations       — GetLocations (used for persistence verification)
    GET    /api/inventory/locations/{id}  — GetLocationById (used for existence checks)
    PUT    /api/inventory/locations/{id}  — UpdateLocation
    DELETE /api/inventory/locations/{id}  — DeleteLocation

Swagger contracts:
  POST body (CreateLocationRequest):
    zoneId       (Guid, required)
    locationCode (string, required, maxLength:255)
    locationNameId (Guid?, optional)
    warehouseId  (Guid?, optional)
    locationAddressTemplateId (Guid?, optional)
    cellSizeId   (int?, optional)
    velocityCodeId (int?, optional)
    masterLocationId (Guid?, optional)
    dedicatedItemId (Guid?, optional)
    isMasterLocation (bool, optional)
    isDedicated  (bool, optional)
    isDateSensitive (bool, optional)
    laserX, laserY, alternateLight (int?, optional)
    userField1, userField2 (string?, optional)
    carousel, row, shelf, bin (string?, optional)
    maxQuantity, minQuantity (int?, optional)
    putAwayDate  (DateTime?, optional)
    itemId       (Guid?, optional)
    lotNumber    (string?, optional, maxLength:100)
    revision     (string?, optional, maxLength:100)
    expirationDate (DateOnly?, optional)
    unitOfMeasureId (int?, optional)
    serialNumber (string?, optional, maxLength:255)

  POST 201: ApiResponse<LocationResponse> { id, locationCode, zoneId, zoneCode, ... }
  POST 400: validation error (missing required field)
  POST 409: Conflict when locationCode already exists within (TenantId, ZoneId)

  PUT body (UpdateLocationRequest):
    zoneId       (Guid, required)
    locationCode (string, required, maxLength:255)
    + same optional fields as CreateLocationRequest (minus lotNumber/revision/serialNumber)
    isActive     (bool, optional)

  PUT 200: ApiResponse<LocationResponse>
  PUT 400: validation error
  PUT 404: location not found
  PUT 409: Conflict when new locationCode already exists within (TenantId, ZoneId)

  DELETE 200: ApiResponse (success=True)
  DELETE 404: location not found
  DELETE 409: Conflict when stock exists at the location

Response envelope (ApiResponse — modern pattern):
  { success: bool, data: {...}, message: str, errorCode: str|null }

LocationResponse (from LocationResponse.cs backend DTO):
  id (Guid), tenantId (Guid), locationCode (str), zoneId (Guid), zoneCode (str),
  locationAddressTemplateId (Guid?), cellSizeId (int?), cellSizeName (str?),
  velocityCodeId (int?), velocityCodeName (str?), masterLocationId (Guid?),
  masterLocationCode (str?), dedicatedItemId (Guid?), isMasterLocation (bool),
  isDedicated (bool), isQuarantined (bool), quarantinedAt (DateTime?),
  quarantinedBy (Guid?), quarantineReasonId (int?), isActive (bool),
  createdBy (Guid), createdDate (DateTime), modifiedBy (Guid?), modifiedDate (DateTime?)

NOTE_PP: POST /api/inventory/locations requires a valid zoneId.
  Automation uses a dedicated zone created per test class (AUTO-LOC- prefix) and deleted
  after the class teardown. This prevents dependency on pre-existing QA zones.

NOTE_PP: LocationCode must be unique within (TenantId, ZoneId).
  Automation uses AUTO_LOC_ prefix for location codes to avoid collision with QA data.

NOTE_PP: SWAGGER_GAP — LocationResponse is partially documented in Swagger.
  Field assertions below use backend DTO evidence (LocationResponse.cs) where Swagger
  schema is incomplete. Only fields confirmed from Swagger OR backend DTO are asserted.

Mutation safety:
  All automation-owned locations use the prefix AUTO_LOC_ for location codes.
  All automation-owned zones use the prefix AUTO-LOC- for zone codes.
  CREATE -> VERIFY -> (UPDATE) -> DELETE -> VERIFY ABSENT lifecycle enforced per test.
  Teardown in try/finally. DELETE by GUID. Idempotent: 404 on cleanup = pass.
  Never modifies or deletes existing QA data.
"""

import uuid


class InventoryLocationsTestData:
    """Test data and constants for Inventory Locations API (Batch 4)."""

    # =========================================================================
    # Endpoints
    # =========================================================================

    ENDPOINT_LOCATIONS = "/api/inventory/locations"
    ENDPOINT_ZONES = "/api/inventory/zones"

    @staticmethod
    def endpoint_get_location_by_id(location_id: str) -> str:
        """Build GET /api/inventory/locations/{id} endpoint."""
        return f"/api/inventory/locations/{location_id}"

    @staticmethod
    def endpoint_get_location_by_code(code: str) -> str:
        """Build GET /api/inventory/locations/by-code/{code} endpoint."""
        return f"/api/inventory/locations/by-code/{code}"

    @staticmethod
    def endpoint_get_locations_by_zone(zone_id: str) -> str:
        """Build GET /api/inventory/locations/by-zone/{zoneId} endpoint."""
        return f"/api/inventory/locations/by-zone/{zone_id}"

    #: GET /api/inventory/locations/locationbegin?prefix=&unique=
    #: prefix is [Required] (controller returns 400 on empty/whitespace).
    ENDPOINT_LOCATION_BEGIN = "/api/inventory/locations/locationbegin"

    #: GET /api/inventory/locations/locationend?prefix=&beginLocation=&unique=
    #: all query params optional (default "" / unique=true).
    ENDPOINT_LOCATION_END = "/api/inventory/locations/locationend"

    @staticmethod
    def endpoint_update_location(location_id: str) -> str:
        """Build PUT /api/inventory/locations/{id} endpoint."""
        return f"/api/inventory/locations/{location_id}"

    @staticmethod
    def endpoint_delete_location(location_id: str) -> str:
        """Build DELETE /api/inventory/locations/{id} endpoint."""
        return f"/api/inventory/locations/{location_id}"

    @staticmethod
    def endpoint_delete_zone(zone_id: str) -> str:
        """Build DELETE /api/inventory/zones/{id} endpoint (used for zone cleanup)."""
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

    # =========================================================================
    # Automation-owned naming prefixes
    # NOTE_PP: All automation-owned resources use these prefixes so they can be
    # identified and never confused with real QA data.
    # =========================================================================

    AUTO_LOCATION_CODE_PREFIX = "AUTO_LOC_"
    AUTO_ZONE_CODE_PREFIX = "AUTO-LOC-"

    @staticmethod
    def generate_unique_location_code() -> str:
        """Generate a unique automation-owned location code.

        Format: AUTO_LOC_XXXXXXXX (8 hex chars from uuid4).
        Ensures uniqueness per call and avoids collision with real QA location codes.
        SWAGGER_CONFIRMED: locationCode maxLength=255; this format is well within limit.
        """
        return f"AUTO_LOC_{uuid.uuid4().hex[:8].upper()}"

    @staticmethod
    def generate_unique_zone_code() -> str:
        """Generate a unique automation-owned zone code for location test setup.

        Format: AUTO-LOC-XXXXXXXX (8 hex chars from uuid4).
        Zones are created as prerequisites for location tests and deleted after.
        """
        return f"AUTO-LOC-{uuid.uuid4().hex[:8].upper()}"

    # =========================================================================
    # Zone payload (prerequisite for location tests)
    # =========================================================================

    @staticmethod
    def get_create_zone_payload(code: str | None = None) -> dict:
        """Return a valid CreateZoneRequest payload for location test zone setup.

        Swagger: CreateZoneRequest — code [Required][MaxLength(255)].
        """
        return {
            "code": code or InventoryLocationsTestData.generate_unique_zone_code(),
            "name": "Automation Location Test Zone",
            "sequence": 997,
        }

    # =========================================================================
    # POST /api/inventory/locations — CreateLocationRequest
    # Required fields: zoneId (Guid), locationCode (string, maxLength:255)
    # =========================================================================

    @staticmethod
    def get_valid_create_location_payload(
        zone_id: str,
        location_code: str | None = None,
    ) -> dict:
        """Return a valid CreateLocationRequest payload.

        BACKEND_CONFIRMED_ASSERTION: CreateLocationRequest uses [JsonPropertyName] attributes.
        ZoneId         -> JSON key "zone"          (confirmed: CreateLocationRequest.cs line 15)
        LocationCode   -> JSON key "locationNumber" (confirmed: CreateLocationRequest.cs line 32)
        IsMasterLocation -> JSON key "masterLocation" (confirmed: line 61)
        IsDedicated    -> JSON key "dedicated"      (confirmed: line 65)
        IsDateSensitive -> JSON key "dateSensitive" (confirmed: line 72)

        CONTRACT_DRIFT: Swagger documents these fields as camelCase (locationCode, zoneId),
        but the deployed backend uses custom JsonPropertyName values ("locationNumber", "zone").
        The custom names are the authoritative contract for the deployed API.
        """
        return {
            "zone": zone_id,
            "locationNumber": location_code or InventoryLocationsTestData.generate_unique_location_code(),
            "masterLocation": False,
            "dedicated": False,
            "dateSensitive": False,
        }

    @staticmethod
    def get_create_location_payload_missing_zone_id(
        location_code: str | None = None,
    ) -> dict:
        """Return a CreateLocationRequest with 'zone' (ZoneId) omitted (V case).

        BACKEND_CONFIRMED: ZoneId is [Required], JSON key "zone" -> 400 on missing.
        """
        return {
            "locationNumber": location_code or InventoryLocationsTestData.generate_unique_location_code(),
        }

    @staticmethod
    def get_create_location_payload_missing_location_code(zone_id: str) -> dict:
        """Return a CreateLocationRequest with 'locationNumber' (LocationCode) omitted (V case).

        BACKEND_CONFIRMED: LocationCode is [Required], JSON key "locationNumber" -> 400 on missing.
        """
        return {
            "zone": zone_id,
        }

    @staticmethod
    def get_create_location_payload_empty_location_code(zone_id: str) -> dict:
        """Return a CreateLocationRequest with 'locationNumber' as empty string (V case).

        BACKEND_CONFIRMED: LocationCode maxLength=255; empty string violates Required -> 400.
        """
        return {
            "zone": zone_id,
            "locationNumber": "",
        }

    @staticmethod
    def get_create_location_payload_code_too_long(zone_id: str) -> dict:
        """Return a CreateLocationRequest with 'locationNumber' exceeding maxLength 255 (B case).

        BACKEND_CONFIRMED: LocationCode maxLength=255 (CreateLocationRequest.cs).
        """
        return {
            "zone": zone_id,
            "locationNumber": "A" * 256,
        }

    # =========================================================================
    # PUT /api/inventory/locations/{id} — UpdateLocationRequest
    # Required fields: ZoneId (Guid), LocationCode (string, maxLength:255)
    # UpdateLocationRequest has NO [JsonPropertyName] attributes ->
    # ASP.NET Core default camelCase serialization applies.
    # ZoneId -> "zoneId", LocationCode -> "locationCode"
    # =========================================================================

    @staticmethod
    def get_valid_update_location_payload(
        zone_id: str,
        location_code: str | None = None,
    ) -> dict:
        """Return a valid UpdateLocationRequest payload.

        BACKEND_CONFIRMED: UpdateLocationRequest has NO [JsonPropertyName] attributes.
        ASP.NET Core default camelCase applies:
          ZoneId        -> "zoneId"
          LocationCode  -> "locationCode"
          IsMasterLocation -> "isMasterLocation"
          IsDedicated   -> "isDedicated"
          IsActive      -> "isActive"
          IsDateSensitive -> "isDateSensitive"
        (confirmed: UpdateLocationRequest.cs — no JsonPropertyName decorators)
        """
        return {
            "zoneId": zone_id,
            "locationCode": location_code or InventoryLocationsTestData.generate_unique_location_code(),
            "isMasterLocation": False,
            "isDedicated": False,
            "isActive": True,
            "isDateSensitive": False,
        }

    @staticmethod
    def get_update_location_payload_missing_zone_id(
        location_code: str | None = None,
    ) -> dict:
        """Return an UpdateLocationRequest with 'zoneId' omitted (V case).

        BACKEND_CONFIRMED: ZoneId is [Required] in UpdateLocationRequest -> 400 on missing.
        """
        return {
            "locationCode": location_code or InventoryLocationsTestData.generate_unique_location_code(),
        }

    # =========================================================================
    # Expected response fields (ApiResponse envelope — modern pattern)
    # =========================================================================

    EXPECTED_API_RESPONSE_FIELDS = (
        "success",
        "data",
        "message",
        "errorCode",
    )

    # LocationResponse required fields (from LocationResponse.cs backend DTO)
    # NOTE_PP: SWAGGER_GAP — LocationResponse schema not fully documented in Swagger.
    # Asserting only the core identity fields confirmed from backend DTO evidence.
    EXPECTED_LOCATION_REQUIRED_FIELDS = (
        "id",
        "locationCode",
        "zoneId",
        "isActive",
    )
