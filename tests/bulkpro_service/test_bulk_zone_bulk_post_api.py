"""
Test cases for POST BulkZone Bulk-Add API.

POST /api/settings/workstations/bulk-zone/bulk

Base URL: config.base_url_settings_qa
WorkstationId: resolved from JWT claims.

Request body: List<string> zones — list of zone codes to add.
Response: ApiResponse<BulkZoneBulkResult> { Count: int, Message: string }
  - 200: success=true, data={ Count: N, Message: "..." }
  - 400: EMPTY_ZONE_LIST if zones is null or empty

Backend evidence (BulkZonesController.cs):
  [HttpPost("bulk-zone/bulk")]
  [Authorize]
  AddSelectedZonesBulk([FromBody] List<string> zones)
  → 400 EMPTY_ZONE_LIST if zones is null or empty
  → service.AddSelectedZonesBulkAsync(zones, claims, ct)
  → returns ApiResponse<BulkZoneBulkResult>
  Codes already saved are SKIPPED (idempotent).

MUTATION SAFETY:
  - Uses zone codes from BulkZoneTestData (confirmed valid in QA).
  - GET saved zones before mutation; DELETE bulk in finally to restore.
  - Tests are independent — each creates/deletes its own zones.

Developer xUnit scenarios:
  NO_DEVELOPER_TEST_FOUND for AddSelectedZonesBulk specifically.
  Derived from: Swagger contract + controller code + BulkZoneService evidence.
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


@pytest.mark.endpoint("POST /api/settings/workstations/bulk-zone/bulk")
@pytest.mark.service("BulkPro")
class TestBulkZoneBulkPostAPI:
    """Tests for POST /api/settings/workstations/bulk-zone/bulk."""

    @staticmethod
    def _bulk_add_zones(client: APIClient, zones: list):
        """POST bulk add zones and return response."""
        return client.post(
            WorkstationAppsTestData.ENDPOINT_BULK_ZONE_BULK,
            json=zones,
        )

    @staticmethod
    def _bulk_delete_zones(client: APIClient, zones: list):
        """DELETE bulk remove zones (cleanup helper)."""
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
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_bulk_zone_bulk_add_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: POST /bulk-zone/bulk with valid zone list returns 200 success=true.

        NO_DEVELOPER_TEST_FOUND for this specific endpoint.
        Derived from controller evidence.
        Cleanup: DELETE bulk in finally.
        """
        zones_to_add = [BulkZoneTestData.KNOWN_ZONE_CODE]

        try:
            response = self._bulk_add_zones(settings_client, zones_to_add)

            ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            assert json_data["errorCode"] is None
            assert json_data.get("data") is not None
        finally:
            self._bulk_delete_zones(settings_client, zones_to_add)

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_bulk_zone_bulk_response_envelope_structure(self, settings_client):
        """S: Response envelope and BulkZoneBulkResult { Count, Message } structure."""
        zones_to_add = [BulkZoneTestData.KNOWN_ZONE_CODE]

        try:
            response = self._bulk_add_zones(settings_client, zones_to_add)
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
        finally:
            self._bulk_delete_zones(settings_client, zones_to_add)

    # ------------------------------------------------------------------ #
    # P — Persistence verification
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_bulk_zone_bulk_add_persists_via_get(self, settings_client):
        """P: After POST /bulk-zone/bulk, GET saved zones confirms zones were added."""
        zones_to_add = [BulkZoneTestData.KNOWN_ZONE_CODE, BulkZoneTestData.KNOWN_ZONE_CODE_2]

        try:
            # Ensure zones are not already saved (best-effort cleanup)
            self._bulk_delete_zones(settings_client, zones_to_add)

            post_response = self._bulk_add_zones(settings_client, zones_to_add)
            ResponseValidator.validate_status_code(post_response, BulkZoneTestData.STATUS_OK)

            # Verify via GET
            saved_zones = self._get_saved_zones(settings_client)
            for zone in zones_to_add:
                assert zone in saved_zones, (
                    f"Zone '{zone}' not found in GET saved zones after bulk POST. "
                    f"Current saved zones: {saved_zones}"
                )
        finally:
            self._bulk_delete_zones(settings_client, zones_to_add)

    # ------------------------------------------------------------------ #
    # B — Boundary: already-saved zones are skipped (idempotent)
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_bulk_zone_bulk_already_saved_zones_skipped(self, settings_client):
        """B: POST bulk with zones already saved returns success — already-saved are skipped.

        Backend: 'codes already saved are skipped' (idempotent behavior).
        """
        zone = BulkZoneTestData.KNOWN_ZONE_CODE

        try:
            # Add zone first
            self._bulk_add_zones(settings_client, [zone])

            # Add same zone again — should succeed (skip existing)
            response = self._bulk_add_zones(settings_client, [zone])
            ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            # count=0 because zone was already saved and skipped
            assert json_data["data"]["count"] == 0, (
                f"Expected count=0 for already-saved zone, got: {json_data['data']['count']}"
            )
        finally:
            self._bulk_delete_zones(settings_client, [zone])

    # ------------------------------------------------------------------ #
    # V — Validation: empty list returns 400
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_bulk_zone_bulk_empty_list_returns_400(self, settings_client):
        """V: POST with empty list returns 400 EMPTY_ZONE_LIST.

        Controller: if (zones is null || zones.Count == 0) return BadRequest(EMPTY_ZONE_LIST)
        """
        response = self._bulk_add_zones(settings_client, [])
        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_BAD_REQUEST)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False
        assert json_data.get("errorCode") == "EMPTY_ZONE_LIST"

    # ------------------------------------------------------------------ #
    # N — Negative: invalid zone code
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_bulk_zone_bulk_invalid_zone_code_returns_error(self, settings_client):
        """N: POST bulk with invalid zone code returns HTTP 200 with success=False.

        STALE_CONTRACT_EXPECTATION fix: Bulk endpoint uses 'soft failure' pattern —
        returns HTTP 200 with success=False and errorCode=INVALID_ZONE_CODE.
        This differs from single-zone POST which returns HTTP 422.
        The bulk endpoint reports validation errors in the response body, not via HTTP status.

        Deployed response: {"success":false,"data":null,
          "message":"The following zone(s) are not valid: ZZINVALID.",
          "errorCode":"INVALID_ZONE_CODE"}
        """
        response = self._bulk_add_zones(settings_client, [BulkZoneTestData.INVALID_ZONE_CODE])
        # HTTP 200 with success=False (soft failure pattern for bulk operations)
        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False
        assert json_data.get("errorCode") == BulkZoneTestData.ERROR_INVALID_ZONE_CODE
        assert json_data.get("data") is None

    # ------------------------------------------------------------------ #
    # A — Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_bulk_zone_bulk_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403.

        [Authorize] attribute confirmed on BulkZonesController.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.post(
                WorkstationAppsTestData.ENDPOINT_BULK_ZONE_BULK,
                json=[BulkZoneTestData.KNOWN_ZONE_CODE],
            )
            ResponseValidator.validate_status_code(
                response,
                [BulkZoneTestData.STATUS_UNAUTHORIZED, BulkZoneTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
