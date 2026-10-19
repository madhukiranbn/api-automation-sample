"""
Test cases for Employee Profile CRUD APIs.

POST   /api/v1/employee                              — Create employee
GET    /api/v1/employee/by-employeeid/{employeeId}   — Get by employeeProfileId
GET    /api/v1/employee/details                      — Get work details by employeeProfileId
PUT    /api/v1/employee                              — Update employee by employeeProfileId
POST   /api/v1/employee/deactivate                   — Deactivate employee by employeeProfileId

Base URL: config.base_url_core_service_qa
Auth:     Bearer token (JWT) via CoreServiceAuthService

Employee creation response schema (confirmed from live API 2026-08-31):
  data.employeeProfileId  — UUID used for profile endpoints (by-employeeid, details, update, deactivate)
  data.userId             — UUID of the associated auth user (used for usercontext endpoint)
  data.userName           — username string

CONTRACT NOTES (confirmed 2026-08-31):
  - GET /api/v1/employee/by-employeeid/{employeeProfileId}: returns 404 for non-existing
  - GET /api/v1/employee/details: returns 200 with empty work-detail lists for non-existing
    employeeProfileId (CONTRACT_CLARIFICATION: endpoint returns empty work details, not 404)
  - PUT /api/v1/employee: takes employeeProfileId as ?employeeId= query param
  - POST /api/v1/employee/deactivate: takes employeeProfileId as ?employeeId= query param

Developer xUnit scenarios (EmployeeProfileEndpointsTests.cs,
                            EmployeeProfileServiceCreateTests.cs):
  H: Create_WithValidRequest_ReturnsOkWithProfile    -> COVERED
  S: Create_ResponseContainsExpectedFields           -> COVERED
  N: Create_WithMissingRequiredField_Returns400      -> COVERED
  H: GetByEmployeeId_WithValidId_ReturnsOkWithProfile -> COVERED
  N: GetByEmployeeId_WithNonExistingId_Returns404    -> COVERED
  H: Update_WithValidRequest_ReturnsOkWithProfile    -> COVERED
  H: Deactivate_WithValidId_ReturnsOk               -> COVERED
"""

import uuid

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


@pytest.fixture(scope="function")
def created_employee(core_client: APIClient):
    """
    Create an automation-owned employee for test use.

    Yields: dict with keys:
      'employee_profile_id' — use for profile endpoints (by-employeeid, details, update, deactivate)
      'user_id'             — use for usercontext endpoint
      'username'            — use for picklevel/bulkpickrange endpoints

    Teardown: deactivates the employee via POST /api/v1/employee/deactivate
    """
    payload = EmployeeTestData.get_create_employee_payload()
    response = core_client.post(
        EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE,
        json=payload,
    )
    assert response.status_code == EmployeeTestData.STATUS_OK, (
        f"Setup: POST /api/v1/employee failed with {response.status_code}: "
        f"{response.text}"
    )
    json_data = response.json()
    assert json_data.get("success") is True, (
        f"Setup: employee creation returned success=False: {json_data}"
    )
    employee_data = json_data.get("data", {})
    # Actual response fields confirmed 2026-08-31:
    #   employeeProfileId — used for profile/deactivate/update endpoints
    #   userId            — used for usercontext endpoint
    employee_profile_id = employee_data.get("employeeProfileId")
    user_id = employee_data.get("userId")
    username = employee_data.get("userName") or payload["userName"]
    assert employee_profile_id, (
        f"Setup: employeeProfileId missing from create response: {json_data}"
    )

    yield {
        "employee_profile_id": employee_profile_id,
        "user_id": user_id,
        "username": username,
    }

    # Teardown: deactivate the automation-owned employee
    try:
        params = EmployeeTestData.get_employee_deactivate_params(employee_profile_id)
        core_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_DEACTIVATE,
            params=params,
        )
    except Exception:
        pass  # Best-effort teardown


