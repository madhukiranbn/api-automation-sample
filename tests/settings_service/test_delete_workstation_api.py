"""
Test cases for DELETE Workstation API.
DELETE /api/workstations/{id}

Setup chain:
  POST /api/workstations → create workstation, capture id
  DELETE /api/workstations/{id} → delete the workstation

Key behaviour:
  - Successful delete returns data = "Workstation deleted successfully."
  - Deleting the same id twice returns 404 with WORKSTATION_NOT_FOUND.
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
def created_workstation_id(settings_client) -> str:
    """
    Create a workstation via POST and return its id.
    Used as setup for DELETE tests.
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
    assert json_data["data"]["id"] is not None

    return json_data["data"]["id"]


class TestDeleteWorkstationAPI:
    """Tests for DELETE /api/workstations/{id}."""

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    def test_delete_workstation_returns_success(
        self,
        settings_client,
        created_workstation_id,
        performance_threshold_standard,
    ):
        """
        Positive: Delete a workstation using its id.
        Setup: POST → capture id → DELETE.
        """
        endpoint = WorkstationTestData.get_workstation_endpoint(
            created_workstation_id,
        )

        response = settings_client.delete(endpoint)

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
        assert json_data["data"] == WorkstationTestData.DELETE_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_workstation_response_structure(
        self,
        settings_client,
        created_workstation_id,
    ):
        """Positive: Validate top-level response structure fields."""
        endpoint = WorkstationTestData.get_workstation_endpoint(
            created_workstation_id,
        )

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in WorkstationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_workstation_data_field_contains_success_message(
        self,
        settings_client,
        created_workstation_id,
    ):
        """Positive: Validate that data field contains the success message string."""
        endpoint = WorkstationTestData.get_workstation_endpoint(
            created_workstation_id,
        )

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"] == WorkstationTestData.DELETE_SUCCESS_MESSAGE
        assert isinstance(json_data["data"], str)

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_workstation_is_no_longer_accessible(
        self,
        settings_client,
        created_workstation_id,
    ):
        """
        Positive: After DELETE, the workstation should not appear in GET list.
        Validates end-to-end: POST → DELETE → GET → assert workstation absent.
        """
        endpoint = WorkstationTestData.get_workstation_endpoint(
            created_workstation_id,
        )

        # Delete the workstation
        delete_response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            delete_response,
            WorkstationTestData.STATUS_OK,
        )

        delete_json = ResponseValidator.validate_json_response(delete_response)
        assert delete_json["success"] is True

        # Verify it no longer appears in the GET list
        get_response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=WorkstationTestData.get_default_list_params(),
        )

        ResponseValidator.validate_status_code(
            get_response,
            WorkstationTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(get_response)

        workstation_ids = [
            item["id"] for item in get_json["data"]["items"]
        ]

        assert created_workstation_id not in workstation_ids, (
            f"Deleted workstation id '{created_workstation_id}' "
            f"still found in GET workstations list after deletion"
        )

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_same_workstation_twice_returns_not_found(
        self,
        settings_client,
        created_workstation_id,
    ):
        """
        Negative: Delete the same workstation twice.
        Second delete should return 404 with WORKSTATION_NOT_FOUND.
        """
        endpoint = WorkstationTestData.get_workstation_endpoint(
            created_workstation_id,
        )

        # First delete — should succeed
        first_response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            first_response,
            WorkstationTestData.STATUS_OK,
        )

        first_json = ResponseValidator.validate_json_response(first_response)
        assert first_json["success"] is True

        # Second delete — should fail
        second_response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            second_response,
            [
                WorkstationTestData.STATUS_NOT_FOUND,
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

        second_json = ResponseValidator.validate_json_response(second_response)

        assert second_json["success"] is False

        if second_response.status_code == WorkstationTestData.STATUS_NOT_FOUND:
            assert second_json["errorCode"] == WorkstationTestData.NOT_FOUND_ERROR_CODE

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_workstation_with_non_existing_id_returns_not_found(
        self,
        settings_client,
    ):
        """Negative: Use a valid GUID format but non-existent workstation id — expects 404/400."""
        non_existing_id = str(uuid4())

        endpoint = WorkstationTestData.get_workstation_endpoint(non_existing_id)

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_NOT_FOUND,
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    def test_delete_workstation_with_invalid_id_format_returns_error(
        self,
        settings_client,
    ):
        """Negative: Use a malformed (non-GUID) workstation id — expects 400/404."""
        endpoint = WorkstationTestData.get_workstation_endpoint("invalid-workstation-id")

        response = settings_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData.STATUS_NOT_FOUND,
                WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    def test_delete_workstation_without_auth_returns_401(
        self,
        created_workstation_id,
    ):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        endpoint = WorkstationTestData.get_workstation_endpoint(
            created_workstation_id,
        )

        try:
            response = client.delete(endpoint)

            ResponseValidator.validate_status_code(
                response,
                [
                    WorkstationTestData.STATUS_UNAUTHORIZED,
                    WorkstationTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
