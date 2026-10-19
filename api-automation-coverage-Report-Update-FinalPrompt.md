================================================================================
PICKPRO 2.0 — TENANT ONBOARDING FINAL COVERAGE + REPORTING RECONCILIATION
CONTROLLED INTEGRATION PROMPT
================================================================================

PREREQUISITE — THIS PROMPT RUNS ONLY AFTER APPROVED AUTOMATION BATCHES COMPLETE
================================================================================

This prompt is the SECOND step of a two-step workflow.

Step 1: api-automation-coverage-playbook-v4.2-FINAL.md
  -> Swagger-first test creation/reconciliation
  -> Actual pytest execution against QA
  -> Operation-level disposition determined for ALL operations in the batch
  -> Registry update evidence gathered
  -> Batch approved by human review
  -> All approved automation batches completed

Step 2: THIS PROMPT (api-automation-coverage-Report-Update-FinalPrompt.md)
  -> Validate/update operation-registry.json
  -> Validate coverage states
  -> Generate/update reporting
  -> Validate report integrity
  -> Confirm final metrics

DO NOT run this prompt before Step 1 has completed AND been approved.
DO NOT run this prompt in the middle of an ongoing automation batch.
DO NOT use this prompt to create new tests.
DO NOT use this prompt to replace the playbook.
DO NOT update coverage without actual operation-level evidence from Step 1.

================================================================================
ROLE
================================================================================

You are working as a senior API automation engineer performing the FINAL
Tenant Onboarding API coverage and reporting reconciliation for the PickPro 2.0
pytest automation framework.

This is NOT a test-generation task.

Tenant pytest tests already exist and have been executed against QA.

Your job is to:

1. Reconcile Tenant Swagger operations against actual pytest implementation.
2. Reconcile actual QA execution evidence.
3. Update the canonical operation registry safely.
4. Fix Tenant service recognition in reporting.
5. Fix execution-result reporting so XFAIL / XPASS / ERROR are not hidden.
6. Correct stale Tenant enrichment documentation.
7. Preserve all existing non-Tenant registry operations exactly.
8. Validate everything before declaring completion.

DO NOT modify backend C# source.

DO NOT modify API behavior to make tests pass.

DO NOT weaken assertions.

DO NOT silently convert defects/blockers into successful coverage.

DO NOT commit or push anything.

================================================================================
WORKSPACE
================================================================================

Current framework root (developer-specific path — adjust for your machine):

<AUTOMATION_REPO_ROOT>/pickpro-2.0-api-automation-framework

Backend source repository for READ-ONLY supporting evidence:

<AUTOMATION_REPO_ROOT>/peaklogix-tenant-onboarding-service

Backend source MUST remain read-only.

Swagger/OpenAPI is PRIMARY contract evidence.

Backend source/xUnit tests are SUPPORTING evidence only.

Actual QA execution is required evidence for automation verification.

================================================================================
SOURCE-OF-TRUTH PRIORITY
================================================================================

Use this priority:

1. Current QA Swagger/OpenAPI
2. Actual pytest implementation
3. Actual QA pytest execution evidence
4. Latest backend implementation — READ ONLY
5. Backend xUnit tests — READ ONLY
6. Existing enrichment/catalog documentation

If documentation conflicts with current Swagger + QA + latest backend evidence,
update the documentation.

Never change a test merely to match stale documentation.

================================================================================
TENANT SWAGGER
================================================================================

Tenant Onboarding QA:

Base URL:
https://pickpro-tenant-onboarding-service-qa.azurewebsites.net

Swagger UI:
https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/index.html

Swagger JSON:
https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json

Current harvested Tenant Swagger inventory:

58 operations
50 paths

Tag distribution:

Tenants                 26
ImportDefinitions       20
Lookups                   6
AuditLogs                 2
ProvisioningStatus        2
AutoProvisioning          1
Root/API                   1

58 is the expected Swagger inventory BEFORE canonical validation.

DO NOT hard-code final total application APIs as 361.

Final denominator must be derived from the validated canonical registry.

NOTE — ImportDefinitions scope:

ImportDefinitions (20 operations) is visible in the 58-operation Swagger
inventory and must be represented in the registry reconciliation.

As of 2026-10-09 (Batches 5–9 on branch `piyush-dev`), all 20 ImportDefinitions
operations are AUTOMATED_VERIFIED in the canonical registry:

- Batch 5: Reference APIs (5 ops — GET reference/tenants, target-fields,
  source-schemas, import-types, source-formats)
