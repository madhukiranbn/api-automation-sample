"""
Test cases for GET Legacy Carousel Zones API (V4.1 Inventory Batch 3, GENUINE_NEW).
GET /api/zones/carouselZones

Base URL: config.base_url_inventory_qa
Auth: Bearer

Swagger contract (LegacyZones controller):
  Path params: none
  Query params: none (parameterless)
  Response: BARE ARRAY (NO envelope) — list of { zone, zoneName } objects directly.
    NOTE_PP: This endpoint does NOT use the standard or legacy execution envelope.
    It returns a plain JSON array. Confirmed from Swagger description:
    "returns all carousel zones as a bare list of { zone, zoneName } objects, no envelope."

Test-data: InventoryZoneTestData (ENDPOINT_CAROUSEL_ZONES, CAROUSEL_ZONE_ITEM_FIELDS,
STATUS_OK, STATUS_UNAUTHORIZED, STATUS_FORBIDDEN).

V4.1 completeness gate:
  Swagger required path params: none
  Swagger required query params: none (parameterless)
  Request body: none
  Exact success status asserted: YES (200)
  Response is bare array asserted: YES
  Item fields (zone, zoneName) asserted: YES (when list non-empty)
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


@pytest.mark.endpoint("GET /api/zones/carouselzones")
@pytest.mark.service("InventoryLegacyZones")
class TestGetLegacyCarouselZonesAPI:
    """Tests for GET /api/zones/carouselZones (bare array, no envelope)."""

    # H — happy path: returns 200 with a JSON array
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_carousel_zones_returns_200(
        self, inventory_client, performance_threshold_standard
    ):
        """Smoke/H: returns HTTP 200 with a JSON array within the threshold.

        NOTE_PP: This endpoint returns a bare array (no envelope). The response
        body is parsed as a list directly, not as {success, data, ...}.
        """
        response = inventory_client.get(_TD.ENDPOINT_CAROUSEL_ZONES)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, list), (
            "Expected a bare JSON array (no envelope); "
            f"got {type(json_data)}"
        )

    # S — contract: each item has zone and zoneName fields
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_carousel_zones_item_structure(self, inventory_client):
        """S: when data is non-empty, each item has 'zone' and 'zoneName' string fields.

        NOTE_PP: If no carousel zones exist in QA, the list may be empty.
        The test asserts item contract for items that ARE present; empty list is valid.
        """
        response = inventory_client.get(_TD.ENDPOINT_CAROUSEL_ZONES)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, list), "Expected a bare JSON array"
        for index, item in enumerate(json_data):
            for field in _TD.CAROUSEL_ZONE_ITEM_FIELDS:
                assert field in item, (
                    f"Carousel zone at index {index} missing field '{field}'"
                )
            assert isinstance(item["zone"], str), (
                f"Item {index}: zone expected str, got {type(item['zone'])}"
            )
            assert isinstance(item["zoneName"], str), (
                f"Item {index}: zoneName expected str, got {type(item['zoneName'])}"
            )

    # A — auth negative: missing token → 401/403
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_carousel_zones_without_auth_returns_401(self):
        """A: request without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(_TD.ENDPOINT_CAROUSEL_ZONES)
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()
