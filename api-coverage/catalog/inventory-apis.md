# Inventory Service â€” API Catalog

_Generated: 2026-08-12 | Source: Swagger JSON (live endpoint)_

**Total operations: 109**

---

## Common

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/Common/AdjustQuantity` | - | Bearer | `inventory|GET|/api/common/adjustquantity` |
| 2 | `GET` | `/api/Common/adjustquantityreason` | - | Bearer | `inventory|GET|/api/common/adjustquantityreason` |
| 3 | `GET` | `/api/Common/categories` | - | Bearer | `inventory|GET|/api/common/categories` |
| 4 | `POST` | `/api/Common/category` | - | Bearer | `inventory|POST|/api/common/category` |
| 5 | `PUT` | `/api/Common/category` | - | Bearer | `inventory|PUT|/api/common/category` |
| 6 | `DELETE` | `/api/Common/cellsize` | - | Bearer | `inventory|DELETE|/api/common/cellsize` |
| 7 | `GET` | `/api/Common/cellsize` | - | Bearer | `inventory|GET|/api/common/cellsize` |
| 8 | `POST` | `/api/Common/cellsize` | - | Bearer | `inventory|POST|/api/common/cellsize` |
| 9 | `GET` | `/api/Common/lookup/warehouses` | - | Bearer | `inventory|GET|/api/common/lookup/warehouses` |
| 10 | `POST` | `/api/Common/scancodetype` | - | Bearer | `inventory|POST|/api/common/scancodetype` |
| 11 | `GET` | `/api/Common/scancodetypes` | - | Bearer | `inventory|GET|/api/common/scancodetypes` |
| 12 | `GET` | `/api/Common/searchitem` | - | Bearer | `inventory|GET|/api/common/searchitem` |
| 13 | `DELETE` | `/api/Common/unitofmeasure` | - | Bearer | `inventory|DELETE|/api/common/unitofmeasure` |
| 14 | `GET` | `/api/Common/unitofmeasure` | - | Bearer | `inventory|GET|/api/common/unitofmeasure` |
| 15 | `POST` | `/api/Common/unitofmeasure` | - | Bearer | `inventory|POST|/api/common/unitofmeasure` |
| 16 | `GET` | `/api/Common/userfieldtypeahead` | - | Bearer | `inventory|GET|/api/common/userfieldtypeahead` |
| 17 | `DELETE` | `/api/Common/velocitycode` | - | Bearer | `inventory|DELETE|/api/common/velocitycode` |
| 18 | `GET` | `/api/Common/velocitycode` | - | Bearer | `inventory|GET|/api/common/velocitycode` |
| 19 | `POST` | `/api/Common/velocitycode` | - | Bearer | `inventory|POST|/api/common/velocitycode` |
| 20 | `DELETE` | `/api/Common/warehouse` | - | Bearer | `inventory|DELETE|/api/common/warehouse` |
| 21 | `POST` | `/api/Common/warehouse` | - | Bearer | `inventory|POST|/api/common/warehouse` |
| 22 | `GET` | `/api/Common/warehouses` | - | Bearer | `inventory|GET|/api/common/warehouses` |

<details><summary><code>inventory|GET|/api/common/adjustquantity</code> â€” Returns quantity-adjustment display data for a single inventory map row identified by MapID.</summary>

**Method:** `GET`
**Path:** `/api/Common/AdjustQuantity`
**Tag:** Common
**Operation ID:** -

**Summary:** Returns quantity-adjustment display data for a single inventory map row identified by MapID.

**Normalized KEY:** `inventory|GET|/api/common/adjustquantity`

</details>

<details><summary><code>inventory|GET|/api/common/adjustquantityreason</code> â€” Returns up to 20 active adjustment reason strings, optionally filtered by substring search.</summary>

**Method:** `GET`
**Path:** `/api/Common/adjustquantityreason`
**Tag:** Common
**Operation ID:** -

**Summary:** Returns up to 20 active adjustment reason strings, optionally filtered by substring search.

**Normalized KEY:** `inventory|GET|/api/common/adjustquantityreason`

</details>

<details><summary><code>inventory|GET|/api/common/categories</code> â€” Returns all active inventory categories as a flat list of {Category, SubCategory} pairs.</summary>

**Method:** `GET`
**Path:** `/api/Common/categories`
**Tag:** Common
**Operation ID:** -

**Summary:** Returns all active inventory categories as a flat list of {Category, SubCategory} pairs.

**Normalized KEY:** `inventory|GET|/api/common/categories`

</details>

<details><summary><code>inventory|POST|/api/common/category</code> â€” Creates (upserts) a category and optional sub-category via the legacy POST contract.</summary>

**Method:** `POST`
**Path:** `/api/Common/category`
**Tag:** Common
**Operation ID:** -

**Summary:** Creates (upserts) a category and optional sub-category via the legacy POST contract.

**Normalized KEY:** `inventory|POST|/api/common/category`

</details>

<details><summary><code>inventory|PUT|/api/common/category</code> â€” Inserts a new category when OldCategory is empty, or renames it when OldCategory is set.</summary>

**Method:** `PUT`
**Path:** `/api/Common/category`
**Tag:** Common
**Operation ID:** -

**Summary:** Inserts a new category when OldCategory is empty, or renames it when OldCategory is set.

**Normalized KEY:** `inventory|PUT|/api/common/category`

</details>

<details><summary><code>inventory|DELETE|/api/common/cellsize</code> â€” Soft-deletes a cell size identified by its code (Cell query param).</summary>

**Method:** `DELETE`
**Path:** `/api/Common/cellsize`
**Tag:** Common
**Operation ID:** -

**Summary:** Soft-deletes a cell size identified by its code (Cell query param).

**Normalized KEY:** `inventory|DELETE|/api/common/cellsize`

</details>

<details><summary><code>inventory|GET|/api/common/cellsize</code> â€” Returns all active cell sizes as a list of {Cells, CellTypes} pairs.</summary>

**Method:** `GET`
**Path:** `/api/Common/cellsize`
**Tag:** Common
**Operation ID:** -

**Summary:** Returns all active cell sizes as a list of {Cells, CellTypes} pairs.

**Normalized KEY:** `inventory|GET|/api/common/cellsize`

</details>

<details><summary><code>inventory|POST|/api/common/cellsize</code> â€” Inserts a new cell size when OldCell is empty, or updates it when OldCell is set.</summary>

**Method:** `POST`
**Path:** `/api/Common/cellsize`
**Tag:** Common
**Operation ID:** -

**Summary:** Inserts a new cell size when OldCell is empty, or updates it when OldCell is set.

**Normalized KEY:** `inventory|POST|/api/common/cellsize`

</details>

<details><summary><code>inventory|GET|/api/common/lookup/warehouses</code> â€” Returns active warehouses optionally filtered by a comma-separated list of UUIDs.
When ids is omitte</summary>

**Method:** `GET`
**Path:** `/api/Common/lookup/warehouses`
**Tag:** Common
**Operation ID:** -

**Summary:** Returns active warehouses optionally filtered by a comma-separated list of UUIDs.
When ids is omitted or empty the full

**Normalized KEY:** `inventory|GET|/api/common/lookup/warehouses`

</details>

<details><summary><code>inventory|POST|/api/common/scancodetype</code> â€” Inserts a new scan code type when OldScanCodeType is empty, or renames it when set.</summary>

**Method:** `POST`
**Path:** `/api/Common/scancodetype`
**Tag:** Common
**Operation ID:** -

**Summary:** Inserts a new scan code type when OldScanCodeType is empty, or renames it when set.

**Normalized KEY:** `inventory|POST|/api/common/scancodetype`

</details>

<details><summary><code>inventory|GET|/api/common/scancodetypes</code> â€” Returns all active scan code types as a flat list of type strings.</summary>

**Method:** `GET`
**Path:** `/api/Common/scancodetypes`
**Tag:** Common
**Operation ID:** -

**Summary:** Returns all active scan code types as a flat list of type strings.

**Normalized KEY:** `inventory|GET|/api/common/scancodetypes`

</details>

<details><summary><code>inventory|GET|/api/common/searchitem</code> â€” Typeahead item search by item number, begin item, or equality filter; supports anonymous access.</summary>

**Method:** `GET`
**Path:** `/api/Common/searchitem`
**Tag:** Common
**Operation ID:** -

**Summary:** Typeahead item search by item number, begin item, or equality filter; supports anonymous access.

**Normalized KEY:** `inventory|GET|/api/common/searchitem`

</details>

<details><summary><code>inventory|DELETE|/api/common/unitofmeasure</code> â€” Soft-deletes a unit of measure identified by its code (NewValue query param).</summary>

**Method:** `DELETE`
**Path:** `/api/Common/unitofmeasure`
**Tag:** Common
**Operation ID:** -

**Summary:** Soft-deletes a unit of measure identified by its code (NewValue query param).

**Normalized KEY:** `inventory|DELETE|/api/common/unitofmeasure`

</details>

<details><summary><code>inventory|GET|/api/common/unitofmeasure</code> â€” Returns all active units of measure as a flat list of code strings.</summary>

**Method:** `GET`
**Path:** `/api/Common/unitofmeasure`
**Tag:** Common
**Operation ID:** -

**Summary:** Returns all active units of measure as a flat list of code strings.

**Normalized KEY:** `inventory|GET|/api/common/unitofmeasure`

</details>

<details><summary><code>inventory|POST|/api/common/unitofmeasure</code> â€” Inserts a new unit of measure when OldValue is empty, or renames it when OldValue is set.</summary>

**Method:** `POST`
**Path:** `/api/Common/unitofmeasure`
**Tag:** Common
**Operation ID:** -

**Summary:** Inserts a new unit of measure when OldValue is empty, or renames it when OldValue is set.

**Normalized KEY:** `inventory|POST|/api/common/unitofmeasure`

</details>

<details><summary><code>inventory|GET|/api/common/userfieldtypeahead</code> â€” Returns up to 20 distinct user-field values matching the given prefix for slot UFs (1 or 2).</summary>

**Method:** `GET`
**Path:** `/api/Common/userfieldtypeahead`
**Tag:** Common
**Operation ID:** -

**Summary:** Returns up to 20 distinct user-field values matching the given prefix for slot UFs (1 or 2).

**Normalized KEY:** `inventory|GET|/api/common/userfieldtypeahead`

</details>

<details><summary><code>inventory|DELETE|/api/common/velocitycode</code> â€” Soft-deletes a velocity code identified by its code (Velocity query param).</summary>

**Method:** `DELETE`
**Path:** `/api/Common/velocitycode`
**Tag:** Common
**Operation ID:** -

**Summary:** Soft-deletes a velocity code identified by its code (Velocity query param).

**Normalized KEY:** `inventory|DELETE|/api/common/velocitycode`

</details>

<details><summary><code>inventory|GET|/api/common/velocitycode</code> â€” Returns all active velocity codes as a flat list of code strings.</summary>

**Method:** `GET`
**Path:** `/api/Common/velocitycode`
**Tag:** Common
**Operation ID:** -

**Summary:** Returns all active velocity codes as a flat list of code strings.

**Normalized KEY:** `inventory|GET|/api/common/velocitycode`

</details>

<details><summary><code>inventory|POST|/api/common/velocitycode</code> â€” Inserts a new velocity code when OldVelocity is empty, or renames it when OldVelocity is set.</summary>

**Method:** `POST`
**Path:** `/api/Common/velocitycode`
**Tag:** Common
**Operation ID:** -

**Summary:** Inserts a new velocity code when OldVelocity is empty, or renames it when OldVelocity is set.

**Normalized KEY:** `inventory|POST|/api/common/velocitycode`

</details>

<details><summary><code>inventory|DELETE|/api/common/warehouse</code> â€” Soft-deletes the warehouse identified by WarehouseId (preferred) or by Warehouse name.</summary>

**Method:** `DELETE`
**Path:** `/api/Common/warehouse`
**Tag:** Common
**Operation ID:** -

**Summary:** Soft-deletes the warehouse identified by WarehouseId (preferred) or by Warehouse name.

**Normalized KEY:** `inventory|DELETE|/api/common/warehouse`

</details>

<details><summary><code>inventory|POST|/api/common/warehouse</code> â€” Inserts a new warehouse when OldWarehouse is empty, or renames it when OldWarehouse is set.</summary>

**Method:** `POST`
**Path:** `/api/Common/warehouse`
**Tag:** Common
**Operation ID:** -

**Summary:** Inserts a new warehouse when OldWarehouse is empty, or renames it when OldWarehouse is set.

**Normalized KEY:** `inventory|POST|/api/common/warehouse`

</details>

<details><summary><code>inventory|GET|/api/common/warehouses</code> â€” Returns all active warehouses as a flat list of {Id, Code, Name} objects.</summary>

**Method:** `GET`
**Path:** `/api/Common/warehouses`
**Tag:** Common
**Operation ID:** -

**Summary:** Returns all active warehouses as a flat list of {Id, Code, Name} objects.

**Normalized KEY:** `inventory|GET|/api/common/warehouses`

</details>

## Internal

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `POST` | `/api/inventory/internal/items/availability` | - | Bearer | `inventory|POST|/api/inventory/internal/items/availability` |
| 2 | `GET` | `/api/inventory/internal/items/reel-tracked` | - | Bearer | `inventory|GET|/api/inventory/internal/items/reel-tracked` |

<details><summary><code>inventory|POST|/api/inventory/internal/items/availability</code> â€” Returns tenant-wide availability figures for the supplied item IDs.
Both quantityOnHand (all non-qua</summary>

**Method:** `POST`
**Path:** `/api/inventory/internal/items/availability`
**Tag:** Internal
**Operation ID:** -

**Summary:** Returns tenant-wide availability figures for the supplied item IDs.
Both quantityOnHand (all non-quarantined stock) and


**Normalized KEY:** `inventory|POST|/api/inventory/internal/items/availability`

</details>

<details><summary><code>inventory|GET|/api/inventory/internal/items/reel-tracked</code> â€” Returns the ItemIds of all active reel-tracked items for the caller's tenant.
TenantId is resolved f</summary>

**Method:** `GET`
**Path:** `/api/inventory/internal/items/reel-tracked`
**Tag:** Internal
**Operation ID:** -

**Summary:** Returns the ItemIds of all active reel-tracked items for the caller's tenant.
TenantId is resolved from the JWT bearer t

**Normalized KEY:** `inventory|GET|/api/inventory/internal/items/reel-tracked`

</details>

## Inventory.API

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/` | - | Bearer | `inventory|GET|` |

