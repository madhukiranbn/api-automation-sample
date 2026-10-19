# PickPro 2.0 API Automation Coverage Playbook — Version 4.2 FINAL

## Settings / Order / Inventory / BulkPro / Event / Employee / Tenant Onboarding

Agentic, re-runnable playbook for driving high-quality API automation coverage from current Swagger/OpenAPI definitions while preserving and strengthening mature pytest automation.

Version 4.2 retains the V4/V4.1 safety, reconciliation, cost-control, test-data, exact-assertion, CRUD, and incremental coverage rules, and aligns them with the current PickPro 2.0 pytest framework.

---

# 0. Purpose and source-of-truth hierarchy

This is the reusable MASTER playbook for the main pytest automation framework.

Primary hierarchy:

1. Current Swagger/OpenAPI — authoritative API inventory and contract source.
2. Canonical operation registry — authoritative reconciled operation inventory consumed by coverage reporting.
3. Existing mature pytest tests and test_data — authoritative automation implementation evidence.
4. Accepted runtime API behavior — supporting evidence when Swagger is incomplete or ambiguous.
5. Reports/artifacts — derived evidence only; never override Swagger, registry, or executable source.

Do not hardcode dated run state, temporary API selections, or permanently fixed coverage totals into this master playbook.

Current validated framework state at the time V4.2 was last reconciled:

- 361 canonical Swagger operations
- 361 unique canonical operations
- 0 duplicate canonical operations
- Inventory: 109
- Settings: 82
- Employee: 50
- Tenant Onboarding: 58
- BulkPro: 30
- Order: 27
- Event: 5

These values are a validated snapshot, not a permanent denominator. If Swagger legitimately changes, reconcile and update the canonical registry before recalculating coverage.

---

# 1. Master execution model

The playbook supports one ACTIVE_SERVICE at a time:

```text
inventory
settings
bulkpro
order
event
employee
tenant
```

Rules:

- Only ACTIVE_SERVICE is eligible for selection, implementation, execution, and coverage updates during a continuation batch unless broader scope is explicitly requested.
- Other services must not be modified, executed, rescanned, or included in the current batch report unless explicitly requested.
- Auth is framework support for token generation/authentication unless Auth API automation is explicitly requested.
- IAM is out of scope unless explicitly enabled with a real/current Swagger source.
- Only APIs present in the current configured Swagger/canonical registry for ACTIVE_SERVICE are eligible for coverage calculations.
- Historical route migrations do not permanently block a service. If unresolved migration exists, reconcile it before generating new automation.

Runtime example:

```yaml
runtime:
  ACTIVE_SERVICE: <inventory|settings|bulkpro|order|event|employee|tenant>
  BATCH_OPERATION_LIMIT: 5
  USE_LATEST_ACCEPTED_BASELINE: true
```

All seven canonical services are valid ACTIVE_SERVICE values:

```text
inventory
settings
bulkpro
order
event
employee
tenant
```

Default continuation batch limit is 5 Swagger operations unless explicitly overridden.

---

# 2. Current framework configuration architecture

Framework:

```text
pytest
APIClient
ResponseValidator
AuthService
DBClient only where already supported
```

Repository paths must be relative or represented by placeholders. Do not hardcode a developer-specific Windows path into the reusable playbook.

```text
<AUTOMATION_REPO_ROOT>
  tests/
  test_data/
  services/
  config/
  utils/
  api-coverage/
```

Current service configuration:

```text
Order API              -> BASE_URL_ORDER_QA
Settings API           -> BASE_URL_SETTINGS_QA
Inventory API          -> BASE_URL_INVENTORY_QA
BulkPro API            -> BASE_URL_BULKPRO_QA
Event API              -> BASE_URL_CORE_SERVICE_QA
Employee API           -> BASE_URL_CORE_SERVICE_QA
Tenant Onboarding API  -> BASE_URL_TENANT_QA
Auth/BFF               -> BASE_URL_FRONTEND_QA / PICKPRO_AUTH_URL
```

Common workstation configuration:

```text
WORKSTATION_ID
WS_NAME
```

New automation must prefer common PickPro authentication/workstation configuration. Legacy service-specific aliases may remain for backward compatibility but must not be introduced into new automation without a demonstrated requirement.

## 2.1 BulkPro routing rule

BulkPro API automation is exposed through the configured Settings Service/API route.

A BulkPro frontend/UI URL must never replace the BulkPro API base URL.

Swagger remains authoritative for determining which Settings Swagger operations belong to canonical service `bulkpro`.

## 2.2 Event and Employee routing rule

Event and Employee are independent canonical coverage services even though they currently share the Core Service API host.

```text
Event    -> BASE_URL_CORE_SERVICE_QA
Employee -> BASE_URL_CORE_SERVICE_QA
```

Sharing a physical host must never merge their canonical coverage identities.

## 2.3 Tenant Onboarding routing rule — MANDATORY

Tenant Onboarding is an independent canonical coverage service with its own dedicated host.

```text
Tenant Onboarding -> BASE_URL_TENANT_QA
```

The pytest test folder for Tenant Onboarding is `tests/tenant_service/`.
The canonical service name in the registry is `Tenant Onboarding Service`.
The reporting framework maps `tenant_service` folder → `Tenant Onboarding Service` via an
explicit folder alias. Do NOT rename `tests/tenant_service/`.

## 2.4 Environment QA/DEV validation rule — MANDATORY

Before accepting any test evidence as QA-verified, confirm that all configured base URLs
resolve to QA service instances, not DEV service instances.

If `ENVIRONMENT=qa` is set but a base URL targets a DEV hostname:

```text
classify -> CONFIGURATION_MISMATCH / ENVIRONMENT_ROUTING_ERROR
STOP and report the mismatch before running tests
DO NOT accept results as QA evidence
DO NOT weaken assertions to compensate for environment mismatch
```

