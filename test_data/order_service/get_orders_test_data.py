"""
Test data for GET Orders API.
"""


class GetOrdersTestData:
    """GET Orders API test data."""

    ENDPOINT_GET_ORDERS = "/api/orders"

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_INTERNAL_SERVER_ERROR = 500

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    EXPECTED_DATA_FIELDS = [
        "totalCount",
        "filteredCount",
        "startRow",
        "endRow",
        "items",
    ]

    @staticmethod
    def get_default_params() -> dict:
        return {
            "StartRow": 0,
            "EndRow": 25,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_pagination_params() -> dict:
        return {
            "StartRow": 0,
            "EndRow": 5,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_order_number_params(order_number: str) -> dict:
        return {
            "OrderNumber": order_number,
            "StartRow": 0,
            "EndRow": 25,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_source_id_params(source_id: int) -> dict:
        return {
            "SourceId": source_id,
            "StartRow": 0,
            "EndRow": 25,
            "SubStateDescription": "",
        }

    @staticmethod
    def get_client_customer_id_params(client_customer_id: str) -> dict:
        return {
            "ClientCustomerId": client_customer_id,
            "StartRow": 0,
            "EndRow": 25,
            "SubStateDescription": "",
        }