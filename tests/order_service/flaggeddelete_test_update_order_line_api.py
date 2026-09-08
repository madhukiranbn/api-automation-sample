"""
Test cases for Update Order Line API.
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
from test_data.order_service.create_order_test_data import CreateOrderTestData
from test_data.order_service.update_order_line_test_data import (
    UpdateOrderLineTestData,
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

    order_line = get_json["data"]["lines"][0]
    order_line_id = order_line["id"]

    return {
        "order_id": order_id,
        "order_line_id": order_line_id,
        "order_line": order_line,
    }


class TestUpdateOrderLineAPI:
    """Tests for PUT /api/orders/{orderId}/lines/{lineId}."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_order_line_returns_success(
        self,
        order_service_client,
        created_order_with_line,
        performance_threshold_standard,
    ):
        payload = UpdateOrderLineTestData.get_valid_update_payload(
            created_order_with_line["order_line"],
        )

        endpoint = UpdateOrderLineTestData.get_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.put(
            endpoint,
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
        assert json_data["data"]["lineNumber"] == payload["lineNumber"]
        assert json_data["data"]["itemId"] == payload["itemId"]
        assert json_data["data"]["requestedQuantity"] == payload["requestedQuantity"]
        assert json_data["data"]["unitOfMeasureId"] == payload["unitOfMeasureId"]
        assert json_data["data"]["lotNumber"] == payload["lotNumber"]
        assert json_data["data"]["orderLineNotes"] == payload["orderLineNotes"]
        assert json_data["message"] == "Order line updated successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_order_line_response_structure(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = UpdateOrderLineTestData.get_valid_update_payload(
            created_order_with_line["order_line"],
        )

        endpoint = UpdateOrderLineTestData.get_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.put(
            endpoint,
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
        assert "lineNumber" in json_data["data"]

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_deleted_order_line_returns_404(
        self,
        order_service_client,
        created_order_with_line,
    ):
        endpoint = UpdateOrderLineTestData.get_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        delete_response = order_service_client.delete(endpoint)

        ResponseValidator.validate_status_code(
            delete_response,
            UpdateOrderLineTestData.STATUS_OK,
        )

        payload = UpdateOrderLineTestData.get_valid_update_payload(
            created_order_with_line["order_line"],
        )

        response = order_service_client.put(
            endpoint,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            UpdateOrderLineTestData.STATUS_NOT_FOUND,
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
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_line_with_invalid_order_id_returns_400_or_404(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = UpdateOrderLineTestData.get_valid_update_payload(
            created_order_with_line["order_line"],
        )

        endpoint = UpdateOrderLineTestData.get_endpoint(
            str(uuid4()),
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.put(
            endpoint,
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
    def test_update_order_line_with_invalid_line_id_returns_400_or_404(
        self,
        order_service_client,
        created_order_with_line,
    ):
        invalid_line_id = str(uuid4())

        payload = UpdateOrderLineTestData.get_valid_update_payload(
            created_order_with_line["order_line"],
        )
        payload["lineId"] = invalid_line_id

        endpoint = UpdateOrderLineTestData.get_endpoint(
            created_order_with_line["order_id"],
            invalid_line_id,
        )

        response = order_service_client.put(
            endpoint,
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
    def test_update_order_line_with_missing_item_id_returns_400_or_422(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = UpdateOrderLineTestData.get_valid_update_payload(
            created_order_with_line["order_line"],
        )
        payload["itemId"] = ""

        endpoint = UpdateOrderLineTestData.get_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.put(
            endpoint,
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
    def test_update_order_line_with_negative_quantity_returns_400_or_422(
        self,
        order_service_client,
        created_order_with_line,
    ):
        payload = UpdateOrderLineTestData.get_valid_update_payload(
            created_order_with_line["order_line"],
        )
        payload["requestedQuantity"] = -1

        endpoint = UpdateOrderLineTestData.get_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.put(
            endpoint,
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
    def test_update_order_line_with_empty_payload_returns_422(
        self,
        order_service_client,
        created_order_with_line,
    ):
        endpoint = UpdateOrderLineTestData.get_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.put(
            endpoint,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            UpdateOrderLineTestData.STATUS_UNPROCESSABLE_ENTITY,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is False
        assert json_data["errorCode"] == "ITEM_ID_REQUIRED"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_order_line_with_no_body_returns_400(
        self,
        order_service_client,
        created_order_with_line,
    ):
        endpoint = UpdateOrderLineTestData.get_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        response = order_service_client.put(
            endpoint,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                UpdateOrderLineTestData.STATUS_BAD_REQUEST,
                UpdateOrderLineTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
                UpdateOrderLineTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_order_line_without_auth_returns_401(
        self,
        created_order_with_line,
    ):
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        payload = UpdateOrderLineTestData.get_valid_update_payload(
            created_order_with_line["order_line"],
        )

        endpoint = UpdateOrderLineTestData.get_endpoint(
            created_order_with_line["order_id"],
            created_order_with_line["order_line_id"],
        )

        try:
            response = client.put(
                endpoint,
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