# Settings Service + BulkPro â€” API Catalog

_Generated: 2026-08-12 | Source: Swagger JSON (live endpoint)_

**Total operations: 112**

---

## ApplicationMaster

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/applications` | - | Bearer | `bulkpro|GET|/api/settings/applications` |
| 2 | `GET` | `/api/settings/applications/{id}` | - | Bearer | `bulkpro|GET|/api/settings/applications/{id}` |
| 3 | `PUT` | `/api/settings/applications/{id}` | - | Bearer | `bulkpro|PUT|/api/settings/applications/{id}` |

<details><summary><code>bulkpro|GET|/api/settings/applications</code> â€” Returns all application entries for the tenant.
Filter by product using optional query params: isLog</summary>

**Method:** `GET`
**Path:** `/api/settings/applications`
**Tag:** ApplicationMaster
**Operation ID:** -

**Summary:** Returns all application entries for the tenant.
Filter by product using optional query params: isLogixProApp, isBulkProA

**Normalized KEY:** `bulkpro|GET|/api/settings/applications`

</details>

<details><summary><code>bulkpro|GET|/api/settings/applications/{id}</code> â€” Returns a single application entry by its integer Id.</summary>

**Method:** `GET`
**Path:** `/api/settings/applications/{id}`
**Tag:** ApplicationMaster
**Operation ID:** -

**Summary:** Returns a single application entry by its integer Id.

**Normalized KEY:** `bulkpro|GET|/api/settings/applications/{id}`

</details>

<details><summary><code>bulkpro|PUT|/api/settings/applications/{id}</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/applications/{id}`
**Tag:** ApplicationMaster
**Operation ID:** -

**Normalized KEY:** `bulkpro|PUT|/api/settings/applications/{id}`

</details>

## BulkProApp

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/bulkpro/App` | - | Bearer | `bulkpro|GET|/api/settings/bulkpro/app` |
| 2 | `DELETE` | `/api/settings/bulkpro/App/{id}` | - | Bearer | `bulkpro|DELETE|/api/settings/bulkpro/app/{id}` |
| 3 | `PUT` | `/api/settings/bulkpro/App/{id}` | - | Bearer | `bulkpro|PUT|/api/settings/bulkpro/app/{id}` |

<details><summary><code>bulkpro|GET|/api/settings/bulkpro/app</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/bulkpro/App`
**Tag:** BulkProApp
**Operation ID:** -

**Normalized KEY:** `bulkpro|GET|/api/settings/bulkpro/app`

</details>

<details><summary><code>bulkpro|DELETE|/api/settings/bulkpro/app/{id}</code> â€” details</summary>

**Method:** `DELETE`
**Path:** `/api/settings/bulkpro/App/{id}`
**Tag:** BulkProApp
**Operation ID:** -

**Normalized KEY:** `bulkpro|DELETE|/api/settings/bulkpro/app/{id}`

</details>

<details><summary><code>bulkpro|PUT|/api/settings/bulkpro/app/{id}</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/bulkpro/App/{id}`
**Tag:** BulkProApp
**Operation ID:** -

**Normalized KEY:** `bulkpro|PUT|/api/settings/bulkpro/app/{id}`

</details>

## BulkProMenuSettings

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/bulkpro/config/menus` | - | Bearer | `bulkpro|GET|/api/settings/bulkpro/config/menus` |
| 2 | `DELETE` | `/api/settings/bulkpro/config/menus/{menuName}` | - | Bearer | `bulkpro|DELETE|/api/settings/bulkpro/config/menus/{menuname}` |
| 3 | `PUT` | `/api/settings/bulkpro/config/menus/{menuName}` | - | Bearer | `bulkpro|PUT|/api/settings/bulkpro/config/menus/{menuname}` |

<details><summary><code>bulkpro|GET|/api/settings/bulkpro/config/menus</code> â€” Returns all BulkPro menu entries for the authenticated tenant, ordered by DisplayOrder.
Replaces leg</summary>

**Method:** `GET`
**Path:** `/api/settings/bulkpro/config/menus`
**Tag:** BulkProMenuSettings
**Operation ID:** -

**Summary:** Returns all BulkPro menu entries for the authenticated tenant, ordered by DisplayOrder.
Replaces legacy MENULIST operati

**Normalized KEY:** `bulkpro|GET|/api/settings/bulkpro/config/menus`

</details>

<details><summary><code>bulkpro|DELETE|/api/settings/bulkpro/config/menus/{menuname}</code> â€” Deletes a BulkPro menu entry by its menu name.
Replaces legacy MENUDEL operation.</summary>

**Method:** `DELETE`
**Path:** `/api/settings/bulkpro/config/menus/{menuName}`
**Tag:** BulkProMenuSettings
**Operation ID:** -

**Summary:** Deletes a BulkPro menu entry by its menu name.
Replaces legacy MENUDEL operation.

**Normalized KEY:** `bulkpro|DELETE|/api/settings/bulkpro/config/menus/{menuname}`

</details>

<details><summary><code>bulkpro|PUT|/api/settings/bulkpro/config/menus/{menuname}</code> â€” Updates an existing BulkPro menu entry by its menu name.
Replaces legacy MENUUPD operation.</summary>

**Method:** `PUT`
**Path:** `/api/settings/bulkpro/config/menus/{menuName}`
**Tag:** BulkProMenuSettings
**Operation ID:** -

**Summary:** Updates an existing BulkPro menu entry by its menu name.
Replaces legacy MENUUPD operation.

**Normalized KEY:** `bulkpro|PUT|/api/settings/bulkpro/config/menus/{menuname}`

</details>

## BulkZoneSettings

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/workstations/bulk-zones` | - | Bearer | `bulkpro|GET|/api/settings/workstations/bulk-zones` |
| 2 | `POST` | `/api/settings/workstations/bulk-zones` | - | Bearer | `bulkpro|POST|/api/settings/workstations/bulk-zones` |

<details><summary><code>bulkpro|GET|/api/settings/workstations/bulk-zones</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/workstations/bulk-zones`
**Tag:** BulkZoneSettings
**Operation ID:** -

**Normalized KEY:** `bulkpro|GET|/api/settings/workstations/bulk-zones`

</details>

<details><summary><code>bulkpro|POST|/api/settings/workstations/bulk-zones</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/settings/workstations/bulk-zones`
**Tag:** BulkZoneSettings
**Operation ID:** -

**Normalized KEY:** `bulkpro|POST|/api/settings/workstations/bulk-zones`

</details>

## BulkZones

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `DELETE` | `/api/settings/workstations/bulk-zone` | - | Bearer | `bulkpro|DELETE|/api/settings/workstations/bulk-zone` |
| 2 | `GET` | `/api/settings/workstations/bulk-zone` | - | Bearer | `bulkpro|GET|/api/settings/workstations/bulk-zone` |
| 3 | `POST` | `/api/settings/workstations/bulk-zone` | - | Bearer | `bulkpro|POST|/api/settings/workstations/bulk-zone` |
| 4 | `PUT` | `/api/settings/workstations/bulk-zone` | - | Bearer | `bulkpro|PUT|/api/settings/workstations/bulk-zone` |
| 5 | `GET` | `/api/settings/workstations/bulk-zone/available` | - | Bearer | `bulkpro|GET|/api/settings/workstations/bulk-zone/available` |
| 6 | `DELETE` | `/api/settings/workstations/bulk-zone/bulk` | - | Bearer | `bulkpro|DELETE|/api/settings/workstations/bulk-zone/bulk` |
| 7 | `POST` | `/api/settings/workstations/bulk-zone/bulk` | - | Bearer | `bulkpro|POST|/api/settings/workstations/bulk-zone/bulk` |

<details><summary><code>bulkpro|DELETE|/api/settings/workstations/bulk-zone</code> â€” Removes a single saved zone from the calling workstation's list.
Replaces legacy `DELETE /api/zones/</summary>

