"""
Test cases for PUT BulkPro App API.

PUT /api/settings/bulkpro/App/{id}

Base URL:
config.base_url_bulkpro_qa
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_app_test_data import (
    BulkProAppTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def bulkpro_client() -> Generator[APIClient, None, None]:
    """Create authenticated BulkPro Settings API client."""
    client = APIClient(base_url=config.base_url_bulkpro_qa)
    auth_service = AuthService(config.base_url_frontend_qa)

    try:
        token = auth_service.generate_token()
        client.set_auth_token(token)
        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.fixture(scope="function")
def first_app_entry(
    bulkpro_client: APIClient,
) -> dict:
    """Get the first BulkPro application for PUT test setup."""
    response = bulkpro_client.get(
        BulkProAppTestData.ENDPOINT_BULKPRO_APP,
    )

    ResponseValidator.validate_status_code(
        response,
        BulkProAppTestData.STATUS_OK,
    )

    json_data = ResponseValidator.validate_json_response(
        response,
    )

    assert json_data["success"] is True
    assert isinstance(json_data["data"], list)
    assert json_data["data"], (
        "No BulkPro app entries found; PUT tests cannot run."
    )

    return json_data["data"][0]


class TestPutBulkProAppAPI:
    """Tests for PUT /api/settings/bulkpro/App/{id}."""

    @staticmethod
    def get_app_by_id(
        client: APIClient,
        app_id: int,
    ) -> dict:
        """Get a BulkPro application by ID from the application list."""
        response = client.get(
            BulkProAppTestData.ENDPOINT_BULKPRO_APP,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        matching_app = next(
            (
                item
                for item in json_data["data"]
                if item["id"] == app_id
            ),
            None,
        )

        assert matching_app is not None, (
            f"BulkPro application with ID {app_id} was not found."
        )

        return matching_app

    @staticmethod
    def validate_updatable_fields(
        actual: dict,
        expected: dict,
    ) -> None:
        """Validate all fields supported by the PUT request."""
        for field in BulkProAppTestData.UPDATABLE_FIELDS:
            assert actual[field] == expected[field], (
                f"Field '{field}' mismatch. "
                f"Expected {expected[field]!r}, "
                f"received {actual[field]!r}."
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_bulkpro_app_returns_success(
        self,
        bulkpro_client: APIClient,
        first_app_entry: dict,
        performance_threshold_standard,
    ):
        """Update an application using its existing values."""
        payload = BulkProAppTestData.get_valid_update_payload(
            first_app_entry,
        )

        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            first_app_entry["id"],
        )

        response = bulkpro_client.put(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is True
        assert json_data["data"] is not None
        assert json_data["errorCode"] is None

        if json_data.get("message") is not None:
            assert json_data["message"] == (
                BulkProAppTestData.MESSAGE_UPDATED_SUCCESSFULLY
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_bulkpro_app_response_structure(
        self,
        bulkpro_client: APIClient,
        first_app_entry: dict,
    ):
        """Validate successful PUT response fields."""
        payload = BulkProAppTestData.get_valid_update_payload(
            first_app_entry,
        )

        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            first_app_entry["id"],
        )

        response = bulkpro_client.put(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        for field in BulkProAppTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Missing top-level response field: {field}"
            )

        assert isinstance(json_data["data"], dict)

        for field in BulkProAppTestData.EXPECTED_RESPONSE_FIELDS:
            assert field in json_data["data"], (
                f"Missing PUT response data field: {field}"
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_bulkpro_app_update_persists_and_restores(
        self,
        bulkpro_client: APIClient,
        first_app_entry: dict,
    ):
        """Update one field, verify persistence, restore and verify."""
        app_id = first_app_entry["id"]
        original_payload = BulkProAppTestData.get_restore_payload(
            first_app_entry,
        )

        original_display_name = first_app_entry["appDisplayName"]
        new_display_name = (
            f"{original_display_name}_AUTO_TEST"
        )

        update_payload = (
            BulkProAppTestData
            .get_update_payload_with_changed_display_name(
                first_app_entry,
                new_display_name,
            )
        )

        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            app_id,
        )

        try:
            update_response = bulkpro_client.put(
                endpoint,
                json=update_payload,
            )

            ResponseValidator.validate_status_code(
                update_response,
                BulkProAppTestData.STATUS_OK,
            )

            update_json = (
                ResponseValidator.validate_json_response(
                    update_response,
                )
            )

            assert update_json["success"] is True
            assert update_json["errorCode"] is None

            updated_application = self.get_app_by_id(
                bulkpro_client,
                app_id,
            )

            self.validate_updatable_fields(
                updated_application,
                update_payload,
            )

            assert updated_application["appDisplayName"] == (
                new_display_name
            )
        finally:
            restore_response = bulkpro_client.put(
                endpoint,
                json=original_payload,
            )

            ResponseValidator.validate_status_code(
                restore_response,
                BulkProAppTestData.STATUS_OK,
            )

            restored_application = self.get_app_by_id(
                bulkpro_client,
                app_id,
            )

            self.validate_updatable_fields(
                restored_application,
                original_payload,
            )

            assert restored_application["appDisplayName"] == (
                original_display_name
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_bulkpro_app_with_non_existing_id_returns_404(
        self,
        bulkpro_client: APIClient,
        first_app_entry: dict,
    ):
        """Validate the response for a non-existing application ID."""
        list_response = bulkpro_client.get(
            BulkProAppTestData.ENDPOINT_BULKPRO_APP,
        )

        ResponseValidator.validate_status_code(
            list_response,
            BulkProAppTestData.STATUS_OK,
        )

        list_json = ResponseValidator.validate_json_response(
            list_response,
        )

        existing_ids = {
            item["id"]
            for item in list_json["data"]
        }

        non_existing_id = (
            max(existing_ids)
            + BulkProAppTestData.INVALID_ID_NON_EXISTING_OFFSET
        )

        assert non_existing_id not in existing_ids

        payload = BulkProAppTestData.get_valid_update_payload(
            first_app_entry,
        )

        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            non_existing_id,
        )

        response = bulkpro_client.put(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.EXPECTED_NOT_FOUND_STATUS_CODES,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is False

        if response.status_code == BulkProAppTestData.STATUS_NOT_FOUND:
            assert json_data["errorCode"] == (
                BulkProAppTestData.ERROR_CODE_BULKPRO_APP_NOT_FOUND
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_bulkpro_app_with_empty_payload_returns_error(
        self,
        bulkpro_client: APIClient,
        first_app_entry: dict,
    ):
        """Validate that an empty payload is rejected."""
        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            first_app_entry["id"],
        )

        response = bulkpro_client.put(
            endpoint,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData
            .EXPECTED_VALIDATION_ERROR_STATUS_CODES,
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_bulkpro_app_with_no_body_returns_error(
        self,
        bulkpro_client: APIClient,
        first_app_entry: dict,
    ):
        """Validate that a missing request body is rejected."""
        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            first_app_entry["id"],
        )

        response = bulkpro_client.put(
            endpoint,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                *BulkProAppTestData
                .EXPECTED_VALIDATION_ERROR_STATUS_CODES,
                BulkProAppTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    @pytest.mark.parametrize(
         "payload_factory",
    [
        BulkProAppTestData.get_update_payload_missing_display_name,
        BulkProAppTestData.get_update_payload_missing_app_version,
    ],
    ids=[
        "missing-display-name",
        "missing-app-version",
    ],
)
    def test_put_bulkpro_app_with_missing_required_field_returns_error(
        self,
        bulkpro_client: APIClient,
        first_app_entry: dict,
        payload_factory,
    ):
        """Validate that missing required fields are rejected."""
        payload = payload_factory(first_app_entry)

        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            first_app_entry["id"],
        )

        response = bulkpro_client.put(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData
            .EXPECTED_VALIDATION_ERROR_STATUS_CODES,
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    @pytest.mark.parametrize(
        "payload_factory",
        [
            BulkProAppTestData.get_update_payload_with_empty_display_name,
            BulkProAppTestData.get_update_payload_with_empty_app_version,
        ],
        ids=[
            "empty-display-name",
            "empty-app-version",
        ],
    )
    def test_put_bulkpro_app_with_empty_required_field_returns_error(
        self,
        bulkpro_client: APIClient,
        first_app_entry: dict,
        payload_factory,
    ):
        payload = payload_factory(first_app_entry)

        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            first_app_entry["id"],
        )

        response = bulkpro_client.put(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.EXPECTED_VALIDATION_ERROR_STATUS_CODES,
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_bulkpro_app_without_auth_returns_401_or_403(
        self,
        first_app_entry: dict,
    ):
        """Validate that authentication is required."""
        client = APIClient(
            base_url=config.base_url_bulkpro_qa,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        payload = BulkProAppTestData.get_valid_update_payload(
            first_app_entry,
        )

        endpoint = BulkProAppTestData.get_bulkpro_app_endpoint(
            first_app_entry["id"],
        )

        try:
            response = client.put(
                endpoint,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                BulkProAppTestData
                .EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            client.close()