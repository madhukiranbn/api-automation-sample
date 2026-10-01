# API Automation Coverage Playbook --- Settings / Order / Inventory / BulkPro / Event / Employee / Tenant --- V4 FINAL

Agentic, **re-runnable** playbook for driving API test automation
coverage from the live Swagger definitions of PickPro microservices,
while leveraging freshly cloned backend developer repositories as
read-only implementation and scenario-intelligence sources.
Swagger/OpenAPI remains the primary source of truth; only AutomationRepo
tests count as API automation coverage.

Run it in Claude Code with filesystem access to the automation repo.
Every phase is idempotent: a second run against an unchanged Swagger
must produce a diff of zero and change no files.

------------------------------------------------------------------------


## V4 Tenant onboarding and canonical registry synchronization

This V4 rule applies to onboarding **Tenant Service from scratch** into the pytest automation framework. Tenant is **not automated merely because it exists in Swagger, backend source, xUnit tests, catalogs, or the operation registry**. Only real pytest tests under the configured automation test roots count as automation coverage.

### Tenant current onboarding baseline (2026-09-10)

- QA API host: `https://pickpro-tenant-onboarding-service-qa.azurewebsites.net`
- Swagger UI: `https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/index.html`
- Swagger JSON: `https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json`
- Freshly harvested QA Swagger currently contains **58 operations across 50 paths**. This is a **provisional onboarding inventory**, not a permanent denominator. Re-harvest on FULL_RECONCILIATION.
- Current tag/controller distribution from that Swagger snapshot: Tenants 26, ImportDefinitions 20, Lookups 6, AuditLogs 2, ProvisioningStatus 2, AutoProvisioning 1, root/API 1.
- Backend reference repo: `./peaklogix-tenant-onboarding-service`
- Controllers: `src/TenantOnboarding.API/Controllers`
- Request/response DTOs: `src/TenantOnboarding.Application/DTOs/Requests` and `src/TenantOnboarding.Application/DTOs/Responses`
- Application services: `src/TenantOnboarding.Application/Services`
- Developer controller tests: `src/TenantOnboarding.Tests/Controllers`
- Developer service/repository tests may be used as additional scenario evidence where directly relevant.
- Controller tests currently exist for AuditLogs, ImportDefinitions, ProvisioningStatus, and Tenants. Absence of controller xUnit tests for another Swagger-confirmed controller does **not** remove or block the Swagger operation by itself.

### Mandatory Tenant source hierarchy

For Tenant, use the same hierarchy as every other service: **QA Swagger first; backend implementation second; developer xUnit tests third; pytest automation as the only coverage authority.** If the cloned backend route differs from the deployed QA Swagger route, record `CONTRACT_DRIFT`/`MISMATCH` and implement the pytest request against the **QA Swagger route**. Never rewrite the Swagger catalog to match an unreleased or stale backend route.

### Tenant catalog artifacts

Create and maintain these artifacts before changing coverage status:

- `api-coverage/catalog/tenant-swagger-raw.json` - exact harvested QA Swagger used for the reconciliation run.
- `api-coverage/catalog/tenant-apis.json` - machine-readable canonical Tenant Swagger snapshot.
- `api-coverage/catalog/tenant-apis.md` - human-readable Swagger catalog.
- `api-coverage/catalog/tenant-enriched.md` - backend/DTO/xUnit enrichment and scenario dispositions.

Use one canonical machine schema for new catalog snapshots. The top level must contain service metadata and an `operations` array. Each operation must carry at minimum the stable `KEY`, method, Swagger path, operationId when present, tag/controller, auth metadata, parameters/request contract, documented responses, deprecation state, and cleanup/inverse-operation metadata. Historical catalog files with another shape may remain for audit history; do not copy their inconsistency into Tenant.

### Tenant pytest target layout

Tenant is a new service onboarding. Do not require pre-existing Tenant test files. When Phase 4 begins, add Tenant using the existing pytest framework conventions:

- `tests/tenant_service/`
- `test_data/tenant_service/`
- existing shared `APIClient`, validator, fixture, reporting, and configuration patterns wherever they fit the verified Tenant contract.

Before adding a Tenant auth helper or assuming an existing auth helper is reusable, verify the QA Swagger security metadata and deployed authentication behavior. Credentials/secrets remain environment-only. Do not copy credentials from backend configuration or developer tests.

### Canonical operation registry: one source, two synchronized copies

The backend/XUnit-to-pytest workspace is the **registry-maintenance workspace**. Its canonical file is:

`api-coverage/current/operation-registry.json`

The main pytest framework keeps a synchronized local copy at the same relative path. The two files must represent the **same canonical operation inventory**. They must not be independently hand-maintained.

Registry workflow:

1. Harvest and reconcile the service Swagger in the backend/XUnit-to-pytest workspace.
2. Validate unique stable operation keys and resolve ownership/normalization issues.
3. Update the canonical backend-workspace registry only from the reconciled Swagger inventory.
4. Validate registry uniqueness/counts/schema.
5. Copy/synchronize that validated registry into the main pytest framework.
6. Verify the two registry files are byte-identical or structurally identical after canonical JSON serialization.
7. Never create a runtime dependency from the pytest framework to an absolute path in the backend workspace. The pytest framework consumes its own local synchronized copy.

**Registry membership is not automation coverage.** A newly discovered Tenant operation can be present in the canonical registry while its coverage state remains `NOT_AUTOMATED`, `PARTIAL`, or `BLOCKED` until real pytest evidence justifies another state. Do not mark all Tenant operations automated when adding them to the registry.

The pre-Tenant validated canonical registry contains 303 unique operations across the existing six services. Adding 58 Tenant Swagger operations would arithmetically produce 361 only if all 58 survive canonical reconciliation as distinct current operations. Treat 361 as a validation expectation, not an authoritative denominator until reconciliation completes.

### Tenant from-scratch onboarding sequence

For a service with zero existing pytest coverage, execute this order:

`QA Swagger harvest -> catalog -> backend/DTO/xUnit enrichment -> Phase 2 confirms zero/current pytest coverage -> diff/backlog -> safe pytest batches -> targeted execution -> scenario reconciliation -> coverage reconciliation -> canonical registry validation/sync -> reporting`

Do not skip directly from xUnit tests to generated pytest. Do not mechanically translate xUnit tests. Each pytest scenario must be justified by a Swagger-confirmed operation and exercise the deployed HTTP API.

### Destructive and lifecycle safety for Tenant

Tenant onboarding/provisioning operations can affect durable/shared state. Treat POST/PUT/PATCH/DELETE and provisioning/import actions as potentially destructive until proven otherwise. Prefer automation-owned unique namespaces and reversible lifecycle flows. Never delete, deactivate, publish, provision, or mutate a pre-existing tenant/import definition merely to obtain coverage. If a safe disposable prerequisite or inverse operation cannot be established, keep the scenario `BLOCKED`/`PARTIAL` with the exact reason rather than risking shared QA data.

### Environment/backend failures

A deployed 5xx, access-layer 403, dependency outage, or other environment/backend failure must not be converted into an accepted assertion merely to make a Tenant test pass. Preserve the Swagger expectation, capture evidence, and classify the scenario appropriately as backend defect, environment/infrastructure blocker, auth/role blocker, or contract drift.


## 0. Configuration

Fill this block before the first run. Everything below reads from it.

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

# NOTE: BulkPro APIs are not exposed via a separate Swagger document. They are published as part
# of the Settings Service Swagger. When harvesting (Phase 1) and building the catalog for BulkPro,
# use the settings service swagger_doc above as the source and filter by the BulkPro controller
# tags (e.g. BulkProApp, BulkProWorkstation, BulkProParam, BulkProMenus). The BulkPro base_url
# for test execution is configured separately in the automation repo's config/settings.py.

