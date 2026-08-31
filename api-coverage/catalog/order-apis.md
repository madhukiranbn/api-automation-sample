# API Catalog - order service

- Generated: 2026-08-10
- Source: https://pickpro-order-service-dev.azurewebsites.net/swagger/v1/swagger.json (dev)
- Operation count (catalog): 27

Every endpoint has a stable KEY: `<service>|<METHOD>|<normalized_path>`.

## LocationAssignment

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/Admin/locasscounttable |  | Bearer |  | order\|GET\|/api/admin/locasscounttable |
| 2 | GET | /api/Admin/locassputawaytable |  | Bearer |  | order\|GET\|/api/admin/locassputawaytable |
| 3 | GET | /api/Admin/locationassignmentpick |  | Bearer |  | order\|GET\|/api/admin/locationassignmentpick |
| 4 | GET | /api/Admin/transactiontypecounts |  | Bearer |  | order\|GET\|/api/admin/transactiontypecounts |

<details><summary>order|GET|/api/admin/locasscounttable - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>order|GET|/api/admin/locassputawaytable - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>order|GET|/api/admin/locationassignmentpick - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| OrderNumber | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>order|GET|/api/admin/transactiontypecounts - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## Lookups

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/lookups/order-line-statuses |  | Bearer |  | order\|GET\|/api/lookups/order-line-statuses |
| 2 | GET | /api/lookups/order-sources |  | Bearer |  | order\|GET\|/api/lookups/order-sources |
| 3 | GET | /api/lookups/order-states |  | Bearer |  | order\|GET\|/api/lookups/order-states |
| 4 | GET | /api/lookups/order-types |  | Bearer |  | order\|GET\|/api/lookups/order-types |
| 5 | GET | /api/lookups/wave-statuses |  | Bearer |  | order\|GET\|/api/lookups/wave-statuses |

<details><summary>order|GET|/api/lookups/order-line-statuses - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ActiveOnly | boolean |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>order|GET|/api/lookups/order-sources - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ActiveOnly | boolean |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>order|GET|/api/lookups/order-states - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ActiveOnly | boolean |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>order|GET|/api/lookups/order-types - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ActiveOnly | boolean |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>order|GET|/api/lookups/wave-statuses - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| ActiveOnly | boolean |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## OrderLines

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | DELETE | /api/orders/{orderId}/lines/bulk |  | Bearer |  | order\|DELETE\|/api/orders/{id}/lines/bulk |
| 2 | DELETE | /api/orders/{orderId}/lines/{lineId} |  | Bearer |  | order\|DELETE\|/api/orders/{id}/lines/{id} |

<details><summary>order|DELETE|/api/orders/{id}/lines/bulk - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| orderId | string | yes |  |

Query params: none

Body: `BulkDeleteOrderLinesRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| lineIds | array |  | yes |  |  |
| lineIds | array |  | yes |  |  |
| lineIds[] | string |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>order|DELETE|/api/orders/{id}/lines/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| orderId | string | yes |  |
| lineId | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

## OrderManager

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/orders/OrderManager/menuindex |  | Bearer |  | order\|GET\|/api/orders/ordermanager/menuindex |
| 2 | PUT | /api/orders/OrderManager/order |  | Bearer |  | order\|PUT\|/api/orders/ordermanager/order |
| 3 | DELETE | /api/orders/OrderManager/temp |  | Bearer |  | order\|DELETE\|/api/orders/ordermanager/temp |
| 4 | POST | /api/orders/OrderManager/tempdata |  | Bearer |  | order\|POST\|/api/orders/ordermanager/tempdata |
| 5 | GET | /api/orders/OrderManager/userfielddata |  | Bearer |  | order\|GET\|/api/orders/ordermanager/userfielddata |
| 6 | PUT | /api/orders/OrderManager/userfielddata |  | Bearer |  | order\|PUT\|/api/orders/ordermanager/userfielddata |

<details><summary>order|GET|/api/orders/ordermanager/menuindex - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>order|PUT|/api/orders/ordermanager/order - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateOrderManagerRecordsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| viewType | string |  | yes |  |  |
| orderType | string |  | yes |  |  |
| id | string |  | yes |  |  |
| requiredDate | string |  | yes |  |  |
| notes | string |  | yes |  |  |
| priority | string |  | yes |  |  |
| user1 | string |  | yes |  |  |
| user2 | string |  | yes |  |  |
| user3 | string |  | yes |  |  |
| user4 | string |  | yes |  |  |
| user5 | string |  | yes |  |  |
| user6 | string |  | yes |  |  |
| user7 | string |  | yes |  |  |
| user8 | string |  | yes |  |  |
| user9 | string |  | yes |  |  |
| user10 | string |  | yes |  |  |
| emergency | string |  | yes |  |  |
| label | string |  | yes |  |  |
| checkRequiredDate | boolean |  |  |  |  |
| checkNotes | boolean |  |  |  |  |
| checkPriority | boolean |  |  |  |  |
| checkUser1 | boolean |  |  |  |  |
| checkUser2 | boolean |  |  |  |  |
| checkUser3 | boolean |  |  |  |  |
| checkUser4 | boolean |  |  |  |  |
| checkUser5 | boolean |  |  |  |  |
| checkUser6 | boolean |  |  |  |  |
| checkUser7 | boolean |  |  |  |  |
| checkUser8 | boolean |  |  |  |  |
| checkUser9 | boolean |  |  |  |  |
| checkUser10 | boolean |  |  |  |  |
| checkEmergency | boolean |  |  |  |  |
| checkLabel | boolean |  |  |  |  |
| orderId | string (uuid) |  | yes |  |  |
| orderLineId | string (uuid) |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>order|DELETE|/api/orders/ordermanager/temp - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>order|POST|/api/orders/ordermanager/tempdata - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `OrderManagerTempRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| startRow | string |  | yes |  |  |
| endRow | string |  | yes |  |  |
| sortCol | string |  | yes |  |  |
| sortOrder | string |  | yes |  |  |
| searchColumn | string |  | yes |  |  |
| searchString | string |  | yes |  |  |
| sortColumn | string |  | yes |  |  |
| col | string |  | yes |  |  |
| colVal1 | string |  | yes |  |  |
| colVal2 | string |  | yes |  |  |
| whereClause | string |  | yes |  |  |
| transType | string |  | yes |  |  |
| viewType | string |  | yes |  |  |
| orderType | string |  | yes |  |  |
| maxOrders | string |  | yes |  |  |
| filter | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>order|GET|/api/orders/ordermanager/userfielddata - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| orderLineId | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>order|PUT|/api/orders/ordermanager/userfielddata - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| orderLineId | string |  | None |  |
| orderId | string |  | None |  |

Body: `UpdateOrderLineUserFieldsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| userField1 | string |  | yes |  |  |
| userField2 | string |  | yes |  |  |
| userField3 | string |  | yes |  |  |
| userField4 | string |  | yes |  |  |
| userField5 | string |  | yes |  |  |
| userField6 | string |  | yes |  |  |
| userField7 | string |  | yes |  |  |
| userField8 | string |  | yes |  |  |
| userField9 | string |  | yes |  |  |
| userField10 | string |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

## OrderManualTransactions

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/orders/ManualTransaction/locations |  | Bearer |  | order\|GET\|/api/orders/manualtransaction/locations |

<details><summary>order|GET|/api/orders/manualtransaction/locations - full contract</summary>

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

## Orders

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | DELETE | /api/orders/bulk-delete |  | Bearer |  | order\|DELETE\|/api/orders/bulk-delete |
| 2 | PUT | /api/orders/bulk-release |  | Bearer |  | order\|PUT\|/api/orders/bulk-release |
| 3 | GET | /api/orders/by-number/{orderNumber} |  | Bearer |  | order\|GET\|/api/orders/by-number/{id} |
| 4 | POST | /api/orders/OrderManager/ottemp |  | Bearer |  | order\|POST\|/api/orders/ordermanager/ottemp |
| 5 | GET | /api/orders/OrderManager/tempdtnew |  | Bearer |  | order\|GET\|/api/orders/ordermanager/tempdtnew |
| 6 | POST | /api/orders/release |  | Bearer |  | order\|POST\|/api/orders/release |
| 7 | PATCH | /api/orders/{id} |  | Bearer |  | order\|PATCH\|/api/orders/{id} |
| 8 | GET | /api/v2/orders |  | Bearer |  | order\|GET\|/api/v2/orders |

<details><summary>order|DELETE|/api/orders/bulk-delete - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `BulkDeleteOrdersRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| items | array |  | yes |  |  |
| items | array |  | yes |  |  |
| items[].orderId | string (uuid) |  |  |  |  |
| items[].orderLineIds | array |  | yes |  |  |
| items[].orderLineIds | array |  | yes |  |  |
| items[].orderLineIds[] | string |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>order|PUT|/api/orders/bulk-release - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `BulkReleaseOrdersRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| orderIds | array |  | yes |  |  |
| orderIds | array |  | yes |  |  |
| orderIds[] | string |  |  |  |  |
| orderLineIds | array |  | yes |  |  |
| orderLineIds | array |  | yes |  |  |
| orderLineIds[] | string |  |  |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>order|GET|/api/orders/by-number/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| orderNumber | string | yes |  |

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| orderType | string |  | None |  |
| sourceId | integer |  | None |  |
| viewType | string |  | None |  |
| pageNumber | integer |  | 0 |  |
| pageSize | integer |  | 50 |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>order|POST|/api/orders/ordermanager/ottemp - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `CreateOrderRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| id | string (uuid) |  | yes |  |  |
| orderNumber | string | yes |  |  | minLength: 1 |
| typeId | object (OrderTypeEnum) |  |  |  |  |
| typeId | integer |  |  | 1, 2, 3, 4 |  |
| sourceId | object (OrderSourceEnum) |  |  |  |  |
| sourceId | integer |  |  | 1, 2 |  |
| clientCustomerId | string (uuid) |  | yes |  |  |
| importExportJobId | string |  | yes |  |  |
| priority | integer (int32) |  | yes |  |  |
| requiredDate | string (date-time) |  | yes |  |  |
| orderNotes | string |  | yes |  |  |
| emergency | boolean |  |  |  |  |
| label | boolean |  |  |  |  |
| inProcess | boolean |  |  |  |  |
| lines | array |  | yes |  |  |
| lines | array |  | yes |  |  |
| lines[].id | string (uuid) |  | yes |  |  |
| lines[].lineNumber | integer (int32) |  |  |  |  |
| lines[].itemId | string (uuid) |  |  |  |  |
| lines[].sourceId | integer (int32) |  | yes |  |  |
| lines[].requestedQuantity | integer (int32) |  |  |  |  |
| lines[].unitOfMeasureId | string (uuid) |  | yes |  |  |
| lines[].lotNumber | string |  | yes |  |  |
| lines[].orderLineNotes | string |  | yes |  |  |
| lines[].toteId | string (uuid) |  | yes |  |  |
| lines[].userFields | object |  | yes |  |  |
| lines[].statusId | integer (int32) |  | yes |  |  |
| lines[].transactionOps | string |  | yes |  |  |
| lines[].locationClassifierId | string (uuid) |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>order|GET|/api/orders/ordermanager/tempdtnew - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| TransType | integer |  | None |  |
| FromDate | string |  | None |  |
| ToDate | string |  | None |  |
| OrderNumber | string |  | None |  |
| SearchColumn | string |  | None |  |
| SearchString | string |  | None |  |
| SortCol | integer |  | None |  |
| SortOrder | string |  | None |  |
| StartRow | integer |  | None |  |
| EndRow | integer |  | None |  |
| MaxOrders | string |  | None |  |
| OrderType | string |  | None |  |
| Col | string |  | None |  |
| WhereClause | string |  | None |  |
| ColVal1 | string |  | None |  |
| ColVal2 | string |  | None |  |
| ViewType | string |  | None |  |
| Filter | string |  | None |  |
| SourceId | integer |  | None |  |
| ClientCustomerId | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>order|POST|/api/orders/release - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `ReleaseOrdersRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| allowPartialRelease | boolean |  |  |  |  |
| orderNumber | string | yes |  |  | minLength: 1 |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>order|PATCH|/api/orders/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: `PatchOrderRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| priority | integer (int32) |  | yes |  |  |

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>order|GET|/api/v2/orders - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| TransType | integer |  | None |  |
| FromDate | string |  | None |  |
| ToDate | string |  | None |  |
| OrderNumber | string |  | None |  |
| SearchColumn | string |  | None |  |
| SearchString | string |  | None |  |
| SortCol | integer |  | None |  |
| SortOrder | string |  | None |  |
| StartRow | integer |  | None |  |
| EndRow | integer |  | None |  |
| MaxOrders | string |  | None |  |
| OrderType | string |  | None |  |
| Col | string |  | None |  |
| WhereClause | string |  | None |  |
| ColVal1 | string |  | None |  |
| ColVal2 | string |  | None |  |
| ViewType | string |  | None |  |
| Filter | string |  | None |  |
| SourceId | integer |  | None |  |
| ClientCustomerId | string |  | None |  |

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## order-service.Api

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | / |  | Bearer |  | order\|GET\|/ |

<details><summary>order|GET|/ - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>
