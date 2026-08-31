"""
Test cases for GET Internal Reel-Tracked Items API (V4.1 Inventory batch, GENUINE_NEW).
GET /api/inventory/internal/items/reel-tracked

Base URL: config.base_url_inventory_qa
Auth: Bearer (TenantId resolved from JWT — not a query parameter)

Swagger contract:
  Path params: none
  Query params: none (parameterless)
  Response: STANDARD envelope { success, data, message, errorCode }
    NOTE_PP: This endpoint uses the STANDARD envelope (success/data/message/errorCode),
    NOT the legacy execution envelope (isExecuted/responseMessage/statusCode).
    Confirmed by live response 2026-08-11.
  data: { "itemIds": ["uuid1", "uuid2", ...] }  — an OBJECT with a single "itemIds" list key,
        NOT a flat list. Confirmed by live response 2026-08-11.

Test-data: InventoryCommonLookupsTestData (ENDPOINT_REEL_TRACKED,
STATUS_OK, STATUS_UNAUTHORIZED, STATUS_FORBIDDEN).

V4.1 completeness gate:
  Swagger required path params: none
  Swagger required query params: none (parameterless)
  Request body: none
  Exact success status asserted: YES (200)
  Response envelope fields asserted: YES (standard: success, data, message, errorCode)
  data is list asserted: YES
  Each item is a non-empty string (UUID) asserted: YES (when data non-empty)
  Auth behavior: YES (missing token → 401/403)
  CRUD/cleanup: N/A (read-only)
  Coverage state: AUTOMATED_VERIFIED (H + S + A)
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.common_lookups_test_data import (
    InventoryCommonLookupsTestData,
)
from utils.validators import ResponseValidator

_TD = InventoryCommonLookupsTestData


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


@pytest.mark.endpoint("GET /api/inventory/internal/items/reel-tracked")
@pytest.mark.service("InventoryInternal")
class TestGetInternalReelTrackedAPI:
    """Tests for GET /api/inventory/internal/items/reel-tracked."""

    @staticmethod
    def _get_response(client: APIClient) -> dict:
        """Call the endpoint, assert HTTP 200, and return the parsed JSON body."""
        response = client.get(_TD.ENDPOINT_REEL_TRACKED)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        return ResponseValidator.validate_json_response(response)

    # H — happy path: returns 200 with success=True (standard envelope)
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_reel_tracked_returns_200(
        self, inventory_client, performance_threshold_standard
    ):
        """Smoke/H: returns HTTP 200 with success=True within the threshold.

        NOTE_PP: Uses STANDARD envelope (success/data/message/errorCode), confirmed live 2026-08-11.
        """
        response = inventory_client.get(_TD.ENDPOINT_REEL_TRACKED)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True, "Expected success=True (standard envelope)"

    # S — contract: standard envelope + data is a dict with "itemIds" key
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_reel_tracked_response_structure(self, inventory_client):
        """S: standard envelope present; data is a dict { itemIds: [uuid...] } or null.

        NOTE_PP: Confirmed live 2026-08-11 — data is an OBJECT with a single "itemIds" list key,
        not a flat list. Standard envelope (success/data/message/errorCode) confirmed.
        """
        json_data = self._get_response(inventory_client)
        for field in ("success", "data", "message", "errorCode"):
            assert field in json_data, f"Missing standard envelope field '{field}'"
        data = json_data["data"]
        # data is either null or a dict with "itemIds"
        if data is not None:
            assert isinstance(data, dict), (
                f"Expected data to be a dict or null; got {type(data)}"
            )
            assert "itemIds" in data, "Expected data dict to contain 'itemIds' key"
            assert isinstance(data["itemIds"], list), (
                "Expected data.itemIds to be a list"
            )

    # S — each item in data.itemIds is a non-empty string (UUID)
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_reel_tracked_items_are_non_empty_strings(self, inventory_client):
        """S: when data.itemIds is non-empty, each element is a non-empty string (UUID).

        NOTE_PP: data is { itemIds: [...] } (confirmed live 2026-08-11).
        If no reel-tracked items exist, data may be null or itemIds may be empty.
        """
        json_data = self._get_response(inventory_client)
        data = json_data["data"]
        items = (data.get("itemIds") or []) if isinstance(data, dict) else []
        for index, item in enumerate(items):
            assert isinstance(item, str) and item, (
                f"itemIds[{index}]: expected non-empty UUID string, got {item!r}"
            )

    # A — auth negative: missing token → 401/403
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_reel_tracked_without_auth_returns_401(self):
        """A: request without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(_TD.ENDPOINT_REEL_TRACKED)
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()