# NOTE: Event and Employee services are both published from the SAME Core Service Swagger document.
# Harvest the Swagger document once. Classify operations into Event or Employee using the Swagger
# controller/tag metadata from the live document. Do not double-count any operation.
# Every Swagger operation must have exactly one service owner (event or employee).
# Event count + Employee count must reconcile back to the total Core Service Swagger count.
# Sharing a Swagger document does not mean the two services share coverage status.
# The counts below are the current reconciliation snapshot (2026-08-31) and must be re-harvested
# on every FULL_RECONCILIATION run — do not treat them as permanent expected values:
#   Event Swagger operations    = 5   (tag: Audit)
#   Employee Swagger operations = 50  (tags: Employee.*, Group, Group.Permissions)
#   Combined Core Service total = 55
  event:
    base_url:    https://pickpro-core-service-dev.azurewebsites.net
    swagger_ui:  https://pickpro-core-service-dev.azurewebsites.net/index.html
    swagger_doc: https://pickpro-core-service-dev.azurewebsites.net/swagger/v1/swagger.json
    # NOTE: Event and Employee share this Swagger. Filter by tag 'Audit' for Event operations.
    # Execution environment: DEV (not QA). See stack section for DEV auth configuration.
  employee:
    base_url:    https://pickpro-core-service-dev.azurewebsites.net
    swagger_ui:  https://pickpro-core-service-dev.azurewebsites.net/index.html
    swagger_doc: https://pickpro-core-service-dev.azurewebsites.net/swagger/v1/swagger.json
    # NOTE: Event and Employee share this Swagger. Filter by tags Employee.*, Group, Group.Permissions for Employee operations.
    # Execution environment: DEV (not QA). See stack section for DEV auth configuration.


  tenant:
    base_url:    https://pickpro-tenant-onboarding-service-qa.azurewebsites.net
    swagger_ui:  https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/index.html
    swagger_doc: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
    # QA Swagger is authoritative. Verify Tenant auth before selecting/reusing an auth helper.

paths:
  AUTOMATION_REPO: C:\Users\P7113276\Automation\Automation1\pickpro-2.0-api-auto-dev-backend\pickpro-2.0-api-automation-framework

  TEST_ROOTS:
    - tests/settings_service
    - tests/order_service
    - tests/inventory_service
    - tests/bulkpro_service
    - tests/auth
    - tests/event_service
    - tests/employee_service
    - tests/tenant_service

  TEST_DATA_ROOTS:
    - test_data/settings_service
    - test_data/order_service
    - test_data/inventory_service
    - test_data/bulkpro_service
    - test_data/auth
    - test_data/common
    - test_data/event_service
    - test_data/employee_service
    - test_data/tenant_service

  BE_REPO_ROOTS:
    settings:  ./SettingsService
    order:     ./OrderService
    inventory: ./InventoryService
    event:     ./peaklogix-core-service
    employee:  ./peaklogix-core-service
    tenant:    ./peaklogix-tenant-onboarding-service

    
# paths:
#   AUTOMATION_REPO: C:\Users\P7113715\Desktop\pickpro-2.0-api-automation-dev-backend\AutomationRepo
#   TEST_ROOTS:
#     - tests/settings_service
#     - tests/order_service
#     - tests/inventory_service
#     - tests/bulkpro_service
#     - tests/auth
#     - tests/event_service
#     - tests/employee_service
#   TEST_DATA_ROOTS:
#     - test_data/settings_service
#     - test_data/order_service
#     - test_data/inventory_service
#     - test_data/bulkpro_service
#     - test_data/auth
#     - test_data/common
#     - test_data/event_service
#     - test_data/employee_service
#   BE_REPO_ROOTS:
#     settings:  C:\Users\P7113715\Desktop\pickpro-2.0-api-automation-dev-backend\SettingsService    # covers Settings + BulkPro controllers
#     order:     C:\Users\P7113715\Desktop\pickpro-2.0-api-automation-dev-backend\OrderService
#     inventory: C:\Users\P7113715\Desktop\pickpro-2.0-api-automation-dev-backend\InventoryService
#     event:     C:\Users\P7113715\Desktop\pickpro-2.0-api-automation-dev-backend\peaklogix-core-service   # covers Event (Audit) controllers
#     employee:  C:\Users\P7113715\Desktop\pickpro-2.0-api-automation-dev-backend\peaklogix-core-service   # covers Employee controllers; same repo as event

  BE_CONTROLLER_PATHS:
    settings:  src/Settings.API/Controllers
    order:     src/order-service.Api/Controllers
    inventory: src/Inventory.API/Controllers
    event:     src/PeakLogix.CoreService.API/EndPoints/Audit                           # verified 2026-08-31
    employee:  src/PeakLogix.CoreService.API/EndPoints/Employee                        # verified 2026-08-31; 11 endpoint files
  BE_DTO_PATHS:
    settings:  src/Settings.Application/DTOs
    order:     src/order-service.Application/DTOs
    inventory: src/Inventory.Application/DTOs
    event:     src/PeakLogix.CoreService.Application/Audit/DTOs                        # verified 2026-08-31
    employee:  src/PeakLogix.CoreService.Application/Employee/DTOs                     # verified 2026-08-31
    # NOTE: Employee request DTOs are in a separate directory:
    employee_requests: src/PeakLogix.CoreService.Application/Employee/Requests         # verified 2026-08-31
    tenant:    src/TenantOnboarding.Application/DTOs
  BE_TEST_PATHS:
    settings:  src/Settings.Tests/Controllers
    order:     src/order-service.Tests/Controllers
    inventory: src/Inventory.Tests/Controllers
    event:     tests/PeakLogix.CoreService.UnitTests/API                               # AuditEndpointsTests.cs; verified 2026-08-31
    event_app: tests/PeakLogix.CoreService.UnitTests/Application/Audit                # AuditEventServiceTests.cs etc; verified 2026-08-31
    employee:  tests/PeakLogix.CoreService.UnitTests/API/Employee                     # 14 endpoint test files; verified 2026-08-31
    employee_app: tests/PeakLogix.CoreService.UnitTests/Application/Employee          # service-layer tests; verified 2026-08-31
    tenant:    src/TenantOnboarding.Tests/Controllers
    tenant_app: src/TenantOnboarding.Tests/Services
  ARTIFACTS:       ./api-coverage            # all generated docs live here

artifacts:
  catalog:   ./api-coverage/catalog/<service>-apis.md          # Phase 1 output, per service
  snapshot:  ./api-coverage/catalog/<service>-apis.json        # machine diff baseline
  enriched:  ./api-coverage/catalog/<service>-enriched.md      # Phase 1b output, per service
  matrix:    ./api-coverage/coverage-matrix.md                 # Phase 3 output, all services
  diff:      ./api-coverage/diff-<YYYY-MM-DD>.md               # Phase 3 output, run-scoped
  backlog:   ./api-coverage/automation-backlog.md              # Phase 4 batch tracker
  report:    ./api-coverage/report-<YYYY-MM-DD>.md             # Phase 5 output

stack:
  # ── Standard services (Settings / Order / Inventory / BulkPro / Auth) ──────────────────────
  # These services execute against the QA environment using the QA frontend auth service.
  framework:   pytest
  http_client: APIClient(base_url=config.base_url_<service>_qa)
  validator:   ResponseValidator
  auth:        AuthService(config.base_url_frontend_qa).generate_token() -> client.set_auth_token(token)
               dynamic per fixture, closed via yield or try/finally, never hardcoded
  db:          DBClient (only where already supported)
  markers:     must already be registered in pytest.ini
  layout:      one API = one test file
               tests/<service>_service/test_<resource>_<verb>_api.py
               test_data/<service>_service/<tag>_test_data.py
  perf:        response-time threshold read from config, not a literal in the test

  # ── Core Service (Event + Employee) ─────────────────────────────────────────────────────────
  # Event and Employee execute against the DEV environment, NOT QA.
  # The Core Service DEV instance uses OpenIddict token validation against a standalone DEV auth
  # server (pickpro-auth-service-dev.azurewebsites.net) with its own user database.
  # The QA frontend auth service (pickpro-frontend-qa.azurewebsites.net) tokens are NOT accepted.
  #
  # Current configured values (set in AutomationRepo/config/settings.py):
  #   base_url_core_service_dev:  https://pickpro-core-service-dev.azurewebsites.net
  #   base_url_core_service_auth: https://pickpro-auth-service-dev.azurewebsites.net
  #
  # Authentication class: CoreServiceAuthService (AutomationRepo/services/core_service_auth.py)
  #   Token endpoint: /connect/token  (NOT /auth-api/connect/token used by QA frontend)
  #   Usage in fixtures:
  #     auth = CoreServiceAuthService()
  #     token = auth.generate_token()
  #     client.set_auth_token(token)
  #
  # Current execution status (2026-09-01 — RESOLVED):
  #   DEV auth credentials were provided and configured in AutomationRepo/.env.
  #   CoreServiceAuthService.generate_token() uses env vars:
  #     CORE_SERVICE_DEV_USERNAME, CORE_SERVICE_DEV_PASSWORD,
  #     CORE_SERVICE_DEV_CLIENT_ID, CORE_SERVICE_DEV_CLIENT_SECRET, CORE_SERVICE_DEV_SCOPE
  #   All 55 Event+Employee operations have been fully implemented and executed.
  #   Final run result (2026-09-01): 163 PASSED, 2 SKIPPED, 0 FAILED, 0 ERRORS in 453.18s.
  #   2 legitimate skips:
  #     1. test_update_picklevel_returns_200 — BACKEND_API_DEFECT: PUT /api/v1/picklevels returns HTTP 500
  #     2. test_save_column_preferences_returns_200 — TEST_DATA_PREREQUISITE: GridViewColumnId must
  #        exist in settings.GridViewColumn table (cross-DB query); no Swagger API provides column IDs.
  #   Coverage: Event=5/5 AUTOMATED_VERIFIED; Employee=47/50 AUTOMATED_VERIFIED, 3 BLOCKED.
