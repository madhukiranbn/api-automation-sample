"""
Test data for Workstation Preferences APIs.

Endpoints:
    GET /api/settings/workstations/setup
    GET /api/settings/workstations/printers
    PUT /api/settings/workstations
    PUT /api/settings/workstations/tote-management
    PUT /api/settings/workstations/location-assignment
"""

from copy import deepcopy


class WorkstationPreferencesTestData:
    """Test data for Workstation Preferences APIs."""

    # ------------------------------------------------------------------ #
    # Endpoints
    # ------------------------------------------------------------------ #

    ENDPOINT_WORKSTATION_SETUP = (
        "/api/settings/workstations/setup"
    )

    ENDPOINT_WORKSTATION_PRINTERS = (
        "/api/settings/workstations/printers"
    )

    ENDPOINT_WORKSTATION_PREFERENCES = (
        "/api/settings/workstations"
    )

    ENDPOINT_TOTE_MANAGEMENT = (
        "/api/settings/workstations/tote-management"
    )

    ENDPOINT_LOCATION_ASSIGNMENT = (
        "/api/settings/workstations/location-assignment"
    )

    # Compatibility aliases for existing tests.
    ENDPOINT_WORKSTATIONS = ENDPOINT_WORKSTATION_PREFERENCES
    ENDPOINT_SETTINGS_WORKSTATIONS = (
        ENDPOINT_WORKSTATION_PREFERENCES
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
    # Common response fields
    # ------------------------------------------------------------------ #

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    EXPECTED_WORKSTATION_LIST_ITEM_FIELDS = [
        "id",
        "tenantId",
        "workstationCode",
        "workstationName",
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

    # ------------------------------------------------------------------ #
    # Workstation Preferences payload
    # PUT /api/settings/workstations
    # ------------------------------------------------------------------ #

    VALID_WORKSTATION_PREFERENCES_PAYLOAD = {
        "printReportLocation": "Packing_Desk_4_Laser",
        "printLabelLocation": "ZEBRA-SHIP-01",
        "scanVerifyPicks": True,
        "scanVerifyPutAways": True,
        "scanVerifyCounts": True,
        "locationControl": True,
        "podNumberConnectedTo": 0,
        "storageContainerControl": True,
        "cartonFlowZoneConnectedTo": "ZONE_B",
        "addInventoryMapLocation": True,
    }

    # Compatibility alias used by older tests.
    VALID_WORKSTATION_PAYLOAD = (
        VALID_WORKSTATION_PREFERENCES_PAYLOAD
    )

    INVALID_WORKSTATION_PREFERENCES_PAYLOAD = {
        "scanVerifyPicks": None,
    }

    # ------------------------------------------------------------------ #
    # Tote Management payload
    # PUT /api/settings/workstations/tote-management
    # ------------------------------------------------------------------ #

    VALID_TOTE_MANAGEMENT_PAYLOAD = {
        "pickToTotes": True,
        "putAwayFromTotes": True,
        "autoPrintToteLabels": True,
        "batchCarouselPutAway": True,
        "batchHotPutAway": "BY_OUTBOUND_ZONE",
        "carouselPickToteManifest": True,
        "offCarouselPickToteManifest": True,
        "autoPrintOffCarouselPickToteManifest": True,
    }

    INVALID_TOTE_MANAGEMENT_PAYLOAD = {
        "pickToTotes": None,
    }

    # ------------------------------------------------------------------ #
    # Location Assignment payload
    # PUT /api/settings/workstations/location-assignment
    # ------------------------------------------------------------------ #

    VALID_LOCATION_ASSIGNMENT_PAYLOAD = {
        "locationAssignSingleOrderSelection": True,
        "printReprocessReportAfterAllocation": True,
        "printPickLabelForEachPick": True,
        "printPickLabelBatch": True,
        "pickLocationsAssignedBy": "SYSTEM",
        "displayBulkCountsQuantity": "FALSE",
        "autoCompleteBackOrder": True,
        "createSapLocationChangeTransactions": True,
    }

    INVALID_LOCATION_ASSIGNMENT_PAYLOAD = {
        "locationAssignSingleOrderSelection": None,
        "pickLocationsAssignedBy": "",
    }

    # ------------------------------------------------------------------ #
    # Workstation Preferences helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_workstation_preferences_payload() -> dict:
        """Return a fresh valid Workstation Preferences payload."""
        return deepcopy(
            WorkstationPreferencesTestData
            .VALID_WORKSTATION_PREFERENCES_PAYLOAD
        )

    @staticmethod
    def get_invalid_workstation_preferences_payload() -> dict:
        """Return a fresh invalid Workstation Preferences payload."""
        return deepcopy(
            WorkstationPreferencesTestData
            .INVALID_WORKSTATION_PREFERENCES_PAYLOAD
        )

    # ------------------------------------------------------------------ #
    # Tote Management helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_tote_management_payload() -> dict:
        """Return a fresh valid Tote Management payload."""
        return deepcopy(
            WorkstationPreferencesTestData
            .VALID_TOTE_MANAGEMENT_PAYLOAD
        )

    @staticmethod
    def get_invalid_tote_management_payload() -> dict:
        """Return a fresh invalid Tote Management payload."""
        return deepcopy(
            WorkstationPreferencesTestData
            .INVALID_TOTE_MANAGEMENT_PAYLOAD
        )

    # ------------------------------------------------------------------ #
    # Location Assignment helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_location_assignment_payload() -> dict:
        """Return a fresh valid Location Assignment payload."""
        return deepcopy(
            WorkstationPreferencesTestData
            .VALID_LOCATION_ASSIGNMENT_PAYLOAD
        )

    @staticmethod
    def get_invalid_location_assignment_payload() -> dict:
        """Return a fresh invalid Location Assignment payload."""
        return deepcopy(
            WorkstationPreferencesTestData
            .INVALID_LOCATION_ASSIGNMENT_PAYLOAD
        )