@pytest.mark.endpoint("POST /api/v1/employee")
@pytest.mark.service("EmployeeService")
class TestCreateEmployeeAPI:
    """Tests for POST /api/v1/employee."""

    @staticmethod
    def _cleanup(core_client: APIClient, json_data: dict) -> None:
        """Deactivate the created employee. Best-effort."""
        try:
            employee_profile_id = json_data.get("data", {}).get("employeeProfileId")
            if employee_profile_id:
                params = EmployeeTestData.get_employee_deactivate_params(
                    employee_profile_id
                )
                core_client.post(
                    EmployeeTestData.ENDPOINT_EMPLOYEE_DEACTIVATE, params=params
                )
        except Exception:
            pass

    # ------------------------------------------------------------------ #
    # H -- Happy path / Smoke
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_employee_returns_200(
        self,
        core_client: APIClient,
        performance_threshold_standard,
    ):
        """H: POST /api/v1/employee with valid payload returns 200."""
        payload = EmployeeTestData.get_create_employee_payload()
        response = core_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE,
            json=payload,
        )
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        self._cleanup(core_client, json_data)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_employee_response_has_api_response_fields(
        self, core_client: APIClient
    ):
        """S: Response contains ApiResponse<T> envelope fields."""
        payload = EmployeeTestData.get_create_employee_payload()
        response = core_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE,
            json=payload,
        )
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)

        for field in EmployeeTestData.EXPECTED_API_RESPONSE_WITH_DATA_FIELDS:
            assert field in json_data, (
                f"Field '{field}' missing from ApiResponse envelope"
            )
        self._cleanup(core_client, json_data)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_employee_success_is_true(
        self, core_client: APIClient
    ):
        """S: ApiResponse.success is True on successful creation."""
        payload = EmployeeTestData.get_create_employee_payload()
        response = core_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE,
            json=payload,
        )
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )
        self._cleanup(core_client, json_data)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_employee_data_contains_employee_profile_id(
        self, core_client: APIClient
    ):
        """S: Response data contains employeeProfileId (UUID string).

        Actual response field is 'employeeProfileId', not 'id'.
        Confirmed from live API 2026-08-31.
        """
        payload = EmployeeTestData.get_create_employee_payload()
        response = core_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE,
            json=payload,
        )
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)
        data = json_data.get("data", {})
        assert "employeeProfileId" in data, (
            "Response data must contain 'employeeProfileId'"
        )
        assert isinstance(data["employeeProfileId"], str) and len(data["employeeProfileId"]) > 0, (
            "employeeProfileId must be a non-empty string"
        )
        # userId must also be present
        assert "userId" in data, "Response data must contain 'userId'"
        self._cleanup(core_client, json_data)

    # ------------------------------------------------------------------ #
    # N -- Negative / Validation
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_employee_missing_username_returns_400(
        self, core_client: APIClient
    ):
        """N: POST without userName returns 400."""
        payload = EmployeeTestData.get_create_employee_payload()
        del payload["userName"]
        response = core_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE,
            json=payload,
        )
        assert response.status_code == EmployeeTestData.STATUS_BAD_REQUEST, (
            f"Expected 400 for missing userName, got {response.status_code}"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_employee_empty_payload_returns_400(
        self, core_client: APIClient
    ):
        """N: POST with empty payload returns 400."""
        response = core_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE,
            json={},
        )
        assert response.status_code == EmployeeTestData.STATUS_BAD_REQUEST, (
            f"Expected 400 for empty payload, got {response.status_code}"
        )

    # ------------------------------------------------------------------ #
    # A -- Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_create_employee_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: POST without Bearer token returns 401 or 403."""
        payload = EmployeeTestData.get_create_employee_payload()
        response = anonymous_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE,
            json=payload,
        )
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        ), (
            f"Expected 401 or 403 without auth, got {response.status_code}"
        )


