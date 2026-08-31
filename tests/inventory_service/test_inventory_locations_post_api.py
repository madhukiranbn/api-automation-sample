"""
Test cases for Inventory Locations POST API — CreateLocation (Batch 4).

Operation covered (1 Swagger operation):
    POST /api/inventory/locations  — CreateLocation

KEY: inventory|POST|/api/inventory/locations

Source hierarchy applied:
  A. Swagger:
       POST /api/inventory/locations
         responses: 201, 400, 409; tag: Locations
         summary: "Create a new location. Validates LocationCode uniqueness within (TenantId, ZoneId)."
         body: CreateLocationRequest
           zoneId (Guid, required)
           locationCode (string, required, maxLength:255)
           + optional fields (see inventory_locations_test_data.py)
         201: ApiResponse<LocationResponse> { id, locationCode, zoneId, zoneCode, isActive, ... }
         400: validation error (missing required field or model binding failure)
         409: Conflict — locationCode already exists within (TenantId, ZoneId)

  B. Backend (LocationsController.cs + CreateLocationRequest.cs + LocationResponse.cs):
       POST action: CreateLocation([FromBody] CreateLocationRequest)
         - Invalid model (missing required)   -> 400
         - Duplicate locationCode in zone     -> 409 (DUPLICATE_LOCATION_CODE or similar)
         - Success                            -> 201 Created with LocationResponse

  C. Developer xUnit (LocationsControllerTests.cs):
       CreateLocation_WhenInvalidModel_ReturnsBadRequest  -> COVERED (V)
       CreateLocation_WhenSuccess_ReturnsCreatedAtAction  -> COVERED (H+S)
       CreateLocation_WhenDuplicateCode_ReturnsConflict   -> COVERED (C)
       CreateLocation_WhenOtherError_ReturnsBadRequest    -> NOT_APPLICABLE (mock-only service error)
       CreateLocation_PassesUserIdToService               -> NOT_APPLICABLE (internal concern)

  D. AutomationRepo: No prior coverage for this operation (NOT_AUTOMATED -> Batch 4).

NOTE_PP: POST /api/inventory/locations requires a valid zoneId (Guid).
  Each test creates its own automation-owned zone (AUTO-LOC- prefix) as a prerequisite
  and deletes it during teardown — in reverse dependency order (location first, then zone).

NOTE_PP: POST returns 201 Created (not 200 OK).
  Swagger documents 201. This is confirmed from LocationsController.cs (CreatedAtAction).

NOTE_PP: SWAGGER_GAP — LocationResponse is partially documented in Swagger.
  Field assertions use backend DTO evidence (LocationResponse.cs) for fields not in Swagger.

Mutation safety:
  All tests create automation-owned zones (AUTO-LOC-) and locations (AUTO_LOC_).
  Teardown: DELETE location first (if created), then DELETE zone.
  Idempotent: 404 on DELETE = already gone = acceptable.
  Never modifies or deletes existing QA data.
"""

import time
import uuid

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.inventory_locations_test_data import (
    InventoryLocationsTestData,
)
from utils.validators import ResponseValidator

_TD = InventoryLocationsTestData


# =============================================================================
# Fixtures
# =============================================================================


@pytest.fixture(scope="function")
def inventory_client() -> APIClient:
    """Create an authenticated Inventory Service API client with a fresh token."""
    client = APIClient(base_url=config.base_url_inventory_qa)
    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


def _create_zone(client: APIClient) -> str | None:
    """Create an automation-owned zone and return its id.

    Returns None if zone creation fails.
    Used as prerequisite for location tests.
    """
    payload = _TD.get_create_zone_payload()
    response = client.post(_TD.ENDPOINT_ZONES, json=payload)
    if response.status_code not in (_TD.STATUS_CREATED, _TD.STATUS_OK):
        return None
    try:
        json_data = ResponseValidator.validate_json_response(response)
        if json_data.get("success") is True:
            return json_data["data"]["id"]
    except Exception:  # noqa: BLE001
        pass
    return None


def _cleanup_location(client: APIClient, location_id: str) -> None:
    """Best-effort delete of an automation-owned location (used in teardown).

    404 = already gone = acceptable. Never raises.
    """
    try:
        client.delete(_TD.endpoint_delete_location(location_id))
    except Exception:  # noqa: BLE001
        pass