```

### Endpoint key (used everywhere)

Every endpoint gets one stable identifier. This is what makes the diff,
the deprecation flagging, and the re-runs work.

    KEY = <service>|<HTTP_METHOD>|<normalized_path>

    normalized_path: lowercase, path params collapsed to {id}-style placeholders by position,
                     no trailing slash, no query string.

    Examples:
      inventory|GET|/api/v1/items/{id}
      inventory|POST|/api/v1/items
      order|GET|/api/v1/locationassignment/orders
      settings|PUT|/api/v1/preferences/{key}

------------------------------------------------------------------------

## Source-of-truth hierarchy --- mandatory

Use evidence in the following order. This hierarchy applies to every
phase and every generated test.

1.  **Swagger/OpenAPI --- PRIMARY SOURCE OF TRUTH**
    -   Defines the currently deployed API inventory and which endpoints
        are eligible for automation.
    -   Defines HTTP method, route, parameters, request/response
        schemas, documented status codes, and documented authentication
        requirements.
    -   An endpoint absent from Swagger must not be added to API
        automation solely because it exists in backend source code.
2.  **Backend developer repositories --- SUPPORTING IMPLEMENTATION
    EVIDENCE**
    -   `SettingsService`, `OrderService`, `InventoryService`, and
        `peaklogix-core-service` (covers Event + Employee) are
        freshly cloned developer repositories.
    -   Treat them as **READ-ONLY reference baselines**.
    -   Use them to understand controllers, DTOs, validators, enums,
        authorization, relevant business rules, error handling,
        fixtures/mocks, and developer-written tests.
    -   Backend evidence may strengthen test design but must never
        override Swagger as the deployed contract.
3.  **Developer-written tests --- SCENARIO INTELLIGENCE ONLY**
    -   Use developer unit/integration tests to discover happy-path,
        validation, auth, not-found, conflict, boundary, and
        business-rule scenarios.
    -   Never count developer tests as API automation coverage.
    -   Never mechanically translate a developer unit test into pytest.
        Reimplement useful intent as an independent real HTTP API test
        against a Swagger-confirmed endpoint.
4.  **AutomationRepo --- API AUTOMATION COVERAGE AUTHORITY**
    -   Only tests implemented under `AutomationRepo` count toward API
        automation coverage.
    -   `AUTOMATED`, `PARTIAL`, and `NOT_AUTOMATED` must be derived only
        from configured `TEST_ROOTS` and `TEST_DATA_ROOTS` inside the
        automation framework.

### Developer repository protection

The backend repositories (`BE_REPO_ROOTS`) are reference-only. The automation agent
must never modify backend source code, developer tests,
project/configuration files, fixtures, snapshots, or generated
artifacts. All new API automation implementation belongs in
`AutomationRepo` unless the user explicitly approves otherwise. Do not
perform unrelated refactoring in any repository.

## Phase order (and why)

    Phase 1  (harvest Swagger)        ─┐
    Phase 1b (enrich from BE source)  ─┤
                                       ├─►  Phase 3 (diff + matrix)  ──►  Phase 4 (automate)  ──►  Phase 5 (report)
    Phase 2  (scan existing tests)    ─┘

Phases 1, 1b, and 2 are independent --- run them in parallel. Phase 1b
enriches the Phase 1 catalog with field-level constraints and test
scenario hints from the backend source code; it does not replace Phase 1
and has no bearing on Phase 2. Phase 3 is a pure join on `KEY`, so it is
cheap and deterministic once all three phases exist. Deprecation
detection falls out of the same join for free (tests holding a `KEY`
that Swagger no longer publishes), which is why the diff sits before the
automation work rather than after it: you never want to spend a cycle
automating an endpoint that is already on its way out.

------------------------------------------------------------------------

## Phase 1 --- Harvest: build the API catalog

**Goal:** one markdown page per service listing every API the service
publishes today, with the **full request and response contracts**
extracted from the Swagger document or UI.

**Steps**

1.  Fetch `swagger_doc` for each service. If the JSON is not reachable
    unauthenticated, fall back to scraping `swagger_ui`, and if that
    also fails, parse controllers in the service source instead ---
    record which source was used in the catalog header.
2.  For each path + method, extract the **complete contract**:
    -   `KEY`
    -   Operation ID, controller/tag, summary
    -   Path parameters --- name, type, required flag, description
    -   Query parameters --- name, type, required flag, description,
        default value
    -   **Full request body schema** --- every field with type, required
        flag, nullable flag, enum values, min/max length/value
        constraints, and nested objects/arrays expanded to their leaf
        fields. Include the raw `$ref` name so it can be matched to
        other operations that share the schema. If an example payload is
        provided in the Swagger doc, record it verbatim.
    -   **Full response schemas per status code** --- for every
        documented response code, the complete schema (same depth as
        request body: expand all `$ref`s, list every field). Where the
        Swagger doc includes an example response body, record it
        verbatim. Record response headers if documented.
    -   Auth requirement --- scheme, scopes, roles
    -   `deprecated: true` if Swagger marks it
3.  Write `catalog/<service>-apis.md`, grouped by tag/controller.
4.  Write `catalog/<service>-apis.json` --- the machine snapshot used as
    the next run's baseline. **Do not overwrite the previous snapshot;
    move it to `catalog/history/<service>-<date>.json` first.**

**Catalog row format**

``` markdown
### Items

| # | Method | Path | Operation | Auth | Key |
|---|--------|------|-----------|------|-----|
| 1 | GET    | /api/v1/items/{id}  | GetItemById | Bearer | inventory\|GET\|/api/v1/items/{id} |
| 2 | POST   | /api/v1/items       | CreateItem  | Bearer | inventory\|POST\|/api/v1/items |

<details><summary>inventory|POST|/api/v1/items — full contract</summary>

**Request**

Path params: none

Body: `CreateItemRequest`
| Field | Type | Required | Constraints | Notes |
|-------|------|----------|-------------|-------|
| itemNumber | string | yes | maxLength: 50 | |
| description | string | no | maxLength: 200 | |
| uomId | guid | yes | | |
| category | object | no | | nested: see below |
| category.code | string | yes (if category present) | enum: A,B,C | |

Example request payload (from Swagger):
```json
{ "itemNumber": "ITM-001", "description": "Widget", "uomId": "..." }
```

**Responses**

  -------------------------------------------------------------------------------------------------------
  Status          Schema             Key Fields              Example
  --------------- ------------------ ----------------------- --------------------------------------------
  201             `ItemResponse`     id (guid), itemNumber,  `{ "id": "...", "itemNumber": "ITM-001" }`
                                     description, uomId,     
                                     createdAt               

  400             `ProblemDetails`   title, detail, errors   
                                     (dict)                  

  409             `ProblemDetails`   detail: "itemNumber     
                                     already exists"         
  -------------------------------------------------------------------------------------------------------

Response headers on 201: `Location: /api/v1/items/{id}`

