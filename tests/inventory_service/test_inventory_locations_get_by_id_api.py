"""
Test cases for Inventory Locations GET APIs — Batch 5.

Operations covered (5 Swagger operations):
    GET /api/inventory/locations/{id}               — GetLocationById
    GET /api/inventory/locations/by-code/{code}     — GetLocationByCode
    GET /api/inventory/locations/by-zone/{zoneId}   — GetLocationsByZone
    GET /api/inventory/locations/locationbegin      — GetLocationBegin
    GET /api/inventory/locations/locationend        — GetLocationEnd

Keys:
    inventory|GET|/api/inventory/locations/{id}
    inventory|GET|/api/inventory/locations/by-code/{id}
    inventory|GET|/api/inventory/locations/by-zone/{id}
    inventory|GET|/api/inventory/locations/locationbegin
    inventory|GET|/api/inventory/locations/locationend

Source hierarchy applied:
  A. Swagger:
       All five confirmed in current Swagger (Locations tag).
       GET /{id}         -> 200 (LocationResponse) | 404
       GET /by-code/{code} -> 200 | 404
       GET /by-zone/{zoneId} -> 200 (list)
       GET /locationbegin?prefix= -> 200 (list) | 400 (prefix required)
       GET /locationend?prefix=&beginLocation=&unique= -> 200 (list)

  B. Backend (LocationsController.cs):
       GetLocationById:    Ok(result) / NotFound(result) — ApiResponse envelope.
       GetLocationByCode:  Ok(result) / NotFound(result) — ApiResponse envelope.
       GetLocationsByZone: Ok(result) — ApiResponse envelope (list).
       GetLocationBegin:   BadRequest("prefix parameter is required.") if
                           string.IsNullOrWhiteSpace(prefix). Returns Ok(result.Data)
                           — BARE DATA (no ApiResponse wrapper).
       GetLocationEnd:     Returns Ok(result.Data) — BARE DATA (no ApiResponse wrapper).
                           All params optional (prefix="", beginLocation="", unique=true).

  C. Developer xUnit (LocationsControllerTests.cs):
       GetLocationById_WhenExists_ReturnsOk          -> COVERED (H+S)
       GetLocationById_WhenNotFound_ReturnsNotFound   -> COVERED (N)
       GetLocationByCode_WhenExists_ReturnsOk         -> COVERED (H+S)
       GetLocationByCode_WhenNotFound_ReturnsNotFound -> COVERED (N)
       GetLocationsByZone_ReturnsOkWithData           -> COVERED (H+S)
       GetLocationsByZone_WhenZoneEmpty_ReturnsOkWithEmptyList -> COVERED (B)
       GetLocationBegin_WhenPrefixProvided_ReturnsOkWithData   -> COVERED (H+S)
       GetLocationBegin_WhenPrefixEmpty_ReturnsBadRequest      -> COVERED (V)
       GetLocationBegin_WhenPrefixWhitespace_ReturnsBadRequest -> COVERED (V)
       GetLocationEnd_ReturnsOkWithData               -> COVERED (H+S)
       GetLocationEnd_WhenNoResults_ReturnsOkWithEmptyList     -> COVERED (B)
       GetLocations_CallsServiceWithCorrectTenantId   -> NOT_APPLICABLE (internal concern)
       CreateLocation_PassesUserIdToService           -> NOT_APPLICABLE (internal concern)
       UpdateLocation_PassesUserIdToService           -> NOT_APPLICABLE (internal concern)

  D. AutomationRepo:
       GET /api/inventory/locations/{id} was used incidentally in Batch 4 PUT/DELETE tests
       as a post-action verifier — those uses are INCIDENTAL (setup/teardown traffic).
       This file provides the primary coverage for all 5 GET operations.

NOTE_PP: GetLocationBegin and GetLocationEnd return BARE DATA (Ok(result.Data)), NOT the
  standard ApiResponse envelope {success, data, message, errorCode}. The response is a
  direct list (or string/object depending on the service result type). Tests assert only
  what is confirmed from backend evidence — a list or null at the top level.

NOTE_PP: For H cases that require a real location, automation creates its own zone
  (AUTO-LOC- prefix) and location (AUTO_LOC_ prefix) in a shared fixture and deletes them
  in teardown. The locationCode prefix AUTO_LOC_ is used for locationbegin/locationend
  prefix queries, ensuring the automation-owned location appears in results.

Mutation safety:
  Zone + location created per test class via class-scoped fixture.
  Cleanup: DELETE location -> DELETE zone in teardown.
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

# Standard ApiResponse envelope fields (used by GetLocationById/ByCode/ByZone)
_ENVELOPE = _TD.EXPECTED_API_RESPONSE_FIELDS


# =============================================================================
# Shared fixtures
# =============================================================================


@pytest.fixture(scope="function")
def inventory_client() -> APIClient:
    """Authenticated Inventory Service API client — function-scoped fresh token."""
    client = APIClient(base_url=config.base_url_inventory_qa)
    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


def _create_zone(client: APIClient) -> str | None:
    """Create an automation-owned zone and return its id. Returns None on failure."""
    payload = _TD.get_create_zone_payload()
    response = client.post(_TD.ENDPOINT_ZONES, json=payload)
    if response.status_code not in (_TD.STATUS_CREATED, _TD.STATUS_OK):
        return None
    try:
        j = ResponseValidator.validate_json_response(response)
        if j.get("success") is True:
            return j["data"]["id"]
    except Exception:  # noqa: BLE001
        pass
    return None


def _create_location(
    client: APIClient, zone_id: str, code: str | None = None
) -> tuple[str | None, str | None]:
    """Create an automation-owned location. Returns (location_id, location_code) or (None, None)."""
    code = code or _TD.generate_unique_location_code()
    payload = _TD.get_valid_create_location_payload(zone_id, code)
    response = client.post(_TD.ENDPOINT_LOCATIONS, json=payload)
    if response.status_code not in (_TD.STATUS_CREATED, _TD.STATUS_OK):
        return None, None
    try:
        j = ResponseValidator.validate_json_response(response)
        if j.get("success") is True:
            return j["data"]["id"], code
    except Exception:  # noqa: BLE001
        pass
    return None, None


def _cleanup_location(client: APIClient, location_id: str) -> None:
    """Best-effort DELETE of an automation-owned location."""
    try:
        client.delete(_TD.endpoint_delete_location(location_id))
    except Exception:  # noqa: BLE001
        pass


def _cleanup_zone(client: APIClient, zone_id: str) -> None:
    """Best-effort DELETE of an automation-owned zone."""
    try:
        client.delete(_TD.endpoint_delete_zone(zone_id))
    except Exception:  # noqa: BLE001
        pass


# =============================================================================
# GET /api/inventory/locations/{id} — GetLocationById
# =============================================================================
#
# Developer scenario dispositions (LocationsControllerTests.cs):
#   GetLocationById_WhenExists_ReturnsOk         -> COVERED (H+S)
#   GetLocationById_WhenNotFound_ReturnsNotFound  -> COVERED (N)
#   GetLocations_CallsServiceWithCorrectTenantId -> NOT_APPLICABLE (internal)


@pytest.mark.endpoint("GET /api/inventory/locations/{id}")
@pytest.mark.service("InventoryLocations")
class TestGetLocationByIdAPI:
    """Tests for GET /api/inventory/locations/{id}.

    Developer scenario dispositions:
      GetLocationById_WhenExists_ReturnsOk        -> COVERED (H+S)
      GetLocationById_WhenNotFound_ReturnsNotFound -> COVERED (N)
      GetLocations_CallsServiceWithCorrectTenantId -> NOT_APPLICABLE (internal)
    """

    # -------------------------------------------------------------------------
    # H + S — GET returns 200 with ApiResponse + LocationResponse fields
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_location_by_id_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /api/inventory/locations/{id} returns 200 with LocationResponse.

        Developer scenario: GetLocationById_WhenExists_ReturnsOk
        Disposition: COVERED

        Lifecycle: CREATE zone -> CREATE location -> GET by id -> assert -> DELETE.
        """
        zone_id = None
        location_id = None

        try:
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, "Setup: could not create zone"
            location_id, location_code = _create_location(inventory_client, zone_id)
            assert location_id is not None, "Setup: could not create location"

            response = inventory_client.get(
                _TD.endpoint_get_location_by_id(location_id)
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: ApiResponse envelope present
            for field in _ENVELOPE:
                assert field in json_data, f"Missing envelope field '{field}'"

            assert json_data["success"] is True, (
                f"Expected success=True, got: {json_data.get('success')!r}"
            )

            # S: LocationResponse required fields present
            data = json_data.get("data")
            assert data is not None, "Expected 'data' in response"
            for field in _TD.EXPECTED_LOCATION_REQUIRED_FIELDS:
                assert field in data, (
                    f"LocationResponse missing '{field}'. Keys: {list(data.keys())}"
                )

            # S: returned id matches what was requested
            assert data.get("id") == location_id, (
                f"Expected id={location_id!r}, got: {data.get('id')!r}"
            )

            # S: locationCode matches what was created
            assert data.get("locationCode") == location_code, (
                f"Expected locationCode={location_code!r}, got: {data.get('locationCode')!r}"
            )

        finally:
            if location_id:
                _cleanup_location(inventory_client, location_id)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # N — non-existing id returns 404
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_location_by_id_not_found_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: GET with a non-existing location id returns 404.

        Developer scenario: GetLocationById_WhenNotFound_ReturnsNotFound
        Disposition: COVERED
        """
        response = inventory_client.get(
            _TD.endpoint_get_location_by_id(str(uuid.uuid4()))
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_NOT_FOUND)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is False, (
            f"Expected success=False for non-existing id, got: {json_data.get('success')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_location_by_id_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                _TD.endpoint_get_location_by_id(str(uuid.uuid4()))
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# GET /api/inventory/locations/by-code/{code} — GetLocationByCode
# =============================================================================
#
# Developer scenario dispositions:
#   GetLocationByCode_WhenExists_ReturnsOk         -> COVERED (H+S)
#   GetLocationByCode_WhenNotFound_ReturnsNotFound  -> COVERED (N)


@pytest.mark.endpoint("GET /api/inventory/locations/by-code/{code}")
@pytest.mark.service("InventoryLocations")
class TestGetLocationByCodeAPI:
    """Tests for GET /api/inventory/locations/by-code/{code}.

    Developer scenario dispositions:
      GetLocationByCode_WhenExists_ReturnsOk        -> COVERED (H+S)
      GetLocationByCode_WhenNotFound_ReturnsNotFound -> COVERED (N)
    """

    # -------------------------------------------------------------------------
    # H + S — GET by code returns 200 with LocationResponse
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_location_by_code_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /api/inventory/locations/by-code/{code} returns 200.

        Developer scenario: GetLocationByCode_WhenExists_ReturnsOk
        Disposition: COVERED

        Lifecycle: CREATE zone -> CREATE location -> GET by code -> assert -> DELETE.
        """
        zone_id = None
        location_id = None

        try:
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, "Setup: could not create zone"
            location_id, location_code = _create_location(inventory_client, zone_id)
            assert location_id is not None, "Setup: could not create location"

            response = inventory_client.get(
                _TD.endpoint_get_location_by_code(location_code)
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            for field in _ENVELOPE:
                assert field in json_data, f"Missing envelope field '{field}'"

            assert json_data["success"] is True, (
                f"Expected success=True, got: {json_data.get('success')!r}"
            )

            data = json_data.get("data")
            assert data is not None, "Expected 'data' in response"
            for field in _TD.EXPECTED_LOCATION_REQUIRED_FIELDS:
                assert field in data, (
                    f"LocationResponse missing '{field}'. Keys: {list(data.keys())}"
                )

            # S: returned locationCode matches what was queried
            assert data.get("locationCode") == location_code, (
                f"Expected locationCode={location_code!r}, got: {data.get('locationCode')!r}"
            )

        finally:
            if location_id:
                _cleanup_location(inventory_client, location_id)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # N — non-existing code returns 404
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_location_by_code_not_found_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: GET with a code that does not exist returns 404.

        Developer scenario: GetLocationByCode_WhenNotFound_ReturnsNotFound
        Disposition: COVERED

        Uses a guaranteed-non-existent code (uuid4 hex — no location will have this code).
        """
        non_existing_code = f"NOEXIST_{uuid.uuid4().hex[:8].upper()}"
        response = inventory_client.get(
            _TD.endpoint_get_location_by_code(non_existing_code)
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_NOT_FOUND)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is False, (
            f"Expected success=False for non-existing code, got: {json_data.get('success')!r}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_location_by_code_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                _TD.endpoint_get_location_by_code("SOME_CODE")
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# GET /api/inventory/locations/by-zone/{zoneId} — GetLocationsByZone
# =============================================================================
#
# Developer scenario dispositions:
#   GetLocationsByZone_ReturnsOkWithData                    -> COVERED (H+S)
#   GetLocationsByZone_WhenZoneEmpty_ReturnsOkWithEmptyList -> COVERED (B)
#   GetLocations_CallsServiceWithCorrectTenantId            -> NOT_APPLICABLE (internal)


@pytest.mark.endpoint("GET /api/inventory/locations/by-zone/{zoneId}")
@pytest.mark.service("InventoryLocations")
class TestGetLocationsByZoneAPI:
    """Tests for GET /api/inventory/locations/by-zone/{zoneId}.

    Developer scenario dispositions:
      GetLocationsByZone_ReturnsOkWithData                    -> COVERED (H+S)
      GetLocationsByZone_WhenZoneEmpty_ReturnsOkWithEmptyList -> COVERED (B)
      GetLocations_CallsServiceWithCorrectTenantId            -> NOT_APPLICABLE (internal)
    """

    # -------------------------------------------------------------------------
    # H + S — GET by zone returns 200 with list containing the created location
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_locations_by_zone_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /api/inventory/locations/by-zone/{zoneId} returns 200 with data.

        Developer scenario: GetLocationsByZone_ReturnsOkWithData
        Disposition: COVERED

        Lifecycle: CREATE zone -> CREATE location -> GET by zone -> assert -> DELETE.
        """
        zone_id = None
        location_id = None

        try:
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, "Setup: could not create zone"
            location_id, location_code = _create_location(inventory_client, zone_id)
            assert location_id is not None, "Setup: could not create location"

            response = inventory_client.get(
                _TD.endpoint_get_locations_by_zone(zone_id)
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: ApiResponse envelope
            for field in _ENVELOPE:
                assert field in json_data, f"Missing envelope field '{field}'"

            assert json_data["success"] is True, (
                f"Expected success=True, got: {json_data.get('success')!r}"
            )

            # S: data is a list
            data = json_data.get("data")
            assert isinstance(data, list), (
                f"Expected data to be a list, got: {type(data).__name__}"
            )

            # P: the created location appears in the list
            location_codes = [item.get("locationCode", "") for item in data]
            assert location_code in location_codes, (
                f"Expected locationCode '{location_code}' in by-zone results. "
                f"Found (first 5): {location_codes[:5]}"
            )

        finally:
            if location_id:
                _cleanup_location(inventory_client, location_id)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # B — zone with no locations returns 200 with empty list
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_locations_by_zone_empty_zone_returns_empty_list(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: GET by-zone for a zone with no locations returns 200 with empty list.

        Developer scenario: GetLocationsByZone_WhenZoneEmpty_ReturnsOkWithEmptyList
        Disposition: COVERED

        Creates a zone with no locations, queries it, verifies empty list, deletes zone.
        """
        zone_id = None

        try:
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, "Setup: could not create zone"

            response = inventory_client.get(
                _TD.endpoint_get_locations_by_zone(zone_id)
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True, (
                f"Expected success=True for empty zone, got: {json_data.get('success')!r}"
            )

            data = json_data.get("data")
            assert isinstance(data, list), (
                f"Expected data to be a list, got: {type(data).__name__}"
            )
            assert len(data) == 0, (
                f"Expected empty list for zone with no locations, got {len(data)} items"
            )

        finally:
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_locations_by_zone_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                _TD.endpoint_get_locations_by_zone(str(uuid.uuid4()))
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# GET /api/inventory/locations/locationbegin — GetLocationBegin
# =============================================================================
#
# Developer scenario dispositions:
#   GetLocationBegin_WhenPrefixProvided_ReturnsOkWithData   -> COVERED (H+S)
#   GetLocationBegin_WhenPrefixEmpty_ReturnsBadRequest      -> COVERED (V)
#   GetLocationBegin_WhenPrefixWhitespace_ReturnsBadRequest -> COVERED (V)
#
# NOTE_PP: This endpoint returns Ok(result.Data) — BARE DATA, not an ApiResponse envelope.
# The response body is a list directly (or null). Tests assert only what is confirmed
# from backend source evidence.


@pytest.mark.endpoint("GET /api/inventory/locations/locationbegin")
@pytest.mark.service("InventoryLocations")
class TestGetLocationBeginAPI:
    """Tests for GET /api/inventory/locations/locationbegin.

    NOTE_PP: Returns bare Ok(result.Data) — NOT wrapped in ApiResponse envelope.
    Response is a list at the top level.

    Developer scenario dispositions:
      GetLocationBegin_WhenPrefixProvided_ReturnsOkWithData   -> COVERED (H+S)
      GetLocationBegin_WhenPrefixEmpty_ReturnsBadRequest      -> COVERED (V)
      GetLocationBegin_WhenPrefixWhitespace_ReturnsBadRequest -> COVERED (V)
    """

    # -------------------------------------------------------------------------
    # H + S — valid prefix returns 200 with list
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_location_begin_with_valid_prefix_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /locationbegin?prefix=AUTO_LOC returns 200 with a list.

        Developer scenario: GetLocationBegin_WhenPrefixProvided_ReturnsOkWithData
        Disposition: COVERED

        NOTE_PP: Uses the AUTO_LOC_ prefix shared by all automation-owned locations.
        The endpoint returns bare data (list), not an ApiResponse envelope.
        Creates a location to ensure at least one result exists for the prefix.
        Lifecycle: CREATE zone -> CREATE location -> GET locationbegin -> assert -> DELETE.
        """
        zone_id = None
        location_id = None

        try:
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, "Setup: could not create zone"
            location_id, location_code = _create_location(inventory_client, zone_id)
            assert location_id is not None, "Setup: could not create location"

            # Use the automation-owned prefix — guaranteed to match at least the created location
            response = inventory_client.get(
                _TD.ENDPOINT_LOCATION_BEGIN,
                params={"prefix": _TD.AUTO_LOCATION_CODE_PREFIX},
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: bare data — response is a list (not wrapped in ApiResponse)
            # NOTE_PP: Controller returns Ok(result.Data) directly — list at top level.
            assert isinstance(json_data, list), (
                f"Expected bare list response from locationbegin, got: {type(json_data).__name__}. "
                f"NOTE_PP: This endpoint returns Ok(result.Data), not an ApiResponse envelope."
            )

        finally:
            if location_id:
                _cleanup_location(inventory_client, location_id)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # V — empty prefix returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_location_begin_empty_prefix_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: GET /locationbegin?prefix= (empty string) returns 400.

        Developer scenario: GetLocationBegin_WhenPrefixEmpty_ReturnsBadRequest
        Disposition: COVERED

        BACKEND_CONFIRMED: Controller checks string.IsNullOrWhiteSpace(prefix)
        and returns BadRequest("prefix parameter is required.").
        """
        response = inventory_client.get(
            _TD.ENDPOINT_LOCATION_BEGIN,
            params={"prefix": ""},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

    # -------------------------------------------------------------------------
    # V — whitespace-only prefix returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_location_begin_whitespace_prefix_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: GET /locationbegin?prefix=   (whitespace) returns 400.

        Developer scenario: GetLocationBegin_WhenPrefixWhitespace_ReturnsBadRequest
        Disposition: COVERED

        BACKEND_CONFIRMED: Controller checks string.IsNullOrWhiteSpace(prefix).
        """
        response = inventory_client.get(
            _TD.ENDPOINT_LOCATION_BEGIN,
            params={"prefix": "   "},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

    # -------------------------------------------------------------------------
    # V — missing prefix param returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_location_begin_missing_prefix_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: GET /locationbegin with no prefix param returns 400.

        BACKEND_CONFIRMED: prefix has no default value -> model binding supplies null/empty
        -> IsNullOrWhiteSpace check fires -> BadRequest.
        """
        response = inventory_client.get(_TD.ENDPOINT_LOCATION_BEGIN)

        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_location_begin_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                _TD.ENDPOINT_LOCATION_BEGIN,
                params={"prefix": "AUTO_LOC"},
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# GET /api/inventory/locations/locationend — GetLocationEnd
# =============================================================================
#
# Developer scenario dispositions:
#   GetLocationEnd_ReturnsOkWithData            -> COVERED (H+S)
#   GetLocationEnd_WhenNoResults_ReturnsOkWithEmptyList -> COVERED (B)
#
# NOTE_PP: Returns Ok(result.Data) — BARE DATA (list), not ApiResponse envelope.
# All params optional: prefix="", beginLocation="", unique=true.


@pytest.mark.endpoint("GET /api/inventory/locations/locationend")
@pytest.mark.service("InventoryLocations")
class TestGetLocationEndAPI:
    """Tests for GET /api/inventory/locations/locationend.

    NOTE_PP: Returns bare Ok(result.Data) — NOT wrapped in ApiResponse envelope.
    All query params are optional (prefix="", beginLocation="", unique=true).

    Developer scenario dispositions:
      GetLocationEnd_ReturnsOkWithData                    -> COVERED (H+S)
      GetLocationEnd_WhenNoResults_ReturnsOkWithEmptyList -> COVERED (B)
    """

    # -------------------------------------------------------------------------
    # H + S — returns 200 with a list (all params optional)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_location_end_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /locationend (no params) returns 200 with a list.

        Developer scenario: GetLocationEnd_ReturnsOkWithData
        Disposition: COVERED

        NOTE_PP: All params optional. Calling with no params returns all location end
        values for the tenant. Response is bare list (Ok(result.Data)).
        """
        response = inventory_client.get(_TD.ENDPOINT_LOCATION_END)

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: bare data — list at top level
        # NOTE_PP: Controller returns Ok(result.Data) directly.
        assert isinstance(json_data, list), (
            f"Expected bare list response from locationend, got: {type(json_data).__name__}. "
            f"NOTE_PP: This endpoint returns Ok(result.Data), not an ApiResponse envelope."
        )

    # -------------------------------------------------------------------------
    # B — prefix that matches no locations returns 200 with empty list
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_location_end_no_match_prefix_returns_empty_list(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: GET /locationend?prefix=<guaranteed-non-existent> returns 200 with empty list.

        Developer scenario: GetLocationEnd_WhenNoResults_ReturnsOkWithEmptyList
        Disposition: COVERED
        """
        non_existing_prefix = f"NOEXIST_{uuid.uuid4().hex[:8].upper()}"
        response = inventory_client.get(
            _TD.ENDPOINT_LOCATION_END,
            params={"prefix": non_existing_prefix},
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, list), (
            f"Expected bare list response, got: {type(json_data).__name__}"
        )
        assert len(json_data) == 0, (
            f"Expected empty list for non-existent prefix, got {len(json_data)} items"
        )

    # -------------------------------------------------------------------------
    # B — with prefix filter returns 200 with filtered list
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_location_end_with_prefix_returns_200(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: GET /locationend?prefix=AUTO_LOC returns 200 with a list (may be empty or populated).

        Uses the automation-owned prefix. Validates the response is a list.
        Creates a location to ensure at least one matching result exists.
        Lifecycle: CREATE zone -> CREATE location -> GET locationend -> assert -> DELETE.
        """
        zone_id = None
        location_id = None

        try:
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, "Setup: could not create zone"
            location_id, location_code = _create_location(inventory_client, zone_id)
            assert location_id is not None, "Setup: could not create location"

            response = inventory_client.get(
                _TD.ENDPOINT_LOCATION_END,
                params={"prefix": _TD.AUTO_LOCATION_CODE_PREFIX},
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, list), (
                f"Expected bare list response from locationend, got: {type(json_data).__name__}"
            )

        finally:
            if location_id:
                _cleanup_location(inventory_client, location_id)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_location_end_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(_TD.ENDPOINT_LOCATION_END)
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()
