"""
Test data for Workstation APIs.

Includes data for:
- POST /api/workstations (Create Workstation)
- PUT /api/workstations/{id} (Update Workstation)
- GET /api/workstations/{id} (Get Workstation by ID)
- PATCH /api/workstations/{id} (Patch Workstation)
- DELETE /api/workstations/{id} (Delete Workstation)
- GET /api/workstations/by-code/{workstationCode} (Get by Code)
- GET /api/workstations (Get List with filters)
"""

from uuid import uuid4
from datetime import datetime
from test_data.common.api_status_codes import APIStatusCodes


class WorkstationTestData(APIStatusCodes):
    """Test data for Workstation APIs."""

    # Endpoints
    ENDPOINT_POST_WORKSTATION = "/api/workstations"
    ENDPOINT_PUT_WORKSTATION = "/api/workstations/{id}"
    ENDPOINT_GET_WORKSTATION_BY_ID = "/api/workstations/{id}"
    ENDPOINT_PATCH_WORKSTATION = "/api/workstations/{id}"
    ENDPOINT_DELETE_WORKSTATION = "/api/workstations/{id}"
    ENDPOINT_GET_WORKSTATION_BY_CODE = "/api/workstations/by-code/{code}"
    ENDPOINT_GET_WORKSTATIONS_LIST = "/api/workstations"

    # Status codes
    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_CONFLICT = 409
    STATUS_UNPROCESSABLE_ENTITY = 422
    STATUS_INTERNAL_SERVER_ERROR = 500

    # Success messages
    POST_SUCCESS_MESSAGE = "Workstation created."
    PUT_SUCCESS_MESSAGE = "Workstation updated."
    PATCH_SUCCESS_MESSAGE = "Workstation updated."
    DELETE_SUCCESS_MESSAGE = "Workstation deleted successfully."

    # Error codes
    ERROR_CODE_CONFLICT = "WORKSTATION_CODE_CONFLICT"
    ERROR_CODE_NOT_FOUND = "WORKSTATION_NOT_FOUND"
    ERROR_CODE_VALIDATION_ERROR = "VALIDATION_ERROR"

    # Expected response fields
    EXPECTED_TOP_LEVEL_FIELDS = ("success", "data", "message", "errorCode")
    EXPECTED_WORKSTATION_DATA_FIELDS = (
        "id",
        "tenantId",
        "workstationCode",
        "workstationName",
        "bpLabelPrinterId",
        "bpLabelPrinterName",
        "defaultAppId",
        "isLogixProWS",
        "isBulkProWS",
        "isActive",
        "createdAt",
        "createdBy",
        "modifiedAt",
        "modifiedBy",
    )

    EXPECTED_LIST_RESPONSE_FIELDS = (
        "success",
        "data",
        "message",
        "errorCode",
    )

    EXPECTED_LIST_DATA_FIELDS = (
        "items",
        "totalCount",
        "pageNumber",
        "pageSize",
        "totalPages",
    )

    EXPECTED_LIST_ITEM_FIELDS = EXPECTED_WORKSTATION_DATA_FIELDS

    # NULL/Invalid values
    NULL_GUID = "00000000-0000-0000-0000-000000000001"
    INVALID_ID_PLAINTEXT = "not-a-valid-guid"
    INVALID_ID_NUMERIC = "12345"
    INVALID_ID_SQL = "' OR '1'='1"
    INVALID_CODE_SQL = "' OR '1'='1"

    @staticmethod
    def get_valid_post_payload():
        """Return valid POST payload for creating a workstation."""
        unique_id = str(uuid4())[:8]
        return {
            "workstationCode": f"PLN_AUTO_WS_{unique_id}",
            "workstationName": f"Automation Workstation {unique_id}",
            "defaultAppId": None,
            "isLogixProWS": True,
            "isBulkProWS": True,
        }

    @staticmethod
    def get_valid_post_payload_with_app_id():
        """Return valid POST payload with app ID."""
        unique_id = str(uuid4())[:8]
        return {
            "workstationCode": f"PLN_AUTO_WS_{unique_id}",
            "workstationName": f"Automation Workstation {unique_id}",
            "defaultAppId": 1,
            "isLogixProWS": True,
            "isBulkProWS": False,
        }

    @staticmethod
    def get_valid_put_payload():
        """Return valid PUT payload for updating a workstation."""
        unique_id = str(uuid4())[:8]
        return {
            "workstationCode": f"PLN_AUTO_WS_UPD_{unique_id}",
            "workstationName": f"Updated Workstation {unique_id}",
            "defaultAppId": 1,
            "isLogixProWS": True,
            "isBulkProWS": True,
            "appId": 1,
            "isAssigned": True,
        }

    @staticmethod
    def get_valid_patch_payload():
        """Return valid PATCH payload for partial update."""
        unique_id = str(uuid4())[:8]
        return {
            "workstationName": f"Patched Workstation {unique_id}",
            "defaultAppId": 2,
            "isLogixProWS": False,
            "isBulkProWS": False,
        }

    @staticmethod
    def get_put_payload_missing_required_fields():
        """Return PUT payload with missing required fields."""
        return {
            "workstationCode": f"WS_AUTO_{str(uuid4())[:8]}",
            # Missing workstationName
        }

    @staticmethod
    def get_empty_payload():
        """Return empty payload."""
        return {}

    @staticmethod
    def get_post_payload_with_duplicate_code(code):
        """Return POST payload with duplicate workstation code."""
        return {
            "workstationCode": code,
            "workstationName": f"Duplicate Workstation {str(uuid4())[:8]}",
            "defaultAppId": None,
            "isLogixProWS": True,
            "isBulkProWS": True,
        }

    @staticmethod
    def get_post_endpoint():
        """Return POST endpoint."""
        return WorkstationTestData.ENDPOINT_POST_WORKSTATION

    @staticmethod
    def get_put_endpoint(workstation_id):
        """Return PUT endpoint with ID."""
        return WorkstationTestData.ENDPOINT_PUT_WORKSTATION.format(id=workstation_id)

    @staticmethod
    def get_get_endpoint(workstation_id):
        """Return GET endpoint with ID."""
        return WorkstationTestData.ENDPOINT_GET_WORKSTATION_BY_ID.format(id=workstation_id)

    @staticmethod
    def get_patch_endpoint(workstation_id):
        """Return PATCH endpoint with ID."""
        return WorkstationTestData.ENDPOINT_PATCH_WORKSTATION.format(id=workstation_id)

    @staticmethod
    def get_delete_endpoint(workstation_id):
        """Return DELETE endpoint with ID."""
        return WorkstationTestData.ENDPOINT_DELETE_WORKSTATION.format(id=workstation_id)

    @staticmethod
    def get_by_code_endpoint(workstation_code):
        """Return GET by code endpoint."""
        return WorkstationTestData.ENDPOINT_GET_WORKSTATION_BY_CODE.format(code=workstation_code)

    @staticmethod
    def get_list_endpoint_with_filters(
        is_active=None,
        is_logix_pro_ws=None,
        is_bulk_pro_ws=None,
        is_assigned=None,
        page=1,
        page_size=500,
    ):
        """Return GET list endpoint with query parameters."""
        params = []
        if is_active is not None:
            params.append(f"isActive={str(is_active).lower()}")
        if is_logix_pro_ws is not None:
            params.append(f"isLogixProWS={str(is_logix_pro_ws).lower()}")
        if is_bulk_pro_ws is not None:
            params.append(f"isBulkProWS={str(is_bulk_pro_ws).lower()}")
        if is_assigned is not None:
            params.append(f"isAssigned={str(is_assigned).lower()}")
        params.append(f"page={page}")
        params.append(f"pageSize={page_size}")

        query_string = "&".join(params)
        return f"{WorkstationTestData.ENDPOINT_GET_WORKSTATIONS_LIST}?{query_string}"

    @staticmethod
    def get_list_endpoint_default():
        """Return GET list endpoint with default parameters."""
        return f"{WorkstationTestData.ENDPOINT_GET_WORKSTATIONS_LIST}?page=1&pageSize=500"

    @staticmethod
    def build_restore_payload(workstation_data):
        """Build payload to restore original workstation data."""
        return {
            "workstationCode": workstation_data.get("workstationCode"),
            "workstationName": workstation_data.get("workstationName"),
            "defaultAppId": workstation_data.get("defaultAppId"),
            "isLogixProWS": workstation_data.get("isLogixProWS"),
            "isBulkProWS": workstation_data.get("isBulkProWS"),
            "appId": workstation_data.get("defaultAppId"),
            "isAssigned": workstation_data.get("defaultAppId") is not None,
        }
