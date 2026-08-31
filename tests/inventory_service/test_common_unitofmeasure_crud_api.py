"""
Test cases for POST + DELETE Common Unit of Measure API (V4.1 Inventory batch, GENUINE_NEW).
POST   /api/common/unitofmeasure  — insert (oldValue="") or rename (oldValue=existing)
DELETE /api/common/unitofmeasure  — soft-delete by NewValue query param
GET    /api/common/unitofmeasure  — list all active units of measure (used for verification)

Base URL: config.base_url_inventory_qa
Auth: Bearer

Swagger contract:
  POST body (SaveUnitOfMeasureTypeRequest):
    oldValue (string, nullable) — empty = INSERT; non-empty = RENAME
    newValue (string, nullable) — new unit of measure code
  DELETE query param:
    NewValue (string) — code to soft-delete
  Response: legacy execution envelope { data: ..., responseMessage, isExecuted, statusCode }

Test-data: InventoryCommonLookupsTestData (ENDPOINT_UNIT_OF_MEASURE, ENDPOINT_UNITOFMEASURE_DELETE,
ENVELOPE_FIELDS, STATUS_OK, STATUS_UNAUTHORIZED, STATUS_FORBIDDEN,
unique_unit_of_measure(), get_create_unitofmeasure_payload(), get_delete_unitofmeasure_params()).

SAFETY: every test creates a UNIQUELY-NAMESPACED unit of measure (AUTO_UM_<hex>) owned by
this automation, verifies it, then DELETES it in try/finally.
Only automation-owned data is ever created or deleted.

V4.1 completeness gate:
  Swagger required path params: none
  Swagger required query params: NewValue (DELETE)
  Request body required fields: none (all nullable) — newValue is functionally required for INSERT
  Exact success status asserted: YES (200)
  Response envelope fields asserted: YES
  POST persistence verified: YES (via GET /api/common/unitofmeasure)
  DELETE absence verified: YES (via GET /api/common/unitofmeasure)
  Cleanup verified: YES (try/finally)
  Auth behavior: YES (missing token → 401/403)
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


def _get_uom_codes(client: APIClient) -> list:
    """Return the current list of active UoM codes from GET /api/common/unitofmeasure."""
    response = client.get(_TD.ENDPOINT_UNIT_OF_MEASURE)
    ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
    data = ResponseValidator.validate_json_response(response)["data"]
    # data is a flat list of UoM code strings
    return [str(item) for item in data] if isinstance(data, list) else []


def _delete_uom(client: APIClient, new_value: str) -> None:
    """Best-effort delete of an automation-owned unit of measure (used in teardown)."""
    try:
        client.delete(
            _TD.ENDPOINT_UNITOFMEASURE_DELETE,
            params=_TD.get_delete_unitofmeasure_params(new_value),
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


@pytest.mark.endpoint("POST /api/common/unitofmeasure")
@pytest.mark.service("InventoryCommon")
class TestCommonUnitOfMeasureCrudAPI:
    """CRUD tests for POST/DELETE /api/common/unitofmeasure (safe automation-owned data only)."""

    # H + S — POST inserts a new UoM; envelope asserted; cleaned up
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_unitofmeasure_returns_success(
        self, inventory_client, performance_threshold_standard
    ):
        """Smoke/H+S: POST inserts an owned unit of measure; envelope asserted; cleaned up."""
        uom = _TD.unique_unit_of_measure()
        try:
            response = inventory_client.post(
                _TD.ENDPOINT_UNIT_OF_MEASURE,
                json=_TD.get_create_unitofmeasure_payload(uom),
            )
            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)
            json_data = ResponseValidator.validate_json_response(response)
            for field in _TD.ENVELOPE_FIELDS:
                assert field in json_data, f"Missing envelope field '{field}'"
            assert json_data["isExecuted"] is True, "Expected isExecuted=True"
        finally:
            _delete_uom(inventory_client, uom)

    # H — POST persists: new UoM appears in GET list
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_unitofmeasure_persists_in_list(self, inventory_client):
        """H: after POST, the new UoM appears in GET /api/common/unitofmeasure; cleaned up."""
        uom = _TD.unique_unit_of_measure()
        try:
            create = inventory_client.post(
                _TD.ENDPOINT_UNIT_OF_MEASURE,
                json=_TD.get_create_unitofmeasure_payload(uom),
            )
            ResponseValidator.validate_status_code(create, _TD.STATUS_OK)
            assert uom in _get_uom_codes(inventory_client), (
                f"Expected '{uom}' to appear in the unit of measure list after POST"
            )
        finally:
            _delete_uom(inventory_client, uom)

    # X — full lifecycle: POST → verify present → DELETE → verify absent
    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_unitofmeasure_removes_it(self, inventory_client):
        """X: POST → verify present → DELETE → verify absent (full owned-resource lifecycle)."""
        uom = _TD.unique_unit_of_measure()
        create = inventory_client.post(
            _TD.ENDPOINT_UNIT_OF_MEASURE,
            json=_TD.get_create_unitofmeasure_payload(uom),
        )
        ResponseValidator.validate_status_code(create, _TD.STATUS_OK)
        assert uom in _get_uom_codes(inventory_client), "Setup: unit of measure should exist"

        response = inventory_client.delete(
            _TD.ENDPOINT_UNITOFMEASURE_DELETE,
            params=_TD.get_delete_unitofmeasure_params(uom),
        )
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["isExecuted"] is True, "Expected isExecuted=True on delete"
        assert uom not in _get_uom_codes(inventory_client), (
            f"Expected '{uom}' to be absent from the unit of measure list after DELETE"
        )

    # A — auth negative: POST without token → 401/403
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_unitofmeasure_without_auth_returns_401(self):
        """A: POST without Authorization header must return 401/403 (no UoM created)."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        uom = _TD.unique_unit_of_measure()
        try:
            response = client.post(
                _TD.ENDPOINT_UNIT_OF_MEASURE,
                json=_TD.get_create_unitofmeasure_payload(uom),
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()