**Method:** `DELETE`
**Path:** `/api/settings/workstations/bulk-zone`
**Tag:** BulkZones
**Operation ID:** -

**Summary:** Removes a single saved zone from the calling workstation's list.
Replaces legacy `DELETE /api/zones/bulkzone?zone=XX` co

**Normalized KEY:** `bulkpro|DELETE|/api/settings/workstations/bulk-zone`

</details>

<details><summary><code>bulkpro|GET|/api/settings/workstations/bulk-zone</code> â€” Returns the bulk-zone codes already saved for the calling workstation.
Replaces legacy `GET /api/zon</summary>

**Method:** `GET`
**Path:** `/api/settings/workstations/bulk-zone`
**Tag:** BulkZones
**Operation ID:** -

**Summary:** Returns the bulk-zone codes already saved for the calling workstation.
Replaces legacy `GET /api/zones/bulkzone` consume

**Normalized KEY:** `bulkpro|GET|/api/settings/workstations/bulk-zone`

</details>

<details><summary><code>bulkpro|POST|/api/settings/workstations/bulk-zone</code> â€” Adds a single zone to the calling workstation's selection list.
Replaces legacy `POST /api/zones/bul</summary>

**Method:** `POST`
**Path:** `/api/settings/workstations/bulk-zone`
**Tag:** BulkZones
**Operation ID:** -

**Summary:** Adds a single zone to the calling workstation's selection list.
Replaces legacy `POST /api/zones/bulkzone` consumed by
`

**Normalized KEY:** `bulkpro|POST|/api/settings/workstations/bulk-zone`

</details>

<details><summary><code>bulkpro|PUT|/api/settings/workstations/bulk-zone</code> â€” Renames an existing saved zone for the calling workstation
(delete-then-insert semantics, matching l</summary>

**Method:** `PUT`
**Path:** `/api/settings/workstations/bulk-zone`
**Tag:** BulkZones
**Operation ID:** -

**Summary:** Renames an existing saved zone for the calling workstation
(delete-then-insert semantics, matching legacy behaviour).
Re

**Normalized KEY:** `bulkpro|PUT|/api/settings/workstations/bulk-zone`

</details>

<details><summary><code>bulkpro|GET|/api/settings/workstations/bulk-zone/available</code> â€” Returns the catalogue of zones eligible for Bulk-Pick selection
(non-carousel zones for the calling </summary>

**Method:** `GET`
**Path:** `/api/settings/workstations/bulk-zone/available`
**Tag:** BulkZones
**Operation ID:** -

**Summary:** Returns the catalogue of zones eligible for Bulk-Pick selection
(non-carousel zones for the calling tenant).
Replaces le

**Normalized KEY:** `bulkpro|GET|/api/settings/workstations/bulk-zone/available`

</details>

<details><summary><code>bulkpro|DELETE|/api/settings/workstations/bulk-zone/bulk</code> â€” Bulk-removes a list of zone codes from the calling workstation's
selection (Remove-All button on the</summary>

**Method:** `DELETE`
**Path:** `/api/settings/workstations/bulk-zone/bulk`
**Tag:** BulkZones
**Operation ID:** -

**Summary:** Bulk-removes a list of zone codes from the calling workstation's
selection (Remove-All button on the SPA).
Replaces lega

**Normalized KEY:** `bulkpro|DELETE|/api/settings/workstations/bulk-zone/bulk`

</details>

<details><summary><code>bulkpro|POST|/api/settings/workstations/bulk-zone/bulk</code> â€” Bulk-adds a list of zone codes to the calling workstation's selection
(Add-All button on the SPA).
R</summary>

**Method:** `POST`
**Path:** `/api/settings/workstations/bulk-zone/bulk`
**Tag:** BulkZones
**Operation ID:** -

**Summary:** Bulk-adds a list of zone codes to the calling workstation's selection
(Add-All button on the SPA).
Replaces legacy `POST

**Normalized KEY:** `bulkpro|POST|/api/settings/workstations/bulk-zone/bulk`

</details>

## ConsolidationSettings

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/consolidation` | - | Bearer | `settings|GET|/api/settings/consolidation` |
| 2 | `PUT` | `/api/settings/consolidation` | - | Bearer | `settings|PUT|/api/settings/consolidation` |
| 3 | `GET` | `/api/settings/consolidation/markout` | - | Bearer | `settings|GET|/api/settings/consolidation/markout` |
| 4 | `PUT` | `/api/settings/consolidation/markout` | - | Bearer | `settings|PUT|/api/settings/consolidation/markout` |
| 5 | `PUT` | `/api/settings/consolidation/shipping` | - | Bearer | `settings|PUT|/api/settings/consolidation/shipping` |

<details><summary><code>settings|GET|/api/settings/consolidation</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/consolidation`
**Tag:** ConsolidationSettings
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/consolidation`

</details>

<details><summary><code>settings|PUT|/api/settings/consolidation</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/consolidation`
**Tag:** ConsolidationSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/consolidation`

</details>

<details><summary><code>settings|GET|/api/settings/consolidation/markout</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/consolidation/markout`
**Tag:** ConsolidationSettings
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/consolidation/markout`

</details>

<details><summary><code>settings|PUT|/api/settings/consolidation/markout</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/consolidation/markout`
**Tag:** ConsolidationSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/consolidation/markout`

</details>

<details><summary><code>settings|PUT|/api/settings/consolidation/shipping</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/consolidation/shipping`
**Tag:** ConsolidationSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/consolidation/shipping`

</details>

## DeviceSettings

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/devices` | - | Bearer | `settings|GET|/api/settings/devices` |
| 2 | `POST` | `/api/settings/devices` | - | Bearer | `settings|POST|/api/settings/devices` |
| 3 | `GET` | `/api/settings/devices/information` | - | Bearer | `settings|GET|/api/settings/devices/information` |
| 4 | `PUT` | `/api/settings/devices/zone-update-all` | - | Bearer | `settings|PUT|/api/settings/devices/zone-update-all` |
| 5 | `DELETE` | `/api/settings/devices/{id}` | - | Bearer | `settings|DELETE|/api/settings/devices/{id}` |

<details><summary><code>settings|GET|/api/settings/devices</code> â€” Returns a paginated, optionally zone-filtered list of device configuration rows.</summary>

