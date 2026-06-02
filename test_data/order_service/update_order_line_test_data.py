"""
Test data for Update Order Line API.
"""

from uuid import uuid4


class UpdateOrderLineTestData:
    """Update Order Line API test data."""

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_INTERNAL_SERVER_ERROR = 500
    STATUS_UNPROCESSABLE_ENTITY = 422
    STATUS_UNSUPPORTED_MEDIA_TYPE = 415

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    @staticmethod
    def get_endpoint(order_id: str, line_id: str) -> str:
        return f"/api/orders/{order_id}/lines/{line_id}"

    @staticmethod
    def get_valid_update_payload(line_id: str) -> dict:
        return {
            "lineId": line_id,
            "transactionType": 1,
            "itemId": str(uuid4()),
            "requestedQuantity": 1,
            "unitOfMeasureId": str(uuid4()),
            "lotNumber": "AUTO-LOT-UPDATE",
            "orderLineNotes": "Updated by API automation",
            "toteId": str(uuid4()),
            "lineNumber": 1,
            "userFields": {
                "additionalProp1": "automation",
                "additionalProp2": "update-order-line",
                "additionalProp3": "pytest",
            },
        }