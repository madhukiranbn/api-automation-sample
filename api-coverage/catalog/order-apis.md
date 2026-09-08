# Order Service â€” API Catalog

_Generated: 2026-08-12 | Source: Swagger JSON (live endpoint)_

**Total operations: 27**

---

## LocationAssignment

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/Admin/locasscounttable` | - | Bearer | `order|GET|/api/admin/locasscounttable` |
| 2 | `GET` | `/api/Admin/locassputawaytable` | - | Bearer | `order|GET|/api/admin/locassputawaytable` |
| 3 | `GET` | `/api/Admin/locationassignmentpick` | - | Bearer | `order|GET|/api/admin/locationassignmentpick` |
| 4 | `GET` | `/api/Admin/transactiontypecounts` | - | Bearer | `order|GET|/api/admin/transactiontypecounts` |

<details><summary><code>order|GET|/api/admin/locasscounttable</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/locasscounttable`
**Tag:** LocationAssignment
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/admin/locasscounttable`

</details>

<details><summary><code>order|GET|/api/admin/locassputawaytable</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/locassputawaytable`
**Tag:** LocationAssignment
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/admin/locassputawaytable`

</details>

<details><summary><code>order|GET|/api/admin/locationassignmentpick</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/locationassignmentpick`
**Tag:** LocationAssignment
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/admin/locationassignmentpick`

</details>

<details><summary><code>order|GET|/api/admin/transactiontypecounts</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/Admin/transactiontypecounts`
**Tag:** LocationAssignment
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/admin/transactiontypecounts`

</details>

## Lookups

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/lookups/order-line-statuses` | - | Bearer | `order|GET|/api/lookups/order-line-statuses` |
| 2 | `GET` | `/api/lookups/order-sources` | - | Bearer | `order|GET|/api/lookups/order-sources` |
| 3 | `GET` | `/api/lookups/order-states` | - | Bearer | `order|GET|/api/lookups/order-states` |
| 4 | `GET` | `/api/lookups/order-types` | - | Bearer | `order|GET|/api/lookups/order-types` |
| 5 | `GET` | `/api/lookups/wave-statuses` | - | Bearer | `order|GET|/api/lookups/wave-statuses` |

<details><summary><code>order|GET|/api/lookups/order-line-statuses</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/lookups/order-line-statuses`
**Tag:** Lookups
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/lookups/order-line-statuses`

</details>

<details><summary><code>order|GET|/api/lookups/order-sources</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/lookups/order-sources`
**Tag:** Lookups
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/lookups/order-sources`

</details>

<details><summary><code>order|GET|/api/lookups/order-states</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/lookups/order-states`
**Tag:** Lookups
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/lookups/order-states`

</details>

<details><summary><code>order|GET|/api/lookups/order-types</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/lookups/order-types`
**Tag:** Lookups
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/lookups/order-types`

</details>

<details><summary><code>order|GET|/api/lookups/wave-statuses</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/lookups/wave-statuses`
**Tag:** Lookups
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/lookups/wave-statuses`

</details>

## OrderLines

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `DELETE` | `/api/orders/{orderId}/lines/bulk` | - | Bearer | `order|DELETE|/api/orders/{orderid}/lines/bulk` |
| 2 | `DELETE` | `/api/orders/{orderId}/lines/{lineId}` | - | Bearer | `order|DELETE|/api/orders/{orderid}/lines/{lineid}` |

<details><summary><code>order|DELETE|/api/orders/{orderid}/lines/bulk</code> â€” details</summary>

**Method:** `DELETE`
**Path:** `/api/orders/{orderId}/lines/bulk`
**Tag:** OrderLines
**Operation ID:** -

**Normalized KEY:** `order|DELETE|/api/orders/{orderid}/lines/bulk`

</details>

<details><summary><code>order|DELETE|/api/orders/{orderid}/lines/{lineid}</code> â€” details</summary>

**Method:** `DELETE`
**Path:** `/api/orders/{orderId}/lines/{lineId}`
**Tag:** OrderLines
**Operation ID:** -

**Normalized KEY:** `order|DELETE|/api/orders/{orderid}/lines/{lineid}`

</details>

## OrderManager

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/orders/OrderManager/menuindex` | - | Bearer | `order|GET|/api/orders/ordermanager/menuindex` |
| 2 | `PUT` | `/api/orders/OrderManager/order` | - | Bearer | `order|PUT|/api/orders/ordermanager/order` |
| 3 | `DELETE` | `/api/orders/OrderManager/temp` | - | Bearer | `order|DELETE|/api/orders/ordermanager/temp` |
| 4 | `POST` | `/api/orders/OrderManager/tempdata` | - | Bearer | `order|POST|/api/orders/ordermanager/tempdata` |
| 5 | `GET` | `/api/orders/OrderManager/userfielddata` | - | Bearer | `order|GET|/api/orders/ordermanager/userfielddata` |
| 6 | `PUT` | `/api/orders/OrderManager/userfielddata` | - | Bearer | `order|PUT|/api/orders/ordermanager/userfielddata` |

<details><summary><code>order|GET|/api/orders/ordermanager/menuindex</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/orders/OrderManager/menuindex`
**Tag:** OrderManager
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/orders/ordermanager/menuindex`

</details>

<details><summary><code>order|PUT|/api/orders/ordermanager/order</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/orders/OrderManager/order`
**Tag:** OrderManager
**Operation ID:** -

