# Automation Backlog

_Last updated: 2026-08-11 (V4.1 Inventory Batch 4 — 5 ops AUTOMATED_VERIFIED)_

## Batch status key
- [ ] NOT_STARTED - in the backlog, not yet picked up
- [~] IN_PROGRESS - currently being automated in this run
- [x] DONE - test file committed and passing
- [p] PARTIAL - meaningful coverage exists but completeness gate not fully satisfied
- [!] BLOCKED - cannot automate; reason recorded

## Service: settings

| # | Key | Priority | Batch | Status | Test File | Blocked Reason |
|---|-----|----------|-------|--------|-----------|----------------|
| 1 | settings\|DELETE\|/api/global-config/workstations/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 2 | settings\|DELETE\|/api/settings/lookup/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 3 | settings\|DELETE\|/api/settings/workstations/apps/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 4 | settings\|DELETE\|/api/settings/workstations/bulk-zone | HIGH | - | [ ] NOT_STARTED |  |  |
| 5 | settings\|DELETE\|/api/settings/workstations/bulk-zone/bulk | HIGH | - | [ ] NOT_STARTED |  |  |
| 6 | settings\|GET\|/ | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 7 | settings\|GET\|/api/global-config/workstations/{id}/apps | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 8 | settings\|GET\|/api/global-config/workstations/{id}/default-app | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 9 | settings\|GET\|/api/globalconfig/applicense | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 10 | settings\|GET\|/api/globalconfig/appnamebyworkstation | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 11 | settings\|GET\|/api/globalconfig/menu | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 12 | settings\|GET\|/api/globalconfig/workstationapp | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 13 | settings\|GET\|/api/globalconfig/workstationdefaultapp | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 14 | settings\|GET\|/api/settings/applications | MEDIUM (strengthen) | - | [ ] NOT_STARTED |  |  |
| 15 | settings\|GET\|/api/settings/gridviews/{id}/columns | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 16 | settings\|GET\|/api/settings/params | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 17 | settings\|GET\|/api/settings/workstations/bulk-zone | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 18 | settings\|GET\|/api/settings/workstations/bulk-zone/available | MEDIUM | V4-first-run | [x] DONE | tests/settings_service/test_bulk_zone_available_get_api.py |  |
| 19 | settings\|GET\|/api/workstations/by-code/{id}/logixpro-context | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 20 | settings\|POST\|/api/global-config/workstations/{id}/apps | HIGH | - | [ ] NOT_STARTED |  |  |
| 21 | settings\|POST\|/api/global-config/workstations/{id}/default-app | HIGH | - | [ ] NOT_STARTED |  |  |
| 22 | settings\|POST\|/api/globalconfig/workstationapp | HIGH | - | [ ] NOT_STARTED |  |  |
| 23 | settings\|POST\|/api/globalconfig/workstationdefaultapp | HIGH | - | [ ] NOT_STARTED |  |  |
| 24 | settings\|POST\|/api/globalconfig/workstationdefaultapp/delete | HIGH | - | [ ] NOT_STARTED |  |  |
| 25 | settings\|POST\|/api/settings/printers/service/restart | HIGH | - | [ ] NOT_STARTED |  |  |
| 26 | settings\|POST\|/api/settings/printers/service/start | HIGH | - | [ ] NOT_STARTED |  |  |
| 27 | settings\|POST\|/api/settings/printers/service/stop | HIGH | - | [ ] NOT_STARTED |  |  |
| 28 | settings\|POST\|/api/settings/workstations/apps/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 29 | settings\|POST\|/api/settings/workstations/bulk-zone | HIGH | - | [ ] NOT_STARTED |  |  |
| 30 | settings\|POST\|/api/settings/workstations/bulk-zone/bulk | HIGH | - | [ ] NOT_STARTED |  |  |
| 31 | settings\|POST\|/api/settings/workstations/bulk-zones | HIGH | - | [ ] NOT_STARTED |  |  |
| 32 | settings\|PUT\|/api/settings/applications/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 33 | settings\|PUT\|/api/settings/lookup/{id}/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 34 | settings\|PUT\|/api/settings/params/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 35 | settings\|PUT\|/api/settings/system/field-name-mapping | HIGH | - | [ ] NOT_STARTED |  |  |
| 36 | settings\|PUT\|/api/settings/system/field-name-mapping/reset-to-default | HIGH | - | [ ] NOT_STARTED |  |  |
| 37 | settings\|PUT\|/api/settings/workstations | HIGH | - | [ ] NOT_STARTED |  |  |
| 38 | settings\|PUT\|/api/settings/workstations/apps | HIGH | - | [ ] NOT_STARTED |  |  |
| 39 | settings\|PUT\|/api/settings/workstations/bulk-zone | HIGH | - | [ ] NOT_STARTED |  |  |