Example: `BASE_URL_CORE_SERVICE_QA` pointing to `pickpro-core-service-dev.azurewebsites.net`
when `ENVIRONMENT=qa` is a configuration error, not an API defect.

This applies especially to Core Service (Event/Employee) and Tenant Onboarding Service,
which have separate auth servers and separate user databases in DEV vs QA.

---

# 3. Authentication and secret-management policy

Authentication configuration must come from environment/configuration.

Never:

- hardcode usernames or passwords
- hardcode OAuth client secrets
- commit access tokens
- place credentials in test_data
- expose secrets in reports
- print secrets in logs
- put real secrets in this playbook

Confidential OAuth clients that require client authentication must provide the configured client secret.

A `401 invalid_client` caused by missing/invalid client authentication is a configuration/authentication failure. It is not a reason to weaken downstream API assertions.

Sensitive values must be masked by framework logging.

`.env` must remain excluded from source control. `.env.example` may contain variable names and safe placeholders only.

---

# 4. Cost-first / minimal-execution policy — MANDATORY

Correctness is required, but unnecessary analysis, repeated Swagger calls, repeated live probes, repeated full scans, and broad test execution are forbidden.

## C1 — Reuse valid artifacts

Before recomputing, inspect current artifacts and source inputs.

If:

- Swagger is unchanged,
- canonical registry is current,
- relevant tests/test_data are unchanged,
- reconciliation/backlog artifacts remain valid,
- and the request is to continue automation,

reuse existing artifacts.

Refresh only the smallest stale input.

## C2 — No unnecessary live probing

Do not call an API merely to rediscover Swagger-documented:

- parameters
- request schemas
- response schemas
- statuses
- known authentication requirements
- data already returned by a prerequisite request

Live probing is allowed when the contract is missing/ambiguous or runtime data cannot safely be derived otherwise.

## C3 — Targeted execution

For a small implementation batch, do not automatically run:

```text
pytest
pytest tests/
pytest --collect-only
```

for the entire repository.

Execute only:

- newly created test files
- strengthened files
- route-migrated files
- directly dependent setup/verification tests where required

A broader smoke/regression run may be performed only when explicitly requested or through the approved CI process.

## C4 — One analysis, implementation and verification cycle

For each operation:

1. inspect Swagger and existing repository evidence
2. reconcile existing automation
3. decide reuse / strengthen / create
4. implement
5. run targeted verification
6. fix genuine automation defects
7. rerun only the affected target after a fix

Do not repeatedly probe known behavior.

---

# 5. Swagger/OpenAPI is the primary API source of truth

For every current operation capture:

- service
- HTTP method
- path
- operationId
- controller/tag
- summary
- deprecated flag
- path/query parameters
- required/optional/nullability rules
- enums/formats/constraints
- request body schema
- nested objects/arrays
- required fields
- response statuses
- response schemas/types
- authentication scheme
- candidate persistence verification endpoints
- candidate cleanup endpoints

Swagger Example Value is not automatically valid runtime test data and is not equivalent to required schema metadata.

Never guess:

- payload fields
- required fields
- IDs
- enums
- status codes
- response fields
- business messages
- CRUD dependencies

If Swagger is incomplete, use mature automation or accepted observed behavior as supporting evidence and clearly record the discrepancy.

---

# 6. Canonical operation identity

Canonical identity:

```text
CANONICAL_KEY = <canonical_service>|<HTTP_METHOD>|<canonical_path>
```

Canonical services:

```text
settings
order
inventory
bulkpro
event
employee
tenant_onboarding
```

Path normalization rules:

1. lowercase for matching only
2. strip query string
3. remove trailing slash except root
4. normalize duplicate slashes
5. strip typed route constraints for duplicate detection only:
   `{id:guid}` → `{id}`, `{id:int}` → `{id}`
6. **preserve path parameter names** — do NOT collapse all path parameters
   to a generic placeholder; `{id}` and `{requestNumber}` are distinct and
   must remain distinct canonical keys
7. resolve known repository aliases/proxies
8. preserve resource structure
9. never merge list/detail operations

Correct normalization examples:

```text
/api/tenants/{id}            -> /api/tenants/{id}            (preserved)
/api/tenants/{requestNumber} -> /api/tenants/{requestnumber} (lowercased only)
/api/tenants/{id:guid}       -> /api/tenants/{id}            (constraint stripped)
```

`/api/tenants/{id}` and `/api/tenants/{requestNumber}` are **two different
canonical paths** and must never be collapsed to the same canonical key.
Collapsing distinct parameter names is a known historical bug that caused
false duplicate detection and invalid registry state.

The normalization used here must remain consistent with
`custom_html_report._normalize_registry_path()`.

Example of different operations on same base path:

```text
GET /api/workstations
GET /api/workstations/{id}
```

are different operations.

POST and DELETE on the same path are also different operations.

---

# 7. Canonical operation registry — AUTHORITATIVE COVERAGE INVENTORY

The current pytest framework consumes:

```text
api-coverage/current/operation-registry.json
```

as the canonical reconciled operation inventory for API coverage reporting.

Rules:

- One canonical registry entry represents one unique Swagger API operation.
- Coverage is based on canonical operations, not pytest test functions.
- Multiple pytest scenarios for one operation cannot increase API coverage beyond one operation.
- One CRUD test file may cover several Swagger operations; each method + canonical path is accounted independently.
- Duplicate test files do not increase coverage.
- Generated file existence does not increase coverage.
- Obsolete/non-current-Swagger tests do not increase current API coverage.
- The registry must contain no duplicate canonical operations.
- Registry updates require Swagger/reconciliation evidence.
- Do not edit the registry merely to make coverage percentages increase.

