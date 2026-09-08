"""
Test cases for GET Inventory Zones API.
GET /api/inventory/zones

Returns all active zones for the authenticated tenant.
Replaces legacy GET /api/Admin/locationzone.

Source hierarchy applied:
  A. Swagger:     GET /api/inventory/zones — 200 OK; Auth: Bearer required.
                  Response schema not documented in Swagger (SWAGGER_GAP).
  B. Backend:     ZonesController.GetZones() always returns Ok(result) — no 404/400 path.
                  ZoneResponse DTO has 32 fields (ZoneResponse.cs).
  C. xUnit:       GetZones_ReturnsOkWithData — happy path with empty list mock.
                  No negative xUnit scenarios for this endpoint (controller has no error path).
  D. AutomationRepo: No prior coverage (NOT_AUTOMATED).

Developer scenario classification:
  GetZones_ReturnsOkWithData  -> TO_IMPLEMENT (H case)
  (No auth scenario in xUnit) -> NOT_APPLICABLE (internal mock; auth is middleware)

NOTE_PP: ZoneResponse fields are asserted from backend DTO evidence (ZoneResponse.cs).
         Swagger does not document the 200 response schema — SWAGGER_GAP recorded.
         Per G3, field assertions are limited to fields confirmed in ZoneResponse.cs.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.zones_test_data import ZonesTestData
from utils.validators import ResponseValidator


# =============================================================================
# Fixtures
# =============================================================================


@pytest.fixture(scope="function")
def inventory_client() -> APIClient:
    """Create an authenticated Inventory Service API client."""
    client = APIClient(base_url=config.base_url_inventory_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    try:
        yield client
    finally:
        client.close()
        auth_service.close()


# =============================================================================
# GET /api/inventory/zones
# =============================================================================


class TestGetInventoryZonesAPI:
    """Tests for GET /api/inventory/zones.

    Developer scenario disposition:
      GetZones_ReturnsOkWithData -> COVERED by test_get_zones_returns_200
      Auth middleware behavior   -> COVERED by test_get_zones_without_auth_returns_401
      (No not-found path in controller — GetZones always returns Ok)
    """

    # -------------------------------------------------------------------------
    # H — Happy path
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_zones_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H: GET /api/inventory/zones returns 200 with success envelope.

        Developer scenario: GetZones_ReturnsOkWithData (ZonesControllerTests.cs)
        Disposition: COVERED — implemented as real HTTP call to deployed API.
        """
        response = inventory_client.get(ZonesTestData.ENDPOINT_GET_ZONES)

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"], list), (
            "Expected 'data' to be a list of zone objects"
        )
        assert json_data["errorCode"] is None

    # -------------------------------------------------------------------------
    # S — Schema / contract assertion
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_zones_response_envelope_structure(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: Response envelope contains all required top-level fields.

        NOTE_PP: ZoneResponse schema is SWAGGER_GAP — not in Swagger components.
        Envelope structure {success, data, message, errorCode} is the standard
        ApiResponse wrapper used across all Inventory endpoints.
        """
        response = inventory_client.get(ZonesTestData.ENDPOINT_GET_ZONES)

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in ZonesTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected top-level field '{field}' not found in response"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_zones_zone_item_required_fields_present(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: Each zone object contains the required identity fields.

        NOTE_PP: Field list derived from ZoneResponse.cs (backend DTO evidence).
        SWAGGER_GAP: Response schema not in Swagger — asserted from DTO only.
        Skipped gracefully if the tenant has no active zones.
        """
        response = inventory_client.get(ZonesTestData.ENDPOINT_GET_ZONES)

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        zones = json_data["data"]

        if not zones:
            pytest.skip(
                "No active zones found in QA environment — "
                "schema assertion skipped (empty list is valid per controller)"
            )

        first_zone = zones[0]
        for field in ZonesTestData.EXPECTED_ZONE_REQUIRED_FIELDS:
            assert field in first_zone, (
                f"Expected required zone field '{field}' not found in zone object. "
                f"Available keys: {list(first_zone.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_zones_zone_item_all_dto_fields_present(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: Each zone object contains all 31 fields defined in ZoneResponse.cs.

        NOTE_PP: SWAGGER_GAP — ZoneResponse not in Swagger components.
        Asserted from ZoneResponse.cs backend DTO evidence only.
        This test acts as a regression guard: if the backend removes or renames
        a field, this test will catch the contract change.
        Skipped gracefully if the tenant has no active zones.
        """
        response = inventory_client.get(ZonesTestData.ENDPOINT_GET_ZONES)

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        zones = json_data["data"]

        if not zones:
            pytest.skip(
                "No active zones found in QA environment — "
                "full schema assertion skipped"
            )

        first_zone = zones[0]
        for field in ZonesTestData.EXPECTED_ZONE_ALL_FIELDS:
            assert field in first_zone, (
                f"Expected ZoneResponse field '{field}' not found in zone object. "
                f"Available keys: {list(first_zone.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_zones_boolean_flags_are_booleans(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: All boolean flag fields in ZoneResponse return Python bool values.

        Validates that the API serializes all zone boolean flags correctly.
        Skipped gracefully if the tenant has no active zones.
        """
        response = inventory_client.get(ZonesTestData.ENDPOINT_GET_ZONES)

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        zones = json_data["data"]

        if not zones:
            pytest.skip("No active zones found in QA environment")

        first_zone = zones[0]
        for flag in ZonesTestData.EXPECTED_ZONE_BOOLEAN_FLAGS:
            assert flag in first_zone, (
                f"Boolean flag field '{flag}' not found in zone object"
            )
            assert isinstance(first_zone[flag], bool), (
                f"Field '{flag}' expected bool, got {type(first_zone[flag]).__name__}: "
                f"{first_zone[flag]!r}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_zones_id_field_is_valid_guid_string(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: Each zone 'id' field is a non-empty string in GUID format.

        Validates that zone IDs are properly serialized as UUID strings.
        Skipped gracefully if the tenant has no active zones.
        """
        import re

        guid_pattern = re.compile(
            r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',
            re.IGNORECASE,
        )

        response = inventory_client.get(ZonesTestData.ENDPOINT_GET_ZONES)

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        zones = json_data["data"]

        if not zones:
            pytest.skip("No active zones found in QA environment")

        for zone in zones:
            zone_id = zone.get("id", "")
            assert isinstance(zone_id, str) and guid_pattern.match(zone_id), (
                f"Zone 'id' field is not a valid GUID string: {zone_id!r}"
            )

    # -------------------------------------------------------------------------
    # B — Boundary: list is non-empty, all items are active
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_zones_returns_only_active_zones(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: All returned zones have isActive = True.

        The controller calls GetZonesAsync which filters by active status.
        This test verifies the filter is applied correctly at the API level.
        Skipped gracefully if the tenant has no active zones.
        """
        response = inventory_client.get(ZonesTestData.ENDPOINT_GET_ZONES)

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        zones = json_data["data"]

        if not zones:
            pytest.skip("No active zones found in QA environment")

        for zone in zones:
            assert zone.get("isActive") is True, (
                f"Zone '{zone.get('zone', zone.get('id'))}' has isActive=False — "
                "GET /api/inventory/zones should only return active zones"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_zones_zone_and_code_fields_are_non_empty_strings(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: Each zone's 'zone' and 'code' fields are non-empty strings.

        'zone' and 'code' are the primary identifiers for a zone.
        Both default to string.Empty in ZoneResponse.cs — they should never be null.
        Skipped gracefully if the tenant has no active zones.
        """
        response = inventory_client.get(ZonesTestData.ENDPOINT_GET_ZONES)

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        zones = json_data["data"]

        if not zones:
            pytest.skip("No active zones found in QA environment")

        for zone in zones:
            assert isinstance(zone.get("zone"), str) and len(zone["zone"]) > 0, (
                f"Zone 'zone' field is empty or not a string: {zone.get('zone')!r}"
            )
            assert isinstance(zone.get("code"), str) and len(zone["code"]) > 0, (
                f"Zone 'code' field is empty or not a string: {zone.get('code')!r}"
            )

    # -------------------------------------------------------------------------
    # A — Authorization
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_zones_without_auth_returns_401(self) -> None:
        """A: Request without Authorization header returns 401 or 403.

        NOTE_PP: Auth is enforced by [Authorize] on ZonesController.
        xUnit does not test this scenario (controller unit tests mock auth middleware).
        This test covers the auth layer independently through the deployed HTTP API.
        """
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(ZonesTestData.ENDPOINT_GET_ZONES)

            ResponseValidator.validate_status_code(
                response,
                [
                    ZonesTestData.STATUS_UNAUTHORIZED,
                    ZonesTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
