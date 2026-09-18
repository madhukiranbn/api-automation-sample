# Import Definitions — Backend/xUnit Enrichment

_Service:_ Tenant Onboarding Service  
_Owner:_ Gourav Babu (`tenant/import-definitions-gourav`)  
_Enriched:_ 2026-09-11  
_Sources:_  
- `ImportDefinitionsController.cs` (read-only)  
- `ImportDefinitionRequests.cs` (read-only)  
- `ImportDefinitionResponses.cs` (read-only)  
- `ImportDefinitionsControllerTests.cs` (scenario intelligence only)

---

## CONTRACT_DRIFT (MAJOR — affects all id-scoped operations)

| | Swagger (authoritative) | Backend source |
|---|---|---|
| PATCH, DELETE id-scoped | `PATCH /api/import-definitions?id=<guid>` | `PATCH /api/import-definitions/{id:guid}` |
| GET by id | `GET /api/import-definitions/byid?id=<guid>` | `GET /api/import-definitions/{id:guid}` |
| save-draft, publish, disable, enable, archive, clone, auto-map, run-preview, publish-validation | `POST /api/import-definitions/<action>?id=<guid>` | `POST /api/import-definitions/{id:guid}/<action>` |

**Decision:** All pytest tests use Swagger-defined paths and query parameters. Backend routes are NOT used.

---

## tenant|GET|/api/import-definitions

**DTO:** Query parameters (not a DTO class; controller method params)

| Field | Type | Annotations | Derived constraint |
|-------|------|-------------|-------------------|
| pageNumber | int | default=1 | page number; B case: page=9999 -> empty result |
| pageSize | int | default=10 | page size; B case: pageSize=25 -> at most 25 items |
| sortBy | string? | none | optional sort field |
| sortOrder | string? | none | optional asc/desc |
| search | string? | Trim() | optional free text |
| status | List<string>? | none | optional multi-value |
| importType | List<string>? | none | optional multi-value |
| sourceFormat | List<string>? | none | optional multi-value |
| category | string? | Trim() | optional |

**Response DTO (partial):** `ImportDefinitionResponse` within paged result.

**Developer-derived candidate API scenarios (from `ImportDefinitionsControllerTests.cs`):**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| GetDefinitions_ReturnsOkWithPagedResult | H | default params (page=1, pageSize=10) | 200 | Applicable | COVERED | test_get_import_definitions_returns_200 |
| GetDefinitions_WithFilters_PassesCorrectParameters | B | pageNumber=2, pageSize=25, search=abc, status=[Active], sortBy=name, sortOrder=asc | 200 | Applicable | COVERED | test_get_import_definitions_with_filters |

---

## tenant|POST|/api/import-definitions

**DTO:** `CreateImportDefinitionRequest`

| Field | C# Type | Annotations | Derived constraint |
|-------|---------|-------------|-------------------|
| TenantName | string? | [MaxLength(255)] | optional; max 255 chars |
| ImportType | string? | [MaxLength(255)] | optional; max 255 chars |
| SourceFormat | string? | [MaxLength(255)] | optional; max 255 chars |
| Name | string? | [MaxLength(255)] | optional; auto-generated if blank |
| Description | string? | [MaxLength(255)] | optional; max 255 chars |

**Note:** All fields optional — create accepts empty body (wizard launch call).

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| Create_WhenSuccessful_Returns201Created | H | valid CreateImportDefinitionRequest | 201 | Applicable | COVERED | test_create_import_definition_returns_201 |
| Create_WhenServiceFails_ReturnsBadRequest | V | invalid ImportType | 400 | Applicable | COVERED | test_create_import_definition_invalid_type_returns_400 |

---

## tenant|PATCH|/api/import-definitions

**Query params:** `id` (guid, required by Swagger), `tenantId` (optional)  
**DTO:** `PatchImportDefinitionRequest` (all nullable — partial update)