Expected flow when Swagger changes:

```text
Swagger change
    ->
reconciliation
    ->
canonical operation registry update
    ->
pytest coverage mapping
    ->
coverage report
```

The registry is a derived reconciled authority; Swagger remains the primary contract source.

---

# 8. Existing automation reconciliation

Existing mature pytest automation has priority.

Never replace a mature test with generic generated automation merely because:

- route changed
- filename differs
- generated file looks newer
- controller changed
- endpoint marker differs

For every candidate classify:

```text
EXACT_EXISTING
ROUTE_CHANGED_EXISTING
ROUTE_AND_CONTRACT_CHANGED
GENERATED_DUPLICATE
GENUINE_NEW_API
NEEDS_HUMAN_REVIEW
```

For route changes:

- preserve mature test/test_data
- update endpoint first
- change request/response logic only when contract evidence requires it
- preserve dynamic data, CRUD verification, cleanup and meaningful assertions
- execute the mature test
- do not generate a duplicate

A historical route migration must not permanently block a service. Reconciliation is required only while the migration remains unresolved.

---

# 9. Duplicate-prevention gate

Before creating any new `test_*.py`, prove:

1. current Swagger operation exists
2. no exact mature test exists
3. no route-migrated equivalent exists
4. no equivalent operation exists under another filename
5. no generated duplicate exists
6. operation is genuinely new or confirmed partial requiring strengthening

If any check fails, do not create a new test file.

Filename is never proof of API uniqueness.

---

# 10. Test-data architecture — MANDATORY

Before implementation classify test_data:

```text
REUSE_EXISTING_TEST_DATA
EXTEND_EXISTING_TEST_DATA
CREATE_NEW_TEST_DATA
NO_TEST_DATA_NEEDED
```

Prefer reuse/extension.

test_data should own applicable:

- endpoint constants
- expected statuses
- payload builders
- query/path builders
- valid/invalid variants
- enum/boundary values
- dynamic unique generators
- expected response fields/types
- safe cleanup builders
- prerequisite helpers

Tests should primarily own:

- fixtures/client setup
- orchestration
- API calls
- assertions
- lifecycle flow
- cleanup orchestration

Allowed runtime-data sources, in priority order:

1. Swagger contract
2. mature existing test_data
3. existing fixtures/helpers
4. dynamic GET/list/search APIs
5. resources created by the same automation flow
6. verified environment/config values
7. DBClient where already supported
8. explicit user-provided values
9. observed API behavior when Swagger is incomplete

Never invent unexplained business IDs or foreign keys.

---

# 11. API coverage quality model

Coverage codes:

```text
H = happy path
S = contract/schema
V = validation
A = authentication/authorization
N = not found
C = conflict/state violation
B = boundary/filter/pagination
X = cleanup verified
```

States:

```text
GENERATED
PARTIAL
AUTOMATED_VERIFIED
BLOCKED
NOT_AUTOMATED
```

`AUTOMATED_VERIFIED` requires meaningful successful coverage, contract verification, applicable negative behavior, and mutation persistence/cleanup where relevant.

Passing tests alone do not prove complete API automation.

---

# 12. Exact assertion policy

Forbidden merely to tolerate uncertainty:

```python
assert response.status_code in {200, 400, 404}
```

or:

```python
assert isinstance(response.json(), (dict, list))
```

as the only contract assertion.

Each scenario must have one evidence-backed expected behavior.

If runtime contradicts Swagger:

- fail or classify the operation appropriately
- record the discrepancy
- investigate automation/configuration first
- do not broaden expected statuses merely to make tests green

## 12.1 Confirmed backend defects

If the accepted contract expects success but runtime returns a proven backend 5xx after request/auth/test-data correctness has been established:

```text
classify -> API_DEFECT / BLOCKED
preserve expected contract
record evidence
```

Do not add `500` to the accepted status set.

Do not weaken assertions.

XFAIL/SKIP may be used only according to an explicitly accepted defect-management policy, not merely to make regression green.

---

# 13. Authentication/authorization assertions

Do not automatically accept 401 and 403 interchangeably.

Where contract/behavior is established:

```text
missing token           -> expected authentication behavior
invalid token           -> expected authentication behavior
valid token/wrong role  -> expected authorization behavior
```

Use exact expected status based on Swagger/accepted behavior.

An Azure infrastructure-level 403 is not automatically an application authorization 403.

---

# 14. GET rules

For parameterless GET:

- exact success
- meaningful body assertion
- documented response contract
- auth case where applicable

For parameterized GET evaluate:

- omitted optional parameters
- valid values
- dynamic identifiers
- filters
- booleans
- paging/sorting
- documented boundaries
- invalid values where contract supports them

Do not assume a successful collection must contain data.

A documented/accepted:

```text
200 + empty collection
```

is valid when no matching business data is guaranteed.

Do not make tests depend on pre-existing environment records unless contract/business prerequisites require them.

---

# 15. POST rules

Preferred lifecycle:

```text
Acquire prerequisites
-> build Swagger-valid payload
-> POST
-> assert exact success
-> validate response
-> determine authoritative persisted identifier/business key
-> GET/search
-> verify persisted state
-> negative/auth/validation scenarios
-> cleanup automation-owned data
-> verify cleanup
```

Do not assume the identifier returned by POST is necessarily the identifier required by later GET/DELETE operations.

If the API lifecycle establishes the persisted identifier through a lookup:

```text
POST
-> GET/search by automation-owned unique key
-> capture persisted ID
-> verify
-> DELETE using persisted ID
```

follow that lifecycle.

---

# 16. PUT/PATCH rules

PUT:

```text
create/find safe resource
-> GET baseline
-> PUT
-> exact status/contract
-> GET
-> verify persisted change
-> restore baseline or cleanup owned resource
```

