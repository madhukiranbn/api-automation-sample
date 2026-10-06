# Tenant Onboarding Service — Backend/xUnit Enrichment

_Harvested: 2026-09-11_
_Reconciled: 2026-09-16_
_Swagger source: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json_
_Backend source: peaklogix-tenant-onboarding-service (read-only)_
_Owner (Tenants controller): Madhu_

---

## CONTRACT_DRIFT / BACKEND_DEFECT Register

| ID | KEY(s) | Swagger | Backend | Evidence | Impact |
|----|--------|---------|---------|----------|--------|
| CD-001 | tenant\|POST\|/api/tenants/validate-code | Global Bearer security | `[AllowAnonymous]` on controller action | Endpoint callable without Bearer token; 200 returned without auth | Tests do NOT assert 401 for unauthenticated requests. Both authenticated and unauthenticated 200 are verified. |
| CD-002 | tenant\|GET\|/api/tenants/{id}, tenant\|PUT\|/api/tenants/{id}, tenant\|DELETE\|/api/tenants/{id} | 200 OK for valid GUID | `GetByIdAsync/_UpdateAsync/_DeleteAsync(_claims.TenantId, id)` filter by JWT TenantId | POST /api/tenants -> 201, Location GUID -> GET/DELETE that GUID -> 404 in most cases. GET by requestNumber (no TenantId filter) -> 200. Automation user's TenantId claim does not match persisted record's TenantId in most cases. | **PARTIALLY RESOLVED (2026-09-16):** GET H-case (test_get_tenant_by_id_returns_200) is now XPASS. PUT H-case (test_update_tenant_by_id_returns_200) is now XPASS. DELETE H-case still XFAIL (4 delete-related tests still fail). All operations remain PARTIAL pending full backend fix and xfail marker removal. |

---

## SWAGGER_GAP Register

| ID | KEY(s) | Swagger | Observed | Notes |
|----|--------|---------|----------|-------|
| SG-001 | tenant\|POST\|/api/tenants/validate-code | No 200 response schema | `{ success: bool, data: { available: bool }, message: null, errorCode: null }` | ApiResponse<TenantCodeAvailabilityResponse> envelope. Assertions evidence-based. |
| SG-002 | tenant\|GET\|/api/tenants | No 200 response schema | `{ data: array, total: int, page: int, pageSize: int, totalPages: int, statusCounts: object }` | From controller source (read-only). |
| SG-003 | tenant\|POST\|/api/tenants | No 201 response schema | BuildCreateEchoPayload(): id (requestNumber), tenantName, tenantCode, status='Draft', createdBy, createdDate, etc. | From controller source (read-only). |
| SG-004 | tenant\|POST\|/api/tenants/draft | No 201 response schema | Same as SG-003 (same BuildCreateEchoPayload). | From controller source (read-only). |
| SG-005 | tenant\|GET\|/api/tenants/{id} | ApiResponse<TenantOnboardingResponse> documented | Envelope: { success, data, message, errorCode }. PARTIAL — H-case now XPASS (CD-002 partially resolved). | 3 S-case tests still XFAIL. |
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

**CONTRACT_DRIFT CD-002 (PARTIALLY RESOLVED 2026-09-16):**
GetByIdAsync filters by `_claims.TenantId`. H-case test (test_get_tenant_by_id_returns_200)
is now XPASS — backend may be partially fixed. 3 S-case tests remain XFAIL.
N-case (nonexistent GUID returns 404) and A-case (401 without token) PASS.

**Developer-derived candidate API scenarios (TenantsControllerTests.cs):**

| Scenario | Case | Disposition | Reason |
|----------|------|-------------|--------|
| GetRequestById_WhenFound_ReturnsOk | H | XPASS (CD-002 partially resolved) | H test now passes; xfail(strict=False) — will auto-promote to PASS when all xfail removed |
| GetRequestById_WhenNotFound_ReturnsNotFound | N | COVERED | test_get_tenant_by_id_nonexistent_guid_returns_404 |

