"""
Test suite for POST /api/settings/params/{paramName} API.

Tests cover:
- Positive scenarios: successful parameter creation
- Negative scenarios: duplicate names and invalid payloads
- Security scenarios: missing authentication
"""

from datetime import datetime
from uuid import UUID

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_param_test_data import (
    BulkProParamTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client():
    """Provide an authenticated Settings Service API client."""

    client = APIClient(
        base_url=config.base_url_settings_qa,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )

    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def created_param_ids(settings_client):
    """Track and delete parameters created during a test.

    Stores the ``id`` returned in ``data.id`` from the POST response
    and issues a DELETE by ID on teardown — mirroring the workstation
    pattern exactly.
    """

    param_ids = []

    yield param_ids

    for param_id in param_ids:
        try:
            endpoint = BulkProParamTestData.get_delete_param_endpoint(
                param_id,
            )
            settings_client.delete(endpoint)
        except Exception:
            continue


@pytest.mark.api
@pytest.mark.post
@pytest.mark.regression
@pytest.mark.service("BulkPro")
@pytest.mark.endpoint(
    "POST /api/settings/params/{paramName}",
)
class TestPostBulkProParamAPI:
    """Test cases for POST /api/settings/params/{paramName}."""

    @staticmethod
    def _create_param(
        settings_client,
        param_name,
        payload,
    ):
        """Create a BulkPro parameter and return its response."""

        endpoint = BulkProParamTestData.get_param_endpoint(
            param_name,
        )

        return settings_client.post(
            endpoint,
            json=payload,
        )

    @staticmethod
    def _create_valid_param(settings_client):
        """Create a parameter using dynamically generated valid data."""

        param_name, payload = (
            BulkProParamTestData.get_valid_post_data()
        )

        response = TestPostBulkProParamAPI._create_param(
            settings_client,
            param_name,
            payload,
        )

        return response, param_name, payload

    @staticmethod
    def _validate_created_response(response):
        """Validate and return a successful parameter response."""

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_CREATED,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is True
        assert "data" in json_data
        assert isinstance(json_data["data"], dict)

        return json_data

    @staticmethod
    def _track_created_param(
        json_data,
        created_param_ids,
    ):
        """Add the created parameter ID to the cleanup list.

        Extracts ``data.id`` from the POST response — the same pattern
        used by the workstation reference implementation.
        """

        param_id = json_data["data"].get("id")

        assert param_id, (
            "The parameter creation response did not contain an ID."
        )

        created_param_ids.append(param_id)

        return param_id

    @staticmethod
    def _validate_top_level_fields(json_data):
        """Validate the expected top-level response fields."""

        expected_fields = set(
            BulkProParamTestData.EXPECTED_TOP_LEVEL_FIELDS,
        )
        actual_fields = set(json_data.keys())

        assert expected_fields <= actual_fields, (
            "The parameter creation response is missing fields. "
            f"Expected {expected_fields}, received {actual_fields}."
        )

    @staticmethod
    def _validate_param_fields(param_data):
        """Validate the expected fields in the created parameter."""

        expected_fields = set(
            BulkProParamTestData.EXPECTED_PARAM_FIELDS,
        )
        actual_fields = set(param_data.keys())

        assert expected_fields <= actual_fields, (
            "The created parameter data is missing fields. "
            f"Expected {expected_fields}, received {actual_fields}."
        )

    @staticmethod
    def _validate_param_field_types(param_data):
        """Validate the created parameter field data types."""

        for field_name, expected_type in (
            BulkProParamTestData.EXPECTED_PARAM_TYPES.items()
        ):
            assert field_name in param_data, (
                f"Missing expected field: {field_name}."
            )
            assert isinstance(
                param_data[field_name],
                expected_type,
            ), (
                f"Unexpected type for {field_name}. "
                f"Expected {expected_type}, "
                f"received {type(param_data[field_name])}."
            )

    @staticmethod
    def _validate_duplicate_response(response):
        """Validate and return a duplicate parameter response."""

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_CONFLICT,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is False
        assert (
            json_data["errorCode"]
            == BulkProParamTestData.ERROR_CODE_PARAM_ALREADY_EXISTS
        )

        return json_data

    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_param_returns_success(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate parameter creation returns 201 and success=true."""

        response, _, _ = self._create_valid_param(
            settings_client,
        )

        json_data = self._validate_created_response(response)

        self._track_created_param(
            json_data,
            created_param_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_param_response_structure(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate the parameter creation response structure."""

        response, _, _ = self._create_valid_param(
            settings_client,
        )

        json_data = self._validate_created_response(response)
        self._validate_top_level_fields(json_data)

        self._track_created_param(
            json_data,
            created_param_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_param_message_is_null(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate message is null after successful creation."""

        response, _, _ = self._create_valid_param(
            settings_client,
        )

        json_data = self._validate_created_response(response)
        assert json_data["message"] is None

        self._track_created_param(
            json_data,
            created_param_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_param_error_code_is_null(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate errorCode is null after successful creation."""

        response, _, _ = self._create_valid_param(
            settings_client,
        )

        json_data = self._validate_created_response(response)
        assert json_data["errorCode"] is None

        self._track_created_param(
            json_data,
            created_param_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_param_data_contains_all_fields(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate created parameter data contains expected fields."""

        response, _, _ = self._create_valid_param(
            settings_client,
        )

        json_data = self._validate_created_response(response)
        self._validate_param_fields(json_data["data"])

        self._track_created_param(
            json_data,
            created_param_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_param_data_contains_expected_types(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate created parameter fields have expected types."""

        response, _, _ = self._create_valid_param(
            settings_client,
        )

        json_data = self._validate_created_response(response)
        self._validate_param_field_types(json_data["data"])

        self._track_created_param(
            json_data,
            created_param_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_param_data_reflects_request(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate created parameter data reflects the request."""

        response, param_name, payload = self._create_valid_param(
            settings_client,
        )

        json_data = self._validate_created_response(response)
        param_data = json_data["data"]

        assert param_data["paramName"] == param_name
        assert param_data["paramValue"] == payload["paramValue"]
        assert (
            param_data["paramDescription"]
            == payload["paramDescription"]
        )

        self._track_created_param(
            json_data,
            created_param_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_param_returns_valid_uuid_id(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate the POST response ID is a valid UUID."""

        response, _, _ = self._create_valid_param(
            settings_client,
        )

        json_data = self._validate_created_response(response)

        param_id = self._track_created_param(
            json_data,
            created_param_ids,
        )

        assert isinstance(param_id, str)
        assert param_id.strip()

        parsed_uuid = UUID(param_id)
        assert str(parsed_uuid) == param_id.lower()

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_param_returns_bulkpro_app_name(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate the created parameter belongs to BulkPro."""

        response, _, _ = self._create_valid_param(
            settings_client,
        )

        json_data = self._validate_created_response(response)

        assert (
            json_data["data"]["appName"]
            == BulkProParamTestData.VALID_APP_NAME
        )

        self._track_created_param(
            json_data,
            created_param_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_param_returns_bulkpro_module_id(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate the created parameter has the BulkPro module ID."""

        response, _, _ = self._create_valid_param(
            settings_client,
        )

        json_data = self._validate_created_response(response)

        assert (
            json_data["data"]["moduleId"]
            == BulkProParamTestData.BULKPRO_MODULE_ID
        )

        self._track_created_param(
            json_data,
            created_param_ids,
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_param_returns_valid_modified_at(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate modifiedAt contains a valid ISO-8601 timestamp."""

        response, _, _ = self._create_valid_param(
            settings_client,
        )

        json_data = self._validate_created_response(response)
        modified_at = json_data["data"]["modifiedAt"]

        assert isinstance(modified_at, str)
        assert modified_at.strip()

        parsed_datetime = datetime.fromisoformat(
            modified_at.replace("Z", "+00:00"),
        )
        assert parsed_datetime.tzinfo is not None

        self._track_created_param(
            json_data,
            created_param_ids,
        )

    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_param_returns_conflict_for_duplicate_name(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate duplicate parameter creation returns 409."""

        param_name, payload = (
            BulkProParamTestData.get_valid_post_data()
        )

        first_response = self._create_param(
            settings_client,
            param_name,
            payload,
        )
        first_json_data = self._validate_created_response(
            first_response,
        )

        self._track_created_param(
            first_json_data,
            created_param_ids,
        )

        duplicate_response = self._create_param(
            settings_client,
            param_name,
            payload,
        )
        self._validate_duplicate_response(duplicate_response)

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_param_accepts_empty_param_value(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate POST accepts an empty paramValue."""

        param_name = (
            BulkProParamTestData.generate_unique_param_name()
        )
        payload = (
            BulkProParamTestData
            .get_create_payload_empty_param_value()
        )

        response = self._create_param(
            settings_client,
            param_name,
            payload,
        )
        json_data = self._validate_created_response(response)

        assert json_data["data"]["paramName"] == param_name
        assert json_data["data"]["paramValue"] == ""
        assert (
            json_data["data"]["paramDescription"]
            == payload["paramDescription"]
        )

        self._track_created_param(
            json_data,
            created_param_ids,
        )

    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_param_null_param_description_returns_400(
        self,
        settings_client,
    ):
        """
        STALE_CONTRACT_EXPECTATION fix: paramDescription is a required field.
        Sending null paramDescription returns HTTP 400 VALIDATION_ERROR.
        The original test name 'accepts_null_param_value' was misleading —
        it was actually sending null paramDescription (not paramValue).
        """

        param_name = (
            BulkProParamTestData.generate_unique_param_name()
        )
        payload = (
            BulkProParamTestData
            .get_create_payload_null_param_value()
        )

        response = self._create_param(
            settings_client,
            param_name,
            payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False

    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_param_accepts_missing_param_value(
        self,
        settings_client,
        created_param_ids,
    ):
        """Validate POST accepts a payload without paramValue."""

        param_name = (
            BulkProParamTestData.generate_unique_param_name()
        )
        payload = (
            BulkProParamTestData
            .get_create_payload_missing_param_value()
        )

        response = self._create_param(
            settings_client,
            param_name,
            payload,
        )
        json_data = self._validate_created_response(response)

        assert json_data["data"]["paramName"] == param_name
        assert json_data["data"]["paramValue"] == ""
        assert (
            json_data["data"]["paramDescription"]
            == payload["paramDescription"]
        )

        self._track_created_param(
            json_data,
            created_param_ids,
        )

    @pytest.mark.security
    @pytest.mark.negative
    def test_post_param_without_authentication(self):
        """Validate POST without authentication is rejected."""

        unauthenticated_client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        try:
            param_name, payload = (
                BulkProParamTestData.get_valid_post_data()
            )

            response = self._create_param(
                unauthenticated_client,
                param_name,
                payload,
            )

            assert (
                response.status_code
                in BulkProParamTestData
                .EXPECTED_UNAUTHORIZED_STATUS_CODES
            ), (
                "Unexpected status code for unauthenticated request. "
                f"Expected one of "
                f"{BulkProParamTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES}, "
                f"received {response.status_code}."
            )
        finally:
            unauthenticated_client.close()
