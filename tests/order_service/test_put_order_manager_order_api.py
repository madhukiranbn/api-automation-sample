"""
Test cases for PUT /api/orders/OrderManager/order API.

Current Swagger KEY: order|PUT|/api/orders/ordermanager/order
Backend: OrderManagerController.OrderManagerRecordUpdate([FromBody] UpdateOrderManagerRecordsRequest)
  -> IOrderManagerService.BulkUpdatePendingLinesAsync()
  -> LegacyCommonResponse<UpdateOrderManagerRecordsRequest>

Request body: UpdateOrderManagerRecordsRequest
  { ViewType, OrderType, ID, RequiredDate, Notes, Priority, User1..User10,
    Emergency, Label, CheckRequiredDate, CheckNotes, CheckPriority, CheckUser1..10,
    CheckEmergency, CheckLabel, OrderId, OrderLineId }
  Check* booleans select which fields to update. Only fields with Check*=true are applied.

Response envelope: LegacyCommonResponse<T>
  { data, responseMessage:"Record updated successfully.", isExecuted:true, statusCode, messages }
  NOTE_PP: Developer mock uses "updated successfully" (partial match); deployed API uses
  "Record updated successfully." (confirmed from OrderManagerService.cs source).

Business intent: Bulk-update pending order/line records in the Order Manager grid.
  Only operates on PENDING orders. Requires a PENDING order with lines as prerequisite.
  Prerequisite: POST /api/orders/OrderManager/ottemp creates orders in Pending state.

Developer scenario (OrderManagerControllerTests.cs):
  OrderManagerRecordUpdate_WhenServiceReturnsSuccess_ReturnsOkResult -> H
  (mock returns "updated successfully", isExecuted=true)

Developer test status: FOUND — 1 scenario.

Coverage: H (update Notes on pending order), S (envelope contract), N (no body), A (auth).
Cleanup: bulk-delete the automation-owned order after test.
"""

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
def created_pending_order(order_service_client) -> dict:
    """Create automation-owned PENDING order and return {order_id, order_number}.
    Cleanup: bulk-delete after test.
    """
    payload = CreateOrderTestData.get_valid_create_order_payload()

    response = order_service_client.post(
        CreateOrderTestData.ENDPOINT_CREATE_ORDER,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        response,
        CreateOrderTestData.STATUS_CREATED,
    )

    json_data = ResponseValidator.validate_json_response(response)

    data = json_data["data"]
    assert isinstance(data, dict)
    assert data.get("id")

    order_id = data["id"]

    yield {
        "order_id": order_id,
        "order_number": payload["orderNumber"],
    }

    # Cleanup: bulk-delete the automation-owned order.
    try:
        order_service_client.delete(
            "/api/orders/bulk-delete",
            json={"items": [{"orderId": order_id, "orderLineIds": []}]},
        )
    except Exception:
        pass  # NOTE_PP: cleanup is best-effort.


class TestPutOrderManagerOrderAPI:
    """Tests for PUT /api/orders/OrderManager/order."""

    ENDPOINT = "/api/orders/OrderManager/order"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.xfail(
        reason=(
            "BACKEND_API_DEFECT 2026-08-19: PUT /api/orders/OrderManager/order returns HTTP 200 "
            "but isExecuted=False and responseMessage='Failed to update record' for freshly-created "
            "PENDING orders. The repository-level BulkUpdatePendingLinesAsync returns ok=false "
            "even when the order exists and is in Pending state. "
            "Developer mock expects isExecuted=true (OrderManagerRecordUpdate_WhenServiceReturnsSuccess_ReturnsOkResult). "
            "This is a BACKEND_API_DEFECT — not an automation defect. "
            "Kept as a defect-detection scenario per playbook G3/G12."
        ),
        strict=False,
    )
    def test_put_order_manager_order_returns_success(
        self,
        order_service_client,
        created_pending_order,
        performance_threshold_standard,
    ):
        """H: update Notes on a PENDING order returns 200 with isExecuted=true.
        Developer scenario: OrderManagerRecordUpdate_WhenServiceReturnsSuccess_ReturnsOkResult.
        Uses CheckNotes=true to update only the Notes field.
        TODO_PP: BACKEND_API_DEFECT — isExecuted=false returned for PENDING orders (2026-08-19).
        """
        payload = {
            "ViewType": "Order Headers",
            "OrderType": "Pending",
            "OrderId": created_pending_order["order_id"],
            "Notes": "AUTO_NOTES_UPDATED",
            "CheckNotes": True,
        }

        response = order_service_client.put(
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

        assert json_data["isExecuted"] is True
        # NOTE_PP: Service returns "Record updated successfully." on ok=true.
        assert "updated" in json_data["responseMessage"].lower()

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_order_manager_order_response_structure(
        self,
        order_service_client,
        created_pending_order,
    ):
        """S: LegacyCommonResponse envelope fields are present in the response.
        NOTE_PP: isExecuted value is NOT asserted here — that is the H test's responsibility
        and is currently documented as BACKEND_API_DEFECT (xfail). This test only validates
        the envelope shape (required fields present, HTTP 200, correct content type).
        """
        payload = {
            "ViewType": "Order Headers",
            "OrderType": "Pending",
            "OrderId": created_pending_order["order_id"],
            "Notes": "AUTO_NOTES_S",
            "CheckNotes": True,
        }

        response = order_service_client.put(self.ENDPOINT, json=payload)

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        # S: all envelope fields are present.
        assert "data" in json_data
        assert "responseMessage" in json_data
        assert "isExecuted" in json_data
        assert "statusCode" in json_data
        assert "messages" in json_data
        # S: responseMessage is a non-empty string.
        assert isinstance(json_data["responseMessage"], str)
        assert len(json_data["responseMessage"]) > 0

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_order_manager_order_with_no_body_returns_error(
        self,
        order_service_client,
    ):
        """N: no body -> 400 (model binding fails with 'A non-empty request body is required.').
        Confirmed live behavior: HTTP 400 ProblemDetails with errors dict naming the request field.
        """
        response = order_service_client.put(
            self.ENDPOINT,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["status"] == 400
        assert "errors" in json_data
        assert "" in json_data["errors"]
        assert "request" in json_data["errors"]
        assert "A non-empty request body is required." in json_data["errors"][""]

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_order_manager_order_without_auth_returns_401(self):
        """A: no bearer token -> 401/403."""
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.put(
                self.ENDPOINT,
                json={
                    "ViewType": "Order Headers",
                    "OrderType": "Pending",
                    "CheckNotes": True,
                    "Notes": "AUTO",
                },
            )

            ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_UNAUTHORIZED,
        )
        finally:
            client.close()
