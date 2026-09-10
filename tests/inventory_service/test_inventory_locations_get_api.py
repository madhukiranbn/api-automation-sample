"""
Test cases for GET Inventory Locations API (V4.1 Inventory Batch 3, GENUINE_NEW).
GET /api/inventory/locations

Base URL: config.base_url_inventory_qa
Auth: Bearer

Swagger contract (Locations controller):
  Path params: none
  Query params: none (parameterless)
  Response: standard envelope { success, data:[...], message, errorCode }
  data: list of all active location objects for the tenant

Test-data: InventoryZoneTestData (ENDPOINT_INVENTORY_LOCATIONS,
STATUS_OK, STATUS_UNAUTHORIZED, STATUS_FORBIDDEN).

V4.1 completeness gate:
  Swagger required path params: none
  Swagger required query params: none (parameterless)
  Request body: none
  Exact success status asserted: YES (200)
  Response envelope fields asserted: YES (standard: success, data, message, errorCode)
  data is list asserted: YES
  Auth behavior: YES (missing token → 401/403)
  CRUD/cleanup: N/A (read-only)
  Coverage state: AUTOMATED_VERIFIED (H + S + A)
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.inventory_zone_test_data import InventoryZoneTestData
from utils.validators import ResponseValidator

_TD = InventoryZoneTestData

# Standard envelope fields for locations (same as other Inventory Service APIs)
_STANDARD_ENVELOPE_FIELDS = ("success", "data", "message", "errorCode")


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


@pytest.mark.endpoint("GET /api/inventory/locations")
@pytest.mark.service("InventoryLocations")
class TestGetInventoryLocationsAPI:
    """Tests for GET /api/inventory/locations."""

    @staticmethod
    def _get_response(client: APIClient) -> dict:
        """Call the endpoint, assert HTTP 200, and return the parsed JSON body."""
        response = client.get(_TD.ENDPOINT_INVENTORY_LOCATIONS)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        return ResponseValidator.validate_json_response(response)

    # H — happy path: returns 200 with success=True
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_inventory_locations_returns_200(
        self, inventory_client, performance_threshold_standard
    ):
        """Smoke/H: returns HTTP 200 with success=True within the threshold."""
        response = inventory_client.get(_TD.ENDPOINT_INVENTORY_LOCATIONS)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True, "Expected success=True"

    # S — contract: standard envelope + data is a list
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_inventory_locations_response_structure(self, inventory_client):
        """S: standard envelope present (success, data, message, errorCode); data is a list."""
        json_data = self._get_response(inventory_client)
        for field in _STANDARD_ENVELOPE_FIELDS:
            assert field in json_data, f"Missing standard envelope field '{field}'"
        assert isinstance(json_data["data"], list), "Expected data to be a list"

    # A — auth negative: missing token → 401/403
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_inventory_locations_without_auth_returns_401(self):
        """A: request without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(_TD.ENDPOINT_INVENTORY_LOCATIONS)
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()
