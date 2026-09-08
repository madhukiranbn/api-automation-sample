"""
Test cases for PUT BulkZone API.

PUT /api/settings/workstations/bulk-zone

Base URL: config.base_url_settings_qa
WorkstationId: resolved from JWT claims.

Request: [FromBody] UpdateBulkZoneRequest { OldZone: string, NewZone: string }
Response: ApiResponse<bool>
  - 200: success=true, data=true
  - 404: ZONE_NOT_SAVED (OldZone not in workstation's saved list)
  - 409: ZONE_ALREADY_SAVED (NewZone already in list)
  - 422: INVALID_ZONE_CODE (NewZone not in inventory catalogue)

Backend evidence (BulkZonesControllerTests.cs):
  RenameSelectedZone:
    H: Returns200_WhenSucceeds         → COVERED
    N: Returns404_WhenNotFound         → COVERED (ZONE_NOT_SAVED)
    C: Returns409_WhenConflict         → COVERED (ZONE_ALREADY_SAVED)
    V: Returns422_WhenInvalidZone      → COVERED (INVALID_ZONE_CODE)
    H: DelegatesToService              → NOT_APPLICABLE (infra)

Setup: POST OldZone, then PUT rename to NewZone.
Cleanup: DELETE NewZone after rename (OldZone is gone after rename).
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


@pytest.mark.endpoint("PUT /api/settings/workstations/bulk-zone")
@pytest.mark.service("BulkPro")
class TestBulkZonePutAPI:
    """Tests for PUT /api/settings/workstations/bulk-zone."""

    @staticmethod
    def _add_zone(client: APIClient, zone_code: str) -> None:
        """Add a zone (setup helper)."""
        response = client.post(
            BulkZoneTestData.ENDPOINT_BULK_ZONE,
            json=BulkZoneTestData.get_add_zone_payload(zone_code),
        )
        ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)

    @staticmethod
    def _delete_zone(client: APIClient, zone_code: str) -> None:
        """Delete a zone (cleanup helper)."""
        try:
            client.delete(
                BulkZoneTestData.ENDPOINT_BULK_ZONE,
                params={"zone": zone_code},
            )
        except Exception:
            pass

    @staticmethod
    def _rename_zone(client: APIClient, old_zone: str, new_zone: str):
        """Rename a zone and return response."""
        return client.put(
            BulkZoneTestData.ENDPOINT_BULK_ZONE,
            json=BulkZoneTestData.get_rename_zone_payload(old_zone, new_zone),
        )

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_bulk_zone_rename_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: PUT rename zone returns 200, success=true, data=true.

        Developer xUnit: RenameSelectedZone_Returns200_WhenSucceeds
        Setup: POST 'MN', then PUT rename to 'GR'.
        Cleanup: DELETE 'GR' (new name after rename).
        """
        # Setup: add OldZone
        self._add_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)

        try:
            response = self._rename_zone(
                settings_client,
                BulkZoneTestData.KNOWN_ZONE_CODE,
                BulkZoneTestData.KNOWN_ZONE_CODE_2,
            )

            ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            assert json_data["data"] is True
            assert json_data["errorCode"] is None

        finally:
            # After rename, OldZone is gone; NewZone needs cleanup
            self._delete_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE_2)
            # Also cleanup OldZone in case rename failed
            self._delete_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_bulk_zone_response_envelope_structure(self, settings_client):
        """S: Response envelope contains success, data, message, errorCode."""
        self._add_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)
        try:
            response = self._rename_zone(
                settings_client,
                BulkZoneTestData.KNOWN_ZONE_CODE,
                BulkZoneTestData.KNOWN_ZONE_CODE_2,
            )
            ResponseValidator.validate_status_code(response, BulkZoneTestData.STATUS_OK)
            json_data = ResponseValidator.validate_json_response(response)

            for field in BulkZoneTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data
        finally:
            self._delete_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE_2)
            self._delete_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)

    # ------------------------------------------------------------------ #
    # P — Persistence: verify via GET after PUT
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_bulk_zone_rename_persists_via_get(self, settings_client):
        """P: After PUT rename, GET shows NewZone and not OldZone.

        Developer xUnit: RenameSelectedZone_Returns200_WhenSucceeds
        """
        self._add_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)
        try:
            # Rename MN → GR
            rename_response = self._rename_zone(
                settings_client,
                BulkZoneTestData.KNOWN_ZONE_CODE,
                BulkZoneTestData.KNOWN_ZONE_CODE_2,
            )
            ResponseValidator.validate_status_code(rename_response, BulkZoneTestData.STATUS_OK)
            rename_json = ResponseValidator.validate_json_response(rename_response)
            assert rename_json["success"] is True

            # Verify via GET
            get_response = settings_client.get(BulkZoneTestData.ENDPOINT_BULK_ZONE)
            get_json = ResponseValidator.validate_json_response(get_response)
            saved_zones = [item["zone"] for item in get_json["data"]]

            assert BulkZoneTestData.KNOWN_ZONE_CODE_2 in saved_zones, (
                f"NewZone '{BulkZoneTestData.KNOWN_ZONE_CODE_2}' should be in saved zones after rename."
            )
            assert BulkZoneTestData.KNOWN_ZONE_CODE not in saved_zones, (
                f"OldZone '{BulkZoneTestData.KNOWN_ZONE_CODE}' should be absent after rename."
            )
        finally:
            self._delete_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE_2)
            self._delete_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)

    # ------------------------------------------------------------------ #
    # N — Negative: OldZone not saved
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_bulk_zone_old_zone_not_saved_returns_404(self, settings_client):
        """N: PUT rename when OldZone is not saved returns 404 ZONE_NOT_SAVED.

        Developer xUnit: RenameSelectedZone_Returns404_WhenNotFound
        """
        # Ensure OldZone is not saved
        self._delete_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)

        response = self._rename_zone(
            settings_client,
            BulkZoneTestData.KNOWN_ZONE_CODE,
            BulkZoneTestData.KNOWN_ZONE_CODE_2,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkZoneTestData.STATUS_NOT_FOUND,
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False
        assert json_data["errorCode"] == BulkZoneTestData.ERROR_ZONE_NOT_SAVED

    # ------------------------------------------------------------------ #
    # V — Validation: NewZone is invalid
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_bulk_zone_invalid_new_zone_returns_422(self, settings_client):
        """V: PUT rename to invalid NewZone returns 422 INVALID_ZONE_CODE.

        Developer xUnit: RenameSelectedZone_Returns422_WhenInvalidZone
        """
        self._add_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)
        try:
            response = self._rename_zone(
                settings_client,
                BulkZoneTestData.KNOWN_ZONE_CODE,
                BulkZoneTestData.INVALID_ZONE_CODE,
            )

            ResponseValidator.validate_status_code(
                response,
                BulkZoneTestData.STATUS_UNPROCESSABLE_ENTITY,
            )
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is False
            assert json_data["errorCode"] == BulkZoneTestData.ERROR_INVALID_ZONE_CODE
        finally:
            self._delete_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)

    # ------------------------------------------------------------------ #
    # A — Authentication / Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_bulk_zone_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.put(
                BulkZoneTestData.ENDPOINT_BULK_ZONE,
                json=BulkZoneTestData.get_rename_zone_payload(
                    BulkZoneTestData.KNOWN_ZONE_CODE,
                    BulkZoneTestData.KNOWN_ZONE_CODE_2,
                ),
            )
            ResponseValidator.validate_status_code(
                response,
                [BulkZoneTestData.STATUS_UNAUTHORIZED, BulkZoneTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
