# Tenant Onboarding Service — API Catalog

**Service:** tenant  
**Harvested:** 2026-09-10  
**Source:** https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json  
**Total Swagger operations:** 58 across 50 paths  
**Tag distribution:** Tenants=26, ImportDefinitions=20, Lookups=6, AuditLogs=2, ProvisioningStatus=2, AutoProvisioning=1, TenantOnboarding.API=1  
**Assigned controller (this catalog):** Tenants (26 operations)  
**Auth:** Bearer JWT — `Authorization: Bearer <token>` on all Tenants operations  

---

## Tenants

| # | Method | Path | Summary | Auth | Key |
|---|--------|------|---------|------|-----|
| 1 | GET | /api/tenants | Returns paged list of onboarding requests | Bearer | `tenant\|GET\|/api/tenants` |
| 2 | POST | /api/tenants | Creates a new onboarding request | Bearer | `tenant\|POST\|/api/tenants` |
| 3 | GET | /api/tenants/{id} | Returns single request by ID | Bearer | `tenant\|GET\|/api/tenants/{id}` |
| 4 | PUT | /api/tenants/{id} | Updates onboarding request | Bearer | `tenant\|PUT\|/api/tenants/{id}` |
| 5 | DELETE | /api/tenants/{id} | Deletes onboarding request | Bearer | `tenant\|DELETE\|/api/tenants/{id}` |
| 6 | POST | /api/tenants/validate-code | Validates tenant code availability | Bearer | `tenant\|POST\|/api/tenants/validate-code` |
| 7 | POST | /api/tenants/draft | Creates draft from UI payload | Bearer | `tenant\|POST\|/api/tenants/draft` |
| 8 | PUT | /api/tenants/draft/{id} | Updates draft from UI payload | Bearer | `tenant\|PUT\|/api/tenants/draft/{id}` |
| 9 | GET | /api/tenants/{requestNumber}/status | Returns request status info | Bearer | `tenant\|GET\|/api/tenants/{requestnumber}/status` |
| 10 | GET | /api/tenants/{requestNumber} | Returns request by request number | Bearer | `tenant\|GET\|/api/tenants/{requestnumber}` |
| 11 | PUT | /api/tenants/{requestNumber} | Updates request by request number | Bearer | `tenant\|PUT\|/api/tenants/{requestnumber}` |
| 12 | POST | /api/tenants/{requestNumber}/submit | Submits draft for review | Bearer | `tenant\|POST\|/api/tenants/{requestnumber}/submit` |
| 13 | POST | /api/tenants/{requestNumber}/provision | Starts provisioning | Bearer | `tenant\|POST\|/api/tenants/{requestnumber}/provision` |
| 14 | POST | /api/tenants/{requestNumber}/retry | Retries provisioning | Bearer | `tenant\|POST\|/api/tenants/{requestnumber}/retry` |
| 15 | POST | /api/tenants/{requestNumber}/hold | Places request on hold | Bearer | `tenant\|POST\|/api/tenants/{requestnumber}/hold` |
| 16 | POST | /api/tenants/{requestNumber}/resume | Resumes request from hold | Bearer | `tenant\|POST\|/api/tenants/{requestnumber}/resume` |
| 17 | POST | /api/tenants/{requestNumber}/return-draft | Returns submitted request to draft | Bearer | `tenant\|POST\|/api/tenants/{requestnumber}/return-draft` |
| 18 | POST | /api/tenants/{requestNumber}/mark-ready | Marks request as ready | Bearer | `tenant\|POST\|/api/tenants/{requestnumber}/mark-ready` |
| 19 | POST | /api/tenants/{requestNumber}/approve | Approves onboarding request | Bearer | `tenant\|POST\|/api/tenants/{requestnumber}/approve` |
| 20 | POST | /api/tenants/{requestNumber}/mark-live | Marks tenant as live | Bearer | `tenant\|POST\|/api/tenants/{requestnumber}/mark-live` |
| 21 | POST | /api/tenants/{requestNumber}/mark-failed | Marks provisioning as failed | Bearer | `tenant\|POST\|/api/tenants/{requestnumber}/mark-failed` |
| 22 | POST | /api/tenants/{requestNumber}/cancel | Cancels request | Bearer | `tenant\|POST\|/api/tenants/{requestnumber}/cancel` |
| 23 | PATCH | /api/tenants/{requestNumber}/checklist | Updates provisioning checklist | Bearer | `tenant\|PATCH\|/api/tenants/{requestnumber}/checklist` |
| 24 | PATCH | /api/tenants/{requestNumber}/prov-notes | Saves provisioning notes | Bearer | `tenant\|PATCH\|/api/tenants/{requestnumber}/prov-notes` |
| 25 | PATCH | /api/tenants/{requestNumber}/verify-url | Verifies an application URL | Bearer | `tenant\|PATCH\|/api/tenants/{requestnumber}/verify-url` |
| 26 | POST | /api/tenants/{requestNumber}/verify-customer-login | Verifies customer login credentials | Bearer | `tenant\|POST\|/api/tenants/{requestnumber}/verify-customer-login` |

