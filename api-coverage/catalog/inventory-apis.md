# API Catalog - inventory service

- Generated: 2026-08-10
- Source: https://pickpro-inventory-service-dev.azurewebsites.net/swagger/v1/swagger.json (dev)
- Operation count (catalog): 109

Every endpoint has a stable KEY: `<service>|<METHOD>|<normalized_path>`.

## Common

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/Common/AdjustQuantity | Returns quantity-adjustment display data | Bearer |  | inventory\|GET\|/api/common/adjustquantity |
| 2 | GET | /api/Common/adjustquantityreason | Returns up to 20 active adjustment reaso | Bearer |  | inventory\|GET\|/api/common/adjustquantityreason |
| 3 | GET | /api/Common/categories | Returns all active inventory categories  | Bearer |  | inventory\|GET\|/api/common/categories |
| 4 | POST | /api/Common/category | Creates (upserts) a category and optiona | Bearer |  | inventory\|POST\|/api/common/category |
| 5 | PUT | /api/Common/category | Inserts a new category when OldCategory  | Bearer |  | inventory\|PUT\|/api/common/category |
| 6 | DELETE | /api/Common/cellsize | Soft-deletes a cell size identified by i | Bearer |  | inventory\|DELETE\|/api/common/cellsize |
| 7 | GET | /api/Common/cellsize | Returns all active cell sizes as a list  | Bearer |  | inventory\|GET\|/api/common/cellsize |
| 8 | POST | /api/Common/cellsize | Inserts a new cell size when OldCell is  | Bearer |  | inventory\|POST\|/api/common/cellsize |
| 9 | GET | /api/Common/lookup/warehouses | Returns active warehouses optionally fil | Bearer |  | inventory\|GET\|/api/common/lookup/warehouses |
| 10 | POST | /api/Common/scancodetype | Inserts a new scan code type when OldSca | Bearer |  | inventory\|POST\|/api/common/scancodetype |
| 11 | GET | /api/Common/scancodetypes | Returns all active scan code types as a  | Bearer |  | inventory\|GET\|/api/common/scancodetypes |
| 12 | GET | /api/Common/searchitem | Typeahead item search by item number, be | Bearer |  | inventory\|GET\|/api/common/searchitem |
| 13 | DELETE | /api/Common/unitofmeasure | Soft-deletes a unit of measure identifie | Bearer |  | inventory\|DELETE\|/api/common/unitofmeasure |
| 14 | GET | /api/Common/unitofmeasure | Returns all active units of measure as a | Bearer |  | inventory\|GET\|/api/common/unitofmeasure |
| 15 | POST | /api/Common/unitofmeasure | Inserts a new unit of measure when OldVa | Bearer |  | inventory\|POST\|/api/common/unitofmeasure |
| 16 | GET | /api/Common/userfieldtypeahead | Returns up to 20 distinct user-field val | Bearer |  | inventory\|GET\|/api/common/userfieldtypeahead |
| 17 | DELETE | /api/Common/velocitycode | Soft-deletes a velocity code identified  | Bearer |  | inventory\|DELETE\|/api/common/velocitycode |
| 18 | GET | /api/Common/velocitycode | Returns all active velocity codes as a f | Bearer |  | inventory\|GET\|/api/common/velocitycode |
| 19 | POST | /api/Common/velocitycode | Inserts a new velocity code when OldVelo | Bearer |  | inventory\|POST\|/api/common/velocitycode |
| 20 | DELETE | /api/Common/warehouse | Soft-deletes the warehouse identified by | Bearer |  | inventory\|DELETE\|/api/common/warehouse |
| 21 | POST | /api/Common/warehouse | Inserts a new warehouse when OldWarehous | Bearer |  | inventory\|POST\|/api/common/warehouse |
| 22 | GET | /api/Common/warehouses | Returns all active warehouses as a flat  | Bearer |  | inventory\|GET\|/api/common/warehouses |

<details><summary>inventory|GET|/api/common/adjustquantity - full contract</summary>

_Returns quantity-adjustment display data for a single inventory map row identified by MapID._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| MapID | integer |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/common/adjustquantityreason - full contract</summary>

_Returns up to 20 active adjustment reason strings, optionally filtered by substring search._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| Reason | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/common/categories - full contract</summary>

_Returns all active inventory categories as a flat list of {Category, SubCategory} pairs._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/common/category - full contract</summary>

_Creates (upserts) a category and optional sub-category via the legacy POST contract._

**Request**

Path params: none

Query params: none

Body: `CreateCategoryLegacyRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| category | string |  | yes |  |  |
| subCategory | string |  | yes |  |  |
| username | string |  | yes |  |  |
| wsid | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|PUT|/api/common/category - full contract</summary>

_Inserts a new category when OldCategory is empty, or renames it when OldCategory is set._

**Request**

Path params: none

Query params: none

Body: `SaveCategoryRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| category | string |  | yes |  |  |
| oldCategory | string |  | yes |  |  |
| subCategory | string |  | yes |  |  |
| oldSubCategory | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|DELETE|/api/common/cellsize - full contract</summary>

_Soft-deletes a cell size identified by its code (Cell query param)._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| Cell | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>inventory|GET|/api/common/cellsize - full contract</summary>

_Returns all active cell sizes as a list of {Cells, CellTypes} pairs._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/common/cellsize - full contract</summary>

_Inserts a new cell size when OldCell is empty, or updates it when OldCell is set._

**Request**

Path params: none

Query params: none

Body: `SaveCellSizeRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| oldCell | string |  | yes |  |  |
| newCell | string |  | yes |  |  |
| cellType | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|GET|/api/common/lookup/warehouses - full contract</summary>

_Returns active warehouses optionally filtered by a comma-separated list of UUIDs.
When ids is omitted or empty the full active list is returned.
Example: GET /api/common/lookup/warehouses?ids=guid1,guid2,guid3_

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ids | string |  | None |  |
| tenantId | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/common/scancodetype - full contract</summary>

_Inserts a new scan code type when OldScanCodeType is empty, or renames it when set._

**Request**

Path params: none

Query params: none

Body: `SaveScanCodeTypeRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| oldScanCodeType | string |  | yes |  |  |
| scanCodeType | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|GET|/api/common/scancodetypes - full contract</summary>

_Returns all active scan code types as a flat list of type strings._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/common/searchitem - full contract</summary>

_Typeahead item search by item number, begin item, or equality filter; supports anonymous access._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ItemNumber | string |  | None |  |
| BeginItem | string |  | None |  |
| IsEqual | boolean |  | None |  |
| ItemIds | string |  | None |  |
| TenantId | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|DELETE|/api/common/unitofmeasure - full contract</summary>

