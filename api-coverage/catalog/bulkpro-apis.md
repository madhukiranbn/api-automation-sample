# API Catalog - bulkpro service

- Generated: 2026-08-10
- Source: settings Swagger (filtered by BulkPro tags), dev
- Operation count (catalog): 6

Every endpoint has a stable KEY: `<service>|<METHOD>|<normalized_path>`.

## BulkProApp

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/bulkpro/App |  | Bearer |  | bulkpro\|GET\|/api/settings/bulkpro/app |
| 2 | DELETE | /api/settings/bulkpro/App/{id} |  | Bearer |  | bulkpro\|DELETE\|/api/settings/bulkpro/app/{id} |
| 3 | PUT | /api/settings/bulkpro/App/{id} |  | Bearer |  | bulkpro\|PUT\|/api/settings/bulkpro/app/{id} |

<details><summary>bulkpro|GET|/api/settings/bulkpro/app - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`BulkProAppResponseIReadOnlyListApiResponse`): Entries found and returned.
  - Fields: success, data, data, data[].id, data[].appName, data[].licenseKey, data[].appUrl, data[].appDisplayName, data[].appOrder, data[].appVersion, data[].status, data[].isActive, data[].userSecurityEnabled, data[].wsSecurityEnabled, data[].sessionTimeoutMinutes ...
- Status 404 (`StringApiResponse`): No entries exist for this tenant.
  - Fields: success, data, message, errorCode
- Status 401: Unauthorized — missing or invalid JWT.
- Status 500: Unexpected server error.

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>bulkpro|DELETE|/api/settings/bulkpro/app/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | integer | yes | Primary key of the entry to delete. |

Query params: none

Body: none

**Responses**

- Status 200 (`BooleanApiResponse`): Entry deleted successfully.
  - Fields: success, data, message, errorCode
- Status 404 (`BooleanApiResponse`): No entry found for the supplied id.
  - Fields: success, data, message, errorCode
- Status 401: Unauthorized — missing or invalid JWT.
- Status 500: Unexpected server error.

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>bulkpro|PUT|/api/settings/bulkpro/app/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | integer | yes | Primary key of the entry to update. |

Query params: none

Body: `UpdateBulkProAppRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| licenseKey | string |  | yes |  |  |
| appUrl | string |  | yes |  |  |
| appDisplayName | string | yes |  |  | minLength: 1 |
| appOrder | integer (int32) |  |  |  |  |
| appVersion | string | yes |  |  | maxLength: 20; minLength: 1 |
| status | string | yes |  |  | maxLength: 50; minLength: 1 |
| isActive | boolean |  |  |  |  |
| userSecurityEnabled | boolean |  |  |  |  |
| wsSecurityEnabled | boolean |  |  |  |  |
| sessionTimeoutMinutes | integer (int32) |  |  |  |  |

**Responses**

- Status 200 (`BulkProAppResponseApiResponse`): Entry updated successfully.
  - Fields: success, data, data.id, data.appName, data.licenseKey, data.appUrl, data.appDisplayName, data.appOrder, data.appVersion, data.status, data.isActive, data.userSecurityEnabled, data.wsSecurityEnabled, data.sessionTimeoutMinutes, data.createdDate ...
- Status 400 (`StringApiResponse`): Validation error in request body.
  - Fields: success, data, message, errorCode
- Status 404 (`StringApiResponse`): No entry found for the supplied id.
  - Fields: success, data, message, errorCode
- Status 401: Unauthorized — missing or invalid JWT.
- Status 500: Unexpected server error.

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

## BulkProMenuSettings

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/bulkpro/config/menus | Returns all BulkPro menu entries for the | Bearer |  | bulkpro\|GET\|/api/settings/bulkpro/config/menus |
| 2 | DELETE | /api/settings/bulkpro/config/menus/{menuName} | Deletes a BulkPro menu entry by its menu | Bearer |  | bulkpro\|DELETE\|/api/settings/bulkpro/config/menus/{id} |
| 3 | PUT | /api/settings/bulkpro/config/menus/{menuName} | Updates an existing BulkPro menu entry b | Bearer |  | bulkpro\|PUT\|/api/settings/bulkpro/config/menus/{id} |

<details><summary>bulkpro|GET|/api/settings/bulkpro/config/menus - full contract</summary>

_Returns all BulkPro menu entries for the authenticated tenant, ordered by DisplayOrder.
Replaces legacy MENULIST operation._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`BulkProMenusResponseApiResponse`): OK
  - Fields: success, data, data.menus, data.menus, data.menus[].id, data.menus[].appID, data.menus[].appName, data.menus[].menuName, data.menus[].menuDisplayName, data.menus[].menuUrl, data.menus[].parentMenuName, data.menus[].status, data.menus[].displayOrder, data.menus[].userSecurity, message ...

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>bulkpro|DELETE|/api/settings/bulkpro/config/menus/{id} - full contract</summary>

_Deletes a BulkPro menu entry by its menu name.
Replaces legacy MENUDEL operation._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| menuName | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 404 (`ProblemDetails`): Not Found
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>bulkpro|PUT|/api/settings/bulkpro/config/menus/{id} - full contract</summary>

_Updates an existing BulkPro menu entry by its menu name.
Replaces legacy MENUUPD operation._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| menuName | string | yes |  |

Query params: none

Body: `UpdateBulkProMenuRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| appID | integer (int32) | yes |  |  |  |
| menuDisplayName | string | yes |  |  | maxLength: 255; minLength: 1 |
| menuUrl | string |  | yes |  | maxLength: 255 |
| parentMenuName | string |  | yes |  | maxLength: 255 |
| status | string |  | yes |  | maxLength: 255 |
| displayOrder | integer (int32) |  |  |  |  |
| userSecurity | boolean |  |  |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 404 (`ProblemDetails`): Not Found
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>