## Service: order

| # | Key | Priority | Batch | Status | Test File | Blocked Reason |
|---|-----|----------|-------|--------|-----------|----------------|
| 1 | order\|DELETE\|/api/orders/bulk-delete | HIGH | - | [ ] NOT_STARTED |  |  |
| 2 | order\|DELETE\|/api/orders/ordermanager/temp | HIGH | - | [ ] NOT_STARTED |  |  |
| 3 | order\|DELETE\|/api/orders/{id}/lines/bulk | MEDIUM (strengthen) | - | [ ] NOT_STARTED |  |  |
| 4 | order\|DELETE\|/api/orders/{id}/lines/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 5 | order\|GET\|/ | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 6 | order\|GET\|/api/admin/locasscounttable | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 7 | order\|GET\|/api/admin/locassputawaytable | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 8 | order\|GET\|/api/admin/locationassignmentpick | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 9 | order\|GET\|/api/orders/ordermanager/tempdtnew | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 10 | order\|GET\|/api/orders/ordermanager/userfielddata | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 11 | order\|PATCH\|/api/orders/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 12 | order\|POST\|/api/orders/ordermanager/ottemp | HIGH | - | [ ] NOT_STARTED |  |  |
| 13 | order\|POST\|/api/orders/ordermanager/tempdata | HIGH | - | [ ] NOT_STARTED |  |  |
| 14 | order\|POST\|/api/orders/release | MEDIUM (strengthen) | - | [ ] NOT_STARTED |  |  |
| 15 | order\|PUT\|/api/orders/bulk-release | HIGH | - | [ ] NOT_STARTED |  |  |
| 16 | order\|PUT\|/api/orders/ordermanager/order | HIGH | - | [ ] NOT_STARTED |  |  |
| 17 | order\|PUT\|/api/orders/ordermanager/userfielddata | HIGH | - | [ ] NOT_STARTED |  |  |

## Service: inventory