<details><summary><code>inventory|GET|</code> â€” details</summary>

**Method:** `GET`
**Path:** `/`
**Tag:** Inventory.API
**Operation ID:** -

**Normalized KEY:** `inventory|GET|`

</details>

## InventoryMapAdmin

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `PUT` | `/api/Admin/clearinventorymap` | - | Bearer | `inventory|PUT|/api/admin/clearinventorymap` |
| 2 | `PUT` | `/api/Admin/clearwholelocation` | - | Bearer | `inventory|PUT|/api/admin/clearwholelocation` |
| 3 | `POST` | `/api/Admin/duplicateitem` | - | Bearer | `inventory|POST|/api/admin/duplicateitem` |
| 4 | `DELETE` | `/api/Admin/inventorymap` | - | Bearer | `inventory|DELETE|/api/admin/inventorymap` |
| 5 | `GET` | `/api/Admin/inventorymap` | - | Bearer | `inventory|GET|/api/admin/inventorymap` |
| 6 | `POST` | `/api/Admin/inventorymap` | - | Bearer | `inventory|POST|/api/admin/inventorymap` |
| 7 | `PUT` | `/api/Admin/inventorymap` | - | Bearer | `inventory|PUT|/api/admin/inventorymap` |
| 8 | `DELETE` | `/api/Admin/inventorymap/location` | - | Bearer | `inventory|DELETE|/api/admin/inventorymap/location` |
| 9 | `DELETE` | `/api/Admin/inventorymap/storagebins/{binId}/zone/{zone}` | - | Bearer | `inventory|DELETE|/api/admin/inventorymap/storagebins/{binid}/zone/{zone}` |
| 10 | `PUT` | `/api/Admin/inventorymapotUnquarantine` | - | Bearer | `inventory|PUT|/api/admin/inventorymapotunquarantine` |
| 11 | `PUT` | `/api/Admin/inventorymapotquarantine` | - | Bearer | `inventory|PUT|/api/admin/inventorymapotquarantine` |
| 12 | `GET` | `/api/Admin/itemdetail` | - | Bearer | `inventory|GET|/api/admin/itemdetail` |
| 13 | `PUT` | `/api/Admin/itemquantity` | - | Bearer | `inventory|PUT|/api/admin/itemquantity` |
| 14 | `GET` | `/api/Admin/locationzonetypeaheadinventorymap` | - | Bearer | `inventory|GET|/api/admin/locationzonetypeaheadinventorymap` |
| 15 | `GET` | `/api/Admin/typeaheadinventorymap` | - | Bearer | `inventory|GET|/api/admin/typeaheadinventorymap` |

