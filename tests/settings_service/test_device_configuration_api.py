"""
Test cases for Device Configuration API.
POST /api/settings/devices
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
    Create a device configuration and return the created device ID.
    Used as a setup fixture for tests that require an existing device.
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

    return json_data["data"]


class TestCreateDeviceConfigurationAPI:
    """Tests for POST /api/settings/devices."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    def test_create_device_configuration_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Create a device configuration and validate success response."""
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

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is not None
        assert json_data["message"] == "Device configuration inserted successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.post
    def test_create_device_configuration_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level response structure fields."""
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

        for field in DeviceConfigurationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.post
    def test_create_device_configuration_returns_valid_device_id(
        self,
        settings_client,
    ):
        """Positive: Validate that the returned device ID is a non-null, non-empty GUID."""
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

        device_id = json_data["data"]

        assert device_id is not None
        assert isinstance(device_id, str)
        assert len(device_id) > 0
        assert device_id != DeviceConfigurationTestData.NULL_GUID

    @pytest.mark.api
    @pytest.mark.post
    def test_create_device_configuration_response_time(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Validate that response time is within the standard threshold."""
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

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

    @pytest.mark.api
    @pytest.mark.post
    def test_create_multiple_devices_with_unique_numbers_returns_success(
        self,
        settings_client,
    ):
        """
        Positive: Create two devices with unique device numbers in the same zone.
        Validates that uniqueness constraint is satisfied when device numbers differ.
        """
        payload_one = DeviceConfigurationTestData.get_valid_create_device_payload()
        payload_two = DeviceConfigurationTestData.get_valid_create_device_payload()

        response_one = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=payload_one,
        )

        ResponseValidator.validate_status_code(
            response_one,
            [
                DeviceConfigurationTestData.STATUS_OK,
                DeviceConfigurationTestData.STATUS_CREATED,
            ],
        )

        json_one = ResponseValidator.validate_json_response(response_one)

        assert json_one["success"] is True
        assert json_one["data"] is not None

        response_two = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=payload_two,
        )

        ResponseValidator.validate_status_code(
            response_two,
            [
                DeviceConfigurationTestData.STATUS_OK,
                DeviceConfigurationTestData.STATUS_CREATED,
            ],
        )

        json_two = ResponseValidator.validate_json_response(response_two)

        assert json_two["success"] is True
        assert json_two["data"] is not None
        assert json_two["data"] != json_one["data"]

    @pytest.mark.api
    @pytest.mark.post
    def test_create_device_with_duplicate_device_number_returns_error(
        self,
        settings_client,
    ):
        """
        Negative: Attempt to create two devices with the same zoneId + deviceNumber.
        DB constraint: TenantId + ZoneId + DeviceNumber must be unique.
        Expects a 400/409/500 error on the second request.
        """
        payload = DeviceConfigurationTestData.get_valid_create_device_payload()

        first_response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            first_response,
            [
                DeviceConfigurationTestData.STATUS_OK,
                DeviceConfigurationTestData.STATUS_CREATED,
            ],
        )

        # Reuse the same payload (same zoneId + deviceNumber) to trigger duplicate
        second_response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            second_response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR,
                409,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    def test_create_device_with_missing_model_id_returns_error(
        self,
        settings_client,
    ):
        """Negative: Omit modelId from payload — expects 400/422."""
        payload = DeviceConfigurationTestData.get_payload_missing_model_id()

        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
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
    @pytest.mark.post
    def test_create_device_with_null_model_id_returns_error(
        self,
        settings_client,
    ):
        """Negative: Set modelId to null — expects 400/422."""
        payload = DeviceConfigurationTestData.get_payload_with_null_model_id()

        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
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
    @pytest.mark.post
    def test_create_device_with_missing_controller_id_returns_error(
        self,
        settings_client,
    ):
        """Negative: Omit controllerId from payload — expects 400/422."""
        payload = DeviceConfigurationTestData.get_payload_missing_controller_id()

        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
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
    @pytest.mark.post
    def test_create_device_with_null_controller_id_returns_error(
        self,
        settings_client,
    ):
        """Negative: Set controllerId to null — expects 400/422."""
        payload = DeviceConfigurationTestData.get_payload_with_null_controller_id()

        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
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
    @pytest.mark.post
    def test_create_device_with_missing_device_number_returns_error(
        self,
        settings_client,
    ):
        """Negative: Omit deviceNumber from payload — expects 400/422."""
        payload = DeviceConfigurationTestData.get_payload_missing_device_number()

        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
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
    @pytest.mark.post
    def test_create_device_with_blank_device_number_returns_error(
        self,
        settings_client,
    ):
        """Negative: Set deviceNumber to empty string — expects 400/422."""
        payload = DeviceConfigurationTestData.get_payload_with_blank_device_number()

        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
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
    @pytest.mark.post
    def test_create_device_with_invalid_model_id_guid_returns_error(
        self,
        settings_client,
    ):
        """Negative: Use a valid GUID format but non-existent modelId — expects 400/404/500."""
        payload = DeviceConfigurationTestData.get_payload_with_invalid_model_id_guid()

        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
                DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    def test_create_device_with_invalid_controller_id_guid_returns_error(
        self,
        settings_client,
    ):
        """Negative: Use a valid GUID format but non-existent controllerId — expects 400/404/500."""
        payload = (
            DeviceConfigurationTestData.get_payload_with_invalid_controller_id_guid()
        )

        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
                DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    def test_create_device_with_malformed_guid_values_returns_error(
        self,
        settings_client,
    ):
        """Negative: Use non-GUID strings for modelId, controllerId, zoneId — expects 400/422."""
        payload = DeviceConfigurationTestData.get_payload_with_malformed_guids()

        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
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
    @pytest.mark.post
    def test_create_device_with_empty_payload_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send empty JSON object — expects 400/422."""
        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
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
    @pytest.mark.post
    def test_create_device_with_no_body_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send request with no body — expects 400/415/422."""
        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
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
    @pytest.mark.post
    @pytest.mark.security
    def test_create_device_without_auth_returns_401(self):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = DeviceConfigurationTestData.get_valid_create_device_payload()

        try:
            response = client.post(
                DeviceConfigurationTestData.ENDPOINT_DEVICES,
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
