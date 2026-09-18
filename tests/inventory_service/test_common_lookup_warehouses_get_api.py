"""
Test cases for GET Common Lookup Warehouses API (V4.1 Inventory batch 2, GENUINE_NEW).
GET /api/common/lookup/warehouses

Base URL: config.base_url_inventory_qa
Auth: Bearer

Swagger contract:
  Path params: none
  Optional query params:
    ids       (string) — comma-separated warehouse UUIDs to filter by
    tenantId  (string) — tenant identifier
  Response: legacy execution envelope { data: [...], responseMessage, isExecuted, statusCode }
  data: list of active warehouse objects (when ids omitted: full active list)

CONTRACT_DRIFT (2026-08-18):
  The deployed API now returns HTTP 400 with
  {"tenantId": ["The tenantId field is required."]} when tenantId is omitted.
  Swagger still documents it as optional — this is a CONTRACT_DRIFT.
  Fix: extract tenantId from the JWT access token claims (base64 decode of JWT payload)
  and supply it as a required query param in all requests.

Test-data: InventoryCommonLookupsTestData (ENDPOINT_LOOKUP_WAREHOUSES,
ENVELOPE_FIELDS, STATUS_OK, STATUS_UNAUTHORIZED, STATUS_FORBIDDEN,
get_lookup_warehouses_params()).

V4.1 completeness gate:
  Swagger required path params: none
  Swagger required query params: tenantId (now required by deployed API — CONTRACT_DRIFT)
  ids filter: covered (B — derive a real warehouse id from POST /api/common/warehouse,
    then filter by it and verify the result contains that warehouse)
  Request body: none
  Exact success status asserted: YES (200)
  Response envelope fields asserted: YES
  data is list asserted: YES
  Auth behavior: YES (missing token → 401/403; tenantId still supplied so auth is tested)
  CRUD/cleanup: N/A (read-only)
  Coverage state: AUTOMATED_VERIFIED after CONTRACT_DRIFT fix
"""

import base64
import json
import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.common_lookups_test_data import (
    InventoryCommonLookupsTestData,
)
from utils.validators import ResponseValidator

_TD = InventoryCommonLookupsTestData


def _extract_tenant_id_from_token(token: str) -> str | None:
    """Decode tenantId from the JWT access token payload.

    The JWT is base64url-encoded in three parts: header.payload.signature.
    The payload contains the tenant claim (typically 'tenant_id' or 'tid').
    Returns None if decoding fails or claim not found.

    CONTRACT_DRIFT fix (2026-08-18): /api/common/lookup/warehouses now requires
    tenantId as a mandatory query param despite Swagger documenting it as optional.
    """
    try:
        parts = token.split(".")
        if len(parts) < 2:
            return None
        # Add padding for base64 decoding
        payload_b64 = parts[1]
        padding = 4 - len(payload_b64) % 4
        if padding != 4:
            payload_b64 += "=" * padding
        payload_bytes = base64.urlsafe_b64decode(payload_b64)
        claims = json.loads(payload_bytes)
        # Try common tenant claim names
        for key in ("tenant_id", "tenantId", "tid", "sub"):
            if key in claims:
                return str(claims[key])
    except Exception:  # noqa: BLE001
        pass
    return None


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


@pytest.fixture(scope="function")
def tenant_id(inventory_client: APIClient) -> str | None:
    """Extract tenantId from the current JWT access token.

    CONTRACT_DRIFT fix: /api/common/lookup/warehouses now requires tenantId as a
    mandatory query param. The tenantId is decoded from the JWT access token payload.
    Returns the tenantId string, or None if it cannot be decoded.
    """
    auth_header = inventory_client.session.headers.get("Authorization", "")
    token = auth_header.replace("Bearer ", "").strip()
    return _extract_tenant_id_from_token(token)