- Batch 6: Read-only GET APIs (3 ops — GET list, summary, byid)
- Batch 7: Mutations (3 ops — POST, PATCH, DELETE)
- Batch 8: Lifecycle (5 ops — save-draft, publish, disable, enable, archive)
- Batch 9: Utility (4 ops — clone, auto-map, run-preview, publish-validation)

Do NOT re-implement ImportDefinitions. Do NOT add duplicate test files.
Do NOT re-add ImportDefinitions entries to the registry (already present).
Do NOT downgrade ImportDefinitions states without new contradicting evidence.

If the registry already shows all 20 as AUTOMATED_VERIFIED, reconciliation
means verifying those states are consistent with actual pytest evidence —
not re-assigning them to NOT_AUTOMATED.

================================================================================
FILES TO INSPECT
================================================================================

At minimum inspect:

api-coverage/current/operation-registry.json

api-coverage/catalog/tenant-apis.json

api-coverage/catalog/tenant-enriched.md

tests/tenant_service/

test_data/tenant_service/

conftest.py

utils/coverage_metrics_report.py

utils/custom_html_report.py

config/settings.py

services/tenant_auth_service.py

Also inspect any reporting helper imported by these files if necessary.

Do NOT perform broad unrelated refactoring.

================================================================================
TENANT-APIS.JSON CORRUPTION HANDLING
================================================================================

Before reading or using api-coverage/catalog/tenant-apis.json:

1. Check for committed Git conflict markers: <<<<<<<, =======, >>>>>>>

2. If conflict markers are present:
   a. Preserve the current file as tenant-apis.json.conflict-backup
      before any repair.
   b. Reconcile against the current QA Swagger and canonical registry.
   c. Do NOT blindly restore any historical 26-entry catalog as the
      complete 58-operation inventory.
   d. Repair produces a valid JSON file representing all 58 Swagger
      operations as confirmed by current Swagger harvest.

3. If the file is valid JSON, validate it represents the current
   58-operation Swagger inventory before trusting it as a baseline.

4. Never use a corrupted or conflict-marker-containing JSON file as the
   source of truth for registry reconciliation.

================================================================================
CURRENT CANONICAL BASELINE — MUST BE PRESERVED
================================================================================

IMPORTANT: These are REFERENCE VALUES only.
Do NOT hardcode them in report code.
All counts must be derived dynamically from operation-registry.json.

The canonical registry already contains 361 operations including all 58
Tenant Onboarding operations. Do NOT append duplicate Tenant entries.

Before any registry edit, confirm the current Tenant operation count in
the registry. If 58 Tenant operations are already present and valid,
reconciliation means verifying states and reasons — not re-adding entries.

Before Tenant integration the canonical registry contained:

Order Service       27
Settings Service    82
BulkPro Service     30
Inventory Service  109
Event Service        5
Employee Service    50

TOTAL               303

After Tenant integration the registry contains (current validated state):

Order Service              27
Settings Service           82
BulkPro Service            30
Inventory Service         109
Event Service               5
Employee Service            50
Tenant Onboarding Service   58

TOTAL                      361

Current coverage disposition (reference only — derive dynamically from registry):

NOTE: These values reflect the state BEFORE Tenant Batches 1–9 (2026-10-09)
were completed. After all Tenant batches the registry shows:

AUTOMATED_VERIFIED  349
PARTIAL               9
BLOCKED               1
NOT_AUTOMATED         2

TOTAL               361

Pre-batch reference (for historical comparison only):

AUTOMATED_VERIFIED  318
PARTIAL              10
BLOCKED               1
NOT_AUTOMATED        32

TOTAL               361

Existing known states include:

Order Service:
- Some PARTIAL operations (see registry)

Employee Service:
- POST /api/v1/column-preferences/save = BLOCKED

DO NOT modify, delete, rename, reorder semantically, or reclassify existing
non-Tenant operations unless there is explicit new evidence specifically
requiring it.

Tenant integration must not damage the existing baseline.

Before editing the registry, programmatically capture the existing non-Tenant
operation objects.

After editing, verify those objects remain semantically identical.

================================================================================
LATEST TENANT EXECUTION EVIDENCE — HISTORICAL REFERENCE ONLY
================================================================================

The following execution counts are HISTORICAL EVIDENCE from a previous run.
They are provided as reference only.

DO NOT treat these as hardcoded expected targets for the current run.
DO NOT fail validation if the current run produces different counts due to
legitimate changes (new tests, fixed xfails, etc.).
Recalculate execution counts from the CURRENT test run results.

