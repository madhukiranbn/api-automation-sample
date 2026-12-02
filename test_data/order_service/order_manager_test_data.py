"""
Test data for Order Service OrderManager + ManualTransaction APIs (Batch 3).

Covers (current Swagger):
  GET  /api/orders/OrderManager/userfielddata   -> order|GET|/api/orders/ordermanager/userfielddata
  PUT  /api/orders/OrderManager/userfielddata   -> order|PUT|/api/orders/ordermanager/userfielddata
  POST /api/orders/OrderManager/tempdata        -> order|POST|/api/orders/ordermanager/tempdata
  DELETE /api/orders/OrderManager/temp          -> order|DELETE|/api/orders/ordermanager/temp
  GET  /api/orders/ManualTransaction/locations  -> order|GET|/api/orders/manualtransaction/locations

Evidence:
  - Backend: OrderManagerController.cs — userfielddata GET/PUT, tempdata POST, temp DELETE.
  - Backend: OrderManualTransactionsController.cs — locations GET.
  - Service: OrderManagerService.cs —
      GetUserFieldLabelsAsync (no orderLineId) -> LegacyCommonResponse<List<OrderManagerUserFeildModel>>
      UpdateUserFieldLabelsAsync (no orderLineId) -> LegacyCommonResponse<OrderManagerUserFeildModel>
        (ResponseMessage "Record updated successfully." on ok=true)
      PopulateOrderManagerTempAsync -> LegacyCommonResponse<OrderManagerTempRequest>
        (ResponseMessage "Record inserted successfully." on ok=true)
      ClearOrderManagerTempAsync -> LegacyCommonResponse<string>
        (ResponseMessage "Record deleted successfully." on ok=true)
  - ManualTransactionService: GetLocationsAsync -> LegacyCommonResponse<List<InventoryMapItemQtyResponse>>
  - Response DTOs:
      OrderManagerUserFeildModel { UserField1..UserField10 }
      OrderManagerTempRequest { startRow, endRow, sortCol, searchColumn, searchString, ... filter fields }
      InventoryMapItemQtyResponse { itemQty:int, locationNumber:str, invMapID:guid, quarantine:bool }
  - LegacyCommonResponse<T>: { data, responseMessage, isExecuted, statusCode, messages }

NOTE_PP: All paths use the label-config path (no orderLineId) for userfielddata
         to avoid requiring an active order line prerequisite.
"""

from test_data.common.api_status_codes import APIStatusCodes


class OrderManagerTestData(APIStatusCodes):
    """Test data for OrderManager + ManualTransaction APIs."""

    # ------------------------------------------------------------------ #
    # Endpoints (current Swagger)
    # ------------------------------------------------------------------ #

    ENDPOINT_USERFIELDDATA = "/api/orders/OrderManager/userfielddata"
    ENDPOINT_TEMPDATA = "/api/orders/OrderManager/tempdata"
    ENDPOINT_TEMP = "/api/orders/OrderManager/temp"
    ENDPOINT_MANUAL_TRANSACTION_LOCATIONS = "/api/orders/ManualTransaction/locations"

    # ------------------------------------------------------------------ #
    # Legacy response envelope (LegacyCommonResponse<T>)
    # ------------------------------------------------------------------ #

    EXPECTED_LEGACY_ENVELOPE_FIELDS = (
        "data",
        "responseMessage",
        "isExecuted",
        "statusCode",
        "messages",
    )

    EXPECTED_RESPONSE_MESSAGE_DATA_AVAILABLE = "Data Available"
    EXPECTED_RESPONSE_MESSAGE_INSERTED = "Record inserted successfully."
    EXPECTED_RESPONSE_MESSAGE_UPDATED = "Record updated successfully."
    # Line-level PUT path (with orderLineId) returns a different message.
    EXPECTED_RESPONSE_MESSAGE_USERFIELD_UPDATED = "User field data updated successfully."
    EXPECTED_RESPONSE_MESSAGE_DELETED = "Record deleted successfully."

    # ------------------------------------------------------------------ #
    # OrderManagerUserFeildModel fields (note: typo "Feild" preserved from backend)
    # ------------------------------------------------------------------ #

    EXPECTED_USERFIELD_ITEM_FIELDS = (
        "userField1",
        "userField2",
        "userField3",
        "userField4",
        "userField5",
        "userField6",
        "userField7",
        "userField8",
        "userField9",
        "userField10",
    )

    # ------------------------------------------------------------------ #
    # InventoryMapItemQtyResponse fields
    # ------------------------------------------------------------------ #

    EXPECTED_LOCATION_ITEM_FIELDS = (
        "itemQty",
        "locationNumber",
        "invMapID",
        "quarantine",
    )

    # ------------------------------------------------------------------ #
    # Query param factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_userfielddata_no_orderline_params() -> dict:
        """No orderLineId — returns WSID-scoped user-field label configuration."""
        return {}

    @staticmethod
    def get_locations_no_filter_params() -> dict:
        """No ItemNumber filter — returns all inventory map items."""
        return {}

    @staticmethod
    def get_locations_non_existing_item_params() -> dict:
        """Non-existing ItemNumber — returns empty list."""
        return {"ItemNumber": "NONEXIST_ITEM_999999"}

    # ------------------------------------------------------------------ #
    # PUT userfielddata payload factory (label-config path, no orderLineId)
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_userfielddata_payload() -> dict:
        """
        Valid UpdateOrderLineUserFieldsRequest payload for the label-config PUT path.
        All 10 UserField labels are optional strings.
        Using automation-owned values that are safe to write to QA.
        """
        return {
            "userField1": "AUTO_UF1",
            "userField2": "AUTO_UF2",
            "userField3": "AUTO_UF3",
            "userField4": "AUTO_UF4",
            "userField5": "AUTO_UF5",
            "userField6": "AUTO_UF6",
            "userField7": "AUTO_UF7",
            "userField8": "AUTO_UF8",
            "userField9": "AUTO_UF9",
            "userField10": "AUTO_UF10",
        }

    # ------------------------------------------------------------------ #
    # POST tempdata payload factory
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_tempdata_payload() -> dict:
        """
        Valid OrderManagerTempRequest payload for POST /api/orders/OrderManager/tempdata.
        Populates the WSID working set with default params.
        All fields are optional strings.
        """
        return {
            "startRow": "0",
            "endRow": "25",
            "sortCol": "0",
            "sortOrder": "ASC",
            "searchColumn": "",
            "searchString": "",
            "ViewType": "Order Headers",
            "OrderType": "Pending",
        }

    @staticmethod
    def get_empty_tempdata_payload() -> dict:
        """Empty payload for negative/validation tests."""
        return {}
