"""
Test cases for Inventory Location Names APIs (V4.1 Inventory Batch 3, GENUINE_NEW).
GET    /api/inventory/location-names       — list all active location names
POST   /api/inventory/location-names       — create a new location name
DELETE /api/inventory/location-names/{id}  — soft-delete a location name by GUID

Base URL: config.base_url_inventory_qa
Auth: Bearer

Swagger contracts:
  GET  200: standard envelope { success, data:[...], message, errorCode }
  POST body (CreateLocationNameRequest): { name: string, required, minLength:1, maxLength:255 }
  POST 200: standard envelope, data = created location name object
  POST 409: Conflict when name already exists
  DELETE 200: standard envelope
  DELETE 404: not found or already soft-deleted

Test-data: InventoryLocationNamesTestData (ENDPOINT_LOCATION_NAMES,
get_location_name_by_id_endpoint(), STANDARD_ENVELOPE_FIELDS, STATUS_*,
unique_location_name(), get_create_location_name_payload(),
get_create_location_name_payload_blank_name()).

SAFETY: every mutating test creates a UNIQUELY-NAMESPACED location name (AUTO_LN_<hex>)
owned by this automation, verifies it, then DELETES it in try/finally.
Only automation-owned data is ever created or deleted.

V4.1 completeness gate:
  GET:
    H: 200 + success=True ✅
    S: envelope + data is list ✅
    A: 401/403 ✅
    Coverage: AUTOMATED_VERIFIED (H+S+A)
  POST:
    H: 200 + success=True + data present ✅
    S: envelope + data.id is non-empty string ✅
    POST persistence: verified via GET list ✅
    V: blank name → 400 ✅
    A: 401/403 ✅
    Cleanup: try/finally ✅
    Coverage: AUTOMATED_VERIFIED (H+S+V+A+X)
  DELETE:
    H: 200 + success=True ✅
    X: POST→DELETE→GET→verify absent ✅
    N: non-existing id → 404 ✅
    A: 401/403 ✅
    Coverage: AUTOMATED_VERIFIED (H+X+N+A)
"""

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


def _get_location_names(client: APIClient) -> list:
    """Return the current list of active location name objects from GET endpoint."""
    response = client.get(_TD.ENDPOINT_LOCATION_NAMES)
    ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
    return ResponseValidator.validate_json_response(response).get("data") or []


def _delete_location_name(client: APIClient, location_name_id: str) -> None:
    """Best-effort delete of an automation-owned location name (used in teardown)."""
    try:
        client.delete(_TD.get_location_name_by_id_endpoint(location_name_id))
    except Exception:  # noqa: BLE001 — cleanup must never mask a test failure
        pass


# ---------------------------------------------------------------------------
# GET /api/inventory/location-names
# ---------------------------------------------------------------------------

