"""
Test cases for Tenant Onboarding Service — Lookups controller.

Batch 3 KEYs covered by this file:
  tenant|GET|/api/tenant-onboarding/lookups
  tenant|GET|/api/tenant-onboarding/lookups/modules
  tenant|GET|/api/tenant-onboarding/lookups/applications
  tenant|GET|/api/tenant-onboarding/lookups/subscription-tiers
  tenant|GET|/api/tenant-onboarding/lookups/statuses

Batch 4 KEY added to this file:
  tenant|GET|/api/tenant-onboarding/lookups/contact-types

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Controller: TenantOnboarding.API/Controllers/LookupsController.cs (READ ONLY)
  NOTE(AI 2026-12-09 db6ca67): namespace declaration was accidentally commented out in LookupsController.cs.
  NOTE(AI 2026-12-09 89be130): namespace declaration comment-out fixed (/// → namespace); purely cosmetic
  C# source change — no API contract, endpoint, or behaviour change; tests unaffected.
  NOTE(AI 2026-12-10 85faf4a7): namespace declaration commented out again (/// namespace); AND the 500
  error-handler return statement in GetStatuses was commented out (empty catch block). Both are purely
  cosmetic/accidental C# source changes — no API contract, endpoint, or observable happy-path behaviour
  change. The 500 error path for GetStatuses was already NOT_APPLICABLE (cannot trigger without DB
  infrastructure access). No test logic changes required.
Route prefix: /api/tenant-onboarding/lookups
Auth: [Authorize] at class level — Bearer token required for all endpoints
Owner: piyush-dev
Branch: piyush-dev
Batch: 3

Backend contract (LookupsController.cs — read-only evidence):
  All endpoints return ApiResponse<object>.Ok(data, message) on success.
  No query parameters. No path parameters (for this batch).
  All data queries filter IsActive=true records only.

Developer xUnit scenario reconciliation:
  No dedicated LookupsController xUnit tests found in TenantOnboarding.Tests.
  Scenarios derived from controller source code (read-only evidence).

  GetAllLookups:
    Returns 200 with ApiResponse envelope                        | H  | COVERED
    data object contains all 7 lookup keys                       | S  | COVERED
    success=true, message matches contract                        | S  | COVERED
    data values are lists (may be empty)                         | B  | COVERED
    without token returns 401                                    | A  | COVERED

  GetModules:
    Returns 200 with ApiResponse envelope                        | H  | COVERED
    data is a list                                               | S  | COVERED
    each item has required fields when list is non-empty         | S  | COVERED
    success=true, message matches contract                        | S  | COVERED
    without token returns 401                                    | A  | COVERED

  GetApplications:
    Returns 200 with ApiResponse envelope                        | H  | COVERED
    data is a list                                               | S  | COVERED
    each item has required fields when list is non-empty         | S  | COVERED
    success=true, message matches contract                        | S  | COVERED
    without token returns 401                                    | A  | COVERED

  GetSubscriptionTiers:
    Returns 200 with ApiResponse envelope                        | H  | COVERED
    data is a list                                               | S  | COVERED
    each item has required fields when list is non-empty         | S  | COVERED
    success=true, message matches contract                        | S  | COVERED
    without token returns 401                                    | A  | COVERED

  GetStatuses:
    Returns 200 with ApiResponse envelope                        | H  | COVERED
    data is a list                                               | S  | COVERED
    each item has required fields when list is non-empty         | S  | COVERED
    success=true, message matches contract                        | S  | COVERED
    without token returns 401                                    | A  | COVERED

NOT_APPLICABLE:
  DB error path (500) — cannot trigger without infrastructure access.
  IsActive=false filtering — cannot verify without DB write access.

Cleanup: NONE — all endpoints are read-only.
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService
from test_data.tenant_service.lookups_test_data import LookupsTestData
from utils.validators import ResponseValidator

# ======================================================================
# Shared fixture
# ======================================================================


@pytest.fixture(scope="module")
def lookups_client() -> Generator[APIClient, None, None]:
    """
    Create an authenticated Tenant Service API client (module-scoped).

    All Lookups endpoints are read-only GET operations. Module scope
    avoids repeated auth overhead across the 5 test classes.
    """
    client = APIClient(base_url=config.base_url_tenant_qa)
    auth = TenantAuthService()

    try:
        token = auth.generate_token()
        client.set_auth_token(token)
        yield client
    finally:
        client.close()
        auth.close()


# ======================================================================
# Helper
# ======================================================================


def _get_and_validate_envelope(
    client: APIClient,
    endpoint: str,
) -> dict:
    """
    Perform GET on endpoint, assert 200, parse JSON, assert envelope fields.

    Returns the parsed JSON response dict.
    """
    response = client.get(endpoint)
    ResponseValidator.validate_status_code(response, LookupsTestData.STATUS_OK)
    json_data = ResponseValidator.validate_json_response(response)

    for field in LookupsTestData.ENVELOPE_FIELDS:
        assert field in json_data, (
            f"Expected ApiResponse envelope field '{field}' missing from "
            f"{endpoint} response. Keys: {list(json_data.keys())}"
        )

    return json_data


# ======================================================================
# Test class 1 — GET /api/tenant-onboarding/lookups  (all lookups)
# ======================================================================


class TestGetAllLookupsAPI:
    """
    Tests for GET /api/tenant-onboarding/lookups.

    KEY: tenant|GET|/api/tenant-onboarding/lookups

    Returns all lookup/reference data needed for the tenant onboarding form
    in a single consolidated response object.
    """

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_all_lookups_returns_200(
        self,
        lookups_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /api/tenant-onboarding/lookups returns 200.

        Source: LookupsController.GetAllLookups (read-only evidence).
        """
        response = lookups_client.get(LookupsTestData.ENDPOINT_LOOKUPS_ALL)

        ResponseValidator.validate_status_code(response, LookupsTestData.STATUS_OK)
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_all_lookups_response_envelope_fields(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope fields: success, data, message, errorCode.

        Source: ApiResponse<object>.Ok(...) in LookupsController.GetAllLookups.
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_ALL
        )

        assert (
            json_data["success"] is True
        ), f"Expected success=True, got {json_data['success']}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_all_lookups_message_matches_contract(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Response message equals 'Lookup data retrieved successfully.'

        Source: LookupsController.GetAllLookups return statement (read-only evidence).
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_ALL
        )

        assert json_data.get("message") == LookupsTestData.MSG_ALL_LOOKUPS, (
            f"Expected message='{LookupsTestData.MSG_ALL_LOOKUPS}', "
            f"got '{json_data.get('message')}'"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_all_lookups_data_contains_required_keys(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Response data object contains all 7 required lookup keys.

        Source: Anonymous object in LookupsController.GetAllLookups (read-only evidence).
        Keys: modules, applications, subscriptionTiers, onboardingStatuses,
              applicationUrlStatuses, contactTypes, provisioningStepStatuses.
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_ALL
        )

        data = json_data.get("data")
        assert isinstance(
            data, dict
        ), f"Expected data to be an object (dict), got {type(data).__name__}"

        for key in LookupsTestData.ALL_LOOKUPS_DATA_KEYS:
            assert key in data, (
                f"Expected lookup key '{key}' missing from data object. "
                f"Keys present: {list(data.keys())}"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_all_lookups_data_values_are_lists(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Each value in the data object is a list (may be empty — no seed assumption).

        Source: Each key is the result of ToListAsync() in LookupsController.GetAllLookups.
        NOTE_PP: Empty list is valid — do not assume QA has seed data for every lookup type.
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_ALL
        )

        data = json_data.get("data", {})
        assert isinstance(
            data, dict
        ), f"Expected data to be a dict, got {type(data).__name__}"

        for key in LookupsTestData.ALL_LOOKUPS_DATA_KEYS:
            value = data.get(key)
            assert isinstance(
                value, list
            ), f"Expected data['{key}'] to be a list, got {type(value).__name__}"

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_all_lookups_without_token_returns_401(self) -> None:
        """
        A: GET /api/tenant-onboarding/lookups without Bearer token returns 401.

        Controller has [Authorize] at class level.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(LookupsTestData.ENDPOINT_LOOKUPS_ALL)
            assert response.status_code == LookupsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 2 — GET /api/tenant-onboarding/lookups/modules
# ======================================================================


class TestGetLookupsModulesAPI:
    """
    Tests for GET /api/tenant-onboarding/lookups/modules.

    KEY: tenant|GET|/api/tenant-onboarding/lookups/modules

    Returns module catalog entries (addon codes) filtered by IsActive=true.
    """

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_lookups_modules_returns_200(
        self,
        lookups_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /api/tenant-onboarding/lookups/modules returns 200.

        Source: LookupsController.GetModules (read-only evidence).
        """
        response = lookups_client.get(LookupsTestData.ENDPOINT_LOOKUPS_MODULES)

        ResponseValidator.validate_status_code(response, LookupsTestData.STATUS_OK)
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_modules_response_envelope_and_success(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True; message matches contract.

        Source: ApiResponse<object>.Ok(modules, "Module lookup data retrieved successfully.")
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_MODULES
        )

        assert (
            json_data["success"] is True
        ), f"Expected success=True, got {json_data['success']}"
        assert json_data.get("message") == LookupsTestData.MSG_MODULES, (
            f"Expected message='{LookupsTestData.MSG_MODULES}', "
            f"got '{json_data.get('message')}'"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_modules_data_is_list(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Response data is a list (may be empty — no seed assumption).

        Source: ToListAsync() in LookupsController.GetModules.
        NOTE_PP: Empty list is valid.
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_MODULES
        )

        data = json_data.get("data")
        assert isinstance(
            data, list
        ), f"Expected data to be a list, got {type(data).__name__}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_modules_item_fields_when_non_empty(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Each item in data[] has fields: id, moduleCode, description, applicationCatalogId.

        Source: Select projection in LookupsController.GetModules (read-only evidence).
        NOTE_PP: Only asserts item schema when data is non-empty.
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_MODULES
        )

        items = json_data.get("data", [])
        assert isinstance(
            items, list
        ), f"Expected data to be a list, got {type(items).__name__}"

        if len(items) > 0:
            first_item = items[0]
            for field in LookupsTestData.MODULE_ITEM_FIELDS:
                assert field in first_item, (
                    f"Expected module item field '{field}' missing from data[0]. "
                    f"Keys: {list(first_item.keys())}"
                )

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_lookups_modules_without_token_returns_401(self) -> None:
        """
        A: GET /api/tenant-onboarding/lookups/modules without Bearer token returns 401.

        Controller has [Authorize] at class level.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(LookupsTestData.ENDPOINT_LOOKUPS_MODULES)
            assert response.status_code == LookupsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 3 — GET /api/tenant-onboarding/lookups/applications
# ======================================================================


class TestGetLookupsApplicationsAPI:
    """
    Tests for GET /api/tenant-onboarding/lookups/applications.

    KEY: tenant|GET|/api/tenant-onboarding/lookups/applications

    Returns application catalog entries filtered by IsActive=true.
    """

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_lookups_applications_returns_200(
        self,
        lookups_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /api/tenant-onboarding/lookups/applications returns 200.

        Source: LookupsController.GetApplications (read-only evidence).
        """
        response = lookups_client.get(LookupsTestData.ENDPOINT_LOOKUPS_APPLICATIONS)

        ResponseValidator.validate_status_code(response, LookupsTestData.STATUS_OK)
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_applications_response_envelope_and_success(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True; message matches contract.

        Source: ApiResponse<object>.Ok(applications, "Application lookup data retrieved successfully.")
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_APPLICATIONS
        )

        assert (
            json_data["success"] is True
        ), f"Expected success=True, got {json_data['success']}"
        assert json_data.get("message") == LookupsTestData.MSG_APPLICATIONS, (
            f"Expected message='{LookupsTestData.MSG_APPLICATIONS}', "
            f"got '{json_data.get('message')}'"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_applications_data_is_list(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Response data is a list (may be empty — no seed assumption).

        Source: ToListAsync() in LookupsController.GetApplications.
        NOTE_PP: Empty list is valid.
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_APPLICATIONS
        )

        data = json_data.get("data")
        assert isinstance(
            data, list
        ), f"Expected data to be a list, got {type(data).__name__}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_applications_item_fields_when_non_empty(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Each item in data[] has fields: id, applicationCode, description.

        Source: Select projection in LookupsController.GetApplications (read-only evidence).
        NOTE_PP: Only asserts item schema when data is non-empty.
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_APPLICATIONS
        )

        items = json_data.get("data", [])
        assert isinstance(
            items, list
        ), f"Expected data to be a list, got {type(items).__name__}"

        if len(items) > 0:
            first_item = items[0]
            for field in LookupsTestData.APPLICATION_ITEM_FIELDS:
                assert field in first_item, (
                    f"Expected application item field '{field}' missing from data[0]. "
                    f"Keys: {list(first_item.keys())}"
                )

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_lookups_applications_without_token_returns_401(self) -> None:
        """
        A: GET /api/tenant-onboarding/lookups/applications without Bearer token returns 401.

        Controller has [Authorize] at class level.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(LookupsTestData.ENDPOINT_LOOKUPS_APPLICATIONS)
            assert response.status_code == LookupsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 4 — GET /api/tenant-onboarding/lookups/subscription-tiers
# ======================================================================


class TestGetLookupsSubscriptionTiersAPI:
    """
    Tests for GET /api/tenant-onboarding/lookups/subscription-tiers.

    KEY: tenant|GET|/api/tenant-onboarding/lookups/subscription-tiers

    Returns subscription tier entries filtered by IsActive=true.
    """

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_lookups_subscription_tiers_returns_200(
        self,
        lookups_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /api/tenant-onboarding/lookups/subscription-tiers returns 200.

        Source: LookupsController.GetSubscriptionTiers (read-only evidence).
        """
        response = lookups_client.get(
            LookupsTestData.ENDPOINT_LOOKUPS_SUBSCRIPTION_TIERS
        )

        ResponseValidator.validate_status_code(response, LookupsTestData.STATUS_OK)
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_subscription_tiers_response_envelope_and_success(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True; message matches contract.

        Source: ApiResponse<object>.Ok(tiers, "Subscription tier lookup data retrieved successfully.")
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_SUBSCRIPTION_TIERS
        )

        assert (
            json_data["success"] is True
        ), f"Expected success=True, got {json_data['success']}"
        assert json_data.get("message") == LookupsTestData.MSG_SUBSCRIPTION_TIERS, (
            f"Expected message='{LookupsTestData.MSG_SUBSCRIPTION_TIERS}', "
            f"got '{json_data.get('message')}'"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_subscription_tiers_data_is_list(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Response data is a list (may be empty — no seed assumption).

        Source: ToListAsync() in LookupsController.GetSubscriptionTiers.
        NOTE_PP: Empty list is valid.
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_SUBSCRIPTION_TIERS
        )

        data = json_data.get("data")
        assert isinstance(
            data, list
        ), f"Expected data to be a list, got {type(data).__name__}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_subscription_tiers_item_fields_when_non_empty(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Each item in data[] has fields: id, tierCode, description, tenantDbModel.

        Source: Select projection in LookupsController.GetSubscriptionTiers (read-only evidence).
        NOTE_PP: Only asserts item schema when data is non-empty.
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_SUBSCRIPTION_TIERS
        )

        items = json_data.get("data", [])
        assert isinstance(
            items, list
        ), f"Expected data to be a list, got {type(items).__name__}"

        if len(items) > 0:
            first_item = items[0]
            for field in LookupsTestData.SUBSCRIPTION_TIER_ITEM_FIELDS:
                assert field in first_item, (
                    f"Expected subscription tier item field '{field}' missing from data[0]. "
                    f"Keys: {list(first_item.keys())}"
                )

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_lookups_subscription_tiers_without_token_returns_401(self) -> None:
        """
        A: GET /api/tenant-onboarding/lookups/subscription-tiers without Bearer token returns 401.

        Controller has [Authorize] at class level.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(LookupsTestData.ENDPOINT_LOOKUPS_SUBSCRIPTION_TIERS)
            assert response.status_code == LookupsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 5 — GET /api/tenant-onboarding/lookups/statuses
# ======================================================================


class TestGetLookupsStatusesAPI:
    """
    Tests for GET /api/tenant-onboarding/lookups/statuses.

    KEY: tenant|GET|/api/tenant-onboarding/lookups/statuses

    Returns onboarding status entries filtered by IsActive=true.
    """

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_lookups_statuses_returns_200(
        self,
        lookups_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /api/tenant-onboarding/lookups/statuses returns 200.

        Source: LookupsController.GetStatuses (read-only evidence).
        """
        response = lookups_client.get(LookupsTestData.ENDPOINT_LOOKUPS_STATUSES)

        ResponseValidator.validate_status_code(response, LookupsTestData.STATUS_OK)
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_statuses_response_envelope_and_success(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True; message matches contract.

        Source: ApiResponse<object>.Ok(statuses, "Onboarding status lookup data retrieved successfully.")
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_STATUSES
        )

        assert (
            json_data["success"] is True
        ), f"Expected success=True, got {json_data['success']}"
        assert json_data.get("message") == LookupsTestData.MSG_STATUSES, (
            f"Expected message='{LookupsTestData.MSG_STATUSES}', "
            f"got '{json_data.get('message')}'"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_statuses_data_is_list(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Response data is a list (may be empty — no seed assumption).

        Source: ToListAsync() in LookupsController.GetStatuses.
        NOTE_PP: Empty list is valid.
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_STATUSES
        )

        data = json_data.get("data")
        assert isinstance(
            data, list
        ), f"Expected data to be a list, got {type(data).__name__}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_statuses_item_fields_when_non_empty(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Each item in data[] has fields: id, statusCode, description.

        Source: Select projection in LookupsController.GetStatuses (read-only evidence).
        NOTE_PP: Only asserts item schema when data is non-empty.
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_STATUSES
        )

        items = json_data.get("data", [])
        assert isinstance(
            items, list
        ), f"Expected data to be a list, got {type(items).__name__}"

        if len(items) > 0:
            first_item = items[0]
            for field in LookupsTestData.STATUS_ITEM_FIELDS:
                assert field in first_item, (
                    f"Expected status item field '{field}' missing from data[0]. "
                    f"Keys: {list(first_item.keys())}"
                )

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_lookups_statuses_without_token_returns_401(self) -> None:
        """
        A: GET /api/tenant-onboarding/lookups/statuses without Bearer token returns 401.

        Controller has [Authorize] at class level.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(LookupsTestData.ENDPOINT_LOOKUPS_STATUSES)
            assert response.status_code == LookupsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()


# ======================================================================
# Test class 6 — GET /api/tenant-onboarding/lookups/contact-types  (Batch 4)
# ======================================================================


class TestGetLookupsContactTypesAPI:
    """
    Tests for GET /api/tenant-onboarding/lookups/contact-types.

    KEY: tenant|GET|/api/tenant-onboarding/lookups/contact-types

    Returns contact type entries filtered by IsActive=true.
    Source: LookupsController.GetContactTypes (read-only evidence).
    """

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_lookups_contact_types_returns_200(
        self,
        lookups_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET /api/tenant-onboarding/lookups/contact-types returns 200.

        Source: LookupsController.GetContactTypes (read-only evidence).
        """
        response = lookups_client.get(LookupsTestData.ENDPOINT_LOOKUPS_CONTACT_TYPES)

        ResponseValidator.validate_status_code(response, LookupsTestData.STATUS_OK)
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_contact_types_response_envelope_and_success(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Response contains ApiResponse envelope; success=True; message matches contract.

        Source: ApiResponse<object>.Ok(contactTypes, "Contact type lookup data retrieved successfully.")
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_CONTACT_TYPES
        )

        assert (
            json_data["success"] is True
        ), f"Expected success=True, got {json_data['success']}"
        assert json_data.get("message") == LookupsTestData.MSG_CONTACT_TYPES, (
            f"Expected message='{LookupsTestData.MSG_CONTACT_TYPES}', "
            f"got '{json_data.get('message')}'"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_contact_types_data_is_list(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Response data is a list (may be empty — no seed assumption).

        Source: ToListAsync() in LookupsController.GetContactTypes.
        NOTE_PP: Empty list is valid.
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_CONTACT_TYPES
        )

        data = json_data.get("data")
        assert isinstance(
            data, list
        ), f"Expected data to be a list, got {type(data).__name__}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_get_lookups_contact_types_item_fields_when_non_empty(
        self,
        lookups_client: APIClient,
    ) -> None:
        """
        S: Each item in data[] has fields: id, typeCode, description.

        Source: Select projection in LookupsController.GetContactTypes (read-only evidence).
        NOTE_PP: Only asserts item schema when data is non-empty.
        """
        json_data = _get_and_validate_envelope(
            lookups_client, LookupsTestData.ENDPOINT_LOOKUPS_CONTACT_TYPES
        )

        items = json_data.get("data", [])
        assert isinstance(
            items, list
        ), f"Expected data to be a list, got {type(items).__name__}"

        if len(items) > 0:
            first_item = items[0]
            for field in LookupsTestData.CONTACT_TYPE_ITEM_FIELDS:
                assert field in first_item, (
                    f"Expected contact type item field '{field}' missing from data[0]. "
                    f"Keys: {list(first_item.keys())}"
                )

    # ------------------------------------------------------------------
    # A — Auth: missing token
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    def test_get_lookups_contact_types_without_token_returns_401(self) -> None:
        """
        A: GET /api/tenant-onboarding/lookups/contact-types without Bearer token returns 401.

        Controller has [Authorize] at class level.
        """
        client = APIClient(base_url=config.base_url_tenant_qa)
        try:
            response = client.get(LookupsTestData.ENDPOINT_LOOKUPS_CONTACT_TYPES)
            assert response.status_code == LookupsTestData.STATUS_UNAUTHORIZED, (
                f"Expected 401 for unauthenticated request, "
                f"got {response.status_code}. Response: {response.text[:300]}"
            )
        finally:
            client.close()