**Method:** `GET`
**Path:** `/api/settings/devices`
**Tag:** DeviceSettings
**Operation ID:** -

**Summary:** Returns a paginated, optionally zone-filtered list of device configuration rows.

**Normalized KEY:** `settings|GET|/api/settings/devices`

</details>

<details><summary><code>settings|POST|/api/settings/devices</code> â€” Inserts a new device configuration record or updates an existing one.</summary>

**Method:** `POST`
**Path:** `/api/settings/devices`
**Tag:** DeviceSettings
**Operation ID:** -

**Summary:** Inserts a new device configuration record or updates an existing one.

**Normalized KEY:** `settings|POST|/api/settings/devices`

</details>

<details><summary><code>settings|GET|/api/settings/devices/information</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/devices/information`
**Tag:** DeviceSettings
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/devices/information`

</details>

<details><summary><code>settings|PUT|/api/settings/devices/zone-update-all</code> â€” Bulk-updates communication settings (baud rate, parity, word length, stop bit,
host PC COM port) for</summary>

**Method:** `PUT`
**Path:** `/api/settings/devices/zone-update-all`
**Tag:** DeviceSettings
**Operation ID:** -

**Summary:** Bulk-updates communication settings (baud rate, parity, word length, stop bit,
host PC COM port) for all device configur

**Normalized KEY:** `settings|PUT|/api/settings/devices/zone-update-all`

</details>

<details><summary><code>settings|DELETE|/api/settings/devices/{id}</code> â€” Deletes the device configuration record identified by `id`.</summary>

**Method:** `DELETE`
**Path:** `/api/settings/devices/{id}`
**Tag:** DeviceSettings
**Operation ID:** -

**Summary:** Deletes the device configuration record identified by `id`.

**Normalized KEY:** `settings|DELETE|/api/settings/devices/{id}`

</details>

## FlowRackSettings

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/workstations/carton-flow` | - | Bearer | `settings|GET|/api/settings/workstations/carton-flow` |
| 2 | `PUT` | `/api/settings/workstations/carton-flow` | - | Bearer | `settings|PUT|/api/settings/workstations/carton-flow` |
| 3 | `GET` | `/api/settings/workstations/carton-flow/zones` | - | Bearer | `settings|GET|/api/settings/workstations/carton-flow/zones` |

<details><summary><code>settings|GET|/api/settings/workstations/carton-flow</code> â€” Returns the carton flow zone identifier currently saved for the calling
workstation. Replaces legacy</summary>

**Method:** `GET`
**Path:** `/api/settings/workstations/carton-flow`
**Tag:** FlowRackSettings
**Operation ID:** -

**Summary:** Returns the carton flow zone identifier currently saved for the calling
workstation. Replaces legacy `GET /api/flowrackr

**Normalized KEY:** `settings|GET|/api/settings/workstations/carton-flow`

</details>

<details><summary><code>settings|PUT|/api/settings/workstations/carton-flow</code> â€” Persists the selected carton flow zone for the calling workstation.
Replaces the FlowRack-specific c</summary>

**Method:** `PUT`
**Path:** `/api/settings/workstations/carton-flow`
**Tag:** FlowRackSettings
**Operation ID:** -

