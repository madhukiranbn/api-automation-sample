# API Catalog - settings service

- Generated: 2026-08-10
- Source: https://pickpro-settings-service-dev.azurewebsites.net/swagger/v1/swagger.json (dev)
- Operation count (catalog): 106

Every endpoint has a stable KEY: `<service>|<METHOD>|<normalized_path>`.

## ApplicationMaster

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/applications | Returns all application entries for the  | Bearer |  | settings\|GET\|/api/settings/applications |
| 2 | GET | /api/settings/applications/{id} | Returns a single application entry by it | Bearer |  | settings\|GET\|/api/settings/applications/{id} |
| 3 | PUT | /api/settings/applications/{id} |  | Bearer |  | settings\|PUT\|/api/settings/applications/{id} |

<details><summary>settings|GET|/api/settings/applications - full contract</summary>

_Returns all application entries for the tenant.
Filter by product using optional query params: isLogixProApp, isBulkProApp._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| isLogixProApp | boolean |  | None |  |
| isBulkProApp | boolean |  | None |  |

Body: none

**Responses**

- Status 200 (`ApplicationMasterResponseIReadOnlyListApiResponse`): Entries found and returned.
  - Fields: success, data, data, data[].id, data[].appName, data[].appDisplayName, data[].appUrl, data[].licenseKey, data[].isActive, data[].userSecurityEnabled, data[].wsSecurityEnabled, data[].isLogixProApp, data[].isBulkProApp, data[].appOrder, data[].appVersion ...
- Status 404 (`StringApiResponse`): No entries exist for this tenant.
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|GET|/api/settings/applications/{id} - full contract</summary>

_Returns a single application entry by its integer Id._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | integer | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`ApplicationMasterResponseApiResponse`): Entry found and returned.
  - Fields: success, data, data.id, data.appName, data.appDisplayName, data.appUrl, data.licenseKey, data.isActive, data.userSecurityEnabled, data.wsSecurityEnabled, data.isLogixProApp, data.isBulkProApp, data.appOrder, data.appVersion, data.status ...
- Status 404 (`StringApiResponse`): No entry found for the supplied id.
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PUT|/api/settings/applications/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | integer | yes | Integer primary key of the entry to update. |

Query params: none

Body: `UpdateApplicationMasterRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| appDisplayName | string | yes |  |  | minLength: 1 |
| licenseKey | string |  | yes |  |  |
| appUrl | string |  | yes |  |  |
| appOrder | integer (int32) |  |  |  |  |
| appVersion | string | yes |  |  | minLength: 1 |
| status | string | yes |  |  | minLength: 1 |
| isActive | boolean |  |  |  |  |
| userSecurityEnabled | boolean |  |  |  |  |
| wsSecurityEnabled | boolean |  |  |  |  |
| isLogixProApp | boolean |  |  |  |  |
| isBulkProApp | boolean |  |  |  |  |
| sessionTimeoutMinutes | integer (int32) |  |  |  |  |

**Responses**

- Status 200 (`ApplicationMasterResponseApiResponse`): Entry updated successfully.
  - Fields: success, data, data.id, data.appName, data.appDisplayName, data.appUrl, data.licenseKey, data.isActive, data.userSecurityEnabled, data.wsSecurityEnabled, data.isLogixProApp, data.isBulkProApp, data.appOrder, data.appVersion, data.status ...
- Status 400 (`StringApiResponse`): Validation error in request body.
  - Fields: success, data, message, errorCode
- Status 404 (`StringApiResponse`): No entry found for the supplied id.
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

## BulkZoneSettings

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/workstations/bulk-zones |  | Bearer |  | settings\|GET\|/api/settings/workstations/bulk-zones |
| 2 | POST | /api/settings/workstations/bulk-zones |  | Bearer |  | settings\|POST\|/api/settings/workstations/bulk-zones |

<details><summary>settings|GET|/api/settings/workstations/bulk-zones - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`BulkZonesResponseApiResponse`): OK
  - Fields: success, data, data.orderSort, data.allowOverpick, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|POST|/api/settings/workstations/bulk-zones - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `AddBulkZoneRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| zone | string |  | yes |  |  |
| orderSort | string |  | yes |  |  |
| allowOverpick | boolean |  |  |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

## BulkZones

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | DELETE | /api/settings/workstations/bulk-zone | Removes a single saved zone from the cal | Bearer |  | settings\|DELETE\|/api/settings/workstations/bulk-zone |
| 2 | GET | /api/settings/workstations/bulk-zone | Returns the bulk-zone codes already save | Bearer |  | settings\|GET\|/api/settings/workstations/bulk-zone |
| 3 | POST | /api/settings/workstations/bulk-zone | Adds a single zone to the calling workst | Bearer |  | settings\|POST\|/api/settings/workstations/bulk-zone |
| 4 | PUT | /api/settings/workstations/bulk-zone | Renames an existing saved zone for the c | Bearer |  | settings\|PUT\|/api/settings/workstations/bulk-zone |
| 5 | GET | /api/settings/workstations/bulk-zone/available | Returns the catalogue of zones eligible  | Bearer |  | settings\|GET\|/api/settings/workstations/bulk-zone/available |
| 6 | DELETE | /api/settings/workstations/bulk-zone/bulk | Bulk-removes a list of zone codes from t | Bearer |  | settings\|DELETE\|/api/settings/workstations/bulk-zone/bulk |
| 7 | POST | /api/settings/workstations/bulk-zone/bulk | Bulk-adds a list of zone codes to the ca | Bearer |  | settings\|POST\|/api/settings/workstations/bulk-zone/bulk |

<details><summary>settings|DELETE|/api/settings/workstations/bulk-zone - full contract</summary>

_Removes a single saved zone from the calling workstation's list.
Replaces legacy `DELETE /api/zones/bulkzone?zone=XX` consumed by
`preferences.component.ts → deleteBulkPickBulkZone()`._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| zone | string |  | None | Zone code to remove (query string). |

Body: none

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>settings|GET|/api/settings/workstations/bulk-zone - full contract</summary>

_Returns the bulk-zone codes already saved for the calling workstation.
Replaces legacy `GET /api/zones/bulkzone` consumed by
`preferences.component.ts → bulkPickBulkZone()` and
`bulk-transaction.component.ts → loadSelectedZones()`._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`BulkZoneItemIReadOnlyListApiResponse`): OK
  - Fields: success, data, data, data[].wsid, data[].zone, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|POST|/api/settings/workstations/bulk-zone - full contract</summary>

_Adds a single zone to the calling workstation's selection list.
Replaces legacy `POST /api/zones/bulkzone` consumed by
`preferences.component.ts → addBulkPickBulkZone()`._

**Request**

Path params: none

Query params: none

Body: `AddBulkZoneRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| zone | string |  | yes |  |  |
| orderSort | string |  | yes |  |  |
| allowOverpick | boolean |  |  |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 422 (`BooleanApiResponse`): Unprocessable Content
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>settings|PUT|/api/settings/workstations/bulk-zone - full contract</summary>

_Renames an existing saved zone for the calling workstation
(delete-then-insert semantics, matching legacy behaviour).
Replaces legacy `PUT /api/zones/bulkzone` consumed by
`preferences.component.ts → addupdateBulkPickBulkZone()`._

**Request**

Path params: none

Query params: none

Body: `UpdateBulkZoneRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| oldZone | string | yes |  |  | maxLength: 255; minLength: 1 |
| newZone | string | yes |  |  | maxLength: 255; minLength: 1 |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 404 (`BooleanApiResponse`): Not Found
  - Fields: success, data, message, errorCode
- Status 409 (`BooleanApiResponse`): Conflict
  - Fields: success, data, message, errorCode
- Status 422 (`BooleanApiResponse`): Unprocessable Content
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|GET|/api/settings/workstations/bulk-zone/available - full contract</summary>

_Returns the catalogue of zones eligible for Bulk-Pick selection
(non-carousel zones for the calling tenant).
Replaces legacy `GET /api/zones` consumed by
`preferences.component.ts → bulkPickZones()`._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`AvailableZoneItemIReadOnlyListApiResponse`): OK
  - Fields: success, data, data, data[].zone, data[].locationName, data[].carousel, data[].cartonFlow, data[].includeCfCarouselPick, data[].includeInTransactions, data[].includeInAutoBatch, data[].label1, data[].label2, data[].label3, data[].label4, data[].replenishmentZone ...
- Status 503 (`AvailableZoneItemIReadOnlyListApiResponse`): Service Unavailable
  - Fields: success, data, data, data[].zone, data[].locationName, data[].carousel, data[].cartonFlow, data[].includeCfCarouselPick, data[].includeInTransactions, data[].includeInAutoBatch, data[].label1, data[].label2, data[].label3, data[].label4, data[].replenishmentZone ...

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|DELETE|/api/settings/workstations/bulk-zone/bulk - full contract</summary>

_Bulk-removes a list of zone codes from the calling workstation's
selection (Remove-All button on the SPA).
Replaces legacy `DELETE /api/zones/bulkzones` consumed by
`preferences.component.ts → removeAllZones()`._

**Request**

Path params: none

Query params: none

Body: `inline`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| (array) | array |  |  |  |  |
| [] | string |  |  |  |  |

**Responses**

- Status 200 (`BulkZoneBulkResultApiResponse`): OK
  - Fields: success, data, data.count, data.message, message, errorCode
- Status 400 (`BulkZoneBulkResultApiResponse`): Bad Request
  - Fields: success, data, data.count, data.message, message, errorCode

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>settings|POST|/api/settings/workstations/bulk-zone/bulk - full contract</summary>

_Bulk-adds a list of zone codes to the calling workstation's selection
(Add-All button on the SPA).
Replaces legacy `POST /api/zones/bulkzones` consumed by
`preferences.component.ts → addAllZones()`._

**Request**

Path params: none

Query params: none

Body: `inline`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| (array) | array |  |  |  |  |
| [] | string |  |  |  |  |

**Responses**

- Status 200 (`BulkZoneBulkResultApiResponse`): OK
  - Fields: success, data, data.count, data.message, message, errorCode
- Status 400 (`BulkZoneBulkResultApiResponse`): Bad Request
  - Fields: success, data, data.count, data.message, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

## ConsolidationSettings

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/consolidation |  | Bearer |  | settings\|GET\|/api/settings/consolidation |
| 2 | PUT | /api/settings/consolidation |  | Bearer |  | settings\|PUT\|/api/settings/consolidation |
| 3 | GET | /api/settings/consolidation/markout |  | Bearer |  | settings\|GET\|/api/settings/consolidation/markout |
| 4 | PUT | /api/settings/consolidation/markout |  | Bearer |  | settings\|PUT\|/api/settings/consolidation/markout |
| 5 | PUT | /api/settings/consolidation/shipping |  | Bearer |  | settings\|PUT\|/api/settings/consolidation/shipping |

