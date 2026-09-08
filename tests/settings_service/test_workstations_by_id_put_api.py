"""
Test cases for PUT Workstation API.

Endpoint:
    PUT /api/workstations/{id}

Setup flow:
    POST /api/workstations
    -> capture workstation id and workstationCode
    -> PUT /api/workstations/{id}
    -> DELETE the automation-created workstation during cleanup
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
def created_workstation(settings_client) -> dict:
    """
    Create an automation-owned workstation and remove it after the test.

    Returns:
        Dictionary containing the workstation ID and code.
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
        f"Expected setup response data to be a dictionary. "
        f"Response: {json_data}"
    )

    data = json_data["data"]

    assert data.get("id"), (
        f"Created workstation ID is missing. Response: {json_data}"
    )
    assert data.get("workstationCode"), (
        f"Created workstationCode is missing. Response: {json_data}"
    )

    workstation = {
        "id": data["id"],
        "workstation_code": data["workstationCode"],
        "workstation_name": data.get("workstationName"),
    }

    try:
        yield workstation
    finally:
        delete_response = settings_client.delete(
            WorkstationTestData.get_workstation_endpoint(
                workstation["id"],
            ),
        )

        assert delete_response.status_code in {
            WorkstationTestData.STATUS_OK,
            WorkstationTestData.STATUS_NOT_FOUND,
        }, (
            "Failed to clean up automation-created workstation. "
            f"Status: {delete_response.status_code}. "
            f"Response: {delete_response.text}"
        )


@pytest.mark.endpoint("PUT /api/workstations/{id}")
@pytest.mark.service("Workstations")
class TestPutWorkstationAPI:
    """Tests for PUT /api/workstations/{id}."""

    @staticmethod
    def _update_workstation(
        client: APIClient,
        workstation_id: str,
        payload: dict | None,
    ):
        """Send a PUT request for a workstation."""
        endpoint = WorkstationTestData.get_workstation_endpoint(
            workstation_id,
        )

        return client.put(
            endpoint,
            json=payload,
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_workstation_returns_success(
        self,
        settings_client,
        created_workstation,
        performance_threshold_standard,
    ):
        """Update an automation-created workstation successfully."""
        payload = WorkstationTestData.get_valid_update_payload(
            created_workstation["workstation_code"],
            bp_label_printer_id=None,
        )

        response = self._update_workstation(
            settings_client,
            created_workstation["id"],
            payload,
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
        assert json_data.get("message") == (
            WorkstationTestData.PUT_SUCCESS_MESSAGE
        )
        assert json_data.get("errorCode") is None
        assert isinstance(json_data.get("data"), dict)

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_workstation_response_structure(
        self,
        settings_client,
        created_workstation,
    ):
        """Validate the PUT response structure."""
        payload = WorkstationTestData.get_valid_update_payload(
            created_workstation["workstation_code"],
            bp_label_printer_id=None,
        )

        response = self._update_workstation(
            settings_client,
            created_workstation["id"],
            payload,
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
                f"Expected top-level field {field!r} was not found. "
                f"Available fields: {list(json_data.keys())}"
            )

        data = json_data["data"]

        assert isinstance(data, dict), (
            f"Expected response data to be a dictionary, "
            f"got {type(data).__name__}."
        )

        for field in (
            WorkstationTestData.EXPECTED_WORKSTATION_UPDATE_DATA_FIELDS
        ):
            assert field in data, (
                f"Expected PUT response field {field!r} was not found. "
                f"Available fields: {list(data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_workstation_payload_values_match_response(
        self,
        settings_client,
        created_workstation,
    ):
        """Validate writable fields returned by PUT match the request."""
        payload = WorkstationTestData.get_valid_update_payload(
            created_workstation["workstation_code"],
            bp_label_printer_id=None,
        )

        response = self._update_workstation(
            settings_client,
            created_workstation["id"],
            payload,
        )

        ResponseValidator.validate_status_code(
            response,
            WorkstationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )
        data = json_data["data"]

        assert data["id"] == created_workstation["id"]
        assert data["workstationCode"] == payload["workstationCode"]
        assert data["workstationName"] == payload["workstationName"]
        assert data["isLogixProWS"] == payload["isLogixProWS"]
        assert data["isBulkProWS"] == payload["isBulkProWS"]

        if "bpLabelPrinterId" in data:
            assert (
                data["bpLabelPrinterId"]
                == payload["bpLabelPrinterId"]
            )

        assert data.get("modifiedAt") is not None, (
            "Expected modifiedAt to be populated after the update."
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_workstation_with_non_existing_id_returns_not_found(
        self,
        settings_client,
    ):
        """
        Updating a non-existing workstation ID should return a controlled error.

        No workstation setup is required because the tested ID is intentionally
        non-existing.
        """
        non_existing_id = str(uuid4())

        payload = WorkstationTestData.get_valid_update_payload(
            WorkstationTestData.generate_unique_workstation_code(),
            bp_label_printer_id=None,
        )

        response = self._update_workstation(
            settings_client,
            non_existing_id,
            payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                WorkstationTestData.STATUS_NOT_FOUND,
                WorkstationTestData.STATUS_BAD_REQUEST,
                WorkstationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data.get("success") is False
        assert json_data.get("data") is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_workstation_with_invalid_id_format_returns_error(
        self,
        settings_client,
    ):
        """A malformed workstation ID should return an error."""
        payload = WorkstationTestData.get_valid_update_payload(
            WorkstationTestData.generate_unique_workstation_code(),
            bp_label_printer_id=None,
        )

        response = self._update_workstation(
            settings_client,
            "invalid-workstation-id",
            payload,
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
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_workstation_with_empty_payload_returns_error(
        self,
        settings_client,
        created_workstation,
    ):
        """An empty JSON payload should return a controlled error."""
        response = self._update_workstation(
            settings_client,
            created_workstation["id"],
            {},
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
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_workstation_with_no_body_returns_error(
        self,
        settings_client,
        created_workstation,
    ):
        """A missing request body should return a controlled error."""
        response = self._update_workstation(
            settings_client,
            created_workstation["id"],
            None,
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
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_workstation_without_auth_returns_401(self):
        """
        A request without authorization should return 401 or 403.

        No setup record is required because authentication should be checked
        before workstation lookup or request processing.
        """
        client = APIClient(
            base_url=config.base_url_settings_qa,
        )
        client.session.headers.pop(
            "Authorization",
            None,
        )

        workstation_id = str(uuid4())

        payload = WorkstationTestData.get_valid_update_payload(
            WorkstationTestData.generate_unique_workstation_code(),
            bp_label_printer_id=None,
        )

        try:
            response = self._update_workstation(
                client,
                workstation_id,
                payload,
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