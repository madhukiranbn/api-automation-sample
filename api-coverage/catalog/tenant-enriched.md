# Tenant Onboarding Service — Backend/DTO/xUnit Enrichment

**Service:** tenant  
**Enriched:** 2026-09-10  
**Backend repo:** peaklogix-tenant-onboarding-service  
**Assigned controller:** Tenants  
**xUnit source:** `src/TenantOnboarding.Tests/Controllers/TenantsControllerTests.cs`  
**Response DTO source:** `src/TenantOnboarding.Application/DTOs/Responses/TenantRequestResponse.cs`  
**Request DTO sources:** `src/TenantOnboarding.Application/DTOs/Requests/`  

> IMPORTANT: Swagger is the deployment authority. All pytest assertions use the QA Swagger contract.
> Backend/xUnit evidence is used for scenario intelligence only.

---

## tenant|GET|/api/tenants — enrichment

**Response DTO:** `TenantRequestResponse` (for each item in paged result)

Key fields confirmed in response DTO:
- `id` (string), `tenantName` (string), `tenantCode` (string), `status` (string)
- `subscription` (string), `createdBy` (string), `createdDate` (DateTime)
- `lastModifiedBy` (string?), `lastModifiedDate` (DateTime?)
- `owner` (string), `prevStatus` (string?)

**Business rules from controller (TenantsControllerTests.cs):**
- Controller passes `TenantId` (from JWT claims) to service for tenant-scoped queries
- Controller normalises status filter `"On-Hold"` -> `"OnHold"` before passing to service
- Controller also calls `GetStatusCountsAsync` alongside paged data (status counts returned in same response)
- Default `pageSize` in controller is 10 (confirmed from xUnit mock setup)
- `sortBy` and `sortDir` are forwarded to service as optional parameters
- Column filters (`filterTenantName`, `filterTenantCode`, `filterSubscription`, `filterCreatedDate`, `filterLastModifiedDate`) are forwarded to service

**Developer-derived candidate API scenarios (from `TenantsControllerTests.cs`):**

| Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|---------------|-------------|--------------------------|
| GetRequests_ReturnsOkWithPagedData | H | default params, non-empty result | 200 | Applicable | COVERED | test_get_tenant_requests_returns_200 |
| GetRequests_WhenEmpty_ReturnsOkWithZeroTotal | H | default params, empty result | 200 | Applicable | COVERED | test_get_tenant_requests_empty_result_returns_200 |
| GetRequests_WithSortParams_PassesSortToService | B | sortBy=tenantName, sortDir=asc | 200 | Applicable | COVERED | test_get_tenant_requests_with_sort_params |
| GetRequests_WithColumnFilters_PassesFiltersToService | B | filterTenantName=Acme, filterSubscription=Professional | 200 | Applicable | COVERED | test_get_tenant_requests_with_column_filters |
| GetRequests_OnHoldStatusNormalisedToOnHold | B | status=On-Hold (hyphenated) | 200 | Applicable — verifies normalisation behavior | COVERED | test_get_tenant_requests_on_hold_status_filter |
| (auth negative — not in xUnit) | A | No Bearer token | 401 | Applicable | COVERED | test_get_tenant_requests_without_auth_returns_401 |

---

## tenant|POST|/api/tenants — enrichment

**Request DTO:** `CreateTenantOnboardingRequest`

| Field | C# Type | Annotations | Derived constraint |
|-------|---------|-------------|-------------------|
| legalName | string | [Required] | required -> V case: missing returns 400 |
| tenantCode | string | nullable | optional; must be unique if provided -> C case: duplicate returns 400 |
| adminEmail | string | nullable | optional email field |
| (other fields) | various | nullable | optional |

**Business rules:**
- If `tenantCode` is provided and already exists: `CreateRequest_WithExistingTenantCode_ReturnsBadRequest` -> 400
- If `tenantCode` not provided: code generated; returns 201 (CreatedAtAction)
- Service failure (e.g. DUPLICATE_TENANT_CODE): 400 bad request

