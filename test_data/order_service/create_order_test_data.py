"""
Test data for Create Order API.
"""

from datetime import datetime, timedelta, timezone
from random import choice
from uuid import uuid4


class CreateOrderTestData:
    """Create Order API test data."""

    ENDPOINT_CREATE_ORDER = "/api/orders/OrderManager/ottemp"

    STATUS_CREATED = 201
    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_CONFLICT = 409
    STATUS_NOT_FOUND = 404
    STATUS_UNSUPPORTED_MEDIA_TYPE = 415
    STATUS_INTERNAL_SERVER_ERROR = 500

    CLIENT_CUSTOMER_IDS = [
        "C1000000-0000-0000-0000-000000000001",
        "C1000000-0000-0000-0000-000000000002",
        "C1000000-0000-0000-0000-000000000003",
        "C1000000-0000-0000-0000-000000000004",
        "C1000000-0000-0000-0000-000000000005",
    ]

    @staticmethod
    def generate_order_number() -> str:
        timestamp = datetime.now().strftime("%d%m%Y_%H%M%S_%f")
        unique_id = str(uuid4())[:8]
        return f"ORD_{timestamp}_{unique_id}"

    @staticmethod
    def get_future_required_date(days=1) -> str:
        future_date = datetime.now(timezone.utc) + timedelta(days=days)
        return future_date.isoformat().replace("+00:00", "Z")

    @staticmethod
    def get_valid_create_order_payload() -> dict:
        return {
            "orderNumber": CreateOrderTestData.generate_order_number(),
            "typeId": 1,
            "sourceId": 1,
            "clientCustomerId": choice(CreateOrderTestData.CLIENT_CUSTOMER_IDS),
            "importExportJobId": "automation-test-job",
            "priority": 0,
            "requiredDate": CreateOrderTestData.get_future_required_date(),
            "orderNotes": "Created by API automation",
            "emergency": True,
            "label": True,
            "inProcess": True,
            "lines": [
                {
                    "lineNumber": 1,
                    "itemId": str(uuid4()),
                    "requestedQuantity": 1,
                    "unitOfMeasureId": str(uuid4()),
                    "lotNumber": "AUTO-LOT-001",
                    "orderLineNotes": "Created by API automation",
                    "toteId": str(uuid4()),
                    "userFields": {
                        "additionalProp1": "automation",
                        "additionalProp2": "create-order",
                        "additionalProp3": "pytest",
                    },
                }
            ],
        }