"""
Test cases for GET Devices List API.

GET /api/settings/devices

Base URL:
    config.base_url_settings_qa

Optional query parameters:
    StartRow   - integer
    EndRow     - integer
    SortColumn - string
    SortOrder  - string: asc or desc
    ZoneId     - UUID

Successful response:
    {
        "success": true,
        "data": {
            "recordsTotal": 2,
            "recordsFiltered": 2,
            "devicePreferences": []
        },
        "message": "Records fetched successfully.",
        "errorCode": null
    }
"""

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.device_configuration_test_data import (
    DeviceConfigurationTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create an authenticated Settings Service API client."""
    client = APIClient(base_url=config.base_url_settings_qa)
    auth_service = AuthService(config.base_url_frontend_qa)

    token = auth_service.generate_token()
    client.set_auth_token(token)

    try:
        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.mark.endpoint("GET /api/settings/devices")
@pytest.mark.service("DevicePreference")
class TestGetDevicesListAPI:
    """Tests for GET /api/settings/devices."""

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _get_devices(
        client: APIClient,
        params: dict | None = None,
    ) -> dict:
        """
        Call GET /api/settings/devices and return validated JSON.

        When params is None, the endpoint is called without query parameters,
        matching the Swagger cURL request.
        """
        response = client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data, dict), (
            f"Expected response JSON to be a dictionary, "
            f"got {type(json_data).__name__}"
        )

        return json_data

    @staticmethod
    def _get_device_preferences(json_data: dict) -> list:
        """Extract and validate devicePreferences from the response."""
        data = json_data.get("data")

        assert isinstance(data, dict), (
            f"Expected data to be a dictionary, "
            f"got {type(data).__name__}"
        )

        preferences = data.get("devicePreferences")

        assert isinstance(preferences, list), (
            f"Expected devicePreferences to be a list, "
            f"got {type(preferences).__name__}"
        )

        return preferences

    # ------------------------------------------------------------------ #
    # Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_devices_list_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """GET devices list should return HTTP 200."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data.get("success") is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )
        assert json_data.get("data") is not None, (
            "Expected data to be present in the response."
        )

    # ------------------------------------------------------------------ #
    # Response envelope
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_devices_list_response_structure(
        self,
        settings_client,
    ):
        """Response should contain all expected top-level fields."""
        json_data = self._get_devices(settings_client)

        for field in DeviceConfigurationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected top-level field '{field}' was not found. "
                f"Available fields: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_devices_list_success_is_true(
        self,
        settings_client,
    ):
        """Successful response should contain success=True."""
        json_data = self._get_devices(settings_client)

        assert json_data.get("success") is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_devices_list_message_is_correct(
        self,
        settings_client,
    ):
        """Successful response should contain the expected message."""
        json_data = self._get_devices(settings_client)

        assert json_data.get("message") == "Records fetched successfully.", (
            f"Unexpected response message: {json_data.get('message')}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_devices_list_error_code_is_null(
        self,
        settings_client,
    ):
        """Successful response should contain errorCode=null."""
        json_data = self._get_devices(settings_client)

        assert json_data.get("errorCode") is None, (
            f"Expected errorCode=None, got {json_data.get('errorCode')}"
        )

    # ------------------------------------------------------------------ #
    # Data object
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_devices_list_data_contains_required_fields(
        self,
        settings_client,
    ):
        """Data should contain all expected fields."""
        json_data = self._get_devices(settings_client)
        data = json_data["data"]

        for field in DeviceConfigurationTestData.EXPECTED_LIST_DATA_FIELDS:
            assert field in data, (
                f"Expected data field '{field}' was not found. "
                f"Available fields: {list(data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_devices_list_device_preferences_is_list(
        self,
        settings_client,
    ):
        """devicePreferences should be a list."""
        json_data = self._get_devices(settings_client)
        self._get_device_preferences(json_data)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_devices_list_record_counts_are_valid(
        self,
        settings_client,
    ):
        """Record-count fields should be non-negative integers."""
        json_data = self._get_devices(settings_client)
        data = json_data["data"]

        records_total = data["recordsTotal"]
        records_filtered = data["recordsFiltered"]
        preferences = self._get_device_preferences(json_data)

        assert isinstance(records_total, int), (
            f"Expected recordsTotal to be int, "
            f"got {type(records_total).__name__}"
        )
        assert isinstance(records_filtered, int), (
            f"Expected recordsFiltered to be int, "
            f"got {type(records_filtered).__name__}"
        )
        assert records_total >= 0, (
            f"Expected recordsTotal >= 0, got {records_total}"
        )
        assert records_filtered >= 0, (
            f"Expected recordsFiltered >= 0, got {records_filtered}"
        )
        assert records_filtered <= records_total, (
            f"recordsFiltered ({records_filtered}) cannot be greater than "
            f"recordsTotal ({records_total})."
        )
        assert len(preferences) <= records_filtered, (
            f"Returned {len(preferences)} items but recordsFiltered is "
            f"{records_filtered}."
        )

    # ------------------------------------------------------------------ #
    # Device preference items
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_devices_list_each_item_has_required_fields(
        self,
        settings_client,
    ):
        """Each device item should contain all expected fields."""
        json_data = self._get_devices(settings_client)
        preferences = self._get_device_preferences(json_data)

        for index, preference in enumerate(preferences):
            assert isinstance(preference, dict), (
                f"Expected item at index {index} to be a dictionary, "
                f"got {type(preference).__name__}"
            )

            for field in (
                DeviceConfigurationTestData.EXPECTED_DEVICE_PREFERENCE_FIELDS
            ):
                assert field in preference, (
                    f"Device preference at index {index} is missing "
                    f"field '{field}'. Available fields: "
                    f"{list(preference.keys())}"
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_devices_list_field_types_are_valid(
        self,
        settings_client,
    ):
        """Validate important field types for every returned device."""
        json_data = self._get_devices(settings_client)
        preferences = self._get_device_preferences(json_data)

        required_string_fields = [
            "id",
            "zoneId",
            "deviceType",
            "deviceNumber",
        ]

        nullable_string_fields = [
            "modelId",
            "modelName",
            "controllerId",
            "controllerName",
            "controllerTermPort",
            "arrowDirection",
            "lightDirection",
        ]

        integer_fields = [
            "deviceId",
            "lightTreeNumber",
            "beginAddress",
            "displayPositions",
            "displayCharacters",
        ]

        boolean_fields = [
            "useLaserPointer",
            "isActive",
        ]

        for index, preference in enumerate(preferences):
            for field in required_string_fields:
                assert isinstance(preference[field], str), (
                    f"{field} at index {index} should be a string, "
                    f"got {type(preference[field]).__name__}."
                )

            for field in nullable_string_fields:
                assert preference[field] is None or isinstance(
                    preference[field],
                    str,
                ), (
                    f"{field} at index {index} should be a string or None, "
                    f"got {type(preference[field]).__name__}."
                )

            for field in integer_fields:
                assert isinstance(preference[field], int), (
                    f"{field} at index {index} should be an integer, "
                    f"got {type(preference[field]).__name__}."
                )

            for field in boolean_fields:
                assert isinstance(preference[field], bool), (
                    f"{field} at index {index} should be boolean, "
                    f"got {type(preference[field]).__name__}."
                )

    # ------------------------------------------------------------------ #
    # Pagination and sorting
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_devices_list_pagination_limits_results(
        self,
        settings_client,
    ):
        """EndRow=5 should return no more than five records."""
        params = {
            "StartRow": 1,
            "EndRow": 5,
            "SortColumn": "deviceNumber",
            "SortOrder": "asc",
        }

        json_data = self._get_devices(
            settings_client,
            params=params,
        )
        preferences = self._get_device_preferences(json_data)

        assert len(preferences) <= 5, (
            f"Expected at most five records, got {len(preferences)}."
        )

    # ------------------------------------------------------------------ #
    # Zone filtering
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_devices_list_zone_filter_returns_matching_device(
        self,
        settings_client,
    ):
        """
        Filter using a zoneId obtained from the existing GET response.

        This avoids POST setup and database dependencies.
        """
        initial_json = self._get_devices(settings_client)
        initial_preferences = self._get_device_preferences(initial_json)

        if not initial_preferences:
            pytest.skip(
                "No existing devices are available for zone-filter validation."
            )

        reference_device = initial_preferences[0]
        reference_device_id = reference_device["id"]
        zone_id = reference_device["zoneId"]

        params = {
            "StartRow": 1,
            "EndRow": 100,
            "SortColumn": "deviceNumber",
            "SortOrder": "asc",
            "ZoneId": zone_id,
        }

        filtered_json = self._get_devices(
            settings_client,
            params=params,
        )
        filtered_preferences = self._get_device_preferences(filtered_json)

        returned_ids = [
            preference["id"]
            for preference in filtered_preferences
        ]

        assert reference_device_id in returned_ids, (
            f"Existing device '{reference_device_id}' was not returned "
            f"when filtering by its zoneId '{zone_id}'."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_devices_list_zone_filter_all_items_match_zone(
        self,
        settings_client,
    ):
        """All returned records should match the requested zoneId."""
        initial_json = self._get_devices(settings_client)
        initial_preferences = self._get_device_preferences(initial_json)

        if not initial_preferences:
            pytest.skip(
                "No existing devices are available for zone-filter validation."
            )

        zone_id = initial_preferences[0]["zoneId"]

        params = {
            "StartRow": 1,
            "EndRow": 100,
            "SortColumn": "deviceNumber",
            "SortOrder": "asc",
            "ZoneId": zone_id,
        }

        filtered_json = self._get_devices(
            settings_client,
            params=params,
        )
        filtered_preferences = self._get_device_preferences(filtered_json)

        assert filtered_preferences, (
            f"Expected at least one device for existing zoneId '{zone_id}'."
        )

        for index, preference in enumerate(filtered_preferences):
            assert preference["zoneId"].lower() == zone_id.lower(), (
                f"Device at index {index} has zoneId "
                f"'{preference['zoneId']}', but requested zoneId was "
                f"'{zone_id}'."
            )

    # ------------------------------------------------------------------ #
    # Negative tests
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_devices_list_non_existing_zone_returns_400(
        self,
        settings_client,
    ):
        """
        A valid but non-existing zoneId should return HTTP 400.

        Current API behavior:
            No device configuration records found for zone ID.
        """
        non_existing_zone_id = str(uuid4())

        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            params={
                "StartRow": 1,
                "EndRow": 10,
                "SortColumn": "deviceNumber",
                "SortOrder": "asc",
                "ZoneId": non_existing_zone_id,
            },
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data.get("success") is False, (
            f"Expected success=False, got {json_data.get('success')}"
        )
        assert json_data.get("data") is None, (
            f"Expected data=None, got {json_data.get('data')}"
        )
        assert json_data.get("message"), (
            "Expected an error message for a non-existing zoneId."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_devices_list_invalid_zone_id_returns_error(
        self,
        settings_client,
    ):
        """A malformed zoneId should return HTTP 400 or 422."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            params={
                "StartRow": 1,
                "EndRow": 10,
                "SortColumn": "deviceNumber",
                "SortOrder": "asc",
                "ZoneId": DeviceConfigurationTestData.INVALID_GUID,
            },
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    # ------------------------------------------------------------------ #
    # Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_devices_list_without_auth_returns_401(self):
        """Request without authorization should return 401 or 403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                DeviceConfigurationTestData.ENDPOINT_DEVICES,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    DeviceConfigurationTestData.STATUS_UNAUTHORIZED,
                    DeviceConfigurationTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()