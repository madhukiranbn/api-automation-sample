"""
Test cases for GET /api/orders/OrderManager/tempdtnew API.

Current Swagger KEY: order|GET|/api/orders/ordermanager/tempdtnew

Backend evidence (read-only):
  OrdersController.cs — GetOrdersV2() is decorated with BOTH:
    [Route("/api/v2/orders")]
    [Route("/api/orders/OrderManager/tempdtnew")]
  Both routes map to the SAME action handler.

Coverage identity is HTTP_METHOD + NORMALIZED_SWAGGER_PATH per playbook.
Shared handler evidence is useful implementation evidence but is NOT sufficient
for AUTOMATED_VERIFIED on this key. A direct real HTTP request to the tempdtnew
URL is required.

Scenarios:
  H: direct GET /api/orders/OrderManager/tempdtnew succeeds (200, success=true, data present)
  S: response envelope matches current ApiResponse<OrderManagerTempTableResponse> contract
  A: unauthenticated request returns 401/403
  N (OrderNumber filter probe): same OrderNumber filter defect observed via /api/v2/orders —
     does it also apply through the tempdtnew alias?
     If yes: mark xfail (CONTRACT_DRIFT / BACKEND_API_DEFECT) — keeps tempdtnew PARTIAL.
     If no: pass (filter works through this alias).

Reuses:
  - GetOrdersTestData query builders and response field constants
  - CreateOrderTestData for order creation prerequisite (N probe)
  - Same auth pattern as all Order Service tests
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.get_orders_test_data import GetOrdersTestData
from test_data.order_service.create_order_test_data import CreateOrderTestData
from utils.validators import ResponseValidator


# Direct tempdtnew endpoint — distinct Swagger key from /api/v2/orders.
ENDPOINT_TEMPDTNEW = "/api/orders/OrderManager/tempdtnew"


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
def created_order(order_service_client):
    """Create automation-owned order and return {order_id, order_number}.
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


class TestGetOrderManagerTempdtnewAPI:
    """Direct route coverage for GET /api/orders/OrderManager/tempdtnew.

    Current Swagger KEY: order|GET|/api/orders/ordermanager/tempdtnew

    Coverage: H (direct success), S (response contract), A (auth),
    N (OrderNumber filter probe — CONTRACT_DRIFT detection).
    """

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_tempdtnew_returns_200(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
        """H: direct GET /api/orders/OrderManager/tempdtnew returns 200 with success=true.
        Verifies the tempdtnew alias route is live and returns the GetOrdersV2 response shape.
        """
        params = GetOrdersTestData.get_default_params()

        response = order_service_client.get(
            ENDPOINT_TEMPDTNEW,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            GetOrdersTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is not None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_tempdtnew_response_structure(
        self,
        order_service_client,
    ):
        """S: response envelope and data fields match the GetOrdersV2 contract.
        Verifies: top-level ApiResponse fields + data.transactions / data.totalRecords /
        data.recordsFiltered are present (same contract as /api/v2/orders).
        """
        params = GetOrdersTestData.get_default_params()

        response = order_service_client.get(
            ENDPOINT_TEMPDTNEW,
            params=params,
        )

        ResponseValidator.validate_status_code(
            response,
            GetOrdersTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        # Top-level ApiResponse envelope.
        for field in GetOrdersTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Missing top-level field '{field}' in tempdtnew response"
            )

        # Data contract — same as /api/v2/orders.
        data = json_data["data"]
        assert data is not None
        for field in GetOrdersTestData.EXPECTED_DATA_FIELDS:
            assert field in data, (
                f"Missing data field '{field}' in tempdtnew response"
            )

        # transactions is a list.
        assert isinstance(data["transactions"], list)
        # Numeric fields are non-negative.
        assert data["totalRecords"] >= 0
        assert data["recordsFiltered"] >= 0

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_tempdtnew_order_number_filter_returns_matching_order(
        self,
        order_service_client,
        created_order,
    ):
        """N (OrderNumber filter probe): GET tempdtnew with exact OrderNumber returns the matching order.

        FIX 2026-11-11: Replaced wrong param names (OrderNumber param ignored by backend)
        with correct UI param names confirmed from DevTools network capture:
          col / whereClause / colVal1 + mandatory params wsid, user, maxOrders, filter,
          transType, viewType, orderType, searchColumn, searchString.
        Removed @pytest.mark.xfail marker.
        """
        response = order_service_client.get(
            ENDPOINT_TEMPDTNEW,
            params={
                # --- Mandatory context params ---
                "wsid":          config.workstation_id,
                "user":          config.username,
                # --- Mandatory filter params (correct UI param names) ---
                "col":           "Order Number",                    # was: OrderNumber (wrong param)
                "whereClause":   "Equals",
                "colVal1":       created_order["order_number"],     # was: sent as 'OrderNumber'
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
            GetOrdersTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        transactions = json_data["data"]["transactions"]

        # Should return at least 1 record matching the created order number.
        assert len(transactions) >= 1, (
            "Expected at least 1 transaction when filtering by OrderNumber"
        )
        order_numbers = [
            t.get("orderNumber", "") for t in transactions
        ]
        assert created_order["order_number"] in order_numbers, (
            f"Expected order {created_order['order_number']} in tempdtnew results "
            f"when filtering by OrderNumber. Got: {order_numbers[:5]}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_tempdtnew_without_auth_returns_401(self):
        """A: unauthenticated GET /api/orders/OrderManager/tempdtnew returns 401/403."""
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                ENDPOINT_TEMPDTNEW,
                params=GetOrdersTestData.get_default_params(),
            )

            ResponseValidator.validate_status_code(
            response,
            GetOrdersTestData.STATUS_UNAUTHORIZED,
        )
        finally:
            client.close()
