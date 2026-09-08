"""
Test cases for GET System Company Info API.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.system_company_info_test_data import (
    SystemCompanyInfoTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create Settings Service API client."""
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


class TestGetSystemCompanyInfoAPI:
    """Tests for GET /api/settings/system/company-info."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_company_info_returns_200(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        response = settings_client.get(
            SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
        )

        ResponseValidator.validate_status_code(
            response,
            SystemCompanyInfoTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_fast,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        assert json_data["success"] is True
        assert "data" in json_data
        assert json_data["message"] is None
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_company_info_response_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(
            SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
        )

        ResponseValidator.validate_status_code(
            response,
            SystemCompanyInfoTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        for field in (
            SystemCompanyInfoTestData
            .EXPECTED_TOP_LEVEL_FIELDS
        ):
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_company_info_data_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(
            SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
        )

        ResponseValidator.validate_status_code(
            response,
            SystemCompanyInfoTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        company_info = json_data["data"]

        expected_fields = [
            "companyName",
            "address1",
            "city",
            "state",
            "earlyBreakTime",
            "earlyBreakDuration",
            "midBreakTime",
            "midBreakDuration",
            "lateBreakTime",
            "lateBreakDuration",
        ]

        for field in expected_fields:
            assert field in company_info

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_company_info_data_types(
        self,
        settings_client,
    ):
        response = settings_client.get(
            SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
        )

        ResponseValidator.validate_status_code(
            response,
            SystemCompanyInfoTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(
            response,
        )

        company_info = json_data["data"]

        assert isinstance(
            company_info["companyName"],
            str,
        )

        assert isinstance(
            company_info["address1"],
            str,
        )

        assert isinstance(
            company_info["city"],
            str,
        )

        assert isinstance(
            company_info["state"],
            str,
        )

        assert isinstance(
            company_info["earlyBreakTime"],
            str,
        )

        assert isinstance(
            company_info["earlyBreakDuration"],
            int,
        )

        assert isinstance(
            company_info["midBreakTime"],
            str,
        )

        assert isinstance(
            company_info["midBreakDuration"],
            int,
        )

        assert isinstance(
            company_info["lateBreakTime"],
            str,
        )

        assert isinstance(
            company_info["lateBreakDuration"],
            int,
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.performance
    def test_get_company_info_performance(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        response = settings_client.get(
            SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
        )

        ResponseValidator.validate_status_code(
            response,
            SystemCompanyInfoTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_fast,
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_company_info_without_auth_returns_401(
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
                SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    SystemCompanyInfoTestData.STATUS_UNAUTHORIZED,
                    SystemCompanyInfoTestData.STATUS_FORBIDDEN,
                ],
            )

        finally:
            client.close()