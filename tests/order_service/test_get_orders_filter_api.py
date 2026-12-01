"""
Test cases for GET /api/v2/orders API.

ROUTE MIGRATION 2026-08-19:
  OLD route: GET /api/orders (legacy — commented out in OrdersController.cs)
  NEW route: GET /api/v2/orders (current Swagger KEY: order|GET|/api/v2/orders)
  Change type: ROUTE_ONLY_UPDATE + RESPONSE_CONTRACT_CHANGE
  Contract status: data envelope changed — data.items -> data.transactions,
                   data.totalCount -> data.totalRecords,
                   data.filteredCount -> data.recordsFiltered,
                   data.startRow / data.endRow no longer present.
  All request params, business scenarios, auth, and negative cases preserved.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.create_order_test_data import CreateOrderTestData
from test_data.order_service.get_orders_test_data import GetOrdersTestData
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
    """Create automation-owned order and clean it up after the test."""
    payload = CreateOrderTestData.get_valid_create_order_payload()
    payload["sourceId"] = 2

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
        "client_customer_id": payload["clientCustomerId"].lower(),
        "source_id": payload["sourceId"],
        "type_id": payload["typeId"],
    }

    # Cleanup automation-owned order.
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


class TestGetOrdersAPI:
    """Tests for GET /api/orders."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_orders_without_filters_returns_200(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
        response = order_service_client.get(
            GetOrdersTestData.ENDPOINT_GET_ORDERS,
            params=GetOrdersTestData.get_default_params(),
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
        assert "data" in json_data
        # NOTE_PP: /api/v2/orders returns data.transactions (not data.items) — RESPONSE_CONTRACT_CHANGE
        assert "transactions" in json_data["data"]
        assert isinstance(json_data["data"]["transactions"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_orders_response_structure(
        self,
        order_service_client,
    ):
        response = order_service_client.get(
            GetOrdersTestData.ENDPOINT_GET_ORDERS,
            params=GetOrdersTestData.get_default_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            GetOrdersTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in GetOrdersTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in GetOrdersTestData.EXPECTED_DATA_FIELDS:
            assert field in json_data["data"]

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_orders_by_order_number_returns_matching_order(
        self,
        order_service_client,
        created_order,
    ):
        """FIX 2026-11-11: Replaced wrong param names (OrderNumber param ignored by backend)
        with correct UI param names confirmed from DevTools network capture:
          col / whereClause / colVal1 + mandatory params wsid, user, maxOrders, filter,
          transType, viewType, orderType, searchColumn, searchString.
        Removed @pytest.mark.xfail marker.
        """
        response = order_service_client.get(
            GetOrdersTestData.ENDPOINT_GET_ORDERS,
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

        assert json_data["success"] is True
        assert json_data["data"]["recordsFiltered"] >= 1

        order_numbers = [
            item["orderNumber"]
            for item in json_data["data"]["transactions"]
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
            GetOrdersTestData.ENDPOINT_GET_ORDERS,
            params=GetOrdersTestData.get_source_id_params(
                created_order["source_id"],
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            GetOrdersTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        # NOTE_PP: /api/v2/orders returns data.transactions (not data.items) — RESPONSE_CONTRACT_CHANGE
        assert isinstance(json_data["data"]["transactions"], list)

        for item in json_data["data"]["transactions"]:
            assert item["sourceId"] == created_order["source_id"]

    @pytest.mark.api
    @pytest.mark.get
    def test_get_orders_by_client_customer_id_returns_matching_orders(
        self,
        order_service_client,
        created_order,
    ):
        response = order_service_client.get(
            GetOrdersTestData.ENDPOINT_GET_ORDERS,
            params=GetOrdersTestData.get_client_customer_id_params(
                created_order["client_customer_id"],
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            GetOrdersTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        # NOTE_PP: /api/v2/orders returns data.transactions (not data.items) — RESPONSE_CONTRACT_CHANGE
        assert isinstance(json_data["data"]["transactions"], list)

        for item in json_data["data"]["transactions"]:
            assert (
                item["clientCustomerId"]
                == created_order["client_customer_id"]
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_orders_with_pagination_returns_limited_records(
        self,
        order_service_client,
    ):
        response = order_service_client.get(
            GetOrdersTestData.ENDPOINT_GET_ORDERS,
            params=GetOrdersTestData.get_pagination_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            GetOrdersTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        # NOTE_PP: /api/v2/orders does not return startRow/endRow in data envelope — RESPONSE_CONTRACT_CHANGE
        # Pagination is controlled by StartRow/EndRow query params; response returns up to EndRow-StartRow records.
        assert isinstance(json_data["data"]["transactions"], list)
        assert len(json_data["data"]["transactions"]) <= 5

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_orders_with_invalid_order_number_returns_empty_result(
        self,
        order_service_client,
    ):
        """Negative: filtering by an invalid/non-existing OrderNumber returns 0 records.

        FIX 2026-11-17: Replaced wrong param name 'OrderNumber' (ignored by backend)
        with the correct UI param names confirmed from DevTools network capture:
          col / whereClause / colVal1 + all mandatory params
          (wsid, user, maxOrders, filter, transType, viewType, orderType,
          searchColumn, searchString).
        Removed @pytest.mark.xfail marker.
        """
        response = order_service_client.get(
            GetOrdersTestData.ENDPOINT_GET_ORDERS,
            params={
                # --- Mandatory context params ---
                "wsid":          config.workstation_id,
                "user":          config.username,
                # --- Mandatory filter params (correct UI param names) ---
                "col":           "Order Number",          # was: OrderNumber (wrong param — ignored)
                "whereClause":   "Equals",
                "colVal1":       "INVALID_ORDER_NUMBER_999",  # was: sent as top-level 'OrderNumber'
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

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["transactions"], list)
        assert json_data["data"]["recordsFiltered"] == 0

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_orders_without_auth_returns_401(
        self,
    ):
        client = APIClient(
            base_url=config.base_url,
        )

        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                GetOrdersTestData.ENDPOINT_GET_ORDERS,
                params=GetOrdersTestData.get_default_params(),
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    GetOrdersTestData.STATUS_UNAUTHORIZED
                ],
            )
        finally:
            client.close()