"""
Test data for Add Order Line API.
"""

from random import randint
from uuid import uuid4


class AddOrderLineTestData:
    """Add Order Line API test data."""

    STATUS_CREATED = 201
    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_INTERNAL_SERVER_ERROR = 500

    @staticmethod
    def get_endpoint(order_id: str) -> str:
        return f"/api/orders/{order_id}/lines"

    @staticmethod
    def get_valid_order_line_payload() -> dict:
        return {
            "lineNumber": randint(1, 999),
            "itemId": str(uuid4()),
            "requestedQuantity": 1,
            "unitOfMeasureId": str(uuid4()),
            "lotNumber": "AUTO-LOT-001",
            "orderLineNotes": "Created by API automation",
            "toteId": str(uuid4()),
            "userFields": {
                "additionalProp1": "automation",
                "additionalProp2": "order-line",
                "additionalProp3": "pytest",
            },
        }