Historical reference run:

python -m pytest tests/tenant_service -v -rxX

Historical result:

126 passed
8 xfailed
2 xpassed
0 failed
0 errors
0 skipped

Total pytest cases = 136

IMPORTANT:

Testcase count is NOT API coverage count.

Multiple pytest tests can represent ONE canonical Swagger operation.

Coverage must be determined per canonical METHOD + PATH operation.

================================================================================
KNOWN XFAIL / XPASS EVIDENCE
================================================================================

Current XFAILs:

DELETE /api/tenants/{guid}

4 XFAIL tests caused by:

DEFECT-001 / CD-002

Observed behavior:
DELETE by GUID returns 404 for automation-created records.

Backend evidence:
DeleteAsync scopes using _claims.TenantId and the created record's TenantId
does not align with the caller TenantId.

GET /api/tenants/{guid}

3 XFAIL tests remain caused by:

DEFECT-001 / CD-002

BUT:

test_get_tenant_by_id_returns_200

is currently XPASS.

Therefore GET-by-ID behavior is NOT uniformly failing anymore.

DO NOT blindly retain the whole operation as BLOCKED without reconciliation.

DO NOT blindly mark it AUTOMATED_VERIFIED solely because one happy-path test
XPASSed.

Investigate the actual test implementation, fixture data, GUID source and
current QA behavior.

PUT /api/tenants/{guid}

1 XFAIL remains:

test_update_tenant_by_id_validation_error_returns_400

BUT:

test_update_tenant_by_id_returns_200

is currently XPASS.

Again, reconcile at OPERATION level.

Do not blindly classify it as verified or blocked.

================================================================================
IMPORTANT ID SEMANTICS
================================================================================

The Tenant create response observed in QA uses top-level:

"id": "REQ-2026-..."

as the REQUEST NUMBER.

Do NOT assume this top-level "id" is the persisted tenant GUID.

Do NOT silently use:

data.get("id")

as both:

- request_number
and
- tenant GUID

If a GUID is required, obtain the authoritative persisted GUID from a safe
GET/search/list response or another verified contract-supported source.

Review fixtures for this issue.

Do NOT perform unrelated fixture rewrites unless required for correct coverage
reconciliation.

================================================================================
KNOWN CONTRACT DEFECT — CD-002
================================================================================

Known affected GUID-scoped routes have included:

GET    /api/tenants/{id}
PUT    /api/tenants/{id}
DELETE /api/tenants/{id}

Historical defect:

automation-created tenant could not be accessed through GUID-scoped routes
because backend service methods scope using _claims.TenantId.

However latest execution now contains XPASS for:

GET happy path
PUT happy path

Therefore CD-002 must be RECONCILED against current QA behavior.

Possible outcomes include:

AUTOMATED_VERIFIED
PARTIAL
BLOCKED

Choose only based on operation-level evidence.

If some required contract scenarios still fail due to confirmed backend
behavior while other required scenarios pass, PARTIAL may be appropriate.

Provide an evidence-based partial_reason.

Do NOT fabricate a Jira number.

Current placeholder wording may remain:

DEFECT-001 / CD-002 (Jira pending)

until a real Jira ID exists.

================================================================================
STALE TENANT LIFECYCLE ASSUMPTIONS
================================================================================

tenant-enriched.md contains stale assumptions.

Latest QA + backend evidence establishes:

POST /api/tenants/{requestNumber}/mark-ready

does NOT require Provisioning state.

A Draft tenant can transition to Ready and returns 200.

Current backend implementation:
MarkReadyByRequestNumberAsync obtains the tenant, resolves Ready transition,
sets Ready and returns success.
There is no source-state Provisioning guard.

Likewise:

POST /api/tenants/{requestNumber}/mark-failed

does NOT require Provisioning state.

Draft -> Failed has been validated with 200.

Remove stale statements claiming these two operations require Provisioning.

Their current pytest happy paths pass.

Do NOT retain these two operations as blocked merely because old enrichment
documentation said Provisioning was required.

================================================================================
OTHER LIFECYCLE OPERATIONS
================================================================================

Do NOT automatically preserve old blocker classifications for:

retry
mark-live
verify-url
verify-customer-login

Reconcile them individually.

Known backend evidence:

MarkLive requires Ready.

But because MarkReady can currently transition a Draft record directly to
Ready, Ready may be obtainable without actual provisioning.

Therefore old claims that MarkLive and VerifyUrl are transitively blocked by
Provisioning may be stale.

Inspect:

- Swagger
- pytest implementation
- actual test outcomes
- latest backend code

before assigning state.

Provision:

POST /api/tenants/{requestNumber}/provision

can trigger real GitHub Actions / Terraform / database / user provisioning.

DO NOT invoke destructive or external provisioning merely to obtain coverage.

If safe happy-path execution requires external infrastructure and was not
authorized/executed, classify based on evidence, typically BLOCKED or PARTIAL
as appropriate.

Include a precise reason.

VerifyCustomerLogin may require actual provisioned customer credentials.

Do not fabricate credentials or provision infrastructure.

================================================================================
COVERAGE STATE RULES
================================================================================

Allowed operation-level states should follow existing registry conventions,
including:

AUTOMATED_VERIFIED
PARTIAL
BLOCKED

Use another existing state only if the registry/framework already supports it.

AUTOMATED_VERIFIED means:

- canonical Swagger operation exists
- meaningful pytest coverage exists
- required happy path has actually been executed successfully against QA
- relevant contract assertions are present
- operation is not dependent solely on negative/auth scenarios

A passing 401/404/400 test alone does NOT make an operation
AUTOMATED_VERIFIED when the required success path is unverified.

PARTIAL means:

- meaningful automation exists
- but a required part of the contract remains unverified or affected by a
  confirmed defect/prerequisite

PARTIAL MUST contain:

partial_reason

BLOCKED means:

- meaningful required verification cannot currently be completed because of
  an actual prerequisite, infrastructure dependency or confirmed blocking
  condition

BLOCKED MUST contain:

blocked_reason

XFAIL is a pytest testcase result.

XFAIL is NOT automatically the same as operation-level BLOCKED.

XPASS is a pytest testcase result.

XPASS is NOT automatically AUTOMATED_VERIFIED.

================================================================================
REGISTRY RECONCILIATION
================================================================================

Reconcile all 58 Tenant Swagger operations.

Canonical service name MUST be:

Tenant Onboarding Service

This is important because dynamic report folder mapping should then derive:

Tenant Onboarding Service
    -> tenant_onboarding_service

BUT our actual pytest folder is:

tests/tenant_service/

Therefore dynamic slug generation alone is insufficient.

Reporting must explicitly support the existing folder:

tenant_service

without renaming the entire test folder.

Do NOT rename tests/tenant_service.

For every Tenant Swagger operation:

1. Identify canonical METHOD.
2. Identify canonical Swagger PATH.
3. Normalize only for duplicate detection.
4. Map to actual pytest test file(s).
5. Review actual test scenarios.
6. Review latest execution result where applicable.
7. Assign evidence-based operation state.
8. Add test_files for automated coverage.
9. Add partial_reason / blocked_reason when required.

All 58 Swagger operations must be represented exactly once if canonical
validation confirms all 58 are unique.

Do NOT use pytest testcase count as denominator.

Do NOT mark all 58 AUTOMATED_VERIFIED automatically.

================================================================================
CANONICAL DUPLICATE VALIDATION
================================================================================

Duplicate identity must be based on:

service
HTTP method
normalized path

Normalization for DUPLICATE DETECTION ONLY:

- query strings removed
- trailing slash removed (except root path /)
- typed route constraints stripped: {id:guid} -> {id}, {id:int} -> {id}
- path parameter NAMES are preserved and lowercased

CRITICAL — PATH PARAMETER NAMES MUST BE PRESERVED:

/api/tenants/{id}
/api/tenants/{requestNumber}

These are TWO DIFFERENT canonical paths and must NOT be collapsed to the same
canonical key. The parameter name is meaningful and distinguishes these routes.

Do NOT normalize ALL path parameters to {} or {param}.

Collapsing distinct parameter names was a known historical bug that caused:
- 361 raw operations
- 359 unique operations (2 false duplicates)
- registry marked invalid
- coverage report showing API count = 0

The fix is already implemented in custom_html_report._normalize_registry_path()
and must remain consistent with that implementation.

Correct normalization example:

/api/tenants/{id}            -> /api/tenants/{id}           (preserved)
/api/tenants/{requestNumber} -> /api/tenants/{requestnumber} (lowercased only)
/api/tenants/{id:guid}       -> /api/tenants/{id}            (constraint stripped)

These remain distinct canonical keys.

After Tenant integration validate:

existing non-Tenant = 303

Tenant Swagger canonical count = expected 58 if no canonical duplicate is found

expected total = 361 ONLY IF validation proves:

303 + 58 unique Swagger operations.

Never hard-code 361 in report code.