<details><summary><code>inventory|PUT|/api/admin/clearinventorymap</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/clearinventorymap`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/clearinventorymap`

</details>

<details><summary><code>inventory|PUT|/api/admin/clearwholelocation</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/clearwholelocation`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/clearwholelocation`

</details>

<details><summary><code>inventory|POST|/api/admin/duplicateitem</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/Admin/duplicateitem`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|POST|/api/admin/duplicateitem`

</details>

<details><summary><code>inventory|DELETE|/api/admin/inventorymap</code> â€” details</summary>

**Method:** `DELETE`
**Path:** `/api/Admin/inventorymap`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|DELETE|/api/admin/inventorymap`

</details>

<details><summary><code>inventory|GET|/api/admin/inventorymap</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/inventorymap`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/inventorymap`

</details>

<details><summary><code>inventory|POST|/api/admin/inventorymap</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/Admin/inventorymap`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|POST|/api/admin/inventorymap`

</details>

<details><summary><code>inventory|PUT|/api/admin/inventorymap</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/inventorymap`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/inventorymap`

</details>

<details><summary><code>inventory|DELETE|/api/admin/inventorymap/location</code> â€” Deletes a location-only row (no item/stock) identified by its LocationCode.
Returns 404 when the loc</summary>

**Method:** `DELETE`
**Path:** `/api/Admin/inventorymap/location`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Summary:** Deletes a location-only row (no item/stock) identified by its LocationCode.
Returns 404 when the location is not found o

**Normalized KEY:** `inventory|DELETE|/api/admin/inventorymap/location`

</details>

<details><summary><code>inventory|DELETE|/api/admin/inventorymap/storagebins/{binid}/zone/{zone}</code> â€” Legacy: bin/zone bulk delete. Returns 200 with CommonResponse<int> on success,
404 with a message wh</summary>

**Method:** `DELETE`
**Path:** `/api/Admin/inventorymap/storagebins/{binId}/zone/{zone}`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Summary:** Legacy: bin/zone bulk delete. Returns 200 with CommonResponse<int> on success,
404 with a message when no rows match, or

**Normalized KEY:** `inventory|DELETE|/api/admin/inventorymap/storagebins/{binid}/zone/{zone}`

</details>

<details><summary><code>inventory|PUT|/api/admin/inventorymapotunquarantine</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/inventorymapotUnquarantine`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/inventorymapotunquarantine`

</details>

<details><summary><code>inventory|PUT|/api/admin/inventorymapotquarantine</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/inventorymapotquarantine`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/inventorymapotquarantine`

</details>

<details><summary><code>inventory|GET|/api/admin/itemdetail</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/itemdetail`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/itemdetail`

</details>

<details><summary><code>inventory|PUT|/api/admin/itemquantity</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/itemquantity`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/itemquantity`

</details>

<details><summary><code>inventory|GET|/api/admin/locationzonetypeaheadinventorymap</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/locationzonetypeaheadinventorymap`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/locationzonetypeaheadinventorymap`

</details>

<details><summary><code>inventory|GET|/api/admin/typeaheadinventorymap</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/typeaheadinventorymap`
**Tag:** InventoryMapAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/typeaheadinventorymap`

</details>

## InventoryMasterAdmin

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/Admin/descriptionbyitem` | - | Bearer | `inventory|GET|/api/admin/descriptionbyitem` |
| 2 | `GET` | `/api/Admin/inventory` | - | Bearer | `inventory|GET|/api/admin/inventory` |
| 3 | `PUT` | `/api/Admin/inventorymaster` | - | Bearer | `inventory|PUT|/api/admin/inventorymaster` |
| 4 | `GET` | `/api/Admin/inventorymasterdata` | - | Bearer | `inventory|GET|/api/admin/inventorymasterdata` |
| 5 | `GET` | `/api/Admin/inventorymasterlocation` | - | Bearer | `inventory|GET|/api/admin/inventorymasterlocation` |
| 6 | `PUT` | `/api/Admin/inventorymasterotquarantine` | - | Bearer | `inventory|PUT|/api/admin/inventorymasterotquarantine` |
| 7 | `PUT` | `/api/Admin/inventorymasterotunQuarantine` | - | Bearer | `inventory|PUT|/api/admin/inventorymasterotunquarantine` |
| 8 | `POST` | `/api/Admin/item` | - | Bearer | `inventory|POST|/api/admin/item` |
| 9 | `POST` | `/api/Admin/itemdelete` | - | Bearer | `inventory|POST|/api/admin/itemdelete` |
| 10 | `GET` | `/api/Admin/itemnumber` | - | Bearer | `inventory|GET|/api/admin/itemnumber` |
| 11 | `PUT` | `/api/Admin/itemnumber` | - | Bearer | `inventory|PUT|/api/admin/itemnumber` |
| 12 | `GET` | `/api/Admin/itemnumbercount` | - | Bearer | `inventory|GET|/api/admin/itemnumbercount` |
| 13 | `POST` | `/api/Admin/kit` | - | Bearer | `inventory|POST|/api/admin/kit` |
| 14 | `PUT` | `/api/Admin/kit` | - | Bearer | `inventory|PUT|/api/admin/kit` |
| 15 | `POST` | `/api/Admin/kitdelete` | - | Bearer | `inventory|POST|/api/admin/kitdelete` |
| 16 | `GET` | `/api/Admin/kits` | - | Bearer | `inventory|GET|/api/admin/kits` |
| 17 | `GET` | `/api/Admin/location` | - | Bearer | `inventory|GET|/api/admin/location` |
| 18 | `GET` | `/api/Admin/nextitemnumber` | - | Bearer | `inventory|GET|/api/admin/nextitemnumber` |
| 19 | `GET` | `/api/Admin/previousitemnumber` | - | Bearer | `inventory|GET|/api/admin/previousitemnumber` |
| 20 | `PUT` | `/api/Admin/reelall` | - | Bearer | `inventory|PUT|/api/admin/reelall` |
| 21 | `PUT` | `/api/Admin/reelquantity` | - | Bearer | `inventory|PUT|/api/admin/reelquantity` |
| 22 | `GET` | `/api/Admin/rts` | - | Bearer | `inventory|GET|/api/admin/rts` |
| 23 | `POST` | `/api/Admin/scancodedelete` | - | Bearer | `inventory|POST|/api/admin/scancodedelete` |
| 24 | `GET` | `/api/Admin/scancodes` | - | Bearer | `inventory|GET|/api/admin/scancodes` |
| 25 | `POST` | `/api/Admin/scancodes` | - | Bearer | `inventory|POST|/api/admin/scancodes` |
| 26 | `PUT` | `/api/Admin/scancodes` | - | Bearer | `inventory|PUT|/api/admin/scancodes` |
| 27 | `GET` | `/api/Admin/validatekit` | - | Bearer | `inventory|GET|/api/admin/validatekit` |