_Soft-deletes a unit of measure identified by its code (NewValue query param)._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| NewValue | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>inventory|GET|/api/common/unitofmeasure - full contract</summary>

_Returns all active units of measure as a flat list of code strings._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/common/unitofmeasure - full contract</summary>

_Inserts a new unit of measure when OldValue is empty, or renames it when OldValue is set._

**Request**

Path params: none

Query params: none

Body: `SaveUnitOfMeasureTypeRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| oldValue | string |  | yes |  |  |
| newValue | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|GET|/api/common/userfieldtypeahead - full contract</summary>

_Returns up to 20 distinct user-field values matching the given prefix for slot UFs (1 or 2)._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| Value | string |  | None |  |
| UFs | integer |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|DELETE|/api/common/velocitycode - full contract</summary>

_Soft-deletes a velocity code identified by its code (Velocity query param)._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| Velocity | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>inventory|GET|/api/common/velocitycode - full contract</summary>

_Returns all active velocity codes as a flat list of code strings._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/common/velocitycode - full contract</summary>

_Inserts a new velocity code when OldVelocity is empty, or renames it when OldVelocity is set._

**Request**

Path params: none

Query params: none

Body: `SaveVelocityCodeRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| oldVelocity | string |  | yes |  |  |
| velocity | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|DELETE|/api/common/warehouse - full contract</summary>

_Soft-deletes the warehouse identified by WarehouseId (preferred) or by Warehouse name._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| Warehouse | string |  | None |  |
| WarehouseId | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>inventory|POST|/api/common/warehouse - full contract</summary>

_Inserts a new warehouse when OldWarehouse is empty, or renames it when OldWarehouse is set._

**Request**

Path params: none

Query params: none

Body: `SaveWarehouseRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| warehouseId | string (uuid) |  | yes |  |  |
| oldWarehouse | string |  | yes |  |  |
| warehouse | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|GET|/api/common/warehouses - full contract</summary>

_Returns all active warehouses as a flat list of {Id, Code, Name} objects._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## Internal

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | POST | /api/inventory/internal/items/availability | Returns tenant-wide availability figures | Bearer |  | inventory\|POST\|/api/inventory/internal/items/availability |
| 2 | GET | /api/inventory/internal/items/reel-tracked | Returns the ItemIds of all active reel-t | Bearer |  | inventory\|GET\|/api/inventory/internal/items/reel-tracked |

<details><summary>inventory|POST|/api/inventory/internal/items/availability - full contract</summary>

_Returns tenant-wide availability figures for the supplied item IDs.
Both quantityOnHand (all non-quarantined stock) and
forwardPickZoneQuantityOnHand (FPZ stock only) are returned per item.
Items with no qualifying stock rows are omitted from the response array.
TenantId is resolved from the JWT bearer token never a query parameter._

**Request**

Path params: none

Query params: none

Body: `GetItemAvailabilityRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| items | array |  | yes |  |  |
| items | array |  | yes |  |  |
| items[].itemId | string (uuid) |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|GET|/api/inventory/internal/items/reel-tracked - full contract</summary>

_Returns the ItemIds of all active reel-tracked items for the caller's tenant.
TenantId is resolved from the JWT bearer token — not accepted as a query parameter._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## Inventory.API

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | / |  | Bearer |  | inventory\|GET\|/ |