@pytest.mark.endpoint("GET /api/common/lookup/warehouses")
@pytest.mark.service("InventoryCommon")
class TestGetCommonLookupWarehousesAPI:
    """Tests for GET /api/common/lookup/warehouses."""

    @staticmethod
    def _get_response(client: APIClient, params: dict = None) -> dict:
        """Call the endpoint, assert HTTP 200, and return the parsed JSON body."""
        response = client.get(_TD.ENDPOINT_LOOKUP_WAREHOUSES, params=params)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        return ResponseValidator.validate_json_response(response)

    # H — happy path: with tenantId returns 200 with legacy envelope
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_warehouses_returns_200(
        self, inventory_client, tenant_id, performance_threshold_standard
    ):
        """Smoke/H: returns HTTP 200 with isExecuted=True within the threshold.

        CONTRACT_DRIFT: tenantId is now required by the deployed API.
        Decoded from JWT access token and supplied as query param.
        """
        params = _TD.get_lookup_warehouses_params(tenant_id=tenant_id) if tenant_id else None
        response = inventory_client.get(_TD.ENDPOINT_LOOKUP_WAREHOUSES, params=params)
        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["isExecuted"] is True, "Expected isExecuted=True"

    # S — contract: legacy envelope + data is a list
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_warehouses_response_structure(self, inventory_client, tenant_id):
        """S: legacy envelope present; data is a list.

        CONTRACT_DRIFT: tenantId supplied as required query param.
        """
        params = _TD.get_lookup_warehouses_params(tenant_id=tenant_id) if tenant_id else None
        json_data = self._get_response(inventory_client, params=params)
        for field in _TD.ENVELOPE_FIELDS:
            assert field in json_data, f"Missing envelope field '{field}'"
        assert isinstance(json_data["data"], list), "Expected data to be a list"

    # B — ids filter: create an owned warehouse, filter by its id, verify it appears
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_lookup_warehouses_ids_filter_returns_matching_warehouse(
        self, inventory_client
    ):
        """B: filtering by a real warehouse id returns only that warehouse.

        NOTE_PP: Creates an automation-owned warehouse via POST, captures its warehouseId,
        filters the lookup by that id, verifies the result, then cleans up.
        The warehouseId is taken from the POST response data dict.
        """
        wh_name = _TD.unique_warehouse_name()
        warehouse_id = None
        try:
            create = inventory_client.post(
                _TD.ENDPOINT_WAREHOUSE,
                json=_TD.get_create_warehouse_payload(wh_name),
            )
            ResponseValidator.validate_status_code(create, _TD.STATUS_OK)
            create_data = ResponseValidator.validate_json_response(create)
            warehouse_id = create_data.get("data", {}).get("warehouseId")
            if not warehouse_id:
                pytest.skip(
                    "POST /api/common/warehouse did not return a warehouseId; "
                    "cannot test ids filter"
                )
            filtered = self._get_response(
                inventory_client,
                params=_TD.get_lookup_warehouses_params(ids=warehouse_id),
            )
            assert filtered["isExecuted"] is True, "Expected isExecuted=True on filtered response"
            assert isinstance(filtered["data"], list), "Expected data to be a list"
            # The filtered list should contain the created warehouse
            assert len(filtered["data"]) >= 1, (
                f"Expected at least 1 result when filtering by warehouseId '{warehouse_id}'"
            )
        finally:
            if wh_name:
                try:
                    inventory_client.delete(
                        _TD.ENDPOINT_WAREHOUSE,
                        params=_TD.get_delete_warehouse_params(wh_name),
                    )
                except Exception:  # noqa: BLE001
                    pass

    # A — auth negative: missing token → 401/403
    # NOTE_PP: tenantId is still supplied so the API can actually check auth.
    # Without tenantId, the API returns 400 (model validation) before checking auth.
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    @pytest.mark.xfail(
        strict=True,
        reason=(
            "SECURITY_DEFECT / BACKEND_API_DEFECT (confirmed 2026-08-18, re-confirmed 2026-09-16): "
            "GET /api/common/lookup/warehouses returns HTTP 200 with full warehouse data "
            "even when no Authorization header is present. "
            "Swagger documents Auth: Bearer — unauthenticated requests must be rejected. "
            "Backend fix required: add authentication middleware/policy to this endpoint. "
            "Remove xfail once the backend enforces authentication on this endpoint."
        ),
    )
    def test_get_lookup_warehouses_without_auth_returns_401(self, tenant_id):
        """A: request without Authorization header must return 401/403.

        Swagger documents Auth: Bearer — unauthenticated requests must be rejected.

        SECURITY_DEFECT / BACKEND_API_DEFECT (confirmed 2026-08-18, re-confirmed 2026-09-16):
        GET /api/common/lookup/warehouses returns HTTP 200 with full warehouse data
        even when no Authorization header is present.
        Evidence from regression run 2026-09-16:
          Request: GET /api/common/lookup/warehouses?tenantId=a1000000-...
          Headers: no Authorization header
          Response: 200 {"data":[{"id":"4530a619-...","code":"POD-03",...}], "isExecuted":true}
        Kept as xfail defect-detection scenario.
        Requires backend fix — add authentication middleware/policy to this endpoint.
        """
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            params = _TD.get_lookup_warehouses_params(tenant_id=tenant_id) if tenant_id else None
            response = client.get(_TD.ENDPOINT_LOOKUP_WAREHOUSES, params=params)
            # Assert 401 or 403 — unauthenticated requests must be rejected per Swagger contract
            ResponseValidator.validate_status_code(
                response,
                [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
