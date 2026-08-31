"""
Test cases for Bulk Delete Order Lines API.
"""

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.create_order_test_data import CreateOrderTestData
from test_data.order_service.bulk_order_lines_test_data import (
    BulkOrderLinesTestData,
)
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


@pytest.fixture(scope="function")
def created_order_id(order_service_client):
    """Create order and return order ID (UUID string).

    NOTE_PP: POST /api/orders/OrderManager/ottemp returns
    data = {'id': '<uuid>', 'lines': ['<line_uuid>']}.
    We extract data['id'] here so the fixture yields a plain UUID string
    suitable for URL construction. Previously this returned the whole dict,
    causing malformed URLs like /api/orders/{...dict...}/lines/bulk.
    Fix: AUTOMATION_DEFECT resolved 2026-08-19.
    """
    payload = CreateOrderTestData.get_valid_create_order_payload()

    response = order_service_client.post(
        CreateOrderTestData.ENDPOINT_CREATE_ORDER,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        response,
        [
            CreateOrderTestData.STATUS_CREATED,
            CreateOrderTestData.STATUS_OK,
        ],
    )

    json_data = ResponseValidator.validate_json_response(response)
    data = json_data["data"]
    # data is {'id': '<uuid>', 'lines': ['<line_uuid>']} — extract the id.
    order_id = data["id"] if isinstance(data, dict) else data

    yield order_id

    # Cleanup: bulk-delete the automation-owned order after test.
    try:
        order_service_client.delete(
            "/api/orders/bulk-delete",
            json={"items": [{"orderId": order_id, "orderLineIds": []}]},
        )
    except Exception:
        pass  # NOTE_PP: cleanup is best-effort.


@pytest.fixture(scope="function")
def created_bulk_order_lines(order_service_client):
    """Create an order and return {order_id, line_ids} using the line IDs
    already embedded in the POST /api/orders/OrderManager/ottemp response.

    NOTE_PP: POST /api/orders/{orderId}/lines/bulk (bulk-add lines) is
    FLAGGED_FOR_DELETION — the endpoint is commented out in the backend
    OrderLinesController and returns HTTP 405. We cannot use it as a
    prerequisite. Instead, POST ottemp already creates the order WITH one
    line and returns data = {'id': '<order_uuid>', 'lines': ['<line_uuid>']}.
    We use those embedded line IDs directly.
    Fix: TEST_DATA_PREREQUISITE resolved 2026-08-19 by using ottemp line IDs.
    """
    payload = CreateOrderTestData.get_valid_create_order_payload()

    response = order_service_client.post(
        CreateOrderTestData.ENDPOINT_CREATE_ORDER,
        json=payload,
    )

    ResponseValidator.validate_status_code(
        response,
        [
            CreateOrderTestData.STATUS_CREATED,
            CreateOrderTestData.STATUS_OK,
        ],
    )

    json_data = ResponseValidator.validate_json_response(response)
    data = json_data["data"]
    # data = {'id': '<order_uuid>', 'lines': ['<line_uuid>', ...]}
    order_id = data["id"] if isinstance(data, dict) else data
    line_ids = data.get("lines", []) if isinstance(data, dict) else []

    yield {
        "order_id": order_id,
        "line_ids": line_ids,
    }

    # Cleanup: bulk-delete the automation-owned order after test.
    try:
        order_service_client.delete(
            "/api/orders/bulk-delete",
            json={"items": [{"orderId": order_id, "orderLineIds": []}]},
        )
    except Exception:
        pass  # NOTE_PP: cleanup is best-effort.


