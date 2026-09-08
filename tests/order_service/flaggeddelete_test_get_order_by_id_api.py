"""
Test cases for Get Order By ID API.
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

    client = APIClient(
        base_url=config.base_url,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )

    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def created_order_id(order_service_client) -> str:
    """Create an order and return created order ID."""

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

    assert json_data.get("data"), "Created order ID should be present in response"

    # POST /api/orders/OrderManager/ottemp returns data={"id":"...", "lines":[...]}
    # Extract only the UUID string -- never interpolate a dict into a URL path param.
    order_data = json_data["data"]
    if isinstance(order_data, dict):
        return order_data["id"]
    return order_data


class TestGetOrderByIdAPI:
    """Tests for GET /api/orders/{id}."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_by_id_returns_200(
        self,
        order_service_client,
        created_order_id,
        performance_threshold_standard,
    ):
        response = order_service_client.get(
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
        assert json_data["data"]["id"] == created_order_id
        assert "lines" in json_data["data"]

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_order_by_id_response_structure(
        self,
        order_service_client,
        created_order_id,
    ):
        response = order_service_client.get(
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
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_order_by_invalid_id_returns_404(
        self,
        order_service_client,
    ):
        response = order_service_client.get(
            "/api/orders/invalid-order-id"
        )

        ResponseValidator.validate_status_code(
            response,
            CreateOrderTestData.STATUS_NOT_FOUND,
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_order_by_non_existing_id_returns_404_or_400(
        self,
        order_service_client,
    ):
        non_existing_id = str(uuid4())

        response = order_service_client.get(
            f"/api/orders/{non_existing_id}"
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
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_order_by_id_without_auth_returns_401(
        self,
        created_order_id,
    ):
        client = APIClient(
            base_url=config.base_url,
            headers={"Authorization": ""},
        )

        try:
            response = client.get(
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