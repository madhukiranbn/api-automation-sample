"""
Test cases for Employee Permissions APIs.

GET /api/v1/permission                List permissions (with optional filter)
GET /api/v1/permission/{id}           Get permission by ID
GET /api/v1/permission/by-name/{name} Get permission by name
PUT /api/v1/permission/admin-flag     Set admin flag

Base URL: config.base_url_core_service_qa
Auth:     Bearer token (JWT) via AuthService

Permissions are seeded data no POST/DELETE.
PUT admin-flag modifies a permission's isAdminOnly flag.

Developer xUnit scenarios (PermissionEndpointsTests.cs, PermissionServiceTests.cs):
  H: List_ReturnsOkWithPermissions             COVERED
  H: GetById_WithValidId_ReturnsOk             COVERED
  N: GetById_WithNonExistingId_Returns404      COVERED
  H: GetByName_WithValidName_ReturnsOk         COVERED
  N: GetByName_WithNonExistingName_Returns404  COVERED
  H: SetAdminFlag_WithValidRequest_ReturnsOk   COVERED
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
def existing_permission(core_client: APIClient) -> dict:
    """
    Retrieve an existing permission from the list endpoint.
    Filters to a permission name that is safe for URL routing
    (no '/', '?', '#', or other special characters that break path segments).
    Skips if no safe permissions exist.
    """
    response = core_client.get(EmployeeTestData.ENDPOINT_PERMISSIONS_LIST)
    assert response.status_code == EmployeeTestData.STATUS_OK, (
        f"Setup: GET /api/v1/permission failed with {response.status_code}"
    )
    json_data = response.json()
    items = json_data.get("data", [])
    if not items:
        pytest.skip("No permissions found cannot test permission by ID/name")
    # Filter to permissions whose name is safe for URL path segments
    # Avoid names with '/', '?', '#', '%' which break URL routing
    url_safe_items = [
        p for p in items
        if p.get("permissionName")
        and "/" not in p["permissionName"]
        and "?" not in p["permissionName"]
        and "#" not in p["permissionName"]
        and "%" not in p["permissionName"]
    ]
    if not url_safe_items:
        pytest.skip("No URL-safe permissions found cannot test permission by name")
    return url_safe_items[0]


@pytest.mark.endpoint("GET /api/v1/permission")
@pytest.mark.service("EmployeeService")
class TestListPermissionsAPI:
    """Tests for GET /api/v1/permission."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_list_permissions_returns_200(
        self,
        core_client: APIClient,
        performance_threshold_standard,
    ):
        """H: GET /api/v1/permission returns 200."""
        response = core_client.get(EmployeeTestData.ENDPOINT_PERMISSIONS_LIST)
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, "success must be True"
        assert isinstance(json_data.get("data"), list), "data must be a list"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_list_permissions_with_filter(
        self, core_client: APIClient
    ):
        """B: GET with filter=nonexisting returns 200 with empty or filtered list."""
        response = core_client.get(
            EmployeeTestData.ENDPOINT_PERMISSIONS_LIST,
            params={"filter": "ZZNONEXISTINGPERMISSIONXXX"},
        )
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data.get("data"), list), "data must be a list"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_list_permissions_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: GET without Bearer token returns 401 or 403."""
        response = anonymous_client.get(EmployeeTestData.ENDPOINT_PERMISSIONS_LIST)
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        ), f"Expected 401 or 403, got {response.status_code}"


@pytest.mark.endpoint("GET /api/v1/permission/{id}")
@pytest.mark.service("EmployeeService")
class TestGetPermissionByIdAPI:
    """Tests for GET /api/v1/permission/{id}."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_permission_by_id_returns_200(
        self,
        core_client: APIClient,
        existing_permission: dict,
        performance_threshold_standard,
    ):
        """H: GET /api/v1/permission/{id} returns 200."""
        endpoint = EmployeeTestData.get_permission_by_id_endpoint(
            existing_permission["id"]
        )
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, "success must be True"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_permission_by_id_non_existing_returns_404(
        self, core_client: APIClient
    ):
        """N: GET with non-existing id returns 404."""
        endpoint = EmployeeTestData.get_permission_by_id_endpoint(str(uuid.uuid4()))
        response = core_client.get(endpoint)
        assert response.status_code == EmployeeTestData.STATUS_NOT_FOUND, (
            f"Expected 404, got {response.status_code}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_permission_by_id_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: GET without Bearer token returns 401 or 403."""
        endpoint = EmployeeTestData.get_permission_by_id_endpoint(str(uuid.uuid4()))
        response = anonymous_client.get(endpoint)
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        ), f"Expected 401 or 403, got {response.status_code}"


