# TASK: XFAIL Defect Revalidation Against Latest RC Backend

## Objective

Review all currently active XFAIL test cases, compare their known defects against the latest RC backend source code, and determine whether the developer has already implemented fixes.

Create a new Markdown report containing detailed findings, backend code comparisons, test execution evidence, and recommended next actions.

**This task is investigation and reporting only. Do not modify automation tests or backend code.**

## 1. Input Files

Use the following existing reports:

- `reports/xfail-deselected-detailed-analysis.md`
- `reports/xfail-deselected-summary.html`

Review the analysis script:

- `scripts/analyze_xfails_deselected.py`

Also review:

- Latest available pytest regression results and JUnit/HTML artifacts
- Relevant automation test files
- Existing XFAIL decorators and defect references
- Backend service repositories currently checked out locally

Backend repositories include:

- InventoryService
- OrderService
- SettingsService
- peaklogix-core-service
- peaklogix-tenant-onboarding-service

Locate the relevant source for BulkPro and Employee where available.

Use the locally checked-out backend RC source as the comparison baseline. Record the actual branch name and commit SHA for each backend repository. Do not assume the local checkout is the newest remote RC commit.

Do not pull, checkout, merge, or modify backend repositories.

## 2. Reconcile Existing XFAIL and Deselected Counts

The previous report identified:

- 35 active XFAIL entries
- 2 resolved XPASS entries
- 44 deselected pytest items
- Approximately 171 API tests allegedly missing the `api` marker

The previous full regression reported:

- 37 XFAIL
- 0 XPASS
- 44 deselected

Investigate the differences.

Use pytest collection-only where required.

Determine:

1. Exact number of currently XFAIL-marked test functions.
2. Exact number of XFAIL outcomes in the latest execution.
3. Whether the 2 resolved Tenant tests still have XFAIL decorators.
4. Whether any XFAIL test was excluded from the previous report.
5. Whether the 171 allegedly unmarked API tests were actually deselected.
6. Whether the 44 deselected items are intentional.
7. Whether any source-analysis logic is double-counting or misclassifying tests.

**Do not add or remove pytest markers.**

Explain all count differences in the new report.

## 3. Review All Active XFAIL Tests

For every active XFAIL test, capture:

- Service/module
- Test case title
- Test function and file path
- API method and endpoint
- Request path/query parameters
- Request JSON body, with credentials and secrets redacted
- Expected HTTP status and response
- Previously observed actual response
- XFAIL reason and associated defect ID
- Original root cause
- Backend controller/service/repository method
- Latest backend implementation findings
- Whether the relevant backend logic has changed
- Evidence of a possible developer fix
- Current execution status, if verified
- Recommended action

Group findings by:

1. BulkPro
2. Employee
3. Inventory
4. Order
5. Settings
6. Tenant

## 4. Compare With Latest Backend RC Code

For each XFAIL, trace the relevant backend implementation.

Review:

- Controller
- Service/business logic
- Repository/database operations
- Validation logic
- Authentication/authorization logic
- Request and response contracts

Where possible, compare the current RC implementation with the earlier implementation that caused the XFAIL.

Use Git history or diffs when available.

For each defect, answer:

**A. Was the relevant backend code modified?**

Provide:

- File path
- Method name
- Relevant line numbers
- Commit SHA, if identifiable
- Summary of changes

**B. Does the modification address the original defect?**

Classify:

- Likely fixed — requires test confirmation
- No relevant fix found
- Partially fixed
- Backend contract intentionally changed
- Unable to determine

**C. Is the existing automation assertion still correct?**

Compare it with the current Swagger/OpenAPI contract.

Do not automatically change assertions to match current implementation if doing so would hide a defect.

Do not claim a developer fix based only on an HTTP 200 response.

## 5. High-Priority Targeted Validation

Prioritize the following defect categories:

### Priority 1 — Security

Inventory:

`test_get_lookup_warehouses_without_auth_returns_401`

Verify whether the API now rejects unauthenticated requests correctly.

### Priority 2 — Backend HTTP 500

Inventory ScanCodeType tests.

Employee:

`test_clone_group_permissions_returns_200`

`test_clone_group_permissions_is_publicly_accessible`

BulkPro workstation/application invalid-ID behavior.

### Priority 3 — Tenant CD-002

Review remaining Tenant scoping XFAIL tests.