<details><summary>settings|GET|/api/settings/consolidation - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`ConsolidationSettingsResponseApiResponse`): OK
  - Fields: success, data, data.packingListDefault, data.defaultLookupType, data.verifyEachItem, data.autoCompleteBackordersAt, data.packingListSort, data.allowPacking, data.confirmAndPacking, data.autoPrintContainerPL, data.autoPrintOrderPl, data.autoPrintContainerLabel, data.enterContainerId, data.defaultTextForContainerId, data.confirmQuantity ...
- Status 400 (`ProblemDetails`): Bad Request
  - Fields: type, title, status, detail, instance
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PUT|/api/settings/consolidation - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateConsolidationSettingsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| packingListDefault | string |  | yes |  |  |
| verifyEachItem | string |  | yes |  |  |
| packingListSort | string |  | yes |  |  |
| defaultLookupType | string |  | yes |  |  |
| autoCompleteBackordersAt | boolean |  | yes |  |  |
| stageNonPickProOrders | boolean |  | yes |  |  |
| emailPickingSlip | boolean |  | yes |  |  |
| validateStagingLocations | boolean |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`ProblemDetails`): Bad Request
  - Fields: type, title, status, detail, instance
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|GET|/api/settings/consolidation/markout - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PUT|/api/settings/consolidation/markout - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateMarkoutSettingsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| defaultViewType | string |  | yes |  |  |
| autoPrintMarkoutReport | boolean |  | yes |  |  |
| autoPrintToteManifest | boolean |  | yes |  |  |
| autoPrintToteManifest2 | boolean |  | yes |  |  |
| decrementInvOnCompletion | boolean |  | yes |  |  |
| currentStatus | boolean |  | yes |  |  |
| short | boolean |  | yes |  |  |
| missed | boolean |  | yes |  |  |
| shipShort | boolean |  | yes |  |  |
| complete | boolean |  | yes |  |  |
| notInducted | boolean |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`ProblemDetails`): Bad Request
  - Fields: type, title, status, detail, instance
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|PUT|/api/settings/consolidation/shipping - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateShippingSettingsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| allowShipping | boolean |  | yes |  |  |
| allowPacking | boolean |  | yes |  |  |
| confirmAndPacking | boolean |  | yes |  |  |
| confirmQuantity | boolean |  | yes |  |  |
| autoPrintContainerPL | boolean |  | yes |  |  |
| autoPrintOrderPl | boolean |  | yes |  |  |
| autoPrintContainerLabel | boolean |  | yes |  |  |
| enterContainerId | boolean |  | yes |  |  |
| defaultTextForContainerId | string |  | yes |  |  |
| freight | boolean |  | yes |  |  |
| freight1 | boolean |  | yes |  |  |
| freight2 | boolean |  | yes |  |  |
| weight | boolean |  | yes |  |  |
| length | boolean |  | yes |  |  |
| width | boolean |  | yes |  |  |
| height | boolean |  | yes |  |  |
| cube | boolean |  | yes |  |  |
| userField1 | boolean |  | yes |  |  |
| userField1Alias | string |  | yes |  |  |
| userField2 | boolean |  | yes |  |  |
| userField2Alias | string |  | yes |  |  |
| userField3 | boolean |  | yes |  |  |
| userField3Alias | string |  | yes |  |  |
| userField4 | boolean |  | yes |  |  |
| userField4Alias | string |  | yes |  |  |
| userField5 | boolean |  | yes |  |  |
| userField5Alias | string |  | yes |  |  |
| userField6 | boolean |  | yes |  |  |
| userField6Alias | string |  | yes |  |  |
| userField7 | boolean |  | yes |  |  |
| userField7Alias | string |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`ProblemDetails`): Bad Request
  - Fields: type, title, status, detail, instance
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

## DeviceSettings

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/devices | Returns a paginated, optionally zone-fil | Bearer |  | settings\|GET\|/api/settings/devices |
| 2 | POST | /api/settings/devices | Inserts a new device configuration recor | Bearer |  | settings\|POST\|/api/settings/devices |
| 3 | GET | /api/settings/devices/information |  | Bearer |  | settings\|GET\|/api/settings/devices/information |
| 4 | PUT | /api/settings/devices/zone-update-all | Bulk-updates communication settings (bau | Bearer |  | settings\|PUT\|/api/settings/devices/zone-update-all |
| 5 | DELETE | /api/settings/devices/{id} | Deletes the device configuration record  | Bearer |  | settings\|DELETE\|/api/settings/devices/{id} |

<details><summary>settings|GET|/api/settings/devices - full contract</summary>

_Returns a paginated, optionally zone-filtered list of device configuration rows._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| StartRow | integer |  | None |  |
| EndRow | integer |  | None |  |
| SortColumn | string |  | None |  |
| SortOrder | string |  | None |  |
| ZoneId | string |  | None |  |

Body: none

**Responses**

- Status 200 (`DeviceSettingTableResponseApiResponse`): OK
  - Fields: success, data, data.recordsTotal, data.recordsFiltered, data.devicePreferences, data.devicePreferences, data.devicePreferences[].id, data.devicePreferences[].deviceId, data.devicePreferences[].zoneId, data.devicePreferences[].deviceType, data.devicePreferences[].deviceNumber, data.devicePreferences[].modelId, data.devicePreferences[].modelName, data.devicePreferences[].controllerId, data.devicePreferences[].controllerName ...
- Status 400 (`DeviceSettingTableResponseApiResponse`): Bad Request
  - Fields: success, data, data.recordsTotal, data.recordsFiltered, data.devicePreferences, data.devicePreferences, data.devicePreferences[].id, data.devicePreferences[].deviceId, data.devicePreferences[].zoneId, data.devicePreferences[].deviceType, data.devicePreferences[].deviceNumber, data.devicePreferences[].modelId, data.devicePreferences[].modelName, data.devicePreferences[].controllerId, data.devicePreferences[].controllerName ...

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|POST|/api/settings/devices - full contract</summary>

_Inserts a new device configuration record or updates an existing one._

**Request**

Path params: none

Query params: none

Body: `UpsertDeviceSettingRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| id | string (uuid) |  |  |  |  |
| zoneId | string (uuid) |  |  |  |  |
| deviceType | string |  | yes |  |  |
| deviceNumber | string |  | yes |  |  |
| modelId | string (uuid) |  | yes |  |  |
| controllerId | string (uuid) |  | yes |  |  |
| controllerTermPort | string |  | yes |  |  |
| arrowDirection | string |  | yes |  |  |
| lightDirection | string |  | yes |  |  |
| useLaserPointer | boolean |  |  |  |  |
| lightTreeNumber | integer (int32) |  |  |  |  |
| beginAddress | integer (int32) |  |  |  |  |
| displayPositions | integer (int32) |  |  |  |  |
| displayCharacters | integer (int32) |  |  |  |  |
| pairKey | string |  | yes |  |  |
| hostPCComPort | string |  | yes |  |  |
| baudRate | integer (int32) |  | yes |  |  |
| parity | string |  | yes |  |  |
| wordLength | integer (int32) |  | yes |  |  |
| stopBit | integer (int32) |  | yes |  |  |

**Responses**

- Status 200 (`GuidApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`ValidationProblemDetailsApiResponse`): Bad Request
  - Fields: success, data, data.type, data.title, data.status, data.detail, data.instance, data.errors, message, errorCode

**Inverse (cleanup) endpoint:** DELETE /api/settings/devices/{id}

</details>

<details><summary>settings|GET|/api/settings/devices/information - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| id | string |  | None |  |

Body: none

**Responses**

- Status 200 (`DeviceSettingDetailResponseApiResponse`): OK
  - Fields: success, data, data.id, data.deviceId, data.zoneId, data.deviceType, data.deviceNumber, data.modelId, data.modelName, data.controllerId, data.controllerName, data.controllerTermPort, data.arrowDirection, data.lightDirection, data.useLaserPointer ...
- Status 404 (`DeviceSettingDetailResponseApiResponse`): Not Found
  - Fields: success, data, data.id, data.deviceId, data.zoneId, data.deviceType, data.deviceNumber, data.modelId, data.modelName, data.controllerId, data.controllerName, data.controllerTermPort, data.arrowDirection, data.lightDirection, data.useLaserPointer ...

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PUT|/api/settings/devices/zone-update-all - full contract</summary>

_Bulk-updates communication settings (baud rate, parity, word length, stop bit,
host PC COM port) for all device configuration records, or only for records in
the specified zone. At least one communication field must be provided._

**Request**

Path params: none

Query params: none

Body: `UpdateAllOrZoneDeviceSettingsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| zoneId | string (uuid) |  | yes |  |  |
| baudRate | integer (int32) |  | yes |  |  |
| parity | string |  | yes |  |  |
| wordLength | integer (int32) |  | yes |  |  |
| stopBit | integer (int32) |  | yes |  |  |
| hostPCComPort | string |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode
- Status 404 (`BooleanApiResponse`): Not Found
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|DELETE|/api/settings/devices/{id} - full contract</summary>

_Deletes the device configuration record identified by `id`._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 404 (`BooleanApiResponse`): Not Found
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

## FlowRackSettings

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/workstations/carton-flow | Returns the carton flow zone identifier  | Bearer |  | settings\|GET\|/api/settings/workstations/carton-flow |
| 2 | PUT | /api/settings/workstations/carton-flow | Persists the selected carton flow zone f | Bearer |  | settings\|PUT\|/api/settings/workstations/carton-flow |
| 3 | GET | /api/settings/workstations/carton-flow/zones | Returns the list of available carton flo | Bearer |  | settings\|GET\|/api/settings/workstations/carton-flow/zones |

<details><summary>settings|GET|/api/settings/workstations/carton-flow - full contract</summary>

_Returns the carton flow zone identifier currently saved for the calling
workstation. Replaces legacy `GET /api/flowrackreplenish/wslocation`
(`SelWSPrefCFID`)._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`WorkstationCartonFlowResponseApiResponse`): OK
  - Fields: success, data, data.cartonFlowId, message, errorCode
- Status 404 (`WorkstationCartonFlowResponseApiResponse`): Not Found
  - Fields: success, data, data.cartonFlowId, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PUT|/api/settings/workstations/carton-flow - full contract</summary>

_Persists the selected carton flow zone for the calling workstation.
Replaces the FlowRack-specific code path of legacy
`PUT /api/admin/workstationsettings`._

**Request**

Path params: none

Query params: none

Body: `UpdateCartonFlowRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| cartonFlowId | string |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode
- Status 404 (`BooleanApiResponse`): Not Found
  - Fields: success, data, message, errorCode