| # | Key | Priority | Batch | Status | Test File | Blocked Reason |
|---|-----|----------|-------|--------|-----------|----------------|
| 1 | inventory\|DELETE\|/api/admin/inventorymap | HIGH | - | [ ] NOT_STARTED |  |  |
| 2 | inventory\|DELETE\|/api/admin/inventorymap/location | HIGH | - | [ ] NOT_STARTED |  |  |
| 3 | inventory\|DELETE\|/api/admin/inventorymap/storagebins/{id}/zone/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 4 | inventory\|DELETE\|/api/common/cellsize | HIGH | V4.1-inv-b1 | [x] DONE | tests/inventory_service/test_common_cellsize_crud_api.py |  |
| 5 | inventory\|DELETE\|/api/common/unitofmeasure | HIGH | V4.1-inv-b1 | [!] BLOCKED |  | POST /api/common/unitofmeasure returns HTTP 500 on QA; DELETE depends on POST-created resource |
| 6 | inventory\|DELETE\|/api/common/velocitycode | HIGH | V4.1-inv-b1 | [x] DONE | tests/inventory_service/test_common_velocitycode_crud_api.py |  |
| 7 | inventory\|DELETE\|/api/common/warehouse | HIGH | V4-first-run | [x] DONE | tests/inventory_service/test_common_warehouse_crud_api.py |  |
| 8 | inventory\|DELETE\|/api/inventory/location-names/{id} | HIGH | V4.1-inv-b3 | [x] DONE | tests/inventory_service/test_inventory_location_names_api.py |  |
| 9 | inventory\|DELETE\|/api/inventory/locations/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 10 | inventory\|DELETE\|/api/inventory/lookups/lookup/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 11 | inventory\|DELETE\|/api/inventory/zones/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 12 | inventory\|DELETE\|/api/productimages/clearitemproductimage/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 13 | inventory\|GET\|/ | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 14 | inventory\|GET\|/api/admin/inventorymap | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 15 | inventory\|GET\|/api/admin/itemdetail | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 16 | inventory\|GET\|/api/admin/locationzonetypeaheadinventorymap | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 17 | inventory\|GET\|/api/admin/typeaheadinventorymap | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 18 | inventory\|GET\|/api/common/adjustquantity | MEDIUM | V4.1-inv-b2 | [p] PARTIAL | tests/inventory_service/test_common_adjustquantity_get_api.py | MapID filter not covered — no safe data source |
| 19 | inventory\|GET\|/api/common/lookup/warehouses | MEDIUM | V4.1-inv-b2 | [!] BLOCKED |  | QA API requires tenantId; Swagger says optional. Cannot safely derive tenantId. No placeholder test file created (rule: BLOCKED ops → backlog only). |
| 20 | inventory\|GET\|/api/common/searchitem | MEDIUM | V4-first-run | [p] PARTIAL | tests/inventory_service/test_common_searchitem_get_api.py | ItemNumber covered; BeginItem/IsEqual/ItemIds/TenantId not verified |
| 21 | inventory\|GET\|/api/common/userfieldtypeahead | MEDIUM | V4.1-inv-b1 | [p] PARTIAL | tests/inventory_service/test_common_userfieldtypeahead_get_api.py | UFs param covered; Value prefix filter skipped (no QA data) |
| 22 | inventory\|GET\|/api/inventory/internal/items/reel-tracked | MEDIUM | V4.1-inv-b1 | [x] DONE | tests/inventory_service/test_internal_reel_tracked_get_api.py |  |
| 23 | inventory\|GET\|/api/inventory/items/{id} | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 24 | inventory\|GET\|/api/inventory/layouts/container/{id}/zone/{id} | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 25 | inventory\|GET\|/api/inventory/location-names | MEDIUM | V4.1-inv-b3 | [x] DONE | tests/inventory_service/test_inventory_location_names_api.py |  |
| 26 | inventory\|GET\|/api/inventory/location-names/{id} | MEDIUM | V4.1-inv-b4 | [x] DONE | tests/inventory_service/test_inventory_location_name_by_id_get_api.py |  |
| 27 | inventory\|GET\|/api/inventory/locations | MEDIUM | V4.1-inv-b3 | [x] DONE | tests/inventory_service/test_inventory_locations_get_api.py |  |
| 28 | inventory\|GET\|/api/inventory/locations/by-code/{id} | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 29 | inventory\|GET\|/api/inventory/locations/by-zone/{id} | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 30 | inventory\|GET\|/api/inventory/locations/locationbegin | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 31 | inventory\|GET\|/api/inventory/locations/locationend | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 32 | inventory\|GET\|/api/inventory/locations/{id} | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 33 | inventory\|GET\|/api/inventory/lookups/lookup/{id} | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 34 | inventory\|GET\|/api/inventory/storage-containers/validate/{id}/zone/{id} | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 35 | inventory\|GET\|/api/inventory/zones | MEDIUM | V4.1-inv-b4 | [x] DONE | tests/inventory_service/test_inventory_zones_get_api.py |  |
| 36 | inventory\|GET\|/api/inventory/zones/by-code/{id} | MEDIUM | V4.1-inv-b4 | [x] DONE | tests/inventory_service/test_inventory_zones_get_api.py |  |
| 37 | inventory\|GET\|/api/inventory/zones/carousel-zones | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 38 | inventory\|GET\|/api/inventory/zones/locationnamezone | MEDIUM | V4.1-inv-b4 | [x] DONE | tests/inventory_service/test_inventory_zones_locationnamezone_get_api.py |  |
| 39 | inventory\|GET\|/api/inventory/zones/{id} | MEDIUM | V4.1-inv-b4 | [x] DONE | tests/inventory_service/test_inventory_zones_get_api.py |  |
| 40 | inventory\|GET\|/api/layouts | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 41 | inventory\|GET\|/api/layouts/{id}/bincells | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 42 | inventory\|GET\|/api/productimages/findproductimageitems/{id} | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 43 | inventory\|GET\|/api/productimages/getimagedata/{id} | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 44 | inventory\|GET\|/api/productimages/getitemnumbersusingsameimage/{id} | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 45 | inventory\|GET\|/api/productimages/getproductimagebyid/{id} | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 46 | inventory\|GET\|/api/productimages/getproductimagebyitemnumber/{id} | MEDIUM | - | [ ] NOT_STARTED |  |  |
| 47 | inventory\|GET\|/api/zones/carouselzones | MEDIUM | V4.1-inv-b3 | [x] DONE | tests/inventory_service/test_legacy_carousel_zones_get_api.py |  |
| 48 | inventory\|POST\|/api/admin/duplicateitem | HIGH | - | [ ] NOT_STARTED |  |  |
| 49 | inventory\|POST\|/api/admin/inventorymap | HIGH | - | [ ] NOT_STARTED |  |  |
| 50 | inventory\|POST\|/api/common/category | HIGH | - | [ ] NOT_STARTED |  |  |
| 51 | inventory\|POST\|/api/common/cellsize | HIGH | V4.1-inv-b1 | [x] DONE | tests/inventory_service/test_common_cellsize_crud_api.py |  |
| 52 | inventory\|POST\|/api/common/scancodetype | HIGH | - | [ ] NOT_STARTED |  |  |
| 53 | inventory\|POST\|/api/common/unitofmeasure | HIGH | V4.1-inv-b1 | [!] BLOCKED |  | QA API returns HTTP 500 on POST. No test file created (rule: BLOCKED ops → backlog only). |
| 54 | inventory\|POST\|/api/common/velocitycode | HIGH | V4.1-inv-b1 | [x] DONE | tests/inventory_service/test_common_velocitycode_crud_api.py |  |
| 55 | inventory\|POST\|/api/common/warehouse | HIGH | V4-first-run | [x] DONE | tests/inventory_service/test_common_warehouse_crud_api.py |  |
| 56 | inventory\|POST\|/api/inventory/internal/items/availability | HIGH | - | [ ] NOT_STARTED |  |  |
| 57 | inventory\|POST\|/api/inventory/location-names | HIGH | V4.1-inv-b3 | [x] DONE | tests/inventory_service/test_inventory_location_names_api.py | POST returns 201 (Swagger says 200 — contract discrepancy noted) |
| 58 | inventory\|POST\|/api/inventory/locations | HIGH | - | [ ] NOT_STARTED |  |  |
| 59 | inventory\|POST\|/api/inventory/lookups/lookup/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 60 | inventory\|POST\|/api/inventory/zones | HIGH | - | [ ] NOT_STARTED |  |  |
| 61 | inventory\|POST\|/api/productimages/setitemproductimage/{id}/{id}/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 62 | inventory\|POST\|/api/productimages/uploadproductimage/{id}/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 63 | inventory\|PUT\|/api/admin/clearinventorymap | HIGH | - | [ ] NOT_STARTED |  |  |
| 64 | inventory\|PUT\|/api/admin/clearwholelocation | HIGH | - | [ ] NOT_STARTED |  |  |
| 65 | inventory\|PUT\|/api/admin/inventorymap | HIGH | - | [ ] NOT_STARTED |  |  |
| 66 | inventory\|PUT\|/api/admin/inventorymapotquarantine | HIGH | - | [ ] NOT_STARTED |  |  |
| 67 | inventory\|PUT\|/api/admin/inventorymapotunquarantine | HIGH | - | [ ] NOT_STARTED |  |  |
| 68 | inventory\|PUT\|/api/admin/itemquantity | HIGH | - | [ ] NOT_STARTED |  |  |
| 69 | inventory\|PUT\|/api/common/category | HIGH | - | [ ] NOT_STARTED |  |  |
| 70 | inventory\|PUT\|/api/inventory/layouts/container/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 71 | inventory\|PUT\|/api/inventory/location-names/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 72 | inventory\|PUT\|/api/inventory/locations/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 73 | inventory\|PUT\|/api/inventory/lookups/lookup/{id}/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 74 | inventory\|PUT\|/api/inventory/zones/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 75 | inventory\|PUT\|/api/layouts/container/{id} | HIGH | - | [ ] NOT_STARTED |  |  |

