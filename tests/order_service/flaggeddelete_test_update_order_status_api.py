"""
Test cases for Update Order Status API.
"""

from uuid import uuid4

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
def created_order_id(order_service_client) -> str:
    """Create order and return order ID."""
    payload = CreateOrderTestData.get_valid_create_order_payload()
    payload["sourceId"] = 3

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

    json_data = ResponseValidator.validate_json_response(response)

    # POST /api/orders/OrderManager/ottemp returns data={"id":"...", "lines":[...]}
    # Extract only the UUID string -- never interpolate a dict into a URL path param.
    order_data = json_data["data"]
    if isinstance(order_data, dict):
        return order_data["id"]
    return order_data


class TestUpdateOrderStatusAPI:
    """Tests for PUT /api/orders/{id}/status."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_order_status_to_in_progress_returns_200(
        self,
        order_service_client,
        created_order_id,
        performance_threshold_standard,
    ):
        payload = {
            "orderStatus": 2,
            "reason": "T1",
        }

        response = order_service_client.put(
            f"/api/orders/{created_order_id}/status",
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
        assert json_data["data"]["id"] == created_order_id
        assert json_data["data"]["stateName"] == "In Progress"
        assert json_data["data"]["stateDescription"] == "In Progress"
        assert json_data["message"] == "Order status updated successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_order_status_to_complete_returns_200(
        self,
        order_service_client,
        created_order_id,
    ):
        payload = {
            "orderStatus": 3,
            "reason": "T1",
        }

        response = order_service_client.put(
            f"/api/orders/{created_order_id}/status",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["id"] == created_order_id
        assert json_data["data"]["stateName"] == "Complete"
        assert json_data["data"]["stateDescription"] == "Complete"
        assert json_data["message"] == "Order status updated successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_order_status_response_structure(
        self,
        order_service_client,
        created_order_id,
    ):
        payload = {
            "orderStatus": 2,
            "reason": "T1",
        }

        response = order_service_client.put(
            f"/api/orders/{created_order_id}/status",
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
        assert "id" in json_data["data"]
        assert "stateName" in json_data["data"]
        assert "stateDescription" in json_data["data"]

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_status_with_invalid_order_id_returns_400_or_404(
        self,
        order_service_client,
    ):
        payload = {
            "orderStatus": 2,
            "reason": "T1",
        }

        response = order_service_client.put(
            "/api/orders/invalid-order-id/status",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                CreateOrderTestData.STATUS_BAD_REQUEST,
                CreateOrderTestData.STATUS_NOT_FOUND,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_status_with_non_existing_order_id_returns_500(
        self,
        order_service_client,
    ):
        payload = {
            "orderStatus": 2,
            "reason": "T1",
        }

        response = order_service_client.put(
            f"/api/orders/{str(uuid4())}/status",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_INTERNAL_SERVER_ERROR,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert (
            json_data["message"]
            == "An unexpected error occurred. Please try again or contact support."
        )
        assert json_data["errorCode"] == "INTERNAL_ERROR"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_status_with_invalid_status_returns_500(
        self,
        order_service_client,
        created_order_id,
    ):
        payload = {
            "orderStatus": 999,
            "reason": "Invalid status",
        }

        response = order_service_client.put(
            f"/api/orders/{created_order_id}/status",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_INTERNAL_SERVER_ERROR,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert (
            json_data["message"]
            == "An unexpected error occurred. Please try again or contact support."
        )
        assert json_data["errorCode"] == "INTERNAL_ERROR"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_status_without_order_status_returns_500(
        self,
        order_service_client,
        created_order_id,
    ):
        payload = {
            "reason": "Missing order status",
        }

        response = order_service_client.put(
            f"/api/orders/{created_order_id}/status",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_INTERNAL_SERVER_ERROR,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert (
            json_data["message"]
            == "An unexpected error occurred. Please try again or contact support."
        )
        assert json_data["errorCode"] == "INTERNAL_ERROR"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_status_with_no_body_returns_400(
        self,
        order_service_client,
        created_order_id,
    ):
        response = order_service_client.put(
            f"/api/orders/{created_order_id}/status",
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                CreateOrderTestData.STATUS_BAD_REQUEST,
                CreateOrderTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_order_status_without_auth_returns_401(
        self,
        created_order_id,
    ):
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        payload = {
            "orderStatus": 2,
            "reason": "T1",
        }

        try:
            response = client.put(
                f"/api/orders/{created_order_id}/status",
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    CreateOrderTestData.STATUS_UNAUTHORIZED,
                    CreateOrderTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