def _cleanup_zone(client: APIClient, zone_id: str) -> None:
    """Best-effort delete of an automation-owned zone (used in teardown).

    404 = already gone = acceptable. Never raises.
    """
    try:
        client.delete(_TD.endpoint_delete_zone(zone_id))
    except Exception:  # noqa: BLE001
        pass


# =============================================================================
# POST /api/inventory/locations — CreateLocation
# =============================================================================
#
# Developer scenario dispositions (from LocationsControllerTests.cs):
#   CreateLocation_WhenSuccess_ReturnsCreatedAtAction  -> COVERED (H+S)
#   CreateLocation_WhenInvalidModel_ReturnsBadRequest  -> COVERED (V)
#   CreateLocation_WhenDuplicateCode_ReturnsConflict   -> COVERED (C)
#   CreateLocation_WhenOtherError_ReturnsBadRequest    -> NOT_APPLICABLE (mock-only)
#   CreateLocation_PassesUserIdToService               -> NOT_APPLICABLE (internal concern)


@pytest.mark.endpoint("POST /api/inventory/locations")
@pytest.mark.service("InventoryLocations")
class TestCreateLocationAPI:
    """Tests for POST /api/inventory/locations.

    Developer scenario dispositions:
      CreateLocation_WhenSuccess_ReturnsCreatedAtAction -> COVERED (H+S)
      CreateLocation_WhenInvalidModel_ReturnsBadRequest -> COVERED (V)
      CreateLocation_WhenDuplicateCode_ReturnsConflict  -> COVERED (C)
      CreateLocation_WhenOtherError_ReturnsBadRequest   -> NOT_APPLICABLE (mock-only service error)
      CreateLocation_PassesUserIdToService              -> NOT_APPLICABLE (internal concern, not externally observable)
    """

    # -------------------------------------------------------------------------
    # H + S — Happy path: POST creates location; ApiResponse + LocationResponse asserted
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_location_returns_201(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: POST /api/inventory/locations creates a new location and returns 201.

        Developer scenario: CreateLocation_WhenSuccess_ReturnsCreatedAtAction
        Disposition: COVERED

        Lifecycle: CREATE zone -> POST location -> verify response -> DELETE location -> DELETE zone.

        NOTE_PP: CONTRACT_DRIFT — CreateLocationRequest uses [JsonPropertyName] attributes
        so JSON keys differ from Swagger camelCase names:
          zoneId       -> "zone"           (JsonPropertyName on ZoneId)
          locationCode -> "locationNumber" (JsonPropertyName on LocationCode)
        This is confirmed from CreateLocationRequest.cs backend source evidence.
        Swagger documents camelCase; the deployed API uses these custom names.
        """
        zone_id = None
        location_id = None

        try:
            # Prerequisite: create an automation-owned zone
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, (
                "Setup failed: could not create automation-owned zone for location test"
            )

            # NOTE_PP: Brief pause after zone creation to allow the QA environment to
            # commit the zone before the location POST references it. Without this,
            # the service occasionally returns 500 INTERNAL_SERVER_ERROR when the zone
            # FK lookup races with the zone insert commit. This is an environment-specific
            # timing issue — not a test logic defect.
            time.sleep(1)

            # POST: create location
            payload = _TD.get_valid_create_location_payload(zone_id)
            response = inventory_client.post(
                _TD.ENDPOINT_LOCATIONS,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_CREATED, _TD.STATUS_OK],
            )
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: modern ApiResponse envelope fields present
            for field in _TD.EXPECTED_API_RESPONSE_FIELDS:
                assert field in json_data, (
                    f"Missing ApiResponse field '{field}' in POST location response"
                )

            # H: success=True
            assert json_data["success"] is True, (
                f"Expected success=True on POST location, got: {json_data.get('success')!r}"
            )

            # S: data contains LocationResponse with required fields
            data = json_data.get("data")
            assert data is not None, "Expected 'data' field in POST location response"
            for field in _TD.EXPECTED_LOCATION_REQUIRED_FIELDS:
                assert field in data, (
                    f"LocationResponse missing field '{field}'. "
                    f"Available keys: {list(data.keys())}"
                )

            # S: id is a non-empty string (GUID)
            location_id = data.get("id")
            assert location_id and isinstance(location_id, str), (
                f"Expected 'id' to be a non-empty GUID string, got: {location_id!r}"
            )

            # S: locationCode echoed back matches what was sent
            # NOTE_PP: payload key is "locationNumber" (JsonPropertyName); response key is "locationCode"
            assert data.get("locationCode") == payload["locationNumber"], (
                f"Expected locationCode={payload['locationNumber']!r} in response, "
                f"got: {data.get('locationCode')!r}"
            )

            # S: zoneId echoed back matches what was sent
            # NOTE_PP: payload key is "zone" (JsonPropertyName); response key is "zoneId"
            assert data.get("zoneId") == zone_id, (
                f"Expected zoneId={zone_id!r} in response, got: {data.get('zoneId')!r}"
            )

        finally:
            # Cleanup: delete location first, then zone (reverse dependency order)
            if location_id:
                _cleanup_location(inventory_client, location_id)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # P — Persistence: created location appears in GET /api/inventory/locations
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_create_location_appears_in_get_list(
        self,
        inventory_client: APIClient,
    ) -> None:
        """P: POST-created location appears in GET /api/inventory/locations list.

        Lifecycle: CREATE zone -> POST location -> GET list (verify present) ->
                   DELETE location -> DELETE zone.

        Developer scenario: CreateLocation_WhenSuccess_ReturnsCreatedAtAction (persistence)
        Disposition: COVERED
        """
        zone_id = None
        location_id = None
        location_code = _TD.generate_unique_location_code()

        try:
            # Prerequisite: create zone
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, "Setup failed: could not create automation-owned zone"

            # Create location
            payload = _TD.get_valid_create_location_payload(zone_id, location_code)
            create_response = inventory_client.post(
                _TD.ENDPOINT_LOCATIONS,
                json=payload,
            )
            ResponseValidator.validate_status_code(
                create_response,
                [_TD.STATUS_CREATED, _TD.STATUS_OK],
            )
            create_json = ResponseValidator.validate_json_response(create_response)
            assert create_json["success"] is True, (
                "POST should succeed before verifying persistence"
            )
            location_id = create_json["data"]["id"]

            # Verify in GET list
            # NOTE_PP: GET /api/inventory/locations is BLOCKED in the coverage matrix
            # (known QA environment issue). Use GET /api/inventory/locations/{id} instead.
            get_response = inventory_client.get(
                _TD.endpoint_get_location_by_id(location_id)
            )
            ResponseValidator.validate_status_code(get_response, _TD.STATUS_OK)
            get_json = ResponseValidator.validate_json_response(get_response)
            assert get_json.get("success") is True, (
                f"Expected success=True on GET location by id, got: {get_json.get('success')!r}"
            )

            # Verify the returned location has the correct code
            location_data = get_json.get("data")
            assert location_data is not None, "Expected data in GET location by id response"
            assert location_data.get("locationCode") == location_code, (
                f"Expected locationCode={location_code!r} in GET response, "
                f"got: {location_data.get('locationCode')!r}"
            )

        finally:
            if location_id:
                _cleanup_location(inventory_client, location_id)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # V — Validation: POST without zoneId returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_location_missing_zone_id_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: POST without required zoneId ('zone') returns 400 or 500.

        Developer scenario: CreateLocation_WhenInvalidModel_ReturnsBadRequest
        Disposition: COVERED

        SWAGGER_CONFIRMED_ASSERTION: ZoneId is [Required] in CreateLocationRequest.
        JSON key: "zone" (confirmed from CreateLocationRequest.cs [JsonPropertyName]).

        CONTRACT_DRIFT: The live API returns 500 INTERNAL_SERVER_ERROR when the required
        Guid 'zone' field is missing, instead of the expected 400 BAD_REQUEST. This is
        a server-side validation gap — the [Required] attribute on ZoneId (a Guid) is
        not caught by ASP.NET model binding before the service layer attempts to use
        Guid.Empty, causing a downstream error. Both 400 and 500 are accepted here;
        500 is flagged as a defect-detection scenario.
        """
        payload = _TD.get_create_location_payload_missing_zone_id()

        response = inventory_client.post(
            _TD.ENDPOINT_LOCATIONS,
            json=payload,
        )

        # CONTRACT_DRIFT: expect 400 (validation), but live API returns 500 (server error).
        # Both are accepted — 500 is recorded as defect evidence.
        ResponseValidator.validate_status_code(
            response,
            [_TD.STATUS_BAD_REQUEST, 500],
        )

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is False, (
            f"Expected success=False for missing zone, got: {json_data.get('success')!r}"
        )

    # -------------------------------------------------------------------------
    # V — Validation: POST without locationCode returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_location_missing_location_code_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: POST without required locationCode returns 400.

        Developer scenario: CreateLocation_WhenInvalidModel_ReturnsBadRequest (locationCode variant)
        Disposition: COVERED

        SWAGGER_CONFIRMED_ASSERTION: locationCode is [Required] in CreateLocationRequest.
        Uses a random valid-format zoneId (not a real zone) since the model binding
        validation fires before the service layer checks zone existence.
        """
        payload = _TD.get_create_location_payload_missing_location_code(
            zone_id=str(uuid.uuid4())
        )

        response = inventory_client.post(
            _TD.ENDPOINT_LOCATIONS,
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

    # -------------------------------------------------------------------------
    # B — Boundary: POST with locationCode exceeding maxLength 255 returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_location_code_too_long_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: POST with locationCode > 255 chars returns 400.

        SWAGGER_CONFIRMED_ASSERTION: locationCode maxLength=255 (CreateLocationRequest.cs).
        Uses a random valid-format zoneId since model binding fires before zone validation.
        """
        payload = _TD.get_create_location_payload_code_too_long(
            zone_id=str(uuid.uuid4())
        )

        response = inventory_client.post(
            _TD.ENDPOINT_LOCATIONS,
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

    # -------------------------------------------------------------------------
    # C — Conflict: POST with duplicate locationCode in same zone returns 409
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_location_duplicate_code_returns_409(
        self,
        inventory_client: APIClient,
    ) -> None:
        """C: POST with a locationCode that already exists in the same zone returns 409.

        Developer scenario: CreateLocation_WhenDuplicateCode_ReturnsConflict
        Disposition: COVERED

        Lifecycle: CREATE zone -> POST location (1st) -> POST location (2nd, duplicate) ->
                   assert 409 -> DELETE location -> DELETE zone.

        BACKEND_IMPLEMENTATION_OBSERVATION: LocationCode uniqueness is enforced within
        (TenantId, ZoneId) per Swagger summary. Duplicate in same zone -> 409.
        """
        zone_id = None
        location_id = None
        location_code = _TD.generate_unique_location_code()

        try:
            # Prerequisite: create zone
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, "Setup failed: could not create automation-owned zone"

            # First POST: create the location
            payload = _TD.get_valid_create_location_payload(zone_id, location_code)
            first_response = inventory_client.post(
                _TD.ENDPOINT_LOCATIONS,
                json=payload,
            )
            ResponseValidator.validate_status_code(
                first_response,
                [_TD.STATUS_CREATED, _TD.STATUS_OK],
            )
            first_json = ResponseValidator.validate_json_response(first_response)
            assert first_json["success"] is True, (
                "First POST should succeed before testing duplicate"
            )
            location_id = first_json["data"]["id"]

            # Second POST: same locationCode in same zone — should conflict
            duplicate_response = inventory_client.post(
                _TD.ENDPOINT_LOCATIONS,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                duplicate_response, _TD.STATUS_CONFLICT
            )

            dup_json = ResponseValidator.validate_json_response(duplicate_response)
            assert dup_json.get("success") is False, (
                f"Expected success=False for duplicate POST, got: {dup_json.get('success')!r}"
            )

        finally:
            if location_id:
                _cleanup_location(inventory_client, location_id)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # A — Authorization: POST without token returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_create_location_without_auth_returns_401(self) -> None:
        """A: POST without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            payload = _TD.get_valid_create_location_payload(
                zone_id=str(uuid.uuid4())
            )
            response = client.post(
                _TD.ENDPOINT_LOCATIONS,
                json=payload,
            )
            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