## Service: bulkpro

| # | Key | Priority | Batch | Status | Test File | Blocked Reason |
|---|-----|----------|-------|--------|-----------|----------------|
| 1 | bulkpro\|DELETE\|/api/settings/bulkpro/app/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 2 | bulkpro\|DELETE\|/api/settings/bulkpro/config/menus/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 3 | bulkpro\|GET\|/api/settings/bulkpro/app | MEDIUM (strengthen) | - | [ ] NOT_STARTED |  |  |
| 4 | bulkpro\|GET\|/api/settings/bulkpro/config/menus | MEDIUM (strengthen) | - | [ ] NOT_STARTED |  |  |
| 5 | bulkpro\|PUT\|/api/settings/bulkpro/app/{id} | HIGH | - | [ ] NOT_STARTED |  |  |
| 6 | bulkpro\|PUT\|/api/settings/bulkpro/config/menus/{id} | HIGH | - | [ ] NOT_STARTED |  |  |

## Service: auth

_All Swagger endpoints for this service are COVERED or none pending._

## Batch log

| Batch | Run Date | Keys Targeted | Keys Completed | Keys Blocked |
|-------|----------|---------------|----------------|--------------|
| V4-first-run | 2026-08-10 | 4 (3 canonical + 1 shared DELETE) | 4 | 0 |
| V4.1-inv-b1 | 2026-08-10 | 8 Swagger ops (GET userfieldtypeahead, GET reel-tracked, POST cellsize, DELETE cellsize, POST velocitycode, DELETE velocitycode, POST unitofmeasure, DELETE unitofmeasure) | 5 AUTOMATED_VERIFIED (GET reel-tracked, POST cellsize, DELETE cellsize, POST velocitycode, DELETE velocitycode), 1 PARTIAL (GET userfieldtypeahead) | 2 BLOCKED (POST unitofmeasure — API 500; DELETE unitofmeasure — depends on blocked POST) |
| V4.1-inv-b2 | 2026-08-11 | 5 Inventory ops | 2 AUTOMATED_VERIFIED (descriptionbyitem, itemnumber), 2 PARTIAL (adjustquantity, location) | 1 (GET lookup/warehouses — tenantId required) |
| V4.1-inv-b3 | 2026-08-11 | 5 Swagger ops (GET location-names, POST location-names, DELETE location-names/{id}, GET locations, GET carouselzones) | 5 AUTOMATED_VERIFIED (all 5) | 0 |
| V4.1-inv-b4 | 2026-08-11 | 5 Swagger ops (GET zones, GET zones/{id}, GET zones/by-code/{id}, GET location-names/{id}, GET zones/locationnamezone) | 5 AUTOMATED_VERIFIED (all 5) | 0 |