- Status 422 (`BooleanApiResponse`): Unprocessable Content
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|GET|/api/settings/workstations/carton-flow/zones - full contract</summary>

_Returns the list of available carton flow zones for the dropdown,
including the synthetic `("No","Not a Carton Flow Zone")` row.
Replaces legacy `GET /api/admin/loczonescartonflow` (`SelLocZonesCartonFlow`)._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`CartonFlowZoneItemIReadOnlyListApiResponse`): OK
  - Fields: success, data, data, data[].zone, data[].locationName, message, errorCode
- Status 404 (`CartonFlowZoneItemIReadOnlyListApiResponse`): Not Found
  - Fields: success, data, data, data[].zone, data[].locationName, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## GlobalConfig

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/global-config/menu | Gets aggregated global menu data: printe | Bearer |  | settings\|GET\|/api/global-config/menu |
| 2 | DELETE | /api/global-config/workstations/{workstationId} | Removes an app assignment from the speci | Bearer |  | settings\|DELETE\|/api/global-config/workstations/{id} |
| 3 | GET | /api/global-config/workstations/{workstationId}/apps | Gets the list of apps assigned to the sp | Bearer |  | settings\|GET\|/api/global-config/workstations/{id}/apps |
| 4 | POST | /api/global-config/workstations/{workstationId}/apps | Assigns an app to the specified workstat | Bearer |  | settings\|POST\|/api/global-config/workstations/{id}/apps |
| 5 | GET | /api/global-config/workstations/{workstationId}/default-app | Gets the default app name for the specif | Bearer |  | settings\|GET\|/api/global-config/workstations/{id}/default-app |
| 6 | POST | /api/global-config/workstations/{workstationId}/default-app | Sets the default app for the specified w | Bearer |  | settings\|POST\|/api/global-config/workstations/{id}/default-app |
| 7 | GET | /api/GlobalConfig/applicense | Legacy shape: dictionary of app licenses | Bearer |  | settings\|GET\|/api/globalconfig/applicense |
| 8 | GET | /api/GlobalConfig/appnamebyworkstation | Fetch app names assigned to a workstatio | Bearer |  | settings\|GET\|/api/globalconfig/appnamebyworkstation |
| 9 | GET | /api/GlobalConfig/menu | Legacy shape: aggregated menu data. Back | Bearer |  | settings\|GET\|/api/globalconfig/menu |
| 10 | GET | /api/GlobalConfig/workstationapp | Legacy shape: list of assigned app names | Bearer |  | settings\|GET\|/api/globalconfig/workstationapp |
| 11 | POST | /api/GlobalConfig/workstationapp | Legacy shape: add an app to a workstatio | Bearer |  | settings\|POST\|/api/globalconfig/workstationapp |
| 12 | GET | /api/GlobalConfig/workstationdefaultapp | Legacy shape: get the default app name ( | Bearer |  | settings\|GET\|/api/globalconfig/workstationdefaultapp |
| 13 | POST | /api/GlobalConfig/workstationdefaultapp | Legacy shape: set the default app for a  | Bearer |  | settings\|POST\|/api/globalconfig/workstationdefaultapp |
| 14 | POST | /api/GlobalConfig/workstationdefaultapp/delete | Legacy shape: remove an app assignment f | Bearer |  | settings\|POST\|/api/globalconfig/workstationdefaultapp/delete |

<details><summary>settings|GET|/api/global-config/menu - full contract</summary>

_Gets aggregated global menu data: printers, workstations.
Replaces legacy GET /GlobalConfig/menu._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`GlobalMenuResponseApiResponse`): OK
  - Fields: success, data, data.connectionString, data.connectionString, data.connectionString[].connectionName, data.connectionString[].serverName, data.connectionString[].databaseName, data.printers, data.printers, data.printers[].printerName, data.printers[].printerAddress, data.printers[].label, data.workstations, data.workstations, data.workstations[].pcName ...
- Status 500 (`ObjectApiResponse`): Internal Server Error
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|DELETE|/api/global-config/workstations/{id} - full contract</summary>

_Removes an app assignment from the specified workstation.
Replaces legacy DELETE /GlobalConfig/workstationapp._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| workstationId | string | yes |  |

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| appName | string |  | None |  |

Body: none

**Responses**

- Status 200 (`WorkstationAppAssignmentResponseApiResponse`): OK
  - Fields: success, data, data.wsid, data.appId, data.appName, message, errorCode
- Status 404 (`WorkstationAppAssignmentResponseApiResponse`): Not Found
  - Fields: success, data, data.wsid, data.appId, data.appName, message, errorCode

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>settings|GET|/api/global-config/workstations/{id}/apps - full contract</summary>

_Gets the list of apps assigned to the specified workstation.
Returns array of app names. Replaces legacy GET /GlobalConfig/workstationapp._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| workstationId | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`StringIReadOnlyListApiResponse`): OK
  - Fields: success, data, data, data[], message, errorCode
- Status 500 (`ObjectApiResponse`): Internal Server Error
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|POST|/api/global-config/workstations/{id}/apps - full contract</summary>

_Assigns an app to the specified workstation.
Replaces legacy POST /GlobalConfig/workstationapp._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| workstationId | string | yes |  |

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| appName | string |  | None |  |

Body: none

**Responses**

- Status 200 (`WorkstationAppAssignmentResponseApiResponse`): OK
  - Fields: success, data, data.wsid, data.appId, data.appName, message, errorCode
- Status 400 (`WorkstationAppAssignmentResponseApiResponse`): Bad Request
  - Fields: success, data, data.wsid, data.appId, data.appName, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>settings|GET|/api/global-config/workstations/{id}/default-app - full contract</summary>

_Gets the default app name for the specified workstation.
Replaces legacy GET /GlobalConfig/workstationdefaultapp._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| workstationId | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`StringApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 404 (`StringApiResponse`): Not Found
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|POST|/api/global-config/workstations/{id}/default-app - full contract</summary>

_Sets the default app for the specified workstation.
Pass empty string or null to clear the default app.
Replaces legacy POST /GlobalConfig/workstationdefaultapp._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| workstationId | string | yes |  |

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| appName | string |  | None |  |

Body: none

**Responses**

- Status 200 (`WorkstationAppAssignmentResponseApiResponse`): OK
  - Fields: success, data, data.wsid, data.appId, data.appName, message, errorCode
- Status 400 (`WorkstationAppAssignmentResponseApiResponse`): Bad Request
  - Fields: success, data, data.wsid, data.appId, data.appName, message, errorCode
- Status 404 (`WorkstationAppAssignmentResponseApiResponse`): Not Found
  - Fields: success, data, data.wsid, data.appId, data.appName, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>settings|GET|/api/globalconfig/applicense - full contract</summary>

_Legacy shape: dictionary of app licenses keyed by AppName. Backs FE
`GlobalConfigApiService.AppLicense()`
(LogixPro.Client/.../workstation.component.ts:135). Replaces legacy
GET /api/GlobalConfig/applicense
(LegacyPickProApi/.../GlobalConfigController.cs:208-214)._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| isLogixProApp | boolean |  | None |  |
| isBulkProApp | boolean |  | None |  |

Body: none

**Responses**

- Status 200 (`StringAppLicenseDtoDictionaryApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 500 (`ObjectApiResponse`): Internal Server Error
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|GET|/api/globalconfig/appnamebyworkstation - full contract</summary>

_Fetch app names assigned to a workstation, along with their licenses and permissions._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| workstationId | string |  | None |  |
| isLogixProApp | boolean |  | None |  |
| isBulkProApp | boolean |  | None |  |

Body: none

**Responses**

- Status 200 (`AppNameByWorkstationResponseApiResponse`): OK
  - Fields: success, data, data.appLicenses, data.wsAllAppPermission, data.wsAllAppPermission, data.wsAllAppPermission[], message, errorCode
- Status 500 (`AppNameByWorkstationResponseApiResponse`): Internal Server Error
  - Fields: success, data, data.appLicenses, data.wsAllAppPermission, data.wsAllAppPermission, data.wsAllAppPermission[], message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|GET|/api/globalconfig/menu - full contract</summary>

_Legacy shape: aggregated menu data. Backs FE
`GlobalConfigApiService.GlobalMenu(payload)`
(LogixPro.Client/.../workstation.component.ts:113). Replaces legacy
GET /api/GlobalConfig/menu (LegacyPickProApi/.../GlobalConfigController.cs:83-89).
The FE only consumes `res.data.workstations`; extra query fields
sent by the FE payload are ignored, matching legacy which model-bound
only `MenuRequest.Username` from query._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`GlobalMenuResponseApiResponse`): OK
  - Fields: success, data, data.connectionString, data.connectionString, data.connectionString[].connectionName, data.connectionString[].serverName, data.connectionString[].databaseName, data.printers, data.printers, data.printers[].printerName, data.printers[].printerAddress, data.printers[].label, data.workstations, data.workstations, data.workstations[].pcName ...
- Status 500 (`ObjectApiResponse`): Internal Server Error
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|GET|/api/globalconfig/workstationapp - full contract</summary>

_Legacy shape: list of assigned app names for a workstation. Backs FE
`GlobalConfigApiService.getWorkstationapp(payload)`
(LogixPro.Client/.../workstation.component.ts:177). Replaces legacy
GET /api/GlobalConfig/workstationapp
(LegacyPickProApi/.../GlobalConfigController.cs:253-259).
GUID rule: `workstationid` becomes Guid._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| workstationid | string |  | None |  |

Body: none

**Responses**

- Status 200 (`StringIReadOnlyListApiResponse`): OK
  - Fields: success, data, data, data[], message, errorCode
- Status 500 (`ObjectApiResponse`): Internal Server Error
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|POST|/api/globalconfig/workstationapp - full contract</summary>

_Legacy shape: add an app to a workstation via Settings.Application.DTOs.Requests.WSAppRequest
body. Backs FE `GlobalConfigApiService.workstationapp(payload)`
(LogixPro.Client/.../workstation.component.ts:289). Replaces legacy
POST /api/GlobalConfig/workstationapp
(LegacyPickProApi/.../GlobalConfigController.cs:270-283).
Response echoes the request in `data`, matching legacy._

**Request**

Path params: none

Query params: none

