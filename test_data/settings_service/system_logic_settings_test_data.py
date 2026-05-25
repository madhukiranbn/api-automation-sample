"""
Test data for System Logic Settings APIs.
"""

from test_data.common.api_status_codes import (
    APIStatusCodes,
)


class SystemLogicSettingsTestData(APIStatusCodes):
    """System Logic Settings API test data."""

    ENDPOINT_SYSTEM_LOGIC_SETTINGS = (
        "/api/settings/system/system-logic-settings"
    )

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    VALID_SYSTEM_LOGIC_SETTINGS_PAYLOAD = {
        "fifoPickAcrossWarehouse": True,
        "replenishDedicatedOnly": True,
        "otTempToOtPending": True,
        "zeroLocationQuantityCheck": True,
        "requireHotReasons": True,
        "distinctKitOrders": True,
        "bulkBatchId": True,
        "carouselBatchId": True,
        "printReplenPutLabels": True,
        "generateQuarantineTransactions": True,
        "shortPickFindNewLocation": True,
        "quickPicks": True,
        "defaultQuickPicks": True,
        "printReprocessReportAfterAllocation": True,
        "pickType": "Put Away",
        "nextToteId": 1,
        "nextSerialNumber": 10,
    }

    EXPECTED_SYSTEM_LOGIC_FIELDS = [
        "fifoPickAcrossWarehouse",
        "replenishDedicatedOnly",
        "otTempToOtPending",
        "zeroLocationQuantityCheck",
        "requireHotReasons",
        "distinctKitOrders",
        "bulkBatchId",
        "carouselBatchId",
        "printReplenPutLabels",
        "generateQuarantineTransactions",
        "shortPickFindNewLocation",
        "quickPicks",
        "defaultQuickPicks",
        "printReprocessReportAfterAllocation",
        "pickType",
        "nextToteId",
        "nextSerialNumber",
]