## Rules for future batches

> **BLOCKED rule (added 2026-08-11):** If a Swagger operation is determined to be BLOCKED during
> pre-implementation or completeness analysis, and no meaningful executable automation can safely
> be produced, **do NOT create a placeholder or evidence test file**. Record the blocker reason
> in this backlog table (Blocked Reason column) and move on. Placeholder test files for BLOCKED
> operations are wasteful, misleading, and pollute the test suite with non-runnable files.

## Accepted Inventory Baseline (post V4.1 Batch 4 — 2026-08-11)

```
CURRENT_SWAGGER_OPERATIONS = 109
AUTOMATED_VERIFIED         = 26   (+5 from batch 4: GET zones, GET zones/{id},
                                    GET zones/by-code/{id}, GET location-names/{id},
                                    GET zones/locationnamezone)
PARTIAL                    = 4    (searchitem, userfieldtypeahead, adjustquantity, admin/location)
BLOCKED                    = 3    (POST unitofmeasure, DELETE unitofmeasure, GET lookup/warehouses)
NOT_AUTOMATED              = 76   (81 - 5)
──────────────────────────────────
TOTAL                      = 109  ✅

PENDING_WORK = 4 + 3 + 76 = 83
COVERAGE %   = 26 / 109 * 100 = 23.9%
```
