"""
Test cases for GET BulkPro App API.

GET /api/settings/bulkpro/App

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


class TestGetBulkProAppAPI:
    """Tests for GET /api/settings/bulkpro/App."""

    @staticmethod
    def get_response(
        client: APIClient,
    ) -> tuple:
        """Call the BulkPro App GET API and return the response data."""
        response = client.get(
            BulkProAppTestData.ENDPOINT_BULKPRO_APP,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        return response, json_data

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_returns_200(
        self,
        bulkpro_client,
        performance_threshold_standard,
    ):
        response, json_data = self.get_response(
            bulkpro_client,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        assert json_data.get("success") is True
        assert isinstance(json_data.get("data"), list)
        assert json_data.get("message") == "Data Available"
        assert json_data.get("errorCode") is None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_response_structure(
        self,
        bulkpro_client,
    ):
        response, json_data = self.get_response(
            bulkpro_client,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.STATUS_OK,
        )

        for field in BulkProAppTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected top-level field '{field}' is missing."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_data_is_non_empty_list(
        self,
        bulkpro_client,
    ):
        response, json_data = self.get_response(
            bulkpro_client,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.STATUS_OK,
        )

        assert isinstance(json_data.get("data"), list)
        assert json_data["data"], (
            "BulkPro App API returned an empty data list."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_items_have_expected_fields(
        self,
        bulkpro_client,
    ):
        response, json_data = self.get_response(
            bulkpro_client,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.STATUS_OK,
        )

        assert json_data["data"], (
            "BulkPro applications should be returned."
        )

        for item in json_data["data"]:
            for field in BulkProAppTestData.EXPECTED_APP_ITEM_FIELDS:
                assert field in item, (
                    f"Field '{field}' is missing from "
                    f"BulkPro application ID {item.get('id')}."
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_items_data_types(
        self,
        bulkpro_client,
    ):
        response, json_data = self.get_response(
            bulkpro_client,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.STATUS_OK,
        )

        assert json_data["data"], (
            "BulkPro applications should be returned."
        )

        for item in json_data["data"]:
            for field, expected_type in (
                BulkProAppTestData.EXPECTED_APP_ITEM_TYPES.items()
            ):
                assert field in item, (
                    f"Field '{field}' is missing from "
                    f"BulkPro application ID {item.get('id')}."
                )

                assert isinstance(
                    item[field],
                    expected_type,
                ), (
                    f"Field '{field}' in BulkPro application "
                    f"ID {item.get('id')} has invalid type. "
                    f"Expected {expected_type}, "
                    f"got {type(item[field]).__name__}."
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_ids_are_unique(
        self,
        bulkpro_client,
    ):
        response, json_data = self.get_response(
            bulkpro_client,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.STATUS_OK,
        )

        application_ids = [
            item["id"]
            for item in json_data["data"]
        ]

        assert application_ids, (
            "No BulkPro application IDs were returned."
        )

        assert len(application_ids) == len(set(application_ids)), (
            "Duplicate application IDs were found in the response."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_names_are_not_empty(
        self,
        bulkpro_client,
    ):
        response, json_data = self.get_response(
            bulkpro_client,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.STATUS_OK,
        )

        for item in json_data["data"]:
            assert item["appName"].strip(), (
                f"Application name is empty for ID {item.get('id')}."
            )

            assert item["appDisplayName"].strip(), (
                f"Application display name is empty for "
                f"ID {item.get('id')}."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_order_is_positive(
        self,
        bulkpro_client,
    ):
        response, json_data = self.get_response(
            bulkpro_client,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.STATUS_OK,
        )

        for item in json_data["data"]:
            assert item["appOrder"] > 0, (
                f"appOrder must be greater than zero for "
                f"application ID {item.get('id')}."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_session_timeout_is_non_negative(
        self,
        bulkpro_client,
    ):
        response, json_data = self.get_response(
            bulkpro_client,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.STATUS_OK,
        )

        for item in json_data["data"]:
            assert item["sessionTimeoutMinutes"] >= 0, (
                f"sessionTimeoutMinutes cannot be negative for "
                f"application ID {item.get('id')}."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_app_status_is_not_empty(
        self,
        bulkpro_client,
    ):
        response, json_data = self.get_response(
            bulkpro_client,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProAppTestData.STATUS_OK,
        )

        for item in json_data["data"]:
            assert item["status"].strip(), (
                f"Status is empty for application ID {item.get('id')}."
            )

            assert item["appVersion"].strip(), (
                f"App version is empty for application "
                f"ID {item.get('id')}."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_bulkpro_app_without_auth_returns_401_or_403(
        self,
    ):
        client = APIClient(
            base_url=config.base_url_bulkpro_qa,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        try:
            response = client.get(
                BulkProAppTestData.ENDPOINT_BULKPRO_APP,
            )

            ResponseValidator.validate_status_code(
                response,
                BulkProAppTestData
                .EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            client.close()