**Operation state: PARTIAL** — promote to AUTOMATED_VERIFIED only when all xfail tests consistently XPASS and markers are removed.

---

### tenant|PUT|/api/tenants/{id} — enrichment

**Controller:** `TenantsController.UpdateRequest(Guid id)` — route constraint `{id:guid}`
**Service:** `UpdateAsync(_claims.TenantId, id, ...)` — **TenantId-scoped**

**CONTRACT_DRIFT CD-002 (PARTIALLY RESOLVED 2026-09-16):**
H-case test (test_update_tenant_by_id_returns_200) is now XPASS.
V-case (400 validation) remains XFAIL because UpdateTenantOnboardingRequest has no [Required] fields;
service-level VALIDATION_ERROR path unreachable until CD-002 fully resolved.

**Developer-derived candidate API scenarios (TenantsControllerTests.cs):**

| Scenario | Case | Disposition | Reason |
|----------|------|-------------|--------|
| UpdateRequest_WhenFound_ReturnsOk | H | XPASS (CD-002 partially resolved) | H test now passes |
| UpdateRequest_WhenNotFound_ReturnsNotFound | N | COVERED | test_update_tenant_by_id_nonexistent_guid_returns_404 |
| UpdateRequest_WhenValidationError_ReturnsBadRequest | V | XFAIL (CD-002) | No [Required] fields; service-level validation unreachable until CD-002 fully resolved |

**Operation state: PARTIAL** — V-case still XFAIL; promote only after V-case passes.

---

### tenant|DELETE|/api/tenants/{id} — enrichment

**Controller:** `TenantsController.DeleteRequest(Guid id)` — route constraint `{id:guid}`
**Service:** `DeleteAsync(_claims.TenantId, id, ...)` — **TenantId-scoped**

**CONTRACT_DRIFT CD-002 (STILL FAILING 2026-09-16):**
Unlike GET/PUT, DELETE H-case has NOT become XPASS in the latest run.
All 4 H/S tests remain XFAIL — backend returns 404 for automation-created records.

**Developer-derived candidate API scenarios (TenantsControllerTests.cs):**

| Scenario | Case | Disposition | Reason |
|----------|------|-------------|--------|
| DeleteRequest_WhenFound_ReturnsOk | H | XFAIL (CD-002) | Backend returns 404 for automation-created records. NOT yet XPASS. |
| DeleteRequest_WhenNotFound_ReturnsNotFound | N | COVERED | test_delete_tenant_nonexistent_guid_returns_404 |
| DeleteRequest_WhenValidationError_ReturnsBadRequest | V | XFAIL (CD-002) | Cannot reach non-Draft validation path without first accessing the record |

**Operation state: PARTIAL** — all 4 H/S tests XFAIL. Do not promote to AUTOMATED_VERIFIED.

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

### tenant|POST|/api/tenants/{requestnumber}/mark-ready — enrichment

**Controller:** `TenantsController.MarkReady(string requestNumber)`
**Service:** `MarkReadyByRequestNumberAsync(requestNumber, ct)`

**STALE DOCUMENTATION CORRECTED (2026-09-16):**
Previous documentation claimed MarkReady requires Provisioning state. This is **INCORRECT**.
Backend evidence confirms: `MarkReadyByRequestNumberAsync` obtains the tenant, resolves the
Ready transition, sets Ready status, and returns success. There is **NO source-state Provisioning
guard** in the implementation.

**Validated QA behavior (2026-09-16):**
- Draft → Ready: **returns 200** ✅ (test_mark_ready_tenant_api.py::test_mark_ready_tenant_returns_200_and_ready_status PASSES)
- No Provisioning state prerequisite required.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Disposition | Automation test |
|----------|------|-------------|-----------------|
| MarkReady_WhenFound_ReturnsOk (Draft→Ready) | H | COVERED | test_mark_ready_tenant_returns_200_and_ready_status |
| MarkReady_WhenNotFound_ReturnsNotFound | N | COVERED | test_mark_ready_tenant_nonexistent_returns_404 |
| MarkReady without auth returns 401 | A | COVERED | test_mark_ready_tenant_without_token_returns_401 |

