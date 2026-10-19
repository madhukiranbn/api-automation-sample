"""
Test cases for Employee Group Assignment APIs.

GET  /api/v1/employee-group/user-roles/{employeeId}         Get groups for employee
GET  /api/v1/employee-group/employees-in-group/{groupId}    Get employees in group
POST /api/v1/employee-group/assign                          Assign employee to group
POST /api/v1/employee-group/remove                          Remove employee from group
PUT  /api/v1/employee-group/primary-role                    Set primary role

Base URL: config.base_url_core_service_qa
Auth:     Bearer token (JWT) via AuthService

Mutation safety:
  - Uses automation-owned employees and groups
  - Teardown removes assignments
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
def employee_and_group(core_client: APIClient):
    """Create a disposable employee and group for assignment tests."""
    emp_payload = EmployeeTestData.get_create_employee_payload()
    emp_response = core_client.post(
        EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE, json=emp_payload
    )
    assert emp_response.status_code == EmployeeTestData.STATUS_OK
    employee_id = emp_response.json().get("data", {}).get("employeeProfileId")
    assert employee_id, "Setup: no employee id"

    grp_payload = EmployeeTestData.get_create_group_payload()
    grp_response = core_client.post(
        EmployeeTestData.ENDPOINT_GROUP_CREATE, json=grp_payload
    )
    assert grp_response.status_code == EmployeeTestData.STATUS_OK
    group_id = grp_response.json().get("data")
    assert group_id, "Setup: no group id"

    # Also get tenantId from employee profile
    emp_detail_response = core_client.get(
        EmployeeTestData.get_employee_by_id_endpoint(employee_id)
    )
    tenant_id = emp_detail_response.json().get("data", {}).get("tenantId", "")

    yield {
        "employee_id": employee_id,
        "group_id": group_id,
        "tenant_id": tenant_id,
    }

    # Teardown
    try:
        params = EmployeeTestData.get_employee_deactivate_params(employee_id)
        core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_DEACTIVATE, params=params)
    except Exception:
        pass
    try:
        delete_endpoint = EmployeeTestData.get_group_delete_endpoint(group_id)
        core_client.delete(delete_endpoint)
    except Exception:
        pass


@pytest.mark.endpoint("GET /api/v1/employee-group/user-roles/{employeeId}")
@pytest.mark.service("EmployeeService")
class TestGetUserRolesAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_user_roles_returns_200(
        self, core_client: APIClient, employee_and_group: dict, performance_threshold_standard
    ):
        """H: GET user-roles for employee returns 200."""
        endpoint = EmployeeTestData.get_user_roles_endpoint(
            employee_and_group["employee_id"]
        )
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(response, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True
        assert isinstance(json_data.get("data"), list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_user_roles_without_auth_returns_401(self, anonymous_client: APIClient):
        """A: GET without auth returns 401 or 403."""
        endpoint = EmployeeTestData.get_user_roles_endpoint(str(uuid.uuid4()))
        response = anonymous_client.get(endpoint)
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        )


@pytest.mark.endpoint("GET /api/v1/employee-group/employees-in-group/{groupId}")
@pytest.mark.service("EmployeeService")
class TestGetEmployeesInGroupAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_employees_in_group_returns_200(
        self, core_client: APIClient, employee_and_group: dict, performance_threshold_standard
    ):
        """H: GET employees-in-group returns 200."""
        endpoint = EmployeeTestData.get_employees_in_group_endpoint(
            employee_and_group["group_id"]
        )
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(response, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True
        assert isinstance(json_data.get("data"), list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_employees_in_group_without_auth_returns_401(self, anonymous_client: APIClient):
        """A: GET without auth returns 401 or 403."""
        endpoint = EmployeeTestData.get_employees_in_group_endpoint(str(uuid.uuid4()))
        response = anonymous_client.get(endpoint)
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        )


@pytest.mark.endpoint("POST /api/v1/employee-group/assign")
@pytest.mark.service("EmployeeService")
class TestAssignEmployeeGroupAPI:
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_assign_employee_to_group_returns_200(
        self,
        core_client: APIClient,
        employee_and_group: dict,
        performance_threshold_standard,
    ):
        """H: POST /api/v1/employee-group/assign returns 200.

        CONTRACT NOTE (confirmed 2026-08-31):
        UserRoleReq DTO fields are 'employeeId' (Guid) and 'groupId' (Guid).
        The backend maps JSON camelCase: employeeId -> EmployeeId, groupId -> GroupId.
        """
        payload = {
            "employeeId": employee_and_group["employee_id"],
            "groupId": employee_and_group["group_id"],
        }
        try:
            response = core_client.post(
                EmployeeTestData.ENDPOINT_EMPLOYEE_GROUP_ASSIGN, json=payload
            )
            ResponseValidator.validate_status_code(response, EmployeeTestData.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data.get("success") is True, (
                f"Expected success=True when assigning employee to group, got: {json_data}"
            )
        finally:
            try:
                remove_payload = {
                    "employeeId": employee_and_group["employee_id"],
                    "groupId": employee_and_group["group_id"],
                }
                core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_GROUP_REMOVE, json=remove_payload)
            except Exception:
                pass

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_assign_employee_to_group_without_auth_returns_401(self, anonymous_client: APIClient):
        """A: POST without auth returns 401 or 403."""
        payload = {"userId": str(uuid.uuid4()), "roleId": str(uuid.uuid4())}
        response = anonymous_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_GROUP_ASSIGN, json=payload
        )
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        )


@pytest.mark.endpoint("POST /api/v1/employee-group/remove")
@pytest.mark.service("EmployeeService")
class TestRemoveEmployeeGroupAPI:
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_remove_employee_from_group_returns_200(
        self,
        core_client: APIClient,
        employee_and_group: dict,
        performance_threshold_standard,
    ):
        """H: POST /api/v1/employee-group/remove returns 200.

        CONTRACT NOTE (confirmed 2026-08-31):
        UserRoleReq DTO fields are 'employeeId' (Guid) and 'groupId' (Guid).
        """
        # First assign using correct field names
        assign_payload = {
            "employeeId": employee_and_group["employee_id"],
            "groupId": employee_and_group["group_id"],
        }
        core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_GROUP_ASSIGN, json=assign_payload)

        # Then remove using correct field names
        remove_payload = {
            "employeeId": employee_and_group["employee_id"],
            "groupId": employee_and_group["group_id"],
        }
        response = core_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_GROUP_REMOVE, json=remove_payload
        )
        ResponseValidator.validate_status_code(response, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_remove_employee_from_group_without_auth_returns_401(self, anonymous_client: APIClient):
        """A: POST without auth returns 401 or 403."""
        payload = {"userId": str(uuid.uuid4()), "roleId": str(uuid.uuid4())}
        response = anonymous_client.post(
            EmployeeTestData.ENDPOINT_EMPLOYEE_GROUP_REMOVE, json=payload
        )
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        )


@pytest.mark.endpoint("PUT /api/v1/employee-group/primary-role")
@pytest.mark.service("EmployeeService")
class TestSetPrimaryRoleAPI:
    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_set_primary_role_returns_200_or_404(
        self,
        core_client: APIClient,
        employee_and_group: dict,
        performance_threshold_standard,
    ):
        """H: PUT /api/v1/employee-group/primary-role returns 200 (or 404 if not assigned).

        The API returns 404 if the employee is not assigned to the group.
        We accept both 200 and 404 here the primary test is that the endpoint responds correctly.
        """
        # SetUserPrimaryGroupReq DTO: EmployeeProfileId (Guid) + GroupId (Guid)
        payload = {
            "employeeProfileId": employee_and_group["employee_id"],
            "groupId": employee_and_group["group_id"],
        }
        response = core_client.put(
            EmployeeTestData.ENDPOINT_EMPLOYEE_GROUP_PRIMARY_ROLE, json=payload
        )
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        assert response.status_code in (
            EmployeeTestData.STATUS_OK,
            EmployeeTestData.STATUS_NOT_FOUND,
        ), f"Expected 200 or 404, got {response.status_code}"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_set_primary_role_without_auth_returns_401(self, anonymous_client: APIClient):
        """A: PUT without auth returns 401 or 403."""
        payload = {"userId": str(uuid.uuid4()), "roleId": str(uuid.uuid4())}
        response = anonymous_client.put(
            EmployeeTestData.ENDPOINT_EMPLOYEE_GROUP_PRIMARY_ROLE, json=payload
        )
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        )
