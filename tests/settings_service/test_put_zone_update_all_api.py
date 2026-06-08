"""
Test cases for Zone Update All Devices API.
PUT /api/settings/devices/zone-update-all

API behaviour:
  - When zoneId is provided: bulk-updates communication settings for all device
    configuration records in the specified zone only.
  - When zoneId is omitted:  bulk-updates communication settings for ALL device
    configuration records across all zones.

The zoneId for zone-scoped tests is obtained at runtime via a 2-step setup chain:
  1. POST /api/settings/devices        → create device, capture device ID
  2. GET  /api/settings/devices/information?id={deviceId} → capture zoneId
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
def created_device_zone_id(settings_client) -> str:
    """
    Step 1: Create a device via POST /api/settings/devices.
    Step 2: Fetch device information via GET /api/settings/devices/information
            to capture the zoneId from the response.

    Returns the zoneId string to be used in PUT /api/settings/devices/zone-update-all.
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

    # Step 2 — Fetch device information to capture zoneId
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

    return info_json["data"]["zoneId"]


class TestPutZoneUpdateAllAPI:
    """Tests for PUT /api/settings/devices/zone-update-all."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    def test_zone_update_all_returns_success(
        self,
        settings_client,
        created_device_zone_id,
        performance_threshold_standard,
    ):
        """
        Positive: Update all devices in a zone using a valid zoneId.
        zoneId is captured from a freshly created device via the setup chain.
        """
        payload = DeviceConfigurationTestData.get_valid_zone_update_payload(
            created_device_zone_id,
        )

        response = settings_client.put(
            DeviceConfigurationTestData.ENDPOINT_ZONE_UPDATE_ALL,
            json=payload,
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
        assert json_data["data"] is True
        assert json_data["message"] == "Device configurations updated successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    def test_zone_update_all_response_structure(
        self,
        settings_client,
        created_device_zone_id,
    ):
        """Positive: Validate top-level response structure fields."""
        payload = DeviceConfigurationTestData.get_valid_zone_update_payload(
            created_device_zone_id,
        )

        response = settings_client.put(
            DeviceConfigurationTestData.ENDPOINT_ZONE_UPDATE_ALL,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in DeviceConfigurationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.put
    def test_zone_update_all_data_field_is_true(
        self,
        settings_client,
        created_device_zone_id,
    ):
        """Positive: Validate that data field returns true on successful update."""
        payload = DeviceConfigurationTestData.get_valid_zone_update_payload(
            created_device_zone_id,
        )

        response = settings_client.put(
            DeviceConfigurationTestData.ENDPOINT_ZONE_UPDATE_ALL,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"] is True
        assert isinstance(json_data["data"], bool)

    @pytest.mark.api
    @pytest.mark.put
    def test_zone_update_all_without_zone_id_updates_all_devices(
        self,
        settings_client,
    ):
        """
        Positive: Omit zoneId to bulk-update communication settings for ALL
        device configuration records across all zones.
        Per API spec: when zoneId is not provided, the update applies to all records.
        """
        payload = DeviceConfigurationTestData.get_valid_zone_update_payload_all_devices()

        response = settings_client.put(
            DeviceConfigurationTestData.ENDPOINT_ZONE_UPDATE_ALL,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is True
        assert json_data["message"] == "Device configurations updated successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    def test_zone_update_all_with_null_zone_id_returns_error(
        self,
        settings_client,
    ):
        """Negative: Set zoneId to null — expects 400/422."""
        payload = DeviceConfigurationTestData.get_zone_update_payload_with_null_zone_id()

        response = settings_client.put(
            DeviceConfigurationTestData.ENDPOINT_ZONE_UPDATE_ALL,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_UNPROCESSABLE_ENTITY,
                DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_zone_update_all_with_non_existing_zone_id_returns_error_or_success(
        self,
        settings_client,
    ):
        """
        Negative: Use a valid GUID format but non-existent zoneId.
        API may return 200 with data=false or a 400/404 error.
        """
        payload = DeviceConfigurationTestData.get_zone_update_payload_with_invalid_zone_id()

        response = settings_client.put(
            DeviceConfigurationTestData.ENDPOINT_ZONE_UPDATE_ALL,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_OK,
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
                DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_zone_update_all_with_malformed_zone_id_returns_error(
        self,
        settings_client,
    ):
        """Negative: Use a malformed (non-GUID) zoneId — expects 400/422."""
        payload = DeviceConfigurationTestData.get_zone_update_payload_with_malformed_zone_id()

        response = settings_client.put(
            DeviceConfigurationTestData.ENDPOINT_ZONE_UPDATE_ALL,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_UNPROCESSABLE_ENTITY,
                DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_zone_update_all_with_empty_payload_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send empty JSON object — expects 400/422."""
        response = settings_client.put(
            DeviceConfigurationTestData.ENDPOINT_ZONE_UPDATE_ALL,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_UNPROCESSABLE_ENTITY,
                DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_zone_update_all_with_no_body_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send request with no body — expects 400/415/422."""
        response = settings_client.put(
            DeviceConfigurationTestData.ENDPOINT_ZONE_UPDATE_ALL,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
                DeviceConfigurationTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    def test_zone_update_all_without_auth_returns_401(self):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = DeviceConfigurationTestData.get_valid_zone_update_payload(
            str(uuid4()),
        )

        try:
            response = client.put(
                DeviceConfigurationTestData.ENDPOINT_ZONE_UPDATE_ALL,
                json=payload,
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