Body: `WSAppRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| wsid | string (uuid) |  |  |  |  |
| appName | string |  | yes |  |  |

**Responses**

- Status 200 (`WSAppRequestApiResponse`): OK
  - Fields: success, data, data.wsid, data.appName, message, errorCode
- Status 400 (`WSAppRequestApiResponse`): Bad Request
  - Fields: success, data, data.wsid, data.appName, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>settings|GET|/api/globalconfig/workstationdefaultapp - full contract</summary>

_Legacy shape: get the default app name (as a plain string) for a
workstation. Backs FE `GlobalConfigApiService.workstationdefaultapp(payload)`
(LogixPro.Client/.../workstation.component.ts:202). Replaces legacy
GET /api/GlobalConfig/workstationdefaultapp
(LegacyPickProApi/.../GlobalConfigController.cs:261-268)._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| workstationid | string |  | None |  |

Body: none

**Responses**

- Status 200 (`StringApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 404 (`StringApiResponse`): Not Found
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|POST|/api/globalconfig/workstationdefaultapp - full contract</summary>

_Legacy shape: set the default app for a workstation via
Settings.Application.DTOs.Requests.WSAppRequest body. Backs FE
`GlobalConfigApiService.WorkStationDefaultAppAddDefault(payload)`
(LogixPro.Client/.../workstation.component.ts:261). Replaces legacy
POST /api/GlobalConfig/workstationdefaultapp
(LegacyPickProApi/.../GlobalConfigController.cs:285-298).
Response echoes the request in `data`, matching legacy._

**Request**

Path params: none

Query params: none

Body: `WSAppRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| wsid | string (uuid) |  |  |  |  |
| appName | string |  | yes |  |  |

**Responses**

- Status 200 (`WSAppRequestApiResponse`): OK
  - Fields: success, data, data.wsid, data.appName, message, errorCode
- Status 400 (`WSAppRequestApiResponse`): Bad Request
  - Fields: success, data, data.wsid, data.appName, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>settings|POST|/api/globalconfig/workstationdefaultapp/delete - full contract</summary>

_Legacy shape: remove an app assignment from a workstation via
Settings.Application.DTOs.Requests.WSAppRequest body. Backs FE
`GlobalConfigApiService.WorkStationAppDelete(payload)`
(LogixPro.Client/.../workstation.component.ts:279). Replaces legacy
POST /api/GlobalConfig/workstationdefaultapp/delete
(LegacyPickProApi/.../GlobalConfigController.cs:317-330). Note the
legacy path is deliberately kept_

**Request**

Path params: none

Query params: none

Body: `WSAppRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| wsid | string (uuid) |  |  |  |  |
| appName | string |  | yes |  |  |

**Responses**

- Status 200 (`WSAppRequestApiResponse`): OK
  - Fields: success, data, data.wsid, data.appName, message, errorCode
- Status 400 (`WSAppRequestApiResponse`): Bad Request
  - Fields: success, data, data.wsid, data.appName, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

## GridView

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/gridviews/{viewName}/columns |  | Bearer |  | settings\|GET\|/api/settings/gridviews/{id}/columns |

<details><summary>settings|GET|/api/settings/gridviews/{id}/columns - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| viewName | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`GridViewGetResponse`): OK
  - Fields: data, data, data[].id, data[].columnName, data[].defaultSortOrder, data[].isVisible, responseMessage, isExecuted, statusCode, messages
- Status 404 (`GridViewGetResponse`): Not Found
  - Fields: data, data, data[].id, data[].columnName, data[].defaultSortOrder, data[].isVisible, responseMessage, isExecuted, statusCode, messages

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## InductionSettings

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/induction |  | Bearer |  | settings\|GET\|/api/settings/induction |
| 2 | PUT | /api/settings/induction/auto-print-putaway |  | Bearer |  | settings\|PUT\|/api/settings/induction/auto-print-putaway |
| 3 | PUT | /api/settings/induction/misc |  | Bearer |  | settings\|PUT\|/api/settings/induction/misc |
| 4 | PUT | /api/settings/induction/pick |  | Bearer |  | settings\|PUT\|/api/settings/induction/pick |
| 5 | PUT | /api/settings/induction/pick-tote-induction |  | Bearer |  | settings\|PUT\|/api/settings/induction/pick-tote-induction |
| 6 | PUT | /api/settings/induction/print |  | Bearer |  | settings\|PUT\|/api/settings/induction/print |
| 7 | PUT | /api/settings/induction/putaway |  | Bearer |  | settings\|PUT\|/api/settings/induction/putaway |
| 8 | PUT | /api/settings/induction/reel-tracking |  | Bearer |  | settings\|PUT\|/api/settings/induction/reel-tracking |
| 9 | PUT | /api/settings/induction/system |  | Bearer |  | settings\|PUT\|/api/settings/induction/system |

<details><summary>settings|GET|/api/settings/induction - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`InductionSettingsResponseApiResponse`): OK
  - Fields: success, data, data.systemSettings, data.systemSettings.useDefaultFilter, data.systemSettings.useDefaultZone, data.systemSettings.defaultBatchQty, data.systemSettings.defaultCells, data.systemSettings.shortMethod, data.systemSettings.selectIfOne, data.systemSettings.validateTotes, data.systemSettings.autoForwardReplenish, data.systemSettings.createItemMaster, data.systemSettings.sapLocationTransactions, data.systemSettings.stripScan, data.systemSettings.stripSide ...

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PUT|/api/settings/induction/auto-print-putaway - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateInductionAutoPrintPutAwayRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| autoPrintPutAwayLabel | boolean |  | yes |  |  |
| autoPrintPutAwayLabelsFilterField | string |  | yes |  |  |
| autoPrintPutAwayLabelsFilterValue | string |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|PUT|/api/settings/induction/misc - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateInductionMiscSettingsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| trackInductionLocation | boolean |  | yes |  |  |
| inductionLocation | string |  | yes |  |  |
| stageUsingBulkPro | boolean |  | yes |  |  |
| stageVelocityCode | string |  | yes |  |  |
| defaultSuperBatchSize | integer (int32) |  | yes |  |  |
| confirmSuperBatch | boolean |  | yes |  |  |
| superBatchFilter | string |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|PUT|/api/settings/induction/pick - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateInductionPickSettingsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| autoSelectPickOrders | boolean |  | yes |  |  |
| pickOrderSort | string |  | yes |  |  |
| autoPickToteIds | boolean |  | yes |  |  |
| carouselPickToteIds | boolean |  | yes |  |  |
| offCarouselPickToteIds | boolean |  | yes |  |  |
| usePickBatchManager | boolean |  | yes |  |  |
| carouselBatchIdsPicks | boolean |  | yes |  |  |
| offCarouselBatchIdsPicks | boolean |  | yes |  |  |
| useInZonePickScreen | boolean |  | yes |  |  |
| autoPrintCaseLabel | boolean |  | yes |  |  |
| excludeOrdersInReprocess | boolean |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|PUT|/api/settings/induction/pick-tote-induction - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateInductionPickToteInductionSettingsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| maxQuantityPerToteNonSuperBatch | integer (int32) |  | yes |  |  |
| maxQuantityPerToteSuperBatch | integer (int32) |  | yes |  |  |
| defaultZoneGroup | string |  | yes |  |  |
| displayToastMessages | boolean |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|PUT|/api/settings/induction/print - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateInductionPrintSettingsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| autoPrintCrossDockLabel | boolean |  | yes |  |  |
| autoPrintPickLabels | boolean |  | yes |  |  |
| pickLabelsOnePerQty | boolean |  | yes |  |  |
| autoPrintPickToteLabels | boolean |  | yes |  |  |
| autoPrintPutAwayToteLabels | boolean |  | yes |  |  |
| autoPrintOffCarouselPickList | boolean |  | yes |  |  |
| autoPrintOffCarouselPutAwayList | boolean |  | yes |  |  |
| requestNumberOfPutAwayLabels | boolean |  | yes |  |  |
| autoPrintPutLabsLabels | boolean |  | yes |  |  |
| maxNumberOfPutAwayLabels | integer (int32) |  | yes |  |  |
| printDirectlyToPrinter | boolean |  | yes |  |  |
| autoPrintPickBatchList | boolean |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|PUT|/api/settings/induction/putaway - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateInductionPutAwaySettingsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| autoPutAwayToteIds | boolean |  | yes |  |  |
| defaultPutAwayPriority | integer (int32) |  | yes |  |  |
| defaultPutAwayQuantity | integer (int32) |  | yes |  |  |
| splitShortPutAway | boolean |  | yes |  |  |
| defaultPutAwayShortQuantity | string |  | yes |  |  |
| putAwayInductionScreen | string |  | yes |  |  |
| carouselBatchIdsPutAways | boolean |  | yes |  |  |
| offCarouselBatchIdsPutAways | boolean |  | yes |  |  |
| createPutAwayAdjustments | boolean |  | yes |  |  |
| defaultPutAwayScanType | string |  | yes |  |  |
| dontAllowOverReceipt | boolean |  | yes |  |  |
| autoAssignAllZones | boolean |  | yes |  |  |
| purchaseOrderRequired | boolean |  | yes |  |  |
| newPutAwayForSameSku | boolean |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|PUT|/api/settings/induction/reel-tracking - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateInductionReelTrackingRequest`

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
| orderNumberPrefix | string |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|PUT|/api/settings/induction/system - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateInductionSystemSettingsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| useDefaultFilter | boolean |  | yes |  |  |
| useDefaultZone | boolean |  | yes |  |  |
| defaultBatchQty | integer (int32) |  | yes |  |  |
| defaultCells | integer (int32) |  | yes |  |  |
| shortMethod | string |  | yes |  |  |
| selectIfOne | boolean |  | yes |  |  |
| validateTotes | boolean |  | yes |  |  |
| autoForwardReplenish | boolean |  | yes |  |  |
| createItemMaster | boolean |  | yes |  |  |
| sapLocationTransactions | boolean |  | yes |  |  |
| stripScan | boolean |  | yes |  |  |
| stripSide | string |  | yes |  |  |
| stripNumber | integer (int32) |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

## Lookup

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | DELETE | /api/settings/lookup/entry/{id} | Hard-deletes an entry from any typed loo | Bearer |  | settings\|DELETE\|/api/settings/lookup/entry/{id} |
| 2 | GET | /api/settings/lookup/entry/{listKey} | Returns all active entries for the speci | Bearer |  | settings\|GET\|/api/settings/lookup/entry/{id} |
| 3 | POST | /api/settings/lookup/entry/{listKey} | Creates a new entry in the specified loo | Bearer |  | settings\|POST\|/api/settings/lookup/entry/{id} |
| 4 | PUT | /api/settings/lookup/entry/{listKey}/{id} | Updates an existing entry in the specifi | Bearer |  | settings\|PUT\|/api/settings/lookup/entry/{id}/{id} |
| 5 | DELETE | /api/settings/lookup/{id} | Soft-deletes an entry from any lookup li | Bearer |  | settings\|DELETE\|/api/settings/lookup/{id} |
| 6 | GET | /api/settings/lookup/{listName} | "listname" valid entries are Adjustment  | Bearer |  | settings\|GET\|/api/settings/lookup/{id} |
| 7 | POST | /api/settings/lookup/{listName} | Creates a new entry in the named lookup  | Bearer |  | settings\|POST\|/api/settings/lookup/{id} |
| 8 | PUT | /api/settings/lookup/{listName}/{id} | Updates an existing entry in the named l | Bearer |  | settings\|PUT\|/api/settings/lookup/{id}/{id} |

<details><summary>settings|DELETE|/api/settings/lookup/entry/{id} - full contract</summary>

_Hard-deletes an entry from any typed lookup list by its primary key alone.
No list key is required — the entry is identified solely by id.
Returns `200 OK` with `data = true` on success._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes | The primary key of the entry to delete. |

Query params: none

Body: none

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 404 (`BooleanApiResponse`): Not Found
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>settings|GET|/api/settings/lookup/entry/{id} - full contract</summary>

_Returns all active entries for the specified lookup list, ordered ascending by sequence.

Supported listKey values:
`BlindInduct`, `HotMove`, `HotPick`,
`HotPut`, `ShortPick`, `PutAwayChangeQty`._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| listKey | string | yes | The route key identifying the entry lookup list. |

Query params: none

Body: none

**Responses**

- Status 200 (`LookupEntryResponseIReadOnlyListApiResponse`): OK
  - Fields: success, data, data, data[].id, data[].valueName, data[].value, data[].sequence, message, errorCode
- Status 400 (`StringApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|POST|/api/settings/lookup/entry/{id} - full contract</summary>

