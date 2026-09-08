"""
Test cases for GET Pod Setup API.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.pod_setup_test_data import (
    PodSetupTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create Settings Service API client."""
    client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


class TestGetPodSetupAPI:
    """Tests for GET /api/settings/system/pod-setup."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_pod_setup_returns_200(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        response = settings_client.get(
            PodSetupTestData.ENDPOINT_POD_SETUP,
        )

        ResponseValidator.validate_status_code(
            response,
            PodSetupTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_fast,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert "data" in json_data
        assert json_data["message"] is None
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_pod_setup_response_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(
            PodSetupTestData.ENDPOINT_POD_SETUP,
        )

        ResponseValidator.validate_status_code(
            response,
            PodSetupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in PodSetupTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_pod_setup_data_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(
            PodSetupTestData.ENDPOINT_POD_SETUP,
        )

        ResponseValidator.validate_status_code(
            response,
            PodSetupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        pod_setup = json_data["data"]

        for field in PodSetupTestData.EXPECTED_POD_SETUP_FIELDS:
            assert field in pod_setup

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_pod_setup_data_types(
        self,
        settings_client,
    ):
        response = settings_client.get(
            PodSetupTestData.ENDPOINT_POD_SETUP,
        )

        ResponseValidator.validate_status_code(
            response,
            PodSetupTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        pod_setup = json_data["data"]

        assert isinstance(pod_setup["orderSort"], str)
        assert isinstance(pod_setup["cartonFlowDisplay"], str)
        assert isinstance(pod_setup["autoDisplayImage"], bool)
        assert isinstance(pod_setup["osFieldNameRed"], str)
        assert isinstance(pod_setup["osTextRed"], str)
        assert isinstance(pod_setup["osFieldNameGreen"], str)
        assert isinstance(pod_setup["osTextGreen"], str)
        assert isinstance(pod_setup["osFieldNameBlue"], str)
        assert isinstance(pod_setup["osTextBlue"], str)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.performance
    def test_get_pod_setup_performance(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        response = settings_client.get(
            PodSetupTestData.ENDPOINT_POD_SETUP,
        )

        ResponseValidator.validate_status_code(
            response,
            PodSetupTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_fast,
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_pod_setup_without_auth_returns_401(self):
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                PodSetupTestData.ENDPOINT_POD_SETUP,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    PodSetupTestData.STATUS_UNAUTHORIZED,
                    PodSetupTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()