**Inverse (cleanup) endpoint:** `DELETE /api/v1/items/{id}`
```{=html}
</details>
```

    The **inverse endpoint** field is mandatory and feeds Phase 4. For each mutating endpoint, record the
    API that undoes it, or `NONE` with a one-line reason.

    **Exit criteria:** catalog count == Swagger operation count, per service. State both numbers.

    ---

    ## Phase 1b — Enrich: extract contracts and test scenarios from backend source

    **Goal:** supplement the Phase 1 catalog with DTO-level field constraints and test scenario hints
    drawn from the backend C# source, so Phase 4 can produce more precise `V` and `B` cases and can
    use the backend team's own test scenarios as a starting point.

    Run this in parallel with Phase 1 and Phase 2. Write results to a **separate** enrichment file
    (`catalog/<service>-enriched.md`) — never overwrite or modify the Phase 1 catalog.

    > **IMPORTANT — Swagger is the deployment authority.**
    > The BE repos may contain unreleased features, removed routes, or controller actions that are not
    > yet (or no longer) routed by the API. An endpoint that exists in source but is absent from the
    > Phase 1 Swagger catalog must be marked `BE_ONLY` in the enrichment file and must **not** be
    > added to the backlog or automated until it appears in Swagger.

    **Steps**

    1. **Read controller files** (`BE_CONTROLLER_PATHS`). For each action method, confirm that its
       HTTP method and route match a KEY in the Phase 1 catalog. Record any discrepancy as a
       `MISMATCH` note in the enrichment file — do not modify the catalog.

    2. **Read Request DTO files** (`BE_DTO_PATHS/Requests/`). For each DTO class referenced by a
       catalog KEY, extract every C# data annotation on its properties:

       | Annotation | Maps to |
       |------------|---------|
       | `[Required]` | field is required — confirms Phase 1 required flag |
       | `[MaxLength(n)]` / `[StringLength(n)]` | maximum string length — feeds `V` and `B` cases |
       | `[MinLength(n)]` | minimum string length — feeds `V` and `B` cases |
       | `[Range(min, max)]` | numeric bounds — feeds `V` and `B` cases |
       | `[RegularExpression(...)]` | format constraint — feeds `V` cases |
       | `[EmailAddress]` / `[Url]` | format validation — feeds `V` cases |
       | `[EnumDataType]` or enum property type | allowed values — feeds `V` cases |

       Record the enriched field table under each KEY in the enrichment file.

    3. **Read Response DTO files** (`BE_DTO_PATHS/Responses/`). For each DTO class referenced in a
       catalog response schema, list all properties and their C# types (including nullability via
       `?`). Where the Swagger schema omits a field that the DTO contains, note it as
       `SWAGGER_GAP` — this flags a potential schema assertion weakness.

    4. **Read controller unit test files** (`BE_TEST_PATHS`). For each xUnit test method that
       corresponds to a catalog KEY:
       - Record the test method name and its plain-English description of the scenario.
       - Note the mock request payload (from `Moq` `Setup` / `Returns` calls) — this is a realistic
         input shape the backend team has validated.
       - Note the expected HTTP status code and any response shape asserted.
       - Classify the scenario using the case code table (`H`, `V`, `A`, `N`, `C`, `B`).
       - Record these as **developer-derived candidate API scenarios** in the enrichment file.
       - Every classified developer-derived scenario for a Swagger-confirmed KEY must later receive an
         explicit disposition: `COVERED`, `ALREADY_COVERED`, `NOT_APPLICABLE`, `BLOCKED`, or
         `CONTRACT_DRIFT`. No discovered scenario may disappear silently between enrichment and automation.

       > Controller unit tests mock the service layer and do not run real HTTP routing, auth
       > middleware, or database interactions. Treat them as scenario intent, not verified API
       > behavior. The actual HTTP response format (e.g. exact `ProblemDetails` field names in the
       > `errors` dict) must be confirmed from the Phase 1 Swagger schema or an observed response
       > before asserting it in an automation test.

    5. **Read additional implementation evidence where available.** For each Swagger-confirmed KEY, inspect
       only the directly relevant backend code needed to understand externally observable behavior:
       - FluentValidation or custom validator classes
       - enum definitions and validation-related constants
       - authorization attributes, roles, policies, or permission checks
       - the service/handler method directly invoked by the controller when needed to understand a business rule
       - relevant exception/error mapping
       - developer integration tests, builders, fixtures, mocks, and realistic payloads

       Do not recursively analyze unrelated application code. Follow dependencies only far enough to derive
       meaningful API scenarios. Swagger remains authoritative.

    6. **Detect contract drift.** If Swagger and backend implementation evidence disagree, record a
       `CONTRACT_DRIFT` entry. Include the KEY, Swagger definition, backend evidence, developer-test evidence
       (if any), and the affected scenario. Do not silently redefine the Swagger contract and do not invent
       expected behavior. A safe discrepancy may be exercised as a defect-detection scenario, but it must not
       replace the Swagger-derived contract assertion.

    7. Write `catalog/<service>-enriched.md` grouped by KEY. Format:

    ```markdown
    ### inventory|POST|/api/v1/items — enrichment

    **DTO:** `CreateItemRequest`

    | Field | C# Type | Annotations | Derived constraint |
    |-------|---------|-------------|-------------------|
    | itemNumber | string | [Required] [MaxLength(50)] | required; max 50 chars -> V case: >50 chars returns 400 |
    | description | string | [MaxLength(200)] | optional; max 200 chars -> B case |
    | uomId | Guid | [Required] | required guid -> V case: missing or malformed |

    **Response DTO gaps (SWAGGER_GAP):** `createdByUserId` present in `ItemResponse.cs` but absent
    from Swagger 201 schema — do not assert this field until Swagger is updated.

    **Developer-derived candidate API scenarios (from `ItemsControllerTests.cs`):**

    | Scenario | Case | Mock input | Expected status | API relevance | Disposition | Reason / Automation test |
    |----------|------|------------|-----------------|---------------|-------------|--------------------------|
    | CreateItem_ReturnsCreated_WhenValid | H | valid CreateItemRequest | 201 | Applicable | PENDING | Reconcile in Phase 4 |
    | CreateItem_ReturnsBadRequest_WhenItemNumberMissing | V | body without itemNumber | 400 | Applicable | PENDING | Reconcile in Phase 4 |
    | CreateItem_ReturnsConflict_WhenDuplicate | C | duplicate itemNumber | 409 | Applicable | PENDING | Reconcile in Phase 4 |

**Exit criteria:** enrichment file exists for each service; every KEY in
the Phase 1 catalog has either an enrichment entry or an explicit
`NO_DTO_FOUND` note. Every developer-derived scenario discovered for a
Swagger-confirmed KEY is recorded with a case classification and an
initial `PENDING` disposition so it can be reconciled in Phase 4.

------------------------------------------------------------------------

## Phase 2 --- Scan: what is already automated

**Goal:** map the existing test suite onto `KEY`s by reading the Python
test files and test_data files directly. Run this in parallel with Phase
1.

### DATA SOURCE GATE --- mandatory

> **The ONLY permitted data sources for Phase 2 are:** - Python files
> under `TEST_ROOTS` (the `tests/` subdirectories listed in
> configuration) - Python files under `TEST_DATA_ROOTS` (the
> `test_data/` subdirectories listed in configuration)
>
> **Strictly forbidden as data sources for Phase 2:** - Any file under
> `scripts/` (e.g. `scan_automated_endpoints.py`,
> `analyze_api_inventory.py`, `generate_coverage_report_docx.py`, or any
> other script) - Any previously generated artifact under
> `api-coverage/` (JSON snapshots, matrix MD, diff MD, or report MD
> files from prior runs) - Any output from running those scripts -
> `utils/coverage_metrics_report.py` or any utility that aggregates
> coverage data
>
> If any step below cannot be completed using only the test and
> test_data files, **stop and report the blocker** rather than falling
> back to a forbidden source.

**Steps**

1.  Walk each directory listed in `TEST_ROOTS`. For every `.py` file
    whose name matches `test_*.py`, parse the file directly (do not
    execute it). For each test function/method:

    -   Resolve the HTTP call it makes back to a method + route by
        reading the `APIClient` calls, route constants, and base-path
        prefixes inline in the file.
    -   Cross-reference any imported test_data module from
        `TEST_DATA_ROOTS` to read request payloads, expected status
        codes, and expected response shapes used in assertions.
    -   Do not match on test names --- match on the resolved HTTP
        method + route.

2.  Also walk each directory listed in `TEST_DATA_ROOTS`. For every
    `.py` file, extract:

    -   Constants and dictionaries that define request bodies, expected
        responses, or status codes.
    -   These are used to enrich the coverage classification
        (e.g. confirm an `S` case actually asserts schema fields, not
        just a status code).

3.  Emit one row per (test file, KEY). One test file may cover several
    endpoints; the endpoint under assertion is the primary, others are
    marked `incidental` (setup/teardown traffic does not count as
    coverage).

4.  Classify each covered `KEY` by which test-case types exist
    (determined by reading the test file and its imported test_data):

      -----------------------------------------------------------------------
      Code                Test case type
      ------------------- ---------------------------------------------------
      `H`                 Happy path, 2xx, response body asserted

      `V`                 Validation / bad request (400)

      `A`                 Auth --- missing/invalid token (401), wrong role
                          (403)

      `N`                 Not found (404)

      `C`                 Conflict / duplicate / state violation (409, 422)

      `B`                 Boundary --- paging, sorting, filters, max lengths,
                          empty sets

      `S`                 Contract --- schema/field/status-code assertion
                          against Swagger

      `X`                 Cleanup verified --- created resource confirmed
                          gone after teardown
      -----------------------------------------------------------------------

5.  Write the raw scan to `./api-coverage/existing-coverage.json`.

**Coverage status per KEY**

-   `AUTOMATED` --- has `H` **and** `S`, plus at least one negative case
    (`V`/`A`/`N`/`C`)
-   `PARTIAL` --- some tests, but the above bar is not met (list what is
    missing)
-   `NOT_AUTOMATED` --- no test file found for this KEY

------------------------------------------------------------------------

## Phase 3 --- Diff and coverage matrix

**Goal:** the work list, plus the deletion list. Pure join of Phase 1
and Phase 2 on `KEY`.

### DATA SOURCE GATE --- mandatory

> **The diff must be derived exclusively from:** - The Phase 1 catalog
> (Swagger-harvested data) - The Phase 2 scan (data read directly from
> `TEST_ROOTS` and `TEST_DATA_ROOTS` Python files)
>
> **Do not load or reference:** - Any previously generated
> `coverage-matrix.md`, `diff-*.md`, or `report-*.md` as a substitute
> for re-scanning the test files - Any script output or intermediate
> file from `scripts/` or `utils/` - Any external endpoint list or
> spreadsheet not derived from the above two phases

Produce four buckets:

  -----------------------------------------------------------------------------
  Bucket                     Condition                    Action
  -------------------------- ---------------------------- ---------------------
  **TO_AUTOMATE**            in Swagger, `NOT_AUTOMATED`  Phase 4

  **TO_STRENGTHEN**          in Swagger, `PARTIAL`        Phase 4, lower
                                                          priority

  **FLAGGED_FOR_DELETION**   has tests, **not** in        Phase 4b
                             current Swagger, or Swagger  
                             `deprecated: true`           

  **COVERED**                in Swagger, `AUTOMATED`      no action,
                                                          re-verified next run
  -----------------------------------------------------------------------------

Confirm every `FLAGGED_FOR_DELETION` against `catalog/history/` before
acting: an endpoint absent from one Swagger pull may mean the service
failed to start or the doc was filtered, not that the API was removed.
Require **two consecutive runs** showing the endpoint absent, or a
matching removal in the service source, before flagging. Note which of
the two conditions was satisfied.

**Matrix format** (`coverage-matrix.md`, the living document ---
regenerated every run):

``` markdown
| Key | Status | Cases | Tests | Cleanup | Detail / Reason |
|-----|--------|-------|-------|---------|-----------------|
| inventory\|POST\|/api/v1/items | AUTOMATED | H V C S X | test_admin_inventory_crud_api.py | DELETE /items/{id} | All required case codes present including schema contract and cleanup verification |
| inventory\|GET\|/api/v1/items  | PARTIAL   | H         | test_admin_inventory_get_api.py | n/a | Missing B (no boundary/paging tests), S (no schema assertion against Swagger contract) |
| order\|POST\|/api/v1/picks/bulk | NOT_AUTOMATED | - | - | - | No test file exists for this endpoint; it is a mutating POST and high priority for automation |
| order\|GET\|/api/v1/legacy/route | FLAGGED_FOR_DELETION | H S | test_get_orders_filter_api.py | - | Endpoint absent from Swagger for 2 consecutive runs (2026-07-30, 2026-08-07); no controller found in source |
```

**The `Detail / Reason` column is mandatory for every row.** Write one
concise sentence per row explaining the specific reason for its status:

-   `TO_AUTOMATE`: why there is no coverage yet (new endpoint, never
    tackled, blocked by missing data, etc.)
-   `TO_STRENGTHEN`: exactly which case codes are missing and why that
    leaves a gap (e.g. "no auth negative test --- a 401 path exists per
    Swagger but is untested")
-   `FLAGGED_FOR_DELETION`: the evidence --- run dates the endpoint was
    absent, whether `deprecated:   true` is set in Swagger, or the
    controller/route file that was removed, and what condition of the
    two-run rule was met
-   `COVERED`: brief confirmation of what coverage makes it complete
    (e.g. "H V A S X present; schema assertions verified against Swagger
    201 response contract")

**Run summary** (top of `diff-<date>.md`):

    Settings   : 41 endpoints | 22 automated | 6 partial | 13 to automate | 2 flagged for deletion
    Order      : ...
    Inventory  : ...
    BulkPro    : ...
    Event      : ...
    Employee   : ...

**Prioritize TO_AUTOMATE** in this order: (1) endpoints new since the
last snapshot, (2) mutating endpoints (POST/PUT/PATCH/DELETE), (3)
endpoints in migration-critical flows, (4) read-only lookups.

**Stop here, present the diff summary, and wait for scope confirmation
before starting Phase 4.**

------------------------------------------------------------------------

## Phase 3 → Phase 4 Handoff: Scope Selection

After presenting the diff, the agent must ask the user to choose an
automation scope before touching any test file. Do not proceed to Phase
4 until a scope is confirmed.

### Prompt to present to the user

Display the run summary, then ask:

    Diff complete. Here is the summary:

      Settings  : <N> to automate | <N> to strengthen | <N> flagged for deletion
      Order     : <N> to automate | <N> to strengthen | <N> flagged for deletion
      Inventory : <N> to automate | <N> to strengthen | <N> flagged for deletion
      BulkPro   : <N> to automate | <N> to strengthen | <N> flagged for deletion
      Event     : <N> to automate | <N> to strengthen | <N> flagged for deletion
      Employee  : <N> to automate | <N> to strengthen | <N> flagged for deletion
      Tenant    : <N> to automate | <N> to strengthen | <N> flagged for deletion
      ─────────────────────────────────────────────────────────────────────────
      Total     : <N> to automate | <N> to strengthen | <N> flagged for deletion

    How would you like to proceed with Phase 4?

      [1] FULL       — automate the entire diff across all services (batch size limit applies)
      [2] SERVICE    — automate one or more specific services only
      [3] SELECTIVE  — automate a specific list of endpoints I will name

    Enter 1, 2, or 3 (or type a service name / endpoint list directly):

### Scope modes

**Mode 1 --- FULL**

Work through all `TO_AUTOMATE` and `TO_STRENGTHEN` entries across every
service, in priority order, subject to the batch size limit (G7). Record
`scope: FULL` in the backlog header.

**Mode 2 --- SERVICE**

If the user selects this mode, ask a follow-up:

    Which service(s) should be automated in this run?
    Available: settings, order, inventory, bulkpro, event, employee, tenant
    (Enter one or more, comma-separated)
    NOTE: event and employee require DEV auth credentials (see stack section).

Only entries belonging to the named service(s) are added to the active
batch. Entries for other services remain `NOT_STARTED` in the backlog
and are not touched this run. Record `scope: SERVICE(<names>)` in the
backlog header.

**Mode 3 --- SELECTIVE**

If the user selects this mode, ask a follow-up:

    Provide the list of endpoint KEYs to automate in this run.
    Format: one KEY per line, e.g.
      inventory|POST|/api/v1/items
      order|GET|/api/v1/orders/{id}

Only the named KEYs are added to the active batch. All other entries
remain `NOT_STARTED`. If a provided KEY is not in the diff (i.e. not
`TO_AUTOMATE` or `TO_STRENGTHEN`), report it as invalid and ask the user
to confirm before skipping it. Record `scope: SELECTIVE(<keys>)` in the
backlog header.

### Scope recorded in the backlog

The backlog header must record the confirmed scope and the date so
re-runs know what was intentionally deferred vs. not yet processed:

``` markdown
# Automation Backlog

