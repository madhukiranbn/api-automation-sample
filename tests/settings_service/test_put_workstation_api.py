"""
Test cases for PUT Workstation API.
PUT /api/workstations/{id}

Setup chain:
  POST /api/workstations → create workstation, capture id and workstationCode
  PUT  /api/workstations/{id} → update the workstation
"""

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.workstation_test_data import WorkstationTestData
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
def created_workstation(settings_client) -> dict:
    """
    Create a workstation via POST and return its id and workstationCode.
    Used as setup for PUT tests.
    """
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

    assert json_data["success"] is True

    return {
        "id": json_data["data"]["id"],
        "workstation_code": json_data["data"]["workstationCode"],
    }


class TestPutWorkstationAPI:
    """Tests for PUT /api/workstations/{id}."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    def test_update_workstation_returns_success(
        self,
        settings_client,
        created_workstation,
        performance_threshold_standard,
    ):
        """
        Positive: Update a workstation using its id.
        Setup: POST → capture id and workstationCode → PUT.
        """
        payload = WorkstationTestData.get_valid_update_payload(
            created_workstation["workstation_code"],
        )

        endpoint = WorkstationTestData.get_workstation_endpoint(
            created_workstation["id"],
        )

        response = settings_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["message"] == WorkstationTestData.PUT_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    def test_update_workstation_response_structure(
        self,
        settings_client,
        created_workstation,
    ):
        """Positive: Validate top-level and data-level response structure."""
        payload = WorkstationTestData.get_valid_update_payload(
            created_workstation["workstation_code"],
        )

        endpoint = WorkstationTestData.get_workstation_endpoint(
            created_workstation["id"],
        )

        response = settings_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in WorkstationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in WorkstationTestData.EXPECTED_WORKSTATION_DATA_FIELDS:
            assert field in json_data["data"], (
                f"Expected field '{field}' not found in response data"
            )

    @pytest.mark.api
    @pytest.mark.put
    def test_update_workstation_payload_values_match_response(
        self,
        settings_client,
        created_workstation,
    ):
        """Positive: Validate that response data reflects the updated payload."""
        payload = WorkstationTestData.get_valid_update_payload(
            created_workstation["workstation_code"],
        )

        endpoint = WorkstationTestData.get_workstation_endpoint(
            created_workstation["id"],
        )

        response = settings_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        data = json_data["data"]

        assert data["id"] == created_workstation["id"]
        assert data["workstationCode"] == payload["workstationCode"]
        assert data["workstationName"] == payload["workstationName"]
        assert data["zoneReference"] == payload["zoneReference"]
        assert data["modifiedAt"] is not None

    @pytest.mark.api
    @pytest.mark.put
    def test_update_workstation_with_non_existing_id_returns_not_found(
        self,
        settings_client,
    ):
        """Negative: Use a valid GUID format but non-existent workstation id — expects 404/400."""
        non_existing_id = str(uuid4())

        payload = WorkstationTestData.get_valid_update_payload(
            WorkstationTestData.generate_unique_workstation_code(),
        )

        endpoint = WorkstationTestData.get_workstation_endpoint(non_existing_id)

        response = settings_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_NOT_FOUND,
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_update_workstation_with_invalid_id_format_returns_error(
        self,
        settings_client,
    ):
        """Negative: Use a malformed (non-GUID) workstation id — expects 400/404."""
        payload = WorkstationTestData.get_valid_update_payload(
            WorkstationTestData.generate_unique_workstation_code(),
        )

        endpoint = WorkstationTestData.get_workstation_endpoint("invalid-workstation-id")

        response = settings_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData.STATUS_NOT_FOUND,
                WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_update_workstation_with_empty_payload_returns_error(
        self,
        settings_client,
        created_workstation,
    ):
        """Negative: Send empty JSON object — expects 400/422."""
        endpoint = WorkstationTestData.get_workstation_endpoint(
            created_workstation["id"],
        )

        response = settings_client.put(endpoint, json={})

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData.STATUS_UNPROCESSABLE_ENTITY,
                WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_update_workstation_with_no_body_returns_error(
        self,
        settings_client,
        created_workstation,
    ):
        """Negative: Send request with no body — expects 400/415/422."""
        endpoint = WorkstationTestData.get_workstation_endpoint(
            created_workstation["id"],
        )

        response = settings_client.put(endpoint, json=None)

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
                WorkstationTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    def test_update_workstation_without_auth_returns_401(
        self,
        created_workstation,
    ):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = WorkstationTestData.get_valid_update_payload(
            created_workstation["workstation_code"],
        )

        endpoint = WorkstationTestData.get_workstation_endpoint(
            created_workstation["id"],
        )

        try:
            response = client.put(endpoint, json=payload)

            ResponseValidator.validate_status_code(
                response,
                [
                    WorkstationTestData.STATUS_UNAUTHORIZED,
                    WorkstationTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
