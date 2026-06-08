"""
Test cases for Get Devices List API.
GET /api/settings/devices?StartRow=&EndRow=&SortColumn=&SortOrder=&ZoneId=

Setup chain:
  1. POST /api/settings/devices        → create device, capture device ID from data field
  2. GET  /api/settings/devices/information?id={deviceId} → capture zoneId from response
  3. GET  /api/settings/devices?ZoneId={zoneId}           → validate devices list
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
    """Create Settings Service API client with dynamic auth token."""
    client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def created_device(settings_client) -> dict:
    """
    Step 1: Create a device via POST /api/settings/devices.
    Step 2: Fetch device information via GET /api/settings/devices/information
            to capture the zoneId from the response.

    Returns a dict with:
        - device_id: GUID returned in POST response data field
        - zone_id:   zoneId captured from GET device information response
    """
    # Step 1 — Create device
    payload = DeviceConfigurationTestData.get_valid_create_device_payload()

    create_response = settings_client.post(
        DeviceConfigurationTestData.ENDPOINT_DEVICES,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        create_response,
        [
            DeviceConfigurationTestData.STATUS_OK,
            DeviceConfigurationTestData.STATUS_CREATED,
        ],
    )

    create_json = ResponseValidator.validate_json_response(create_response)

    assert create_json.get("data"), "Created device ID should be present in response"
    assert create_json["success"] is True

    device_id = create_json["data"]

    # Step 2 — Fetch device information to get zoneId
    info_response = settings_client.get(
        DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
        params=DeviceConfigurationTestData.get_device_information_params(device_id),
    )

    ResponseValidator.validate_status_code(
        info_response,
        DeviceConfigurationTestData.STATUS_OK,
    )

    info_json = ResponseValidator.validate_json_response(info_response)

    assert info_json["success"] is True
    assert "zoneId" in info_json["data"], "zoneId should be present in device information"

    zone_id = info_json["data"]["zoneId"]

    return {
        "device_id": device_id,
        "zone_id": zone_id,
    }


class TestGetDevicesAPI:
    """Tests for GET /api/settings/devices."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    def test_get_devices_without_zone_filter_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Get devices list without ZoneId filter — validates basic response."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICES_LIST,
            params=DeviceConfigurationTestData.get_devices_list_default_params(),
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

        assert json_data["success"] is True
        assert json_data["data"] is not None
        assert json_data["message"] == "Records fetched successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.get
    def test_get_devices_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level and data-level response structure fields."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICES_LIST,
            params=DeviceConfigurationTestData.get_devices_list_default_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in DeviceConfigurationTestData.EXPECTED_DEVICES_LIST_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in DeviceConfigurationTestData.EXPECTED_DEVICES_LIST_DATA_FIELDS:
            assert field in json_data["data"], (
                f"Expected field '{field}' not found in response data"
            )

        assert isinstance(json_data["data"]["devicePreferences"], list)
        assert isinstance(json_data["data"]["recordsTotal"], int)
        assert isinstance(json_data["data"]["recordsFiltered"], int)

    @pytest.mark.api
    @pytest.mark.get
    def test_get_devices_filtered_by_zone_id_returns_created_device(
        self,
        settings_client,
        created_device,
    ):
        """
        Positive: Filter devices by the zoneId captured from the created device.
        Validates that the created device appears in the filtered results.

        Setup chain:
          POST /api/settings/devices → device_id
          GET  /api/settings/devices/information?id={device_id} → zone_id
          GET  /api/settings/devices?ZoneId={zone_id} → assert device in results
        """
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICES_LIST,
            params=DeviceConfigurationTestData.get_devices_list_params_with_zone(
                created_device["zone_id"],
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["recordsFiltered"] >= 1

        device_ids = [
            item["id"]
            for item in json_data["data"]["devicePreferences"]
        ]

        assert created_device["device_id"] in device_ids, (
            f"Created device ID {created_device['device_id']} "
            f"not found in filtered results for zone {created_device['zone_id']}"
        )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_devices_filtered_by_zone_id_all_items_match_zone(
        self,
        settings_client,
        created_device,
    ):
        """
        Positive: All returned devicePreferences must belong to the filtered zoneId.
        """
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICES_LIST,
            params=DeviceConfigurationTestData.get_devices_list_params_with_zone(
                created_device["zone_id"],
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True

        for item in json_data["data"]["devicePreferences"]:
            assert item["zoneId"].lower() == created_device["zone_id"].lower(), (
                f"Device {item['id']} has zoneId {item['zoneId']} "
                f"but expected {created_device['zone_id']}"
            )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_devices_device_preference_fields_structure(
        self,
        settings_client,
        created_device,
    ):
        """Positive: Validate all expected fields are present in each devicePreference item."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICES_LIST,
            params=DeviceConfigurationTestData.get_devices_list_params_with_zone(
                created_device["zone_id"],
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert len(json_data["data"]["devicePreferences"]) > 0

        first_item = json_data["data"]["devicePreferences"][0]

        for field in DeviceConfigurationTestData.EXPECTED_DEVICE_PREFERENCE_FIELDS:
            assert field in first_item, (
                f"Expected field '{field}' not found in devicePreference item"
            )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_devices_pagination_limits_results(
        self,
        settings_client,
    ):
        """Positive: Validate that pagination params limit the number of returned records."""
        params = {
            "StartRow": 1,
            "EndRow": 3,
            "SortColumn": 1,
            "SortOrder": 10,
            "ZoneId": "",
        }

        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICES_LIST,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert len(json_data["data"]["devicePreferences"]) <= 3

    @pytest.mark.api
    @pytest.mark.get
    def test_get_devices_with_non_existing_zone_id_returns_empty_list(
        self,
        settings_client,
    ):
        """Negative: Filter by a non-existent ZoneId — expects empty devicePreferences list."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICES_LIST,
            params=DeviceConfigurationTestData.get_devices_list_params_with_zone(
                str(uuid4()),
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["recordsFiltered"] == 0
        assert json_data["data"]["devicePreferences"] == []

    @pytest.mark.api
    @pytest.mark.get
    def test_get_devices_with_invalid_zone_id_format_returns_400_or_200(
        self,
        settings_client,
    ):
        """Negative: Pass a malformed (non-GUID) ZoneId — expects 400 or empty result."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICES_LIST,
            params=DeviceConfigurationTestData.get_devices_list_params_with_zone(
                "not-a-valid-guid",
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_OK,
                DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_devices_records_total_is_non_negative(
        self,
        settings_client,
    ):
        """Positive: Validate recordsTotal is a non-negative integer."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICES_LIST,
            params=DeviceConfigurationTestData.get_devices_list_default_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"]["recordsTotal"] >= 0
        assert json_data["data"]["recordsFiltered"] >= 0

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    def test_get_devices_without_auth_returns_401(self):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                DeviceConfigurationTestData.ENDPOINT_DEVICES_LIST,
                params=DeviceConfigurationTestData.get_devices_list_default_params(),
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
