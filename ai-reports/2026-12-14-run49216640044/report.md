# Automation test report (qa)

| | |
|---|---|
| **Branch** | ai-test-updates-2026-12-13 |
| **Pull request (QA tests)** | none found (branch pushed without a pull request) |
| **Head commit (QA push)** | [`aa24226a`](https://github.com/madhukiranbn/api-automation-sample/commit/aa24226a46d3d7d222b5e2a89a4c59a0fe2d2aef) |
| **Pushed / triggered by (QA)** | madhukiranbn |
| **Trigger** | push of test changes |
| **Generated (UTC)** | 2026-12-14 05:04 |
| **Run** | https://github.com/madhukiranbn/api-automation-sample/actions/runs/49216640044 |

## Developer change under test (code commits and pull requests analysed)

_Not available: no analysis record was found for this branch (the branch name must be `ai/test-updates-YYYY-MM-DD` matching the analysis date), or this is a baseline run._

## Test-change push by QA (commits on this branch not on Development)

_No commits ahead of Development (baseline run)._

## Summary

| Total | Passed | Failed | Skipped | Duration | **Failed in AI-modified tests** |
|---|---|---|---|---|---|
| 305 | 0 | 295 | 10 | 14.93s | **18** |

## AI-modified test files

- `tests/tenant_service/test_approve_tenant_api.py`
- `tests/tenant_service/test_tenant_audit_logs_api.py`

## :rotating_light: Failures likely caused by AI-generated updates (review first)

- **tests.tenant_service.test_approve_tenant_api.TestApproveTenantAPI.test_approve_tenant_returns_200** (0.19s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_approve_tenant_api.py:56: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_approve_tenant_api.TestApproveTenantAPI.test_approve_tenant_response_fields** (0.09s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_approve_tenant_api.py:56: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_approve_tenant_api.TestApproveTenantAPI.test_approve_tenant_status_changes_to_approved** (0.15s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_approve_tenant_api.py:56: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_approve_tenant_api.TestApproveTenantAPI.test_approve_tenant_with_null_notes_returns_200** (0.09s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_approve_tenant_api.py:56: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_approve_tenant_api.TestApproveTenantAPI.test_approve_tenant_nonexistent_returns_400_or_404** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_approve_tenant_api.py:56: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_approve_tenant_api.TestApproveTenantAPI.test_approve_tenant_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_approve_tenant_api.py:283: in test_approve_tenant_without_token_returns_401
      response = client.post(url, json=payload)
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI.test_get_audit_logs_returns_200** (0.10s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_audit_logs_api.py:89: in audit_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI.test_get_audit_logs_response_envelope_fields** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_audit_logs_api.py:89: in audit_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI.test_get_audit_logs_paged_result_structure** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_audit_logs_api.py:89: in audit_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI.test_get_audit_logs_item_schema_when_non_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_audit_logs_api.py:89: in audit_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI.test_get_audit_logs_page_size_1_returns_at_most_1_item** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_audit_logs_api.py:89: in audit_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI.test_get_audit_logs_high_page_returns_empty_list** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_audit_logs_api.py:89: in audit_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI.test_get_audit_logs_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_audit_logs_api.py:366: in test_get_audit_logs_without_token_returns_401
      response = client.get(
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsByRequestAPI.test_get_audit_logs_by_request_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_audit_logs_api.py:89: in audit_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsByRequestAPI.test_get_audit_logs_by_request_response_envelope** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_audit_logs_api.py:89: in audit_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsByRequestAPI.test_get_audit_logs_by_request_item_schema_when_non_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_audit_logs_api.py:89: in audit_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsByRequestAPI.test_get_audit_logs_by_request_nonexistent_returns_empty_list** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_audit_logs_api.py:89: in audit_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsByRequestAPI.test_get_audit_logs_by_request_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_audit_logs_api.py:584: in test_get_audit_logs_by_request_without_token_returns_401
      response = client.get(url)
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

## Other failures (possible regressions or pre-existing)

- **tests.tenant_service.test_cancel_tenant_api.TestCancelTenantAPI.test_cancel_tenant_returns_200** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_cancel_tenant_api.py:60: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_cancel_tenant_api.TestCancelTenantAPI.test_cancel_tenant_response_fields** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_cancel_tenant_api.py:60: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_cancel_tenant_api.TestCancelTenantAPI.test_cancel_tenant_status_changes_to_cancelled** (0.05s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_cancel_tenant_api.py:60: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_cancel_tenant_api.TestCancelTenantAPI.test_cancel_tenant_response_id_matches_request_number** (0.09s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_cancel_tenant_api.py:60: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_cancel_tenant_api.TestCancelTenantAPI.test_cancel_tenant_nonexistent_returns_404** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_cancel_tenant_api.py:60: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_cancel_tenant_api.TestCancelTenantAPI.test_cancel_tenant_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_cancel_tenant_api.py:265: in test_cancel_tenant_without_token_returns_401
      response = client.post(url, json=payload)
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI.test_create_tenant_returns_201** (0.20s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_create_tenant_api.py:69: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI.test_create_tenant_without_tenant_code_returns_201** (0.18s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_create_tenant_api.py:69: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI.test_create_tenant_response_contains_expected_fields** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_create_tenant_api.py:69: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI.test_create_tenant_location_header_present** (0.18s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_create_tenant_api.py:69: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI.test_create_tenant_duplicate_code_returns_400** (0.10s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_create_tenant_api.py:69: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI.test_create_tenant_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_create_tenant_api.py:434: in test_create_tenant_without_token_returns_401
      response = client.post(
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI.test_create_tenant_cleanup_verified** (0.13s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_create_tenant_api.py:69: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_create_tenant_draft_api.TestCreateTenantDraftAPI.test_create_draft_returns_201** (0.10s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_create_tenant_draft_api.py:54: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_create_tenant_draft_api.TestCreateTenantDraftAPI.test_create_draft_with_empty_body_returns_201** (0.16s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_create_tenant_draft_api.py:54: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_create_tenant_draft_api.TestCreateTenantDraftAPI.test_create_draft_response_has_draft_status** (0.10s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_create_tenant_draft_api.py:54: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_create_tenant_draft_api.TestCreateTenantDraftAPI.test_create_draft_location_header_present** (0.13s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_create_tenant_draft_api.py:54: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_create_tenant_draft_api.TestCreateTenantDraftAPI.test_create_draft_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_create_tenant_draft_api.py:269: in test_create_draft_without_token_returns_401
      response = client.post(
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_create_tenant_draft_api.TestCreateTenantDraftAPI.test_create_draft_cleanup_verified** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_create_tenant_draft_api.py:54: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_delete_tenant_api.TestDeleteTenantAPI.test_delete_tenant_nonexistent_guid_returns_404** (0.09s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_delete_tenant_api.py:82: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_delete_tenant_api.TestDeleteTenantAPI.test_delete_tenant_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_delete_tenant_api.py:345: in test_delete_tenant_without_token_returns_401
      response = client.delete(url)
  services/api_client.py:491: in delete
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_get_tenant_by_id_api.TestGetTenantByIdAPI.test_get_tenant_by_id_nonexistent_guid_returns_404** (0.10s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenant_by_id_api.py:84: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenant_by_id_api.TestGetTenantByIdAPI.test_get_tenant_by_id_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_get_tenant_by_id_api.py:339: in test_get_tenant_by_id_without_token_returns_401
      response = client.get(f"/api/tenants/{TenantsTestData.NON_EXISTENT_GUID}")
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_get_tenant_by_request_number_api.TestGetTenantByRequestNumberAPI.test_get_tenant_by_request_number_returns_200** (0.09s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenant_by_request_number_api.py:59: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenant_by_request_number_api.TestGetTenantByRequestNumberAPI.test_get_tenant_by_request_number_response_fields** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenant_by_request_number_api.py:59: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenant_by_request_number_api.TestGetTenantByRequestNumberAPI.test_get_tenant_by_request_number_returns_correct_id** (0.09s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenant_by_request_number_api.py:59: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenant_by_request_number_api.TestGetTenantByRequestNumberAPI.test_get_tenant_by_request_number_nonexistent_returns_404** (0.15s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenant_by_request_number_api.py:59: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenant_by_request_number_api.TestGetTenantByRequestNumberAPI.test_get_tenant_by_request_number_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_get_tenant_by_request_number_api.py:254: in test_get_tenant_by_request_number_without_token_returns_401
      response = client.get(url)
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_get_tenant_status_api.TestGetTenantStatusAPI.test_get_tenant_status_returns_200** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenant_status_api.py:53: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenant_status_api.TestGetTenantStatusAPI.test_get_tenant_status_response_fields** (0.17s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenant_status_api.py:53: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenant_status_api.TestGetTenantStatusAPI.test_get_tenant_status_returns_draft_for_new_tenant** (0.12s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenant_status_api.py:53: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenant_status_api.TestGetTenantStatusAPI.test_get_tenant_status_nonexistent_returns_404** (0.17s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenant_status_api.py:53: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenant_status_api.TestGetTenantStatusAPI.test_get_tenant_status_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_get_tenant_status_api.py:243: in test_get_tenant_status_without_token_returns_401
      response = client.get(url)
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_returns_200** (0.10s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenants_api.py:62: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_response_envelope_fields** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenants_api.py:62: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_data_is_array** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenants_api.py:62: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_get_tenants_api.py:217: in test_get_tenants_without_token_returns_401
      response = client.get(
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_with_page_size_1_returns_at_most_1_item** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenants_api.py:62: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_with_status_filter_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenants_api.py:62: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_with_on_hold_status_filter_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenants_api.py:62: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_with_sort_params_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenants_api.py:62: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_with_filter_tenant_name_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenants_api.py:62: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_with_search_term_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenants_api.py:62: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_pagination_page_and_total_pages_consistent** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenants_api.py:62: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_pagination_respects_page_size_25** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenants_api.py:62: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_empty_page_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenants_api.py:62: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI.test_get_tenants_item_schema** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_get_tenants_api.py:62: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_hold_tenant_api.TestHoldTenantAPI.test_hold_tenant_returns_200** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_hold_tenant_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_hold_tenant_api.TestHoldTenantAPI.test_hold_tenant_response_fields** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_hold_tenant_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_hold_tenant_api.TestHoldTenantAPI.test_hold_tenant_status_changes_to_on_hold** (0.85s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_hold_tenant_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_hold_tenant_api.TestHoldTenantAPI.test_hold_tenant_nonexistent_returns_404** (0.09s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_hold_tenant_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_hold_tenant_api.TestHoldTenantAPI.test_hold_tenant_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_hold_tenant_api.py:253: in test_hold_tenant_without_token_returns_401
      response = client.post(url, json=payload)
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI.test_get_import_definitions_returns_200** (0.11s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI.test_get_import_definitions_response_envelope** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI.test_get_import_definitions_data_is_paged_result** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI.test_get_import_definitions_item_schema_when_non_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI.test_get_import_definitions_page_size_1_returns_at_most_1_item** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI.test_get_import_definitions_search_nonexistent_returns_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI.test_get_import_definitions_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_import_definitions_get_api.py:384: in test_get_import_definitions_without_token_returns_401
      response = client.get(
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsSummaryAPI.test_get_import_definitions_summary_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsSummaryAPI.test_get_import_definitions_summary_response_envelope** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsSummaryAPI.test_get_import_definitions_summary_data_fields** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsSummaryAPI.test_get_import_definitions_summary_counts_are_non_negative** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsSummaryAPI.test_get_import_definitions_summary_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_import_definitions_get_api.py:557: in test_get_import_definitions_summary_without_token_returns_401
      response = client.get(ImportDefinitionsTestData.ENDPOINT_SUMMARY)
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionByIdAPI.test_get_import_definition_byid_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionByIdAPI.test_get_import_definition_byid_response_envelope** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionByIdAPI.test_get_import_definition_byid_data_fields** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionByIdAPI.test_get_import_definition_byid_nonexistent_returns_404** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_get_api.py:97: in imp_def_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionByIdAPI.test_get_import_definition_byid_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_import_definitions_get_api.py:777: in test_get_import_definition_byid_without_token_returns_401
      response = client.get(
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestSaveDraftImportDefinitionAPI.test_save_draft_returns_200** (0.23s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestSaveDraftImportDefinitionAPI.test_save_draft_response_envelope** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestSaveDraftImportDefinitionAPI.test_save_draft_status_remains_draft** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestSaveDraftImportDefinitionAPI.test_save_draft_nonexistent_id_returns_404** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestSaveDraftImportDefinitionAPI.test_save_draft_without_token_returns_401** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestPublishImportDefinitionAPI.test_publish_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestPublishImportDefinitionAPI.test_publish_response_status_is_active** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestPublishImportDefinitionAPI.test_publish_persists_via_get** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestPublishImportDefinitionAPI.test_publish_validation_fails_returns_400** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestPublishImportDefinitionAPI.test_publish_nonexistent_id_returns_404** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestPublishImportDefinitionAPI.test_publish_without_token_returns_401** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestDisableImportDefinitionAPI.test_disable_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestDisableImportDefinitionAPI.test_disable_response_status_is_disabled** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestDisableImportDefinitionAPI.test_disable_persists_via_get** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestDisableImportDefinitionAPI.test_disable_non_active_returns_400** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestDisableImportDefinitionAPI.test_disable_nonexistent_id_returns_404** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestDisableImportDefinitionAPI.test_disable_without_token_returns_401** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestEnableImportDefinitionAPI.test_enable_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestEnableImportDefinitionAPI.test_enable_response_status_is_active** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestEnableImportDefinitionAPI.test_enable_non_disabled_returns_400** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestEnableImportDefinitionAPI.test_enable_nonexistent_id_returns_404** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestEnableImportDefinitionAPI.test_enable_without_token_returns_401** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestArchiveImportDefinitionAPI.test_archive_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestArchiveImportDefinitionAPI.test_archive_response_status_is_archived** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestArchiveImportDefinitionAPI.test_archive_delete_fails_on_archived** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestArchiveImportDefinitionAPI.test_archive_draft_returns_400** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestArchiveImportDefinitionAPI.test_archive_nonexistent_id_returns_404** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_lifecycle_api.TestArchiveImportDefinitionAPI.test_archive_without_token_returns_401** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_lifecycle_api.py:114: in lc_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI.test_post_import_definition_returns_201** (0.17s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI.test_post_import_definition_response_envelope** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI.test_post_import_definition_data_fields** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI.test_post_import_definition_status_is_draft** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI.test_post_import_definition_persists_via_get** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI.test_post_import_definition_invalid_import_type_id_returns_error** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI.test_post_import_definition_missing_tenant_id_uses_null_guid** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI.test_post_import_definition_without_token_returns_401** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestPatchImportDefinitionsAPI.test_patch_import_definition_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestPatchImportDefinitionsAPI.test_patch_import_definition_response_envelope** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestPatchImportDefinitionsAPI.test_patch_import_definition_name_persists_via_get** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestPatchImportDefinitionsAPI.test_patch_import_definition_nonexistent_id_returns_404** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestPatchImportDefinitionsAPI.test_patch_import_definition_without_token_returns_401** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestDeleteImportDefinitionsAPI.test_delete_import_definition_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestDeleteImportDefinitionsAPI.test_delete_import_definition_response_success_true** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestDeleteImportDefinitionsAPI.test_delete_import_definition_not_accessible_after_delete** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestDeleteImportDefinitionsAPI.test_delete_import_definition_nonexistent_id_returns_404** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_mutations_api.TestDeleteImportDefinitionsAPI.test_delete_import_definition_without_token_returns_401** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_mutations_api.py:120: in imp_mut_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTenantsAPI.test_get_reference_tenants_returns_200** (0.17s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTenantsAPI.test_get_reference_tenants_response_envelope_and_success** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTenantsAPI.test_get_reference_tenants_data_is_list** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTenantsAPI.test_get_reference_tenants_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_import_definitions_reference_api.py:239: in test_get_reference_tenants_without_token_returns_401
      response = client.get(
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceImportTypesAPI.test_get_reference_import_types_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceImportTypesAPI.test_get_reference_import_types_response_envelope_and_success** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceImportTypesAPI.test_get_reference_import_types_item_fields_when_non_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceImportTypesAPI.test_get_reference_import_types_known_type_present_when_non_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceImportTypesAPI.test_get_reference_import_types_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_import_definitions_reference_api.py:393: in test_get_reference_import_types_without_token_returns_401
      response = client.get(
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceFormatsAPI.test_get_reference_source_formats_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceFormatsAPI.test_get_reference_source_formats_response_envelope_and_success** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceFormatsAPI.test_get_reference_source_formats_item_fields_when_non_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceFormatsAPI.test_get_reference_source_formats_known_format_present_when_non_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceFormatsAPI.test_get_reference_source_formats_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_import_definitions_reference_api.py:547: in test_get_reference_source_formats_without_token_returns_401
      response = client.get(
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceSchemasAPI.test_get_reference_source_schemas_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceSchemasAPI.test_get_reference_source_schemas_response_envelope_and_success** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceSchemasAPI.test_get_reference_source_schemas_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_import_definitions_reference_api.py:647: in test_get_reference_source_schemas_without_token_returns_401
      response = client.get(
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTargetFieldsAPI.test_get_target_fields_with_valid_int_id_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTargetFieldsAPI.test_get_target_fields_response_envelope_and_catalog_shape** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTargetFieldsAPI.test_get_target_fields_item_schema_when_non_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTargetFieldsAPI.test_get_target_fields_nonexistent_int_id_returns_404** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTargetFieldsAPI.test_get_target_fields_string_value_returns_400** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_reference_api.py:84: in ref_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTargetFieldsAPI.test_get_target_fields_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_import_definitions_reference_api.py:893: in test_get_target_fields_without_token_returns_401
      response = client.get(url)
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestCloneImportDefinitionAPI.test_clone_returns_201** (0.17s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestCloneImportDefinitionAPI.test_clone_response_is_draft_with_copy_suffix** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestCloneImportDefinitionAPI.test_clone_has_different_id_and_code** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestCloneImportDefinitionAPI.test_clone_nonexistent_id_returns_404** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestCloneImportDefinitionAPI.test_clone_without_token_returns_401** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestAutoMapImportDefinitionAPI.test_auto_map_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestAutoMapImportDefinitionAPI.test_auto_map_response_contains_expected_fields** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestAutoMapImportDefinitionAPI.test_auto_map_nonexistent_id_returns_404** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestAutoMapImportDefinitionAPI.test_auto_map_without_token_returns_401** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestRunPreviewImportDefinitionAPI.test_run_preview_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestRunPreviewImportDefinitionAPI.test_run_preview_response_contains_expected_fields** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestRunPreviewImportDefinitionAPI.test_run_preview_with_is_test_true_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestRunPreviewImportDefinitionAPI.test_run_preview_nonexistent_id_returns_404** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestRunPreviewImportDefinitionAPI.test_run_preview_without_token_returns_401** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestPublishValidationImportDefinitionAPI.test_publish_validation_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestPublishValidationImportDefinitionAPI.test_publish_validation_response_fields** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestPublishValidationImportDefinitionAPI.test_publish_validation_all_pass_for_pickpro_api_draft** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestPublishValidationImportDefinitionAPI.test_publish_validation_nonexistent_id_returns_404** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_import_definitions_utility_api.TestPublishValidationImportDefinitionAPI.test_publish_validation_without_token_returns_401** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_import_definitions_utility_api.py:115: in util_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_mark_failed_tenant_api.TestMarkFailedTenantAPI.test_mark_failed_tenant_returns_200_and_failed_status** (0.16s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_mark_failed_tenant_api.py:72: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_mark_failed_tenant_api.TestMarkFailedTenantAPI.test_mark_failed_tenant_response_contains_lifecycle_fields** (0.19s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_mark_failed_tenant_api.py:72: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_mark_failed_tenant_api.TestMarkFailedTenantAPI.test_mark_failed_tenant_nonexistent_returns_404** (0.14s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_mark_failed_tenant_api.py:72: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_mark_failed_tenant_api.TestMarkFailedTenantAPI.test_mark_failed_tenant_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_mark_failed_tenant_api.py:272: in test_mark_failed_tenant_without_token_returns_401
      response = client.post(url, json=payload)
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_mark_live_tenant_api.TestMarkLiveTenantAPI.test_mark_live_tenant_returns_200** (0.15s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_mark_live_tenant_api.py:68: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_mark_live_tenant_api.TestMarkLiveTenantAPI.test_mark_live_tenant_response_contains_lifecycle_fields** (0.13s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_mark_live_tenant_api.py:68: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_mark_live_tenant_api.TestMarkLiveTenantAPI.test_mark_live_tenant_wrong_state_returns_400** (0.19s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_mark_live_tenant_api.py:68: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_mark_live_tenant_api.TestMarkLiveTenantAPI.test_mark_live_tenant_nonexistent_returns_400** (0.12s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_mark_live_tenant_api.py:68: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_mark_live_tenant_api.TestMarkLiveTenantAPI.test_mark_live_tenant_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_mark_live_tenant_api.py:340: in test_mark_live_tenant_without_token_returns_401
      response = client.post(url)
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_mark_ready_tenant_api.TestMarkReadyTenantAPI.test_mark_ready_tenant_returns_200_and_ready_status** (0.14s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_mark_ready_tenant_api.py:66: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_mark_ready_tenant_api.TestMarkReadyTenantAPI.test_mark_ready_tenant_response_contains_lifecycle_fields** (0.15s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_mark_ready_tenant_api.py:66: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_mark_ready_tenant_api.TestMarkReadyTenantAPI.test_mark_ready_tenant_nonexistent_returns_404** (0.11s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_mark_ready_tenant_api.py:66: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_mark_ready_tenant_api.TestMarkReadyTenantAPI.test_mark_ready_tenant_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_mark_ready_tenant_api.py:262: in test_mark_ready_tenant_without_token_returns_401
      response = client.post(url)
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_prov_notes_api.TestProvNotesAPI.test_prov_notes_returns_200** (0.13s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_prov_notes_api.py:54: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_prov_notes_api.TestProvNotesAPI.test_prov_notes_response_fields** (0.34s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_prov_notes_api.py:54: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_prov_notes_api.TestProvNotesAPI.test_prov_notes_response_id_matches_request_number** (0.18s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_prov_notes_api.py:54: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_prov_notes_api.TestProvNotesAPI.test_prov_notes_with_empty_string_returns_200** (0.16s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_prov_notes_api.py:54: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_prov_notes_api.TestProvNotesAPI.test_prov_notes_nonexistent_returns_404** (0.12s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_prov_notes_api.py:54: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_prov_notes_api.TestProvNotesAPI.test_prov_notes_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_prov_notes_api.py:252: in test_prov_notes_without_token_returns_401
      response = client.patch(url, json=payload)
  services/api_client.py:476: in patch
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_provision_tenant_api.TestProvisionTenantAPI.test_provision_tenant_draft_state_returns_404** (0.20s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_provision_tenant_api.py:73: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_provision_tenant_api.TestProvisionTenantAPI.test_provision_tenant_nonexistent_returns_404** (0.14s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_provision_tenant_api.py:73: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_provision_tenant_api.TestProvisionTenantAPI.test_provision_tenant_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_provision_tenant_api.py:211: in test_provision_tenant_without_token_returns_401
      response = client.post(url, json=payload)
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_resume_tenant_api.TestResumeTenantAPI.test_resume_tenant_returns_200** (0.20s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_resume_tenant_api.py:56: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_resume_tenant_api.TestResumeTenantAPI.test_resume_tenant_response_fields** (0.31s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_resume_tenant_api.py:56: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_resume_tenant_api.TestResumeTenantAPI.test_resume_tenant_status_restores_to_previous** (0.13s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_resume_tenant_api.py:56: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_resume_tenant_api.TestResumeTenantAPI.test_resume_tenant_nonexistent_returns_404** (0.09s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_resume_tenant_api.py:56: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_resume_tenant_api.TestResumeTenantAPI.test_resume_tenant_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_resume_tenant_api.py:256: in test_resume_tenant_without_token_returns_401
      response = client.post(url, json=payload)
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_retry_tenant_api.TestRetryTenantAPI.test_retry_tenant_wrong_state_returns_404** (0.06s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_retry_tenant_api.py:58: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_retry_tenant_api.TestRetryTenantAPI.test_retry_tenant_nonexistent_returns_404** (0.09s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_retry_tenant_api.py:58: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_retry_tenant_api.TestRetryTenantAPI.test_retry_tenant_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_retry_tenant_api.py:186: in test_retry_tenant_without_token_returns_401
      response = client.post(url, json=payload)
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_return_draft_tenant_api.TestReturnDraftTenantAPI.test_return_draft_returns_200** (0.10s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_return_draft_tenant_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_return_draft_tenant_api.TestReturnDraftTenantAPI.test_return_draft_response_fields** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_return_draft_tenant_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_return_draft_tenant_api.TestReturnDraftTenantAPI.test_return_draft_status_changes_to_draft** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_return_draft_tenant_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_return_draft_tenant_api.TestReturnDraftTenantAPI.test_return_draft_nonexistent_returns_404** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_return_draft_tenant_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_return_draft_tenant_api.TestReturnDraftTenantAPI.test_return_draft_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_return_draft_tenant_api.py:245: in test_return_draft_without_token_returns_401
      response = client.post(url, json=payload)
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_submit_tenant_api.TestSubmitTenantAPI.test_submit_tenant_returns_200** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_submit_tenant_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_submit_tenant_api.TestSubmitTenantAPI.test_submit_tenant_response_fields** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_submit_tenant_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_submit_tenant_api.TestSubmitTenantAPI.test_submit_tenant_status_changes_to_submitted** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_submit_tenant_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_submit_tenant_api.TestSubmitTenantAPI.test_submit_tenant_nonexistent_returns_404** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_submit_tenant_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_submit_tenant_api.TestSubmitTenantAPI.test_submit_tenant_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_submit_tenant_api.py:240: in test_submit_tenant_without_token_returns_401
      response = client.post(url, json=None)
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetAllLookupsAPI.test_get_all_lookups_returns_200** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetAllLookupsAPI.test_get_all_lookups_response_envelope_fields** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetAllLookupsAPI.test_get_all_lookups_message_matches_contract** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetAllLookupsAPI.test_get_all_lookups_data_contains_required_keys** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetAllLookupsAPI.test_get_all_lookups_data_values_are_lists** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetAllLookupsAPI.test_get_all_lookups_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_lookups_api.py:306: in test_get_all_lookups_without_token_returns_401
      response = client.get(LookupsTestData.ENDPOINT_LOOKUPS_ALL)
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsModulesAPI.test_get_lookups_modules_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsModulesAPI.test_get_lookups_modules_response_envelope_and_success** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsModulesAPI.test_get_lookups_modules_data_is_list** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsModulesAPI.test_get_lookups_modules_item_fields_when_non_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsModulesAPI.test_get_lookups_modules_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_lookups_api.py:454: in test_get_lookups_modules_without_token_returns_401
      response = client.get(LookupsTestData.ENDPOINT_LOOKUPS_MODULES)
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsApplicationsAPI.test_get_lookups_applications_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsApplicationsAPI.test_get_lookups_applications_response_envelope_and_success** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsApplicationsAPI.test_get_lookups_applications_data_is_list** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsApplicationsAPI.test_get_lookups_applications_item_fields_when_non_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsApplicationsAPI.test_get_lookups_applications_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_lookups_api.py:602: in test_get_lookups_applications_without_token_returns_401
      response = client.get(LookupsTestData.ENDPOINT_LOOKUPS_APPLICATIONS)
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsSubscriptionTiersAPI.test_get_lookups_subscription_tiers_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsSubscriptionTiersAPI.test_get_lookups_subscription_tiers_response_envelope_and_success** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsSubscriptionTiersAPI.test_get_lookups_subscription_tiers_data_is_list** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsSubscriptionTiersAPI.test_get_lookups_subscription_tiers_item_fields_when_non_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsSubscriptionTiersAPI.test_get_lookups_subscription_tiers_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_lookups_api.py:752: in test_get_lookups_subscription_tiers_without_token_returns_401
      response = client.get(LookupsTestData.ENDPOINT_LOOKUPS_SUBSCRIPTION_TIERS)
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsStatusesAPI.test_get_lookups_statuses_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsStatusesAPI.test_get_lookups_statuses_response_envelope_and_success** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsStatusesAPI.test_get_lookups_statuses_data_is_list** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsStatusesAPI.test_get_lookups_statuses_item_fields_when_non_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsStatusesAPI.test_get_lookups_statuses_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_lookups_api.py:900: in test_get_lookups_statuses_without_token_returns_401
      response = client.get(LookupsTestData.ENDPOINT_LOOKUPS_STATUSES)
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsContactTypesAPI.test_get_lookups_contact_types_returns_200** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsContactTypesAPI.test_get_lookups_contact_types_response_envelope_and_success** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsContactTypesAPI.test_get_lookups_contact_types_data_is_list** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsContactTypesAPI.test_get_lookups_contact_types_item_fields_when_non_empty** (0.00s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_lookups_api.py:108: in lookups_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_lookups_api.TestGetLookupsContactTypesAPI.test_get_lookups_contact_types_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_lookups_api.py:1049: in test_get_lookups_contact_types_without_token_returns_401
      response = client.get(LookupsTestData.ENDPOINT_LOOKUPS_CONTACT_TYPES)
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_provisioning_status_api.TestGetProvisioningStatusAPI.test_get_provisioning_status_returns_200** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_provisioning_status_api.py:80: in prov_status_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_provisioning_status_api.TestGetProvisioningStatusAPI.test_get_provisioning_status_response_envelope** (0.12s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_provisioning_status_api.py:80: in prov_status_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_provisioning_status_api.TestGetProvisioningStatusAPI.test_get_provisioning_status_data_fields** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_provisioning_status_api.py:80: in prov_status_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_provisioning_status_api.TestGetProvisioningStatusAPI.test_get_provisioning_status_request_number_matches** (0.06s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_provisioning_status_api.py:80: in prov_status_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_provisioning_status_api.TestGetProvisioningStatusAPI.test_get_provisioning_status_nonexistent_returns_404** (0.06s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_provisioning_status_api.py:80: in prov_status_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_provisioning_status_api.TestGetProvisioningStatusAPI.test_get_provisioning_status_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_provisioning_status_api.py:345: in test_get_provisioning_status_without_token_returns_401
      response = client.get(url)
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_provisioning_status_api.TestRecordProvisioningStatusAPI.test_record_provisioning_status_missing_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_provisioning_status_api.py:403: in test_record_provisioning_status_missing_token_returns_401
      response = client.post(url, json=payload)
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_provisioning_status_api.TestRecordProvisioningStatusAPI.test_record_provisioning_status_invalid_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_provisioning_status_api.py:441: in test_record_provisioning_status_invalid_token_returns_401
      response = client.post(
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_root_api.TestTenantRootAPI.test_root_returns_200** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_root_api.py:111: in test_root_returns_200
      response = anonymous_client.get("/")
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_root_api.TestTenantRootAPI.test_root_body_contains_running_message** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_root_api.py:138: in test_root_body_contains_running_message
      response = anonymous_client.get("/")
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_tenant_root_api.TestTenantRootAPI.test_root_also_accessible_with_auth_token** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_tenant_root_api.py:67: in authenticated_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_tenant_root_api.TestTenantRootAPI.test_root_is_publicly_accessible** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_tenant_root_api.py:190: in test_root_is_publicly_accessible
      response = anonymous_client.get("/")
  services/api_client.py:426: in get
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI.test_update_checklist_returns_200** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_checklist_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI.test_update_checklist_with_empty_list_returns_200** (0.13s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_checklist_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI.test_update_checklist_response_contains_expected_fields** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_checklist_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI.test_update_checklist_response_id_matches_request_number** (0.09s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_checklist_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI.test_update_checklist_with_multiple_items_returns_200** (0.09s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_checklist_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI.test_update_checklist_nonexistent_request_number_returns_404** (0.09s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_checklist_api.py:55: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI.test_update_checklist_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_update_checklist_api.py:309: in test_update_checklist_without_token_returns_401
      response = client.patch(url, json=payload)
  services/api_client.py:476: in patch
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_by_id_api.TestUpdateTenantByIdAPI.test_update_tenant_by_id_nonexistent_guid_returns_404** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_tenant_by_id_api.py:78: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_by_id_api.TestUpdateTenantByIdAPI.test_update_tenant_by_id_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_update_tenant_by_id_api.py:303: in test_update_tenant_by_id_without_token_returns_401
      response = client.put(url, json=payload)
  services/api_client.py:459: in put
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_by_request_number_api.TestUpdateTenantByRequestNumberAPI.test_update_tenant_by_request_number_returns_200** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_tenant_by_request_number_api.py:56: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_by_request_number_api.TestUpdateTenantByRequestNumberAPI.test_update_tenant_by_request_number_response_fields** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_tenant_by_request_number_api.py:56: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_by_request_number_api.TestUpdateTenantByRequestNumberAPI.test_update_tenant_by_request_number_reflects_update** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_tenant_by_request_number_api.py:56: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_by_request_number_api.TestUpdateTenantByRequestNumberAPI.test_update_tenant_by_request_number_nonexistent_returns_404** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_tenant_by_request_number_api.py:56: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_by_request_number_api.TestUpdateTenantByRequestNumberAPI.test_update_tenant_by_request_number_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_update_tenant_by_request_number_api.py:234: in test_update_tenant_by_request_number_without_token_returns_401
      response = client.put(url, json=payload)
  services/api_client.py:459: in put
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI.test_update_draft_returns_200** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_tenant_draft_api.py:75: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI.test_update_draft_response_contains_expected_fields** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_tenant_draft_api.py:75: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI.test_update_draft_name_is_reflected_in_response** (0.06s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_tenant_draft_api.py:75: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI.test_update_draft_nonexistent_id_returns_404** (0.06s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_tenant_draft_api.py:75: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI.test_update_draft_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_update_tenant_draft_api.py:270: in test_update_draft_without_token_returns_401
      response = client.put(url, json=payload)
  services/api_client.py:459: in put
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI.test_update_draft_status_passthrough_when_supplied_in_body** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_tenant_draft_api.py:75: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI.test_update_draft_submitted_by_passthrough_when_supplied_in_body** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_update_tenant_draft_api.py:75: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_validate_code_api.TestValidateCodeAPI.test_validate_code_returns_200** (0.06s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_validate_code_api.py:75: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_validate_code_api.TestValidateCodeAPI.test_validate_code_response_envelope_fields** (0.06s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_validate_code_api.py:75: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_validate_code_api.TestValidateCodeAPI.test_validate_code_response_contains_available_field** (0.06s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_validate_code_api.py:75: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_validate_code_api.TestValidateCodeAPI.test_validate_code_empty_string_returns_200** (0.15s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_validate_code_api.py:75: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_validate_code_api.TestValidateCodeAPI.test_validate_code_empty_body_returns_200** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_validate_code_api.py:75: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_validate_code_api.TestValidateCodeAPI.test_validate_code_without_bearer_token_returns_200** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_validate_code_api.py:320: in test_validate_code_without_bearer_token_returns_200
      response = client.post(
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_validate_code_api.TestValidateCodeAPI.test_validate_code_with_bearer_token_also_returns_200** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_validate_code_api.py:75: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_verify_customer_login_api.TestVerifyCustomerLoginAPI.test_verify_customer_login_missing_fields_returns_400** (0.10s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_verify_customer_login_api.py:68: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_verify_customer_login_api.TestVerifyCustomerLoginAPI.test_verify_customer_login_wrong_state_returns_400** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_verify_customer_login_api.py:68: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_verify_customer_login_api.TestVerifyCustomerLoginAPI.test_verify_customer_login_nonexistent_returns_404** (0.07s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_verify_customer_login_api.py:68: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_verify_customer_login_api.TestVerifyCustomerLoginAPI.test_verify_customer_login_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_verify_customer_login_api.py:264: in test_verify_customer_login_without_token_returns_401
      response = client.post(url, json=payload)
  services/api_client.py:442: in post
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

- **tests.tenant_service.test_verify_url_api.TestVerifyUrlAPI.test_verify_url_missing_app_id_returns_400** (0.09s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_verify_url_api.py:86: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_verify_url_api.TestVerifyUrlAPI.test_verify_url_null_app_id_returns_400** (0.10s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_verify_url_api.py:86: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_verify_url_api.TestVerifyUrlAPI.test_verify_url_wrong_state_returns_400** (0.10s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_verify_url_api.py:86: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_verify_url_api.TestVerifyUrlAPI.test_verify_url_nonexistent_returns_404** (0.08s)

  ~~~text
  failed on setup with "AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token"
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  tests/tenant_service/test_verify_url_api.py:86: in tenant_client
      token = auth.generate_token()
  services/tenant_auth_service.py:91: in generate_token
      raise AssertionError(
  E   AssertionError: Tenant Service QA token generation failed. HTTP status: 400. Endpoint: https://peaklogix-tenant-frontend-qa.azurewebsites.net/auth-api/connect/token
  ~~~

  </details>

- **tests.tenant_service.test_verify_url_api.TestVerifyUrlAPI.test_verify_url_without_token_returns_401** (0.00s)

  ~~~text
  requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  <details><summary>Stack trace</summary>

  ~~~text
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:434: in prepare_url
      scheme, auth, host, port, path, query, fragment = parse_url(url)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:549: in parse_url
      host = _normalize_host(host, scheme)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/urllib3/util/url.py:365: in _normalize_host
      raise LocationParseError(
  E   urllib3.exceptions.LocationParseError: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  
  During handling of the above exception, another exception occurred:
  tests/tenant_service/test_verify_url_api.py:305: in test_verify_url_without_token_returns_401
      response = client.patch(url, json=payload)
  services/api_client.py:476: in patch
      return self._make_request(
  services/api_client.py:377: in _make_request
      response = self.session.request(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:575: in request
      prep = self.prepare_request(req)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/sessions.py:486: in prepare_request
      p.prepare(
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:368: in prepare
      self.prepare_url(url, params)
  /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/requests/models.py:436: in prepare_url
      raise InvalidURL(*e.args)
  E   requests.exceptions.InvalidURL: Failed to parse: Host 'pickpro-tenant-onboarding-service-qa.azurewebsites.net\r\n' contains invalid character '\r'
  ~~~

  </details>

## Results by test class

| Class | Total | Passed | Failed | Skipped | Time |
|---|---|---|---|---|---|
| tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI :x: | 14 | 0 | 14 | 0 | 0.10s |
| tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI :x: | 8 | 0 | 8 | 0 | 0.17s |
| tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI :x: | 7 | 0 | 7 | 0 | 0.87s |
| tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI :x: | 7 | 0 | 7 | 0 | 0.11s |
| tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI :x: | 7 | 0 | 7 | 0 | 0.10s |
| tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI :x: | 7 | 0 | 7 | 0 | 0.54s |
| tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI :x: | 7 | 0 | 7 | 0 | 0.43s |
| tests.tenant_service.test_validate_code_api.TestValidateCodeAPI :x: | 7 | 0 | 7 | 0 | 0.49s |
| tests.tenant_service.test_approve_tenant_api.TestApproveTenantAPI :x: | 6 | 0 | 6 | 0 | 0.61s |
| tests.tenant_service.test_cancel_tenant_api.TestCancelTenantAPI :x: | 6 | 0 | 6 | 0 | 0.37s |
| tests.tenant_service.test_create_tenant_draft_api.TestCreateTenantDraftAPI :x: | 6 | 0 | 6 | 0 | 0.56s |
| tests.tenant_service.test_import_definitions_lifecycle_api.TestArchiveImportDefinitionAPI :x: | 6 | 0 | 6 | 0 | 0.00s |
| tests.tenant_service.test_import_definitions_lifecycle_api.TestDisableImportDefinitionAPI :x: | 6 | 0 | 6 | 0 | 0.00s |
| tests.tenant_service.test_import_definitions_lifecycle_api.TestPublishImportDefinitionAPI :x: | 6 | 0 | 6 | 0 | 0.00s |
| tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTargetFieldsAPI :x: | 6 | 0 | 6 | 0 | 0.00s |
| tests.tenant_service.test_prov_notes_api.TestProvNotesAPI :x: | 6 | 0 | 6 | 0 | 0.92s |
| tests.tenant_service.test_tenant_lookups_api.TestGetAllLookupsAPI :x: | 6 | 0 | 6 | 0 | 0.07s |
| tests.tenant_service.test_tenant_provisioning_status_api.TestGetProvisioningStatusAPI :x: | 6 | 0 | 6 | 0 | 0.39s |
| tests.tenant_service.test_get_tenant_by_request_number_api.TestGetTenantByRequestNumberAPI :x: | 5 | 0 | 5 | 0 | 0.41s |
| tests.tenant_service.test_get_tenant_status_api.TestGetTenantStatusAPI :x: | 5 | 0 | 5 | 0 | 0.53s |
| tests.tenant_service.test_hold_tenant_api.TestHoldTenantAPI :x: | 5 | 0 | 5 | 0 | 1.08s |
| tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionByIdAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsSummaryAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_import_definitions_lifecycle_api.TestEnableImportDefinitionAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_import_definitions_lifecycle_api.TestSaveDraftImportDefinitionAPI :x: | 5 | 0 | 5 | 0 | 0.23s |
| tests.tenant_service.test_import_definitions_mutations_api.TestDeleteImportDefinitionsAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_import_definitions_mutations_api.TestPatchImportDefinitionsAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceImportTypesAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceFormatsAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_import_definitions_utility_api.TestCloneImportDefinitionAPI :x: | 5 | 0 | 5 | 0 | 0.17s |
| tests.tenant_service.test_import_definitions_utility_api.TestPublishValidationImportDefinitionAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_import_definitions_utility_api.TestRunPreviewImportDefinitionAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_mark_live_tenant_api.TestMarkLiveTenantAPI :x: | 5 | 0 | 5 | 0 | 0.59s |
| tests.tenant_service.test_resume_tenant_api.TestResumeTenantAPI :x: | 5 | 0 | 5 | 0 | 0.73s |
| tests.tenant_service.test_return_draft_tenant_api.TestReturnDraftTenantAPI :x: | 5 | 0 | 5 | 0 | 0.33s |
| tests.tenant_service.test_submit_tenant_api.TestSubmitTenantAPI :x: | 5 | 0 | 5 | 0 | 0.29s |
| tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsByRequestAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_tenant_lookups_api.TestGetLookupsApplicationsAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_tenant_lookups_api.TestGetLookupsContactTypesAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_tenant_lookups_api.TestGetLookupsModulesAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_tenant_lookups_api.TestGetLookupsStatusesAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_tenant_lookups_api.TestGetLookupsSubscriptionTiersAPI :x: | 5 | 0 | 5 | 0 | 0.00s |
| tests.tenant_service.test_update_tenant_by_request_number_api.TestUpdateTenantByRequestNumberAPI :x: | 5 | 0 | 5 | 0 | 0.28s |
| tests.tenant_service.test_verify_url_api.TestVerifyUrlAPI :x: | 5 | 0 | 5 | 0 | 0.38s |
| tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTenantsAPI :x: | 4 | 0 | 4 | 0 | 0.17s |
| tests.tenant_service.test_import_definitions_utility_api.TestAutoMapImportDefinitionAPI :x: | 4 | 0 | 4 | 0 | 0.00s |
| tests.tenant_service.test_mark_failed_tenant_api.TestMarkFailedTenantAPI :x: | 4 | 0 | 4 | 0 | 0.48s |
| tests.tenant_service.test_mark_ready_tenant_api.TestMarkReadyTenantAPI :x: | 4 | 0 | 4 | 0 | 0.40s |
| tests.tenant_service.test_tenant_root_api.TestTenantRootAPI :x: | 4 | 0 | 4 | 0 | 0.09s |
| tests.tenant_service.test_verify_customer_login_api.TestVerifyCustomerLoginAPI :x: | 4 | 0 | 4 | 0 | 0.25s |
| tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceSchemasAPI :x: | 3 | 0 | 3 | 0 | 0.00s |
| tests.tenant_service.test_provision_tenant_api.TestProvisionTenantAPI :x: | 3 | 0 | 3 | 0 | 0.35s |
| tests.tenant_service.test_retry_tenant_api.TestRetryTenantAPI :x: | 3 | 0 | 3 | 0 | 0.15s |
| tests.tenant_service.test_delete_tenant_api.TestDeleteTenantAPI :x: | 6 | 0 | 2 | 4 | 0.57s |
| tests.tenant_service.test_get_tenant_by_id_api.TestGetTenantByIdAPI :x: | 6 | 0 | 2 | 4 | 1.44s |
| tests.tenant_service.test_tenant_provisioning_status_api.TestRecordProvisioningStatusAPI :x: | 2 | 0 | 2 | 0 | 0.00s |
| tests.tenant_service.test_update_tenant_by_id_api.TestUpdateTenantByIdAPI :x: | 4 | 0 | 2 | 2 | 0.27s |

<details><summary>All tests (305)</summary>

| Test | Class | Outcome | Time |
|---|---|---|---|
| test_approve_tenant_nonexistent_returns_400_or_404 | tests.tenant_service.test_approve_tenant_api.TestApproveTenantAPI | :x: Failed | 0.08s |
| test_approve_tenant_response_fields | tests.tenant_service.test_approve_tenant_api.TestApproveTenantAPI | :x: Failed | 0.09s |
| test_approve_tenant_returns_200 | tests.tenant_service.test_approve_tenant_api.TestApproveTenantAPI | :x: Failed | 0.19s |
| test_approve_tenant_status_changes_to_approved | tests.tenant_service.test_approve_tenant_api.TestApproveTenantAPI | :x: Failed | 0.15s |
| test_approve_tenant_with_null_notes_returns_200 | tests.tenant_service.test_approve_tenant_api.TestApproveTenantAPI | :x: Failed | 0.09s |
| test_approve_tenant_without_token_returns_401 | tests.tenant_service.test_approve_tenant_api.TestApproveTenantAPI | :x: Failed | 0.00s |
| test_cancel_tenant_nonexistent_returns_404 | tests.tenant_service.test_cancel_tenant_api.TestCancelTenantAPI | :x: Failed | 0.07s |
| test_cancel_tenant_response_fields | tests.tenant_service.test_cancel_tenant_api.TestCancelTenantAPI | :x: Failed | 0.08s |
| test_cancel_tenant_response_id_matches_request_number | tests.tenant_service.test_cancel_tenant_api.TestCancelTenantAPI | :x: Failed | 0.09s |
| test_cancel_tenant_returns_200 | tests.tenant_service.test_cancel_tenant_api.TestCancelTenantAPI | :x: Failed | 0.07s |
| test_cancel_tenant_status_changes_to_cancelled | tests.tenant_service.test_cancel_tenant_api.TestCancelTenantAPI | :x: Failed | 0.05s |
| test_cancel_tenant_without_token_returns_401 | tests.tenant_service.test_cancel_tenant_api.TestCancelTenantAPI | :x: Failed | 0.00s |
| test_create_tenant_cleanup_verified | tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI | :x: Failed | 0.13s |
| test_create_tenant_duplicate_code_returns_400 | tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI | :x: Failed | 0.10s |
| test_create_tenant_location_header_present | tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI | :x: Failed | 0.18s |
| test_create_tenant_response_contains_expected_fields | tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI | :x: Failed | 0.08s |
| test_create_tenant_returns_201 | tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI | :x: Failed | 0.20s |
| test_create_tenant_without_tenant_code_returns_201 | tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI | :x: Failed | 0.18s |
| test_create_tenant_without_token_returns_401 | tests.tenant_service.test_create_tenant_api.TestCreateTenantAPI | :x: Failed | 0.00s |
| test_create_draft_cleanup_verified | tests.tenant_service.test_create_tenant_draft_api.TestCreateTenantDraftAPI | :x: Failed | 0.07s |
| test_create_draft_location_header_present | tests.tenant_service.test_create_tenant_draft_api.TestCreateTenantDraftAPI | :x: Failed | 0.13s |
| test_create_draft_response_has_draft_status | tests.tenant_service.test_create_tenant_draft_api.TestCreateTenantDraftAPI | :x: Failed | 0.10s |
| test_create_draft_returns_201 | tests.tenant_service.test_create_tenant_draft_api.TestCreateTenantDraftAPI | :x: Failed | 0.10s |
| test_create_draft_with_empty_body_returns_201 | tests.tenant_service.test_create_tenant_draft_api.TestCreateTenantDraftAPI | :x: Failed | 0.16s |
| test_create_draft_without_token_returns_401 | tests.tenant_service.test_create_tenant_draft_api.TestCreateTenantDraftAPI | :x: Failed | 0.00s |
| test_delete_tenant_nonexistent_guid_returns_404 | tests.tenant_service.test_delete_tenant_api.TestDeleteTenantAPI | :x: Failed | 0.09s |
| test_delete_tenant_without_token_returns_401 | tests.tenant_service.test_delete_tenant_api.TestDeleteTenantAPI | :x: Failed | 0.00s |
| test_get_tenant_by_id_nonexistent_guid_returns_404 | tests.tenant_service.test_get_tenant_by_id_api.TestGetTenantByIdAPI | :x: Failed | 0.10s |
| test_get_tenant_by_id_without_token_returns_401 | tests.tenant_service.test_get_tenant_by_id_api.TestGetTenantByIdAPI | :x: Failed | 0.00s |
| test_get_tenant_by_request_number_nonexistent_returns_404 | tests.tenant_service.test_get_tenant_by_request_number_api.TestGetTenantByRequestNumberAPI | :x: Failed | 0.15s |
| test_get_tenant_by_request_number_response_fields | tests.tenant_service.test_get_tenant_by_request_number_api.TestGetTenantByRequestNumberAPI | :x: Failed | 0.08s |
| test_get_tenant_by_request_number_returns_200 | tests.tenant_service.test_get_tenant_by_request_number_api.TestGetTenantByRequestNumberAPI | :x: Failed | 0.09s |
| test_get_tenant_by_request_number_returns_correct_id | tests.tenant_service.test_get_tenant_by_request_number_api.TestGetTenantByRequestNumberAPI | :x: Failed | 0.09s |
| test_get_tenant_by_request_number_without_token_returns_401 | tests.tenant_service.test_get_tenant_by_request_number_api.TestGetTenantByRequestNumberAPI | :x: Failed | 0.00s |
| test_get_tenant_status_nonexistent_returns_404 | tests.tenant_service.test_get_tenant_status_api.TestGetTenantStatusAPI | :x: Failed | 0.17s |
| test_get_tenant_status_response_fields | tests.tenant_service.test_get_tenant_status_api.TestGetTenantStatusAPI | :x: Failed | 0.17s |
| test_get_tenant_status_returns_200 | tests.tenant_service.test_get_tenant_status_api.TestGetTenantStatusAPI | :x: Failed | 0.07s |
| test_get_tenant_status_returns_draft_for_new_tenant | tests.tenant_service.test_get_tenant_status_api.TestGetTenantStatusAPI | :x: Failed | 0.12s |
| test_get_tenant_status_without_token_returns_401 | tests.tenant_service.test_get_tenant_status_api.TestGetTenantStatusAPI | :x: Failed | 0.00s |
| test_get_tenants_data_is_array | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.00s |
| test_get_tenants_empty_page_returns_200 | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.00s |
| test_get_tenants_item_schema | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.00s |
| test_get_tenants_pagination_page_and_total_pages_consistent | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.00s |
| test_get_tenants_pagination_respects_page_size_25 | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.00s |
| test_get_tenants_response_envelope_fields | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.00s |
| test_get_tenants_returns_200 | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.10s |
| test_get_tenants_with_filter_tenant_name_returns_200 | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.00s |
| test_get_tenants_with_on_hold_status_filter_returns_200 | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.00s |
| test_get_tenants_with_page_size_1_returns_at_most_1_item | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.00s |
| test_get_tenants_with_search_term_returns_200 | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.00s |
| test_get_tenants_with_sort_params_returns_200 | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.00s |
| test_get_tenants_with_status_filter_returns_200 | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.00s |
| test_get_tenants_without_token_returns_401 | tests.tenant_service.test_get_tenants_api.TestGetTenantsAPI | :x: Failed | 0.00s |
| test_hold_tenant_nonexistent_returns_404 | tests.tenant_service.test_hold_tenant_api.TestHoldTenantAPI | :x: Failed | 0.09s |
| test_hold_tenant_response_fields | tests.tenant_service.test_hold_tenant_api.TestHoldTenantAPI | :x: Failed | 0.08s |
| test_hold_tenant_returns_200 | tests.tenant_service.test_hold_tenant_api.TestHoldTenantAPI | :x: Failed | 0.07s |
| test_hold_tenant_status_changes_to_on_hold | tests.tenant_service.test_hold_tenant_api.TestHoldTenantAPI | :x: Failed | 0.85s |
| test_hold_tenant_without_token_returns_401 | tests.tenant_service.test_hold_tenant_api.TestHoldTenantAPI | :x: Failed | 0.00s |
| test_get_import_definition_byid_data_fields | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionByIdAPI | :x: Failed | 0.00s |
| test_get_import_definition_byid_nonexistent_returns_404 | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionByIdAPI | :x: Failed | 0.00s |
| test_get_import_definition_byid_response_envelope | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionByIdAPI | :x: Failed | 0.00s |
| test_get_import_definition_byid_returns_200 | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionByIdAPI | :x: Failed | 0.00s |
| test_get_import_definition_byid_without_token_returns_401 | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionByIdAPI | :x: Failed | 0.00s |
| test_get_import_definitions_data_is_paged_result | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI | :x: Failed | 0.00s |
| test_get_import_definitions_item_schema_when_non_empty | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI | :x: Failed | 0.00s |
| test_get_import_definitions_page_size_1_returns_at_most_1_item | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI | :x: Failed | 0.00s |
| test_get_import_definitions_response_envelope | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI | :x: Failed | 0.00s |
| test_get_import_definitions_returns_200 | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI | :x: Failed | 0.11s |
| test_get_import_definitions_search_nonexistent_returns_empty | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI | :x: Failed | 0.00s |
| test_get_import_definitions_without_token_returns_401 | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsListAPI | :x: Failed | 0.00s |
| test_get_import_definitions_summary_counts_are_non_negative | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsSummaryAPI | :x: Failed | 0.00s |
| test_get_import_definitions_summary_data_fields | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsSummaryAPI | :x: Failed | 0.00s |
| test_get_import_definitions_summary_response_envelope | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsSummaryAPI | :x: Failed | 0.00s |
| test_get_import_definitions_summary_returns_200 | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsSummaryAPI | :x: Failed | 0.00s |
| test_get_import_definitions_summary_without_token_returns_401 | tests.tenant_service.test_import_definitions_get_api.TestGetImportDefinitionsSummaryAPI | :x: Failed | 0.00s |
| test_archive_delete_fails_on_archived | tests.tenant_service.test_import_definitions_lifecycle_api.TestArchiveImportDefinitionAPI | :x: Failed | 0.00s |
| test_archive_draft_returns_400 | tests.tenant_service.test_import_definitions_lifecycle_api.TestArchiveImportDefinitionAPI | :x: Failed | 0.00s |
| test_archive_nonexistent_id_returns_404 | tests.tenant_service.test_import_definitions_lifecycle_api.TestArchiveImportDefinitionAPI | :x: Failed | 0.00s |
| test_archive_response_status_is_archived | tests.tenant_service.test_import_definitions_lifecycle_api.TestArchiveImportDefinitionAPI | :x: Failed | 0.00s |
| test_archive_returns_200 | tests.tenant_service.test_import_definitions_lifecycle_api.TestArchiveImportDefinitionAPI | :x: Failed | 0.00s |
| test_archive_without_token_returns_401 | tests.tenant_service.test_import_definitions_lifecycle_api.TestArchiveImportDefinitionAPI | :x: Failed | 0.00s |
| test_disable_non_active_returns_400 | tests.tenant_service.test_import_definitions_lifecycle_api.TestDisableImportDefinitionAPI | :x: Failed | 0.00s |
| test_disable_nonexistent_id_returns_404 | tests.tenant_service.test_import_definitions_lifecycle_api.TestDisableImportDefinitionAPI | :x: Failed | 0.00s |
| test_disable_persists_via_get | tests.tenant_service.test_import_definitions_lifecycle_api.TestDisableImportDefinitionAPI | :x: Failed | 0.00s |
| test_disable_response_status_is_disabled | tests.tenant_service.test_import_definitions_lifecycle_api.TestDisableImportDefinitionAPI | :x: Failed | 0.00s |
| test_disable_returns_200 | tests.tenant_service.test_import_definitions_lifecycle_api.TestDisableImportDefinitionAPI | :x: Failed | 0.00s |
| test_disable_without_token_returns_401 | tests.tenant_service.test_import_definitions_lifecycle_api.TestDisableImportDefinitionAPI | :x: Failed | 0.00s |
| test_enable_non_disabled_returns_400 | tests.tenant_service.test_import_definitions_lifecycle_api.TestEnableImportDefinitionAPI | :x: Failed | 0.00s |
| test_enable_nonexistent_id_returns_404 | tests.tenant_service.test_import_definitions_lifecycle_api.TestEnableImportDefinitionAPI | :x: Failed | 0.00s |
| test_enable_response_status_is_active | tests.tenant_service.test_import_definitions_lifecycle_api.TestEnableImportDefinitionAPI | :x: Failed | 0.00s |
| test_enable_returns_200 | tests.tenant_service.test_import_definitions_lifecycle_api.TestEnableImportDefinitionAPI | :x: Failed | 0.00s |
| test_enable_without_token_returns_401 | tests.tenant_service.test_import_definitions_lifecycle_api.TestEnableImportDefinitionAPI | :x: Failed | 0.00s |
| test_publish_nonexistent_id_returns_404 | tests.tenant_service.test_import_definitions_lifecycle_api.TestPublishImportDefinitionAPI | :x: Failed | 0.00s |
| test_publish_persists_via_get | tests.tenant_service.test_import_definitions_lifecycle_api.TestPublishImportDefinitionAPI | :x: Failed | 0.00s |
| test_publish_response_status_is_active | tests.tenant_service.test_import_definitions_lifecycle_api.TestPublishImportDefinitionAPI | :x: Failed | 0.00s |
| test_publish_returns_200 | tests.tenant_service.test_import_definitions_lifecycle_api.TestPublishImportDefinitionAPI | :x: Failed | 0.00s |
| test_publish_validation_fails_returns_400 | tests.tenant_service.test_import_definitions_lifecycle_api.TestPublishImportDefinitionAPI | :x: Failed | 0.00s |
| test_publish_without_token_returns_401 | tests.tenant_service.test_import_definitions_lifecycle_api.TestPublishImportDefinitionAPI | :x: Failed | 0.00s |
| test_save_draft_nonexistent_id_returns_404 | tests.tenant_service.test_import_definitions_lifecycle_api.TestSaveDraftImportDefinitionAPI | :x: Failed | 0.00s |
| test_save_draft_response_envelope | tests.tenant_service.test_import_definitions_lifecycle_api.TestSaveDraftImportDefinitionAPI | :x: Failed | 0.00s |
| test_save_draft_returns_200 | tests.tenant_service.test_import_definitions_lifecycle_api.TestSaveDraftImportDefinitionAPI | :x: Failed | 0.23s |
| test_save_draft_status_remains_draft | tests.tenant_service.test_import_definitions_lifecycle_api.TestSaveDraftImportDefinitionAPI | :x: Failed | 0.00s |
| test_save_draft_without_token_returns_401 | tests.tenant_service.test_import_definitions_lifecycle_api.TestSaveDraftImportDefinitionAPI | :x: Failed | 0.00s |
| test_delete_import_definition_nonexistent_id_returns_404 | tests.tenant_service.test_import_definitions_mutations_api.TestDeleteImportDefinitionsAPI | :x: Failed | 0.00s |
| test_delete_import_definition_not_accessible_after_delete | tests.tenant_service.test_import_definitions_mutations_api.TestDeleteImportDefinitionsAPI | :x: Failed | 0.00s |
| test_delete_import_definition_response_success_true | tests.tenant_service.test_import_definitions_mutations_api.TestDeleteImportDefinitionsAPI | :x: Failed | 0.00s |
| test_delete_import_definition_returns_200 | tests.tenant_service.test_import_definitions_mutations_api.TestDeleteImportDefinitionsAPI | :x: Failed | 0.00s |
| test_delete_import_definition_without_token_returns_401 | tests.tenant_service.test_import_definitions_mutations_api.TestDeleteImportDefinitionsAPI | :x: Failed | 0.00s |
| test_patch_import_definition_name_persists_via_get | tests.tenant_service.test_import_definitions_mutations_api.TestPatchImportDefinitionsAPI | :x: Failed | 0.00s |
| test_patch_import_definition_nonexistent_id_returns_404 | tests.tenant_service.test_import_definitions_mutations_api.TestPatchImportDefinitionsAPI | :x: Failed | 0.00s |
| test_patch_import_definition_response_envelope | tests.tenant_service.test_import_definitions_mutations_api.TestPatchImportDefinitionsAPI | :x: Failed | 0.00s |
| test_patch_import_definition_returns_200 | tests.tenant_service.test_import_definitions_mutations_api.TestPatchImportDefinitionsAPI | :x: Failed | 0.00s |
| test_patch_import_definition_without_token_returns_401 | tests.tenant_service.test_import_definitions_mutations_api.TestPatchImportDefinitionsAPI | :x: Failed | 0.00s |
| test_post_import_definition_data_fields | tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI | :x: Failed | 0.00s |
| test_post_import_definition_invalid_import_type_id_returns_error | tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI | :x: Failed | 0.00s |
| test_post_import_definition_missing_tenant_id_uses_null_guid | tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI | :x: Failed | 0.00s |
| test_post_import_definition_persists_via_get | tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI | :x: Failed | 0.00s |
| test_post_import_definition_response_envelope | tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI | :x: Failed | 0.00s |
| test_post_import_definition_returns_201 | tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI | :x: Failed | 0.17s |
| test_post_import_definition_status_is_draft | tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI | :x: Failed | 0.00s |
| test_post_import_definition_without_token_returns_401 | tests.tenant_service.test_import_definitions_mutations_api.TestPostImportDefinitionsAPI | :x: Failed | 0.00s |
| test_get_reference_import_types_item_fields_when_non_empty | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceImportTypesAPI | :x: Failed | 0.00s |
| test_get_reference_import_types_known_type_present_when_non_empty | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceImportTypesAPI | :x: Failed | 0.00s |
| test_get_reference_import_types_response_envelope_and_success | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceImportTypesAPI | :x: Failed | 0.00s |
| test_get_reference_import_types_returns_200 | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceImportTypesAPI | :x: Failed | 0.00s |
| test_get_reference_import_types_without_token_returns_401 | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceImportTypesAPI | :x: Failed | 0.00s |
| test_get_reference_source_formats_item_fields_when_non_empty | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceFormatsAPI | :x: Failed | 0.00s |
| test_get_reference_source_formats_known_format_present_when_non_empty | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceFormatsAPI | :x: Failed | 0.00s |
| test_get_reference_source_formats_response_envelope_and_success | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceFormatsAPI | :x: Failed | 0.00s |
| test_get_reference_source_formats_returns_200 | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceFormatsAPI | :x: Failed | 0.00s |
| test_get_reference_source_formats_without_token_returns_401 | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceFormatsAPI | :x: Failed | 0.00s |
| test_get_reference_source_schemas_response_envelope_and_success | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceSchemasAPI | :x: Failed | 0.00s |
| test_get_reference_source_schemas_returns_200 | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceSchemasAPI | :x: Failed | 0.00s |
| test_get_reference_source_schemas_without_token_returns_401 | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceSourceSchemasAPI | :x: Failed | 0.00s |
| test_get_target_fields_item_schema_when_non_empty | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTargetFieldsAPI | :x: Failed | 0.00s |
| test_get_target_fields_nonexistent_int_id_returns_404 | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTargetFieldsAPI | :x: Failed | 0.00s |
| test_get_target_fields_response_envelope_and_catalog_shape | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTargetFieldsAPI | :x: Failed | 0.00s |
| test_get_target_fields_string_value_returns_400 | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTargetFieldsAPI | :x: Failed | 0.00s |
| test_get_target_fields_with_valid_int_id_returns_200 | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTargetFieldsAPI | :x: Failed | 0.00s |
| test_get_target_fields_without_token_returns_401 | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTargetFieldsAPI | :x: Failed | 0.00s |
| test_get_reference_tenants_data_is_list | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTenantsAPI | :x: Failed | 0.00s |
| test_get_reference_tenants_response_envelope_and_success | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTenantsAPI | :x: Failed | 0.00s |
| test_get_reference_tenants_returns_200 | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTenantsAPI | :x: Failed | 0.17s |
| test_get_reference_tenants_without_token_returns_401 | tests.tenant_service.test_import_definitions_reference_api.TestGetReferenceTenantsAPI | :x: Failed | 0.00s |
| test_auto_map_nonexistent_id_returns_404 | tests.tenant_service.test_import_definitions_utility_api.TestAutoMapImportDefinitionAPI | :x: Failed | 0.00s |
| test_auto_map_response_contains_expected_fields | tests.tenant_service.test_import_definitions_utility_api.TestAutoMapImportDefinitionAPI | :x: Failed | 0.00s |
| test_auto_map_returns_200 | tests.tenant_service.test_import_definitions_utility_api.TestAutoMapImportDefinitionAPI | :x: Failed | 0.00s |
| test_auto_map_without_token_returns_401 | tests.tenant_service.test_import_definitions_utility_api.TestAutoMapImportDefinitionAPI | :x: Failed | 0.00s |
| test_clone_has_different_id_and_code | tests.tenant_service.test_import_definitions_utility_api.TestCloneImportDefinitionAPI | :x: Failed | 0.00s |
| test_clone_nonexistent_id_returns_404 | tests.tenant_service.test_import_definitions_utility_api.TestCloneImportDefinitionAPI | :x: Failed | 0.00s |
| test_clone_response_is_draft_with_copy_suffix | tests.tenant_service.test_import_definitions_utility_api.TestCloneImportDefinitionAPI | :x: Failed | 0.00s |
| test_clone_returns_201 | tests.tenant_service.test_import_definitions_utility_api.TestCloneImportDefinitionAPI | :x: Failed | 0.17s |
| test_clone_without_token_returns_401 | tests.tenant_service.test_import_definitions_utility_api.TestCloneImportDefinitionAPI | :x: Failed | 0.00s |
| test_publish_validation_all_pass_for_pickpro_api_draft | tests.tenant_service.test_import_definitions_utility_api.TestPublishValidationImportDefinitionAPI | :x: Failed | 0.00s |
| test_publish_validation_nonexistent_id_returns_404 | tests.tenant_service.test_import_definitions_utility_api.TestPublishValidationImportDefinitionAPI | :x: Failed | 0.00s |
| test_publish_validation_response_fields | tests.tenant_service.test_import_definitions_utility_api.TestPublishValidationImportDefinitionAPI | :x: Failed | 0.00s |
| test_publish_validation_returns_200 | tests.tenant_service.test_import_definitions_utility_api.TestPublishValidationImportDefinitionAPI | :x: Failed | 0.00s |
| test_publish_validation_without_token_returns_401 | tests.tenant_service.test_import_definitions_utility_api.TestPublishValidationImportDefinitionAPI | :x: Failed | 0.00s |
| test_run_preview_nonexistent_id_returns_404 | tests.tenant_service.test_import_definitions_utility_api.TestRunPreviewImportDefinitionAPI | :x: Failed | 0.00s |
| test_run_preview_response_contains_expected_fields | tests.tenant_service.test_import_definitions_utility_api.TestRunPreviewImportDefinitionAPI | :x: Failed | 0.00s |
| test_run_preview_returns_200 | tests.tenant_service.test_import_definitions_utility_api.TestRunPreviewImportDefinitionAPI | :x: Failed | 0.00s |
| test_run_preview_with_is_test_true_returns_200 | tests.tenant_service.test_import_definitions_utility_api.TestRunPreviewImportDefinitionAPI | :x: Failed | 0.00s |
| test_run_preview_without_token_returns_401 | tests.tenant_service.test_import_definitions_utility_api.TestRunPreviewImportDefinitionAPI | :x: Failed | 0.00s |
| test_mark_failed_tenant_nonexistent_returns_404 | tests.tenant_service.test_mark_failed_tenant_api.TestMarkFailedTenantAPI | :x: Failed | 0.14s |
| test_mark_failed_tenant_response_contains_lifecycle_fields | tests.tenant_service.test_mark_failed_tenant_api.TestMarkFailedTenantAPI | :x: Failed | 0.19s |
| test_mark_failed_tenant_returns_200_and_failed_status | tests.tenant_service.test_mark_failed_tenant_api.TestMarkFailedTenantAPI | :x: Failed | 0.16s |
| test_mark_failed_tenant_without_token_returns_401 | tests.tenant_service.test_mark_failed_tenant_api.TestMarkFailedTenantAPI | :x: Failed | 0.00s |
| test_mark_live_tenant_nonexistent_returns_400 | tests.tenant_service.test_mark_live_tenant_api.TestMarkLiveTenantAPI | :x: Failed | 0.12s |
| test_mark_live_tenant_response_contains_lifecycle_fields | tests.tenant_service.test_mark_live_tenant_api.TestMarkLiveTenantAPI | :x: Failed | 0.13s |
| test_mark_live_tenant_returns_200 | tests.tenant_service.test_mark_live_tenant_api.TestMarkLiveTenantAPI | :x: Failed | 0.15s |
| test_mark_live_tenant_without_token_returns_401 | tests.tenant_service.test_mark_live_tenant_api.TestMarkLiveTenantAPI | :x: Failed | 0.00s |
| test_mark_live_tenant_wrong_state_returns_400 | tests.tenant_service.test_mark_live_tenant_api.TestMarkLiveTenantAPI | :x: Failed | 0.19s |
| test_mark_ready_tenant_nonexistent_returns_404 | tests.tenant_service.test_mark_ready_tenant_api.TestMarkReadyTenantAPI | :x: Failed | 0.11s |
| test_mark_ready_tenant_response_contains_lifecycle_fields | tests.tenant_service.test_mark_ready_tenant_api.TestMarkReadyTenantAPI | :x: Failed | 0.15s |
| test_mark_ready_tenant_returns_200_and_ready_status | tests.tenant_service.test_mark_ready_tenant_api.TestMarkReadyTenantAPI | :x: Failed | 0.14s |
| test_mark_ready_tenant_without_token_returns_401 | tests.tenant_service.test_mark_ready_tenant_api.TestMarkReadyTenantAPI | :x: Failed | 0.00s |
| test_prov_notes_nonexistent_returns_404 | tests.tenant_service.test_prov_notes_api.TestProvNotesAPI | :x: Failed | 0.12s |
| test_prov_notes_response_fields | tests.tenant_service.test_prov_notes_api.TestProvNotesAPI | :x: Failed | 0.34s |
| test_prov_notes_response_id_matches_request_number | tests.tenant_service.test_prov_notes_api.TestProvNotesAPI | :x: Failed | 0.18s |
| test_prov_notes_returns_200 | tests.tenant_service.test_prov_notes_api.TestProvNotesAPI | :x: Failed | 0.13s |
| test_prov_notes_with_empty_string_returns_200 | tests.tenant_service.test_prov_notes_api.TestProvNotesAPI | :x: Failed | 0.16s |
| test_prov_notes_without_token_returns_401 | tests.tenant_service.test_prov_notes_api.TestProvNotesAPI | :x: Failed | 0.00s |
| test_provision_tenant_draft_state_returns_404 | tests.tenant_service.test_provision_tenant_api.TestProvisionTenantAPI | :x: Failed | 0.20s |
| test_provision_tenant_nonexistent_returns_404 | tests.tenant_service.test_provision_tenant_api.TestProvisionTenantAPI | :x: Failed | 0.14s |
| test_provision_tenant_without_token_returns_401 | tests.tenant_service.test_provision_tenant_api.TestProvisionTenantAPI | :x: Failed | 0.00s |
| test_resume_tenant_nonexistent_returns_404 | tests.tenant_service.test_resume_tenant_api.TestResumeTenantAPI | :x: Failed | 0.09s |
| test_resume_tenant_response_fields | tests.tenant_service.test_resume_tenant_api.TestResumeTenantAPI | :x: Failed | 0.31s |
| test_resume_tenant_returns_200 | tests.tenant_service.test_resume_tenant_api.TestResumeTenantAPI | :x: Failed | 0.20s |
| test_resume_tenant_status_restores_to_previous | tests.tenant_service.test_resume_tenant_api.TestResumeTenantAPI | :x: Failed | 0.13s |
| test_resume_tenant_without_token_returns_401 | tests.tenant_service.test_resume_tenant_api.TestResumeTenantAPI | :x: Failed | 0.00s |
| test_retry_tenant_nonexistent_returns_404 | tests.tenant_service.test_retry_tenant_api.TestRetryTenantAPI | :x: Failed | 0.09s |
| test_retry_tenant_without_token_returns_401 | tests.tenant_service.test_retry_tenant_api.TestRetryTenantAPI | :x: Failed | 0.00s |
| test_retry_tenant_wrong_state_returns_404 | tests.tenant_service.test_retry_tenant_api.TestRetryTenantAPI | :x: Failed | 0.06s |
| test_return_draft_nonexistent_returns_404 | tests.tenant_service.test_return_draft_tenant_api.TestReturnDraftTenantAPI | :x: Failed | 0.07s |
| test_return_draft_response_fields | tests.tenant_service.test_return_draft_tenant_api.TestReturnDraftTenantAPI | :x: Failed | 0.07s |
| test_return_draft_returns_200 | tests.tenant_service.test_return_draft_tenant_api.TestReturnDraftTenantAPI | :x: Failed | 0.10s |
| test_return_draft_status_changes_to_draft | tests.tenant_service.test_return_draft_tenant_api.TestReturnDraftTenantAPI | :x: Failed | 0.08s |
| test_return_draft_without_token_returns_401 | tests.tenant_service.test_return_draft_tenant_api.TestReturnDraftTenantAPI | :x: Failed | 0.00s |
| test_submit_tenant_nonexistent_returns_404 | tests.tenant_service.test_submit_tenant_api.TestSubmitTenantAPI | :x: Failed | 0.07s |
| test_submit_tenant_response_fields | tests.tenant_service.test_submit_tenant_api.TestSubmitTenantAPI | :x: Failed | 0.08s |
| test_submit_tenant_returns_200 | tests.tenant_service.test_submit_tenant_api.TestSubmitTenantAPI | :x: Failed | 0.07s |
| test_submit_tenant_status_changes_to_submitted | tests.tenant_service.test_submit_tenant_api.TestSubmitTenantAPI | :x: Failed | 0.07s |
| test_submit_tenant_without_token_returns_401 | tests.tenant_service.test_submit_tenant_api.TestSubmitTenantAPI | :x: Failed | 0.00s |
| test_get_audit_logs_high_page_returns_empty_list | tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI | :x: Failed | 0.00s |
| test_get_audit_logs_item_schema_when_non_empty | tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI | :x: Failed | 0.00s |
| test_get_audit_logs_page_size_1_returns_at_most_1_item | tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI | :x: Failed | 0.00s |
| test_get_audit_logs_paged_result_structure | tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI | :x: Failed | 0.00s |
| test_get_audit_logs_response_envelope_fields | tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI | :x: Failed | 0.00s |
| test_get_audit_logs_returns_200 | tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI | :x: Failed | 0.10s |
| test_get_audit_logs_without_token_returns_401 | tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsAPI | :x: Failed | 0.00s |
| test_get_audit_logs_by_request_item_schema_when_non_empty | tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsByRequestAPI | :x: Failed | 0.00s |
| test_get_audit_logs_by_request_nonexistent_returns_empty_list | tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsByRequestAPI | :x: Failed | 0.00s |
| test_get_audit_logs_by_request_response_envelope | tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsByRequestAPI | :x: Failed | 0.00s |
| test_get_audit_logs_by_request_returns_200 | tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsByRequestAPI | :x: Failed | 0.00s |
| test_get_audit_logs_by_request_without_token_returns_401 | tests.tenant_service.test_tenant_audit_logs_api.TestGetAuditLogsByRequestAPI | :x: Failed | 0.00s |
| test_get_all_lookups_data_contains_required_keys | tests.tenant_service.test_tenant_lookups_api.TestGetAllLookupsAPI | :x: Failed | 0.00s |
| test_get_all_lookups_data_values_are_lists | tests.tenant_service.test_tenant_lookups_api.TestGetAllLookupsAPI | :x: Failed | 0.00s |
| test_get_all_lookups_message_matches_contract | tests.tenant_service.test_tenant_lookups_api.TestGetAllLookupsAPI | :x: Failed | 0.00s |
| test_get_all_lookups_response_envelope_fields | tests.tenant_service.test_tenant_lookups_api.TestGetAllLookupsAPI | :x: Failed | 0.00s |
| test_get_all_lookups_returns_200 | tests.tenant_service.test_tenant_lookups_api.TestGetAllLookupsAPI | :x: Failed | 0.07s |
| test_get_all_lookups_without_token_returns_401 | tests.tenant_service.test_tenant_lookups_api.TestGetAllLookupsAPI | :x: Failed | 0.00s |
| test_get_lookups_applications_data_is_list | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsApplicationsAPI | :x: Failed | 0.00s |
| test_get_lookups_applications_item_fields_when_non_empty | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsApplicationsAPI | :x: Failed | 0.00s |
| test_get_lookups_applications_response_envelope_and_success | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsApplicationsAPI | :x: Failed | 0.00s |
| test_get_lookups_applications_returns_200 | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsApplicationsAPI | :x: Failed | 0.00s |
| test_get_lookups_applications_without_token_returns_401 | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsApplicationsAPI | :x: Failed | 0.00s |
| test_get_lookups_contact_types_data_is_list | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsContactTypesAPI | :x: Failed | 0.00s |
| test_get_lookups_contact_types_item_fields_when_non_empty | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsContactTypesAPI | :x: Failed | 0.00s |
| test_get_lookups_contact_types_response_envelope_and_success | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsContactTypesAPI | :x: Failed | 0.00s |
| test_get_lookups_contact_types_returns_200 | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsContactTypesAPI | :x: Failed | 0.00s |
| test_get_lookups_contact_types_without_token_returns_401 | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsContactTypesAPI | :x: Failed | 0.00s |
| test_get_lookups_modules_data_is_list | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsModulesAPI | :x: Failed | 0.00s |
| test_get_lookups_modules_item_fields_when_non_empty | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsModulesAPI | :x: Failed | 0.00s |
| test_get_lookups_modules_response_envelope_and_success | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsModulesAPI | :x: Failed | 0.00s |
| test_get_lookups_modules_returns_200 | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsModulesAPI | :x: Failed | 0.00s |
| test_get_lookups_modules_without_token_returns_401 | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsModulesAPI | :x: Failed | 0.00s |
| test_get_lookups_statuses_data_is_list | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsStatusesAPI | :x: Failed | 0.00s |
| test_get_lookups_statuses_item_fields_when_non_empty | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsStatusesAPI | :x: Failed | 0.00s |
| test_get_lookups_statuses_response_envelope_and_success | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsStatusesAPI | :x: Failed | 0.00s |
| test_get_lookups_statuses_returns_200 | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsStatusesAPI | :x: Failed | 0.00s |
| test_get_lookups_statuses_without_token_returns_401 | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsStatusesAPI | :x: Failed | 0.00s |
| test_get_lookups_subscription_tiers_data_is_list | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsSubscriptionTiersAPI | :x: Failed | 0.00s |
| test_get_lookups_subscription_tiers_item_fields_when_non_empty | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsSubscriptionTiersAPI | :x: Failed | 0.00s |
| test_get_lookups_subscription_tiers_response_envelope_and_success | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsSubscriptionTiersAPI | :x: Failed | 0.00s |
| test_get_lookups_subscription_tiers_returns_200 | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsSubscriptionTiersAPI | :x: Failed | 0.00s |
| test_get_lookups_subscription_tiers_without_token_returns_401 | tests.tenant_service.test_tenant_lookups_api.TestGetLookupsSubscriptionTiersAPI | :x: Failed | 0.00s |
| test_get_provisioning_status_data_fields | tests.tenant_service.test_tenant_provisioning_status_api.TestGetProvisioningStatusAPI | :x: Failed | 0.07s |
| test_get_provisioning_status_nonexistent_returns_404 | tests.tenant_service.test_tenant_provisioning_status_api.TestGetProvisioningStatusAPI | :x: Failed | 0.06s |
| test_get_provisioning_status_request_number_matches | tests.tenant_service.test_tenant_provisioning_status_api.TestGetProvisioningStatusAPI | :x: Failed | 0.06s |
| test_get_provisioning_status_response_envelope | tests.tenant_service.test_tenant_provisioning_status_api.TestGetProvisioningStatusAPI | :x: Failed | 0.12s |
| test_get_provisioning_status_returns_200 | tests.tenant_service.test_tenant_provisioning_status_api.TestGetProvisioningStatusAPI | :x: Failed | 0.08s |
| test_get_provisioning_status_without_token_returns_401 | tests.tenant_service.test_tenant_provisioning_status_api.TestGetProvisioningStatusAPI | :x: Failed | 0.00s |
| test_record_provisioning_status_invalid_token_returns_401 | tests.tenant_service.test_tenant_provisioning_status_api.TestRecordProvisioningStatusAPI | :x: Failed | 0.00s |
| test_record_provisioning_status_missing_token_returns_401 | tests.tenant_service.test_tenant_provisioning_status_api.TestRecordProvisioningStatusAPI | :x: Failed | 0.00s |
| test_root_also_accessible_with_auth_token | tests.tenant_service.test_tenant_root_api.TestTenantRootAPI | :x: Failed | 0.08s |
| test_root_body_contains_running_message | tests.tenant_service.test_tenant_root_api.TestTenantRootAPI | :x: Failed | 0.00s |
| test_root_is_publicly_accessible | tests.tenant_service.test_tenant_root_api.TestTenantRootAPI | :x: Failed | 0.00s |
| test_root_returns_200 | tests.tenant_service.test_tenant_root_api.TestTenantRootAPI | :x: Failed | 0.00s |
| test_update_checklist_nonexistent_request_number_returns_404 | tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI | :x: Failed | 0.09s |
| test_update_checklist_response_contains_expected_fields | tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI | :x: Failed | 0.07s |
| test_update_checklist_response_id_matches_request_number | tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI | :x: Failed | 0.09s |
| test_update_checklist_returns_200 | tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI | :x: Failed | 0.07s |
| test_update_checklist_with_empty_list_returns_200 | tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI | :x: Failed | 0.13s |
| test_update_checklist_with_multiple_items_returns_200 | tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI | :x: Failed | 0.09s |
| test_update_checklist_without_token_returns_401 | tests.tenant_service.test_update_checklist_api.TestUpdateChecklistAPI | :x: Failed | 0.00s |
| test_update_tenant_by_id_nonexistent_guid_returns_404 | tests.tenant_service.test_update_tenant_by_id_api.TestUpdateTenantByIdAPI | :x: Failed | 0.07s |
| test_update_tenant_by_id_without_token_returns_401 | tests.tenant_service.test_update_tenant_by_id_api.TestUpdateTenantByIdAPI | :x: Failed | 0.00s |
| test_update_tenant_by_request_number_nonexistent_returns_404 | tests.tenant_service.test_update_tenant_by_request_number_api.TestUpdateTenantByRequestNumberAPI | :x: Failed | 0.07s |
| test_update_tenant_by_request_number_reflects_update | tests.tenant_service.test_update_tenant_by_request_number_api.TestUpdateTenantByRequestNumberAPI | :x: Failed | 0.07s |
| test_update_tenant_by_request_number_response_fields | tests.tenant_service.test_update_tenant_by_request_number_api.TestUpdateTenantByRequestNumberAPI | :x: Failed | 0.07s |
| test_update_tenant_by_request_number_returns_200 | tests.tenant_service.test_update_tenant_by_request_number_api.TestUpdateTenantByRequestNumberAPI | :x: Failed | 0.07s |
| test_update_tenant_by_request_number_without_token_returns_401 | tests.tenant_service.test_update_tenant_by_request_number_api.TestUpdateTenantByRequestNumberAPI | :x: Failed | 0.00s |
| test_update_draft_name_is_reflected_in_response | tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI | :x: Failed | 0.06s |
| test_update_draft_nonexistent_id_returns_404 | tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI | :x: Failed | 0.06s |
| test_update_draft_response_contains_expected_fields | tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI | :x: Failed | 0.08s |
| test_update_draft_returns_200 | tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI | :x: Failed | 0.08s |
| test_update_draft_status_passthrough_when_supplied_in_body | tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI | :x: Failed | 0.07s |
| test_update_draft_submitted_by_passthrough_when_supplied_in_body | tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI | :x: Failed | 0.07s |
| test_update_draft_without_token_returns_401 | tests.tenant_service.test_update_tenant_draft_api.TestUpdateTenantDraftAPI | :x: Failed | 0.00s |
| test_validate_code_empty_body_returns_200 | tests.tenant_service.test_validate_code_api.TestValidateCodeAPI | :x: Failed | 0.08s |
| test_validate_code_empty_string_returns_200 | tests.tenant_service.test_validate_code_api.TestValidateCodeAPI | :x: Failed | 0.15s |
| test_validate_code_response_contains_available_field | tests.tenant_service.test_validate_code_api.TestValidateCodeAPI | :x: Failed | 0.06s |
| test_validate_code_response_envelope_fields | tests.tenant_service.test_validate_code_api.TestValidateCodeAPI | :x: Failed | 0.06s |
| test_validate_code_returns_200 | tests.tenant_service.test_validate_code_api.TestValidateCodeAPI | :x: Failed | 0.06s |
| test_validate_code_with_bearer_token_also_returns_200 | tests.tenant_service.test_validate_code_api.TestValidateCodeAPI | :x: Failed | 0.08s |
| test_validate_code_without_bearer_token_returns_200 | tests.tenant_service.test_validate_code_api.TestValidateCodeAPI | :x: Failed | 0.00s |
| test_verify_customer_login_missing_fields_returns_400 | tests.tenant_service.test_verify_customer_login_api.TestVerifyCustomerLoginAPI | :x: Failed | 0.10s |
| test_verify_customer_login_nonexistent_returns_404 | tests.tenant_service.test_verify_customer_login_api.TestVerifyCustomerLoginAPI | :x: Failed | 0.07s |
| test_verify_customer_login_without_token_returns_401 | tests.tenant_service.test_verify_customer_login_api.TestVerifyCustomerLoginAPI | :x: Failed | 0.00s |
| test_verify_customer_login_wrong_state_returns_400 | tests.tenant_service.test_verify_customer_login_api.TestVerifyCustomerLoginAPI | :x: Failed | 0.07s |
| test_verify_url_missing_app_id_returns_400 | tests.tenant_service.test_verify_url_api.TestVerifyUrlAPI | :x: Failed | 0.09s |
| test_verify_url_nonexistent_returns_404 | tests.tenant_service.test_verify_url_api.TestVerifyUrlAPI | :x: Failed | 0.08s |
| test_verify_url_null_app_id_returns_400 | tests.tenant_service.test_verify_url_api.TestVerifyUrlAPI | :x: Failed | 0.10s |
| test_verify_url_without_token_returns_401 | tests.tenant_service.test_verify_url_api.TestVerifyUrlAPI | :x: Failed | 0.00s |
| test_verify_url_wrong_state_returns_400 | tests.tenant_service.test_verify_url_api.TestVerifyUrlAPI | :x: Failed | 0.10s |
| test_delete_tenant_get_after_delete_returns_404 | tests.tenant_service.test_delete_tenant_api.TestDeleteTenantAPI | :fast_forward: Skipped | 0.07s |
| test_delete_tenant_response_is_json | tests.tenant_service.test_delete_tenant_api.TestDeleteTenantAPI | :fast_forward: Skipped | 0.19s |
| test_delete_tenant_returns_200 | tests.tenant_service.test_delete_tenant_api.TestDeleteTenantAPI | :fast_forward: Skipped | 0.08s |
| test_delete_tenant_second_delete_returns_404 | tests.tenant_service.test_delete_tenant_api.TestDeleteTenantAPI | :fast_forward: Skipped | 0.13s |
| test_get_tenant_by_id_data_contains_expected_fields | tests.tenant_service.test_get_tenant_by_id_api.TestGetTenantByIdAPI | :fast_forward: Skipped | 0.08s |
| test_get_tenant_by_id_response_envelope_fields | tests.tenant_service.test_get_tenant_by_id_api.TestGetTenantByIdAPI | :fast_forward: Skipped | 0.09s |
| test_get_tenant_by_id_returns_200 | tests.tenant_service.test_get_tenant_by_id_api.TestGetTenantByIdAPI | :fast_forward: Skipped | 0.09s |
| test_get_tenant_by_id_returns_correct_id | tests.tenant_service.test_get_tenant_by_id_api.TestGetTenantByIdAPI | :fast_forward: Skipped | 1.08s |
| test_update_tenant_by_id_returns_200 | tests.tenant_service.test_update_tenant_by_id_api.TestUpdateTenantByIdAPI | :fast_forward: Skipped | 0.07s |
| test_update_tenant_by_id_validation_error_returns_400 | tests.tenant_service.test_update_tenant_by_id_api.TestUpdateTenantByIdAPI | :fast_forward: Skipped | 0.12s |

</details>

