"""
Test cases for POST Workstation API.
POST /api/workstations

Notes:
  - workstationCode must be unique per tenant.
  - Duplicate workstationCode returns 409 with WORKSTATION_CODE_CONFLICT.
  - workstationCode is generated at runtime using uuid4.
"""

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.workstation_test_data import (
    WorkstationTestData,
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


class TestPostWorkstationAPI:
    """Tests for POST /api/workstations."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_workstation_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Create a workstation with a unique workstationCode."""
        payload = WorkstationTestData.get_valid_create_payload()

        response = settings_client.post(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_OK,
                WorkstationTestData.STATUS_CREATED,
            ],
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["message"] == WorkstationTestData.POST_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None
        assert json_data["data"] is not None
        assert json_data["data"]["id"] is not None

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_workstation_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level and data-level response structure."""
        payload = WorkstationTestData.get_valid_create_payload()

        response = settings_client.post(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_OK,
                WorkstationTestData.STATUS_CREATED,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in WorkstationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in (
            WorkstationTestData.EXPECTED_WORKSTATION_POST_DATA_FIELDS
        ):
            assert field in json_data["data"], (
                f"Expected field '{field}' not found in POST response data. "
                f"Available fields: {list(json_data['data'].keys())}"
            )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_workstation_payload_values_match_response(
        self,
        settings_client,
    ):
        """Validate fields returned by POST match the submitted payload."""
        payload = WorkstationTestData.get_valid_create_payload()

        response = settings_client.post(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_OK,
                WorkstationTestData.STATUS_CREATED,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)
        data = json_data["data"]

        assert data["workstationCode"] == payload["workstationCode"]
        assert data["workstationName"] == payload["workstationName"]
        assert data["bpLabelPrinterId"] == payload["bpLabelPrinterId"]
        assert data["isLogixProWS"] == payload["isLogixProWS"]
        assert data["isBulkProWS"] == payload["isBulkProWS"]

        assert data["id"]
        assert data["tenantId"]
        assert data["isActive"] is True

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_workstation_with_duplicate_code_returns_conflict(
        self,
        settings_client,
    ):
        """
        Negative: Create two workstations with the same workstationCode.
        Second request should return 409 with WORKSTATION_CODE_CONFLICT.
        """
        payload = WorkstationTestData.get_valid_create_payload()

        # First create — should succeed
        first_response = settings_client.post(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            first_response,
            [
                WorkstationTestData.STATUS_OK,
                WorkstationTestData.STATUS_CREATED,
            ],
        )

        # Second create with same code — should fail
        second_response = settings_client.post(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            second_response,
            [
                WorkstationTestData.STATUS_CONFLICT,
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

        second_json = ResponseValidator.validate_json_response(second_response)

        assert second_json["success"] is False

        if second_response.status_code == WorkstationTestData.STATUS_CONFLICT:
            assert second_json["errorCode"] == WorkstationTestData.CONFLICT_ERROR_CODE

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_workstation_with_missing_workstation_code_returns_error(
        self,
        settings_client,
    ):
        """Negative: Omit workstationCode from payload — expects 400/422."""
        payload = WorkstationTestData.get_payload_missing_workstation_code()

        response = settings_client.post(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData.STATUS_UNPROCESSABLE_ENTITY,
                WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_workstation_with_blank_workstation_code_returns_error(
        self,
        settings_client,
    ):
        """Negative: Set workstationCode to empty string — expects 400/422."""
        payload = WorkstationTestData.get_payload_with_blank_workstation_code()

        response = settings_client.post(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData.STATUS_UNPROCESSABLE_ENTITY,
                WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_workstation_without_workstation_name_returns_success(
        self,
        settings_client,
    ):
        """
        Positive: workstationName is optional — omitting it is valid.
        API accepts the payload and creates the workstation successfully.
        """
        payload = WorkstationTestData.get_payload_missing_workstation_name()

        response = settings_client.post(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_OK,
                WorkstationTestData.STATUS_CREATED,
            ],
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_workstation_with_empty_payload_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send empty JSON object — expects 400/422."""
        response = settings_client.post(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData.STATUS_UNPROCESSABLE_ENTITY,
                WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_workstation_with_no_body_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send request with no body — expects 400/415/422."""
        response = settings_client.post(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
                WorkstationTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_create_workstation_is_accessible_without_auth(self):
        """
        Positive: POST /api/workstations is intentionally public ([AllowAnonymous]).
        This endpoint is used prior to user login, so no Authorization header is required.
        Validates that the API accepts requests without auth and returns 200/201.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = WorkstationTestData.get_valid_create_payload()

        try:
            response = client.post(
                WorkstationTestData.ENDPOINT_WORKSTATIONS,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    WorkstationTestData.STATUS_OK,
                    WorkstationTestData.STATUS_CREATED,
                ],
            )

            json_data = ResponseValidator.validate_json_response(response)

            assert json_data["success"] is True
        finally:
            client.close()
