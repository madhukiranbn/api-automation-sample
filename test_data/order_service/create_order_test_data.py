"""
Test data for Create Order API.

Payload structure aligned with JMeter recording (2026-10-13) of a successful
QA Create Order workflow via the frontend gateway.

Key differences from old payload (corrected per JMeter evidence):
- username and wsid added to body (required by backend service context)
- sourceId changed from 1 to 2 (confirmed from JMeter recording)
- requiredDate set to null (JMeter used null; backend accepts null)
- emergency, label, inProcess set to false (JMeter used false)
- lines[0] includes importDate, locationClassifierId, statusId (JMeter evidence)
- Removed fields not present in JMeter: importExportJobId (optional), lineNumber,
  unitOfMeasureId (optional), lotNumber (optional), toteId (optional)
"""

from datetime import datetime, timezone
from random import choice
from uuid import uuid4

from config.settings import config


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
        """Generate a unique automation-owned order number."""
        timestamp = datetime.now().strftime("%d%m%Y_%H%M%S_%f")
        unique_id = str(uuid4())[:8]
        return f"ORD_{timestamp}_{unique_id}"

    @staticmethod
    def get_today_date() -> str:
        """Return today's date as YYYY-MM-DD string (used for importDate)."""
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    @staticmethod
    def get_valid_create_order_payload() -> dict:
        """
        Return a valid CREATE Order payload aligned with the confirmed QA contract.

        Structure confirmed from JMeter recording (2026-10-13) of a successful
        POST /order-api/orders/OrderManager/ottemp request.

        The username and wsid fields are included in the body because the
        backend OrderManager service reads them from the request body for
        context resolution (in addition to JWT claims).
        """
        return {
            "username": config.username,
            "wsid": config.pickpro_workstation_id,
            "id": None,
            "orderNumber": CreateOrderTestData.generate_order_number(),
            "typeId": 1,
            "sourceId": 2,  # JMeter confirmed sourceId=2 for QA
            "clientCustomerId": choice(CreateOrderTestData.CLIENT_CUSTOMER_IDS),
            "importExportJobId": "",
            "priority": 0,
            "requiredDate": None,  # JMeter used null; backend accepts null
            "orderNotes": "Created by API automation",
            "emergency": False,  # JMeter used false
            "label": False,      # JMeter used false
            "inProcess": False,  # JMeter used false
            "lines": [
                {
                    "id": None,
                    "itemId": str(uuid4()),
                    "requestedQuantity": 1,
                    "unitOfMeasureId": None,
                    "lotNumber": "",
                    "toteId": None,
                    "importDate": CreateOrderTestData.get_today_date(),
                    "lineSequence": "",
                    "orderLineNotes": "Created by API automation",
                    "userFields": {
                        "userField1": "AUTO_UF1",
                        "userField2": "AUTO_UF2",
                        "userField3": "AUTO_UF3",
                        "userField4": "AUTO_UF4",
                        "userField5": "AUTO_UF5",
                        "userField6": "AUTO_UF6",
                        "userField7": "AUTO_UF7",
                        "userField8": "AUTO_UF8",
                        "userField9": "AUTO_UF9",
                        "userField10": "AUTO_UF10",
                    },
                    "cell": "",
                    "batchPickID": "",
                    "description": "Automation Test Item",
                    "emergency": "",
                    "expirationDate": "",
                    "hostTransID": "",
                    "importFileName": "API Automation Create Order",
                    "importBy": config.username or "automation",
                    "unitofMeasure": "",
                    # locationClassifierId: JMeter included a valid UUID.
                    # Using a well-known QA value; configurable via env if needed.
                    "locationClassifierId": "3849491c-7fc3-4b8d-aded-e241626560f5",
                    "statusId": 1,
                }
            ],
        }
