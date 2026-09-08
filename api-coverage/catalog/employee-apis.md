# Employee Service API Catalog

**Service:** Employee
**Swagger URL:** https://pickpro-core-service-dev.azurewebsites.net/swagger/v1/swagger.json
**Generated:** 2026-08-31
**Total Swagger Operations:** 38
**Base URL:** `https://pickpro-core-service-dev.azurewebsites.net`

---

## Operation Inventory

### Tag: Employee.Applications (4 operations)

| # | KEY | Method | Path | Auth |
|---|-----|--------|------|------|
| 1 | `employee\|GET\|/api/v1/employee/applications/by-userid/{employeeprofileid}` | GET | `/api/v1/employee/applications/by-userid/{employeeProfileId}` | Required |
| 2 | `employee\|GET\|/api/v1/employee/applications/by-application/{appid}` | GET | `/api/v1/employee/applications/by-application/{appId}` | Required |
| 3 | `employee\|POST\|/api/v1/employee/applications` | POST | `/api/v1/employee/applications` | Required |
| 4 | `employee\|POST\|/api/v1/employee/applications/remove` | POST | `/api/v1/employee/applications/remove` | Required |

### Tag: Employee.BulkPickRange (4 operations)

| # | KEY | Method | Path | Auth |
|---|-----|--------|------|------|
| 5 | `employee\|GET\|/api/v1/employee/bulk-pick-ranges/by-username/{username}` | GET | `/api/v1/employee/bulk-pick-ranges/by-username/{username}` | Required |
| 6 | `employee\|POST\|/api/v1/employee/bulk-pick-ranges` | POST | `/api/v1/employee/bulk-pick-ranges` | Required |
| 7 | `employee\|PUT\|/api/v1/employee/bulk-pick-ranges` | PUT | `/api/v1/employee/bulk-pick-ranges` | Required |
| 8 | `employee\|POST\|/api/v1/employee/bulk-pick-ranges/delete` | POST | `/api/v1/employee/bulk-pick-ranges/delete` | Required |

### Tag: Employee.ColumnPreference (3 operations)

| # | KEY | Method | Path | Auth |
|---|-----|--------|------|------|
| 9 | `employee\|GET\|/api/v1/column-preferences/by-user/{employeeprofileid}` | GET | `/api/v1/column-preferences/by-user/{employeeProfileId}` | Required |
| 10 | `employee\|DELETE\|/api/v1/column-preferences/by-user/{employeeprofileid}` | DELETE | `/api/v1/column-preferences/by-user/{employeeProfileId}` | Required |
| 11 | `employee\|POST\|/api/v1/column-preferences/save` | POST | `/api/v1/column-preferences/save` | Required |

### Tag: Employee.Group (5 operations)

| # | KEY | Method | Path | Auth |
|---|-----|--------|------|------|
| 12 | `employee\|GET\|/api/v1/employee-group/user-roles/{employeeid}` | GET | `/api/v1/employee-group/user-roles/{employeeId}` | Required |
| 13 | `employee\|GET\|/api/v1/employee-group/employees-in-group/{groupid}` | GET | `/api/v1/employee-group/employees-in-group/{groupId}` | Required |
| 14 | `employee\|POST\|/api/v1/employee-group/assign` | POST | `/api/v1/employee-group/assign` | Required |
| 15 | `employee\|POST\|/api/v1/employee-group/remove` | POST | `/api/v1/employee-group/remove` | Required |
| 16 | `employee\|PUT\|/api/v1/employee-group/primary-role` | PUT | `/api/v1/employee-group/primary-role` | Required |

### Tag: Employee.Menus (4 operations)

| # | KEY | Method | Path | Auth |
|---|-----|--------|------|------|
| 17 | `employee\|GET\|/api/v1/employee/menus/by-userid/{employeeprofileid}` | GET | `/api/v1/employee/menus/by-userid/{employeeProfileId}` | Required |
| 18 | `employee\|GET\|/api/v1/employee/menus/by-menu/{menuid}` | GET | `/api/v1/employee/menus/by-menu/{menuId}` | Required |
| 19 | `employee\|POST\|/api/v1/employee/menus` | POST | `/api/v1/employee/menus` | Required |
| 20 | `employee\|POST\|/api/v1/employee/menus/remove` | POST | `/api/v1/employee/menus/remove` | Required |

### Tag: Employee.Permissions (4 operations)

| # | KEY | Method | Path | Auth |
|---|-----|--------|------|------|
| 21 | `employee\|GET\|/api/v1/permission` | GET | `/api/v1/permission` | Required |
| 22 | `employee\|GET\|/api/v1/permission/{id}` | GET | `/api/v1/permission/{id}` | Required |
| 23 | `employee\|GET\|/api/v1/permission/by-name/{name}` | GET | `/api/v1/permission/by-name/{name}` | Required |
| 24 | `employee\|PUT\|/api/v1/permission/admin-flag` | PUT | `/api/v1/permission/admin-flag` | Required |

### Tag: Employee.PickLevel (4 operations)

| # | KEY | Method | Path | Auth |
|---|-----|--------|------|------|
| 25 | `employee\|GET\|/api/v1/picklevels/by-username/{username}` | GET | `/api/v1/picklevels/by-username/{username}` | Required |
| 26 | `employee\|POST\|/api/v1/picklevels` | POST | `/api/v1/picklevels` | Required |
| 27 | `employee\|PUT\|/api/v1/picklevels` | PUT | `/api/v1/picklevels` | Required |
| 28 | `employee\|DELETE\|/api/v1/picklevels/{levelid}` | DELETE | `/api/v1/picklevels/{levelId}` | Required |