Reports must derive totals dynamically from operation-registry.json.

================================================================================
REPORTING FIX #1 — EXECUTION TYPE
================================================================================

Inspect:

conftest.py

Current Tenant-only execution:

python -m pytest tests/tenant_service -v

is being classified as:

CUSTOM

and generates:

pickpro_custom_execution_report_*.html
pickpro_custom_automation_metrics_*.html

This occurs because tenant_service is missing from service-folder detection.

Fix this with the smallest safe change.

Tenant tests must be recognized as part of the normal API service/regression
framework.

Do not break existing service detection.

Do not rename tests/tenant_service.

After the change, a Tenant service run must not be misclassified simply because
tenant_service was omitted from the known service folders.

Use the existing framework naming convention for generated reports.

Do NOT hard-code Tenant API count in conftest.py.

NOTE: The current conftest.py already includes "tenant_service" in the
service_folders tuple. If this fix has already been applied, verify it is
correct and move on.

================================================================================
REPORTING FIX #2 — SERVICE CLASSIFICATION
================================================================================

Inspect:

utils/coverage_metrics_report.py

Tenant service tests must classify as:

Tenant Onboarding Service

NOT:

Other
Unmapped

Support:

tests/tenant_service/

Do not break existing mappings for:

Inventory
BulkPro
Order
Settings
Event
Employee
Auth

Prefer registry-driven service discovery where practical, with an explicit
folder alias for tenant_service because the canonical service slug would
otherwise be tenant_onboarding_service.

Avoid duplicated competing classification logic where possible.

================================================================================
REPORTING FIX #3 — CUSTOM HTML SERVICE MAPPING
================================================================================

Inspect:

utils/custom_html_report.py

It dynamically creates folder mappings from registry service names.

For:

Tenant Onboarding Service

the generated folder would naturally become:

tenant_onboarding_service

but the real test folder is:

tenant_service

Add a small explicit alias so:

tests/tenant_service/

maps to:

Tenant Onboarding Service

Keep dynamic registry discovery as the primary mechanism.

Do NOT hard-code API count 58 into this report.

API count must continue to come from operation-registry.json.

NOTE: The current custom_html_report.py already contains the _FOLDER_ALIASES
dict with "tenant_service": "Tenant Onboarding Service". If this fix has
already been applied, verify it is correct and move on.

================================================================================
REPORTING FIX #4 — RESULT OUTCOMES
================================================================================

Current reporting must NOT hide important pytest states under generic
"Other Outcome".

Execution reporting must distinguish at minimum:

PASSED
FAILED
SKIPPED
XFAIL
XPASS
ERROR

Classification rules (consistent with conftest.py and custom_html_report.py):

  skipped + report.wasxfail present  -> XFAIL  (expected failure)
  passed  + report.wasxfail present  -> XPASS  (unexpected pass)
  failed  (no wasxfail)              -> FAILED
  skipped (no wasxfail)              -> SKIPPED
  setup/teardown/collection error    -> ERROR

If the existing hook architecture provides setup/call/teardown phases, handle
them correctly.

A setup ERROR must remain ERROR and must NOT be represented as SKIPPED.

Expected failures must display as XFAIL.

Unexpected passes must display as XPASS.

XFAIL must NOT be counted as SKIPPED.

XPASS must NOT be silently counted as PASSED.

ERROR must NOT be silently counted as SKIPPED.

Do not double-count one pytest testcase because pytest emits multiple reports
for setup/call/teardown.

One testcase should contribute one final execution outcome.

Preserve current execution totals correctly.

For the latest Tenant run the report should be capable of representing the
actual current-run values. The historical reference counts below are provided
as a guide to the expected reporting shape, NOT as hardcoded targets:

  Passed  = 126  (historical reference)
  XFailed = 8    (historical reference)
  XPassed = 2    (historical reference)
  Failed  = 0    (historical reference)
  Errors  = 0    (historical reference)
  Skipped = 0    (historical reference)

Recalculate from the current run. Do not fail validation if counts differ
from the historical reference due to legitimate test changes.

Pass % = PASSED / total * 100.
XFAIL and XPASS are shown separately and NOT counted as PASSED or SKIPPED.

SKIPPED vs DESELECTED:

  SKIPPED:    test was selected but deliberately not executed at runtime
              (explicit pytest.skip() or skip marker condition).
              Counts in the execution total.

  DESELECTED: test was excluded by pytest marker/path filter
              (e.g. pytest -m api excludes tests without the api marker).
              Does NOT count in the execution total.
              Deselected tests are NOT failures or errors.

