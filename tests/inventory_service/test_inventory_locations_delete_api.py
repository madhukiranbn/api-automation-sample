"""
Test cases for Inventory Locations DELETE API — DeleteLocation (Batch 4).

Operation covered (1 Swagger operation):
    DELETE /api/inventory/locations/{id}  — DeleteLocation

KEY: inventory|DELETE|/api/inventory/locations/{id}

Source hierarchy applied:
  A. Swagger:
       DELETE /api/inventory/locations/{id}
         responses: 200, 404, 409; tag: Locations
         summary: "Delete a location. Returns 409 Conflict when stock exists at the location
                   (mirrors delLocation SP guard)."
         params: id (path, required, Guid)
         200: ApiResponse (success=True)
         404: location not found
         409: Conflict — stock exists at the location

  B. Backend (LocationsController.cs):
       DELETE action: DeleteLocation([FromRoute] Guid id)
         - id not found           -> 404
         - Location has stock     -> 409 (LOCATION_HAS_STOCK or similar)
         - Success                -> 200 ApiResponse { success=True }

  C. Developer xUnit (LocationsControllerTests.cs):
       DeleteLocation_WhenSuccess_ReturnsOk             -> COVERED (H+X)
       DeleteLocation_WhenNotFound_ReturnsNotFound      -> COVERED (N)
       DeleteLocation_WhenLocationHasStock_ReturnsConflict -> COVERED (C — note below)
       DeleteLocation_WhenOtherError_ReturnsBadRequest  -> NOT_APPLICABLE (mock-only service error)

  D. AutomationRepo: No prior coverage for this operation (NOT_AUTOMATED -> Batch 4).

NOTE_PP: The 409 Conflict (stock exists) scenario requires a location with actual stock.
  Seeding real stock into a location is outside the scope of the automation test data
  available in this batch (no stock-creation endpoint is currently automated).
  Developer scenario DeleteLocation_WhenLocationHasStock_ReturnsConflict is classified
  BLOCKED (requires stock seed data) and recorded in the reconciliation table.

NOTE_PP: DELETE /api/inventory/locations/{id} requires a location with no stock.
  Automation-owned locations (AUTO_LOC_) created in this batch have no stock.
  The 200 happy path is therefore achievable and safe.

NOTE_PP: SWAGGER_GAP — DELETE 200 response body is not documented in Swagger components.
  Asserting only success=True and the ApiResponse envelope fields (confirmed from
  backend DTO evidence and observed behavior of similar DELETE endpoints in this service).

Mutation safety:
  All DELETE tests create automation-owned zones (AUTO-LOC-) and locations (AUTO_LOC_).
  Teardown: DELETE location first, then DELETE zone (if location deletion fails in test body).
  Idempotent: 404 on a second DELETE = already gone = acceptable.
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
# DELETE /api/inventory/locations/{id} — DeleteLocation
# =============================================================================
#
# Developer scenario dispositions (from LocationsControllerTests.cs):
#   DeleteLocation_WhenSuccess_ReturnsOk                -> COVERED (H+X)
#   DeleteLocation_WhenNotFound_ReturnsNotFound         -> COVERED (N)
#   DeleteLocation_WhenLocationHasStock_ReturnsConflict -> BLOCKED (requires stock seed data)
#   DeleteLocation_WhenOtherError_ReturnsBadRequest     -> NOT_APPLICABLE (mock-only service error)


@pytest.mark.endpoint("DELETE /api/inventory/locations/{id}")
@pytest.mark.service("InventoryLocations")
class TestDeleteLocationAPI:
    """Tests for DELETE /api/inventory/locations/{id}.

    Developer scenario dispositions:
      DeleteLocation_WhenSuccess_ReturnsOk                -> COVERED (H+X)
      DeleteLocation_WhenNotFound_ReturnsNotFound         -> COVERED (N)
      DeleteLocation_WhenLocationHasStock_ReturnsConflict -> BLOCKED
        Reason: 409 requires a location with existing stock. No stock-creation endpoint
        is currently automated in this batch. Stock seeding is outside available test data.
        This scenario will be revisited in a future batch when stock endpoints are automated.
      DeleteLocation_WhenOtherError_ReturnsBadRequest     -> NOT_APPLICABLE
        Reason: Mock-only service error path; not externally observable via HTTP API.
    """

    # -------------------------------------------------------------------------
    # H + X — Happy path: DELETE removes location; cleanup verified via GET
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_location_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+X: DELETE /api/inventory/locations/{id} removes an automation-owned location.

        Developer scenario: DeleteLocation_WhenSuccess_ReturnsOk
        Disposition: COVERED

        Lifecycle: CREATE zone -> CREATE location -> DELETE location ->
                   verify 200 + success=True -> GET by id (verify 404) -> DELETE zone.
        """
        zone_id = None
        location_id = None

        try:
            # Prerequisite: create zone and location
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, (
                "Setup failed: could not create automation-owned zone"
            )
            location_id = _create_location(inventory_client, zone_id)
            assert location_id is not None, (
                "Setup failed: could not create automation-owned location"
            )

            # DELETE the location
            response = inventory_client.delete(
                _TD.endpoint_delete_location(location_id)
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: modern ApiResponse envelope fields present
            for field in _TD.EXPECTED_API_RESPONSE_FIELDS:
                assert field in json_data, (
                    f"Missing ApiResponse field '{field}' in DELETE location response"
                )

            # H: success=True
            assert json_data["success"] is True, (
                f"Expected success=True on DELETE location, got: {json_data.get('success')!r}"
            )

            # X: verify the deleted location returns 404 on GET by id
            get_response = inventory_client.get(
                _TD.endpoint_get_location_by_id(location_id)
            )
            ResponseValidator.validate_status_code(get_response, _TD.STATUS_NOT_FOUND)

            # Mark location_id as None so teardown doesn't attempt a redundant DELETE
            location_id = None

        finally:
            # Cleanup: only needed if DELETE above failed mid-test
            if location_id:
                _cleanup_location(inventory_client, location_id)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # X — Idempotency: second DELETE on same id returns 404
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    def test_delete_location_second_delete_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """X: Second DELETE on the same location id returns 404 (idempotent verification).

        Lifecycle: CREATE zone -> CREATE location -> DELETE (1st, succeeds) ->
                   DELETE (2nd, 404) -> DELETE zone.

        Developer scenario: DeleteLocation_WhenSuccess_ReturnsOk (idempotency aspect)
        Disposition: COVERED
        """
        zone_id = None
        location_id = None

        try:
            # Prerequisite: create zone and location
            zone_id = _create_zone(inventory_client)
            assert zone_id is not None, "Setup failed: could not create automation-owned zone"
            location_id = _create_location(inventory_client, zone_id)
            assert location_id is not None, "Setup failed: could not create automation-owned location"

            # First DELETE: should succeed
            first_response = inventory_client.delete(
                _TD.endpoint_delete_location(location_id)
            )
            ResponseValidator.validate_status_code(first_response, _TD.STATUS_OK)
            first_json = ResponseValidator.validate_json_response(first_response)
            assert first_json["success"] is True, (
                "First DELETE should succeed before testing idempotency"
            )

            # Second DELETE: should return 404 (already gone)
            second_response = inventory_client.delete(
                _TD.endpoint_delete_location(location_id)
            )
            ResponseValidator.validate_status_code(second_response, _TD.STATUS_NOT_FOUND)

            second_json = ResponseValidator.validate_json_response(second_response)
            assert second_json.get("success") is False, (
                f"Expected success=False on second DELETE, got: {second_json.get('success')!r}"
            )

            # Mark location_id as None so teardown skips redundant cleanup
            location_id = None

        finally:
            if location_id:
                _cleanup_location(inventory_client, location_id)
            if zone_id:
                _cleanup_zone(inventory_client, zone_id)

    # -------------------------------------------------------------------------
    # N — Not found: DELETE with non-existing id returns 404
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_location_non_existing_id_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: DELETE with a non-existing location id returns 404.

        Developer scenario: DeleteLocation_WhenNotFound_ReturnsNotFound
        Disposition: COVERED

        Uses a random uuid4 as the location id — guaranteed not to exist.
        """
        non_existing_id = str(uuid.uuid4())

        response = inventory_client.delete(
            _TD.endpoint_delete_location(non_existing_id)
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_NOT_FOUND)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is False, (
            f"Expected success=False for non-existing location id, "
            f"got: {json_data.get('success')!r}"
        )

    # -------------------------------------------------------------------------
    # A — Authorization: DELETE without token returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_location_without_auth_returns_401(self) -> None:
        """A: DELETE without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.delete(
                _TD.endpoint_delete_location(str(uuid.uuid4()))
            )
            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
