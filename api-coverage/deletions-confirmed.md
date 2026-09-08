# Deletions - Pending Removal / Confirmation Log

_Playbook Phase 4b tracker. Last updated: 2026-08-07_

This file is the authoritative record of tests QUARANTINED for possible removal and the human
confirmations that authorise (or reject) their deletion. **No test file is deleted until a human
records a confirmation here.**

## Status legend

- **QUARANTINED** - marked `@pytest.mark.flagged_for_deletion`; still in the suite; awaiting owner confirmation.
- **CONFIRMED_REMOVE** - owner confirmed the endpoint is genuinely retired; test file may be deleted.
- **KEEP** - owner confirmed the endpoint is valid (Swagger route/base-path differs); remove the marker, do NOT delete.

## Handling rule applied this run

- Auth/token endpoints are **excluded** from flagging entirely (per instruction): the framework
  generates its Bearer token from those endpoints and no Swagger is published for them.
  Excluded keys: `auth|POST|/api/users/login`, `auth|POST|/auth-api/connect/token`,
  `auth|POST|/connect/token`, `bulkpro|POST|/api/login/loginapi`.
- The 14 endpoints below were marked `@pytest.mark.flagged_for_deletion` across 15 test files.
  They are NOT deleted - the two-run rule (playbook G6) is not yet satisfied on this first run.
- Foundational tests (e.g. `POST /api/orders`, used as setup by many order tests) are marked but
  intentionally NOT excluded from the default run, so the suite stays green and dependent tests
  keep working until an owner decides.

## Quarantined endpoints (awaiting confirmation)

| # | Key | Test file(s) | Likely cause | Status | Owner | Decision date |
|---|-----|--------------|--------------|--------|-------|---------------|
| 1 | bulkpro\|DELETE\|/api/settings/bulkpro/app | test_bulkpro_app_delete_api.py | Proxy path `/api/settings/bulkpro/App/{id}` vs settings-service controller route | QUARANTINED | BulkPro API owner | |
| 2 | bulkpro\|GET\|/api/settings/bulkpro/config/params | test_bulkpro_params_get_api.py | Proxy path differs from settings-service `/api/settings/params/...` | QUARANTINED | BulkPro API owner | |
| 3 | bulkpro\|PUT\|/api/settings/bulkpro/config/params/{id} | test_bulkpro_params_put_api.py | Proxy path differs from settings-service `/api/settings/params/{name}` | QUARANTINED | BulkPro API owner | |
| 4 | order\|DELETE\|/api/orders/{id} | test_delete_order_api.py | Order dev-Swagger publishes only `PATCH /api/orders/{id}`; DELETE-by-id route differs | QUARANTINED | Order API owner | |
| 5 | order\|GET\|/api/orderlines | test_get_orderlines_api.py | Route not in order dev-Swagger (lines are under `/api/orders/{id}/lines`) | QUARANTINED | Order API owner | |
| 6 | order\|GET\|/api/orders | test_get_orders_filter_api.py | Order dev-Swagger publishes list as `GET /api/v2/orders`, not `/api/orders` | QUARANTINED | Order API owner | |
| 7 | order\|GET\|/api/orders/{id} | test_get_order_by_id_api.py | GET-by-id route differs from published order routes | QUARANTINED | Order API owner | |
| 8 | order\|GET\|/api/orders/{id}/history | test_get_order_history_api.py | History route not in order dev-Swagger | QUARANTINED | Order API owner | |
| 9 | order\|GET\|/api/orders/{id}/lines | test_get_order_lines_by_order_id_api.py | Lines-by-order route differs from published routes | QUARANTINED | Order API owner | |
| 10 | order\|POST\|/api/orders | test_create_order_api.py, test_order_filters_smoke.py | Create route differs; foundational setup - NOT excluded from run | QUARANTINED | Order API owner | |
| 11 | order\|POST\|/api/orders/{id}/lines | test_add_order_line_api.py | Add-line route differs from published routes | QUARANTINED | Order API owner | |
| 12 | order\|PUT\|/api/orders/{id} | test_update_order_api.py | Update route differs; dev-Swagger uses PATCH | QUARANTINED | Order API owner | |
| 13 | order\|PUT\|/api/orders/{id}/lines/{id}/status | test_update_order_line_status_api.py | Line-status route not in order dev-Swagger | QUARANTINED | Order API owner | |
| 14 | order\|PUT\|/api/orders/{id}/status | test_update_order_status_api.py | Order-status route not in order dev-Swagger | QUARANTINED | Order API owner | |