@pytest.mark.endpoint("GET /api/v1/permission/by-name/{name}")
@pytest.mark.service("EmployeeService")
class TestGetPermissionByNameAPI:
    """Tests for GET /api/v1/permission/by-name/{name}."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_permission_by_name_returns_200(
        self,
        core_client: APIClient,
        existing_permission: dict,
        performance_threshold_standard,
    ):
        """H: GET /api/v1/permission/by-name/{name} returns 200."""
        endpoint = EmployeeTestData.get_permission_by_name_endpoint(
            existing_permission["permissionName"]
        )
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, "success must be True"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_permission_by_name_non_existing_returns_404(
        self, core_client: APIClient
    ):
        """N: GET with non-existing name returns 404."""
        endpoint = EmployeeTestData.get_permission_by_name_endpoint(
            "ZZNONEXISTING_PERMISSION_XYZ"
        )
        response = core_client.get(endpoint)
        assert response.status_code == EmployeeTestData.STATUS_NOT_FOUND, (
            f"Expected 404, got {response.status_code}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_permission_by_name_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: GET without Bearer token returns 401 or 403."""
        endpoint = EmployeeTestData.get_permission_by_name_endpoint("test")
        response = anonymous_client.get(endpoint)
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        ), f"Expected 401 or 403, got {response.status_code}"


@pytest.mark.endpoint("PUT /api/v1/permission/admin-flag")
@pytest.mark.service("EmployeeService")
class TestSetPermissionAdminFlagAPI:
    """Tests for PUT /api/v1/permission/admin-flag."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_set_admin_flag_returns_200(
        self,
        core_client: APIClient,
        existing_permission: dict,
        performance_threshold_standard,
    ):
        """H: PUT /api/v1/permission/admin-flag returns 200.

        Captures original isAdminOnly, toggles it, then restores in finally.
        """
        original_is_admin = existing_permission.get("isAdminOnly", False)
        permission_id = existing_permission["id"]

        try:
            payload = {
                "permissionId": permission_id,
                "isAdminOnly": not original_is_admin,
            }
            response = core_client.put(
                EmployeeTestData.ENDPOINT_PERMISSION_ADMIN_FLAG,
                json=payload,
            )
            ResponseValidator.validate_status_code(
                response, EmployeeTestData.STATUS_OK
            )
            ResponseValidator.validate_response_time(
                response, performance_threshold_standard
            )
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data.get("success") is True, "success must be True"
        finally:
            # Restore original admin flag
            try:
                restore_payload = {
                    "permissionId": permission_id,
                    "isAdminOnly": original_is_admin,
                }
                core_client.put(
                    EmployeeTestData.ENDPOINT_PERMISSION_ADMIN_FLAG,
                    json=restore_payload,
                )
            except Exception:
                pass

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_set_admin_flag_without_auth_returns_401(
        self, anonymous_client: APIClient
    ):
        """A: PUT without Bearer token returns 401 or 403."""
        payload = {
            "permissionId": str(uuid.uuid4()),
            "isAdminOnly": True,
        }
        response = anonymous_client.put(
            EmployeeTestData.ENDPOINT_PERMISSION_ADMIN_FLAG,
            json=payload,
        )
        assert response.status_code in (
            EmployeeTestData.STATUS_UNAUTHORIZED,
            EmployeeTestData.STATUS_FORBIDDEN,
        ), f"Expected 401 or 403, got {response.status_code}"
