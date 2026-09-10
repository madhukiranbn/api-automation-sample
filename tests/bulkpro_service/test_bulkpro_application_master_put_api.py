"""
Test cases for PUT Application Master API.

PUT /api/settings/applications/{id}

Data integrity:
- Capture the existing application record using GET.
- Reuse the captured values to build the PUT payload.
- Any modified value must be restored before the test completes.
- Verify both the update and the restoration using GET by ID.
"""

from collections.abc import Generator
from uuid import uuid4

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
def selected_application(application_client: APIClient) -> dict:
    """Fetch and return a stable Application Master record."""
    response = application_client.get(
        ApplicationMasterTestData.ENDPOINT_APPLICATIONS,
        params=ApplicationMasterTestData.BULKPRO_QUERY_PARAMS,
    )

    ResponseValidator.validate_status_code(
        response,
        ApplicationMasterTestData.STATUS_OK,
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data.get("success") is True
    assert isinstance(json_data.get("data"), list)
    assert json_data["data"], (
        "No BulkPro Application Master records found."
    )

    bulkpro_application = next(
        (
            application
            for application in json_data["data"]
            if application.get("appName") == "BulkPro"
        ),
        None,
    )

    return bulkpro_application or json_data["data"][0]


class TestApplicationMasterPutAPI:
    """Tests for PUT /api/settings/applications/{id}."""

    @staticmethod
    def get_application_endpoint(app_id: int) -> str:
        return (
            f"{ApplicationMasterTestData.ENDPOINT_APPLICATIONS}/"
            f"{app_id}"
        )

    @staticmethod
    def build_update_payload(application: dict) -> dict:
        """Build the PUT payload from the GET response."""
        return {
            "appDisplayName": application.get(
                "appDisplayName",
                "",
            ),
            "licenseKey": application.get("licenseKey"),
            "appUrl": application.get("appUrl"),
            "appOrder": application.get("appOrder", 0),
            "appVersion": application.get(
                "appVersion",
                "",
            ),
            "status": application.get("status", ""),
            "isActive": application.get("isActive", False),
            "userSecurityEnabled": application.get(
                "userSecurityEnabled",
                False,
            ),
            "wsSecurityEnabled": application.get(
                "wsSecurityEnabled",
                False,
            ),
            "isLogixProApp": application.get(
                "isLogixProApp",
                False,
            ),
            "isBulkProApp": application.get(
                "isBulkProApp",
                False,
            ),
            "sessionTimeoutMinutes": application.get(
                "sessionTimeoutMinutes",
                0,
            ),
        }

    @classmethod
    def get_application_by_id(
        cls,
        client: APIClient,
        app_id: int,
    ) -> dict:
        """Fetch an Application Master record by ID."""
        endpoint = cls.get_application_endpoint(app_id)
        response = client.get(endpoint)

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data.get("success") is True
        assert isinstance(json_data.get("data"), dict)
        assert json_data["data"].get("id") == app_id

        return json_data["data"]

    @staticmethod
    def validate_updateable_fields(
        actual_application: dict,
        expected_payload: dict,
    ) -> None:
        """Validate all fields supported by the PUT schema."""
        for field, expected_value in expected_payload.items():
            assert actual_application.get(field) == expected_value, (
                f"Field '{field}' mismatch. "
                f"Expected {expected_value!r}, "
                f"got {actual_application.get(field)!r}."
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_application_master_returns_success(
        self,
        application_client,
        selected_application,
        performance_threshold_standard,
    ):
        app_id = selected_application["id"]
        endpoint = self.get_application_endpoint(app_id)
        payload = self.build_update_payload(selected_application)

        response = application_client.put(
            endpoint,
            json=payload,
        )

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
        assert json_data["data"].get("id") == app_id
        assert json_data.get("errorCode") is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_application_master_response_structure(
        self,
        application_client,
        selected_application,
    ):
        app_id = selected_application["id"]
        endpoint = self.get_application_endpoint(app_id)
        payload = self.build_update_payload(selected_application)

        response = application_client.put(
            endpoint,
            json=payload,
        )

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
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_application_master_uses_get_response_data(
        self,
        application_client,
        selected_application,
    ):
        app_id = selected_application["id"]
        endpoint = self.get_application_endpoint(app_id)
        payload = self.build_update_payload(selected_application)

        response = application_client.put(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data.get("success") is True
        assert isinstance(json_data.get("data"), dict)

        self.validate_updateable_fields(
            json_data["data"],
            payload,
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_application_master_update_persists_and_restores(
        self,
        application_client,
        selected_application,
    ):
        app_id = selected_application["id"]
        endpoint = self.get_application_endpoint(app_id)

        original_payload = self.build_update_payload(
            selected_application
        )

        original_display_name = original_payload[
            "appDisplayName"
        ]
        suffix = f"_AUTO_{uuid4().hex[:8]}"
        maximum_length = 255 - len(suffix)

        updated_display_name = (
            f"{original_display_name[:maximum_length]}{suffix}"
        )

        updated_payload = original_payload.copy()
        updated_payload["appDisplayName"] = updated_display_name

        try:
            update_response = application_client.put(
                endpoint,
                json=updated_payload,
            )

            ResponseValidator.validate_status_code(
                update_response,
                ApplicationMasterTestData.STATUS_OK,
            )

            update_json = ResponseValidator.validate_json_response(
                update_response
            )

            assert update_json.get("success") is True
            assert isinstance(update_json.get("data"), dict)
            assert update_json["data"].get("id") == app_id
            assert (
                update_json["data"].get("appDisplayName")
                == updated_display_name
            )

            updated_application = self.get_application_by_id(
                application_client,
                app_id,
            )

            self.validate_updateable_fields(
                updated_application,
                updated_payload,
            )

        finally:
            restore_response = application_client.put(
                endpoint,
                json=original_payload,
            )

            ResponseValidator.validate_status_code(
                restore_response,
                ApplicationMasterTestData.STATUS_OK,
            )

            restore_json = ResponseValidator.validate_json_response(
                restore_response
            )

            assert restore_json.get("success") is True
            assert isinstance(restore_json.get("data"), dict)
            assert restore_json["data"].get("id") == app_id

            restored_application = self.get_application_by_id(
                application_client,
                app_id,
            )

            self.validate_updateable_fields(
                restored_application,
                original_payload,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_non_existing_application_id_returns_error(
        self,
        application_client,
        selected_application,
    ):
        list_response = application_client.get(
            ApplicationMasterTestData.ENDPOINT_APPLICATIONS
        )

        ResponseValidator.validate_status_code(
            list_response,
            ApplicationMasterTestData.STATUS_OK,
        )

        list_json = ResponseValidator.validate_json_response(
            list_response
        )

        available_ids = {
            application["id"]
            for application in list_json["data"]
        }

        non_existing_id = max(available_ids) + 1000

        while non_existing_id in available_ids:
            non_existing_id += 1

        endpoint = self.get_application_endpoint(
            non_existing_id
        )
        payload = self.build_update_payload(
            selected_application
        )

        response = application_client.put(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                ApplicationMasterTestData.STATUS_BAD_REQUEST,
                ApplicationMasterTestData.STATUS_NOT_FOUND,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_application_with_empty_payload_returns_error(
        self,
        application_client,
        selected_application,
    ):
        app_id = selected_application["id"]
        endpoint = self.get_application_endpoint(app_id)

        response = application_client.put(
            endpoint,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                ApplicationMasterTestData.STATUS_BAD_REQUEST,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_application_missing_display_name_returns_error(
        self,
        application_client,
        selected_application,
    ):
        app_id = selected_application["id"]
        endpoint = self.get_application_endpoint(app_id)
        payload = self.build_update_payload(
            selected_application
        )
        payload.pop("appDisplayName")

        response = application_client.put(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                ApplicationMasterTestData.STATUS_BAD_REQUEST,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_application_missing_app_version_returns_error(
        self,
        application_client,
        selected_application,
    ):
        app_id = selected_application["id"]
        endpoint = self.get_application_endpoint(app_id)
        payload = self.build_update_payload(
            selected_application
        )
        payload.pop("appVersion")

        response = application_client.put(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                ApplicationMasterTestData.STATUS_BAD_REQUEST,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_application_missing_status_returns_error(
        self,
        application_client,
        selected_application,
    ):
        app_id = selected_application["id"]
        endpoint = self.get_application_endpoint(app_id)
        payload = self.build_update_payload(
            selected_application
        )
        payload.pop("status")

        response = application_client.put(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                ApplicationMasterTestData.STATUS_BAD_REQUEST,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_application_without_auth_returns_unauthorized(
        self,
        selected_application,
    ):
        client = APIClient(
            base_url=config.base_url_settings_qa
        )
        client.session.headers.pop("Authorization", None)

        app_id = selected_application["id"]
        endpoint = self.get_application_endpoint(app_id)
        payload = self.build_update_payload(
            selected_application
        )

        try:
            response = client.put(
                endpoint,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                ApplicationMasterTestData
                .EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            client.close()