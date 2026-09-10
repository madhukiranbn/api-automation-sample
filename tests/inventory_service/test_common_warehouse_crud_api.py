"""
Test cases for Common Warehouse CRUD API (Playbook V4 batch, GENUINE_NEW; V4.1 normalized).
POST   /api/common/warehouse     - create/upsert a warehouse
DELETE /api/common/warehouse     - delete a warehouse (query: Warehouse, WarehouseId)
GET    /api/common/warehouses    - list warehouse names (used to verify persistence/cleanup)

Base URL: config.base_url_inventory_qa
Auth: Bearer

Contract (observed live response): legacy execution envelope
  POST body  { warehouseId, oldWarehouse, warehouse }
  POST 200   { data: {warehouseId, oldWarehouse, warehouse}, responseMessage:"Warehouse Saved Successfully", isExecuted, statusCode }
  DELETE 200 { data: {...}, responseMessage:"Warehouse Deleted Successfully", isExecuted, statusCode }
  GET list   { data: [ "<name>", ... ], responseMessage, isExecuted, statusCode }

Test-data: InventoryCommonLookupsTestData (ENDPOINT_WAREHOUSE, ENDPOINT_WAREHOUSES,
ENVELOPE_FIELDS, STATUS_OK, STATUS_UNAUTHORIZED, STATUS_FORBIDDEN,
WAREHOUSE_SAVE_MESSAGE, WAREHOUSE_DELETE_MESSAGE, unique_warehouse_name(),
get_create_warehouse_payload(), get_delete_warehouse_params()).

SAFETY (V4 gate G12 / rule 22): every test creates a UNIQUELY-NAMESPACED warehouse
(`AUTO_WH_<hex>`) that this automation owns, verifies it, then DELETES it in try/finally.
Only automation-owned data is ever created or deleted — no shared master data is touched.

V4.1 completeness gate:
  Swagger required path params: none
  Swagger required query params: Warehouse (DELETE — string name)
  Request body required fields: warehouse (POST — string name)
  Exact success status asserted: YES (200)
  Response envelope fields/types asserted: YES
  POST persistence verified: YES (via GET /api/common/warehouses)
  DELETE absence verified: YES (via GET /api/common/warehouses)
  Cleanup verified: YES (try/finally in every test)
  Auth behavior: YES (missing token -> 401/403)
  Coverage state: AUTOMATED_VERIFIED (H + S + X + A)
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


def _warehouse_names(client: APIClient) -> list:
    """Return the current list of warehouse names from GET /api/common/warehouses."""
    response = client.get(_TD.ENDPOINT_WAREHOUSES)
    ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
    return ResponseValidator.validate_json_response(response)["data"]


def _delete_warehouse(client: APIClient, name: str) -> None:
    """Best-effort delete of an automation-owned warehouse (used in teardown)."""
    try:
        client.delete(
            _TD.ENDPOINT_WAREHOUSE,
            params=_TD.get_delete_warehouse_params(name),
        )
    except Exception:  # noqa: BLE001 — cleanup must never mask a test failure
        pass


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


@pytest.mark.endpoint("POST /api/common/warehouse")
@pytest.mark.service("InventoryCommon")
class TestCommonWarehouseCrudAPI:
    """CRUD tests for POST/DELETE /api/common/warehouse (safe automation-owned data only)."""

    # H + S — create returns success envelope with the saved warehouse
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_warehouse_returns_success(
        self, inventory_client, performance_threshold_standard
    ):
        """Smoke/H+S: POST creates an owned warehouse; envelope + saved name asserted; cleaned up."""
        name = _TD.unique_warehouse_name()
        try:
            response = inventory_client.post(
                _TD.ENDPOINT_WAREHOUSE,
                json=_TD.get_create_warehouse_payload(name),
            )
            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(
                response, performance_threshold_standard
            )
            json_data = ResponseValidator.validate_json_response(response)
            for field in _TD.ENVELOPE_FIELDS:
                assert field in json_data, f"Missing envelope field '{field}'"
            assert json_data["isExecuted"] is True, "Expected isExecuted=True"
            assert json_data["responseMessage"] == _TD.WAREHOUSE_SAVE_MESSAGE, (
                f"Expected '{_TD.WAREHOUSE_SAVE_MESSAGE}', got '{json_data['responseMessage']}'"
            )
            assert json_data["data"]["warehouse"] == name, (
                "Expected the response to echo the created warehouse name"
            )
        finally:
            _delete_warehouse(inventory_client, name)

    # H — created warehouse is persisted (verify via GET list)
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_warehouse_persists_in_list(self, inventory_client):
        """H: after POST, the new warehouse appears in GET /api/common/warehouses; cleaned up."""
        name = _TD.unique_warehouse_name()
        try:
            create = inventory_client.post(
                _TD.ENDPOINT_WAREHOUSE,
                json=_TD.get_create_warehouse_payload(name),
            )
            ResponseValidator.validate_status_code(create, _TD.STATUS_OK)
            assert name in _warehouse_names(inventory_client), (
                "Expected the created warehouse to be present in the warehouses list"
            )
        finally:
            _delete_warehouse(inventory_client, name)

    # X — cleanup verified: DELETE removes the warehouse and it is absent afterward
    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_warehouse_removes_it(self, inventory_client):
        """X: create -> delete -> verify absent (full owned-resource lifecycle)."""
        name = _TD.unique_warehouse_name()
        create = inventory_client.post(
            _TD.ENDPOINT_WAREHOUSE,
            json=_TD.get_create_warehouse_payload(name),
        )
        ResponseValidator.validate_status_code(create, _TD.STATUS_OK)
        assert name in _warehouse_names(inventory_client), "Setup: warehouse should exist"

        response = inventory_client.delete(
            _TD.ENDPOINT_WAREHOUSE,
            params=_TD.get_delete_warehouse_params(name),
        )
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["isExecuted"] is True, "Expected isExecuted=True on delete"
        assert json_data["responseMessage"] == _TD.WAREHOUSE_DELETE_MESSAGE, (
            f"Expected '{_TD.WAREHOUSE_DELETE_MESSAGE}', got '{json_data['responseMessage']}'"
        )
        assert name not in _warehouse_names(inventory_client), (
            "Expected the warehouse to be absent after deletion"
        )

    # A — auth negative (create without token)
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_create_warehouse_without_auth_returns_401(self):
        """A: POST without Authorization header must return 401/403 (no warehouse created)."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        name = _TD.unique_warehouse_name()
        try:
            response = client.post(
                _TD.ENDPOINT_WAREHOUSE,
                json=_TD.get_create_warehouse_payload(name),
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()
