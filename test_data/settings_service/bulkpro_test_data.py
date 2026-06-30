"""
Test data for BulkPro App APIs.

GET /api/settings/bulkpro/App
PUT /api/settings/bulkpro/App/{id}

Note:
  - Base URL: config.base_url_bulkpro_qa
    (https://bulkpro-frontend-qa.azurewebsites.net/settings-api)
  - Auth: same AuthService / PickPro token
  - GET returns a list of BulkPro app entries for the tenant.
  - PUT updates an existing entry by its UUID id.
  - Setup chain: GET → capture first entry id and fields → PUT.
"""


class BulkProTestData:
    """Test data for BulkPro App and Menu Settings APIs."""

    # ------------------------------------------------------------------ #
    # Endpoints
    # ------------------------------------------------------------------ #

    # ------------------------------------------------------------------ #
    # NOTE ON BASE URL AND ENDPOINTS:
    # config.base_url_bulkpro_qa = "https://bulkpro-frontend-qa.azurewebsites.net/settings-api"
    #
    # The base URL already includes "/settings-api" so endpoints must NOT
    # include "/api/" prefix — they start with "/settings/..." directly.
    #
    # Correct full URL: .../settings-api/settings/bulkpro/App
    # Wrong full URL:   .../settings-api/api/settings/bulkpro/App  ← double /api/
    # ------------------------------------------------------------------ #

    ENDPOINT_BULKPRO_APP   = "/settings/bulkpro/App"
    ENDPOINT_BULKPRO_MENUS = "/settings/bulkpro/config/menus"

    @staticmethod
    def get_bulkpro_app_endpoint(app_id: str) -> str:
        """Return PUT/DELETE endpoint for a specific BulkPro App entry."""
        return f"/settings/bulkpro/App/{app_id}"

    @staticmethod
    def get_bulkpro_menu_endpoint(menu_name: str) -> str:
        """Return PUT/DELETE endpoint for a specific BulkPro Menu entry."""
        return f"/settings/bulkpro/config/menus/{menu_name}"

    # ------------------------------------------------------------------ #
    # Status codes
    # ------------------------------------------------------------------ #

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_UNPROCESSABLE_ENTITY = 422
    STATUS_UNSUPPORTED_MEDIA_TYPE = 415
    STATUS_INTERNAL_SERVER_ERROR = 500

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
        "appId",
        "appName",
        "appDisplayName",
        "appUrl",
        "appVersion",
        "status",
        "isActive",
        "userSecurityEnabled",
        "wsSecurityEnabled",
        "sessionTimeoutMinutes",
    ]

    # ------------------------------------------------------------------ #
    # PUT BulkPro App payload factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_update_app_payload(existing_entry: dict) -> dict:
        """
        Return a valid PUT payload for /api/settings/bulkpro/App/{id}.
        Uses values captured from the GET response so no data is changed.
        All fields from the UpdateBulkProAppRequest schema are included.

        Args:
            existing_entry: A single item dict from the GET /bulkpro/App response.
        """
        return {
            "appId":                  existing_entry.get("appId"),
            "appName":                existing_entry.get("appName"),
            "licenseKey":             existing_entry.get("licenseKey", ""),
            "appUrl":                 existing_entry.get("appUrl", ""),
            "appDisplayName":         existing_entry.get("appDisplayName", ""),
            "appOrder":               str(existing_entry.get("appOrder", "1")),
            "appVersion":             existing_entry.get("appVersion", ""),
            "status":                 existing_entry.get("status", "Active"),
            "isActive":               existing_entry.get("isActive", True),
            "userSecurityEnabled":    existing_entry.get("userSecurityEnabled", False),
            "wsSecurityEnabled":      existing_entry.get("wsSecurityEnabled", False),
            "sessionTimeoutMinutes":  existing_entry.get("sessionTimeoutMinutes", 30),
        }

    @staticmethod
    def get_update_app_payload_with_changed_display_name(
        existing_entry: dict,
        new_display_name: str,
    ) -> dict:
        """
        Return a PUT payload that changes only the appDisplayName.
        Used to verify the update actually persists.
        """
        payload = BulkProTestData.get_valid_update_app_payload(existing_entry)
        payload["appDisplayName"] = new_display_name
        return payload

    @staticmethod
    def get_update_app_payload_missing_app_id(existing_entry: dict) -> dict:
        """Return PUT payload with appId removed — expects 400/422."""
        payload = BulkProTestData.get_valid_update_app_payload(existing_entry)
        payload.pop("appId", None)
        return payload