_Last updated: YYYY-MM-DD_
_Run scope: FULL | SERVICE(settings, order) | SELECTIVE(inventory|POST|/api/v1/items, ...)_
```

### Re-run behaviour

On the next run, present the same scope-selection prompt again --- do
not silently reuse the previous scope. The user may change scope between
runs (e.g. `SERVICE` one run, then `FULL` the next after reviewing
results).

------------------------------------------------------------------------

## Phase 4 --- Automate the diff (batch mode)

Work through the scoped `TO_AUTOMATE` and `TO_STRENGTHEN` entries in
priority order using a persistent batch tracker.

### 4.0 Batch tracker --- `automation-backlog.md`

Before writing any test, create or update
`./api-coverage/automation-backlog.md`. This file is the authoritative
record of what has been automated and what remains. It persists across
runs.

**Format:**

``` markdown
# Automation Backlog

_Last updated: YYYY-MM-DD_
_Run scope: FULL | SERVICE(settings, order) | SELECTIVE(inventory|POST|/api/v1/items, ...)_

## Batch status key
- [ ] NOT_STARTED — in the backlog, not yet picked up
- [~] IN_PROGRESS — currently being automated in this run
- [x] DONE — test file committed and passing
- [!] BLOCKED — cannot automate; reason recorded

## Service: settings