<details><summary><code>inventory|GET|/api/admin/descriptionbyitem</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/descriptionbyitem`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/descriptionbyitem`

</details>

<details><summary><code>inventory|GET|/api/admin/inventory</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/inventory`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/inventory`

</details>

<details><summary><code>inventory|PUT|/api/admin/inventorymaster</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/inventorymaster`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/inventorymaster`

</details>

<details><summary><code>inventory|GET|/api/admin/inventorymasterdata</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/inventorymasterdata`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/inventorymasterdata`

</details>

<details><summary><code>inventory|GET|/api/admin/inventorymasterlocation</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/inventorymasterlocation`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/inventorymasterlocation`

</details>

<details><summary><code>inventory|PUT|/api/admin/inventorymasterotquarantine</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/inventorymasterotquarantine`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/inventorymasterotquarantine`

</details>

<details><summary><code>inventory|PUT|/api/admin/inventorymasterotunquarantine</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/inventorymasterotunQuarantine`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/inventorymasterotunquarantine`

</details>

<details><summary><code>inventory|POST|/api/admin/item</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/Admin/item`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|POST|/api/admin/item`

</details>

<details><summary><code>inventory|POST|/api/admin/itemdelete</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/Admin/itemdelete`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|POST|/api/admin/itemdelete`

</details>

<details><summary><code>inventory|GET|/api/admin/itemnumber</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/itemnumber`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/itemnumber`

</details>

<details><summary><code>inventory|PUT|/api/admin/itemnumber</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/itemnumber`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/itemnumber`

</details>

<details><summary><code>inventory|GET|/api/admin/itemnumbercount</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/itemnumbercount`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/itemnumbercount`

</details>

<details><summary><code>inventory|POST|/api/admin/kit</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/Admin/kit`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|POST|/api/admin/kit`

</details>

<details><summary><code>inventory|PUT|/api/admin/kit</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/kit`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/kit`

</details>

<details><summary><code>inventory|POST|/api/admin/kitdelete</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/Admin/kitdelete`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|POST|/api/admin/kitdelete`

</details>

<details><summary><code>inventory|GET|/api/admin/kits</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/kits`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/kits`

</details>

<details><summary><code>inventory|GET|/api/admin/location</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/location`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/location`

</details>

<details><summary><code>inventory|GET|/api/admin/nextitemnumber</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/nextitemnumber`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/nextitemnumber`

</details>

<details><summary><code>inventory|GET|/api/admin/previousitemnumber</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/previousitemnumber`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/previousitemnumber`

</details>

<details><summary><code>inventory|PUT|/api/admin/reelall</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/reelall`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/reelall`

</details>

<details><summary><code>inventory|PUT|/api/admin/reelquantity</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/reelquantity`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/reelquantity`

</details>

<details><summary><code>inventory|GET|/api/admin/rts</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/rts`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/rts`

</details>

<details><summary><code>inventory|POST|/api/admin/scancodedelete</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/Admin/scancodedelete`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|POST|/api/admin/scancodedelete`

</details>

<details><summary><code>inventory|GET|/api/admin/scancodes</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/scancodes`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/scancodes`

</details>

<details><summary><code>inventory|POST|/api/admin/scancodes</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/Admin/scancodes`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|POST|/api/admin/scancodes`

</details>

<details><summary><code>inventory|PUT|/api/admin/scancodes</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/Admin/scancodes`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/admin/scancodes`

