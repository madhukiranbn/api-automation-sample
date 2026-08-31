"""
Test cases for GET Common Adjust Quantity API (V4.1 Inventory batch 2, GENUINE_NEW).
GET /api/Common/AdjustQuantity

Base URL: config.base_url_inventory_qa
Auth: Bearer

Swagger contract:
  Path params: none
  Optional query params:
    MapID (integer) — inventory map row identifier; returns display data for that row
  Response: legacy execution envelope { data: ..., responseMessage, isExecuted, statusCode }
  data: quantity-adjustment display data for the identified inventory map row

Test-data: InventoryCommonLookupsTestData (ENDPOINT_ADJUST_QUANTITY,
ENVELOPE_FIELDS, STATUS_OK, STATUS_UNAUTHORIZED, STATUS_FORBIDDEN,
get_adjust_quantity_params()).

V4.1 completeness gate:
  Swagger required path params: none
  Swagger required query params: none (MapID is optional)
  MapID filter: NOT covered — cannot safely derive a real MapID without DB access
    or a separate inventory map creation flow (which is a complex mutation).
    Recorded as gap; operation remains PARTIAL.
  Request body: none
  Exact success status asserted: YES (200)
  Response envelope fields asserted: YES
  isExecuted asserted: YES
  Auth behavior: YES (missing token → 401/403)
  CRUD/cleanup: N/A (read-only)
  Coverage state: PARTIAL — H+S+A covered; MapID filter not covered (no safe data source)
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


@pytest.mark.endpoint("GET /api/common/adjustquantity")
@pytest.mark.service("InventoryCommon")
class TestGetCommonAdjustQuantityAPI:
    """Tests for GET /api/Common/AdjustQuantity."""

    @staticmethod
    def _get_response(client: APIClient, params: dict = None) -> dict:
        """Call the endpoint, assert HTTP 200, and return the parsed JSON body."""
        response = client.get(_TD.ENDPOINT_ADJUST_QUANTITY, params=params)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        return ResponseValidator.validate_json_response(response)

    # H — happy path: no params returns 200 with legacy envelope
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_adjustquantity_returns_200(
        self, inventory_client, performance_threshold_standard
    ):
        """Smoke/H: returns HTTP 200 with legacy envelope within the threshold.

        NOTE_PP: When no MapID is provided, the API returns 200 with isExecuted=False
        (no matching row — this is valid behavior, not an error). The smoke test
        asserts HTTP 200 and envelope presence only; isExecuted value is not asserted
        here since it depends on QA data availability.
        """
        response = inventory_client.get(_TD.ENDPOINT_ADJUST_QUANTITY)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert "isExecuted" in json_data, "Expected 'isExecuted' field in envelope"

    # S — contract: legacy envelope present
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_adjustquantity_response_structure(self, inventory_client):
        """S: legacy envelope fields present in response."""
        json_data = self._get_response(inventory_client)
        for field in _TD.ENVELOPE_FIELDS:
            assert field in json_data, f"Missing envelope field '{field}'"

    # A — auth negative: missing token → 401/403
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_adjustquantity_without_auth_returns_401(self):
        """A: request without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(_TD.ENDPOINT_ADJUST_QUANTITY)
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()
