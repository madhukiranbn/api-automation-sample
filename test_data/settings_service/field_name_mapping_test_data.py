"""
Test data for Field Name Mapping APIs.

Endpoints:
    GET /api/settings/system/field-name-mapping
    PUT /api/settings/system/field-name-mapping
    PUT /api/settings/system/field-name-mapping/reset-to-default

Also covers:
    GET /api/settings/system/order-sort-options
    GET /api/settings/workstations/printers

Base URL: config.base_url_settings_qa
Auth: Bearer token via AuthService(config.base_url_frontend_qa)

Backend evidence:
    - FieldNameMappingResponse: 24 string fields (12 order/item + 12 location/workflow)
    - All fields have global defaults; tenant overrides are returned when present.
    - PUT accepts UpdateFieldNameMappingRequest: all 24 fields optional, StringLength(100).
    - Null/empty fields fall back to GlobalDefaultValue (reset semantics).
    - PUT returns ApiResponse<bool> { success, data=true, message, errorCode }
    - GET reset returns ApiResponse<FieldNameMappingResponse>
    - GetOrderSortOptions returns ApiResponse<IReadOnlyList<string>>
    - GetWorkstationPrinters returns ApiResponse<WorkstationPrinterResponse>
      { PrintReportLocation, PrintLabelLocation }
"""

from test_data.common.api_status_codes import APIStatusCodes


class FieldNameMappingTestData(APIStatusCodes):
    """Test data for Field Name Mapping, Order Sort Options, and Workstation Printers APIs."""

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------

    ENDPOINT_FIELD_NAME_MAPPING: str = (
        "/api/settings/system/field-name-mapping"
    )

    ENDPOINT_FIELD_NAME_MAPPING_RESET: str = (
        "/api/settings/system/field-name-mapping/reset-to-default"
    )

    ENDPOINT_ORDER_SORT_OPTIONS: str = (
        "/api/settings/system/order-sort-options"
    )

    ENDPOINT_WORKSTATION_PRINTERS: str = (
        "/api/settings/workstations/printers"
    )

    # ------------------------------------------------------------------
    # HTTP status codes
    # ------------------------------------------------------------------

    STATUS_OK: int = 200
    STATUS_BAD_REQUEST: int = 400
    STATUS_UNAUTHORIZED: int = 401
    STATUS_FORBIDDEN: int = 403
    STATUS_UNPROCESSABLE_ENTITY: int = 422

    # ------------------------------------------------------------------
    # Common response envelope fields
    # ------------------------------------------------------------------

    EXPECTED_TOP_LEVEL_FIELDS: tuple = (
        "success",
        "data",
        "message",
        "errorCode",
    )

    # ------------------------------------------------------------------
    # FieldNameMappingResponse — all 24 fields
    # ------------------------------------------------------------------

    EXPECTED_FIELD_NAME_MAPPING_FIELDS: tuple = (
        # Order / item fields (12)
        "itemNumber",
        "unitOfMeasure",
        "userField1",
        "userField2",
        "userField3",
        "userField4",
        "userField5",
        "userField6",
        "userField7",
        "userField8",
        "userField9",
        "userField10",
        # Location / workflow fields (12)
        "bin",
        "shelf",
        "row",
        "carousel",
        "routeId",
        "statusDate",
        "consolidationStatus",
        "routeIdStatus",
        "consolidationProgress",
        "routeIdStatusCountCard",
        "consolidationStatusCard",
        "conHeaderList",
    )

    # ------------------------------------------------------------------
    # Global default values (from FieldNameMappingResponse C# class)
    # ------------------------------------------------------------------

    GLOBAL_DEFAULTS: dict = {
        "itemNumber": "Item Number",
        "unitOfMeasure": "Unit of Measure",
        "userField1": "User Field1",
        "userField2": "User Field2",
        "userField3": "User Field3",
        "userField4": "User Field4",
        "userField5": "User Field5",
        "userField6": "User Field6",
        "userField7": "User Field7",
        "userField8": "User Field8",
        "userField9": "User Field9",
        "userField10": "User Field10",
        "bin": "Bin",
        "shelf": "Shelf",
        "row": "Row",
        "carousel": "Carousel",
        "routeId": "Route Id",
        "statusDate": "Status Date",
        "consolidationStatus": "Consolidation Status",
        "routeIdStatus": "Route Id Status",
        "consolidationProgress": "Consolidation Progress",
        "routeIdStatusCountCard": "Route Id Status Count Card",
        "consolidationStatusCard": "Consolidation Status Card",
        "conHeaderList": "Con. Header List",
    }

    # ------------------------------------------------------------------
    # WorkstationPrinterResponse fields
    # ------------------------------------------------------------------

    EXPECTED_WORKSTATION_PRINTER_FIELDS: tuple = (
        "printReportLocation",
        "printLabelLocation",
    )

    # ------------------------------------------------------------------
    # PUT payload helpers
    # ------------------------------------------------------------------

    @staticmethod
    def get_valid_put_payload() -> dict:
        """Return a minimal valid PUT payload (only 2 fields changed).

        Using a minimal change to avoid side-effects on other tenants.
        Tests that need a full restore should call get_restore_payload().
        """
        return {
            "itemNumber": "AUTO_Item_Number",
            "bin": "AUTO_Bin",
        }

    @staticmethod
    def get_put_payload_exceeding_max_length() -> dict:
        """Return a PUT payload where one field exceeds 100 characters.

        Backend validates StringLength(100) and returns 400 VALIDATION_ERROR.
        """
        return {
            "itemNumber": "A" * 101,
        }

    @staticmethod
    def get_put_payload_with_null_field() -> dict:
        """Return a PUT payload with an explicit null field.

        Backend contract: null falls back to GlobalDefaultValue.
        The upsert still occurs but the stored value is the global default.
        """
        return {
            "itemNumber": None,
            "bin": "AUTO_Bin_NullFallback",
        }

    @staticmethod
    def get_put_payload_empty_body() -> dict:
        """Return an empty PUT payload (no fields set).

        Backend HasAnyValue() returns false → 400 EMPTY_REQUEST.
        Note: This is different from a null body.
        """
        return {}

    @staticmethod
    def get_restore_payload(original_data: dict) -> dict:
        """Build a restore payload from GET response data.

        Uses the camelCase field names returned by GET.
        Maps them to the PascalCase request DTO fields.
        """
        return {
            "itemNumber": original_data.get("itemNumber"),
            "unitOfMeasure": original_data.get("unitOfMeasure"),
            "userField1": original_data.get("userField1"),
            "userField2": original_data.get("userField2"),
            "userField3": original_data.get("userField3"),
            "userField4": original_data.get("userField4"),
            "userField5": original_data.get("userField5"),
            "userField6": original_data.get("userField6"),
            "userField7": original_data.get("userField7"),
            "userField8": original_data.get("userField8"),
            "userField9": original_data.get("userField9"),
            "userField10": original_data.get("userField10"),
            "bin": original_data.get("bin"),
            "shelf": original_data.get("shelf"),
            "row": original_data.get("row"),
            "carousel": original_data.get("carousel"),
            "routeId": original_data.get("routeId"),
            "statusDate": original_data.get("statusDate"),
            "consolidationStatus": original_data.get("consolidationStatus"),
            "routeIdStatus": original_data.get("routeIdStatus"),
            "consolidationProgress": original_data.get("consolidationProgress"),
            "routeIdStatusCountCard": original_data.get("routeIdStatusCountCard"),
            "consolidationStatusCard": original_data.get("consolidationStatusCard"),
            "conHeaderList": original_data.get("conHeaderList"),
        }
