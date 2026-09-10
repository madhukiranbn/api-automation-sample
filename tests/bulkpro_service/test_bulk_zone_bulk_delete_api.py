"""
Test cases for DELETE BulkZone Bulk-Remove API.

DELETE /api/settings/workstations/bulk-zone/bulk

Base URL: config.base_url_settings_qa
WorkstationId: resolved from JWT claims.

Request body: List<string> zones — list of zone codes to remove.
Response: ApiResponse<BulkZoneBulkResult> { Count: int, Message: string }
  - 200: success=true, data={ Count: N, Message: "..." }
  - 400: EMPTY_ZONE_LIST if zones is null or empty

Backend evidence (BulkZonesController.cs):
  [HttpDelete("bulk-zone/bulk")]
  [Authorize]
  RemoveSelectedZonesBulk([FromBody] List<string> zones)
  → 400 EMPTY_ZONE_LIST if zones is null or empty
  → service.RemoveSelectedZonesBulkAsync(zones, claims, ct)
  → returns ApiResponse<BulkZoneBulkResult>
  Codes NOT found are SKIPPED (idempotent).

NOTE: Do NOT assume DELETE bulk behaves identically to DELETE single.
Single DELETE: no zone validation (accepts any string).
Bulk DELETE: may have different validation — verified independently.

MUTATION SAFETY:
  - POST bulk to add zones before each DELETE test.
  - DELETE bulk removes only automation-owned zones.
  - Cleanup: best-effort POST bulk to restore any remaining zones.

Developer xUnit scenarios:
  NO_DEVELOPER_TEST_FOUND for RemoveSelectedZonesBulk specifically.
  Derived from: Swagger contract + controller code + service docstring.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkzone_test_data import BulkZoneTestData
from test_data.bulkpro_service.workstation_apps_test_data import WorkstationAppsTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create authenticated Settings Service API client."""
    client = APIClient(base_url=config.base_url_settings_qa)
    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)
    yield client
    client.close()
    auth_service.close()


@pytest.mark.endpoint("DELETE /api/settings/workstations/bulk-zone/bulk")
@pytest.mark.service("BulkPro")
class TestBulkZoneBulkDeleteAPI:
    """Tests for DELETE /api/settings/workstations/bulk-zone/bulk."""

    @staticmethod
    def _bulk_add_zones(client: APIClient, zones: list):
        """POST bulk add zones (setup helper)."""
        return client.post(
            WorkstationAppsTestData.ENDPOINT_BULK_ZONE_BULK,
            json=zones,
        )

    @staticmethod
    def _bulk_delete_zones(client: APIClient, zones: list):
        """DELETE bulk remove zones and return response."""
        return client.delete(
            WorkstationAppsTestData.ENDPOINT_BULK_ZONE_BULK,
            json=zones,
        )

    @staticmethod
    def _get_saved_zones(client: APIClient) -> list:
        """GET saved zone codes for this workstation."""
        response = client.get(BulkZoneTestData.ENDPOINT_BULK_ZONE)
        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        return [item["zone"] for item in (json_data.get("data") or [])]

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_bulk_zone_bulk_remove_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: DELETE /bulk-zone/bulk with valid zone list returns 200 success=true.

        NO_DEVELOPER_TEST_FOUND for this specific endpoint.
        Derived from controller evidence.
        Setup: POST bulk to add zones first.
        """
        zones = [BulkZoneTestData.KNOWN_ZONE_CODE]

        # Setup: add zone
        self._bulk_add_zones(settings_client, zones)

        response = self._bulk_delete_zones(settings_client, zones)

        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True
        assert json_data["errorCode"] is None
        assert json_data.get("data") is not None

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_bulk_zone_bulk_response_envelope_structure(self, settings_client):
        """S: Response envelope and BulkZoneBulkResult { Count, Message } structure."""
        zones = [BulkZoneTestData.KNOWN_ZONE_CODE]

        # Setup
        self._bulk_add_zones(settings_client, zones)

        response = self._bulk_delete_zones(settings_client, zones)
        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        # Top-level envelope
        for field in ("success", "data", "message", "errorCode"):
            assert field in json_data, f"Missing top-level field: {field}"

        # BulkZoneBulkResult
        data = json_data.get("data")
        assert isinstance(data, dict), f"Expected data to be a dict, got: {type(data)}"
        assert "count" in data, "Missing 'count' in BulkZoneBulkResult"
        assert "message" in data, "Missing 'message' in BulkZoneBulkResult"
        assert isinstance(data["count"], int), f"count must be int, got: {type(data['count'])}"
        assert isinstance(data["message"], str), f"message must be str, got: {type(data['message'])}"

    # ------------------------------------------------------------------ #
    # X — Cleanup verification
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_bulk_zone_bulk_removal_verified_via_get(self, settings_client):
        """X: After DELETE bulk, GET saved zones confirms zones were removed."""
        zones = [BulkZoneTestData.KNOWN_ZONE_CODE, BulkZoneTestData.KNOWN_ZONE_CODE_2]

        # Setup: add zones
        self._bulk_add_zones(settings_client, zones)

        # Verify they were added
        saved_before = self._get_saved_zones(settings_client)
        for zone in zones:
            assert zone in saved_before, f"Zone '{zone}' not found before DELETE bulk"

        # Delete bulk
        delete_response = self._bulk_delete_zones(settings_client, zones)
        ResponseValidator.validate_status_code(delete_response, BulkZoneTestData.STATUS_OK)
        delete_json = ResponseValidator.validate_json_response(delete_response)
        assert delete_json["success"] is True

        # Verify removed
        saved_after = self._get_saved_zones(settings_client)
        for zone in zones:
            assert zone not in saved_after, (
                f"Zone '{zone}' still in GET saved zones after DELETE bulk. "
                f"Current saved zones: {saved_after}"
            )

    # ------------------------------------------------------------------ #
    # B — Boundary: not-found zones are skipped (idempotent)
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_bulk_zone_bulk_not_found_zones_skipped(self, settings_client):
        """B: DELETE bulk with zones not in saved list returns success (skipped).

        Backend: 'codes not found are skipped' (idempotent behavior).
        """
        # Ensure zone is not saved (best-effort)
        self._bulk_delete_zones(settings_client, [BulkZoneTestData.KNOWN_ZONE_CODE])

        # Delete a zone that is not saved — should succeed (skip)
        response = self._bulk_delete_zones(settings_client, [BulkZoneTestData.KNOWN_ZONE_CODE])
        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True
        # count=0 because zone was not found and skipped
        assert json_data["data"]["count"] == 0, (
            f"Expected count=0 for not-found zone, got: {json_data['data']['count']}"
        )

    # ------------------------------------------------------------------ #
    # V — Validation: empty list returns 400
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_bulk_zone_bulk_empty_list_returns_400(self, settings_client):
        """V: DELETE with empty list returns 400 EMPTY_ZONE_LIST.

        Controller: if (zones is null || zones.Count == 0) return BadRequest(EMPTY_ZONE_LIST)
        """
        response = self._bulk_delete_zones(settings_client, [])
        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_BAD_REQUEST)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False
        assert json_data.get("errorCode") == "EMPTY_ZONE_LIST"

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_bulk_zone_bulk_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403.

        [Authorize] attribute confirmed on BulkZonesController.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.delete(
                WorkstationAppsTestData.ENDPOINT_BULK_ZONE_BULK,
                json=[BulkZoneTestData.KNOWN_ZONE_CODE],
            )
            ResponseValidator.validate_status_code(
                response,
                [BulkZoneTestData.STATUS_UNAUTHORIZED, BulkZoneTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
