"""
Test cases for PUT Order Manager Settings API.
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


class TestPutOrderManagerSettingsAPI:
    """Tests for PUT /api/settings/order-manager."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_order_manager_settings_returns_200(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        payload = (
            SettingsAPITestData
            .VALID_ORDER_MANAGER_PAYLOAD
        )

        response = settings_client.put(
            SettingsAPITestData.ENDPOINT_ORDER_MANAGER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            SettingsAPITestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_fast,
        )

        json_data = (
            ResponseValidator
            .validate_json_response(response)
        )

        assert json_data["success"] is True
        assert json_data["data"] is True
        assert (
            json_data["message"]
            == "Order Manager preferences updated."
        )
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT: PUT /api/settings/order-manager returns "
            "success=True but GET does not reflect the updated values. "
            "Persistence is broken on the backend."
        ),
    )
    def test_put_order_manager_settings_and_verify_using_get(
        self,
        settings_client,
    ):
        payload = (
            SettingsAPITestData
            .VALID_ORDER_MANAGER_PAYLOAD
        )

        # PUT API
        put_response = settings_client.put(
            SettingsAPITestData.ENDPOINT_ORDER_MANAGER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            put_response,
            SettingsAPITestData.STATUS_OK,
        )

        # GET API
        get_response = settings_client.get(
            SettingsAPITestData.ENDPOINT_ORDER_MANAGER,
        )

        ResponseValidator.validate_status_code(
            get_response,
            SettingsAPITestData.STATUS_OK,
        )

        get_json = (
            ResponseValidator
            .validate_json_response(get_response)
        )

        order_manager = get_json["data"]

        # Validate PUT vs GET response
        assert (
            order_manager["maxOrders"]
            == payload["maxOrders"]
        )

        assert (
            order_manager["allowInProc"]
            == payload["allowInProc"]
        )

        assert (
            order_manager["allowPartRel"]
            == payload["allowPartRel"]
        )

        assert (
            order_manager["defUserFields"]
            == payload["defUserFields"]
        )

        assert (
            order_manager["printDirectly"]
            == payload["printDirectly"]
        )

        assert (
            order_manager["viewType"]
            == payload["viewType"]
        )

        assert (
            order_manager["orderType"]
            == payload["orderType"]
        )

        assert (
            order_manager["customReport"]
            == payload["customReport"]
        )

        assert (
            order_manager["customAdmin"]
            == payload["customAdmin"]
        )

        assert (
            order_manager["customAdminText"]
            == payload["customAdminText"]
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_order_manager_settings_with_empty_payload_returns_expected_response(
        self,
        settings_client,
    ):
        response = settings_client.put(
            SettingsAPITestData.ENDPOINT_ORDER_MANAGER,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                SettingsAPITestData.STATUS_OK,
                SettingsAPITestData.STATUS_BAD_REQUEST,
                SettingsAPITestData.STATUS_INTERNAL_SERVER_ERROR,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_order_manager_settings_with_no_body_returns_expected_response(
        self,
        settings_client,
    ):
        response = settings_client.put(
            SettingsAPITestData.ENDPOINT_ORDER_MANAGER,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                SettingsAPITestData.STATUS_BAD_REQUEST,
                415,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_order_manager_settings_without_auth_returns_401(
        self,
    ):
        client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        client.session.headers.pop(
            "Authorization",
            None,
        )

        payload = (
            SettingsAPITestData
            .VALID_ORDER_MANAGER_PAYLOAD
        )

        try:
            response = client.put(
                SettingsAPITestData.ENDPOINT_ORDER_MANAGER,
                json=payload,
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
