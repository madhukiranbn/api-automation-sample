"""
Test data for Settings Service API testing.
"""


class SettingsAPITestData:
    """Settings Service API test data."""

    # Endpoints
    ENDPOINT_ORDER_MANAGER = "/api/settings/order-manager"
    ENDPOINT_INVALID = "/api/settings/invalid-endpoint"

    # Expected response fields
    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    # HTTP status codes
    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_INTERNAL_SERVER_ERROR = 500

    # Invalid authentication tokens
    INVALID_TOKENS = {
        "empty_token": "",
        "no_bearer_prefix": "invalidtoken",
        "wrong_signature": (
            "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"
            ".eyJ1c2VyTmFtZSI6InRlc3QifQ"
            ".invalidsignature"
        ),
    }

    # Performance thresholds
    RESPONSE_TIME_FAST = 5
    RESPONSE_TIME_STANDARD = 10
    RESPONSE_TIME_SLOW = 30