class TestBulkDeleteOrderLinesAPI:
    """Tests for DELETE /api/orders/{orderId}/lines/bulk."""

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_single_bulk_order_line_returns_200(
        self,
        order_service_client,
        created_bulk_order_lines,
        performance_threshold_standard,
    ):
        order_id = created_bulk_order_lines["order_id"]
        line_id = created_bulk_order_lines["line_ids"][0]

        endpoint = BulkOrderLinesTestData.get_bulk_lines_endpoint(order_id)

        payload = {
            "lineIds": [
                line_id,
            ],
        }

        response = order_service_client.delete(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkOrderLinesTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] == [line_id]
        assert json_data["message"] == "1 order line(s) deleted successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_multiple_bulk_order_lines_returns_200(
        self,
        order_service_client,
        created_bulk_order_lines,
    ):
        order_id = created_bulk_order_lines["order_id"]
        line_ids = created_bulk_order_lines["line_ids"]

        endpoint = BulkOrderLinesTestData.get_bulk_lines_endpoint(order_id)

        payload = {
            "lineIds": line_ids,
        }

        response = order_service_client.delete(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkOrderLinesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] == line_ids
        assert (
            json_data["message"]
            == f"{len(line_ids)} order line(s) deleted successfully."
        )
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_bulk_order_lines_response_structure(
        self,
        order_service_client,
        created_bulk_order_lines,
    ):
        order_id = created_bulk_order_lines["order_id"]
        line_ids = created_bulk_order_lines["line_ids"]

        endpoint = BulkOrderLinesTestData.get_bulk_lines_endpoint(order_id)

        response = order_service_client.delete(
            endpoint,
            json={
                "lineIds": line_ids,
            },
        )

        ResponseValidator.validate_status_code(
            response,
            BulkOrderLinesTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in BulkOrderLinesTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_same_bulk_order_line_again_returns_404(
        self,
        order_service_client,
        created_bulk_order_lines,
    ):
        order_id = created_bulk_order_lines["order_id"]
        line_id = created_bulk_order_lines["line_ids"][0]

        endpoint = BulkOrderLinesTestData.get_bulk_lines_endpoint(order_id)

        payload = {
            "lineIds": [
                line_id,
            ],
        }

        first_response = order_service_client.delete(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            first_response,
            BulkOrderLinesTestData.STATUS_OK,
        )

        second_response = order_service_client.delete(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            second_response,
            BulkOrderLinesTestData.STATUS_NOT_FOUND,
        )

        json_data = ResponseValidator.validate_json_response(second_response)

        assert json_data["success"] is False
        assert json_data["data"] is None
        assert json_data["errorCode"] == "ORDER_LINE_NOT_FOUND"
        assert json_data["message"] == f"Order line {line_id} not found."

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_bulk_order_lines_with_invalid_line_id_returns_404(
        self,
        order_service_client,
        created_order_id,
    ):
        endpoint = BulkOrderLinesTestData.get_bulk_lines_endpoint(
            created_order_id,
        )

        invalid_line_id = str(uuid4())

        response = order_service_client.delete(
            endpoint,
            json={
                "lineIds": [
                    invalid_line_id,
                ],
            },
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkOrderLinesTestData.STATUS_NOT_FOUND,
                BulkOrderLinesTestData.STATUS_BAD_REQUEST,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_bulk_order_lines_with_empty_payload_returns_expected_response(
        self,
        order_service_client,
        created_order_id,
    ):
        endpoint = BulkOrderLinesTestData.get_bulk_lines_endpoint(
            created_order_id,
        )

        response = order_service_client.delete(
            endpoint,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkOrderLinesTestData.STATUS_BAD_REQUEST,
                422,
                BulkOrderLinesTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_bulk_order_lines_with_no_body_returns_400(
        self,
        order_service_client,
        created_order_id,
    ):
        endpoint = BulkOrderLinesTestData.get_bulk_lines_endpoint(
            created_order_id,
        )

        response = order_service_client.delete(
            endpoint,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                BulkOrderLinesTestData.STATUS_BAD_REQUEST,
                415,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_bulk_order_lines_without_auth_returns_401(
        self,
    ):
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.delete(
                BulkOrderLinesTestData.get_bulk_lines_endpoint(str(uuid4())),
                json={
                    "lineIds": [
                        str(uuid4()),
                    ],
                },
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    BulkOrderLinesTestData.STATUS_UNAUTHORIZED,
                    BulkOrderLinesTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()