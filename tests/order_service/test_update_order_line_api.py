"""
Test cases for Update Order Line API.
"""

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.order_service.create_order_test_data import CreateOrderTestData
from test_data.order_service.add_order_line_test_data import AddOrderLineTestData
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
    """Create order and return order ID and order line ID."""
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
    order_id = create_json["data"]

    get_response = order_service_client.get(
        f"/api/orders/{order_id}",
    )

    ResponseValidator.validate_status_code(
        get_response,
        CreateOrderTestData.STATUS_OK,
    )

    get_json = ResponseValidator.validate_json_response(get_response)

    assert len(get_json["data"]["lines"]) > 0, "Order line should be present"

    order_line_id = get_json["data"]["lines"][0]["id"]

    return {
        "order_id": order_id,
        "order_line_id": order_line_id,
    }


def get_update_order_line_payload(line_id: str) -> dict:
    """Return valid update order line payload."""
    return {
        "lineId": line_id,
        "transactionType": 1,
        "itemId": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
        "requestedQuantity": 0,
        "unitOfMeasureId": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
        "lotNumber": "string",
        "orderLineNotes": "string",
        "toteId": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
        "lineNumber": 0,
        "userFields": {
            "additionalProp1": "string",
            "additionalProp2": "string",
            "additionalProp3": "string",
        },
    }


class TestUpdateOrderLineAPI:
    """Tests for PUT /api/orders/{orderId}/lines/{lineId}."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    def test_update_order_line_returns_success(
        self,
        order_service_client,
        created_order_with_line,
        performance_threshold_standard,
    ):
        payload = get_update_order_line_payload(
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}",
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
        assert json_data["data"]["id"] == created_order_with_line["order_line_id"]
        assert json_data["data"]["orderId"] == created_order_with_line["order_id"]
        assert json_data["data"]["lineNumber"] == 0
        assert json_data["data"]["itemId"] == payload["itemId"]
        assert json_data["data"]["requestedQuantity"] == payload["requestedQuantity"]
        assert json_data["data"]["unitOfMeasureId"] == payload["unitOfMeasureId"]
        assert json_data["data"]["lotNumber"] == payload["lotNumber"]
        assert json_data["data"]["orderLineNotes"] == payload["orderLineNotes"]
        assert json_data["message"] == "Order line updated successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    def test_update_order_line_response_structure(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = get_update_order_line_payload(
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}",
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
        assert "id" in json_data["data"]
        assert "orderId" in json_data["data"]
        assert "lineNumber" in json_data["data"]

    @pytest.mark.api
    @pytest.mark.put
    def test_update_deleted_order_line_returns_400(
        self,
        order_service_client,
        created_order_with_line,
    ):
        delete_response = order_service_client.delete(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}",
        )

        ResponseValidator.validate_status_code(
            delete_response,
            CreateOrderTestData.STATUS_OK,
        )

        payload = get_update_order_line_payload(
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            AddOrderLineTestData.STATUS_NOT_FOUND,
)

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["data"] is None
        assert (
            json_data["message"]
            == f"Order line {created_order_with_line['order_line_id']} not found."
)
        assert json_data["errorCode"] == "ORDER_LINE_NOT_FOUND"

    @pytest.mark.api
    @pytest.mark.put
    def test_update_order_line_with_invalid_order_id_returns_400_or_404(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = get_update_order_line_payload(
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.put(
            f"/api/orders/{str(uuid4())}"
            f"/lines/{created_order_with_line['order_line_id']}",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                AddOrderLineTestData.STATUS_BAD_REQUEST,
                AddOrderLineTestData.STATUS_NOT_FOUND,
                AddOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_update_order_line_with_invalid_line_id_returns_400_or_404(
        self,
        order_service_client,
        created_order_with_line,
    ):
        invalid_line_id = str(uuid4())

        payload = get_update_order_line_payload(
            invalid_line_id,
        )

        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{invalid_line_id}",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                AddOrderLineTestData.STATUS_BAD_REQUEST,
                AddOrderLineTestData.STATUS_NOT_FOUND,
                AddOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_update_order_line_with_missing_item_id_returns_400_or_500(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = get_update_order_line_payload(
            created_order_with_line["order_line_id"],
        )
        payload["itemId"] = ""

        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                AddOrderLineTestData.STATUS_BAD_REQUEST,
                AddOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_update_order_line_with_negative_quantity_returns_400_or_500(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = get_update_order_line_payload(
            created_order_with_line["order_line_id"],
        )
        payload["requestedQuantity"] = -1

        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}",
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                AddOrderLineTestData.STATUS_BAD_REQUEST,
                AddOrderLineTestData.STATUS_INTERNAL_SERVER_ERROR,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    def test_update_order_line_with_empty_payload_returns_200(
        self,
        order_service_client,
        created_order_with_line,
):
        response = order_service_client.put(
        f"/api/orders/{created_order_with_line['order_id']}"
        f"/lines/{created_order_with_line['order_line_id']}",
        json={},
    )

        ResponseValidator.validate_status_code(
        response,
        CreateOrderTestData.STATUS_OK,
    )

        json_data = ResponseValidator.validate_json_response(
        response,
    )

        assert json_data["success"] is True
        assert (
            json_data["message"]
            == "Order line updated successfully."
    )

    @pytest.mark.api
    @pytest.mark.put
    def test_update_order_line_with_no_body_returns_400(
        self,
        order_service_client,
        created_order_with_line,
):
        response = order_service_client.put(
        f"/api/orders/{created_order_with_line['order_id']}"
        f"/lines/{created_order_with_line['order_line_id']}",
        json=None,
    )

        ResponseValidator.validate_status_code(
        response,
        AddOrderLineTestData.STATUS_BAD_REQUEST,
    )    


    @pytest.mark.api
    @pytest.mark.put
    def test_update_order_line_with_no_body_returns_400(
        self,
        order_service_client,
        created_order_with_line,
    ):
        response = order_service_client.put(
            f"/api/orders/{created_order_with_line['order_id']}"
            f"/lines/{created_order_with_line['order_line_id']}",
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                AddOrderLineTestData.STATUS_BAD_REQUEST,
                415,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    def test_update_order_line_without_auth_returns_401(
        self,
        created_order_with_line,
    ):
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        payload = get_update_order_line_payload(
            created_order_with_line["order_line_id"],
        )

        try:
            response = client.put(
                f"/api/orders/{created_order_with_line['order_id']}"
                f"/lines/{created_order_with_line['order_line_id']}",
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    AddOrderLineTestData.STATUS_UNAUTHORIZED,
                    AddOrderLineTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()