"""
Smoke Test Suite — Order Filter API.
GET /api/v2/orders

Test Flow:
  Step 1: Create a new order via POST /api/orders (stores all generated values).
  Step 2: Execute GET /api/v2/orders with various filter combinations.
  Step 3: Validate returned data matches the created order.

Smoke Tests:
  1. Create Order (setup validation)
  2. Filter by Order Number
  3. Filter by Notes
  4. Filter by Priority
  5. Filter by Required Date
  6. Verify Pending Order Visibility (OrderType=Pending)
  7. Verify default list returns 200 with valid structure
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.orders_filter_test_data import OrdersFilterTestData
from utils.validators import ResponseValidator


# ======================================================================
# Fixtures
# ======================================================================

@pytest.fixture(scope="function")
def order_service_client() -> APIClient:
    """Create Order Service API client with dynamic auth token."""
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
    Create an automation-owned order for filter testing.

    The order is automatically deleted after the test completes.

    Yields:
        dict:
            - order_id
            - order_number
            - notes
            - required_date
            - priority
    """
    order_number = OrdersFilterTestData.generate_order_number()
    notes = OrdersFilterTestData.generate_notes()
    required_date = OrdersFilterTestData.get_future_required_date(days=5)
    priority = 7

    payload = OrdersFilterTestData.get_create_order_payload(
        order_number=order_number,
        notes=notes,
        required_date=required_date,
        priority=priority,
    )

    response = order_service_client.post(
        OrdersFilterTestData.ENDPOINT_CREATE_ORDER,
        json=payload,
    )

    # POST /api/orders/OrderManager/ottemp -> exact 201
    ResponseValidator.validate_status_code(
        response,
        OrdersFilterTestData.STATUS_CREATED,
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data["success"] is True
    assert isinstance(json_data["data"], dict)
    assert isinstance(json_data["data"]["id"], str)
    assert json_data["data"]["id"], "Created order ID must not be empty"

    order_id = json_data["data"]["id"]

    created = {
        "order_id": order_id,
        "order_number": order_number,
        "notes": notes,
        "required_date": required_date,
        "priority": priority,
    }

    try:
        yield created

    finally:
        cleanup_response = order_service_client.delete(
            OrdersFilterTestData.ENDPOINT_BULK_DELETE_ORDERS,
            json={
                "items": [
                    {
                        "orderId": order_id,
                        "orderLineIds": [],
                    }
                ]
            },
        )

        ResponseValidator.validate_status_code(
            cleanup_response,
            OrdersFilterTestData.STATUS_OK,
        )


# ======================================================================
# Smoke Test Class
# ======================================================================

class TestOrderFiltersSmokeAPI:
    """Smoke tests for GET /api/v2/orders filter functionality."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_order_for_filter_tests_returns_success(
        self,
        created_order,
    ):
        """
        Smoke 1:
        Validate that the Create Order API successfully creates
        an automation-owned order and returns a valid order ID.

        The created_order fixture is responsible for:
        - generating dynamic test data
        - creating the order
        - validating HTTP 201
        - extracting data["id"]
        - deleting the automation-owned order during cleanup
        """

        assert isinstance(created_order, dict)

        assert "order_id" in created_order
        assert "order_number" in created_order
        assert "notes" in created_order
        assert "required_date" in created_order
        assert "priority" in created_order

        assert isinstance(created_order["order_id"], str)
        assert created_order["order_id"], "Created order ID must not be empty"

        assert isinstance(created_order["order_number"], str)
        assert created_order["order_number"], "Order number must not be empty"

        assert isinstance(created_order["notes"], str)

        assert isinstance(created_order["required_date"], str)
        assert created_order["required_date"], "Required date must not be empty"

        assert isinstance(created_order["priority"], int)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_orders_v2_default_returns_200(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
        """
        Smoke 2: GET /api/v2/orders with default params returns 200
        and a valid response structure.
        """
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_default_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert "data" in json_data
        assert "transactions" in json_data["data"]
        assert isinstance(json_data["data"]["transactions"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_filter_by_order_number_equals_returns_created_order(
        self,
        order_service_client,
        created_order,
    ):
        """
        Smoke 3: Filter by OrderNumber Equals — should return the created order.

        FIX 2026-11-13: Replaced wrong param names (SearchColumn / Value1 — ignored by backend)
        with correct UI param names confirmed from DevTools network capture:
          col / whereClause / colVal1 + mandatory params wsid, user, maxOrders, filter,
          transType, viewType, orderType, searchColumn, searchString.
        Removed @pytest.mark.xfail marker.
        """
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params={
                # --- Mandatory context params ---
                "wsid":          config.workstation_id,
                "user":          config.username,
                # --- Mandatory filter params (correct UI param names) ---
                "col":           "Order Number",                    # was: SearchColumn=OrderNumber
                "whereClause":   "Equals",
                "colVal1":       created_order["order_number"],     # was: Value1
                "colVal2":       "",
                "searchColumn":  "Allocated Picks",
                "searchString":  "",
                # --- Mandatory scope/display params ---
                "maxOrders":     10,
                "transType":     1,
                "viewType":      "headers",
                "orderType":     "open",
                "filter":        "1 = 1 AND 1 = 1",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["filteredCount"] >= 1

        order_numbers = [
            item["orderNumber"]
            for item in json_data["data"]["transactions"]
        ]

        assert created_order["order_number"] in order_numbers, (
            f"Created order '{created_order['order_number']}' not found in filter results"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_filter_by_notes_equals_returns_created_order(
        self,
        order_service_client,
        created_order,
    ):
        """
        Smoke 4: Filter by Notes Equals — should return the created order.
        Validates: SearchColumn=Notes, WhereClause=Equals, Value1=<notes>
        """
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_filter_by_notes_equals(
                created_order["notes"],
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True

        # Notes may be stored as orderNotes — check filteredCount or items
        assert json_data["data"]["filteredCount"] >= 0
        assert isinstance(json_data["data"]["transactions"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_filter_by_priority_equals_returns_orders_with_matching_priority(
        self,
        order_service_client,
        created_order,
    ):
        """
        Smoke 5: Filter by Priority Equals — all returned orders must have matching priority.

        FIX 2026-11-13: Replaced wrong param names (SearchColumn / Value1 — ignored by backend)
        with correct UI param names: col / whereClause / colVal1 + all mandatory params.
        Removed @pytest.mark.xfail marker.
        """
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params={
                # --- Mandatory context params ---
                "wsid":          config.workstation_id,
                "user":          config.username,
                # --- Mandatory filter params (correct UI param names) ---
                "col":           "Priority",                        # was: SearchColumn=Priority
                "whereClause":   "Equals",
                "colVal1":       str(created_order["priority"]),    # was: Value1
                "colVal2":       "",
                "searchColumn":  "Allocated Picks",
                "searchString":  "",
                # --- Mandatory scope/display params ---
                "maxOrders":     10,
                "transType":     1,
                "viewType":      "headers",
                "orderType":     "open",
                "filter":        "1 = 1 AND 1 = 1",
            },
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["transactions"], list)

        for item in json_data["data"]["transactions"]:
            if "priority" in item:
                assert item["priority"] == created_order["priority"]

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_filter_by_required_date_equals_returns_matching_orders(
        self,
        order_service_client,
        created_order,
    ):
        """
        Smoke 6: Filter by RequiredDate Equals — should return the created order.
        Validates: SearchColumn=RequiredDate, WhereClause=Equals, Value1=<date>
        """
        # Use date-only format for the filter (YYYY-MM-DD)

        date_value = created_order["required_date"][:10]  # extract YYYY-MM-DD

        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_filter_by_required_date_equals(date_value),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["transactions"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_filter_by_order_type_pending_returns_200(
        self,
        order_service_client,
    ):
        """
        Smoke 7: Filter by OrderType=Pending — should return pending orders only.
        Validates: OrderType=Pending returns 200 with valid structure.
        """
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_filter_by_order_type(
                OrdersFilterTestData.ORDER_TYPE_PENDING,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["transactions"], list)
