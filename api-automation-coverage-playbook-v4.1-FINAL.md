# API Automation Coverage Playbook — Version 4.1 FINAL

## Settings / Order / Inventory / BulkPro

Agentic, re-runnable playbook for driving high-quality API automation
coverage from live Swagger definitions while preserving and
strengthening existing mature automation.

Version 4.1 keeps all Version 4 safety/reconciliation rules and adds:

- COST-FIRST execution: do not repeat expensive scans, Swagger calls,
  probes, or full-suite runs when current artifacts are still valid
- Mandatory test-data separation/reuse before generating or
  strengthening test cases
- Swagger parameter/request/response coverage audit before
  AUTOMATED_VERIFIED
- Focused implementation batches instead of repository-wide regeneration
- Incremental pending-vs-automated calculation after each approved batch
- Existing test/test-data reuse before creating any new file
- Explicit Order Manager protection: reconcile changed routes before
  generating new Order tests
- No automatic deletion of existing mature tests
- Exact-status, contract-driven, CRUD-verified assertions
- Targeted collection/execution only for files changed in the current
  batch

Every phase must be re-runnable and idempotent. A second run against
unchanged Swagger and unchanged repository code must produce no
functional test changes.


This is the reusable MASTER playbook. Do not hardcode dated run state,
temporary API selections, or one-off file names into this file. Run-specific
scope and baseline values must come from the user's short execution prompt or
the latest accepted coverage artifact.

## Master execution model

The playbook supports one ACTIVE_SERVICE at a time:

```text
inventory
settings
bulkpro
order
```

Rules:
- Only ACTIVE_SERVICE is eligible for selection, implementation, execution, and
  coverage updates during a continuation batch.
- Other services must not be modified, executed, rescanned, or included in the
  current batch report unless explicitly requested.
- Order remains blocked for automatic generation until route-migration
  reconciliation is explicitly completed and approved.
- IAM is OUT OF SCOPE unless a future user request explicitly adds an IAM
  Swagger source and enables IAM automation.
- Auth is framework support only for token generation/authentication. Existing
  Auth tests may remain, but Auth must not be added to the ACTIVE_SERVICE
  automation denominator/backlog unless explicitly requested.
- Only APIs present in the configured/current Swagger source for ACTIVE_SERVICE
  are eligible for delivered/pending/coverage calculations.

------------------------------------------------------------------------

# 0. Configuration

Run-time values are supplied by the user's short execution prompt:

```yaml
runtime:
  ACTIVE_SERVICE: <inventory|settings|bulkpro|order>
  BATCH_OPERATION_LIMIT: 5
  USE_LATEST_ACCEPTED_BASELINE: true
```

Do not permanently store today's coverage counts in this master file.


``` yaml
services:
  settings:
    base_url:    https://pickpro-settings-service-dev.azurewebsites.net
    swagger_ui:  https://pickpro-settings-service-dev.azurewebsites.net/swagger/index.html
    swagger_doc: https://pickpro-settings-service-dev.azurewebsites.net/swagger/v1/swagger.json
  order:
    base_url:    https://pickpro-order-service-dev.azurewebsites.net
    swagger_ui:  https://pickpro-order-service-dev.azurewebsites.net/swagger/index.html
    swagger_doc: https://pickpro-order-service-dev.azurewebsites.net/swagger/v1/swagger.json
  inventory:
    base_url:    https://pickpro-inventory-service-dev.azurewebsites.net
    swagger_ui:  https://pickpro-inventory-service-dev.azurewebsites.net/swagger/index.html
    swagger_doc: https://pickpro-inventory-service-dev.azurewebsites.net/swagger/v1/swagger.json

# BulkPro APIs are exposed through Settings Service Swagger.
# Build BulkPro catalog by filtering the Settings Swagger using the relevant controller/tag.

paths:
  AUTOMATION_REPO: C:\Users\P7113715\Desktop\pickpro-2.0-api-automation-framework
  TEST_ROOTS:
    - tests/settings_service
    - tests/order_service
    - tests/inventory_service
    - tests/bulkpro_service
    - tests/auth
  TEST_DATA_ROOTS:
    - test_data/settings_service
    - test_data/order_service
    - test_data/inventory_service
    - test_data/bulkpro_service
    - test_data/auth
    - test_data/common
  ARTIFACTS: ./api-coverage

artifacts:
  catalog:          ./api-coverage/catalog/<service>-apis.md
  snapshot:         ./api-coverage/catalog/<service>-apis.json
  scan:             ./api-coverage/existing-coverage.json
  reconciliation:   ./api-coverage/reconciliation-matrix.md
  matrix:           ./api-coverage/coverage-matrix.md
  diff:             ./api-coverage/diff-<YYYY-MM-DD>.md
  backlog:          ./api-coverage/automation-backlog.md
  report:           ./api-coverage/report-<YYYY-MM-DD>.md
  migration_report: ./api-coverage/route-migrations-<YYYY-MM-DD>.md
  duplicate_report: ./api-coverage/duplicate-review-<YYYY-MM-DD>.md

stack:
  framework: pytest
  http_client: APIClient
  validator: ResponseValidator
  auth: AuthService(config.base_url_frontend_qa).generate_token()
  db: DBClient only where already supported
  perf: response-time threshold must come from config/fixture
```

