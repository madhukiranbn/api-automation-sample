# Tenant Onboarding Service — Backend/xUnit Enrichment

_Harvested: 2026-09-11_
_Swagger source: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json_
_Backend source: peaklogix-tenant-onboarding-service (read-only)_
_Owner (Tenants controller): Madhu_

---

## CONTRACT_DRIFT / BACKEND_DEFECT Register

| ID | KEY(s) | Swagger | Backend | Evidence | Impact |
|----|--------|---------|---------|----------|--------|
| CD-001 | tenant\|POST\|/api/tenants/validate-code | Global Bearer security | `[AllowAnonymous]` on controller action | Endpoint callable without Bearer token; 200 returned without auth | Tests do NOT assert 401 for unauthenticated requests. Both authenticated and unauthenticated 200 are verified. |
| CD-002 | tenant\|GET\|/api/tenants/{id}, tenant\|DELETE\|/api/tenants/{id} | 200 OK for valid GUID | `GetByIdAsync(_claims.TenantId, id)` and `DeleteAsync(_claims.TenantId, id)` filter by JWT TenantId | POST /api/tenants -> 201, Location GUID -> GET/DELETE that GUID -> 404. GET by requestNumber (no TenantId filter) -> 200. Automation user's TenantId claim does not match persisted record's TenantId. | H/S/X test cases for GET by GUID and DELETE by GUID BLOCKED. N and A cases COVERED. |

---

## SWAGGER_GAP Register

| ID | KEY(s) | Swagger | Observed | Notes |
|----|--------|---------|----------|-------|
| SG-001 | tenant\|POST\|/api/tenants/validate-code | No 200 response schema | `{ success: bool, data: { available: bool }, message: null, errorCode: null }` | ApiResponse<TenantCodeAvailabilityResponse> envelope. Assertions evidence-based. |
| SG-002 | tenant\|GET\|/api/tenants | No 200 response schema | `{ data: array, total: int, page: int, pageSize: int, totalPages: int, statusCounts: object }` | From controller source (read-only). |
| SG-003 | tenant\|POST\|/api/tenants | No 201 response schema | BuildCreateEchoPayload(): id (requestNumber), tenantName, tenantCode, status='Draft', createdBy, createdDate, etc. | From controller source (read-only). |
| SG-004 | tenant\|POST\|/api/tenants/draft | No 201 response schema | Same as SG-003 (same BuildCreateEchoPayload). | From controller source (read-only). |
| SG-005 | tenant\|GET\|/api/tenants/{id} | ApiResponse<TenantOnboardingResponse> documented | Envelope: { success, data, message, errorCode }. BLOCKED by CD-002. | Cannot verify 200 path due to TenantId scoping. |
| SG-006 | tenant\|GET\|/api/tenants/{requestnumber} | No 200 response schema | TenantRequestResponse: { id (requestNumber), tenantName, status, ... } | No ApiResponse wrapper; direct object return. |
| SG-007 | tenant\|GET\|/api/tenants/{requestnumber}/status | No 200 response schema | Same as SG-006 (GetUiByRequestNumberAsync). | |
| SG-008 | tenant\|PATCH\|/api/tenants/{requestnumber}/checklist | No 200 response schema | TenantRequestResponse: { id, tenantName, status, ... } | |

---

## Tenants Controller — Enrichment by KEY

---

### tenant|POST|/api/tenants/validate-code — enrichment

**Controller:** `TenantsController.ValidateCode([AllowAnonymous])`
**DTO:** `CheckTenantCodeRequest`

| Field | C# Type | Annotations | Derived constraint |
|-------|---------|-------------|-------------------|
| Code | string | none | Optional; no [Required]; empty string accepted |

**Response DTO:** `TenantCodeAvailabilityResponse` (inferred from ApiResponse<object> in xUnit)

| Field | C# Type | Notes |
|-------|---------|-------|
| available | bool | Nested under `data` in ApiResponse envelope |

**Developer-derived candidate API scenarios (TenantsControllerTests.cs):**

| Scenario | Case | Mock input | Expected status | Disposition | Automation test |
|----------|------|------------|-----------------|-------------|-----------------|
| ValidateCode_ReturnsOkWithAvailable | H | `{ Code: "C1" }` | 200 | COVERED | test_validate_code_api.py::test_validate_code_returns_200 |

**Additional scenarios from Swagger + DTO analysis:**

