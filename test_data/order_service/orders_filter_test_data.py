
"""
Test data for Order Filter API.
GET /api/orders/OrderManager/tempdtnew

Covers all filter combinations, case values, trans types,
view types, order types, pagination, and sorting scenarios.

PLN-18052 (2026-11-25): get_create_order_payload() resolves itemId
at runtime via _resolve_item_id() instead of str(uuid4()).
A random UUID is not validated against Inventory and may create
orphaned OrderLine references.

See docs/PLN-18052-fix-summary.md.
"""

from datetime import datetime, timedelta, timezone
from random import choice
from uuid import uuid4

from test_data.order_service.create_order_test_data import _resolve_item_id


class OrdersFilterTestData:
    """Test data for GET /api/orders/OrderManager/tempdtnew filter scenarios."""

    # ------------------------------------------------------------------ #
    # Endpoints
    # ------------------------------------------------------------------ #

    ENDPOINT_GET_ORDERS_V2 = "/api/orders/OrderManager/tempdtnew"

    # Current Create Order endpoint:
    # POST /api/orders/OrderManager/ottemp
    ENDPOINT_CREATE_ORDER = "/api/orders/OrderManager/ottemp"

    # Legacy endpoint retained for reference.
    # Current Swagger exposes DELETE /api/orders/bulk-delete.
    ENDPOINT_DELETE_ORDER = "/api/orders"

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
    # SearchColumn values
    # ------------------------------------------------------------------ #

    SEARCH_COLUMN_ORDER_NUMBER = "OrderNumber"
    SEARCH_COLUMN_ITEM_NUMBER = "ItemNumber"
    SEARCH_COLUMN_NOTES = "Notes"
    SEARCH_COLUMN_PRIORITY = "Priority"
    SEARCH_COLUMN_REQUIRED_DATE = "RequiredDate"
    SEARCH_COLUMN_TOTE_ID = "ToteId"
    SEARCH_COLUMN_LINE_NUMBER = "LineNumber"
    SEARCH_COLUMN_LOT_NUMBER = "LotNumber"
    SEARCH_COLUMN_TRANS_TYPE = "TransType"
    SEARCH_COLUMN_EMERGENCY = "Emergency"
    SEARCH_COLUMN_LABEL = "Label"

    # ------------------------------------------------------------------ #
    # WhereClause values
    # ------------------------------------------------------------------ #

    WHERE_EQUALS = "Equals"
    WHERE_LIKE = "Like"
    WHERE_BETWEEN = "Between"

    # ------------------------------------------------------------------ #
    # TransType values
    # ------------------------------------------------------------------ #

    TRANS_TYPE_PICK = 1
    TRANS_TYPE_PUT_AWAY = 2
    TRANS_TYPE_COUNT = 3
    TRANS_TYPE_MOVE = 4

    # ------------------------------------------------------------------ #
    # ViewType values
    # ------------------------------------------------------------------ #

    VIEW_TYPE_ORDER_HEADERS = "Order Headers"
    VIEW_TYPE_ORDER_LINES = "Order Lines"

    # ------------------------------------------------------------------ #
    # OrderType values
    # ------------------------------------------------------------------ #

    ORDER_TYPE_PENDING = "Pending"
    ORDER_TYPE_OPEN = "Open"

    # ------------------------------------------------------------------ #
    # SortOrder values
    # ------------------------------------------------------------------ #

    SORT_ASC = "ASC"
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

    # Response contract for Order Manager tempdtnew.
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
        """Generate a unique order number."""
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
        """Return a date-only string."""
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
        Return a full Create Order payload with all values trackable
        for filter tests.

        PLN-18052:
        Resolve an Inventory Item ID through the shared resolver.
        Do not generate a random UUID for OrderLine.itemId.
        """

        item_id = _resolve_item_id()

        return {
            "orderNumber": (
                order_number
                or OrdersFilterTestData.generate_order_number()
            ),
            "typeId": 1,
            "sourceId": source_id,
            "clientCustomerId": choice(
                OrdersFilterTestData.CLIENT_CUSTOMER_IDS
            ),
            "importExportJobId": "filter-automation-test",
            "priority": priority,
            "requiredDate": (
                required_date
                or OrdersFilterTestData.get_future_required_date()
            ),
            "orderNotes": (
                notes
                or OrdersFilterTestData.generate_notes()
            ),
            "emergency": False,
            "label": False,
            "inProcess": False,
            "lines": [
                {
                    "lineNumber": 1,
                    "itemId": item_id,
                    "requestedQuantity": 1,
                    "unitOfMeasureId": None,
                    "lotNumber": "AUTO-LOT-FILTER",
                    "orderLineNotes": "Filter automation test line",
                    "toteId": None,
                    "userFields": {
                        "additionalProp1": "filter-test",
                        "additionalProp2": "automation",
                        "additionalProp3": "pytest",
                    },
                }
            ],
        }

    # ------------------------------------------------------------------ #
    # GET /api/orders/OrderManager/tempdtnew query parameters
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_default_params() -> dict:
        """Return minimal default GET parameters."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_order_number_equals(order_number: str) -> dict:
        """Filter: OrderNumber Equals."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SearchColumn": OrdersFilterTestData.SEARCH_COLUMN_ORDER_NUMBER,
            "WhereClause": OrdersFilterTestData.WHERE_EQUALS,
            "Value1": order_number,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_order_number_like(
        partial_order_number: str
    ) -> dict:
        """Filter: OrderNumber Like."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SearchColumn": OrdersFilterTestData.SEARCH_COLUMN_ORDER_NUMBER,
            "WhereClause": OrdersFilterTestData.WHERE_LIKE,
            "Value1": partial_order_number,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_notes_equals(notes: str) -> dict:
        """Filter: Notes Equals."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SearchColumn": OrdersFilterTestData.SEARCH_COLUMN_NOTES,
            "WhereClause": OrdersFilterTestData.WHERE_EQUALS,
            "Value1": notes,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_notes_like(partial_notes: str) -> dict:
        """Filter: Notes Like."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SearchColumn": OrdersFilterTestData.SEARCH_COLUMN_NOTES,
            "WhereClause": OrdersFilterTestData.WHERE_LIKE,
            "Value1": partial_notes,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_priority_equals(priority: int) -> dict:
        """Filter: Priority Equals."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SearchColumn": OrdersFilterTestData.SEARCH_COLUMN_PRIORITY,
            "WhereClause": OrdersFilterTestData.WHERE_EQUALS,
            "Value1": str(priority),
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_required_date_equals(
        required_date: str
    ) -> dict:
        """Filter: RequiredDate Equals."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SearchColumn": OrdersFilterTestData.SEARCH_COLUMN_REQUIRED_DATE,
            "WhereClause": OrdersFilterTestData.WHERE_EQUALS,
            "Value1": required_date,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_required_date_between(
        date_from: str,
        date_to: str,
    ) -> dict:
        """Filter: RequiredDate Between."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SearchColumn": OrdersFilterTestData.SEARCH_COLUMN_REQUIRED_DATE,
            "WhereClause": OrdersFilterTestData.WHERE_BETWEEN,
            "Value1": date_from,
            "Value2": date_to,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_order_type(order_type: str) -> dict:
        """Filter by OrderType."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "OrderType": order_type,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_view_type(view_type: str) -> dict:
        """Filter by ViewType."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "ViewType": view_type,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_trans_type(trans_type: str) -> dict:
        """Filter by TransType."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "TransType": trans_type,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_pagination_params(
        start_row: int,
        end_row: int,
    ) -> dict:
        """Return pagination parameters."""
        return {
            "StartRow": start_row,
            "EndRow": end_row,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_sort_params(
        sort_column: str,
        sort_order: str,
    ) -> dict:
        """Return sorting parameters."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SortColumn": sort_column,
            "SortOrder": sort_order,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_filter_by_order_number_and_order_type(
        order_number: str,
        order_type: str,
    ) -> dict:
        """Combined filter: OrderNumber + OrderType."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SearchColumn": OrdersFilterTestData.SEARCH_COLUMN_ORDER_NUMBER,
            "WhereClause": OrdersFilterTestData.WHERE_EQUALS,
            "Value1": order_number,
            "OrderType": order_type,
            "SubStateDescription": "",
        }

    # ------------------------------------------------------------------ #
    # Negative / invalid parameter factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_invalid_search_column_params() -> dict:
        """Negative: invalid SearchColumn value."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SearchColumn": "InvalidColumnXYZ",
            "WhereClause": OrdersFilterTestData.WHERE_EQUALS,
            "Value1": "test",
        }

    @staticmethod
    def get_between_missing_value2_params(value1: str) -> dict:
        """Negative: Between filter without Value2."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SearchColumn": OrdersFilterTestData.SEARCH_COLUMN_REQUIRED_DATE,
            "WhereClause": OrdersFilterTestData.WHERE_BETWEEN,
            "Value1": value1,
        }

    @staticmethod
    def get_invalid_date_format_params() -> dict:
        """Negative: invalid date format."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SearchColumn": OrdersFilterTestData.SEARCH_COLUMN_REQUIRED_DATE,
            "WhereClause": OrdersFilterTestData.WHERE_EQUALS,
            "Value1": "not-a-date",
        }

    @staticmethod
    def get_invalid_view_type_params() -> dict:
        """Negative: invalid ViewType."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "ViewType": "InvalidViewType",
        }

    @staticmethod
    def get_invalid_order_type_params() -> dict:
        """Negative: invalid OrderType."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "OrderType": "InvalidOrderType",
        }

    @staticmethod
    def get_non_existing_order_number_params() -> dict:
        """Negative: order number that does not exist."""
        return {
            "StartRow": 0,
            "EndRow": 25,
            "OrderNumber": f"NONEXIST_{str(uuid4())[:8]}",
            "SubStateDescription": "Pending",
        }
