"""
Test cases for GET Order Manager Settings API.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.order_manager_settings_test_data import (
    SettingsAPITestData,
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


class TestGetOrderManagerSettingsAPI:
    """Tests for GET /api/settings/order-manager."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_manager_settings_returns_200(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        response = settings_client.get(
            SettingsAPITestData.ENDPOINT_ORDER_MANAGER,
        )

        ResponseValidator.validate_status_code(
            response,
            SettingsAPITestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_fast,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["message"] is None
        assert json_data["errorCode"] is None
        assert "data" in json_data

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_manager_settings_response_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(
            SettingsAPITestData.ENDPOINT_ORDER_MANAGER,
        )

        ResponseValidator.validate_status_code(
            response,
            SettingsAPITestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in SettingsAPITestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_manager_settings_data_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(
            SettingsAPITestData.ENDPOINT_ORDER_MANAGER,
        )

        ResponseValidator.validate_status_code(
            response,
            SettingsAPITestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        order_manager = json_data["data"]

        expected_fields = [
            "maxOrders",
            "allowInProc",
            "allowPartRel",
            "defUserFields",
            "printDirectly",
            "viewType",
            "orderType",
            "customReport",
            "customAdmin",
            "customAdminText",
        ]

        for field in expected_fields:
            assert field in order_manager

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_manager_settings_data_types(
        self,
        settings_client,
    ):
        response = settings_client.get(
            SettingsAPITestData.ENDPOINT_ORDER_MANAGER,
        )

        ResponseValidator.validate_status_code(
            response,
            SettingsAPITestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        order_manager = json_data["data"]

        assert isinstance(order_manager["maxOrders"], int)
        assert isinstance(order_manager["allowInProc"], bool)
        assert isinstance(order_manager["allowPartRel"], bool)
        assert isinstance(order_manager["defUserFields"], bool)
        assert isinstance(order_manager["printDirectly"], bool)
        assert isinstance(order_manager["viewType"], str)
        assert isinstance(order_manager["orderType"], str)
        assert (
            order_manager["customReport"] is None
            or isinstance(order_manager["customReport"], str)
        )
        assert (
            order_manager["customAdmin"] is None
            or isinstance(order_manager["customAdmin"], str)
        )
        assert (
            order_manager["customAdminText"] is None
            or isinstance(order_manager["customAdminText"], str)
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_order_manager_settings_without_auth_returns_401(self):
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                SettingsAPITestData.ENDPOINT_ORDER_MANAGER,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    SettingsAPITestData.STATUS_UNAUTHORIZED,
                    SettingsAPITestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()