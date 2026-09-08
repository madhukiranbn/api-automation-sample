"""
Test cases for Update Order Line Status API.
"""





import pytest

pytestmark = [
    pytest.mark.order_service,
    pytest.mark.legacy_dead_route,
    pytest.mark.flagged_for_deletion,
]

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.add_order_line_test_data import AddOrderLineTestData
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


@pytest.fixture(scope="function")
def created_order_with_line(order_service_client) -> dict:
    """Create order and return order ID and order line details."""
    payload = CreateOrderTestData.get_valid_create_order_payload()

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
    # POST /api/orders/OrderManager/ottemp returns data={"id":"...", "lines":[...]}
    # Extract only the UUID string -- never interpolate a dict into a URL path param.
    _order_data = create_json["data"]
    order_id = _order_data["id"] if isinstance(_order_data, dict) else _order_data

    get_response = order_service_client.get(
        f"/api/orders/{order_id}",
    )

    ResponseValidator.validate_status_code(
        get_response,
        CreateOrderTestData.STATUS_OK,
    )

    get_json = ResponseValidator.validate_json_response(get_response)

    assert len(get_json["data"]["lines"]) > 0, "Order line should be present"

    return {
        "order_id": order_id,
        "order_line_id": get_json["data"]["lines"][0]["id"],
    }


class TestUpdateOrderLineStatusAPI:
    """Tests for PUT /api/orders/{orderId}/lines/{lineId}/status."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_line_status_to_same_pending_returns_400(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = {
            "lineStatus": 1,
        }

        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}/status",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            AddOrderLineTestData.STATUS_BAD_REQUEST,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["data"] is None
        assert json_data["errorCode"] == "ORDER_LINE_ALREADY_IN_STATUS"
        assert (
            json_data["message"]
            == f"Order line {created_order_with_line['order_line_id']} "
            "is already in 'Pending' status."
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_order_line_status_to_open_returns_200(
        self,
        order_service_client,
        created_order_with_line,
        performance_threshold_standard,
    ):
        payload = {
            "lineStatus": 2,
        }

        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}/status",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            UpdateOrderLineTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["id"] == created_order_with_line["order_line_id"]
        assert json_data["data"]["orderId"] == created_order_with_line["order_id"]
        assert json_data["data"]["statusName"] == "Open"
        assert json_data["message"] == "Order line status updated successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_order_line_status_to_completed_returns_200(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = {
            "lineStatus": 3,
        }

        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}/status",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"]["id"] == created_order_with_line["order_line_id"]
        assert json_data["data"]["orderId"] == created_order_with_line["order_id"]
        assert json_data["data"]["statusName"] == "Completed"
        assert json_data["message"] == "Order line status updated successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_order_line_status_response_structure(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = {
            "lineStatus": 2,
        }

        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}/status",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            UpdateOrderLineTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in UpdateOrderLineTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        assert "id" in json_data["data"]
        assert "orderId" in json_data["data"]
        assert "statusName" in json_data["data"]

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_line_status_with_invalid_order_id_returns_400_or_404(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = {
            "lineStatus": 2,
        }

        response = order_service_client.put(
            f"/api/orders/{str(uuid4())}"
            f"/lines/{created_order_with_line['order_line_id']}/status",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                UpdateOrderLineTestData.STATUS_BAD_REQUEST,
                UpdateOrderLineTestData.STATUS_NOT_FOUND,
                UpdateOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_line_status_with_invalid_line_id_returns_400_or_404(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = {
            "lineStatus": 2,
        }

        invalid_line_id = str(uuid4())

        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{invalid_line_id}/status",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                UpdateOrderLineTestData.STATUS_BAD_REQUEST,
                UpdateOrderLineTestData.STATUS_NOT_FOUND,
                UpdateOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_line_status_with_invalid_status_returns_400_or_500(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = {
            "lineStatus": 999,
        }

        endpoint = UpdateOrderLineTestData.get_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}/status",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                UpdateOrderLineTestData.STATUS_BAD_REQUEST,
                UpdateOrderLineTestData.STATUS_UNPROCESSABLE_ENTITY,
                UpdateOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_line_status_without_line_status_returns_400_or_422(
        self,
        order_service_client,
        created_order_with_line,
    ):
        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}/status",
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                UpdateOrderLineTestData.STATUS_BAD_REQUEST,
                UpdateOrderLineTestData.STATUS_UNPROCESSABLE_ENTITY,
                UpdateOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_line_status_with_no_body_returns_400(
        self,
        order_service_client,
        created_order_with_line,
    ):
        endpoint = UpdateOrderLineTestData.get_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}/status",
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            AddOrderLineTestData.STATUS_BAD_REQUEST,
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_order_line_status_without_auth_returns_401(
        self,
        created_order_with_line,
    ):
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        payload = {
            "lineStatus": 2,
        }

        try:
            response = client.put(
                f"/api/orders/{created_order_with_line['order_id']}"
                f"/lines/{created_order_with_line['order_line_id']}/status",
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    UpdateOrderLineTestData.STATUS_UNAUTHORIZED,
                    UpdateOrderLineTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()