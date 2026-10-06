"""
Test cases for Bulk Release Order API.
"""

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.create_order_test_data import CreateOrderTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def order_service_client() -> APIClient:
    """Create Order Service API client."""
    client = APIClient(base_url=config.base_url)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


def create_order_and_get_line(order_service_client) -> dict:
    """Create order via POST ottemp and return order_id + first line_id.

    NOTE_PP: POST /api/orders/OrderManager/ottemp returns
    data = {'id': '<order_uuid>', 'lines': ['<line_uuid>', ...]}.
    The line IDs are embedded in the creation response — no separate GET needed.
    GET /api/orders/{id} is FLAGGED_FOR_DELETION (HTTP 405) and cannot be used.
    Fix: AUTOMATION_DEFECT resolved 2026-08-19.
    """
    payload = CreateOrderTestData.get_valid_create_order_payload()
    payload["sourceId"] = 2

    create_response = order_service_client.post(
        CreateOrderTestData.ENDPOINT_CREATE_ORDER,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        create_response,
        [
            CreateOrderTestData.STATUS_CREATED,
            CreateOrderTestData.STATUS_OK,
        ],
    )

    create_json = ResponseValidator.validate_json_response(create_response)
    data = create_json["data"]
    # data = {'id': '<order_uuid>', 'lines': ['<line_uuid>', ...]}
    order_id = data["id"] if isinstance(data, dict) else data
    line_ids = data.get("lines", []) if isinstance(data, dict) else []

    assert len(line_ids) > 0, (
        "Expected at least one line ID in ottemp response data.lines"
    )

    return {
        "order_id": order_id,
        "order_line_id": line_ids[0],
    }


@pytest.fixture(scope="function")
def created_order_with_line(order_service_client) -> dict:
    """Create one order and return order/line IDs."""
    return create_order_and_get_line(order_service_client)


@pytest.fixture(scope="function")
def created_two_orders_with_lines(order_service_client) -> list:
    """Create two orders and return order/line IDs."""
    return [
        create_order_and_get_line(order_service_client),
        create_order_and_get_line(order_service_client),
    ]


class TestBulkReleaseOrderAPI:
    """Tests for PUT /api/orders/bulk-release."""

    ENDPOINT_BULK_RELEASE = "/api/orders/bulk-release"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulk_release_single_order_returns_success(
        self,
        order_service_client,
        created_order_with_line,
        performance_threshold_standard,
    ):
        payload = {
            "orderIds": [
                created_order_with_line["order_id"],
            ],
            "orderLineIds": [
                created_order_with_line["order_line_id"],
            ],
        }

        response = order_service_client.put(
            self.ENDPOINT_BULK_RELEASE,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert created_order_with_line["order_id"] in json_data["data"]["releasedOrderIds"]
        assert (
            created_order_with_line["order_line_id"]
            in json_data["data"]["releasedOrderLineIds"]
        )
        assert json_data["data"]["alreadyReleasedOrderIds"] == []
        assert json_data["data"]["alreadyReleasedOrderLineIds"] == []
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulk_release_two_orders_returns_success(
        self,
        order_service_client,
        created_two_orders_with_lines,
    ):
        order_ids = [
            created_two_orders_with_lines[0]["order_id"],
            created_two_orders_with_lines[1]["order_id"],
        ]

        order_line_ids = [
            created_two_orders_with_lines[0]["order_line_id"],
            created_two_orders_with_lines[1]["order_line_id"],
        ]

        payload = {
            "orderIds": order_ids,
            "orderLineIds": order_line_ids,
        }

        response = order_service_client.put(
            self.ENDPOINT_BULK_RELEASE,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True

        for order_id in order_ids:
            assert order_id in json_data["data"]["releasedOrderIds"]

        for order_line_id in order_line_ids:
            assert order_line_id in json_data["data"]["releasedOrderLineIds"]

        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_bulk_release_response_structure(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = {
            "orderIds": [
                created_order_with_line["order_id"],
            ],
            "orderLineIds": [
                created_order_with_line["order_line_id"],
            ],
        }

        response = order_service_client.put(
            self.ENDPOINT_BULK_RELEASE,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert "success" in json_data
        assert "data" in json_data
        assert "message" in json_data
        assert "errorCode" in json_data

        assert "releasedOrderIds" in json_data["data"]
        assert "releasedOrderLineIds" in json_data["data"]
        assert "alreadyReleasedOrderIds" in json_data["data"]
        assert "alreadyReleasedOrderLineIds" in json_data["data"]

    @pytest.mark.api
    @pytest.mark.put
    def test_bulk_release_same_order_again_returns_already_released(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = {
            "orderIds": [
                created_order_with_line["order_id"],
            ],
            "orderLineIds": [
                created_order_with_line["order_line_id"],
            ],
        }

        first_response = order_service_client.put(
            self.ENDPOINT_BULK_RELEASE,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            first_response,
            CreateOrderTestData.STATUS_OK,
        )

        first_json = ResponseValidator.validate_json_response(first_response)

        assert first_json["success"] is True
        assert first_json["errorCode"] is None

        second_response = order_service_client.put(
            self.ENDPOINT_BULK_RELEASE,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            second_response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

        second_json = ResponseValidator.validate_json_response(second_response)

        assert second_json["success"] is False
        assert second_json["data"] is None
        assert second_json["message"] == "Order is already released."
        assert second_json["errorCode"] == "ORDER_ALREADY_RELEASED"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulk_release_with_invalid_order_and_line_ids_returns_400_or_500(
        self,
        order_service_client,
    ):
        payload = {
            "orderIds": [
                str(uuid4()),
            ],
            "orderLineIds": [
                str(uuid4()),
            ],
        }

        response = order_service_client.put(
            self.ENDPOINT_BULK_RELEASE,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["data"] is None
        assert json_data["errorCode"] == "ORDER_ALREADY_RELEASED"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulk_release_with_empty_payload_returns_400(
        self,
        order_service_client,
    ):
        response = order_service_client.put(
            self.ENDPOINT_BULK_RELEASE,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["data"] is None
        assert json_data["errorCode"] == "INVALID_REQUEST"
        assert json_data["message"] == "At least one OrderId or OrderLineId must be supplied."

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_bulk_release_with_no_body_returns_400(
        self,
        order_service_client,
    ):
        response = order_service_client.put(
            self.ENDPOINT_BULK_RELEASE,
            json=None,
        )

        ResponseValidator.validate_status_code(
        response,
        [
            CreateOrderTestData.STATUS_BAD_REQUEST,
            CreateOrderTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
            422,
        ],
    )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["status"] == 400
        assert json_data["title"] == "One or more validation errors occurred."
        assert "errors" in json_data
        assert "request" in json_data["errors"]

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_bulk_release_without_auth_returns_401(
        self,
        created_order_with_line,
    ):
        client = APIClient(
            base_url=config.base_url,
        )

        client.session.headers.pop("Authorization", None)

        payload = {
            "orderIds": [
                created_order_with_line["order_id"],
            ],
            "orderLineIds": [
                created_order_with_line["order_line_id"],
            ],
        }

        try:
            response = client.put(
                self.ENDPOINT_BULK_RELEASE,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    CreateOrderTestData.STATUS_UNAUTHORIZED,
                    CreateOrderTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()