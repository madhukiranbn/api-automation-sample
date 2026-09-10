"""
Test cases for DELETE /api/orders/bulk-delete API.

Current Swagger KEY: order|DELETE|/api/orders/bulk-delete
Backend: OrdersController.BulkDeleteOrders([FromBody] BulkDeleteOrdersRequest request)
  -> IOrderService.BulkDeleteOrdersAsync()
  -> ApiResponse<IReadOnlyList<Guid>>

Request body: BulkDeleteOrdersRequest
  { Items: [ { OrderId:guid, OrderLineIds:guid[] } ] }
  When OrderLineIds is empty: all lines for that order are deleted.
  Must contain at least one entry (NO_ORDERS_PROVIDED -> 400 if empty).

Response: ApiResponse<IReadOnlyList<Guid>>
  { success:true, data:[orderId,...], message, errorCode }

Error codes (from BulkDeleteOrders controller):
  ORDER_NOT_FOUND        -> 404
  ORDER_LINE_NOT_FOUND   -> 404
  NO_ORDERS_PROVIDED     -> 400
  ORDER_ID_REQUIRED      -> 400
  ORDER_LINE_ID_REQUIRED -> 400
  ORDER_LINE_MISMATCH    -> 400

Developer scenarios (OrdersControllerTests.cs):
  BulkDeleteOrders_WhenServiceReturnsSuccess_ReturnsOk       -> H
  BulkDeleteOrders_WhenOrderNotFound_ReturnsNotFound         -> N (ORDER_NOT_FOUND -> 404)
  BulkDeleteOrders_WhenNoOrdersProvided_ReturnsBadRequest    -> V (NO_ORDERS_PROVIDED -> 400)
  BulkDeleteOrders_WhenOrderLineNotFound_ReturnsNotFound     -> N (ORDER_LINE_NOT_FOUND -> 404)

Prerequisites: automation-owned order created via POST /api/orders/OrderManager/ottemp.
Cleanup: automation-owned orders are deleted by the test when applicable,
with best-effort fixture teardown cleanup as a safety net.
Persistence verification: second DELETE of same id returns 404 (ORDER_NOT_FOUND).

Coverage: H, S, P (deleted order returns 404 on second attempt), N (non-existing id), V (empty Items), A (auth), X (cleanup via delete).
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
    """Create Order Service API client with a dynamic bearer token."""
    client = APIClient(base_url=config.base_url)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def created_order_id(order_service_client) -> str:
    """Create an automation-owned order and clean it up after the test."""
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

    json_data = ResponseValidator.validate_json_response(response)

    data = json_data["data"]
    order_id = data["id"] if isinstance(data, dict) else data

    yield order_id

    # Best-effort cleanup only for the automation-owned order.
    try:
        order_service_client.delete(
            "/api/orders/bulk-delete",
            json={
                "items": [
                    {
                        "orderId": order_id,
                        "orderLineIds": [],
                    }
                ]
            },
        )
    except Exception:
        pass


class TestBulkDeleteOrdersAPI:
    """Tests for DELETE /api/orders/bulk-delete."""

    ENDPOINT = "/api/orders/bulk-delete"

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulk_delete_single_order_returns_success(
        self,
        order_service_client,
        created_order_id,
        performance_threshold_standard,
    ):
        """H: bulk-delete 1 automation-owned order returns 200 with deleted id in data list."""
        payload = {
            "items": [
                {
                    "orderId": created_order_id,
                    "orderLineIds": [],
                }
            ]
        }

        response = order_service_client.delete(
            self.ENDPOINT,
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
        assert json_data["errorCode"] is None
        assert isinstance(json_data["data"], list)
        assert created_order_id in json_data["data"]

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulk_delete_response_structure(
        self,
        order_service_client,
        created_order_id,
    ):
        """S: response envelope matches ApiResponse<IReadOnlyList<Guid>> contract."""
        payload = {
            "items": [
                {
                    "orderId": created_order_id,
                    "orderLineIds": [],
                }
            ]
        }

        response = order_service_client.delete(self.ENDPOINT, json=payload)

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert "success" in json_data
        assert "data" in json_data
        assert "message" in json_data
        assert "errorCode" in json_data
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulk_delete_same_order_twice_returns_not_found(
        self,
        order_service_client,
        created_order_id,
    ):
        """X: delete automation-owned order, then delete again -> 404 ORDER_NOT_FOUND.
        Verifies the order is truly gone after the first delete.
        """
        payload = {
            "items": [
                {
                    "orderId": created_order_id,
                    "orderLineIds": [],
                }
            ]
        }

        first_response = order_service_client.delete(
            self.ENDPOINT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            first_response,
            CreateOrderTestData.STATUS_OK,
        )

        first_json = ResponseValidator.validate_json_response(first_response)

        assert first_json["success"] is True

        second_response = order_service_client.delete(
            self.ENDPOINT,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            second_response,
            CreateOrderTestData.STATUS_NOT_FOUND,
        )

        second_json = ResponseValidator.validate_json_response(second_response)

        assert second_json["success"] is False
        assert second_json["errorCode"] == "ORDER_NOT_FOUND"

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulk_delete_with_non_existing_order_id_returns_404(
        self,
        order_service_client,
    ):
        """N: non-existing orderId -> 404 ORDER_NOT_FOUND.
        Developer scenario: BulkDeleteOrders_WhenOrderNotFound_ReturnsNotFound.
        """
        payload = {
            "items": [
                {
                    "orderId": str(uuid4()),
                    "orderLineIds": [],
                }
            ]
        }

        response = order_service_client.delete(self.ENDPOINT, json=payload)

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["errorCode"] == "ORDER_NOT_FOUND"

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulk_delete_with_empty_items_returns_400(
        self,
        order_service_client,
    ):
        """V: empty Items list -> 400 NO_ORDERS_PROVIDED.
        Developer scenario: BulkDeleteOrders_WhenNoOrdersProvided_ReturnsBadRequest.
        """
        payload = {"items": []}

        response = order_service_client.delete(self.ENDPOINT, json=payload)

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False
        assert json_data["errorCode"] == "NO_ORDERS_PROVIDED"

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulk_delete_with_no_body_returns_400(
        self,
        order_service_client,
    ):
        """V: no body -> 400/415."""
        response = order_service_client.delete(self.ENDPOINT, json=None)

        ResponseValidator.validate_status_code(
            response,
            [
                CreateOrderTestData.STATUS_BAD_REQUEST,
                CreateOrderTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_bulk_delete_without_auth_returns_401(self):
        """A: no bearer token -> 401/403."""
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.delete(
                self.ENDPOINT,
                json={
                    "items": [
                        {
                            "orderId": str(uuid4()),
                            "orderLineIds": [],
                        }
                    ]
                },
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
