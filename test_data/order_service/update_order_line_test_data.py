"""
Test data for Update Order Line API.
"""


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
    def get_valid_update_payload(order_line: dict) -> dict:
        return {
            "lineId": order_line["id"],
            "transactionType": 1,
            "itemId": order_line["itemId"],
            "requestedQuantity": order_line["requestedQuantity"],
            "unitOfMeasureId": order_line["unitOfMeasureId"],
            "lotNumber": order_line["lotNumber"],
            "orderLineNotes": "Updated by API automation",
            "toteId": order_line["toteId"],
            "lineNumber": order_line["lineNumber"],
            "userFields": {
                "additionalProp1": "automation",
                "additionalProp2": "update-order-line",
                "additionalProp3": "pytest",
            },
        }