_Creates a new entry in the specified lookup list.
Returns `201 Created` with the newly created entry on success._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| listKey | string | yes | The route key identifying the entry lookup list. |

Query params: none

Body: `LookupEntryRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| valueName | string |  | yes |  |  |
| value | string | yes |  |  | minLength: 1 |
| sequence | integer (int32) |  |  |  | maximum: 2147483647; minimum: 1 |

**Responses**

- Status 201 (`LookupEntryResponseApiResponse`): Created
  - Fields: success, data, data.id, data.valueName, data.value, data.sequence, message, errorCode
- Status 400 (`StringApiResponse`): Bad Request
  - Fields: success, data, message, errorCode
- Status 409 (`LookupEntryResponseApiResponse`): Conflict
  - Fields: success, data, data.id, data.valueName, data.value, data.sequence, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>settings|PUT|/api/settings/lookup/entry/{id}/{id} - full contract</summary>

_Updates an existing entry in the specified lookup list by its primary key.
Returns `200 OK` with `data = true` on success._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| listKey | string | yes | The route key identifying the entry lookup list. |
| id | string | yes | The primary key of the entry to update. |

Query params: none

Body: `LookupEntryRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| valueName | string |  | yes |  |  |
| value | string | yes |  |  | minLength: 1 |
| sequence | integer (int32) |  |  |  | maximum: 2147483647; minimum: 1 |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`StringApiResponse`): Bad Request
  - Fields: success, data, message, errorCode
- Status 404 (`BooleanApiResponse`): Not Found
  - Fields: success, data, message, errorCode
- Status 409 (`BooleanApiResponse`): Conflict
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|DELETE|/api/settings/lookup/{id} - full contract</summary>

_Soft-deletes an entry from any lookup list by its primary key._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes | The primary key of the entry to delete. |

Query params: none

Body: none

**Responses**

- Status 200 (`LookupValueDeleteResponseApiResponse`): OK
  - Fields: success, data, data.value, message, errorCode
- Status 404 (`LookupValueDeleteResponseApiResponse`): Not Found
  - Fields: success, data, data.value, message, errorCode

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>settings|GET|/api/settings/lookup/{id} - full contract</summary>

_"listname" valid entries are Adjustment Lookup Setup, UserField1, UserField2._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| listName | string | yes | The route key identifying the lookup list. |

Query params: none

Body: none

**Responses**

- Status 200 (`LookupValueItemIReadOnlyListApiResponse`): OK
  - Fields: success, data, data, data[].id, data[].codeValue, message, errorCode
- Status 400 (`StringApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|POST|/api/settings/lookup/{id} - full contract</summary>

_Creates a new entry in the named lookup list._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| listName | string | yes | The route key identifying the lookup list. |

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

<details><summary>settings|PUT|/api/settings/lookup/{id}/{id} - full contract</summary>

_Updates an existing entry in the named lookup list by its primary key._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| listName | string | yes | The route key identifying the lookup list. |
| id | string | yes | The primary key of the entry to update. |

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

## OrderManagerSettings

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/order-manager |  | Bearer |  | settings\|GET\|/api/settings/order-manager |
| 2 | PUT | /api/settings/order-manager |  | Bearer |  | settings\|PUT\|/api/settings/order-manager |

<details><summary>settings|GET|/api/settings/order-manager - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`OrderManagerSettingsResponseApiResponse`): OK
  - Fields: success, data, data.maxOrders, data.allowInProc, data.allowPartRel, data.defUserFields, data.printDirectly, data.viewType, data.orderType, data.customReport, data.customAdmin, data.customAdminText, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PUT|/api/settings/order-manager - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateOrderManagerSettingsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| maxOrders | integer (int32) |  | yes |  |  |
| allowInProc | boolean |  | yes |  |  |
| allowPartRel | boolean |  | yes |  |  |
| defUserFields | boolean |  | yes |  |  |
| printDirectly | boolean |  | yes |  |  |
| viewType | string |  | yes |  |  |
| orderType | string |  | yes |  |  |
| customReport | string |  | yes |  |  |
| customAdmin | string |  | yes |  |  |
| customAdminText | string |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

## Params

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | DELETE | /api/settings/params | Deletes all tenant param overrides for t | Bearer |  | settings\|DELETE\|/api/settings/params |
| 2 | GET | /api/settings/params | Retrieves all active tenant params (sett | Bearer |  | settings\|GET\|/api/settings/params |
| 3 | GET | /api/settings/params/paged | Retrieves a paginated list of tenant par | Bearer |  | settings\|GET\|/api/settings/params/paged |
| 4 | DELETE | /api/settings/params/{id} | Deletes a tenant-specific param override | Bearer |  | settings\|DELETE\|/api/settings/params/{id} |
| 5 | GET | /api/settings/params/{paramName} | Retrieves a single tenant param (setting | Bearer |  | settings\|GET\|/api/settings/params/{id} |
| 6 | POST | /api/settings/params/{paramName} | Creates a new tenant-specific param over | Bearer |  | settings\|POST\|/api/settings/params/{id} |
| 7 | PUT | /api/settings/params/{paramName} | Updates the `Value` of an existing tenan | Bearer |  | settings\|PUT\|/api/settings/params/{id} |
| 8 | PATCH | /api/settings/params/{paramName}/value | Updates the `GlobalDefaultValue` of a Bu | Bearer |  | settings\|PATCH\|/api/settings/params/{id}/value |

<details><summary>settings|DELETE|/api/settings/params - full contract</summary>

_Deletes all tenant param overrides for the given application name scope._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| appName | string |  | None | The application / module name whose params should be deleted (e.g. `BulkPro`).
Case-insensitive. Must not be null or empty. |

Body: none

**Responses**

- Status 200 (`Int32ApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`Int32ApiResponse`): Bad Request
  - Fields: success, data, message, errorCode
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>settings|GET|/api/settings/params - full contract</summary>

_Retrieves all active tenant params (setting overrides) with optional filtering._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| appName | string |  | None | Optional. Restricts results to params belonging to the specified application / module
(e.g. `BulkPro`, `OrderManager`). Comparison is case-insensitive. |
| search | string |  | None | Optional. Restricts results to params whose `ParamName` or `ParamDescr`
contains this term (case-insensitive). |

Body: none

**Responses**

- Status 200 (`ParamResponseIReadOnlyListApiResponse`): OK
  - Fields: success, data, data, data[].id, data[].moduleId, data[].paramName, data[].paramDescription, data[].paramValue, data[].appName, message, errorCode
- Status 404 (`ParamResponseIReadOnlyListApiResponse`): Not Found
  - Fields: success, data, data, data[].id, data[].moduleId, data[].paramName, data[].paramDescription, data[].paramValue, data[].appName, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|GET|/api/settings/params/paged - full contract</summary>

_Retrieves a paginated list of tenant params (setting overrides) with optional filtering._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| PageNumber | integer |  | None |  |
| PageSize | integer |  | None |  |
| AppName | string |  | None |  |
| Search | string |  | None |  |

Body: none

**Responses**

- Status 200 (`PagedParamResponseApiResponse`): OK
  - Fields: success, data, data.data, data.data, data.data[].id, data.data[].moduleId, data.data[].paramName, data.data[].paramDescription, data.data[].paramValue, data.data[].appName, data.totalCount, data.pageNumber, data.pageSize, message, errorCode
- Status 400 (`PagedParamResponseApiResponse`): Bad Request
  - Fields: success, data, data.data, data.data, data.data[].id, data.data[].moduleId, data.data[].paramName, data.data[].paramDescription, data.data[].paramValue, data.data[].appName, data.totalCount, data.pageNumber, data.pageSize, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|DELETE|/api/settings/params/{id} - full contract</summary>

_Deletes a tenant-specific param override (setting value) by its primary key._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes | The primary key of the `TenantSettingDefaultValue` row to delete. |

Query params: none

Body: none

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 404 (`BooleanApiResponse`): Not Found
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>settings|GET|/api/settings/params/{id} - full contract</summary>

_Retrieves a single tenant param (setting override) by name._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| paramName | string | yes | The setting key to look up (e.g. `CompanyName`, `MaxOrders`). |

Query params: none

Body: none

**Responses**

- Status 200 (`ParamResponseApiResponse`): OK
  - Fields: success, data, data.id, data.moduleId, data.paramName, data.paramDescription, data.paramValue, data.appName, message, errorCode
- Status 404 (`ParamResponseApiResponse`): Not Found
  - Fields: success, data, data.id, data.moduleId, data.paramName, data.paramDescription, data.paramValue, data.appName, message, errorCode
- Status 400 (`ValidationProblemDetailsApiResponse`): Bad Request
  - Fields: success, data, data.type, data.title, data.status, data.detail, data.instance, data.errors, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|POST|/api/settings/params/{id} - full contract</summary>

_Creates a new tenant-specific param override in `TenantSettingDefaultValue`._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| paramName | string | yes | The setting key to create (e.g. `CompanyName`).
Must not be null, empty, or exceed 255 characters. |

Query params: none