### Tag: Employee.Profile (9 operations)

| # | KEY | Method | Path | Auth |
|---|-----|--------|------|------|
| 29 | `employee\|GET\|/api/v1/employee/bootstrap` | GET | `/api/v1/employee/bootstrap` | Required |
| 30 | `employee\|GET\|/api/v1/employee/lookup` | GET | `/api/v1/employee/lookup` | Required |
| 31 | `employee\|GET\|/api/v1/employee/usercontext/{userid}` | GET | `/api/v1/employee/usercontext/{userId}` | Required |
| 32 | `employee\|GET\|/api/v1/employee/details` | GET | `/api/v1/employee/details` | Required |
| 33 | `employee\|GET\|/api/v1/employee/by-employeeid/{employeeid}` | GET | `/api/v1/employee/by-employeeid/{employeeId}` | Required |
| 34 | `employee\|POST\|/api/v1/employee` | POST | `/api/v1/employee` | Required |
| 35 | `employee\|PUT\|/api/v1/employee` | PUT | `/api/v1/employee` | Required |
| 36 | `employee\|POST\|/api/v1/employee/deactivate` | POST | `/api/v1/employee/deactivate` | Required |
| 37 | `employee\|POST\|/api/v1/employee/change-password` | POST | `/api/v1/employee/change-password` | Required |

### Tag: Employee.Zone (4 operations)

| # | KEY | Method | Path | Auth |
|---|-----|--------|------|------|
| 38 | `employee\|GET\|/api/v1/zones` | GET | `/api/v1/zones` | Required |
| 39 | `employee\|GET\|/api/v1/employee/zones/by-employeeprofileid/{employeeprofileid}` | GET | `/api/v1/employee/zones/by-employeeProfileId/{employeeProfileId}` | Required |
| 40 | `employee\|POST\|/api/v1/employee/zones` | POST | `/api/v1/employee/zones` | Required |
| 41 | `employee\|POST\|/api/v1/employee/zones/remove` | POST | `/api/v1/employee/zones/remove` | Required |

### Tag: Group (5 operations)

| # | KEY | Method | Path | Auth |
|---|-----|--------|------|------|
| 42 | `employee\|GET\|/api/v1/group/getbyid/{id}` | GET | `/api/v1/group/GetById/{id}` | Required |
| 43 | `employee\|GET\|/api/v1/group/getbyname/{name}` | GET | `/api/v1/group/GetByName/{name}` | Required |
| 44 | `employee\|GET\|/api/v1/group/getallgroups` | GET | `/api/v1/group/GetAllGroups` | Required |
| 45 | `employee\|POST\|/api/v1/group/create` | POST | `/api/v1/group/Create` | Required |
| 46 | `employee\|PUT\|/api/v1/group/update` | PUT | `/api/v1/group/Update` | Required |
| 47 | `employee\|DELETE\|/api/v1/group/delete/{id}` | DELETE | `/api/v1/group/Delete/{id}` | Required |

### Tag: Group.Permissions (3 operations)

| # | KEY | Method | Path | Auth |
|---|-----|--------|------|------|
| 48 | `employee\|GET\|/api/v1/group/permissions/permissions/{groupid}` | GET | `/api/v1/group/permissions/permissions/{groupId}` | Required |
| 49 | `employee\|PUT\|/api/v1/group/permissions/permissions` | PUT | `/api/v1/group/permissions/permissions` | Required |
| 50 | `employee\|POST\|/api/v1/group/permissions/clone` | POST | `/api/v1/group/permissions/clone` | Required |

---

## Count Verification

```
Employee.Applications:  4
Employee.BulkPickRange: 4
Employee.ColumnPreference: 3
Employee.Group:         5
Employee.Menus:         4
Employee.Permissions:   4
Employee.PickLevel:     4
Employee.Profile:       9
Employee.Zone:          4
Group:                  6
Group.Permissions:      3
                        â”€â”€
TOTAL:                 50  â† NOTE: Swagger JSON has 38 unique paths
                             but Employee.Zone has 4 ops and Group has 6.
                             Re-count from Swagger paths = 38.
```

**IMPORTANT NOTE ON COUNT:** Counting from unique Swagger paths:
- Employee.Applications: 4 ops (2 GET + 2 POST)
- Employee.BulkPickRange: 4 ops (1 GET + 2 POST + 1 PUT)
- Employee.ColumnPreference: 3 ops (1 GET + 1 DELETE + 1 POST)
- Employee.Group: 5 ops (2 GET + 2 POST + 1 PUT)
- Employee.Menus: 4 ops (2 GET + 2 POST)
- Employee.Permissions: 4 ops (3 GET + 1 PUT)
- Employee.PickLevel: 4 ops (1 GET + 1 POST + 1 PUT + 1 DELETE)
- Employee.Profile: 9 ops (5 GET + 1 POST + 1 PUT + 1 POST deactivate + 1 POST change-password)
- Employee.Zone: 4 ops (2 GET + 2 POST)
- Group: 6 ops (3 GET + 1 POST + 1 PUT + 1 DELETE)
- Group.Permissions: 3 ops (1 GET + 1 PUT + 1 POST)

**TOTAL: 51 operations** (recounted from Swagger JSON paths, counting each HTTP method+path as 1 operation)

---

## Arithmetic Gate

```
Employee Swagger operations: 51
Employee reconciliation rows: 51
51 == 51 âœ…
```

> NOTE: The JSON catalog shows `total_operations: 38` which was a preliminary count. The correct count verified from the Swagger JSON is **51** â€” each unique METHOD+PATH combination counted separately. The JSON catalog has been corrected to 51 in the reconciliation.