</details>

<details><summary><code>inventory|GET|/api/admin/validatekit</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/validatekit`
**Tag:** InventoryMasterAdmin
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/admin/validatekit`

</details>

## Items

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/inventory/items/{id}` | - | Bearer | `inventory|GET|/api/inventory/items/{id}` |

<details><summary><code>inventory|GET|/api/inventory/items/{id}</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/inventory/items/{id}`
**Tag:** Items
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/inventory/items/{id}`

</details>

## Layouts

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `PUT` | `/api/inventory/layouts/container/{rowCode}` | - | Bearer | `inventory|PUT|/api/inventory/layouts/container/{rowcode}` |
| 2 | `GET` | `/api/inventory/layouts/container/{rowCode}/zone/{zoneCode}` | - | Bearer | `inventory|GET|/api/inventory/layouts/container/{rowcode}/zone/{zonecode}` |

<details><summary><code>inventory|PUT|/api/inventory/layouts/container/{rowcode}</code> â€” Updates the bin layout assignment for a storage container identified by its row code.</summary>

**Method:** `PUT`
**Path:** `/api/inventory/layouts/container/{rowCode}`
**Tag:** Layouts
**Operation ID:** -

**Summary:** Updates the bin layout assignment for a storage container identified by its row code.

**Normalized KEY:** `inventory|PUT|/api/inventory/layouts/container/{rowcode}`

</details>

<details><summary><code>inventory|GET|/api/inventory/layouts/container/{rowcode}/zone/{zonecode}</code> â€” Returns the layout definition for a storage container within a zone.
Always 200: { resource: null } </summary>

**Method:** `GET`
**Path:** `/api/inventory/layouts/container/{rowCode}/zone/{zoneCode}`
**Tag:** Layouts
**Operation ID:** -

**Summary:** Returns the layout definition for a storage container within a zone.
Always 200: { resource: null } when no container/la

**Normalized KEY:** `inventory|GET|/api/inventory/layouts/container/{rowcode}/zone/{zonecode}`

</details>

## LegacyLayouts

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/layouts` | - | Bearer | `inventory|GET|/api/layouts` |
| 2 | `PUT` | `/api/layouts/container/{containerId}` | - | Bearer | `inventory|PUT|/api/layouts/container/{containerid}` |
| 3 | `GET` | `/api/layouts/{layoutId}/binCells` | - | Bearer | `inventory|GET|/api/layouts/{layoutid}/bincells` |

<details><summary><code>inventory|GET|/api/layouts</code> â€” GET api/layouts â€” returns all bin layouts as a bare array.
Each element exposes the legacy BinLayout</summary>

**Method:** `GET`
**Path:** `/api/layouts`
**Tag:** LegacyLayouts
**Operation ID:** -

**Summary:** GET api/layouts â€” returns all bin layouts as a bare array.
Each element exposes the legacy BinLayoutDTO field names so t

**Normalized KEY:** `inventory|GET|/api/layouts`

</details>

<details><summary><code>inventory|PUT|/api/layouts/container/{containerid}</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/layouts/container/{containerId}`
**Tag:** LegacyLayouts
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/layouts/container/{containerid}`

</details>

<details><summary><code>inventory|GET|/api/layouts/{layoutid}/bincells</code> â€” GET api/layouts/{layoutId}/binCells â€” returns all bin cells for a layout as a bare array.
Each eleme</summary>

**Method:** `GET`
**Path:** `/api/layouts/{layoutId}/binCells`
**Tag:** LegacyLayouts
**Operation ID:** -

**Summary:** GET api/layouts/{layoutId}/binCells â€” returns all bin cells for a layout as a bare array.
Each element exposes the legac

**Normalized KEY:** `inventory|GET|/api/layouts/{layoutid}/bincells`

</details>

## LegacyZones

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/zones/carouselZones` | - | Bearer | `inventory|GET|/api/zones/carouselzones` |

<details><summary><code>inventory|GET|/api/zones/carouselzones</code> â€” GET api/zones/carouselZones â€” returns all carousel zones as a bare list of
`{ zone, zoneName }` obje</summary>

**Method:** `GET`
**Path:** `/api/zones/carouselZones`
**Tag:** LegacyZones
**Operation ID:** -

**Summary:** GET api/zones/carouselZones â€” returns all carousel zones as a bare list of
`{ zone, zoneName }` objects, no envelope.


**Normalized KEY:** `inventory|GET|/api/zones/carouselzones`

</details>

## LocationNames

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/inventory/location-names` | - | Bearer | `inventory|GET|/api/inventory/location-names` |
| 2 | `POST` | `/api/inventory/location-names` | - | Bearer | `inventory|POST|/api/inventory/location-names` |
| 3 | `DELETE` | `/api/inventory/location-names/{id}` | - | Bearer | `inventory|DELETE|/api/inventory/location-names/{id}` |
| 4 | `GET` | `/api/inventory/location-names/{id}` | - | Bearer | `inventory|GET|/api/inventory/location-names/{id}` |
| 5 | `PUT` | `/api/inventory/location-names/{id}` | - | Bearer | `inventory|PUT|/api/inventory/location-names/{id}` |

<details><summary><code>inventory|GET|/api/inventory/location-names</code> â€” Get all active location names for the tenant, ordered by Name.</summary>

**Method:** `GET`
**Path:** `/api/inventory/location-names`
**Tag:** LocationNames
**Operation ID:** -

**Summary:** Get all active location names for the tenant, ordered by Name.

**Normalized KEY:** `inventory|GET|/api/inventory/location-names`

</details>

<details><summary><code>inventory|POST|/api/inventory/location-names</code> â€” Create a new location name.
Validates Name uniqueness within the tenant.
Returns 409 Conflict when t</summary>

**Method:** `POST`
**Path:** `/api/inventory/location-names`
**Tag:** LocationNames
**Operation ID:** -

**Summary:** Create a new location name.
Validates Name uniqueness within the tenant.
Returns 409 Conflict when the name already exis

**Normalized KEY:** `inventory|POST|/api/inventory/location-names`

</details>

<details><summary><code>inventory|DELETE|/api/inventory/location-names/{id}</code> â€” Soft-delete a location name (sets IsActive = false).
Returns 404 if the record does not exist or is </summary>

**Method:** `DELETE`
**Path:** `/api/inventory/location-names/{id}`
**Tag:** LocationNames
**Operation ID:** -

**Summary:** Soft-delete a location name (sets IsActive = false).
Returns 404 if the record does not exist or is already soft-deleted

**Normalized KEY:** `inventory|DELETE|/api/inventory/location-names/{id}`

</details>

<details><summary><code>inventory|GET|/api/inventory/location-names/{id}</code> â€” Get an active location name by GUID. Returns 404 if not found or soft-deleted.</summary>

