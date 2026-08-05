"""
Test data for Workstation CRUD APIs.

Endpoints:
    GET    /api/workstations
    POST   /api/workstations
    GET    /api/workstations/{id}
    PUT    /api/workstations/{id}
    PATCH  /api/workstations/{id}
    DELETE /api/workstations/{id}

    GET /api/workstations/by-code/{workstationCode}
    GET /api/workstations/by-code/{workstationCode}/logixpro-context

Notes:
    - workstationCode must be unique per tenant.
    - workstationCode is generated at runtime using uuid4.
    - bpLabelPrinterId must contain a valid QA printer ID.
    - Update and delete tests should use a workstation created by automation.
"""

from uuid import uuid4


class WorkstationTestData:
    """Test data for Workstation CRUD APIs."""

    # ------------------------------------------------------------------ #
    # Endpoints
    # ------------------------------------------------------------------ #

    ENDPOINT_WORKSTATIONS = "/api/workstations"

    @staticmethod
    def get_workstation_endpoint(
        workstation_id: str,
    ) -> str:
        """Return the endpoint for a specific workstation ID."""
        return (
            f"{WorkstationTestData.ENDPOINT_WORKSTATIONS}/"
            f"{workstation_id}"
        )

    @staticmethod
    def get_workstation_by_code_endpoint(
        workstation_code: str,
    ) -> str:
        """Return GET /api/workstations/by-code/{workstationCode}."""
        return (
            f"{WorkstationTestData.ENDPOINT_WORKSTATIONS}/"
            f"by-code/{workstation_code}"
        )

    @staticmethod
    def get_logixpro_context_endpoint(
        workstation_code: str,
    ) -> str:
        """
        Return the LogixPro context endpoint for a workstation code.
        """
        return (
            f"{WorkstationTestData.ENDPOINT_WORKSTATIONS}/"
            f"by-code/{workstation_code}/logixpro-context"
        )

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
    STATUS_UNSUPPORTED_MEDIA_TYPE = 415
    STATUS_UNPROCESSABLE_ENTITY = 422
    STATUS_INTERNAL_SERVER_ERROR = 500

    # ------------------------------------------------------------------ #
    # Common constants
    # ------------------------------------------------------------------ #

    NULL_GUID = "00000000-0000-0000-0000-000000000000"
    INVALID_GUID = "not-a-valid-guid"

    # Known valid printer ID from the QA environment.
    VALID_BP_LABEL_PRINTER_ID = (
        "fc98fac0-dc48-439a-af13-159427aaf595"
    )

    # ------------------------------------------------------------------ #
    # Expected response fields
    # ------------------------------------------------------------------ #

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    EXPECTED_WORKSTATION_POST_DATA_FIELDS = [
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
    ] 

    EXPECTED_WORKSTATION_UPDATE_DATA_FIELDS = [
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
    ]

    EXPECTED_WORKSTATION_LIST_ITEM_FIELDS = [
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
    ]

    EXPECTED_WORKSTATION_DETAIL_FIELDS = [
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
    # Expected messages and error codes
    # ------------------------------------------------------------------ #

    POST_SUCCESS_MESSAGE = "Workstation created."
    PUT_SUCCESS_MESSAGE = "Workstation updated."
    DELETE_SUCCESS_MESSAGE = (
        "Workstation deleted successfully."
    )

    CONFLICT_ERROR_CODE = "WORKSTATION_CODE_CONFLICT"
    NOT_FOUND_ERROR_CODE = "WORKSTATION_NOT_FOUND"

    # ------------------------------------------------------------------ #
    # Dynamic generators
    # ------------------------------------------------------------------ #

    @staticmethod
    def generate_unique_workstation_code() -> str:
        """Generate a unique workstation code."""
        return str(uuid4())

    # ------------------------------------------------------------------ #
    # POST payloads
    # ------------------------------------------------------------------ #


    @staticmethod
    def get_valid_create_payload(
        bp_label_printer_id: str | None = None,
    ) -> dict:
        """Return a valid workstation creation payload."""
        return {
            "workstationCode": (
                WorkstationTestData.generate_unique_workstation_code()
            ),
            "workstationName": "AUTO_WS_Test",
            "zoneReference": "zone_auto_001",
            "bpLabelPrinterId": bp_label_printer_id,
            "bpDefaultAppId": 1,
            "isLogixProWS": True,
            "isBulkProWS": True,
        }

    @staticmethod
    def get_valid_create_payload(
        bp_label_printer_id: str | None = None,
    ) -> dict:
        """
        Return a valid workstation creation payload.

        Args:
            bp_label_printer_id:
                Valid printer ID fetched at runtime. When not supplied,
                bpLabelPrinterId is sent as None.
        """
        return {
            "workstationCode": (
                WorkstationTestData.generate_unique_workstation_code()
            ),
            "workstationName": "AUTO_WS_Test",
            "zoneReference": "zone_auto_001",
            "bpLabelPrinterId": bp_label_printer_id,
            "bpDefaultAppId": 1,
            "isLogixProWS": True,
            "isBulkProWS": True,
        }

    @staticmethod
    def get_payload_missing_workstation_code() -> dict:
        """Return a payload without workstationCode."""
        payload = WorkstationTestData.get_valid_create_payload()
        payload.pop("workstationCode", None)
        return payload

    @staticmethod
    def get_payload_with_blank_workstation_code() -> dict:
        """Return a payload with a blank workstationCode."""
        payload = WorkstationTestData.get_valid_create_payload()
        payload["workstationCode"] = ""
        return payload

    @staticmethod
    def get_payload_missing_workstation_name() -> dict:
        """Return a payload without workstationName."""
        payload = WorkstationTestData.get_valid_create_payload()
        payload.pop("workstationName", None)
        return payload

    @staticmethod
    def get_payload_with_blank_workstation_name() -> dict:
        """Return a payload with a blank workstationName."""
        payload = WorkstationTestData.get_valid_create_payload()
        payload["workstationName"] = ""
        return payload

    @staticmethod
    def get_payload_with_invalid_printer_id() -> dict:
        """Return a payload with a non-existing printer GUID."""
        payload = WorkstationTestData.get_valid_create_payload()
        payload["bpLabelPrinterId"] = str(uuid4())
        return payload

    @staticmethod
    def get_payload_with_malformed_printer_id() -> dict:
        """Return a payload with a malformed printer ID."""
        payload = WorkstationTestData.get_valid_create_payload()
        payload["bpLabelPrinterId"] = (
            WorkstationTestData.INVALID_GUID
        )
        return payload

    # ------------------------------------------------------------------ #
    # PUT/PATCH payloads
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_update_payload(
        workstation_code: str,
        bp_label_printer_id=None,
    ) -> dict:
        return {
            "workstationCode": workstation_code,
            "workstationName": "AUTO_WS_Updated",
            "zoneReference": "zone_auto_updated",
            "bpLabelPrinterId": bp_label_printer_id,
            "bpDefaultAppId": 1,
            "isLogixProWS": True,
            "isBulkProWS": True,
        }

    @staticmethod
    def get_update_payload_with_changed_name(
        workstation_code: str,
    ) -> dict:
        """Return an update payload with a unique name."""
        payload = WorkstationTestData.get_valid_update_payload(
            workstation_code,
        )

        payload["workstationName"] = (
            f"AUTO_WS_Updated_{uuid4().hex[:8]}"
        )

        return payload

    @staticmethod
    def build_restore_payload(
        original_data: dict,
    ) -> dict:
        """Build a payload for restoring original workstation data."""
        return {
            "workstationCode": original_data.get(
                "workstationCode"
            ),
            "workstationName": original_data.get(
                "workstationName"
            ),
            "zoneReference": original_data.get(
                "zoneReference"
            ),
            "bpLabelPrinterId": original_data.get(
                "bpLabelPrinterId"
            ),
            "bpDefaultAppId": original_data.get(
                "bpDefaultAppId"
            ),
            "isLogixProWS": original_data.get(
                "isLogixProWS"
            ),
            "isBulkProWS": original_data.get(
                "isBulkProWS"
            ),
        }

    # ------------------------------------------------------------------ #
    # GET query parameters
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_default_list_params() -> dict:
        """Return default query parameters for GET /api/workstations."""
        return {
            "page": 1,
            "pageSize": 500,
        }


    @staticmethod
    def get_filtered_list_params(
        is_active: bool | None = None,
        is_logix_pro: bool | None = None,
        is_bulk_pro: bool | None = None,
        app_id: int | None = None,
        is_assigned: bool | None = None,
        page: int = 1,
        page_size: int = 500,
    ) -> dict:
        """Return optional filters for GET /api/workstations."""
        params = {
            "page": page,
            "pageSize": page_size,
        }

        if is_active is not None:
            params["isActive"] = is_active

        if is_logix_pro is not None:
            params["isLogixProWS"] = is_logix_pro

        if is_bulk_pro is not None:
            params["isBulkProWS"] = is_bulk_pro

        if app_id is not None:
            params["AppId"] = app_id

        if is_assigned is not None:
            params["isAssigned"] = is_assigned

        return params