PATCH:

```text
create/find safe resource
-> GET baseline
-> PATCH intended field(s)
-> exact status
-> GET
-> verify intended changes
-> verify meaningful stable fields
-> restore/cleanup
```

Never mutate shared data without guaranteed restoration.

---

# 17. DELETE and destructive-operation safety

Delete only automation-owned data.

Preferred:

```text
CREATE
-> verify exists
-> DELETE
-> exact status
-> GET/search
-> verify absent
```

Never use arbitrary existing IDs.

If disposable automation-owned data cannot be created:

```text
BLOCKED_CLEANUP_UNSAFE
```

## 17.1 Bulk-destructive endpoint hard gate

Any endpoint capable of deleting multiple records by:

- application
- tenant
- category
- group
- broad query selector
- shared namespace

is HIGH RISK.

Never execute a positive destructive test against a shared/default business namespace merely because that value is valid.

Use an automation-owned isolated namespace/data set.

If isolation cannot be guaranteed:

```text
BLOCKED_DESTRUCTIVE_OPERATION
```

Do not delete pre-existing application data.

---

# 18. Response contract accuracy

Assertions must validate fields guaranteed by:

1. Swagger, or
2. an explicitly accepted observed contract when Swagger is incomplete.

Do not invent response fields because they are convenient or were present in the request.

For mutation acknowledgements, validate the documented response shape/message/status and verify persisted state separately where applicable.

---

# 19. Mutation cleanup hard gate

For every state-changing test:

1. register automation-owned created data immediately
2. use `try/finally` or fixture teardown
3. clean up in reverse dependency order
4. tolerate cleanup 404 only when it means already removed
5. verify final state where feasible
6. never delete data automation does not own

For modifications to pre-existing data:

- capture baseline
- change only what is required
- restore baseline in `finally`
- verify restoration where practical

If cleanup ownership is unclear, block rather than guess.

---

# 20. Infrastructure/network failure classification

Infrastructure failures must remain separate from API contract failures.

Examples:

- DNS failure
- connection timeout
- private endpoint/VNet restriction
- runner network restriction
- Azure App Service access restriction
- proxy/firewall denial
- platform-generated 403

An Azure/App Service response such as:

```text
403 Forbidden
The web app you have attempted to reach has blocked your access.
```

is infrastructure/access-layer evidence, not automatically an API authorization contract.

If an API works from an approved local network but CI/runner receives an Azure access-layer 403:

```text
classify -> ENVIRONMENT / INFRASTRUCTURE
```

Do not:

- modify API expected status
- weaken authentication assertions
- change valid payloads
- record infrastructure 403 as application contract behavior

Connectivity success also does not prove application-level API authorization.

---

# 21. CI/CD and DevOps ownership boundary

Pipeline configuration, repository/organization secrets, runner configuration, networking, IP allowlisting, VNet/private endpoint configuration, and CI infrastructure are DevOps-owned unless explicit authorization is provided.

Automation engineers may:

- identify CI execution requirements
- report missing configuration
- provide variable names required by the framework
- provide test/connectivity evidence
- identify likely network/access failures
- coordinate required changes with DevOps

Automation engineers must not, without explicit authorization:

- change repository/organization secrets
- change runner infrastructure/configuration
- change network allowlists
- change Azure infrastructure
- independently alter DevOps-owned pipeline parameters

A self-hosted runner must not be assumed to have QA access merely because it is available in GitHub Actions.

Runner/network access must be validated by the responsible DevOps/infrastructure process.

Do not repeatedly switch runners as an automation-code workaround for an infrastructure restriction.

---

# 22. Execution result classification

Execution reporting must distinguish:

```text
PASS
FAIL
SKIP
XFAIL
XPASS
ERROR
```

Classification rules:

```text
skipped + report.wasxfail present  -> XFAIL  (expected failure)
passed  + report.wasxfail present  -> XPASS  (unexpected pass)
failed  (no wasxfail)              -> FAILED
skipped (no wasxfail)              -> SKIPPED
setup/teardown/collection error    -> ERROR
```

A fixture/setup/teardown ERROR must never be represented as SKIP.

XFAIL must never be counted as SKIP.

XPASS must never be silently counted as PASS.

ERROR must never be silently counted as SKIP.

## 22.1 Skipped vs deselected

These are distinct and must not be conflated:

```text
SKIPPED:
  Test was selected by pytest but deliberately not executed at runtime
  because of an explicit pytest.skip() call or a skip marker condition.
  Counts in the execution total.

DESELECTED:
  Test was excluded from collection by a pytest marker filter or path filter
  (e.g. pytest -m api excludes tests without the api marker).
  Does NOT count in the execution total.
  Deselected tests are NOT failures.
```

Deselected tests must not be treated as skipped, failed, or errors.

## 22.2 Execution vs coverage separation

Execution counts and API coverage are different metrics.

Example:

```text
300 pytest tests passed
```

does not mean:

```text
300 APIs automated
```

API automation coverage comes from canonical operation state in
`api-coverage/current/operation-registry.json`.

## 22.3 Report types

The framework generates two custom reports automatically after every pytest run:

```text
pickpro_{exec_type}_execution_report_{timestamp}.html
    -> CustomHTMLReport: per-test execution outcomes (PASS/FAIL/SKIP/XFAIL/XPASS/ERROR)

pickpro_{exec_type}_automation_metrics_{timestamp}.html
    -> CoverageMetricsReport: API coverage dashboard from operation-registry.json
```

`report.html` is the pytest-html plugin output and is generated ONLY when pytest is
invoked with `--html=report.html --self-contained-html`. It is NOT generated by the
custom reporting framework. A missing `report.html` is NOT a failure of the custom
reporting framework.

