"""
Test cases for GET Admin Description By Item API (V4.1 Inventory batch 2, GENUINE_NEW).
GET /api/Admin/descriptionbyitem

Base URL: config.base_url_inventory_qa
Auth: Bearer

Swagger contract:
  Path params: none
  Optional query params:
    ItemNumber (string) — item number to look up description for
  Response: legacy execution envelope { data: ..., responseMessage, isExecuted, statusCode }
  data: item description string (or null when no item matches)

Test-data: InventoryMasterAdminTestData (ENDPOINT_ADMIN_DESCRIPTIONBYITEM,
STATUS_OK, STATUS_UNAUTHORIZED, STATUS_FORBIDDEN, get_descriptionbyitem_params()).

V4.1 completeness gate:
  Swagger required path params: none
  Swagger required query params: none (ItemNumber is optional)
  ItemNumber filter: covered (B — derive a real ItemNumber from GET /api/common/searchitem,
    then look up its description; skip if no items exist in QA)
  Request body: none
  Exact success status asserted: YES (200)
  Response envelope fields asserted: YES
  isExecuted asserted: YES
  Auth behavior: YES (missing token → 401/403)
  CRUD/cleanup: N/A (read-only)
  Coverage state: AUTOMATED_VERIFIED (H + S + B + A)
    — B covered dynamically from searchitem response; skip-safe when no QA data
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.common_lookups_test_data import (
    InventoryCommonLookupsTestData,
)
from test_data.inventory_service.inventory_master_admin_test_data import (
    InventoryMasterAdminTestData,
)
from utils.validators import ResponseValidator

_TD = InventoryMasterAdminTestData
_LTD = InventoryCommonLookupsTestData  # for searchitem endpoint to derive real ItemNumber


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


@pytest.mark.endpoint("GET /api/admin/descriptionbyitem")
@pytest.mark.service("InventoryMasterAdmin")
class TestGetAdminDescriptionByItemAPI:
    """Tests for GET /api/Admin/descriptionbyitem."""

    @staticmethod
    def _get_response(client: APIClient, params: dict = None) -> dict:
        """Call the endpoint, assert HTTP 200, and return the parsed JSON body."""
        response = client.get(_TD.ENDPOINT_ADMIN_DESCRIPTIONBYITEM, params=params)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        return ResponseValidator.validate_json_response(response)

    # H — happy path: no params returns 200 with isExecuted=True
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_descriptionbyitem_returns_200(
        self, inventory_client, performance_threshold_standard
    ):
        """Smoke/H: returns HTTP 200 with isExecuted=True within the threshold."""
        response = inventory_client.get(_TD.ENDPOINT_ADMIN_DESCRIPTIONBYITEM)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["isExecuted"] is True, "Expected isExecuted=True"

    # S — contract: legacy envelope present
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_descriptionbyitem_response_structure(self, inventory_client):
        """S: legacy envelope fields (data, responseMessage, isExecuted, statusCode) present."""
        json_data = self._get_response(inventory_client)
        for field in ("data", "responseMessage", "isExecuted", "statusCode"):
            assert field in json_data, f"Missing envelope field '{field}'"

    # B — ItemNumber filter: derive a real item number from searchitem and look up its description
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_descriptionbyitem_with_real_item_number(self, inventory_client):
        """B: ItemNumber filter returns description for a real item from QA.

        NOTE_PP: The ItemNumber is derived dynamically from GET /api/common/searchitem
        (public endpoint). If no items exist in QA, the test is skipped.
        """
        search = inventory_client.get(_LTD.ENDPOINT_SEARCHITEM)
        ResponseValidator.validate_status_code(search, _TD.STATUS_OK)
        search_data = ResponseValidator.validate_json_response(search)
        items = search_data.get("data") or []
        if not items:
            pytest.skip("No items in QA to derive a real ItemNumber for descriptionbyitem")
        item_number = items[0]["itemNumber"]
        json_data = self._get_response(
            inventory_client,
            params=_TD.get_descriptionbyitem_params(item_number=item_number),
        )
        assert json_data["isExecuted"] is True, (
            f"Expected isExecuted=True for ItemNumber '{item_number}'"
        )

    # A — auth negative: missing token → 401/403
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_descriptionbyitem_without_auth_returns_401(self):
        """A: request without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(_TD.ENDPOINT_ADMIN_DESCRIPTIONBYITEM)
            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