------------------------------------------------------------------------

# 1. Core principles

# 1A. Cost-first / minimal-execution policy — MANDATORY

ATONIS usage is cost-sensitive. Correctness is required, but unnecessary
analysis, repeated commands, repeated live API calls, repeated full
scans, and broad test execution are forbidden.

## C1 — Reuse valid artifacts before recomputing

At the start of a run, inspect existing V4/V4.1 artifacts and their
source inputs.

If ALL are true:

- current Swagger snapshot/catalog was produced from the same Swagger
  URL and there is no evidence Swagger changed
- repository test/test_data files relevant to the selected batch have
  not changed since the last scan
- reconciliation matrix/backlog already exists
- the user asked to continue automation rather than refresh discovery

then DO NOT automatically rerun Phases 1–3.5.

Use the existing catalog, reconciliation matrix and backlog as the
starting point.

Refresh only the smallest stale input.

## C2 — No repeated live probing for information already available

Do not call an endpoint merely to rediscover:

- Swagger-documented params
- request schema
- response schema
- status codes
- auth requirements already proven by existing automation
- data already available from a prerequisite API response in the same
  test flow

Live probing is allowed only when Swagger is missing/ambiguous or a
runtime value is required and cannot be safely derived from existing
framework data.

## C3 — No full-suite execution during generation

Do not run:

``` text
pytest
pytest tests/
pytest --collect-only
```

for the whole repository merely to validate a small batch.

For a batch, collect and execute ONLY:

- newly created test files
- strengthened test files
- mature files whose endpoint/path was changed
- directly dependent setup/verification files only if required

## C4 — No repeated failing command variants

If a shell command fails because of shell syntax/tooling, fix the
invocation once and continue. Do not repeatedly retry equivalent
commands.

Prefer Python-based deterministic tooling when PowerShell aliases/shell
integration make curl or shell pipelines unreliable.

## C5 — No speculative implementation

Do not spend tokens generating large placeholder suites that will later
be rewritten.

If required contract/test data is unavailable:

``` text
BLOCKED_CONTRACT
BLOCKED_TEST_DATA
HUMAN_REVIEW
```

and move to another eligible API in the approved batch.

## C6 — One analysis pass, one implementation pass, one targeted verification pass

For each selected endpoint:

1.  inspect Swagger + existing repository evidence
2.  decide reuse/strengthen/create
3.  implement test_data + test case
4.  run targeted test
5.  fix genuine automation defects only
6.  rerun that targeted file only if a fix was made

Avoid repeated exploratory cycles after the contract is known.

## C7 — User approval boundary

This V4.1 run may continue only with the next approved small batch. It
must not automatically consume the entire backlog.

Default V4.1 batch: 5 API operations maximum. Hard maximum without
explicit user instruction: 5.

Order Manager operations are excluded from automatic generation until
the Order route-migration reconciliation described later in this
playbook is completed.

------------------------------------------------------------------------

## P1 — Existing mature automation has priority

Existing manually implemented and previously validated tests are the
trusted baseline.

Never replace a mature test with a generic generated test merely
because:

- Swagger path changed
- filename does not match a naming convention
- generated file looks newer
- endpoint marker differs
- route has a new controller/prefix

Preserve mature payload builders, dynamic data, fixtures, setup, CRUD
verification, negative scenarios, auth checks, schema assertions,
cleanup, helpers, and naming conventions.

## P2 — Filename is never proof of coverage or duplication

Resolve the actual API operation by reading APIClient method, endpoint
constant/string, test_data imports, path/query params, request payload,
response assertions, Swagger method/path, operationId, tag/controller,
request schema and response schema.

## P3 — Generated file does not mean automated

A file may exist but still be GENERATED, PARTIAL, or BLOCKED. Only
verified meaningful coverage can be AUTOMATED.

## P4 — No guessed API behavior

Never guess payload fields, required fields, expected statuses, response
fields/types, IDs, enums, business data, or CRUD dependencies.

## P5 — Quality over quantity

Generate the smallest meaningful endpoint-specific suite that proves the
API contract and business behavior.

------------------------------------------------------------------------

# 2. Canonical endpoint identity

Version 4 uses two identities.

## 2.1 CANONICAL_KEY

``` text
CANONICAL_KEY = <canonical_service>|<HTTP_METHOD>|<canonical_path>
```

Canonical automation service remains one of:

```text
settings
order
inventory
bulkpro
```

Auth is framework-support metadata only unless explicitly enabled for Auth API
automation. IAM is not a canonical automation service unless the user explicitly
adds an IAM Swagger source.

Canonical path normalization:

