# Tenant API Automation Ownership
 
> **Purpose:** Prevent duplicate Tenant API automation work when multiple engineers/agents work in parallel.
>
> **Rulebook:** `api-automation-coverage-playbook-backend-unit-cases-logic-v4-final.md`
>
> **Service:** Tenant Onboarding Service
>
> **Environment:** QA
>
> **Swagger:** `https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json`
>
> **Current onboarding snapshot:** 58 provisional Swagger operations across 50 paths.
>
> **Important:** 58 is an onboarding snapshot, not a permanent denominator. Current Swagger remains authoritative.
 
---
 
## 1. Ownership Rules
 
1. Ownership is assigned by canonical endpoint `KEY`, not by pytest function, xUnit test, or filename.
2. Canonical Tenant key format:
 
   `tenant|<HTTP_METHOD>|<normalized_path>`
 
3. Every Swagger-confirmed Tenant operation must have **exactly one active owner**.
4. Before implementing an endpoint, the engineer must claim its KEY in this file.
5. Do not automate a KEY already marked `CLAIMED`, `IN_PROGRESS`, `DONE`, or `BLOCKED` under another owner.
6. Multiple test scenarios for the same operation remain the responsibility of the same KEY owner.
7. Backend/xUnit tests provide scenario intelligence only. They do not create separate ownership items.
8. If Swagger and backend source disagree, Swagger remains authoritative and the discrepancy must be recorded as `CONTRACT_DRIFT` / `MISMATCH`.
9. Shared framework/config/auth changes should be assigned to the Integration Owner rather than edited independently by multiple engineers.
10. During parallel implementation, individual engineers must **not independently modify either `operation-registry.json`**.
 
---
 
## 2. Status Workflow
 
`UNASSIGNED -> CLAIMED -> IN_PROGRESS -> DONE`
 
or
 
`UNASSIGNED -> CLAIMED -> IN_PROGRESS -> BLOCKED`
 
Definitions:
 
- **UNASSIGNED** - available for assignment.
- **CLAIMED** - assigned to one owner but implementation has not started.
- **IN_PROGRESS** - owner is actively reconciling/implementing/testing the KEY.
- **DONE** - required pytest automation is implemented, targeted execution completed, cleanup verified where applicable, and developer scenarios reconciled.
- **BLOCKED** - applicable automation cannot safely/accurately be completed; concrete reason is mandatory.
- **PARTIAL** - some coverage exists but the rulebook's completion gate is not met. Keep ownership with the same engineer until resolved/reassigned.
 
---
 
## 3. Tenant Area Ownership
 
| Area | Provisional Operations | Owner | Branch |
 
|---|---:|---|---|
 
| Tenants | 26 | Madhu | `tenant/tenants-madhu` |
 
| ImportDefinitions | 20 | Gourav | `tenant/import-definitions-gourav` |
 
| Lookups + AuditLogs + ProvisioningStatus + AutoProvisioning + root | 12 | Madhu | `tenant/supporting-apis-madhu` |
 
| Shared integration/config/auth/catalog/registry sync | n/a | Gourav | `tenant/integration-gourav` |
 
**Total provisional Swagger operations: 58**
 
> Controller totals are used only to plan ownership. Before work starts, resolve every assigned operation into its exact Swagger-derived canonical KEY and populate the endpoint table below.
 
---
 
## 4. Endpoint Ownership Register
 
Populate this table from the current Tenant Swagger catalog. There must be exactly one row per Swagger-confirmed operation.
 
