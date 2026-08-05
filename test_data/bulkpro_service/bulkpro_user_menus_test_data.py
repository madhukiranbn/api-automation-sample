"""
Test data for BulkPro Config Menus API.
"""


class BulkProMenusTestData:
    """Test data for BulkPro Config Menus API."""

    ENDPOINT_BULKPRO_MENUS = (
        "/api/settings/bulkpro/config/menus"
    )

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404

    EXPECTED_UNAUTHORIZED_STATUS_CODES = [
        STATUS_UNAUTHORIZED,
        STATUS_FORBIDDEN,
    ]

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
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

    EXPECTED_MENU_ITEM_TYPES = {
        "id": str,
        "appID": int,
        "appName": str,
        "menuName": str,
        "menuDisplayName": str,
        "menuUrl": str,
        "parentMenuName": (str, type(None)),
        "status": str,
        "displayOrder": int,
        "userSecurity": bool,
    }

    UNEXPECTED_QUERY_PARAMS = {
        "unknownParam": "someValue",
    }