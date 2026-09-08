"""
API tests for FlowRack Carton Flow Zones.

Endpoint:
    GET /api/settings/workstations/carton-flow/zones

Base URL:
    config.base_url_settings_qa

The tests validate:

    - HTTP status code
    - Response time
    - Response structure
    - Success flag
    - Data type
    - Required fields
    - Field types
    - Non-empty zone values
    - Duplicate zone mappings
    - Message and errorCode fields
    - Authentication enforcement
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.flowrack_settings_test_data import (
    FlowRackSettingsTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="class")
def flowrack_carton_flow_zone_client() -> APIClient:
    """Create an authenticated Settings Service API client."""
    client = APIClient(
        base_url=config.base_url_settings_qa,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )

    token = auth_service.generate_token()
    client.set_auth_token(token)

    try:
        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.mark.endpoint(
    "GET /api/settings/workstations/carton-flow/zones"
)
@pytest.mark.service("FlowRackSettings")
class TestGetFlowRackCartonFlowZonesAPI:
    """Tests for GET FlowRack Carton Flow Zones API."""

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _get_flowrack_zones_response(
        settings_client: APIClient,
    ) -> dict:
        """Call the FlowRack endpoint and return validated JSON."""
        response = settings_client.get(
            FlowRackSettingsTestData
            .ENDPOINT_GET_FLOWRACK_CARTON_FLOW_ZONES,
        )

        ResponseValidator.validate_status_code(
            response,
            FlowRackSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert isinstance(json_data, dict), (
            f"Expected response JSON to be a dictionary, "
            f"got {type(json_data).__name__}."
        )

        assert json_data.get("success") is True, (
            f"Expected success=True. Response: {json_data}"
        )

        assert isinstance(json_data.get("data"), list), (
            f"Expected data to be a list, "
            f"got {type(json_data.get('data')).__name__}."
        )

        return json_data

    # ------------------------------------------------------------------ #
    # Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_zones_returns_200(
        self,
        flowrack_carton_flow_zone_client,
        performance_threshold_standard,
    ):
        """FlowRack Carton Flow Zones should return HTTP 200."""
        response = flowrack_carton_flow_zone_client.get(
            FlowRackSettingsTestData
            .ENDPOINT_GET_FLOWRACK_CARTON_FLOW_ZONES,
        )

        ResponseValidator.validate_status_code(
            response,
            FlowRackSettingsTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

    # ------------------------------------------------------------------ #
    # Response envelope
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_zones_response_structure(
        self,
        flowrack_carton_flow_zone_client,
    ):
        """Validate top-level response fields."""
        json_data = self._get_flowrack_zones_response(
            flowrack_carton_flow_zone_client,
        )

        expected_fields = set(
            FlowRackSettingsTestData.EXPECTED_TOP_LEVEL_FIELDS
        )
        actual_fields = set(json_data.keys())

        assert expected_fields <= actual_fields, (
            "FlowRack response is missing expected top-level fields. "
            f"Expected at least {expected_fields}, "
            f"but received {actual_fields}."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_zones_success_is_true(
        self,
        flowrack_carton_flow_zone_client,
    ):
        """Validate success=True."""
        json_data = self._get_flowrack_zones_response(
            flowrack_carton_flow_zone_client,
        )

        assert json_data["success"] is True

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_zones_data_is_list(
        self,
        flowrack_carton_flow_zone_client,
    ):
        """Validate data is returned as a list."""
        json_data = self._get_flowrack_zones_response(
            flowrack_carton_flow_zone_client,
        )

        assert isinstance(json_data["data"], list), (
            f"Expected data to be a list, "
            f"got {type(json_data['data']).__name__}."
        )

    # ------------------------------------------------------------------ #
    # Zone item validation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_zone_items_have_expected_fields(
        self,
        flowrack_carton_flow_zone_client,
    ):
        """Validate every zone item contains the required fields."""
        json_data = self._get_flowrack_zones_response(
            flowrack_carton_flow_zone_client,
        )

        expected_fields = set(
            FlowRackSettingsTestData
            .EXPECTED_CARTON_FLOW_ZONE_FIELDS
        )

        for index, zone_item in enumerate(json_data["data"]):
            assert isinstance(zone_item, dict), (
                f"Expected item at index {index} to be a dictionary, "
                f"got {type(zone_item).__name__}."
            )

            actual_fields = set(zone_item.keys())

            assert expected_fields <= actual_fields, (
                f"FlowRack item at index {index} is missing fields. "
                f"Expected at least {expected_fields}, "
                f"but received {actual_fields}."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_zone_field_types(
        self,
        flowrack_carton_flow_zone_client,
    ):
        """Validate zone and locationName data types."""
        json_data = self._get_flowrack_zones_response(
            flowrack_carton_flow_zone_client,
        )

        for index, zone_item in enumerate(json_data["data"]):
            assert isinstance(zone_item.get("zone"), str), (
                f"Expected zone at index {index} to be a string, "
                f"got {type(zone_item.get('zone')).__name__}."
            )

            location_name = zone_item.get("locationName")

            assert location_name is None or isinstance(
                location_name,
                str,
            ), (
                f"Expected locationName at index {index} to be "
                f"a string or None, "
                f"got {type(location_name).__name__}."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_zone_values_are_not_empty(
        self,
        flowrack_carton_flow_zone_client,
    ):
        """Validate zone values are not blank."""
        json_data = self._get_flowrack_zones_response(
            flowrack_carton_flow_zone_client,
        )

        for index, zone_item in enumerate(json_data["data"]):
            zone = zone_item.get("zone")

            assert isinstance(zone, str), (
                f"Expected zone at index {index} to be a string."
            )
            assert zone.strip(), (
                f"FlowRack zone at index {index} should not be empty."
            )

            location_name = zone_item.get("locationName")

            assert location_name is None or isinstance(
                location_name,
                str,
            ), (
                f"Expected locationName at index {index} to be "
                f"a string or None."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_location_names_are_valid(
        self,
        flowrack_carton_flow_zone_client,
    ):
        """Validate locationName is either a string or None."""
        json_data = self._get_flowrack_zones_response(
            flowrack_carton_flow_zone_client,
        )

        for index, zone_item in enumerate(json_data["data"]):
            location_name = zone_item.get("locationName")

            assert location_name is None or isinstance(
                location_name,
                str,
            ), (
                f"locationName at index {index} should be a string "
                f"or None, got {type(location_name).__name__}."
            )

    # ------------------------------------------------------------------ #
    # Duplicate validation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_zones_are_unique(
        self,
        flowrack_carton_flow_zone_client,
    ):
        """Validate duplicate zone-location mappings are not returned."""
        json_data = self._get_flowrack_zones_response(
            flowrack_carton_flow_zone_client,
        )

        zone_mappings = [
            (
                zone_item.get("zone"),
                zone_item.get("locationName"),
            )
            for zone_item in json_data["data"]
        ]

        assert len(zone_mappings) == len(set(zone_mappings)), (
            "Duplicate FlowRack zone and locationName mappings "
            "were returned."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_zone_names_are_unique(
        self,
        flowrack_carton_flow_zone_client,
    ):
        """Validate duplicate zone names are not returned."""
        json_data = self._get_flowrack_zones_response(
            flowrack_carton_flow_zone_client,
        )

        zone_names = [
            zone_item.get("zone")
            for zone_item in json_data["data"]
        ]

        assert len(zone_names) == len(set(zone_names)), (
            f"Duplicate FlowRack zone names were returned: {zone_names}"
        )

    # ------------------------------------------------------------------ #
    # Message and error code
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_message_is_null_or_string(
        self,
        flowrack_carton_flow_zone_client,
    ):
        """Validate the message field."""
        json_data = self._get_flowrack_zones_response(
            flowrack_carton_flow_zone_client,
        )

        message = json_data.get("message")

        assert message is None or isinstance(message, str), (
            f"Expected message to be a string or None, "
            f"got {type(message).__name__}."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_flowrack_carton_flow_error_code_is_null_or_string(
        self,
        flowrack_carton_flow_zone_client,
    ):
        """Validate the errorCode field."""
        json_data = self._get_flowrack_zones_response(
            flowrack_carton_flow_zone_client,
        )

        error_code = json_data.get("errorCode")

        assert error_code is None or isinstance(error_code, str), (
            f"Expected errorCode to be a string or None, "
            f"got {type(error_code).__name__}."
        )

    # ------------------------------------------------------------------ #
    # Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_flowrack_carton_flow_zones_without_auth_is_rejected(
        self,
    ):
        """Request without authorization should return 401 or 403."""
        unauthenticated_client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        unauthenticated_client.session.headers.pop(
            "Authorization",
            None,
        )

        try:
            response = unauthenticated_client.get(
                FlowRackSettingsTestData
                .ENDPOINT_GET_FLOWRACK_CARTON_FLOW_ZONES,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    FlowRackSettingsTestData.STATUS_UNAUTHORIZED,
                    FlowRackSettingsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            unauthenticated_client.close()