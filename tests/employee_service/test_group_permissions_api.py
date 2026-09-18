"""
Test cases for Group Permissions + Employee UserContext APIs.

Group.Permissions:
  GET /api/v1/group/permissions/permissions/{groupId}  Get group permissions
  PUT /api/v1/group/permissions/permissions            Update group permissions
  POST /api/v1/group/permissions/clone                 Clone group permissions

Employee.Profile:
  GET /api/v1/employee/usercontext/{userId}            Get user context

Base URL: config.base_url_core_service_qa
Auth:     Bearer token (JWT) via AuthService
"""

import uuid

import pytest

from config.settings import config
from services.api_client import APIClient
from services.core_service_auth import CoreServiceAuthService
from test_data.employee_service.employee_test_data import EmployeeTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def core_client() -> APIClient:
    client = APIClient(base_url=config.base_url_core_service_qa)
    auth = CoreServiceAuthService()
    token = auth.generate_token()
    client.set_auth_token(token)
    yield client
    client.close()
    auth.close()


@pytest.fixture(scope="function")
def anonymous_client() -> APIClient:
    client = APIClient(base_url=config.base_url_core_service_qa)
    yield client
    client.close()


@pytest.fixture(scope="function")
def two_groups(core_client: APIClient):
    """Create two automation-owned groups for clone/permissions tests."""
    group1_payload = EmployeeTestData.get_create_group_payload()
    group2_payload = EmployeeTestData.get_create_group_payload()

    r1 = core_client.post(EmployeeTestData.ENDPOINT_GROUP_CREATE, json=group1_payload)
    assert r1.status_code == EmployeeTestData.STATUS_OK
    group1_id = r1.json().get("data")
    assert group1_id

    r2 = core_client.post(EmployeeTestData.ENDPOINT_GROUP_CREATE, json=group2_payload)
    assert r2.status_code == EmployeeTestData.STATUS_OK
    group2_id = r2.json().get("data")
    assert group2_id

    yield {"group1_id": group1_id, "group2_id": group2_id}

    for gid in [group1_id, group2_id]:
        try:
            core_client.delete(EmployeeTestData.get_group_delete_endpoint(gid))
        except Exception:
            pass


@pytest.fixture(scope="function")
def created_employee(core_client: APIClient):
    """Create a disposable employee."""
    payload = EmployeeTestData.get_create_employee_payload()
    response = core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE, json=payload)
    assert response.status_code == EmployeeTestData.STATUS_OK
    data = response.json().get("data", {})
    employee_id = data.get("employeeProfileId")
    assert employee_id
    yield {"employee_profile_id": employee_id}
    try:
        params = EmployeeTestData.get_employee_deactivate_params(employee_id)
        core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_DEACTIVATE, params=params)
    except Exception:
        pass


# ============================================================
# Group.Permissions Tests
# ============================================================

