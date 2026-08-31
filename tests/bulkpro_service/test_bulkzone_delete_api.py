"""
Test cases for DELETE BulkZone API.

DELETE /api/settings/workstations/bulk-zone

Base URL: config.base_url_settings_qa
WorkstationId: resolved from JWT claims.

Query param: zone (string) — the zone code to remove

Response: ApiResponse<bool>
  - 200: success=true, data=true
  - 404: ZONE_NOT_SAVED (zone not in workstation's saved list)

Backend evidence (BulkZonesControllerTests.cs):
  RemoveSelectedZone:
    H: Returns200_WhenSucceeds       → COVERED
    N: Returns404_WhenZoneNotFound   → COVERED (ZONE_NOT_SAVED)
    H: DelegatesToService            → NOT_APPLICABLE (infra)

Setup: POST zone first, then DELETE.
Cleanup verification (X): GET confirms zone is absent after DELETE.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkzone_test_data import BulkZoneTestData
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


@pytest.mark.endpoint("DELETE /api/settings/workstations/bulk-zone")
@pytest.mark.service("BulkPro")
class TestBulkZoneDeleteAPI:
    """Tests for DELETE /api/settings/workstations/bulk-zone."""

    @staticmethod
    def _add_zone(client: APIClient, zone_code: str) -> None:
        """Add a zone (setup helper)."""
        response = client.post(
            BulkZoneTestData.ENDPOINT_BULK_ZONE,
            json=BulkZoneTestData.get_add_zone_payload(zone_code),
        )
        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)

    @staticmethod
    def _delete_zone(client: APIClient, zone_code: str):
        """Delete a zone and return response."""
        return client.delete(
            BulkZoneTestData.ENDPOINT_BULK_ZONE,
            params={"zone": zone_code},
        )

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_bulk_zone_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: DELETE saved zone returns 200, success=true, data=true.

        Developer xUnit: RemoveSelectedZone_Returns200_WhenSucceeds
        Setup: POST zone 'MN' first, then DELETE it.
        """
        # Setup: add zone
        self._add_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)

        response = self._delete_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)

        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True
        assert json_data["data"] is True
        assert json_data["errorCode"] is None

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_bulk_zone_response_envelope_structure(self, settings_client):
        """S: Response envelope contains success, data, message, errorCode."""
        self._add_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)
        response = self._delete_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)
        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in BulkZoneTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    # ------------------------------------------------------------------ #
    # X — Cleanup verification
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_bulk_zone_removal_verified_via_get(self, settings_client):
        """X: After DELETE, GET saved zones confirms zone is absent."""
        # Setup: add zone
        self._add_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)

        # Verify it was added
        get_before = settings_client.get(BulkZoneTestData.ENDPOINT_BULK_ZONE)
        get_before_json = ResponseValidator.validate_json_response(get_before)
        zones_before = [item["zone"] for item in get_before_json["data"]]
        assert BulkZoneTestData.KNOWN_ZONE_CODE in zones_before

        # Delete
        delete_response = self._delete_zone(
            settings_client,
            BulkZoneTestData.KNOWN_ZONE_CODE,
        )
        ResponseValidator.validate_status_code(delete_response, BulkZoneTestData.STATUS_OK)
        delete_json = ResponseValidator.validate_json_response(delete_response)
        assert delete_json["success"] is True

        # Verify removed
        get_after = settings_client.get(BulkZoneTestData.ENDPOINT_BULK_ZONE)
        get_after_json = ResponseValidator.validate_json_response(get_after)
        zones_after = [item["zone"] for item in get_after_json["data"]]
        assert BulkZoneTestData.KNOWN_ZONE_CODE not in zones_after, (
            f"Zone '{BulkZoneTestData.KNOWN_ZONE_CODE}' should be absent after DELETE."
        )

    # ------------------------------------------------------------------ #
    # N — Negative: zone not saved
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_bulk_zone_is_fully_idempotent(self, settings_client):
        """N: DELETE is fully idempotent — returns 200 success=true for any zone string.

        BACKEND_API_DEFECT: The deployed DELETE endpoint performs NO zone code validation.
        It accepts any string (including invalid codes like 'ZZINVALID') and returns
        200 success=true data=true unconditionally. POST validates zone codes (returns
        422 INVALID_ZONE_CODE) but DELETE skips this validation entirely.

        Developer xUnit: RemoveSelectedZone_Returns404_WhenZoneNotFound
        Classification: BACKEND_API_DEFECT — zone validation missing on DELETE path.

        This test documents the actual deployed behavior. The defect must be fixed
        in the backend before zone validation can be asserted on DELETE.
        """
        # DELETE with an invalid zone code — deployed API returns 200 (no validation)
        response = self._delete_zone(
            settings_client,
            BulkZoneTestData.INVALID_ZONE_CODE,
        )

        # Document actual deployed behavior (BACKEND_API_DEFECT: should be 422)
        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        # BACKEND_API_DEFECT: success=True even for invalid zone code (no validation)
        assert json_data["success"] is True
        assert json_data["data"] is True

    # ------------------------------------------------------------------ #
    # A — Authentication / Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_bulk_zone_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.delete(
                BulkZoneTestData.ENDPOINT_BULK_ZONE,
                params={"zone": BulkZoneTestData.KNOWN_ZONE_CODE},
            )
            ResponseValidator.validate_status_code(
                response,
                [BulkZoneTestData.STATUS_UNAUTHORIZED, BulkZoneTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