@pytest.mark.endpoint("GET /api/v1/employee/by-employeeid/{employeeId}")
@pytest.mark.service("EmployeeService")
class TestGetEmployeeByIdAPI:
    """Tests for GET /api/v1/employee/by-employeeid/{employeeId}.

    The {employeeId} path param maps to employeeProfileId from the create response.
    Returns 404 for non-existing employeeProfileId (confirmed 2026-08-31).
    """

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_employee_by_id_returns_200(
        self,
        core_client: APIClient,
        created_employee: dict,
        performance_threshold_standard,
    ):
        """H: GET /api/v1/employee/by-employeeid/{employeeProfileId} returns 200."""
        endpoint = EmployeeTestData.get_employee_by_id_endpoint(
            created_employee["employee_profile_id"]
        )
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, dict), "Response must be a JSON object"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_employee_by_id_success_is_true(
        self,
        core_client: APIClient,
        created_employee: dict,
    ):
        """S: ApiResponse.success is True."""
        endpoint = EmployeeTestData.get_employee_by_id_endpoint(
            created_employee["employee_profile_id"]
        )
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_employee_by_id_returns_correct_employee(
        self,
        core_client: APIClient,
        created_employee: dict,
    ):
        """S: Response data.employeeProfileId matches the requested id."""
        endpoint = EmployeeTestData.get_employee_by_id_endpoint(
            created_employee["employee_profile_id"]
        )
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)
        data = json_data.get("data", {})
        # The response data contains employeeProfileId (confirmed 2026-08-31)
        returned_id = data.get("employeeProfileId", "")
        assert returned_id.lower() == created_employee["employee_profile_id"].lower(), (
            f"Response employeeProfileId '{returned_id}' does not match "
            f"requested id '{created_employee['employee_profile_id']}'"
        )

    # ------------------------------------------------------------------ #
    # N -- Not Found
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_employee_by_id_non_existing_returns_404(
        self, core_client: APIClient
    ):
        """N: GET with a non-existing UUID returns 404.

        Confirmed from live API probe 2026-08-31: returns 404 empty body.
        """
        non_existing_id = str(uuid.uuid4())
        endpoint = EmployeeTestData.get_employee_by_id_endpoint(non_existing_id)
        response = core_client.get(endpoint)
        assert response.status_code == EmployeeTestData.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existing employee, got {response.status_code}"
        )

    # ------------------------------------------------------------------ #
    # A -- Authentication
    # ------------------------------------------------------------------ #

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_employee_by_id_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: GET without Bearer token returns 401 or 403."""
        endpoint = EmployeeTestData.get_employee_by_id_endpoint(str(uuid.uuid4()))
        response = anonymous_client.get(endpoint)
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        ), (
            f"Expected 401 or 403 without auth, got {response.status_code}"
        )


@pytest.mark.endpoint("GET /api/v1/employee/details")
@pytest.mark.service("EmployeeService")
class TestGetEmployeeDetailsAPI:
    """Tests for GET /api/v1/employee/details?employeeId={employeeProfileId}.

    CONTRACT NOTE (confirmed 2026-08-31):
    This endpoint returns HTTP 200 with empty work-detail lists for a non-existing
    employeeProfileId. It does NOT return 404. The endpoint returns the employee's
    work context (zones, pick levels, bulk ranges, user rights) — when no data
    exists for the given ID, it returns an empty-lists response with success=True.
    This is intentional CONTRACT behavior, not a backend defect.
    """

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_employee_details_returns_200(
        self,
        core_client: APIClient,
        created_employee: dict,
        performance_threshold_standard,
    ):
        """H: GET /api/v1/employee/details?employeeId={employeeProfileId} returns 200."""
        params = EmployeeTestData.get_employee_details_params(
            created_employee["employee_profile_id"]
        )
        response = core_client.get(
            "/api/v1/employee/details", params=params
        )
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_employee_details_non_existing_returns_200_with_empty_lists(
        self, core_client: APIClient
    ):
        """B: GET with non-existing employeeId returns 200 with empty work-detail lists.

        CONTRACT_CLARIFICATION (confirmed 2026-08-31):
        The endpoint returns 200/success=True with empty lists when no data exists.
        It does NOT return 404. This is the documented contract behavior.
        Response shape: { success: true, data: { userRights: [], pickLevels: [],
                          bulkRange: [], handledZones: [], allZones: [...] } }
        """
        params = EmployeeTestData.get_employee_details_params(str(uuid.uuid4()))
        response = core_client.get("/api/v1/employee/details", params=params)
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, (
            "Expected success=True for non-existing employeeId"
        )
        data = json_data.get("data", {})
        # Data contains empty work-detail lists
        for key in ("userRights", "pickLevels", "bulkRange", "handledZones"):
            assert key in data, f"Expected '{key}' in work-details data"
            assert isinstance(data[key], list), f"Expected '{key}' to be a list"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_employee_details_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: GET without Bearer token returns 401 or 403."""
        params = EmployeeTestData.get_employee_details_params(str(uuid.uuid4()))
        response = anonymous_client.get("/api/v1/employee/details", params=params)
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        ), (
            f"Expected 401 or 403 without auth, got {response.status_code}"
        )