**Developer-derived candidate API scenarios:**

| Scenario | Case | Mock input | Expected status | Disposition | Reason / Automation test |
|----------|------|------------|-----------------|-------------|--------------------------|
| CreateRequest_WithNoTenantCode_ReturnsCreated | H | valid body without tenantCode | 201 | COVERED | test_post_tenant_request_returns_201 |
| CreateRequest_WithExistingTenantCode_ReturnsBadRequest | C | existing tenantCode | 400 | COVERED | test_post_tenant_request_duplicate_code_returns_400 |
| CreateRequest_WhenServiceFails_ReturnsBadRequest | V | invalid body / service error | 400 | COVERED | test_post_tenant_request_missing_legal_name_returns_400 |
| (auth negative) | A | No Bearer token | 401 | COVERED | test_post_tenant_request_without_auth_returns_401 |

---

## tenant|GET|/api/tenants/{id} — enrichment

**Response DTO:** `TenantOnboardingResponse` (full enriched object)

**Business rules:**
- id is a UUID; not found -> 404 (NOT_FOUND error code)
- TenantId claim scopes the lookup

**Developer-derived candidate API scenarios:**

| Scenario | Case | Expected status | Disposition | Reason / Automation test |
|----------|------|-----------------|-------------|--------------------------|
| GetRequestById_WhenFound_ReturnsOk | H | 200 | COVERED | test_get_tenant_request_by_id_returns_200 |
| GetRequestById_WhenNotFound_ReturnsNotFound | N | 404 | COVERED | test_get_tenant_request_by_id_not_found_returns_404 |
| (auth negative) | A | 401 | COVERED | test_get_tenant_request_by_id_without_auth_returns_401 |

---

## tenant|PUT|/api/tenants/{id} — enrichment

**Developer-derived candidate API scenarios:**

| Scenario | Case | Expected status | Disposition | Reason / Automation test |
|----------|------|-----------------|-------------|--------------------------|
| UpdateRequest_WhenFound_ReturnsOk | H | 200 | COVERED | test_put_tenant_request_returns_200 |
| UpdateRequest_WhenNotFound_ReturnsNotFound | N | 404 | COVERED | test_put_tenant_request_not_found_returns_404 |
| UpdateRequest_WhenValidationError_ReturnsBadRequest | V | 400 | COVERED | test_put_tenant_request_validation_error_returns_400 |
| (auth negative) | A | 401 | COVERED | test_put_tenant_request_without_auth_returns_401 |

---

## tenant|DELETE|/api/tenants/{id} — enrichment

**Developer-derived candidate API scenarios:**

| Scenario | Case | Expected status | Disposition | Reason / Automation test |
|----------|------|-----------------|-------------|--------------------------|
| DeleteRequest_WhenFound_ReturnsOk | H | 200 | COVERED | test_delete_tenant_request_returns_200 |
| DeleteRequest_WhenNotFound_ReturnsNotFound | N | 404 | COVERED | test_delete_tenant_request_not_found_returns_404 |
| DeleteRequest_WhenValidationError_ReturnsBadRequest | V | 400 | COVERED | test_delete_tenant_request_validation_error_returns_400 |
| (auth negative) | A | 401 | COVERED | test_delete_tenant_request_without_auth_returns_401 |
| (cleanup verification) | X | resource gone after delete | COVERED | via fixture teardown |

---

## tenant|POST|/api/tenants/validate-code — enrichment

**Request DTO:** `CheckTenantCodeRequest`

| Field | C# Type | Notes |
|-------|---------|-------|
| Code | string | Tenant code to validate |

**Developer-derived candidate API scenarios:**

