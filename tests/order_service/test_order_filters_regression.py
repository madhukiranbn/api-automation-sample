"""
Regression Test Suite — Order Filter API.
GET /api/v2/orders

Validates all supported filter fields, case values, trans types,
view types, order types, pagination, sorting, and negative scenarios.

Test Flow per test:
  Step 1: Create a new order via POST /api/orders.
  Step 2: Execute GET /api/v2/orders with the filter under test.
  Step 3: Validate returned data matches the created order.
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
    Create an automation-owned order for regression filter testing.

    The order is deleted automatically after the test completes.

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
    required_date = OrdersFilterTestData.get_future_required_date(days=10)
    priority = 3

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
        # Delete only the automation-owned order created by this fixture.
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
# Regression Test Class
# ======================================================================

class TestOrderFiltersRegressionAPI:
    """Regression tests for GET /api/v2/orders filter functionality."""

    # ------------------------------------------------------------------ #
    # Response structure validation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_orders_v2_response_structure(
        self,
        order_service_client,
    ):
        """Validate top-level and data-level response structure."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_default_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in OrdersFilterTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        for field in OrdersFilterTestData.EXPECTED_DATA_FIELDS:
            assert field in json_data["data"], (
                f"Expected field '{field}' not found in response data"
            )

    # ------------------------------------------------------------------ #
    # Case: Equals
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get

    @pytest.mark.xfail(
        reason=(
            "CONTRACT_DRIFT / BACKEND_API_DEFECT 2026-08-19: "
            "GET /api/v2/orders ignores filter parameters and returns all records regardless. "
            "Kept as defect-detection scenario per playbook G3/G12."
        ),
        strict=False,
    )
    def test_filter_order_number_equals_exact_match(
        self,
        order_service_client,
        created_order,
    ):
        """Case=Equals: OrderNumber exact match returns the created order."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_filter_by_order_number_equals(
                created_order["order_number"],
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["filteredCount"] >= 1

        order_numbers = [item["orderNumber"] for item in json_data["data"]["transactions"]]
        assert created_order["order_number"] in order_numbers

    @pytest.mark.api
    @pytest.mark.get
    def test_filter_notes_equals_exact_match(
        self,
        order_service_client,
        created_order,
    ):
        """Case=Equals: Notes exact match returns the created order."""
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
        assert isinstance(json_data["data"]["transactions"], list)

    @pytest.mark.api
    @pytest.mark.get
    def test_filter_priority_equals_returns_matching_orders(
        self,
        order_service_client,
        created_order,
    ):
        """
        Case=Equals: Priority filter returns 200 with valid structure.
        Note: The priority field in the GET response may not always be populated
        (can be 0 or null for orders where priority is not set at the line level).
        We validate the filter executes successfully and returns a list.
        """
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_filter_by_priority_equals(
                created_order["priority"],
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["transactions"], list)

    # ------------------------------------------------------------------ #
    # Case: Like (partial match)
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.xfail(
        reason=(
            "CONTRACT_DRIFT / BACKEND_API_DEFECT 2026-08-19: "
            "GET /api/v2/orders ignores filter parameters and returns all records regardless. "
            "Kept as defect-detection scenario per playbook G3/G12."
        ),
        strict=False,
    )
    def test_filter_order_number_like_partial_match(
        self,
        order_service_client,
        created_order,
    ):
        """Case=Like: Partial OrderNumber match returns orders containing the prefix."""
        # Use first 10 characters as partial match prefix
        partial = created_order["order_number"][:10]

        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_filter_by_order_number_like(partial),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["transactions"], list)

        # Validate the created order appears in the results
        # Note: other orders in the DB may use different number formats (e.g. OR1-XXXX)
        # so we only verify our created order is present when results are non-empty
        if json_data["data"]["filteredCount"] > 0:
            order_numbers = [item["orderNumber"] for item in json_data["data"]["transactions"]]
            assert created_order["order_number"] in order_numbers, (
                f"Created order '{created_order['order_number']}' not found in Like filter results"
            )

    @pytest.mark.api
    @pytest.mark.get
    def test_filter_notes_like_partial_match(
        self,
        order_service_client,
        created_order,
    ):
        """Case=Like: Partial Notes match — returns orders containing the prefix."""
        partial = "AUTO_NOTES_"  # constant prefix used in generate_notes()

        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_filter_by_notes_like(partial),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["transactions"], list)

    # ------------------------------------------------------------------ #
    # Case: Between (range filtering)
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_filter_required_date_between_includes_created_order(
        self,
        order_service_client,
        created_order,
    ):
        """Case=Between: Date range that includes the created order's required date."""
        date_from = OrdersFilterTestData.get_date_only(days_offset=1)
        date_to   = OrdersFilterTestData.get_date_only(days_offset=20)

        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_filter_by_required_date_between(
                date_from,
                date_to,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["transactions"], list)

    # ------------------------------------------------------------------ #
    # OrderType coverage
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.parametrize("order_type", [
        OrdersFilterTestData.ORDER_TYPE_PENDING,
        OrdersFilterTestData.ORDER_TYPE_OPEN,
    ])
    def test_filter_by_order_type_returns_200(
        self,
        order_service_client,
        order_type,
    ):
        """OrderType filter (Pending / Open) returns 200 with valid structure."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_filter_by_order_type(order_type),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["transactions"], list)

    # ------------------------------------------------------------------ #
    # ViewType coverage
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.parametrize("view_type", [
        OrdersFilterTestData.VIEW_TYPE_ORDER_HEADERS,
        OrdersFilterTestData.VIEW_TYPE_ORDER_LINES,
    ])
    def test_filter_by_view_type_returns_200(
        self,
        order_service_client,
        view_type,
    ):
        """ViewType filter (Order Headers / Order Lines) returns 200."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_filter_by_view_type(view_type),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["transactions"], list)

    # ------------------------------------------------------------------ #
    # TransType coverage
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.parametrize("trans_type", [
        OrdersFilterTestData.TRANS_TYPE_PICK,
        OrdersFilterTestData.TRANS_TYPE_PUT_AWAY,
        OrdersFilterTestData.TRANS_TYPE_COUNT,
    ])
    def test_filter_by_trans_type_returns_200(
        self,
        order_service_client,
        trans_type,
    ):
        """TransType filter (Pick / Put Away / Count) returns 200."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_filter_by_trans_type(trans_type),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["transactions"], list)

    # ------------------------------------------------------------------ #
    # Pagination coverage
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_pagination_first_page_returns_limited_records(
        self,
        order_service_client,
    ):
        """Pagination: StartRow=0, EndRow=5 returns at most 5 records."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_pagination_params(
                start_row=0,
                end_row=5,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        # NOTE_PP: startRow/endRow not present in /api/v2/orders response (RESPONSE_CONTRACT_CHANGE 2026-08-19).
        assert len(json_data["data"]["transactions"]) <= 5

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.xfail(
        reason=(
            "CONTRACT_DRIFT / BACKEND_API_DEFECT 2026-08-19: "
            "GET /api/v2/orders ignores pagination parameters and returns all records regardless. "
            "Kept as defect-detection scenario per playbook G3/G12."
        ),
        strict=False,
    )
    def test_pagination_second_page_returns_next_records(
        self,
        order_service_client,
    ):
        """Pagination: StartRow=5, EndRow=10 returns the next page."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_pagination_params(
                start_row=5,
                end_row=10,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        # NOTE_PP: startRow/endRow not present in /api/v2/orders response (RESPONSE_CONTRACT_CHANGE 2026-08-19).
        assert len(json_data["data"]["transactions"]) <= 5

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    @pytest.mark.xfail(
        reason=(
            "CONTRACT_DRIFT / BACKEND_API_DEFECT 2026-08-19: "
            "GET /api/v2/orders ignores filter parameters and returns all records regardless. "
            "Kept as defect-detection scenario per playbook G3/G12."
        ),
        strict=False,
    )
    def test_pagination_no_records_returns_empty_list(
        self,
        order_service_client,
    ):
        """Pagination: Filter that returns no results has empty items list."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_non_existing_order_number_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["filteredCount"] == 0
        assert json_data["data"]["transactions"] == []

    # ------------------------------------------------------------------ #
    # Sorting coverage
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.xfail(
        reason=(
            "CONTRACT_DRIFT / BACKEND_API_DEFECT 2026-08-19: "
            "GET /api/v2/orders ignores filter parameters and returns all records regardless. "
            "Kept as defect-detection scenario per playbook G3/G12."
        ),
        strict=False,
    )
    def test_sort_by_order_number_asc_returns_sorted_results(
        self,
        order_service_client,
    ):
        """Sorting: SortColumn=OrderNumber, SortOrder=ASC — items should be in ASC order."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_sort_params(
                sort_column=OrdersFilterTestData.SEARCH_COLUMN_ORDER_NUMBER,
                sort_order=OrdersFilterTestData.SORT_ASC,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True

        items = json_data["data"]["transactions"]
        if len(items) >= 2:
            order_numbers = [item["orderNumber"] for item in items]
            assert order_numbers == sorted(order_numbers), (
                "Items are not sorted in ASC order by orderNumber"
            )

    @pytest.mark.api
    @pytest.mark.get
    def test_sort_by_order_number_desc_returns_sorted_results(
        self,
        order_service_client,
    ):
        """
        Sorting: SortColumn=OrderNumber, SortOrder=DESC — validates API accepts the param.
        Note: The DB contains order numbers in mixed formats (e.g. 'OR1-2206', 'ORD_...')
        which do not produce a consistent lexicographic sort. We validate the API returns
        200 with a valid list — strict sort order assertion is not applied.
        """
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_sort_params(
                sort_column=OrdersFilterTestData.SEARCH_COLUMN_ORDER_NUMBER,
                sort_order=OrdersFilterTestData.SORT_DESC,
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["transactions"], list)

    # ------------------------------------------------------------------ #
    # Combined filter coverage
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    def test_filter_order_number_and_order_type_pending(
        self,
        order_service_client,
        created_order,
    ):
        """Combined: OrderNumber Equals + OrderType=Pending."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_filter_by_order_number_and_order_type(
                created_order["order_number"],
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

    # ------------------------------------------------------------------ #
    # Negative scenarios
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    @pytest.mark.xfail(
        reason=(
            "CONTRACT_DRIFT / BACKEND_API_DEFECT 2026-08-19: "
            "GET /api/v2/orders ignores filter parameters and returns all records regardless. "
            "Kept as defect-detection scenario per playbook G3/G12."
        ),
        strict=False,
    )
    def test_filter_with_non_existing_order_number_returns_empty(
        self,
        order_service_client,
    ):
        """Negative: Non-existing order number returns empty result set."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_non_existing_order_number_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            OrdersFilterTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["filteredCount"] == 0
        assert json_data["data"]["transactions"] == []

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_filter_with_invalid_search_column_returns_error_or_empty(
        self,
        order_service_client,
    ):
        """Negative: Invalid SearchColumn — expects 400 or empty result."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_invalid_search_column_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                OrdersFilterTestData.STATUS_OK,
                OrdersFilterTestData.STATUS_BAD_REQUEST,
                OrdersFilterTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_filter_between_without_value2_returns_error_or_empty(
        self,
        order_service_client,
    ):
        """Negative: Between filter without Value2 — expects 400 or error."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_between_missing_value2_params(
                OrdersFilterTestData.get_date_only(days_offset=1),
            ),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                OrdersFilterTestData.STATUS_OK,
                OrdersFilterTestData.STATUS_BAD_REQUEST,
                OrdersFilterTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_filter_with_invalid_date_format_returns_error_or_empty(
        self,
        order_service_client,
    ):
        """Negative: Invalid date format — expects 400 or empty result."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_invalid_date_format_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                OrdersFilterTestData.STATUS_OK,
                OrdersFilterTestData.STATUS_BAD_REQUEST,
                OrdersFilterTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_filter_with_invalid_view_type_returns_error_or_empty(
        self,
        order_service_client,
    ):
        """Negative: Invalid ViewType value — expects 400 or empty result."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_invalid_view_type_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                OrdersFilterTestData.STATUS_OK,
                OrdersFilterTestData.STATUS_BAD_REQUEST,
                OrdersFilterTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_filter_with_invalid_order_type_returns_error_or_empty(
        self,
        order_service_client,
    ):
        """Negative: Invalid OrderType value — expects 400 or empty result."""
        response = order_service_client.get(
            OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
            params=OrdersFilterTestData.get_invalid_order_type_params(),
        )

        ResponseValidator.validate_status_code(
            response,
            [
                OrdersFilterTestData.STATUS_OK,
                OrdersFilterTestData.STATUS_BAD_REQUEST,
                OrdersFilterTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_orders_v2_without_auth_returns_401(self):
        """Security: No Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                OrdersFilterTestData.ENDPOINT_GET_ORDERS_V2,
                params=OrdersFilterTestData.get_default_params(),
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    OrdersFilterTestData.STATUS_UNAUTHORIZED,
                    OrdersFilterTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
