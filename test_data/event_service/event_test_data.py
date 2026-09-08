"""
Test data constants and helpers for Event Service (Audit) API automation.

Base URL: config.base_url_core_service_dev
Swagger:  https://pickpro-core-service-dev.azurewebsites.net/swagger/v1/swagger.json
Tag:      Audit

Response shapes:
  EventTypeDto          { id: int, name: str, description: str, isActive: bool }
  AuditEventResponse    { tenantId, id, eventName, eventDescription, userId, userName,
                          workstationId?, workstationName?, correlationId, data, createdDate }
  PagedAuditEventResponse { items: [], totalCount, pageNumber, pageSize,
                             totalPages, hasNextPage, hasPreviousPage }
  AuditFilterDropdownItem { id: str?, description: str? }
"""

from test_data.common.api_status_codes import APIStatusCodes


class EventTestData(APIStatusCodes):
    """Test data and constants for the Core Service Event (Audit) APIs."""

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------
    ENDPOINT_EVENT_TYPES = "/api/audit/event-types"
    ENDPOINT_AUDIT_QUERY = "/api/audit"
    ENDPOINT_AUDIT_FILTER_TYPEAHEAD = "/api/audit/filter-typeahead"

    # Path-param endpoints — use helpers below
    # /api/audit/{id}
    # /api/audit/correlation/{correlationId}

    # ------------------------------------------------------------------
    # HTTP Status Codes (inherits from APIStatusCodes)
    # ------------------------------------------------------------------
    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_UNPROCESSABLE = 422

    # ------------------------------------------------------------------
    # Expected response fields
    # ------------------------------------------------------------------
    EXPECTED_EVENT_TYPE_FIELDS = ("id", "name", "description", "isActive")

    EXPECTED_AUDIT_EVENT_FIELDS = (
        "tenantId",
        "id",
        "eventName",
        "eventDescription",
        "userId",
        "userName",
        "correlationId",
        "data",
        "createdDate",
    )

    EXPECTED_PAGED_RESPONSE_FIELDS = (
        "items",
        "totalCount",
        "pageNumber",
        "pageSize",
        "totalPages",
        "hasNextPage",
        "hasPreviousPage",
    )

    EXPECTED_FILTER_DROPDOWN_FIELDS = ("id", "description")

    # ------------------------------------------------------------------
    # Supported filter-typeahead column names
    # ------------------------------------------------------------------
    VALID_FILTER_COLUMNS = (
        "Message",
        "Event Type",
        "Username",
        "Event Location",
    )

    # ------------------------------------------------------------------
    # Pagination constraints
    # ------------------------------------------------------------------
    DEFAULT_PAGE_SIZE = 50
    DEFAULT_PAGE_NUMBER = 1
    MAX_PAGE_SIZE = 200
    INVALID_PAGE_SIZE = 201  # Must trigger 400

    # ------------------------------------------------------------------
    # Invalid / edge-case values
    # ------------------------------------------------------------------
    NULL_GUID = "00000000-0000-0000-0000-000000000000"
    INVALID_GUID_FORMAT = "not-a-valid-guid"
    INVALID_COLUMN_NAME = "InvalidColumnXYZ"

    # ------------------------------------------------------------------
    # Endpoint helpers
    # ------------------------------------------------------------------
    @staticmethod
    def get_audit_by_id_endpoint(event_id: str) -> str:
        """Return path for GET /api/audit/{id}."""
        return f"/api/audit/{event_id}"

    @staticmethod
    def get_audit_by_correlation_id_endpoint(correlation_id: str) -> str:
        """Return path for GET /api/audit/correlation/{correlationId}."""
        return f"/api/audit/correlation/{correlation_id}"

    # ------------------------------------------------------------------
    # Query parameter helpers
    # ------------------------------------------------------------------
    @staticmethod
    def get_default_query_params() -> dict:
        """Return default query parameters for GET /api/audit."""
        return {
            "PageNumber": 1,
            "PageSize": 10,
        }

    @staticmethod
    def get_filter_typeahead_params(
        column_name: str,
        ignore_date_range: bool = True,
        message: str = None,
    ) -> dict:
        """Return query parameters for GET /api/audit/filter-typeahead."""
        params = {
            "columnName": column_name,
            "ignoreDateRange": str(ignore_date_range).lower(),
        }
        if message is not None:
            params["message"] = message
        return params

    @staticmethod
    def get_query_params_with_page_size(page_size: int) -> dict:
        """Return query parameters with a specific PageSize."""
        return {
            "PageNumber": 1,
            "PageSize": page_size,
        }

    @staticmethod
    def get_query_params_with_date_range(
        from_date: str,
        to_date: str,
    ) -> dict:
        """Return query parameters with date range filter."""
        return {
            "From": from_date,
            "To": to_date,
            "PageNumber": 1,
            "PageSize": 10,
        }

    @staticmethod
    def get_query_params_with_trans_type(trans_type: str) -> dict:
        """Return query parameters filtered by TransType (EventName)."""
        return {
            "TransType": trans_type,
            "PageNumber": 1,
            "PageSize": 10,
        }
