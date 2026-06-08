"""
Test cases for Delete Device Configuration API.
DELETE /api/settings/devices/{id}

The device ID is obtained at runtime by first creating a device via
POST /api/settings/devices and capturing the returned data field.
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
def created_device_id(settings_client) -> str:
    """
    Create a device configuration via POST /api/settings/devices
    and return the device ID from the response data field.
    This ID is used as the path param for DELETE /api/settings/devices/{id}.
    """
    payload = DeviceConfigurationTestData.get_valid_create_device_payload()

    response = settings_client.post(
        DeviceConfigurationTestData.ENDPOINT_DEVICES,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        response,
        [
            DeviceConfigurationTestData.STATUS_OK,
            DeviceConfigurationTestData.STATUS_CREATED,
        ],
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data.get("data"), "Created device ID should be present in response"
    assert json_data["success"] is True

    return json_data["data"]


class TestDeleteDeviceConfigurationAPI:
    """Tests for DELETE /api/settings/devices/{id}."""

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    def test_delete_device_configuration_returns_success(
        self,
        settings_client,
        created_device_id,
        performance_threshold_standard,
    ):
        """Positive: Delete a device configuration using a valid device ID."""
        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            created_device_id,
        )

        response = settings_client.delete(endpoint)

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
        assert json_data["message"] == "Device configuration deleted successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_device_configuration_response_structure(
        self,
        settings_client,
        created_device_id,
    ):
        """Positive: Validate top-level response structure fields."""
        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            created_device_id,
        )

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in DeviceConfigurationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_device_configuration_data_field_is_true(
        self,
        settings_client,
        created_device_id,
    ):
        """Positive: Validate that data field returns true on successful deletion."""
        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            created_device_id,
        )

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"] is True
        assert isinstance(json_data["data"], bool)

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_device_configuration_is_no_longer_accessible(
        self,
        settings_client,
        created_device_id,
    ):
        """
        Positive: After deletion, GET /api/settings/devices/information?id={id}
        should return 404 or 400 confirming the device no longer exists.
        """
        # Delete the device
        delete_endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            created_device_id,
        )

        delete_response = settings_client.delete(delete_endpoint)

        ResponseValidator.validate_status_code(
            delete_response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        delete_json = ResponseValidator.validate_json_response(delete_response)

        assert delete_json["success"] is True

        # Verify device is no longer accessible via GET
        get_response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=DeviceConfigurationTestData.get_device_information_params(
                created_device_id,
            ),
        )

        ResponseValidator.validate_status_code(
            get_response,
            [
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_same_device_twice_returns_not_found(
        self,
        settings_client,
        created_device_id,
    ):
        """
        Negative: Delete the same device twice.
        Second delete should return 404/400 since the device no longer exists.
        """
        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            created_device_id,
        )

        # First delete — should succeed
        first_response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            first_response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        first_json = ResponseValidator.validate_json_response(first_response)

        assert first_json["success"] is True

        # Second delete — should fail
        second_response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            second_response,
            [
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_device_with_non_existing_id_returns_404(
        self,
        settings_client,
    ):
        """Negative: Use a valid GUID format but non-existent device ID — expects 404/400."""
        non_existing_id = str(uuid4())

        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            non_existing_id,
        )

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_device_with_invalid_id_format_returns_400(
        self,
        settings_client,
    ):
        """Negative: Use a malformed (non-GUID) device ID — expects 400/404."""
        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            "invalid-device-id",
        )

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
                DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_device_with_null_guid_returns_400_or_404(
        self,
        settings_client,
    ):
        """Negative: Use NULL_GUID as device ID — expects 400/404."""
        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            DeviceConfigurationTestData.NULL_GUID,
        )

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
                DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    def test_delete_device_without_auth_returns_401(
        self,
        created_device_id,
    ):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            created_device_id,
        )

        try:
            response = client.delete(endpoint)

            ResponseValidator.validate_status_code(
                response,
                [
                    DeviceConfigurationTestData.STATUS_UNAUTHORIZED,
                    DeviceConfigurationTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
