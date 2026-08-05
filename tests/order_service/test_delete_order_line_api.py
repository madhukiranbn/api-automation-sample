"""
Test cases for Delete Order Line API.
"""

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.add_order_line_test_data import AddOrderLineTestData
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


def get_delete_order_line_endpoint(order_id: str, line_id: str) -> str:
    """Return delete order line endpoint."""
    return f"/api/orders/{order_id}/lines/{line_id}"


@pytest.fixture(scope="function")
def created_order_with_line(order_service_client) -> dict:
    """Create order and return order ID and order line ID."""
    payload = CreateOrderTestData.get_valid_create_order_payload()

    create_response = order_service_client.post(
        CreateOrderTestData.ENDPOINT_CREATE_ORDER,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        create_response,
        [
            CreateOrderTestData.STATUS_CREATED,
            CreateOrderTestData.STATUS_OK,
        ],
    )

    create_json = ResponseValidator.validate_json_response(create_response)
    order_id = create_json["data"]

    get_response = order_service_client.get(
        f"/api/orders/{order_id}",
    )

    ResponseValidator.validate_status_code(
        get_response,
        CreateOrderTestData.STATUS_OK,
    )

    get_json = ResponseValidator.validate_json_response(get_response)

    assert len(get_json["data"]["lines"]) > 0, "Order line should be present"

    order_line = get_json["data"]["lines"][0]

    return {
        "order_id": order_id,
        "order_line_id": order_line["id"],
        "order_line": order_line,
    }


class TestDeleteOrderLineAPI:
    """Tests for DELETE /api/orders/{orderId}/lines/{lineId}."""

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_order_line_returns_success(
        self,
        order_service_client,
        created_order_with_line,
        performance_threshold_standard,
    ):
        endpoint = get_delete_order_line_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.delete(endpoint)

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
        assert json_data["data"] == created_order_with_line["order_line_id"]
        assert json_data["message"] == "Order line deleted successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_order_line_response_structure(
        self,
        order_service_client,
        created_order_with_line,
    ):
        endpoint = get_delete_order_line_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.delete(endpoint)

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
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_same_order_line_again_returns_not_found(
        self,
        order_service_client,
        created_order_with_line,
    ):
        endpoint = get_delete_order_line_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        first_response = order_service_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            first_response,
            CreateOrderTestData.STATUS_OK,
        )

        second_response = order_service_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            second_response,
            [
                AddOrderLineTestData.STATUS_NOT_FOUND,
                AddOrderLineTestData.STATUS_BAD_REQUEST,
            ],
        )

        json_data = ResponseValidator.validate_json_response(second_response)

        assert json_data["success"] is False
        assert json_data["data"] == "00000000-0000-0000-0000-000000000000"
        assert (
            json_data["message"]
            == f"Order line {created_order_with_line['order_line_id']} not found."
        )
        assert json_data["errorCode"] == "ORDER_LINE_NOT_FOUND"

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_order_line_with_invalid_order_id_returns_400_or_404(
        self,
        order_service_client,
        created_order_with_line,
    ):
        endpoint = get_delete_order_line_endpoint(
            str(uuid4()),
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                AddOrderLineTestData.STATUS_NOT_FOUND,
                AddOrderLineTestData.STATUS_BAD_REQUEST,
                AddOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_order_line_with_invalid_line_id_returns_400_or_404(
        self,
        order_service_client,
        created_order_with_line,
    ):
        endpoint = get_delete_order_line_endpoint(
            created_order_with_line["order_id"],
            str(uuid4()),
        )

        response = order_service_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            response,
            [
                AddOrderLineTestData.STATUS_NOT_FOUND,
                AddOrderLineTestData.STATUS_BAD_REQUEST,
                AddOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_order_line_without_auth_returns_401(
        self,
        created_order_with_line,
    ):
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        endpoint = get_delete_order_line_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        try:
            response = client.delete(endpoint)

            ResponseValidator.validate_status_code(
                response,
                [
                    AddOrderLineTestData.STATUS_UNAUTHORIZED,
                    AddOrderLineTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()