**Method:** `GET`
**Path:** `/api/inventory/location-names/{id}`
**Tag:** LocationNames
**Operation ID:** -

**Summary:** Get an active location name by GUID. Returns 404 if not found or soft-deleted.

**Normalized KEY:** `inventory|GET|/api/inventory/location-names/{id}`

</details>

<details><summary><code>inventory|PUT|/api/inventory/location-names/{id}</code> â€” Update all mutable location name fields (including Name rename and IsActive toggle).
Returns 409 Con</summary>

**Method:** `PUT`
**Path:** `/api/inventory/location-names/{id}`
**Tag:** LocationNames
**Operation ID:** -

**Summary:** Update all mutable location name fields (including Name rename and IsActive toggle).
Returns 409 Conflict when the new n

**Normalized KEY:** `inventory|PUT|/api/inventory/location-names/{id}`

</details>

## Locations

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/inventory/locations` | - | Bearer | `inventory|GET|/api/inventory/locations` |
| 2 | `POST` | `/api/inventory/locations` | - | Bearer | `inventory|POST|/api/inventory/locations` |
| 3 | `GET` | `/api/inventory/locations/by-code/{code}` | - | Bearer | `inventory|GET|/api/inventory/locations/by-code/{code}` |
| 4 | `GET` | `/api/inventory/locations/by-zone/{zoneId}` | - | Bearer | `inventory|GET|/api/inventory/locations/by-zone/{zoneid}` |
| 5 | `GET` | `/api/inventory/locations/locationbegin` | - | Bearer | `inventory|GET|/api/inventory/locations/locationbegin` |
| 6 | `GET` | `/api/inventory/locations/locationend` | - | Bearer | `inventory|GET|/api/inventory/locations/locationend` |
| 7 | `DELETE` | `/api/inventory/locations/{id}` | - | Bearer | `inventory|DELETE|/api/inventory/locations/{id}` |
| 8 | `GET` | `/api/inventory/locations/{id}` | - | Bearer | `inventory|GET|/api/inventory/locations/{id}` |
| 9 | `PUT` | `/api/inventory/locations/{id}` | - | Bearer | `inventory|PUT|/api/inventory/locations/{id}` |

<details><summary><code>inventory|GET|/api/inventory/locations</code> â€” Get all active locations for the tenant.</summary>

**Method:** `GET`
**Path:** `/api/inventory/locations`
**Tag:** Locations
**Operation ID:** -

**Summary:** Get all active locations for the tenant.

**Normalized KEY:** `inventory|GET|/api/inventory/locations`

</details>

<details><summary><code>inventory|POST|/api/inventory/locations</code> â€” Create a new location.
Validates LocationCode uniqueness within (TenantId, ZoneId).
Returns 409 Conf</summary>

**Method:** `POST`
**Path:** `/api/inventory/locations`
**Tag:** Locations
**Operation ID:** -

**Summary:** Create a new location.
Validates LocationCode uniqueness within (TenantId, ZoneId).
Returns 409 Conflict when the code a

**Normalized KEY:** `inventory|POST|/api/inventory/locations`

</details>

<details><summary><code>inventory|GET|/api/inventory/locations/by-code/{code}</code> â€” Get a location by location code string.</summary>

**Method:** `GET`
**Path:** `/api/inventory/locations/by-code/{code}`
**Tag:** Locations
**Operation ID:** -

**Summary:** Get a location by location code string.

**Normalized KEY:** `inventory|GET|/api/inventory/locations/by-code/{code}`

</details>

<details><summary><code>inventory|GET|/api/inventory/locations/by-zone/{zoneid}</code> â€” Get all active locations within a specific zone.</summary>

**Method:** `GET`
**Path:** `/api/inventory/locations/by-zone/{zoneId}`
**Tag:** Locations
**Operation ID:** -

**Summary:** Get all active locations within a specific zone.

**Normalized KEY:** `inventory|GET|/api/inventory/locations/by-zone/{zoneid}`

</details>

<details><summary><code>inventory|GET|/api/inventory/locations/locationbegin</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/inventory/locations/locationbegin`
**Tag:** Locations
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/inventory/locations/locationbegin`

</details>

<details><summary><code>inventory|GET|/api/inventory/locations/locationend</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/inventory/locations/locationend`
**Tag:** Locations
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/inventory/locations/locationend`

</details>

<details><summary><code>inventory|DELETE|/api/inventory/locations/{id}</code> â€” Delete a location.
Returns 409 Conflict when stock exists at the location (mirrors delLocation SP gu</summary>

**Method:** `DELETE`
**Path:** `/api/inventory/locations/{id}`
**Tag:** Locations
**Operation ID:** -

**Summary:** Delete a location.
Returns 409 Conflict when stock exists at the location (mirrors delLocation SP guard).

**Normalized KEY:** `inventory|DELETE|/api/inventory/locations/{id}`

</details>

<details><summary><code>inventory|GET|/api/inventory/locations/{id}</code> â€” Get a location by GUID.</summary>

**Method:** `GET`
**Path:** `/api/inventory/locations/{id}`
**Tag:** Locations
**Operation ID:** -

**Summary:** Get a location by GUID.

**Normalized KEY:** `inventory|GET|/api/inventory/locations/{id}`

</details>

<details><summary><code>inventory|PUT|/api/inventory/locations/{id}</code> â€” Update all mutable location fields (including code rename).
Returns 409 Conflict when the new code c</summary>

**Method:** `PUT`
**Path:** `/api/inventory/locations/{id}`
**Tag:** Locations
**Operation ID:** -

**Summary:** Update all mutable location fields (including code rename).
Returns 409 Conflict when the new code conflicts with anothe

**Normalized KEY:** `inventory|PUT|/api/inventory/locations/{id}`

</details>

## Lookups

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `DELETE` | `/api/inventory/lookups/lookup/{id}` | - | Bearer | `inventory|DELETE|/api/inventory/lookups/lookup/{id}` |
| 2 | `GET` | `/api/inventory/lookups/lookup/{listName}` | - | Bearer | `inventory|GET|/api/inventory/lookups/lookup/{listname}` |
| 3 | `POST` | `/api/inventory/lookups/lookup/{listName}` | - | Bearer | `inventory|POST|/api/inventory/lookups/lookup/{listname}` |
| 4 | `PUT` | `/api/inventory/lookups/lookup/{listName}/{id}` | - | Bearer | `inventory|PUT|/api/inventory/lookups/lookup/{listname}/{id}` |

<details><summary><code>inventory|DELETE|/api/inventory/lookups/lookup/{id}</code> â€” details</summary>

**Method:** `DELETE`
**Path:** `/api/inventory/lookups/lookup/{id}`
**Tag:** Lookups
**Operation ID:** -

**Normalized KEY:** `inventory|DELETE|/api/inventory/lookups/lookup/{id}`

</details>

<details><summary><code>inventory|GET|/api/inventory/lookups/lookup/{listname}</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/inventory/lookups/lookup/{listName}`
**Tag:** Lookups
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/inventory/lookups/lookup/{listname}`

</details>

<details><summary><code>inventory|POST|/api/inventory/lookups/lookup/{listname}</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/inventory/lookups/lookup/{listName}`
**Tag:** Lookups
**Operation ID:** -