| Field | C# Type | Annotations | Derived constraint |
|-------|---------|-------------|-------------------|
| Name | string? | [MaxLength(255)] | optional; max 255 |
| Description | string? | [MaxLength(255)] | optional; max 255 |
| SourceDefinition | object? | nested | optional |
| SourceSchema | object? | nested | optional |
| Mappings | dict? | nested | optional |
| ValidationRules | list? | nested | optional |
| Transformations | list? | nested | optional |

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| Patch_WhenSuccessful_ReturnsOk | H | valid id + PatchImportDefinitionRequest{Name} | 200 | Applicable | COVERED | test_patch_import_definition_returns_200 |
| Patch_WhenNotFound_ReturnsNotFound | N | unknown id | 404 | Applicable | COVERED | test_patch_import_definition_not_found_returns_404 |

---

## tenant|DELETE|/api/import-definitions

**Query params:** `id` (guid, required by Swagger), `tenantId` (optional)  
**Business rule:** Only Draft definitions can be deleted.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| Delete_WhenSuccessful_ReturnsOk | H | Draft definition id | 200 | Applicable | COVERED | test_delete_import_definition_returns_200 |
| Delete_WhenNotDraft_ReturnsBadRequest | V | Active/non-Draft id | 400 | Applicable | COVERED | test_delete_import_definition_non_draft_returns_400 |

---

## tenant|GET|/api/import-definitions/summary

No request DTO. Returns counts by status.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| GetSummary_ReturnsOkWithCounts | H | no params | 200 | Applicable | COVERED | test_get_import_definitions_summary_returns_200 |

---

## tenant|GET|/api/import-definitions/byid

**Query params:** `id` (guid, required by Swagger), `tenantId` (optional)

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| GetById_WhenFound_ReturnsOk | H | valid id | 200 | Applicable | COVERED | test_get_import_definition_by_id_returns_200 |
| GetById_WhenNotFound_ReturnsNotFound | N | unknown id | 404 | Applicable | COVERED | test_get_import_definition_by_id_not_found_returns_404 |

---

## tenant|POST|/api/import-definitions/save-draft

**Query params:** `id` (guid), `tenantId` (optional). No body.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| SaveAsDraft_WhenSuccessful_ReturnsOk | H | valid id | 200 | Applicable | COVERED | test_save_draft_import_definition_returns_200 |

---

## tenant|POST|/api/import-definitions/publish

**Query params:** `id` (guid), `tenantId` (optional). No body.  
**Business rules:** Draft->Active; 409 on Active conflict; 400 on validation failure.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| Publish_WhenSuccessful_ReturnsOk | H | Draft id, passes validation | 200 | Applicable | COVERED | test_publish_import_definition_returns_200 |
| Publish_WhenActiveConflict_Returns409Conflict | C | id with existing Active conflict | 409 | Applicable | BLOCKED | Requires pre-existing Active definition for same import type; unsafe to create/destroy shared QA data |
| Publish_WhenValidationFails_ReturnsBadRequest | V | id failing validation | 400 | Applicable | COVERED | test_publish_import_definition_validation_fails_returns_400 |

---

## tenant|POST|/api/import-definitions/disable

**Query params:** `id` (guid), `tenantId` (optional). No body.  
**Business rule:** Active -> Disabled.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| Disable_WhenNotActive_ReturnsBadRequest | V | Draft/Disabled/Archived id | 400 | Applicable | COVERED | test_disable_import_definition_non_active_returns_400 |
| (happy path not explicitly in xUnit) | H | Active id | 200 | Applicable | COVERED | test_disable_import_definition_returns_200 |

---

## tenant|POST|/api/import-definitions/enable

**Query params:** `id` (guid), `tenantId` (optional). No body.  
**Business rule:** Disabled -> Active; 409 on Active conflict.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| Enable_WhenConflict_Returns409Conflict | C | Disabled id, Active conflict | 409 | Applicable | BLOCKED | Requires controlling Active uniqueness in QA; lifecycle state dependency |
| (happy path not explicitly in xUnit) | H | Disabled id | 200 | Applicable | COVERED | test_enable_import_definition_returns_200 |

---

## tenant|POST|/api/import-definitions/archive

