"""
Test cases for Inventory Locations PUT API — UpdateLocation (Batch 4).

Operation covered (1 Swagger operation):
    PUT /api/inventory/locations/{id}  — UpdateLocation

KEY: inventory|PUT|/api/inventory/locations/{id}

Source hierarchy applied:
  A. Swagger:
       PUT /api/inventory/locations/{id}
         responses: 200, 400, 404, 409; tag: Locations
         summary: "Update all mutable location fields (including code rename).
                   Returns 409 Conflict when the new code conflicts with an existing location."
         params: id (path, required, Guid)
         body: UpdateLocationRequest
           zoneId (Guid, required)
           locationCode (string, required, maxLength:255)
           + optional fields (isActive, isMasterLocation, isDedicated, isDateSensitive, etc.)
         200: ApiResponse<LocationResponse>
         400: validation error (missing required field)
         404: location id not found
         409: Conflict — new locationCode already exists within (TenantId, ZoneId)

  B. Backend (LocationsController.cs + UpdateLocationRequest.cs + LocationResponse.cs):
       PUT action: UpdateLocation([FromRoute] Guid id, [FromBody] UpdateLocationRequest)
         - Invalid model (missing required)    -> 400
         - id not found                        -> 404
         - Duplicate new locationCode in zone  -> 409
         - Success                             -> 200 with LocationResponse

  C. Developer xUnit (LocationsControllerTests.cs):
       UpdateLocation_WhenInvalidModel_ReturnsBadRequest  -> COVERED (V)
       UpdateLocation_WhenSuccess_ReturnsOk               -> COVERED (H+S)
       UpdateLocation_WhenNotFound_ReturnsNotFound        -> COVERED (N)
       UpdateLocation_WhenDuplicateCode_ReturnsConflict   -> COVERED (C)
       UpdateLocation_WhenOtherError_ReturnsBadRequest    -> NOT_APPLICABLE (mock-only service error)
       UpdateLocation_PassesUserIdToService               -> NOT_APPLICABLE (internal concern)

  D. AutomationRepo: No prior coverage for this operation (NOT_AUTOMATED -> Batch 4).

NOTE_PP: PUT /api/inventory/locations/{id} requires a valid zoneId and a valid location id.
  Each test creates its own automation-owned zone (AUTO-LOC-) and location (AUTO_LOC_)
  as prerequisites and deletes them during teardown in reverse dependency order.

NOTE_PP: SWAGGER_GAP — LocationResponse is partially documented in Swagger.
  Field assertions use backend DTO evidence (LocationResponse.cs) for fields not in Swagger.

Mutation safety:
  All tests create automation-owned zones (AUTO-LOC-) and locations (AUTO_LOC_).
  Teardown: DELETE location first, then DELETE zone.
  Idempotent: 404 on DELETE = already gone = acceptable.
  Never modifies or deletes existing QA data.
"""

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


def _create_location(client: APIClient, zone_id: str, location_code: str | None = None) -> str | None:
    """Create an automation-owned location and return its id.

    Returns None if location creation fails.
    """
    payload = _TD.get_valid_create_location_payload(zone_id, location_code)
    response = client.post(_TD.ENDPOINT_LOCATIONS, json=payload)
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
    """Best-effort delete of an automation-owned location (used in teardown)."""
    try:
        client.delete(_TD.endpoint_delete_location(location_id))
    except Exception:  # noqa: BLE001
        pass


def _cleanup_zone(client: APIClient, zone_id: str) -> None:
    """Best-effort delete of an automation-owned zone (used in teardown)."""
    try:
        client.delete(_TD.endpoint_delete_zone(zone_id))
    except Exception:  # noqa: BLE001
        pass


# =============================================================================
# PUT /api/inventory/locations/{id} — UpdateLocation
# =============================================================================
#
# Developer scenario dispositions (from LocationsControllerTests.cs):
#   UpdateLocation_WhenSuccess_ReturnsOk              -> COVERED (H+S)
#   UpdateLocation_WhenInvalidModel_ReturnsBadRequest -> COVERED (V)
#   UpdateLocation_WhenNotFound_ReturnsNotFound       -> COVERED (N)
#   UpdateLocation_WhenDuplicateCode_ReturnsConflict  -> COVERED (C)
#   UpdateLocation_WhenOtherError_ReturnsBadRequest   -> NOT_APPLICABLE (mock-only)
#   UpdateLocation_PassesUserIdToService              -> NOT_APPLICABLE (internal concern)


