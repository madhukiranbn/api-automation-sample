"""
Test cases for Employee Applications APIs.

GET  /api/v1/employee/applications/by-userid/{employeeProfileId}  Get apps for employee
GET  /api/v1/employee/applications/by-application/{appId}         Get employees with app
POST /api/v1/employee/applications                                Assign apps to employee
POST /api/v1/employee/applications/remove                         Remove apps from employee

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
def created_employee_with_tenant(core_client: APIClient):
    """Create a disposable employee and get tenant id and userName."""
    payload = EmployeeTestData.get_create_employee_payload()
    response = core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE, json=payload)
    assert response.status_code == EmployeeTestData.STATUS_OK
    data = response.json().get("data", {})
    employee_id = data.get("employeeProfileId")
    tenant_id = data.get("tenantId", "")
    user_name = data.get("userName", "automation")
    assert employee_id
    yield {"employee_id": employee_id, "tenant_id": tenant_id, "user_name": user_name}
    try:
        params = EmployeeTestData.get_employee_deactivate_params(employee_id)
        core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_DEACTIVATE, params=params)
    except Exception:
        pass


@pytest.mark.endpoint("GET /api/v1/employee/applications/by-userid/{employeeProfileId}")
@pytest.mark.service("EmployeeService")
class TestGetApplicationsByUserIdAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_applications_by_userid_returns_200(
        self, core_client: APIClient, created_employee_with_tenant: dict, performance_threshold_standard
    ):
        """H: GET applications by employeeProfileId returns 200."""
        endpoint = EmployeeTestData.get_applications_by_userid_endpoint(
            created_employee_with_tenant["employee_id"]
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
    def test_get_applications_by_userid_without_auth_returns_401(self, anonymous_client: APIClient):
        """A: GET without auth returns 401 or 403."""
        endpoint = EmployeeTestData.get_applications_by_userid_endpoint(str(uuid.uuid4()))
        response = anonymous_client.get(endpoint)
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN
        )


@pytest.mark.endpoint("GET /api/v1/employee/applications/by-application/{appId}")
@pytest.mark.service("EmployeeService")
class TestGetApplicationsByAppIdAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_applications_by_appid_returns_200(
        self, core_client: APIClient, performance_threshold_standard
    ):
        """H: GET employees by appId returns 200.

        CONTRACT NOTE (confirmed 2026-08-31):
        appId is an INTEGER (not UUID/string). The backend parses it as int.
        Using appId=1 which is stable seed data in DEV environment.
        A UUID or non-integer string returns 200 with success=False and
        message='Invalid AppId format'.
        """
        # appId=1 is a stable integer seed value confirmed in DEV 2026-08-31
        endpoint = EmployeeTestData.get_applications_by_appid_endpoint("1")
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(response, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, (
            f"Expected success=True with integer appId=1, got: {json_data}"
        )
        assert isinstance(json_data.get("data"), list), "data must be a list"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_applications_by_appid_without_auth_returns_401(self, anonymous_client: APIClient):
        """A: GET without auth returns 401 or 403."""
        endpoint = EmployeeTestData.get_applications_by_appid_endpoint(str(uuid.uuid4()))
        response = anonymous_client.get(endpoint)
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN
        )


@pytest.mark.endpoint("POST /api/v1/employee/applications")
@pytest.mark.service("EmployeeService")
class TestAssignEmployeeApplicationAPI:
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_assign_application_to_employee_returns_200(
        self, core_client: APIClient, created_employee_with_tenant: dict, performance_threshold_standard
    ):
        """H: POST /api/v1/employee/applications assigns apps and returns 200.

        CONTRACT NOTE (confirmed 2026-08-31):
        appIds must contain at least one integer appId. Empty list returns
        success=False with message 'At least one AppId is required'.
        Using appId=1 which is a stable integer seed in DEV environment.
        """
        # appId=1 is a stable integer seed value confirmed in DEV 2026-08-31
        # AssignApplicationReq requires: TenantId, EmployeeProfileId, AppIds, CreatedBy
        payload = {
            "tenantId": created_employee_with_tenant["tenant_id"],
            "employeeProfileId": created_employee_with_tenant["employee_id"],
            "appIds": [1],
            "createdBy": created_employee_with_tenant["user_name"],
        }
        try:
            response = core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_APPLICATIONS, json=payload)
            ResponseValidator.validate_status_code(response, EmployeeTestData.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data.get("success") is True, (
                f"Expected success=True when assigning appId=1, got: {json_data}"
            )
        finally:
            try:
                remove_payload = {
                    "tenantId": created_employee_with_tenant["tenant_id"],
                    "employeeProfileId": created_employee_with_tenant["employee_id"],
                    "appIds": [1],
                    "createdBy": created_employee_with_tenant["user_name"],
                }
                core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_APPLICATIONS_REMOVE, json=remove_payload)
            except Exception:
                pass

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_assign_application_without_auth_returns_401(self, anonymous_client: APIClient):
        """A: POST without auth returns 401 or 403."""
        payload = {"tenantId": str(uuid.uuid4()), "employeeProfileId": str(uuid.uuid4()), "appIds": []}
        response = anonymous_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_APPLICATIONS, json=payload)
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN
        )


@pytest.mark.endpoint("POST /api/v1/employee/applications/remove")
@pytest.mark.service("EmployeeService")
class TestRemoveEmployeeApplicationAPI:
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_remove_application_from_employee_returns_200(
        self, core_client: APIClient, created_employee_with_tenant: dict, performance_threshold_standard
    ):
        """H: POST /api/v1/employee/applications/remove returns 200.

        CONTRACT NOTE (confirmed 2026-08-31):
        appIds must contain at least one integer appId. Empty list returns
        success=False with 'At least one AppId is required'.
        We first assign appId=1, then remove it.
        """
        tenant_id = created_employee_with_tenant["tenant_id"]
        employee_id = created_employee_with_tenant["employee_id"]
        user_name = created_employee_with_tenant["user_name"]
        # First assign appId=1 so there is something to remove
        # AssignApplicationReq requires: TenantId, EmployeeProfileId, AppIds, CreatedBy
        assign_payload = {
            "tenantId": tenant_id,
            "employeeProfileId": employee_id,
            "appIds": [1],
            "createdBy": user_name,
        }
        core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_APPLICATIONS, json=assign_payload)

        # Now remove it
        remove_payload = {
            "tenantId": tenant_id,
            "employeeProfileId": employee_id,
            "appIds": [1],
            "createdBy": user_name,
        }
        response = core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_APPLICATIONS_REMOVE, json=remove_payload)
        ResponseValidator.validate_status_code(response, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, (
            f"Expected success=True when removing appId=1, got: {json_data}"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_remove_application_without_auth_returns_401(self, anonymous_client: APIClient):
        """A: POST without auth returns 401 or 403."""
        payload = {"tenantId": str(uuid.uuid4()), "employeeProfileId": str(uuid.uuid4()), "appIds": []}
        response = anonymous_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_APPLICATIONS_REMOVE, json=payload)
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN
        )
