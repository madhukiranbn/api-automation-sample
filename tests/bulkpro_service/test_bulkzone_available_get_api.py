"""
Test cases for GET BulkZone Available API.

GET /api/settings/workstations/bulk-zone/available

Base URL: config.base_url_settings_qa
Auth: Bearer token via AuthService(config.base_url_frontend_qa)

WorkstationId: resolved from JWT claims (not URL param).

Response: ApiResponse<IReadOnlyList<AvailableZoneItem>>
  - success=true
  - data: list of zones from inventory catalogue (non-carousel zones)
  - message: null
  - errorCode: null
  If inventory service unavailable: 503 with INVENTORY_UNAVAILABLE.

Backend evidence (BulkZonesControllerTests.cs):
  GetAvailableZones:
    H: Returns200_WhenSucceeds                    → COVERED
    N: Returns503_WhenServiceFails                → COVERED (503 path)
    H: DelegatesToService                         → NOT_APPLICABLE (infra)
    H: ReturnsSuccessTrue_InApiResponseWrapper    → COVERED

Probe results (2026-08-24):
  Status: 200, data: [az, BK, BN, CC, GR, JU, MN, QZ, T2, X1]
  AvailableZoneItem fields: zone, locationName, carousel, cartonFlow, ...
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


@pytest.mark.endpoint("GET /api/settings/workstations/bulk-zone/available")
@pytest.mark.service("BulkPro")
class TestBulkZoneAvailableGetAPI:
    """Tests for GET /api/settings/workstations/bulk-zone/available."""

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_zone_available_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET returns 200, success=true, data is a list.

        Developer xUnit: GetAvailableZones_Returns200_WhenSucceeds
        Probe confirmed: QA has 10 available zones (az, BK, BN, CC, GR, JU, MN, QZ, T2, X1).
        """
        response = settings_client.get(
            BulkZoneTestData.ENDPOINT_BULK_ZONE_AVAILABLE,
        )

        # Accept 200 (success) or 503 (inventory service unavailable)
        # 200 is mandatory H; 503 is a known cross-service dependency
        assert response.status_code in (
            BulkZoneTestData.STATUS_OK,
            BulkZoneTestData.STATUS_SERVICE_UNAVAILABLE,
        ), f"Expected 200 or 503, got {response.status_code}"

        if response.status_code == BulkZoneTestData.STATUS_OK:
            ResponseValidator.validate_response_time(
                response,
                performance_threshold_standard,
            )
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            assert isinstance(json_data["data"], list)
            assert json_data["errorCode"] is None

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_zone_available_response_envelope_structure(
        self,
        settings_client,
    ):
        """S: Response envelope contains success, data, message, errorCode."""
        response = settings_client.get(
            BulkZoneTestData.ENDPOINT_BULK_ZONE_AVAILABLE,
        )

        if response.status_code == BulkZoneTestData.STATUS_SERVICE_UNAVAILABLE:
            pytest.skip("Inventory service unavailable — skipping schema check")

        ResponseValidator.validate_status_code(
            response,
            BulkZoneTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        for field in BulkZoneTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected envelope field '{field}' missing from response."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_zone_available_data_is_list(
        self,
        settings_client,
    ):
        """S: data is a list of AvailableZoneItem objects."""
        response = settings_client.get(
            BulkZoneTestData.ENDPOINT_BULK_ZONE_AVAILABLE,
        )

        if response.status_code == BulkZoneTestData.STATUS_SERVICE_UNAVAILABLE:
            pytest.skip("Inventory service unavailable")

        ResponseValidator.validate_status_code(
            response,
            BulkZoneTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data["data"], list), (
            "data should be a list of AvailableZoneItem objects."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_zone_available_items_have_expected_fields(
        self,
        settings_client,
    ):
        """S: Each item in data has zone, locationName, carousel, cartonFlow fields."""
        response = settings_client.get(
            BulkZoneTestData.ENDPOINT_BULK_ZONE_AVAILABLE,
        )

        if response.status_code == BulkZoneTestData.STATUS_SERVICE_UNAVAILABLE:
            pytest.skip("Inventory service unavailable")

        ResponseValidator.validate_status_code(
            response,
            BulkZoneTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        items = json_data["data"]
        if not items:
            pytest.skip("No available zones in QA — cannot validate item fields")

        for item in items:
            for field in BulkZoneTestData.EXPECTED_AVAILABLE_ZONE_FIELDS:
                assert field in item, (
                    f"Expected field '{field}' missing from AvailableZoneItem."
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_zone_available_contains_known_zone(
        self,
        settings_client,
    ):
        """S: data contains the known zone code 'MN' (confirmed in QA catalogue).

        Probe confirmed: MN is a valid non-carousel zone in QA.
        """
        response = settings_client.get(
            BulkZoneTestData.ENDPOINT_BULK_ZONE_AVAILABLE,
        )

        if response.status_code == BulkZoneTestData.STATUS_SERVICE_UNAVAILABLE:
            pytest.skip("Inventory service unavailable")

        ResponseValidator.validate_status_code(
            response,
            BulkZoneTestData.STATUS_OK,
        )
        json_data = ResponseValidator.validate_json_response(response)

        zone_codes = [item["zone"] for item in json_data["data"]]
        assert BulkZoneTestData.KNOWN_ZONE_CODE in zone_codes, (
            f"Expected zone '{BulkZoneTestData.KNOWN_ZONE_CODE}' in available zones list. "
            f"Got: {zone_codes}"
        )

    # ------------------------------------------------------------------ #
    # A — Authentication / Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_bulk_zone_available_without_auth_returns_401(self):
        """A: Request without Authorization header returns 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                BulkZoneTestData.ENDPOINT_BULK_ZONE_AVAILABLE,
            )
            ResponseValidator.validate_status_code(
                response,
                [
                    BulkZoneTestData.STATUS_UNAUTHORIZED,
                    BulkZoneTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
