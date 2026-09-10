"""
Test cases for GET Application Master API.

GET /api/settings/applications

Base URL:
config.base_url_settings_qa

Query Parameters:
    isLogixProApp
    isBulkProApp

Business Rules:
- Only one flag can be true.
- BulkPro:
      isLogixProApp=false
      isBulkProApp=true
- LogixPro:
      isLogixProApp=true
      isBulkProApp=false
- Both true -> 404
- Both false -> 404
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


class TestApplicationMasterGetAPI:
    """Tests for GET /api/settings/applications."""

    @staticmethod
    def get_response(
        client: APIClient,
        params: dict,
    ) -> tuple:
        response = client.get(
            ApplicationMasterTestData.ENDPOINT_APPLICATIONS,
            params=params,
        )

        json_data = ResponseValidator.validate_json_response(
            response
        )

        return response, json_data

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulkpro_applications_returns_200(
        self,
        application_client,
        performance_threshold_standard,
    ):
        response, json_data = self.get_response(
            application_client,
            ApplicationMasterTestData.BULKPRO_QUERY_PARAMS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        assert json_data["success"] is True
        assert isinstance(json_data["data"], list)
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_logixpro_applications_returns_200(
        self,
        application_client,
    ):
        response, json_data = self.get_response(
            application_client,
            ApplicationMasterTestData.LOGIXPRO_QUERY_PARAMS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        assert json_data["success"] is True
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_application_master_top_level_response_structure(
        self,
        application_client,
    ):
        response, json_data = self.get_response(
            application_client,
            ApplicationMasterTestData.BULKPRO_QUERY_PARAMS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        for field in (
            ApplicationMasterTestData.EXPECTED_TOP_LEVEL_FIELDS
        ):
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_application_master_response_data_is_list(
        self,
        application_client,
    ):
        response, json_data = self.get_response(
            application_client,
            ApplicationMasterTestData.BULKPRO_QUERY_PARAMS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_application_contains_expected_fields(
        self,
        application_client,
    ):
        response, json_data = self.get_response(
            application_client,
            ApplicationMasterTestData.BULKPRO_QUERY_PARAMS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        for item in json_data["data"]:
            for field in (
                ApplicationMasterTestData
                .EXPECTED_APPLICATION_FIELDS
            ):
                assert field in item

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_application_field_types(
        self,
        application_client,
    ):
        response, json_data = self.get_response(
            application_client,
            ApplicationMasterTestData.BULKPRO_QUERY_PARAMS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        for item in json_data["data"]:
            for field, expected_type in (
                ApplicationMasterTestData
                .EXPECTED_APPLICATION_TYPES.items()
            ):
                assert isinstance(
                    item[field],
                    expected_type,
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulkpro_response_contains_only_bulkpro_apps(
        self,
        application_client,
    ):
        response, json_data = self.get_response(
            application_client,
            ApplicationMasterTestData.BULKPRO_QUERY_PARAMS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        for item in json_data["data"]:
            assert item["isBulkProApp"] is True
            assert item["isLogixProApp"] is False

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_logixpro_response_contains_only_logixpro_apps(
        self,
        application_client,
    ):
        response, json_data = self.get_response(
            application_client,
            ApplicationMasterTestData.LOGIXPRO_QUERY_PARAMS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        for item in json_data["data"]:
            assert item["isLogixProApp"] is True
            assert item["isBulkProApp"] is False

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulkpro_application_names_are_expected(
        self,
        application_client,
    ):
        response, json_data = self.get_response(
            application_client,
            ApplicationMasterTestData.BULKPRO_QUERY_PARAMS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        returned = {
            item["appName"]
            for item in json_data["data"]
        }

        expected = set(
            ApplicationMasterTestData
            .EXPECTED_BULKPRO_APPLICATIONS
        )

        assert expected.issubset(returned)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_application_ids_are_unique(
        self,
        application_client,
    ):
        response, json_data = self.get_response(
            application_client,
            ApplicationMasterTestData.BULKPRO_QUERY_PARAMS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        ids = [
            item["id"]
            for item in json_data["data"]
        ]

        assert len(ids) == len(set(ids))

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_app_order_is_positive(
        self,
        application_client,
    ):
        response, json_data = self.get_response(
            application_client,
            ApplicationMasterTestData.BULKPRO_QUERY_PARAMS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        for item in json_data["data"]:
            assert item["appOrder"] > 0

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_both_flags_true_returns_404(
        self,
        application_client,
    ):
        response, json_data = self.get_response(
            application_client,
            ApplicationMasterTestData.BOTH_TRUE_QUERY_PARAMS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_NOT_FOUND,
        )

        assert json_data["success"] is False
        assert json_data["errorCode"] == (
            ApplicationMasterTestData.ERROR_CODE_NO_RECORDS
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_both_flags_false_returns_404(
        self,
        application_client,
    ):
        response, json_data = self.get_response(
            application_client,
            ApplicationMasterTestData.BOTH_FALSE_QUERY_PARAMS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_NOT_FOUND,
        )

        assert json_data["success"] is False
        assert json_data["errorCode"] == (
            ApplicationMasterTestData.ERROR_CODE_NO_RECORDS
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_invalid_query_values_returns_error(
        self,
        application_client,
    ):
        response = application_client.get(
            ApplicationMasterTestData.ENDPOINT_APPLICATIONS,
            params=(
                ApplicationMasterTestData
                .INVALID_QUERY_PARAMS
            ),
        )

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
    @pytest.mark.positive
    @pytest.mark.validation
    def test_missing_query_params_returns_all_applications(
        self,
        application_client,
    ):
        response = application_client.get(
            ApplicationMasterTestData.ENDPOINT_APPLICATIONS,
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is True
        assert isinstance(json_data["data"], list)
        assert len(json_data["data"]) > 0

        for item in json_data["data"]:
            for field in (
                ApplicationMasterTestData
                .EXPECTED_APPLICATION_FIELDS
            ):
                assert field in item, (
                    f"Expected field '{field}' missing from "
                    f"application ID {item.get('id')}"
                )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_unknown_query_parameter_is_ignored(
        self,
        application_client,
    ):
        response = application_client.get(
            ApplicationMasterTestData.ENDPOINT_APPLICATIONS,
            params={
                "unknownParameter": "true",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            ApplicationMasterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is True
        assert isinstance(json_data["data"], list)
        assert len(json_data["data"]) > 0

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_without_authorization_returns_401_or_403(
        self,
    ):
        client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        try:
            response = client.get(
                ApplicationMasterTestData.ENDPOINT_APPLICATIONS,
                params=(
                    ApplicationMasterTestData
                    .BULKPRO_QUERY_PARAMS
                ),
            )

            ResponseValidator.validate_status_code(
                response,
                ApplicationMasterTestData
                .EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )

        finally:
            client.close()