Body: `UpsertParamRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| paramValue | string |  | yes |  |  |
| paramDescription | string | yes |  |  | maxLength: 255; minLength: 0 |

**Responses**

- Status 201 (`ParamsResponseApiResponse`): Created
  - Fields: success, data, data.id, data.moduleId, data.paramName, data.paramValue, data.appName, data.paramDescription, data.modifiedAt, message, errorCode
- Status 400 (`ValidationProblemDetailsApiResponse`): Bad Request
  - Fields: success, data, data.type, data.title, data.status, data.detail, data.instance, data.errors, message, errorCode
- Status 404 (`ParamsResponseApiResponse`): Not Found
  - Fields: success, data, data.id, data.moduleId, data.paramName, data.paramValue, data.appName, data.paramDescription, data.modifiedAt, message, errorCode
- Status 409 (`ParamsResponseApiResponse`): Conflict
  - Fields: success, data, data.id, data.moduleId, data.paramName, data.paramValue, data.appName, data.paramDescription, data.modifiedAt, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>settings|PUT|/api/settings/params/{id} - full contract</summary>

_Updates the `Value` of an existing tenant param override._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| paramName | string | yes | The setting key whose tenant override should be updated (e.g. `CompanyName`).
Must not be null, empty, or exceed 255 characters. |

Query params: none

Body: `UpdateParamRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| paramValue | string | yes |  |  | maxLength: 255; minLength: 1 |
| paramDescription | string |  | yes |  | maxLength: 255; minLength: 0 |

**Responses**

- Status 200 (`ParamsResponseApiResponse`): OK
  - Fields: success, data, data.id, data.moduleId, data.paramName, data.paramValue, data.appName, data.paramDescription, data.modifiedAt, message, errorCode
- Status 400 (`ValidationProblemDetailsApiResponse`): Bad Request
  - Fields: success, data, data.type, data.title, data.status, data.detail, data.instance, data.errors, message, errorCode
- Status 404 (`ParamsResponseApiResponse`): Not Found
  - Fields: success, data, data.id, data.moduleId, data.paramName, data.paramValue, data.appName, data.paramDescription, data.modifiedAt, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|PATCH|/api/settings/params/{id}/value - full contract</summary>

_Updates the `GlobalDefaultValue` of a BulkPro param in the global catalog._

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| paramName | string | yes | The setting key whose `GlobalDefaultValue` should be updated (e.g. `MaxOrders`). |

Query params: none

Body: `PatchParamValueRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| paramValue | string | yes |  |  | maxLength: 255; minLength: 0 |

**Responses**

- Status 200 (`ParamResponseApiResponse`): OK
  - Fields: success, data, data.id, data.moduleId, data.paramName, data.paramDescription, data.paramValue, data.appName, message, errorCode
- Status 400 (`ValidationProblemDetailsApiResponse`): Bad Request
  - Fields: success, data, data.type, data.title, data.status, data.detail, data.instance, data.errors, message, errorCode
- Status 404 (`ParamResponseApiResponse`): Not Found
  - Fields: success, data, data.id, data.moduleId, data.paramName, data.paramDescription, data.paramValue, data.appName, message, errorCode
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

## Printer

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/printers |  | Bearer |  | settings\|GET\|/api/settings/printers |
| 2 | POST | /api/settings/printers |  | Bearer |  | settings\|POST\|/api/settings/printers |
| 3 | POST | /api/settings/printers/service/restart |  | Bearer |  | settings\|POST\|/api/settings/printers/service/restart |
| 4 | POST | /api/settings/printers/service/start |  | Bearer |  | settings\|POST\|/api/settings/printers/service/start |
| 5 | GET | /api/settings/printers/service/status |  | Bearer |  | settings\|GET\|/api/settings/printers/service/status |
| 6 | POST | /api/settings/printers/service/stop |  | Bearer |  | settings\|POST\|/api/settings/printers/service/stop |
| 7 | DELETE | /api/settings/printers/{id} |  | Bearer |  | settings\|DELETE\|/api/settings/printers/{id} |
| 8 | GET | /api/settings/printers/{id} |  | Bearer |  | settings\|GET\|/api/settings/printers/{id} |
| 9 | PUT | /api/settings/printers/{id} |  | Bearer |  | settings\|PUT\|/api/settings/printers/{id} |

<details><summary>settings|GET|/api/settings/printers - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`PrinterResponseIReadOnlyListApiResponse`): OK
  - Fields: success, data, data, data[].id, data[].printerName, data[].printerAddress, data[].printerDisplayName, data[].isDefaultReport, data[].isDefaultLabel, data[].createdDate, data[].modifiedDate, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|POST|/api/settings/printers - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `CreatePrinterRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| printerName | string | yes |  |  | minLength: 1 |
| printerAddress | string |  | yes |  |  |
| printerDisplayName | string |  | yes |  |  |
| isDefaultReport | boolean |  |  |  |  |
| isDefaultLabel | boolean |  |  |  |  |

**Responses**

- Status 201 (`PrinterResponseApiResponse`): Created
  - Fields: success, data, data.id, data.printerName, data.printerAddress, data.printerDisplayName, data.isDefaultReport, data.isDefaultLabel, data.createdDate, data.modifiedDate, message, errorCode
- Status 409 (`PrinterResponseApiResponse`): Conflict
  - Fields: success, data, data.id, data.printerName, data.printerAddress, data.printerDisplayName, data.isDefaultReport, data.isDefaultLabel, data.createdDate, data.modifiedDate, message, errorCode

**Inverse (cleanup) endpoint:** DELETE /api/settings/printers/{id}

</details>

<details><summary>settings|POST|/api/settings/printers/service/restart - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>settings|POST|/api/settings/printers/service/start - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>settings|GET|/api/settings/printers/service/status - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`PrintServiceStatusResponseApiResponse`): OK
  - Fields: success, data, data.isRunning, data.status, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|POST|/api/settings/printers/service/stop - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

<details><summary>settings|DELETE|/api/settings/printers/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>settings|GET|/api/settings/printers/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`PrinterResponseApiResponse`): OK
  - Fields: success, data, data.id, data.printerName, data.printerAddress, data.printerDisplayName, data.isDefaultReport, data.isDefaultLabel, data.createdDate, data.modifiedDate, message, errorCode
- Status 400 (`PrinterResponseApiResponse`): Bad Request
  - Fields: success, data, data.id, data.printerName, data.printerAddress, data.printerDisplayName, data.isDefaultReport, data.isDefaultLabel, data.createdDate, data.modifiedDate, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PUT|/api/settings/printers/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: `UpdatePrinterRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| printerName | string |  | yes |  |  |
| printerAddress | string |  | yes |  |  |
| printerDisplayName | string |  | yes |  |  |
| isDefaultReport | boolean |  | yes |  |  |
| isDefaultLabel | boolean |  | yes |  |  |

**Responses**

- Status 200 (`PrinterResponseApiResponse`): OK
  - Fields: success, data, data.id, data.printerName, data.printerAddress, data.printerDisplayName, data.isDefaultReport, data.isDefaultLabel, data.createdDate, data.modifiedDate, message, errorCode
- Status 400 (`PrinterResponseApiResponse`): Bad Request
  - Fields: success, data, data.id, data.printerName, data.printerAddress, data.printerDisplayName, data.isDefaultReport, data.isDefaultLabel, data.createdDate, data.modifiedDate, message, errorCode
- Status 409 (`PrinterResponseApiResponse`): Conflict
  - Fields: success, data, data.id, data.printerName, data.printerAddress, data.printerDisplayName, data.isDefaultReport, data.isDefaultLabel, data.createdDate, data.modifiedDate, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

## SettingAudit

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/audit | Returns a paged list of setting audit en | Bearer |  | settings\|GET\|/api/settings/audit |

<details><summary>settings|GET|/api/settings/audit - full contract</summary>

_Returns a paged list of setting audit entries for the authenticated tenant._

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| Module | string |  | None |  |
| WsId | string |  | None |  |
| FromDate | string |  | None |  |
| ToDate | string |  | None |  |
| Page | integer |  | None |  |
| PageSize | integer |  | None |  |

Body: none

**Responses**

- Status 200 (`AuditPagedResponseApiResponse`): OK
  - Fields: success, data, data.items, data.items, data.items[].settingKey, data.items[].oldValue, data.items[].newValue, data.items[].changedBy, data.items[].changedAt, data.items[].wsCode, data.items[].module, data.totalCount, data.page, data.pageSize, message ...
- Status 401 (`AuditPagedResponseApiResponse`): Unauthorized
  - Fields: success, data, data.items, data.items, data.items[].settingKey, data.items[].oldValue, data.items[].newValue, data.items[].changedBy, data.items[].changedAt, data.items[].wsCode, data.items[].module, data.totalCount, data.page, data.pageSize, message ...
- Status 422 (`AuditPagedResponseApiResponse`): Unprocessable Content
  - Fields: success, data, data.items, data.items, data.items[].settingKey, data.items[].oldValue, data.items[].newValue, data.items[].changedBy, data.items[].changedAt, data.items[].wsCode, data.items[].module, data.totalCount, data.page, data.pageSize, message ...

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## Settings.API

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | / |  | Bearer |  | settings\|GET\|/ |

<details><summary>settings|GET|/ - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200: OK

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

## SystemSettings

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/system/company-info |  | Bearer |  | settings\|GET\|/api/settings/system/company-info |
| 2 | PUT | /api/settings/system/company-info |  | Bearer |  | settings\|PUT\|/api/settings/system/company-info |
| 3 | GET | /api/settings/system/field-name-mapping | Returns the effective display aliases fo | Bearer |  | settings\|GET\|/api/settings/system/field-name-mapping |
| 4 | PUT | /api/settings/system/field-name-mapping | Updates per-tenant display aliases for t | Bearer |  | settings\|PUT\|/api/settings/system/field-name-mapping |
| 5 | PUT | /api/settings/system/field-name-mapping/reset-to-default | Resets all 24 per-tenant field name alia | Bearer |  | settings\|PUT\|/api/settings/system/field-name-mapping/reset-to-default |
| 6 | GET | /api/settings/system/order-sort-options |  | Bearer |  | settings\|GET\|/api/settings/system/order-sort-options |
| 7 | GET | /api/settings/system/pod-setup |  | Bearer |  | settings\|GET\|/api/settings/system/pod-setup |
| 8 | PATCH | /api/settings/system/pod-setup |  | Bearer |  | settings\|PATCH\|/api/settings/system/pod-setup |
| 9 | PUT | /api/settings/system/pod-setup |  | Bearer |  | settings\|PUT\|/api/settings/system/pod-setup |
| 10 | GET | /api/settings/system/system-logic-settings |  | Bearer |  | settings\|GET\|/api/settings/system/system-logic-settings |
| 11 | PUT | /api/settings/system/system-logic-settings |  | Bearer |  | settings\|PUT\|/api/settings/system/system-logic-settings |

<details><summary>settings|GET|/api/settings/system/company-info - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`CompanyInfoResponseApiResponse`): OK
  - Fields: success, data, data.companyName, data.address1, data.city, data.state, data.earlyBreakTime, data.earlyBreakDuration, data.midBreakTime, data.midBreakDuration, data.lateBreakTime, data.lateBreakDuration, message, errorCode
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PUT|/api/settings/system/company-info - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateCompanyInfoRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| companyName | string |  | yes |  |  |
| address1 | string |  | yes |  |  |
| city | string |  | yes |  |  |
| state | string |  | yes |  |  |
| earlyBreakTime | string |  | yes |  |  |
| earlyBreakDuration | integer (int32) |  | yes |  |  |
| midBreakTime | string |  | yes |  |  |
| midBreakDuration | integer (int32) |  | yes |  |  |
| lateBreakTime | string |  | yes |  |  |
| lateBreakDuration | integer (int32) |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|GET|/api/settings/system/field-name-mapping - full contract</summary>

_Returns the effective display aliases for all 24 field name mapping keys.
Tenant overrides take precedence over global defaults.
Replaces the legacy GET /api/Admin/columnalias endpoint (selColumnAlias SP)._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`FieldNameMappingResponseApiResponse`): OK
  - Fields: success, data, data.itemNumber, data.unitOfMeasure, data.userField1, data.userField2, data.userField3, data.userField4, data.userField5, data.userField6, data.userField7, data.userField8, data.userField9, data.userField10, data.bin ...
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PUT|/api/settings/system/field-name-mapping - full contract</summary>

_Updates per-tenant display aliases for the 24 field name mapping keys.
Only non-null fields in the request body are persisted; null fields are left unchanged.
Returns HTTP 400 when any field value exceeds 100 characters or the body is empty.
Replaces the legacy POST /api/Admin/fieldname endpoint (FieldNameSave / FieldAliases table)._

**Request**

Path params: none

Query params: none

Body: `UpdateFieldNameMappingRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| itemNumber | string |  | yes |  | maxLength: 100; minLength: 0 |
| unitOfMeasure | string |  | yes |  | maxLength: 100; minLength: 0 |
| userField1 | string |  | yes |  | maxLength: 100; minLength: 0 |
| userField2 | string |  | yes |  | maxLength: 100; minLength: 0 |
| userField3 | string |  | yes |  | maxLength: 100; minLength: 0 |
| userField4 | string |  | yes |  | maxLength: 100; minLength: 0 |
| userField5 | string |  | yes |  | maxLength: 100; minLength: 0 |
| userField6 | string |  | yes |  | maxLength: 100; minLength: 0 |
| userField7 | string |  | yes |  | maxLength: 100; minLength: 0 |
| userField8 | string |  | yes |  | maxLength: 100; minLength: 0 |
| userField9 | string |  | yes |  | maxLength: 100; minLength: 0 |
| userField10 | string |  | yes |  | maxLength: 100; minLength: 0 |
| bin | string |  | yes |  | maxLength: 100; minLength: 0 |
| shelf | string |  | yes |  | maxLength: 100; minLength: 0 |
| row | string |  | yes |  | maxLength: 100; minLength: 0 |
| carousel | string |  | yes |  | maxLength: 100; minLength: 0 |
| routeId | string |  | yes |  | maxLength: 100; minLength: 0 |
| statusDate | string |  | yes |  | maxLength: 100; minLength: 0 |
| consolidationStatus | string |  | yes |  | maxLength: 100; minLength: 0 |
| routeIdStatus | string |  | yes |  | maxLength: 100; minLength: 0 |
| consolidationProgress | string |  | yes |  | maxLength: 100; minLength: 0 |
| routeIdStatusCountCard | string |  | yes |  | maxLength: 100; minLength: 0 |
| consolidationStatusCard | string |  | yes |  | maxLength: 100; minLength: 0 |
| conHeaderList | string |  | yes |  | maxLength: 100; minLength: 0 |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|PUT|/api/settings/system/field-name-mapping/reset-to-default - full contract</summary>

