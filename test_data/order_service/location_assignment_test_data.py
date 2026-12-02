"""
Test data for Order Service LocationAssignment + OrderManager menuindex APIs.

Covers (current Swagger, Lookups tag + OrderManager tag):
  GET /api/Admin/transactiontypecounts   -> order|GET|/api/admin/transactiontypecounts
  GET /api/Admin/locasscounttable        -> order|GET|/api/admin/locasscounttable
  GET /api/Admin/locationassignmentpick  -> order|GET|/api/admin/locationassignmentpick
  GET /api/Admin/locassputawaytable      -> order|GET|/api/admin/locassputawaytable
  GET /api/orders/OrderManager/menuindex -> order|GET|/api/orders/ordermanager/menuindex

Evidence:
  - Backend: LocationAssignmentController.cs — 4 [HttpGet] actions, all delegate to
    ILocationAssignmentService. All return LegacyCommonResponse<T>.
  - Backend: OrderManagerController.cs — menuindex returns LegacyCommonResponse<OrderManagerMenuModel>.
  - Response envelope: LegacyCommonResponse<T>
      { Data, ResponseMessage:"Data Available", IsExecuted:true, StatusCode, Messages }
  - LocationAssignment response DTOs (LocationAssignmentResponses.cs):
      TransactionTypeCountResponse { transactionType:str, count:int }
      LocationAssignmentCountResponse { orderNumber:str, itemCount:int, priority:int?, requiredDate:str }
      LocationAssignmentPickResponse { transactionTypes[], shortList[], allShortList[], fpzList[] }
      TransactionTypeTableResponse { orderNumber:str, itemCount:int, priority:int?, requiredDate:str }
  - OrderManagerMenuModel { openPicks, compPick, openPuts, compPuts, openCounts, compCounts,
      compAdjust, compLocChange, reprocCount }

NOTE_PP: All 5 endpoints are read-only GET endpoints. No mutation, no cleanup required.
         Data is QA-environment seeded/live — may return empty lists if no open transactions.
"""

from test_data.common.api_status_codes import APIStatusCodes


class LocationAssignmentTestData(APIStatusCodes):
    """Test data for LocationAssignment GET APIs + OrderManager menuindex."""

    # ------------------------------------------------------------------ #
    # Endpoints (current Swagger)
    # ------------------------------------------------------------------ #

    ENDPOINT_TRANSACTION_TYPE_COUNTS = "/api/Admin/transactiontypecounts"
    ENDPOINT_LOCASS_COUNT_TABLE = "/api/Admin/locasscounttable"
    ENDPOINT_LOCATION_ASSIGNMENT_PICK = "/api/Admin/locationassignmentpick"
    ENDPOINT_LOCASS_PUTAWAY_TABLE = "/api/Admin/locassputawaytable"
    # ENDPOINT_ORDER_MANAGER_MENU_INDEX = "/api/orders/OrderManager/menuindex"

    # ------------------------------------------------------------------ #
    # Legacy response envelope fields (LegacyCommonResponse<T>)
    # ------------------------------------------------------------------ #

    EXPECTED_LEGACY_ENVELOPE_FIELDS = (
        "data",
        "responseMessage",
        "isExecuted",
        "statusCode",
        "messages",
    )

    EXPECTED_RESPONSE_MESSAGE = "Data Available"

    # ------------------------------------------------------------------ #
    # TransactionTypeCountResponse item fields
    # ------------------------------------------------------------------ #

    EXPECTED_TRANSACTION_TYPE_COUNT_ITEM_FIELDS = (
        "transactionType",
        "count",
    )

    # ------------------------------------------------------------------ #
    # LocationAssignmentCountResponse / TransactionTypeTableResponse item fields
    # (shared by locasscounttable and locassputawaytable)
    # ------------------------------------------------------------------ #

    EXPECTED_LOCASS_TABLE_ITEM_FIELDS = (
        "orderNumber",
        "itemCount",
        "priority",
        "requiredDate",
    )

    # ------------------------------------------------------------------ #
    # LocationAssignmentPickResponse data fields
    # ------------------------------------------------------------------ #

    EXPECTED_PICK_RESPONSE_DATA_FIELDS = (
        "transactionTypes",
        "shortList",
        "allShortList",
        "fpzList",
    )

    # ------------------------------------------------------------------ #
    # OrderManagerMenuModel fields
    # ------------------------------------------------------------------ #

    EXPECTED_MENU_MODEL_FIELDS = (
        "openPicks",
        "compPick",
        "openPuts",
        "compPuts",
        "openCounts",
        "compCounts",
        "compAdjust",
        "compLocChange",
        "reprocCount",
    )

    # ------------------------------------------------------------------ #
    # Query param factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_pick_table_no_filter_params() -> dict:
        """No OrderNumber filter — returns all open Pick transactions."""
        return {}

    @staticmethod
    def get_pick_table_order_number_params(order_number: str) -> dict:
        """Filter by OrderNumber for GET /api/Admin/locationassignmentpick."""
        return {"OrderNumber": order_number}
