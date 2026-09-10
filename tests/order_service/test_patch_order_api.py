"""
Test cases for PATCH /api/orders/{id} API.

Current Swagger KEY: order|PATCH|/api/orders/{id}
Backend: OrdersController.PatchOrder(Guid id, PatchOrderRequest request)
  -> IOrderService.PatchOrderAsync()
  -> ApiResponse<OrderResponse>

Request: PatchOrderRequest { priority: int? } — ONLY priority is supported.
  NOTE_PP: Do NOT import assertions from old PUT /api/orders/{id} which accepted 10 fields.
  PATCH is a distinct current API that supports only priority updates.

Response: ApiResponse<OrderResponse>
  { success:true, data:{ id, orderNumber, priority, ... }, message, errorCode }

Error codes (from PatchOrderAsync):
  ORDER_NOT_FOUND        -> 404
  INVALID_ORDER_STATE    -> 409
  FOREIGN_KEY_VIOLATION  -> 422
  other                  -> 400

Developer scenarios (OrdersControllerTests.cs):
  PatchOrder_WhenServiceReturnsSuccess_ReturnsOk           -> H (priority=5)
  PatchOrder_WhenOrderNotFound_ReturnsNotFound             -> N (ORDER_NOT_FOUND -> 404)
  PatchOrder_WhenInvalidOrderState_ReturnsConflict         -> C (INVALID_ORDER_STATE -> 409)
  PatchOrder_WhenForeignKeyViolation_ReturnsUnprocessableEntity -> V (422)
  PatchOrder_WhenOtherError_ReturnsBadRequest              -> N (400)

Prerequisites: automation-owned order created via POST /api/orders/OrderManager/ottemp.
Cleanup: DELETE /api/orders/bulk-delete with 1-item list.
Persistence verification: GET /api/orders/by-number/{orderNumber} to confirm priority updated.

Coverage: H, S, P (priority persists via GET), N (non-existing id), V (invalid id format), A (auth), X (cleanup).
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
def created_order(order_service_client) -> dict:
    """
    Create an automation-owned order and yield:
    {order_id, order_number, original_priority}.

    Cleanup: bulk-delete the automation-owned order after the test.
    """
    payload = CreateOrderTestData.get_valid_create_order_payload()
    payload["priority"] = 3

    response = order_service_client.post(
        CreateOrderTestData.ENDPOINT_CREATE_ORDER,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        response,
        CreateOrderTestData.STATUS_CREATED,
    )

    json_data = ResponseValidator.validate_json_response(response)

    order_data = json_data["data"]
    assert isinstance(order_data, dict)
    assert order_data.get("id")

    order_id = order_data["id"]

    yield {
        "order_id": order_id,
        "order_number": payload["orderNumber"],
        "original_priority": 3,
    }

    # Best-effort cleanup of automation-owned data only.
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


class TestPatchOrderAPI:
    """Tests for PATCH /api/orders/{id} — priority-only partial update."""

    ENDPOINT_BULK_DELETE = "/api/orders/bulk-delete"
    ENDPOINT_BY_NUMBER = "/api/orders/by-number"

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_patch_order_priority_returns_success(
        self,
        order_service_client,
        created_order,
        performance_threshold_standard,
    ):
        """H: PATCH with valid priority returns 200 with updated order data."""
        order_id = created_order["order_id"]

        response = order_service_client.patch(
            f"/api/orders/{order_id}",
            json={"priority": 7},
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
        assert json_data["data"]["id"] == order_id
        # NOTE_PP: PATCH only updates priority — do not assert other fields.
        assert json_data["data"]["priority"] == 7

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_patch_order_response_structure(
        self,
        order_service_client,
        created_order,
    ):
        """S: response envelope + OrderResponse data shape match the Swagger contract."""
        order_id = created_order["order_id"]

        response = order_service_client.patch(
            f"/api/orders/{order_id}",
            json={"priority": 5},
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

        data = json_data["data"]
        assert "id" in data
        assert "orderNumber" in data
        assert "priority" in data

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_patch_order_priority_persists_via_get_by_number(
        self,
        order_service_client,
        created_order,
    ):
        """P: PATCH priority change is externally observable via GET /api/orders/by-number/{orderNumber}."""
        order_id = created_order["order_id"]
        order_number = created_order["order_number"]
        new_priority = 9

        patch_response = order_service_client.patch(
            f"/api/orders/{order_id}",
            json={"priority": new_priority},
        )

        ResponseValidator.validate_status_code(
            patch_response,
            CreateOrderTestData.STATUS_OK,
        )

        patch_json = ResponseValidator.validate_json_response(patch_response)
        assert patch_json["success"] is True
        assert patch_json["data"]["priority"] == new_priority

        # Verify persistence via GET by-number.
        get_response = order_service_client.get(
            f"{self.ENDPOINT_BY_NUMBER}/{order_number}",
        )

        ResponseValidator.validate_status_code(
            get_response,
            CreateOrderTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(get_response)
        assert get_json["success"] is True
        assert get_json["data"]["priority"] == new_priority

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_patch_order_with_non_existing_id_returns_404(
        self,
        order_service_client,
    ):
        """N: non-existing order id -> 404 (ORDER_NOT_FOUND).
        Developer scenario: PatchOrder_WhenOrderNotFound_ReturnsNotFound.
        """
        response = order_service_client.patch(
            f"/api/orders/{str(uuid4())}",
            json={"priority": 5},
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False
        assert json_data["errorCode"] == "ORDER_NOT_FOUND"

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_patch_order_with_invalid_id_format_returns_404(
        self,
        order_service_client,
    ):
        """V: invalid id format (non-guid) -> 400/404.
        Route constraint {id:guid} rejects non-GUID values.
        """
        response = order_service_client.patch(
            "/api/orders/invalid-order-id",
            json={"priority": 5},
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_NOT_FOUND,
        )

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_patch_order_with_null_priority_returns_success(
        self,
        order_service_client,
        created_order,
    ):
        """B: null priority is accepted (optional field — leaves priority unchanged)."""
        order_id = created_order["order_id"]

        response = order_service_client.patch(
            f"/api/orders/{order_id}",
            json={"priority": None},
        )

        # NOTE_PP: PatchOrderRequest.Priority is int? — null is valid (no-op update).
        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["id"] == order_id
        assert json_data["data"]["priority"] == created_order["original_priority"]
        assert json_data["message"] == "Order patched successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.patch
    @pytest.mark.security
    @pytest.mark.negative
    def test_patch_order_without_auth_returns_401(self):
        """A: no bearer token -> 401/403."""
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.patch(
                f"/api/orders/{str(uuid4())}",
                json={"priority": 5},
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    CreateOrderTestData.STATUS_UNAUTHORIZED
                ],
            )
        finally:
            client.close()
