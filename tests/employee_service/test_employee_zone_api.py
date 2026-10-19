"""Tests for Employee Bootstrap + Employee Zone APIs."""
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
def created_employee_id(core_client):
    payload = EmployeeTestData.get_create_employee_payload()
    r = core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE, json=payload)
    assert r.status_code == EmployeeTestData.STATUS_OK
    data = r.json().get("data", {})
    eid = data.get("employeeProfileId")
    user_name = data.get("userName", "automation")
    assert eid
    yield {"employee_id": eid, "user_name": user_name}
    try:
        core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_DEACTIVATE, params=EmployeeTestData.get_employee_deactivate_params(eid))
    except Exception: pass

@pytest.fixture(scope="function")
def available_zone_id(core_client):
    """Get a valid zone ID (GUID) from the zones list.

    CONTRACT NOTE (confirmed 2026-08-31):
    GET /api/v1/zones returns a list of zone GUIDs (not zone name strings).
    AssignZoneReq requires ZoneId (Guid) field, not ZoneName.
    """
    r = core_client.get(EmployeeTestData.ENDPOINT_ZONES_LIST)
    assert r.status_code == EmployeeTestData.STATUS_OK
    zones = r.json().get("data", [])
    if not zones: pytest.skip("No zones available")
    return zones[0]  # First zone GUID

@pytest.mark.endpoint("GET /api/v1/employee/bootstrap")
@pytest.mark.service("EmployeeService")
class TestEmployeeBootstrapAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_employee_bootstrap_returns_200(self, core_client, performance_threshold_standard):
        """H: GET /api/v1/employee/bootstrap returns 200."""
        r = core_client.get(EmployeeTestData.ENDPOINT_EMPLOYEE_BOOTSTRAP)
        ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(r, performance_threshold_standard)
        j = ResponseValidator.validate_json_response(r)
        assert j.get("success") is True
        assert j.get("data") is not None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_employee_bootstrap_response_has_api_response_fields(self, core_client):
        """S: Response contains ApiResponse envelope fields."""
        j = core_client.get(EmployeeTestData.ENDPOINT_EMPLOYEE_BOOTSTRAP).json()
        for f in EmployeeTestData.EXPECTED_API_RESPONSE_WITH_DATA_FIELDS:
            assert f in j

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_employee_bootstrap_without_auth_returns_401(self, anonymous_client):
        """A: GET without auth returns 401 or 403."""
        r = anonymous_client.get(EmployeeTestData.ENDPOINT_EMPLOYEE_BOOTSTRAP)
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("GET /api/v1/zones")
@pytest.mark.service("EmployeeService")
class TestGetZonesListAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_zones_list_returns_200(self, core_client, performance_threshold_standard):
        """H: GET /api/v1/zones returns 200 with list."""
        r = core_client.get(EmployeeTestData.ENDPOINT_ZONES_LIST)
        ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(r, performance_threshold_standard)
        j = ResponseValidator.validate_json_response(r)
        assert j.get("success") is True
        assert isinstance(j.get("data"), list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_zones_list_without_auth_returns_401(self, anonymous_client):
        """A: GET without auth returns 401 or 403."""
        r = anonymous_client.get(EmployeeTestData.ENDPOINT_ZONES_LIST)
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("GET /api/v1/employee/zones/by-employeeProfileId/{employeeProfileId}")
@pytest.mark.service("EmployeeService")
class TestGetEmployeeZonesAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_employee_zones_returns_200(self, core_client, created_employee_id, performance_threshold_standard):
        """H: GET zones for employee returns 200."""
        r = core_client.get(EmployeeTestData.get_zones_by_employee_endpoint(created_employee_id["employee_id"]))
        ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(r, performance_threshold_standard)
        j = ResponseValidator.validate_json_response(r)
        assert j.get("success") is True
        assert isinstance(j.get("data"), list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_employee_zones_without_auth_returns_401(self, anonymous_client):
        """A: GET without auth returns 401 or 403."""
        r = anonymous_client.get(EmployeeTestData.get_zones_by_employee_endpoint(str(uuid.uuid4())))
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("POST /api/v1/employee/zones")
@pytest.mark.service("EmployeeService")
class TestAssignEmployeeZoneAPI:
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_assign_zone_returns_200(self, core_client, created_employee_id, available_zone_id, performance_threshold_standard):
        """H: POST /api/v1/employee/zones returns 200.

        CONTRACT NOTE (confirmed 2026-08-31):
        AssignZoneReq requires: EmployeeProfileId (Guid), UserName (string), ZoneId (Guid).
        GET /api/v1/zones returns a list of zone GUIDs use as ZoneId.
        """
        payload = {
            "employeeProfileId": created_employee_id["employee_id"],
            "userName": created_employee_id["user_name"],
            "zoneId": available_zone_id,
        }
        try:
            r = core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_ZONES, json=payload)
            ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
            ResponseValidator.validate_response_time(r, performance_threshold_standard)
            assert r.json().get("success") is True, (
                f"Expected success=True when assigning zone, got: {r.json()}"
            )
        finally:
            try:
                core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_ZONES_REMOVE, json=payload)
            except Exception: pass

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_assign_zone_without_auth_returns_401(self, anonymous_client):
        """A: POST without auth returns 401 or 403."""
        r = anonymous_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_ZONES, json={"employeeProfileId": str(uuid.uuid4()), "zoneName": "X"})
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("POST /api/v1/employee/zones/remove")
@pytest.mark.service("EmployeeService")
class TestRemoveEmployeeZoneAPI:
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_remove_zone_returns_200(self, core_client, created_employee_id, available_zone_id, performance_threshold_standard):
        """H: POST /api/v1/employee/zones/remove returns 200.

        CONTRACT NOTE (confirmed 2026-08-31):
        AssignZoneReq requires: EmployeeProfileId (Guid), UserName (string), ZoneId (Guid).
        First assign, then remove.
        """
        payload = {
            "employeeProfileId": created_employee_id["employee_id"],
            "userName": created_employee_id["user_name"],
            "zoneId": available_zone_id,
        }
        core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_ZONES, json=payload)
        r = core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_ZONES_REMOVE, json=payload)
        ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(r, performance_threshold_standard)
        assert r.json().get("success") is True, (
            f"Expected success=True when removing zone, got: {r.json()}"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_remove_zone_without_auth_returns_401(self, anonymous_client):
        """A: POST without auth returns 401 or 403."""
        r = anonymous_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_ZONES_REMOVE, json={"employeeProfileId": str(uuid.uuid4()), "zoneName": "X"})
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)