| # | Key | Priority | Batch | Status | Test File | Blocked Reason |
|---|-----|----------|-------|--------|-----------|----------------|
| 1 | settings\|POST\|/api/v1/lookup | HIGH | 1 | [x] DONE | tests/settings_service/test_lookup_post_api.py | |
| 2 | settings\|PUT\|/api/v1/lookup/{id} | HIGH | 1 | [x] DONE | tests/settings_service/test_lookup_put_api.py | |
| 3 | settings\|GET\|/api/v1/system/company | MEDIUM | 2 | [ ] NOT_STARTED | | |
| 4 | settings\|DELETE\|/api/v1/device/{id} | HIGH | 2 | [~] IN_PROGRESS | | |

## Service: order

...

## Service: inventory

...

## Service: bulkpro

...

## Service: event

...

## Service: employee

...

## Service: tenant

...

## Batch log

| Batch | Run Date | Keys Targeted | Keys Completed | Keys Blocked |
|-------|----------|---------------|----------------|--------------|
| 1 | 2026-08-07 | 5 | 4 | 1 |
```

**Batch rules:**

1.  A batch is 3--8 endpoints. Pick the highest-priority `NOT_STARTED`
    entries that fall within the confirmed scope (FULL, SERVICE, or
    SELECTIVE). Do not pick more than 8 in a single run --- quality over
    quantity.
2.  Entries outside the confirmed scope for this run must not be
    touched, even if they are `NOT_STARTED`. They remain in the backlog
    for a future run.
3.  Mark each entry `IN_PROGRESS` at the start of its automation, `DONE`
    immediately after the test file passes, and `BLOCKED` if it cannot
    be completed.
4.  Never re-pick a `DONE` entry. Never skip a `BLOCKED` entry without
    recording the reason.
5.  The backlog is populated from the Phase 3 diff on the first run and
    refreshed on every subsequent run --- new `TO_AUTOMATE` entries are
    appended; endpoints that moved to `COVERED` are marked `DONE` if not
    already.

### 4a. Rules for new tests

**Developer-test reuse flow:**

`Developer test -> extract scenario intent -> confirm KEY in Swagger -> confirm Swagger contract -> resolve real prerequisites/test data -> call deployed API -> assert external contract -> verify state -> cleanup`

Never copy or mechanically translate developer unit-test implementation.
Developer tests provide scenario intent; the resulting automation must
exercise the real HTTP endpoint independently.

1.  **Match the existing suite.** Same framework, same HTTP client
    wrapper, same auth helper, same naming and folder conventions. Do
    not introduce a new pattern or dependency; if the existing pattern
    genuinely cannot express a case, note it in the report and ask
    rather than improvising.
2.  **Minimum case set per endpoint:** `H` + `S` + at least one negative
    (`V`/`A`/`N`/`C`), plus `B` for any endpoint that pages, filters, or
    sorts.
3.  **Use Phase 1 as the authority; use Phase 1b as enrichment.**
    Request body fields, required flags, enums, and response schemas
    from the Phase 1 Swagger catalog are the authoritative source for
    all assertions. Phase 1b enrichment (DTO annotations, suggested BE
    test scenarios) is used to derive `V` / `B` case inputs and to
    identify scenario gaps the backend team has already thought about
    --- it does not override Phase 1. If Phase 1 and Phase 1b disagree
    on a field or status code, record the discrepancy and assert only
    what Phase 1 documents.
4.  **Cleanup is mandatory.** Every test that creates or mutates state
    must restore it:
    -   Register created resources as they are created (not at the end),
        so a mid-test failure still cleans up.
    -   Teardown runs in `finally` / fixture disposal, deletes in
        reverse dependency order, and is idempotent (404 on delete is a
        pass).
    -   Add an `X` case that asserts the resource is actually gone after
        cleanup.
    -   Where the API exposes no inverse operation, do **not** leave
        silent residue: use a uniquely namespaced test-data prefix
        (e.g. `AUTO_<runId>_`), mark the test
        `@pytest.mark.cleanup_none`, and list it in the report's
        **Uncleanable residue** section with the reason.
    -   Never delete data the test did not create. No blanket "delete
        all where name like %test%".
5.  **No shared mutable state between tests.** Each test seeds its own
    data.
6.  **Code conventions:** PEP 8, type hints where the existing code uses
    them, concise docstrings that state what the test asserts. Inline
    comments prefixed `NOTE_PP`, `COMMENT_PP`, or `TODO_PP` (use
    `TODO_PP` for open doubts). ASCII only --- use `->`, no em dashes.
7.  **Never invent assertions.** If Swagger documents a status code with
    no response schema, assert only what is confirmed (status, content
    type, response time) and record the limitation. Field-level
    assertions require the Phase 1 catalog schema, an observed response,
    a cURL, or an existing test as evidence. Do not assume an envelope
    (`success` / `data` / `message` / `errorCode`) unless it is in the
    catalog or observed.
8.  **Stop rather than guess at test input.** Valid input values come
    from, in order: (1) the Phase 1b enriched catalog (DTO annotation
    constraints and mock payloads from BE controller tests), (2) an
    existing list/search endpoint, (3) an existing fixture or test-data
    constant in `TEST_DATA_ROOTS`, (4) a verified environment
    variable, (5) `DBClient` where already supported, or (6) an explicit
    value from the user. If none of these sources provide the required
    input, leave the endpoint `blocked: input required` and say so.

### 4a.1 Developer scenario reconciliation before DONE

Developer-derived scenarios are not optional enrichment. Before changing
a backlog entry from `IN_PROGRESS` to `DONE`, reconcile every
developer-derived scenario recorded for that endpoint KEY in the Phase
1b enrichment file.

Each scenario must have exactly one final disposition:

  -----------------------------------------------------------------------
  Disposition                               Meaning
  ----------------------------------------- -----------------------------
  `COVERED`                                 A newly created API
                                            automation test implements
                                            the scenario through the
                                            deployed HTTP API.

  `ALREADY_COVERED`                         An existing API automation
                                            test already exercises the
                                            same externally observable
                                            scenario.

  `NOT_APPLICABLE`                          The developer test validates
                                            an internal implementation
                                            detail that is not externally
                                            observable or meaningful at
                                            API level. A concrete reason
                                            is mandatory.

  `BLOCKED`                                 The scenario is applicable to
                                            API automation but cannot
                                            currently be implemented
                                            because of missing test data,
                                            dependency, auth/role,
                                            environment, or another
                                            concrete blocker. A concrete
                                            reason is mandatory.

  `CONTRACT_DRIFT`                          The developer scenario
                                            conflicts with the
                                            Swagger-defined contract.
                                            Record the discrepancy under
                                            `CONTRACT_DRIFT`; do not
                                            silently redefine the
                                            contract.
  -----------------------------------------------------------------------

Reconciliation procedure:

1.  Load all developer-derived scenarios for the endpoint KEY from the
    Phase 1b enrichment.
2.  Compare them with existing and newly created tests under
    `AutomationRepo` / `TEST_ROOTS`.
3.  Assign every scenario one of the five final dispositions above.
4.  For `COVERED` and `ALREADY_COVERED`, record the exact API automation
    test file and test method.
5.  For `NOT_APPLICABLE`, `BLOCKED`, and `CONTRACT_DRIFT`, record a
    concrete reason/evidence.
6.  No scenario may remain `PENDING` or otherwise unclassified when the
    endpoint is marked `DONE`.
7.  If an applicable scenario remains unaccounted for, stop and keep the
    endpoint `PARTIAL` or `BLOCKED`.
8.  If an applicable scenario is `BLOCKED`, preserve the blocker in the
    backlog and coverage matrix.
9.  Developer-scenario reconciliation supplements the minimum
    `H + S + negative` coverage gate; it does not replace
    Swagger-derived contract coverage requirements.
10. Do not create meaningless API tests for developer scenarios that
    only verify internal concerns such as logger calls, mock invocation
    counts, repository implementation details, or other behavior with no
    externally observable API contract. Use `NOT_APPLICABLE` with a
    reason instead.

### 4b. Handling FLAGGED_FOR_DELETION

Do not silently delete tests. For each flagged endpoint:

1.  Add `@pytest.mark.flagged_for_deletion` (register it in pytest.ini)
    and a `TODO_PP` comment naming the run date and the evidence
    (`absent from Swagger since <date>` /
    `controller removed in    <file>`).
2.  Move the test into a `Quarantine/` folder or exclude it from the
    default run category so the suite stays green.
3.  List them in the report under **Pending removal --- awaiting
    confirmation**, with the owner who needs to confirm the endpoint is
    genuinely retired.
4.  Only remove the test file once a human confirms. Record
    confirmations in `./api-coverage/deletions-confirmed.md`.

### 4c. Verify before reporting

For INCREMENTAL_BATCH:

1. Run import/collection validation for the changed test files.
2. Run only newly created or modified tests first.
3. On failure, rerun only the directly affected test/file after an evidence-based fix.
4. When fixes are complete, run one final targeted execution covering all operations in the current batch.
5. Report actual collected/passed/failed/skipped counts.

Do NOT run the complete Inventory/service/full pytest suite for every incremental batch.

For FULL_RECONCILIATION, release validation, or when explicitly requested:
run the appropriate full regression suite.

An endpoint that cannot be executed successfully because of a real dependency,
environment, test-data, auth, or backend issue must remain PARTIAL/BLOCKED as
appropriate. Never mark it covered merely because code exists.

------------------------------------------------------------------------

### 4d. Cross-repository evidence traceability

For every automated or strengthened KEY, retain an evidence chain in the
enrichment/report artifacts:

`Swagger operation -> backend controller -> request/response DTO -> validator/auth/relevant rule -> developer tests -> existing AutomationRepo tests -> missing scenarios -> generated/strengthened API automation`

Recommended evidence fields: `KEY`, `Swagger`, `Controller`,
`Request DTO`, `Response DTO`, `Validator`, `Developer Tests`,
`Cases from Developer`, `Developer Scenario Dispositions`,
`Automation Test`, `Cases in Automation`, `CONTRACT_DRIFT`,
`Coverage Status`. Developer-test presence must never inflate API
automation coverage. Every developer-derived scenario must be traceable
to its final disposition and evidence/reason.

------------------------------------------------------------------------

## Phase 5 --- Report

Write `report-<date>.md`. Structure:

1.  **Run summary** --- per service: total endpoints, automated before,
    automated after, delta, coverage percent, endpoints flagged for
    deletion.
2.  **Batch summary** --- which batch was run, how many endpoints
    targeted, completed, blocked.
3.  **What was automated this run** --- one section per endpoint:
    -   `KEY`, operation, why it was prioritized
    -   Test file and method names
    -   **Test cases covered**, as a table: case code, scenario, request
        shape, expected status, assertions made
    -   Cleanup strategy: inverse endpoint used, or the residue note
    -   Execution result: pass/fail, duration
4.  **Coverage matrix delta** --- rows that changed status since the
    previous report.
5.  **Flagged for deletion** --- endpoint, evidence, quarantined test,
    owner to confirm.
6.  **Gaps and blockers** --- `NOT_AUTOMATED` with reasons, `PARTIAL`
    endpoints and the specific missing case codes, uncleanable residue.
7.  **Developer scenario reconciliation** --- for each changed endpoint,
    list every developer-derived scenario and its final disposition
    (`COVERED`, `ALREADY_COVERED`, `NOT_APPLICABLE`, `BLOCKED`,
    `CONTRACT_DRIFT`) with the automation test or reason.
8.  **Evidence traceability** --- for changed endpoints, show
    Swagger/backend/developer-test/AutomationRepo evidence and any
    `CONTRACT_DRIFT`.
9.  **Next run recommendations** --- top N by priority, referencing the
    backlog batch number.

**Per-endpoint test case table format**

``` markdown
#### inventory|POST|/api/v1/items — CreateItem