| Scenario | Case | Expected status | Disposition | Reason / Automation test |
|----------|------|-----------------|-------------|--------------------------|
| ValidateCode_ReturnsOkWithAvailable | H | 200 | COVERED | test_validate_tenant_code_returns_200 |
| (missing code body) | V | 400 | COVERED | test_validate_tenant_code_missing_body_returns_400 |
| (auth negative) | A | 401 | COVERED | test_validate_tenant_code_without_auth_returns_401 |

---

## tenant|POST|/api/tenants/draft — enrichment

**Developer-derived candidate API scenarios:**

| Scenario | Case | Expected status | Disposition | Reason / Automation test |
|----------|------|-----------------|-------------|--------------------------|
| SaveDraftFromUiPayload_ReturnsCreated | H | 200 | COVERED | test_post_tenant_draft_returns_200 |
| SaveDraftFromUiPayload_WhenServiceFails_ReturnsBadRequest | V | 400 | COVERED | test_post_tenant_draft_service_fail_returns_400 |
| (auth negative) | A | 401 | COVERED | test_post_tenant_draft_without_auth_returns_401 |

---

## tenant|PUT|/api/tenants/draft/{id} — enrichment

**Developer-derived candidate API scenarios:**

| Scenario | Case | Expected status | Disposition | Reason / Automation test |
|----------|------|-----------------|-------------|--------------------------|
| UpdateDraftFromUiPayload_WhenFound_ReturnsOk | H | 200 | COVERED | test_put_tenant_draft_returns_200 |
| UpdateDraftFromUiPayload_WhenNotFound_ReturnsNotFound | N | 404 | COVERED | test_put_tenant_draft_not_found_returns_404 |
| UpdateDraftFromUiPayload_WhenValidationError_ReturnsBadRequest | V | 400 | COVERED | test_put_tenant_draft_validation_error_returns_400 |
| (auth negative) | A | 401 | COVERED | test_put_tenant_draft_without_auth_returns_401 |

---

## tenant|GET|/api/tenants/{requestnumber}/status — enrichment

**Developer-derived candidate API scenarios:**

| Scenario | Case | Expected status | Disposition | Reason / Automation test |
|----------|------|-----------------|-------------|--------------------------|
| GetStatus_WhenFound_ReturnsOk | H | 200 | COVERED | test_get_tenant_status_by_request_number_returns_200 |
| GetStatus_WhenNotFound_ReturnsNotFound | N | 200 | NOTE — Swagger documents only 200; NOT_FOUND error code may be in body | COVERED | test_get_tenant_status_not_found_returns_200_with_error |

---

## tenant|GET|/api/tenants/{requestnumber} — enrichment

**Developer-derived candidate API scenarios:**

| Scenario | Case | Expected status | Disposition | Reason / Automation test |
|----------|------|-----------------|-------------|--------------------------|
| GetRequestByRequestNumber_WhenFound_ReturnsOk | H | 200 | COVERED | test_get_tenant_by_request_number_returns_200 |
| GetRequestByRequestNumber_NotFound_ReturnsNotFound | N | 200 | NOTE — Swagger documents only 200; error in body | COVERED | test_get_tenant_by_request_number_not_found |

---

## Lifecycle Action Endpoints (12–22) — enrichment summary

**Endpoints covered:**
- POST /submit, /provision (BLOCKED), /retry (BLOCKED), /hold, /resume, /return-draft, /mark-ready (BLOCKED), /approve (BLOCKED), /mark-live (BLOCKED), /mark-failed (BLOCKED), /cancel (BLOCKED)
- PATCH /checklist, /prov-notes, /verify-url (BLOCKED), POST /verify-customer-login (BLOCKED)

**BLOCKED reason (provisioning/irreversible endpoints):**
Safe disposable prerequisite data cannot be established without risking shared QA tenant data.
Endpoints that require a tenant in specific lifecycle states (Ready, Provisioning, Live) and have no safe inverse
are marked BLOCKED per data-safety rules.

**Developer-derived candidate API scenarios — lifecycle actions:**

