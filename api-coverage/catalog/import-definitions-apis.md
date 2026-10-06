# Import Definitions API Catalog

_Service:_ Tenant Onboarding Service  
_Environment:_ QA  
_Swagger base URL:_ `https://pickpro-tenant-onboarding-service-qa.azurewebsites.net`  
_Harvested:_ 2026-09-11  
_Source:_ `swagger_tenant_raw.json` (local snapshot)  
_Owner:_ Gourav Babu (`tenant/import-definitions-gourav`)

> **CONTRACT_DRIFT (MAJOR):** The deployed QA Swagger uses **flat paths with query parameters** for all
> `id`-scoped operations, while the backend C# controller uses `{id:guid}` path parameters.
> Swagger is authoritative. All canonical KEYs and pytest requests use the deployed Swagger contract.
>
> Swagger: `PATCH /api/import-definitions?id=<guid>&tenantId=<guid>`  
> Backend: `PATCH /api/import-definitions/{id:guid}`  
>
> This drift is recorded here for coordinator review. Do not implement tests against the backend route.

---

## ImportDefinitions — 20 operations

| #  | Method | Swagger Path | Key | Auth |
|----|--------|-------------|-----|------|
| 27 | GET    | /api/import-definitions | tenant\|GET\|/api/import-definitions | Bearer |
| 28 | POST   | /api/import-definitions | tenant\|POST\|/api/import-definitions | Bearer |
| 29 | PATCH  | /api/import-definitions | tenant\|PATCH\|/api/import-definitions | Bearer |
| 30 | DELETE | /api/import-definitions | tenant\|DELETE\|/api/import-definitions | Bearer |
| 31 | GET    | /api/import-definitions/summary | tenant\|GET\|/api/import-definitions/summary | Bearer |
| 32 | GET    | /api/import-definitions/byid | tenant\|GET\|/api/import-definitions/byid | Bearer |
| 33 | POST   | /api/import-definitions/save-draft | tenant\|POST\|/api/import-definitions/save-draft | Bearer |
| 34 | POST   | /api/import-definitions/publish | tenant\|POST\|/api/import-definitions/publish | Bearer |
| 35 | POST   | /api/import-definitions/disable | tenant\|POST\|/api/import-definitions/disable | Bearer |
| 36 | POST   | /api/import-definitions/enable | tenant\|POST\|/api/import-definitions/enable | Bearer |
| 37 | POST   | /api/import-definitions/archive | tenant\|POST\|/api/import-definitions/archive | Bearer |
| 38 | POST   | /api/import-definitions/clone | tenant\|POST\|/api/import-definitions/clone | Bearer |
| 39 | POST   | /api/import-definitions/auto-map | tenant\|POST\|/api/import-definitions/auto-map | Bearer |
| 40 | POST   | /api/import-definitions/run-preview | tenant\|POST\|/api/import-definitions/run-preview | Bearer |
| 41 | POST   | /api/import-definitions/publish-validation | tenant\|POST\|/api/import-definitions/publish-validation | Bearer |
| 42 | GET    | /api/import-definitions/reference/tenants | tenant\|GET\|/api/import-definitions/reference/tenants | Bearer |
| 43 | GET    | /api/import-definitions/reference/target-fields/{importTypeId} | tenant\|GET\|/api/import-definitions/reference/target-fields/{importtypeid} | Bearer |
| 44 | GET    | /api/import-definitions/reference/source-schemas | tenant\|GET\|/api/import-definitions/reference/source-schemas | Bearer |
| 45 | GET    | /api/import-definitions/reference/import-types | tenant\|GET\|/api/import-definitions/reference/import-types | Bearer |
| 46 | GET    | /api/import-definitions/reference/source-formats | tenant\|GET\|/api/import-definitions/reference/source-formats | Bearer |

---

### tenant|GET|/api/import-definitions — full contract

**Query parameters:**  
- `pageNumber` (int, optional, default=1) — page number  
- `pageSize` (int, optional, default=10) — page size  
- `sortBy` (string, optional) — sort field name  
- `sortOrder` (string, optional) — `asc` or `desc`  
- `search` (string, optional) — free text search  
- `status` (array[string], optional) — filter by status values  
- `importType` (array[string], optional) — filter by import type values  
- `sourceFormat` (array[string], optional) — filter by source format values  
- `category` (string, optional) — filter by category  