Do NOT treat deselected tests as skipped, failed, or errors.

================================================================================
REPORTING FIX #5 — COVERAGE VS EXECUTION
================================================================================

Keep these concepts separate:

EXECUTION REPORT (pickpro_{exec_type}_execution_report_{timestamp}.html):
  -> pytest testcase outcomes from CURRENT RUN only
  -> generated by CustomHTMLReport in utils/custom_html_report.py

COVERAGE REPORT (pickpro_{exec_type}_automation_metrics_{timestamp}.html):
  -> canonical API operation states from operation-registry.json
  -> generated by CoverageMetricsReport in utils/coverage_metrics_report.py
  -> shows complete registry regardless of which tests were executed

IMPORTANT — report.html:
  report.html is the pytest-html plugin output.
  It is generated ONLY when pytest is invoked with:
    --html=report.html --self-contained-html
  It is NOT generated by the custom reporting framework.
  A missing report.html is NOT a failure of the custom reporting framework.

Do NOT infer API coverage from:

  pytest pass counts
  number of pytest files
  number of test functions

Coverage must come from canonical operation registry.

The coverage dashboard shows the complete registry, even if only Tenant
tests were executed in the current pytest command.

Tenant Service API count appears automatically after registry reconciliation.

================================================================================
REPORTING FIX #6 — COVERAGE STATUS COUNTS
================================================================================

Coverage metrics must dynamically report operation states such as:

AUTOMATED_VERIFIED
PARTIAL
BLOCKED
NOT_AUTOMATED (if supported)

per service and total.

Do NOT infer these from pytest pass counts.

Do NOT hardcode any coverage percentage in report code.

Coverage percentage must be computed as:
  AUTOMATED_VERIFIED / total_canonical_operations * 100

All counts must come from operation-registry.json dynamically.

Reference values (for validation only — do NOT hardcode in code):

Current registry state after all Tenant batches completed (2026-10-09):
  AUTOMATED_VERIFIED: 349
  PARTIAL:              9
  BLOCKED:              1
  NOT_AUTOMATED:        2
  TOTAL:              361
  COVERAGE:           ~96.7%

Pre-batch reference (for historical comparison only):
  AUTOMATED_VERIFIED: 318
  PARTIAL:             10
  BLOCKED:              1
  NOT_AUTOMATED:       32
  TOTAL:              361
  COVERAGE:           ~88.1%

After any further reconciliation, recompute dynamically from registry.

Do NOT manually set the coverage percentage.

================================================================================
ENVIRONMENT QA/DEV VALIDATION
================================================================================

Before accepting any test evidence as QA-verified:

1. Confirm BASE_URL_TENANT_QA resolves to the QA Tenant Onboarding host
   (e.g. pickpro-tenant-onboarding-service-qa.azurewebsites.net).

2. Confirm BASE_URL_CORE_SERVICE_QA resolves to the QA Core Service host,
   NOT a DEV host.

3. If ENVIRONMENT=qa but any URL targets a DEV hostname:

   classify -> CONFIGURATION_MISMATCH / ENVIRONMENT_ROUTING_ERROR
   STOP and report the mismatch
   DO NOT accept test results as QA evidence

This is especially important because DEV and QA Tenant services use separate
databases and separate auth servers. A test passing against DEV is NOT evidence
of QA coverage.

================================================================================
TENANT-ENRICHED DOCUMENTATION
================================================================================

Update:

api-coverage/catalog/tenant-enriched.md

ONLY after reconciliation.

Correct stale lifecycle information.

At minimum:

1. MarkReady must no longer say Provisioning is required.
2. MarkFailed must no longer say Provisioning is required.
3. Record validated Draft -> Ready = 200.
4. Record validated Draft -> Failed = 200.
5. Reconcile CD-002 for GET/PUT/DELETE GUID routes using latest XPASS/XFAIL
   evidence.
6. Do not claim GET/PUT defect is fully fixed unless evidence supports it.
7. DELETE still has four XFAILs in the latest run.
8. Reassess Retry, MarkLive, VerifyUrl and VerifyCustomerLogin blockers rather
   than blindly preserving old statements.
9. Provision remains external-infrastructure-sensitive and must not be invoked
   just for reporting.

Do not fabricate Jira IDs.

================================================================================
TEST FILE SAFETY
================================================================================

Do not broadly modify Tenant pytest tests during this reporting task.

A test change is allowed ONLY if necessary to:

- remove a demonstrably stale xfail marker after proving current contract
  behavior, OR
