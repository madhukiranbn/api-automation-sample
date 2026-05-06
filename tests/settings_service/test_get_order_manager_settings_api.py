"""
Test cases for Settings Service API endpoints.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from test_data.settings_service.order_manager_settings_test_data import SettingsAPITestData
from utils.logger import get_logger
from utils.validators import ResponseValidator

logger = get_logger(__name__)


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create Settings Service API client."""
    client = APIClient(base_url=config.base_url_settings_qa)

    if config.settings_auth_token:
        client.set_auth_token(config.settings_auth_token)

    yield client
    client.close()


class TestOrderManagerSettings:
    """Tests for Order Manager Settings API."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    def test_get_order_manager_settings_returns_200(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        response = settings_client.get(SettingsAPITestData.ENDPOINT_ORDER_MANAGER)

        ResponseValidator.validate_status_code(response, SettingsAPITestData.STATUS_OK)
        ResponseValidator.validate_content_type(response, "application/json")
        ResponseValidator.validate_response_time(response, performance_threshold_fast)
        ResponseValidator.validate_json_response(response)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    def test_get_order_manager_settings_response_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(SettingsAPITestData.ENDPOINT_ORDER_MANAGER)

        ResponseValidator.validate_status_code(response, SettingsAPITestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        for field in SettingsAPITestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected field '{field}' not found. "
                f"Actual fields: {list(json_data.keys())}"
            )

        assert isinstance(json_data["success"], bool)
        assert json_data["data"] is not None

    @pytest.mark.api
    @pytest.mark.get
    def test_get_order_manager_settings_success_flag_is_true(
        self,
        settings_client,
    ):
        response = settings_client.get(SettingsAPITestData.ENDPOINT_ORDER_MANAGER)

        ResponseValidator.validate_status_code(response, SettingsAPITestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)

        assert json_data.get("success") is True

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.performance
    def test_get_order_manager_settings_performance(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        response = settings_client.get(SettingsAPITestData.ENDPOINT_ORDER_MANAGER)

        ResponseValidator.validate_status_code(response, SettingsAPITestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_fast)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    def test_get_order_manager_settings_without_auth_returns_401(self):
        client = APIClient(
            base_url=config.base_url_settings_qa,
            headers={"Authorization": ""},
        )

        try:
            response = client.get(SettingsAPITestData.ENDPOINT_ORDER_MANAGER)

            ResponseValidator.validate_status_code(
                response,
                [
                    SettingsAPITestData.STATUS_UNAUTHORIZED,
                    SettingsAPITestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.parametrize(
        "token",
        [
            SettingsAPITestData.INVALID_TOKENS["empty_token"],
            SettingsAPITestData.INVALID_TOKENS["no_bearer_prefix"],
            SettingsAPITestData.INVALID_TOKENS["wrong_signature"],
        ],
    )
    def test_get_order_manager_settings_with_invalid_token_returns_401(
        self,
        token,
    ):
        client = APIClient(
            base_url=config.base_url_settings_qa,
            headers={"Authorization": token},
        )

        try:
            response = client.get(SettingsAPITestData.ENDPOINT_ORDER_MANAGER)

            ResponseValidator.validate_status_code(
                response,
                [
                    SettingsAPITestData.STATUS_UNAUTHORIZED,
                    SettingsAPITestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

    @pytest.mark.api
    @pytest.mark.get
    def test_get_order_manager_settings_invalid_endpoint_returns_404(
        self,
        settings_client,
    ):
        response = settings_client.get(SettingsAPITestData.ENDPOINT_INVALID)

        ResponseValidator.validate_status_code(
            response,
            SettingsAPITestData.STATUS_NOT_FOUND,
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    def test_get_order_manager_settings_no_sql_error_in_response(
        self,
        settings_client,
    ):
        response = settings_client.get(SettingsAPITestData.ENDPOINT_ORDER_MANAGER)

        ResponseValidator.validate_status_code(response, SettingsAPITestData.STATUS_OK)
        ResponseValidator.validate_no_sql_injection(response)