Reporting defects that misclassify execution results must be fixed in reporting/framework
code rather than documented as accepted behavior.

---

# 23. Automation completeness gate

Before marking an operation ready:

```text
Operation:
Method/path:
Existing test reused?:
Existing test_data reused/extended?:
Required path params covered?:
Required query params covered?:
Meaningful optional params evaluated?:
Request required fields covered?:
Nested request structure covered?:
Exact success status asserted?:
Response required fields/types covered?:
Applicable auth behavior covered?:
Applicable validation/boundary covered?:
POST persistence verified?:
PUT/PATCH persistence verified?:
DELETE absence verified?:
Cleanup verified?:
Automation-owned mutation data?:
Placeholders remaining?:
```

Classification:

```text
all applicable satisfied       -> READY_TO_VERIFY
meaningful gaps remain         -> PARTIAL
dependency/contract prevents   -> BLOCKED
ambiguous mapping              -> HUMAN_REVIEW
```

A passing generated test is not automatically AUTOMATED_VERIFIED.

---

# 24. Targeted execute and verify

For the current batch:

1. collect changed/created/migrated files only
2. execute targeted tests
3. record passed/failed/skipped/errors/duration
4. classify every unexpected failure before changing any assertion or test code:

   ```text
   A. AUTOMATION_DEFECT       — test code or fixture is wrong
   B. TEST_DATA_DEFECT        — test data is stale or incorrect
   C. API_BACKEND_DEFECT      — backend returns wrong behavior for a valid request
   D. CONTRACT_MISMATCH       — Swagger contract differs from observed runtime behavior
   E. AUTHENTICATION_CONFIG   — auth/token/credential configuration issue
   F. ENVIRONMENT_ROUTING     — ENVIRONMENT=qa but request targets DEV URL
   G. INFRASTRUCTURE          — Azure/network/runner access restriction
   H. TEST_DATA_PREREQUISITE  — required QA data does not exist
   ```

   Do NOT automatically change assertions after a regression failure.
   Classify first, then fix only what is within automation ownership.

5. fix only automation/test-data/framework defects within automation ownership
6. rerun affected targeted tests
7. never weaken assertions to make green
8. do not run full repository unless explicitly requested/approved

State transitions:

```text
NOT_AUTOMATED -> GENERATED
GENERATED -> PARTIAL
GENERATED -> BLOCKED
PARTIAL -> AUTOMATED_VERIFIED
GENERATED -> AUTOMATED_VERIFIED
```

The last transition is valid only when all applicable completeness gates are satisfied.

---

# 25. Coverage calculation

Coverage is operation-based.

For ACTIVE_SERVICE:

```text
CURRENT_SWAGGER_OPERATIONS
AUTOMATED_VERIFIED
PARTIAL
BLOCKED
NOT_AUTOMATED
```

Invariant:

```text
AUTOMATED_VERIFIED
+ PARTIAL
+ BLOCKED
+ NOT_AUTOMATED
= CURRENT_SWAGGER_OPERATIONS
```

Pending work:

```text
PENDING_WORK = PARTIAL + BLOCKED + NOT_AUTOMATED
```

Coverage:

```text
COVERAGE_PERCENT =
    AUTOMATED_VERIFIED / CURRENT_SWAGGER_OPERATIONS * 100
```

Rules:

- count canonical Swagger operations, not test functions
- count method + canonical path independently
- multiple scenarios for one operation count once
- one CRUD file may contribute several independent operations
- route-migrated automation counts only after current operation verification
- blocked/partial remain pending
- skipped meaningful scenarios are not verified coverage
- generated files do not increase coverage
- stale/manual totals must not override registry state

---

# 26. Current registry validation gate

Before trusting coverage reporting, validate:

```text
registry loads successfully
operation list exists
canonical identity fields are valid
no duplicate canonical operations exist
service assignments are valid
registry total matches reconciled current Swagger inventory
```

If registry integrity fails:

```text
COVERAGE_REPORT_INVALID
```

Do not silently fall back to inflated pytest test counts.

Do not manually edit coverage totals to compensate for registry problems.

---

# 27. Continuation protocol

When asked to continue automation:

## Step A — Freshness check

Check:

- Swagger snapshot/catalog
- canonical operation registry
- reconciliation state
- backlog/matrix
- relevant source changes

Do not automatically rescan everything.

## Step B — Select ACTIVE_SERVICE batch

Eligible:

```text
NOT_AUTOMATED / GENUINE_NEW_API
PARTIAL intentionally selected for strengthening
```

Normally exclude:

```text
known BLOCKED
HUMAN_REVIEW
mature verified coverage
generated duplicates
out-of-scope services
IAM
Auth support APIs
```

Select no more than approved BATCH_OPERATION_LIMIT operations.

## Step C — Inspect before write

For each operation:

1. inspect Swagger
2. inspect registry/reconciliation
3. search existing tests
4. search existing test_data
5. decide REUSE / EXTEND / CREATE
6. define completeness plan
7. then modify code

## Step D — Implement

Produce production-quality tests/test_data. Do not create TODO/template-only automation and count it as coverage.

## Step E — Targeted verification

Run current batch files only unless broader execution is explicitly requested.

## Step F — Incremental accounting

Update only affected operation states and recalculate.

## Step G — STOP

Stop after the approved batch and report results.

---

# 27b. Tenant continuation scope — ACTIVE_SERVICE: tenant

This section governs continuation work when `ACTIVE_SERVICE: tenant`.
It supplements the general continuation protocol (Section 27) with
Tenant-specific rules. All general rules remain in force.

## Tenant reference baseline (treat as reference, not permanent hardcoded totals)