_Resets all 24 per-tenant field name alias overrides back to their global defaults.
Deletes all tenant override rows for the FieldNameMapping key group.
Returns HTTP 200 with a Settings.Application.DTOs.Responses.FieldNameMappingResponse showing global default values.
Replaces the frontend 'Reset to default' button behaviour (PLN-7212)._

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`FieldNameMappingResponseApiResponse`): OK
  - Fields: success, data, data.itemNumber, data.unitOfMeasure, data.userField1, data.userField2, data.userField3, data.userField4, data.userField5, data.userField6, data.userField7, data.userField8, data.userField9, data.userField10, data.bin ...
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|GET|/api/settings/system/order-sort-options - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`StringIReadOnlyListApiResponse`): OK
  - Fields: success, data, data, data[], message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|GET|/api/settings/system/pod-setup - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`PodSetupResponseApiResponse`): OK
  - Fields: success, data, data.orderSort, data.cartonFlowDisplay, data.autoDisplayImage, data.osFieldNameRed, data.osTextRed, data.osFieldNameGreen, data.osTextGreen, data.osFieldNameBlue, data.osTextBlue, message, errorCode
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PATCH|/api/settings/system/pod-setup - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdatePodSetupRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| orderSort | string |  | yes |  |  |
| cartonFlowDisplay | string |  | yes |  |  |
| autoDisplayImage | boolean |  | yes |  |  |
| redField | string |  | yes |  |  |
| redCriteria | string |  | yes |  |  |
| greenField | string |  | yes |  |  |
| greenCriteria | string |  | yes |  |  |
| blueField | string |  | yes |  |  |
| blueCriteria | string |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|PUT|/api/settings/system/pod-setup - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdatePodSetupRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| orderSort | string |  | yes |  |  |
| cartonFlowDisplay | string |  | yes |  |  |
| autoDisplayImage | boolean |  | yes |  |  |
| redField | string |  | yes |  |  |
| redCriteria | string |  | yes |  |  |
| greenField | string |  | yes |  |  |
| greenCriteria | string |  | yes |  |  |
| blueField | string |  | yes |  |  |
| blueCriteria | string |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode
- Status 401 (`ProblemDetails`): Unauthorized
  - Fields: type, title, status, detail, instance

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|GET|/api/settings/system/system-logic-settings - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`SystemLogicSettingsResponseApiResponse`): OK
  - Fields: success, data, data.fifoPickAcrossWarehouse, data.replenishDedicatedOnly, data.otTempToOtPending, data.zeroLocationQuantityCheck, data.requireHotReasons, data.distinctKitOrders, data.bulkBatchId, data.carouselBatchId, data.printReplenPutLabels, data.generateQuarantineTransactions, data.shortPickFindNewLocation, data.quickPicks, data.defaultQuickPicks ...

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PUT|/api/settings/system/system-logic-settings - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateSystemLogicRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| fifoPickAcrossWarehouse | boolean |  | yes |  |  |
| replenishDedicatedOnly | boolean |  | yes |  |  |
| otTempToOtPending | boolean |  | yes |  |  |
| zeroLocationQuantityCheck | boolean |  | yes |  |  |
| requireHotReasons | boolean |  | yes |  |  |
| distinctKitOrders | boolean |  | yes |  |  |
| bulkBatchId | boolean |  | yes |  |  |
| carouselBatchId | boolean |  | yes |  |  |
| printReplenPutLabels | boolean |  | yes |  |  |
| generateQuarantineTransactions | boolean |  | yes |  |  |
| shortPickFindNewLocation | boolean |  | yes |  |  |
| quickPicks | boolean |  | yes |  |  |
| defaultQuickPicks | boolean |  | yes |  |  |
| printReprocessReportAfterAllocation | boolean |  | yes |  |  |
| pickType | string |  | yes |  |  |
| nextToteId | integer (int32) |  | yes |  |  |
| nextSerialNumber | integer (int64) |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

## WorkstationApplication

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/settings/workstations/apps |  | Bearer |  | settings\|GET\|/api/settings/workstations/apps |
| 2 | PUT | /api/settings/workstations/apps |  | Bearer |  | settings\|PUT\|/api/settings/workstations/apps |
| 3 | DELETE | /api/settings/workstations/apps/{appId} |  | Bearer |  | settings\|DELETE\|/api/settings/workstations/apps/{id} |
| 4 | POST | /api/settings/workstations/apps/{appId} |  | Bearer |  | settings\|POST\|/api/settings/workstations/apps/{id} |

<details><summary>settings|GET|/api/settings/workstations/apps - full contract</summary>

**Request**

Path params: none

Query params: none

Body: none

**Responses**

- Status 200 (`WorkstationApplicationResponseIReadOnlyListApiResponse`): OK
  - Fields: success, data, data, data[].appId, data[].appName, data[].appDisplayName, data[].isActive, data[].createdDate, data[].createdBy, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PUT|/api/settings/workstations/apps - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `inline`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| (array) | array |  |  |  |  |
| [] | integer |  |  |  |  |

**Responses**

- Status 200 (`WorkstationApplicationResponseIReadOnlyListApiResponse`): OK
  - Fields: success, data, data, data[].appId, data[].appName, data[].appDisplayName, data[].isActive, data[].createdDate, data[].createdBy, message, errorCode
- Status 400 (`ObjectApiResponse`): Bad Request
  - Fields: success, data, message, errorCode
- Status 404 (`ObjectApiResponse`): Not Found
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|DELETE|/api/settings/workstations/apps/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| appId | integer | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 404 (`BooleanApiResponse`): Not Found
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>settings|POST|/api/settings/workstations/apps/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| appId | integer | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`WorkstationApplicationResponseApiResponse`): OK
  - Fields: success, data, data.appId, data.appName, data.appDisplayName, data.isActive, data.createdDate, data.createdBy, message, errorCode
- Status 404 (`ObjectApiResponse`): Not Found
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** NONE (no matching DELETE by convention)

</details>

## WorkstationPreferences

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | PUT | /api/settings/workstations |  | Bearer |  | settings\|PUT\|/api/settings/workstations |
| 2 | PUT | /api/settings/workstations/location-assignment |  | Bearer |  | settings\|PUT\|/api/settings/workstations/location-assignment |
| 3 | GET | /api/settings/workstations/printers |  | Bearer |  | settings\|GET\|/api/settings/workstations/printers |
| 4 | GET | /api/settings/workstations/setup |  | Bearer |  | settings\|GET\|/api/settings/workstations/setup |
| 5 | PUT | /api/settings/workstations/tote-management |  | Bearer |  | settings\|PUT\|/api/settings/workstations/tote-management |

