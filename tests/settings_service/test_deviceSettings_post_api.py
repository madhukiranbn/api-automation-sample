"""
Test cases for Device Settings API.

POST /api/settings/devices

The endpoint performs an upsert operation:

    id = NULL_GUID       -> insert a new device configuration
    id = existing GUID   -> update an existing device configuration

Valid reference values are obtained through public Settings Service APIs:

    GET /api/settings/devices
    GET /api/settings/devices/information?id={id}

No direct database access is required.
"""

from copy import deepcopy
from datetime import datetime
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


def generate_unique_device_number() -> str:
    """Generate a unique device number for every test execution."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
    return f"AUTO_{timestamp}_{uuid4().hex[:8]}"


def validate_guid(value: object, field_name: str) -> None:
    """Validate that a response value is a non-empty GUID string."""
    assert isinstance(value, str), (
        f"Expected {field_name} to be a string, "
        f"got {type(value).__name__}"
    )
    assert value.strip(), f"{field_name} should not be empty."

    try:
        UUID(value)
    except (ValueError, TypeError, AttributeError) as exc:
        pytest.fail(
            f"{field_name} is not a valid GUID: {value}. Reason: {exc}"
        )


def validate_successful_upsert(response) -> dict:
    """Validate a successful POST device response."""
    ResponseValidator.validate_status_code(
        response,
        [
            DeviceConfigurationTestData.STATUS_OK,
            DeviceConfigurationTestData.STATUS_CREATED,
        ],
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data.get("success") is True, (
        f"Expected success=True. Response: {json_data}"
    )
    assert json_data.get("data"), (
        f"Expected the created device ID in data. Response: {json_data}"
    )

    validate_guid(
        json_data["data"],
        "response.data",
    )

    return json_data


@pytest.fixture(scope="function")
def existing_device_information(settings_client) -> dict:
    """
    Fetch an existing device and its complete information.

    Flow:
        GET /api/settings/devices
        GET /api/settings/devices/information?id={existing_id}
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
            "No existing device configuration is available to obtain "
            "valid zone, model and controller references."
        )

    existing_id = devices[0].get("id")

    assert existing_id, (
        f"Existing device record does not contain an id: {devices[0]}"
    )

    info_response = settings_client.get(
        DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
        params=(
            DeviceConfigurationTestData
            .get_device_information_params(existing_id)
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
    """
    Build a valid insert payload using existing API reference values.

    The payload uses NULL_GUID so the API inserts a new record.
    """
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
def created_device_ids(settings_client):
    """Track created device IDs and perform best-effort cleanup."""
    ids: list[str] = []

    yield ids

    for device_id in ids:
        try:
            settings_client.delete(
                DeviceConfigurationTestData.get_delete_device_endpoint(
                    device_id
                ),
            )
        except Exception:
            # Cleanup failure should not hide the actual test result.
            pass


@pytest.mark.endpoint("POST /api/settings/devices")
@pytest.mark.service("DeviceSettings")
class TestCreateDeviceConfigurationAPI:
    """Tests for POST /api/settings/devices."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_device_configuration_returns_success(
        self,
        settings_client,
        valid_device_payload,
        created_device_ids,
        performance_threshold_standard,
    ):
        """Insert a new device configuration successfully."""
        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=valid_device_payload,
        )

        json_data = validate_successful_upsert(response)
        created_device_ids.append(json_data["data"])

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        assert json_data.get("message"), (
            "Expected a success message in the response."
        )
        assert json_data.get("errorCode") is None, (
            f"Expected errorCode=None, got {json_data.get('errorCode')}"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_device_configuration_response_structure(
        self,
        settings_client,
        valid_device_payload,
        created_device_ids,
    ):
        """Validate the POST response envelope."""
        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=valid_device_payload,
        )

        json_data = validate_successful_upsert(response)
        created_device_ids.append(json_data["data"])

        for field in DeviceConfigurationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected response field '{field}' was not found. "
                f"Available fields: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_device_configuration_returns_valid_device_id(
        self,
        settings_client,
        valid_device_payload,
        created_device_ids,
    ):
        """Validate that POST returns a non-null device GUID."""
        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=valid_device_payload,
        )

        json_data = validate_successful_upsert(response)
        device_id = json_data["data"]

        created_device_ids.append(device_id)

        assert (
            device_id.lower()
            != DeviceConfigurationTestData.NULL_GUID.lower()
        ), "Created device ID should not be the null GUID."

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_created_device_is_retrievable_using_information_api(
        self,
        settings_client,
        valid_device_payload,
        created_device_ids,
    ):
        """Create a device and verify it through GET information."""
        post_response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=valid_device_payload,
        )

        post_json = validate_successful_upsert(post_response)
        created_device_id = post_json["data"]
        created_device_ids.append(created_device_id)

        get_response = settings_client.get(
            DeviceConfigurationTestData.ENDPOINT_DEVICE_INFORMATION,
            params=(
                DeviceConfigurationTestData
                .get_device_information_params(created_device_id)
            ),
        )

        ResponseValidator.validate_status_code(
            get_response,
            DeviceConfigurationTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(get_response)
        data = get_json["data"]

        assert get_json.get("success") is True
        assert data["id"].lower() == created_device_id.lower()
        assert (
            data["deviceNumber"]
            == valid_device_payload["deviceNumber"]
        )
        assert (
            data["zoneId"].lower()
            == valid_device_payload["zoneId"].lower()
        )
        assert (
            data["modelId"].lower()
            == valid_device_payload["modelId"].lower()
        )
        assert (
            data["controllerId"].lower()
            == valid_device_payload["controllerId"].lower()
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.performance
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_device_configuration_response_time(
        self,
        settings_client,
        valid_device_payload,
        created_device_ids,
        performance_threshold_standard,
    ):
        """Validate POST response time."""
        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=valid_device_payload,
        )

        json_data = validate_successful_upsert(response)
        created_device_ids.append(json_data["data"])

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_multiple_devices_with_unique_numbers_returns_success(
        self,
        settings_client,
        valid_device_payload,
        created_device_ids,
    ):
        """Create two devices with unique device numbers."""
        payload_one = deepcopy(valid_device_payload)
        payload_two = deepcopy(valid_device_payload)

        payload_one["deviceNumber"] = generate_unique_device_number()
        payload_two["deviceNumber"] = generate_unique_device_number()

        assert (
            payload_one["deviceNumber"]
            != payload_two["deviceNumber"]
        )

        response_one = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=payload_one,
        )
        json_one = validate_successful_upsert(response_one)
        created_device_ids.append(json_one["data"])

        response_two = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=payload_two,
        )
        json_two = validate_successful_upsert(response_two)
        created_device_ids.append(json_two["data"])

        assert json_one["data"] != json_two["data"]

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT: Creating a duplicate device (same zoneId + "
            "deviceNumber) returns HTTP 500 instead of a controlled client "
            "error (400/409/422). Backend must handle the unique constraint "
            "violation gracefully."
        ),
    )
    def test_create_device_with_duplicate_device_number_returns_error(
        self,
        settings_client,
        valid_device_payload,
        created_device_ids,
    ):
        """Duplicate zoneId and deviceNumber should return a controlled client error."""
        first_response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=valid_device_payload,
        )

        first_json = validate_successful_upsert(first_response)
        created_device_ids.append(first_json["data"])

        duplicate_payload = deepcopy(valid_device_payload)
        duplicate_payload["id"] = DeviceConfigurationTestData.NULL_GUID

        second_response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=duplicate_payload,
        )

        if (
            second_response.status_code
            == DeviceConfigurationTestData.STATUS_INTERNAL_SERVER_ERROR
        ):
            pytest.fail(
                "Backend defect: creating a duplicate device returned HTTP 500. "
                "Expected a controlled client error such as 400, 409, or 422. "
                f"Response: {second_response.text}"
            )

        ResponseValidator.validate_status_code(
            second_response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_CONFLICT,
                DeviceConfigurationTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

        json_data = ResponseValidator.validate_json_response(second_response)

        assert json_data.get("success") is False
        assert json_data.get("data") is None
        assert json_data.get("message"), (
            "Duplicate-device response should contain an error message."
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_device_with_null_model_id_follows_schema(
        self,
        settings_client,
        valid_device_payload,
        created_device_ids,
    ):
        """modelId is nullable according to the API schema."""
        payload = deepcopy(valid_device_payload)
        payload["modelId"] = None
        payload["deviceNumber"] = generate_unique_device_number()

        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=payload,
        )

        json_data = validate_successful_upsert(response)
        created_device_ids.append(json_data["data"])

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_device_with_null_controller_id_follows_schema(
        self,
        settings_client,
        valid_device_payload,
        created_device_ids,
    ):
        """controllerId is nullable according to the API schema."""
        payload = deepcopy(valid_device_payload)
        payload["controllerId"] = None
        payload["deviceNumber"] = generate_unique_device_number()

        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=payload,
        )

        json_data = validate_successful_upsert(response)
        created_device_ids.append(json_data["data"])

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_device_with_malformed_guid_returns_error(
        self,
        settings_client,
        valid_device_payload,
    ):
        """Malformed GUID values should return a validation error."""
        payload = deepcopy(valid_device_payload)
        payload["zoneId"] = "not-a-valid-guid"

        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_device_with_empty_payload_returns_error(
        self,
        settings_client,
    ):
        """An empty payload should return a client error."""
        response = settings_client.post(
            DeviceConfigurationTestData.ENDPOINT_DEVICES,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                DeviceConfigurationTestData.STATUS_BAD_REQUEST,
                DeviceConfigurationTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_device_with_no_body_returns_error(
        self,
        settings_client,
    ):
        """A request without a body should return a client error."""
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
    @pytest.mark.negative
    def test_create_device_without_auth_returns_401(
        self,
        valid_device_payload,
    ):
        """A request without authorization should return 401 or 403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.post(
                DeviceConfigurationTestData.ENDPOINT_DEVICES,
                json=valid_device_payload,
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