**Query params:** `id` (guid), `tenantId` (optional). No body.  
**Business rule:** Active or Disabled -> Archived.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| Archive_WhenSuccessful_ReturnsOk | H | Active id | 200 | Applicable | COVERED | test_archive_import_definition_returns_200 |

---

## tenant|POST|/api/import-definitions/clone

**Query params:** `id` (guid), `tenantId` (optional). No body.  
**Business rule:** Deep-clones as Draft "(Copy)". Returns 201.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| Clone_WhenSuccessful_Returns201Created | H | valid id | 201 | Applicable | COVERED | test_clone_import_definition_returns_201 |

---

## tenant|POST|/api/import-definitions/auto-map

**Query params:** `id` (guid), `tenantId` (optional). No body.  
**Returns:** `ImportDefinitionAutoMapResponse` — Definition + Mapped count + Skipped count.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| AutoMap_WhenSuccessful_ReturnsOk | H | valid id with source schema | 200 | Applicable | COVERED | test_auto_map_import_definition_returns_200 |
| AutoMap_WhenNotFound_ReturnsNotFound | N | unknown id | 404 | Applicable | COVERED | test_auto_map_import_definition_not_found_returns_404 |

---

## tenant|POST|/api/import-definitions/run-preview

**Query params:** `id` (guid), `tenantId` (optional). No body.  
**Returns:** `ImportDefinitionRunPreviewResponse` — Definition + PreviewResult.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| RunPreview_WhenSuccessful_ReturnsOk | H | valid id with sample rows | 200 | Applicable | COVERED | test_run_preview_import_definition_returns_200 |

---

## tenant|POST|/api/import-definitions/publish-validation

**Query params:** `id` (guid), `tenantId` (optional). No body. Idempotent.  
**Returns:** `ImportDefinitionPublishValidationResponse` — AllPass + Checks + Failures.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| PublishValidation_ReturnsOkWithChecks | H | valid id | 200 | Applicable | COVERED | test_publish_validation_import_definition_returns_200 |

---

## tenant|GET|/api/import-definitions/reference/tenants

No request. Returns list of tenant display name strings.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| GetReferenceTenants_ReturnsOkWithList | H | no params | 200 | Applicable | COVERED | test_get_reference_tenants_returns_200 |

---

## tenant|GET|/api/import-definitions/reference/target-fields/{importtypeid}

**Path param:** `importTypeId` (string)  
**Returns:** `TargetFieldCatalogResponse` — Required + Optional field lists.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| GetTargetFields_WhenKnownType_ReturnsOk | H | importType="Pick Transaction" | 200 | Applicable | COVERED | test_get_target_fields_known_type_returns_200 |
| GetTargetFields_WhenUnknownType_ReturnsNotFound | N | importType="Unknown Type" | 404 | Applicable | COVERED | test_get_target_fields_unknown_type_returns_404 |

---

## tenant|GET|/api/import-definitions/reference/source-schemas

No request. Returns sample source schemas dict.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| GetSourceSchemas_ReturnsOk | H | no params | 200 | Applicable | COVERED | test_get_reference_source_schemas_returns_200 |

---

## tenant|GET|/api/import-definitions/reference/import-types

No request. Returns `ImportTypeReferenceResponse` list (Value, TypeCode, Category).

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| GetReferenceImportTypes_ReturnsOkWithAllTypes | H | no params | 200 | Applicable | COVERED | test_get_reference_import_types_returns_200 |

---

## tenant|GET|/api/import-definitions/reference/source-formats

No request. Returns `SourceFormatReferenceResponse` list (Value, FormatCode).

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| GetReferenceSourceFormats_ReturnsOkWithAllFormats | H | no params | 200 | Applicable | COVERED | test_get_reference_source_formats_returns_200 |

---

## Blocked Scenarios Summary

| KEY | Scenario | Blocker |
|-----|----------|---------|
| tenant\|POST\|/api/import-definitions/publish | 409 Active conflict | Requires pre-existing Active definition for same import type; unsafe to create/destroy shared QA data; requires full lifecycle pre-provisioning |
| tenant\|POST\|/api/import-definitions/enable | 409 Active conflict | Same; Active uniqueness constraint requires controlling QA environment state |
