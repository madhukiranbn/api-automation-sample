"""
Test cases for DELETE Workstation API.

Endpoint:
    DELETE /api/workstations/{id}

Test flow:
    POST /api/workstations
    -> capture the automation-created workstation ID
    -> DELETE /api/workstations/{id}

Important:
    Tests must delete only workstations created by automation.
    Existing QA workstation records must not be deleted.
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
    """Create an authenticated Settings Service API client."""
    client = APIClient(
        base_url=config.base_url_settings_qa,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )

    token = auth_service.generate_token()
    client.set_auth_token(token)

    try:
        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.fixture(scope="function")
def created_workstation_id(settings_client) -> str:
    """
    Create an automation-owned workstation.

    The fixture performs best-effort cleanup if the test does not delete
    the workstation itself.
    """
    payload = WorkstationTestData.get_valid_create_payload(
        bp_label_printer_id=None,
    )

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

    json_data = ResponseValidator.validate_json_response(
        response,
    )

    assert json_data.get("success") is True, (
        f"Workstation setup failed. Response: {json_data}"
    )
    assert isinstance(json_data.get("data"), dict), (
        f"Expected setup data to be a dictionary. "
        f"Response: {json_data}"
    )

    workstation_id = json_data["data"].get("id")

    assert workstation_id, (
        f"Created workstation ID is missing. Response: {json_data}"
    )

    try:
        yield workstation_id
    finally:
        # Best-effort cleanup. Most tests already delete this workstation.
        cleanup_endpoint = (
            WorkstationTestData.get_workstation_endpoint(
                workstation_id,
            )
        )

        cleanup_response = settings_client.delete(
            cleanup_endpoint,
        )

        assert cleanup_response.status_code in {
            WorkstationTestData.STATUS_OK,
            WorkstationTestData.STATUS_NOT_FOUND,
            WorkstationTestData.STATUS_BAD_REQUEST,
        }, (
            "Failed to clean up the automation-created workstation. "
            f"Status: {cleanup_response.status_code}. "
            f"Response: {cleanup_response.text}"
        )


@pytest.mark.endpoint("DELETE /api/workstations/{id}")
@pytest.mark.service("Workstations")
class TestDeleteWorkstationAPI:
    """Tests for DELETE /api/workstations/{id}."""

    @staticmethod
    def _delete_workstation(
        client: APIClient,
        workstation_id: str,
    ):
        """Delete a workstation by ID."""
        endpoint = WorkstationTestData.get_workstation_endpoint(
            workstation_id,
        )

        return client.delete(endpoint)

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_returns_success(
        self,
        settings_client,
        created_workstation_id,
        performance_threshold_standard,
    ):
        """Delete an automation-created workstation successfully."""
        response = self._delete_workstation(
            settings_client,
            created_workstation_id,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data.get("success") is True
        assert (
            json_data.get("data")
            == WorkstationTestData.DELETE_SUCCESS_MESSAGE
        )
        assert json_data.get("errorCode") is None

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_response_structure(
        self,
        settings_client,
        created_workstation_id,
    ):
        """Validate the successful DELETE response structure."""
        response = self._delete_workstation(
            settings_client,
            created_workstation_id,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        for field in WorkstationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected field {field!r} not found. "
                f"Available fields: {list(json_data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_data_contains_success_message(
        self,
        settings_client,
        created_workstation_id,
    ):
        """Validate the DELETE data field contains the success message."""
        response = self._delete_workstation(
            settings_client,
            created_workstation_id,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert isinstance(json_data.get("data"), str)
        assert (
            json_data["data"]
            == WorkstationTestData.DELETE_SUCCESS_MESSAGE
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_workstation_is_no_longer_accessible(
        self,
        settings_client,
        created_workstation_id,
    ):
        """The deleted workstation should no longer appear in the list."""
        delete_response = self._delete_workstation(
            settings_client,
            created_workstation_id,
        )

        ResponseValidator.validate_status_code(
            delete_response,
            WorkstationTestData.STATUS_OK,
        )

        delete_json = ResponseValidator.validate_json_response(
            delete_response,
        )

        assert delete_json.get("success") is True

        get_response = settings_client.get(
            WorkstationTestData.ENDPOINT_WORKSTATIONS,
            params=WorkstationTestData.get_default_list_params(),
        )

        ResponseValidator.validate_status_code(
            get_response,
            WorkstationTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(
            get_response,
        )

        items = get_json["data"]["items"]

        workstation_ids = {
            item["id"]
            for item in items
        }

        assert created_workstation_id not in workstation_ids, (
            f"Deleted workstation ID "
            f"{created_workstation_id!r} is still present in the list."
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_same_workstation_twice_is_idempotent(
        self,
        settings_client,
        created_workstation_id,
    ):
        """
        Deleting the same workstation twice should be handled idempotently.

        The current API returns HTTP 200 with the same success response for
        both DELETE requests.
        """
        first_response = self._delete_workstation(
            settings_client,
            created_workstation_id,
        )

        ResponseValidator.validate_status_code(
            first_response,
            WorkstationTestData.STATUS_OK,
        )

        first_json = ResponseValidator.validate_json_response(
            first_response,
        )

        assert first_json["success"] is True
        assert (
            first_json["data"]
            == WorkstationTestData.DELETE_SUCCESS_MESSAGE
        )
        assert first_json["errorCode"] is None

        second_response = self._delete_workstation(
            settings_client,
            created_workstation_id,
        )

        ResponseValidator.validate_status_code(
            second_response,
            WorkstationTestData.STATUS_OK,
        )

        second_json = ResponseValidator.validate_json_response(
            second_response,
        )

        assert second_json["success"] is True
        assert (
            second_json["data"]
            == WorkstationTestData.DELETE_SUCCESS_MESSAGE
        )
        assert second_json["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_workstation_with_non_existing_id_returns_not_found(
        self,
        settings_client,
    ):
        """Deleting a non-existing workstation should return an error."""
        response = self._delete_workstation(
            settings_client,
            str(uuid4()),
        )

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
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_workstation_with_invalid_id_format_returns_error(
        self,
        settings_client,
    ):
        """Deleting with a malformed ID should return an error."""
        response = self._delete_workstation(
            settings_client,
            "invalid-workstation-id",
        )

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
    @pytest.mark.negative
    def test_delete_workstation_without_auth_returns_401(self):
        """
        A DELETE request without authorization should return 401 or 403.

        No workstation setup is required because authentication should be
        evaluated before workstation lookup.
        """
        client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        try:
            response = self._delete_workstation(
                client,
                str(uuid4()),
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    WorkstationTestData.STATUS_UNAUTHORIZED,
                    WorkstationTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()