**CONTRACT_DRIFT:** Controller accepts `pageNumber` query param; Swagger may use `pageNumber` or similar.  

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<PagedResult<ImportDefinitionResponse>>` | Paged list |
| 401/403 | — | Unauthenticated/unauthorized |

**Inverse (cleanup):** None — read-only.

---

### tenant|POST|/api/import-definitions — full contract

**Body:** `CreateImportDefinitionRequest`  

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| tenantName | string? | no | maxLength: 255 |
| importType | string? | no | maxLength: 255 |
| sourceFormat | string? | no | maxLength: 255 |
| name | string? | no | maxLength: 255; auto-generated if blank |
| description | string? | no | maxLength: 255 |

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 201 | `ApiResponse<ImportDefinitionResponse>` | Created definition |
| 400 | `ApiResponse` | Invalid import type or service error |
| 401/403 | — | Unauthenticated/unauthorized |

**Inverse (cleanup):** `DELETE /api/import-definitions?id=<guid>` (only Draft allowed).

---

### tenant|PATCH|/api/import-definitions — full contract

**Query parameters:**  
- `id` (guid, required per Swagger) — definition id  
- `tenantId` (guid, optional per Swagger) — tenant id  

**Body:** `PatchImportDefinitionRequest` (all fields optional)

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<ImportDefinitionResponse>` | Updated definition |
| 400 | `ApiResponse` | Validation failure |
| 404 | `ApiResponse` | Not found |
| 401/403 | — | Unauthenticated/unauthorized |

**Inverse (cleanup):** `DELETE /api/import-definitions?id=<guid>`

---

### tenant|DELETE|/api/import-definitions — full contract

**Query parameters:**  
- `id` (guid, required per Swagger)  
- `tenantId` (guid, optional per Swagger)  

**Business rule:** Only Draft definitions can be deleted.

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse` | Deleted |
| 400 | `ApiResponse` | Not draft (`INVALID_STATUS`) |
| 404 | `ApiResponse` | Not found |
| 401/403 | — | Unauthenticated/unauthorized |

**Inverse:** None (is the inverse of POST).

---

### tenant|GET|/api/import-definitions/summary — full contract

No parameters.

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<ImportDefinitionSummaryResponse>` | Counts: Draft, Active, Disabled, Archived, Categories, Total |
| 401/403 | — | Unauthenticated/unauthorized |

**Inverse:** None — read-only.

---

### tenant|GET|/api/import-definitions/byid — full contract

**Query parameters:**  
- `id` (guid, required per Swagger)  
- `tenantId` (guid, optional per Swagger)  

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<ImportDefinitionResponse>` | Full definition |
| 404 | `ApiResponse` | Not found |
| 401/403 | — | Unauthenticated/unauthorized |

**Inverse:** None — read-only.

---

### tenant|POST|/api/import-definitions/save-draft — full contract

**Query parameters:**  
- `id` (guid, required per Swagger)  
- `tenantId` (guid, optional per Swagger)  

No body.

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<ImportDefinitionResponse>` | Saved as draft |
| 404 | `ApiResponse` | Not found |
| 400 | `ApiResponse` | Invalid state |
| 401/403 | — | Unauthenticated/unauthorized |

---

### tenant|POST|/api/import-definitions/publish — full contract

**Query parameters:**  
- `id` (guid, required per Swagger)  
- `tenantId` (guid, optional per Swagger)  

**Business rules:**  
- Draft -> Active  
- Runs full publish validation internally  
- Returns 409 if another Active definition exists for the same import type  
- Returns 400 if publish validation fails  

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<ImportDefinitionResponse>` | Published (Draft->Active) |
| 400 | `ApiResponse` | Validation failed (`PUBLISH_VALIDATION_FAILED`) |
| 404 | `ApiResponse` | Not found |
| 409 | `ApiResponse` | Active definition exists (`ACTIVE_DEFINITION_EXISTS`) |

---

### tenant|POST|/api/import-definitions/disable — full contract

**Query parameters:**  
- `id` (guid, required per Swagger)  
- `tenantId` (guid, optional per Swagger)  

**Business rule:** Active -> Disabled.

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<ImportDefinitionResponse>` | Disabled |
| 400 | `ApiResponse` | Not Active (`INVALID_STATUS`) |
| 404 | `ApiResponse` | Not found |