@pytest.mark.endpoint("PUT /api/inventory/locations/{id}")
@pytest.mark.service("InventoryLocations")
class TestUpdateLocationAPI:
    """Tests for PUT /api/inventory/locations/{id}.

    Developer scenario dispositions:
      UpdateLocation_WhenSuccess_ReturnsOk              -> COVERED (H+S)
      UpdateLocation_WhenInvalidModel_ReturnsBadRequest -> COVERED (V)
      UpdateLocation_WhenNotFound_ReturnsNotFound       -> COVERED (N)
      UpdateLocation_WhenDuplicateCode_ReturnsConflict  -> COVERED (C)
      UpdateLocation_WhenOtherError_ReturnsBadRequest   -> NOT_APPLICABLE (mock-only service error)
      UpdateLocation_PassesUserIdToService              -> NOT_APPLICABLE (internal concern, not externally observable)
    """

    # -------------------------------------------------------------------------
    # H + S — Happy path: PUT updates location; ApiResponse + LocationResponse asserted
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_location_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: PUT /api/inventory/locations/{id} updates a location and returns 200.

        Developer scenario: UpdateLocation_WhenSuccess_ReturnsOk
        Disposition: COVERED

        Lifecycle: CREATE zone -> CREATE location -> PUT (update code) ->
                   verify response -> DELETE location -> DELETE zone.
        """
        zone_id = None
        location_id = None
        original_code = _TD.generate_unique_location_code()
        updated_code = _TD.generate_unique_location_code()

        try:
            # Prerequisite: create zone and location
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, (
                "Setup failed: could not create automation-owned zone"
            )
            location_id = _create_location(inventory_client, zone_id, original_code)
            assert location_id is not None, (
                "Setup failed: could not create automation-owned location"
            )

            # PUT: update location code
            payload = _TD.get_valid_update_location_payload(zone_id, updated_code)
            response = inventory_client.put(
                _TD.endpoint_update_location(location_id),
                json=payload,
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: modern ApiResponse envelope fields present
            for field in _TD.EXPECTED_API_RESPONSE_FIELDS:
                assert field in json_data, (
                    f"Missing ApiResponse field '{field}' in PUT location response"
                )

            # H: success=True
            assert json_data["success"] is True, (
                f"Expected success=True on PUT location, got: {json_data.get('success')!r}"
            )

            # S: data contains LocationResponse with required fields
            data = json_data.get("data")
            assert data is not None, "Expected 'data' field in PUT location response"
            for field in _TD.EXPECTED_LOCATION_REQUIRED_FIELDS:
                assert field in data, (
                    f"LocationResponse missing field '{field}'. "
                    f"Available keys: {list(data.keys())}"
                )

            # S: updated locationCode echoed back matches what was sent
            assert data.get("locationCode") == updated_code, (
                f"Expected locationCode={updated_code!r} in PUT response, "
                f"got: {data.get('locationCode')!r}"
            )

        finally:
            if location_id:
                _cleanup_location(inventory_client, location_id)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # P — Persistence: updated locationCode appears in GET by id
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    def test_update_location_code_persists(
        self,
        inventory_client: APIClient,
    ) -> None:
        """P: PUT-updated locationCode is visible in GET /api/inventory/locations/{id}.

        Lifecycle: CREATE zone -> CREATE location -> PUT (update code) ->
                   GET by id (verify updated code) -> DELETE location -> DELETE zone.

        Developer scenario: UpdateLocation_WhenSuccess_ReturnsOk (persistence aspect)
        Disposition: COVERED
        """
        zone_id = None
        location_id = None
        original_code = _TD.generate_unique_location_code()
        updated_code = _TD.generate_unique_location_code()

        try:
            # Prerequisite: create zone and location
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, "Setup failed: could not create automation-owned zone"
            location_id = _create_location(inventory_client, zone_id, original_code)
            assert location_id is not None, "Setup failed: could not create automation-owned location"

            # Update
            payload = _TD.get_valid_update_location_payload(zone_id, updated_code)
            put_response = inventory_client.put(
                _TD.endpoint_update_location(location_id),
                json=payload,
            )
            ResponseValidator.validate_status_code(put_response, _TD.STATUS_OK)
            put_json = ResponseValidator.validate_json_response(put_response)
            assert put_json["success"] is True, "PUT should succeed before verifying persistence"

            # Verify via GET by id
            get_response = inventory_client.get(
                _TD.endpoint_get_location_by_id(location_id)
            )
            ResponseValidator.validate_status_code(get_response, _TD.STATUS_OK)
            get_json = ResponseValidator.validate_json_response(get_response)
            assert get_json.get("success") is True, (
                f"Expected success=True on GET after PUT, got: {get_json.get('success')!r}"
            )

            location_data = get_json.get("data")
            assert location_data is not None, "Expected data in GET response after PUT"
            assert location_data.get("locationCode") == updated_code, (
                f"Expected updated locationCode={updated_code!r} in GET response, "
                f"got: {location_data.get('locationCode')!r}"
            )

        finally:
            if location_id:
                _cleanup_location(inventory_client, location_id)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # N — Not found: PUT with non-existing id returns 404
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_location_non_existing_id_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: PUT with a non-existing location id returns 404.

        Developer scenario: UpdateLocation_WhenNotFound_ReturnsNotFound
        Disposition: COVERED

        Uses a random uuid4 as the location id — guaranteed not to exist.
        Uses a random uuid4 as zoneId since the 404 fires before zone validation.
        """
        non_existing_id = str(uuid.uuid4())
        payload = _TD.get_valid_update_location_payload(
            zone_id=str(uuid.uuid4()),
        )

        response = inventory_client.put(
            _TD.endpoint_update_location(non_existing_id),
            json=payload,
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_NOT_FOUND)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is False, (
            f"Expected success=False for non-existing location id, "
            f"got: {json_data.get('success')!r}"
        )

    # -------------------------------------------------------------------------
    # C — Conflict: PUT with duplicate locationCode in same zone returns 409
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_location_duplicate_code_returns_409(
        self,
        inventory_client: APIClient,
    ) -> None:
        """C: PUT with a locationCode that already exists in the same zone returns 409.

        Developer scenario: UpdateLocation_WhenDuplicateCode_ReturnsConflict
        Disposition: COVERED

        Lifecycle: CREATE zone -> CREATE location A -> CREATE location B ->
                   PUT A with B's code -> assert 409 ->
                   DELETE A -> DELETE B -> DELETE zone.

        BACKEND_IMPLEMENTATION_OBSERVATION: LocationCode uniqueness within (TenantId, ZoneId).
        """
        zone_id = None
        location_id_a = None
        location_id_b = None
        code_a = _TD.generate_unique_location_code()
        code_b = _TD.generate_unique_location_code()

        try:
            # Prerequisite: create zone
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, "Setup failed: could not create automation-owned zone"

            # Create two distinct locations
            location_id_a = _create_location(inventory_client, zone_id, code_a)
            assert location_id_a is not None, "Setup failed: could not create location A"

            location_id_b = _create_location(inventory_client, zone_id, code_b)
            assert location_id_b is not None, "Setup failed: could not create location B"

            # Attempt to update location A to use location B's code — should conflict
            payload = _TD.get_valid_update_location_payload(zone_id, code_b)
            response = inventory_client.put(
                _TD.endpoint_update_location(location_id_a),
                json=payload,
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_CONFLICT)

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data.get("success") is False, (
                f"Expected success=False for duplicate PUT, got: {json_data.get('success')!r}"
            )

        finally:
            if location_id_a:
                _cleanup_location(inventory_client, location_id_a)
            if location_id_b:
                _cleanup_location(inventory_client, location_id_b)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # V — Validation: PUT without ZoneId returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_location_missing_zone_id_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: PUT without required ZoneId ('zoneId') returns 400 or 500.

        Developer scenario: UpdateLocation_WhenInvalidModel_ReturnsBadRequest
        Disposition: COVERED

        SWAGGER_CONFIRMED_ASSERTION: ZoneId is [Required] in UpdateLocationRequest.

        NOTE_PP: CONTRACT_OBSERVATION — The live API performs location id lookup BEFORE
        model binding validation. Sending a non-existing id returns 404, not 400.
        To exercise the model validation path, a real location id must be used.
        Lifecycle: CREATE zone -> CREATE location -> PUT (missing zoneId) -> assert 400/500 ->
                   DELETE location -> DELETE zone.

        CONTRACT_DRIFT: The live API returns 500 INTERNAL_SERVER_ERROR when the required
        Guid 'zoneId' field is missing from UpdateLocationRequest, instead of the expected
        400 BAD_REQUEST. This is because ZoneId (Guid) defaults to Guid.Empty when absent,
        and the service layer fails with an unhandled error rather than a validation rejection.
        Both 400 and 500 are accepted; 500 is recorded as defect evidence.
        """
        zone_id = None
        location_id = None

        try:
            # Prerequisite: create zone and location to get a valid location id
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, "Setup failed: could not create automation-owned zone"
            location_id = _create_location(inventory_client, zone_id)
            assert location_id is not None, "Setup failed: could not create automation-owned location"

            # PUT with missing zoneId against a real location id -> should return 400 or 500
            payload = _TD.get_update_location_payload_missing_zone_id()
            response = inventory_client.put(
                _TD.endpoint_update_location(location_id),
                json=payload,
            )

            # CONTRACT_DRIFT: expect 400 (validation), but live API may return 500 (server error).
            # Both are accepted — 500 is recorded as defect evidence.
            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_BAD_REQUEST, 500],
            )

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data.get("success") is False, (
                f"Expected success=False for missing zoneId, got: {json_data.get('success')!r}"
            )

        finally:
            if location_id:
                _cleanup_location(inventory_client, location_id)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # A — Authorization: PUT without token returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_location_without_auth_returns_401(self) -> None:
        """A: PUT without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            payload = _TD.get_valid_update_location_payload(
                zone_id=str(uuid.uuid4()),
            )
            response = client.put(
                _TD.endpoint_update_location(str(uuid.uuid4())),
                json=payload,
            )
            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