1.  lowercase for matching only
2.  strip query string
3.  remove trailing slash except root
4.  normalize duplicate slashes
5.  normalize path parameter names by position, e.g. `{orderId}` /
    `{id}` / `{param}` -\> `{p1}`, `{p2}`
6.  resolve known repository base-path aliases/proxies
7.  preserve resource structure
8.  never merge list and detail routes

`GET /api/workstations` and `GET /api/workstations/{id}` must remain
different.

## 2.2 OPERATION_FINGERPRINT

Used only for migration/duplicate reconciliation.

Fingerprint evidence:

- HTTP method
- Swagger operationId
- tag/controller
- business resource/purpose
- request schema `$ref`
- required/optional fields
- path/query params
- response schema `$ref`
- documented success status
- existing CRUD behavior

Fingerprint does not replace CANONICAL_KEY.

------------------------------------------------------------------------

# 3. Phase order

``` text
Phase 1   Harvest Swagger
Phase 2   Scan existing test + test_data
Phase 3   Initial canonical diff
Phase 3.5 Reconciliation / route migration / duplicate detection
Phase 3.6 Human review gate for ambiguous mappings
Phase 4   Automate or strengthen in small batches
Phase 5   Execute + verify
Phase 6   Report
```

Never skip Phase 3.5.

------------------------------------------------------------------------

# 4. Phase 1 — Harvest full Swagger contract

For every operation extract:

- service, method, path, CANONICAL_KEY
- operationId, controller/tag, summary, deprecated
- all path/query params with type, format, required, nullable, enum,
  constraints
- full request body schema including nested objects/arrays, `$ref`,
  required flags, nullable, enums, min/max, length, patterns
- Swagger example payload separately from required metadata
- every documented response status, schema, nested fields, types,
  nullable, headers, examples
- auth scheme/scopes/roles
- proven verification/cleanup candidate endpoints for mutations where
  available

Important: Swagger Example Value is not the same as required request
fields.

Write per-service markdown + JSON catalogs and assert catalog counts
equal Swagger operation counts assigned to each canonical service.

------------------------------------------------------------------------

# 5. Phase 2 — Scan existing automation directly

Coverage source is restricted to TEST_ROOTS and TEST_DATA_ROOTS.
Generated reports are not source of truth.

For every test file resolve:

- imported test_data
- actual APIClient method
- actual endpoint
- query/path params
- body
- response assertions
- helpers
- setup/teardown
- verification calls
- auth cases
- performance checks
- markers

For every test_data file resolve:

- endpoints
- payload builders
- query/path builders
- status constants
- expected field/type data
- dynamic generators
- cleanup helpers
- IDs/constants

Do not trust markers as proof. Coverage must be inferred from executable
requests and assertions.

------------------------------------------------------------------------

# 6. Coverage codes

## H — Happy path

Requires expected 2xx, valid body where documented, and at least one
meaningful response assertion. Status-only is not H.

## S — Contract/schema

Requires Swagger/observed-contract checks for required fields, field
types, nested shape, array item shape, documented status, and headers
where applicable. JSON parsing alone is not S. Field-existence-only is
partial S when types are available.

## V — Validation

Only documented/applicable validation cases such as missing required
field, invalid enum/type/format/constraint.

## A — Authentication/authorization

Separate missing token, invalid token, wrong role where known. Do not
accept `[401,403]` by default.

## N — Not found

Meaningful missing identifier/path where supported.

## C — Conflict/state violation

Duplicate create or documented 409/422 behavior where supported.

## B — Boundary/filter/pagination

Paging, sorting, filters, booleans, empty sets, min/max constraints.

## X — Cleanup verified

Created/mutated resource cleaned/restored and final state verified.

------------------------------------------------------------------------

# 7. Coverage state model

## GENERATED

File exists but is template/TODO/high-level or has not met/executed
quality gates. Does not count as automated.

## PARTIAL

Meaningful coverage exists but required quality bar is incomplete.

## AUTOMATED_VERIFIED

Requires H + S + at least one applicable negative, plus mutation
verification/cleanup where applicable, and successful execution
evidence.

## BLOCKED

Cannot complete due to unavailable
dependency/data/auth/environment/unclear contract/API defect. Record
exact reason.

## NOT_AUTOMATED

No meaningful implementation yet.

------------------------------------------------------------------------

# 8. Phase 3 — Initial canonical diff

Compare current Swagger catalog to direct source scan using
CANONICAL_KEY.

Initial categories:

``` text
EXACT_MATCH
UNMATCHED_SWAGGER
UNMATCHED_EXISTING
PARTIAL_MATCH
```

Do not classify UNMATCHED_EXISTING as deletion.

------------------------------------------------------------------------

# 9. Phase 3.5 — Mandatory existing-automation reconciliation

For every unmatched or generated candidate perform reconciliation.

## 9.1 EXACT_EXISTING

Method + canonical route matches. Evaluate coverage only.

## 9.2 ROUTE_CHANGED_EXISTING

