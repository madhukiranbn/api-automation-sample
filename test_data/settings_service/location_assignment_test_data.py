"""
Test data for Location Assignment APIs.
"""


class LocationAssignmentTestData:
    """Location Assignment API test data."""

    ENDPOINT_LOCATION_ASSIGNMENT = "/api/settings/workstations/location-assignment"
    ENDPOINT_WORKSTATION_SETUP = "/api/settings/workstations/setup"


    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_INTERNAL_SERVER_ERROR = 500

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

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]