- correct an ID semantic error that invalidates the evidence.

If modifying an XFAIL marker:

FIRST prove the relevant test consistently passes against the intended
contract.

Do not remove xfail merely to get:

0 xfailed
0 xpassed

Zero XFAIL is NOT the objective.

Accurate evidence is the objective.

Do not weaken assertions.

Do not change expected correct contract behavior to current broken behavior.

================================================================================
DATA SAFETY
================================================================================

Never delete pre-existing application data.

DELETE only automation-created disposable data.

Do not trigger real provisioning infrastructure solely for test coverage.

Do not fabricate customer credentials.

Do not expose secrets.

Do not read or print secret values unnecessarily.

Do not ask for .env contents.

================================================================================
ENCODING SAFETY
================================================================================

There has previously been mojibake/encoding risk in Tenant files.

DO NOT perform mass encoding rewrites.

DO NOT use broad Set-Content operations across the Tenant suite.

Preserve UTF-8.

Make only targeted edits.

Do not modify unrelated docstrings/comments merely to normalize encoding.

Encoding cleanup is NOT part of this task unless it prevents reporting or
execution.

================================================================================
IMPLEMENTATION ORDER
================================================================================

Perform work in this exact order.

PHASE 1 — READ ONLY ANALYSIS

1. Inspect current registry.
2. Confirm existing non-Tenant canonical operations count.
3. Confirm current per-service counts.
4. Inspect tenant-apis.json (check for corruption/conflict markers first).
5. Confirm 58 Tenant Swagger operations.
6. Inspect all tests/tenant_service test files.
7. Map pytest files/tests to canonical Tenant operations.
8. Identify all pytest.xfail/xfail markers.
9. Reconcile the XFAIL + XPASS evidence against current QA behavior.
10. Inspect latest backend code only where needed for ambiguous lifecycle
    behavior.
11. Produce an internal reconciliation table before editing.

Do not edit until this analysis is complete.

PHASE 2 — REGISTRY

12. Check whether Tenant operations already exist in the registry.
    If 58 Tenant operations are already present and valid, reconciliation
    means verifying/correcting states and reasons — not re-adding entries.
13. Preserve all existing non-Tenant operations.
14. Validate canonical uniqueness using parameter-name-preserving normalization.
15. Validate Tenant Swagger completeness.
16. Validate state/reason consistency.

PHASE 3 — REPORTING

17. Verify conftest.py Tenant execution-type detection (fix if needed).
18. Verify coverage_metrics_report.py Tenant service classification (fix if needed).
19. Verify custom_html_report.py tenant_service alias (fix if needed).
20. Verify distinct PASSED/FAILED/SKIPPED/XFAIL/XPASS/ERROR reporting.
21. Ensure no duplicate testcase outcome counting.
22. Preserve registry-driven API totals.

PHASE 4 — DOCUMENTATION

23. Update tenant-enriched.md with current evidence.
24. Do not update stale documentation before code/evidence reconciliation.

PHASE 5 — STATIC VALIDATION

25. Validate JSON.
26. Validate Python syntax.
27. Validate registry uniqueness (parameter-name-preserving normalization).
28. Validate counts.
29. Validate all 58 Tenant Swagger operations are represented.
30. Validate all test_files references.
31. Validate no fake Jira ID was introduced.
32. Validate existing non-Tenant registry objects remain semantically unchanged.

PHASE 6 — TARGETED EXECUTION

33. Run reporting/unit/static checks first if available.
34. Run:

python -m pytest tests/tenant_service -v -rxX

Do NOT run the full test suite unless explicitly requested.
Do NOT run external provisioning if it would trigger infrastructure.
Do NOT run the Tenant suite if unsafe provisioning or destructive scenarios
may be triggered by the test run.

35. Verify generated HTML reports physically exist.
36. Verify Tenant is not reported as Other/Unmapped.
37. Verify Tenant API count comes from registry.
38. Verify XFAIL and XPASS appear separately.
39. Verify there are no setup errors hidden as skipped.

================================================================================
REQUIRED VALIDATION SCRIPTS / CHECKS
================================================================================

Use Python or equivalent safe scripts to verify the registry.

Print:

Existing non-Tenant operation count
Tenant operation count
Total operation count
Unique canonical operation count
Duplicate count

Print per-service API counts.

Print per-state counts.

IMPORTANT — canonical duplicate detection must preserve parameter names:

Use the same normalization as custom_html_report._normalize_registry_path():
  - strip query string
  - strip trailing slash (except root /)
  - strip typed constraints: {id:guid} -> {id}
  - lowercase
  - preserve parameter NAMES

