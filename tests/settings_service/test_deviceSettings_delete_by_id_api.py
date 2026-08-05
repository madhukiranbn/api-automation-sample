"""
Test cases for Delete Device Configuration API.

DELETE /api/settings/devices/{id}

Safety rule:
    Never delete an existing QA record.

Each positive test:
    1. Fetches valid reference values from existing records.
    2. Creates a new automation-owned device using POST.
    3. Deletes only the newly created device ID.
"""

from copy import deepcopy
from datetime import datetime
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


def generate_unique_device_number() -> str:
    """Generate a unique automation-owned device number."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
    return f"AUTO_DELETE_{timestamp}_{uuid4().hex[:8]}"


def validate_successful_creation(response) -> str:
    """Validate POST response and return the created device ID."""
    ResponseValidator.validate_status_code(
        response,
        [
            DeviceConfigurationTestData.STATUS_OK,
            DeviceConfigurationTestData.STATUS_CREATED,
        ],
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data.get("success") is True, (
        f"Device setup failed. Response: {json_data}"
    )
    assert json_data.get("data"), (
        f"Created device ID is missing. Response: {json_data}"
    )

    return json_data["data"]


def validate_successful_deletion(response) -> dict:
    """Validate a successful DELETE response."""
    ResponseValidator.validate_status_code(
        response,
        DeviceConfigurationTestData.STATUS_OK,
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data.get("success") is True, (
        f"Expected success=True. Response: {json_data}"
    )
    assert json_data.get("data") is True, (
        f"Expected data=True. Response: {json_data}"
    )
    assert json_data.get("errorCode") is None, (
        f"Expected errorCode=None. Response: {json_data}"
    )

    return json_data


@pytest.fixture(scope="function")
def existing_device_information(settings_client) -> dict:
    """
    Fetch an existing device only to reuse valid reference values.

    The existing record is never updated or deleted.
    """
    list_response = settings_client.get(
        DeviceConfigurationTestData.ENDPOINT_DEVICES_LIST,
    )

    ResponseValidator.validate_status_code(
        list_response,
        DeviceConfigurationTestData.STATUS_OK,
    )

    list_json = ResponseValidator.validate_json_response(list_response)

    assert list_json.get("success") is True
    assert isinstance(list_json.get("data"), dict)

    devices = list_json["data"].get("devicePreferences")

    assert isinstance(devices, list), (
        "Expected devicePreferences to be a list."
    )

    if not devices:
        pytest.skip(
            "No existing device is available to obtain valid reference data."
        )

    existing_id = devices[0].get("id")

    assert existing_id, (
        f"Existing device record does not contain an ID: {devices[0]}"
    )

    info_response = settings_client.get(
        DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
        params=DeviceConfigurationTestData.get_device_information_params(
            existing_id,
        ),
    )

    ResponseValidator.validate_status_code(
        info_response,
        DeviceConfigurationTestData.STATUS_OK,
    )

    info_json = ResponseValidator.validate_json_response(info_response)

    assert info_json.get("success") is True
    assert isinstance(info_json.get("data"), dict)

    return info_json["data"]


@pytest.fixture(scope="function")
def valid_device_payload(existing_device_information) -> dict:
    """Build a valid insert payload using existing reference values."""
    source = existing_device_information

    return {
        "id": DeviceConfigurationTestData.NULL_GUID,
        "zoneId": source["zoneId"],
        "deviceType": source.get("deviceType") or "Scanner",
        "deviceNumber": generate_unique_device_number(),
        "modelId": source.get("modelId"),
        "controllerId": source.get("controllerId"),
        "controllerTermPort": (
            source.get("controllerTermPort") or "1"
        ),
        "arrowDirection": source.get("arrowDirection") or "R",
        "lightDirection": source.get("lightDirection") or "R",
        "useLaserPointer": bool(
            source.get("useLaserPointer", True)
        ),
        "lightTreeNumber": source.get("lightTreeNumber", 0),
        "beginAddress": source.get("beginAddress", 0),
        "displayPositions": source.get("displayPositions", 0),
        "displayCharacters": source.get("displayCharacters", 0),
        "pairKey": source.get("pairKey") or "automation-pair-key",
        "hostPCComPort": source.get("hostPCComPort") or "1",
        "baudRate": source.get("baudRate", 1),
        "parity": source.get("parity") or "None",
        "wordLength": source.get("wordLength", 8),
        "stopBit": source.get("stopBit", 1),
    }


@pytest.fixture(scope="function")
def created_device(
    settings_client,
    valid_device_payload,
) -> dict:
    """
    Create one automation-owned device.

    Returns:
        Dictionary containing the created ID and payload.

    Cleanup:
        Deletes the device only when the test did not already delete it.
    """
    payload = deepcopy(valid_device_payload)
    payload["deviceNumber"] = generate_unique_device_number()

    response = settings_client.post(
        DeviceConfigurationTestData.ENDPOINT_DEVICES,
        json=payload,
    )

    device_id = validate_successful_creation(response)

    record = {
        "id": device_id,
        "payload": payload,
        "deleted": False,
    }

    yield record

    if not record["deleted"]:
        try:
            endpoint = (
                DeviceConfigurationTestData.get_delete_device_endpoint(
                    device_id
                )
            )
            settings_client.delete(endpoint)
        except Exception:
            pass


@pytest.mark.endpoint("DELETE /api/settings/devices/{id}")
@pytest.mark.service("DeviceSettings")
class TestDeleteDeviceConfigurationAPI:
    """Tests for DELETE /api/settings/devices/{id}."""

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_device_configuration_returns_success(
        self,
        settings_client,
        created_device,
        performance_threshold_standard,
    ):
        """Delete the automation-created device successfully."""
        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            created_device["id"],
        )

        response = settings_client.delete(endpoint)

        json_data = validate_successful_deletion(response)
        created_device["deleted"] = True

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        assert (
            json_data.get("message")
            == "Device configuration deleted successfully."
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_device_configuration_response_structure(
        self,
        settings_client,
        created_device,
    ):
        """Validate the DELETE response structure."""
        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            created_device["id"],
        )

        response = settings_client.delete(endpoint)

        json_data = validate_successful_deletion(response)
        created_device["deleted"] = True

        for field in DeviceConfigurationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected response field '{field}' was not found. "
                f"Available fields: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_device_configuration_data_field_is_true(
        self,
        settings_client,
        created_device,
    ):
        """Validate data=True after successful deletion."""
        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            created_device["id"],
        )

        response = settings_client.delete(endpoint)

        json_data = validate_successful_deletion(response)
        created_device["deleted"] = True

        assert isinstance(json_data["data"], bool)
        assert json_data["data"] is True

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_device_configuration_is_no_longer_accessible(
        self,
        settings_client,
        created_device,
    ):
        """Verify the automation-created device is unavailable after deletion."""
        device_id = created_device["id"]

        delete_endpoint = (
            DeviceConfigurationTestData.get_delete_device_endpoint(
                device_id
            )
        )

        delete_response = settings_client.delete(delete_endpoint)

        validate_successful_deletion(delete_response)
        created_device["deleted"] = True

        get_response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=DeviceConfigurationTestData.get_device_information_params(
                device_id,
            ),
        )

        ResponseValidator.validate_status_code(
            get_response,
            [
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
            ],
        )

        get_json = ResponseValidator.validate_json_response(get_response)

        assert get_json.get("success") is False
        assert get_json.get("data") is None

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_same_device_twice_returns_error(
        self,
        settings_client,
        created_device,
    ):
        """Deleting the same automation-created device twice should fail."""
        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            created_device["id"],
        )

        first_response = settings_client.delete(endpoint)

        validate_successful_deletion(first_response)
        created_device["deleted"] = True

        second_response = settings_client.delete(endpoint)

        if (
            second_response.status_code
            == DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR
        ):
            pytest.fail(
                "Backend defect: deleting the same device twice returned "
                "HTTP 500. Expected a controlled 400, 404, or 409 response. "
                f"Response: {second_response.text}"
            )

        ResponseValidator.validate_status_code(
            second_response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
                DeviceConfigurationTestData.STATUS_CONFLICT,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_device_with_non_existing_id_returns_error(
        self,
        settings_client,
    ):
        """Deleting a valid but non-existing ID should return 400/404."""
        non_existing_id = str(uuid4())

        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            non_existing_id,
        )

        response = settings_client.delete(endpoint)

        if (
            response.status_code
            == DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR
        ):
            pytest.fail(
                "Backend defect: deleting a non-existing device returned "
                "HTTP 500. Expected 400 or 404. "
                f"Response: {response.text}"
            )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_device_with_invalid_id_format_returns_error(
        self,
        settings_client,
    ):
        """Deleting with a malformed ID should return 400/404/422."""
        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            "invalid-device-id",
        )

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
                DeviceConfigurationTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_device_with_null_guid_returns_error(
        self,
        settings_client,
    ):
        """Deleting the null GUID should return 400/404."""
        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            DeviceConfigurationTestData.NULL_GUID,
        )

        response = settings_client.delete(endpoint)

        if (
            response.status_code
            == DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR
        ):
            pytest.fail(
                "Backend defect: deleting the null GUID returned HTTP 500. "
                "Expected 400 or 404. "
                f"Response: {response.text}"
            )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_NOT_FOUND,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_device_without_auth_returns_401(
        self,
        settings_client,
        created_device,
    ):
        """
        Attempt unauthorized deletion of an automation-created device.

        The authorized fixture cleanup removes the record afterwards.
        """
        device_id = created_device["id"]

        unauthenticated_client = APIClient(
            base_url=config.base_url_settings_qa
        )
        unauthenticated_client.session.headers.pop(
            "Authorization",
            None,
        )

        endpoint = DeviceConfigurationTestData.get_delete_device_endpoint(
            device_id,
        )

        try:
            response = unauthenticated_client.delete(endpoint)

            ResponseValidator.validate_status_code(
                response,
                [
                    DeviceConfigurationTestData.STATUS_UNAUTHORIZED,
                    DeviceConfigurationTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            unauthenticated_client.close()

        # Confirm unauthorized request did not delete the record.
        get_response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=DeviceConfigurationTestData.get_device_information_params(
                device_id,
            ),
        )

        ResponseValidator.validate_status_code(
            get_response,
            DeviceConfigurationTestData.STATUS_OK,
        )