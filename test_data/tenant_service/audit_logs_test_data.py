"""
Test data for Tenant Onboarding Service - AuditLogs controller.

Batch 4 KEYs covered by this module:
  tenant|GET|/api/tenant-onboarding/audit-logs
  tenant|GET|/api/tenant-onboarding/audit-logs/by-request/{recordId}

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Controller: TenantOnboarding.API/Controllers/AuditLogsController.cs (READ ONLY)
Route prefix: /api/tenant-onboarding/audit-logs
Auth: [Authorize] at class level — all endpoints require Bearer token
Owner: piyush-dev
Branch: piyush-dev
Batch: 4

Backend contract (read-only evidence):
  GET /audit-logs -> ApiResponse<PagedResult<AuditLogResponse>> (200)
    query params: page (default 1), pageSize (default 50)
  GET /audit-logs/by-request/{recordId} -> ApiResponse<IReadOnlyList<AuditLogResponse>>
    200 on success; 404 when result.Success is false.

Cleanup: NONE for GET list. by-request H-case uses an automation-created
tenant (cleaned up by the test file's fixture).
"""


class AuditLogsTestData:
    """Test data constants for Tenant AuditLogs controller endpoints."""

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------
    ENDPOINT_AUDIT_LOGS = "/api/tenant-onboarding/audit-logs"
    ENDPOINT_AUDIT_LOGS_BY_REQUEST = "/api/tenant-onboarding/audit-logs/by-request/{recordId}"

    # ------------------------------------------------------------------
    # HTTP status codes (from Swagger contract + controller evidence)
    # ------------------------------------------------------------------
    STATUS_OK = 200
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_INTERNAL_SERVER_ERROR = 500

    # ------------------------------------------------------------------
    # ApiResponse envelope fields
    # Source: Shared.Infrastructure.Http.ApiResponse<T> (read-only evidence).
    # ------------------------------------------------------------------
    ENVELOPE_FIELDS = ["success", "data", "message", "errorCode"]

    # ------------------------------------------------------------------
    # PagedResult actual deployed fields
    # CONTRACT_DRIFT: deployed API returns items/totalCount not data/total.
    # Deployed shape: { items: list, totalCount: int, page: int, pageSize: int,
    #                   totalPages: int, hasNextPage: bool, hasPreviousPage: bool }
    # Source: QA probe 2026-10-09 (read-only evidence).
    # ------------------------------------------------------------------
    PAGED_FIELDS = ["items", "totalCount", "page", "pageSize", "totalPages"]
    PAGED_ITEMS_KEY = "items"
    PAGED_TOTAL_KEY = "totalCount"

    # ------------------------------------------------------------------
    # AuditLogResponse required fields
    # Source: AuditLogResponse.cs (read-only DTO evidence).
    # Only non-nullable fields are asserted as required.
    # ------------------------------------------------------------------
    AUDIT_LOG_REQUIRED_FIELDS = [
        "id",
        "tenantId",
        "entityName",
        "operationType",
        "recordId",
        "changedBy",
        "changedOn",
    ]

    # ------------------------------------------------------------------
    # Non-existent record id (guaranteed not to exist in QA)
    # ------------------------------------------------------------------
    NON_EXISTENT_RECORD_ID = "REQ-AUTO-AUDIT-NONEXISTENT-99999"

    # ------------------------------------------------------------------
    # Query param helpers
    # ------------------------------------------------------------------

    @staticmethod
    def get_default_params() -> dict:
        """Return default query params for GET /audit-logs."""
        return {"page": 1, "pageSize": 50}

    @staticmethod
    def get_by_request_endpoint(record_id: str) -> str:
        """Build the by-request endpoint for a given recordId."""
        return AuditLogsTestData.ENDPOINT_AUDIT_LOGS_BY_REQUEST.format(recordId=record_id)