**Normalized KEY:** `order|PUT|/api/orders/ordermanager/order`

</details>

<details><summary><code>order|DELETE|/api/orders/ordermanager/temp</code> â€” details</summary>

**Method:** `DELETE`
**Path:** `/api/orders/OrderManager/temp`
**Tag:** OrderManager
**Operation ID:** -

**Normalized KEY:** `order|DELETE|/api/orders/ordermanager/temp`

</details>

<details><summary><code>order|POST|/api/orders/ordermanager/tempdata</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/orders/OrderManager/tempdata`
**Tag:** OrderManager
**Operation ID:** -

**Normalized KEY:** `order|POST|/api/orders/ordermanager/tempdata`

</details>

<details><summary><code>order|GET|/api/orders/ordermanager/userfielddata</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/orders/OrderManager/userfielddata`
**Tag:** OrderManager
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/orders/ordermanager/userfielddata`

</details>

<details><summary><code>order|PUT|/api/orders/ordermanager/userfielddata</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/orders/OrderManager/userfielddata`
**Tag:** OrderManager
**Operation ID:** -

**Normalized KEY:** `order|PUT|/api/orders/ordermanager/userfielddata`

</details>

## OrderManualTransactions

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/orders/ManualTransaction/locations` | - | Bearer | `order|GET|/api/orders/manualtransaction/locations` |

<details><summary><code>order|GET|/api/orders/manualtransaction/locations</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/orders/ManualTransaction/locations`
**Tag:** OrderManualTransactions
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/orders/manualtransaction/locations`

</details>

## Orders

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `POST` | `/api/orders/OrderManager/ottemp` | - | Bearer | `order|POST|/api/orders/ordermanager/ottemp` |
| 2 | `GET` | `/api/orders/OrderManager/tempdtnew` | - | Bearer | `order|GET|/api/orders/ordermanager/tempdtnew` |
| 3 | `DELETE` | `/api/orders/bulk-delete` | - | Bearer | `order|DELETE|/api/orders/bulk-delete` |
| 4 | `PUT` | `/api/orders/bulk-release` | - | Bearer | `order|PUT|/api/orders/bulk-release` |
| 5 | `GET` | `/api/orders/by-number/{orderNumber}` | - | Bearer | `order|GET|/api/orders/by-number/{ordernumber}` |
| 6 | `POST` | `/api/orders/release` | - | Bearer | `order|POST|/api/orders/release` |
| 7 | `PATCH` | `/api/orders/{id}` | - | Bearer | `order|PATCH|/api/orders/{id}` |
| 8 | `GET` | `/api/v2/orders` | - | Bearer | `order|GET|/api/v2/orders` |

<details><summary><code>order|POST|/api/orders/ordermanager/ottemp</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/orders/OrderManager/ottemp`
**Tag:** Orders
**Operation ID:** -

**Normalized KEY:** `order|POST|/api/orders/ordermanager/ottemp`

</details>

<details><summary><code>order|GET|/api/orders/ordermanager/tempdtnew</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/orders/OrderManager/tempdtnew`
**Tag:** Orders
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/orders/ordermanager/tempdtnew`

</details>

<details><summary><code>order|DELETE|/api/orders/bulk-delete</code> â€” details</summary>

**Method:** `DELETE`
**Path:** `/api/orders/bulk-delete`
**Tag:** Orders
**Operation ID:** -

**Normalized KEY:** `order|DELETE|/api/orders/bulk-delete`

</details>

<details><summary><code>order|PUT|/api/orders/bulk-release</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/orders/bulk-release`
**Tag:** Orders
**Operation ID:** -

**Normalized KEY:** `order|PUT|/api/orders/bulk-release`

</details>

<details><summary><code>order|GET|/api/orders/by-number/{ordernumber}</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/orders/by-number/{orderNumber}`
**Tag:** Orders
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/orders/by-number/{ordernumber}`

</details>

<details><summary><code>order|POST|/api/orders/release</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/orders/release`
**Tag:** Orders
**Operation ID:** -

**Normalized KEY:** `order|POST|/api/orders/release`

</details>

<details><summary><code>order|PATCH|/api/orders/{id}</code> â€” details</summary>

**Method:** `PATCH`
**Path:** `/api/orders/{id}`
**Tag:** Orders
**Operation ID:** -

**Normalized KEY:** `order|PATCH|/api/orders/{id}`

</details>

<details><summary><code>order|GET|/api/v2/orders</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/v2/orders`
**Tag:** Orders
**Operation ID:** -

**Normalized KEY:** `order|GET|/api/v2/orders`

</details>

## order-service.Api

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/` | - | Bearer | `order|GET|` |

<details><summary><code>order|GET|</code> â€” details</summary>

**Method:** `GET`
**Path:** `/`
**Tag:** order-service.Api
**Operation ID:** -

**Normalized KEY:** `order|GET|`

</details>