| Scenario | Case | Disposition | Automation test |
|----------|------|-------------|-----------------|
| Valid code returns 200 | H | COVERED | test_validate_code_returns_200 |
| Response envelope fields present | S | COVERED | test_validate_code_response_envelope_fields |
| data.available is bool | S | COVERED | test_validate_code_response_contains_available_field |
| Empty string code returns 200 | B | COVERED | test_validate_code_empty_string_returns_200 |
| Empty body returns 200 | B | COVERED | test_validate_code_empty_body_returns_200 |
| No Bearer token returns 200 (AllowAnonymous) | A | COVERED (CD-001) | test_validate_code_without_bearer_token_returns_200 |
| Valid Bearer token also returns 200 | A | COVERED | test_validate_code_with_bearer_token_also_returns_200 |

---

### tenant|GET|/api/tenants — enrichment

**Controller:** `TenantsController.GetRequests([FromQuery] params...)`
**Response:** Anonymous object `{ data, total, page, pageSize, totalPages, statusCounts }`

| Query Param | Type | Default | Notes |
|-------------|------|---------|-------|
| page | int | 1 | 1-based |
| pageSize | int | 10 | |
| status | string? | null | "On-Hold" normalized to "OnHold" by controller |
| search | string? | null | Matches tenant name and request ID |
| sortBy | string? | null | e.g. "tenantName" |
| sortDir | string? | null | "asc" or "desc" (default "desc") |
| subscription | string? | null | Global tier filter |
| filterTenantName | string? | null | Column filter (contains) |
| filterTenantCode | string? | null | Column filter (contains) |
| filterSubscription | string? | null | Takes precedence over subscription |
| filterCreatedDate | string? | null | Exact day e.g. "2026-09-01" |
| filterLastModifiedDate | string? | null | Exact day |

**Developer-derived candidate API scenarios (TenantsControllerTests.cs):**

| Scenario | Case | Disposition | Automation test |
|----------|------|-------------|-----------------|
| GetRequests_ReturnsOkWithPagedData | H | COVERED | test_get_tenants_returns_200 |
| GetRequests_WhenEmpty_ReturnsOkWithZeroTotal | B | COVERED | test_get_tenants_data_is_array (env-dependent, total>=0 asserted) |
| GetRequests_WithSortParams_PassesSortToService | B | COVERED | test_get_tenants_with_sort_params_returns_200 |
| GetRequests_WithColumnFilters_PassesFiltersToService | B | COVERED | test_get_tenants_with_filter_tenant_name_returns_200 |
| GetRequests_OnHoldStatusNormalisedToOnHold | B | COVERED | test_get_tenants_with_on_hold_status_filter_returns_200 |

---

### tenant|POST|/api/tenants — enrichment

**Controller:** `TenantsController.CreateRequest([FromBody] CreateTenantOnboardingRequest)`
**DTO:** `CreateTenantOnboardingRequest` — all fields optional (no [Required] annotations)

Key fields with constraints:

| Field | C# Type | Annotations | Notes |
|-------|---------|-------------|-------|
| LegalName | string? | [MaxLength(255)] | Optional |
| TenantName | string? | [MaxLength(255)] | UI alias for LegalName |
| TenantCode | string? | [MaxLength(100)] | Optional; duplicate check before create |
| Subscription | string? | [MaxLength(100)] | |
| TenantType | string? | [MaxLength(100)] | |
| AdminEmail | string? | [MaxLength(255)] | |
| Environment | string | [MaxLength(100)], default="Production" | Allowed: Production, Test-UAT, Dev |
| Region | string | [MaxLength(100)], default="US-EAST" | |

**Developer-derived candidate API scenarios (TenantsControllerTests.cs):**

| Scenario | Case | Disposition | Automation test |
|----------|------|-------------|-----------------|
| CreateRequest_WithNoTenantCode_ReturnsCreated | H | COVERED | test_create_tenant_returns_201, test_create_tenant_without_tenant_code_returns_201 |
| CreateRequest_WithExistingTenantCode_ReturnsBadRequest | C | COVERED | test_create_tenant_duplicate_code_returns_400 |
| CreateRequest_WhenServiceFails_ReturnsBadRequest | V | NOT_APPLICABLE | Internal service mock; no externally observable validation input triggers this without injecting service failure |

---

### tenant|POST|/api/tenants/draft — enrichment

