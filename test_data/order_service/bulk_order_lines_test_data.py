"""
Test data for Bulk Order Lines API.
"""

from random import randint
from uuid import uuid4


class BulkOrderLinesTestData:
    """Bulk Order Lines API test data."""

    STATUS_CREATED = 201
    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_INTERNAL_SERVER_ERROR = 500

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    @staticmethod
    def get_bulk_lines_endpoint(order_id: str) -> str:
        return f"/api/orders/{order_id}/lines/bulk"

    @staticmethod
    def get_bulk_lines_payload(line_count: int = 2) -> dict:
        lines = []

        for index in range(1, line_count + 1):
            lines.append(
                {
                    "lineNumber": randint(1, 9999),
                    "itemId": str(uuid4()),
                    "sourceId": 1,
                    "requestedQuantity": 2,
                    "unitOfMeasureId": str(uuid4()),
                    "lotNumber": f"AUTO-LOT-{index}",
                    "orderLineNotes": (
                        f"Created by bulk API automation {index}"
                    ),
                    "toteId": str(uuid4()),
                    "userFields": {
                        "additionalProp1": "automation",
                        "additionalProp2": (
                            f"bulk-order-line-{index}"
                        ),
                        "additionalProp3": "pytest",
                    },
                }
            )

        return {
            "lines": lines,
        }