**Operation state: AUTOMATED_VERIFIED**

---

### tenant|POST|/api/tenants/{requestnumber}/mark-failed — enrichment

**Controller:** `TenantsController.MarkFailed(string requestNumber, MarkFailedRequest)`
**DTO:** `MarkFailedRequest { reason: string, additionalReason: string?, notes: string?, failedStage: string? }`

**STALE DOCUMENTATION CORRECTED (2026-09-16):**
Previous documentation claimed MarkFailed requires Provisioning state. This is **INCORRECT**.
Backend evidence confirms: `MarkFailedByRequestNumberAsync` transitions to Failed status without
a source-state Provisioning guard.

**Validated QA behavior (2026-09-16):**
- Draft → Failed: **returns 200** ✅ (test_mark_failed_tenant_api.py::test_mark_failed_tenant_returns_200_and_failed_status PASSES)
- No Provisioning state prerequisite required.

**Developer-derived candidate API scenarios:**

| Scenario | Case | Disposition | Automation test |
|----------|------|-------------|-----------------|
| MarkFailed_WhenFound_ReturnsOk (Draft→Failed) | H | COVERED | test_mark_failed_tenant_returns_200_and_failed_status |
| MarkFailed_WhenNotFound_ReturnsNotFound | N | COVERED | test_mark_failed_tenant_nonexistent_returns_404 |
| MarkFailed without auth returns 401 | A | COVERED | test_mark_failed_tenant_without_token_returns_401 |

**Operation state: AUTOMATED_VERIFIED**

---

### tenant|POST|/api/tenants/{requestnumber}/mark-live — enrichment

**Controller:** `TenantsController.MarkLive(string requestNumber)`
**Service:** `MarkLiveByRequestNumberAsync(requestNumber, ct)`

**Backend evidence:** MarkLive requires Ready state. Backend returns 400 when source state is not Ready.

**Lifecycle prerequisite:** mark-ready is now validated (Draft→Ready=200). Therefore the
prerequisite for MarkLive is achievable without external provisioning infrastructure.

**Current test coverage:**
- H-case (mark-live returns 200 from Ready state): NOT COVERED — test file only covers wrong-state (returns 400), nonexistent (returns 400), and auth (401)
- Old blocker claim ("transitively blocked by Provisioning") is **STALE** — mark-ready no longer requires Provisioning

**Operation state: PARTIAL** — H-case can be added once a Ready-state prerequisite fixture is established.
TEST_DATA_PREREQUISITE: H-case requires reaching Ready state via mark-ready (now validated).

---

### tenant|POST|/api/tenants/{requestnumber}/provision — enrichment

**Controller:** `AutoProvisioningController.AutoProvision(string requestNumber)`
**Route prefix:** `api/tenant-onboarding/requests`
**Full path:** `POST /api/tenant-onboarding/requests/{requestNumber}/auto-provision`

**NOTE:** The Swagger path for provision is `/api/tenants/{requestNumber}/provision` but the
actual controller route is `/api/tenant-onboarding/requests/{requestNumber}/auto-provision`.
The registry uses the Swagger path as canonical.

**Backend evidence:** provision triggers real GitHub Actions / Terraform / database provisioning.
Requires Approved state. Returns 404 for Draft state (wrong state).

**Current test coverage:**
- H-case: NOT COVERED — requires Approved state + authorized external provisioning pipeline
- N-case (draft returns 404): COVERED — test_provision_tenant_draft_state_returns_404
- N-case (nonexistent returns 404): COVERED — test_provision_tenant_nonexistent_returns_404
- A-case (401 without auth): COVERED — test_provision_tenant_without_token_returns_401

**Do NOT invoke real provisioning solely for automation coverage.**

