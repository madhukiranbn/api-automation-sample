"""
Test data for Workstation APIs.

POST   /api/workstations
GET    /api/workstations?page=&pageSize=&isActive=&isLogixProWS=&isBulkProWS=
PUT    /api/workstations/{id}
DELETE /api/workstations/{id}

Notes:
  - workstationCode must be unique per tenant — generated at runtime using uuid4.
  - bpLabelPrinterId is a valid printer GUID from the QA environment.
  - PUT and DELETE require the workstation id returned by POST (data.id).
"""

from datetime import datetime
from uuid import uuid4


class WorkstationTestData:
    """Workstation API test data."""

    # ------------------------------------------------------------------ #
    # Endpoints
    # ------------------------------------------------------------------ #

    ENDPOINT_WORKSTATIONS = "/api/workstations"

    @staticmethod
    def get_workstation_endpoint(workstation_id: str) -> str:
        """Return the PUT/DELETE endpoint for a specific workstation."""
        return f"/api/workstations/{workstation_id}"

    # ------------------------------------------------------------------ #
    # Status codes
    # ------------------------------------------------------------------ #

    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_CONFLICT = 409
    STATUS_UNPROCESSABLE_ENTITY = 422
    STATUS_UNSUPPORTED_MEDIA_TYPE = 415
    STATUS_INTERNAL_SERVER_ERROR = 500

    # ------------------------------------------------------------------ #
    # Known valid reference data (QA environment)
    # ------------------------------------------------------------------ #

    # Valid bpLabelPrinterId from QA environment
    VALID_BP_LABEL_PRINTER_ID = "fc98fac0-dc48-439a-af13-159427aaf595"

    # ------------------------------------------------------------------ #
    # Expected response fields
    # ------------------------------------------------------------------ #

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    EXPECTED_WORKSTATION_DATA_FIELDS = [
        "id",
        "tenantId",
        "workstationCode",
        "workstationName",
        "zoneReference",
        "bpLabelPrinterId",
        "bpLabelPrinterName",
        "bpDefaultAppId",
        "isLogixProWS",
        "isBulkProWS",
        "isActive",
        "createdAt",
        "createdBy",
        "modifiedAt",
        "modifiedBy",
    ]

    EXPECTED_GET_LIST_DATA_FIELDS = [
        "items",
        "totalCount",
        "pageNumber",
        "pageSize",
        "totalPages",
    ]

    # ------------------------------------------------------------------ #
    # Expected messages
    # ------------------------------------------------------------------ #

    POST_SUCCESS_MESSAGE = "Workstation created."
    PUT_SUCCESS_MESSAGE = "Workstation updated."
    DELETE_SUCCESS_MESSAGE = "Workstation deleted successfully."
    CONFLICT_ERROR_CODE = "WORKSTATION_CODE_CONFLICT"
    NOT_FOUND_ERROR_CODE = "WORKSTATION_NOT_FOUND"

    # ------------------------------------------------------------------ #
    # Dynamic data generators
    # ------------------------------------------------------------------ #

    @staticmethod
    def generate_unique_workstation_code() -> str:
        """
        Generate a unique workstation code using uuid4.
        workstationCode must be unique per tenant — reusing the same code
        returns WORKSTATION_CODE_CONFLICT (409).
        """
        return str(uuid4())

    # ------------------------------------------------------------------ #
    # POST payload factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_create_payload() -> dict:
        """
        Return a valid payload for POST /api/workstations.
        workstationCode is generated uniquely per call.
        bpLabelPrinterId is a known valid printer GUID from the QA environment.
        """
        return {
            "workstationCode": WorkstationTestData.generate_unique_workstation_code(),
            "workstationName": "AUTO_WS_Test",
            "zoneReference": "zone_auto_001",
            "bpLabelPrinterId": WorkstationTestData.VALID_BP_LABEL_PRINTER_ID,
            "bpDefaultAppId": 1,
            "isLogixProWS": True,
            "isBulkProWS": True,
        }

    @staticmethod
    def get_payload_missing_workstation_code() -> dict:
        """Return payload with workstationCode removed."""
        payload = WorkstationTestData.get_valid_create_payload()
        payload.pop("workstationCode", None)
        return payload

    @staticmethod
    def get_payload_with_blank_workstation_code() -> dict:
        """Return payload with workstationCode set to empty string."""
        payload = WorkstationTestData.get_valid_create_payload()
        payload["workstationCode"] = ""
        return payload

    @staticmethod
    def get_payload_missing_workstation_name() -> dict:
        """Return payload with workstationName removed."""
        payload = WorkstationTestData.get_valid_create_payload()
        payload.pop("workstationName", None)
        return payload

    @staticmethod
    def get_payload_with_blank_workstation_name() -> dict:
        """Return payload with workstationName set to empty string."""
        payload = WorkstationTestData.get_valid_create_payload()
        payload["workstationName"] = ""
        return payload

    # ------------------------------------------------------------------ #
    # PUT payload factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_update_payload(workstation_code: str) -> dict:
        """
        Return a valid payload for PUT /api/workstations/{id}.
        workstationCode must match the existing code (cannot change it to a new one
        that conflicts with another workstation).
        """
        return {
            "workstationCode": workstation_code,
            "workstationName": "AUTO_WS_Updated",
            "zoneReference": "zone_auto_updated",
            "bpLabelPrinterId": WorkstationTestData.VALID_BP_LABEL_PRINTER_ID,
            "bpDefaultAppId": 1,
            "isLogixProWS": True,
            "isBulkProWS": True,
        }

    # ------------------------------------------------------------------ #
    # GET query param factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_default_list_params() -> dict:
        """Return default query params for GET /api/workstations."""
        return {
            "page": 1,
            "pageSize": 50,
        }

    @staticmethod
    def get_filtered_list_params(
        is_active: bool = True,
        is_logix_pro: bool = True,
        is_bulk_pro: bool = True,
    ) -> dict:
        """Return filtered query params for GET /api/workstations."""
        return {
            "isActive": str(is_active).lower(),
            "isLogixProWS": str(is_logix_pro).lower(),
            "isBulkProWS": str(is_bulk_pro).lower(),
            "page": 1,
            "pageSize": 50,
        }