**Normalized KEY:** `inventory|POST|/api/inventory/lookups/lookup/{listname}`

</details>

<details><summary><code>inventory|PUT|/api/inventory/lookups/lookup/{listname}/{id}</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/inventory/lookups/lookup/{listName}/{id}`
**Tag:** Lookups
**Operation ID:** -

**Normalized KEY:** `inventory|PUT|/api/inventory/lookups/lookup/{listname}/{id}`

</details>

## ProductImages

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `DELETE` | `/api/ProductImages/ClearItemProductImage/{itemNumber}` | - | Bearer | `inventory|DELETE|/api/productimages/clearitemproductimage/{itemnumber}` |
| 2 | `GET` | `/api/ProductImages/FindProductImageItems/{itemNumberSearchStr}` | - | Bearer | `inventory|GET|/api/productimages/findproductimageitems/{itemnumbersearchstr}` |
| 3 | `GET` | `/api/ProductImages/GetImageData/{id}` | - | Bearer | `inventory|GET|/api/productimages/getimagedata/{id}` |
| 4 | `GET` | `/api/ProductImages/GetItemNumbersUsingSameImage/{itemNumber}` | - | Bearer | `inventory|GET|/api/productimages/getitemnumbersusingsameimage/{itemnumber}` |
| 5 | `GET` | `/api/ProductImages/GetProductImageById/{id}` | - | Bearer | `inventory|GET|/api/productimages/getproductimagebyid/{id}` |
| 6 | `GET` | `/api/ProductImages/GetProductImageByItemNumber/{itemNumber}` | - | Bearer | `inventory|GET|/api/productimages/getproductimagebyitemnumber/{itemnumber}` |
| 7 | `POST` | `/api/ProductImages/SetItemProductImage/{itemNumber}/{productImageId}/{updateAll}` | - | Bearer | `inventory|POST|/api/productimages/setitemproductimage/{itemnumber}/{productimageid}/{updateall}` |
| 8 | `POST` | `/api/ProductImages/UploadProductImage/{itemNumber}/{updateAll}` | - | Bearer | `inventory|POST|/api/productimages/uploadproductimage/{itemnumber}/{updateall}` |

<details><summary><code>inventory|DELETE|/api/productimages/clearitemproductimage/{itemnumber}</code> â€” DELETE api/ProductImages/ClearItemProductImage/{itemNumber}
Removes all image assignments from an it</summary>

**Method:** `DELETE`
**Path:** `/api/ProductImages/ClearItemProductImage/{itemNumber}`
**Tag:** ProductImages
**Operation ID:** -

**Summary:** DELETE api/ProductImages/ClearItemProductImage/{itemNumber}
Removes all image assignments from an item.
Returns 200 OK w

**Normalized KEY:** `inventory|DELETE|/api/productimages/clearitemproductimage/{itemnumber}`

</details>

<details><summary><code>inventory|GET|/api/productimages/findproductimageitems/{itemnumbersearchstr}</code> â€” GET api/ProductImages/FindProductImageItems/{itemNumberSearchStr}
Typeahead: returns items whose Ite</summary>

**Method:** `GET`
**Path:** `/api/ProductImages/FindProductImageItems/{itemNumberSearchStr}`
**Tag:** ProductImages
**Operation ID:** -

**Summary:** GET api/ProductImages/FindProductImageItems/{itemNumberSearchStr}
Typeahead: returns items whose ItemNumber contains the

**Normalized KEY:** `inventory|GET|/api/productimages/findproductimageitems/{itemnumbersearchstr}`

</details>

<details><summary><code>inventory|GET|/api/productimages/getimagedata/{id}</code> â€” GET api/ProductImages/GetImageData/{id}
Returns the raw image bytes for a specific image ID as the a</summary>

**Method:** `GET`
**Path:** `/api/ProductImages/GetImageData/{id}`
**Tag:** ProductImages
**Operation ID:** -

**Summary:** GET api/ProductImages/GetImageData/{id}
Returns the raw image bytes for a specific image ID as the appropriate MIME type

**Normalized KEY:** `inventory|GET|/api/productimages/getimagedata/{id}`

</details>

<details><summary><code>inventory|GET|/api/productimages/getitemnumbersusingsameimage/{itemnumber}</code> â€” GET api/ProductImages/GetItemNumbersUsingSameImage/{itemNumber}
Returns all item numbers that share </summary>

**Method:** `GET`
**Path:** `/api/ProductImages/GetItemNumbersUsingSameImage/{itemNumber}`
**Tag:** ProductImages
**Operation ID:** -

**Summary:** GET api/ProductImages/GetItemNumbersUsingSameImage/{itemNumber}
Returns all item numbers that share the same primary ima

**Normalized KEY:** `inventory|GET|/api/productimages/getitemnumbersusingsameimage/{itemnumber}`

</details>

<details><summary><code>inventory|GET|/api/productimages/getproductimagebyid/{id}</code> â€” GET api/ProductImages/GetProductImageById/{id}
Returns { id, mimeType } for a specific image ID, or </summary>

**Method:** `GET`
**Path:** `/api/ProductImages/GetProductImageById/{id}`
**Tag:** ProductImages
**Operation ID:** -

**Summary:** GET api/ProductImages/GetProductImageById/{id}
Returns { id, mimeType } for a specific image ID, or null if not found.

**Normalized KEY:** `inventory|GET|/api/productimages/getproductimagebyid/{id}`

</details>

<details><summary><code>inventory|GET|/api/productimages/getproductimagebyitemnumber/{itemnumber}</code> â€” GET api/ProductImages/GetProductImageByItemNumber/{itemNumber}
Returns { id, mimeType } for the item</summary>

**Method:** `GET`
**Path:** `/api/ProductImages/GetProductImageByItemNumber/{itemNumber}`
**Tag:** ProductImages
**Operation ID:** -

**Summary:** GET api/ProductImages/GetProductImageByItemNumber/{itemNumber}
Returns { id, mimeType } for the item's primary image, or

**Normalized KEY:** `inventory|GET|/api/productimages/getproductimagebyitemnumber/{itemnumber}`

</details>

<details><summary><code>inventory|POST|/api/productimages/setitemproductimage/{itemnumber}/{productimageid}/{updateall}</code> â€” POST api/ProductImages/SetItemProductImage/{itemNumber}/{productImageId}/{updateAll}
Assigns an exis</summary>

**Method:** `POST`
**Path:** `/api/ProductImages/SetItemProductImage/{itemNumber}/{productImageId}/{updateAll}`
**Tag:** ProductImages
**Operation ID:** -

**Summary:** POST api/ProductImages/SetItemProductImage/{itemNumber}/{productImageId}/{updateAll}
Assigns an existing image (by produ

**Normalized KEY:** `inventory|POST|/api/productimages/setitemproductimage/{itemnumber}/{productimageid}/{updateall}`

</details>

<details><summary><code>inventory|POST|/api/productimages/uploadproductimage/{itemnumber}/{updateall}</code> â€” POST api/ProductImages/UploadProductImage/{itemNumber}/{updateAll}
Uploads a new image file (multipa</summary>

**Method:** `POST`
**Path:** `/api/ProductImages/UploadProductImage/{itemNumber}/{updateAll}`
**Tag:** ProductImages
**Operation ID:** -

**Summary:** POST api/ProductImages/UploadProductImage/{itemNumber}/{updateAll}
Uploads a new image file (multipart/form-data) and as

**Normalized KEY:** `inventory|POST|/api/productimages/uploadproductimage/{itemnumber}/{updateall}`

</details>

## StorageContainers

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/inventory/storage-containers/validate/{rowCode}/zone/{zoneCode}` | - | Bearer | `inventory|GET|/api/inventory/storage-containers/validate/{rowcode}/zone/{zonecode}` |