**Operation state: PARTIAL** — TEST_DATA_PREREQUISITE + EXTERNAL_INFRASTRUCTURE

---

### tenant|POST|/api/tenants/{requestnumber}/retry — enrichment

**Controller:** `TenantsController.RetryProvisioning(string requestNumber)`
**Backend evidence:** retry requires Provisioning state.

**Current test coverage:**
- H-case: NOT COVERED — requires Provisioning state (external infrastructure)
- N-case (wrong state returns 404): COVERED — test_retry_tenant_wrong_state_returns_404
- N-case (nonexistent returns 404): COVERED — test_retry_tenant_nonexistent_returns_404
- A-case (401 without auth): COVERED — test_retry_tenant_without_token_returns_401

**Operation state: PARTIAL** — TEST_DATA_PREREQUISITE

---

### tenant|PATCH|/api/tenants/{requestnumber}/verify-url — enrichment

**Controller:** `TenantsController.VerifyUrl(string requestNumber, VerifyUrlRequest)`
**DTO:** `VerifyUrlRequest { appId: string }`
**Backend evidence:** requires Ready state; controller validates AppId required.

**STALE DOCUMENTATION CORRECTED (2026-09-16):**
Old claim that verify-url is "transitively blocked by Provisioning" is STALE.
mark-ready is now validated (Draft→Ready=200), so Ready state is reachable without Provisioning.
The remaining blocker is: H-case requires a valid appId from a provisioned tenant (real provisioning data).

**Current test coverage:**
- H-case: NOT COVERED — requires Ready state + valid appId from provisioned tenant
- V-cases (missing/null appId returns 400): COVERED
- N-case (wrong state returns 400): COVERED
- N-case (nonexistent returns 404): COVERED
- A-case (401 without auth): COVERED

**Operation state: PARTIAL** — TEST_DATA_PREREQUISITE (valid appId from provisioned tenant)

---

### tenant|POST|/api/tenants/{requestnumber}/verify-customer-login — enrichment

**Controller:** `TenantsController.VerifyCustomerLogin(string requestNumber, VerifyCustomerLoginRequest)`
**DTO:** `VerifyCustomerLoginRequest { email: string, username: string, password: string }`
**Backend evidence:** requires Ready state; controller validates required fields.

**STALE DOCUMENTATION CORRECTED (2026-09-16):**
Old claim that verify-customer-login is "transitively blocked by Provisioning" is STALE.
mark-ready is now validated (Draft→Ready=200), so Ready state is reachable without Provisioning.
The remaining blocker is: H-case requires real provisioned customer credentials.

**Current test coverage:**
- H-case: NOT COVERED — requires Ready state + real provisioned customer credentials
- V-case (missing fields returns 400): COVERED
- N-case (wrong state returns 400): COVERED
- N-case (nonexistent returns 404): COVERED
- A-case (401 without auth): COVERED

**Do not fabricate credentials or provision infrastructure for coverage.**

**Operation state: PARTIAL** — TEST_DATA_PREREQUISITE (real provisioned customer credentials)

---

## Remaining Tenants KEYs — Enrichment Summary

