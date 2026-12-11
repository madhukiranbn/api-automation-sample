"""
Test data for Tenant Onboarding Service - Lookups controller.

Batch 3 KEYs covered by this module:
  tenant|GET|/api/tenant-onboarding/lookups
  tenant|GET|/api/tenant-onboarding/lookups/modules
  tenant|GET|/api/tenant-onboarding/lookups/applications
  tenant|GET|/api/tenant-onboarding/lookups/subscription-tiers
  tenant|GET|/api/tenant-onboarding/lookups/statuses

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Controller: TenantOnboarding.API/Controllers/LookupsController.cs (READ ONLY)
Route prefix: /api/tenant-onboarding/lookups
Auth: [Authorize] at class level — all endpoints require Bearer token
Owner: piyush-dev
Branch: piyush-dev
Batch: 3

Backend contract (LookupsController.cs — read-only evidence):
  All endpoints return ApiResponse<object>.Ok(data, message) on success.
  All endpoints return StatusCode(500, ApiResponse<object>.Fail(...)) on DB error,
    EXCEPT GetStatuses: as of commit 85faf4a7 (2026-12-10) the 500 return statement
    in its catch block was commented out (empty catch). The 500 error path for
    GetStatuses is therefore unobservable — tests continue to assert the 200 happy path
    only (the NOT_APPLICABLE note in test_tenant_lookups_api.py already covers this).
  All endpoints query only IsActive=true records.
  No query parameters. No path parameters (for this batch).

ApiResponse envelope shape (Shared.Infrastructure.Http.ApiResponse<T>):
  { success: bool, data: any, message: string|null, errorCode: string|null }

Cleanup: NONE — all endpoints are read-only. No automation-created data.
"""


class LookupsTestData:
    """Test data constants for Tenant Lookups controller endpoints."""

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------
    ENDPOINT_LOOKUPS_ALL = "/api/tenant-onboarding/lookups"
    ENDPOINT_LOOKUPS_MODULES = "/api/tenant-onboarding/lookups/modules"
    ENDPOINT_LOOKUPS_APPLICATIONS = "/api/tenant-onboarding/lookups/applications"
    ENDPOINT_LOOKUPS_SUBSCRIPTION_TIERS = (
        "/api/tenant-onboarding/lookups/subscription-tiers"
    )
    ENDPOINT_LOOKUPS_STATUSES = "/api/tenant-onboarding/lookups/statuses"

    # ------------------------------------------------------------------
    # HTTP status codes (from Swagger contract + controller evidence)
    # ------------------------------------------------------------------
    STATUS_OK = 200
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_INTERNAL_SERVER_ERROR = 500

    # ------------------------------------------------------------------
    # ApiResponse envelope fields
    # All Lookups endpoints wrap their response in ApiResponse<object>.
    # Source: Shared.Infrastructure.Http.ApiResponse<T> (read-only evidence).
    # ------------------------------------------------------------------
    ENVELOPE_FIELDS = ["success", "data", "message", "errorCode"]

    # ------------------------------------------------------------------
    # Expected success messages
    # Source: LookupsController.cs return statements (read-only evidence).
    # ------------------------------------------------------------------
    MSG_ALL_LOOKUPS = "Lookup data retrieved successfully."
    MSG_MODULES = "Module lookup data retrieved successfully."
    MSG_APPLICATIONS = "Application lookup data retrieved successfully."
    MSG_SUBSCRIPTION_TIERS = "Subscription tier lookup data retrieved successfully."
    MSG_STATUSES = "Onboarding status lookup data retrieved successfully."

    # ------------------------------------------------------------------
    # GET /api/tenant-onboarding/lookups (all)
    # data is an object with the following top-level keys.
    # Source: LookupsController.GetAllLookups anonymous object (read-only).
    # ------------------------------------------------------------------
    ALL_LOOKUPS_DATA_KEYS = [
        "modules",
        "applications",
        "subscriptionTiers",
        "onboardingStatuses",
        "applicationUrlStatuses",
        "contactTypes",
        "provisioningStepStatuses",
    ]

    # ------------------------------------------------------------------
    # GET /api/tenant-onboarding/lookups/modules
    # data is a list of { Id, ModuleCode, Description, ApplicationCatalogId }.
    # Source: LookupsController.GetModules Select projection (read-only).
    # NOTE_PP: JSON serialization of C# anonymous type uses camelCase by default.
    # ------------------------------------------------------------------
    MODULE_ITEM_FIELDS = ["id", "moduleCode", "description", "applicationCatalogId"]

    # ------------------------------------------------------------------
    # GET /api/tenant-onboarding/lookups/applications
    # data is a list of { Id, ApplicationCode, Description }.
    # Source: LookupsController.GetApplications Select projection (read-only).
    # ------------------------------------------------------------------
    APPLICATION_ITEM_FIELDS = ["id", "applicationCode", "description"]

    # ------------------------------------------------------------------
    # GET /api/tenant-onboarding/lookups/subscription-tiers
    # data is a list of { Id, TierCode, Description, TenantDbModel }.
    # Source: LookupsController.GetSubscriptionTiers Select projection (read-only).
    # ------------------------------------------------------------------
    SUBSCRIPTION_TIER_ITEM_FIELDS = ["id", "tierCode", "description", "tenantDbModel"]

    # ------------------------------------------------------------------
    # GET /api/tenant-onboarding/lookups/statuses
    # data is a list of { Id, StatusCode, Description }.
    # Source: LookupsController.GetStatuses Select projection (read-only).
    # ------------------------------------------------------------------
    STATUS_ITEM_FIELDS = ["id", "statusCode", "description"]

    # ------------------------------------------------------------------
    # GET /api/tenant-onboarding/lookups/contact-types
    # data is a list of { Id, TypeCode, Description }.
    # Source: LookupsController.GetContactTypes Select projection (read-only).
    # ------------------------------------------------------------------
    ENDPOINT_LOOKUPS_CONTACT_TYPES = "/api/tenant-onboarding/lookups/contact-types"
    MSG_CONTACT_TYPES = "Contact type lookup data retrieved successfully."
    CONTACT_TYPE_ITEM_FIELDS = ["id", "typeCode", "description"]
