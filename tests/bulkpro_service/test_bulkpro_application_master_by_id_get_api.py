"""
Test cases for GET Application Master API by ID.

GET /api/settings/applications/{id}

Setup:
GET /api/settings/applications
GET /api/settings/applications/{id}

Behaviour:
- Fetch all available applications.
- Capture valid IDs from the list response.
- Validate each captured ID using the GET-by-ID endpoint.
- Return 404 with APP_NOT_FOUND for a non-existing ID.
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_application_master_test_data import (
    ApplicationMasterTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def application_client() -> Generator[APIClient, None, None]:
    """Create authenticated Application Master API client."""
    client = APIClient(base_url=config.base_url_settings_qa)
    auth_service = AuthService(config.base_url_frontend_qa)

    try:
        token = auth_service.generate_token()
        client.set_auth_token(token)
        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.fixture(scope="function")
def application_entries(application_client: APIClient) -> list[dict]:
    """Fetch all available Application Master records."""
    response = application_client.get(
        ApplicationMasterTestData.ENDPOINT_APPLICATIONS
    )

    ResponseValidator.validate_status_code(
        response,
        ApplicationMasterTestData.STATUS_OK,
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data.get("success") is True
    assert isinstance(json_data.get("data"), list)
    assert json_data["data"], "No Application Master records found."

    return json_data["data"]


class TestApplicationMasterByIDGetAPI:
    """Tests for GET /api/settings/applications/{id}."""

    @staticmethod
    def get_application_endpoint(app_id: int) -> str:
        return (
            f"{ApplicationMasterTestData.ENDPOINT_APPLICATIONS}/"
            f"{app_id}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_application_by_id_returns_200(
        self,
        application_client,
        application_entries,
        performance_threshold_standard,
    ):
        app_id = application_entries[0]["id"]
        endpoint = self.get_application_endpoint(app_id)

        response = application_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data.get("success") is True
        assert isinstance(json_data.get("data"), dict)
        assert json_data["data"]["id"] == app_id
        assert json_data.get("errorCode") is None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_application_by_id_response_structure(
        self,
        application_client,
        application_entries,
    ):
        app_id = application_entries[0]["id"]
        endpoint = self.get_application_endpoint(app_id)

        response = application_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in (
            ApplicationMasterTestData.EXPECTED_TOP_LEVEL_FIELDS
        ):
            assert field in json_data, (
                f"Expected top-level field '{field}' missing."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_application_by_id_contains_expected_fields(
        self,
        application_client,
        application_entries,
    ):
        app_id = application_entries[0]["id"]
        endpoint = self.get_application_endpoint(app_id)

        response = application_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        application = json_data["data"]

        for field in (
            ApplicationMasterTestData.EXPECTED_APPLICATION_FIELDS
        ):
            assert field in application, (
                f"Expected application field '{field}' missing."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_application_by_id_field_types(
        self,
        application_client,
        application_entries,
    ):
        app_id = application_entries[0]["id"]
        endpoint = self.get_application_endpoint(app_id)

        response = application_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        application = json_data["data"]

        for field, expected_type in (
            ApplicationMasterTestData
            .EXPECTED_APPLICATION_TYPES.items()
        ):
            assert isinstance(
                application[field],
                expected_type,
            ), (
                f"Field '{field}' must be "
                f"{expected_type}, got "
                f"{type(application[field]).__name__}."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_all_available_applications_by_id(
        self,
        application_client,
        application_entries,
    ):
        available_ids = [
            application["id"]
            for application in application_entries
        ]

        assert available_ids, "No application IDs were returned."

        for expected_application in application_entries:
            app_id = expected_application["id"]
            endpoint = self.get_application_endpoint(app_id)

            response = application_client.get(endpoint)

            ResponseValidator.validate_status_code(
                response,
                ApplicationMasterTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(
                response
            )
            actual_application = json_data["data"]

            assert json_data.get("success") is True
            assert actual_application["id"] == app_id
            assert (
                actual_application["appName"]
                == expected_application["appName"]
            )
            assert (
                actual_application["appDisplayName"]
                == expected_application["appDisplayName"]
            )
            assert (
                actual_application["isLogixProApp"]
                == expected_application["isLogixProApp"]
            )
            assert (
                actual_application["isBulkProApp"]
                == expected_application["isBulkProApp"]
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_application_id_count_matches_unique_ids(
        self,
        application_entries,
    ):
        application_ids = [
            application["id"]
            for application in application_entries
        ]

        assert len(application_ids) == len(set(application_ids)), (
            "Duplicate application IDs found in the list response."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_non_existing_application_id_returns_404(
        self,
        application_client,
        application_entries,
    ):
        available_ids = {
            application["id"]
            for application in application_entries
        }

        non_existing_id = max(available_ids) + 1000

        while non_existing_id in available_ids:
            non_existing_id += 1

        endpoint = self.get_application_endpoint(non_existing_id)

        response = application_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data.get("success") is False
        assert json_data.get("data") is None
        assert json_data.get("errorCode") == "APP_NOT_FOUND"
        assert str(non_existing_id) in json_data.get("message", "")

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_application_with_zero_id_returns_404(
        self,
        application_client,
    ):
        endpoint = self.get_application_endpoint(0)

        response = application_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data.get("success") is False
        assert json_data.get("data") is None
        assert json_data.get("errorCode") == "APP_NOT_FOUND"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_application_with_negative_id_returns_error(
        self,
        application_client,
    ):
        endpoint = self.get_application_endpoint(-1)

        response = application_client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                ApplicationMasterTestData.STATUS_BAD_REQUEST,
                ApplicationMasterTestData.STATUS_NOT_FOUND,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_application_by_id_without_auth_returns_unauthorized(
        self,
        application_entries,
    ):
        client = APIClient(
            base_url=config.base_url_settings_qa
        )
        client.session.headers.pop("Authorization", None)

        app_id = application_entries[0]["id"]
        endpoint = self.get_application_endpoint(app_id)

        try:
            response = client.get(endpoint)

            ResponseValidator.validate_status_code(
                response,
                ApplicationMasterTestData
                .EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            client.close()