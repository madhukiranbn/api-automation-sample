"""
Test cases for Get Order History API.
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
def created_order_details(order_service_client) -> dict:
    """Create order and return order ID and order number."""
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

    return {
        # POST /api/orders/OrderManager/ottemp returns data={"id":"...", "lines":[...]}
        # Extract only the UUID string -- never interpolate a dict into a URL path param.
        "order_id": json_data["data"]["id"] if isinstance(json_data["data"], dict) else json_data["data"],
        "order_number": payload["orderNumber"],
    }


class TestGetOrderHistoryAPI:
    """Tests for GET /api/orders/{id}/history."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_order_history_for_new_order_returns_empty_list(
        self,
        order_service_client,
        created_order_details,
        performance_threshold_standard,
    ):
        response = order_service_client.get(
            f"/api/orders/{created_order_details['order_id']}/history"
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
        assert json_data["data"] == []
        assert json_data["message"] is None
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.get
    def test_get_order_history_after_release_returns_history(
        self,
        order_service_client,
        created_order_details,
    ):
        release_payload = {
            "allowPartialRelease": True,
            "orderNumber": created_order_details["order_number"],
        }

        release_response = order_service_client.post(
            "/api/orders/release",
            json=release_payload,
        )

        ResponseValidator.validate_status_code(
            release_response,
            CreateOrderTestData.STATUS_OK,
        )

        response = order_service_client.get(
            f"/api/orders/{created_order_details['order_id']}/history"
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"], list)
        assert len(json_data["data"]) > 0

        history = json_data["data"][0]

        assert history["orderId"] == created_order_details["order_id"]
        assert history["fromStateName"] == "Pending"
        assert history["toStateName"] == "InProgress"
        assert history["reason"] == "Released via Order Manager"
        assert history["changedAt"] is not None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_history_response_structure(
        self,
        order_service_client,
        created_order_details,
    ):
        response = order_service_client.get(
            f"/api/orders/{created_order_details['order_id']}/history"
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
        assert isinstance(json_data["data"], list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_order_history_with_invalid_order_id_returns_404_or_400(
        self,
        order_service_client,
    ):
        response = order_service_client.get(
            "/api/orders/invalid-order-id/history"
        )

        ResponseValidator.validate_status_code(
            response,
            [
                CreateOrderTestData.STATUS_NOT_FOUND,
                CreateOrderTestData.STATUS_BAD_REQUEST,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_history_with_non_existing_order_id_returns_200_or_404(
        self,
        order_service_client,
    ):
        response = order_service_client.get(
            f"/api/orders/{str(uuid4())}/history"
        )

        ResponseValidator.validate_status_code(
            response,
            [
                CreateOrderTestData.STATUS_OK,
                CreateOrderTestData.STATUS_NOT_FOUND,
                CreateOrderTestData.STATUS_BAD_REQUEST,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_order_history_without_auth_returns_401(
        self,
        created_order_details,
    ):
        client = APIClient(
            base_url=config.base_url,
            headers={"Authorization": ""},
        )

        try:
            response = client.get(
                f"/api/orders/{created_order_details['order_id']}/history"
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