"""
Test data for Order Filter API.
GET /api/v2/orders

Covers all filter combinations, case values, trans types,
view types, order types, pagination, and sorting scenarios.

PLN-18052 (2026-11-25): get_create_order_payload() now resolves itemId at
runtime via _resolve_item_id() (imported from create_order_test_data) instead
of str(uuid4()).  A random UUID is never validated against Inventory and
produces orphaned OrderLine records that return 404 on subsequent lookups.
See docs/PLN-18052-fix-summary.md.
"""

from datetime import datetime, timedelta, timezone
from random import choice
from uuid import uuid4

from test_data.order_service.create_order_test_data import _resolve_item_id


class OrdersFilterTestData:
    """Test data for GET /api/v2/orders filter scenarios."""

    # ------------------------------------------------------------------ #
    # Endpoints
    # ------------------------------------------------------------------ #

    ENDPOINT_GET_ORDERS_V2 = "/api/v2/orders"

    # NOTE_PP: Migrated from legacy POST /api/orders → POST /api/orders/OrderManager/ottemp (2026-08-19).
    # The old POST /api/orders route does not exist in the current Swagger or backend.
    # OrdersController.cs: CreateOrder() is decorated with [Route("/api/orders/OrderManager/ottemp")].
    # Swagger KEY: order|POST|/api/orders/ordermanager/ottemp — CONTRACT_UNCHANGED.
    ENDPOINT_CREATE_ORDER = "/api/orders/OrderManager/ottemp"

    # TODO_PP: ENDPOINT_DELETE_ORDER uses legacy DELETE /api/orders/{id} which is commented out
    # in OrdersController.cs and absent from Swagger (2026-08-19).
    # The current Swagger exposes DELETE /api/orders/bulk-delete instead.
    # This constant is kept for reference but tests using it are NO_CURRENT_SWAGGER_MATCH candidates.
    # Human confirmation required before removal. See ORDER ROUTE MIGRATION SUMMARY.
    ENDPOINT_DELETE_ORDER = "/api/orders"  # DELETE /api/orders/{id} — LEGACY/NO_CURRENT_SWAGGER_MATCH

    ENDPOINT_BULK_DELETE_ORDERS = "/api/orders/bulk-delete"

    # ------------------------------------------------------------------ #
    # Status codes
    # ------------------------------------------------------------------ #

    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_INTERNAL_SERVER_ERROR = 500

    # ------------------------------------------------------------------ #
    # Valid client customer IDs (QA environment)
    # ------------------------------------------------------------------ #

    CLIENT_CUSTOMER_IDS = [
        "C1000000-0000-0000-0000-000000000001",
        "C1000000-0000-0000-0000-000000000002",
        "C1000000-0000-0000-0000-000000000003",
    ]

    # ------------------------------------------------------------------ #
    # SearchColumn values (maps to UI "Find Order(s) By" dropdown)
    # ------------------------------------------------------------------ #

    SEARCH_COLUMN_ORDER_NUMBER   = "OrderNumber"
    SEARCH_COLUMN_ITEM_NUMBER    = "ItemNumber"
    SEARCH_COLUMN_NOTES          = "Notes"
    SEARCH_COLUMN_PRIORITY       = "Priority"
    SEARCH_COLUMN_REQUIRED_DATE  = "RequiredDate"
    SEARCH_COLUMN_TOTE_ID        = "ToteId"
    SEARCH_COLUMN_LINE_NUMBER    = "LineNumber"
    SEARCH_COLUMN_LOT_NUMBER     = "LotNumber"
    SEARCH_COLUMN_TRANS_TYPE     = "TransType"
    SEARCH_COLUMN_EMERGENCY      = "Emergency"
    SEARCH_COLUMN_LABEL          = "Label"

    # ------------------------------------------------------------------ #
    # WhereClause values (maps to UI "Case" dropdown)
    # ------------------------------------------------------------------ #

    WHERE_EQUALS  = "Equals"
    WHERE_LIKE    = "Like"
    WHERE_BETWEEN = "Between"

    # ------------------------------------------------------------------ #
    # TransType values
    # API expects integer IDs: 1=Pick, 2=Put Away, 3=Count, 4=Move
    # (from orders.OrderType table)
    # ------------------------------------------------------------------ #

    TRANS_TYPE_PICK      = 1
    TRANS_TYPE_PUT_AWAY  = 2
    TRANS_TYPE_COUNT     = 3
    TRANS_TYPE_MOVE      = 4

    # ------------------------------------------------------------------ #
    # ViewType values
    # ------------------------------------------------------------------ #

    VIEW_TYPE_ORDER_HEADERS = "Order Headers"
    VIEW_TYPE_ORDER_LINES   = "Order Lines"

    # ------------------------------------------------------------------ #
    # OrderType values
    # ------------------------------------------------------------------ #

    ORDER_TYPE_PENDING = "Pending"
    ORDER_TYPE_OPEN    = "Open"

    # ------------------------------------------------------------------ #
    # SortOrder values
    # ------------------------------------------------------------------ #

    SORT_ASC  = "ASC"
    SORT_DESC = "DESC"

    # ------------------------------------------------------------------ #
    # Expected response structure
    # ------------------------------------------------------------------ #

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    # NOTE_PP: Response contract for /api/v2/orders (2026-08-19 migration):
    #   data.transactions  (replaces old data.items)
    #   data.totalRecords  (replaces old data.totalCount)
    #   data.recordsFiltered (replaces old data.filteredCount)
    #   startRow / endRow are NOT present in the /api/v2/orders data envelope.
    EXPECTED_DATA_FIELDS = [
        "transactions",
        "totalRecords",
        "recordsFiltered",
    ]

    # ------------------------------------------------------------------ #
    # Dynamic data generators
    # ------------------------------------------------------------------ #

    @staticmethod
    def generate_order_number() -> str:
        """Generate a unique order number using timestamp + uuid4 microseconds."""
        timestamp = datetime.now().strftime("%d%m%Y_%H%M%S_%f")
        unique_id = str(uuid4())[:8]
        return f"ORD_{timestamp}_{unique_id}"

    @staticmethod
    def generate_item_number() -> str:
        """Generate a unique item number."""
        timestamp = datetime.now().strftime("%H%M%S_%f")
        unique_id = str(uuid4())[:6]
        return f"ITEM_{timestamp}_{unique_id}"

    @staticmethod
    def generate_notes() -> str:
        """Generate unique order notes."""
        unique_id = str(uuid4())[:8]
        return f"AUTO_NOTES_{unique_id}"

    @staticmethod
    def get_future_required_date(days: int = 1) -> str:
        """Return a future ISO 8601 date string."""
        future_date = datetime.now(timezone.utc) + timedelta(days=days)
        return future_date.isoformat().replace("+00:00", "Z")

    @staticmethod
    def get_past_date(days: int = 30) -> str:
        """Return a past ISO 8601 date string."""
        past_date = datetime.now(timezone.utc) - timedelta(days=days)
        return past_date.isoformat().replace("+00:00", "Z")

    @staticmethod
    def get_date_only(days_offset: int = 1) -> str:
        """Return a date-only string (YYYY-MM-DD) offset from today."""
        target = datetime.now(timezone.utc) + timedelta(days=days_offset)
        return target.strftime("%Y-%m-%d")

    # ------------------------------------------------------------------ #
    # Create Order payload
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_create_order_payload(
        order_number: str = None,
        notes: str = None,
        required_date: str = None,
        priority: int = 5,
        source_id: int = 2,
    ) -> dict:
        """
        Return a full Create Order payload with all values trackable for filter tests.

        Args:
            order_number:  Pre-generated order number (generated if None).
            notes:         Order notes (generated if None).
            required_date: Required date ISO string (generated if None).
            priority:      Order priority (default 5 — easily filterable).
            source_id:     Source ID (default 2 for filter test isolation).
        """
        # PLN-18052 (2026-11-25): Resolve a valid Inventory Item ID at runtime
        # instead of str(uuid4()). A random UUID is never validated against
        # Inventory and produces orphaned OrderLine records that return 404.
        # NOTE: generate_order_number() intentionally keeps str(uuid4())[:8]
        # for uniqueness — do NOT change that call.
        item_id = _resolve_item_id()

        return {
            "orderNumber":      order_number or OrdersFilterTestData.generate_order_number(),
            "typeId":           1,
            "sourceId":         source_id,
            "clientCustomerId": choice(OrdersFilterTestData.CLIENT_CUSTOMER_IDS),
            "importExportJobId": "filter-automation-test",
            "priority":         priority,
            "requiredDate":     required_date or OrdersFilterTestData.get_future_required_date(),
            "orderNotes":       notes or OrdersFilterTestData.generate_notes(),
            "emergency":        False,
            "label":            False,
            "inProcess":        False,
            "lines": [
                {
                    "lineNumber":        1,
                    "itemId":            item_id,  # PLN-18052: resolved via _resolve_item_id()
                    "requestedQuantity": 1,
                    # unitOfMeasureId: JMeter recording (2026-10-13) used null.
                    # Backend now expects null or integer — UUID string causes
                    # "Unexpected token String when reading Int32." (HTTP 400).
                    "unitOfMeasureId":   None,
                    "lotNumber":         "AUTO-LOT-FILTER",
                    "orderLineNotes":    "Filter automation test line",
                    "toteId":            None,
                    "userFields": {
                        "additionalProp1": "filter-test",
                        "additionalProp2": "automation",
                        "additionalProp3": "pytest",
                    },
                }
            ],
        }

    # ------------------------------------------------------------------ #
    # GET /api/v2/orders query param factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_default_params() -> dict:
        """Return minimal default params for GET /api/v2/orders."""
        return {
            "StartRow":           0,
            "EndRow":             25,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_order_number_equals(order_number: str) -> dict:
        """Filter: OrderNumber Equals <value>."""
        return {
            "StartRow":           0,
            "EndRow":             25,
            "SearchColumn":       OrdersFilterTestData.SEARCH_COLUMN_ORDER_NUMBER,
            "WhereClause":        OrdersFilterTestData.WHERE_EQUALS,
            "Value1":             order_number,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_order_number_like(partial_order_number: str) -> dict:
        """Filter: OrderNumber Like <partial>."""
        return {
            "StartRow":           0,
            "EndRow":             25,
            "SearchColumn":       OrdersFilterTestData.SEARCH_COLUMN_ORDER_NUMBER,
            "WhereClause":        OrdersFilterTestData.WHERE_LIKE,
            "Value1":             partial_order_number,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_notes_equals(notes: str) -> dict:
        """Filter: Notes Equals <value>."""
        return {
            "StartRow":           0,
            "EndRow":             25,
            "SearchColumn":       OrdersFilterTestData.SEARCH_COLUMN_NOTES,
            "WhereClause":        OrdersFilterTestData.WHERE_EQUALS,
            "Value1":             notes,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_notes_like(partial_notes: str) -> dict:
        """Filter: Notes Like <partial>."""
        return {
            "StartRow":           0,
            "EndRow":             25,
            "SearchColumn":       OrdersFilterTestData.SEARCH_COLUMN_NOTES,
            "WhereClause":        OrdersFilterTestData.WHERE_LIKE,
            "Value1":             partial_notes,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_priority_equals(priority: int) -> dict:
        """Filter: Priority Equals <value>."""
        return {
            "StartRow":           0,
            "EndRow":             25,
            "SearchColumn":       OrdersFilterTestData.SEARCH_COLUMN_PRIORITY,
            "WhereClause":        OrdersFilterTestData.WHERE_EQUALS,
            "Value1":             str(priority),
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_required_date_equals(required_date: str) -> dict:
        """Filter: RequiredDate Equals <date>."""
        return {
            "StartRow":           0,
            "EndRow":             25,
            "SearchColumn":       OrdersFilterTestData.SEARCH_COLUMN_REQUIRED_DATE,
            "WhereClause":        OrdersFilterTestData.WHERE_EQUALS,
            "Value1":             required_date,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_required_date_between(date_from: str, date_to: str) -> dict:
        """Filter: RequiredDate Between <date1> and <date2>."""
        return {
            "StartRow":           0,
            "EndRow":             25,
            "SearchColumn":       OrdersFilterTestData.SEARCH_COLUMN_REQUIRED_DATE,
            "WhereClause":        OrdersFilterTestData.WHERE_BETWEEN,
            "Value1":             date_from,
            "Value2":             date_to,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_order_type(order_type: str) -> dict:
        """Filter by OrderType (Pending / Open)."""
        return {
            "StartRow":           0,
            "EndRow":             25,
            "OrderType":          order_type,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_view_type(view_type: str) -> dict:
        """Filter by ViewType (Order Headers / Order Lines)."""
        return {
            "StartRow":           0,
            "EndRow":             25,
            "ViewType":           view_type,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_trans_type(trans_type: str) -> dict:
        """Filter by TransType (Pick / Put Away / Count)."""
        return {
            "StartRow":           0,
            "EndRow":             25,
            "TransType":          trans_type,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_pagination_params(start_row: int, end_row: int) -> dict:
        """Return pagination params."""
        return {
            "StartRow":           start_row,
            "EndRow":             end_row,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_sort_params(sort_column: str, sort_order: str) -> dict:
        """Return sorting params."""
        return {
            "StartRow":           0,
            "EndRow":             25,
            "SortColumn":         sort_column,
            "SortOrder":          sort_order,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_order_number_and_order_type(
        order_number: str,
        order_type: str,
    ) -> dict:
        """Combined filter: OrderNumber + OrderType."""
        return {
            "StartRow":           0,
            "EndRow":             25,
            "SearchColumn":       OrdersFilterTestData.SEARCH_COLUMN_ORDER_NUMBER,
            "WhereClause":        OrdersFilterTestData.WHERE_EQUALS,
            "Value1":             order_number,
            "OrderType":          order_type,
            "SubStateDescription": "",
        }

    # ------------------------------------------------------------------ #
    # Negative / invalid param factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_invalid_search_column_params() -> dict:
        """Negative: invalid SearchColumn value."""
        return {
            "StartRow":     0,
            "EndRow":       25,
            "SearchColumn": "InvalidColumnXYZ",
            "WhereClause":  OrdersFilterTestData.WHERE_EQUALS,
            "Value1":       "test",
        }

    @staticmethod
    def get_between_missing_value2_params(value1: str) -> dict:
        """Negative: Between filter without Value2."""
        return {
            "StartRow":     0,
            "EndRow":       25,
            "SearchColumn": OrdersFilterTestData.SEARCH_COLUMN_REQUIRED_DATE,
            "WhereClause":  OrdersFilterTestData.WHERE_BETWEEN,
            "Value1":       value1,
        }

    @staticmethod
    def get_invalid_date_format_params() -> dict:
        """Negative: invalid date format for date filter."""
        return {
            "StartRow":     0,
            "EndRow":       25,
            "SearchColumn": OrdersFilterTestData.SEARCH_COLUMN_REQUIRED_DATE,
            "WhereClause":  OrdersFilterTestData.WHERE_EQUALS,
            "Value1":       "not-a-date",
        }

    @staticmethod
    def get_invalid_view_type_params() -> dict:
        """Negative: invalid ViewType value."""
        return {
            "StartRow":   0,
            "EndRow":     25,
            "ViewType":   "InvalidViewType",
        }

    @staticmethod
    def get_invalid_order_type_params() -> dict:
        """Negative: invalid OrderType value."""
        return {
            "StartRow":   0,
            "EndRow":     25,
            "OrderType":  "InvalidOrderType",
        }

    # @staticmethod
    # def get_non_existing_order_number_params() -> dict:
    #     """Negative: order number that does not exist."""
    #     return {
    #         "StartRow":            0,
    #         "EndRow":              25,
    #         "SearchColumn":        OrdersFilterTestData.SEARCH_COLUMN_ORDER_NUMBER,
    #         "WhereClause":         OrdersFilterTestData.WHERE_EQUALS,
    #         "Value1":              f"NONEXIST_{str(uuid4())[:8]}",
    #         "SubStateDescription": "",
    #     }

    @staticmethod
    def get_non_existing_order_number_params() -> dict:
        """Negative: order number that does not exist."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "OrderNumber": f"NONEXIST_{str(uuid4())[:8]}",
            "SubStateDescription": "Pending",
        }