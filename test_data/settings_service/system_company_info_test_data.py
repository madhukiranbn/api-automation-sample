"""
Test data for System Company Info APIs.
"""


class SystemCompanyInfoTestData:
    """System Company Info API test data."""

    ENDPOINT_COMPANY_INFO = "/api/settings/system/company-info"

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_INTERNAL_SERVER_ERROR = 500

    VALID_COMPANY_INFO_PAYLOAD = {
        "companyName": "PLN Logistics Nordics",
        "address1": "Storgata 15",
        "city": "Oslo",
        "state": "Oslo",
        "earlyBreakTime": "10:00",
        "earlyBreakDuration": 15,
        "midBreakTime": "13:00",
        "midBreakDuration": 30,
        "lateBreakTime": "16:00",
        "lateBreakDuration": 15,
    }

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]