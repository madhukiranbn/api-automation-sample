"""
Test data for BulkPro App APIs.

Endpoints:
GET    /api/settings/bulkpro/App
PUT    /api/settings/bulkpro/App/{id}
DELETE /api/settings/bulkpro/App/{id}
"""


class BulkProAppTestData:
    """Test data for BulkPro App APIs."""

    # ------------------------------------------------------------------ #
    # Endpoints
    # ------------------------------------------------------------------ #

    ENDPOINT_BULKPRO_APP = "/api/settings/bulkpro/App"

    @staticmethod
    def get_bulkpro_app_endpoint(app_id: int) -> str:
        return f"{BulkProAppTestData.ENDPOINT_BULKPRO_APP}/{app_id}"

    # ------------------------------------------------------------------ #
    # HTTP status codes
    # ------------------------------------------------------------------ #

    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_METHOD_NOT_ALLOWED = 405
    STATUS_CONFLICT = 409
    STATUS_UNSUPPORTED_MEDIA_TYPE = 415
    STATUS_UNPROCESSABLE_ENTITY = 422
    STATUS_INTERNAL_SERVER_ERROR = 500

    EXPECTED_UNAUTHORIZED_STATUS_CODES = [
        STATUS_UNAUTHORIZED,
        STATUS_FORBIDDEN,
    ]

    EXPECTED_BULKPRO_APPS = [
        "BulkTransactions",
        "Consolidation Manager",
    ]

    EXPECTED_VALIDATION_ERROR_STATUS_CODES = [
        STATUS_BAD_REQUEST,
        STATUS_UNPROCESSABLE_ENTITY,
    ]

    EXPECTED_NOT_FOUND_STATUS_CODES = [
        STATUS_BAD_REQUEST,
        STATUS_NOT_FOUND,
    ]

    EXPECTED_DELETE_ERROR_STATUS_CODES = [
        STATUS_BAD_REQUEST,
        STATUS_NOT_FOUND,
        STATUS_METHOD_NOT_ALLOWED,
        STATUS_INTERNAL_SERVER_ERROR,
    ]

    # ------------------------------------------------------------------ #
    # Error values
    # ------------------------------------------------------------------ #

    ERROR_CODE_BULKPRO_APP_NOT_FOUND = "BULKPRO_APP_NOT_FOUND"
    ERROR_CODE_NO_RECORDS_FOUND = "NO_RECORDS_FOUND"

    INVALID_ID_ZERO = 0
    INVALID_ID_NEGATIVE = -1
    INVALID_ID_NON_EXISTING_OFFSET = 1000
    INVALID_ID_PLAINTEXT = "invalid-app-id"
    INVALID_ID_SPECIAL = "!@#$%^&*()"
    INVALID_ID_SQL = "' OR '1'='1"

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
        "licenseKey",
        "appUrl",
        "appDisplayName",
        "appOrder",
        "appVersion",
        "status",
        "isActive",
        "userSecurityEnabled",
        "wsSecurityEnabled",
        "sessionTimeoutMinutes",
        "createdDate",
        "modifiedDate",
    ]

    EXPECTED_APP_ITEM_TYPES = {
        "id": int,
        "appName": str,
        "licenseKey": (str, type(None)),
        "appUrl": (str, type(None)),
        "appDisplayName": str,
        "appOrder": int,
        "appVersion": str,
        "status": str,
        "isActive": bool,
        "userSecurityEnabled": bool,
        "wsSecurityEnabled": bool,
        "sessionTimeoutMinutes": int,
        "createdDate": str,
        "modifiedDate": (str, type(None)),
    }

    EXPECTED_RESPONSE_FIELDS = [
        "id",
        "appName",
        "licenseKey",
        "appUrl",
        "appDisplayName",
        "appOrder",
        "appVersion",
        "status",
        "isActive",
        "userSecurityEnabled",
        "wsSecurityEnabled",
        "sessionTimeoutMinutes",
        "createdDate",
        "modifiedDate",
    ]

    UPDATABLE_FIELDS = [
        "licenseKey",
        "appUrl",
        "appDisplayName",
        "appOrder",
        "appVersion",
        "status",
        "isActive",
        "userSecurityEnabled",
        "wsSecurityEnabled",
        "sessionTimeoutMinutes",
    ]

    # ------------------------------------------------------------------ #
    # Success messages
    # ------------------------------------------------------------------ #

    MESSAGE_DATA_AVAILABLE = "Data Available"
    MESSAGE_UPDATED_SUCCESSFULLY = "Updated Successful"
    MESSAGE_DELETED_SUCCESSFULLY = "Deleted Successful"

    # ------------------------------------------------------------------ #
    # Payload factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_update_payload(existing_application: dict) -> dict:
        return {
            "licenseKey": existing_application.get("licenseKey"),
            "appUrl": existing_application.get("appUrl"),
            "appDisplayName": existing_application.get(
                "appDisplayName",
                "",
            ),
            "appOrder": existing_application.get("appOrder", 0),
            "appVersion": existing_application.get(
                "appVersion",
                "",
            ),
            "status": existing_application.get("status", ""),
            "isActive": existing_application.get(
                "isActive",
                False,
            ),
            "userSecurityEnabled": existing_application.get(
                "userSecurityEnabled",
                False,
            ),
            "wsSecurityEnabled": existing_application.get(
                "wsSecurityEnabled",
                False,
            ),
            "sessionTimeoutMinutes": existing_application.get(
                "sessionTimeoutMinutes",
                0,
            ),
        }

    @staticmethod
    def get_update_payload_with_changed_display_name(
        existing_application: dict,
        new_display_name: str,
    ) -> dict:
        payload = BulkProAppTestData.get_valid_update_payload(
            existing_application
        )
        payload["appDisplayName"] = new_display_name
        return payload

    @staticmethod
    def get_update_payload_with_changed_app_url(
        existing_application: dict,
        new_app_url: str,
    ) -> dict:
        payload = BulkProAppTestData.get_valid_update_payload(
            existing_application
        )
        payload["appUrl"] = new_app_url
        return payload

    @staticmethod
    def get_update_payload_with_changed_app_order(
        existing_application: dict,
        new_app_order: int,
    ) -> dict:
        payload = BulkProAppTestData.get_valid_update_payload(
            existing_application
        )
        payload["appOrder"] = new_app_order
        return payload

    @staticmethod
    def get_update_payload_with_changed_status(
        existing_application: dict,
        new_status: str,
    ) -> dict:
        payload = BulkProAppTestData.get_valid_update_payload(
            existing_application
        )
        payload["status"] = new_status
        return payload

    @staticmethod
    def get_update_payload_missing_display_name(
        existing_application: dict,
    ) -> dict:
        payload = BulkProAppTestData.get_valid_update_payload(
            existing_application
        )
        payload.pop("appDisplayName", None)
        return payload

    @staticmethod
    def get_update_payload_missing_app_version(
        existing_application: dict,
    ) -> dict:
        payload = BulkProAppTestData.get_valid_update_payload(
            existing_application
        )
        payload.pop("appVersion", None)
        return payload

    @staticmethod
    def get_update_payload_missing_status(
        existing_application: dict,
    ) -> dict:
        payload = BulkProAppTestData.get_valid_update_payload(
            existing_application
        )
        payload.pop("status", None)
        return payload

    @staticmethod
    def get_update_payload_with_empty_display_name(
        existing_application: dict,
    ) -> dict:
        payload = BulkProAppTestData.get_valid_update_payload(
            existing_application
        )
        payload["appDisplayName"] = ""
        return payload

    @staticmethod
    def get_update_payload_with_empty_app_version(
        existing_application: dict,
    ) -> dict:
        payload = BulkProAppTestData.get_valid_update_payload(
            existing_application
        )
        payload["appVersion"] = ""
        return payload

    @staticmethod
    def get_update_payload_with_empty_status(
        existing_application: dict,
    ) -> dict:
        payload = BulkProAppTestData.get_valid_update_payload(
            existing_application
        )
        payload["status"] = ""
        return payload
    

    @staticmethod
    def get_restore_payload(
        existing_application: dict,
    ) -> dict:
        return BulkProAppTestData.get_valid_update_payload(
            existing_application
        )