Confirm whether the backend fix for Tenant GET and PUT also addresses the remaining scoping scenarios.

### Priority 4 — Settings persistence

Verify whether PUT/PATCH values now persist and can be retrieved through GET.

### Priority 5 — Order filtering and pagination

Verify whether filters, pagination, and sorting now work according to the API contract.

### Execution Rules

First perform static backend code comparison for ALL active XFAIL tests.

Then select a maximum of **5 high-priority test cases** for targeted execution.

Run each selected test by exact pytest node ID, preserving its existing XFAIL marker.

Use a pytest invocation that displays XFAIL/XPASS details.

Do not execute any test that can mutate shared QA data unless its prerequisites and cleanup have been reviewed and are safe.

Do not execute authentication-negative or security tests with real secrets in logs.

If an execution requires special test data, infrastructure, or destructive cleanup, mark it as blocked from validation and explain why.

Do not run the full regression.

Do not execute more than 5 tests without explicit approval.

## 6. XFAIL and XPASS Interpretation

Apply the following rules:

**XFAIL**

The known failure still occurs.

Do not automatically classify it as a backend defect without reviewing the evidence.

**XPASS**

The test passed despite having an XFAIL marker.

This is a candidate for marker removal, not automatic proof that every related defect scenario is fixed.

**SKIPPED**

The test did not execute normally.

Do not classify it as fixed or failing.

**FAILED**

The test produced an unexpected failure. Investigate whether it is due to the backend, automation, test data, or environment.

**PASSED**

A test without an XFAIL marker passed normally.

Keep execution status separate from canonical API coverage.

## 7. Generate New Markdown Report

Create:

`reports/xfail-backend-rc-revalidation.md`

Use this structure:

### Section 1 — Executive Summary

- Total active XFAIL tests
- Total XFAIL tests reviewed
- Total backend fixes suspected
- Total confirmed fixed by execution
- Total still failing
- Total partially fixed
- Total requiring further investigation
- Total deselected tests
- Exact source and execution count reconciliation

### Section 2 — Service-Wise Defect Summary

| Service | XFAIL Count | Backend Changed | Likely Fixed | Still Failing | Not Verified |
|---|---:|---:|---:|---:|---:|

### Section 3 — Detailed XFAIL Analysis

For every test:

**Test Title:**

**Test File and Function:**

**API Endpoint:**

**Defect ID:**

**Request Body / Parameters:**

**Expected Response:**

**Previous Actual Response:**

**Backend Code Comparison:**

**Developer Fix Evidence:**

**Latest Execution Evidence:**

**Current Status:**

**Recommended Action:**

### Section 4 — Confirmed or Potentially Resolved Defects

For each candidate:

- Original defect
- Relevant backend code change
- Test execution result
- Whether XFAIL marker removal is recommended
- Whether additional related scenarios require verification

### Section 5 — Defects Still Open

Include all defects with evidence that the incorrect behavior persists.

### Section 6 — Deselected Test Reconciliation

Explain the 44 deselected items and the reported 171 API tests with missing markers.

Distinguish:

- Actually deselected
- Selected by pytest
- Intentionally excluded
- Unexpectedly excluded
- Not verified

### Section 7 — Recommended Fixes

Separate recommendations into:

- Backend fixes
- Automation/test-data fixes
- XFAIL marker removals
- Pytest marker corrections
- Further investigation

### Section 8 — Next Targeted Test Execution Plan

Provide exact pytest commands for the remaining candidates.

Group related tests into small batches.

Do not execute these additional batches automatically.

## 8. Strict Restrictions

DO NOT:

- Run full API regression
- Modify backend code
- Modify existing automation tests
- Remove XFAIL decorators
- Add pytest markers
- Update canonical coverage
- Change Git branches
- Pull backend repositories
- Commit or push changes
- Modify `.github/workflows/`
- Modify the previous reports

You may create only the new Markdown report.

If evidence is unavailable, write "Not verified" rather than guessing.

## 9. Final Response

After completing the task, provide:

1. New Markdown report path.
2. Corrected active XFAIL count.
3. Explanation of the 35 versus 37 discrepancy.
4. Explanation of the 44 versus 171 deselection discrepancy.
5. Number of backend fixes potentially identified.
6. Results of the maximum 5 targeted tests.
7. List of confirmed fixes, if any.
8. Remaining issues and recommended next actions.

**STOP after generating the report. Wait for approval before making code or marker changes.**