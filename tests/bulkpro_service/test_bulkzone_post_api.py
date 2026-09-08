"""
Test cases for POST BulkZone API.

POST /api/settings/workstations/bulk-zone

Base URL: config.base_url_settings_qa
WorkstationId: resolved from JWT claims.

Request: [FromBody] AddBulkZoneRequest { Zone: string }
Response: ApiResponse<bool>
  - 200: success=true, data=true
  - 422: INVALID_ZONE_CODE (zone not in inventory catalogue)
  - 404: other error

Backend evidence (BulkZonesControllerTests.cs):
  AddSelectedZone:
    H: Returns200_WhenSucceeds                    → COVERED
    N: Returns422_WhenValidationFails             → COVERED (INVALID_ZONE_CODE)
    N: Returns404_WhenErrorCodeIsNotInvalidZone   → COVERED
    H: DelegatesToService                         → NOT_APPLICABLE (infra)

Probe (2026-08-24):
  POST Zone='01' → 422 INVALID_ZONE_CODE ✅
  POST Zone='MN' → expected 200 (MN confirmed valid in available catalogue)

Cleanup: DELETE /api/settings/workstations/bulk-zone?zone=MN after each positive test.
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


@pytest.mark.endpoint("POST /api/settings/workstations/bulk-zone")
@pytest.mark.service("BulkPro")
class TestBulkZonePostAPI:
    """Tests for POST /api/settings/workstations/bulk-zone."""

    @staticmethod
    def _add_zone(client: APIClient, zone_code: str):
        """Add a zone and return response."""
        return client.post(
            BulkZoneTestData.ENDPOINT_BULK_ZONE,
            json=BulkZoneTestData.get_add_zone_payload(zone_code),
        )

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

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_bulk_zone_add_valid_zone_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: POST with valid zone code returns 200, success=true, data=true.

        Developer xUnit: AddSelectedZone_Returns200_WhenSucceeds
        Uses zone 'MN' — confirmed valid in QA available catalogue.
        """
        try:
            response = self._add_zone(
                settings_client,
                BulkZoneTestData.KNOWN_ZONE_CODE,
            )

            ResponseValidator.validate_status_code(
                response,
                BulkZoneTestData.STATUS_OK,
            )
            ResponseValidator.validate_response_time(
                response,
                performance_threshold_standard,
            )

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            assert json_data["data"] is True
            assert json_data["errorCode"] is None

        finally:
            self._delete_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_bulk_zone_response_envelope_structure(self, settings_client):
        """S: Response envelope contains success, data, message, errorCode."""
        try:
            response = self._add_zone(
                settings_client,
                BulkZoneTestData.KNOWN_ZONE_CODE,
            )
            ResponseValidator.validate_status_code(
                response,
                BulkZoneTestData.STATUS_OK,
            )
            json_data = ResponseValidator.validate_json_response(response)

            for field in BulkZoneTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data
        finally:
            self._delete_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)

    # ------------------------------------------------------------------ #
    # P — Persistence: verify via GET after POST
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_bulk_zone_persists_via_get(self, settings_client):
        """P: After POST, GET saved zones returns the added zone.

        Developer xUnit: AddSelectedZone_Returns200_WhenSucceeds
        """
        try:
            # Add zone
            add_response = self._add_zone(
                settings_client,
                BulkZoneTestData.KNOWN_ZONE_CODE,
            )
            ResponseValidator.validate_status_code(
                add_response,
                BulkZoneTestData.STATUS_OK,
            )
            add_json = ResponseValidator.validate_json_response(add_response)
            assert add_json["success"] is True

            # Verify via GET
            get_response = settings_client.get(BulkZoneTestData.ENDPOINT_BULK_ZONE)
            ResponseValidator.validate_status_code(
                get_response,
                BulkZoneTestData.STATUS_OK,
            )
            get_json = ResponseValidator.validate_json_response(get_response)
            saved_zones = [item["zone"] for item in get_json["data"]]
            assert BulkZoneTestData.KNOWN_ZONE_CODE in saved_zones, (
                f"Expected zone '{BulkZoneTestData.KNOWN_ZONE_CODE}' in saved zones after POST."
            )
        finally:
            self._delete_zone(settings_client, BulkZoneTestData.KNOWN_ZONE_CODE)

    # ------------------------------------------------------------------ #
    # V — Validation: invalid zone code
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_bulk_zone_invalid_zone_code_returns_422(self, settings_client):
        """V: POST with invalid zone code returns 422 INVALID_ZONE_CODE.

        Developer xUnit: AddSelectedZone_Returns422_WhenValidationFails
        Probe confirmed: Zone='01' → 422 INVALID_ZONE_CODE.
        """
        response = self._add_zone(
            settings_client,
            BulkZoneTestData.INVALID_ZONE_CODE,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkZoneTestData.STATUS_UNPROCESSABLE_ENTITY,
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False
        assert json_data["errorCode"] == BulkZoneTestData.ERROR_INVALID_ZONE_CODE

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_bulk_zone_missing_zone_field_returns_error(self, settings_client):
        """V: POST with empty body returns 400/422."""
        response = settings_client.post(
            BulkZoneTestData.ENDPOINT_BULK_ZONE,
            json={},
        )
        ResponseValidator.validate_status_code(
            response,
            [
                BulkZoneTestData.STATUS_BAD_REQUEST,
                BulkZoneTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    # ------------------------------------------------------------------ #
    # A — Authentication / Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_bulk_zone_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.post(
                BulkZoneTestData.ENDPOINT_BULK_ZONE,
                json=BulkZoneTestData.get_add_zone_payload(BulkZoneTestData.KNOWN_ZONE_CODE),
            )
            ResponseValidator.validate_status_code(
                response,
                [BulkZoneTestData.STATUS_UNAUTHORIZED, BulkZoneTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