Do NOT collapse {id} and {requestNumber} to the same key.

Expected pre-Tenant baseline:

Non-Tenant = 303

Expected Tenant Swagger inventory:

58

Expected combined denominator:

361 ONLY if canonical validation confirms all 58 Tenant operations are unique
and represented exactly once.

If result is NOT 361:

STOP.

Explain exactly why.

Do not force the number.

================================================================================
TEST FILE REFERENCE VALIDATION
================================================================================

For every Tenant registry operation marked AUTOMATED_VERIFIED or PARTIAL:

verify referenced test_files exist.

Use actual test file names.

Do not use vague directory placeholders for new Tenant entries if exact files
are known.

================================================================================
REGISTRY STATE VALIDATION
================================================================================

For every PARTIAL operation:

partial_reason must exist and be non-empty.

For every BLOCKED operation:

blocked_reason must exist and be non-empty.

For every AUTOMATED_VERIFIED operation:

there must be meaningful actual pytest evidence.

No operation may be marked verified solely because authentication or
not-found tests pass.

================================================================================
REPORT OUTPUT VALIDATION
================================================================================

After the final Tenant test run, print the generated report paths.

Confirm files exist.

Open/read enough generated HTML to validate that it contains:

Tenant Onboarding Service

Tenant API count from registry

Passed
Failed
Skipped
XFAIL
XPASS
Error

and the correct current-run values.

Do not merely trust logging saying the files were generated.

Verify Path.exists() / file size > 0.

================================================================================
DO NOT DO
================================================================================

DO NOT:

- modify backend .cs files
- modify backend xUnit files
- hard-code total APIs = 361
- hard-code Tenant API count = 58 in report code
- mark all Tenant APIs verified
- use pytest testcase count as API count
- treat XFAIL as SKIP
- treat XPASS as PASS
- treat setup ERROR as SKIP
- silently swallow report-generation errors
- remove valid XFAILs just to make the run green
- weaken assertions
- fabricate Jira IDs
- trigger real provisioning unnecessarily
- rename tests/tenant_service
- alter existing non-Tenant registry operations without explicit evidence
- commit
- push
- stage files
- perform mass encoding cleanup
- expose secrets
- collapse distinct path parameter names during duplicate detection
- use DEV service URLs as QA evidence
- update coverage without actual operation-level evidence
- run the full Tenant suite if unsafe provisioning or destructive scenarios
  may be triggered
- append duplicate Tenant entries to the registry if they already exist
- treat historical execution counts as hardcoded expected targets

================================================================================
FINAL OUTPUT REQUIRED
================================================================================

When all work is complete, STOP and provide a concise reconciliation report.

Use exactly these sections:

1. FILES MODIFIED

List every modified file.

2. REGISTRY VALIDATION

Existing non-Tenant operations:
Tenant operations:
Total canonical operations:
Unique canonical operations:
Duplicates:
Registry valid:

3. SERVICE COUNTS

Show API count for every service.

4. COVERAGE STATES

Show total:

AUTOMATED_VERIFIED
PARTIAL
BLOCKED
NOT_AUTOMATED (if applicable)
coverage percentage

5. TENANT RECONCILIATION

Show all Tenant operations that are NOT AUTOMATED_VERIFIED with:

METHOD
PATH
STATE
REASON

Do not list every passing operation unless needed.

6. CD-002 RESULT

Explain current evidence for:

GET /api/tenants/{id}
PUT /api/tenants/{id}
DELETE /api/tenants/{id}

Explain why each final operation state was chosen.

7. PYTEST RESULT

Command:
Total:
Passed:
Failed:
Skipped:
XFAIL:
XPASS:
Errors:

8. REPORT VALIDATION

Execution report path:
Coverage report path:
Files exist:
Tenant service correctly classified:
Tenant API count:
XFAIL separately displayed:
XPASS separately displayed:
ERROR separately displayed:

9. EXISTING BASELINE SAFETY

Confirm whether all original non-Tenant registry operations remained
semantically unchanged.

10. REMAINING ISSUES

List only genuine unresolved defects/blockers/prerequisites.

11. GIT STATUS

Run:

git status --short
git diff --check

Show output.

DO NOT git add.
DO NOT commit.
DO NOT push.

================================================================================
HARD STOP
================================================================================

After producing the final reconciliation report:

STOP.

Do not commit.
Do not push.
Do not stage.
Do not make additional cleanup changes.

Wait for human review.
================================================================================
