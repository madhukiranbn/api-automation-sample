"""
Test cases for Release Order API.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.create_order_test_data import CreateOrderTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def order_service_client() -> APIClient:
    """Create Order Service API client."""
    client = APIClient(base_url=config.base_url)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def created_order_number(order_service_client) -> str:
    """Create order and return order number."""
    payload = CreateOrderTestData.get_valid_create_order_payload()

    response = order_service_client.post(
        CreateOrderTestData.ENDPOINT_CREATE_ORDER,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        response,
        [
            CreateOrderTestData.STATUS_CREATED,
            CreateOrderTestData.STATUS_OK,
        ],
    )

    return payload["orderNumber"]


class TestReleaseOrderAPI:
    """Tests for POST /api/orders/release."""

    ENDPOINT_RELEASE_ORDER = "/api/orders/release"

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_release_order_with_allow_partial_true_returns_success(
        self,
        order_service_client,
        created_order_number,
        performance_threshold_standard,
    ):
        payload = {
            "allowPartialRelease": True,
            "orderNumber": created_order_number,
        }

        response = order_service_client.post(
            self.ENDPOINT_RELEASE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is True
        assert json_data["message"] == "Order released successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_release_order_with_allow_partial_false_returns_success(
        self,
        order_service_client,
        created_order_number,
    ):
        payload = {
            "allowPartialRelease": False,
            "orderNumber": created_order_number,
        }

        response = order_service_client.post(
            self.ENDPOINT_RELEASE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is True
        assert json_data["message"] == "Order released successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_release_order_response_structure(
        self,
        order_service_client,
        created_order_number,
    ):
        payload = {
            "allowPartialRelease": True,
            "orderNumber": created_order_number,
        }

        response = order_service_client.post(
            self.ENDPOINT_RELEASE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert "success" in json_data
        assert "data" in json_data
        assert "message" in json_data
        assert "errorCode" in json_data

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_release_order_with_invalid_order_number_returns_404(
        self,
        order_service_client,
    ):
        payload = {
            "allowPartialRelease": True,
            "orderNumber": "INVALID_ORDER_123",
        }

        response = order_service_client.post(
            self.ENDPOINT_RELEASE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["data"] is False
        assert json_data["message"] == "Order 'INVALID_ORDER_123' not found."
        assert json_data["errorCode"] == "ORDER_NOT_FOUND"

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_release_order_with_blank_order_number_returns_400_or_404(
        self,
        order_service_client,
    ):
        payload = {
            "allowPartialRelease": True,
            "orderNumber": "",
        }

        response = order_service_client.post(
            self.ENDPOINT_RELEASE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["status"] == 400
        assert "OrderNumber" in json_data["errors"]
        assert "The OrderNumber field is required." in json_data["errors"]["OrderNumber"]
        assert "OrderNumber must not be empty." in json_data["errors"]["OrderNumber"]

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_release_order_without_order_number_returns_400(
        self,
        order_service_client,
    ):
        payload = {
            "allowPartialRelease": True,
        }

        response = order_service_client.post(
            self.ENDPOINT_RELEASE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["status"] == 400
        assert "OrderNumber" in json_data["errors"]
        assert "The OrderNumber field is required." in json_data["errors"]["OrderNumber"]

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_release_order_with_null_order_number_returns_400(
        self,
        order_service_client,
    ):
        payload = {
            "allowPartialRelease": True,
            "orderNumber": None,
        }

        response = order_service_client.post(
            self.ENDPOINT_RELEASE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["status"] == 400
        assert "OrderNumber" in json_data["errors"]
        assert "The OrderNumber field is required." in json_data["errors"]["OrderNumber"]

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_release_order_with_no_body_returns_400(
        self,
        order_service_client,
    ):
        response = order_service_client.post(
            self.ENDPOINT_RELEASE_ORDER,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_release_same_order_again_returns_400(
        self,
        order_service_client,
        created_order_number,
    ):
        payload = {
            "allowPartialRelease": False,
            "orderNumber": created_order_number,
        }

        first_response = order_service_client.post(
            self.ENDPOINT_RELEASE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            first_response,
            CreateOrderTestData.STATUS_OK,
        )

        first_json = ResponseValidator.validate_json_response(first_response)

        assert first_json["success"] is True
        assert first_json["data"] is True
        assert first_json["message"] == "Order released successfully."
        assert first_json["errorCode"] is None

        second_response = order_service_client.post(
            self.ENDPOINT_RELEASE_ORDER,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            second_response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

        second_json = ResponseValidator.validate_json_response(second_response)

        assert second_json["success"] is False
        assert second_json["data"] is False
        assert second_json["errorCode"] == "INVALID_STATE_TRANSITION"
        assert (
            second_json["message"]
            == f"Order '{created_order_number}' is not in Pending state "
            "and cannot be released."
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_release_order_without_auth_returns_401(
        self,
        created_order_number,
    ):
        client = APIClient(
            base_url=config.base_url,
            headers={"Authorization": ""},
        )

        payload = {
            "allowPartialRelease": True,
            "orderNumber": created_order_number,
        }

        try:
            response = client.post(
                self.ENDPOINT_RELEASE_ORDER,
                json=payload,
            )

            ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_UNAUTHORIZED,
        )
        finally:
            client.close()