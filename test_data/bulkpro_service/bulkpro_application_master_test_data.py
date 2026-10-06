"""
Test data for GET Application Master API.

GET /api/settings/applications
"""


class ApplicationMasterTestData:
    """Application Master API test data."""

    ENDPOINT_APPLICATIONS = "/api/settings/applications"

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

    EXPECTED_APPLICATION_FIELDS = [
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

    EXPECTED_APPLICATION_TYPES = {
        "id": int,
        "appName": str,
        "appDisplayName": str,
        "appUrl": (str, type(None)),  # CONTRACT_CLARIFICATION: nullable field
        "licenseKey": (str, type(None)),  # CONTRACT_CLARIFICATION: nullable — some apps have no license key (e.g. BulkTransactions, Transaction)
        "isActive": bool,
        "userSecurityEnabled": bool,
        "wsSecurityEnabled": bool,
        "isLogixProApp": bool,
        "isBulkProApp": bool,
        "appOrder": int,
        "appVersion": str,
        "status": str,
        "sessionTimeoutMinutes": int,
        "createdDate": str,
        "createdBy": str,
        "modifiedDate": (str, type(None)),
        "modifiedBy": (str, type(None)),
    }

    BULKPRO_QUERY_PARAMS = {
        "isLogixProApp": "false",
        "isBulkProApp": "true",
    }

    LOGIXPRO_QUERY_PARAMS = {
        "isLogixProApp": "true",
        "isBulkProApp": "false",
    }

    BOTH_TRUE_QUERY_PARAMS = {
        "isLogixProApp": "true",
        "isBulkProApp": "true",
    }

    BOTH_FALSE_QUERY_PARAMS = {
        "isLogixProApp": "false",
        "isBulkProApp": "false",
    }

    INVALID_QUERY_PARAMS = {
        "isLogixProApp": "invalid",
        "isBulkProApp": "invalid",
    }

    EXPECTED_BULKPRO_APPLICATIONS = [
        "BulkPro",
        "Transaction",
        "AD App",
        "Consolidation",
        "Config",
        "DeviceConfig",
    ]

    ERROR_CODE_NO_RECORDS = "NO_RECORDS_FOUND"