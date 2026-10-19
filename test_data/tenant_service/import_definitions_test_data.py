"""
Test data for Tenant Onboarding Service — ImportDefinitions endpoints.

OWNER: Gourav Babu
BRANCH: tenant/import-definitions-gourav

CONTRACT_DRIFT (MAJOR - 2026-09-11):
  Backend controller uses {id:guid} path parameters.
  Deployed QA Swagger uses flat paths with ?id=<guid>&tenantId=<guid> query parameters.
  All test requests in this file follow the Swagger-deployed contract (query params).
  Backend routes are NOT used.

Swagger base URL: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net
Auth: Bearer JWT (same PickPro QA auth service as Settings/Order/Inventory)
"""

import uuid


class ImportDefinitionsTestData:
    """
    Test data constants and builders for all ImportDefinitions endpoint KEYs.

    Keys covered (Batch 1 - read-only):
      tenant|GET|/api/import-definitions
      tenant|GET|/api/import-definitions/summary
      tenant|GET|/api/import-definitions/byid
      tenant|GET|/api/import-definitions/reference/tenants
      tenant|GET|/api/import-definitions/reference/import-types
      tenant|GET|/api/import-definitions/reference/source-formats
      tenant|GET|/api/import-definitions/reference/source-schemas

    Keys covered (Batch 2 - mutating):
      tenant|POST|/api/import-definitions
      tenant|PATCH|/api/import-definitions
      tenant|DELETE|/api/import-definitions
      tenant|POST|/api/import-definitions/save-draft
      tenant|POST|/api/import-definitions/publish-validation
      tenant|POST|/api/import-definitions/auto-map
      tenant|GET|/api/import-definitions/reference/target-fields/{importtypeid}

    Keys covered (Batch 3 - lifecycle):
      tenant|POST|/api/import-definitions/publish
      tenant|POST|/api/import-definitions/disable
      tenant|POST|/api/import-definitions/enable
      tenant|POST|/api/import-definitions/archive
      tenant|POST|/api/import-definitions/clone
      tenant|POST|/api/import-definitions/run-preview
    """

    # ------------------------------------------------------------------ #
    # Base endpoints (Swagger-authoritative)
    # NOTE_PP: CONTRACT_DRIFT - all id-scoped actions use ?id= query param,
    #          NOT /{id} path param.
    # ------------------------------------------------------------------ #

    ENDPOINT_LIST = "/api/import-definitions"
    ENDPOINT_SUMMARY = "/api/import-definitions/summary"
    ENDPOINT_BY_ID = "/api/import-definitions/byid"
    ENDPOINT_SAVE_DRAFT = "/api/import-definitions/save-draft"
    ENDPOINT_PUBLISH = "/api/import-definitions/publish"
    ENDPOINT_DISABLE = "/api/import-definitions/disable"
    ENDPOINT_ENABLE = "/api/import-definitions/enable"
    ENDPOINT_ARCHIVE = "/api/import-definitions/archive"
    ENDPOINT_CLONE = "/api/import-definitions/clone"
    ENDPOINT_AUTO_MAP = "/api/import-definitions/auto-map"
    ENDPOINT_RUN_PREVIEW = "/api/import-definitions/run-preview"
    ENDPOINT_PUBLISH_VALIDATION = "/api/import-definitions/publish-validation"
    ENDPOINT_REFERENCE_TENANTS = "/api/import-definitions/reference/tenants"
    ENDPOINT_REFERENCE_TARGET_FIELDS = "/api/import-definitions/reference/target-fields/{importTypeId}"
    ENDPOINT_REFERENCE_SOURCE_SCHEMAS = "/api/import-definitions/reference/source-schemas"
    ENDPOINT_REFERENCE_IMPORT_TYPES = "/api/import-definitions/reference/import-types"
    ENDPOINT_REFERENCE_SOURCE_FORMATS = "/api/import-definitions/reference/source-formats"

    # ------------------------------------------------------------------ #
    # Status codes (from Swagger contract)
    # ------------------------------------------------------------------ #

    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_CONFLICT = 409

    # ------------------------------------------------------------------ #
    # Pagination defaults (from xUnit evidence: default pageSize=10)
    # ------------------------------------------------------------------ #

    DEFAULT_PAGE_NUMBER = 1
    DEFAULT_PAGE_SIZE = 10

    # ------------------------------------------------------------------ #
    # Known reference values (from xUnit GetReferenceImportTypes evidence)
    # NOTE_PP: "Pick Transaction" is a known import type per
    #          ImportDefinitionsControllerTests.cs GetReferenceImportTypes xUnit test.
    # ------------------------------------------------------------------ #

    KNOWN_IMPORT_TYPE = "Pick Transaction"
    KNOWN_IMPORT_TYPE_CODE = "PickTransaction"
    KNOWN_SOURCE_FORMAT_CODE = "CSV"

    KNOWN_SOURCE_FORMATS = ["CSV", "CustomDelimiter", "FixedWidth", "JSON", "PickProApi"]
    KNOWN_IMPORT_TYPE_CATEGORIES = ["Transaction Import", "Inventory Import", "Inventory Map Import"]

    # ------------------------------------------------------------------ #
    # Lifecycle constants (Batch 8)
    # ------------------------------------------------------------------ #
    # SourceFormat.PickProApi = 5. When a definition uses this source format,
    # publish validation skips the schema-confirmed and required-fields-mapped
    # checks (service: `if (!isPickProApi)`). Only Import Type, Tenant,
    # Source Format, and Name are required — all satisfiable with a bare Draft.
    # This makes a clean publish H-case achievable without PATCH-ing a full
    # source schema and target mappings.
    PICKPRO_API_SOURCE_FORMAT_ID = 5

    # Lifecycle action endpoints are already defined above (ENDPOINT_SAVE_DRAFT,
    # ENDPOINT_PUBLISH, ENDPOINT_DISABLE, ENDPOINT_ENABLE, ENDPOINT_ARCHIVE).
    # All are POST with query params ?tenantId & ?id and no request body.

    # Lifecycle statuses (ImportDefinitionStatus enum: Draft=1, Active=2, Disabled=3, Archived=4)

    STATUS_DRAFT = "Draft"
    STATUS_ACTIVE = "Active"
    STATUS_DISABLED = "Disabled"
    STATUS_ARCHIVED = "Archived"

    # Lifecycle error codes (from service)
    ERROR_INVALID_STATUS = "INVALID_STATUS"
    ERROR_PUBLISH_VALIDATION_FAILED = "PUBLISH_VALIDATION_FAILED"
    ERROR_ACTIVE_DEFINITION_EXISTS = "ACTIVE_DEFINITION_EXISTS"
    ERROR_NOT_FOUND = "NOT_FOUND"
    STATUS_UNPROCESSABLE = 422
    STATUS_UNAUTHORIZED_ONLY = 401


    # ------------------------------------------------------------------ #
    # Unique automation-owned name prefix for safe test isolation
    # NOTE_PP: All resources created by automation use this prefix so
    #          cleanup is unambiguous - only touch AUTO_ prefixed resources.
    # ------------------------------------------------------------------ #

    AUTO_PREFIX = "AUTO_IMP"

    # ------------------------------------------------------------------ #
    # Expected top-level response fields for ApiResponse envelope
    # NOTE_PP: ImportDefinitions responses use standard ApiResponse envelope
    #          (success, data, message, errorCode) unlike Tenants which
    #          had CONTRACT_DRIFT with flat paged results. Verify on first run.
    # ------------------------------------------------------------------ #

    EXPECTED_API_RESPONSE_FIELDS = ["success", "data"]

    # ------------------------------------------------------------------ #
    # Expected ImportDefinitionSummaryResponse fields
    # ------------------------------------------------------------------ #

    EXPECTED_SUMMARY_FIELDS = [
        "draft",
        "active",
        "disabled",
        "archived",
        "categories",
        "total",
    ]

    # ------------------------------------------------------------------ #
    # Expected ImportDefinitionResponse (core) fields
    # ------------------------------------------------------------------ #

    EXPECTED_DEFINITION_FIELDS = [
        "id",
        "importDefinitionId",
        "importType",
        "sourceFormat",
        "name",
        "status",
        "category",
        "createdBy",
        "createdDate",
    ]

    # ------------------------------------------------------------------ #
    # Expected ImportTypeReferenceResponse fields
    # ------------------------------------------------------------------ #

    EXPECTED_IMPORT_TYPE_FIELDS = ["value", "typeCode", "category"]

    # ------------------------------------------------------------------ #
    # Expected SourceFormatReferenceResponse fields
    # ------------------------------------------------------------------ #

    EXPECTED_SOURCE_FORMAT_FIELDS = ["value", "formatCode"]

    # ------------------------------------------------------------------ #
    # Expected TargetFieldCatalogResponse fields
    # ------------------------------------------------------------------ #

    EXPECTED_TARGET_FIELD_CATALOG_FIELDS = ["required", "optional"]

    EXPECTED_TARGET_FIELD_ITEM_FIELDS = ["name", "dataType", "isRequired"]

    # ------------------------------------------------------------------ #
    # Expected ImportDefinitionPublishValidationResponse fields
    # ------------------------------------------------------------------ #

    EXPECTED_PUBLISH_VALIDATION_FIELDS = ["allPass", "checks", "failures"]

    EXPECTED_PUBLISH_VALIDATION_CHECK_FIELDS = ["label", "pass"]

    # ------------------------------------------------------------------ #
    # Expected ImportDefinitionAutoMapResponse fields
    # ------------------------------------------------------------------ #

    EXPECTED_AUTO_MAP_FIELDS = ["definition", "mapped", "skipped"]

    # ------------------------------------------------------------------ #
    # Expected ImportDefinitionRunPreviewResponse fields
    # ------------------------------------------------------------------ #

    EXPECTED_RUN_PREVIEW_FIELDS = ["definition", "result"]

    EXPECTED_PREVIEW_RESULT_FIELDS = [
        "completed",
        "totalRecords",
        "validRecords",
        "errors",
    ]

    # ------------------------------------------------------------------ #
    # Query param builders
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_default_list_params() -> dict:
        """Return default GET /api/import-definitions query params."""
        return {
            "pageNumber": ImportDefinitionsTestData.DEFAULT_PAGE_NUMBER,
            "pageSize": ImportDefinitionsTestData.DEFAULT_PAGE_SIZE,
        }

    @staticmethod
    def get_list_params_with_pagination(page: int, page_size: int) -> dict:
        """Return list params with specific pagination."""
        return {"pageNumber": page, "pageSize": page_size}

    @staticmethod
    def get_list_params_with_search(search: str) -> dict:
        """Return list params with free text search."""
        return {
            "pageNumber": 1,
            "pageSize": ImportDefinitionsTestData.DEFAULT_PAGE_SIZE,
            "search": search,
        }

    @staticmethod
    def get_list_params_with_status_filter(status: str) -> dict:
        """Return list params with status filter."""
        return {
            "pageNumber": 1,
            "pageSize": ImportDefinitionsTestData.DEFAULT_PAGE_SIZE,
            "status": status,
        }

    @staticmethod
    def get_list_params_with_sort(sort_by: str, sort_order: str) -> dict:
        """Return list params with sort."""
        return {
            "pageNumber": 1,
            "pageSize": ImportDefinitionsTestData.DEFAULT_PAGE_SIZE,
            "sortBy": sort_by,
            "sortOrder": sort_order,
        }

    @staticmethod
    def get_list_params_full_filter() -> dict:
        """
        Return list params with multiple filters simultaneously.
        Developer scenario: GetDefinitions_WithFilters_PassesCorrectParameters
        """
        return {
            "pageNumber": 2,
            "pageSize": 25,
            "sortBy": "name",
            "sortOrder": "asc",
            "search": "AUTO_FILTER_NONEXISTENT",
            "status": "Active",
        }

    @staticmethod
    def get_id_params(definition_id: str) -> dict:
        """
        Return query params for id-scoped operations.
        CONTRACT_DRIFT: Swagger uses ?id= query param, not /{id} path param.
        """
        return {"id": str(definition_id)}

    @staticmethod
    def get_nonexistent_id_params() -> dict:
        """Return query params with a non-existent random UUID for 404 tests."""
        return {"id": str(uuid.uuid4())}

    # ------------------------------------------------------------------ #
    # CREATE request bodies
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_create_minimal_body() -> dict:
        """
        Minimal valid CREATE body — all fields are optional per contract.
        Backend creates a Draft definition; name is auto-generated.
        Developer scenario: Create_WhenSuccessful_Returns201Created
        """
        return {}

    @staticmethod
    def get_create_body_with_import_type(run_id: str) -> dict:
        """
        CREATE body with a known valid import type and unique auto-owned name.
        Used for lifecycle test prerequisites.
        NOTE_PP: STALE — uses string field names (importType/sourceFormat).
                 Use get_create_body_correct() for new tests.
        """
        return {
            "importType": ImportDefinitionsTestData.KNOWN_IMPORT_TYPE,
            "sourceFormat": ImportDefinitionsTestData.KNOWN_SOURCE_FORMAT_CODE,
            "name": f"{ImportDefinitionsTestData.AUTO_PREFIX}_{run_id}_DEF",
        }

    @staticmethod
    def get_create_body_invalid_type() -> dict:
        """
        CREATE body with an invalid importType to trigger 400.
        Developer scenario: Create_WhenServiceFails_ReturnsBadRequest
        NOTE_PP: STALE — uses string field names (importType/sourceFormat).
                 Use get_create_body_correct() for new tests.
        """
        return {
            "importType": "AUTO_INVALID_TYPE_NONEXISTENT_XYZ",
            "sourceFormat": "CSV",
            "name": "AUTO_INVALID_TYPE_TEST",
        }

    @staticmethod
    def get_create_body_correct(
        import_type_id: int,
        source_format_id: int,
        run_id: str,
    ) -> dict:
        """
        Correct CREATE body using integer FK IDs as required by the backend.

        POST /api/import-definitions?tenantId=<Guid>
        Body: CreateImportDefinitionRequest
          - importTypeId: int  (FK to ImportType table)
          - sourceFormatId: int (FK to SourceFormat table)
          - name: str (optional; auto-generated when blank)

        Root cause of historical HTTP 500:
          Old tests used string field names ('importType', 'sourceFormat').
          Correct fields are 'importTypeId' (int) and 'sourceFormatId' (int).
          Also requires ?tenantId=<Guid> query parameter.

        Probe confirmed: importTypeId=1 (PickTransaction), sourceFormatId=1 (CSV)
        → HTTP 201, status='Draft' (2026-10-09).
        """
        return {
            "importTypeId": import_type_id,
            "sourceFormatId": source_format_id,
            "name": f"{ImportDefinitionsTestData.AUTO_PREFIX}_{run_id}_DEF",
        }

    @staticmethod
    def get_create_body_with_description(
        import_type_id: int,
        source_format_id: int,
        run_id: str,
        description: str,
    ) -> dict:
        """
        CREATE body with optional description field.
        Used to verify description is persisted correctly via PATCH.
        """
        return {
            "importTypeId": import_type_id,
            "sourceFormatId": source_format_id,
            "name": f"{ImportDefinitionsTestData.AUTO_PREFIX}_{run_id}_DEF",
            "description": description,
        }

    # ------------------------------------------------------------------ #
    # PATCH request bodies
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_patch_name_body(new_name: str) -> dict:
        """Minimal PATCH body — updates name only."""
        return {"name": new_name}

    @staticmethod
    def get_patch_description_body(description: str) -> dict:
        """PATCH body — updates description only."""
        return {"description": description}

    # ------------------------------------------------------------------ #
    # Reference endpoint helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_target_fields_path(import_type: str) -> str:
        """
        Build the target-fields path with the importTypeId.
        Swagger path: /api/import-definitions/reference/target-fields/{importTypeId}
        """
        return ImportDefinitionsTestData.ENDPOINT_REFERENCE_TARGET_FIELDS.replace(
            "{importTypeId}", import_type
        )

    @staticmethod
    def get_target_fields_unknown_path() -> str:
        """Path with a guaranteed non-existent import type for 404 test."""
        return ImportDefinitionsTestData.ENDPOINT_REFERENCE_TARGET_FIELDS.replace(
            "{importTypeId}", "AUTO_UNKNOWN_IMPORT_TYPE_XYZ"
        )