| # | KEY | Swagger Tag / Area | Owner | Status | Branch | Pytest File | Result | Blocker / Contract Drift / Notes |
|---:|---|---|---|---|---|---|---|---|
| 1 | tenant\|GET\|/api/tenants | Tenants | Madhu | IN_PROGRESS | tenant/tenants-madhu | tests/tenant_service/test_get_tenants_api.py | | Batch 1 |
| 2 | tenant\|POST\|/api/tenants | Tenants | Madhu | IN_PROGRESS | tenant/tenants-madhu | tests/tenant_service/test_create_tenant_api.py | | Batch 1 |
| 3 | tenant\|POST\|/api/tenants/draft | Tenants | Madhu | IN_PROGRESS | tenant/tenants-madhu | tests/tenant_service/test_create_tenant_draft_api.py | | Batch 1 |
| 4 | tenant\|PUT\|/api/tenants/draft/{id} | Tenants | Madhu | IN_PROGRESS | tenant/tenants-madhu | tests/tenant_service/test_update_tenant_draft_api.py | | Batch 2 - active |
| 5 | tenant\|POST\|/api/tenants/validate-code | Tenants | Madhu | DONE | tenant/tenants-madhu | tests/tenant_service/test_validate_code_api.py | PASS | Already implemented; all scenarios covered |
| 6 | tenant\|GET\|/api/tenants/{id} | Tenants | Madhu | IN_PROGRESS | tenant/tenants-madhu | tests/tenant_service/test_get_tenant_by_id_api.py | | Batch 1 |
| 7 | tenant\|PUT\|/api/tenants/{id} | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_update_tenant_by_id_api.py | | Batch 2 |
| 8 | tenant\|DELETE\|/api/tenants/{id} | Tenants | Madhu | IN_PROGRESS | tenant/tenants-madhu | tests/tenant_service/test_delete_tenant_api.py | | Batch 1 - cleanup operation |
| 9 | tenant\|GET\|/api/tenants/{requestnumber} | Tenants | Madhu | IN_PROGRESS | tenant/tenants-madhu | tests/tenant_service/test_get_tenant_by_request_number_api.py | | Batch 1 |
| 10 | tenant\|PUT\|/api/tenants/{requestnumber} | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_update_tenant_by_request_number_api.py | | Batch 2 |
| 11 | tenant\|POST\|/api/tenants/{requestnumber}/approve | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_approve_tenant_api.py | | Batch 3 - requires Submitted state prerequisite |
| 12 | tenant\|POST\|/api/tenants/{requestnumber}/cancel | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_cancel_tenant_api.py | | Batch 3 |
| 13 | tenant\|PATCH\|/api/tenants/{requestnumber}/checklist | Tenants | Madhu | IN_PROGRESS | tenant/tenants-madhu | tests/tenant_service/test_update_checklist_api.py | | Batch 1 |
| 14 | tenant\|POST\|/api/tenants/{requestnumber}/hold | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_hold_tenant_api.py | | Batch 3 - requires Submitted state |
| 15 | tenant\|POST\|/api/tenants/{requestnumber}/mark-failed | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_mark_failed_tenant_api.py | | Batch 3 - requires Provisioning state |
| 16 | tenant\|POST\|/api/tenants/{requestnumber}/mark-live | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_mark_live_tenant_api.py | | Batch 4 - requires Ready state |
| 17 | tenant\|POST\|/api/tenants/{requestnumber}/mark-ready | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_mark_ready_tenant_api.py | | Batch 3 - requires Provisioning state |
| 18 | tenant\|PATCH\|/api/tenants/{requestnumber}/prov-notes | Tenants | Madhu | IN_PROGRESS | tenant/tenants-madhu | tests/tenant_service/test_prov_notes_api.py | | Batch 1 |
| 19 | tenant\|POST\|/api/tenants/{requestnumber}/provision | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_provision_tenant_api.py | | Batch 3 - requires Approved state |
| 20 | tenant\|POST\|/api/tenants/{requestnumber}/resume | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_resume_tenant_api.py | | Batch 3 - requires OnHold state |
| 21 | tenant\|POST\|/api/tenants/{requestnumber}/retry | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_retry_tenant_api.py | | Batch 3 - requires Provisioning state |
| 22 | tenant\|POST\|/api/tenants/{requestnumber}/return-draft | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_return_draft_tenant_api.py | | Batch 2 - requires Submitted state |
| 23 | tenant\|GET\|/api/tenants/{requestnumber}/status | Tenants | Madhu | IN_PROGRESS | tenant/tenants-madhu | tests/tenant_service/test_get_tenant_status_api.py | | Batch 1 |
| 24 | tenant\|POST\|/api/tenants/{requestnumber}/submit | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_submit_tenant_api.py | | Batch 2 |
| 25 | tenant\|POST\|/api/tenants/{requestnumber}/verify-customer-login | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_verify_customer_login_api.py | | Batch 4 - requires Ready state |
| 26 | tenant\|PATCH\|/api/tenants/{requestnumber}/verify-url | Tenants | Madhu | CLAIMED | tenant/tenants-madhu | tests/tenant_service/test_verify_url_api.py | | Batch 4 - requires Ready state |
| 27 | tenant\|GET\|/api/import-definitions | ImportDefinitions | Gourav | DONE | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_read_api.py | 31 PASSED, 0 FAILED (2026-09-15 B1-remediated) | Batch 1 DONE. H+S+B(7)+A executed and verified. PagedResult shape confirmed. importType/sourceFormat/category filters added. CONTRACT_DRIFT recorded. |
| 28 | tenant\|POST\|/api/import-definitions | ImportDefinitions | Gourav | PARTIAL | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_crud_api.py | 13 PASSED, 14 SKIPPED (2026-09-15 B2) | Batch 2. A scenario PASSED. H/S/V BLOCKED: BACKEND_API_DEFECT-1 — POST returns HTTP 500 (confirmed probe 2026-09-15). Swagger expects 201. |
| 29 | tenant\|PATCH\|/api/import-definitions | ImportDefinitions | Gourav | PARTIAL | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_crud_api.py | 13 PASSED, 14 SKIPPED (2026-09-15 B2) | Batch 2. N+A PASSED (404/401). H BLOCKED: prerequisite POST 500. CONTRACT_DRIFT: ?id= query param. |
| 30 | tenant\|DELETE\|/api/import-definitions | ImportDefinitions | Gourav | PARTIAL | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_crud_api.py | 13 PASSED, 14 SKIPPED (2026-09-15 B2) | Batch 2. N+A PASSED (404/401). H/V/X BLOCKED: POST 500. V(non-draft 400) added as backend_bug skip. CONTRACT_DRIFT: ?id= query param. |
| 31 | tenant\|GET\|/api/import-definitions/summary | ImportDefinitions | Gourav | DONE | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_read_api.py | 31 PASSED, 0 FAILED (2026-09-15 remediated) | Batch 1 - H+S+A executed and verified. Schema fields confirmed: draft, active, disabled, archived, categories, total. |
| 32 | tenant\|GET\|/api/import-definitions/byid | ImportDefinitions | Gourav | PARTIAL | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_read_api.py + test_import_definitions_crud_api.py | N/V/A: 31 PASSED (B1); H+S: BLOCKED (POST 500 confirmed 2026-09-15 probe) | Batch 1 N/V/A verified. Batch 2 H+S blocked by BACKEND_API_DEFECT-1 (re-probed 2026-09-15: still 500). Status remains PARTIAL. CONTRACT_DRIFT: /byid?id= |
| 33 | tenant\|POST\|/api/import-definitions/save-draft | ImportDefinitions | Gourav | PARTIAL | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_crud_api.py | 13 PASSED, 14 SKIPPED (2026-09-15 B2) | Batch 2. N+A PASSED (404/401). H BLOCKED: POST 500. CONTRACT_DRIFT: ?id= query param. |
| 34 | tenant\|POST\|/api/import-definitions/publish | ImportDefinitions | Gourav | PARTIAL | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_lifecycle_api.py | 76 collected, 0 errors | Batch 3. H test conditionally skipped: full wizard data required for publish. 409 scenario BLOCKED. V+N+A covered. |
| 35 | tenant\|POST\|/api/import-definitions/disable | ImportDefinitions | Gourav | PARTIAL | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_lifecycle_api.py | 76 collected, 0 errors | Batch 3. H test conditionally skipped: requires Active state (publish first). V+N+A covered. |
| 36 | tenant\|POST\|/api/import-definitions/enable | ImportDefinitions | Gourav | PARTIAL | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_lifecycle_api.py | 76 collected, 0 errors | Batch 3. H test conditionally skipped: requires Disabled state + 409 conflict BLOCKED. V+N+A covered. |
| 37 | tenant\|POST\|/api/import-definitions/archive | ImportDefinitions | Gourav | PARTIAL | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_lifecycle_api.py | 76 collected, 0 errors | Batch 3. H test conditionally skipped: requires Active state. V+N+A covered. cleanup_none for Archived residue. |
| 38 | tenant\|POST\|/api/import-definitions/clone | ImportDefinitions | Gourav | DONE | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_lifecycle_api.py | 76 collected, 0 errors | Batch 3. Both original+clone cleaned up (both Draft). H+S+N+A covered. |
| 39 | tenant\|POST\|/api/import-definitions/auto-map | ImportDefinitions | Gourav | PARTIAL | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_crud_api.py | 13 PASSED, 14 SKIPPED (2026-09-15 B2) | Batch 2. N+A PASSED (404/401). H BLOCKED: POST 500. CONTRACT_DRIFT: ?id= query param. |
| 40 | tenant\|POST\|/api/import-definitions/run-preview | ImportDefinitions | Gourav | DONE | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_lifecycle_api.py | 76 collected, 0 errors | Batch 3. H+S+N+A covered. Minimal Draft (no sample rows); totalRecords=0 expected. |
| 41 | tenant\|POST\|/api/import-definitions/publish-validation | ImportDefinitions | Gourav | PARTIAL | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_crud_api.py | 13 PASSED, 14 SKIPPED (2026-09-15 B2) | Batch 2. N+A PASSED (404/401). H BLOCKED: POST 500. Idempotent endpoint. CONTRACT_DRIFT: ?id= query param. |
| 42 | tenant\|GET\|/api/import-definitions/reference/tenants | ImportDefinitions | Gourav | DONE | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_read_api.py | 31 PASSED, 0 FAILED (2026-09-15 remediated) | Batch 1. H+S+A executed and verified. Data is list of strings. |
| 43 | tenant\|GET\|/api/import-definitions/reference/target-fields/{importtypeid} | ImportDefinitions | Gourav | PARTIAL | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_crud_api.py | 13 PASSED, 14 SKIPPED (2026-09-15 B2) | Batch 2. N(400 CONTRACT_DRIFT)+A PASSED. H BLOCKED: BACKEND_API_DEFECT-2 (enum binding broken in QA — both 'Pick Transaction' and 'PickTransaction' return 400). Swagger expects 200. |
| 44 | tenant\|GET\|/api/import-definitions/reference/source-schemas | ImportDefinitions | Gourav | DONE | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_read_api.py | 31 PASSED, 0 FAILED (2026-09-15 remediated) | Batch 1. H+S+A executed and verified. Dev/demo endpoint; response is JSON dict. |
| 45 | tenant\|GET\|/api/import-definitions/reference/import-types | ImportDefinitions | Gourav | DONE | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_read_api.py | 31 PASSED, 0 FAILED (2026-09-15 remediated) | Batch 1. H+S+B+A executed and verified. STRICT assert: 'Pick Transaction' confirmed present by name. Weak `or len(data) > 0` fallback removed. |
| 46 | tenant\|GET\|/api/import-definitions/reference/source-formats | ImportDefinitions | Gourav | DONE | tenant/import-definitions-gourav | tests/tenant_service/test_import_definitions_read_api.py | 31 PASSED, 0 FAILED (2026-09-15 remediated) | Batch 1. H+S+B+A executed and verified. STRICT assert: 'CSV' confirmed present by formatCode. Weak `or len(data) > 0` fallback removed. |
| 47 | TBD | Lookups | Madhu | UNASSIGNED | | | | |
| 48 | TBD | Lookups | Madhu | UNASSIGNED | | | | |
| 49 | TBD | Lookups | Madhu | UNASSIGNED | | | | |
| 50 | TBD | Lookups | Madhu | UNASSIGNED | | | | |
| 51 | TBD | Lookups | Madhu | UNASSIGNED | | | | |
| 52 | TBD | Lookups | Madhu | UNASSIGNED | | | | |
| 53 | TBD | AuditLogs | Madhu | UNASSIGNED | | | | |
| 54 | TBD | AuditLogs | Madhu | UNASSIGNED | | | | |
| 55 | TBD | ProvisioningStatus | Madhu | UNASSIGNED | | | | |
| 56 | TBD | ProvisioningStatus | Madhu | UNASSIGNED | | | | |
| 57 | TBD | AutoProvisioning | Madhu | UNASSIGNED | | | | |
| 58 | TBD | TenantOnboarding.API / root | Madhu | UNASSIGNED | | | | |
 