---

### tenant|POST|/api/import-definitions/enable — full contract

**Query parameters:**  
- `id` (guid, required per Swagger)  
- `tenantId` (guid, optional per Swagger)  

**Business rule:** Disabled -> Active. Returns 409 if another Active definition exists.

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<ImportDefinitionResponse>` | Enabled (Active) |
| 400 | `ApiResponse` | Not Disabled (`INVALID_STATUS`) |
| 404 | `ApiResponse` | Not found |
| 409 | `ApiResponse` | Active definition exists (`ACTIVE_DEFINITION_EXISTS`) |

---

### tenant|POST|/api/import-definitions/archive — full contract

**Query parameters:**  
- `id` (guid, required per Swagger)  
- `tenantId` (guid, optional per Swagger)  

**Business rule:** Active or Disabled -> Archived.

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<ImportDefinitionResponse>` | Archived |
| 400 | `ApiResponse` | Invalid status |
| 404 | `ApiResponse` | Not found |

---

### tenant|POST|/api/import-definitions/clone — full contract

**Query parameters:**  
- `id` (guid, required per Swagger)  
- `tenantId` (guid, optional per Swagger)  

**Business rule:** Deep-clones as new Draft with "(Copy)" name suffix and new code.

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 201 | `ApiResponse<ImportDefinitionResponse>` | Cloned definition |
| 404 | `ApiResponse` | Not found |

---

### tenant|POST|/api/import-definitions/auto-map — full contract

**Query parameters:**  
- `id` (guid, required per Swagger)  
- `tenantId` (guid, optional per Swagger)  

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<ImportDefinitionAutoMapResponse>` | Auto-mapped (Definition + Mapped count + Skipped count) |
| 404 | `ApiResponse` | Not found |

---

### tenant|POST|/api/import-definitions/run-preview — full contract

**Query parameters:**  
- `id` (guid, required per Swagger)  
- `tenantId` (guid, optional per Swagger)  

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<ImportDefinitionRunPreviewResponse>` | Preview result |
| 404 | `ApiResponse` | Not found |

---

### tenant|POST|/api/import-definitions/publish-validation — full contract

**Query parameters:**  
- `id` (guid, required per Swagger)  
- `tenantId` (guid, optional per Swagger)  

**Note:** Idempotent — does NOT change any state.

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<ImportDefinitionPublishValidationResponse>` | Checks + failures list |
| 404 | `ApiResponse` | Not found |

---

### tenant|GET|/api/import-definitions/reference/tenants — full contract

No parameters.

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<IReadOnlyList<string>>` | List of tenant display names |

---

### tenant|GET|/api/import-definitions/reference/target-fields/{importtypeid} — full contract

**Path parameters:**  
- `importTypeId` (string, required) — e.g. `Pick Transaction`  

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<TargetFieldCatalogResponse>` | Required + Optional field lists |
| 404 | `ApiResponse` | Unknown import type |

---

### tenant|GET|/api/import-definitions/reference/source-schemas — full contract

No parameters.

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<Dictionary<string,object>>` | Sample source schemas |

---

### tenant|GET|/api/import-definitions/reference/import-types — full contract

No parameters.

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<IReadOnlyList<ImportTypeReferenceResponse>>` | List: Value, TypeCode, Category |

---

### tenant|GET|/api/import-definitions/reference/source-formats — full contract

No parameters.

**Responses:**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse<IReadOnlyList<SourceFormatReferenceResponse>>` | List: Value, FormatCode |

---

## Contract Drift Summary

| KEY | Swagger Contract | Backend Contract | Classification |
|-----|-----------------|-----------------|----------------|
| All id-scoped ops | `?id=<guid>` query param | `/{id:guid}` path param | CONTRACT_DRIFT |
| tenant\|GET\|/api/import-definitions | `pageNumber` query param | `pageNumber` C# param | MATCH |
| tenant\|DELETE\|/api/import-definitions | `?id=` query param | `/{id:guid}` path | CONTRACT_DRIFT |