<details><summary>inventory|GET|/ - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## InventoryMapAdmin

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | PUT | /api/Admin/clearinventorymap |  | Bearer |  | inventory\|PUT\|/api/admin/clearinventorymap |
| 2 | PUT | /api/Admin/clearwholelocation |  | Bearer |  | inventory\|PUT\|/api/admin/clearwholelocation |
| 3 | POST | /api/Admin/duplicateitem |  | Bearer |  | inventory\|POST\|/api/admin/duplicateitem |
| 4 | DELETE | /api/Admin/inventorymap |  | Bearer |  | inventory\|DELETE\|/api/admin/inventorymap |
| 5 | GET | /api/Admin/inventorymap |  | Bearer |  | inventory\|GET\|/api/admin/inventorymap |
| 6 | POST | /api/Admin/inventorymap |  | Bearer |  | inventory\|POST\|/api/admin/inventorymap |
| 7 | PUT | /api/Admin/inventorymap |  | Bearer |  | inventory\|PUT\|/api/admin/inventorymap |
| 8 | DELETE | /api/Admin/inventorymap/location | Deletes a location-only row (no item/sto | Bearer |  | inventory\|DELETE\|/api/admin/inventorymap/location |
| 9 | DELETE | /api/Admin/inventorymap/storagebins/{binId}/zone/{zone} | Legacy: bin/zone bulk delete. Returns 20 | Bearer |  | inventory\|DELETE\|/api/admin/inventorymap/storagebins/{id}/zone/{id} |
| 10 | PUT | /api/Admin/inventorymapotquarantine |  | Bearer |  | inventory\|PUT\|/api/admin/inventorymapotquarantine |
| 11 | PUT | /api/Admin/inventorymapotUnquarantine |  | Bearer |  | inventory\|PUT\|/api/admin/inventorymapotunquarantine |
| 12 | GET | /api/Admin/itemdetail |  | Bearer |  | inventory\|GET\|/api/admin/itemdetail |
| 13 | PUT | /api/Admin/itemquantity |  | Bearer |  | inventory\|PUT\|/api/admin/itemquantity |
| 14 | GET | /api/Admin/locationzonetypeaheadinventorymap |  | Bearer |  | inventory\|GET\|/api/admin/locationzonetypeaheadinventorymap |
| 15 | GET | /api/Admin/typeaheadinventorymap |  | Bearer |  | inventory\|GET\|/api/admin/typeaheadinventorymap |

<details><summary>inventory|PUT|/api/admin/clearinventorymap - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `DuplicateItemRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| inventoryMapID | integer (int32) |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|PUT|/api/admin/clearwholelocation - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `ClearWholeLocationRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| zone | string |  | yes |  |  |
| carousel | string |  | yes |  |  |
| row | string |  | yes |  |  |
| shelf | string |  | yes |  |  |
| bin | string |  | yes |  |  |
| quant | integer (int32) |  |  |  |  |
| description | string |  | yes |  |  |
| user | string |  | yes |  |  |
| wsid | string |  | yes |  |  |
| dedicated | boolean |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|POST|/api/admin/duplicateitem - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `DuplicateItemRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| inventoryMapID | integer (int32) |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|DELETE|/api/admin/inventorymap - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| InventoryMapID | integer |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>inventory|GET|/api/admin/inventorymap - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| OQA | string |  | None |  |
| searchString | string |  | None |  |
| searchColumn | string |  | None |  |
| sortColumnIndex | integer |  | None |  |
| sRow | integer |  | None |  |
| eRow | integer |  | None |  |
| sortOrder | string |  | None |  |
| sortColumn | string |  | None |  |
| filter | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/admin/inventorymap - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `InsertInventoryMapRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| inventoryMapID | integer (int32) |  | yes |  |  |
| masterInventoryMapID | integer (int32) |  | yes |  |  |
| altLight | integer (int32) |  |  |  |  |
| location | string |  | yes |  |  |
| locationNumber | string |  | yes |  |  |
| warehouse | string |  | yes |  |  |
| warehouseId | string (uuid) |  | yes |  |  |
| zone | string |  | yes |  |  |
| carousel | string |  | yes |  |  |
| row | string |  | yes |  |  |
| shelf | string |  | yes |  |  |
| bin | string |  | yes |  |  |
| item | string |  | yes |  |  |
| maxQuantity | integer (int32) |  |  |  |  |
| minQuantity | integer (int32) |  |  |  |  |
| cell | string |  | yes |  |  |
| velocity | string |  | yes |  |  |
| userField1 | string |  | yes |  |  |
| userField2 | string |  | yes |  |  |
| dateSensitive | boolean |  |  |  |  |
| dedicated | boolean |  |  |  |  |
| laserX | integer (int32) |  |  |  |  |
| laserY | integer (int32) |  |  |  |  |
| masterLocation | boolean |  |  |  |  |
| itemQuantity | integer (int32) |  | yes |  |  |
| serialNumber | string |  | yes |  |  |
| lotNumber | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|PUT|/api/admin/inventorymap - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `InsertInventoryMapRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| inventoryMapID | integer (int32) |  | yes |  |  |
| masterInventoryMapID | integer (int32) |  | yes |  |  |
| altLight | integer (int32) |  |  |  |  |
| location | string |  | yes |  |  |
| locationNumber | string |  | yes |  |  |
| warehouse | string |  | yes |  |  |
| warehouseId | string (uuid) |  | yes |  |  |
| zone | string |  | yes |  |  |
| carousel | string |  | yes |  |  |
| row | string |  | yes |  |  |
| shelf | string |  | yes |  |  |
| bin | string |  | yes |  |  |
| item | string |  | yes |  |  |
| maxQuantity | integer (int32) |  |  |  |  |
| minQuantity | integer (int32) |  |  |  |  |
| cell | string |  | yes |  |  |
| velocity | string |  | yes |  |  |
| userField1 | string |  | yes |  |  |
| userField2 | string |  | yes |  |  |
| dateSensitive | boolean |  |  |  |  |
| dedicated | boolean |  |  |  |  |
| laserX | integer (int32) |  |  |  |  |
| laserY | integer (int32) |  |  |  |  |
| masterLocation | boolean |  |  |  |  |
| itemQuantity | integer (int32) |  | yes |  |  |
| serialNumber | string |  | yes |  |  |
| lotNumber | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|DELETE|/api/admin/inventorymap/location - full contract</summary>

_Deletes a location-only row (no item/stock) identified by its LocationCode.
Returns 404 when the location is not found or already inactive.
Returns 400 when the location still has active stock (must delete stock rows first)._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| locationCode | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>inventory|DELETE|/api/admin/inventorymap/storagebins/{id}/zone/{id} - full contract</summary>

_Legacy: bin/zone bulk delete. Returns 200 with CommonResponse<int> on success,
404 with a message when no rows match, or 400 with a bespoke
Inventory.Application.DTOs.Admin.InventoryMap.DeleteInventoryMapByBinPartialFailure shape on partial failure —
exact shape preservation is required (see INVENTORY_ENDPOINT_MAP.md §4.2)._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| binId | string | yes |  |
| zone | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>inventory|PUT|/api/admin/inventorymapotquarantine - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateInventoryQuarantineRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| mapID | integer (int32) |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|PUT|/api/admin/inventorymapotunquarantine - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateInventoryQuarantineRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| mapID | integer (int32) |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|GET|/api/admin/itemdetail - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ItemNumber | string |  | None |  |
| Zone | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|PUT|/api/admin/itemquantity - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateItemQuantity`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| mapID | integer (int32) |  |  |  |  |
| quantity | integer (int32) |  |  |  |  |
| description | string |  | yes |  |  |
| dedicated | boolean |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|GET|/api/admin/locationzonetypeaheadinventorymap - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| location | string |  | None |  |
| zone | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/admin/typeaheadinventorymap - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| columnName | string |  | None |  |
| value | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## InventoryMasterAdmin

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/Admin/descriptionbyitem |  | Bearer |  | inventory\|GET\|/api/admin/descriptionbyitem |
| 2 | GET | /api/Admin/inventory |  | Bearer |  | inventory\|GET\|/api/admin/inventory |
| 3 | PUT | /api/Admin/inventorymaster |  | Bearer |  | inventory\|PUT\|/api/admin/inventorymaster |
| 4 | GET | /api/Admin/inventorymasterdata |  | Bearer |  | inventory\|GET\|/api/admin/inventorymasterdata |
| 5 | GET | /api/Admin/inventorymasterlocation |  | Bearer |  | inventory\|GET\|/api/admin/inventorymasterlocation |
| 6 | PUT | /api/Admin/inventorymasterotquarantine |  | Bearer |  | inventory\|PUT\|/api/admin/inventorymasterotquarantine |
| 7 | PUT | /api/Admin/inventorymasterotunQuarantine |  | Bearer |  | inventory\|PUT\|/api/admin/inventorymasterotunquarantine |
| 8 | POST | /api/Admin/item |  | Bearer |  | inventory\|POST\|/api/admin/item |
| 9 | POST | /api/Admin/itemdelete |  | Bearer |  | inventory\|POST\|/api/admin/itemdelete |
| 10 | GET | /api/Admin/itemnumber |  | Bearer |  | inventory\|GET\|/api/admin/itemnumber |
| 11 | PUT | /api/Admin/itemnumber |  | Bearer |  | inventory\|PUT\|/api/admin/itemnumber |
| 12 | GET | /api/Admin/itemnumbercount |  | Bearer |  | inventory\|GET\|/api/admin/itemnumbercount |
| 13 | POST | /api/Admin/kit |  | Bearer |  | inventory\|POST\|/api/admin/kit |
| 14 | PUT | /api/Admin/kit |  | Bearer |  | inventory\|PUT\|/api/admin/kit |
| 15 | POST | /api/Admin/kitdelete |  | Bearer |  | inventory\|POST\|/api/admin/kitdelete |
| 16 | GET | /api/Admin/kits |  | Bearer |  | inventory\|GET\|/api/admin/kits |
| 17 | GET | /api/Admin/location |  | Bearer |  | inventory\|GET\|/api/admin/location |
| 18 | GET | /api/Admin/nextitemnumber |  | Bearer |  | inventory\|GET\|/api/admin/nextitemnumber |
| 19 | GET | /api/Admin/previousitemnumber |  | Bearer |  | inventory\|GET\|/api/admin/previousitemnumber |
| 20 | PUT | /api/Admin/reelall |  | Bearer |  | inventory\|PUT\|/api/admin/reelall |
| 21 | PUT | /api/Admin/reelquantity |  | Bearer |  | inventory\|PUT\|/api/admin/reelquantity |
| 22 | GET | /api/Admin/rts |  | Bearer |  | inventory\|GET\|/api/admin/rts |
| 23 | POST | /api/Admin/scancodedelete |  | Bearer |  | inventory\|POST\|/api/admin/scancodedelete |
| 24 | GET | /api/Admin/scancodes |  | Bearer |  | inventory\|GET\|/api/admin/scancodes |
| 25 | POST | /api/Admin/scancodes |  | Bearer |  | inventory\|POST\|/api/admin/scancodes |
| 26 | PUT | /api/Admin/scancodes |  | Bearer |  | inventory\|PUT\|/api/admin/scancodes |
| 27 | GET | /api/Admin/validatekit |  | Bearer |  | inventory\|GET\|/api/admin/validatekit |

<details><summary>inventory|GET|/api/admin/descriptionbyitem - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ItemNumber | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/admin/inventory - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ItemNumber | string |  | None |  |
| App | string |  | None |  |
| Filter | string |  | None |  |
| NewItem | boolean |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|PUT|/api/admin/inventorymaster - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `InventoryMasterDataRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| itemNumber | string |  | yes |  |  |
| supplierItemID | string |  | yes |  |  |
| description | string |  | yes |  |  |
| category | string |  | yes |  |  |
| subCategory | string |  | yes |  |  |
| unitOfMeasure | string |  | yes |  |  |
| replenishmentPoint | integer (int32) |  |  |  |  |
| replenishmentLevel | integer (int32) |  |  |  |  |
| reorderPoint | integer (int32) |  |  |  |  |
| reorderQuantity | integer (int32) |  |  |  |  |
| dateSensitive | boolean |  |  |  |  |
| warehouseSensitive | boolean |  |  |  |  |
| fifo | boolean |  |  |  |  |
| primaryPickZone | string |  | yes |  |  |
| secondaryPickZone | string |  | yes |  |  |
| pickFenceQuantity | integer (int32) |  |  |  |  |
| splitCase | boolean |  |  |  |  |
| caseQuantity | integer (int32) |  |  |  |  |
| pickSequence | integer (int32) |  |  |  |  |
| active | boolean |  |  |  |  |
| cellSize | string |  | yes |  |  |
| goldenZone | string |  | yes |  |  |
| minimumQuantity | integer (int32) |  |  |  |  |
| maximumQuantity | integer (int32) |  |  |  |  |
| bulkCellSize | string |  | yes |  |  |
| bulkVelocity | string |  | yes |  |  |
| bulkGoldZone | string |  | yes |  |  |
| bulkMinimumQuantity | integer (int32) |  |  |  |  |
| bulkMaximumQuantity | integer (int32) |  |  |  |  |
| kanbanReplenishmentPoint | integer (int32) |  |  |  |  |
| kanbanReplenishmentLevel | integer (int32) |  |  |  |  |
| cfCellSize | string |  | yes |  |  |
| cfGoldZone | string |  | yes |  |  |
| cfVelocity | string |  | yes |  |  |
| cfMinimumQuantity | integer (int32) |  |  |  |  |
| cfMaximumQuantity | integer (int32) |  |  |  |  |
| unitCost | number (double) |  |  |  |  |
| supplierName | string |  | yes |  |  |
| manufacturer | string |  | yes |  |  |
| specialFeatures | string |  | yes |  |  |
| minimumRTSReelQuantity | integer (int32) |  |  |  |  |
| includeInAutoRTSUpdate | boolean |  |  |  |  |
| useScale | boolean |  |  |  |  |
| avgPieceWeight | number (double) |  |  |  |  |
| sampleQuantity | integer (int32) |  |  |  |  |
| minimumUseScaleQuantity | integer (int32) |  |  |  |  |
| fifoDate | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|GET|/api/admin/inventorymasterdata - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ItemNumber | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/admin/inventorymasterlocation - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| Draw | integer |  | None |  |
| ItemNumber | string |  | None |  |
| Start | integer |  | None |  |
| Length | integer |  | None |  |
| SortColumnNumber | integer |  | None |  |
| SortOrder | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|PUT|/api/admin/inventorymasterotquarantine - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateInventoryMasterQuarantineRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| itemNumber | string |  | yes |  |  |
| append | boolean |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|PUT|/api/admin/inventorymasterotunquarantine - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateInventoryMasterQuarantineRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| itemNumber | string |  | yes |  |  |
| append | boolean |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|POST|/api/admin/item - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `InsertItemNumber`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| itemNumber | string |  | yes |  |  |
| description | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|POST|/api/admin/itemdelete - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateInventoryMasterQuarantineRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| itemNumber | string |  | yes |  |  |
| append | boolean |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|GET|/api/admin/itemnumber - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ItemNumber | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|PUT|/api/admin/itemnumber - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `ItemNumberUpdateRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| oldItemNumber | string |  | yes |  |  |
| newItemNumber | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|GET|/api/admin/itemnumbercount - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ItemNumber | string |  | None |  |
| Filter | string |  | None |  |
| FirstItem | integer |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/admin/kit - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `KitInventoryRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| itemNumber | string |  | yes |  |  |
| kitItem | string |  | yes |  |  |
| kitQuantity | integer (int32) |  |  |  |  |
| specialFeatures | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|PUT|/api/admin/kit - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateKitInventoryRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| itemNumber | string |  | yes |  |  |
| oldKitItem | string |  | yes |  |  |
| newKitItem | string |  | yes |  |  |
| kitQuantity | integer (int32) |  |  |  |  |
| specialFeatures | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|POST|/api/admin/kitdelete - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `KitInventoryRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| itemNumber | string |  | yes |  |  |
| kitItem | string |  | yes |  |  |
| kitQuantity | integer (int32) |  |  |  |  |
| specialFeatures | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|GET|/api/admin/kits - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ItemNumber | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/admin/location - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| StockCode | string |  | None |  |
| PageNumber | integer |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/admin/nextitemnumber - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ItemNumber | string |  | None |  |
| Filter | string |  | None |  |
| FirstItem | integer |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/admin/previousitemnumber - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ItemNumber | string |  | None |  |
| Filter | string |  | None |  |
| FirstItem | integer |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|PUT|/api/admin/reelall - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateReelAllRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| rtsAmount | number (double) |  |  |  |  |
| rtsQuantity | integer (int32) |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|PUT|/api/admin/reelquantity - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateReelQuantityRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| itemNumber | string |  | yes |  |  |
| minimumRTS | integer (int32) |  |  |  |  |
| includeAutoRTS | boolean |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|GET|/api/admin/rts - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ItemNumber | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/admin/scancodedelete - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `ScanCodesRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| itemNumber | string |  | yes |  |  |
| scanCode | string |  | yes |  |  |
| scanType | string |  | yes |  |  |
| scanRange | string |  | yes |  |  |
| startPosition | integer (int32) |  |  |  |  |
| codeLength | integer (int32) |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|GET|/api/admin/scancodes - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ItemNumber | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/admin/scancodes - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `ScanCodesRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| itemNumber | string |  | yes |  |  |
| scanCode | string |  | yes |  |  |
| scanType | string |  | yes |  |  |
| scanRange | string |  | yes |  |  |
| startPosition | integer (int32) |  |  |  |  |
| codeLength | integer (int32) |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|PUT|/api/admin/scancodes - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateScanCodesRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| itemNumber | string |  | yes |  |  |
| oldScanCode | string |  | yes |  |  |
| scanCode | string |  | yes |  |  |
| scanType | string |  | yes |  |  |
| oldScanRange | string |  | yes |  |  |
| scanRange | string |  | yes |  |  |
| oldStartPosition | integer (int32) |  |  |  |  |
| newStartPosition | integer (int32) |  |  |  |  |
| oldCodeLength | integer (int32) |  |  |  |  |
| newCodeLength | integer (int32) |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|GET|/api/admin/validatekit - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| Kit | string |  | None |  |
| ItemNumber | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## Items

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/inventory/items/{id} |  | Bearer |  | inventory\|GET\|/api/inventory/items/{id} |

<details><summary>inventory|GET|/api/inventory/items/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## Layouts

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | PUT | /api/inventory/layouts/container/{rowCode} | Updates the bin layout assignment for a  | Bearer |  | inventory\|PUT\|/api/inventory/layouts/container/{id} |
| 2 | GET | /api/inventory/layouts/container/{rowCode}/zone/{zoneCode} | Returns the layout definition for a stor | Bearer |  | inventory\|GET\|/api/inventory/layouts/container/{id}/zone/{id} |

<details><summary>inventory|PUT|/api/inventory/layouts/container/{id} - full contract</summary>

_Updates the bin layout assignment for a storage container identified by its row code._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| rowCode | string | yes |  |

Query params: none

Body: `UpdateContainerLayoutRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| binLayoutId | integer (int32) | yes |  |  |  |
| zone | string | yes |  |  | maxLength: 255; minLength: 1 |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|GET|/api/inventory/layouts/container/{id}/zone/{id} - full contract</summary>

_Returns the layout definition for a storage container within a zone.
Always 200: { resource: null } when no container/layout exists (new container flow),
{ resource: BinLayoutDefinitionResponse } when found.
FE reads res?.body.resource to distinguish new vs existing container._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| rowCode | string | yes |  |
| zoneCode | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## LegacyLayouts

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/layouts | GET api/layouts — returns all bin layout | Bearer |  | inventory\|GET\|/api/layouts |
| 2 | PUT | /api/layouts/container/{containerId} |  | Bearer |  | inventory\|PUT\|/api/layouts/container/{id} |
| 3 | GET | /api/layouts/{layoutId}/binCells | GET api/layouts/{layoutId}/binCells — re | Bearer |  | inventory\|GET\|/api/layouts/{id}/bincells |

<details><summary>inventory|GET|/api/layouts - full contract</summary>

_GET api/layouts — returns all bin layouts as a bare array.
Each element exposes the legacy BinLayoutDTO field names so the FE
requires no changes.
X-Pagination header is omitted (the FE ApiFuntions.ts does not read it
for this call; it was only used by the legacy pagination infrastructure)._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|PUT|/api/layouts/container/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| containerId | string | yes |  |

Query params: none

Body: `UpdateContainerLayoutRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| binLayoutId | integer (int32) | yes |  |  |  |
| zone | string | yes |  |  | maxLength: 255; minLength: 1 |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>inventory|GET|/api/layouts/{id}/bincells - full contract</summary>

_GET api/layouts/{layoutId}/binCells — returns all bin cells for a layout as a bare array.
Each element exposes the legacy BinCellLayoutDTO field names.
layoutId is int (matches legacy route constraint and BinLayout.Id column type)._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| layoutId | integer | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## LegacyZones

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/zones/carouselZones | GET api/zones/carouselZones — returns al | Bearer |  | inventory\|GET\|/api/zones/carouselzones |

<details><summary>inventory|GET|/api/zones/carouselzones - full contract</summary>

_GET api/zones/carouselZones — returns all carousel zones as a bare list of
`{ zone, zoneName }` objects, no envelope.
            
legacy source (ZonesController.cs:268):
  .Where(locationZone => locationZone.Carousel)
  .Select(locationZone => new { zone = locationZone.Zone, zoneName = locationZone.LocationName })
            
New mapping:
  Zone.IsCarousel == true  →  Carousel zone
  zone = Zone.Code         →  matches legacy locationZone.Zone
  zoneName = Zone.Name     →  matches legacy locationZone.LocationName_

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## LocationNames

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/inventory/location-names | Get all active location names for the te | Bearer |  | inventory\|GET\|/api/inventory/location-names |
| 2 | POST | /api/inventory/location-names | Create a new location name.
Validates Na | Bearer |  | inventory\|POST\|/api/inventory/location-names |
| 3 | DELETE | /api/inventory/location-names/{id} | Soft-delete a location name (sets IsActi | Bearer |  | inventory\|DELETE\|/api/inventory/location-names/{id} |
| 4 | GET | /api/inventory/location-names/{id} | Get an active location name by GUID. Ret | Bearer |  | inventory\|GET\|/api/inventory/location-names/{id} |
| 5 | PUT | /api/inventory/location-names/{id} | Update all mutable location name fields  | Bearer |  | inventory\|PUT\|/api/inventory/location-names/{id} |

<details><summary>inventory|GET|/api/inventory/location-names - full contract</summary>

_Get all active location names for the tenant, ordered by Name._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/inventory/location-names - full contract</summary>

_Create a new location name.
Validates Name uniqueness within the tenant.
Returns 409 Conflict when the name already exists._

**Request**

Path params: none

Query params: none

Body: `CreateLocationNameRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| name | string | yes |  |  | maxLength: 255; minLength: 1 |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** DELETE /api/inventory/location-names/{id}

</details>

<details><summary>inventory|DELETE|/api/inventory/location-names/{id} - full contract</summary>

_Soft-delete a location name (sets IsActive = false).
Returns 404 if the record does not exist or is already soft-deleted._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>inventory|GET|/api/inventory/location-names/{id} - full contract</summary>

_Get an active location name by GUID. Returns 404 if not found or soft-deleted._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|PUT|/api/inventory/location-names/{id} - full contract</summary>

_Update all mutable location name fields (including Name rename and IsActive toggle).
Returns 409 Conflict when the new name conflicts with another active location name._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: `UpdateLocationNameRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| name | string | yes |  |  | maxLength: 255; minLength: 1 |
| isActive | boolean |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

## Locations

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/inventory/locations | Get all active locations for the tenant. | Bearer |  | inventory\|GET\|/api/inventory/locations |
| 2 | POST | /api/inventory/locations | Create a new location.
Validates Locatio | Bearer |  | inventory\|POST\|/api/inventory/locations |
| 3 | GET | /api/inventory/locations/by-code/{code} | Get a location by location code string. | Bearer |  | inventory\|GET\|/api/inventory/locations/by-code/{id} |
| 4 | GET | /api/inventory/locations/by-zone/{zoneId} | Get all active locations within a specif | Bearer |  | inventory\|GET\|/api/inventory/locations/by-zone/{id} |
| 5 | GET | /api/inventory/locations/locationbegin |  | Bearer |  | inventory\|GET\|/api/inventory/locations/locationbegin |
| 6 | GET | /api/inventory/locations/locationend |  | Bearer |  | inventory\|GET\|/api/inventory/locations/locationend |
| 7 | DELETE | /api/inventory/locations/{id} | Delete a location.
Returns 409 Conflict  | Bearer |  | inventory\|DELETE\|/api/inventory/locations/{id} |
| 8 | GET | /api/inventory/locations/{id} | Get a location by GUID. | Bearer |  | inventory\|GET\|/api/inventory/locations/{id} |
| 9 | PUT | /api/inventory/locations/{id} | Update all mutable location fields (incl | Bearer |  | inventory\|PUT\|/api/inventory/locations/{id} |

<details><summary>inventory|GET|/api/inventory/locations - full contract</summary>

_Get all active locations for the tenant._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/inventory/locations - full contract</summary>

_Create a new location.
Validates LocationCode uniqueness within (TenantId, ZoneId).
Returns 409 Conflict when the code already exists in the zone._

**Request**

Path params: none

Query params: none

Body: `CreateLocationRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| zone | string (uuid) | yes |  |  |  |
| location | string (uuid) |  | yes |  |  |
| warehouse | string (uuid) |  | yes |  |  |
| locationNumber | string | yes |  |  | maxLength: 255; minLength: 1 |
| locationAddressTemplateId | string (uuid) |  | yes |  |  |
| cell | integer (int32) |  | yes |  |  |
| velocity | integer (int32) |  | yes |  |  |
| masterLocationId | string (uuid) |  | yes |  |  |
| dedicatedItemId | string (uuid) |  | yes |  |  |
| masterLocation | boolean |  |  |  |  |
| dedicated | boolean |  |  |  |  |
| dateSensitive | boolean |  |  |  |  |
| laserX | integer (int32) |  | yes |  |  |
| laserY | integer (int32) |  | yes |  |  |
| altLight | integer (int32) |  | yes |  |  |
| userField1 | string |  | yes |  |  |
| userField2 | string |  | yes |  |  |
| carousel | string |  | yes |  |  |
| row | string |  | yes |  |  |
| shelf | string |  | yes |  |  |
| bin | string |  | yes |  |  |
| maxQuantity | integer (int32) |  | yes |  |  |
| minQuantity | integer (int32) |  | yes |  |  |
| putAwayDate | string (date-time) |  | yes |  |  |
| item | string (uuid) |  | yes |  |  |
| lotNumber | string |  | yes |  | maxLength: 100 |
| revision | string |  | yes |  | maxLength: 100 |
| expirationDate | string (date) |  | yes |  |  |
| unitOfMeasure | integer (int32) |  | yes |  |  |
| serialNumber | string |  | yes |  | maxLength: 255 |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** DELETE /api/inventory/locations/{id}

</details>

<details><summary>inventory|GET|/api/inventory/locations/by-code/{id} - full contract</summary>

_Get a location by location code string._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| code | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/inventory/locations/by-zone/{id} - full contract</summary>

_Get all active locations within a specific zone._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| zoneId | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/inventory/locations/locationbegin - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| prefix | string |  | None |  |
| unique | boolean |  | True |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/inventory/locations/locationend - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| prefix | string |  |  |  |
| beginLocation | string |  |  |  |
| unique | boolean |  | True |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|DELETE|/api/inventory/locations/{id} - full contract</summary>

_Delete a location.
Returns 409 Conflict when stock exists at the location (mirrors delLocation SP guard)._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>inventory|GET|/api/inventory/locations/{id} - full contract</summary>

_Get a location by GUID._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|PUT|/api/inventory/locations/{id} - full contract</summary>

_Update all mutable location fields (including code rename).
Returns 409 Conflict when the new code conflicts with another location in the zone._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: `UpdateLocationRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| zoneId | string (uuid) | yes |  |  |  |
| locationCode | string | yes |  |  | maxLength: 255; minLength: 1 |
| locationAddressTemplateId | string (uuid) |  | yes |  |  |
| cellSizeId | integer (int32) |  | yes |  |  |
| velocityCodeId | integer (int32) |  | yes |  |  |
| masterLocationId | string (uuid) |  | yes |  |  |
| dedicatedItemId | string (uuid) |  | yes |  |  |
| isMasterLocation | boolean |  |  |  |  |
| isDedicated | boolean |  |  |  |  |
| isActive | boolean |  |  |  |  |
| isDateSensitive | boolean |  |  |  |  |
| laserX | integer (int32) |  | yes |  |  |
| laserY | integer (int32) |  | yes |  |  |
| alternateLight | integer (int32) |  | yes |  |  |
| carousel | string |  | yes |  |  |
| row | string |  | yes |  |  |
| shelf | string |  | yes |  |  |
| bin | string |  | yes |  |  |
| maxQuantity | integer (int32) |  | yes |  |  |
| minQuantity | integer (int32) |  | yes |  |  |
| putAwayDate | string (date-time) |  | yes |  |  |
| itemId | string (uuid) |  | yes |  |  |
| itemQuantity | integer (int32) |  |  |  | maximum: 2147483647; minimum: 0 |
| lotNumber | string |  | yes |  | maxLength: 100 |
| revision | string |  | yes |  | maxLength: 100 |
| expirationDate | string (date) |  | yes |  |  |
| uoMId | integer (int32) |  | yes |  |  |
| receivedAt | string (date-time) |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

## Lookups

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | DELETE | /api/inventory/lookups/lookup/{id} |  | Bearer |  | inventory\|DELETE\|/api/inventory/lookups/lookup/{id} |
| 2 | GET | /api/inventory/lookups/lookup/{listName} |  | Bearer |  | inventory\|GET\|/api/inventory/lookups/lookup/{id} |
| 3 | POST | /api/inventory/lookups/lookup/{listName} |  | Bearer |  | inventory\|POST\|/api/inventory/lookups/lookup/{id} |
| 4 | PUT | /api/inventory/lookups/lookup/{listName}/{id} |  | Bearer |  | inventory\|PUT\|/api/inventory/lookups/lookup/{id}/{id} |

<details><summary>inventory|DELETE|/api/inventory/lookups/lookup/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | integer | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`LookupValueDeleteResponseApiResponse`): OK
  - Fields: success, data, data.value, message, errorCode
- Status 404 (`LookupValueDeleteResponseApiResponse`): Not Found
  - Fields: success, data, data.value, message, errorCode

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>inventory|GET|/api/inventory/lookups/lookup/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| listName | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`LookupValueItemIReadOnlyListApiResponse`): OK
  - Fields: success, data, data, data[].id, data[].codeValue, message, errorCode
- Status 400 (`StringApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/inventory/lookups/lookup/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| listName | string | yes |  |

Query params: none

Body: `LookupValueRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| oldValue | string | yes |  |  | maxLength: 255; minLength: 0 |
| newValue | string | yes |  |  | minLength: 1 |

**Responses**

- Status 200 (`LookupValueResponseApiResponse`): OK
  - Fields: success, data, data.oldValue, data.newValue, message, errorCode
- Status 400 (`StringApiResponse`): Bad Request
  - Fields: success, data, message, errorCode
- Status 409 (`LookupValueResponseApiResponse`): Conflict
  - Fields: success, data, data.oldValue, data.newValue, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|PUT|/api/inventory/lookups/lookup/{id}/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| listName | string | yes |  |
| id | integer | yes |  |

Query params: none

Body: `LookupValueRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| oldValue | string | yes |  |  | maxLength: 255; minLength: 0 |
| newValue | string | yes |  |  | minLength: 1 |

**Responses**

- Status 200 (`LookupValueResponseApiResponse`): OK
  - Fields: success, data, data.oldValue, data.newValue, message, errorCode
- Status 400 (`StringApiResponse`): Bad Request
  - Fields: success, data, message, errorCode
- Status 404 (`LookupValueResponseApiResponse`): Not Found
  - Fields: success, data, data.oldValue, data.newValue, message, errorCode
- Status 409 (`LookupValueResponseApiResponse`): Conflict
  - Fields: success, data, data.oldValue, data.newValue, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

## ProductImages

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | DELETE | /api/ProductImages/ClearItemProductImage/{itemNumber} | DELETE api/ProductImages/ClearItemProduc | Bearer |  | inventory\|DELETE\|/api/productimages/clearitemproductimage/{id} |
| 2 | GET | /api/ProductImages/FindProductImageItems/{itemNumberSearchStr} | GET api/ProductImages/FindProductImageIt | Bearer |  | inventory\|GET\|/api/productimages/findproductimageitems/{id} |
| 3 | GET | /api/ProductImages/GetImageData/{id} | GET api/ProductImages/GetImageData/{id}
 | Bearer |  | inventory\|GET\|/api/productimages/getimagedata/{id} |
| 4 | GET | /api/ProductImages/GetItemNumbersUsingSameImage/{itemNumber} | GET api/ProductImages/GetItemNumbersUsin | Bearer |  | inventory\|GET\|/api/productimages/getitemnumbersusingsameimage/{id} |
| 5 | GET | /api/ProductImages/GetProductImageById/{id} | GET api/ProductImages/GetProductImageByI | Bearer |  | inventory\|GET\|/api/productimages/getproductimagebyid/{id} |
| 6 | GET | /api/ProductImages/GetProductImageByItemNumber/{itemNumber} | GET api/ProductImages/GetProductImageByI | Bearer |  | inventory\|GET\|/api/productimages/getproductimagebyitemnumber/{id} |
| 7 | POST | /api/ProductImages/SetItemProductImage/{itemNumber}/{productImageId}/{updateAll} | POST api/ProductImages/SetItemProductIma | Bearer |  | inventory\|POST\|/api/productimages/setitemproductimage/{id}/{id}/{id} |
| 8 | POST | /api/ProductImages/UploadProductImage/{itemNumber}/{updateAll} | POST api/ProductImages/UploadProductImag | Bearer |  | inventory\|POST\|/api/productimages/uploadproductimage/{id}/{id} |

<details><summary>inventory|DELETE|/api/productimages/clearitemproductimage/{id} - full contract</summary>

_DELETE api/ProductImages/ClearItemProductImage/{itemNumber}
Removes all image assignments from an item.
Returns 200 OK with a confirmation message (idempotent — 200 even if no images existed)._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| itemNumber | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>inventory|GET|/api/productimages/findproductimageitems/{id} - full contract</summary>

_GET api/ProductImages/FindProductImageItems/{itemNumberSearchStr}
Typeahead: returns items whose ItemNumber contains the search string
AND have at least one active image assigned._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| itemNumberSearchStr | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/productimages/getimagedata/{id} - full contract</summary>

_GET api/ProductImages/GetImageData/{id}
Returns the raw image bytes for a specific image ID as the appropriate MIME type.
Used by the frontend to fetch image binary data for base64 display._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/productimages/getitemnumbersusingsameimage/{id} - full contract</summary>

_GET api/ProductImages/GetItemNumbersUsingSameImage/{itemNumber}
Returns all item numbers that share the same primary image as the given item._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| itemNumber | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/productimages/getproductimagebyid/{id} - full contract</summary>

_GET api/ProductImages/GetProductImageById/{id}
Returns { id, mimeType } for a specific image ID, or null if not found._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/productimages/getproductimagebyitemnumber/{id} - full contract</summary>

_GET api/ProductImages/GetProductImageByItemNumber/{itemNumber}
Returns { id, mimeType } for the item's primary image, or null if none.
Legacy: UrlDecode applied — FE sends encodeURIComponent(itemNumber)._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| itemNumber | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/productimages/setitemproductimage/{id}/{id}/{id} - full contract</summary>

_POST api/ProductImages/SetItemProductImage/{itemNumber}/{productImageId}/{updateAll}
Assigns an existing image (by productImageId) to an item.
If updateAll=true, also reassigns all items sharing the same current image._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| itemNumber | string | yes |  |
| productImageId | string | yes |  |
| updateAll | boolean | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>inventory|POST|/api/productimages/uploadproductimage/{id}/{id} - full contract</summary>

_POST api/ProductImages/UploadProductImage/{itemNumber}/{updateAll}
Uploads a new image file (multipart/form-data) and assigns it to an item.
If updateAll=true, also reassigns all items sharing the same current image.
Supported MIME types: image/jpeg, image/png, image/gif, image/bmp, image/webp.
Max file size: 30 MB._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| itemNumber | string | yes |  |
| updateAll | boolean | yes |  |

Query params: none

Body: `inline`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| file | string (binary) | yes |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

## StorageContainers

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/inventory/storage-containers/validate/{rowCode}/zone/{zoneCode} | Validates a storage container: checks la | Bearer |  | inventory\|GET\|/api/inventory/storage-containers/validate/{id}/zone/{id} |

<details><summary>inventory|GET|/api/inventory/storage-containers/validate/{id}/zone/{id} - full contract</summary>

_Validates a storage container: checks layout assignment, dedicated locations,
item quantity, and item assignment.
Returns { resource: ContainerValidationResponse, _links: [...] } to match the
legacy LinkedResource envelope. The FE adapter unwraps resource before the
component reads body.hasError.
Replaces legacy GET /StorageContainer/validate/{containerId}/zone/{zone}._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| rowCode | string | yes |  |
| zoneCode | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## Zones

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/inventory/zones | Get all active zones for the tenant.
Rep | Bearer |  | inventory\|GET\|/api/inventory/zones |
| 2 | POST | /api/inventory/zones | Create a new zone.
Replaces legacy POST  | Bearer |  | inventory\|POST\|/api/inventory/zones |
| 3 | GET | /api/inventory/zones/by-code/{code} | Get a zone by code string. | Bearer |  | inventory\|GET\|/api/inventory/zones/by-code/{id} |
| 4 | GET | /api/inventory/zones/carousel-zones | Returns all carousel zones for the tenan | Bearer |  | inventory\|GET\|/api/inventory/zones/carousel-zones |
| 5 | GET | /api/inventory/zones/locationnamezone |  | Bearer |  | inventory\|GET\|/api/inventory/zones/locationnamezone |
| 6 | DELETE | /api/inventory/zones/{id} | Delete a zone.
Replaces legacy POST /api | Bearer |  | inventory\|DELETE\|/api/inventory/zones/{id} |
| 7 | GET | /api/inventory/zones/{id} | Get a zone by GUID. | Bearer |  | inventory\|GET\|/api/inventory/zones/{id} |
| 8 | PUT | /api/inventory/zones/{id} | Update all zone fields (including zone c | Bearer |  | inventory\|PUT\|/api/inventory/zones/{id} |

<details><summary>inventory|GET|/api/inventory/zones - full contract</summary>

_Get all active zones for the tenant.
Replaces legacy GET /api/Admin/locationzone._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|POST|/api/inventory/zones - full contract</summary>

_Create a new zone.
Replaces legacy POST /api/Admin/locationzonenew (LocationZoneNewSave).
Validates zone code uniqueness within the tenant._

**Request**

Path params: none

Query params: none

Body: `CreateZoneRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| code | string | yes |  |  | maxLength: 255; minLength: 1 |
| name | string |  | yes |  | maxLength: 255 |
| warehouseId | string (uuid) |  | yes |  |  |
| storageZoneTypeId | integer (int32) |  | yes |  |  |
| sequence | integer (int32) |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** DELETE /api/inventory/zones/{id}

</details>

<details><summary>inventory|GET|/api/inventory/zones/by-code/{id} - full contract</summary>

_Get a zone by code string._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| code | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/inventory/zones/carousel-zones - full contract</summary>

_Returns all carousel zones for the tenant.
Replaces legacy GET /zones/carouselZones from PickProApi.
New route: GET /api/inventory/zones/carousel-zones
Used by StorageContainerManagement dialog to populate the Zone dropdown._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|GET|/api/inventory/zones/locationnamezone - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|DELETE|/api/inventory/zones/{id} - full contract</summary>

_Delete a zone.
Replaces legacy POST /api/Admin/locationzonedelete (LocationZoneDelete).
Returns 409 Conflict when stock exists in the zone (mirrors delLocationZone SP guard)._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>inventory|GET|/api/inventory/zones/{id} - full contract</summary>

_Get a zone by GUID._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>inventory|PUT|/api/inventory/zones/{id} - full contract</summary>

_Update all zone fields (including zone code rename).
Replaces legacy POST /api/Admin/locationzone (LocationZoneSave).
Validates new code uniqueness when renaming._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: `UpdateZoneRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| code | string | yes |  |  | maxLength: 255; minLength: 1 |
| name | string |  | yes |  | maxLength: 255 |
| parentZoneId | string (uuid) |  | yes |  |  |
| parentZone | string |  | yes |  | maxLength: 255 |
| storageZoneTypeId | integer (int32) |  | yes |  |  |
| locationAddressTemplateId | string (uuid) |  | yes |  |  |
| carousel | boolean |  |  |  |  |
| cartonFlow | boolean |  |  |  |  |
| includeCfCarouselPick | boolean |  |  |  |  |
| includeInTransactions | boolean |  |  |  |  |
| includeInAutoBatch | boolean |  |  |  |  |
| replenishmentZone | boolean |  |  |  |  |
| stagingZone | boolean |  |  |  |  |
| dynamicWarehouse | boolean |  |  |  |  |
| allocable | boolean |  |  |  |  |
| kanbanZone | boolean |  |  |  |  |
| kanbanReplenishmentZone | boolean |  |  |  |  |
| keepMasterLocation | boolean |  |  |  |  |
| allowWholeClearLocation | boolean |  |  |  |  |
| locationName | string |  | yes |  | maxLength: 255 |
| label1 | string |  | yes |  | maxLength: 255 |
| label2 | string |  | yes |  | maxLength: 255 |
| label3 | string |  | yes |  | maxLength: 255 |
| label4 | string |  | yes |  | maxLength: 255 |
| caseLabel | string |  | yes |  | maxLength: 255 |
| sequence | integer (int32) |  | yes |  |  |
| isActive | boolean |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>