**Summary:** Persists the selected carton flow zone for the calling workstation.
Replaces the FlowRack-specific code path of legacy
`

**Normalized KEY:** `settings|PUT|/api/settings/workstations/carton-flow`

</details>

<details><summary><code>settings|GET|/api/settings/workstations/carton-flow/zones</code> â€” Returns the list of available carton flow zones for the dropdown,
including the synthetic `("No","No</summary>

**Method:** `GET`
**Path:** `/api/settings/workstations/carton-flow/zones`
**Tag:** FlowRackSettings
**Operation ID:** -

**Summary:** Returns the list of available carton flow zones for the dropdown,
including the synthetic `("No","Not a Carton Flow Zone

**Normalized KEY:** `settings|GET|/api/settings/workstations/carton-flow/zones`

</details>

## GlobalConfig

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/GlobalConfig/applicense` | - | Bearer | `settings|GET|/api/globalconfig/applicense` |
| 2 | `GET` | `/api/GlobalConfig/appnamebyworkstation` | - | Bearer | `settings|GET|/api/globalconfig/appnamebyworkstation` |
| 3 | `GET` | `/api/GlobalConfig/menu` | - | Bearer | `settings|GET|/api/globalconfig/menu` |
| 4 | `GET` | `/api/GlobalConfig/workstationapp` | - | Bearer | `settings|GET|/api/globalconfig/workstationapp` |
| 5 | `POST` | `/api/GlobalConfig/workstationapp` | - | Bearer | `settings|POST|/api/globalconfig/workstationapp` |
| 6 | `GET` | `/api/GlobalConfig/workstationdefaultapp` | - | Bearer | `settings|GET|/api/globalconfig/workstationdefaultapp` |
| 7 | `POST` | `/api/GlobalConfig/workstationdefaultapp` | - | Bearer | `settings|POST|/api/globalconfig/workstationdefaultapp` |
| 8 | `POST` | `/api/GlobalConfig/workstationdefaultapp/delete` | - | Bearer | `settings|POST|/api/globalconfig/workstationdefaultapp/delete` |
| 9 | `GET` | `/api/global-config/menu` | - | Bearer | `settings|GET|/api/global-config/menu` |
| 10 | `DELETE` | `/api/global-config/workstations/{workstationId}` | - | Bearer | `settings|DELETE|/api/global-config/workstations/{workstationid}` |
| 11 | `GET` | `/api/global-config/workstations/{workstationId}/apps` | - | Bearer | `settings|GET|/api/global-config/workstations/{workstationid}/apps` |
| 12 | `POST` | `/api/global-config/workstations/{workstationId}/apps` | - | Bearer | `settings|POST|/api/global-config/workstations/{workstationid}/apps` |
| 13 | `GET` | `/api/global-config/workstations/{workstationId}/default-app` | - | Bearer | `settings|GET|/api/global-config/workstations/{workstationid}/default-app` |
| 14 | `POST` | `/api/global-config/workstations/{workstationId}/default-app` | - | Bearer | `settings|POST|/api/global-config/workstations/{workstationid}/default-app` |

<details><summary><code>settings|GET|/api/globalconfig/applicense</code> â€” Legacy shape: dictionary of app licenses keyed by AppName. Backs FE
`GlobalConfigApiService.AppLicen</summary>

**Method:** `GET`
**Path:** `/api/GlobalConfig/applicense`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Legacy shape: dictionary of app licenses keyed by AppName. Backs FE
`GlobalConfigApiService.AppLicense()`
(LogixPro.Clie

**Normalized KEY:** `settings|GET|/api/globalconfig/applicense`

</details>

<details><summary><code>settings|GET|/api/globalconfig/appnamebyworkstation</code> â€” Fetch app names assigned to a workstation, along with their licenses and permissions.</summary>

**Method:** `GET`
**Path:** `/api/GlobalConfig/appnamebyworkstation`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Fetch app names assigned to a workstation, along with their licenses and permissions.

**Normalized KEY:** `settings|GET|/api/globalconfig/appnamebyworkstation`

</details>

<details><summary><code>settings|GET|/api/globalconfig/menu</code> â€” Legacy shape: aggregated menu data. Backs FE
`GlobalConfigApiService.GlobalMenu(payload)`
(LogixPro.</summary>

**Method:** `GET`
**Path:** `/api/GlobalConfig/menu`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Legacy shape: aggregated menu data. Backs FE
`GlobalConfigApiService.GlobalMenu(payload)`
(LogixPro.Client/.../workstati

**Normalized KEY:** `settings|GET|/api/globalconfig/menu`

</details>

<details><summary><code>settings|GET|/api/globalconfig/workstationapp</code> â€” Legacy shape: list of assigned app names for a workstation. Backs FE
`GlobalConfigApiService.getWork</summary>

**Method:** `GET`
**Path:** `/api/GlobalConfig/workstationapp`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Legacy shape: list of assigned app names for a workstation. Backs FE
`GlobalConfigApiService.getWorkstationapp(payload)`

**Normalized KEY:** `settings|GET|/api/globalconfig/workstationapp`

</details>

<details><summary><code>settings|POST|/api/globalconfig/workstationapp</code> â€” Legacy shape: add an app to a workstation via Settings.Application.DTOs.Requests.WSAppRequest
body. </summary>

**Method:** `POST`
**Path:** `/api/GlobalConfig/workstationapp`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Legacy shape: add an app to a workstation via Settings.Application.DTOs.Requests.WSAppRequest
body. Backs FE `GlobalConf

**Normalized KEY:** `settings|POST|/api/globalconfig/workstationapp`

</details>

<details><summary><code>settings|GET|/api/globalconfig/workstationdefaultapp</code> â€” Legacy shape: get the default app name (as a plain string) for a
workstation. Backs FE `GlobalConfig</summary>

**Method:** `GET`
**Path:** `/api/GlobalConfig/workstationdefaultapp`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Legacy shape: get the default app name (as a plain string) for a
workstation. Backs FE `GlobalConfigApiService.workstati

**Normalized KEY:** `settings|GET|/api/globalconfig/workstationdefaultapp`

</details>

<details><summary><code>settings|POST|/api/globalconfig/workstationdefaultapp</code> â€” Legacy shape: set the default app for a workstation via
Settings.Application.DTOs.Requests.WSAppRequ</summary>

**Method:** `POST`
**Path:** `/api/GlobalConfig/workstationdefaultapp`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Legacy shape: set the default app for a workstation via
Settings.Application.DTOs.Requests.WSAppRequest body. Backs FE
`

**Normalized KEY:** `settings|POST|/api/globalconfig/workstationdefaultapp`

</details>

<details><summary><code>settings|POST|/api/globalconfig/workstationdefaultapp/delete</code> â€” Legacy shape: remove an app assignment from a workstation via
Settings.Application.DTOs.Requests.WSA</summary>

**Method:** `POST`
**Path:** `/api/GlobalConfig/workstationdefaultapp/delete`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Legacy shape: remove an app assignment from a workstation via
Settings.Application.DTOs.Requests.WSAppRequest body. Back

**Normalized KEY:** `settings|POST|/api/globalconfig/workstationdefaultapp/delete`

</details>

<details><summary><code>settings|GET|/api/global-config/menu</code> â€” Gets aggregated global menu data: printers, workstations.
Replaces legacy GET /GlobalConfig/menu.</summary>

**Method:** `GET`
**Path:** `/api/global-config/menu`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Gets aggregated global menu data: printers, workstations.
Replaces legacy GET /GlobalConfig/menu.

**Normalized KEY:** `settings|GET|/api/global-config/menu`

</details>

<details><summary><code>settings|DELETE|/api/global-config/workstations/{workstationid}</code> â€” Removes an app assignment from the specified workstation.
Replaces legacy DELETE /GlobalConfig/works</summary>

**Method:** `DELETE`
**Path:** `/api/global-config/workstations/{workstationId}`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Removes an app assignment from the specified workstation.
Replaces legacy DELETE /GlobalConfig/workstationapp.

**Normalized KEY:** `settings|DELETE|/api/global-config/workstations/{workstationid}`

</details>

<details><summary><code>settings|GET|/api/global-config/workstations/{workstationid}/apps</code> â€” Gets the list of apps assigned to the specified workstation.
Returns array of app names. Replaces le</summary>

**Method:** `GET`
**Path:** `/api/global-config/workstations/{workstationId}/apps`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Gets the list of apps assigned to the specified workstation.
Returns array of app names. Replaces legacy GET /GlobalConf

**Normalized KEY:** `settings|GET|/api/global-config/workstations/{workstationid}/apps`

</details>

<details><summary><code>settings|POST|/api/global-config/workstations/{workstationid}/apps</code> â€” Assigns an app to the specified workstation.
Replaces legacy POST /GlobalConfig/workstationapp.</summary>

**Method:** `POST`
**Path:** `/api/global-config/workstations/{workstationId}/apps`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Assigns an app to the specified workstation.
Replaces legacy POST /GlobalConfig/workstationapp.

**Normalized KEY:** `settings|POST|/api/global-config/workstations/{workstationid}/apps`

</details>

<details><summary><code>settings|GET|/api/global-config/workstations/{workstationid}/default-app</code> â€” Gets the default app name for the specified workstation.
Replaces legacy GET /GlobalConfig/workstati</summary>

**Method:** `GET`
**Path:** `/api/global-config/workstations/{workstationId}/default-app`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Gets the default app name for the specified workstation.
Replaces legacy GET /GlobalConfig/workstationdefaultapp.

**Normalized KEY:** `settings|GET|/api/global-config/workstations/{workstationid}/default-app`

</details>

<details><summary><code>settings|POST|/api/global-config/workstations/{workstationid}/default-app</code> â€” Sets the default app for the specified workstation.
Pass empty string or null to clear the default a</summary>

**Method:** `POST`
**Path:** `/api/global-config/workstations/{workstationId}/default-app`
**Tag:** GlobalConfig
**Operation ID:** -

**Summary:** Sets the default app for the specified workstation.
Pass empty string or null to clear the default app.
Replaces legacy

**Normalized KEY:** `settings|POST|/api/global-config/workstations/{workstationid}/default-app`

</details>

## GridView

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/gridviews/{viewName}/columns` | - | Bearer | `settings|GET|/api/settings/gridviews/{viewname}/columns` |

<details><summary><code>settings|GET|/api/settings/gridviews/{viewname}/columns</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/gridviews/{viewName}/columns`
**Tag:** GridView
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/gridviews/{viewname}/columns`

</details>

## InductionSettings

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/induction` | - | Bearer | `settings|GET|/api/settings/induction` |
| 2 | `PUT` | `/api/settings/induction/auto-print-putaway` | - | Bearer | `settings|PUT|/api/settings/induction/auto-print-putaway` |
| 3 | `PUT` | `/api/settings/induction/misc` | - | Bearer | `settings|PUT|/api/settings/induction/misc` |
| 4 | `PUT` | `/api/settings/induction/pick` | - | Bearer | `settings|PUT|/api/settings/induction/pick` |
| 5 | `PUT` | `/api/settings/induction/pick-tote-induction` | - | Bearer | `settings|PUT|/api/settings/induction/pick-tote-induction` |
| 6 | `PUT` | `/api/settings/induction/print` | - | Bearer | `settings|PUT|/api/settings/induction/print` |
| 7 | `PUT` | `/api/settings/induction/putaway` | - | Bearer | `settings|PUT|/api/settings/induction/putaway` |
| 8 | `PUT` | `/api/settings/induction/reel-tracking` | - | Bearer | `settings|PUT|/api/settings/induction/reel-tracking` |
| 9 | `PUT` | `/api/settings/induction/system` | - | Bearer | `settings|PUT|/api/settings/induction/system` |

<details><summary><code>settings|GET|/api/settings/induction</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/induction`
**Tag:** InductionSettings
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/induction`

</details>

<details><summary><code>settings|PUT|/api/settings/induction/auto-print-putaway</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/induction/auto-print-putaway`
**Tag:** InductionSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/induction/auto-print-putaway`

</details>

<details><summary><code>settings|PUT|/api/settings/induction/misc</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/induction/misc`
**Tag:** InductionSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/induction/misc`

</details>

<details><summary><code>settings|PUT|/api/settings/induction/pick</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/induction/pick`
**Tag:** InductionSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/induction/pick`

</details>

<details><summary><code>settings|PUT|/api/settings/induction/pick-tote-induction</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/induction/pick-tote-induction`
**Tag:** InductionSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/induction/pick-tote-induction`

</details>

<details><summary><code>settings|PUT|/api/settings/induction/print</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/induction/print`
**Tag:** InductionSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/induction/print`

</details>

<details><summary><code>settings|PUT|/api/settings/induction/putaway</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/induction/putaway`
**Tag:** InductionSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/induction/putaway`

</details>

<details><summary><code>settings|PUT|/api/settings/induction/reel-tracking</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/induction/reel-tracking`
**Tag:** InductionSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/induction/reel-tracking`

</details>

<details><summary><code>settings|PUT|/api/settings/induction/system</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/induction/system`
**Tag:** InductionSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/induction/system`

</details>

## Lookup

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `DELETE` | `/api/settings/lookup/entry/{id}` | - | Bearer | `settings|DELETE|/api/settings/lookup/entry/{id}` |
| 2 | `GET` | `/api/settings/lookup/entry/{listKey}` | - | Bearer | `settings|GET|/api/settings/lookup/entry/{listkey}` |
| 3 | `POST` | `/api/settings/lookup/entry/{listKey}` | - | Bearer | `settings|POST|/api/settings/lookup/entry/{listkey}` |
| 4 | `PUT` | `/api/settings/lookup/entry/{listKey}/{id}` | - | Bearer | `settings|PUT|/api/settings/lookup/entry/{listkey}/{id}` |
| 5 | `DELETE` | `/api/settings/lookup/{id}` | - | Bearer | `settings|DELETE|/api/settings/lookup/{id}` |
| 6 | `GET` | `/api/settings/lookup/{listName}` | - | Bearer | `settings|GET|/api/settings/lookup/{listname}` |
| 7 | `POST` | `/api/settings/lookup/{listName}` | - | Bearer | `settings|POST|/api/settings/lookup/{listname}` |
| 8 | `PUT` | `/api/settings/lookup/{listName}/{id}` | - | Bearer | `settings|PUT|/api/settings/lookup/{listname}/{id}` |

<details><summary><code>settings|DELETE|/api/settings/lookup/entry/{id}</code> â€” Hard-deletes an entry from any typed lookup list by its primary key alone.
No list key is required â€”</summary>

**Method:** `DELETE`
**Path:** `/api/settings/lookup/entry/{id}`
**Tag:** Lookup
**Operation ID:** -

**Summary:** Hard-deletes an entry from any typed lookup list by its primary key alone.
No list key is required â€” the entry is identi

**Normalized KEY:** `settings|DELETE|/api/settings/lookup/entry/{id}`

</details>

<details><summary><code>settings|GET|/api/settings/lookup/entry/{listkey}</code> â€” Returns all active entries for the specified lookup list, ordered ascending by sequence.

Supported </summary>

**Method:** `GET`
**Path:** `/api/settings/lookup/entry/{listKey}`
**Tag:** Lookup
**Operation ID:** -

**Summary:** Returns all active entries for the specified lookup list, ordered ascending by sequence.

Supported listKey values:
`Bli

**Normalized KEY:** `settings|GET|/api/settings/lookup/entry/{listkey}`

</details>

<details><summary><code>settings|POST|/api/settings/lookup/entry/{listkey}</code> â€” Creates a new entry in the specified lookup list.
Returns `201 Created` with the newly created entry</summary>

**Method:** `POST`
**Path:** `/api/settings/lookup/entry/{listKey}`
**Tag:** Lookup
**Operation ID:** -

**Summary:** Creates a new entry in the specified lookup list.
Returns `201 Created` with the newly created entry on success.

**Normalized KEY:** `settings|POST|/api/settings/lookup/entry/{listkey}`

</details>

<details><summary><code>settings|PUT|/api/settings/lookup/entry/{listkey}/{id}</code> â€” Updates an existing entry in the specified lookup list by its primary key.
Returns `200 OK` with `da</summary>

**Method:** `PUT`
**Path:** `/api/settings/lookup/entry/{listKey}/{id}`
**Tag:** Lookup
**Operation ID:** -

**Summary:** Updates an existing entry in the specified lookup list by its primary key.
Returns `200 OK` with `data = true` on succes

**Normalized KEY:** `settings|PUT|/api/settings/lookup/entry/{listkey}/{id}`

</details>

<details><summary><code>settings|DELETE|/api/settings/lookup/{id}</code> â€” Soft-deletes an entry from any lookup list by its primary key.</summary>

**Method:** `DELETE`
**Path:** `/api/settings/lookup/{id}`
**Tag:** Lookup
**Operation ID:** -

**Summary:** Soft-deletes an entry from any lookup list by its primary key.

**Normalized KEY:** `settings|DELETE|/api/settings/lookup/{id}`

</details>

<details><summary><code>settings|GET|/api/settings/lookup/{listname}</code> â€” "listname" valid entries are Adjustment Lookup Setup, UserField1, UserField2.</summary>

**Method:** `GET`
**Path:** `/api/settings/lookup/{listName}`
**Tag:** Lookup
**Operation ID:** -

**Summary:** "listname" valid entries are Adjustment Lookup Setup, UserField1, UserField2.

**Normalized KEY:** `settings|GET|/api/settings/lookup/{listname}`

</details>

<details><summary><code>settings|POST|/api/settings/lookup/{listname}</code> â€” Creates a new entry in the named lookup list.</summary>

**Method:** `POST`
**Path:** `/api/settings/lookup/{listName}`
**Tag:** Lookup
**Operation ID:** -

**Summary:** Creates a new entry in the named lookup list.

**Normalized KEY:** `settings|POST|/api/settings/lookup/{listname}`

</details>

<details><summary><code>settings|PUT|/api/settings/lookup/{listname}/{id}</code> â€” Updates an existing entry in the named lookup list by its primary key.</summary>

**Method:** `PUT`
**Path:** `/api/settings/lookup/{listName}/{id}`
**Tag:** Lookup
**Operation ID:** -

**Summary:** Updates an existing entry in the named lookup list by its primary key.

**Normalized KEY:** `settings|PUT|/api/settings/lookup/{listname}/{id}`

</details>

## OrderManagerSettings

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/order-manager` | - | Bearer | `settings|GET|/api/settings/order-manager` |
| 2 | `PUT` | `/api/settings/order-manager` | - | Bearer | `settings|PUT|/api/settings/order-manager` |

<details><summary><code>settings|GET|/api/settings/order-manager</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/order-manager`
**Tag:** OrderManagerSettings
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/order-manager`

</details>

<details><summary><code>settings|PUT|/api/settings/order-manager</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/order-manager`
**Tag:** OrderManagerSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/order-manager`

</details>

## Params

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `DELETE` | `/api/settings/params` | - | Bearer | `bulkpro|DELETE|/api/settings/params` |
| 2 | `GET` | `/api/settings/params` | - | Bearer | `bulkpro|GET|/api/settings/params` |
| 3 | `GET` | `/api/settings/params/paged` | - | Bearer | `bulkpro|GET|/api/settings/params/paged` |
| 4 | `DELETE` | `/api/settings/params/{id}` | - | Bearer | `bulkpro|DELETE|/api/settings/params/{id}` |
| 5 | `GET` | `/api/settings/params/{paramName}` | - | Bearer | `bulkpro|GET|/api/settings/params/{paramname}` |
| 6 | `POST` | `/api/settings/params/{paramName}` | - | Bearer | `bulkpro|POST|/api/settings/params/{paramname}` |
| 7 | `PUT` | `/api/settings/params/{paramName}` | - | Bearer | `bulkpro|PUT|/api/settings/params/{paramname}` |
| 8 | `PATCH` | `/api/settings/params/{paramName}/value` | - | Bearer | `bulkpro|PATCH|/api/settings/params/{paramname}/value` |

<details><summary><code>bulkpro|DELETE|/api/settings/params</code> â€” Deletes all tenant param overrides for the given application name scope.</summary>

**Method:** `DELETE`
**Path:** `/api/settings/params`
**Tag:** Params
**Operation ID:** -

**Summary:** Deletes all tenant param overrides for the given application name scope.

**Normalized KEY:** `bulkpro|DELETE|/api/settings/params`

</details>

<details><summary><code>bulkpro|GET|/api/settings/params</code> â€” Retrieves all active tenant params (setting overrides) with optional filtering.</summary>

**Method:** `GET`
**Path:** `/api/settings/params`
**Tag:** Params
**Operation ID:** -

**Summary:** Retrieves all active tenant params (setting overrides) with optional filtering.

**Normalized KEY:** `bulkpro|GET|/api/settings/params`

</details>

<details><summary><code>bulkpro|GET|/api/settings/params/paged</code> â€” Retrieves a paginated list of tenant params (setting overrides) with optional filtering.</summary>

**Method:** `GET`
**Path:** `/api/settings/params/paged`
**Tag:** Params
**Operation ID:** -

**Summary:** Retrieves a paginated list of tenant params (setting overrides) with optional filtering.

**Normalized KEY:** `bulkpro|GET|/api/settings/params/paged`

</details>

<details><summary><code>bulkpro|DELETE|/api/settings/params/{id}</code> â€” Deletes a tenant-specific param override (setting value) by its primary key.</summary>

**Method:** `DELETE`
**Path:** `/api/settings/params/{id}`
**Tag:** Params
**Operation ID:** -

**Summary:** Deletes a tenant-specific param override (setting value) by its primary key.

**Normalized KEY:** `bulkpro|DELETE|/api/settings/params/{id}`

</details>

<details><summary><code>bulkpro|GET|/api/settings/params/{paramname}</code> â€” Retrieves a single tenant param (setting override) by name.</summary>

**Method:** `GET`
**Path:** `/api/settings/params/{paramName}`
**Tag:** Params
**Operation ID:** -

**Summary:** Retrieves a single tenant param (setting override) by name.

**Normalized KEY:** `bulkpro|GET|/api/settings/params/{paramname}`

</details>

<details><summary><code>bulkpro|POST|/api/settings/params/{paramname}</code> â€” Creates a new tenant-specific param override in `TenantSettingDefaultValue`.</summary>

**Method:** `POST`
**Path:** `/api/settings/params/{paramName}`
**Tag:** Params
**Operation ID:** -

**Summary:** Creates a new tenant-specific param override in `TenantSettingDefaultValue`.

**Normalized KEY:** `bulkpro|POST|/api/settings/params/{paramname}`

</details>

<details><summary><code>bulkpro|PUT|/api/settings/params/{paramname}</code> â€” Updates the `Value` of an existing tenant param override.</summary>

**Method:** `PUT`
**Path:** `/api/settings/params/{paramName}`
**Tag:** Params
**Operation ID:** -

**Summary:** Updates the `Value` of an existing tenant param override.

**Normalized KEY:** `bulkpro|PUT|/api/settings/params/{paramname}`

</details>

<details><summary><code>bulkpro|PATCH|/api/settings/params/{paramname}/value</code> â€” Updates the `GlobalDefaultValue` of a BulkPro param in the global catalog.</summary>

**Method:** `PATCH`
**Path:** `/api/settings/params/{paramName}/value`
**Tag:** Params
**Operation ID:** -

**Summary:** Updates the `GlobalDefaultValue` of a BulkPro param in the global catalog.

**Normalized KEY:** `bulkpro|PATCH|/api/settings/params/{paramname}/value`

</details>

## Printer

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/printers` | - | Bearer | `settings|GET|/api/settings/printers` |
| 2 | `POST` | `/api/settings/printers` | - | Bearer | `settings|POST|/api/settings/printers` |
| 3 | `POST` | `/api/settings/printers/service/restart` | - | Bearer | `settings|POST|/api/settings/printers/service/restart` |
| 4 | `POST` | `/api/settings/printers/service/start` | - | Bearer | `settings|POST|/api/settings/printers/service/start` |
| 5 | `GET` | `/api/settings/printers/service/status` | - | Bearer | `settings|GET|/api/settings/printers/service/status` |
| 6 | `POST` | `/api/settings/printers/service/stop` | - | Bearer | `settings|POST|/api/settings/printers/service/stop` |
| 7 | `DELETE` | `/api/settings/printers/{id}` | - | Bearer | `settings|DELETE|/api/settings/printers/{id}` |
| 8 | `GET` | `/api/settings/printers/{id}` | - | Bearer | `settings|GET|/api/settings/printers/{id}` |
| 9 | `PUT` | `/api/settings/printers/{id}` | - | Bearer | `settings|PUT|/api/settings/printers/{id}` |

<details><summary><code>settings|GET|/api/settings/printers</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/printers`
**Tag:** Printer
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/printers`

</details>

<details><summary><code>settings|POST|/api/settings/printers</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/settings/printers`
**Tag:** Printer
**Operation ID:** -

**Normalized KEY:** `settings|POST|/api/settings/printers`

</details>

<details><summary><code>settings|POST|/api/settings/printers/service/restart</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/settings/printers/service/restart`
**Tag:** Printer
**Operation ID:** -

**Normalized KEY:** `settings|POST|/api/settings/printers/service/restart`

</details>

<details><summary><code>settings|POST|/api/settings/printers/service/start</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/settings/printers/service/start`
**Tag:** Printer
**Operation ID:** -

**Normalized KEY:** `settings|POST|/api/settings/printers/service/start`

</details>

<details><summary><code>settings|GET|/api/settings/printers/service/status</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/printers/service/status`
**Tag:** Printer
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/printers/service/status`

</details>

<details><summary><code>settings|POST|/api/settings/printers/service/stop</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/settings/printers/service/stop`
**Tag:** Printer
**Operation ID:** -

**Normalized KEY:** `settings|POST|/api/settings/printers/service/stop`

</details>

<details><summary><code>settings|DELETE|/api/settings/printers/{id}</code> â€” details</summary>

**Method:** `DELETE`
**Path:** `/api/settings/printers/{id}`
**Tag:** Printer
**Operation ID:** -

**Normalized KEY:** `settings|DELETE|/api/settings/printers/{id}`

</details>

<details><summary><code>settings|GET|/api/settings/printers/{id}</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/printers/{id}`
**Tag:** Printer
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/printers/{id}`

</details>

<details><summary><code>settings|PUT|/api/settings/printers/{id}</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/printers/{id}`
**Tag:** Printer
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/printers/{id}`

</details>

## SettingAudit

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/audit` | - | Bearer | `settings|GET|/api/settings/audit` |

<details><summary><code>settings|GET|/api/settings/audit</code> â€” Returns a paged list of setting audit entries for the authenticated tenant.</summary>

**Method:** `GET`
**Path:** `/api/settings/audit`
**Tag:** SettingAudit
**Operation ID:** -

**Summary:** Returns a paged list of setting audit entries for the authenticated tenant.

**Normalized KEY:** `settings|GET|/api/settings/audit`

</details>

## Settings.API

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/` | - | Bearer | `settings|GET|` |

<details><summary><code>settings|GET|</code> â€” details</summary>

**Method:** `GET`
**Path:** `/`
**Tag:** Settings.API
**Operation ID:** -

**Normalized KEY:** `settings|GET|`

</details>

## SystemSettings

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/system/company-info` | - | Bearer | `settings|GET|/api/settings/system/company-info` |
| 2 | `PUT` | `/api/settings/system/company-info` | - | Bearer | `settings|PUT|/api/settings/system/company-info` |
| 3 | `GET` | `/api/settings/system/field-name-mapping` | - | Bearer | `settings|GET|/api/settings/system/field-name-mapping` |
| 4 | `PUT` | `/api/settings/system/field-name-mapping` | - | Bearer | `settings|PUT|/api/settings/system/field-name-mapping` |
| 5 | `PUT` | `/api/settings/system/field-name-mapping/reset-to-default` | - | Bearer | `settings|PUT|/api/settings/system/field-name-mapping/reset-to-default` |
| 6 | `GET` | `/api/settings/system/order-sort-options` | - | Bearer | `settings|GET|/api/settings/system/order-sort-options` |
| 7 | `GET` | `/api/settings/system/pod-setup` | - | Bearer | `settings|GET|/api/settings/system/pod-setup` |
| 8 | `PATCH` | `/api/settings/system/pod-setup` | - | Bearer | `settings|PATCH|/api/settings/system/pod-setup` |
| 9 | `PUT` | `/api/settings/system/pod-setup` | - | Bearer | `settings|PUT|/api/settings/system/pod-setup` |
| 10 | `GET` | `/api/settings/system/system-logic-settings` | - | Bearer | `settings|GET|/api/settings/system/system-logic-settings` |
| 11 | `PUT` | `/api/settings/system/system-logic-settings` | - | Bearer | `settings|PUT|/api/settings/system/system-logic-settings` |

<details><summary><code>settings|GET|/api/settings/system/company-info</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/system/company-info`
**Tag:** SystemSettings
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/system/company-info`

</details>

<details><summary><code>settings|PUT|/api/settings/system/company-info</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/system/company-info`
**Tag:** SystemSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/system/company-info`

</details>

<details><summary><code>settings|GET|/api/settings/system/field-name-mapping</code> â€” Returns the effective display aliases for all 24 field name mapping keys.
Tenant overrides take prec</summary>

**Method:** `GET`
**Path:** `/api/settings/system/field-name-mapping`
**Tag:** SystemSettings
**Operation ID:** -

**Summary:** Returns the effective display aliases for all 24 field name mapping keys.
Tenant overrides take precedence over global d

**Normalized KEY:** `settings|GET|/api/settings/system/field-name-mapping`

</details>

<details><summary><code>settings|PUT|/api/settings/system/field-name-mapping</code> â€” Updates per-tenant display aliases for the 24 field name mapping keys.
Only non-null fields in the r</summary>

**Method:** `PUT`
**Path:** `/api/settings/system/field-name-mapping`
**Tag:** SystemSettings
**Operation ID:** -

**Summary:** Updates per-tenant display aliases for the 24 field name mapping keys.
Only non-null fields in the request body are pers

**Normalized KEY:** `settings|PUT|/api/settings/system/field-name-mapping`

</details>

<details><summary><code>settings|PUT|/api/settings/system/field-name-mapping/reset-to-default</code> â€” Resets all 24 per-tenant field name alias overrides back to their global defaults.
Deletes all tenan</summary>

**Method:** `PUT`
**Path:** `/api/settings/system/field-name-mapping/reset-to-default`
**Tag:** SystemSettings
**Operation ID:** -

**Summary:** Resets all 24 per-tenant field name alias overrides back to their global defaults.
Deletes all tenant override rows for

**Normalized KEY:** `settings|PUT|/api/settings/system/field-name-mapping/reset-to-default`

</details>

<details><summary><code>settings|GET|/api/settings/system/order-sort-options</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/system/order-sort-options`
**Tag:** SystemSettings
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/system/order-sort-options`

</details>

<details><summary><code>settings|GET|/api/settings/system/pod-setup</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/system/pod-setup`
**Tag:** SystemSettings
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/system/pod-setup`

</details>

<details><summary><code>settings|PATCH|/api/settings/system/pod-setup</code> â€” details</summary>

**Method:** `PATCH`
**Path:** `/api/settings/system/pod-setup`
**Tag:** SystemSettings
**Operation ID:** -

**Normalized KEY:** `settings|PATCH|/api/settings/system/pod-setup`

</details>

<details><summary><code>settings|PUT|/api/settings/system/pod-setup</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/system/pod-setup`
**Tag:** SystemSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/system/pod-setup`

</details>

<details><summary><code>settings|GET|/api/settings/system/system-logic-settings</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/system/system-logic-settings`
**Tag:** SystemSettings
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/system/system-logic-settings`

</details>

<details><summary><code>settings|PUT|/api/settings/system/system-logic-settings</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/system/system-logic-settings`
**Tag:** SystemSettings
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/system/system-logic-settings`

</details>

## WorkstationApplication

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/settings/workstations/apps` | - | Bearer | `bulkpro|GET|/api/settings/workstations/apps` |
| 2 | `PUT` | `/api/settings/workstations/apps` | - | Bearer | `bulkpro|PUT|/api/settings/workstations/apps` |
| 3 | `DELETE` | `/api/settings/workstations/apps/{appId}` | - | Bearer | `bulkpro|DELETE|/api/settings/workstations/apps/{appid}` |
| 4 | `POST` | `/api/settings/workstations/apps/{appId}` | - | Bearer | `bulkpro|POST|/api/settings/workstations/apps/{appid}` |

<details><summary><code>bulkpro|GET|/api/settings/workstations/apps</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/workstations/apps`
**Tag:** WorkstationApplication
**Operation ID:** -

**Normalized KEY:** `bulkpro|GET|/api/settings/workstations/apps`

</details>

<details><summary><code>bulkpro|PUT|/api/settings/workstations/apps</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/workstations/apps`
**Tag:** WorkstationApplication
**Operation ID:** -

**Normalized KEY:** `bulkpro|PUT|/api/settings/workstations/apps`

</details>

<details><summary><code>bulkpro|DELETE|/api/settings/workstations/apps/{appid}</code> â€” details</summary>

**Method:** `DELETE`
**Path:** `/api/settings/workstations/apps/{appId}`
**Tag:** WorkstationApplication
**Operation ID:** -

**Normalized KEY:** `bulkpro|DELETE|/api/settings/workstations/apps/{appid}`

</details>

<details><summary><code>bulkpro|POST|/api/settings/workstations/apps/{appid}</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/settings/workstations/apps/{appId}`
**Tag:** WorkstationApplication
**Operation ID:** -

**Normalized KEY:** `bulkpro|POST|/api/settings/workstations/apps/{appid}`

</details>

## WorkstationPreferences

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `PUT` | `/api/settings/workstations` | - | Bearer | `settings|PUT|/api/settings/workstations` |
| 2 | `PUT` | `/api/settings/workstations/location-assignment` | - | Bearer | `settings|PUT|/api/settings/workstations/location-assignment` |
| 3 | `GET` | `/api/settings/workstations/printers` | - | Bearer | `settings|GET|/api/settings/workstations/printers` |
| 4 | `GET` | `/api/settings/workstations/setup` | - | Bearer | `settings|GET|/api/settings/workstations/setup` |
| 5 | `PUT` | `/api/settings/workstations/tote-management` | - | Bearer | `settings|PUT|/api/settings/workstations/tote-management` |

<details><summary><code>settings|PUT|/api/settings/workstations</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/workstations`
**Tag:** WorkstationPreferences
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/workstations`

</details>

<details><summary><code>settings|PUT|/api/settings/workstations/location-assignment</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/workstations/location-assignment`
**Tag:** WorkstationPreferences
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/workstations/location-assignment`

</details>

<details><summary><code>settings|GET|/api/settings/workstations/printers</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/workstations/printers`
**Tag:** WorkstationPreferences
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/workstations/printers`

</details>

<details><summary><code>settings|GET|/api/settings/workstations/setup</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/settings/workstations/setup`
**Tag:** WorkstationPreferences
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/settings/workstations/setup`

</details>

<details><summary><code>settings|PUT|/api/settings/workstations/tote-management</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/settings/workstations/tote-management`
**Tag:** WorkstationPreferences
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/settings/workstations/tote-management`

</details>

## Workstations

| # | Method | Path | Operation ID | Auth | Key |
|---|--------|------|-------------|------|-----|
| 1 | `GET` | `/api/workstations` | - | Bearer | `settings|GET|/api/workstations` |
| 2 | `POST` | `/api/workstations` | - | Bearer | `settings|POST|/api/workstations` |
| 3 | `GET` | `/api/workstations/by-code/{workstationCode}` | - | Bearer | `settings|GET|/api/workstations/by-code/{workstationcode}` |
| 4 | `GET` | `/api/workstations/by-code/{workstationCode}/logixpro-context` | - | Bearer | `settings|GET|/api/workstations/by-code/{workstationcode}/logixpro-context` |
| 5 | `DELETE` | `/api/workstations/{id}` | - | Bearer | `settings|DELETE|/api/workstations/{id}` |
| 6 | `GET` | `/api/workstations/{id}` | - | Bearer | `settings|GET|/api/workstations/{id}` |
| 7 | `PATCH` | `/api/workstations/{id}` | - | Bearer | `settings|PATCH|/api/workstations/{id}` |
| 8 | `PUT` | `/api/workstations/{id}` | - | Bearer | `settings|PUT|/api/workstations/{id}` |

<details><summary><code>settings|GET|/api/workstations</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/workstations`
**Tag:** Workstations
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/workstations`

</details>

<details><summary><code>settings|POST|/api/workstations</code> â€” details</summary>

**Method:** `POST`
**Path:** `/api/workstations`
**Tag:** Workstations
**Operation ID:** -

**Normalized KEY:** `settings|POST|/api/workstations`

</details>

<details><summary><code>settings|GET|/api/workstations/by-code/{workstationcode}</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/workstations/by-code/{workstationCode}`
**Tag:** Workstations
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/workstations/by-code/{workstationcode}`

</details>

<details><summary><code>settings|GET|/api/workstations/by-code/{workstationcode}/logixpro-context</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/workstations/by-code/{workstationCode}/logixpro-context`
**Tag:** Workstations
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/workstations/by-code/{workstationcode}/logixpro-context`

</details>

<details><summary><code>settings|DELETE|/api/workstations/{id}</code> â€” details</summary>

**Method:** `DELETE`
**Path:** `/api/workstations/{id}`
**Tag:** Workstations
**Operation ID:** -

**Normalized KEY:** `settings|DELETE|/api/workstations/{id}`

</details>

<details><summary><code>settings|GET|/api/workstations/{id}</code> â€” details</summary>

**Method:** `GET`
**Path:** `/api/workstations/{id}`
**Tag:** Workstations
**Operation ID:** -

**Normalized KEY:** `settings|GET|/api/workstations/{id}`

</details>

<details><summary><code>settings|PATCH|/api/workstations/{id}</code> â€” details</summary>

**Method:** `PATCH`
**Path:** `/api/workstations/{id}`
**Tag:** Workstations
**Operation ID:** -

**Normalized KEY:** `settings|PATCH|/api/workstations/{id}`

</details>

<details><summary><code>settings|PUT|/api/workstations/{id}</code> â€” details</summary>

**Method:** `PUT`
**Path:** `/api/workstations/{id}`
**Tag:** Workstations
**Operation ID:** -

**Normalized KEY:** `settings|PUT|/api/workstations/{id}`

</details>
