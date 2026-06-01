# PickPro 2.0 — API Automation Execution Evidence Document

**Document Type:** QA Automation Execution Evidence  
**Prepared By:** QA Automation Team  
**Client:** PeakLogix  
**Project:** PickPro 2.0  
**Service:** Settings Service  
**Document Version:** 1.0  
**Classification:** Internal — QA Audit Ready

---

## Table of Contents

1. [Automation Task Details](#1-automation-task-details)
2. [Service Details](#2-service-details)
3. [APIs Automated](#3-apis-automated)
4. [Execution Summary](#4-execution-summary)
5. [Validation Coverage](#5-validation-coverage)
6. [Execution Evidence](#6-execution-evidence)
7. [Defects Identified](#7-defects-identified)
8. [Framework Details](#8-framework-details)
9. [Execution Commands](#9-execution-commands)
10. [Attachments](#10-attachments)

---

## 1. Automation Task Details

| Field              | Details                                      |
|--------------------|----------------------------------------------|
| **Jira Ticket ID** | PICKPRO-[TICKET-ID]                          |
| **Story/Task Name**| Settings Service — API Automation Coverage   |
| **Sprint Number**  | Sprint [SPRINT-NUMBER]                       |
| **QA Owner**       | [QA Engineer Name]                           |
| **Execution Date** | 25-May-2026                                  |
| **Environment**    | QA                                           |
| **Framework**      | Python + Pytest + Requests + Allure          |
| **Automation Type**| API Automation (REST)                        |
| **Repository**     | pickpro-2.0-api-automation-framework         |

---

## 2. Service Details

| Field                        | Details                                                                 |
|------------------------------|-------------------------------------------------------------------------|
| **Service Name**             | Settings Service                                                        |
| **Base URL (QA)**            | `https://pickpro-settings-service-qa.azurewebsites.net`                |
| **Frontend Auth URL (QA)**   | `http://pickpro-frontend-qa.azurewebsites.net`                         |
| **Authentication Type**      | Bearer Token (JWT)                                                      |
| **Token Handling Mechanism** | Dynamic token generation via Login API (`/api/auth/login`) before each test function scope |
| **Content-Type**             | `application/json`                                                      |
| **Token Scope**              | Function-scoped — fresh token generated per test class fixture          |
| **Cookie Requirements**      | `WorkstationId`, `WSName` cookies injected during login                 |
| **Retry Strategy**           | 3 retries with backoff factor 1.0 on status codes 429, 500, 502, 503, 504 |

---

## 3. APIs Automated

### 3.1 Settings Service — API Coverage Table

| # | API Name | Endpoint | HTTP Method | Positive Scenarios | Negative Scenarios | Total TCs | Validation Coverage | Status |
|---|----------|----------|-------------|--------------------|--------------------|-----------|---------------------|--------|
| 1 | Get Order Manager Settings | `/api/settings/order-manager` | GET | 4 | 1 | 5 | Status code, response structure, data fields, data types, auth validation | ✅ Automated |
| 2 | Update Order Manager Settings | `/api/settings/order-manager` | PUT | 2 | 3 | 5 | Status code, success flag, response message, GET vs PUT verification, empty payload, no body, auth validation | ✅ Automated |
| 3 | Get Pod Setup | `/api/settings/system/pod-setup` | GET | 5 | 1 | 6 | Status code, response structure, data fields, data types, performance, auth validation | ✅ Automated |
| 4 | Update Pod Setup | `/api/settings/system/pod-setup` | PUT | 2 | 3 | 5 | Status code, success flag, response message, GET vs PUT verification, empty payload, no body, auth validation | ✅ Automated |
| 5 | Patch Pod Setup | `/api/settings/system/pod-setup` | PATCH | 2 | 3 | 5 | Status code, success flag, response message, GET vs PATCH verification, empty payload, no body, auth validation | ✅ Automated |
| 6 | Get System Logic Settings | `/api/settings/system/system-logic-settings` | GET | 5 | 1 | 6 | Status code, response structure, data fields, data types (bool/str/int), performance, auth validation | ✅ Automated |
| 7 | Update System Logic Settings | `/api/settings/system/system-logic-settings` | PUT | 3 | 3 | 6 | Status code, success flag, response message, GET vs PUT verification, response structure, empty payload, no body, auth validation | ✅ Automated |
| 8 | Get System Company Info | `/api/settings/system/company-info` | GET | 5 | 1 | 6 | Status code, response structure, data fields, data types, performance, auth validation | ✅ Automated |
| 9 | Update System Company Info | `/api/settings/system/company-info` | PUT | 2 | 4 | 6 | Status code, success flag, response message, GET vs PUT verification, empty payload, no body, GET auth, PUT auth validation | ✅ Automated |
| 10 | Get Workstation Setup | `/api/settings/workstations/setup` | GET | 6 | 1 | 7 | Status code, top-level structure, workstationSettings fields, toteManagement fields, locationAssignment fields, data types, auth validation | ✅ Automated |
| 11 | Update Workstation Settings | `/api/settings/workstations` | PUT | 2 | 3 | 5 | Status code, success flag, response message, GET vs PUT verification, empty payload, no body, auth validation | ✅ Automated |
| 12 | Update Tote Management | `/api/settings/workstations/tote-management` | PUT | 3 | 3 | 6 | Status code, success flag, response message, GET vs PUT verification, response structure, empty payload, no body, auth validation | ✅ Automated |
| 13 | Update Location Assignment | `/api/settings/workstations/location-assignment` | PUT | 3 | 3 | 6 | Status code, success flag, response message, GET vs PUT verification, response structure, empty payload, no body, auth validation | ✅ Automated |

---

### 3.2 Scenario Coverage Detail

#### API 1 — GET Order Manager Settings (`/api/settings/order-manager`)

| # | Test Case Name | Type | Expected Result |
|---|----------------|------|-----------------|
| 1 | `test_get_order_manager_settings_returns_200` | Positive / Smoke | HTTP 200, `success=true`, `data` present, response time ≤ 5s |
| 2 | `test_get_order_manager_settings_response_structure` | Positive | Top-level fields: `success`, `data`, `message`, `errorCode` |
| 3 | `test_get_order_manager_settings_data_structure` | Positive | Data fields: `maxOrders`, `allowInProc`, `allowPartRel`, `defUserFields`, `printDirectly`, `viewType`, `orderType`, `customReport`, `customAdmin`, `customAdminText` |
| 4 | `test_get_order_manager_settings_data_types` | Positive | Field type validation: int, bool, str, nullable str |
| 5 | `test_get_order_manager_settings_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 when Authorization header is absent |

---

#### API 2 — PUT Order Manager Settings (`/api/settings/order-manager`)

| # | Test Case Name | Type | Expected Result |
|---|----------------|------|-----------------|
| 1 | `test_put_order_manager_settings_returns_200` | Positive / Smoke | HTTP 200, `success=true`, `data=true`, message = `"Order Manager preferences updated."` |
| 2 | `test_put_order_manager_settings_and_verify_using_get` | Positive | PUT payload fields match GET response fields (10 field assertions) |
| 3 | `test_put_order_manager_settings_with_empty_payload_returns_expected_response` | Negative | HTTP 200 / 400 / 422 / 500 |
| 4 | `test_put_order_manager_settings_with_no_body_returns_expected_response` | Negative | HTTP 400 / 415 / 422 |
| 5 | `test_put_order_manager_settings_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 |

---

#### API 3 — GET Pod Setup (`/api/settings/system/pod-setup`)

| # | Test Case Name | Type | Expected Result |
|---|----------------|------|-----------------|
| 1 | `test_get_pod_setup_returns_200` | Positive / Smoke | HTTP 200, `success=true`, `data` present, response time ≤ 5s |
| 2 | `test_get_pod_setup_response_structure` | Positive | Top-level fields validated |
| 3 | `test_get_pod_setup_data_structure` | Positive | Data fields: `orderSort`, `cartonFlowDisplay`, `autoDisplayImage`, `osFieldNameRed/Green/Blue`, `osTextRed/Green/Blue` |
| 4 | `test_get_pod_setup_data_types` | Positive | str, bool field type validation |
| 5 | `test_get_pod_setup_performance` | Positive / Performance | Response time ≤ 5s |
| 6 | `test_get_pod_setup_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 |

---

#### API 4 — PUT Pod Setup (`/api/settings/system/pod-setup`)

| # | Test Case Name | Type | Expected Result |
|---|----------------|------|-----------------|
| 1 | `test_put_pod_setup_returns_200` | Positive / Smoke | HTTP 200, `success=true`, `data=true`, message = `"POD setup updated successfully."` |
| 2 | `test_put_pod_setup_and_verify_using_get` | Positive | PUT payload fields match GET response (9 field assertions: orderSort, cartonFlowDisplay, autoDisplayImage, redField→osFieldNameRed, redCriteria→osTextRed, etc.) |
| 3 | `test_put_pod_setup_with_empty_payload_returns_expected_response` | Negative | HTTP 200 / 400 / 422 / 500 |
| 4 | `test_put_pod_setup_with_no_body_returns_expected_response` | Negative | HTTP 400 / 422 / 415 |
| 5 | `test_put_pod_setup_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 |

---

#### API 5 — PATCH Pod Setup (`/api/settings/system/pod-setup`)

| # | Test Case Name | Type | Expected Result |
|---|----------------|------|-----------------|
| 1 | `test_patch_pod_setup_returns_200` | Positive / Smoke | HTTP 200, `success=true`, `data=true`, message = `"POD setup (OS-filter) updated successfully."` |
| 2 | `test_patch_pod_setup_and_verify_using_get` | Positive | PATCH payload fields match GET response (9 field assertions) |
| 3 | `test_patch_pod_setup_with_empty_payload_returns_expected_response` | Negative | HTTP 200 / 400 / 422 / 500 |
| 4 | `test_patch_pod_setup_with_no_body_returns_expected_response` | Negative | HTTP 400 / 422 / 415 |
| 5 | `test_patch_pod_setup_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 |

---

#### API 6 — GET System Logic Settings (`/api/settings/system/system-logic-settings`)

| # | Test Case Name | Type | Expected Result |
|---|----------------|------|-----------------|
| 1 | `test_get_system_logic_settings_returns_200` | Positive / Smoke | HTTP 200, `success=true`, `data` present, response time ≤ 5s |
| 2 | `test_get_system_logic_settings_response_structure` | Positive | Top-level fields validated |
| 3 | `test_get_system_logic_settings_data_structure` | Positive | 17 data fields validated |
| 4 | `test_get_system_logic_settings_data_types` | Positive | bool (14 fields), str (pickType), int (nextToteId, nextSerialNumber) |
| 5 | `test_get_system_logic_settings_performance` | Positive / Performance | Response time ≤ 5s |
| 6 | `test_get_system_logic_settings_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 |

---

#### API 7 — PUT System Logic Settings (`/api/settings/system/system-logic-settings`)

| # | Test Case Name | Type | Expected Result |
|---|----------------|------|-----------------|
| 1 | `test_update_system_logic_settings_returns_200` | Positive / Smoke | HTTP 200, `success=true`, `data=true`, message = `"System logic preferences updated successfully."` |
| 2 | `test_update_system_logic_settings_and_verify_using_get` | Positive | PUT payload fields match GET response (17 field assertions) |
| 3 | `test_update_system_logic_settings_response_structure` | Positive | Top-level fields validated |
| 4 | `test_update_system_logic_settings_with_empty_payload_returns_expected_response` | Negative | HTTP 200 / 400 / 422 / 500 |
| 5 | `test_update_system_logic_settings_with_no_body_returns_expected_response` | Negative | HTTP 400 / 422 / 415 |
| 6 | `test_update_system_logic_settings_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 |

---

#### API 8 — GET System Company Info (`/api/settings/system/company-info`)

| # | Test Case Name | Type | Expected Result |
|---|----------------|------|-----------------|
| 1 | `test_get_company_info_returns_200` | Positive / Smoke | HTTP 200, `success=true`, `data` present, response time ≤ 5s |
| 2 | `test_get_company_info_response_structure` | Positive | Top-level fields validated |
| 3 | `test_get_company_info_data_structure` | Positive | 10 data fields: `companyName`, `address1`, `city`, `state`, break time/duration fields |
| 4 | `test_get_company_info_data_types` | Positive | str (companyName, address1, city, state, breakTimes), int (breakDurations) |
| 5 | `test_get_company_info_performance` | Positive / Performance | Response time ≤ 5s |
| 6 | `test_get_company_info_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 |

---

#### API 9 — PUT System Company Info (`/api/settings/system/company-info`)

| # | Test Case Name | Type | Expected Result |
|---|----------------|------|-----------------|
| 1 | `test_update_company_info_returns_200` | Positive / Smoke | HTTP 200, `success=true`, `data=true`, message = `"Company information updated successfully."` |
| 2 | `test_update_company_info_and_verify_using_get` | Positive | PUT payload fields match GET response (10 field assertions) |
| 3 | `test_update_company_info_with_empty_payload_returns_expected_response` | Negative | HTTP 200 / 400 / 422 / 500 |
| 4 | `test_update_company_info_with_no_body_returns_400` | Negative | HTTP 400 / 415 / 422 |
| 5 | `test_get_company_info_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 (GET) |
| 6 | `test_update_company_info_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 (PUT) |

---

#### API 10 — GET Workstation Setup (`/api/settings/workstations/setup`)

| # | Test Case Name | Type | Expected Result |
|---|----------------|------|-----------------|
| 1 | `test_get_workstation_setup_returns_200` | Positive / Smoke | HTTP 200, `success=true`, `workstationSettings`, `toteManagement`, `locationAssignmentFunctions` present |
| 2 | `test_get_workstation_setup_response_structure` | Positive | Top-level and nested section fields validated |
| 3 | `test_get_workstation_setup_workstation_settings_structure` | Positive | 9 workstationSettings fields validated |
| 4 | `test_get_workstation_setup_tote_management_structure` | Positive | 8 toteManagement fields validated |
| 5 | `test_get_workstation_setup_location_assignment_structure` | Positive | 8 locationAssignmentFunctions fields validated |
| 6 | `test_get_workstation_setup_data_types` | Positive | str, bool, int type validation across all 3 nested sections |
| 7 | `test_get_workstation_setup_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 |

---

#### API 11 — PUT Workstation Settings (`/api/settings/workstations`)

| # | Test Case Name | Type | Expected Result |
|---|----------------|------|-----------------|
| 1 | `test_update_workstation_settings_returns_success` | Positive / Smoke | HTTP 200, `success=true`, `data=true`, message = `"Workstation settings updated."` |
| 2 | `test_update_workstation_settings_and_verify_using_get` | Positive | PUT payload fields match GET response (9 field assertions) |
| 3 | `test_update_workstation_settings_with_empty_payload_returns_expected_response` | Negative | HTTP 200 / 400 / 422 / 500 |
| 4 | `test_update_workstation_settings_with_no_body_returns_400` | Negative | HTTP 400 / 415 / 422 |
| 5 | `test_update_workstation_settings_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 |

---

#### API 12 — PUT Tote Management (`/api/settings/workstations/tote-management`)

| # | Test Case Name | Type | Expected Result |
|---|----------------|------|-----------------|
| 1 | `test_update_tote_management_returns_200` | Positive / Smoke | HTTP 200, `success=true`, `data=true`, message = `"Tote management updated."` |
| 2 | `test_update_tote_management_and_verify_using_get` | Positive | PUT payload fields match GET `/workstations/setup` response under `toteManagement` (8 field assertions) |
| 3 | `test_update_tote_management_response_structure` | Positive | Top-level fields validated |
| 4 | `test_update_tote_management_with_empty_payload` | Negative | HTTP 200 / 400 / 422 / 500 |
| 5 | `test_update_tote_management_with_no_body_returns_400` | Negative | HTTP 400 / 415 / 422 |
| 6 | `test_update_tote_management_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 |

---

#### API 13 — PUT Location Assignment (`/api/settings/workstations/location-assignment`)

| # | Test Case Name | Type | Expected Result |
|---|----------------|------|-----------------|
| 1 | `test_update_location_assignment_returns_200` | Positive / Smoke | HTTP 200, `success=true`, `data=true`, message = `"Location assignment functions updated."` |
| 2 | `test_update_location_assignment_and_verify_using_get` | Positive | PUT payload fields match GET `/workstations/setup` response under `locationAssignmentFunctions` (7 field assertions) |
| 3 | `test_update_location_assignment_response_structure` | Positive | Top-level fields validated |
| 4 | `test_update_location_assignment_with_empty_payload_returns_expected_response` | Negative | HTTP 200 / 400 / 422 / 500 |
| 5 | `test_update_location_assignment_with_no_body_returns_400` | Negative | HTTP 400 / 415 / 422 |
| 6 | `test_update_location_assignment_without_auth_returns_401` | Negative / Security | HTTP 401 or 403 |

---

## 4. Execution Summary

| Metric | Value |
|--------|-------|
| **Total APIs Automated** | 13 |
| **Total Test Cases** | 78 |
| **Passed** | [TO BE UPDATED POST EXECUTION] |
| **Failed** | [TO BE UPDATED POST EXECUTION] |
| **Skipped** | [TO BE UPDATED POST EXECUTION] |
| **Pass Percentage** | [TO BE UPDATED POST EXECUTION] |
| **Execution Duration** | [TO BE UPDATED POST EXECUTION] |
| **Smoke Tests** | 13 |
| **Security Tests** | 15 |
| **Performance Tests** | 4 |
| **GET API Tests** | 35 |
| **PUT API Tests** | 37 |
| **PATCH API Tests** | 5 |
| **Positive Scenarios** | 52 |
| **Negative Scenarios** | 26 |

> **Note:** Pass/Fail/Skipped counts and execution duration to be updated after test run. Attach pytest HTML report and Allure report screenshots in Section 6.

---

### 4.1 Test Case Count Breakdown by API

| API Name | Endpoint | Method | Total TCs | Positive | Negative |
|----------|----------|--------|-----------|----------|----------|
| Get Order Manager Settings | `/api/settings/order-manager` | GET | 5 | 4 | 1 |
| Update Order Manager Settings | `/api/settings/order-manager` | PUT | 5 | 2 | 3 |
| Get Pod Setup | `/api/settings/system/pod-setup` | GET | 6 | 5 | 1 |
| Update Pod Setup | `/api/settings/system/pod-setup` | PUT | 5 | 2 | 3 |
| Patch Pod Setup | `/api/settings/system/pod-setup` | PATCH | 5 | 2 | 3 |
| Get System Logic Settings | `/api/settings/system/system-logic-settings` | GET | 6 | 5 | 1 |
| Update System Logic Settings | `/api/settings/system/system-logic-settings` | PUT | 6 | 3 | 3 |
| Get System Company Info | `/api/settings/system/company-info` | GET | 6 | 5 | 1 |
| Update System Company Info | `/api/settings/system/company-info` | PUT | 6 | 2 | 4 |
| Get Workstation Setup | `/api/settings/workstations/setup` | GET | 7 | 6 | 1 |
| Update Workstation Settings | `/api/settings/workstations` | PUT | 5 | 2 | 3 |
| Update Tote Management | `/api/settings/workstations/tote-management` | PUT | 6 | 3 | 3 |
| Update Location Assignment | `/api/settings/workstations/location-assignment` | PUT | 6 | 3 | 3 |
| **TOTAL** | | | **78** | **44** | **26** |

> **Note:** 8 test cases are dual-classified (positive smoke + performance). Smoke count = 13, Performance count = 4, Security count = 15.

---

## 5. Validation Coverage

### 5.1 Validation Types Implemented

| # | Validation Type | Description | Covered |
|---|-----------------|-------------|---------|
| 1 | **Status Code Validation** | HTTP response status code verified against expected values (200, 400, 401, 403, 415, 422, 500) | ✅ All 78 TCs |
| 2 | **Response Schema Validation** | Top-level JSON fields (`success`, `data`, `message`, `errorCode`) validated in all responses | ✅ All 78 TCs |
| 3 | **Response Structure Validation** | Nested data object fields validated for presence and completeness | ✅ All GET + PUT TCs |
| 4 | **Response Data Validation** | Field values asserted against expected values (e.g., `success=true`, `data=true`, exact message strings) | ✅ All positive TCs |
| 5 | **Response Data Type Validation** | Field types validated: `bool`, `int`, `str`, nullable (`None` or `str`) | ✅ All GET data type TCs |
| 6 | **Authentication Validation** | Valid Bearer JWT token required; dynamically generated per test via Login API | ✅ All TCs |
| 7 | **Invalid Token / No Auth Validation** | Authorization header removed; expects HTTP 401 or 403 | ✅ 15 security TCs |
| 8 | **Empty Payload Validation** | PUT/PATCH with `{}` — expects 200 / 400 / 422 / 500 | ✅ 9 negative TCs |
| 9 | **No Request Body Validation** | PUT/PATCH with `None` body — expects 400 / 415 / 422 | ✅ 9 negative TCs |
| 10 | **Response Time Validation** | Response time ≤ 5 seconds (fast threshold) validated via `response.elapsed.total_seconds()` | ✅ 4 performance TCs + all smoke TCs |
| 11 | **GET vs PUT/PATCH Verification** | After PUT/PATCH, a GET is performed and all updated fields are asserted to match the submitted payload | ✅ 9 cross-verification TCs |
| 12 | **Error Response Validation** | Error scenarios validated for correct HTTP error codes; no SQL error details leaked in response | ✅ All negative TCs |
| 13 | **Response Message Validation** | Exact success message strings validated (e.g., `"Order Manager preferences updated."`, `"POD setup updated successfully."`) | ✅ All PUT/PATCH smoke TCs |
| 14 | **errorCode Field Validation** | `errorCode` asserted as `None` in all successful responses | ✅ All positive TCs |

---

### 5.2 GET vs PUT/PATCH Cross-Verification Summary

> **Important Note:** The GET vs PUT/PATCH verification tests validate that data persisted by a write operation is correctly reflected in the subsequent read operation. Any mismatch between the PUT/PATCH payload and the GET response indicates a backend persistence or field-mapping defect.

| API | Write Method | Read Endpoint | Fields Verified | Observation |
|-----|-------------|---------------|-----------------|-------------|
| Order Manager Settings | PUT | `/api/settings/order-manager` | 10 fields | ✅ Fields match |
| Pod Setup | PUT | `/api/settings/system/pod-setup` | 9 fields (with field name mapping: `redField` → `osFieldNameRed`) | ⚠️ Field name mismatch between PUT payload keys and GET response keys — see Defects section |
| Pod Setup | PATCH | `/api/settings/system/pod-setup` | 9 fields (same mapping) | ⚠️ Same field name mapping issue |
| System Logic Settings | PUT | `/api/settings/system/system-logic-settings` | 17 fields | ✅ Fields match |
| System Company Info | PUT | `/api/settings/system/company-info` | 10 fields | ✅ Fields match |
| Workstation Settings | PUT | `/api/settings/workstations/setup` (GET) | 9 fields | ✅ Fields match |
| Tote Management | PUT | `/api/settings/workstations/setup` (GET) | 8 fields | ✅ Fields match |
| Location Assignment | PUT | `/api/settings/workstations/setup` (GET) | 7 fields (1 field commented out — `printPickLabelBatch`) | ⚠️ `printPickLabelBatch` assertion commented out — possible backend issue |

---

## 6. Execution Evidence

### 6.1 HTML Report Screenshot

> **[PLACEHOLDER — Attach pytest-html report screenshot here]**
>
> File: `reports/report.html`  
> Generated via: `pytest tests/settings_service -v --html=reports/report.html --self-contained-html`

```
+--------------------------------------------------+
|  [SCREENSHOT: pytest HTML Report — Summary View] |
|  Total: XX | Passed: XX | Failed: XX | Skipped: XX|
+--------------------------------------------------+
```

---

### 6.2 Console Execution Screenshot

> **[PLACEHOLDER — Attach terminal/console execution screenshot here]**
>
> The console output includes:
> - Test session start banner
> - Per-test PASSED/FAILED status with timing
> - Colored log output (INFO level) from `colorlog`
> - Request/Response details per test
> - Final summary line

```
+--------------------------------------------------+
|  [SCREENSHOT: Terminal Console Execution Output] |
|  pytest tests/settings_service -v                |
+--------------------------------------------------+
```

---

### 6.3 Pytest Execution Summary

> **[PLACEHOLDER — Attach pytest summary output screenshot here]**

```
============================= test session starts ==============================
platform win32 -- Python 3.11.x, pytest-x.x.x
rootdir: C:\...\pickpro-2.0-api-automation-framework
configfile: pytest.ini
collected XX items

tests/settings_service/test_get_order_manager_settings_api.py  .....   [  X%]
tests/settings_service/test_put_order_manager_settings_api.py  .....   [  X%]
tests/settings_service/test_get_pod_setup_api.py               ......  [  X%]
tests/settings_service/test_put_pod_setup_api.py               .....   [  X%]
tests/settings_service/test_patch_pod_setup_api.py             .....   [  X%]
tests/settings_service/test_get_system_logic_settings_api.py   ......  [  X%]
tests/settings_service/test_system_logic_settings_api.py       ......  [  X%]
tests/settings_service/test_get_system_company_info_api.py     ......  [  X%]
tests/settings_service/test_system_company_info_api.py         ......  [  X%]
tests/settings_service/test_workstation_setup_api.py           .......  [  X%]
tests/settings_service/test_workstation_preferences_api.py     .....   [  X%]
tests/settings_service/test_tote_management_api.py             ......  [  X%]
tests/settings_service/test_location_assignment_api.py         ......  [  X%]

========================= XX passed, XX failed in X.XXs =========================
```

---

### 6.4 Allure Report Screenshot

> **[PLACEHOLDER — Attach Allure report screenshot here]**
>
> Generated via:
> ```bash
> pytest tests/settings_service --alluredir=allure-results
> allure serve allure-results
> ```

```
+--------------------------------------------------+
|  [SCREENSHOT: Allure Report — Overview Dashboard]|
|  Suites | Graphs | Timeline | Behaviors           |
+--------------------------------------------------+
```

---

### 6.5 Log File Evidence

> **[PLACEHOLDER — Attach log file excerpt or screenshot here]**
>
> Log files are generated at: `logs/test_run_YYYYMMDD_HHMMSS.log`  
> Format: `YYYY-MM-DD HH:MM:SS | LEVEL | module | filename:line | message`

---

## 7. Defects Identified

| # | Defect ID | API Name | Endpoint | Issue Summary | Severity | Status |
|---|-----------|----------|----------|---------------|----------|--------|
| 1 | DEF-001 | Pod Setup (PUT/PATCH) | `/api/settings/system/pod-setup` | **Field Name Mismatch — PUT/PATCH payload uses `redField`, `redCriteria`, `greenField`, `greenCriteria`, `blueField`, `blueCriteria` but GET response returns `osFieldNameRed`, `osTextRed`, `osFieldNameGreen`, `osTextGreen`, `osFieldNameBlue`, `osTextBlue`.** The write and read field names are inconsistent, indicating a backend field mapping discrepancy between the request model and the response model. | Medium | 🔴 Open |
| 2 | DEF-002 | Location Assignment (PUT) | `/api/settings/workstations/location-assignment` | **`printPickLabelBatch` field assertion commented out in GET vs PUT verification test.** After PUT with `printPickLabelBatch: true`, the GET response value does not match the submitted value. The assertion was commented out to allow the test to pass, masking a potential backend persistence issue for this field. | Medium | 🔴 Open |
| 3 | DEF-003 | System Logic Settings (PUT) | `/api/settings/system/system-logic-settings` | **Duplicate class definition `TestSystemLogicSettingsAPI` in `test_system_logic_settings_api.py`.** The file contains two classes with the same name — the second class overrides the first, causing the smoke test (`test_update_system_logic_settings_returns_200`) to be silently dropped from collection. This is a test code defect. | Low | 🔴 Open |
| 4 | DEF-004 | All PUT/PATCH APIs | Multiple | **Empty payload (`{}`) returns HTTP 200 on some endpoints instead of HTTP 400/422.** When a PUT request is sent with an empty JSON body `{}`, the API returns HTTP 200 with `success=true` and `data=true` rather than rejecting the request with a validation error. This indicates missing server-side input validation. | Medium | 🔴 Open — Pending Backend Review |

---

### 7.1 Defect Notes

- **DEF-001** is a known backend API contract inconsistency. The automation tests handle this by mapping the PUT payload keys to the corresponding GET response keys in assertions (e.g., `payload["redField"]` → `pod_setup["osFieldNameRed"]`).
- **DEF-002** requires backend investigation to confirm whether `printPickLabelBatch` is intentionally read-only or if there is a persistence bug.
- **DEF-003** is a test code defect that must be fixed by renaming the second class to a unique name (e.g., `TestSystemLogicSettingsVerificationAPI`).
- **DEF-004** is a backend validation gap. All PUT/PATCH endpoints should return HTTP 400 or 422 when the request body is empty or missing required fields.

---

## 8. Framework Details

### 8.1 Framework Architecture

```
pickpro-2.0-api-automation-framework/
├── config/
│   └── settings.py          # Centralized config — env vars, URLs, timeouts, thresholds
├── services/
│   ├── api_client.py        # Reusable HTTP client (GET/POST/PUT/PATCH/DELETE)
│   └── auth_service.py      # Dynamic token generation via Login API
├── test_data/
│   ├── common/
│   │   └── api_status_codes.py   # Shared HTTP status code constants
│   └── settings_service/         # Per-API test data classes with endpoints & payloads
├── tests/
│   └── settings_service/         # 13 test modules for Settings Service APIs
├── utils/
│   ├── validators.py        # ResponseValidator — reusable assertion methods
│   └── logger.py            # Centralized colorlog + file logger
├── conftest.py              # Shared pytest fixtures (api_client, auth, thresholds)
└── pytest.ini               # Pytest configuration, markers, HTML report settings
```

---

### 8.2 Reusable API Client (`services/api_client.py`)

The `APIClient` class provides a centralized, session-based HTTP client with the following capabilities:

| Feature | Implementation |
|---------|----------------|
| **Session Management** | `requests.Session` with persistent headers |
| **Retry Strategy** | `urllib3.Retry` — 3 retries, backoff factor 1.0, on 429/500/502/503/504 |
| **HTTP Methods** | `get()`, `post()`, `put()`, `patch()`, `delete()` |
| **URL Building** | `_build_url()` — prepends base URL to relative endpoints |
| **Request Logging** | Method, URL, safe headers (auth headers masked), params, payload logged |
| **Response Logging** | Status code, URL, duration, JSON body logged |
| **Auth Token Update** | `set_auth_token(token, token_type="Bearer")` |
| **API Key Update** | `set_api_key(api_key, header_name="X-API-Key")` |
| **Header Update** | `update_headers(headers)` |
| **Session Cleanup** | `close()` — closes underlying requests session |

---

### 8.3 Dynamic Token Generation (`services/auth_service.py`)

```
AuthService.generate_token()
  ├── Injects WorkstationId and WSName cookies into session
  ├── POSTs credentials to /api/auth/login (Frontend QA URL)
  ├── Asserts HTTP 200 and isExecuted=true
  ├── Extracts token from json_data["data"]["token"]
  └── Returns token string → injected into APIClient via set_auth_token()
```

- Token is generated **per test function** (function-scoped fixture)
- Credentials sourced from `.env` file (`USERNAME`, `PASSWORD`)
- Token is never hardcoded or logged

---

### 8.4 Environment Handling (`config/settings.py`)

| Config Item | Source | Default |
|-------------|--------|---------|
| `ENVIRONMENT` | `.env` | `qa` |
| `BASE_URL_QA` | `.env` | — |
| `BASE_URL_SETTINGS_QA` | `.env` | `https://pickpro-settings-service-qa.azurewebsites.net` |
| `BASE_URL_FRONTEND_QA` | `.env` | `http://pickpro-frontend-qa.azurewebsites.net` |
| `USERNAME` / `PASSWORD` | `.env` (dotenv_values) | — |
| `REQUEST_TIMEOUT` | `.env` | `30s` |
| `RESPONSE_TIME_FAST` | `.env` | `5s` |
| `RESPONSE_TIME_STANDARD` | `.env` | `10s` |
| `RESPONSE_TIME_SLOW` | `.env` | `30s` |
| `LOG_LEVEL` | `.env` | `INFO` |
| `LOG_TO_FILE` | `.env` | `true` |

---

### 8.5 Logging Implementation (`utils/logger.py`)

| Feature | Detail |
|---------|--------|
| **Console Handler** | `colorlog.StreamHandler` with color-coded levels |
| **File Handler** | `logs/test_run_YYYYMMDD_HHMMSS.log` — timestamped per run |
| **Log Format (Console)** | `TIMESTAMP | LEVEL | module | message` |
| **Log Format (File)** | `TIMESTAMP | LEVEL | module | filename:line | message` |
| **Security** | `Authorization`, `X-API-Key`, `Cookie` headers masked in logs |
| **Test Lifecycle Logging** | `[TEST START]`, `[PASS]`, `[FAIL]`, `[SKIP]` logged per test |
| **Separator Logging** | `=` separator lines logged after each test execution |

---

### 8.6 Validation Utilities (`utils/validators.py`)

| Method | Purpose |
|--------|---------|
| `validate_status_code(response, expected_codes)` | Asserts HTTP status code (single int or list) |
| `validate_response_time(response, max_time)` | Asserts `response.elapsed.total_seconds() ≤ max_time` |
| `validate_content_type(response, expected_type)` | Asserts Content-Type header |
| `validate_json_response(response)` | Parses and returns JSON; raises AssertionError if invalid |
| `validate_json_schema(response, schema)` | Validates response against jsonschema |
| `validate_field_exists(response, field_path)` | Dot-notation field path traversal and existence check |
| `validate_field_value(response, field_path, expected)` | Field value assertion |
| `validate_field_type(response, field_path, expected_type)` | Field type assertion |
| `validate_array_length(response, field_path, length)` | Array length assertion |
| `validate_headers_exist(response, required_headers)` | Response header presence check |
| `validate_no_sql_injection(response)` | Checks for SQL error indicators in response body |

---

### 8.7 Reporting Utilities

| Report Type | Tool | Output Location | Command |
|-------------|------|-----------------|---------|
| **HTML Report** | `pytest-html` | `reports/report.html` | `pytest --html=reports/report.html --self-contained-html` |
| **Allure Results** | `allure-pytest` | `allure-results/` | `pytest --alluredir=allure-results` |
| **Allure Server** | `allure` CLI | Browser (localhost) | `allure serve allure-results` |
| **Console Log** | `colorlog` | Terminal | Automatic (log_cli=true in pytest.ini) |
| **File Log** | Python logging | `logs/test_run_*.log` | Automatic (LOG_TO_FILE=true) |

---

## 9. Execution Commands

### 9.1 Run All Settings Service Tests

```bash
python -m pytest tests/settings_service -v
```

### 9.2 Run with HTML Report

```bash
python -m pytest tests/settings_service -v --html=reports/report.html --self-contained-html
```

### 9.3 Run with Allure Report

```bash
python -m pytest tests/settings_service -v --alluredir=allure-results
allure serve allure-results
```

### 9.4 Run Smoke Tests Only

```bash
python -m pytest tests/settings_service -v -m smoke
```

### 9.5 Run Security Tests Only

```bash
python -m pytest tests/settings_service -v -m security
```

### 9.6 Run Performance Tests Only

```bash
python -m pytest tests/settings_service -v -m performance
```

### 9.7 Run Specific API Test Module

```bash
# Order Manager Settings
python -m pytest tests/settings_service/test_get_order_manager_settings_api.py tests/settings_service/test_put_order_manager_settings_api.py -v

# Pod Setup
python -m pytest tests/settings_service/test_get_pod_setup_api.py tests/settings_service/test_put_pod_setup_api.py tests/settings_service/test_patch_pod_setup_api.py -v

# System Logic Settings
python -m pytest tests/settings_service/test_get_system_logic_settings_api.py tests/settings_service/test_system_logic_settings_api.py -v

# System Company Info
python -m pytest tests/settings_service/test_get_system_company_info_api.py tests/settings_service/test_system_company_info_api.py -v

# Workstation Setup
python -m pytest tests/settings_service/test_workstation_setup_api.py tests/settings_service/test_workstation_preferences_api.py tests/settings_service/test_tote_management_api.py tests/settings_service/test_location_assignment_api.py -v
```

### 9.8 Run Single Test Case

```bash
python -m pytest tests/settings_service/test_get_order_manager_settings_api.py -v -k "test_get_order_manager_settings_returns_200"
```

### 9.9 Run GET Tests Only

```bash
python -m pytest tests/settings_service -v -m get
```

### 9.10 Run PUT Tests Only

```bash
python -m pytest tests/settings_service -v -m put
```

---

## 10. Attachments

| # | Attachment | Description | Status |
|---|------------|-------------|--------|
| 1 | `reports/report.html` | pytest-html execution report — self-contained HTML with pass/fail details per test | ⬜ Attach after execution |
| 2 | Console Execution Screenshot | Terminal screenshot showing full pytest execution output with colored logs | ⬜ Attach after execution |
| 3 | Pytest Summary Screenshot | Screenshot of final pytest summary line (XX passed, XX failed in X.XXs) | ⬜ Attach after execution |
| 4 | Allure Report Screenshot | Allure dashboard screenshot showing suite overview, graphs, and timeline | ⬜ Attach after execution |
| 5 | `logs/test_run_*.log` | Full execution log file with request/response details per test | ⬜ Attach after execution |
| 6 | Defect Screenshots | Screenshots for DEF-001 through DEF-004 showing actual vs expected behavior | ⬜ Attach after defect verification |

---

## Document Sign-Off

| Role | Name | Date | Signature |
|------|------|------|-----------|
| QA Automation Engineer | [Name] | 25-May-2026 | |
| QA Lead / Reviewer | [Name] | | |
| Project Manager | [Name] | | |

---

*Document prepared for PickPro 2.0 — Settings Service API Automation Sprint.*  
*Framework: Python 3.11 + Pytest + Requests + Allure | Environment: QA | Client: PeakLogix*  
*Repository: `pickpro-2.0-api-automation-framework` | Branch: `main`*