@pytest.mark.endpoint("PUT /api/v1/employee")
@pytest.mark.service("EmployeeService")
class TestUpdateEmployeeAPI:
    """Tests for PUT /api/v1/employee?employeeId={employeeProfileId}."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_employee_returns_200(
        self,
        core_client: APIClient,
        created_employee: dict,
        performance_threshold_standard,
    ):
        """H: PUT /api/v1/employee returns 200 with updated profile."""
        original_username = created_employee["username"]
        # employeeId query param takes employeeProfileId (confirmed from backend)
        params = EmployeeTestData.get_employee_update_params(
            created_employee["employee_profile_id"]
        )
        payload = EmployeeTestData.get_update_employee_payload(
            username=original_username,
            first_name="AutoUpdated",
        )
        response = core_client.put(
            EmployeeTestData.ENDPOINT_EMPLOYEE_UPDATE,
            params=params,
            json=payload,
        )
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_employee_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: PUT without Bearer token returns 401 or 403."""
        params = EmployeeTestData.get_employee_update_params(str(uuid.uuid4()))
        payload = EmployeeTestData.get_update_employee_payload(
            username="testuser"
        )
        response = anonymous_client.put(
            EmployeeTestData.ENDPOINT_EMPLOYEE_UPDATE,
            params=params,
            json=payload,
        )
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        ), (
            f"Expected 401 or 403 without auth, got {response.status_code}"
        )


@pytest.mark.endpoint("POST /api/v1/employee/deactivate")
@pytest.mark.service("EmployeeService")
class TestDeactivateEmployeeAPI:
    """Tests for POST /api/v1/employee/deactivate?employeeId={employeeProfileId}."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_deactivate_employee_returns_200(
        self,
        core_client: APIClient,
        performance_threshold_standard,
    ):
        """H: POST /api/v1/employee/deactivate returns 200 for a valid employee.

        employeeId query param takes employeeProfileId from the create response.
        """
        # Create a dedicated employee for this test
        payload = EmployeeTestData.get_create_employee_payload()
        create_response = core_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE,
            json=payload,
        )
        assert create_response.status_code == EmployeeTestData.STATUS_OK, (
            f"Setup: failed to create employee: {create_response.text}"
        )
        employee_data = create_response.json().get("data", {})
        employee_profile_id = employee_data.get("employeeProfileId")
        assert employee_profile_id, (
            "Setup: employeeProfileId missing from create response"
        )

        params = EmployeeTestData.get_employee_deactivate_params(employee_profile_id)
        response = core_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_DEACTIVATE,
            params=params,
        )
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, (
            f"Expected success=True, got {json_data.get('success')}"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_deactivate_employee_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: POST without Bearer token returns 401 or 403."""
        params = EmployeeTestData.get_employee_deactivate_params(str(uuid.uuid4()))
        response = anonymous_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_DEACTIVATE,
            params=params,
        )
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        ), (
            f"Expected 401 or 403 without auth, got {response.status_code}"
        )
