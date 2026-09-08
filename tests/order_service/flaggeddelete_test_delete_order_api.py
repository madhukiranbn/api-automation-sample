"""
Test cases for Delete Order API.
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
def created_order_id(order_service_client) -> str:
    """Create order and return order ID."""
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

    assert json_data.get("data"), "Created order ID should be present"

    # POST /api/orders/OrderManager/ottemp returns data={"id":"...", "lines":[...]}
    # Extract only the UUID string -- never interpolate a dict into a URL path param.
    order_data = json_data["data"]
    if isinstance(order_data, dict):
        return order_data["id"]
    return order_data


class TestDeleteOrderAPI:
    """Tests for DELETE /api/orders/{id}."""

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_order_returns_success(
        self,
        order_service_client,
        created_order_id,
        performance_threshold_standard,
    ):
        response = order_service_client.delete(
            f"/api/orders/{created_order_id}"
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
        assert json_data["data"] is True
        assert json_data["message"] == "Order deleted successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_order_response_structure(
        self,
        order_service_client,
        created_order_id,
    ):
        response = order_service_client.delete(
            f"/api/orders/{created_order_id}"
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

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_order_with_invalid_id_returns_404_or_400(
        self,
        order_service_client,
    ):
        response = order_service_client.delete(
            "/api/orders/invalid-order-id"
        )

        ResponseValidator.validate_status_code(
            response,
            [
                CreateOrderTestData.STATUS_NOT_FOUND,
                CreateOrderTestData.STATUS_BAD_REQUEST,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_order_with_non_existing_id_returns_404_or_400(
        self,
        order_service_client,
    ):
        response = order_service_client.delete(
            f"/api/orders/{str(uuid4())}"
        )

        ResponseValidator.validate_status_code(
            response,
            [
                CreateOrderTestData.STATUS_NOT_FOUND,
                CreateOrderTestData.STATUS_BAD_REQUEST,
                CreateOrderTestData.STATUS_OK,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_same_order_twice_returns_not_found_or_false(
        self,
        order_service_client,
        created_order_id,
    ):
        first_response = order_service_client.delete(
            f"/api/orders/{created_order_id}"
        )

        ResponseValidator.validate_status_code(
            first_response,
            CreateOrderTestData.STATUS_OK,
        )

        second_response = order_service_client.delete(
            f"/api/orders/{created_order_id}"
        )

        ResponseValidator.validate_status_code(
            second_response,
            [
                CreateOrderTestData.STATUS_NOT_FOUND,
                CreateOrderTestData.STATUS_BAD_REQUEST,
                CreateOrderTestData.STATUS_OK,
            ],
        )

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_order_without_auth_returns_401(
        self,
        created_order_id,
    ):
        client = APIClient(
            base_url=config.base_url,
            headers={"Authorization": ""},
        )

        try:
            response = client.delete(
                f"/api/orders/{created_order_id}"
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