If route differs, compare OPERATION_FINGERPRINT. Strong evidence should
include same method, same business operation, compatible request
schema/required fields/params, compatible response contract and CRUD
behavior, and no better competing match.

Action:

- keep mature test + test_data
- update endpoint constant/path first
- modify params/body only if Swagger proves contract change
- preserve mature assertions/CRUD/cleanup
- execute mature test
- do not generate second file

## 9.3 ROUTE_AND_CONTRACT_CHANGED

Update mature automation using only documented contract differences. Do
not replace with generic generated test.

## 9.4 GENERATED_DUPLICATE

Before removing generated duplicate:

1.  verify mature mapping
2.  update route if needed
3.  execute mature test
4.  inspect generated file for unique valid scenario
5.  migrate useful scenario to mature style if needed
6.  only then remove generated duplicate

## 9.5 GENUINE_NEW_API

No equivalent existing automation. Eligible for Phase 4.

## 9.6 NEEDS_HUMAN_REVIEW

Ambiguous mapping. No create/delete/modify until reviewed.

------------------------------------------------------------------------

# 10. Deletion model

Use:

``` text
UNMATCHED_EXISTING
ROUTE_CHANGED_EXISTING
SERVICE_MOVED
SWAGGER_TEMPORARILY_MISSING
DEPRECATION_CANDIDATE
CONFIRMED_OBSOLETE
```

CONFIRMED_OBSOLETE requires:

- absence in two consecutive valid Swagger harvests and no migrated
  equivalent, OR confirmed controller/route removal
- AND human confirmation

Never automatically delete a mature test because its previous route is
absent from current Swagger.

------------------------------------------------------------------------

# 11. Duplicate-prevention gate

Before creating any new `test_*.py`, prove:

1.  Swagger operation exists
2.  no EXACT_EXISTING mature test
3.  no ROUTE_CHANGED_EXISTING mature test
4.  no equivalent business operation under another filename
5.  no generated duplicate already exists
6.  status is GENUINE_NEW_API or confirmed PARTIAL needing strengthening

If any check fails: DO NOT CREATE A NEW TEST FILE.

------------------------------------------------------------------------

# 12. Phase 4 backlog and batch control

Backlog statuses:

``` text
[ ] NOT_STARTED
[~] IN_PROGRESS
[g] GENERATED
[p] PARTIAL
[x] AUTOMATED_VERIFIED
[!] BLOCKED
[?] HUMAN_REVIEW
[m] ROUTE_MIGRATION
[d] GENERATED_DUPLICATE
```

Continuation batch counting is operation-based.

One Swagger operation = one unique:

```text
HTTP_METHOD + CANONICAL_PATH
```

POST and DELETE on the same path are TWO operations even when implemented in
one CRUD file.

Default continuation batch limit: 5 Swagger operations.

BATCH_OPERATION_LIMIT may be explicitly overridden by the
service-specific execution runner or user's execution prompt.

The runtime-approved BATCH_OPERATION_LIMIT is authoritative
for the current batch.

Never exceed the runtime-approved limit.

Do not bulk-generate hundreds of files.

------------------------------------------------------------------------

# 13. Naming

Follow nearby mature repository naming style.

Prefer:

``` text
test_create_order_api.py
test_admin_inventory_get_api.py
test_update_order_api.py
```

Do not mechanically encode the full Swagger route unless repository
convention already does that.

Filename uniqueness is never evidence of API uniqueness.

------------------------------------------------------------------------

# 14. Test-data architecture and generation standard — MANDATORY

Every selected API must undergo a TEST_DATA_REUSE_GATE before test
implementation.

## 14.1 TEST_DATA_REUSE_GATE

Search the relevant `test_data/<service>/` module(s) first.

Classify:

``` text
REUSE_EXISTING_TEST_DATA
EXTEND_EXISTING_TEST_DATA
CREATE_NEW_TEST_DATA
NO_TEST_DATA_NEEDED
```

`NO_TEST_DATA_NEEDED` is allowed only for a truly parameterless/bodyless
API where there is no endpoint/status/contract data worth centralizing.
It must be justified in the report.

Do not create a second test-data class simply because a new test file is
created.

Prefer a shared domain/module class where related APIs belong together,
for example:

``` text
InventoryCommonLookupsTestData
InventoryMasterAdminTestData
OrderManagerTestData
```

Create a new test-data file only when no suitable domain/module class
exists.

## 14.2 What belongs in test_data

Move/reuse applicable items outside the test case:

- endpoint constants
- HTTP status constants actually used
- request payload builders
- query parameter builders
- path parameter builders
- valid/invalid payload variants
- missing-required-field builders
- enum/boundary values proven by Swagger
- dynamic unique-name/number generators
- expected response envelope fields
- expected response item fields/types
- documented/observed exact business messages where stable
- safe cleanup/delete parameter builders
- prerequisite-data helpers where repository convention supports them

Test files should primarily contain:

- fixtures/client setup
- orchestration
- API calls
- scenario assertions
- CRUD lifecycle
- cleanup orchestration

Do NOT keep duplicated endpoint/status/payload dictionaries in a test
file when they belong in test_data.

## 14.3 Allowed data sources in priority order

1.  current Swagger contract
2.  mature existing test_data
3.  existing fixture/helper
4.  dynamic list/search/get API
5.  resource created in the same automation flow
6.  verified environment/config value
7.  DBClient where already supported
8.  explicit user-provided value
9.  observed real API response when Swagger is incomplete

Forbidden unexplained placeholders:

``` text
ITEM001
TEST123
random foreign-key UUID
"string"
Swagger example GUID used as live data
```

Swagger examples are examples, not automatically valid runtime values.

## 14.4 Payload completeness gate

For POST/PUT/PATCH:

- resolve the Swagger request schema fully, including `$ref`
- identify required vs optional fields
- identify nested objects/arrays
- identify enums/formats/constraints
- compare with any mature payload builder
- reuse the mature builder when compatible
- update only fields proven changed by Swagger

Do not create a one-field placeholder payload for a documented
multi-field contract.

If a valid runtime value for a required field cannot be derived safely:

``` text
BLOCKED_TEST_DATA
```

Do not fabricate it.

## 14.5 Parameter coverage gate

For every path/query parameter record:

``` text
name
location: path|query
required
type/format
enum/constraint
scenario coverage
source of runtime value
```

Required parameters must have valid coverage. Optional parameters must
be evaluated for meaningful behavior.

For a multi-parameter GET, testing only one parameter does NOT
automatically mean full parameter coverage.

## 14.6 Test-data Definition of Done

A new/strengthened API cannot become AUTOMATED_VERIFIED unless:

- appropriate existing test_data was reused/extended OR justified new
  test_data was created
- no duplicated constants/builders were unnecessarily introduced
- no unexplained placeholders remain
- required params/body fields are covered with valid data
- cleanup data is automation-owned for mutations

------------------------------------------------------------------------

# 15. GET generation rules

Do not generate a fixed number of tests.

### Parameterless lookup GET

Typical:

- H: exact success + meaningful body assertion
- S: full documented contract/type validation
- A: exact auth behavior if required
- performance if framework requires

Do not invent 400/404 cases without meaningful invalid input.

### GET with query params

Generate applicable cases for:

- omitted optional params
- valid values
- dynamic real identifiers
- filters
- true/false booleans
- paging/sorting
- documented invalid/boundary values

Do not use permissive assertions such as:

``` python
assert response.status_code in {200, 400, 404}
```

just to tolerate unknown behavior.

### Response contract

Where Swagger supports it validate required fields, field types, nested
shape, array item types, nullable rules, and body status fields.

------------------------------------------------------------------------

# 16. POST generation rules

Flow:

``` text
Acquire valid prerequisites
-> build Swagger-valid payload
-> POST
-> assert exact documented success
-> validate response contract
-> capture id/business key
-> GET/search created resource
-> verify persisted values
-> negative/auth/validation cases
-> cleanup automation-owned resource
-> verify cleanup
```

Generate validation cases only when contract supports them.

If duplicate conflict is supported:

``` text
POST valid -> POST duplicate -> exact documented conflict
```

------------------------------------------------------------------------

# 17. PUT generation rules

Flow:

``` text
Create/find safe automation-owned resource
-> GET baseline
-> PUT update
-> exact status + response contract
-> GET
-> verify persisted change
-> restore original or cleanup owned resource
```

Never mutate shared data without restoration.

------------------------------------------------------------------------

# 18. PATCH generation rules

Flow:

``` text
Create/find owned resource
-> GET baseline
-> PATCH intended field(s)
-> exact success
-> GET
-> verify changed fields
-> verify stable unrelated fields where meaningful
-> restore/cleanup
```

Do not send PUT-style full body unless Swagger says so.

------------------------------------------------------------------------

# 19. DELETE generation rules

Delete only automation-owned data.

Preferred:

``` text
CREATE -> verify exists -> DELETE -> exact status -> GET/search -> verify absent
```

If safe disposable data cannot be obtained:

``` text
BLOCKED: safe deletion data unavailable
```

Never use an arbitrary existing ID.

------------------------------------------------------------------------

# 20. Exact assertion policy

Forbidden weak patterns:

``` python
assert response.status_code in {200, 400, 404}
```

when used only to tolerate unknown behavior.

``` python
assert isinstance(response.json(), (dict, list))
```

as the only contract assertion.

Field existence alone is insufficient if field types/nested contract are
documented.

Each scenario must have one expected behavior and exact assertions
supported by Swagger or observed contract.

If runtime contradicts Swagger, fail or BLOCK and record discrepancy. Do
not weaken the test to pass both outcomes.

------------------------------------------------------------------------

# 21. Authentication policy

Do not automatically accept 401 and 403 interchangeably.

Where known:

``` text
missing token -> 401
invalid token -> 401
valid token but wrong role -> 403
```

If behavior is not documented/observed:

``` text
AUTH_EXPECTATION_UNCONFIRMED
```

------------------------------------------------------------------------

# 22. Mutation cleanup hard gate

For state-changing tests:

1.  register created ID immediately
2.  use `try/finally` or fixture teardown
3.  cleanup in reverse dependency order
4.  tolerate cleanup 404 only when it means already removed
5.  verify final state
6.  never delete data automation does not own

If cleanup safety is unclear:

``` text
BLOCKED_CLEANUP_UNSAFE
```

------------------------------------------------------------------------

# 22A. Automation completeness gate — before execution

Passing tests alone do not prove complete automation.

Before marking a selected operation ready for verification, produce an
internal checklist:

``` text
Operation:
Method/path:
Existing test reused?:
Existing test_data reused/extended?:
Swagger required path params covered?:
Swagger required query params covered?:
Meaningful optional params evaluated?:
Request body required fields covered?:
Nested request structure covered?:
Exact success status asserted?:
Response required fields/types covered?:
Applicable auth behavior covered?:
Applicable validation/boundary covered?:
POST persistence verified?:
PUT/PATCH persisted change verified?:
DELETE absence verified?:
Cleanup verified?:
Placeholders remaining?:
```

Classification:

- all applicable items satisfied -\> READY_TO_VERIFY
- meaningful coverage exists but gaps remain -\> PARTIAL
- contract/data dependency prevents safe implementation -\> BLOCKED
- ambiguous existing/new mapping -\> HUMAN_REVIEW

A test must not be labeled AUTOMATED_VERIFIED merely because all
generated tests pass.

------------------------------------------------------------------------

# 23. Phase 5 — Targeted execute and verify

A generated/strengthened file cannot become AUTOMATED_VERIFIED until
targeted execution succeeds AND the completeness gate is satisfied.

For the current batch only:

1.  collect only changed/created/migrated test files
2.  execute only those targeted files
3.  record collected/passed/failed/skipped/errors/duration
4.  classify each failure: automation defect, test-data issue,
    environment, API defect, contract mismatch
5.  fix only automation/test-data defects
6.  rerun only the affected targeted file after a fix
7.  never weaken assertions to make green
8.  do not run the entire repository unless explicitly requested by the
    user

State transitions:

``` text
NOT_AUTOMATED -> GENERATED
GENERATED -> PARTIAL
GENERATED -> BLOCKED
PARTIAL -> AUTOMATED_VERIFIED
GENERATED -> AUTOMATED_VERIFIED   # only when every applicable completeness gate is satisfied
```

Execution success with incomplete Swagger parameter/body/CRUD coverage
remains PARTIAL.

------------------------------------------------------------------------

# 24. Phase 6 — Incremental coverage calculation and reporting

Coverage is operation-based and scoped to ACTIVE_SERVICE.

The denominator is the CURRENT CANONICAL SWAGGER OPERATION COUNT for
ACTIVE_SERVICE only.

Final accounting states:

```text
AUTOMATED_VERIFIED
PARTIAL
BLOCKED
NOT_AUTOMATED
```

GENERATED and HUMAN_REVIEW are workflow/reconciliation statuses, not final
coverage buckets. Before final reporting, every selected current Swagger
operation must resolve to one of the four final accounting states.

Accounting invariant:

```text
AUTOMATED_VERIFIED
+ PARTIAL
+ BLOCKED
+ NOT_AUTOMATED
= CURRENT_SWAGGER_OPERATIONS
```

Calculate:

```text
PENDING_WORK = PARTIAL + BLOCKED + NOT_AUTOMATED
COVERAGE_PERCENT =
    AUTOMATED_VERIFIED / CURRENT_SWAGGER_OPERATIONS * 100
```

Important:
- count Swagger operations, not filenames
- one CRUD file may cover multiple operations; count each method + canonical
  path independently
- multiple files covering one operation still count as one
- route-migrated mature automation counts only after current Swagger operation
  verification
- obsolete/non-Swagger tests do not increase coverage
- generated file existence never changes automated coverage
- BLOCKED and PARTIAL remain pending work
- a skipped meaningful scenario is not verified coverage
- IAM never appears in denominator/numerator unless explicitly enabled with a
  real IAM Swagger source
- Auth support never increases ACTIVE_SERVICE coverage
- do not carry forward stale/hardcoded totals when canonical state differs

## Incremental baseline rule

At the start of a continuation batch, read the latest ACCEPTED baseline for
ACTIVE_SERVICE.

Record:

```text
CURRENT_SWAGGER_OPERATIONS
AUTOMATED_VERIFIED
PARTIAL
BLOCKED
NOT_AUTOMATED
PENDING_WORK
COVERAGE_PERCENT
```

Do not full-rescan merely to rebuild the baseline when relevant artifacts are
fresh.

For every selected operation record:

```text
HTTP method
canonical path
previous state
selection classification
test file
test_data source
tests executed
passed
failed
skipped
completeness evidence
final state
```

Update only affected rows and recalculate ACTIVE_SERVICE totals.

Report:
- test-data files reused/extended/created
- test files reused/strengthened/created
- duplicate automation prevented
- route migrations affecting ACTIVE_SERVICE
- exact operations moved to AUTOMATED_VERIFIED
- exact operations moved to PARTIAL/BLOCKED
- targeted execution evidence
- blocker reasons

# 25. V4.1 continuation protocol — avoid unnecessary work

When the user says "continue", "run V4.1", or "automate next APIs":

## Step A — Freshness check first

Do NOT immediately fetch Swagger or rescan everything.

Check whether:

- catalog/snapshot exists
- reconciliation matrix exists
- backlog exists
- source repository changes affect those artifacts
- Swagger is known/expected to have changed

If artifacts are current, reuse them.

## Step B — Select next batch

Select only from ACTIVE_SERVICE.

Eligible:
```text
NOT_AUTOMATED / GENUINE_NEW_API
PARTIAL requiring strengthening
```

Exclude unless explicitly requested:
```text
BLOCKED
HUMAN_REVIEW
confirmed existing mature coverage
generated duplicates
out-of-scope services
IAM
Auth support APIs
Order while route reconciliation is not approved
```

Batch limit is based on Swagger operations, not files:

```text
1 operation = HTTP_METHOD + CANONICAL_PATH
```

Select at most BATCH_OPERATION_LIMIT operations (default 5).

Prefer a mixed validation batch when available:

- one GET with multiple query/path parameters
- one POST
- one PUT or PATCH
- one DELETE/lifecycle operation
- one additional high-priority genuine-new operation

A POST+DELETE lifecycle may be implemented in one coherent test file, but POST
and DELETE consume two operation slots when both exist in Swagger.

Method diversity is a preference, not a quota. Safe, meaningful, high-quality
automation has priority over forcing a method mix.

## Step C — Inspect before write

For each selected operation:

1.  inspect Swagger operation contract
2.  search existing tests for same/equivalent business operation
3.  search relevant test_data
4.  decide REUSE / EXTEND / CREATE
5.  produce the completeness plan
6.  only then edit/create files

## Step D — Implement

Focus on production-quality test_data and test cases. Do not generate
templates/TODO-only files.

## Step E — Targeted verification

Run only current batch files.

## Step F — Incremental accounting

Update reconciliation/backlog/matrix/report and pending-vs-automated
totals.

## Step G — STOP

Stop after the approved batch and report results. Do not automatically
start another batch.

------------------------------------------------------------------------

# 26. Hard gates

G1 Direct source scan only when a fresh scan is actually required.  
G2 Generated file is not automation coverage.  
G3 Mature existing automation wins.  
G4 Reconcile before create.  
G5 Route change is not automatically a new API.  
G6 Missing old route is not automatically deletion.  
G7 No mature-test deletion without confirmed obsolete evidence + human confirmation.  
G8 Swagger example is not required schema.  
G9 No placeholder business data.  
G10 Exact status assertions; no broad status sets to hide uncertainty.  
G11 Meaningful schema validation; JSON parse alone is not S.  
G12 Safe CRUD ownership only.  
G13 Batch limit is based on Swagger operations (`METHOD + CANONICAL_PATH`), not files.  
G14 Successful targeted execution evidence is required before AUTOMATED_VERIFIED.  
G15 Stop rather than guess: use BLOCKED, PARTIAL, or HUMAN_REVIEW.  
G16 Reuse/extend appropriate test_data before creating new test_data.  
G17 Test files must not unnecessarily own endpoint/status/payload/contract constants that belong in test_data.  
G18 Parameter/body completeness must be evaluated before AUTOMATED_VERIFIED.  
G19 Passing tests alone do not equal complete automation.  
G20 No repository-wide pytest/collection for a small continuation batch unless explicitly requested.  
G21 Reuse fresh coverage artifacts; do not rerun discovery phases without a freshness reason.  
G22 Default continuation batch maximum = 5 Swagger operations unless explicitly changed.  
G23 Order automatic generation remains blocked until route-migration reconciliation is approved.  
G24 Coverage is operation-based, deduplicated, and scoped to ACTIVE_SERVICE current Swagger operations.  
G25 Final accounting must satisfy `AUTOMATED_VERIFIED + PARTIAL + BLOCKED + NOT_AUTOMATED = CURRENT_SWAGGER_OPERATIONS`.  
G26 IAM is out of scope unless explicitly enabled with an IAM Swagger source.  
G27 Auth is framework support only unless explicitly selected for Auth API automation.  
G28 Only ACTIVE_SERVICE may be selected/modified/executed in a continuation batch.  
G29 Do not hardcode dated baselines or completed one-off API selections into this master playbook.  
G30 Stop after the current approved batch and wait for human review.

# 27. Generic continuation run