<details><summary><code>inventory|GET|/api/inventory/storage-containers/validate/{rowcode}/zone/{zonecode}</code> â€” Validates a storage container: checks layout assignment, dedicated locations,
item quantity, and ite</summary>

**Method:** `GET`
**Path:** `/api/inventory/storage-containers/validate/{rowCode}/zone/{zoneCode}`
**Tag:** StorageContainers
**Operation ID:** -

**Summary:** Validates a storage container: checks layout assignment, dedicated locations,
item quantity, and item assignment.
Return

**Normalized KEY:** `inventory|GET|/api/inventory/storage-containers/validate/{rowcode}/zone/{zonecode}`

</details>

## Zones

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/inventory/zones` | - | Bearer | `inventory|GET|/api/inventory/zones` |
| 2 | `POST` | `/api/inventory/zones` | - | Bearer | `inventory|POST|/api/inventory/zones` |
| 3 | `GET` | `/api/inventory/zones/by-code/{code}` | - | Bearer | `inventory|GET|/api/inventory/zones/by-code/{code}` |
| 4 | `GET` | `/api/inventory/zones/carousel-zones` | - | Bearer | `inventory|GET|/api/inventory/zones/carousel-zones` |
| 5 | `GET` | `/api/inventory/zones/locationnamezone` | - | Bearer | `inventory|GET|/api/inventory/zones/locationnamezone` |
| 6 | `DELETE` | `/api/inventory/zones/{id}` | - | Bearer | `inventory|DELETE|/api/inventory/zones/{id}` |
| 7 | `GET` | `/api/inventory/zones/{id}` | - | Bearer | `inventory|GET|/api/inventory/zones/{id}` |
| 8 | `PUT` | `/api/inventory/zones/{id}` | - | Bearer | `inventory|PUT|/api/inventory/zones/{id}` |

<details><summary><code>inventory|GET|/api/inventory/zones</code> â€” Get all active zones for the tenant.
Replaces legacy GET /api/Admin/locationzone.</summary>

**Method:** `GET`
**Path:** `/api/inventory/zones`
**Tag:** Zones
**Operation ID:** -

**Summary:** Get all active zones for the tenant.
Replaces legacy GET /api/Admin/locationzone.

**Normalized KEY:** `inventory|GET|/api/inventory/zones`

</details>

<details><summary><code>inventory|POST|/api/inventory/zones</code> â€” Create a new zone.
Replaces legacy POST /api/Admin/locationzonenew (LocationZoneNewSave).
Validates </summary>

**Method:** `POST`
**Path:** `/api/inventory/zones`
**Tag:** Zones
**Operation ID:** -

**Summary:** Create a new zone.
Replaces legacy POST /api/Admin/locationzonenew (LocationZoneNewSave).
Validates zone code uniqueness

**Normalized KEY:** `inventory|POST|/api/inventory/zones`

</details>

<details><summary><code>inventory|GET|/api/inventory/zones/by-code/{code}</code> â€” Get a zone by code string.</summary>

**Method:** `GET`
**Path:** `/api/inventory/zones/by-code/{code}`
**Tag:** Zones
**Operation ID:** -

**Summary:** Get a zone by code string.

**Normalized KEY:** `inventory|GET|/api/inventory/zones/by-code/{code}`

</details>

<details><summary><code>inventory|GET|/api/inventory/zones/carousel-zones</code> â€” Returns all carousel zones for the tenant.
Replaces legacy GET /zones/carouselZones from PickProApi.</summary>

**Method:** `GET`
**Path:** `/api/inventory/zones/carousel-zones`
**Tag:** Zones
**Operation ID:** -

**Summary:** Returns all carousel zones for the tenant.
Replaces legacy GET /zones/carouselZones from PickProApi.
New route: GET /api

**Normalized KEY:** `inventory|GET|/api/inventory/zones/carousel-zones`

</details>

<details><summary><code>inventory|GET|/api/inventory/zones/locationnamezone</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/inventory/zones/locationnamezone`
**Tag:** Zones
**Operation ID:** -

**Normalized KEY:** `inventory|GET|/api/inventory/zones/locationnamezone`

</details>

<details><summary><code>inventory|DELETE|/api/inventory/zones/{id}</code> â€” Delete a zone.
Replaces legacy POST /api/Admin/locationzonedelete (LocationZoneDelete).
Returns 409 </summary>

**Method:** `DELETE`
**Path:** `/api/inventory/zones/{id}`
**Tag:** Zones
**Operation ID:** -

**Summary:** Delete a zone.
Replaces legacy POST /api/Admin/locationzonedelete (LocationZoneDelete).
Returns 409 Conflict when stock

**Normalized KEY:** `inventory|DELETE|/api/inventory/zones/{id}`

</details>

<details><summary><code>inventory|GET|/api/inventory/zones/{id}</code> â€” Get a zone by GUID.</summary>

**Method:** `GET`
**Path:** `/api/inventory/zones/{id}`
**Tag:** Zones
**Operation ID:** -

**Summary:** Get a zone by GUID.

**Normalized KEY:** `inventory|GET|/api/inventory/zones/{id}`

</details>

<details><summary><code>inventory|PUT|/api/inventory/zones/{id}</code> â€” Update all zone fields (including zone code rename).
Replaces legacy POST /api/Admin/locationzone (L</summary>

**Method:** `PUT`
**Path:** `/api/inventory/zones/{id}`
**Tag:** Zones
**Operation ID:** -

**Summary:** Update all zone fields (including zone code rename).
Replaces legacy POST /api/Admin/locationzone (LocationZoneSave).
Va

**Normalized KEY:** `inventory|PUT|/api/inventory/zones/{id}`

</details>