**Controller:** `TenantsController.SaveDraftFromUiPayload([FromBody] CreateTenantOnboardingRequest)`
Same DTO as POST /api/tenants. Accepts empty/null fields (wizard launch pattern).

**Developer-derived candidate API scenarios (TenantsControllerTests.cs):**

| Scenario | Case | Disposition | Automation test |
|----------|------|-------------|-----------------|
| SaveDraftFromUiPayload_ReturnsCreated | H | COVERED | test_create_draft_returns_201 |
| SaveDraftFromUiPayload_WhenServiceFails_ReturnsBadRequest | V | NOT_APPLICABLE | Internal service mock; no external input triggers this without service injection |

**Additional scenarios:**

| Scenario | Case | Disposition | Automation test |
|----------|------|-------------|-----------------|
| Empty body (wizard launch) returns 201 | H/B | COVERED | test_create_draft_with_empty_body_returns_201 |
| Response status='Draft' | S | COVERED | test_create_draft_response_has_draft_status |
| Location header present | S | COVERED | test_create_draft_location_header_present |

---

### tenant|GET|/api/tenants/{id} — enrichment

**Controller:** `TenantsController.GetRequestById(Guid id)` — route constraint `{id:guid}`
**Service:** `GetByIdAsync(_claims.TenantId, id, ct)` — **TenantId-scoped**

**CONTRACT_DRIFT CD-002:** GetByIdAsync filters by `_claims.TenantId`. Automation user's TenantId claim does not match persisted record's TenantId. GET by GUID returns 404 for records just created by the automation user.

**Developer-derived candidate API scenarios (TenantsControllerTests.cs):**

| Scenario | Case | Disposition | Reason |
|----------|------|-------------|--------|
| GetRequestById_WhenFound_ReturnsOk | H | BLOCKED | CD-002: TenantId scoping prevents 200 response for automation-created records |
| GetRequestById_WhenNotFound_ReturnsNotFound | N | COVERED | test_get_tenant_by_id_nonexistent_guid_returns_404 |

---

### tenant|DELETE|/api/tenants/{id} — enrichment

**Controller:** `TenantsController.DeleteRequest(Guid id)` — route constraint `{id:guid}`
**Service:** `DeleteAsync(_claims.TenantId, id, ...)` — **TenantId-scoped**

**CONTRACT_DRIFT CD-002:** Same TenantId scoping as GET by GUID. DELETE returns 404 for automation-created records.

**Developer-derived candidate API scenarios (TenantsControllerTests.cs):**

| Scenario | Case | Disposition | Reason |
|----------|------|-------------|--------|
| DeleteRequest_WhenFound_ReturnsOk | H | BLOCKED | CD-002: TenantId scoping |
| DeleteRequest_WhenNotFound_ReturnsNotFound | N | COVERED | test_delete_tenant_nonexistent_guid_returns_404 |
| DeleteRequest_WhenValidationError_ReturnsBadRequest | V | BLOCKED | CD-002: Cannot reach non-Draft validation path without first accessing the record |

---

### tenant|GET|/api/tenants/{requestnumber} — enrichment

**Controller:** `TenantsController.GetRequestByRequestNumber(string requestNumber)`
**Service:** `GetUiByRequestNumberAsync(requestNumber, ct)` — **NOT TenantId-scoped**

**Developer-derived candidate API scenarios (TenantsControllerTests.cs):**

| Scenario | Case | Disposition | Automation test |
|----------|------|-------------|-----------------|
| GetRequestByRequestNumber_WhenFound_ReturnsOk | H | COVERED | test_get_tenant_by_request_number_returns_200 |
| GetRequestByRequestNumber_NotFound_ReturnsNotFound | N | COVERED | test_get_tenant_by_request_number_nonexistent_returns_404 |

---

### tenant|GET|/api/tenants/{requestnumber}/status — enrichment

**Controller:** `TenantsController.GetStatus(string requestNumber)`
**Service:** `GetUiByRequestNumberAsync(requestNumber, ct)` — same as GET by requestNumber

**Developer-derived candidate API scenarios (TenantsControllerTests.cs):**

| Scenario | Case | Disposition | Automation test |
|----------|------|-------------|-----------------|
| GetStatus_WhenFound_ReturnsOk | H | COVERED | test_get_tenant_status_returns_200 |
| GetStatus_WhenNotFound_ReturnsNotFound | N | COVERED | test_get_tenant_status_nonexistent_returns_404 |

