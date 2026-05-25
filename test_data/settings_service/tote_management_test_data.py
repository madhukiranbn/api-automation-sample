"""
Test data for Tote Management APIs.
"""


class ToteManagementTestData:
    """Tote Management API test data."""

    ENDPOINT_TOTE_MANAGEMENT = "/api/settings/workstations/tote-management"
    ENDPOINT_WORKSTATION_SETUP = "/api/settings/workstations/setup"

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_INTERNAL_SERVER_ERROR = 500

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

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]