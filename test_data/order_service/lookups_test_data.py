"""
Test data for Order Service Lookups APIs.

Covers all five read-only lookup endpoints (current Swagger):
  GET /api/lookups/order-states
  GET /api/lookups/order-line-statuses
  GET /api/lookups/order-sources
  GET /api/lookups/order-types
  GET /api/lookups/wave-statuses

Evidence:
  - Swagger catalog: api-coverage/catalog/order-apis.json (Lookups tag, 5 GET ops).
  - Backend: LookupsController.cs — 5 [HttpGet] actions, all delegate to ILookupService,
    all accept GetLookupRequest (query: ActiveOnly bool?), all return ApiResponse<PagedLookupResponse>.
  - Response contract (LookupResponse.cs):
      PagedLookupResponse { TotalCount, FilteredCount, StartRow, EndRow, Items[] }
      LookupResponse (each item) { Id:int, Description:string, SortOrder:int?, IsActive:bool }
  - Developer scenario intelligence (LookupServiceTests / LookupsControllerTests):
      ActiveOnly=true / false / null filter forwarding, empty-page handling, field mapping.

NOTE_PP: These are read-only lookups seeded via DB migrations — no mutation, no cleanup required.
"""

from test_data.common.api_status_codes import APIStatusCodes


class LookupsTestData(APIStatusCodes):
    """Test data + endpoint constants for the 5 Order Lookups GET APIs."""

    # ------------------------------------------------------------------ #
    # Endpoints (current Swagger)
    # ------------------------------------------------------------------ #

    ENDPOINT_ORDER_STATES = "/api/lookups/order-states"
    ENDPOINT_ORDER_LINE_STATUSES = "/api/lookups/order-line-statuses"
    ENDPOINT_ORDER_SOURCES = "/api/lookups/order-sources"
    ENDPOINT_ORDER_TYPES = "/api/lookups/order-types"
    ENDPOINT_WAVE_STATUSES = "/api/lookups/wave-statuses"

    # All 5 endpoints keyed by a short label — used for parametrization.
    ALL_LOOKUP_ENDPOINTS = {
        "order-states": ENDPOINT_ORDER_STATES,
        "order-line-statuses": ENDPOINT_ORDER_LINE_STATUSES,
        "order-sources": ENDPOINT_ORDER_SOURCES,
        "order-types": ENDPOINT_ORDER_TYPES,
        "wave-statuses": ENDPOINT_WAVE_STATUSES,
    }

    # ------------------------------------------------------------------ #
    # Expected response structure (from LookupResponse.cs)
    # ------------------------------------------------------------------ #

    EXPECTED_TOP_LEVEL_FIELDS = (
        "success",
        "data",
        "message",
        "errorCode",
    )

    EXPECTED_DATA_FIELDS = (
        "totalCount",
        "filteredCount",
        "startRow",
        "endRow",
        "items",
    )

    EXPECTED_ITEM_FIELDS = (
        "id",
        "description",
        "sortOrder",
        "isActive",
    )

    # ------------------------------------------------------------------ #
    # Query param factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_no_filter_params() -> dict:
        """No filter — returns all records (ActiveOnly omitted)."""
        return {}

    @staticmethod
    def get_active_only_params() -> dict:
        """Filter: ActiveOnly=true — only active records."""
        return {"ActiveOnly": "true"}

    @staticmethod
    def get_inactive_only_params() -> dict:
        """Filter: ActiveOnly=false — only inactive records."""
        return {"ActiveOnly": "false"}