```text
Swagger operations:   58
AUTOMATED_VERIFIED:   18
PARTIAL:               8
BLOCKED:               0
NOT_AUTOMATED:        32
PENDING_WORK:         40
UNRECONCILED:          0
COVERAGE:           ~31.0%
```

These are reference baseline values derived from the last validated reconciliation.
Recompute dynamically from the canonical registry before each continuation run.

## Current implementation scope

The **current implementation scope is the Tenants controller (26 Swagger operations)**.

```text
Tenants controller operations:    26
ImportDefinitions controller:     20  (assessment-only — see below)
Lookups controller:                6  (assessment-only unless explicitly approved)
AuditLogs controller:              2  (assessment-only unless explicitly approved)
ProvisioningStatus controller:     2  (assessment-only unless explicitly approved)
AutoProvisioning controller:       1  (assessment-only unless explicitly approved)
Root/API:                          1  (assessment-only unless explicitly approved)
```

### Tenants controller — current work

1. Inspect `tests/tenant_service/` and `test_data/tenant_service/` before generating
   any new tests. Reconcile existing partial operations and known defects first.
2. Identify genuinely missing automation within the 26 Tenants operations.
3. Investigate CD-002 and current XFAIL/XPASS behavior. Do NOT assume historical
   defects are still reproducible. Re-evaluate against current QA evidence.
4. Do not automatically re-implement operations that already have mature tests.

### ImportDefinitions — COMPLETED (Batches 5–9, 2026-10-09)

All 20 ImportDefinitions operations are now AUTOMATED_VERIFIED as of 2026-10-09
(Batches 5–9 on branch `piyush-dev`):

- Batch 5: Reference APIs (5 ops — GET reference/tenants, target-fields, source-schemas,
  import-types, source-formats)
- Batch 6: Read-only GET APIs (3 ops — GET list, summary, byid)
- Batch 7: Mutations (3 ops — POST, PATCH, DELETE)
- Batch 8: Lifecycle (5 ops — save-draft, publish, disable, enable, archive)
- Batch 9: Utility (4 ops — clone, auto-map, run-preview, publish-validation)

Do NOT re-implement ImportDefinitions. Do NOT add duplicate test files.
Do NOT re-add ImportDefinitions to the registry (already present as
AUTOMATED_VERIFIED).

### Other Tenant controllers — COMPLETED (Batches 1–4, 2026-10-09)

Lookups (5 ops), AuditLogs (2 ops), ProvisioningStatus GET (1 op), Root (1 op),
and Contact-Types (1 op) were automated in Batches 3–4.
mark-ready, mark-failed, mark-live were strengthened in Batch 1.
These are no longer assessment-only.

Remaining NOT_AUTOMATED (2 ops — permanently excluded by design):
- `POST /api/tenant-onboarding/requests/{requestNumber}/auto-provision`
  — triggers real GitHub Actions / Terraform / database provisioning
- `POST /api/tenant-onboarding/requests/{requestNumber}/provisioning-status`
  — POST callback endpoint (requires X-Callback-Token + pipeline integration)

These two operations must NOT be automatically implemented or invoked.

## Pre-batch mandatory checks for Tenant

Before selecting any Tenant batch:

1. Read all existing `tests/tenant_service/` test files.
2. Read all existing `test_data/tenant_service/` data files.
3. Inspect the current QA Swagger for Tenant Onboarding.
4. Inspect the relevant backend C# controllers, services, DTOs, validators,
   and developer xUnit tests in `peaklogix-tenant-onboarding-service` (READ ONLY).
5. Inspect the canonical registry for current Tenant operation states.
6. Inspect `api-coverage/catalog/tenant-apis.json` — see corruption handling below.
7. Inspect `api-coverage/catalog/tenant-enriched.md` for known contract findings.

Backend repositories remain strictly READ ONLY.

## CD-002 / XFAIL / XPASS investigation

Before treating any XFAIL as a permanent blocker or any XPASS as verified:

1. Read the actual test implementation and fixture data.
2. Identify the GUID source used in GUID-scoped routes.
3. Check current QA behavior by reviewing the latest execution evidence.
4. Do not blindly retain old BLOCKED/PARTIAL classifications without re-evaluation.
5. Do not blindly promote XPASS operations to AUTOMATED_VERIFIED without
   confirming all required contract scenarios pass.

XFAIL is a pytest test result. It is NOT automatically the same as
operation-level BLOCKED.

XPASS is a pytest test result. It is NOT automatically AUTOMATED_VERIFIED.

Possible outcomes after CD-002 reconciliation:

```text
AUTOMATED_VERIFIED  — all required contract scenarios pass
PARTIAL             — some required scenarios pass, some remain blocked by defect
BLOCKED             — required happy-path cannot currently be verified
```

Choose only based on operation-level evidence. Provide an evidence-based
`partial_reason` or `blocked_reason`.

## ID semantics — MANDATORY

The Tenant create response top-level `"id"` field is the REQUEST NUMBER
(e.g. `"REQ-2026-..."`), NOT the persisted tenant GUID.

Do NOT use `data.get("id")` as both:

- request_number
- tenant GUID

If a GUID is required for GUID-scoped routes (`/api/tenants/{id}`), obtain
the authoritative persisted GUID from a safe GET/search/list response or
another verified contract-supported source.

Review all existing fixtures for this issue before implementing new tests.

## tenant-apis.json corruption handling — MANDATORY

Before reading or using `api-coverage/catalog/tenant-apis.json`:

1. Check for committed Git conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`).
2. If conflict markers are present:
   a. Preserve the current file as `tenant-apis.json.conflict-backup`
      before any repair.
   b. Reconcile against the current QA Swagger and canonical registry.
   c. Do NOT blindly restore any historical 26-entry catalog as the
      complete 58-operation inventory.
   d. Repair produces a valid JSON file representing all 58 Swagger
      operations as confirmed by current Swagger harvest.
3. If the file is valid JSON, validate it represents the current 58-operation
   Swagger inventory before trusting it as a baseline.

## Provisioning and destructive-operation safety — MANDATORY

Do NOT automatically execute or invoke:

- `POST /api/tenants/{requestNumber}/provision` (triggers real GitHub Actions /
  Terraform / database / user provisioning)
- Any other operation that triggers external infrastructure provisioning

If safe happy-path execution requires external infrastructure authorization that
has not been explicitly granted, classify as BLOCKED with a precise reason.

Do NOT invoke destructive or external provisioning merely to obtain coverage.

Do NOT fabricate customer credentials or provision infrastructure for testing.

## Lifecycle state machine — current known evidence

```text
MarkReady:  POST /api/tenants/{requestNumber}/mark-ready
  -> Does NOT require Provisioning state as a prerequisite.
  -> Draft -> Ready transition returns 200 (validated in QA).

MarkFailed: POST /api/tenants/{requestNumber}/mark-failed
  -> Does NOT require Provisioning state as a prerequisite.
  -> Draft -> Failed transition returns 200 (validated in QA).

MarkLive:   POST /api/tenants/{requestNumber}/mark-live
  -> Requires Ready state.
  -> Because MarkReady can now transition Draft -> Ready directly,
     the old claim that MarkLive is transitively blocked by Provisioning
     may be stale. Reconcile individually against current evidence.

VerifyUrl, VerifyCustomerLogin, Retry:
  -> Reconcile individually. Do not automatically preserve old blocker
     classifications without re-evaluating current QA + backend evidence.
```

## Non-Tenant registry operations — MANDATORY PRESERVATION

All existing non-Tenant registry operations must remain semantically unchanged.

Do NOT modify, delete, rename, reorder semantically, or reclassify existing
non-Tenant operations unless there is explicit new evidence specifically
requiring it.

Verify non-Tenant operation count = 303 after any registry edit.

## Tenant batch limit

Default batch limit applies: **5 Swagger operations maximum** unless explicitly
overridden by the user.

---

# 28. Hard gates — V4.2

```text
G1  Swagger/OpenAPI is the primary API inventory and contract source.

G2  Generated file existence is not automation coverage.

G3  Mature existing automation has priority over generic generation.

G4  Reconcile before creating new automation.

G5  Route change is not automatically a new API.

G6  Missing historical route is not automatically a deletion candidate.

G7  Never automatically delete mature tests without confirmed evidence
    and human approval.

G8  Swagger examples are not automatically valid runtime data.

G9  Do not invent placeholder business data.

G10 Exact status assertions are required; do not use broad status sets
    merely to hide uncertainty.

G11 Meaningful schema/contract validation is required.

G12 Mutation tests may affect only automation-owned data or safely
    restored state.

G13 Batch limits count Swagger operations, not test files.

G14 Successful execution plus completeness evidence is required before
    AUTOMATED_VERIFIED.

G15 Stop rather than guess: use BLOCKED, PARTIAL or HUMAN_REVIEW.

G16 Reuse/extend appropriate test_data before creating new test_data.

G17 Test files must not unnecessarily duplicate endpoint/status/payload
    constants belonging in test_data.

G18 Parameter/body completeness must be evaluated before
    AUTOMATED_VERIFIED.

G19 Passing tests alone do not equal complete automation.

G20 Do not run repository-wide pytest/collection for a small continuation
    batch unless explicitly requested.

G21 Reuse fresh artifacts; do not rerun discovery without a freshness
    reason.

G22 Default continuation batch maximum is 5 Swagger operations unless
    explicitly changed.

G23 Unresolved route migration requires reconciliation, but historical
    migration must not permanently block a service.

G24 Coverage is operation-based and deduplicated.

G25 Final accounting states must sum exactly to current canonical Swagger
    operations.

G26 IAM remains out of scope unless explicitly enabled with a real Swagger
    source.

G27 Auth remains framework support unless explicitly selected for Auth API
    automation.

G28 Only ACTIVE_SERVICE may be selected/modified/executed in a normal
    continuation batch unless broader scope is explicitly approved.

G29 Do not hardcode dated coverage baselines into this master playbook.

G30 Stop after the approved batch and wait for human review.

G31 Seven canonical services are supported:
    Settings, Order, Inventory, BulkPro, Event, Employee and Tenant Onboarding.
    The Tenant Onboarding pytest folder is tests/tenant_service/ and must not be renamed.

G32 api-coverage/current/operation-registry.json is the authoritative
    reconciled operation inventory consumed by coverage reporting.

G33 Coverage denominator is unique canonical Swagger operations, never
    pytest test-function count.

G34 Multiple pytest scenarios for one canonical operation cannot increase
    API coverage above one operation.

G35 Event and Employee remain independent coverage services even when
    sharing the Core Service host.

G36 BulkPro API routing must use its configured API/Settings Service host;
    frontend URLs are not API base URLs.

G37 Secrets, credentials and tokens must come from secure environment
    configuration and must never be committed or exposed.

G38 Environment/network/infrastructure failures must remain distinct from
    API contract failures.

G39 Azure access-layer 403 responses must not be converted into expected
    application authorization behavior.

G40 Confirmed backend 5xx defects must not be hidden by broadening expected
    status assertions.

G41 Bulk/destructive APIs may operate only on automation-owned isolated
    data/namespaces.

G42 Persisted resource identifiers must be derived from the authoritative
    API lifecycle rather than blindly assumed from create responses.

G43 Empty successful collections are valid when allowed by contract.

G44 Response assertions must not invent undocumented response fields.

G45 PASS, FAIL, SKIP, XFAIL, XPASS and ERROR must remain distinct execution
    outcomes.

