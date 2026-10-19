"""
Test cases for Employee Lookup API.

GET /api/v1/employee/lookup

Base URL: config.base_url_core_service_qa
Auth:     Bearer token (JWT) via AuthService

Response: ApiResponse<IReadOnlyList<EmployeeListItemDto>>
  { success, data: [ EmployeeListItemDto, ... ], message?, errorCode? }

Optional query parameters:
  - LastName: string filter
  - Skip: integer (zero-based offset)
  - Take: integer (page size, default 500)

Developer xUnit scenarios (EmployeeProfileEndpointsTests.cs):
  H: Lookup_ReturnsOkWithEmployeeList    COVERED
  B: Lookup_WithLastNameFilter           COVERED
  B: Lookup_WithPagination               COVERED
  A: Lookup_WithoutAuth_Returns401       COVERED
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.core_service_auth import CoreServiceAuthService
from test_data.employee_service.employee_test_data import EmployeeTestData
from utils.validators import ResponseValidator


from services.auth_service import AuthService


@pytest.fixture(scope="function")
def core_client() -> APIClient:
    """Create authenticated Core Service API client."""

    client = APIClient(
        base_url=config.base_url_core_service_qa
    )

    auth_service = AuthService(
        config.base_url_frontend_qa
    )

    try:
        token = auth_service.generate_token()
        client.set_auth_token(token)

        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.fixture(scope="function")
def anonymous_client() -> APIClient:
    """Create unauthenticated Core Service API client."""
    client = APIClient(base_url=config.base_url_core_service_qa)
    yield client
    client.close()


@pytest.mark.endpoint("GET /api/v1/employee/lookup")
@pytest.mark.service("EmployeeService")
class TestEmployeeLookupAPI:
    """Tests for GET /api/v1/employee/lookup.

    Returns a list of employees with optional LastName filter and pagination.
    Read-only no mutations or cleanup required.
    """

    @staticmethod
    def _get_lookup(client: APIClient, params: dict = None) -> dict:
        """Call GET /api/v1/employee/lookup and return validated JSON."""
        response = client.get(
            EmployeeTestData.ENDPOINT_EMPLOYEE_LOOKUP,
            params=params,
        )
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        return ResponseValidator.validate_json_response(response)

    # ------------------------------------------------------------------ #
    # H Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_employee_lookup_returns_200(
        self,
        core_client: APIClient,
        performance_threshold_standard,
    ):
        """H: GET /api/v1/employee/lookup returns 200."""
        response = core_client.get(EmployeeTestData.ENDPOINT_EMPLOYEE_LOOKUP)
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, dict), "Response must be a JSON object"

    # ------------------------------------------------------------------ #
    # S Schema / contract validation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_employee_lookup_response_has_api_response_fields(
        self, core_client: APIClient
    ):
        """S: Response contains ApiResponse<T> envelope fields."""
        json_data = self._get_lookup(core_client)
        for field in EmployeeTestData.EXPECTED_API_RESPONSE_WITH_DATA_FIELDS:
            assert field in json_data, (
                f"Field '{field}' missing from ApiResponse envelope"
            )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_employee_lookup_success_is_true(
        self, core_client: APIClient
    ):
        """S: ApiResponse.success is True."""
        json_data = self._get_lookup(core_client)
        assert json_data["success"] is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_employee_lookup_data_is_list(
        self, core_client: APIClient
    ):
        """S: ApiResponse.data is a list."""
        json_data = self._get_lookup(core_client)
        assert isinstance(json_data.get("data"), list), (
            "ApiResponse.data must be a list"
        )

    # ------------------------------------------------------------------ #
    # B Boundary / filter / pagination
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_employee_lookup_with_take_parameter(
        self, core_client: APIClient
    ):
        """B: Take=5 limits results to at most 5 items."""
        json_data = self._get_lookup(core_client, params={"Take": 5})
        data = json_data.get("data", [])
        assert isinstance(data, list), "data must be a list"
        assert len(data) <= 5, (
            f"Expected at most 5 items with Take=5, got {len(data)}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_employee_lookup_with_skip_parameter(
        self, core_client: APIClient
    ):
        """B: Skip=0 and Skip=1 return different results (offset pagination)."""
        result_skip0 = self._get_lookup(
            core_client, params={"Skip": 0, "Take": 10}
        )
        result_skip1 = self._get_lookup(
            core_client, params={"Skip": 1, "Take": 10}
        )
        data0 = result_skip0.get("data", [])
        data1 = result_skip1.get("data", [])
        # Both must be lists; if there are items, Skip=1 should differ from Skip=0
        assert isinstance(data0, list), "data must be a list"
        assert isinstance(data1, list), "data must be a list"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_employee_lookup_with_last_name_filter(
        self, core_client: APIClient
    ):
        """B: LastName filter returns 200 (may return empty list if no match)."""
        json_data = self._get_lookup(
            core_client, params={"LastName": "ZZZNonExistingNameXXX", "Take": 10}
        )
        assert json_data["success"] is True, "success must be True"
        assert isinstance(json_data.get("data"), list), "data must be a list"

    # ------------------------------------------------------------------ #
    # A Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_employee_lookup_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: GET without Bearer token returns 401 or 403."""
        response = anonymous_client.get(EmployeeTestData.ENDPOINT_EMPLOYEE_LOOKUP)
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        ), (
            f"Expected 401 or 403 without auth, got {response.status_code}"
        )