---
 
## 5. Claim Procedure
 
Before changing pytest code:
 
1. Confirm the KEY exists in the current QA Swagger catalog.
2. Confirm the KEY is assigned to your area.
3. Search `tests/tenant_service/` for existing coverage.
4. Check this ownership register.
5. Set `Owner`, `Status = CLAIMED`, and `Branch`.
6. Commit/push the ownership claim before substantial implementation when the team is sharing this file through Git.
7. Change status to `IN_PROGRESS` when implementation begins.
8. Work in batches of no more than 8 endpoint KEYs.
9. After targeted execution and reconciliation, set `DONE`, `PARTIAL`, or `BLOCKED` and record evidence.
 
If another person's claim is discovered, stop and report:
 
`OWNERSHIP_CONFLICT: <KEY>`
 
Do not resolve the conflict by creating another test implementation.
 
---
 
## 6. Shared-File Ownership
 
The following are shared integration concerns. Assign one Integration Owner before parallel work begins.
 
| Shared Concern | Owner | Status | Notes |
|---|---|---|---|
| Tenant QA base URL/config | Gourav | DONE | config.base_url_tenant_qa confirmed in settings.py |
| Tenant authentication/client wiring | Gourav | DONE | TenantAuthService implemented in services/tenant_auth_service.py |
| `pytest.ini` Tenant marker | Gourav | DONE | Existing markers reused; no new marker needed |
| Common Tenant fixtures | Madhu | IN_PROGRESS | tenant_client fixture in test files |
| `tenant-swagger-raw.json` | Madhu | DONE | Harvested 2026-09-11 |
| `tenant-apis.json` | Madhu | DONE | Created 2026-09-11 |
| `tenant-apis.md` | Madhu | IN_PROGRESS | |
| `tenant-enriched.md` | Madhu | IN_PROGRESS | |
| Backend canonical `operation-registry.json` | Gourav | UNASSIGNED | Final integration only |
| Main pytest copy of `operation-registry.json` | Gourav | UNASSIGNED | Controlled sync from validated canonical registry |
 
