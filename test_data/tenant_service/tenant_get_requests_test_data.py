"""
Test data for Tenant Onboarding Service — GET /api/tenants.

KEY: tenant|GET|/api/tenants
Swagger contract: TenantOnboardingResponsePagedResultApiResponse
Observed response (2026-09-10): flat paged result — NO standard ApiResponse envelope.

CONTRACT_DRIFT recorded:
  Swagger references TenantOnboardingResponsePagedResultApiResponse which Swagger marks as
  a schema without explicit top-level fields documented. The deployed QA API returns a flat
  JSON object with keys: data (array), total (int), page (int), pageSize (int),
  totalPages (int), statusCounts (object).
  No success/message/errorCode envelope is present in the actual response.
  Assertions use the observed deployed contract. The Swagger schema reference name
  does not fully specify the envelope shape in the Swagger JSON.
"""

from datetime import datetime
from uuid import uuid4


class TenantGetRequestsTestData:
    """
    Test data for GET /api/tenants.

    Swagger: GET /api/tenants -> 200 TenantOnboardingResponsePagedResultApiResponse
    Auth: Bearer JWT (PickPro QA auth — same AuthService as Settings/Order/Inventory)

    Observed actual response shape (QA 2026-09-10):
      {
        "data": [ {...TenantRequestResponse...}, ... ],
        "total": <int>,
        "page": <int>,
        "pageSize": <int>,
        "totalPages": <int>,
        "statusCounts": { "Draft": <int>, "Submitted": <int>, ... }
      }

    CONTRACT_DRIFT: No success/message/errorCode envelope in deployed response.
    """

    # ------------------------------------------------------------------ #
    # Endpoint
    # ------------------------------------------------------------------ #

    ENDPOINT = "/api/tenants"

    # ------------------------------------------------------------------ #
    # Status codes (from Swagger contract)
    # ------------------------------------------------------------------ #

    STATUS_OK = 200
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403

    # ------------------------------------------------------------------ #
    # Pagination defaults (from xUnit evidence: default pageSize=10)
    # ------------------------------------------------------------------ #

    DEFAULT_PAGE = 1
    DEFAULT_PAGE_SIZE = 10

    # ------------------------------------------------------------------ #
    # Observed actual top-level response fields (CONTRACT_DRIFT noted above)
    # NOTE_PP: No success/message/errorCode envelope. Flat paged result.
    # ------------------------------------------------------------------ #

    EXPECTED_RESPONSE_FIELDS = [
        "data",
        "total",
        "page",
        "pageSize",
        "totalPages",
        "statusCounts",
    ]

    # ------------------------------------------------------------------ #
    # Expected item fields in each data element (TenantRequestResponse DTO)
    # NOTE_PP: Confirmed from observed QA response and TenantRequestResponse.cs
    # ------------------------------------------------------------------ #

    EXPECTED_ITEM_FIELDS = [
        "id",
        "tenantName",
        "tenantCode",
        "status",
        "owner",
        "createdBy",
        "createdDate",
    ]

    # ------------------------------------------------------------------ #
    # Valid sort directions (from xUnit evidence)
    # ------------------------------------------------------------------ #

    SORT_DIR_ASC = "asc"
    SORT_DIR_DESC = "desc"

    # ------------------------------------------------------------------ #
    # Status filter values (from xUnit: controller normalises "On-Hold"->"OnHold")
    # ------------------------------------------------------------------ #

    STATUS_FILTER_DRAFT = "Draft"
    STATUS_FILTER_SUBMITTED = "Submitted"
    STATUS_FILTER_ON_HOLD_HYPHENATED = "On-Hold"  # NOTE_PP: Controller normalises to "OnHold"
    STATUS_FILTER_CANCELLED = "Cancelled"

    # ------------------------------------------------------------------ #
    # Query-param builders
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_default_params() -> dict:
        """Return default GET /api/tenants query params (page=1, pageSize=10)."""
        return {
            "page": TenantGetRequestsTestData.DEFAULT_PAGE,
            "pageSize": TenantGetRequestsTestData.DEFAULT_PAGE_SIZE,
        }

    @staticmethod
    def get_params_page1_size25() -> dict:
        """Return params requesting page 1 with 25 items per page."""
        return {"page": 1, "pageSize": 25}

    @staticmethod
    def get_params_page2() -> dict:
        """Return params requesting page 2 with default page size."""
        return {
            "page": 2,
            "pageSize": TenantGetRequestsTestData.DEFAULT_PAGE_SIZE,
        }

    @staticmethod
    def get_params_with_status_filter(status: str) -> dict:
        """Return params with a status filter applied."""
        return {
            "page": 1,
            "pageSize": TenantGetRequestsTestData.DEFAULT_PAGE_SIZE,
            "status": status,
        }

    @staticmethod
    def get_params_with_sort(sort_by: str, sort_dir: str) -> dict:
        """Return params with sort parameters applied."""
        return {
            "page": 1,
            "pageSize": TenantGetRequestsTestData.DEFAULT_PAGE_SIZE,
            "sortBy": sort_by,
            "sortDir": sort_dir,
        }

    @staticmethod
    def get_params_with_tenant_name_filter(filter_value: str) -> dict:
        """Return params with filterTenantName column filter applied."""
        return {
            "page": 1,
            "pageSize": TenantGetRequestsTestData.DEFAULT_PAGE_SIZE,
            "filterTenantName": filter_value,
        }

    @staticmethod
    def get_params_on_hold_status() -> dict:
        """
        Return params with hyphenated On-Hold status filter.
        Backend controller normalises "On-Hold" -> "OnHold".
        The API should still return 200.
        """
        return {
            "page": 1,
            "pageSize": TenantGetRequestsTestData.DEFAULT_PAGE_SIZE,
            "status": TenantGetRequestsTestData.STATUS_FILTER_ON_HOLD_HYPHENATED,
        }
