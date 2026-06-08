"""
Test cases for Get Device Information API.
GET /api/settings/devices/information?id={deviceId}

The device ID is obtained by first creating a device via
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
    This ID is used as the query param for GET /api/settings/devices/information.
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


class TestGetDeviceInformationAPI:
    """Tests for GET /api/settings/devices/information?id={deviceId}."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    def test_get_device_information_returns_200(
        self,
        settings_client,
        created_device_id,
        performance_threshold_standard,
    ):
        """Positive: Get device information using a valid device ID created via POST."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=DeviceConfigurationTestData.get_device_information_params(
                created_device_id,
            ),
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
        assert json_data["data"]["id"] == created_device_id
        assert json_data["message"] is None
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.get
    def test_get_device_information_response_structure(
        self,
        settings_client,
        created_device_id,
    ):
        """Positive: Validate top-level response structure fields."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=DeviceConfigurationTestData.get_device_information_params(
                created_device_id,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in DeviceConfigurationTestData.EXPECTED_DEVICE_INFO_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in DeviceConfigurationTestData.EXPECTED_DEVICE_INFO_DATA_FIELDS:
            assert field in json_data["data"], (
                f"Expected field '{field}' not found in response data"
            )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_device_information_data_fields_match_created_device(
        self,
        settings_client,
        created_device_id,
    ):
        """Positive: Validate that returned device ID matches the created device ID."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=DeviceConfigurationTestData.get_device_information_params(
                created_device_id,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        data = json_data["data"]

        assert data["id"] == created_device_id
        assert data["isActive"] is True
        assert isinstance(data["deviceId"], int)
        assert data["deviceId"] > 0

    @pytest.mark.api
    @pytest.mark.get
    def test_get_device_information_includes_device_models_list(
        self,
        settings_client,
        created_device_id,
    ):
        """Positive: Validate that deviceModels list is returned and non-empty."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=DeviceConfigurationTestData.get_device_information_params(
                created_device_id,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        device_models = json_data["data"]["deviceModels"]

        assert isinstance(device_models, list)
        assert len(device_models) > 0

        for model in device_models:
            assert "id" in model
            assert "modelName" in model
            assert isinstance(model["id"], str)
            assert isinstance(model["modelName"], str)

    @pytest.mark.api
    @pytest.mark.get
    def test_get_device_information_includes_device_controllers_list(
        self,
        settings_client,
        created_device_id,
    ):
        """Positive: Validate that deviceControllers list is returned and non-empty."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=DeviceConfigurationTestData.get_device_information_params(
                created_device_id,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        device_controllers = json_data["data"]["deviceControllers"]

        assert isinstance(device_controllers, list)
        assert len(device_controllers) > 0

        for controller in device_controllers:
            assert "id" in controller
            assert "controllerName" in controller
            assert isinstance(controller["id"], str)
            assert isinstance(controller["controllerName"], str)

    @pytest.mark.api
    @pytest.mark.get
    def test_get_device_information_data_types(
        self,
        settings_client,
        created_device_id,
    ):
        """Positive: Validate data types of key fields in the response."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=DeviceConfigurationTestData.get_device_information_params(
                created_device_id,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        data = json_data["data"]

        assert isinstance(data["id"], str)
        assert isinstance(data["deviceId"], int)
        assert isinstance(data["zoneId"], str)
        assert isinstance(data["deviceType"], str)
        assert isinstance(data["deviceNumber"], str)
        assert isinstance(data["modelId"], str)
        assert isinstance(data["modelName"], str)
        assert isinstance(data["controllerId"], str)
        assert isinstance(data["controllerName"], str)
        assert isinstance(data["useLaserPointer"], bool)
        assert isinstance(data["lightTreeNumber"], int)
        assert isinstance(data["beginAddress"], int)
        assert isinstance(data["displayPositions"], int)
        assert isinstance(data["displayCharacters"], int)
        assert isinstance(data["baudRate"], int)
        assert isinstance(data["wordLength"], int)
        assert isinstance(data["stopBit"], int)
        assert isinstance(data["isActive"], bool)
        assert isinstance(data["createdDate"], str)
        assert isinstance(data["deviceModels"], list)
        assert isinstance(data["deviceControllers"], list)

    @pytest.mark.api
    @pytest.mark.get
    def test_get_device_information_with_non_existing_id_returns_404_or_400(
        self,
        settings_client,
    ):
        """Negative: Use a valid GUID format but non-existent device ID — expects 404/400."""
        non_existing_id = str(uuid4())

        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=DeviceConfigurationTestData.get_device_information_params(
                non_existing_id,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_device_information_with_invalid_id_format_returns_400(
        self,
        settings_client,
    ):
        """Negative: Use a malformed (non-GUID) device ID — expects 400/404."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=DeviceConfigurationTestData.get_device_information_params(
                "invalid-device-id",
            ),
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
    @pytest.mark.get
    def test_get_device_information_with_null_guid_returns_400_or_404(
        self,
        settings_client,
    ):
        """Negative: Use NULL_GUID as device ID — expects 400/404."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=DeviceConfigurationTestData.get_device_information_params(
                DeviceConfigurationTestData.NULL_GUID,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_device_information_without_id_param_returns_400(
        self,
        settings_client,
    ):
        """Negative: Call endpoint without the required id query param — expects 400/422."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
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
    @pytest.mark.get
    @pytest.mark.security
    def test_get_device_information_without_auth_returns_401(
        self,
        created_device_id,
    ):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
                params=DeviceConfigurationTestData.get_device_information_params(
                    created_device_id,
                ),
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