| KEY | Controller Action | DTO | Current State | Notes |
|-----|------------------|-----|---------------|-------|
| tenant\|PUT\|/api/tenants/draft/{id} | UpdateDraftFromUiPayload | CreateTenantOnboardingRequest | AUTOMATED_VERIFIED | 200/400/404; all scenarios pass |
| tenant\|PUT\|/api/tenants/{requestnumber} | UpdateRequestByRequestNumber | UpdateTenantOnboardingRequest | AUTOMATED_VERIFIED | Not TenantId-scoped; all scenarios pass |
| tenant\|POST\|/api/tenants/{requestnumber}/submit | Submit | none | AUTOMATED_VERIFIED | Draft → Submitted transition; all scenarios pass |
| tenant\|POST\|/api/tenants/{requestnumber}/return-draft | ReturnToDraft | ReturnToDraftRequest { reason } | AUTOMATED_VERIFIED | Requires Submitted state; all scenarios pass |
| tenant\|POST\|/api/tenants/{requestnumber}/approve | Approve | ApproveRequest { notes? } | AUTOMATED_VERIFIED | Requires Submitted state; all scenarios pass |
| tenant\|POST\|/api/tenants/{requestnumber}/hold | PlaceOnHold | PlaceOnHoldRequest | AUTOMATED_VERIFIED | Requires Submitted state; all scenarios pass |
| tenant\|POST\|/api/tenants/{requestnumber}/resume | Resume | ResumeRequest { targetStatus?, notes? } | AUTOMATED_VERIFIED | Requires OnHold state; all scenarios pass |
| tenant\|POST\|/api/tenants/{requestnumber}/cancel | Cancel | CancelRequest | AUTOMATED_VERIFIED | Multiple valid source states; all scenarios pass |
| tenant\|PATCH\|/api/tenants/{requestnumber}/prov-notes | SaveProvNotes | SaveProvisioningNotesRequest { notes } | AUTOMATED_VERIFIED | Any state; all scenarios pass |

---

## Non-Tenants Tag Operations — Coverage Summary

The following 32 operations (ImportDefinitions, Lookups, AuditLogs, ProvisioningStatus,
AutoProvisioning, Root) have no test files yet and are classified NOT_AUTOMATED.

| Tag | Count | Paths |
|-----|-------|-------|
| ImportDefinitions | 20 | /api/import-definitions/... |
| Lookups | 6 | /api/tenant-onboarding/lookups/... |
| AuditLogs | 2 | /api/tenant-onboarding/audit-logs/... |
| ProvisioningStatus | 2 | /api/tenant-onboarding/requests/{requestNumber}/provisioning-status |
| AutoProvisioning | 1 | /api/tenant-onboarding/requests/{requestNumber}/auto-provision |
| Root | 1 | GET / |

These operations are in the canonical registry with state=NOT_AUTOMATED.
No test files exist. Implementation deferred to a future batch.

---

## CD-002 Reconciliation (2026-09-16)

**Latest QA execution evidence (python -m pytest tests/tenant_service -v -rxX):**

| Operation | XFAIL count | XPASS count | N/A-case status |
|-----------|-------------|-------------|-----------------|
| GET /api/tenants/{id} | 3 (S-cases) | 1 (H-case XPASS) | N+A PASS |
| PUT /api/tenants/{id} | 1 (V-case) | 1 (H-case XPASS) | N+A PASS |
| DELETE /api/tenants/{id} | 4 (H+S-cases) | 0 | N+A PASS |

**Conclusion:**
- GET and PUT H-cases are now XPASS → backend GetByIdAsync/UpdateAsync TenantId scoping
  appears to be partially fixed for these operations.
- DELETE H-case remains XFAIL → DeleteAsync TenantId scoping is NOT yet fixed.
- All three operations remain PARTIAL pending complete fix and xfail marker removal.
- Do NOT remove xfail markers until all xfail tests consistently XPASS and a human
  confirms the backend fix is stable.
- Do NOT fabricate a Jira ID. Placeholder: DEFECT-001 / CD-002 (Jira pending).

---

## Pending Human Decisions

1. Backend team to fix `DELETE /api/tenants/{id}` TenantId scoping (CD-002 — DELETE still failing)
2. Backend team to confirm whether `GET /api/tenants/{id}` and `PUT /api/tenants/{id}` TenantId fix is stable
3. Once all CD-002 xfail tests consistently XPASS, remove xfail markers and promote to AUTOMATED_VERIFIED
4. Provide a path to test mark-live H-case (needs Ready-state fixture)
5. Confirm whether provision/retry/verify-url/verify-customer-login H-cases will ever be automated
   given external infrastructure requirements
6. Assign a real Jira ticket ID to replace DEFECT-001 / CD-002 (Jira pending)
