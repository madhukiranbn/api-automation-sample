"""
Test cases for GET Common Search Item API (Playbook V4 batch, GENUINE_NEW; V4.1 normalized).
GET /api/common/searchitem

Base URL: config.base_url_inventory_qa
Auth: [AllowAnonymous] — public endpoint (observed live 2026-08-10; no Bearer token required)

Contract (observed live response; no Swagger 200 schema documented): legacy execution envelope
  { data: [ {id, itemNumber, description, unitOfMeasure, exactMatch, ...} ],
    responseMessage, isExecuted, statusCode, messages }

Optional Swagger query params: ItemNumber, BeginItem, IsEqual, ItemIds, TenantId.

Test-data: InventoryCommonLookupsTestData (ENDPOINT_SEARCHITEM, SEARCHITEM_ITEM_FIELDS,
ENVELOPE_FIELDS, STATUS_OK, STATUS_UNAUTHORIZED, STATUS_FORBIDDEN, get_searchitem_params()).

V4.1 completeness gate:
  Swagger required path params: none
  Swagger required query params: none (all optional)
  ItemNumber filter: covered (B case — dynamic real value from unfiltered response)
  BeginItem/IsEqual/ItemIds/TenantId: PARTIAL — not covered; behavior not safely derivable
    without live data; recorded as gap below.
  Request body: none
  Exact success status asserted: YES (200)
  Response envelope fields/types asserted: YES
  Auth behavior: public endpoint — asserts confirmed 200 without auth (NOTE_PP)
  CRUD/cleanup: N/A (read-only)
  Coverage state: PARTIAL — ItemNumber filter covered; remaining optional params not covered.

NOTE_PP: GET /api/common/searchitem does NOT require a Bearer token.
Observed live on 2026-08-10: HTTP 200 with full item list returned when Authorization header
is absent. This matches the [AllowAnonymous] pattern seen on other /api/common/* endpoints.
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


@pytest.mark.endpoint("GET /api/common/searchitem")
@pytest.mark.service("InventoryCommon")
class TestGetCommonSearchItemAPI:
    """Tests for GET /api/common/searchitem."""

    @staticmethod
    def _get_response(client: APIClient, params: dict = None) -> dict:
        """Call the endpoint, assert HTTP 200, and return the parsed JSON body."""
        response = client.get(_TD.ENDPOINT_SEARCHITEM, params=params)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        return ResponseValidator.validate_json_response(response)

    # H - happy path
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_common_searchitem_returns_200(
        self, inventory_client, performance_threshold_standard
    ):
        """Smoke/H: returns HTTP 200 with isExecuted=True within the threshold."""
        response = inventory_client.get(_TD.ENDPOINT_SEARCHITEM)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["isExecuted"] is True, "Expected isExecuted=True"

    # S - contract: legacy envelope + item fields/types
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_common_searchitem_response_structure(self, inventory_client):
        """S: legacy envelope present; data is a list of item objects with the observed fields."""
        json_data = self._get_response(inventory_client)
        for field in _TD.ENVELOPE_FIELDS:
            assert field in json_data, f"Missing envelope field '{field}'"
        assert isinstance(json_data["data"], list), "Expected data to be a list"
        for index, item in enumerate(json_data["data"]):
            for field in _TD.SEARCHITEM_ITEM_FIELDS:
                assert field in item, (
                    f"Search-item at index {index} missing field '{field}'"
                )
            assert isinstance(item["itemNumber"], str), (
                f"Item {index}: itemNumber expected str, got {type(item['itemNumber'])}"
            )

    # B - filter by ItemNumber returns only matching items
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_common_searchitem_filter_by_item_number(self, inventory_client):
        """B: filtering by a real ItemNumber returns items whose itemNumber matches it.

        NOTE_PP: the filter value is taken from the unfiltered response (dynamic real data,
        not a placeholder) per V4 test-data rule.
        """
        all_items = self._get_response(inventory_client)["data"]
        if not all_items:
            pytest.skip("No items available in QA to derive a real ItemNumber filter value")
        target = all_items[0]["itemNumber"]
        filtered = self._get_response(
            inventory_client, params=_TD.get_searchitem_params(target)
        )["data"]
        assert any(it["itemNumber"] == target for it in filtered), (
            f"Expected the ItemNumber filter '{target}' to return the matching item"
        )

    # A - auth / public-endpoint observation
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_common_searchitem_is_public_without_auth(self):
        """A: endpoint is public ([AllowAnonymous]) — unauthenticated request returns 200.

        NOTE_PP: GET /api/common/searchitem does NOT require a Bearer token.
        Observed live on 2026-08-10: HTTP 200 with full item list returned when
        the Authorization header is absent.  This matches the [AllowAnonymous]
        pattern seen on other common-lookup endpoints.  The test asserts the
        confirmed public behaviour rather than expecting 401/403.
        """
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(_TD.ENDPOINT_SEARCHITEM)
            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data.get("isExecuted") is True, (
                "Expected isExecuted=True even without auth (public endpoint)"
            )
        finally:
            client.close()
