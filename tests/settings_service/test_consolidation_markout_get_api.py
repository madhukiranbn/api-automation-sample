"""
Test cases for GET Consolidation Markout Settings API.

GET /api/settings/consolidation/markout

Base URL:
config.base_url_settings_qa
https://pickpro-settings-service-qa.azurewebsites.net
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.consolidation_test_data import (
    ConsolidationTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def markout_get_client() -> APIClient:
    """Create authenticated direct Settings Service API client."""
    client = APIClient(
        base_url=config.base_url_settings_qa,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.mark.endpoint(
    "GET /api/settings/consolidation/markout"
)
class TestGetConsolidationMarkoutAPI:
    """Tests for GET /api/settings/consolidation/markout."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_markout_returns_200(
        self,
        markout_get_client,
        performance_threshold_standard,
    ):
        """Positive/Smoke: Valid request returns HTTP 200."""
        response = markout_get_client.get(
            ConsolidationTestData.ENDPOINT_GET_CONSOLIDATION_MARKOUT,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is True
        assert isinstance(json_data["data"], dict)
        assert json_data["message"] is None
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_markout_response_structure(
        self,
        markout_get_client,
    ):
        """Validate the top-level response envelope."""
        response = markout_get_client.get(
            ConsolidationTestData.ENDPOINT_GET_CONSOLIDATION_MARKOUT,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        for field in ConsolidationTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected top-level field '{field}' is missing"
            )

        assert isinstance(json_data["success"], bool)
        assert isinstance(json_data["data"], dict)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_markout_expected_fields_present(
        self,
        markout_get_client,
    ):
        """Validate that all expected Markout fields are returned."""
        response = markout_get_client.get(
            ConsolidationTestData.ENDPOINT_GET_CONSOLIDATION_MARKOUT,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )
        data = json_data["data"]

        for field in ConsolidationTestData.EXPECTED_MARKOUT_FIELDS:
            assert field in data, (
                f"Expected Markout field '{field}' is missing"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_markout_field_types(
        self,
        markout_get_client,
    ):
        """Validate the data types of Markout fields."""
        response = markout_get_client.get(
            ConsolidationTestData.ENDPOINT_GET_CONSOLIDATION_MARKOUT,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )
        data = json_data["data"]

        assert isinstance(
            data["defaultViewType"],
            str,
        ), "defaultViewType should be a string"

        for field in ConsolidationTestData.MARKOUT_BOOLEAN_FIELDS:
            assert isinstance(data[field], bool), (
                f"Markout field '{field}' should be boolean, "
                f"got {type(data[field]).__name__}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_consolidation_markout_default_view_type_is_valid(
        self,
        markout_get_client,
    ):
        """defaultViewType must contain one of the supported values."""
        response = markout_get_client.get(
            ConsolidationTestData.ENDPOINT_GET_CONSOLIDATION_MARKOUT,
        )

        ResponseValidator.validate_status_code(
            response,
            ConsolidationTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )
        actual_value = json_data["data"]["defaultViewType"]

        assert (
            actual_value
            in ConsolidationTestData.MARKOUT_DEFAULT_VIEW_TYPE_VALUES
        ), (
            f"Unexpected defaultViewType '{actual_value}'. "
            "Expected one of: "
            f"{ConsolidationTestData.MARKOUT_DEFAULT_VIEW_TYPE_VALUES}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_consolidation_markout_without_auth_returns_401(
        self,
    ):
        """Security: Request without authentication returns 401/403."""
        client = APIClient(
            base_url=config.base_url_settings_qa,
        )
        client.session.headers.pop(
            "Authorization",
            None,
        )

        try:
            response = client.get(
                ConsolidationTestData
                .ENDPOINT_GET_CONSOLIDATION_MARKOUT,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    ConsolidationTestData.STATUS_UNAUTHORIZED,
                    ConsolidationTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()