G46 Pipeline parameters, repository/organization secrets, runner
    configuration, network access and infrastructure are DevOps-owned
    unless explicitly authorized.

G47 Automation may diagnose and provide CI/infrastructure evidence but must
    not alter DevOps-owned configuration without coordination.

G48 Self-hosted runner selection must not be used as an automation-code
    workaround for unresolved network restrictions.

G49 Legacy configuration aliases may remain for compatibility, but new
    automation must use current canonical configuration.

G50 Registry changes require Swagger/reconciliation evidence and must never
    be made solely to increase reported coverage.
```

---

# 29. Required final console summary

```text
API AUTOMATION PLAYBOOK V4.2 FINAL — BATCH COMPLETE

Scope:
  ACTIVE_SERVICE: <actual>
  Batch operation limit: <actual>
  Out-of-scope services touched: NO

Source integrity:
  Swagger current: YES/NO
  Canonical registry valid: YES/NO
  Registry duplicate operations: <actual>
  Registry refresh required: YES/NO + reason

Cost control:
  Full Swagger refresh performed: YES/NO + reason
  Full repository rescan performed: YES/NO + reason
  Full pytest suite executed: NO unless explicitly requested
  Live probes performed: <count + reason>
  Targeted files executed: <actual>

Baseline BEFORE:
  CURRENT_SWAGGER_OPERATIONS: <actual>
  AUTOMATED_VERIFIED: <actual>
  PARTIAL: <actual>
  BLOCKED: <actual>
  NOT_AUTOMATED: <actual>
  PENDING_WORK: <actual>
  COVERAGE %: <actual>

Batch:
  METHOD | CANONICAL_PATH | Previous State | Classification | Final State

Test architecture:
  Existing tests reused: <actual>
  Existing tests strengthened: <actual>
  New tests created: <actual>
  Existing test_data reused: <actual>
  Existing test_data extended: <actual>
  New test_data created: <actual>
  Duplicate automation prevented: <actual>

Execution:
  Passed: <actual>
  Failed: <actual>
  Skipped: <actual>
  XFailed: <actual>
  XPassed: <actual>
  Errors: <actual>

Failure classification:
  Automation defects: <actual>
  Test-data defects: <actual>
  API/backend defects: <actual>
  Contract mismatches: <actual>
  Authentication/configuration: <actual>
  Environment/infrastructure: <actual>

Baseline AFTER:
  CURRENT_SWAGGER_OPERATIONS: <actual>
  AUTOMATED_VERIFIED: <actual>
  PARTIAL: <actual>
  BLOCKED: <actual>
  NOT_AUTOMATED: <actual>
  PENDING_WORK: <actual>
  COVERAGE %: <actual>

Accounting:
  AUTOMATED_VERIFIED + PARTIAL + BLOCKED + NOT_AUTOMATED
  = CURRENT_SWAGGER_OPERATIONS: YES/NO

Safety:
  No mature existing test automatically deleted.
  No shared/pre-existing data deleted.
  No unsafe bulk destructive operation executed.
  No duplicate API automation introduced.
  No secrets exposed.
  No infrastructure failure hidden as API behavior.
  No unauthorized DevOps-owned configuration changed.
  No unnecessary full-suite execution performed.

STOP — waiting for human review before another batch.
```

---

# 30. Definition of Done

A V4.2 continuation run is valid only if:

- ACTIVE_SERVICE is explicit
- ACTIVE_SERVICE is one of the seven canonical services
- current Swagger is the primary contract source
- canonical registry integrity is preserved
- existing tests/test_data are checked before creating files
- route migration/duplicate reconciliation is respected
- no mature test is automatically deleted
- no placeholder business data is invented
- required params/request fields are covered
- response contract assertions are meaningful
- exact expected statuses are used
- backend defects are not hidden by weakened assertions
- infrastructure failures are not treated as application contract behavior
- mutations use automation-owned data or safely restored state
- destructive/bulk-delete operations are isolated or blocked
- persistence is verified where applicable
- cleanup is safe and verified
- targeted execution is used for continuation batches
- PASS/FAIL/SKIP/XFAIL/XPASS/ERROR remain distinct
- pytest test count is never used as API coverage count
- each Swagger method + canonical path is accounted independently
- final accounting equals current canonical operation inventory
- only AUTOMATED_VERIFIED contributes to coverage percentage
- secrets remain outside source control
- DevOps ownership boundaries are respected
- no dated baseline is treated as permanent
- the agent stops after the approved batch

If any hard gate is violated, mark the run INVALID and report the violation rather than declaring automation complete.

---

# 31. Framework-specific follow-up items

These are framework maintenance observations, not exceptions to the rules above:

1. Execution reporting should be reviewed so setup/teardown ERROR cannot be represented as SKIP.
2. Legacy BulkPro-specific authentication/environment aliases should be retained only while required for compatibility; new automation should use canonical common configuration.
3. CI-required variables should be documented by automation, while repository secrets, runner configuration and pipeline/infrastructure changes remain DevOps-owned.
4. Infrastructure-level 403 failures from CI runners must be resolved through the responsible DevOps/infrastructure path rather than by modifying API assertions.
5. Destructive endpoints using broad selectors must be reviewed for automation-owned isolation before inclusion in smoke/regression execution.

These maintenance items must not be used to inflate coverage or weaken existing contract tests.

---

# 32. V4.2 final principle

The framework must optimize for:

```text
Swagger correctness
+ canonical operation accuracy
+ mature automation preservation
+ safe dynamic test data
+ exact contract assertions
+ deterministic cleanup
+ operation-based coverage
+ truthful execution reporting
+ infrastructure-aware failure classification
+ clear DevOps ownership boundaries
```

over raw test count or a superficially green regression run.
