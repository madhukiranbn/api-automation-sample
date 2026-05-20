"""
Test cases for GET /api/orders API.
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
def created_order(order_service_client) -> dict:
    """Create order and return order details."""
    payload = CreateOrderTestData.get_valid_create_order_payload()
    payload["sourceId"] = 2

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

    return {
        "order_id": json_data["data"],
        "order_number": payload["orderNumber"],
        "client_customer_id": payload["clientCustomerId"].lower(),
        "source_id": payload["sourceId"],
        "type_id": payload["typeId"],
    }


class TestGetOrdersAPI:
    """Tests for GET /api/orders."""

    ENDPOINT_GET_ORDERS = "/api/orders"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    def test_get_orders_without_filters_returns_200(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
        response = order_service_client.get(
            self.ENDPOINT_GET_ORDERS,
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
        assert "data" in json_data
        assert "items" in json_data["data"]
        assert isinstance(json_data["data"]["items"], list)

    @pytest.mark.api
    @pytest.mark.get
    def test_get_orders_response_structure(
        self,
        order_service_client,
    ):
        response = order_service_client.get(
            self.ENDPOINT_GET_ORDERS,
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

        assert "totalCount" in json_data["data"]
        assert "filteredCount" in json_data["data"]
        assert "startRow" in json_data["data"]
        assert "endRow" in json_data["data"]
        assert "items" in json_data["data"]

    @pytest.mark.api
    @pytest.mark.get
    def test_get_orders_by_order_number_returns_matching_order(
        self,
        order_service_client,
        created_order,
    ):
        response = order_service_client.get(
            self.ENDPOINT_GET_ORDERS,
            params={
                "OrderNumber": created_order["order_number"],
            },
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["filteredCount"] >= 1

        order_numbers = [
            item["orderNumber"]
            for item in json_data["data"]["items"]
        ]

        assert created_order["order_number"] in order_numbers

    @pytest.mark.api
    @pytest.mark.get
    def test_get_orders_by_source_id_returns_matching_orders(
        self,
        order_service_client,
        created_order,
    ):
        response = order_service_client.get(
            self.ENDPOINT_GET_ORDERS,
            params={
                "SourceId": created_order["source_id"],
            },
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["items"], list)

        for item in json_data["data"]["items"]:
            assert item["sourceId"] == created_order["source_id"]

    @pytest.mark.api
    @pytest.mark.get
    def test_get_orders_by_client_customer_id_returns_matching_orders(
        self,
        order_service_client,
        created_order,
    ):
        response = order_service_client.get(
            self.ENDPOINT_GET_ORDERS,
            params={
                "ClientCustomerId": created_order["client_customer_id"],
            },
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["items"], list)

        for item in json_data["data"]["items"]:
            assert (
                item["clientCustomerId"]
                == created_order["client_customer_id"]
            )

    @pytest.mark.api
    @pytest.mark.get
    def test_get_orders_with_pagination_returns_limited_records(
        self,
        order_service_client,
    ):
        response = order_service_client.get(
            self.ENDPOINT_GET_ORDERS,
            params={
                "StartRow": 0,
                "EndRow": 5,
            },
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["startRow"] == 0
        assert json_data["data"]["endRow"] == 5
        assert len(json_data["data"]["items"]) <= 5

    @pytest.mark.api
    @pytest.mark.get
    def test_get_orders_with_invalid_order_number_returns_empty_result(
        self,
        order_service_client,
    ):
        response = order_service_client.get(
            self.ENDPOINT_GET_ORDERS,
            params={
                "OrderNumber": "INVALID_ORDER_NUMBER_999",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["items"], list)
        assert json_data["data"]["filteredCount"] == 0

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    def test_get_orders_without_auth_returns_401(
        self,
    ):
        client = APIClient(
            base_url=config.base_url,
        )

        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                self.ENDPOINT_GET_ORDERS,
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