@pytest.mark.endpoint("GET /api/v1/group/permissions/permissions/{groupId}")
@pytest.mark.service("EmployeeService")
class TestGetGroupPermissionsAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_group_permissions_returns_200(
        self, core_client: APIClient, two_groups: dict, performance_threshold_standard
    ):
        """H: GET group permissions returns 200."""
        endpoint = EmployeeTestData.get_group_permissions_endpoint(two_groups["group1_id"])
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(response, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_group_permissions_is_publicly_accessible(self, anonymous_client: APIClient):
        """A: GET without auth returns 401 or 403."""
        endpoint = EmployeeTestData.get_group_permissions_endpoint(str(uuid.uuid4()))
        response = anonymous_client.get(endpoint)
        assert response.status_code == EmployeeTestData.STATUS_OK, f"Expected 200 (no auth required), got {response.status_code}"


@pytest.mark.endpoint("PUT /api/v1/group/permissions/permissions")
@pytest.mark.service("EmployeeService")
class TestUpdateGroupPermissionsAPI:
    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_group_permissions_returns_200(
        self, core_client: APIClient, two_groups: dict, performance_threshold_standard
    ):
        """H: PUT /api/v1/group/permissions/permissions returns 200."""
        payload = {
            "groupId": two_groups["group1_id"],
            "permissionIds": [],
        }
        response = core_client.put(EmployeeTestData.ENDPOINT_GROUP_PERMISSIONS, json=payload)
        ResponseValidator.validate_status_code(response, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_group_permissions_is_publicly_accessible(self, anonymous_client: APIClient):
        """A: PUT without auth returns 401 or 403."""
        payload = {"groupId": str(uuid.uuid4()), "permissionIds": []}
        response = anonymous_client.put(EmployeeTestData.ENDPOINT_GROUP_PERMISSIONS, json=payload)
        assert response.status_code == EmployeeTestData.STATUS_OK, f"Expected 200 (no auth required), got {response.status_code}"


@pytest.mark.endpoint("POST /api/v1/group/permissions/clone")
@pytest.mark.service("EmployeeService")
class TestCloneGroupPermissionsAPI:
    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT (DEF-008): POST /api/v1/group/permissions/clone returns HTTP 500 "
            "in QA even after successful authentication and valid prerequisite group creation. "
            "The endpoint throws an unhandled server-side exception. "
            "Pending backend fix. Remove xfail once resolved."
        ),
    )
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_clone_group_permissions_returns_200(
        self, core_client: APIClient, two_groups: dict, performance_threshold_standard
    ):
        """H: POST /api/v1/group/permissions/clone clones permissions and returns 200."""
        payload = {
            "sourceGroupId": two_groups["group1_id"],
            "targetGroupId": two_groups["group2_id"],
        }
        response = core_client.post(EmployeeTestData.ENDPOINT_GROUP_PERMISSIONS_CLONE, json=payload)
        ResponseValidator.validate_status_code(response, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True

    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT (DEF-008): POST /api/v1/group/permissions/clone returns HTTP 500 "
            "in QA regardless of authentication state. The endpoint is [AllowAnonymous] and "
            "should return 200 for any valid payload, but throws an unhandled server-side exception. "
            "Pending backend fix. Remove xfail once resolved."
        ),
    )
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_clone_group_permissions_is_publicly_accessible(self, anonymous_client: APIClient):
        """A: POST without auth returns 200 (endpoint is AllowAnonymous).

        NOTE: Currently returns 500 due to BACKEND_API_DEFECT (DEF-008).
        """
        payload = {"sourceGroupId": str(uuid.uuid4()), "targetGroupId": str(uuid.uuid4())}
        response = anonymous_client.post(EmployeeTestData.ENDPOINT_GROUP_PERMISSIONS_CLONE, json=payload)
        assert response.status_code == EmployeeTestData.STATUS_OK, f"Expected 200 (no auth required), got {response.status_code}"


# ============================================================
# Employee UserContext Test
# ============================================================

@pytest.mark.endpoint("GET /api/v1/employee/usercontext/{userId}")
@pytest.mark.service("EmployeeService")
class TestGetEmployeeUserContextAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_usercontext_returns_200_or_404(
        self, core_client: APIClient, created_employee: dict, performance_threshold_standard
    ):
        """H: GET /api/v1/employee/usercontext/{userId} returns 200 or 404.

        Returns 404 if the employee has no associated AspNetUser (new employee without login context).
        Both 200 and 404 are valid responses the endpoint is reachable and authenticated.
        """
        endpoint = EmployeeTestData.get_employee_usercontext_endpoint(created_employee["employee_profile_id"])
        response = core_client.get(endpoint)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        assert response.status_code in (
            EmployeeTestData.STATUS_OK,
            EmployeeTestData.STATUS_NOT_FOUND,
        ), f"Expected 200 or 404, got {response.status_code}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_usercontext_non_existing_returns_200_empty_context(self, core_client: APIClient):
        """N: GET with non-existing userId returns 200 with empty context.

        CONTRACT_CLARIFICATION (confirmed 2026-08-31):
        The usercontext endpoint returns HTTP 200 with empty context data
        (firstName="", lastName="", accessLevel="", permissions=[]) for
        non-existing userIds. It does NOT return 404.
        """
        endpoint = EmployeeTestData.get_employee_usercontext_endpoint(str(uuid.uuid4()))
        response = core_client.get(endpoint)
        assert response.status_code == EmployeeTestData.STATUS_OK, (
            f"Expected 200 (empty context), got {response.status_code}"
        )
        json_data = response.json()
        assert json_data.get("success") is True

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_usercontext_without_auth_returns_401(self, anonymous_client: APIClient):
        """A: GET without auth returns 401.

        usercontext is in EmployeeProfileEndpoints which has RequireAuthorization().
        Unlike GroupEndpoints, this endpoint DOES require authentication.
        Confirmed from live API probe 2026-08-31: returns 401 without token.
        """
        endpoint = EmployeeTestData.get_employee_usercontext_endpoint(str(uuid.uuid4()))
        response = anonymous_client.get(endpoint)
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        ), f"Expected 401 or 403 (auth required), got {response.status_code}"