<details><summary>settings|PUT|/api/settings/workstations - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateWorkstationSettingsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| printReportLocation | string |  | yes |  |  |
| printLabelLocation | string |  | yes |  |  |
| scanVerifyPicks | boolean |  | yes |  |  |
| scanVerifyPutAways | boolean |  | yes |  |  |
| scanVerifyCounts | boolean |  | yes |  |  |
| locationControl | boolean |  | yes |  |  |
| podNumberConnectedTo | integer (int32) |  | yes |  |  |
| storageContainerControl | boolean |  | yes |  |  |
| cartonFlowZoneConnectedTo | string |  | yes |  |  |
| addInventoryMapLocation | boolean |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|PUT|/api/settings/workstations/location-assignment - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateLocationAssignmentFunctionsRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| locationAssignSingleOrderSelection | boolean |  | yes |  |  |
| printReprocessReportAfterAllocation | boolean |  | yes |  |  |
| printPickLabelForEachPick | boolean |  | yes |  |  |
| printPickLabelBatch | boolean |  | yes |  |  |
| pickLocationsAssignedBy | string |  | yes |  |  |
| displayBulkCountsQuantity | string |  | yes |  |  |
| autoCompleteBackOrder | boolean |  | yes |  |  |
| createSapLocationChangeTransactions | boolean |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|GET|/api/settings/workstations/printers - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| wsid | string |  | None |  |

Body: none

**Responses**

- Status 200 (`WorkstationPrinterResponseApiResponse`): OK
  - Fields: success, data, data.printReportLocation, data.printLabelLocation, message, errorCode
- Status 404 (`WorkstationPrinterResponseApiResponse`): Not Found
  - Fields: success, data, data.printReportLocation, data.printLabelLocation, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|GET|/api/settings/workstations/setup - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| wsid | string |  | None |  |

Body: none

**Responses**

- Status 200 (`WorkstationSetupResponseApiResponse`): OK
  - Fields: success, data, data.workstationSettings, data.workstationSettings.printReportLocation, data.workstationSettings.printLabelLocation, data.workstationSettings.scanVerifyPicks, data.workstationSettings.scanVerifyPutAways, data.workstationSettings.scanVerifyCounts, data.workstationSettings.podNumberConnectedTo, data.workstationSettings.storageContainerControl, data.workstationSettings.addInventoryMapLocation, data.workstationSettings.cartonFlowZoneConnectedTo, data.toteManagement, data.toteManagement.carouselPickToteManifest, data.toteManagement.pickToTotes ...

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PUT|/api/settings/workstations/tote-management - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `UpdateToteManagementRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| pickToTotes | boolean |  | yes |  |  |
| putAwayFromTotes | boolean |  | yes |  |  |
| autoPrintToteLabels | boolean |  | yes |  |  |
| batchCarouselPutAway | boolean |  | yes |  |  |
| batchHotPutAway | string |  | yes |  |  |
| carouselPickToteManifest | boolean |  | yes |  |  |
| offCarouselPickToteManifest | boolean |  | yes |  |  |
| autoPrintOffCarouselPickToteManifest | boolean |  | yes |  |  |

**Responses**

- Status 200 (`BooleanApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 400 (`BooleanApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

## Workstations

| # | Method | Path | Operation | Auth | Deprecated | Key |
|---|--------|------|-----------|------|------------|-----|
| 1 | GET | /api/workstations |  | Bearer |  | settings\|GET\|/api/workstations |
| 2 | POST | /api/workstations |  | Bearer |  | settings\|POST\|/api/workstations |
| 3 | GET | /api/workstations/by-code/{workstationCode} |  | Bearer |  | settings\|GET\|/api/workstations/by-code/{id} |
| 4 | GET | /api/workstations/by-code/{workstationCode}/logixpro-context |  | Bearer |  | settings\|GET\|/api/workstations/by-code/{id}/logixpro-context |
| 5 | DELETE | /api/workstations/{id} |  | Bearer |  | settings\|DELETE\|/api/workstations/{id} |
| 6 | GET | /api/workstations/{id} |  | Bearer |  | settings\|GET\|/api/workstations/{id} |
| 7 | PATCH | /api/workstations/{id} |  | Bearer |  | settings\|PATCH\|/api/workstations/{id} |
| 8 | PUT | /api/workstations/{id} |  | Bearer |  | settings\|PUT\|/api/workstations/{id} |

<details><summary>settings|GET|/api/workstations - full contract</summary>

**Request**

Path params: none

Query params:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| isActive | boolean |  | True |  |
| isLogixProWS | boolean |  | None |  |
| isBulkProWS | boolean |  | None |  |
| AppId | integer |  | None |  |
| isAssigned | boolean |  | None |  |
| page | integer |  | 1 |  |
| pageSize | integer |  | 500 |  |

Body: none

**Responses**

- Status 200 (`WorkstationResponsePagedResponseApiResponse`): OK
  - Fields: success, data, data.items, data.items, data.items[].id, data.items[].tenantId, data.items[].workstationCode, data.items[].workstationName, data.items[].bpLabelPrinterId, data.items[].bpLabelPrinterName, data.items[].defaultAppId, data.items[].isLogixProWS, data.items[].isBulkProWS, data.items[].isActive, data.items[].createdAt ...

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|POST|/api/workstations - full contract</summary>

**Request**

Path params: none

Query params: none

Body: `CreateWorkstationRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| workstationCode | string | yes |  |  | maxLength: 100; minLength: 1 |
| workstationName | string |  | yes |  | maxLength: 255 |
| bpLabelPrinterId | string (uuid) |  | yes |  |  |
| defaultAppId | integer (int32) |  | yes |  |  |
| isLogixProWS | boolean |  |  |  |  |
| isBulkProWS | boolean |  |  |  |  |

**Responses**

- Status 201 (`WorkstationResponseApiResponse`): Created
  - Fields: success, data, data.id, data.tenantId, data.workstationCode, data.workstationName, data.bpLabelPrinterId, data.bpLabelPrinterName, data.defaultAppId, data.isLogixProWS, data.isBulkProWS, data.isActive, data.createdAt, data.createdBy, data.modifiedAt ...
- Status 409 (`ObjectApiResponse`): Conflict
  - Fields: success, data, message, errorCode
- Status 400 (`ObjectApiResponse`): Bad Request
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** DELETE /api/workstations/{id}

</details>

<details><summary>settings|GET|/api/workstations/by-code/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| workstationCode | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`WorkstationResponseApiResponse`): OK
  - Fields: success, data, data.id, data.tenantId, data.workstationCode, data.workstationName, data.bpLabelPrinterId, data.bpLabelPrinterName, data.defaultAppId, data.isLogixProWS, data.isBulkProWS, data.isActive, data.createdAt, data.createdBy, data.modifiedAt ...
- Status 404 (`ObjectApiResponse`): Not Found
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|GET|/api/workstations/by-code/{id}/logixpro-context - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| workstationCode | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`LogixProContextResponseApiResponse`): OK
  - Fields: success, data, data.workstation, data.workstation.id, data.workstation.workstationCode, data.workstation.workstationName, data.workstation.isLogixProWS, data.workstation.isActive, data.availableApps, data.availableApps, data.availableApps[].appName, data.availableApps[].appDisplayName, data.availableApps[].appUrl, data.availableApps[].appOrder, data.availableApps[].status ...
- Status 404 (`ObjectApiResponse`): Not Found
  - Fields: success, data, message, errorCode
- Status 403 (`ObjectApiResponse`): Forbidden
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|DELETE|/api/workstations/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`StringApiResponse`): OK
  - Fields: success, data, message, errorCode
- Status 404 (`ObjectApiResponse`): Not Found
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (delete is the inverse operation)

</details>

<details><summary>settings|GET|/api/workstations/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: none

**Responses**

- Status 200 (`WorkstationResponseApiResponse`): OK
  - Fields: success, data, data.id, data.tenantId, data.workstationCode, data.workstationName, data.bpLabelPrinterId, data.bpLabelPrinterName, data.defaultAppId, data.isLogixProWS, data.isBulkProWS, data.isActive, data.createdAt, data.createdBy, data.modifiedAt ...
- Status 404 (`ObjectApiResponse`): Not Found
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (read-only)

</details>

<details><summary>settings|PATCH|/api/workstations/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: `PatchWorkstationRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| isActive | boolean |  | yes |  |  |
| workstationName | string |  | yes |  | maxLength: 255 |
| bpLabelPrinterId | string (uuid) |  | yes |  |  |
| defaultAppId | integer (int32) |  | yes |  |  |
| isLogixProWS | boolean |  | yes |  |  |
| isBulkProWS | boolean |  | yes |  |  |

**Responses**

- Status 200 (`WorkstationResponseApiResponse`): OK
  - Fields: success, data, data.id, data.tenantId, data.workstationCode, data.workstationName, data.bpLabelPrinterId, data.bpLabelPrinterName, data.defaultAppId, data.isLogixProWS, data.isBulkProWS, data.isActive, data.createdAt, data.createdBy, data.modifiedAt ...
- Status 404 (`ObjectApiResponse`): Not Found
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>

<details><summary>settings|PUT|/api/workstations/{id} - full contract</summary>

**Request**

Path params:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | yes |  |

Query params: none

Body: `UpdateWorkstationRequest`

| Field | Type | Required | Nullable | Enum | Constraints |
|-------|------|----------|----------|------|-------------|
| workstationCode | string | yes |  |  | maxLength: 100; minLength: 1 |
| workstationName | string |  | yes |  | maxLength: 255 |
| bpLabelPrinterId | string (uuid) |  | yes |  |  |
| defaultAppId | integer (int32) |  | yes |  |  |
| isLogixProWS | boolean |  |  |  |  |
| isBulkProWS | boolean |  |  |  |  |
| appId | integer (int32) |  | yes |  |  |
| isAssigned | boolean |  |  |  |  |

**Responses**

- Status 200 (`WorkstationResponseApiResponse`): OK
  - Fields: success, data, data.id, data.tenantId, data.workstationCode, data.workstationName, data.bpLabelPrinterId, data.bpLabelPrinterName, data.defaultAppId, data.isLogixProWS, data.isBulkProWS, data.isActive, data.createdAt, data.createdBy, data.modifiedAt ...
- Status 404 (`ObjectApiResponse`): Not Found
  - Fields: success, data, message, errorCode
- Status 409 (`ObjectApiResponse`): Conflict
  - Fields: success, data, message, errorCode

**Inverse (cleanup) endpoint:** N/A (update is self-reverting; capture original then restore)

</details>