## IMPORTANT - these are most likely KEEP, not REMOVE

The order and bulkpro entries above are almost certainly **valid endpoints** whose dev-Swagger
route templates simply differ from the routes the tests construct (versioning such as
`/api/v2/orders`, PATCH-vs-PUT, or proxy base paths). They are flagged only because they did not
match the current dev-Swagger literally. The correct next action is for the API owners to confirm
the live route, after which either:
- the endpoint KEY is aligned and the test moves back to COVERED (remove the marker -> KEEP), or
- if the endpoint is genuinely retired and a second run also shows it absent (two-run rule G6),
  the test is deleted and recorded as CONFIRMED_REMOVE here.

## Confirmations log

Human confirmation received 2026-08-07: proceed with deletion of all 15 flagged test files
(3 BulkPro + 11 Order). Files removed from the repository.

| Date | Key | Decision | Confirmed by | Notes |
|------|-----|----------|--------------|-------|
| 2026-08-07 | bulkpro\|DELETE\|/api/settings/bulkpro/app | CONFIRMED_REMOVE | user | test_bulkpro_app_delete_api.py deleted |
| 2026-08-07 | bulkpro\|GET\|/api/settings/bulkpro/config/params | CONFIRMED_REMOVE | user | test_bulkpro_params_get_api.py deleted |
| 2026-08-07 | bulkpro\|PUT\|/api/settings/bulkpro/config/params/{id} | CONFIRMED_REMOVE | user | test_bulkpro_params_put_api.py deleted |
| 2026-08-07 | order\|POST\|/api/orders/{id}/lines | CONFIRMED_REMOVE | user | test_add_order_line_api.py deleted |
| 2026-08-07 | order\|POST\|/api/orders | CONFIRMED_REMOVE | user | test_create_order_api.py + test_order_filters_smoke.py deleted |
| 2026-08-07 | order\|DELETE\|/api/orders/{id} | CONFIRMED_REMOVE | user | test_delete_order_api.py deleted |
| 2026-08-07 | order\|GET\|/api/orders/{id} | CONFIRMED_REMOVE | user | test_get_order_by_id_api.py deleted |
| 2026-08-07 | order\|GET\|/api/orders/{id}/history | CONFIRMED_REMOVE | user | test_get_order_history_api.py deleted |
| 2026-08-07 | order\|GET\|/api/orders/{id}/lines | CONFIRMED_REMOVE | user | test_get_order_lines_by_order_id_api.py deleted |
| 2026-08-07 | order\|GET\|/api/orderlines | CONFIRMED_REMOVE | user | test_get_orderlines_api.py deleted |
| 2026-08-07 | order\|GET\|/api/orders | CONFIRMED_REMOVE | user | test_get_orders_filter_api.py deleted |
| 2026-08-07 | order\|PUT\|/api/orders/{id} | CONFIRMED_REMOVE | user | test_update_order_api.py deleted |
| 2026-08-07 | order\|PUT\|/api/orders/{id}/lines/{id}/status | CONFIRMED_REMOVE | user | test_update_order_line_status_api.py deleted |
| 2026-08-07 | order\|PUT\|/api/orders/{id}/status | CONFIRMED_REMOVE | user | test_update_order_status_api.py deleted |

### Deleted test files (15)

```
tests/bulkpro_service/test_bulkpro_app_delete_api.py
tests/bulkpro_service/test_bulkpro_params_get_api.py
tests/bulkpro_service/test_bulkpro_params_put_api.py
tests/order_service/test_add_order_line_api.py
tests/order_service/test_create_order_api.py
tests/order_service/test_delete_order_api.py
tests/order_service/test_get_order_by_id_api.py
tests/order_service/test_get_order_history_api.py
tests/order_service/test_get_order_lines_by_order_id_api.py
tests/order_service/test_get_orderlines_api.py
tests/order_service/test_get_orders_filter_api.py
tests/order_service/test_order_filters_smoke.py
tests/order_service/test_update_order_api.py
tests/order_service/test_update_order_line_status_api.py
tests/order_service/test_update_order_status_api.py
```

## How to run the suite excluding quarantined tests

```powershell
# Default run still includes them (suite stays green):
python -m pytest tests -v

# To run WITHOUT the quarantined endpoints:
python -m pytest tests -v -m "not flagged_for_deletion"

# To review ONLY the quarantined endpoints:
python -m pytest tests -v -m flagged_for_deletion
```
