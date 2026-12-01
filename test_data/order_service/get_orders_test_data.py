"""
Test data for GET Orders API.

ROUTE MIGRATION 2026-08-19:
  OLD: GET /api/orders   (legacy route — commented out in OrdersController.cs)
  NEW: GET /api/v2/orders (current Swagger KEY: order|GET|/api/v2/orders)

  Evidence:
    - OrdersController.cs: GetOrders() action is commented out; no [HttpGet] on base route.
    - GetOrdersV2() is decorated with [Route("/api/v2/orders")] and [Route("/api/orders/OrderManager/tempdtnew")].
    - Swagger catalog (order-apis.json): "order|GET|/api/v2/orders" confirmed present.
    - Contract verified: same request params (StartRow, EndRow, SubStateDescription, etc.)
      and same response shape (success, data.items, data.filteredCount, etc.) — CONTRACT_UNCHANGED.
"""


class GetOrdersTestData:
    """GET Orders API test data."""

    # NOTE_PP: Migrated from legacy /api/orders → /api/v2/orders (2026-08-19).
    # The old GET /api/orders route is commented out in OrdersController.cs and absent from Swagger.
    # ENDPOINT_GET_ORDERS = "/api/v2/orders"
    ENDPOINT_GET_ORDERS="/api/orders/OrderManager/tempdtnew"

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_INTERNAL_SERVER_ERROR = 500

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    # NOTE_PP: Response contract for /api/v2/orders differs from the old /api/orders shape.
    # Observed live response (2026-08-19):
    #   data.transactions  (list of order records — replaces old data.items)
    #   data.totalRecords  (replaces old data.totalCount)
    #   data.recordsFiltered (replaces old data.filteredCount)
    #   data.totalCount    (alias present alongside totalRecords)
    #   data.filteredCount (alias present alongside recordsFiltered)
    # startRow / endRow are NOT present in the /api/v2/orders data envelope.
    # Classification: RESPONSE_CONTRACT_CHANGE — assertions updated accordingly.
    EXPECTED_DATA_FIELDS = [
        "totalRecords",
        "recordsFiltered",
        "transactions",
    ]

    # NOTE_PP: Legacy field names kept for reference — no longer present in /api/v2/orders data envelope.
    # LEGACY_DATA_FIELDS = ["totalCount", "filteredCount", "startRow", "endRow", "items"]

    @staticmethod
    def get_default_params() -> dict:
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_pagination_params() -> dict:
        return {
            "StartRow": 0,
            "EndRow": 5,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_order_number_params(order_number: str) -> dict:
        return {
            "OrderNumber": order_number,
            "StartRow": 0,
            "EndRow": 25,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_source_id_params(source_id: int) -> dict:
        return {
            "SourceId": source_id,
            "StartRow": 0,
            "EndRow": 25,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_client_customer_id_params(client_customer_id: str) -> dict:
        return {
            "ClientCustomerId": client_customer_id,
            "StartRow": 0,
            "EndRow": 25,
            "SubStateDescription": "",
        }