This section must remain future-proof. Do not store dated baselines, one-time
filenames, or previously completed normalization tasks here.

For a continuation request:

1. Read ACTIVE_SERVICE and BATCH_OPERATION_LIMIT from the user's prompt.
2. Read the latest accepted baseline for ACTIVE_SERVICE.
3. Perform freshness check.
4. Reuse current catalog/reconciliation/backlog when valid.
5. Select at most the approved number of Swagger operations.
6. For each selected operation:
   - verify it belongs to ACTIVE_SERVICE
   - verify it exists in current Swagger catalog
   - reconcile against existing tests/test_data
   - classify reuse/strengthen/create
   - implement production-quality test_data + test cases
   - apply completeness gate
7. Run only changed/created ACTIVE_SERVICE test files.
8. Reclassify each selected operation independently.
9. Incrementally update the accepted baseline.
10. Verify accounting invariant.
11. Produce final report.
12. STOP.

Do not spend the operation budget on known BLOCKED operations unless explicitly
asked to revisit them. Do not revisit known PARTIAL operations unless
intentionally selected for strengthening.

# 28. Required final console summary

```text
API AUTOMATION PLAYBOOK V4.1 FINAL — BATCH COMPLETE

Scope:
  ACTIVE_SERVICE: <actual>
  Batch operation limit: <actual>
  Out-of-scope services touched: NO

Cost-control:
  Full Swagger refresh performed: YES/NO + reason
  Full repository rescan performed: YES/NO + reason
  Full pytest suite executed: NO unless explicitly requested
  Live probes performed: <count + reason>
  Targeted files executed: <actual>

Accepted baseline BEFORE:
  CURRENT_SWAGGER_OPERATIONS: <actual>
  AUTOMATED_VERIFIED: <actual>
  PARTIAL: <actual>
  BLOCKED: <actual>
  NOT_AUTOMATED: <actual>
  PENDING_WORK: <actual>
  COVERAGE %: <actual>

Batch operations:
  METHOD | CANONICAL_PATH | Previous State | Classification | Final State

Test architecture:
  Existing test files reused: <actual>
  Existing test files strengthened: <actual>
  New test files created: <actual>
  Existing test_data reused: <actual>
  Existing test_data extended: <actual>
  New test_data files created: <actual>
  Duplicate automation prevented: <actual>

Targeted execution:
  Collected: <actual>
  Passed: <actual>
  Failed: <actual>
  Skipped: <actual>
  Errors: <actual>

Accepted baseline AFTER:
  CURRENT_SWAGGER_OPERATIONS: <actual>
  AUTOMATED_VERIFIED: <actual>
  PARTIAL: <actual>
  BLOCKED: <actual>
  NOT_AUTOMATED: <actual>
  PENDING_WORK: <actual>
  COVERAGE %: <actual>

Accounting check:
  AUTOMATED_VERIFIED + PARTIAL + BLOCKED + NOT_AUTOMATED
  = CURRENT_SWAGGER_OPERATIONS  ✅/❌

Operations moved to AUTOMATED_VERIFIED:
  <exact list>

Operations moved to PARTIAL/BLOCKED:
  <exact list + reason>

Safety:
  No mature existing test deleted automatically.
  No shared data deleted.
  No duplicate API automation introduced.
  No out-of-scope service modified/executed.
  IAM excluded unless explicitly enabled.
  Auth used only as framework support unless explicitly enabled.
  No unnecessary full-suite execution performed.

STOP — waiting for human review before another batch.
```

# 29. Definition of done

A Version 4.1 continuation run is valid only if:

- ACTIVE_SERVICE is explicit
- only ACTIVE_SERVICE current Swagger operations are eligible for the batch
- IAM is excluded unless explicitly enabled with a real Swagger source
- Auth is framework support only unless explicitly selected
- fresh artifacts are reused where valid
- existing tests/test_data are checked before creating new files
- route migration/duplicate reconciliation is respected
- no mature test is automatically deleted
- no placeholder business data is invented
- test_data architecture is reused/extended appropriately
- tests are contract-driven and endpoint-specific
- meaningful parameter/request/response coverage is evaluated
- mutations verify persisted state where applicable
- destructive tests use automation-owned data
- cleanup is safe and verified
- only targeted current-batch files are executed unless broader execution is explicitly requested
- skipped meaningful scenarios are not silently treated as verified
- each Swagger method + canonical path is accounted independently
- batch limit counts Swagger operations, not files
- final states are AUTOMATED_VERIFIED / PARTIAL / BLOCKED / NOT_AUTOMATED
- final accounting states sum exactly to CURRENT_SWAGGER_OPERATIONS
- PENDING_WORK = PARTIAL + BLOCKED + NOT_AUTOMATED
- only AUTOMATED_VERIFIED contributes to coverage %
- no dated baseline or completed one-off task is embedded in the master file
- the agent stops after the approved batch for human review

If any hard gate is violated, mark the run INVALID and report the violation
instead of declaring automation complete.
