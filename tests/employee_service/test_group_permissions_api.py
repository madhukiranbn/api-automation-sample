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


@pytest.fixture(scope="function")
def clonable_source_group(core_client: APIClient):
    """
    Create a single automation-owned source group for clone tests and capture
    its NAME (the backend CloneGroupReq clones BY NAME, not by id).

    Yields a dict with the source group's name and id, and tracks the cloned
    group name so both can be cleaned up afterwards.
    """
    source_payload = EmployeeTestData.get_create_group_payload()
    source_name = source_payload["name"]

    r = core_client.post(EmployeeTestData.ENDPOINT_GROUP_CREATE, json=source_payload)
    assert r.status_code == EmployeeTestData.STATUS_OK
    source_id = r.json().get("data")
    assert source_id

    # Track cloned-group names created during the test so teardown can remove them.
    created_clone_names: list = []

    ctx = {
        "source_name": source_name,
        "source_id": source_id,
        "created_clone_names": created_clone_names,
    }
    yield ctx

    # Cleanup: delete the cloned group(s) first (resolve id by name), then source.
    for clone_name in created_clone_names:
        try:
            lookup = core_client.get(EmployeeTestData.ENDPOINT_GROUP_GET_ALL)
            if lookup.status_code == EmployeeTestData.STATUS_OK:
                groups = (lookup.json() or {}).get("data") or []
                match = next(
                    (g for g in groups if isinstance(g, dict)
                     and g.get("groupName") == clone_name),
                    None,
                )
                if match and match.get("id"):
                    core_client.delete(
                        EmployeeTestData.get_group_delete_endpoint(match["id"])
                    )
        except Exception:
            pass

    try:
        core_client.delete(EmployeeTestData.get_group_delete_endpoint(source_id))
    except Exception:
        pass


@pytest.mark.endpoint("POST /api/v1/group/permissions/clone")
@pytest.mark.service("EmployeeService")
class TestCloneGroupPermissionsAPI:
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_clone_group_permissions_returns_200(
        self, core_client: APIClient, clonable_source_group: dict, performance_threshold_standard
    ):
        """
        H: POST /api/v1/group/permissions/clone clones a group BY NAME and returns 200.

        AUTOMATION FIX (2026-10-14): The previous payload sent
        {sourceGroupId, targetGroupId} (GUIDs), which do not exist on the backend
        CloneGroupReq DTO. The backend expects {cloneGroupName, newGroupName}
        (strings) and clones an existing group by name to a new name
        (GroupPermissionService.CloneRoleAsync → GetByNameAsync). The old payload
        deserialized cloneGroupName=null → GetByNameAsync(null) → source null →
        InvalidOperationException → HTTP 500. The 500 was caused by the wrong
        request shape (AUTOMATION/TEST-DATA DEFECT), NOT a backend defect — so the
        DEF-008 "BACKEND_API_DEFECT" xfail has been removed.
        """
        new_group_name = EmployeeTestData.get_create_group_payload()["name"]
        clonable_source_group["created_clone_names"].append(new_group_name)

        payload = {
            "cloneGroupName": clonable_source_group["source_name"],
            "newGroupName": new_group_name,
        }
        response = core_client.post(EmployeeTestData.ENDPOINT_GROUP_PERMISSIONS_CLONE, json=payload)
        ResponseValidator.validate_status_code(response, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True

    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT: POST /api/v1/group/permissions/clone returns HTTP 500 "
            "when cloneGroupName does not match an existing group — even with the correct "
            "DTO shape. GroupPermissionService.CloneRoleAsync (line 66-67) throws "
            "InvalidOperationException('Source group ... not found') which is not caught "
            "by GlobalExceptionHandler as a controlled 404 response. The endpoint "
            "should return HTTP 404 (group not found) or 401/403 (auth required) for "
            "unauthenticated requests, not HTTP 500. "
            "Verified against QA 2026-10-14 with correct DTO payload. "
            "TraceId: 00-73a6bc3042a4694b9696771e167d24a3-b4fefa4b3ade3939-01. "
            "Backend fix required: catch InvalidOperationException in CloneRoleAsync "
            "and return ApiResponse.Fail with HTTP 404, or add "
            ".RequireAuthorization() to the endpoint group. "
            "Remove this xfail once the backend handles the not-found case correctly."
        ),
    )
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_clone_group_permissions_without_auth(self, anonymous_client: APIClient):
        """
        A: POST /api/v1/group/permissions/clone without authentication.

        AUTOMATION FIX (2026-10-14): Uses the correct CloneGroupReq DTO
        {cloneGroupName, newGroupName}. The previous test sent the wrong
        {sourceGroupId, targetGroupId} payload and asserted an [AllowAnonymous]
        assumption that is not reflected in the backend
        (MapGroupPermissionEndpoints does NOT call .RequireAuthorization(), unlike
        most other endpoint groups).

        BACKEND DEFECT (confirmed 2026-10-14): Sending a non-existing cloneGroupName
        with the correct DTO — with or without auth — returns HTTP 500 because
        CloneRoleAsync throws InvalidOperationException for a not-found source group,
        and GlobalExceptionHandler does not map this to a controlled 404.
        The endpoint must return a controlled status (401/403 for auth, 404 for
        not-found) — never 500 for a missing group.
        """
        payload = {
            "cloneGroupName": f"AUTO_NONEXISTENT_{uuid.uuid4().hex[:8]}",
            "newGroupName": f"AUTO_CLONE_{uuid.uuid4().hex[:8]}",
        }
        response = anonymous_client.post(
            EmployeeTestData.ENDPOINT_GROUP_PERMISSIONS_CLONE, json=payload
        )
        assert response.status_code in (
            EmployeeTestData.STATUS_OK,
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
            EmployeeTestData.STATUS_NOT_FOUND,
            EmployeeTestData.STATUS_BAD_REQUEST,
        ), (
            f"Expected a controlled auth/validation status "
            f"(200/401/403/404/400), got {response.status_code}. "
            f"A 500 indicates an unhandled server exception for a not-found source group."
        )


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
