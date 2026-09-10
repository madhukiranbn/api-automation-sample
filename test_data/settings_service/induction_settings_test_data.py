"""
Test data for Induction Settings APIs.

Endpoints:
    GET /api/settings/induction
    PUT /api/settings/induction/system
    PUT /api/settings/induction/pick
    PUT /api/settings/induction/putaway
    PUT /api/settings/induction/print
    PUT /api/settings/induction/misc
    PUT /api/settings/induction/reel-tracking
    PUT /api/settings/induction/pick-tote-induction
    PUT /api/settings/induction/auto-print-putaway
"""

from test_data.common.api_status_codes import APIStatusCodes


class InductionSettingsTestData(APIStatusCodes):
    """Test data for Induction Settings APIs."""

    # ------------------------------------------------------------------ #
    # Endpoints
    # ------------------------------------------------------------------ #

    ENDPOINT_INDUCTION = "/api/settings/induction"
    ENDPOINT_INDUCTION_SYSTEM = "/api/settings/induction/system"
    ENDPOINT_INDUCTION_PICK = "/api/settings/induction/pick"
    ENDPOINT_INDUCTION_PUTAWAY = "/api/settings/induction/putaway"
    ENDPOINT_INDUCTION_PRINT = "/api/settings/induction/print"
    ENDPOINT_INDUCTION_MISC = "/api/settings/induction/misc"
    ENDPOINT_INDUCTION_REEL_TRACKING = (
        "/api/settings/induction/reel-tracking"
    )
    ENDPOINT_INDUCTION_PICK_TOTE = (
        "/api/settings/induction/pick-tote-induction"
    )
    ENDPOINT_INDUCTION_AUTO_PRINT_PUTAWAY = (
        "/api/settings/induction/auto-print-putaway"
    )

    # ------------------------------------------------------------------ #
    # Expected response structure
    # ------------------------------------------------------------------ #

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    EXPECTED_DATA_SECTIONS = [
        "systemSettings",
        "pickSettings",
        "putAwaySettings",
        "printSettings",
        "miscSettings",
        "reelTracking",
        "pickToteInductionSettings",
        "autoPrintPutAway",
    ]

    # ------------------------------------------------------------------ #
    # Section fields
    # ------------------------------------------------------------------ #

    EXPECTED_SYSTEM_SETTINGS_FIELDS = [
        "useDefaultFilter",
        "useDefaultZone",
        "defaultBatchQty",
        "defaultCells",
        "shortMethod",
        "selectIfOne",
        "validateTotes",
        "autoForwardReplenish",
        "createItemMaster",
        "sapLocationTransactions",
        "stripScan",
        "stripSide",
        "stripNumber",
    ]

    EXPECTED_PICK_SETTINGS_FIELDS = [
        "autoSelectPickOrders",
        "pickOrderSort",
        "autoPickToteIds",
        "carouselPickToteIds",
        "offCarouselPickToteIds",
        "usePickBatchManager",
        "carouselBatchIdsPicks",
        "offCarouselBatchIdsPicks",
        "useInZonePickScreen",
        "autoPrintCaseLabel",
        "excludeOrdersInReprocess",
    ]

    EXPECTED_PUTAWAY_SETTINGS_FIELDS = [
        "autoPutAwayToteIds",
        "defaultPutAwayPriority",
        "defaultPutAwayQuantity",
        "splitShortPutAway",
        "defaultPutAwayShortQuantity",
        "putAwayInductionScreen",
        "carouselBatchIdsPutAways",
        "offCarouselBatchIdsPutAways",
        "createPutAwayAdjustments",
        "defaultPutAwayScanType",
        "dontAllowOverReceipt",
        "autoAssignAllZones",
        "purchaseOrderRequired",
        "newPutAwayForSameSku",
    ]

    EXPECTED_PRINT_SETTINGS_FIELDS = [
        "autoPrintCrossDockLabel",
        "autoPrintPickLabels",
        "pickLabelsOnePerQty",
        "autoPrintPickToteLabels",
        "autoPrintPutAwayToteLabels",
        "autoPrintOffCarouselPickList",
        "autoPrintOffCarouselPutAwayList",
        "requestNumberOfPutAwayLabels",
        "autoPrintPutAwayLabel",
        "maxNumberOfPutAwayLabels",
        "printDirectlyToPrinter",
        "autoPrintPickBatchList",
    ]

    EXPECTED_MISC_SETTINGS_FIELDS = [
        "trackInductionLocation",
        "inductionLocation",
        "stageUsingBulkPro",
        "stageVelocityCode",
        "defaultSuperBatchSize",
        "confirmSuperBatch",
        "superBatchFilter",
    ]

    EXPECTED_REEL_TRACKING_FIELDS = [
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
        "orderNumberPrefix",
    ]

    EXPECTED_PICK_TOTE_INDUCTION_FIELDS = [
        "maxQuantityPerToteNonSuperBatch",
        "maxQuantityPerToteSuperBatch",
        "defaultZoneGroup",
        "displayToastMessages",
    ]

    EXPECTED_AUTO_PRINT_PUTAWAY_FIELDS = [
        "autoPrintPutAwayLabel",
        "autoPrintPutAwayLabelsFilterField",
        "autoPrintPutAwayLabelsFilterValue",
    ]

    # ------------------------------------------------------------------ #
    # Expected PUT responses
    # ------------------------------------------------------------------ #

    PUT_SUCCESS_DATA = True

    PUT_SYSTEM_SUCCESS_MESSAGE = (
        "System settings updated successfully."
    )
    PUT_PICK_SUCCESS_MESSAGE = (
        "Pick settings updated successfully."
    )
    PUT_PUTAWAY_SUCCESS_MESSAGE = (
        "Put away settings updated successfully."
    )
    PUT_PRINT_SUCCESS_MESSAGE = (
        "Print settings updated successfully."
    )
    PUT_MISC_SUCCESS_MESSAGE = (
        "Misc settings updated successfully."
    )
    PUT_REEL_TRACKING_SUCCESS_MESSAGE = (
        "Reel tracking settings updated successfully."
    )
    PUT_PICK_TOTE_SUCCESS_MESSAGE = (
        "Pick tote induction settings updated successfully."
    )
    PUT_AUTO_PRINT_PUTAWAY_SUCCESS_MESSAGE = (
        "Auto-print put-away settings updated successfully."
    )

    # ------------------------------------------------------------------ #
    # Payload factory methods
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_system_settings_payload() -> dict:
        """Return a valid System Settings PUT payload."""
        return {
            "useDefaultFilter": True,
            "useDefaultZone": True,
            "defaultBatchQty": 41,
            "defaultCells": 5,
            "shortMethod": "",
            "selectIfOne": True,
            "validateTotes": True,
            "autoForwardReplenish": True,
            "createItemMaster": True,
            "sapLocationTransactions": True,
            "stripScan": True,
            "stripSide": "Right",
            "stripNumber": 12345,
        }

    @staticmethod
    def get_valid_pick_settings_payload() -> dict:
        """Return a valid Pick Settings PUT payload."""
        return {
            "autoSelectPickOrders": True,
            "pickOrderSort": "1",
            "autoPickToteIds": True,
            "carouselPickToteIds": True,
            "offCarouselPickToteIds": True,
            "usePickBatchManager": True,
            "carouselBatchIdsPicks": True,
            "offCarouselBatchIdsPicks": True,
            "useInZonePickScreen": True,
            "autoPrintCaseLabel": True,
            "excludeOrdersInReprocess": True,
        }

    @staticmethod
    def get_valid_putaway_settings_payload() -> dict:
        """
        Return a schema-valid Put Away Settings PUT payload.

        The Swagger schema defines putAwayInductionScreen and
        defaultPutAwayScanType as nullable strings but does not provide
        allowed enum values. Therefore, None is used instead of an
        unsupported placeholder.
        """
        return {
            "autoPutAwayToteIds": True,
            "defaultPutAwayPriority": 1,
            "defaultPutAwayQuantity": 1,
            "splitShortPutAway": True,
            "defaultPutAwayShortQuantity": "1",
            "putAwayInductionScreen": None,
            "carouselBatchIdsPutAways": True,
            "offCarouselBatchIdsPutAways": True,
            "createPutAwayAdjustments": True,
            "defaultPutAwayScanType": None,
            "dontAllowOverReceipt": True,
            "autoAssignAllZones": True,
            "purchaseOrderRequired": True,
            "newPutAwayForSameSku": True,
        }

    @staticmethod
    def get_valid_print_settings_payload() -> dict:
        """Return a valid Print Settings PUT payload."""
        return {
            "autoPrintCrossDockLabel": True,
            "autoPrintPickLabels": True,
            "pickLabelsOnePerQty": True,
            "autoPrintPickToteLabels": True,
            "autoPrintPutAwayToteLabels": True,
            "autoPrintOffCarouselPickList": True,
            "autoPrintOffCarouselPutAwayList": True,
            "requestNumberOfPutAwayLabels": True,
            "autoPrintPutAwayLabel": True,
            "maxNumberOfPutAwayLabels": 1,
            "printDirectlyToPrinter": True,
            "autoPrintPickBatchList": True,
        }

    @staticmethod
    def get_valid_misc_settings_payload() -> dict:
        """Return a valid Misc Settings PUT payload."""
        return {
            "trackInductionLocation": True,
            "inductionLocation": "inductionLocation",
            "stageUsingBulkPro": True,
            "stageVelocityCode": "stageVelocityCode",
            "defaultSuperBatchSize": 1,
            "confirmSuperBatch": True,
            "superBatchFilter": "superBatchFilter",
        }

    @staticmethod
    def get_valid_reel_tracking_payload() -> dict:
        """Return a valid Reel Tracking PUT payload."""
        return {
            "userField1": "userField1",
            "userField2": "userField2",
            "userField3": "userField3",
            "userField4": "userField4",
            "userField5": "userField5",
            "userField6": "userField6",
            "userField7": "userField7",
            "userField8": "userField8",
            "userField9": "userField9",
            "userField10": "userField10",
            "orderNumberPrefix": "orderNumberPrefix",
        }

    @staticmethod
    def get_valid_pick_tote_induction_payload() -> dict:
        """Return a valid Pick Tote Induction PUT payload."""
        return {
            "maxQuantityPerToteNonSuperBatch": 1,
            "maxQuantityPerToteSuperBatch": 1,
            "defaultZoneGroup": "defaultZoneGroup",
            "displayToastMessages": True,
        }

    @staticmethod
    def get_valid_auto_print_putaway_payload() -> dict:
        """Return a valid Auto-Print Put Away PUT payload."""
        return {
            "autoPrintPutAwayLabel": True,
            "autoPrintPutAwayLabelsFilterField": (
                "autoPrintPutAwayField"
            ),
            "autoPrintPutAwayLabelsFilterValue": (
                "autoPrintPutAwayValue"
            ),
        }