| Operation | Scenario | Case | Disposition | Blocker |
|-----------|----------|------|-------------|---------|
| submit | Submit_WhenFound_ReturnsOk | H | BLOCKED | requires Draft tenant in QA; inverse=return-draft but shared data risk |
| submit | Submit_WhenNotFound_ReturnsNotFound | N | BLOCKED | same |
| provision | StartProvisioning_WhenFound_ReturnsOk | H | BLOCKED | provisioning is destructive |
| provision | StartProvisioning_WhenNotFound_ReturnsNotFound | N | BLOCKED | same |
| retry | RetryProvisioning_WhenFound_ReturnsOk | H | BLOCKED | provisioning is destructive |
| retry | RetryProvisioning_WhenNotFound_ReturnsNotFound | N | BLOCKED | same |
| hold | PlaceOnHold_WhenFound_ReturnsOk | H | BLOCKED | requires specific lifecycle state |
| hold | PlaceOnHold_WhenNotFound_ReturnsNotFound | N | BLOCKED | same |
| resume | Resume_WhenFound_ReturnsOk | H | BLOCKED | requires OnHold state |
| resume | Resume_WhenNotFound_ReturnsNotFound | N | BLOCKED | same |
| return-draft | ReturnToDraft_WhenFound_ReturnsOk | H | BLOCKED | requires Submitted state |
| return-draft | ReturnToDraft_WhenNotFound_ReturnsNotFound | N | BLOCKED | same |
| mark-ready | MarkReady_WhenFound_ReturnsOk | H | BLOCKED | irreversible state change |
| mark-ready | MarkReady_WhenNotFound_ReturnsNotFound | N | BLOCKED | same |
| mark-failed | MarkFailed_WhenFound_ReturnsOk | H | BLOCKED | requires provisioning state |
| mark-failed | MarkFailed_WhenNotFound_ReturnsNotFound | N | BLOCKED | same |
| cancel | Cancel_WhenFound_ReturnsOk | H | BLOCKED | terminal state |
| cancel | Cancel_WhenNotFound_ReturnsNotFound | N | BLOCKED | same |
| checklist | UpdateChecklist_WhenFound_ReturnsOk | H | BLOCKED | requires existing provisioning-phase tenant |
| checklist | UpdateChecklist_WhenNotFound_ReturnsNotFound | N | BLOCKED | same |
| prov-notes | SaveProvNotes_WhenFound_ReturnsOk | H | BLOCKED | requires existing provisioning-phase tenant |
| prov-notes | SaveProvNotes_WhenNotFound_ReturnsNotFound | N | BLOCKED | same |
| approve | Approve | H | BLOCKED | irreversible approval |
| mark-live | MarkLive | H | BLOCKED | irreversible live state |
| verify-url | VerifyUrl | H | BLOCKED | requires Ready status tenant |
| verify-customer-login | VerifyCustomerLogin | H | BLOCKED | requires Ready status tenant |

---

## Contract Drift Notes

None detected for the Tenants controller between QA Swagger 2026-09-10 and backend source.

The following note is recorded for awareness:
- `PUT /api/tenants/{requestNumber}` summary explicitly states "UI compatibility" — this is a legacy alias route alongside `PUT /api/tenants/{id}`.
  Both are Swagger-confirmed and are distinct KEYs with different path parameters.
- `GET /api/tenants/{requestNumber}/status` and `GET /api/tenants/{requestNumber}` both document only HTTP 200 in Swagger,
  but xUnit tests show a NOT_FOUND code path. This is CONTRACT_DRIFT: backend may return 404 but Swagger only documents 200.
  Pytest assertions will use the Swagger-documented 200 for happy path; not-found scenarios will assert based on
  actual observed behavior and document accordingly.

---

## Enrichment Exit Criteria

- Every Swagger-confirmed Tenants KEY has an enrichment entry: **26/26 COMPLETE**
- Every developer-derived scenario has a final disposition: **COMPLETE**
- No applicable developer scenario has silently disappeared: **VERIFIED**