Tests: `test_admin_inventory_crud_api.py`

| Case | Scenario | Request | Expected | Assertions |
|------|----------|---------|----------|------------|
| H | Valid item created | full valid body per catalog schema | 201 | Location header, id is GUID, echoed fields match ItemResponse schema |
| S | Response contract | full valid body | 201 | body matches ItemResponse schema from catalog; no extra/missing fields |
| V | Missing required itemNumber | body without itemNumber | 400 | ProblemDetails, errors dict names the field |
| C | Duplicate itemNumber | body reusing seeded itemNumber | 409 | no second row created |
| A | No bearer token | valid body, no auth header | 401 | no resource created |
| X | Cleanup verified | delete created id | 204 then 404 on GET | resource gone |

Cleanup: `DELETE /api/v1/items/{id}` in fixture disposal, idempotent, reverse order after UOM seed.
```

------------------------------------------------------------------------

## Re-run protocol

There are TWO supported run modes.

### RUN_MODE = FULL_RECONCILIATION

Use when:

- Swagger may have changed
- backend contracts may have changed materially
- coverage artifacts are stale/inconsistent
- a complete project reconciliation is explicitly requested
- a release/audit baseline is required

For FULL_RECONCILIATION:

1. Rotate the previous snapshot into `catalog/history/`.
2. Re-harvest Phase 1 from current Swagger.
3. Re-run Phase 1b where backend evidence may have changed.
4. Re-scan Phase 2 directly from TEST_ROOTS and TEST_DATA_ROOTS.
5. Run Phase 3 diff/matrix reconciliation.
6. Detect NEW / CHANGED / REMOVED operations.
7. Refresh backlog and reporting artifacts.

### RUN_MODE = INCREMENTAL_BATCH

Use for normal Phase 4 continuation when a validated baseline already exists.

For INCREMENTAL_BATCH:

1. Reuse the latest validated Swagger catalog, coverage baseline, matrix, and backlog.
2. Do NOT globally rerun Phases 1, 1b, 2, or 3.
3. Select only the requested batch of NOT_AUTOMATED / TO_STRENGTHEN operation KEYs.
4. For selected KEYs only, validate:
   - current Swagger contract
   - directly relevant backend controller/DTO/validator/business rule
   - directly relevant developer-test scenarios
   - existing AutomationRepo tests/test_data/helpers
5. If evidence for a selected KEY is stale, inconsistent, or indicates contract drift,
   revalidate that KEY from primary sources before implementation.
6. After implementation, reconcile only the selected/affected KEYs.
7. Perform a complete reconciliation only if incremental arithmetic or mapping becomes inconsistent.

INCREMENTAL_BATCH is a cost/execution optimization only.

It MUST NOT bypass:
- Swagger contract validation
- G1-G12
- developer-scenario accountability
- required test-case coverage
- setup/cleanup
- execution verification
- coverage reconciliation

If Swagger is known or suspected to have changed, automatically switch to
FULL_RECONCILIATION before selecting new automation work.

------------------------------------------------------------------------

## Hard gates and rules

These rules apply at every phase. A run that violates them is invalid.

### G1 --- Test and test_data are the only coverage sources

Phase 2 and Phase 3 must derive all coverage data by walking
`TEST_ROOTS` and `TEST_DATA_ROOTS` Python files directly. The following
are **never** permitted as coverage data sources:

  -----------------------------------------------------------------------
  Forbidden source                                  Reason
  ------------------------------------------------- ---------------------
  `scripts/scan_automated_endpoints.py`             Intermediate analysis
                                                    script --- may be
                                                    stale or incomplete

  `scripts/analyze_api_inventory.py`                Aggregates data that
                                                    may not reflect the
                                                    current test files

  `utils/coverage_metrics_report.py`                Report utility ---
                                                    output is derived,
                                                    not authoritative

  `scripts/generate_coverage_report_docx.py`        Documentation output,
                                                    not a source of truth

  Any previously generated `api-coverage/*.md` or   Artifacts from prior
  `api-coverage/*.json`                             runs; re-scan is
                                                    required

  Any other file under `scripts/` or `utils/` that  Same reason
  produces or summarises endpoint lists             
  -----------------------------------------------------------------------

If an agent or script produces intermediate data, the phase must
re-derive coverage by reading the Python test files, not by consuming
that intermediate output.

### G2 --- No silent coverage inflation

An endpoint may only be classified `AUTOMATED` when `H` and `S` and at
least one negative case are all found in a test file under `TEST_ROOTS`.
A test that only checks a status code without asserting a response body
cannot satisfy `H`. A test without a schema/field assertion cannot
satisfy `S`.

### G3 --- No invented assertions or schemas

All field names, types, enums, and status codes used in new test
assertions must appear in either the Phase 1 Swagger catalog or the
Phase 1b enriched DTO definitions. Phase 1 takes precedence where the
two sources conflict. If neither source documents a field or status
code, the test must record the gap (`SWAGGER_GAP` or `TODO_PP`) rather
than guessing.

### G4 --- Diff detail is mandatory

Every row in `coverage-matrix.md` and `diff-<date>.md` must have a
populated `Detail / Reason` column. A run that produces a row with an
empty or placeholder reason is incomplete.

### G5 --- Backlog must be updated before any test is written

Phase 4 must not write or modify any test file before the backlog entry
is created or updated for that endpoint. The backlog is the source of
truth for what is in progress; writing a test without a backlog entry
breaks traceability.

### G6 --- Two-run rule for deletions

No test may be quarantined or deleted on the basis of a single Swagger
pull showing an endpoint absent. Require either (a) two consecutive runs
where the endpoint is absent from Swagger, or (b) evidence of
controller/route removal in the service source. Record which condition
was met in the `Detail / Reason` field.

### G7 --- Batch size limit

A single Phase 4 run must not attempt more than 8 endpoints. Quality of
each test (full case set, cleanup, passing suite) takes precedence over
quantity. Exceeding the batch limit is a process violation; excess
endpoints stay `NOT_STARTED` in the backlog for the next run.

### G8 --- BE repos are supplementary; Swagger is the deployment authority

The backend service repositories (`BE_REPO_ROOTS`) are read-only
enrichment sources for Phase 1b. They must never be used to:

  -----------------------------------------------------------------------
  Forbidden use                                  Reason
  ---------------------------------------------- ------------------------
  Claim an endpoint is live because a controller Source may be unreleased
  action exists in source                        or unrouted

  Add a KEY to `TO_AUTOMATE` that is absent from Only Swagger-confirmed
  the Phase 1 Swagger catalog                    endpoints are
                                                 automatable

  Assert a response field that is in a DTO class Swagger is the contract;
  but absent from the Swagger schema             undocumented fields must
                                                 be flagged `SWAGGER_GAP`

  Replace Phase 1 Swagger harvesting for any     Swagger reflects what is
  service                                        actually deployed and
                                                 reachable

  Treat BE controller unit test scenarios as     Those tests mock the
  passing integration evidence                   service layer and do not
                                                 run real HTTP or auth
  -----------------------------------------------------------------------

A `BE_ONLY` endpoint found in Phase 1b must be recorded in the
enrichment file with a note to revisit once it appears in Swagger, and
must not appear in any other artifact.

### G9 --- Developer tests never count as API automation coverage

Developer unit/integration tests from any backend repository
(`SettingsService`, `OrderService`, `InventoryService`,
`peaklogix-core-service`, or any other `BE_REPO_ROOTS` entry)
are scenario intelligence only. Their existence, pass status, or
scenario count must never increase the API automation coverage numerator.
Only qualifying tests under `AutomationRepo`/`TEST_ROOTS` count.

### G10 --- Backend repositories are read-only fresh-clone baselines

All backend repositories (`BE_REPO_ROOTS`) were freshly cloned for this
automation initiative and are reference baselines. No phase may modify
them. Before completing a Phase 4 batch, verify that all intended code
changes are confined to `AutomationRepo` and generated `api-coverage`
artifacts. Report any unexpected backend-repo modification as a blocker
rather than silently keeping it.

### G11 --- Every applicable developer scenario must be accounted for

Every developer unit/integration test scenario discovered and classified
during Phase 1b for a Swagger-confirmed `KEY` must be accounted for
before that endpoint can be considered complete for the current
automation scope.

Each discovered scenario must have exactly one disposition:

  -----------------------------------------------------------------------
  Disposition                         Requirement
  ----------------------------------- -----------------------------------
  `COVERED`                           Scenario is independently
                                      implemented and executed through
                                      the deployed HTTP API by an
                                      AutomationRepo test.

  `ALREADY_COVERED`                   Existing AutomationRepo API test
                                      already covers the same externally
                                      observable behavior.

  `NOT_APPLICABLE`                    Scenario is internal-only and has
                                      no meaningful externally observable
                                      API behavior; explicit reason
                                      required.

  `BLOCKED`                           Scenario is API-applicable but
                                      cannot currently be automated;
                                      explicit blocker required in
                                      backlog/matrix.

  `CONTRACT_DRIFT`                    Scenario conflicts with Swagger;
                                      drift evidence must be recorded and
                                      Swagger remains authoritative.
  -----------------------------------------------------------------------

No developer-derived scenario may be silently ignored.

Before an endpoint can be marked `DONE`, all developer-derived scenarios
for its KEY must be reconciled and no scenario may remain `PENDING` or
unclassified. If an applicable scenario remains unaccounted for, the
endpoint must remain `PARTIAL` or `BLOCKED`.

This gate does **not** mean every developer unit test must become an API
test. Internal-only tests may be `NOT_APPLICABLE` with a concrete
reason. Developer tests remain scenario intelligence only and never
contribute directly to the API automation coverage numerator under G9.

### G12 --- Quality is non-negotiable; optimize execution, not coverage

Cost/token optimization MUST come only from reducing redundant analysis,
duplicate file reads, unnecessary global rescans, repeated reporting,
and avoidable test executions.

It MUST NOT reduce or weaken:

- Required H + S scenarios
- Applicable P / N / B / V / C / A / X scenarios
- Developer-test scenario reconciliation
- Swagger contract validation
- Backend implementation evidence where required
- Positive, negative, validation, boundary, auth, conflict, and
  state-transition coverage where applicable
- Request and response assertions
- Response schema/body assertions
- Persistence/state verification
- Real prerequisite/test-data resolution
- Test isolation
- Setup and cleanup
- Cleanup verification
- Existing framework conventions and code quality
- Actual pytest execution
- Coverage reconciliation

NEVER target an artificial maximum number of tests per API.

The required scenarios determine the test count.

If an endpoint requires 3 tests, write 3.
If it requires 8, 12, or more tests for complete coverage, write them all.

Never merge, remove, weaken, or skip a valid scenario solely to save
tokens, execution time, or cost.

**Optimize HOW the work is performed, not WHAT is tested.**


### G13 --- Mandatory scenarios must execute before AUTOMATED_VERIFIED

A test existing in AutomationRepo is not sufficient to classify an endpoint
as AUTOMATED_VERIFIED when a mandatory scenario was skipped or not executed.

For an endpoint to become AUTOMATED_VERIFIED:

- H must execute and pass
- S must execute and pass
- required applicable negative scenarios must execute and pass
- applicable setup/state/cleanup verification must execute successfully
- no mandatory scenario may remain skipped because of missing prerequisite data,
  environment limitations, auth, dependency, or unresolved contract behavior

If a mandatory scenario cannot execute:

- keep the endpoint PARTIAL or BLOCKED as appropriate
- record the exact reason
- do not increase the automated coverage numerator for that endpoint

A pytest SKIP is acceptable for accurately reporting an environment or
test-data limitation, but it MUST NOT be converted into verified API coverage.

Optional or environment-specific scenarios may be skipped only when they are
genuinely non-mandatory and the reason is documented.

Never weaken, remove, or reclassify a mandatory scenario merely to make the
endpoint qualify as AUTOMATED_VERIFIED.