---
 
## 7. Registry Synchronization Gate
 
Parallel endpoint owners must not independently update:
 
`pickpro-2.0-api-automation-dev-backend/api-coverage/current/operation-registry.json`
 
or:
 
`pickpro-2.0-api-automation-framework/api-coverage/current/operation-registry.json`
 
After Tenant reconciliation, the Integration Owner must:
 
1. Validate the current Tenant Swagger inventory.
2. Validate unique canonical Tenant KEYs.
3. Reconcile pytest implementation/execution status.
4. Update the backend canonical registry once.
5. Validate no duplicate KEYs across all services.
6. Copy/synchronize the validated registry to the main pytest framework.
7. Verify both registry files are structurally identical.
8. Commit the registry changes as a controlled integration change.
 
The existing pre-Tenant canonical inventory is 303 operations.
 
`303 + 58 = 361` is an arithmetic expectation only. **361 must not be declared authoritative until the 58 Tenant operations survive final reconciliation.**
 
---
 
## 8. Batch Handoff Template
 
Each engineer must provide this after every batch:
 
```text
OWNER:
BRANCH:
ASSIGNED AREA:
BATCH:
ASSIGNED KEYS:
COMPLETED KEYS:
PARTIAL KEYS:
BLOCKED KEYS:
CONTRACT DRIFT / MISMATCH:
PYTEST FILES CREATED/MODIFIED:
TEST DATA FILES CREATED/MODIFIED:
TESTS COLLECTED:
PASSED:
FAILED:
SKIPPED:
ERRORS:
CLEANUP RESULT:
DEVELOPER SCENARIOS RECONCILED:
SHARED FILE CHANGES REQUIRED:
REGISTRY CHANGED: NO
NEXT UNCLAIMED KEYS IN ASSIGNED SCOPE:
```
 
---
 
## 9. Integration Completion Checklist
 
Tenant parallel automation is not complete until all applicable items below are satisfied:
 
- [ ] Current QA Swagger revalidated.
- [ ] Every Swagger-confirmed Tenant operation has exactly one canonical KEY.
- [ ] Every canonical KEY has exactly one owner.
- [ ] No ownership conflicts remain.
- [ ] No duplicate pytest implementation exists for the same KEY without a documented reason.
- [ ] Backend/xUnit evidence has been reconciled for each automated KEY.
- [ ] Developer-derived scenarios have final dispositions.
- [ ] Contract drift/mismatches are recorded rather than hidden.
- [ ] Destructive/provisioning tests meet data-safety requirements.
- [ ] Targeted pytest execution results are recorded.
- [ ] BLOCKED/PARTIAL operations have concrete reasons.
- [ ] Tenant catalog artifacts are reconciled.
- [ ] Backend canonical registry updated once by Integration Owner.
- [ ] Main pytest registry synchronized from the canonical registry.
- [ ] Both registries are structurally identical.
- [ ] Final unique operation count reconciles to current Swagger rather than a hardcoded expected total.