**Additional scenarios:**

| Scenario | Case | Disposition | Automation test |
|----------|------|-------------|-----------------|
| status='Draft' for newly created tenant | S | COVERED | test_get_tenant_status_returns_draft_for_new_tenant |

---

### tenant|PATCH|/api/tenants/{requestnumber}/checklist — enrichment

**Controller:** `TenantsController.UpdateChecklist(string requestNumber, UpdateChecklistRequest)`
**DTO:** `UpdateChecklistRequest { Checklist: List<ChecklistItemDto> }`
**ChecklistItemDto:** `{ Label: string, Checked: bool }`

**Developer-derived candidate API scenarios (TenantsControllerTests.cs):**

| Scenario | Case | Disposition | Automation test |
|----------|------|-------------|-----------------|
| UpdateChecklist_WhenFound_ReturnsOk | H | COVERED | test_update_checklist_returns_200 |
| UpdateChecklist_WhenNotFound_ReturnsNotFound | N | COVERED | test_update_checklist_nonexistent_request_number_returns_404 |

**Additional scenarios:**

| Scenario | Case | Disposition | Automation test |
|----------|------|-------------|-----------------|
| Empty checklist list returns 200 | H/B | COVERED | test_update_checklist_with_empty_list_returns_200 |
| Multiple items (mix checked/unchecked) returns 200 | B | COVERED | test_update_checklist_with_multiple_items_returns_200 |
| Response id matches requestNumber | S | COVERED | test_update_checklist_response_id_matches_request_number |

---

## Remaining Tenants KEYs (Batches 2-4) — Enrichment Summary

| KEY | Controller Action | DTO | Notes |
|-----|------------------|-----|-------|
| tenant\|PUT\|/api/tenants/draft/{id} | UpdateDraftFromUiPayload | CreateTenantOnboardingRequest | 200/400/404; NOT_FOUND -> 404, validation -> 400 |
| tenant\|PUT\|/api/tenants/{id} | UpdateRequest | UpdateTenantOnboardingRequest | TenantId-scoped (CD-002 may apply) |
| tenant\|PUT\|/api/tenants/{requestnumber} | UpdateRequestByRequestNumber | UpdateTenantOnboardingRequest | Not TenantId-scoped |
| tenant\|POST\|/api/tenants/{requestnumber}/submit | Submit | none | Draft -> Submitted transition |
| tenant\|POST\|/api/tenants/{requestnumber}/return-draft | ReturnToDraft | ReturnToDraftRequest { reason } | Requires Submitted state |
| tenant\|POST\|/api/tenants/{requestnumber}/approve | Approve | ApproveRequest { notes? } | Requires Submitted state |
| tenant\|POST\|/api/tenants/{requestnumber}/hold | PlaceOnHold | PlaceOnHoldRequest | Requires Submitted state |
| tenant\|POST\|/api/tenants/{requestnumber}/resume | Resume | ResumeRequest { targetStatus?, notes? } | Requires OnHold state |
| tenant\|POST\|/api/tenants/{requestnumber}/provision | StartProvisioning | StartProvisioningRequest | Requires Approved state |
| tenant\|POST\|/api/tenants/{requestnumber}/retry | RetryProvisioning | StartProvisioningRequest | Requires Provisioning state |
| tenant\|POST\|/api/tenants/{requestnumber}/mark-ready | MarkReady | none | Requires Provisioning state |
| tenant\|POST\|/api/tenants/{requestnumber}/mark-failed | MarkFailed | MarkFailedRequest | Requires Provisioning state |
| tenant\|POST\|/api/tenants/{requestnumber}/mark-live | MarkLive | none | Requires Ready state |
| tenant\|POST\|/api/tenants/{requestnumber}/cancel | Cancel | CancelRequest | Multiple valid source states |
| tenant\|PATCH\|/api/tenants/{requestnumber}/prov-notes | SaveProvNotes | SaveProvisioningNotesRequest { notes } | Any state |
| tenant\|POST\|/api/tenants/{requestnumber}/verify-customer-login | VerifyCustomerLogin | VerifyCustomerLoginRequest { email, username, password } | Requires Ready state; controller validates required fields |
| tenant\|PATCH\|/api/tenants/{requestnumber}/verify-url | VerifyUrl | VerifyUrlRequest { appId } | Requires Ready state; controller validates AppId required |