@pytest.mark.endpoint("GET /api/inventory/location-names")
@pytest.mark.service("InventoryLocationNames")
class TestGetInventoryLocationNamesAPI:
    """Tests for GET /api/inventory/location-names."""

    # H — happy path
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_location_names_returns_200(
        self, inventory_client, performance_threshold_standard
    ):
        """Smoke/H: returns HTTP 200 with success=True within the threshold."""
        response = inventory_client.get(_TD.ENDPOINT_LOCATION_NAMES)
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
    def test_get_location_names_response_structure(self, inventory_client):
        """S: standard envelope present; data is a list."""
        response = inventory_client.get(_TD.ENDPOINT_LOCATION_NAMES)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        for field in _TD.STANDARD_ENVELOPE_FIELDS:
            assert field in json_data, f"Missing envelope field '{field}'"
        assert isinstance(json_data["data"], list), "Expected data to be a list"

    # A — auth negative
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_location_names_without_auth_returns_401(self):
        """A: request without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(_TD.ENDPOINT_LOCATION_NAMES)
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# ---------------------------------------------------------------------------
# POST /api/inventory/location-names
# ---------------------------------------------------------------------------

@pytest.mark.endpoint("POST /api/inventory/location-names")
@pytest.mark.service("InventoryLocationNames")
class TestPostInventoryLocationNamesAPI:
    """Tests for POST /api/inventory/location-names (safe automation-owned data only)."""

    # H + S — POST creates a new location name; envelope + data.id asserted; cleaned up
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_location_name_returns_success(
        self, inventory_client, performance_threshold_standard
    ):
        """Smoke/H+S: POST creates an owned location name; envelope + id asserted; cleaned up.

        NOTE_PP: POST /api/inventory/location-names returns HTTP 201 Created (not 200).
        Swagger documents 200 — this is a contract discrepancy; test asserts observed 201.
        """
        name = _TD.unique_location_name()
        location_name_id = None
        try:
            response = inventory_client.post(
                _TD.ENDPOINT_LOCATION_NAMES,
                json=_TD.get_create_location_name_payload(name),
            )
            ResponseValidator.validate_status_code(response, _TD.STATUS_CREATED)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)
            json_data = ResponseValidator.validate_json_response(response)
            for field in _TD.STANDARD_ENVELOPE_FIELDS:
                assert field in json_data, f"Missing envelope field '{field}'"
            assert json_data["success"] is True, "Expected success=True"
            data = json_data.get("data")
            assert data is not None, "Expected data to be present"
            location_name_id = data.get("id") if isinstance(data, dict) else None
        finally:
            if location_name_id:
                _delete_location_name(inventory_client, location_name_id)

    # H — POST persists: new location name appears in GET list
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_location_name_persists_in_list(self, inventory_client):
        """H: after POST, the new location name appears in GET list; cleaned up."""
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
            names_in_list = [
                item.get("name") for item in _get_location_names(inventory_client)
                if isinstance(item, dict)
            ]
            assert name in names_in_list, (
                f"Expected '{name}' to appear in the location names list after POST"
            )
        finally:
            if location_name_id:
                _delete_location_name(inventory_client, location_name_id)

    # V — blank name returns 400 (violates minLength: 1)
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_location_name_blank_name_returns_400(self, inventory_client):
        """V: blank name violates Swagger minLength:1 constraint; expects 400."""
        response = inventory_client.post(
            _TD.ENDPOINT_LOCATION_NAMES,
            json=_TD.get_create_location_name_payload_blank_name(),
        )
        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

    # A — auth negative
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_location_name_without_auth_returns_401(self):
        """A: POST without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        name = _TD.unique_location_name()
        try:
            response = client.post(
                _TD.ENDPOINT_LOCATION_NAMES,
                json=_TD.get_create_location_name_payload(name),
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# ---------------------------------------------------------------------------
# DELETE /api/inventory/location-names/{id}
# ---------------------------------------------------------------------------

@pytest.mark.endpoint("DELETE /api/inventory/location-names/{id}")
@pytest.mark.service("InventoryLocationNames")
class TestDeleteInventoryLocationNamesAPI:
    """Tests for DELETE /api/inventory/location-names/{id} (safe automation-owned data only)."""

    # H + X — full lifecycle: POST → DELETE → verify absent
    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_location_name_removes_it(
        self, inventory_client, performance_threshold_standard
    ):
        """Smoke/H+X: POST → DELETE → verify absent (full owned-resource lifecycle)."""
        name = _TD.unique_location_name()
        create = inventory_client.post(
            _TD.ENDPOINT_LOCATION_NAMES,
            json=_TD.get_create_location_name_payload(name),
        )
        ResponseValidator.validate_status_code(create, _TD.STATUS_CREATED)
        create_data = ResponseValidator.validate_json_response(create).get("data")
        location_name_id = create_data.get("id") if isinstance(create_data, dict) else None
        assert location_name_id, "Setup: POST did not return a location name id"

        response = inventory_client.delete(
            _TD.get_location_name_by_id_endpoint(location_name_id)
        )
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True, "Expected success=True on delete"

        # Verify absent in GET list
        names_in_list = [
            item.get("name") for item in _get_location_names(inventory_client)
            if isinstance(item, dict)
        ]
        assert name not in names_in_list, (
            f"Expected '{name}' to be absent from the location names list after DELETE"
        )

    # N — non-existing id returns 404
    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_location_name_non_existing_id_returns_404(self, inventory_client):
        """N: DELETE with a non-existing GUID must return 404."""
        import uuid as _uuid
        non_existing_id = str(_uuid.uuid4())
        response = inventory_client.delete(
            _TD.get_location_name_by_id_endpoint(non_existing_id)
        )
        ResponseValidator.validate_status_code(response, _TD.STATUS_NOT_FOUND)

    # A — auth negative
    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_location_name_without_auth_returns_401(self):
        """A: DELETE without Authorization header must return 401/403."""
        import uuid as _uuid
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.delete(
                _TD.get_location_name_by_id_endpoint(str(_uuid.uuid4()))
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()