---

<details><summary>tenant|GET|/api/tenants — full contract</summary>

**Request**

Path params: none

Query params:

| Param | Type | Required | Default | Notes |
|-------|------|----------|---------|-------|
| page | integer | no | 1 | Page number |
| pageSize | integer | no | 10 | Items per page |
| status | string | no | | Filter by status. Controller normalises "On-Hold" -> "OnHold" |
| search | string | no | | Global text search |
| sortBy | string | no | | Column to sort by (e.g. "tenantName") |
| sortDir | string | no | | Sort direction: "asc" or "desc" |
| subscription | string | no | | Filter by subscription |
| filterTenantName | string | no | | Column filter: tenant name |
| filterTenantCode | string | no | | Column filter: tenant code |
| filterSubscription | string | no | | Column filter: subscription |
| filterCreatedDate | string | no | | Column filter: created date |
| filterLastModifiedDate | string | no | | Column filter: last modified date |

**Responses**

| Status | Schema | Key Fields |
|--------|--------|------------|
| 200 | `TenantOnboardingResponsePagedResultApiResponse` | success (bool), data.items (array), data.totalCount (int), data.page (int), data.pageSize (int) |
| 401 | (no body) | Unauthorized — missing/invalid Bearer token |

**Inverse:** NONE — read only

</details>

<details><summary>tenant|POST|/api/tenants — full contract</summary>

**Request**

Body: `CreateTenantOnboardingRequest`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| legalName | string | yes | Legal company name |
| tenantCode | string | no | Unique tenant code; if provided, must not already exist |
| tenantType | string | no | |
| subscription | string | no | |
| adminEmail | string | no | |
| adminFirstName | string | no | |
| adminLastName | string | no | |

**Responses**

| Status | Schema | Notes |
|--------|--------|-------|
| 201 | `TenantOnboardingResponseApiResponse` | success=true, data contains created resource with id (uuid) |
| 400 | `ProblemDetails` | Validation failure or duplicate tenant code |
| 401 | (no body) | Unauthorized |

**Inverse:** `DELETE /api/tenants/{id}` — delete the created record using returned id

</details>

<details><summary>tenant|GET|/api/tenants/{id} — full contract</summary>

**Request**

Path params: `id` (uuid, required)

**Responses**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `TenantOnboardingResponseApiResponse` | success=true, data contains full onboarding request |
| 404 | `ApiResponse` | success=false, request not found |
| 401 | (no body) | Unauthorized |

**Inverse:** NONE — read only

</details>

<details><summary>tenant|PUT|/api/tenants/{id} — full contract</summary>

**Request**

Path params: `id` (uuid, required)  
Body: `UpdateTenantOnboardingRequest`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| legalName | string | no | |
| tenantCode | string | no | |
| (other fields) | various | no | Mirrors CreateTenantOnboardingRequest |

**Responses**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `TenantOnboardingResponseApiResponse` | success=true |
| 400 | `ProblemDetails` | Validation error |
| 404 | `ApiResponse` | Not found |
| 401 | (no body) | Unauthorized |

**Inverse:** restore original state via fixture teardown using same PUT

</details>

<details><summary>tenant|DELETE|/api/tenants/{id} — full contract</summary>

**Request**

Path params: `id` (uuid, required)

**Responses**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `ApiResponse` | success=true, deleted |
| 404 | `ApiResponse` | Not found — idempotent for cleanup |
| 401 | (no body) | Unauthorized |

**Inverse:** NONE — irreversible deletion

</details>

<details><summary>tenant|POST|/api/tenants/validate-code — full contract</summary>

**Request**

Body: `CheckTenantCodeRequest`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| code | string | yes | Tenant code to check |

**Responses**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `StringObjectDictionaryApiResponse` | success=true, data contains {available: bool} |
| 401 | (no body) | Unauthorized |

**Inverse:** NONE — read only

</details>

<details><summary>tenant|POST|/api/tenants/draft — full contract</summary>

**Request**

Body: `CreateTenantOnboardingRequest` (same as POST /api/tenants)

**Responses**

| Status | Schema | Notes |
|--------|--------|-------|
| 200 | `TenantOnboardingResponseApiResponse` | success=true, data contains created draft with id (uuid) |
| 400 | `ApiResponse` | Failure (e.g. duplicate tenant code) |
| 401 | (no body) | Unauthorized |

**Inverse:** `DELETE /api/tenants/{id}` — delete the created draft

</details>

---

## Catalog Exit Criteria

- Catalog count: **26 operations** (Tenants tag)  
- Swagger Tenants operation count: **26 operations** (confirmed from live QA Swagger 2026-09-10)  
- Catalog count == Swagger operation count: **PASS**
