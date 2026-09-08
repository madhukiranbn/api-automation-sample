"""
Test data constants and helpers for Employee Service API automation.

Base URL: config.base_url_core_service_dev
Swagger:  https://pickpro-core-service-dev.azurewebsites.net/swagger/v1/swagger.json
Tags:     Employee.Profile, Employee.Applications, Employee.Menus, Employee.Group,
          Employee.Zone, Employee.Permissions, Employee.PickLevel,
          Employee.BulkPickRange, Employee.ColumnPreference, Group, Group.Permissions

Key response shapes:
  EmployeeProfileDto { id, tenantId, userName, email?, phoneNumber?, firstName?,
                       lastName?, MI?, accessLevel, maximumOrders, maximumOrdersPutAway,
                       isActive, active, ... }
  ApiResponse<T>     { success: bool, data: T, message: str?, errorCode: str? }
  ApiResponse        { success: bool, message: str?, errorCode: str? }
"""

import uuid

from test_data.common.api_status_codes import APIStatusCodes


class EmployeeTestData(APIStatusCodes):
    """Test data and constants for the Core Service Employee APIs."""

    # ------------------------------------------------------------------
    # Status codes
    # ------------------------------------------------------------------
    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404

    # ------------------------------------------------------------------
    # Employee.Profile endpoints
    # ------------------------------------------------------------------
    ENDPOINT_EMPLOYEE_BOOTSTRAP = "/api/v1/employee/bootstrap"
    ENDPOINT_EMPLOYEE_LOOKUP = "/api/v1/employee/lookup"
    ENDPOINT_EMPLOYEE_CREATE = "/api/v1/employee"
    ENDPOINT_EMPLOYEE_UPDATE = "/api/v1/employee"
    ENDPOINT_EMPLOYEE_DEACTIVATE = "/api/v1/employee/deactivate"
    ENDPOINT_EMPLOYEE_CHANGE_PASSWORD = "/api/v1/employee/change-password"

    @staticmethod
    def get_employee_by_id_endpoint(employee_id: str) -> str:
        """Return path for GET /api/v1/employee/by-employeeid/{employeeId}."""
        return f"/api/v1/employee/by-employeeid/{employee_id}"

    @staticmethod
    def get_employee_usercontext_endpoint(user_id: str) -> str:
        """Return path for GET /api/v1/employee/usercontext/{userId}."""
        return f"/api/v1/employee/usercontext/{user_id}"

    @staticmethod
    def get_employee_details_params(employee_id: str) -> dict:
        """Return query params for GET /api/v1/employee/details."""
        return {"employeeId": employee_id}

    @staticmethod
    def get_employee_update_params(employee_id: str) -> dict:
        """Return query params for PUT /api/v1/employee."""
        return {"employeeId": employee_id}

    @staticmethod
    def get_employee_deactivate_params(employee_id: str) -> dict:
        """Return query params for POST /api/v1/employee/deactivate."""
        return {"employeeId": employee_id}

    # ------------------------------------------------------------------
    # Employee.Applications endpoints
    # ------------------------------------------------------------------
    ENDPOINT_EMPLOYEE_APPLICATIONS = "/api/v1/employee/applications"
    ENDPOINT_EMPLOYEE_APPLICATIONS_REMOVE = "/api/v1/employee/applications/remove"

    @staticmethod
    def get_applications_by_userid_endpoint(employee_profile_id: str) -> str:
        return f"/api/v1/employee/applications/by-userid/{employee_profile_id}"

    @staticmethod
    def get_applications_by_appid_endpoint(app_id: str) -> str:
        return f"/api/v1/employee/applications/by-application/{app_id}"

    # ------------------------------------------------------------------
    # Employee.Menus endpoints
    # ------------------------------------------------------------------
    ENDPOINT_EMPLOYEE_MENUS = "/api/v1/employee/menus"
    ENDPOINT_EMPLOYEE_MENUS_REMOVE = "/api/v1/employee/menus/remove"

    @staticmethod
    def get_menus_by_userid_endpoint(employee_profile_id: str) -> str:
        return f"/api/v1/employee/menus/by-userid/{employee_profile_id}"

    @staticmethod
    def get_menus_by_menuid_endpoint(menu_id: str) -> str:
        return f"/api/v1/employee/menus/by-menu/{menu_id}"

    # ------------------------------------------------------------------
    # Employee.Group endpoints
    # ------------------------------------------------------------------
    ENDPOINT_EMPLOYEE_GROUP_ASSIGN = "/api/v1/employee-group/assign"
    ENDPOINT_EMPLOYEE_GROUP_REMOVE = "/api/v1/employee-group/remove"
    ENDPOINT_EMPLOYEE_GROUP_PRIMARY_ROLE = "/api/v1/employee-group/primary-role"

    @staticmethod
    def get_user_roles_endpoint(employee_id: str) -> str:
        return f"/api/v1/employee-group/user-roles/{employee_id}"

    @staticmethod
    def get_employees_in_group_endpoint(group_id: str) -> str:
        return f"/api/v1/employee-group/employees-in-group/{group_id}"

    # ------------------------------------------------------------------
    # Employee.Zone endpoints
    # ------------------------------------------------------------------
    ENDPOINT_ZONES_LIST = "/api/v1/zones"
    ENDPOINT_EMPLOYEE_ZONES = "/api/v1/employee/zones"
    ENDPOINT_EMPLOYEE_ZONES_REMOVE = "/api/v1/employee/zones/remove"

    @staticmethod
    def get_zones_by_employee_endpoint(employee_profile_id: str) -> str:
        return f"/api/v1/employee/zones/by-employeeProfileId/{employee_profile_id}"

    # ------------------------------------------------------------------
    # Employee.Permissions endpoints
    # ------------------------------------------------------------------
    ENDPOINT_PERMISSIONS_LIST = "/api/v1/permission"
    ENDPOINT_PERMISSION_ADMIN_FLAG = "/api/v1/permission/admin-flag"

    @staticmethod
    def get_permission_by_id_endpoint(permission_id: str) -> str:
        return f"/api/v1/permission/{permission_id}"

    @staticmethod
    def get_permission_by_name_endpoint(name: str) -> str:
        return f"/api/v1/permission/by-name/{name}"

    # ------------------------------------------------------------------
    # Employee.PickLevel endpoints
    # ------------------------------------------------------------------
    ENDPOINT_PICKLEVELS = "/api/v1/picklevels"

    @staticmethod
    def get_picklevels_by_username_endpoint(username: str) -> str:
        return f"/api/v1/picklevels/by-username/{username}"

    @staticmethod
    def get_delete_picklevel_endpoint(level_id: int) -> str:
        return f"/api/v1/picklevels/{level_id}"

    # ------------------------------------------------------------------
    # Employee.BulkPickRange endpoints
    # ------------------------------------------------------------------
    ENDPOINT_BULK_PICK_RANGES = "/api/v1/employee/bulk-pick-ranges"
    ENDPOINT_BULK_PICK_RANGES_DELETE = "/api/v1/employee/bulk-pick-ranges/delete"

    @staticmethod
    def get_bulk_pick_ranges_by_username_endpoint(username: str) -> str:
        return f"/api/v1/employee/bulk-pick-ranges/by-username/{username}"

    # ------------------------------------------------------------------
    # Employee.ColumnPreference endpoints
    # ------------------------------------------------------------------
    ENDPOINT_COLUMN_PREFERENCES_SAVE = "/api/v1/column-preferences/save"

    @staticmethod
    def get_column_preferences_by_user_endpoint(employee_profile_id: str) -> str:
        return f"/api/v1/column-preferences/by-user/{employee_profile_id}"

    # ------------------------------------------------------------------
    # Group endpoints
    # ------------------------------------------------------------------
    ENDPOINT_GROUP_GET_ALL = "/api/v1/group/GetAllGroups"
    ENDPOINT_GROUP_CREATE = "/api/v1/group/Create"
    ENDPOINT_GROUP_UPDATE = "/api/v1/group/Update"

    @staticmethod
    def get_group_by_id_endpoint(group_id: str) -> str:
        return f"/api/v1/group/GetById/{group_id}"

    @staticmethod
    def get_group_by_name_endpoint(name: str) -> str:
        return f"/api/v1/group/GetByName/{name}"

    @staticmethod
    def get_group_delete_endpoint(group_id: str) -> str:
        return f"/api/v1/group/Delete/{group_id}"

    # ------------------------------------------------------------------
    # Group.Permissions endpoints
    # ------------------------------------------------------------------
    ENDPOINT_GROUP_PERMISSIONS = "/api/v1/group/permissions/permissions"
    ENDPOINT_GROUP_PERMISSIONS_CLONE = "/api/v1/group/permissions/clone"

    @staticmethod
    def get_group_permissions_endpoint(group_id: str) -> str:
        return f"/api/v1/group/permissions/permissions/{group_id}"

    # ------------------------------------------------------------------
    # Expected response fields
    # ------------------------------------------------------------------
    EXPECTED_API_RESPONSE_FIELDS = ("success", "message", "errorCode")
    EXPECTED_API_RESPONSE_WITH_DATA_FIELDS = ("success", "data", "message", "errorCode")

    EXPECTED_EMPLOYEE_PROFILE_FIELDS = (
        "id", "userName", "isActive",
    )

    EXPECTED_GROUP_DTO_FIELDS = ("id", "name")

    EXPECTED_PERMISSION_DTO_FIELDS = ("id", "name")

    # ------------------------------------------------------------------
    # Invalid / edge-case values
    # ------------------------------------------------------------------
    NULL_GUID = "00000000-0000-0000-0000-000000000000"
    INVALID_GUID_FORMAT = "not-a-valid-guid"

    # ------------------------------------------------------------------
    # Dynamic test data generators
    # ------------------------------------------------------------------
    @staticmethod
    def generate_unique_username() -> str:
        """Generate a unique automation-owned username."""
        short_id = str(uuid.uuid4()).replace("-", "")[:8]
        return f"auto_emp_{short_id}"

    @staticmethod
    def generate_unique_group_name() -> str:
        """Generate a unique automation-owned group name."""
        short_id = str(uuid.uuid4()).replace("-", "")[:8]
        return f"AUTO_GRP_{short_id}"

    @staticmethod
    def get_create_employee_payload(
        username: str = None,
        password: str = "Test@1234!",
        access_level: str = "Staff",
        first_name: str = "Auto",
        last_name: str = "TestEmployee",
    ) -> dict:
        """Return a valid EmployeeDetailsRequest payload for POST /api/v1/employee."""
        if username is None:
            username = EmployeeTestData.generate_unique_username()
        return {
            "userName": username,
            "password": password,
            "email": f"{username}@automation.test",
            "firstName": first_name,
            "lastName": last_name,
            "accessLevel": access_level,
            "maximumOrders": 10,
            "maximumOrdersPutAway": 10,
            "isActive": True,
            "active": True,
        }

    @staticmethod
    def get_update_employee_payload(
        username: str,
        password: str = "Test@1234!",
        access_level: str = "Staff",
        first_name: str = "AutoUpdated",
        last_name: str = "TestEmployee",
    ) -> dict:
        """Return a valid EmployeeDetailsRequest payload for PUT /api/v1/employee."""
        return {
            "userName": username,
            "password": password,
            "email": f"{username}@automation.test",
            "firstName": first_name,
            "lastName": last_name,
            "accessLevel": access_level,
            "maximumOrders": 20,
            "maximumOrdersPutAway": 20,
            "isActive": True,
            "active": True,
        }

    @staticmethod
    def get_create_group_payload(name: str = None) -> dict:
        """Return a valid CreateGroupReq payload for POST /api/v1/group/Create."""
        if name is None:
            name = EmployeeTestData.generate_unique_group_name()
        return {"name": name, "description": "Automation test group"}

    @staticmethod
    def get_update_group_payload(group_id: str, name: str) -> dict:
        """Return a valid UpdateGroupReq payload for PUT /api/v1/group/Update."""
        return {
            "id": group_id,
            "name": name,
            "description": "Automation test group — updated",
        }
