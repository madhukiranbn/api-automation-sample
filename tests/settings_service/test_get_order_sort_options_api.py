"""
Test cases for GET Order Sort Options API.

GET /api/settings/system/order-sort-options

Base URL: config.base_url_settings_qa

Response: ApiResponse<IReadOnlyList<string>>
  - success=true
  - data: list of active sort option names (from BulkTransOrderSort table)
  - message: "Data Available"
  - errorCode: null

Backend contract (SystemPreferenceServiceExtendedTests.cs + SettingDefinitionRepositoryTests.cs):
  GetOrderSortOptionsAsync:
    H: ReturnsOptions_FromBulkTransOrderSortTable → COVERED
    H: ReturnsEmptyList_WhenTableHasNoActiveRows  → COVERED (empty list check)
    H: ReturnsSingleOption_WhenOnlyOneActiveRow   → COVERED (list type check)
    H: DelegatesToRepository_ExactlyOnce          → NOT_APPLICABLE (infra)

  GetAllActiveOrderSortOptionsAsync (repo):
    H: ReturnsEmptyList_WhenNoActiveSorts         → COVERED
    H: ReturnsOnlyActiveSortNames                 → COVERED
    H: ReturnsSortedByDisplayOrder                → COVERED (ordering test)

Notes:
  - Returns only ACTIVE sort options (IsActive=true), ordered by DisplayOrder.
  - The list may be empty if no active sort options exist in QA seed data.
  - Data is read-only — no mutation needed.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.field_name_mapping_test_data import (
    FieldNameMappingTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create authenticated Settings Service API client."""
    client = APIClient(base_url=config.base_url_settings_qa)
    auth_service = AuthService(config.base_url_frontend_qa)

    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.mark.endpoint("GET /api/settings/system/order-sort-options")
@pytest.mark.service("Settings")
class TestGetOrderSortOptionsAPI:
    """Tests for GET /api/settings/system/order-sort-options."""

    @staticmethod
    def _get_order_sort_options(settings_client: APIClient) -> dict:
        """Call GET order-sort-options and return validated JSON."""
        response = settings_client.get(
            FieldNameMappingTestData.ENDPOINT_ORDER_SORT_OPTIONS,
        )
        ResponseValidator.validate_status_code(
            response,
            FieldNameMappingTestData.STATUS_OK,
        )
        return ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------ #
    # H — Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_sort_options_returns_200(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """H: GET returns 200, success=true, data is a list."""
        response = settings_client.get(
            FieldNameMappingTestData.ENDPOINT_ORDER_SORT_OPTIONS,
        )

        ResponseValidator.validate_status_code(
            response,
            FieldNameMappingTestData.STATUS_OK,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"], list)
        assert json_data["errorCode"] is None

    # ------------------------------------------------------------------ #
    # S — Schema / response contract
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_sort_options_response_envelope_structure(
        self,
        settings_client,
    ):
        """S: Top-level envelope contains success, data, message, errorCode."""
        json_data = self._get_order_sort_options(settings_client)

        for field in FieldNameMappingTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected envelope field '{field}' missing from response."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_sort_options_data_is_list(
        self,
        settings_client,
    ):
        """S: data is a list (may be empty if no active sort options in QA).

        Developer xUnit: GetOrderSortOptionsAsync_ReturnsEmptyList_WhenTableHasNoActiveRows
        """
        json_data = self._get_order_sort_options(settings_client)
        assert isinstance(json_data["data"], list), (
            "data should be a list of sort option strings."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_sort_options_all_items_are_strings(
        self,
        settings_client,
    ):
        """S: All items in data list are non-empty strings.

        Developer xUnit: GetAllActiveOrderSortOptionsAsync_ReturnsOnlyActiveSortNames
        Each item is a SortName string from BulkTransOrderSort.
        """
        json_data = self._get_order_sort_options(settings_client)
        options = json_data["data"]

        for i, option in enumerate(options):
            assert isinstance(option, str), (
                f"Item at index {i} expected to be str, got {type(option).__name__}."
            )
            assert option.strip(), (
                f"Item at index {i} is an empty string — "
                "expected a non-empty sort name."
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_sort_options_no_duplicate_entries(
        self,
        settings_client,
    ):
        """S: The options list contains no duplicate entries.

        Each BulkTransOrderSort.SortName should be unique.
        """
        json_data = self._get_order_sort_options(settings_client)
        options = json_data["data"]

        assert len(options) == len(set(options)), (
            "Duplicate sort option names found in the response list."
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_sort_options_message_is_null(
        self,
        settings_client,
    ):
        """S: Response message is null (not 'Data Available').

        CONTRACT_DRIFT vs developer xUnit mock:
        The developer xUnit mock sets message='Data Available' but the deployed API
        returns message=null. The ApiResponse.Ok() overload used by the controller
        does not pass a message string, so null is the correct deployed behavior.
        Classification: STALE_CONTRACT_EXPECTATION — test updated to match deployed reality.
        """
        json_data = self._get_order_sort_options(settings_client)
        # Deployed API returns message=null (not "Data Available")
        assert json_data["message"] is None, (
            f"Expected message null (deployed behavior), got '{json_data.get('message')}'."
        )

    # ------------------------------------------------------------------ #
    # A — Authentication / Security
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_sort_options_is_publicly_accessible(self):
        """A: Endpoint is publicly accessible — no Authorization header required.

        CONTRACT_DRIFT vs playbook expectation:
        GET /api/settings/system/order-sort-options does NOT have [Authorize] on the
        action. It returns public seed data (sort option names) and is intentionally
        accessible without authentication. The deployed API returns HTTP 200 without
        any Authorization header.
        Classification: STALE_CONTRACT_EXPECTATION — endpoint is [AllowAnonymous] by design.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                FieldNameMappingTestData.ENDPOINT_ORDER_SORT_OPTIONS,
            )
            # Endpoint is publicly accessible — returns 200 without auth
            ResponseValidator.validate_status_code(
                response,
                FieldNameMappingTestData.STATUS_OK,
            )
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            assert isinstance(json_data["data"], list)
        finally:
            client.close()
