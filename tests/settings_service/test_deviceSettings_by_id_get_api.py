"""
Test cases for GET Device Information API.

Flow:
    1. GET /api/settings/devices
    2. Capture an existing device configuration ID
    3. GET /api/settings/devices/information?id={id}

This approach avoids:
    - POST setup dependency
    - Direct database dependency
    - Test-data creation failures
    - Cleanup requirements
"""

from uuid import UUID, uuid4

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


@pytest.fixture(scope="function")
def existing_device(settings_client) -> dict:
    """
    Fetch an existing device from GET /api/settings/devices.

    Returns:
        The first available device preference record.

    Skips:
        When the API contains no existing device records.
    """
    response = settings_client.get(
        DeviceConfigurationTestData.ENDPOINT_DEVICES_LIST,
    )

    ResponseValidator.validate_status_code(
        response,
        DeviceConfigurationTestData.STATUS_OK,
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data.get("success") is True, (
        f"Unable to fetch devices. Response: {json_data}"
    )

    data = json_data.get("data")

    assert isinstance(data, dict), (
        f"Expected data to be a dictionary, "
        f"got {type(data).__name__}"
    )

    device_preferences = data.get("devicePreferences")

    assert isinstance(device_preferences, list), (
        f"Expected devicePreferences to be a list, "
        f"got {type(device_preferences).__name__}"
    )

    if not device_preferences:
        pytest.skip(
            "No existing device records are available for "
            "GET device-information tests."
        )

    device = device_preferences[0]

    assert isinstance(device, dict), (
        f"Expected the device record to be a dictionary, "
        f"got {type(device).__name__}"
    )
    assert device.get("id"), (
        f"Existing device record does not contain an id: {device}"
    )

    return device


@pytest.fixture(scope="function")
def existing_device_id(existing_device) -> str:
    """Return the ID of an existing device configuration."""
    return existing_device["id"]


@pytest.mark.endpoint(
    "GET /api/settings/devices/information?id={id}"
)
@pytest.mark.service("DevicePreference")
class TestGetDeviceInformationAPI:
    """Tests for GET /api/settings/devices/information?id={id}."""

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _get_device_information(
        client: APIClient,
        device_id: str,
    ) -> dict:
        """Fetch and validate information for an existing device."""
        response = client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=(
                DeviceConfigurationTestData
                .get_device_information_params(device_id)
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert isinstance(json_data, dict), (
            f"Expected JSON response to be a dictionary, "
            f"got {type(json_data).__name__}"
        )
        assert json_data.get("success") is True, (
            f"Expected success=True. Response: {json_data}"
        )
        assert isinstance(json_data.get("data"), dict), (
            f"Expected data to be a dictionary. Response: {json_data}"
        )

        return json_data

    @staticmethod
    def _validate_guid(value: object, field_name: str) -> None:
        """Validate that a response field contains a valid GUID."""
        assert isinstance(value, str), (
            f"Expected {field_name} to be a string, "
            f"got {type(value).__name__}"
        )
        assert value.strip(), f"{field_name} should not be empty."

        try:
            UUID(value)
        except (ValueError, TypeError, AttributeError) as exc:
            pytest.fail(
                f"{field_name} is not a valid GUID: {value}. "
                f"Reason: {exc}"
            )

    # ------------------------------------------------------------------ #
    # Smoke test
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_device_information_returns_200(
        self,
        settings_client,
        existing_device_id,
        performance_threshold_standard,
    ):
        """Fetch device information using an existing device ID."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=(
                DeviceConfigurationTestData
                .get_device_information_params(existing_device_id)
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

        assert json_data.get("success") is True
        assert json_data.get("data") is not None
        assert json_data["data"].get("id") == existing_device_id
        assert json_data.get("message") is None
        assert json_data.get("errorCode") is None

    # ------------------------------------------------------------------ #
    # Response structure
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_device_information_response_structure(
        self,
        settings_client,
        existing_device_id,
    ):
        """Validate the complete response structure."""
        json_data = self._get_device_information(
            settings_client,
            existing_device_id,
        )

        for field in (
            DeviceConfigurationTestData
            .EXPECTED_DEVICE_INFO_TOP_LEVEL_FIELDS
        ):
            assert field in json_data, (
                f"Expected top-level field '{field}' was not found. "
                f"Available fields: {list(json_data.keys())}"
            )

        data = json_data["data"]

        for field in (
            DeviceConfigurationTestData
            .EXPECTED_DEVICE_INFO_DATA_FIELDS
        ):
            assert field in data, (
                f"Expected data field '{field}' was not found. "
                f"Available fields: {list(data.keys())}"
            )

        assert "zoneList" in data, (
            "Expected 'zoneList' field was not found in response data."
        )

    # ------------------------------------------------------------------ #
    # Data validation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_device_information_matches_devices_list_record(
        self,
        settings_client,
        existing_device,
    ):
        """
        Validate that the information response matches the record returned
        by GET /api/settings/devices.
        """
        device_id = existing_device["id"]

        json_data = self._get_device_information(
            settings_client,
            device_id,
        )

        data = json_data["data"]

        comparable_fields = [
            "id",
            "deviceId",
            "zoneId",
            "deviceType",
            "deviceNumber",
            "modelId",
            "modelName",
            "controllerId",
            "controllerName",
            "controllerTermPort",
            "arrowDirection",
            "lightDirection",
            "useLaserPointer",
            "lightTreeNumber",
            "beginAddress",
            "displayPositions",
            "displayCharacters",
            "isActive",
        ]

        for field in comparable_fields:
            assert data.get(field) == existing_device.get(field), (
                f"Field '{field}' does not match. "
                f"List response: {existing_device.get(field)!r}, "
                f"information response: {data.get(field)!r}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_device_information_id_is_valid_guid(
        self,
        settings_client,
        existing_device_id,
    ):
        """Validate that the returned device configuration ID is a GUID."""
        json_data = self._get_device_information(
            settings_client,
            existing_device_id,
        )

        returned_id = json_data["data"]["id"]

        self._validate_guid(
            returned_id,
            "id",
        )

        assert returned_id.lower() == existing_device_id.lower()

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_device_information_data_types(
        self,
        settings_client,
        existing_device_id,
    ):
        """Validate response field data types."""
        json_data = self._get_device_information(
            settings_client,
            existing_device_id,
        )

        data = json_data["data"]

        string_fields = [
            "id",
            "zoneId",
            "deviceType",
            "deviceNumber",
            "modelId",
            "modelName",
            "controllerId",
            "controllerName",
            "controllerTermPort",
            "arrowDirection",
            "lightDirection",
            "pairKey",
            "hostPCComPort",
            "parity",
            "createdDate",
            "createdBy",
        ]

        # Non-nullable integer fields
        required_integer_fields = [
            "deviceId",
            "lightTreeNumber",
            "beginAddress",
            "displayPositions",
            "displayCharacters",
        ]

        # STALE_CONTRACT_EXPECTATION fix: baudRate, wordLength, stopBit are
        # nullable integers — the QA API returns None for some device records.
        nullable_integer_fields = [
            "baudRate",
            "wordLength",
            "stopBit",
        ]

        boolean_fields = [
            "useLaserPointer",
            "isActive",
        ]

        list_fields = [
            "deviceModels",
            "deviceControllers",
            "zoneList",
        ]

        for field in string_fields:
            assert isinstance(data[field], str), (
                f"Expected '{field}' to be a string, "
                f"got {type(data[field]).__name__}"
            )

        for field in required_integer_fields:
            assert isinstance(data[field], int), (
                f"Expected '{field}' to be an integer, "
                f"got {type(data[field]).__name__}"
            )

        for field in nullable_integer_fields:
            assert data.get(field) is None or isinstance(data[field], int), (
                f"Expected '{field}' to be an integer or None, "
                f"got {type(data.get(field)).__name__}"
            )

        for field in boolean_fields:
            assert isinstance(data[field], bool), (
                f"Expected '{field}' to be boolean, "
                f"got {type(data[field]).__name__}"
            )

        for field in list_fields:
            assert isinstance(data[field], list), (
                f"Expected '{field}' to be a list, "
                f"got {type(data[field]).__name__}"
            )

        # Nullable fields
        assert data.get("modifiedDate") is None or isinstance(
            data["modifiedDate"],
            str,
        )
        assert data.get("modifiedBy") is None or isinstance(
            data["modifiedBy"],
            str,
        )

    # ------------------------------------------------------------------ #
    # Device models
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_device_information_includes_device_models_list(
        self,
        settings_client,
        existing_device_id,
    ):
        """Validate the available device models list."""
        json_data = self._get_device_information(
            settings_client,
            existing_device_id,
        )

        device_models = json_data["data"]["deviceModels"]

        assert isinstance(device_models, list)
        assert device_models, (
            "Expected deviceModels to contain at least one record."
        )

        for index, model in enumerate(device_models):
            assert isinstance(model, dict), (
                f"Model at index {index} should be a dictionary."
            )
            assert "id" in model
            assert "modelName" in model

            self._validate_guid(
                model["id"],
                f"deviceModels[{index}].id",
            )

            assert isinstance(model["modelName"], str), (
                f"deviceModels[{index}].modelName should be a string."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_selected_model_exists_in_device_models_list(
        self,
        settings_client,
        existing_device_id,
    ):
        """The selected modelId should exist in deviceModels."""
        json_data = self._get_device_information(
            settings_client,
            existing_device_id,
        )

        data = json_data["data"]
        selected_model_id = data["modelId"].lower()

        available_model_ids = {
            model["id"].lower()
            for model in data["deviceModels"]
        }

        assert selected_model_id in available_model_ids, (
            f"Selected modelId '{data['modelId']}' was not found "
            f"in deviceModels."
        )

    # ------------------------------------------------------------------ #
    # Device controllers
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_device_information_includes_device_controllers_list(
        self,
        settings_client,
        existing_device_id,
    ):
        """Validate the available device controllers list."""
        json_data = self._get_device_information(
            settings_client,
            existing_device_id,
        )

        controllers = json_data["data"]["deviceControllers"]

        assert isinstance(controllers, list)
        assert controllers, (
            "Expected deviceControllers to contain at least one record."
        )

        for index, controller in enumerate(controllers):
            assert isinstance(controller, dict), (
                f"Controller at index {index} should be a dictionary."
            )
            assert "id" in controller
            assert "controllerName" in controller

            self._validate_guid(
                controller["id"],
                f"deviceControllers[{index}].id",
            )

            assert isinstance(controller["controllerName"], str), (
                f"deviceControllers[{index}].controllerName "
                f"should be a string."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_selected_controller_exists_in_controller_list(
        self,
        settings_client,
        existing_device_id,
    ):
        """The selected controllerId should exist in deviceControllers."""
        json_data = self._get_device_information(
            settings_client,
            existing_device_id,
        )

        data = json_data["data"]
        selected_controller_id = data["controllerId"].lower()

        available_controller_ids = {
            controller["id"].lower()
            for controller in data["deviceControllers"]
        }

        assert selected_controller_id in available_controller_ids, (
            f"Selected controllerId '{data['controllerId']}' was not "
            f"found in deviceControllers."
        )

    # ------------------------------------------------------------------ #
    # Zone list
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_device_information_includes_zone_list(
        self,
        settings_client,
        existing_device_id,
    ):
        """Validate the available zone list."""
        json_data = self._get_device_information(
            settings_client,
            existing_device_id,
        )

        zone_list = json_data["data"]["zoneList"]

        assert isinstance(zone_list, list)
        assert zone_list, (
            "Expected zoneList to contain at least one record."
        )

        for index, zone in enumerate(zone_list):
            assert isinstance(zone, dict), (
                f"Zone at index {index} should be a dictionary."
            )
            assert "id" in zone
            assert "zone" in zone

            self._validate_guid(
                zone["id"],
                f"zoneList[{index}].id",
            )

            assert isinstance(zone["zone"], str), (
                f"zoneList[{index}].zone should be a string."
            )

    # ------------------------------------------------------------------ #
    # Negative tests
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_device_information_with_non_existing_id_returns_404(
        self,
        settings_client,
    ):
        """A valid but non-existing ID should return HTTP 404."""
        non_existing_id = str(uuid4())

        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=(
                DeviceConfigurationTestData
                .get_device_information_params(non_existing_id)
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data.get("success") is False
        assert json_data.get("data") is None
        assert json_data.get("message")

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_device_information_with_invalid_id_format_returns_error(
        self,
        settings_client,
    ):
        """A malformed ID should return HTTP 400 or 422."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=(
                DeviceConfigurationTestData
                .get_device_information_params("invalid-device-id")
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_device_information_with_null_guid_returns_404(
        self,
        settings_client,
    ):
        """The null GUID should return HTTP 404."""
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=(
                DeviceConfigurationTestData
                .get_device_information_params(
                    DeviceConfigurationTestData.NULL_GUID
                )
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_NOT_FOUND,
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_device_information_without_id_param_returns_404(
        self,
        settings_client,
    ):
        """
        Calling the endpoint without id currently resolves to the null GUID
        and returns HTTP 404.
        """
        response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
        )

        ResponseValidator.validate_status_code(
            response,
            DeviceConfigurationTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data.get("success") is False
        assert json_data.get("data") is None
        assert json_data.get("message")

    # ------------------------------------------------------------------ #
    # Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_device_information_without_auth_returns_401(
        self,
        existing_device_id,
    ):
        """Request without authorization should return 401 or 403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
                params=(
                    DeviceConfigurationTestData
                    .get_device_information_params(existing_device_id)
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