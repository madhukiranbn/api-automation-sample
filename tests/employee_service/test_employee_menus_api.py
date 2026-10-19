"""Tests for Employee Menus APIs."""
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
def anonymous_client():
    client = APIClient(base_url=config.base_url_core_service_qa)
    yield client
    client.close()

@pytest.fixture(scope="function")
def created_employee_with_tenant(core_client):
    """Create a disposable employee and get tenant id and userName."""
    payload = EmployeeTestData.get_create_employee_payload()
    r = core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE, json=payload)
    assert r.status_code == EmployeeTestData.STATUS_OK
    data = r.json().get("data", {})
    eid = data.get("employeeProfileId")
    tid = data.get("tenantId", "")
    user_name = data.get("userName", "automation")
    assert eid
    yield {"employee_id": eid, "tenant_id": tid, "user_name": user_name}
    try:
        core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_DEACTIVATE, params=EmployeeTestData.get_employee_deactivate_params(eid))
    except Exception: pass

@pytest.mark.endpoint("GET /api/v1/employee/menus/by-userid/{employeeProfileId}")
@pytest.mark.service("EmployeeService")
class TestGetMenusByUserIdAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_menus_by_userid_returns_200(self, core_client, created_employee_with_tenant, performance_threshold_standard):
        """H: GET menus by userId returns 200."""
        r = core_client.get(EmployeeTestData.get_menus_by_userid_endpoint(created_employee_with_tenant["employee_id"]))
        ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(r, performance_threshold_standard)
        j = r.json(); assert j.get("success") is True; assert isinstance(j.get("data"), list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_menus_by_userid_without_auth_returns_401(self, anonymous_client):
        """A: GET without auth returns 401 or 403."""
        r = anonymous_client.get(EmployeeTestData.get_menus_by_userid_endpoint(str(uuid.uuid4())))
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("GET /api/v1/employee/menus/by-menu/{menuId}")
@pytest.mark.service("EmployeeService")
class TestGetMenusByMenuIdAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_menus_by_menuid_returns_200(self, core_client, performance_threshold_standard):
        """H: GET employees by menuId returns 200."""
        r = core_client.get(EmployeeTestData.get_menus_by_menuid_endpoint(str(uuid.uuid4())))
        ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(r, performance_threshold_standard)
        assert r.json().get("success") is True

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_menus_by_menuid_without_auth_returns_401(self, anonymous_client):
        """A: GET without auth returns 401 or 403."""
        r = anonymous_client.get(EmployeeTestData.get_menus_by_menuid_endpoint(str(uuid.uuid4())))
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("POST /api/v1/employee/menus")
@pytest.mark.service("EmployeeService")
class TestAssignEmployeeMenuAPI:
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_assign_menu_returns_200(self, core_client, created_employee_with_tenant, performance_threshold_standard):
        """H: POST /api/v1/employee/menus returns 200.

        CONTRACT NOTE (confirmed 2026-08-31):
        AssignMenuReq requires: TenantId, EmployeeProfileId, MenuIds (List<Guid>), CreatedBy (string).
        """
        mid = str(uuid.uuid4())
        # AssignMenuReq requires CreatedBy field
        payload = {
            "tenantId": created_employee_with_tenant["tenant_id"],
            "employeeProfileId": created_employee_with_tenant["employee_id"],
            "menuIds": [mid],
            "createdBy": created_employee_with_tenant["user_name"],
        }
        try:
            r = core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_MENUS, json=payload)
            ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
            ResponseValidator.validate_response_time(r, performance_threshold_standard)
            assert r.json().get("success") is True, (
                f"Expected success=True when assigning menu, got: {r.json()}"
            )
        finally:
            try:
                core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_MENUS_REMOVE, json=payload)
            except Exception: pass

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_assign_menu_without_auth_returns_401(self, anonymous_client):
        """A: POST without auth returns 401 or 403."""
        r = anonymous_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_MENUS, json={"tenantId": str(uuid.uuid4()), "employeeProfileId": str(uuid.uuid4()), "menuIds": []})
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("POST /api/v1/employee/menus/remove")
@pytest.mark.service("EmployeeService")
class TestRemoveEmployeeMenuAPI:
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_remove_menu_returns_200(self, core_client, created_employee_with_tenant, performance_threshold_standard):
        """H: POST /api/v1/employee/menus/remove returns 200.

        CONTRACT NOTE (confirmed 2026-08-31):
        AssignMenuReq requires: TenantId, EmployeeProfileId, MenuIds (List<Guid>), CreatedBy (string).
        First assign a menu, then remove it.
        """
        mid = str(uuid.uuid4())
        user_name = created_employee_with_tenant["user_name"]
        # AssignMenuReq requires CreatedBy field
        assign_payload = {
            "tenantId": created_employee_with_tenant["tenant_id"],
            "employeeProfileId": created_employee_with_tenant["employee_id"],
            "menuIds": [mid],
            "createdBy": user_name,
        }
        core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_MENUS, json=assign_payload)
        remove_payload = {
            "tenantId": created_employee_with_tenant["tenant_id"],
            "employeeProfileId": created_employee_with_tenant["employee_id"],
            "menuIds": [mid],
            "createdBy": user_name,
        }
        r = core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_MENUS_REMOVE, json=remove_payload)
        ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(r, performance_threshold_standard)
        assert r.json().get("success") is True, (
            f"Expected success=True when removing menu, got: {r.json()}"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_remove_menu_without_auth_returns_401(self, anonymous_client):
        """A: POST without auth returns 401 or 403."""
        r = anonymous_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_MENUS_REMOVE, json={"tenantId": str(uuid.uuid4()), "employeeProfileId": str(uuid.uuid4()), "menuIds": []})
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)
