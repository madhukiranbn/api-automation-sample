"""
Test data for BulkPro Settings APIs.

Base URL:
config.base_url_bulkpro_qa =
https://pickpro-settings-service-qa.azurewebsites.net

Note:
All endpoint constants must match the exact Swagger paths.
"""


class BulkProTestData:
    """Test data for BulkPro Settings APIs."""

    # ------------------------------------------------------------------ #
    # Endpoints
    # ------------------------------------------------------------------ #

    ENDPOINT_BULKPRO_APP = "/api/settings/applications"
    ENDPOINT_BULKPRO_MENUS = "/api/settings/bulkpro/config/menus"
    # ROUTE_MIGRATION: legacy /api/settings/bulkpro/config/params (HTTP 404) migrated
    # to the current Swagger route /api/settings/params.
    ENDPOINT_BULKPRO_PARAMS = "/api/settings/params"

    BULKPRO_APP_QUERY_PARAMS = {
        "isBulkProApp": "true",
    }

    @staticmethod
    def get_bulkpro_app_endpoint(app_id: int) -> str:
        return f"/api/settings/applications/{app_id}"

    @staticmethod
    def get_delete_app_endpoint(app_id: int) -> str:
        return f"/api/settings/bulkpro/App/{app_id}"

    @staticmethod
    def get_bulkpro_menu_endpoint(menu_name: str) -> str:
        return f"/api/settings/bulkpro/config/menus/{menu_name}"

    @staticmethod
    def get_delete_menu_endpoint(menu_name: str) -> str:
        return f"/api/settings/bulkpro/config/menus/{menu_name}"

    @staticmethod
    def get_bulkpro_param_endpoint(param_name: str) -> str:
        # ROUTE_MIGRATION: legacy /api/settings/bulkpro/config/params/{paramName}
        # migrated to /api/settings/params/{paramName} (current Swagger route).
        return f"/api/settings/params/{param_name}"

    # ------------------------------------------------------------------ #
    # HTTP status codes
    # ------------------------------------------------------------------ #

    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_CONFLICT = 409
    STATUS_METHOD_NOT_ALLOWED = 405
    STATUS_UNSUPPORTED_MEDIA_TYPE = 415
    STATUS_UNPROCESSABLE_ENTITY = 422
    STATUS_INTERNAL_SERVER_ERROR = 500

    EXPECTED_DELETE_ERROR_STATUS_CODES = [
        STATUS_BAD_REQUEST,
        STATUS_NOT_FOUND,
        STATUS_INTERNAL_SERVER_ERROR,
    ]

    EXPECTED_UNAUTHORIZED_STATUS_CODES = [
        STATUS_UNAUTHORIZED,
        STATUS_FORBIDDEN,
    ]

    EXPECTED_UNAUTHORIZED_OR_BAD_REQUEST_STATUS_CODES = [
        STATUS_UNAUTHORIZED,
        STATUS_FORBIDDEN,
        STATUS_BAD_REQUEST,
    ]

    # ------------------------------------------------------------------ #
    # Invalid test data
    # ------------------------------------------------------------------ #

    NULL_GUID = "00000000-0000-0000-0000-000000000000"

    INVALID_ID_PLAINTEXT = "invalid-app-id"
    INVALID_ID_NUMERIC = "12345"
    INVALID_ID_SPECIAL = "!@#$%^&*()"
    INVALID_ID_SQL = "' OR '1'='1"

    INVALID_MENU_NAME_NUMERIC = "12345"
    INVALID_MENU_NAME_SPECIAL = "!@#$%^&*()"
    INVALID_MENU_NAME_SQL = "' OR '1'='1"

    ERROR_CODE_NOT_FOUND = "APP_NOT_FOUND"

    # ------------------------------------------------------------------ #
    # Expected response fields
    # ------------------------------------------------------------------ #

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    EXPECTED_APP_ITEM_FIELDS = [
        "id",
        "appName",
        "appDisplayName",
        "appUrl",
        "licenseKey",
        "isActive",
        "userSecurityEnabled",
        "wsSecurityEnabled",
        "isLogixProApp",
        "isBulkProApp",
        "appOrder",
        "appVersion",
        "status",
        "sessionTimeoutMinutes",
        "createdDate",
        "createdBy",
        "modifiedDate",
        "modifiedBy",
    ]

    # CONTRACT_CLARIFICATION: new /api/settings/params route returns
    # paramDescription (not paramDescr) and includes id, moduleId, modifiedAt.
    EXPECTED_PARAM_ITEM_FIELDS = [
        "paramName",
        "paramDescription",
        "paramValue",
        "appName",
    ]

    EXPECTED_MENUS_DATA_FIELDS = [
        "menus",
    ]

    EXPECTED_MENU_ITEM_FIELDS = [
        "id",
        "appID",
        "appName",
        "menuName",
        "menuDisplayName",
        "menuUrl",
        "parentMenuName",
        "status",
        "displayOrder",
        "userSecurity",
    ]

    # ------------------------------------------------------------------ #
    # Payload factory methods — App
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_update_app_payload(existing_entry: dict) -> dict:
        """
        Build a valid PUT payload from an existing GET response entry.

        Uses current values so no data is changed.
        """
        return {
            "id": existing_entry.get("id"),
            "appName": existing_entry.get("appName"),
            "appDisplayName": existing_entry.get("appDisplayName"),
            "appUrl": existing_entry.get("appUrl"),
            "licenseKey": existing_entry.get("licenseKey"),
            "isActive": existing_entry.get("isActive"),
            "userSecurityEnabled": existing_entry.get(
                "userSecurityEnabled"
            ),
            "wsSecurityEnabled": existing_entry.get(
                "wsSecurityEnabled"
            ),
            "isLogixProApp": existing_entry.get("isLogixProApp"),
            "isBulkProApp": existing_entry.get("isBulkProApp"),
            "appOrder": existing_entry.get("appOrder"),
            "appVersion": existing_entry.get("appVersion"),
            "status": existing_entry.get("status"),
            "sessionTimeoutMinutes": existing_entry.get(
                "sessionTimeoutMinutes"
            ),
        }

    @staticmethod
    def get_update_app_payload_with_changed_display_name(
        existing_entry: dict,
        new_display_name: str,
    ) -> dict:
        payload = BulkProTestData.get_valid_update_app_payload(existing_entry)
        payload["appDisplayName"] = new_display_name
        return payload

    @staticmethod
    def get_update_app_payload_missing_id(existing_entry: dict) -> dict:
        payload = BulkProTestData.get_valid_update_app_payload(existing_entry)
        payload.pop("id", None)
        return payload

    # ------------------------------------------------------------------ #
    # Payload factory methods — Menu
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_update_menu_payload(existing_menu: dict) -> dict:
        return {
            "appID": existing_menu.get("appID", 0),
            "menuDisplayName": existing_menu.get(
                "menuDisplayName", ""
            ),
            "menuUrl": existing_menu.get("menuUrl", ""),
            "parentMenuName": existing_menu.get(
                "parentMenuName", ""
            ),
            "status": existing_menu.get("status", "Active"),
            "displayOrder": existing_menu.get(
                "displayOrder", 0
            ),
            "userSecurity": existing_menu.get(
                "userSecurity", False
            ),
        }

    @staticmethod
    def get_update_menu_payload_with_changed_display_name(
        existing_menu: dict,
        new_display_name: str,
    ) -> dict:
        payload = BulkProTestData.get_valid_update_menu_payload(
            existing_menu
        )
        payload["menuDisplayName"] = new_display_name
        return payload

    @staticmethod
    def get_update_menu_payload_missing_app_id(
        existing_menu: dict,
    ) -> dict:
        payload = BulkProTestData.get_valid_update_menu_payload(
            existing_menu
        )
        payload.pop("appID", None)
        return payload

    # ------------------------------------------------------------------ #
    # Payload factory methods — Param
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_update_param_payload(
        existing_param: dict,
    ) -> dict:
        """
        Build a valid PUT payload from an existing GET response entry.

        ROUTE_MIGRATION fix: new /api/settings/params route uses 'paramDescription'
        (not 'paramDescr') in both the GET response and the PUT request body.
        The legacy /api/settings/bulkpro/config/params route used 'paramDescr'.
        """
        return {
            "paramName": existing_param.get("paramName", ""),
            # Support both old (paramDescr) and new (paramDescription) field names
            "paramDescription": (
                existing_param.get("paramDescription")
                or existing_param.get("paramDescr", "")
            ),
            "paramValue": existing_param.get("paramValue", ""),
            "appName": existing_param.get("appName", ""),
        }

    @staticmethod
    def get_update_param_payload_with_changed_descr(
        existing_param: dict,
        new_descr: str,
    ) -> dict:
        """Build a PUT payload with a changed paramDescription for persistence testing."""
        payload = BulkProTestData.get_valid_update_param_payload(
            existing_param
        )
        payload["paramDescription"] = new_descr
        return payload
