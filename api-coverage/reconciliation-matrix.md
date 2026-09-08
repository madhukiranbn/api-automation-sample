# Phase 3.5 Reconciliation Matrix (Playbook V4)

_Run date: 2026-08-10_

Reconciles the Phase 1 Swagger catalog (248 canonical endpoints) against the Phase 2 direct
source scan (121 resolved test KEYs) using CANONICAL_KEY, with OPERATION_FINGERPRINT used only
for route-migration / duplicate detection. No files are created, deleted, or modified during
reconciliation (V4 gates G3-G7).

## Inputs (this run)

| Source | Count |
|--------|-------|
| Swagger canonical endpoints (settings 106 + bulkpro 6 + order 27 + inventory 109) | 248 |
| Resolved test KEYs (direct scan of tests/ + test_data/) | 121 |
| COVERED (EXACT_EXISTING, meaningful) | 111 |
| PARTIAL_MATCH (TO_STRENGTHEN) | 5 |
| UNMATCHED_SWAGGER (GENUINE_NEW candidates) | 132 |
| UNMATCHED_EXISTING | 0 (all test KEYs reconcile to a Swagger route or are auth/negative-literal, excluded) |
| FLAGGED_FOR_DELETION | 0 |

## 9.1 EXACT_EXISTING (method + canonical route match) — 111

All 111 COVERED endpoints matched a Swagger operation on `METHOD|canonical_path` (with the
`/api` base-path alias applied for BulkPro proxy routes). Coverage evaluated only; no changes.

## 9.2 ROUTE_CHANGED_EXISTING (route differs, fingerprint matches) — 0

No mature test resolved to a route absent from Swagger this run. The V3 reconciliation already
aligned the BulkPro-vs-settings service-label difference by joining service-agnostically on
`METHOD|normalized_path`, so no route-migration is outstanding. (The order/bulkpro routes that
appeared migrated in the first V3 raw pass were confirmed-removed earlier via human approval and
recorded in `deletions-confirmed.md`; they are not re-flagged.)

## 9.3 ROUTE_AND_CONTRACT_CHANGED — 0

None detected. A future run compares the current Swagger snapshot against
`catalog/history/` to surface `CONTRACT_CHANGED` (same route, changed schema).

## 9.4 GENERATED_DUPLICATE — see duplicate-review-2026-08-10.md

The repository's own inventory summary reports 59 endpoints mapped by 2+ test files (e.g. the
`test_get_*` vs `test_*_get` naming pairs). These are pre-existing mature duplicates, NOT created
by this playbook. Per V4 rule 9.4 they are NOT removed automatically: each requires (1) verify
mature mapping, (2) execute, (3) inspect for a unique valid scenario, (4) migrate useful scenarios,
(5) human confirmation before removal. They are listed in `duplicate-review-2026-08-10.md` for
owner review. No duplicate was removed in this run.

## 9.5 GENUINE_NEW_API (no equivalent existing automation) — 132

Eligible for Phase 4. The first V4 validation run selects only 3 (gate G13), preferring one
simple GET, one GET-with-params, and one safe mutating API. Selected:

| # | CANONICAL_KEY | Type | Contract source | Reconciliation |
|---|---------------|------|-----------------|----------------|
| 1 | settings\|GET\|/api/settings/workstations/bulk-zone/available | simple GET | Swagger 200 `AvailableZoneItemIReadOnlyListApiResponse` (observed) | GENUINE_NEW - no existing test resolves here |
| 2 | inventory\|GET\|/api/common/searchitem | GET with params | Observed live response (no Swagger schema) | GENUINE_NEW - distinct from /api/common/* lookups already automated |
| 3 | inventory\|POST\|/api/common/warehouse (+ DELETE inverse) | safe mutating | Observed POST/GET/DELETE lifecycle | GENUINE_NEW - safe owned-resource CRUD proven live |

## 9.6 NEEDS_HUMAN_REVIEW — 0 in the selected batch

No ambiguous mapping among the 3 selected. (The broader 132 UNMATCHED_SWAGGER set will be worked
in later small batches; any ambiguous ones will be marked `[?]` in the backlog.)

## Deletion model status (Section 10)

- CONFIRMED_OBSOLETE this run: 0 new (the 15 order/bulkpro tests removed in an earlier V3 run were
  human-confirmed and logged in `deletions-confirmed.md`).
- No mature test was automatically deleted.
