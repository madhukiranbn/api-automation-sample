"""
Test cases for GET Inventory Location Name by ID API (V4.1 Inventory Batch 4, GENUINE_NEW).
GET /api/inventory/location-names/{id}

Base URL: config.base_url_inventory_qa
Auth: Bearer

Swagger contract:
  Path param: id (string, required — GUID)
  Response: standard envelope { success, data, message, errorCode }
  data: single location name object (id, name, isActive, ...)
  Returns 404 if not found or soft-deleted.

Test-data: InventoryLocationNamesTestData (get_location_name_by_id_endpoint(),
STANDARD_ENVELOPE_FIELDS, STATUS_OK, STATUS_CREATED, STATUS_UNAUTHORIZED,
STATUS_FORBIDDEN, STATUS_NOT_FOUND, unique_location_name(),
get_create_location_name_payload()).

V4.1 completeness gate:
  Swagger required path params: id (string, GUID) — covered
  B: real location name id derived from POST (create → GET by id → verify → delete)
  N: non-existing GUID → 404 ✅
  A: 401/403 ✅
  Cleanup: try/finally ✅
  Coverage state: AUTOMATED_VERIFIED (H+S+B+N+A)
"""

import uuid

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.inventory_location_names_test_data import (
    InventoryLocationNamesTestData,
)
from utils.validators import ResponseValidator

_TD = InventoryLocationNamesTestData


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


@pytest.mark.endpoint("GET /api/inventory/location-names/{id}")
@pytest.mark.service("InventoryLocationNames")
class TestGetInventoryLocationNameByIdAPI:
    """Tests for GET /api/inventory/location-names/{id}."""

    # H + B + S — create owned location name, GET by id, verify, delete
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_location_name_by_id_returns_200(
        self, inventory_client, performance_threshold_standard
    ):
        """Smoke/H+B+S: POST → GET by id → verify → DELETE (full owned-resource lifecycle).

        NOTE_PP: Creates an automation-owned location name (AUTO_LN_<hex>), retrieves
        it by id, asserts the response, then cleans up. POST returns 201 (not 200).
        """
        name = _TD.unique_location_name()
        location_name_id = None
        try:
            create = inventory_client.post(
                _TD.ENDPOINT_LOCATION_NAMES,
                json=_TD.get_create_location_name_payload(name),
            )
            ResponseValidator.validate_status_code(create, _TD.STATUS_CREATED)
            create_data = ResponseValidator.validate_json_response(create).get("data")
            location_name_id = create_data.get("id") if isinstance(create_data, dict) else None
            assert location_name_id, "Setup: POST did not return a location name id"

            response = inventory_client.get(
                _TD.get_location_name_by_id_endpoint(location_name_id)
            )
            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True, "Expected success=True"
            for field in _TD.STANDARD_ENVELOPE_FIELDS:
                assert field in json_data, f"Missing envelope field '{field}'"
            data = json_data.get("data")
            assert data is not None, "Expected data to be present"
            if isinstance(data, dict):
                assert data.get("name") == name, (
                    f"Expected data.name='{name}', got '{data.get('name')}'"
                )
        finally:
            if location_name_id:
                try:
                    inventory_client.delete(
                        _TD.get_location_name_by_id_endpoint(location_name_id)
                    )
                except Exception:  # noqa: BLE001
                    pass

    # N — non-existing id returns 404
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_location_name_by_non_existing_id_returns_404(self, inventory_client):
        """N: GET with a non-existing GUID must return 404."""
        response = inventory_client.get(
            _TD.get_location_name_by_id_endpoint(str(uuid.uuid4()))
        )
        ResponseValidator.validate_status_code(response, _TD.STATUS_NOT_FOUND)

    # A — auth negative
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_location_name_by_id_without_auth_returns_401(self):
        """A: request without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                _TD.get_location_name_by_id_endpoint(str(uuid.uuid4()))
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()
